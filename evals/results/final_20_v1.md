# Final test on 20 new questions

I saved these 20 questions in a commit before running them. I ran every version once and kept the system unchanged.
The answer column checks the answer copied from match text, without Groq.

| Version | Method | Top-1 | Top-5 | MRR | Natural top-1 | Typo top-1 | Correct lookup answers |
|---|---|---:|---:|---:|---:|---:|---:|
| v1 | IDF keyword search | 7/12 | 11/12 | 0.736 | 5/9 | 2/3 | 8/12 |
| v2 | BM25 | 7/12 | 11/12 | 0.708 | 6/9 | 1/3 | 8/12 |
| v3 | BM25 with stemming | 6/12 | 11/12 | 0.662 | 5/9 | 1/3 | 8/12 |
| v4 | Dense embeddings | 2/12 | 6/12 | 0.306 | 2/9 | 0/3 | 3/12 |
| v5 | Hybrid BM25 and embeddings | 5/12 | 11/12 | 0.614 | 4/9 | 1/3 | 7/12 |
| v6 | Hybrid with reranking | 9/12 | 11/12 | 0.799 | 7/9 | 2/3 | 9/12 |
| v7 | Filtered hybrid with reranking | 9/12 | 12/12 | 0.875 | 6/9 | 3/3 | 9/12 |
| v8 | Filtered search with generated answer | 9/12 | 12/12 | 0.875 | 6/9 | 3/3 | 9/12 |
| v9 | Cricket query expansion | 9/12 | 12/12 | 0.875 | 6/9 | 3/3 | 9/12 |
| v10 | Evidence check and query rewrite | 9/12 | 12/12 | 0.875 | 6/9 | 3/3 | 9/12 |

## Chatbot with automatic routing

| Questions | Correct |
|---|---:|
| Match lookup | 9/12 |
| Statistics | 4/4 |
| Should return not found | 4/4 |
| All | 17/20 |
