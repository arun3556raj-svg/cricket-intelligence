import json
import os
import torch
from sentence_transformers import SentenceTransformer
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


# 1. Load corpus

chunks = []

with open((ROOT / "data/processed/chunks.jsonl"), "r", encoding="utf-8") as f:
    for line in f:
        chunks.append(json.loads(line))

print("Chunks loaded:", len(chunks))


# 2. Load embedding model

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


# 3. Generate or load corpus embeddings

texts = []

for chunk in chunks:
    texts.append(chunk["text"])

embedding_path = ROOT / "data/processed/corpus_embeddings.pt"

if os.path.exists(embedding_path):

    corpus_embeddings = torch.load(
        embedding_path,
        map_location="cpu"
    )

    print("Loaded existing corpus embeddings.")

else:

    corpus_embeddings = model.encode(
        texts,
        convert_to_tensor=True,
        show_progress_bar=True
    )

    corpus_embeddings = corpus_embeddings.cpu()

    torch.save(corpus_embeddings, embedding_path)

    print("Generated and saved corpus embeddings.")

print("Corpus embedding shape:", corpus_embeddings.shape)


# 4. Generate query embedding

question = "What were Chennai Super Kings's four and six counts versus Mumbai Indians at Wankhede Stadium, Mumbai in IPL 2012 on 6 May 2012?"

query_embedding = model.encode(
    question,
    convert_to_tensor=True
)


# 5. Calculate cosine similarity

similarities = torch.nn.functional.cosine_similarity(
    corpus_embeddings,
    query_embedding.unsqueeze(0),
    dim=1
)


# 6. Rank chunks by similarity

ranked_indices = torch.argsort(similarities, descending=True)

for position in range(5):

    index = ranked_indices[position].item()

    score = similarities[index].item()

    print(
        position + 1,
        round(score, 4),
        chunks[index]["chunk_id"]
    )


# 7. Find the gold chunk's rank

gold_rank = None

for position in range(len(ranked_indices)):

    index = ranked_indices[position].item()

    if chunks[index]["chunk_id"] == "548355_innings_1":

        gold_rank = position + 1

        break

print("Gold chunk rank:", gold_rank)


# 6. Compare summary and innings chunks

for i in range(len(chunks)):

    chunk_id = chunks[i]["chunk_id"]

    if chunk_id == "548355_summary" or chunk_id == "548355_innings_1":

        print("\nChunk:", chunk_id)
        print("Similarity:", round(similarities[i].item(), 4))
        print("Content:", chunks[i]["text"])


# Diagnostic: Test a focused query

focused_question = "In the IPL 2012 match between Chennai Super Kings and Mumbai Indians at Wankhede Stadium on 6 May 2012, how many fours and sixes did Chennai Super Kings hit?"
focused_embedding = model.encode(
    focused_question,
    convert_to_tensor=True
)

focused_similarities = torch.nn.functional.cosine_similarity(
    corpus_embeddings,
    focused_embedding.unsqueeze(0),
    dim=1
)

for i in range(len(chunks)):

    if chunks[i]["chunk_id"] == "548355_summary" or chunks[i]["chunk_id"] == "548355_innings_1":

        print(
            chunks[i]["chunk_id"],
            round(focused_similarities[i].item(), 4)
        )

# Diagnostic: Rank focused query results

focused_ranking = torch.argsort(
    focused_similarities,
    descending=True
)

# Print top 5 results

for position in range(5):

    index = focused_ranking[position].item()

    score = focused_similarities[index].item()

    print(
        position + 1,
        round(score, 4),
        chunks[index]["chunk_id"]
    )


# Find gold chunk rank

# Inspect top 5 focused results

for position in range(5):

    index = focused_ranking[position].item()

    print("\nRank:", position + 1)
    print("Score:", round(focused_similarities[index].item(), 4))
    print("ID:", chunks[index]["chunk_id"])
    print("Text:", chunks[index]["text"])