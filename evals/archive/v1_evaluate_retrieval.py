import json
import re
import math
from nltk.stem import PorterStemmer
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

# 1. Load evaluation questions

eval_queries = []

with open((ROOT / "data/processed/eval_queries.jsonl"), "r", encoding="utf-8") as f:
    for line in f:
        eval_queries.append(json.loads(line))

print("Evaluation questions loaded:", len(eval_queries))


# 2. Load corpus chunks

chunks = []

with open((ROOT / "data/processed/chunks.jsonl"), "r", encoding="utf-8") as f:
    for line in f:
        chunks.append(json.loads(line))

print("Corpus chunks loaded:", len(chunks))


# 3. Prepare BM25 corpus data

stemmer = PorterStemmer()

def tokenizer(data):
    words = re.findall(r"[a-z0-9]+", data.lower())

    stemmed_words = []

    for word in words:
        stemmed_words.append(stemmer.stem(word))

    return stemmed_words


# Count words in each chunk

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


# Calculate document frequency

doc_freq = {}

for doc in all_counts:

    for word in doc:

        if word in doc_freq:
            doc_freq[word] += 1
        else:
            doc_freq[word] = 1


# Calculate BM25 IDF

n = len(chunks)
idf = {}

for word in doc_freq:

    idf[word] = math.log(
        1 + (n - doc_freq[word] + 0.5) / (doc_freq[word] + 0.5)
    )


# BM25 parameters

k1 = 1.5
b = 0.75

avg_length = sum(lengths) / len(lengths)

print("BM25 corpus preparation complete.")


# 3. Calculate Recall@K

def recall_at_k(ranked_chunk_ids, gold_chunk_id, k):

    for chunk_id in ranked_chunk_ids[:k]:

        if chunk_id == gold_chunk_id:
            return 1

    return 0

# 4. Calculate Reciprocal Rank

def reciprocal_rank(ranked_chunk_ids, gold_chunk_id):

    for position in range(len(ranked_chunk_ids)):

        if ranked_chunk_ids[position] == gold_chunk_id:

            return 1 / (position + 1)

    return 0

# 4. BM25 search function

def bm25_search(question_text):

    question = tokenizer(question_text)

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

    # Rank chunks

    pairs = []

    for i in range(len(scores)):
        pairs.append((scores[i], i))

    pairs.sort(reverse=True)

    # Collect ranked chunk IDs

    ranked_chunk_ids = []

    for score, index in pairs:
        ranked_chunk_ids.append(chunks[index]["chunk_id"])

    return ranked_chunk_ids

# 5. Evaluate BM25 across all questions

recall_5_total = 0
recall_10_total = 0

for query in eval_queries:

    question = query["question"]
    gold_chunk_id = query["gold_chunk_id"]

    ranked_chunk_ids = bm25_search(question)

    recall_5 = recall_at_k(ranked_chunk_ids, gold_chunk_id, 5)
    recall_10 = recall_at_k(ranked_chunk_ids, gold_chunk_id, 10)

    recall_5_total += recall_5
    recall_10_total += recall_10

    print("\nQuestion:", question)
    print("Recall@5:", recall_5)
    print("Recall@10:", recall_10)

    rr = reciprocal_rank(ranked_chunk_ids, gold_chunk_id)
    mrr_total += rr
    print("Reciprocal Rank:", round(rr, 4))

# Calculate overall results

total_questions = len(eval_queries)

print("\nOverall BM25 results")
print("Recall@5:", recall_5_total / total_questions)
print("Recall@10:", recall_10_total / total_questions)

print("MRR:", round(mrr_total / total_questions, 4))