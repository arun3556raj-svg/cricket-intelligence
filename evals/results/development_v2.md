# Development results after the fixes

I used these 43 questions to find and fix problems, so these are development results. The first run is saved in [heldout_v1.md](heldout_v1.md).
The answer column checks the answer copied from match text, without Groq.

| Version | Method | Top-1 | Top-5 | MRR | Natural top-1 | Typo top-1 | Correct lookup answers |
|---|---|---:|---:|---:|---:|---:|---:|
| v1 | IDF keyword search | 16/30 | 30/30 | 0.714 | 12/17 | 4/13 | 27/30 |
| v2 | BM25 | 15/30 | 28/30 | 0.673 | 11/17 | 4/13 | 27/30 |
| v3 | BM25 with stemming | 15/30 | 25/30 | 0.652 | 11/17 | 4/13 | 26/30 |
| v4 | Dense embeddings | 4/30 | 14/30 | 0.275 | 2/17 | 2/13 | 7/30 |
| v5 | Hybrid BM25 and embeddings | 14/30 | 28/30 | 0.627 | 11/17 | 3/13 | 16/30 |
| v6 | Hybrid with reranking | 13/30 | 28/30 | 0.654 | 10/17 | 3/13 | 19/30 |
| v7 | Filtered hybrid with reranking | 30/30 | 30/30 | 1.000 | 17/17 | 13/13 | 30/30 |
| v8 | Filtered search with generated answer | 30/30 | 30/30 | 1.000 | 17/17 | 13/13 | 30/30 |
| v9 | Cricket query expansion | 30/30 | 30/30 | 1.000 | 17/17 | 13/13 | 30/30 |
| v10 | Evidence check and query rewrite | 30/30 | 30/30 | 1.000 | 17/17 | 13/13 | 30/30 |

## Chatbot with automatic routing

| Questions | Correct |
|---|---:|
| Match lookup | 30/30 |
| Statistics | 5/5 |
| Should return not found | 8/8 |
| All | 43/43 |
