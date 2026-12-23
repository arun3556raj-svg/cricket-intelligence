import json, math, re, glob
from collections import Counter

with open("data/processed/chunks.jsonl", encoding="utf-8") as f:
    chunks = [json.loads(line) for line in f]

path = glob.glob("evals/set_a*v3*")[0]
with open(path, encoding="utf-8") as f:
    questions = [json.loads(line) for line in f]
questions = [q for q in questions if q["difficulty"] == "easy"]

# count the words in every chunk
counts = [Counter(re.findall(r"\w+", c["text"].lower())) for c in chunks]
lengths = [sum(c.values()) for c in counts]
avg_len = sum(lengths) / len(lengths)

doc_freq = Counter()
for c in counts:
    doc_freq.update(c.keys())

k1, b = 1.5, 0.75
hits_1, hits_5 = 0, 0

for q in questions:
    words = re.findall(r"\w+", q["question"].lower())
    scores = []
    for i in range(len(chunks)):
        score = 0
        for w in words:
            tf = counts[i][w]
            if tf > 0:
                idf = math.log(len(chunks) / doc_freq[w])
                score += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * lengths[i] / avg_len))
        scores.append(score)

    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:5]
    top_ids = [chunks[i]["chunk_id"] for i in best]

    if top_ids[0] in q["gold_chunk_ids"]:
        hits_1 += 1
    if any(g in top_ids for g in q["gold_chunk_ids"]):
        hits_5 += 1
    else:
        print("MISS", q["id"], q["field_type"], "wanted", q["gold_chunk_ids"], "got", top_ids)

print("questions:", len(questions))
print("top-1:", hits_1, "| top-5:", hits_5)