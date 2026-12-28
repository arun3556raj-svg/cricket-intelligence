import json
import re
from functools import lru_cache

from src.config import CHUNKS_PATH

CRICKET_WORDS = [
    "match", "toss", "sixes", "fours", "wickets", "wicket", "extras",
    "powerplay", "against", "umpires", "umpire", "referee", "boundaries",
    "innings", "bowled", "scored", "score", "deliveries", "player",
]

# Short words are corrected only in a clear context.
CONTEXT_FIXES = [
    (r"\b(the|won|win)\s+tos\b", r"\1 toss"),
    (r"\bsixs\b", "sixes"),
]

KNOWN_WORDS = set(CRICKET_WORDS) | set("""
bowl bowls batting bat bats field fields scores scoring scorer scorers
extra matches matched matcher matching tosses players play plays played playing
bowler bowlers bowling deliver delivered delivery deliverer boundary
four six watched watch catch batch march again played inning innings
referees umpired referee reference refer math scope store sore scoreless
""".split())


@lru_cache(maxsize=1)
def corpus_words():
    # Words already used in my match text are spelled correctly, so leave them alone.
    words = set()
    if CHUNKS_PATH.exists():
        with CHUNKS_PATH.open(encoding="utf-8") as f:
            for line in f:
                words.update(re.findall(r"[a-z]+", json.loads(line)["text"].lower()))
    return words


def one_typo(a, b):
    """Check if two words differ by one missing, extra, changed or swapped letter."""
    if a == b:
        return False
    if len(a) == len(b):
        different = [i for i in range(len(a)) if a[i] != b[i]]
        if len(different) == 1:
            return True
        return (
            len(different) == 2 and different[1] == different[0] + 1
            and a[different[0]] == b[different[1]]
            and a[different[1]] == b[different[0]]
        )
    if abs(len(a) - len(b)) == 1:
        short, long = (a, b) if len(a) < len(b) else (b, a)
        return any(short == long[:i] + long[i + 1:] for i in range(len(long)))
    return False


@lru_cache(maxsize=2048)
def correct_word(word):
    lower = word.lower()
    if lower in KNOWN_WORDS or len(lower) < 4 or lower in corpus_words():
        return word
    found = [candidate for candidate in CRICKET_WORDS if one_typo(lower, candidate)]
    if len(found) != 1:
        return word
    candidate = found[0]
    if candidate[0] != lower[0] and lower[:2] != candidate[:2][::-1]:
        return word
    return candidate


def correct_cricket_words(question):
    for pattern, replacement in CONTEXT_FIXES:
        question = re.sub(pattern, replacement, question, flags=re.I)
    return re.sub(r"[A-Za-z]+", lambda m: correct_word(m.group(0)), question)


def clean_question(question, resolver):
    cleaned = correct_cricket_words(question)
    info = resolver.resolve(cleaned)
    for raw, corrected in info.corrections.items():
        replacement = " ".join(w.capitalize() for w in corrected.split())
        cleaned = re.sub(
            r"(?<!\w)" + re.escape(raw) + r"(?!\w)",
            lambda m: replacement,
            cleaned,
            count=1,
        )
    return cleaned
