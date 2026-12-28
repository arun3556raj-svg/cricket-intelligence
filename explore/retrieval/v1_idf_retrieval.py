import json
import re
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

# 1. Load chunks: one line of chunks.jsonl = one chunk dictionary
chunks = []
with open((ROOT / "data/processed/chunks.jsonl"), "r", encoding="utf-8") as f:
    for line in f:
        chunks.append(json.loads(line))


# 2. Tokenizer: lowercase, keep only letter/digit runs
def tokenizer(data):
    t = re.findall(r"[a-z0-9]+", data.lower())
    return t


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


# 4. Document frequency: how many chunks contain each word
doc_freq = {}
for doc in all_counts:
    for word in doc:
        if word in doc_freq:
            doc_freq[word] += 1
        else:
            doc_freq[word] = 1


# 5. idf: rarer word = more points
n = len(chunks)
idf = {}
for word in doc_freq:
    idf[word] = math.log(n / doc_freq[word])


# 6. Score every chunk for the question
question = tokenizer("What were Chennai Super Kings's four and six counts versus Mumbai Indians at Wankhede Stadium, Mumbai in IPL 2012 on 6 May 2012?")

scores = []
for count in all_counts:
    score = 0
    for word in question:
        if word in count:
            score += idf[word]
    scores.append(score)

print(len(scores))   # expected: 3723
print(scores[0])     # expected: 12.815923770304085


# 7. Ranking: pair each score with its chunk position, sort, take top 5
pairs = []
for i in range(len(scores)):
    pairs.append((scores[i], i))

pairs.sort(reverse=True)

for score, i in pairs[:5]:
    matched = [w for w in set(question) if w in all_counts[i]]
    print(round(score, 2), chunks[i]["chunk_id"], matched)

for rank, (score, i) in enumerate(pairs):
    if chunks[i]["chunk_id"] == "548355_innings_1":
        missed = [w for w in set(question) if w not in all_counts[i]]
        print("gold rank:", rank + 1, round(score, 2), "missed:", missed)