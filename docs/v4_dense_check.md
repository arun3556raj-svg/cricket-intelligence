# Why v4 got 4/30

v4 searches only with embeddings. On the 30 lookup questions in the 43-question set, it put the correct chunk first for 4 questions and in the top five for 14.

## Saved embeddings

The saved embeddings match the current chunks. The metadata hash is the same as the hash of `data/processed/chunks.jsonl`. I also encoded 200 chunks again: every gold chunk for these questions, every chunk v4 returned in its top five, and a sample across the corpus. All 200 were in the same position as their saved embeddings, and the lowest cosine similarity was above 0.999999. Cosine similarity measures how close two embeddings are, with 1 meaning the same direction.

Running v4 again returned the same top five for all 30 questions.

## What went wrong

- In all 26 misses, the first result came from a different match. All 26 of those wrong results shared at least one team with the correct match, and 14 had the same two teams.
- The chunks use almost the same sentences, and the same teams meet many times. The embedding model finds similar cricket text but doesn't separate exact dates and seasons well. For example, H014 asks about RCB and Delhi Capitals on 27 April 2021, and v4 returned other RCB and Delhi Capitals matches.
- The scores are very close. The median difference between the first result and the best correct chunk was 0.023.
- v4 doesn't resolve abbreviations or spelling mistakes and doesn't filter by date or team. It got 2/17 natural questions and 2/13 questions with spelling mistakes right at the top.
- As a diagnostic, I used the same embeddings but only searched matches that fit the names and dates in the question. That put the correct chunk first for 23/30 questions. I didn't change the system for this check.

So the low score comes from how v4 searches, and the saved embedding file is fine.
