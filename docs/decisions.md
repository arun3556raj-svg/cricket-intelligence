# Decisions and trade-offs

## Data and names

- I used SQLite because it needs no separate database server and is enough for 1,243 matches.
- I kept the original chunks and stored player lists in the database. This lets a question mention a player even when that player's name isn't in the chunk that contains the answer.
- When someone writes a current team name or abbreviation, like RCB, I include the earlier name Royal Challengers Bangalore. When someone writes the old name itself, I only use matches under that old name.
- I grouped grounds that Cricsheet identifies as the same ground.
- I count a win in a super over as a win for that team. My older Set B answers didn't count those wins, which explains the two remaining differences: B020 and B022.
- Innings statistics leave out super overs.

## Search

- I kept all ten versions so I can compare them. Filtering by match details gave the biggest improvement.
- v9 and v10 didn't improve retrieval over v7 on this question set. I still use v10 in the app because it can look at the other chunks of the same match when extracting an answer.
- I corrected some evaluation questions in a new v4 file and kept the older files.
- The evaluation set is small, and I used it while improving the search. A perfect score here doesn't mean every real question will work.

## Chatbot and deployment

- I used FastAPI and a plain HTML page because I already know FastAPI and the page only needs a question box and answers.
- The app works without a Groq key by copying answers from the match text. This also keeps the free-tier usage low.
- I cache Groq responses and limit the number of new calls per process.
- I measured Groq answers on the 43 development questions. Automatic routing got 39/43 correct. I haven't calculated the cost. See [the Groq results](../evals/results/groq_heldout_v1.md).
- The rate limiter keeps counts in memory, so it works for one server process. Several processes would need shared storage.

## Training

- I trained a small transformer from scratch to route questions. A transformer is a neural network that looks at relationships between words.
- On the 122 routing questions, my rules got 122 correct, the transformer got 116, and logistic regression got 111. Logistic regression is a simple model that learns which words are linked to each route.
- I fine-tuned the small reranker on 240 question-and-text pairs. Fine-tuning means training an existing model a bit more on my own data. Its top-1 result went from 41/82 to 40/82.
- I kept the rules for routing and the original reranker, because training didn't improve either one.
- Both training runs were small enough to finish on CPU here. I also added a Colab notebook for running them again.

## Held-out test

- I froze the held-out questions in a commit before running them, and ran each version once.
- I left the system unchanged during the first run and the first Groq evaluation. Later, I used those 43 questions to fix problems and kept the original results separately. See [development fixes](development_fixes.md).
- I only correct spelling mistakes in search for v7 to v10, so v1 to v6 still show how the simpler search methods work. The chatbot corrects questions before answering in every version.

## Final test

- I prepared 20 new questions myself for the final test and saved them before running the app.
- Without Groq, the chatbot got 17/20 correct. With Groq, it got 20/20. I left the app unchanged after this test. See [final test notes](final_test.md).
