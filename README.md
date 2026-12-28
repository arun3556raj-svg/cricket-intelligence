# Cricket Intelligence

I started this project to learn AI engineering by building one thing slowly. I started with RAG on IPL data, and then I kept adding more parts to it. RAG means finding relevant text first and then using it to answer a question.

You can ask about one match, like who won the toss, or ask for a statistic, like how many sixes KL Rahul hit in 2018. The app shows the matches behind each answer, and says "Not found" when my data doesn't have the answer.

## What's in it

- 1,243 IPL matches from Cricsheet, from 2008 to 2026, converted into 3,723 chunks of text.
- Ten search and answering versions, measured on the same questions.
- A SQLite database for statistics. SQLite is a database stored in one file.
- A FastAPI server and a simple web page.
- An optional agent for questions that need several steps, and an MCP server so other AI apps can use the same tools.

## Results

I measured every retrieval version on the same v4 lookup questions. Top-1 means the first result contains the answer. Top-5 means one of the first five does. MRR gives more credit when the first correct result is higher in the list, up to the tenth result.

| Version | Method | Top-1 | Top-5 | MRR | Easy top-1 | Hard top-1 | Alias top-1 | Median ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| v1 | IDF keyword search | 36/82 | 62/82 | 0.588 | 23/40 | 11/30 | 2/12 | 13.9 |
| v2 | BM25 | 32/82 | 67/82 | 0.562 | 18/40 | 12/30 | 2/12 | 24.1 |
| v3 | BM25 with stemming | 32/82 | 66/82 | 0.558 | 18/40 | 12/30 | 2/12 | 23.3 |
| v4 | Dense embeddings | 29/82 | 46/82 | 0.442 | 16/40 | 13/30 | 0/12 | 133.1 |
| v5 | Hybrid BM25 and embeddings | 38/82 | 71/82 | 0.607 | 21/40 | 15/30 | 2/12 | 167.1 |
| v6 | Hybrid with reranking | 41/82 | 73/82 | 0.650 | 24/40 | 15/30 | 2/12 | 260.2 |
| v7 | Filtered hybrid with reranking | 82/82 | 82/82 | 1.000 | 40/40 | 30/30 | 12/12 | 251.2 |
| v8 | Filtered search with generated answer | 82/82 | 82/82 | 1.000 | 40/40 | 30/30 | 12/12 | 224.8 |
| v9 | Cricket query expansion | 82/82 | 82/82 | 1.000 | 40/40 | 30/30 | 12/12 | 229.8 |
| v10 | Evidence check and query rewrite | 82/82 | 82/82 | 1.000 | 40/40 | 30/30 | 12/12 | 174.5 |

v8 uses the same search as v7 and adds generated answers. The table above only measures search. Without Groq, the app answered 82/82 lookup questions by copying the relevant sentence, and returned "Not found" for 8/8 questions that my data can't answer.

For statistics, 38/40 answers matched my older Set B answers. The other two differ because I now count wins decided by a super over. I also checked 14 statistics against outside sources, and 13 matched. The details are in [docs/external_checks.md](docs/external_checks.md).

I haven't measured answers written by Groq yet, because that needs a Groq key. The question set is small and I used it while improving the search, so these scores don't tell me how the app will do on every question.

## Run it on Windows

Open PowerShell in the project folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn src.api.app:app --reload
```

Then open http://127.0.0.1:8000. The first start downloads the search models. The processed data is already in the repo.

To let Groq write the answers, copy `.env.example` to `.env` and add your Groq key. Responses are cached in `.cache/llm`.

## Tests and evaluation

```powershell
pip install -r requirements-dev.txt
python -m pytest -q tests
python -m evals.v1_evaluate_rag --versions v1 v2 v3 v4 v5 v6 v7 v8 v9 v10
python -m evals.v2_evaluate_answers
python -m evals.v1_evaluate_stats
```

To test Groq on five questions:

```powershell
python -m evals.v2_evaluate_answers --llm --limit 5
```

## Docker

```powershell
docker build -t cricket-intelligence .
docker run --rm -p 8000:8000 cricket-intelligence
```

Add `--env-file .env` to the second command if you want to use Groq.

## Rebuild the data

```powershell
python -m src.data.download_data
python -m src.data.build_docs
python -m src.data.build_database
```

The download script keeps your existing files if `data/raw` already has match files.

## Speed and cost

I sent 15 requests through the API on Linux without Groq. The median time was 48.9 ms, and 95% of requests finished within 195.6 ms. These requests used no LLM tokens. Details are in [evals/results/api_benchmark.json](evals/results/api_benchmark.json).

## Training and other tools

```powershell
python -m src.training.train_router
python -m src.training.train_reranker
python -m src.mcp_server
```

There's also a [Colab notebook](notebooks/v1_train_cricket_models.ipynb). The trained models didn't beat my existing rules and reranker, so the app still uses the existing ones. I explain this in [docs/decisions.md](docs/decisions.md).

## Learn more

- [How the project works](docs/how_it_works.md)
- [Decisions and trade-offs](docs/decisions.md)
- [Organising the project](docs/phase1_organise.md)

## Data credit

Match data comes from [Cricsheet](https://cricsheet.org/) under the Open Data Commons Attribution License (ODC-By).
