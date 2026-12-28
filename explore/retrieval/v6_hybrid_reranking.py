import gc
import json
import re
import math
import torch
from nltk.stem import PorterStemmer
from sentence_transformers import SentenceTransformer, CrossEncoder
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
question_text = "What were Chennai Super Kings's four and six counts versus Mumbai Indians at Wankhede Stadium, Mumbai in IPL 2012 on 6 May 2012?"

question = tokenizer(question_text)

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

# Save BM25 ranking

bm25_ranking = []

for score, index in pairs:
    bm25_ranking.append(index)

# Dense retrieval

# 1. Load embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# 2. Load previously saved corpus embeddings
corpus_embeddings = torch.load(
    (ROOT / "data/processed/corpus_embeddings.pt"),
    map_location="cpu"
)

# 3. Convert the question into an embedding
query_embedding = model.encode(
    question_text,
    convert_to_tensor=True
)

# 4. Calculate cosine similarity
dense_similarities = torch.nn.functional.cosine_similarity(
    corpus_embeddings,
    query_embedding.unsqueeze(0),
    dim=1
)

# 5. Rank chunks by dense similarity
dense_indices = torch.argsort(
    dense_similarities,
    descending=True
)

dense_ranking = []

for index in dense_indices:
    dense_ranking.append(index.item())

print("Dense ranking prepared:", len(dense_ranking))


# Release memory used by dense retrieval

del model
del corpus_embeddings
del query_embedding
del dense_similarities
del dense_indices

gc.collect()

# 6. Combine rankings using RRF

rrf_k = 60

rrf_scores = [0.0] * len(chunks)

# Add BM25 ranking contributions
for rank in range(len(bm25_ranking)):

    index = bm25_ranking[rank]

    rrf_scores[index] += 1 / (rrf_k + rank + 1)


# Add dense ranking contributions
for rank in range(len(dense_ranking)):

    index = dense_ranking[rank]

    rrf_scores[index] += 1 / (rrf_k + rank + 1)


# Rank chunks using combined RRF scores

rrf_pairs = []

for index in range(len(chunks)):

    rrf_pairs.append((rrf_scores[index], index))

rrf_pairs.sort(reverse=True)


# Load Cross-Encoder model

# Load lightweight Cross-Encoder

torch.set_num_threads(2)

reranker = CrossEncoder(
    "cross-encoder/ms-marco-TinyBERT-L2-v2",
    device="cpu",
    max_length=256
)

print("Lightweight Cross-Encoder loaded.")

# Prepare top 10 candidates for reranking

candidate_pairs = []
candidate_indices = []

for position in range(10):

    score, index = rrf_pairs[position]

    candidate_pairs.append(
        (question_text, chunks[index]["text"])
    )

    candidate_indices.append(index)

print("Candidate pairs prepared:", len(candidate_pairs))

# Score candidate pairs using Cross-Encoder

reranker_scores = reranker.predict(
    candidate_pairs,
    batch_size=2,
    show_progress_bar=True
)

# Store scores with their original chunk indices

reranked_pairs = []

for i in range(len(candidate_pairs)):

    index = candidate_indices[i]
    score = float(reranker_scores[i])

    reranked_pairs.append((score, index))


# Sort by relevance score

reranked_pairs.sort(reverse=True)


# Display reranked results

print("\nReranked results:")

for position in range(len(reranked_pairs)):

    score, index = reranked_pairs[position]

    print(
        position + 1,
        round(score, 4),
        chunks[index]["chunk_id"]
    )


# Find gold chunk's position after reranking

reranked_gold_rank = None

for position in range(len(reranked_pairs)):

    score, index = reranked_pairs[position]

    if chunks[index]["chunk_id"] == "548355_innings_1":

        reranked_gold_rank = position + 1
        break

print("Reranked gold rank:", reranked_gold_rank)


# Print hybrid top 5

print("\nHybrid retrieval results:")

for position in range(5):

    score, index = rrf_pairs[position]

    print(
        position + 1,
        round(score, 6),
        chunks[index]["chunk_id"]
    )


# Find gold chunk rank

hybrid_gold_rank = None

for position in range(len(rrf_pairs)):

    score, index = rrf_pairs[position]

    if chunks[index]["chunk_id"] == "548355_innings_1":

        hybrid_gold_rank = position + 1

        break

print("Hybrid gold rank:", hybrid_gold_rank)


for score, i in pairs[:5]:
    matched = [w for w in set(question) if w in all_counts[i]]
    print(round(score, 2), chunks[i]["chunk_id"], matched)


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
