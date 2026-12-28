import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from functools import lru_cache

import numpy as np

from src.aliases import TEAM_SHORT_NAMES
from src.config import CHUNKS_PATH, PROCESSED_DIR
from src.data.build_database import connect
from src.entities import EntityResolver, normalize

DENSE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
RERANK_MODEL = "cross-encoder/ms-marco-TinyBERT-L2-v2"
EMBEDDINGS_PATH = PROCESSED_DIR / "corpus_embeddings.pt"
EMBEDDINGS_META = PROCESSED_DIR / "corpus_embeddings.json"

STOPWORDS = set("""
a an the in on at of to and or is was were what who which how did do does
for from by with this that it as be me can you tell please
""".split())

EXPANSIONS = {
    "maximum": "six",
    "maximums": "six",
    "boundaries": "fours sixes",
    "boundary": "fours sixes",
    "rope": "fours sixes",
    "scoreless": "dot balls",
    "award": "player of the match",
    "standout": "player of the match",
    "umpired": "umpires",
    "referee": "match referee",
    "officials": "umpires match referee",
    "winner": "won",
    "beat": "won",
    "defeated": "won",
    "first six": "powerplay",
    "opening overs": "powerplay",
    "top run getter": "top scored",
    "biggest score": "top scored",
    "wicket haul": "top wicket taker",
    "came out on top": "won",
    "finish": "won",
}

SUMMARY_PATTERN = re.compile(
    r"\b(toss|umpires?|umpired|referee|officials|player of the match|man of the match|"
    r"match award|standout|who won|who came out on top|result|finish(?:ed)?|winner|"
    r"decided to bowl|chose to bowl|decided to bat|chose to bat|chase down)\b",
    re.I,
)
INNINGS_PATTERN = re.compile(
    r"\b(powerplay|first six|first 6|six overs|fours?|sixes|maximums?|boundaries|"
    r"boundary|dot balls?|scoreless|extras|wides|byes|top scorer|top scored|"
    r"top run getter|biggest score|wickets?|wicket taker|bowling|led the batting|"
    r"damage with the ball|after six overs|scored the most|leading wicket taker|"
    r"bowled the best|best bowling|no runs at all|deliveries went for no runs)\b",
    re.I,
)


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


@lru_cache(maxsize=1)
def get_stemmer():
    from nltk.stem import PorterStemmer
    return PorterStemmer()


@lru_cache(maxsize=50000)
def stem(word):
    return get_stemmer().stem(word)


def rank(scores, candidates=None):
    if candidates is None:
        candidates = range(len(scores))
    return sorted(candidates, key=lambda i: (-float(scores[i]), i))


def expand_cricket(question):
    text = normalize(question)
    extra = []
    for phrase, replacement in EXPANSIONS.items():
        if re.search(r"\b" + re.escape(phrase) + r"\b", text):
            extra.append(replacement)
    return question + (" " + " ".join(dict.fromkeys(extra)) if extra else "")


def wanted_kind(question):
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", question.strip()) if s.strip()]
    if len(sentences) > 1:
        last = wanted_kind(sentences[-1])
        if last:
            return last
    text = normalize(question)
    if re.search(r"\bhow many runs did\b.*\b(make|score|get)\b", text):
        return "innings"
    if re.search(r"\bwhat did\b.*\bscore\b|\bhow many did\b", text):
        return "innings"
    summary = bool(SUMMARY_PATTERN.search(text))
    innings = bool(INNINGS_PATTERN.search(text))
    if summary and not innings:
        return "summary"
    if innings and not summary:
        return "innings"
    return None


class LexicalIndex:
    def __init__(self, chunks, mode="bm25", stemming=False):
        self.mode = mode
        self.stemming = stemming
        self.postings = defaultdict(list)
        self.lengths = []
        for i, chunk in enumerate(chunks):
            words = self.tokenize(chunk["text"])
            self.lengths.append(len(words))
            for word, count in Counter(words).items():
                self.postings[word].append((i, count))
        self.n = len(chunks)
        self.avg = sum(self.lengths) / max(self.n, 1)
        self.idf = {}
        for word, posting in self.postings.items():
            df = len(posting)
            if mode == "idf":
                self.idf[word] = math.log(self.n / df)
            else:
                self.idf[word] = math.log(1 + (self.n - df + 0.5) / (df + 0.5))

    def tokenize(self, text):
        words = tokenize(text)
        if self.stemming:
            return [stem(w) for w in words]
        return words

    def scores(self, question):
        scores = np.zeros(self.n, dtype=np.float32)
        k1, b = 1.5, 0.75
        for word in self.tokenize(question):
            for i, tf in self.postings.get(word, []):
                if self.mode == "idf":
                    scores[i] += self.idf[word]
                else:
                    norm = tf + k1 * (1 - b + b * self.lengths[i] / self.avg)
                    scores[i] += self.idf[word] * tf * (k1 + 1) / norm
        return scores


class SearchEngine:
    def __init__(self, chunks=None):
        self.chunks = chunks if chunks is not None else read_jsonl(CHUNKS_PATH)
        self.by_id = {c["chunk_id"]: i for i, c in enumerate(self.chunks)}
        self.match_chunks = defaultdict(list)
        for i, c in enumerate(self.chunks):
            self.match_chunks[c["match_id"]].append(i)
        self._lexical = {}
        self._resolver = None
        self._model = None
        self._embeddings = None
        self._reranker = None
        self._matches = None
        self._match_players = None

    @property
    def resolver(self):
        if self._resolver is None:
            self._resolver = EntityResolver()
        return self._resolver

    def lexical(self, mode="bm25", stemming=False):
        key = (mode, stemming)
        if key not in self._lexical:
            self._lexical[key] = LexicalIndex(self.chunks, mode, stemming)
        return self._lexical[key]

    def load_metadata(self):
        if self._matches is None:
            conn = connect()
            try:
                self._matches = {r["match_id"]: dict(r) for r in conn.execute("SELECT * FROM matches")}
                players = defaultdict(set)
                for r in conn.execute("SELECT match_id, player_id FROM match_players"):
                    players[r["match_id"]].add(r["player_id"])
                self._match_players = players
            finally:
                conn.close()

    def load_dense(self):
        if self._embeddings is not None:
            return
        import torch
        from sentence_transformers import SentenceTransformer

        torch.set_num_threads(2)
        self._model = SentenceTransformer(DENSE_MODEL, device="cpu")
        expected = {"model": DENSE_MODEL, "chunks_sha256": file_hash(CHUNKS_PATH)}
        saved = None
        if EMBEDDINGS_META.exists():
            saved = json.loads(EMBEDDINGS_META.read_text(encoding="utf-8"))
        if EMBEDDINGS_PATH.exists() and saved == expected:
            embeddings = torch.load(EMBEDDINGS_PATH, map_location="cpu", weights_only=True).numpy()
        else:
            embeddings = self._model.encode(
                [c["text"] for c in self.chunks], batch_size=32,
                convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False,
            )
            torch.save(torch.from_numpy(np.asarray(embeddings, dtype=np.float32)), EMBEDDINGS_PATH)
            EMBEDDINGS_META.write_text(json.dumps(expected, indent=2) + "\n", encoding="utf-8")
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        self._embeddings = embeddings / np.maximum(norms, 1e-12)

    def dense_scores(self, question):
        self.load_dense()
        query = self._model.encode(question, convert_to_numpy=True, normalize_embeddings=True,
                                   show_progress_bar=False)
        return self._embeddings @ query

    def load_reranker(self):
        if self._reranker is None:
            import torch
            from sentence_transformers import CrossEncoder
            torch.set_num_threads(2)
            self._reranker = CrossEncoder(RERANK_MODEL, device="cpu", max_length=256)
        return self._reranker

    def hybrid(self, question, candidates=None):
        bm25 = self.lexical("bm25", True).scores(question)
        dense = self.dense_scores(question)
        lexical_rank = [i for i in rank(bm25, candidates) if bm25[i] > 0][:50]
        dense_rank = rank(dense, candidates)[:50]
        fused = defaultdict(float)
        for ranking in (lexical_rank, dense_rank):
            for position, i in enumerate(ranking, start=1):
                fused[i] += 1 / (60 + position)
        return sorted(fused, key=lambda i: (-fused[i], i))

    def rerank(self, question, ranking, limit=10):
        head = ranking[:limit]
        if not head:
            return ranking
        model = self.load_reranker()
        scores = model.predict(
            [(question, self.chunks[i]["text"]) for i in head],
            batch_size=8, show_progress_bar=False,
        )
        order = sorted(range(len(head)), key=lambda j: (-float(scores[j]), j))
        return [head[j] for j in order] + ranking[limit:]

    def filter_matches(self, info, use_players=True):
        self.load_metadata()
        result = []
        for match_id, m in self._matches.items():
            if info.years and m["year"] not in info.years:
                continue
            if info.dates and m["date"] not in info.dates:
                continue
            if any(m["team1"] not in group and m["team2"] not in group for group in info.team_filters):
                continue
            if info.venues and m["venue"] not in info.venues:
                continue
            if use_players and any(p["id"] not in self._match_players[match_id] for p in info.players):
                continue
            result.append(match_id)
        return result

    def filtered(self, question, expand=False):
        info = self.resolver.resolve(question)
        matches = self.filter_matches(info)
        if not matches and info.players:
            matches = self.filter_matches(info, use_players=False)
        candidates = [i for m in matches for i in self.match_chunks.get(m, [])]
        kind = wanted_kind(question)
        if kind == "summary":
            selected = [i for i in candidates if self.chunks[i]["kind"] == "summary"]
        elif kind == "innings":
            selected = [i for i in candidates if self.chunks[i]["kind"].startswith("innings_")]
        else:
            selected = candidates
        if selected:
            candidates = selected
        if not candidates:
            return []
        expanded = self.resolver.expand(question, info)
        if expand:
            expanded = expand_cricket(expanded)
        ranking = self.hybrid(expanded, candidates)

        # Prefer the innings of the team whose performance the question asks about.
        if kind == "innings" and info.teams:
            target = self.target_batting_team(question, info)
            if target:
                def matches_team(i):
                    body = self.innings_body(self.chunks[i])
                    return any(body.startswith(t + " ") for t in target)
                preferred = [i for i in ranking if matches_team(i)]
                other = [i for i in ranking if not matches_team(i)]
                if preferred:
                    ranking = preferred + other
        reranked = self.rerank(expand_cricket(question) if expand else question, ranking)
        if kind == "innings" and info.teams:
            target = self.target_batting_team(question, info)
            if target:
                preferred = [
                    i for i in reranked
                    if any(self.innings_body(self.chunks[i]).startswith(t + " ") for t in target)
                ]
                if preferred:
                    chosen = set(preferred)
                    reranked = preferred + [i for i in reranked if i not in chosen]
        return reranked

    def innings_body(self, chunk):
        text = chunk["text"]
        marker = f"IPL {chunk['season']}. "
        parts = text.split(marker, 2)
        return parts[-1]

    def target_batting_team(self, question, info):
        if len(info.teams) == 1:
            return info.team_filters[0]
        text = normalize(question)
        positions = []
        for team, group in zip(info.teams, info.team_filters):
            names = set(group + [team])
            names.update(k for k, v in TEAM_SHORT_NAMES.items() if v == team)
            for name in names:
                n = normalize(name)
                m = re.search(r"\b" + re.escape(n) + r"\b", text)
                if m:
                    positions.append((m.start(), group))
        if not positions:
            return None
        positions.sort(key=lambda x: x[0])

        # Look for the team named next to the action, for example
        # "how many sixes did Kolkata Knight Riders hit".
        candidates = []
        for team, group in zip(info.teams, info.team_filters):
            names = set(group + [team])
            names.update(k for k, v in TEAM_SHORT_NAMES.items() if v == team)
            for name in names:
                n = re.escape(normalize(name))
                patterns = [
                    rf"\bdid {n} (?:hit|score|make|get|receive|post|put|face|finish|end)\b",
                    rf"\b{n} (?:innings|powerplay|first six|score|extras|boundary|boundaries)\b",
                    rf"\bwhile {n} (?:batted|was batting|were batting)\b",
                    rf"\b(?:given|awarded) to {n}\b",
                    rf"\bwhat (?:was|were) {n} on\b",
                    rf"\b(?:for|against) {n}\b",
                ]
                for priority, pattern in enumerate(patterns):
                    m = re.search(pattern, text)
                    if m:
                        candidates.append((priority, m.start(), group))
        if candidates:
            candidates.sort(key=lambda x: (x[0], x[1]))
            priority, start, group = candidates[0]
            # In batting questions, "against" names the other team.
            # Bowling questions describe the innings of the team after "against".
            bowling = re.search(r"\b(wickets?|wicket takers?|bowling|bowled|bowlers?|dot balls?|scoreless|no runs)\b", text)
            if text[start:].startswith("against ") and not bowling and start > positions[0][0]:
                return positions[0][1]
            return group
        return positions[0][1]

    def search(self, question, version="v9", k=5):
        if version in ("v7", "v8", "v9", "v10"):
            from src.question_text import clean_question
            question = clean_question(question, self.resolver)
        if version == "v1":
            scores = self.lexical("idf").scores(question)
            ranking = rank(scores)
        elif version == "v2":
            ranking = rank(self.lexical("bm25").scores(question))
        elif version == "v3":
            ranking = rank(self.lexical("bm25", True).scores(question))
        elif version == "v4":
            ranking = rank(self.dense_scores(question))
        elif version == "v5":
            ranking = self.hybrid(question)
        elif version == "v6":
            ranking = self.rerank(question, self.hybrid(question))
        elif version in ("v7", "v8"):
            ranking = self.filtered(question)
        elif version == "v9":
            ranking = self.filtered(question, expand=True)
        elif version == "v10":
            ranking = self.filtered(question, expand=True)
            if not self.good_evidence(question, ranking):
                rewritten = self.rewrite(question)
                second = self.filtered(rewritten, expand=True)
                ranking = list(dict.fromkeys(second + ranking))
        else:
            raise ValueError(f"Unknown search version: {version}")
        return [self.chunks[i] for i in ranking[:k]]

    def good_evidence(self, question, ranking):
        if not ranking:
            return False
        info = self.resolver.resolve(question)
        chunk = self.chunks[ranking[0]]
        if info.years or info.teams or info.dates or info.venues:
            if chunk["match_id"] not in set(self.filter_matches(info, use_players=False)):
                return False
        kind = wanted_kind(question)
        if kind == "summary" and chunk["kind"] != "summary":
            return False
        if kind == "innings" and not chunk["kind"].startswith("innings_"):
            return False
        return True

    def rewrite(self, question):
        info = self.resolver.resolve(question)
        parts = [self.resolver.expand(question, info)]
        kind = wanted_kind(question)
        if kind == "summary":
            parts.append("won the toss won player of the match")
        elif kind == "innings":
            parts.append("scored hit fours sixes")
        return " ".join(parts)


VERSIONS = {
    "v1": "IDF keyword search",
    "v2": "BM25",
    "v3": "BM25 with stemming",
    "v4": "Dense embeddings",
    "v5": "Hybrid BM25 and embeddings",
    "v6": "Hybrid with reranking",
    "v7": "Filtered hybrid with reranking",
    "v8": "Filtered search with generated answer",
    "v9": "Cricket query expansion",
    "v10": "Evidence check and query rewrite",
}
