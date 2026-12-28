# Fixing the 43 development questions

After the first test, I used those 43 questions to find problems. I kept the first results in [evals/results/heldout_v1.md](../evals/results/heldout_v1.md).

## What I changed

- The app now understands team nicknames like Sunrisers and Royals. Before this, it could mistake "Sunrisers" for a player.
- Before answering, the app corrects small spelling mistakes in cricket words and names. I only correct a cricket word if one letter is missing, extra, changed, or swapped with the next letter. I leave words alone if they already appear in my match text, so "March" doesn't become "match".
- The answer step understands more ways of asking, like "Who decided to bowl first?" and "what did Chennai Super Kings score?".
- When choosing which team's innings to use, I look at phrases like "while Mumbai Indians batted" and "extras were given to Rajasthan Royals".
- If the question identifies one match, v8 to v10 give the answer step all the chunks from that match.
- When checking a quote from Groq, I ignore differences in capital letters and punctuation. The words still have to appear in the cited text. I also told Groq to answer the supported parts when only some of a question can be answered.

## Results

Without Groq, the chatbot went from 27/43 to 43/43 on these questions. The first search result from v10 went from 22/30 to 30/30 correct. All versions are in [evals/results/development_v2.md](../evals/results/development_v2.md).

I also checked the earlier questions again without Groq. The chatbot answered 82/82 lookup questions correctly, and v10 put a correct chunk first for 82/82. It returned "Not found" for 8/8 questions that my data can't answer. My first attempt at these fixes broke three of the earlier questions, because I treated the team after "against" as the batting team. I corrected that before saving these results.

The statistics checks stayed the same: 38/40 older statistics answers matched, and 13/14 outside statistics matched.

## Trade-off

These rules make the app better at wording similar to my development questions. A new question can still be phrased in a way the rules don't cover. The 43/43 result is a development result because I changed the app using those same questions. I later made 20 new questions for the [final test](final_test.md).

I haven't run Groq again after these changes.
