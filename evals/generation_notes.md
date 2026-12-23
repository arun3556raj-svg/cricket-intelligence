# Evaluation set generation notes

## Counts
- Set A lookup: 30 questions (15 summary chunks and 15 innings chunks).
- Set B stats: 30 questions.

## Set A samples
- How many runs did Kochi Tuskers Kerala make against Kolkata Knight Riders on 20 April 2011? — Kochi Tuskers Kerala scored 132 for 7. (`501219_innings_1`)
- What was Sunrisers Hyderabad's innings score against Royal Challengers Bangalore in IPL 2016? — Sunrisers Hyderabad scored 194 for 5. (`980953_summary`)
- Who won the Royal Challengers Bangalore vs Chennai Super Kings IPL 2014 match on 24 May 2014, and how? — Chennai Super Kings won by 8 wickets. (`734035_summary`)
- How many runs did Royal Challengers Bangalore make against Delhi Daredevils on 14 May 2017? — Royal Challengers Bangalore scored 161 for 6. (`1082646_innings_1`)
- How many runs did Kings XI Punjab make against Delhi Daredevils on 25 May 2014? — Kings XI Punjab scored 119 for 3. (`734039_innings_2`)
- What was Mumbai Indians's innings score against Rajasthan Royals in IPL 2020/21? — Mumbai Indians scored 195 for 5. (`1216541_summary`)
- How many runs did Royal Challengers Bangalore make against Sunrisers Hyderabad on 30 April 2016? — Royal Challengers Bangalore scored 179 for 6. (`980953_innings_2`)
- Who was the top scorer for Gujarat Titans vs Mumbai Indians in IPL 2023? — Shubman Gill top-scored with 56 runs. (`1359509_innings_1`)
- Who won the Chennai Super Kings vs Mumbai Indians IPL 2021 match on 19 September 2021, and how? — Chennai Super Kings won by 20 runs. (`1254104_summary`)
- How many runs did Kolkata Knight Riders make against Sunrisers Hyderabad on 15 April 2017? — Kolkata Knight Riders scored 172 for 6. (`1082604_innings_1`)

## Set B samples
- How many runs did SE Marsh score in IPL 2007/08? — 616
- How many wickets did Sohail Tanvir take in IPL 2007/08? — 22
- How many sixes were hit in IPL 2007/08? — 622
- How many matches were played in IPL 2007/08? — 58
- What was the highest innings total in IPL 2007/08, and who scored it? — Chennai Super Kings: 240
- How many matches did Rajasthan Royals win in IPL 2007/08? — 13
- How many runs did ML Hayden score in IPL 2009? — 572
- How many wickets did RP Singh take in IPL 2009? — 23
- How many sixes were hit in IPL 2009? — 506
- How many matches were played in IPL 2009? — 57

## Independent raw JSON cross-checks
- PASS: Top batter's season runs: facts answer 616, direct answer 616.
- PASS: Top bowler's season wickets: facts answer 22, direct answer 22.
- PASS: Season six total: facts answer 622, direct answer 622.
- PASS: Top batter's season runs: facts answer 572, direct answer 572.
- PASS: Top bowler's season wickets: facts answer 23, direct answer 23.

## Uncertainties and skips
- Season sixes means batter-scored sixes that are not marked `non_boundary`.
- Bowler wickets use the `BOWLER_KINDS` definition in `facts_innings.py`; run-outs and retired hurt do not count.
- Questions with tied leaders report every tied name where applicable. Match counts include all IPL raw match files and exclude no matches; only innings super overs are excluded from innings statistics.

## Input freshness
- `data/processed/chunks.jsonl`: 2026-11-27 11:34:41 India Standard Time (filesystem timestamp).
- `src/facts_innings.py`: 2026-11-27 11:33:37 India Standard Time (filesystem timestamp).
- Conclusion: chunks.jsonl is newer than or the same age as facts_innings.py. Rerun `src/build_docs.py` only if you intend to refresh chunks from the current source/data.
