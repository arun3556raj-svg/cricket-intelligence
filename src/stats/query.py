import re
from dataclasses import replace

from src.aliases import canonical_team
from src.data.build_database import connect
from src.entities import normalize

BATTING = {
    "runs": ("SUM(d.batter_runs)", "runs"),
    "sixes": ("SUM(d.is_six)", "sixes"),
    "fours": ("SUM(d.is_four)", "fours"),
    "boundaries": ("SUM(d.is_four + d.is_six)", "boundaries"),
}
BOWLING = {
    "wickets": ("SUM(d.wickets)", "wickets"),
    "dots": ("SUM(d.is_dot)", "dot balls"),
}


def placeholders(values):
    return ",".join("?" for _ in values)


def detect_metric(question):
    q = normalize(question)
    if re.search(r"\b(dot balls?|dots|scoreless)\b", q):
        return "dots"
    if re.search(r"\b(wickets?|wicket taker|bowler|bowling)\b", q):
        return "wickets"
    if re.search(r"\b(sixes|six|maximums?)\b", q):
        return "sixes"
    if re.search(r"\bfours?\b", q):
        return "fours"
    if re.search(r"\bboundaries\b", q):
        return "boundaries"
    if re.search(r"\b(highest|biggest|best) (team |innings |team innings )?(total|score|innings)\b", q) or re.search(
        r"\bhighest (team )?innings\b", q
    ):
        return "highest_total"
    if re.search(r"\b(wins?|won|victories|win)\b", q):
        return "wins"
    if re.search(r"\bhow many (ipl )?(matches|games)\b|\bnumber of (ipl )?(matches|games)\b", q):
        return "matches"
    if re.search(r"\b(runs?|scored|scorer|batter|batting|orange cap)\b", q):
        return "runs"
    if re.search(r"\b(matches|games|appearances)\b", q):
        return "matches"
    return None


class StatsEngine:
    def __init__(self, resolver, db_path=None):
        self.resolver = resolver
        self.db_path = db_path

    def query(self, sql, params=()):
        conn = connect(self.db_path)
        try:
            return [dict(r) for r in conn.execute(sql, list(params))]
        finally:
            conn.close()

    def filters(self, info):
        where = []
        params = []
        if info.years:
            where.append(f"m.year IN ({placeholders(info.years)})")
            params.extend(info.years)
        if info.dates:
            where.append(f"m.date IN ({placeholders(info.dates)})")
            params.extend(info.dates)
        if info.venues:
            where.append(f"m.venue IN ({placeholders(info.venues)})")
            params.extend(info.venues)
        for group in info.team_filters:
            p = placeholders(group)
            where.append(f"(m.team1 IN ({p}) OR m.team2 IN ({p}))")
            params.extend(group + group)
        return where, params

    @staticmethod
    def clause(where):
        return " AND ".join(where) if where else "1=1"

    def scope(self, info, include_team=True):
        parts = []
        if info.years:
            years = sorted(info.years)
            if len(years) > 2 and years == list(range(years[0], years[-1] + 1)):
                parts.append(f"from IPL {years[0]} to {years[-1]}")
            else:
                parts.append("in IPL " + " and ".join(str(y) for y in years))
        else:
            parts.append("across the IPL seasons in my data")
        if info.venues:
            parts.append("at " + " and ".join(info.venues))
        if len(info.teams) == 2:
            parts.append(f"in matches between {info.teams[0]} and {info.teams[1]}")
        elif len(info.teams) == 1 and include_team:
            parts.append(f"in matches involving {info.teams[0]}")
        return " ".join(parts)

    def missing(self, reason):
        return {"status": "not_found", "answer": f"Not found. {reason}", "value": None, "match_ids": []}

    def answer(self, question, info=None, metric=None):
        info = info or self.resolver.resolve(question)
        metric = metric or detect_metric(question)
        unknown = [y for y in info.years if y not in self.resolver.years]
        if unknown:
            return self.missing(f"My data has no IPL matches for {', '.join(map(str, unknown))}.")
        if info.ambiguous:
            names = []
            for item in info.ambiguous:
                options = ", ".join(dict.fromkeys(c["name"] for c in item["candidates"][:8]))
                names.append(f"'{item['text']}' could mean {options}")
            return {
                "status": "clarify",
                "answer": "Which player do you mean? " + "; ".join(names) + ".",
                "value": None, "match_ids": [],
            }
        if metric is None:
            return self.missing("I couldn't tell which statistic to calculate.")

        where, params = self.filters(info)
        if not self.query(f"SELECT 1 FROM matches m WHERE {self.clause(where)} LIMIT 1", params):
            return self.missing("No matches in my data fit this question.")

        for p in info.players:
            rows = self.query(
                f"SELECT 1 FROM match_players mp JOIN matches m ON m.match_id=mp.match_id "
                f"WHERE mp.player_id=? AND {self.clause(where)} LIMIT 1",
                [p["id"]] + params,
            )
            if not rows:
                return self.missing(f"I found no matches for {p['name']} {self.scope(info)}.")

        if len(info.players) >= 2 and metric in {**BATTING, **BOWLING}:
            results = []
            for p in info.players:
                single = replace(info, players=[p])
                results.append((p, self.player_metric(single, metric)))
            values = [(p, r["value"]) for p, r in results]
            if any(v is None for _, v in values):
                return self.missing("I don't have that statistic for every player in the comparison.")
            unit = {**BATTING, **BOWLING}[metric][1]
            text = "; ".join(f"{p['name']}: {v} {unit}" for p, v in values)
            best = max(v for _, v in values)
            leaders = [p["name"] for p, v in values if v == best]
            ending = f"{leaders[0]} had more." if len(leaders) == 1 and len(values) == 2 else (
                f"{leaders[0]} had the most." if len(leaders) == 1 else "They are tied."
            )
            ids = list(dict.fromkeys(i for _, r in results for i in r["match_ids"]))
            return {
                "status": "answered",
                "answer": f"{text}, {self.scope(info)}. {ending}",
                "value": {p["name"]: v for p, v in values},
                "match_ids": ids[:5],
            }

        if metric in ("matches", "wins", "highest_total"):
            return self.match_metric(question, info, metric)
        if metric not in {**BATTING, **BOWLING}:
            return self.missing("I don't support that statistic.")

        q = normalize(question)
        leader = bool(re.search(
            r"\b(who|which player|top scorer|top wicket taker|leading|most|highest number)\b", q
        ))
        if info.players or not leader:
            return self.player_metric(info, metric)
        return self.leader(info, metric)

    def delivery_filters(self, info, metric, player=None):
        where, params = self.filters(info)
        where.append("d.super_over=0")
        bowling = metric in BOWLING
        column = "d.bowler_id" if bowling else "d.batter_id"
        team_column = "d.bowling_team" if bowling else "d.batting_team"
        if player:
            where.append(f"{column}=?")
            params.append(player["id"])
        return where, params, column, team_column

    def player_team_filter(self, info, player, team_column, where, params):
        # If one team is named, count the player's work for that team when the
        # player played for it, otherwise count work against that opponent.
        if not info.teams:
            return
        group = info.team_filters[0]
        if player is None:
            where.append(f"{team_column} IN ({placeholders(group)})")
            params.extend(group)
            return
        if len(info.teams) == 2:
            # Both teams already restrict the matches.
            return
        rows = self.query(
            f"SELECT 1 FROM match_players WHERE player_id=? AND team IN ({placeholders(group)}) LIMIT 1",
            [player["id"]] + group,
        )
        if rows:
            where.append(f"{team_column} IN ({placeholders(group)})")
        else:
            other = "d.batting_team" if team_column == "d.bowling_team" else "d.bowling_team"
            where.append(f"{other} IN ({placeholders(group)})")
        params.extend(group)

    def player_metric(self, info, metric):
        expression, unit = {**BATTING, **BOWLING}[metric]
        player = info.players[0] if info.players else None
        where, params, column, team_column = self.delivery_filters(info, metric, player)
        self.player_team_filter(info, player, team_column, where, params)
        sql = (
            f"SELECT d.match_id, {expression} AS value FROM deliveries d "
            f"JOIN matches m ON m.match_id=d.match_id WHERE {self.clause(where)} "
            f"GROUP BY d.match_id ORDER BY value DESC, d.match_id"
        )
        rows = self.query(sql, params)
        if not rows:
            subject = player["name"] if player else "this question"
            return self.missing(f"I found no deliveries for {subject} {self.scope(info)}.")
        value = int(sum(r["value"] or 0 for r in rows))
        scope = self.scope(info)
        if player:
            if metric == "runs":
                text = f"{player['name']} scored {value} runs {scope}."
            elif metric in ("sixes", "fours", "boundaries"):
                text = f"{player['name']} hit {value} {unit} {scope}."
            elif metric == "wickets":
                text = f"{player['name']} took {value} wickets {scope}."
            else:
                text = f"{player['name']} bowled {value} dot balls {scope}."
        else:
            if metric in BOWLING:
                text = f"There were {value} {unit} {scope}."
            else:
                text = f"Batters {'scored' if metric == 'runs' else 'hit'} {value} {unit} {scope}."
        return {
            "status": "answered", "answer": text, "value": value,
            "match_ids": [r["match_id"] for r in rows[:5]],
            "match_count": len(rows),
        }

    def leader(self, info, metric):
        expression, unit = {**BATTING, **BOWLING}[metric]
        where, params, column, team_column = self.delivery_filters(info, metric)
        self.player_team_filter(info, None, team_column, where, params)
        rows = self.query(
            f"SELECT {column} AS player_id, p.display_name AS name, {expression} AS value "
            f"FROM deliveries d JOIN matches m ON m.match_id=d.match_id "
            f"JOIN players p ON p.player_id={column} "
            f"WHERE {self.clause(where)} GROUP BY {column} ORDER BY value DESC, name",
            params,
        )
        if not rows:
            return self.missing("No deliveries fit this question.")
        best = int(rows[0]["value"] or 0)
        leaders = [r for r in rows if int(r["value"] or 0) == best]
        names = [r["name"] for r in leaders]
        ids = []
        for r in leaders:
            w, p, _, _ = self.delivery_filters(info, metric, {"id": r["player_id"]})
            self.player_team_filter(info, None, team_column, w, p)
            found = self.query(
                f"SELECT d.match_id, {expression} AS value FROM deliveries d "
                f"JOIN matches m ON m.match_id=d.match_id WHERE {self.clause(w)} "
                f"GROUP BY d.match_id ORDER BY value DESC, d.match_id LIMIT 5", p,
            )
            ids.extend(x["match_id"] for x in found)
        return {
            "status": "answered",
            "answer": f"{' and '.join(names)} {'have' if len(names) > 1 else 'has'} the most {unit} "
                      f"{self.scope(info)}, with {best}{' each' if len(names) > 1 else ''}.",
            "value": {"leaders": names, "amount": best},
            "match_ids": list(dict.fromkeys(ids))[:5],
        }

    def match_metric(self, question, info, metric):
        where, params = self.filters(info)
        scope = self.scope(info)
        if metric == "matches":
            join = ""
            if info.players:
                for n, p in enumerate(info.players):
                    where.append(
                        "EXISTS (SELECT 1 FROM match_players mp WHERE mp.match_id=m.match_id AND mp.player_id=?)"
                    )
                    params.append(p["id"])
            rows = self.query(
                f"SELECT m.match_id FROM matches m {join} WHERE {self.clause(where)} ORDER BY m.date",
                params,
            )
            subject = ""
            if info.players:
                subject = " and ".join(p["name"] for p in info.players) + " played in "
                text = f"{subject}{len(rows)} matches {scope}."
            else:
                text = f"There are {len(rows)} matches {scope}."
            return {"status": "answered", "answer": text, "value": len(rows),
                    "match_ids": [r["match_id"] for r in rows[-5:]]}

        if metric == "wins":
            rows = self.query(
                f"SELECT m.match_id, m.winner FROM matches m WHERE {self.clause(where)} "
                f"AND m.winner IS NOT NULL ORDER BY m.date", params,
            )
            if len(info.teams) == 1:
                group = info.team_filters[0]
                won = [r for r in rows if r["winner"] in group]
                return {
                    "status": "answered",
                    "answer": f"{info.teams[0]} won {len(won)} matches {self.scope(info, include_team=False)}.",
                    "value": len(won),
                    "match_ids": [r["match_id"] for r in won[-5:]],
                }
            counts = {}
            for r in rows:
                name = canonical_team(r["winner"])
                counts.setdefault(name, []).append(r["match_id"])
            if not counts:
                return self.missing("No winning team is recorded for these matches.")
            if len(info.teams) == 2:
                text = "; ".join(f"{t}: {len(counts.get(canonical_team(t), []))} wins" for t in info.teams)
                return {
                    "status": "answered", "answer": f"{text}, {scope}.",
                    "value": {t: len(counts.get(canonical_team(t), [])) for t in info.teams},
                    "match_ids": [r["match_id"] for r in rows[-5:]],
                }
            best = max(len(v) for v in counts.values())
            leaders = sorted(t for t, v in counts.items() if len(v) == best)
            return {
                "status": "answered",
                "answer": f"{' and '.join(leaders)} won the most matches {scope}, with {best} wins.",
                "value": {"leaders": leaders, "amount": best},
                "match_ids": counts[leaders[0]][-5:],
            }

        where.append("i.super_over=0")
        if len(info.teams) == 1:
            group = info.team_filters[0]
            where.append(f"i.team IN ({placeholders(group)})")
            params.extend(group)
        rows = self.query(
            f"SELECT i.match_id, i.team, i.runs, m.year FROM innings i "
            f"JOIN matches m ON m.match_id=i.match_id WHERE {self.clause(where)} "
            f"ORDER BY i.runs DESC, m.date", params,
        )
        if not rows:
            return self.missing("No innings fit this question.")
        best = rows[0]["runs"]
        top = [r for r in rows if r["runs"] == best]
        text = "; ".join(f"{r['team']} scored {r['runs']} in IPL {r['year']}" for r in top)
        return {
            "status": "answered",
            "answer": f"The highest innings total {self.scope(info, include_team=False)}: {text}.",
            "value": best,
            "match_ids": [r["match_id"] for r in top],
        }
