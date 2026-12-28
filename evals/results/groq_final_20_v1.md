# Groq results on the 20 final questions

I ran automatic routing and v8, v9 and v10 in lookup mode on the 20 questions saved in commit `23d4157`. I used `openai/gpt-oss-20b`, as in the previous evaluation. I didn't change the app or the questions. All four versions returned an answer for every question, and later versions reused cached responses.

| Version | Correct, my review | Faithful, my review | Checked by Groq judge |
|---|---:|---:|---:|
| auto | 20/20 | 20/20 | 6/20 |
| v8 | 16/20 | 20/20 | 6/20 |
| v9 | 16/20 | 20/20 | 6/20 |
| v10 | 16/20 | 20/20 | 6/20 |

Groq reached its daily limit of 100 requests after judging F001 to F006. Most of that limit had been used by my previous evaluation. I got all the answers first, then used the remaining request for judging. The six judge results are the same across versions because they were cached, and I agreed with all six. F007 to F020 still need Groq's judge. I checked all 20 answers for every version myself.

## Where the answers came from

- In each version, Groq wrote 12 answers and returned not found once. All 13 were correct and faithful.
- Automatic routing answered four statistics questions with SQL. All four were correct, and I checked them against the database.
- In each version, rules returned not found for three questions before calling Groq. All three were correct.
- There were no fallback answers.

## Failures

v8, v9 and v10 failed F013 to F016, the four season statistics questions. In lookup mode, the app asked which single match was meant. Automatic routing answered all four correctly. The lookup versions gave the number of matching matches, which agreed with the database, and didn't state a wrong statistic, so I counted those responses as faithful.

For F018, Groq said not found. The match text given to Groq doesn't mention attendance. For F011, the answer says Rajasthan Royals were chasing, which follows from the supplied summary: Punjab Kings batted first and Rajasthan Royals batted in the second innings.

## Token usage

These are the actual API calls for this evaluation. Cached responses added no tokens.

| Use | Successful calls | Input tokens | Output tokens | Total tokens |
|---|---:|---:|---:|---:|
| Writing answers | 13 | 10,451 | 2,469 | 12,920 |
| Judging answers | 6 | 2,695 | 772 | 3,467 |
| Total | 19 | 13,146 | 3,241 | 16,387 |

There were also six rate-limit responses. I got the automatic routing answers before judging, so some saved rows show those answers as cached. The totals above include the original calls.

## Details

I used the same model and judge prompt as before. For not-found responses, I gave the judge the match text that Groq had received. All answers, judge results and my review are in [groq_final_20_v1.json](groq_final_20_v1.json). To finish judging when Groq requests are available again, run `python -m evals.v10_evaluate_groq_final`. The local response cache is needed to reuse the saved responses.

This test has only 20 questions, so these scores don't show how the app will do on every kind of question.
