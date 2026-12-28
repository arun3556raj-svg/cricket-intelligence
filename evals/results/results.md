# Evaluation results

I measured every retrieval version on the same v4 lookup questions. Top-1 means the first result contains the answer. Top-5 means one of the first five does. MRR gives more credit when the first correct result is higher in the list, up to the tenth result.

| Version | Method | Top-1 | Top-5 | MRR | Easy top-1 | Hard top-1 | Alias top-1 | Median ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| v1 | IDF keyword search | 36/82 | 62/82 | 0.588 | 23/40 | 11/30 | 2/12 | 13.9 |
| v2 | BM25 | 32/82 | 67/82 | 0.562 | 18/40 | 12/30 | 2/12 | 24.1 |
| v3 | BM25 with stemming | 32/82 | 66/82 | 0.558 | 18/40 | 12/30 | 2/12 | 23.3 |
| v4 | Dense embeddings | 29/82 | 46/82 | 0.442 | 16/40 | 13/30 | 0/12 | 133.1 |
| v5 | Hybrid BM25 and embeddings | 38/82 | 71/82 | 0.607 | 21/40 | 15/30 | 2/12 | 167.1 |
| v6 | Hybrid with reranking | 41/82 | 73/82 | 0.650 | 24/40 | 15/30 | 2/12 | 260.2 |
| v7 | Filtered hybrid with reranking | 81/82 | 82/82 | 0.994 | 40/40 | 29/30 | 12/12 | 207.9 |
| v9 | Cricket query expansion | 81/82 | 82/82 | 0.994 | 40/40 | 29/30 | 12/12 | 246.9 |
| v10 | Evidence check and query rewrite | 81/82 | 82/82 | 0.994 | 40/40 | 29/30 | 12/12 | 187.4 |

## Statistics and routing

| Check | Correct |
|---|---:|
| Set B v3, fan names | 38/40 |
| Set B v3, Cricsheet names | 38/40 |
| Rule-based routing | 122/122 |
| External statistics checks | 13/14 |
