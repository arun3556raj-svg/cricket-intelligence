import calendar
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from difflib import SequenceMatcher

from src.aliases import (
    PLAYER_NAMES, PLAYER_NICKNAMES, TEAM_GROUPS, TEAM_SHORT_NAMES,
    VENUE_SHORT_NAMES, canonical_team, canonical_venue,
)
from src.data.build_database import connect


def normalize(text):
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower().replace("’", "'")
    text = re.sub(r"'s\b", "", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


# Short abbreviations are only read when the user writes them in capitals,
# because words like "mi" or "gt" can mean something else in normal text.
CASE_SENSITIVE = {k for k in TEAM_SHORT_NAMES if k.isupper() and len(k) <= 4}

COMMON_WORDS = set("""
a an and are as at be by did do does for from had has have he her his how i in is it
many match matches me most of on or player players runs score scored season show tell
team teams the their this to was were what when where which who why will win wins won
with year years six sixes four fours wicket wickets total highest best first last
against between during over overs ball balls cricket ipl indian premier league
all time history ever compare compared than more less give get find about
king kings royal royal challengers sun sunrisers super giants titans
may march april june july august september october november december january february
head green young smith sharma singh khan kumar patel pandya
""".split())

CITY_WORDS = {
    "chennai", "mumbai", "bangalore", "bengaluru", "kolkata", "hyderabad",
    "rajasthan", "delhi", "punjab", "lucknow", "kochi", "deccan",
}

MONTHS = {name.lower(): i for i, name in enumerate(calendar.month_name) if name}
MONTHS.update({name.lower(): i for i, name in enumerate(calendar.month_abbr) if name})


@dataclass
class QueryInfo:
    question: str
    teams: list = field(default_factory=list)
    team_filters: list = field(default_factory=list)
    players: list = field(default_factory=list)
    venues: list = field(default_factory=list)
    years: list = field(default_factory=list)
    dates: list = field(default_factory=list)
    ambiguous: list = field(default_factory=list)
    corrections: dict = field(default_factory=dict)

    def as_dict(self):
        return {
            "teams": self.teams,
            "players": self.players,
            "venues": self.venues,
            "years": self.years,
            "dates": self.dates,
            "ambiguous": self.ambiguous,
            "corrections": self.corrections,
        }


class EntityResolver:
    def __init__(self, db_path=None):
        conn = connect(db_path)
        try:
            matches = [dict(r) for r in conn.execute("SELECT * FROM matches ORDER BY date")]
            players = [dict(r) for r in conn.execute("SELECT * FROM players")]
            names = [dict(r) for r in conn.execute("SELECT * FROM player_names")]
        finally:
            conn.close()

        self.players = {p["player_id"]: p for p in players}
        self.seasons = {}
        for m in matches:
            self.seasons[m["season"]] = m["year"]
        self.years = sorted(set(self.seasons.values()))
        self.team_names = sorted({t for m in matches for t in (m["team1"], m["team2"])})
        self.venues = sorted({m["venue"] for m in matches})

        # Each entry maps a normalized phrase to (kind, value).
        self.index = defaultdict(set)

        for team in self.team_names:
            self.add(team, "team", team)
        for short, team in TEAM_SHORT_NAMES.items():
            self.add(short, "team", team)

        for m in matches:
            original = m["venue_original"]
            venue = canonical_venue(original)
            self.add(original, "venue", venue)
            self.add(venue, "venue", venue)
            self.add(original.split(",")[0], "venue", venue)
        for short, venue in VENUE_SHORT_NAMES.items():
            self.add(short, "venue", venue)

        surnames = defaultdict(set)
        for p in players:
            player_id = p["player_id"]
            self.add(p["name"], "player", player_id)
            self.add(p["display_name"], "player", player_id)
        name_to_ids = defaultdict(set)
        for row in names:
            self.add(row["name"], "player", row["player_id"])
            name_to_ids[row["name"]].add(row["player_id"])
            if row["name"] in PLAYER_NAMES:
                self.add(PLAYER_NAMES[row["name"]], "player", row["player_id"])
            parts = normalize(row["name"]).split()
            if parts:
                surnames[parts[-1]].add(row["player_id"])
        for nickname, name in PLAYER_NICKNAMES.items():
            for player_id in name_to_ids.get(name, []):
                self.add(nickname, "player", player_id)

        for surname, ids in surnames.items():
            if len(surname) >= 4 and surname not in COMMON_WORDS:
                for player_id in ids:
                    self.add(surname, "player", player_id)

        self.max_words = max(len(k.split()) for k in self.index)
        self.fuzzy_keys = [
            k for k, values in self.index.items()
            if len(k) >= 5 and not any(c.isdigit() for c in k)
            and not (len(values) > 1 and all(v[0] == "player" for v in values))
        ]
        self.fuzzy_by_length = defaultdict(list)
        for k in self.fuzzy_keys:
            self.fuzzy_by_length[len(k.split())].append(k)

    def add(self, phrase, kind, value):
        key = normalize(phrase)
        if key:
            self.index[key].add((kind, value))

    def player_name(self, player_id):
        return self.players[player_id]["display_name"]

    def team_values(self, team):
        current = canonical_team(team)
        if team == current and current in TEAM_GROUPS:
            return list(TEAM_GROUPS[current])
        return [team]

    def resolve(self, question):
        info = QueryInfo(question=question)
        self.read_seasons(question, info)

        # Keep the original words so I can check capital letters in abbreviations.
        original_tokens = re.findall(r"[A-Za-z0-9]+(?:['’]s)?", self.strip_accents(question))
        tokens = []
        originals = []
        for token in original_tokens:
            n = normalize(token)
            if n:
                tokens.append(n)
                originals.append(re.sub(r"['’]s$", "", token))

        used = [False] * len(tokens)
        i = 0
        while i < len(tokens):
            found = False
            for size in range(min(self.max_words, len(tokens) - i), 0, -1):
                phrase = " ".join(tokens[i:i + size])
                values = self.index.get(phrase)
                if not values:
                    continue
                raw = " ".join(originals[i:i + size])
                values = set(values)
                if size == 1 and phrase in CITY_WORDS:
                    previous = tokens[i - 1] if i > 0 else ""
                    if info.venues or previous in {"at", "in"}:
                        # A city used as a location should not also become a team.
                        if previous in {"at", "in"} and not info.venues:
                            values = set()
                            i += 1
                            found = True
                            break
                        values = set()
                        i += 1
                        found = True
                        break
                if size == 1:
                    short = next((k for k in CASE_SENSITIVE if k.lower() == phrase), None)
                    if short and raw != short:
                        values = {v for v in values if v[0] != "team"}
                if not values:
                    continue
                # A venue name wins over a city or player with the same spelling
                # only when the phrase itself is a longer venue name.
                kinds = {v[0] for v in values}
                if "venue" in kinds and len(kinds) > 1:
                    values = {v for v in values if v[0] == "venue"}
                elif "team" in kinds and len(kinds) > 1:
                    values = {v for v in values if v[0] == "team"}
                self.record(info, values, raw)
                for j in range(i, i + size):
                    used[j] = True
                i += size
                found = True
                break
            if not found:
                i += 1

        self.fuzzy(tokens, originals, used, info)
        return info

    @staticmethod
    def strip_accents(text):
        text = unicodedata.normalize("NFKD", text)
        return "".join(c for c in text if not unicodedata.combining(c))

    def record(self, info, values, raw):
        player_ids = sorted(v for k, v in values if k == "player")
        if len(player_ids) == 1:
            player_id = player_ids[0]
            if not any(p["id"] == player_id for p in info.players):
                info.players.append({"id": player_id, "name": self.player_name(player_id),
                                     "source_name": self.players[player_id]["name"]})
        elif len(player_ids) > 1:
            info.ambiguous.append({
                "text": raw,
                "candidates": [
                    {"id": p, "name": self.player_name(p), "source_name": self.players[p]["name"]}
                    for p in player_ids
                ],
            })
        for kind, value in sorted(values):
            if kind == "team" and value not in info.teams:
                info.teams.append(value)
                info.team_filters.append(self.team_values(value))
            elif kind == "venue" and value not in info.venues:
                info.venues.append(value)

    def fuzzy(self, tokens, originals, used, info):
        i = 0
        while i < len(tokens):
            if used[i] or len(tokens[i]) < 4 or tokens[i] in COMMON_WORDS or tokens[i].isdigit():
                i += 1
                continue
            best = None
            for size in (3, 2, 1):
                if i + size > len(tokens) or any(used[i:i + size]):
                    continue
                window = tokens[i:i + size]
                if any(w in COMMON_WORDS or w.isdigit() for w in (window[0], window[-1])):
                    continue
                phrase = " ".join(window)
                if len(phrase) < 5:
                    continue
                for key in self.fuzzy_by_length.get(size, []):
                    if abs(len(key) - len(phrase)) > 2 or key[0] != phrase[0]:
                        continue
                    matcher = SequenceMatcher(None, phrase, key)
                    if matcher.real_quick_ratio() < 0.86 or matcher.quick_ratio() < 0.86:
                        continue
                    score = matcher.ratio()
                    if score >= 0.86 and (best is None or score > best[0]):
                        best = (score, size, key)
                if best:
                    break
            if best:
                _, size, key = best
                raw = " ".join(originals[i:i + size])
                self.record(info, self.index[key], raw)
                info.corrections[raw] = key
                for j in range(i, i + size):
                    used[j] = True
                i += size
            else:
                i += 1

    def read_seasons(self, question, info):
        text = question.lower()
        consumed = []

        def add_date(y, m, d, span):
            try:
                value = date(int(y), int(m), int(d)).isoformat()
            except ValueError:
                return
            if value not in info.dates:
                info.dates.append(value)
            if int(y) not in info.years:
                info.years.append(int(y))
            consumed.append(span)

        for m in re.finditer(r"\b(\d{4})-(\d{2})-(\d{2})\b", text):
            add_date(m.group(1), m.group(2), m.group(3), m.span())
        for m in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+([a-z]+)\.?,?\s+(\d{4})\b", text):
            if m.group(2) in MONTHS:
                add_date(m.group(3), MONTHS[m.group(2)], m.group(1), m.span())
        for m in re.finditer(r"\b([a-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b", text):
            if m.group(1) in MONTHS:
                add_date(m.group(3), MONTHS[m.group(1)], m.group(2), m.span())

        for m in re.finditer(r"\b(20\d{2})/(\d{2})\b", text):
            label = m.group(0)
            year = self.seasons.get(label)
            if year is None:
                year = int(m.group(1))
            if year not in info.years:
                info.years.append(year)
            consumed.append(m.span())

        range_pattern = r"\b(?:from|between)\s+(20\d{2})\s+(?:to|and|until|-)\s+(20\d{2})\b|\b(20\d{2})\s*[-–]\s*(20\d{2})\b"
        for m in re.finditer(range_pattern, text):
            if any(a <= m.start() < b for a, b in consumed):
                continue
            start, end = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            start, end = int(start), int(end)
            if start <= end and end - start <= 30:
                for year in range(start, end + 1):
                    if year not in info.years:
                        info.years.append(year)
                consumed.append(m.span())

        for m in re.finditer(r"\b(20\d{2})\b", text):
            if any(a <= m.start() < b for a, b in consumed):
                continue
            year = int(m.group(1))
            if year not in info.years:
                info.years.append(year)

    def expand(self, question, info=None):
        """Add the spellings used in the match text to the question."""
        info = info or self.resolve(question)
        extra = []
        for p in info.players:
            extra.append(p["source_name"])
        for group in info.team_filters:
            extra.extend(group)
        for year in info.years:
            labels = [label for label, y in self.seasons.items() if y == year]
            extra.extend(labels)
        for venue in info.venues:
            extra.append(venue)
        if not extra:
            return question
        return question + " " + " ".join(dict.fromkeys(extra))
