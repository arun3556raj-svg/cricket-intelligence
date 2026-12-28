# Final test

I prepared 20 new questions after fixing the problems from the 43 development questions. There are 12 match questions, 4 statistics questions and 4 questions that should return "Not found". I checked the expected answers against the Cricsheet data and committed the questions before running them.

## Results without Groq

The chatbot got 17/20 correct. All 4 statistics questions and all 4 unanswerable questions were correct. For the 12 match questions, 9 answers were correct, and v10 put a correct chunk first for 9.

The chatbot got 43/43 on the development questions after I fixed it, but 17/20 on these new questions. This is why I kept separate questions for the final test: fixing the app for known questions doesn't cover every way someone can ask.

## What went wrong

- **F005:** The rule that looks for "who" and "most dot" doesn't catch "Which bowler". The app returned a total dot-ball count for the other team.
- **F009:** I added a rule that uses the team after "for". In a bowling question, "for Gujarat Titans" names the bowling team, while the wickets are recorded against the batting team. This rule helped some batting questions but caused this wrong answer.
- **F012:** The word "finish" made the app return the match result when I asked for Lucknow Super Giants' total.

I kept the app as it was for this test. If I fix these later, I'll need another new set of questions to measure it fairly.

## Results with Groq

With Groq enabled, automatic routing got 20/20 correct, including F005, F009 and F012. This shows why I keep Groq as an option: it can read the match text when my answer rules pick the wrong sentence. The app still works without Groq, which saves free-tier requests.

Groq judged only 6 questions before reaching its daily limit. I checked all the answers myself. Details are in [evals/results/groq_final_20_v1.md](../evals/results/groq_final_20_v1.md).

## Other checks

All 36 automated tests passed. On the earlier questions, the chatbot answered 82/82 lookup questions and returned "Not found" for 8/8 unanswerable questions. Statistics matched 38/40 older answers and 13/14 outside checks, the same as before.
