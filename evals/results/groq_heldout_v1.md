# Groq evaluation on the 43 development questions

I ran `python -m evals.v5_evaluate_groq` on all 43 questions for v8, v9, v10 and automatic routing. I used `openai/gpt-oss-20b` to write answers and to judge them. I didn't change the app before or during this evaluation. These 43 questions are now development questions. I'll use my own 20 questions for the final test.

Correctness means the answer agrees with the saved gold answer and answers the question. Faithfulness means the answer is supported by the supplied match text. A not-found response counts as faithful when it doesn't make an unsupported claim about a match.

| Version | Correct | Faithful after my review | Faithful according to Groq judge |
|---|---:|---:|---:|
| v8 | 35/43 | 43/43 | 33/43 |
| v9 | 35/43 | 43/43 | 33/43 |
| v10 | 35/43 | 43/43 | 33/43 |
| auto | 39/43 | 43/43 | 38/43 |

## Where the answers came from

| Version | Answer type | Correct | Faithful after my review |
|---|---|---:|---:|
| v8, v9, v10 and auto, each | Groq gave an answer | 26/26 | 26/26 |
| v8, v9, v10 and auto, each | Groq said not found | 4/5 | 5/5 |
| v8, v9, v10 and auto, each | Fallback copied from match text | 1/1 | 1/1 |
| v8, v9 and v10, each | Rules, without calling Groq | 4/11 | 11/11 |
| auto | Rules, without calling Groq | 4/6 | 6/6 |
| auto | SQL statistics | 4/5 | 5/5 |

All four versions sent exactly the same match text to Groq for each question and returned the same lookup answers. Automatic routing differs only on the five statistics questions.

## Failures

- H011 and H028: The app treated "Sunrisers" as a player name and returned not found before calling Groq.
- H025: The question asked whether Dhoni won the toss for CSK and what CSK chose. The text says CSK won the toss and chose to bat first, but doesn't say whether Dhoni won it. Groq returned not found for the whole question.
- H031 to H035: v8, v9 and v10 run in lookup mode, so they asked which single match was meant for these season statistics. Automatic routing answered H031 to H034 correctly with SQL. For H035, it didn't understand the misspelled word "sixs".
- H021: Groq correctly answered "J Srinath", but its quoted evidence was "The match referee was J Srinath." The actual text says "and the match referee was J Srinath." The app rejected the quote and copied the full sentence as a fallback. That fallback was correct and supported by the text.

## Changes to the judge results

I checked every saved answer against the gold answer and the cited text. I agreed with all of the judge's correctness decisions. I changed 10 faithfulness decisions for each of v8, v9 and v10, and 5 for automatic routing. All of these were not-found responses or requests to choose a match. The judge sometimes marked a not-found response as unfaithful because it disagreed with the gold answer. It also marked identical not-found responses differently, for example H036 and H038.

The judge only received cited sources, and not-found responses don't include sources. For those, I checked the match text saved in the request to Groq. For SQL answers, I checked the values directly in the database. The evaluation gave the judge each SQL answer itself as evidence, so the judge couldn't independently check those statistics.

## Token usage

A token is a small piece of text that the model reads or writes. These are the actual successful API calls, including the first interrupted run.

| Use | Successful calls | Input tokens | Output tokens | Total tokens |
|---|---:|---:|---:|---:|
| Writing answers | 32 | 20,232 | 6,832 | 27,064 |
| Judging answers | 50 | 19,650 | 8,199 | 27,849 |
| Total | 82 | 39,882 | 15,031 | 54,913 |

Two of the judge calls, using 1,269 tokens, checked fallback answers from the interrupted first run. I discarded those two answers and ran those questions again. Groq returned 67 rate-limit responses across both runs. Cached responses used no new tokens. I didn't calculate a cost because I haven't set token prices.

For each version, the saved answer responses originally used 27,064 tokens. The saved judge responses originally used 24,081 tokens for each of v8, v9 and v10, and 23,710 for automatic routing. These per-version numbers repeat the same cached responses, so adding them together would count some calls more than once.

## Changes to the evaluation script

I first ran the existing script without changing it. Groq returned rate-limit errors, and the app then used fallback answers. The script also saved results only after finishing a whole version. I stopped that run and changed only `evals/v5_evaluate_groq.py`:

- It waits for the time Groq gives in the rate-limit response and retries. If Groq still can't answer, it stops so that a rate-limit error isn't saved as a fallback answer.
- It saves results after every question and resumes from the saved questions and cached responses.
- It records token usage for answers and judge calls. The original script collected usage outside `assistant.ask()`, which collects its own usage, so the original outer record would have been empty.

The original answers and judge decisions are in [groq_heldout_v1.json](groq_heldout_v1.json). My reviewed scores and the token totals are in [groq_heldout_v1_reviewed.json](groq_heldout_v1_reviewed.json).
