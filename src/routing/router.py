import re

from src.entities import normalize

LOOKUP_PATTERNS = [
    r"\btoss\b", r"\bumpire", r"\brefer", r"\bofficials\b",
    r"\bplayer of the match\b", r"\bman of the match\b",
    r"\bmatch award\b", r"\bstandout\b", r"\bwho got the award\b",
    r"\bwho won\b", r"\bresult\b", r"\bwho came out on top\b",
    r"\bby what margin\b", r"\bfinish\b",
]

AGGREGATE_PATTERNS = [
    r"\bhow many\b", r"\bhow much\b", r"\bmost\b", r"\bhighest\b",
    r"\btotal\b", r"\boverall\b", r"\ball time\b", r"\bcareer\b",
    r"\bhistory\b", r"\bcompare\b", r"\bnumber of\b",
    r"\btop scorer\b", r"\btop wicket taker\b", r"\bwho scored more\b",
    r"\bwho took more\b", r"\bleading\b", r"\brecord\b",
]


def rule_route(question, info):
    q = normalize(question)
    if info.dates:
        return "lookup"
    if any(re.search(p, q) for p in LOOKUP_PATTERNS):
        # "Which team won the most matches" is a statistics question.
        if not re.search(r"\bmost\b", q):
            return "lookup"
    if re.search(r"\b(featuring|in the match|that match|that game)\b", q):
        return "lookup"
    if len(info.teams) >= 2 and not re.search(
        r"\b(total|overall|all time|history|career|how many matches|how many games|most|highest)\b", q
    ):
        return "lookup"
    if re.search(r"\b(powerplay|first six overs)\b", q):
        return "lookup"
    if any(re.search(p, q) for p in AGGREGATE_PATTERNS):
        return "stats"
    if info.players and re.search(r"\b(runs|sixes|fours|wickets|stats|statistics)\b", q):
        return "stats"
    return "lookup"


def split_mixed(question):
    """Split a question that asks for both a statistic and a match detail."""
    parts = re.split(r"\s*(?:\?|;|\band also\b|\balso,)\s*", question.strip(), flags=re.I)
    parts = [p.strip() for p in parts if p and p.strip()]
    if len(parts) < 2:
        parts = re.split(r",?\s+and\s+(?=(?:who|what|when|which|how)\b)", question.strip(), flags=re.I)
    return [p for p in parts if p.strip()]
