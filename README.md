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

### Final test on 20 new questions

I made 20 new questions for the final test: 12 about individual matches, 4 statistics questions and 4 that should return "Not found". Four have spelling mistakes. F014 is labeled as a typo question in the saved file, but it has no spelling mistake; it's a statistics question, so this doesn't affect the retrieval table. The match questions use matches that weren't in my earlier questions or reranker training. I saved the questions in a commit, ran all ten versions once, and didn't change the app afterwards.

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

Without Groq, the chatbot with automatic routing got **17/20** correct: 9/12 match questions, 4/4 statistics questions and 4/4 questions that should return "Not found".

The three wrong answers were all from the right match, but the app returned the wrong fact:
- F005 asked which bowler bowled the most dot balls to Pune Warriors. The app returned the total number of dot balls against Kings XI Punjab.
- F009 asked who took the most wickets for Gujarat Titans against Punjab Kings. The app returned the bowlers who took wickets against Gujarat Titans.
- F012 asked what total Lucknow Super Giants finished with. The app returned the match winner.

With Groq enabled, the chatbot with automatic routing answered **20/20** correctly, including the three match questions it got wrong without Groq. v8, v9 and v10 each got 16/20 because they only look up individual matches and couldn't answer the four statistics questions. I checked every saved answer against the expected answer and its source. Groq reached its daily limit after judging 6 of the 20 questions, so the other 14 were checked only by me. This run used 16,387 tokens. See [the final Groq results](evals/results/groq_final_20_v1.md).

This set is small, and I wrote these questions myself. The questions are in [evals/questions/set_f_final_v1.jsonl](evals/questions/set_f_final_v1.jsonl), and the results are in [evals/results/final_20_v1.md](evals/results/final_20_v1.md).

### First test on 43 questions

A held-out test is a set of questions I keep aside until the system is finished. I made 43 new questions: 30 about individual matches, 5 statistics questions and 8 that should return "Not found". Some have spelling mistakes. The match questions use matches that weren't in my earlier questions or reranker training. I saved the set first, ran all versions once, and didn't tune anything on it.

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

The answer column checks the answer copied from match text, without Groq. With automatic routing, the chatbot got 15/30 lookup answers and 4/5 statistics answers right, and returned "Not found" for 8/8 unanswerable questions, so 27/43 overall.

This test shows that the earlier perfect scores were too optimistic. In the first run, the app often picked the wrong sentence from a match or didn't understand the wording. The held-out set is still small, and I wrote these questions myself. All details are in [evals/results/heldout_v1.md](evals/results/heldout_v1.md). After this first run, I started using these 43 questions for development. I later made 20 separate questions for the final test above.

### The same 43 questions after fixing problems

I added team nicknames, corrected spelling mistakes and improved how the app chooses the answer. Without Groq, the chatbot now answers 43/43 of these questions correctly: 30/30 match questions, 5/5 statistics questions and 8/8 questions that should return "Not found". v10 puts a correct chunk first for 30/30 match questions, compared with 22/30 in the first run.

These are development results because I used these questions to make the fixes. I haven't rerun Groq after the changes. See [docs/development_fixes.md](docs/development_fixes.md) and [evals/results/development_v2.md](evals/results/development_v2.md).

I checked why v4 got only 4/30. Its saved embeddings match the current chunks, but embedding search alone often returns a different match between the same teams. See [docs/v4_dense_check.md](docs/v4_dense_check.md).

### Groq answers

I ran Groq on all 43 questions before changing the system. I used `openai/gpt-oss-20b` both to write the answers and to judge them, then checked the saved answers myself. Faithfulness means the answer is supported by the match text given to the model.

| Version | Correct | Faithful after my review | Faithful according to Groq judge |
|---|---:|---:|---:|
| v8 | 35/43 | 43/43 | 33/43 |
| v9 | 35/43 | 43/43 | 33/43 |
| v10 | 35/43 | 43/43 | 33/43 |
| Automatic routing | 39/43 | 43/43 | 38/43 |

In each version, Groq wrote 26 answers, and all 26 were correct and supported by the cited text. Groq also returned not found five times, and four of those were correct. One answer was a fallback copied from the match text because the app rejected Groq's quote; that fallback was correct. The remaining responses came from rules or, with automatic routing, SQL statistics.

All four versions gave the same lookup answers because Groq received the same text in each version. v8, v9 and v10 only look up individual matches, so they couldn't answer the five season statistics questions. Automatic routing answered four of those five. The app also mistook "Sunrisers" for a player in two questions and returned not found.

I corrected the judge's faithfulness decisions only for not-found responses and requests to choose a match. I counted these as faithful because they didn't invent match facts, even when they failed to answer the question. This makes the overall faithfulness score higher, so it's useful to look at the 26 answers Groq actually wrote as well.

Across the whole evaluation, including an interrupted first run, Groq used 54,913 tokens in 82 successful calls: 27,064 for writing answers and 27,849 for judging. I reused cached responses between versions. I haven't calculated the cost. The first run hit Groq's rate limits, so I changed the evaluation script to wait and save progress after each question.

This is a small set that I wrote myself, and the same model judged its own answers. These 43 questions are now development questions. The details and each correction are in [evals/results/groq_heldout_v1.md](evals/results/groq_heldout_v1.md).

### Statistics checked against outside sources

| Check | My answer | Outside value | Same? | Source |
|---|---:|---:|---|---|
| KL Rahul sixes in IPL 2018 | 32 | 32 | yes | [source](https://www.iplt20.com/players/b0c05c29-721f-4c87-aeba-ba5e3eba9c95/kl-rahul/stats) |
| KL Rahul runs in IPL 2018 | 659 | 659 | yes | [source](https://www.iplt20.com/players/b0c05c29-721f-4c87-aeba-ba5e3eba9c95/kl-rahul/stats) |
| KL Rahul fours in IPL 2018 | 66 | 66 | yes | [source](https://www.iplt20.com/players/b0c05c29-721f-4c87-aeba-ba5e3eba9c95/kl-rahul/stats) |
| KL Rahul runs in IPL 2020 | 670 | 670 | yes | [source](https://en.wikipedia.org/wiki/2020_Indian_Premier_League) |
| Virat Kohli runs in IPL 2016 | 973 | 973 | yes | [source](https://en.wikipedia.org/wiki/2016_Indian_Premier_League) |
| David Warner runs in IPL 2017 | 641 | 641 | yes | [source](https://en.wikipedia.org/wiki/2017_Indian_Premier_League) |
| Jos Buttler runs in IPL 2022 | 863 | 863 | yes | [source](https://en.wikipedia.org/wiki/2022_Indian_Premier_League) |
| Yuzvendra Chahal wickets in IPL 2022 | 27 | 27 | yes | [source](https://en.wikipedia.org/wiki/2022_Indian_Premier_League) |
| Shubman Gill runs in IPL 2023 | 890 | 890 | yes | [source](https://en.wikipedia.org/wiki/2023_Indian_Premier_League) |
| Mohammed Shami wickets in IPL 2023 | 28 | 28 | yes | [source](https://en.wikipedia.org/wiki/2023_Indian_Premier_League) |
| Harshal Patel wickets in IPL 2024 | 24 | 24 | yes | [source](https://en.wikipedia.org/wiki/2024_Indian_Premier_League) |
| Highest innings in IPL 2024 | 287 | 287 | yes | [source](https://en.wikipedia.org/wiki/2024_Indian_Premier_League) |
| Matches in IPL 2018 | 60 | 60 | yes | [source](https://en.wikipedia.org/wiki/2018_Indian_Premier_League) |
| Matches in IPL 2024 | 71 | 74 | no | [source](https://en.wikipedia.org/wiki/2024_Indian_Premier_League) |

13 of 14 matched. For IPL 2024, Wikipedia says the tournament featured 74 matches, while my downloaded Cricsheet data has 71 files for that season. The three missing matches were abandoned because of rain without a ball being bowled: Gujarat Titans vs Kolkata Knight Riders on 13 May 2024, Sunrisers Hyderabad vs Gujarat Titans on 16 May 2024, and Rajasthan Royals vs Kolkata Knight Riders on 19 May 2024. I checked these against the [2024 IPL match list](https://en.wikipedia.org/wiki/2024_Indian_Premier_League), and none of their match IDs are in my data. This is only a sample, so it doesn't prove every statistic is right.

### Earlier development results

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

I used this earlier question set while improving the search, which is why I made the held-out test above.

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

To run Groq on all 43 development questions with v8, v9, v10 and automatic routing:

```powershell
python -m evals.v5_evaluate_groq
```

This saves progress after each question. If it stops, run the same command again to continue with the saved results and cached responses.

To rerun the development questions after making changes and save separate results:

```powershell
python -m evals.v6_evaluate_development
python -m evals.v8_evaluate_groq_development
```

The second command uses Groq on all 43 questions for four versions.

### Final test

Put my final questions in a text file, one question per line, and run:

```powershell
python -m evals.v7_run_final_questions my_questions.txt
```

Add `--llm` to use Groq. The file can also be a CSV file with a `question` column and an optional `expected` column. CSV is a simple table saved as text. The script saves the answers to `evals/results/final_v1.md` and `evals/results/final_v1.json` for me to check, and it won't overwrite the first run.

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

I sent 15 requests through the API on Linux without Groq. The median time was 32.1 ms, and 95% of requests finished within 238.3 ms. These requests used no LLM tokens. Details are in [evals/results/api_benchmark.json](evals/results/api_benchmark.json).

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
- [Fixing the development questions](docs/development_fixes.md)
- [Final test](docs/final_test.md)
- [Organising the project](docs/phase1_organise.md)

## Data credit

Match data comes from [Cricsheet](https://cricsheet.org/) under the Open Data Commons Attribution License (ODC-By).
