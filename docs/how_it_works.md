# How the project works

## Data

I start with Cricsheet JSON files, one file per IPL match. `src/data/build_docs.py` turns each match into short pieces of text called chunks: one summary and one chunk per innings. `src/data/build_database.py` puts every delivery into SQLite, which is a database stored in one file.

I keep a compressed copy of the database in the repo, so the app can run without downloading the raw files.

## Search

RAG means finding relevant text first and then using that text to answer a question.

- v1 gives more weight to rare words. This weight is called IDF.
- v2 uses BM25, a keyword search method that also considers how often a word appears and how long the chunk is.
- v3 adds stemming, which reduces words like "sixes" and "six" to a common form.
- v4 uses embeddings. An embedding is a list of numbers that represents the meaning of a piece of text.
- v5 combines BM25 and embeddings using reciprocal rank fusion, which combines two lists based on the position of each result.
- v6 reranks the first results with a cross-encoder, a model that reads the question and one chunk together.
- v7 first filters matches by season, date, teams, ground and players.
- v8 uses the same search and can ask Groq to write the answer.
- v9 adds cricket words to the question, for example "sixes" when someone writes "maximums".
- v10 checks the first result and tries a rewritten question if the result doesn't fit.

All versions are measured on the same questions in [evals/results/results.md](../evals/results/results.md).

Before the chatbot answers, `src/question_text.py` corrects some spelling mistakes. For example, "how many sixs" becomes "how many sixes". `src/aliases.py` contains the team nicknames and player names I added.

## Statistics and routing

A router decides where each question goes. "How many sixes did KL Rahul hit in 2018?" goes to SQL, the language used to query the database. "Who won CSK vs MI on 21 May 2013?" goes to search.

The SQL queries are fixed in the code. The app fills in values as parameters, so a user or a language model can't run its own SQL.

## Answers

If Groq is configured, it writes lookup answers and must cite the chunks it used. I check that the cited text exists and that the numbers in the answer appear there. If Groq isn't configured, the app copies the relevant sentence from the match text.

If the data doesn't contain the answer, the app says "Not found." If several matches fit, it asks which match the user means.

## Agent

An agent is a program that can choose tools and take several steps. My agent can call the statistics tool and the lookup tool, for at most five steps. Without Groq, it splits the question into smaller questions using rules.

I also added an MCP server. MCP is a standard way for other AI apps to call these tools.
