# Held-out test results

I ran every version once on new questions and didn't change the system after seeing these results.
The answer column checks the answer copied from match text, without Groq.

| Version | Method | Top-1 | Top-5 | MRR | Natural top-1 | Typo top-1 | Correct lookup answers |
|---|---|---:|---:|---:|---:|---:|---:|
| v1 | IDF keyword search | 16/30 | 30/30 | 0.714 | 12/17 | 4/13 | 14/30 |
| v2 | BM25 | 15/30 | 28/30 | 0.673 | 11/17 | 4/13 | 13/30 |
| v3 | BM25 with stemming | 15/30 | 25/30 | 0.652 | 11/17 | 4/13 | 12/30 |
| v4 | Dense embeddings | 4/30 | 14/30 | 0.275 | 2/17 | 2/13 | 2/30 |
| v5 | Hybrid BM25 and embeddings | 14/30 | 28/30 | 0.627 | 11/17 | 3/13 | 6/30 |
| v6 | Hybrid with reranking | 13/30 | 28/30 | 0.654 | 10/17 | 3/13 | 9/30 |
| v7 | Filtered hybrid with reranking | 22/30 | 30/30 | 0.867 | 13/17 | 9/13 | 15/30 |
| v8 | Filtered search with generated answer | 22/30 | 30/30 | 0.867 | 13/17 | 9/13 | 15/30 |
| v9 | Cricket query expansion | 22/30 | 30/30 | 0.867 | 13/17 | 9/13 | 15/30 |
| v10 | Evidence check and query rewrite | 22/30 | 30/30 | 0.867 | 13/17 | 9/13 | 15/30 |

## Chatbot with automatic routing

| Questions | Correct |
|---|---:|
| Match lookup | 15/30 |
| Statistics | 4/5 |
| Should return not found | 8/8 |
| All | 27/43 |
