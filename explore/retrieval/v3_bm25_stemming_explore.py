
import json
import re
import math
from nltk.stem import PorterStemmer
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

# 1. Load chunks
chunks = []
with open((ROOT / "data/processed/chunks.jsonl"), "r", encoding="utf-8") as f:
    for line in f:
        chunks.append(json.loads(line))


# 2. Tokenizer: lowercase, extract words, apply stemming
stemmer = PorterStemmer()

def tokenizer(data):
    words = re.findall(r"[a-z0-9]+", data.lower())
    stemmed_words = []

    for word in words:
        stemmed_words.append(stemmer.stem(word))

    return stemmed_words


# 3. Word counts inside each chunk, plus each chunk's length
all_counts = []
lengths = []

for chunk in chunks:
    words = tokenizer(chunk["text"])
    counts = {}

    for word in words:
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1

    all_counts.append(counts)
    lengths.append(len(words))


# 4. Document frequency
doc_freq = {}

for doc in all_counts:
    for word in doc:
        if word in doc_freq:
            doc_freq[word] += 1
        else:
            doc_freq[word] = 1


# 5. BM25 IDF
n = len(chunks)
idf = {}

for word in doc_freq:
    idf[word] = math.log(
        1 + (n - doc_freq[word] + 0.5) / (doc_freq[word] + 0.5)
    )


# 6. BM25 scoring
question = tokenizer(
    "What were Chennai Super Kings's four and six counts versus Mumbai Indians at Wankhede Stadium, Mumbai in IPL 2012 on 6 May 2012?"
)

k1 = 1.5
b = 0.75

avg_length = sum(lengths) / len(lengths)

scores = []

for i, count in enumerate(all_counts):
    score = 0

    for word in question:
        if word in count:
            tf = count[word]

            tf_part = (
                tf * (k1 + 1)
                / (
                    tf + k1 * (
                        1 - b + b * lengths[i] / avg_length
                    )
                )
            )

            score += idf[word] * tf_part

    scores.append(score)


# 7. Ranking
pairs = []

for i in range(len(scores)):
    pairs.append((scores[i], i))

pairs.sort(reverse=True)

for score, i in pairs[:5]:
    matched = [w for w in set(question) if w in all_counts[i]]
    print(round(score, 2), chunks[i]["chunk_id"], matched)

for chunk_id in ["548355_summary", "548355_innings_1"]:
    i = next(
        i for i, chunk in enumerate(chunks)
        if chunk["chunk_id"] == chunk_id
    )

    print(f"\n{chunk_id}")

    for word in sorted(set(question)):
        if word in all_counts[i]:
            print(word, ":", all_counts[i][word])
            

# 8. Find the gold chunk's rank
for rank, (score, i) in enumerate(pairs):
    if chunks[i]["chunk_id"] == "548355_innings_1":
        missed = [w for w in set(question) if w not in all_counts[i]]

        print(
            "gold rank:",
            rank + 1,
            round(score, 2),
            "missed:",
            missed
        )
