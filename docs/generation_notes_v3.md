# Cricket RAG evaluation v3 report

## Set A counts and hard-field coverage
- Easy v2 questions, with scope and wording fixes: 40.
- New hard questions: 30.
- Set B v3 statistics questions: 40.
- Difficulty counts: easy 40, hard 30.
- Hard candidates rejected because no single player-name hint uniquely identified a match: 405.
- Hard questions per field (maximum permitted: four):
- boundaries: 3
- dot_balls: 3
- extras: 3
- innings_score: 3
- player_of_match: 3
- powerplay: 3
- result: 3
- top_bowler: 3
- top_scorer: 3
- toss: 3

## Set A fixes
- Rewritten to name the specific innings: A021, A022, A023, A024, A031.
- Wording cleaned: A004, A018, A027, plus stray “. on” punctuation wherever found.
- A021–A024 now name the batting side whose innings the dot-ball sentence describes. A031 now names Mumbai Indians' batting innings, where the wickets against them were counted.
- A004/A018 lost the stray period before “on”; A027 removes the self-correction “I mean receive.” The script rejects doubled question marks, stray “. on”, and notes-to-self phrasing.
- Every hard question was checked against raw match files for exactly one match using teams, season, and its single player-name hint. Every gold answer was checked against all chunk texts for that match.

## Venue strings and ground groups
Every distinct `info.venue` string is listed below with its raw file count. Multi-spelling groups are grouped by the same physical ground; counts are summed only for the v3 venue recalculations.
Distinct venue strings: 41.
- **M Chinnaswamy Stadium**: M Chinnaswamy Stadium, Bangalore: 42; M Chinnaswamy Stadium, Bengaluru: 62. Bangalore and Bengaluru are alternate spellings for the city in the same stadium name.
- **Arun Jaitley Stadium (formerly Feroz Shah Kotla)**: Arun Jaitley Stadium: 30; Feroz Shah Kotla, Delhi: 74. Arun Jaitley Stadium is the renamed Feroz Shah Kotla ground in Delhi.
- **Punjab Cricket Association Stadium (Mohali)**: Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh: 30; Punjab Cricket Association Stadium, Mohali, Chandigarh: 31. Both labels identify the Punjab Cricket Association ground in Mohali; IS Bindra is the later naming form.
- **Narendra Modi Stadium (formerly Sardar Patel Stadium)**: Narendra Modi Stadium, Ahmedabad: 45; Sardar Patel Stadium, Motera, Ahmedabad: 8. Both names identify the Motera stadium in Ahmedabad; Narendra Modi Stadium is the renamed ground.
- **Andhra Cricket Association-Visakhapatnam District Cricket Association Stadium, Visakhapatnam**: Andhra Cricket Association-Visakhapatnam District Cricket Association Stadium, Visakhapatnam: 17. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Barabati Stadium, Cuttack**: Barabati Stadium, Cuttack: 7. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Barsapara Cricket Stadium, Guwahati**: Barsapara Cricket Stadium, Guwahati: 8. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow**: Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow: 29. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Brabourne Stadium, Mumbai**: Brabourne Stadium, Mumbai: 27. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Buffalo Park, East London**: Buffalo Park, East London: 3. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Diamond Oval, Kimberley**: Diamond Oval, Kimberley: 3. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Dr DY Patil Sports Academy, Navi Mumbai**: Dr DY Patil Sports Academy, Navi Mumbai: 37. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Dubai International Cricket Stadium**: Dubai International Cricket Stadium: 46. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Eden Gardens, Kolkata**: Eden Gardens, Kolkata: 107. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Green Park, Kanpur**: Green Park, Kanpur: 4. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Himachal Pradesh Cricket Association Stadium, Dharamsala**: Himachal Pradesh Cricket Association Stadium, Dharamsala: 19. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Holkar Cricket Stadium, Indore**: Holkar Cricket Stadium, Indore: 9. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **JSCA International Stadium Complex, Ranchi**: JSCA International Stadium Complex, Ranchi: 7. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Kingsmead, Durban**: Kingsmead, Durban: 15. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **MA Chidambaram Stadium**: MA Chidambaram Stadium: 98. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh**: Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh: 17. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Maharashtra Cricket Association Stadium, Pune**: Maharashtra Cricket Association Stadium, Pune: 42. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Mangaung Oval, Bloemfontein**: Mangaung Oval, Bloemfontein: 2. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Nehru Stadium, Kochi**: Nehru Stadium, Kochi: 5. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Newlands, Cape Town**: Newlands, Cape Town: 7. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Rajiv Gandhi International Stadium, Uppal**: Rajiv Gandhi International Stadium, Uppal: 90. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Saurashtra Cricket Association Stadium, Rajkot**: Saurashtra Cricket Association Stadium, Rajkot: 10. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Sawai Mansingh Stadium, Jaipur**: Sawai Mansingh Stadium, Jaipur: 68. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Shaheed Veer Narayan Singh International Stadium, Raipur**: Shaheed Veer Narayan Singh International Stadium, Raipur: 8. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Sharjah Cricket Stadium**: Sharjah Cricket Stadium: 28. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Sheikh Zayed Stadium, Abu Dhabi**: Sheikh Zayed Stadium, Abu Dhabi: 37. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **St George's Park, Port Elizabeth**: St George's Park, Port Elizabeth: 7. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Subrata Roy Sahara Stadium, Pune**: Subrata Roy Sahara Stadium, Pune: 9. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **SuperSport Park, Centurion**: SuperSport Park, Centurion: 12. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Vidarbha Cricket Association Stadium, Jamtha, Nagpur**: Vidarbha Cricket Association Stadium, Jamtha, Nagpur: 3. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Wanderers Stadium, Johannesburg**: Wanderers Stadium, Johannesburg: 8. Only this exact venue string occurs in the raw files; it is kept as its own ground group.
- **Wankhede Stadium, Mumbai**: Wankhede Stadium, Mumbai: 132. Only this exact venue string occurs in the raw files; it is kept as its own ground group.

## Venue question recalculations
- B029 Wankhede Stadium, Mumbai: v2 `132`; v3 all-spellings `132` (spellings: Wankhede Stadium, Mumbai (132)).
- B030 M Chinnaswamy Stadium, Bengaluru: v2 `Sunrisers Hyderabad: 287 (2024)`; v3 all-spellings `Sunrisers Hyderabad: 287 (2024)` (spellings: M Chinnaswamy Stadium, Bangalore (42), M Chinnaswamy Stadium, Bengaluru (62)).
- B040 M Chinnaswamy Stadium, Bengaluru: v2 `62`; v3 all-spellings `104` (spellings: M Chinnaswamy Stadium, Bangalore (42), M Chinnaswamy Stadium, Bengaluru (62)).
V3 venue questions:
- B025 [venue_match_count] How many matches have been played at Wankhede Stadium? — 132
- B026 [venue_highest_total] What is the highest innings total at M Chinnaswamy Stadium in Bangalore or Bengaluru? — Sunrisers Hyderabad: 287 (IPL 2024)
- B027 [venue_match_count] How many matches have been played at M Chinnaswamy Stadium in Bangalore or Bengaluru? — 104

## Season completeness
Match-number gaps are missing integers between the smallest and largest `info.event.match_number` values present in that season. They do not establish whether a match file is missing. The table reports only what is in the local files.
| Season | Files | Lowest match number | Highest match number | Gaps | Earliest date | Latest date |
|---|---:|---:|---:|---|---|---|
| 2007/08 | 58 | 1 | 56 | 47 | 2008-04-18 | 2008-06-01 |
| 2009 | 57 | 1 | 56 | 7, 13 | 2009-04-18 | 2009-05-24 |
| 2009/10 | 60 | 1 | 56 | none | 2010-03-12 | 2010-04-25 |
| 2011 | 73 | 1 | 70 | 20 | 2011-04-08 | 2011-05-28 |
| 2012 | 74 | 1 | 72 | 32, 34 | 2012-04-04 | 2012-05-27 |
| 2013 | 76 | 1 | 72 | none | 2013-04-03 | 2013-05-26 |
| 2014 | 60 | 1 | 56 | none | 2014-04-16 | 2014-06-01 |
| 2015 | 59 | 1 | 56 | 25 | 2015-04-08 | 2015-05-24 |
| 2016 | 60 | 1 | 56 | none | 2016-04-09 | 2016-05-29 |
| 2017 | 59 | 1 | 56 | 29 | 2017-04-05 | 2017-05-21 |
| 2018 | 60 | 1 | 56 | none | 2018-04-07 | 2018-05-27 |
| 2019 | 60 | 1 | 56 | none | 2019-03-23 | 2019-05-12 |
| 2020/21 | 60 | 1 | 56 | none | 2020-09-19 | 2020-11-10 |
| 2021 | 60 | 1 | 56 | none | 2021-04-09 | 2021-10-15 |
| 2022 | 74 | 1 | 70 | none | 2022-03-26 | 2022-05-29 |
| 2023 | 74 | 1 | 70 | none | 2023-03-31 | 2023-05-29 |
| 2024 | 71 | 1 | 69 | 63, 66 | 2024-03-22 | 2024-05-26 |
| 2025 | 74 | 1 | 70 | none | 2025-03-22 | 2025-06-03 |
| 2026 | 74 | 1 | 70 | none | 2026-03-28 | 2026-05-31 |

## Cricsheet to fan season labels
The fan year is derived from the first calendar year in the earliest match date for that Cricsheet season.
| Cricsheet label | Fan wording |
|---|---|
| 2007/08 | IPL 2008 |
| 2009 | IPL 2009 |
| 2009/10 | IPL 2010 |
| 2011 | IPL 2011 |
| 2012 | IPL 2012 |
| 2013 | IPL 2013 |
| 2014 | IPL 2014 |
| 2015 | IPL 2015 |
| 2016 | IPL 2016 |
| 2017 | IPL 2017 |
| 2018 | IPL 2018 |
| 2019 | IPL 2019 |
| 2020/21 | IPL 2020 |
| 2021 | IPL 2021 |
| 2022 | IPL 2022 |
| 2023 | IPL 2023 |
| 2024 | IPL 2024 |
| 2025 | IPL 2025 |
| 2026 | IPL 2026 |

## Set B v3 counts and computations
- Questions: 40.
- Questions tied to seasons with fan-year 2016 or later: 23.
- Distinct Cricsheet seasons used: 15 (2007/08, 2009, 2009/10, 2011, 2012, 2016, 2017, 2018, 2019, 2020/21, 2022, 2023, 2024, 2025, 2026).
- Computation counts (underlying calculations, not prompt wording):
- `all-time runs by batter`: 1
- `all-time sixes by batter`: 1
- `all-time wickets by bowler`: 1
- `compare two players' season run totals`: 5
- `count matches by season`: 3
- `match count by canonical venue`: 2
- `match wins by team and season`: 2
- `maximum innings total across all spellings of a ground`: 1
- `maximum innings total across all teams and seasons`: 1
- `maximum innings total for a team across seasons`: 2
- `sum batter runs by player and season`: 5
- `sum bowler wickets by player and season`: 5
- `sum innings six counts by season`: 5
- `top batter for a team in one season`: 3
- `top bowler for a team in one season`: 2
- `total match wins by team across all seasons`: 1
- Player questions with named player data: 23; high-confidence fan names: 22. Low-confidence source names: TU Deshpande.
- Named-player questions rejected by the v3 appearance check: none; all 40 included questions passed.
- V2 player questions that failed the new appearance check:
- B035: KL Rahul had no qualifying appearance in 2012.

## Twelve independent raw JSON cross-checks
- PASS: player season runs — gold 863; raw loop 863.
- PASS: player season wickets — gold 27; raw loop 27.
- PASS: season sixes — gold 622; raw loop 622.
- PASS: all-time player runs — gold Virat Kohli: 9336; raw loop Virat Kohli: 9336.
- PASS: all-time player wickets — gold Yuzvendra Chahal: 233; raw loop Yuzvendra Chahal: 233.
- PASS: all-time player sixes — gold Chris Gayle: 357; raw loop Chris Gayle: 357.
- PASS: all-time highest innings — gold Sunrisers Hyderabad: 287 (IPL 2024); raw loop Sunrisers Hyderabad: 287 (IPL 2024).
- PASS: team season wins — gold 4; raw loop 4.
- PASS: team highest innings — gold 247; raw loop 247.
- PASS: team season top scorer — gold David Warner: 641; raw loop David Warner: 641.
- PASS: venue match count, Chinnaswamy — gold 104; raw loop 104.
- PASS: venue highest innings, Chinnaswamy — gold Sunrisers Hyderabad: 287 (IPL 2024); raw loop Sunrisers Hyderabad: 287 (IPL 2024).

## Scope check and limitations
- Easy questions retain the venue wording from their v2 question/chunk, while fixing only specified scope and wording issues.
- Hard questions use no venue or exact date.
- A match-number gap is a gap in the values observed in the current files; this data alone does not explain why a value is absent or prove source-file completeness.
- Venue groupings use ground names/cities and known renaming context. Unlisted venue spellings remain separate because this audit has no evidence that they refer to the same ground.

## All questions and gold answers
### Set A (easy and hard)
- A001 [easy; toss] At the Punjab Cricket Association Stadium, Mohali, Chandigarh game between Kings XI Punjab and Royal Challengers Bangalore in IPL 2013, who called the toss and what did they choose on 6 May 2013? — Kings XI Punjab won the toss and chose to bowl first. (chunks: 598064_summary)
- A002 [easy; toss] For Mumbai Indians v Delhi Daredevils in IPL 2007/08 at Dr DY Patil Sports Academy, Navi Mumbai, what was the toss decision on 4 May 2008? — Delhi Daredevils won the toss and chose to bowl first. (chunks: 336004_summary)
- A003 [easy; toss] Who won the toss in the Royal Challengers Bangalore–Deccan Chargers match at Newlands, Cape Town during IPL 2009, and did they bat or bowl on 22 April 2009? — Deccan Chargers won the toss and chose to bat first. (chunks: 392188_summary)
- A004 [easy; toss] What was the toss call when Delhi Daredevils played Rajasthan Royals in IPL 2009/10 at Feroz Shah Kotla, Delhi on 31 March 2010? — Delhi Daredevils won the toss and chose to bat first. (chunks: 419134_summary)
- A005 [easy; player_of_match] Who got player of the match when Royal Challengers Bengaluru met Rajasthan Royals at Barsapara Cricket Stadium, Guwahati in IPL 2026 on 10 April 2026? — V Suryavanshi was the player of the match. (chunks: 1527689_summary)
- A006 [easy; player_of_match] At MA Chidambaram Stadium, who was the standout player in Chennai Super Kings v Pune Warriors during IPL 2011 on 25 April 2011? — MEK Hussey was the player of the match. (chunks: 501226_summary)
- A007 [easy; player_of_match] Who took the match award in the Sunrisers Hyderabad–Mumbai Indians game at Rajiv Gandhi International Stadium, Uppal in 2015 on 17 May 2015? — MJ McClenaghan was the player of the match. (chunks: 829815_summary)
- A008 [easy; player_of_match] Which player won the award after Chennai Super Kings played Lucknow Super Giants at MA Chidambaram Stadium in IPL 2024 on 23 April 2024? — MP Stoinis was the player of the match. (chunks: 1426277_summary)
- A009 [easy; officials] Who umpired Deccan Chargers v Kings XI Punjab at Rajiv Gandhi International Stadium, Uppal in IPL 2011 on 16 April 2011? — The umpires were RE Koertzen and S Ravi, and the match referee was D Govindjee. (chunks: 501212_summary)
- A010 [easy; officials] Can you name the match referee for Delhi Capitals against Kolkata Knight Riders at Arun Jaitley Stadium in 2026 on 8 May 2026? — The umpires were Nitin Menon and R Pandit, and the match referee was Amit Sharma. (chunks: 1529294_summary)
- A011 [easy; officials] Who were the umpires when Rajasthan Royals faced Kolkata Knight Riders at Eden Gardens, Kolkata during IPL 2018 on 15 May 2018? — The umpires were AK Chaudhary and HDPK Dharmasena, and the match referee was M Nayyar. (chunks: 1136609_summary)
- A012 [easy; officials] Who was in the officials' team for Rising Pune Supergiant–Royal Challengers Bangalore at Maharashtra Cricket Association Stadium, Pune in IPL 2017 on 29 April 2017? — The umpires were KN Ananthapadmanabhan and M Erasmus, and the match referee was Chinmay Sharma. (chunks: 1082624_summary)
- A013 [easy; powerplay] What did Kolkata Knight Riders put up in the first six against Delhi Daredevils at Shaheed Veer Narayan Singh International Stadium, Raipur in IPL 2013 on 1 May 2013? — Kolkata Knight Riders scored 37 for 3 in the powerplay (the first 6 overs). (chunks: 598040_innings_1)
- A014 [easy; powerplay] How did Chennai Super Kings's powerplay go in the Chennai Super Kings–Rajasthan Royals match at Sheikh Zayed Stadium, Abu Dhabi in 2020/21 on 19 October 2020? — Chennai Super Kings scored 43 for 2 in the powerplay (the first 6 overs). (chunks: 1216533_innings_1)
- A015 [easy; powerplay] Runs and wickets in Punjab Kings's first six overs against Sunrisers Hyderabad at Rajiv Gandhi International Stadium, Uppal, IPL 2024 on 19 May 2024? — Punjab Kings scored 61 for 0 in the powerplay (the first 6 overs). (chunks: 1426307_innings_1)
- A016 [easy; powerplay] What was Punjab Kings's score after six overs when they played Gujarat Titans at Narendra Modi Stadium, Ahmedabad in 2025 on 25 March 2025? — Punjab Kings scored 73 for 1 in the powerplay (the first 6 overs). (chunks: 1473442_innings_1)
- A017 [easy; boundaries] How many fours and maximums did Rajasthan Royals hit against Chennai Super Kings at MA Chidambaram Stadium in IPL 2007/08 on 24 May 2008? — Rajasthan Royals hit 20 fours and 9 sixes. (chunks: 336033_innings_1)
- A018 [easy; boundaries] How many fours and sixes did Kolkata Knight Riders hit against Delhi Capitals at Narendra Modi Stadium, Ahmedabad in IPL 2021 on 29 April 2021? — Kolkata Knight Riders hit 10 fours and 7 sixes. (chunks: 1254082_innings_1)
- A019 [easy; boundaries] How often did Kolkata Knight Riders find the rope for four or six against Gujarat Lions at Green Park, Kanpur in 2016 on 19 May 2016? — Kolkata Knight Riders hit 10 fours and 4 sixes. (chunks: 981001_innings_1)
- A020 [easy; boundaries] What were Chennai Super Kings's four and six counts versus Mumbai Indians at Wankhede Stadium, Mumbai in IPL 2012 on 6 May 2012? — Chennai Super Kings hit 13 fours and 8 sixes. (chunks: 548355_innings_1)
- A021 [easy; dot_balls] How many dot balls were bowled in Rajasthan Royals' innings against Pune Warriors at Maharashtra Cricket Association Stadium, Pune in IPL 2013 on 11 April 2013? — 44 dot balls were bowled against Rajasthan Royals in total. (chunks: 598009_innings_1)
- A022 [easy; dot_balls] How many dot balls were bowled in Chennai Super Kings' innings against Sunrisers Hyderabad at Rajiv Gandhi International Stadium, Uppal in IPL 2024 on 5 April 2024? — 39 dot balls were bowled against Chennai Super Kings in total. (chunks: 1422136_innings_1)
- A023 [easy; dot_balls] How many dot balls were bowled in Deccan Chargers' innings against Kings XI Punjab at Punjab Cricket Association Stadium, Mohali, Chandigarh in IPL 2007/08 on 23 May 2008? — 48 dot balls were bowled against Deccan Chargers in total. (chunks: 336031_innings_1)
- A024 [easy; dot_balls] How many dot balls were bowled in Royal Challengers Bangalore's innings against Chennai Super Kings at Maharashtra Cricket Association Stadium, Pune in IPL 2022 on 4 May 2022? — 41 dot balls were bowled against Royal Challengers Bangalore in total. (chunks: 1304095_innings_1)
- A025 [easy; extras] Break down the extras Pune Warriors got against Mumbai Indians at Wankhede Stadium, Mumbai in IPL 2011 on 20 April 2011? — Pune Warriors received 12 extras (wides 2, no-balls 4, byes 0, leg-byes 6). (chunks: 501218_innings_1)
- A026 [easy; extras] How many wides, byes and other extras did Delhi Capitals receive versus Kolkata Knight Riders at Sharjah Cricket Stadium, 2020/21 on 3 October 2020? — Delhi Capitals received 2 extras (wides 2, no-balls 0, byes 0, leg-byes 0). (chunks: 1216515_innings_1)
- A027 [easy; extras] How many extras did Royal Challengers Bangalore receive in their innings against Rajasthan Royals at Maharashtra Cricket Association Stadium, Pune in IPL 2015 on 20 May 2015? — Royal Challengers Bangalore received 12 extras (wides 5, no-balls 0, byes 4, leg-byes 3). (chunks: 829819_innings_1)
- A028 [easy; extras] Can you give me Punjab Kings's extras tally from the Punjab Kings–Rajasthan Royals match at Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh in 2024 on 13 April 2024? — Punjab Kings received 8 extras (wides 5, no-balls 1, byes 0, leg-byes 2). (chunks: 1426265_innings_1)
- A029 [easy; top_bowler] Who did the damage with the ball against Sunrisers Hyderabad in the Sunrisers Hyderabad–Kolkata Knight Riders game at Rajiv Gandhi International Stadium, Uppal, IPL 2017 on 30 April 2017? — CR Woakes was the top wicket-taker against Sunrisers Hyderabad with 1 wicket. (chunks: 1082627_innings_1)
- A030 [easy; top_bowler] Who took the most wickets against Pune Warriors at Wankhede Stadium, Mumbai when Mumbai Indians met Pune Warriors in 2012 on 6 April 2012? — SL Malinga and MM Patel were the joint top wicket-takers against Pune Warriors with 2 wickets each. (chunks: 548308_innings_1)
- A031 [easy; top_bowler] Who took the most wickets in Mumbai Indians' innings against Lucknow Super Giants at Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow in IPL 2024 on 30 April 2024? — Mohsin Khan was the top wicket-taker against Mumbai Indians with 2 wickets. (chunks: 1426286_innings_1)
- A032 [easy; top_scorer] Who made the biggest score for Royal Challengers Bangalore against Rajasthan Royals at M Chinnaswamy Stadium, Bengaluru in IPL 2015 on 29 April 2015? — AB de Villiers top-scored with 57 runs. (chunks: 829763_innings_1)
- A033 [easy; top_scorer] Who led the batting for Delhi Daredevils in the Delhi Daredevils–Royal Challengers Bangalore match at Shaheed Veer Narayan Singh International Stadium, Raipur, 2016 on 22 May 2016? — Q de Kock top-scored with 60 runs. (chunks: 981011_innings_1)
- A034 [easy; top_scorer] Who was Mumbai Indians's top run-getter against Sunrisers Hyderabad at Wankhede Stadium, Mumbai in 2015 on 25 April 2015? — LMP Simmons top-scored with 51 runs. (chunks: 829751_innings_1)
- A035 [easy; result] Who came out on top in Royal Challengers Bangalore v Chennai Super Kings at Dubai International Cricket Stadium in IPL 2020/21, and by what margin on 25 October 2020? — Chennai Super Kings won by 8 wickets. (chunks: 1216544_summary)
- A036 [easy; result] What was the result of the Rajasthan Royals–Royal Challengers Bangalore game at Sheikh Zayed Stadium, Abu Dhabi during 2014 on 26 April 2014? — Rajasthan Royals won by 6 wickets. (chunks: 729305_summary)
- A037 [easy; result] How did the match at Wankhede Stadium, Mumbai between Mumbai Indians and Kings XI Punjab finish in IPL 2017 on 11 May 2017? — Kings XI Punjab won by 7 runs. (chunks: 1082641_summary)
- A038 [easy; innings_score] What total did Lucknow Super Giants post against Royal Challengers Bengaluru at Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow in IPL 2026 on 7 May 2026? — Lucknow Super Giants scored 209 for 3. (chunks: 1529293_summary, 1529293_innings_1)
- A039 [easy; innings_score] How many did Punjab Kings make in their innings versus Chennai Super Kings at Wankhede Stadium, Mumbai, 2021 on 16 April 2021? — Punjab Kings scored 106 for 8. (chunks: 1254065_summary, 1254065_innings_1)
- A040 [easy; innings_score] What was Rajasthan Royals's score in the Rajasthan Royals–Sunrisers Hyderabad match at Rajiv Gandhi International Stadium, Uppal in IPL 2023 on 2 April 2023? — Rajasthan Royals scored 203 for 5. (chunks: 1359478_summary, 1359478_innings_1)
- A041 [hard; toss] Who won the toss and chose what in the Royal Challengers Bengaluru vs Rajasthan Royals IPL 2026 meeting featuring V Suryavanshi? — Rajasthan Royals won the toss and chose to bowl first. (chunks: 1527689_summary)
- A042 [hard; toss] What was the toss call for Rising Pune Supergiant and Royal Challengers Bangalore in IPL 2017, in the match featuring LH Ferguson? — Royal Challengers Bangalore won the toss and chose to bowl first. (chunks: 1082624_summary)
- A043 [hard; toss] In the Chennai Super Kings–Rajasthan Royals IPL 2020/21 game featuring JC Buttler, who won the toss and what did they pick? — Chennai Super Kings won the toss and chose to bat first. (chunks: 1216533_summary)
- A044 [hard; player_of_match] Who took player of the match in the Sunrisers Hyderabad vs Mumbai Indians IPL 2015 match featuring A Ashish Reddy? — MJ McClenaghan was the player of the match. (chunks: 829815_summary)
- A045 [hard; player_of_match] For Delhi Capitals and Kolkata Knight Riders in IPL 2026, who got the award in the game featuring A Raghuvanshi? — FH Allen was the player of the match. (chunks: 1529294_summary)
- A046 [hard; player_of_match] Who was player of the match in the Punjab Kings–Gujarat Titans game featuring Arshad Khan during IPL 2025? — SS Iyer was the player of the match. (chunks: 1473442_summary)
- A047 [hard; powerplay] What did Royal Challengers Bangalore score in the powerplay in the Royal Challengers Bangalore vs Chennai Super Kings IPL 2022 match featuring HV Patel? — Royal Challengers Bangalore scored 57 for 0 in the powerplay (the first 6 overs). (chunks: 1304095_innings_1)
- A048 [hard; powerplay] How did Punjab Kings's first six overs go in the Punjab Kings–Rajasthan Royals game featuring SO Hetmyer in 2024? — Punjab Kings scored 38 for 1 in the powerplay (the first 6 overs). (chunks: 1426265_innings_1)
- A049 [hard; powerplay] In the Royal Challengers Bangalore and Chennai Super Kings IPL 2020/21 match featuring RD Gaikwad, what was Royal Challengers Bangalore's powerplay score? — Royal Challengers Bangalore scored 46 for 1 in the powerplay (the first 6 overs). (chunks: 1216544_innings_1)
- A050 [hard; boundaries] How many fours and sixes did Lucknow Super Giants hit in the Lucknow Super Giants vs Royal Challengers Bengaluru IPL 2024 match featuring MP Yadav? — Lucknow Super Giants hit 10 fours and 14 sixes. (chunks: 1422133_innings_1)
- A051 [hard; boundaries] What was Sunrisers Hyderabad's boundary count in the Sunrisers Hyderabad–Punjab Kings game featuring PJ Cummins during 2026? — Sunrisers Hyderabad hit 12 fours and 17 sixes. (chunks: 1529292_innings_1)
- A052 [hard; boundaries] In the IPL 2009/10 match between Mumbai Indians and Kolkata Knight Riders featuring SR Tendulkar, how many fours and sixes did Kolkata Knight Riders hit? — Kolkata Knight Riders hit 15 fours and 2 sixes. (chunks: 419122_innings_1)
- A053 [hard; dot_balls] How many dot balls were bowled in Chennai Super Kings's innings against Sunrisers Hyderabad in the Chennai Super Kings vs Sunrisers Hyderabad IPL 2025 match featuring HV Patel? — 49 dot balls were bowled against Chennai Super Kings in total. (chunks: 1473480_innings_1)
- A054 [hard; dot_balls] In the Deccan Chargers–Royal Challengers Bangalore game featuring DW Steyn, what was the dot-ball count in Deccan Chargers's innings against Royal Challengers Bangalore? — 41 dot balls were bowled against Deccan Chargers in total. (chunks: 501208_innings_1)
- A055 [hard; dot_balls] How many scoreless balls were bowled in Mumbai Indians's innings against Kings XI Punjab when Kings XI Punjab played Mumbai Indians in 2015, in the match featuring LMP Simmons? — 42 dot balls were bowled against Mumbai Indians in total. (chunks: 829775_innings_1)
- A056 [hard; extras] How many extras did Mumbai Indians receive in their innings against Delhi Daredevils in the Delhi Daredevils vs Mumbai Indians IPL 2009 match featuring A Nehra? — Mumbai Indians received 13 extras (wides 8, no-balls 2, byes 1, leg-byes 2). (chunks: 392215_innings_1)
- A057 [hard; extras] What was the extras breakdown in Mumbai Indians's innings against Kolkata Knight Riders in the Mumbai Indians–Kolkata Knight Riders game featuring SP Narine? — Mumbai Indians received 9 extras (wides 6, no-balls 2, byes 0, leg-byes 1). (chunks: 1254096_innings_1)
- A058 [hard; extras] In the IPL 2017 meeting featuring JC Buttler, how many extras did Kings XI Punjab get against Mumbai Indians? — Kings XI Punjab received 12 extras (wides 5, no-balls 2, byes 0, leg-byes 5). (chunks: 1082612_innings_1)
- A059 [hard; top_bowler] Who took the most wickets in Rajasthan Royals's innings against Chennai Super Kings in the Chennai Super Kings vs Rajasthan Royals IPL 2007/08 match featuring A Mukund? — JA Morkel was the top wicket-taker against Rajasthan Royals with 2 wickets. (chunks: 336033_innings_1)
- A060 [hard; top_bowler] Who had the best wicket haul in Chennai Super Kings's innings against Rajasthan Royals in the Chennai Super Kings–Rajasthan Royals game featuring CK Kapugedera? — YK Pathan was the top wicket-taker against Chennai Super Kings with 3 wickets. (chunks: 336040_innings_1)
- A061 [hard; top_bowler] In the Punjab Kings and Mumbai Indians match featuring AK Markram, who led the wicket-takers in Punjab Kings's innings against Mumbai Indians? — KA Pollard and JJ Bumrah were the joint top wicket-takers against Punjab Kings with 2 wickets each. (chunks: 1254099_innings_1)
- A062 [hard; top_scorer] Who top-scored for Delhi Capitals in the Delhi Capitals vs Kolkata Knight Riders IPL 2020/21 game featuring A Mishra? — SS Iyer top-scored with 88 runs. (chunks: 1216515_innings_1)
- A063 [hard; top_scorer] In the Lucknow Super Giants–Royal Challengers Bengaluru match featuring AA Kulkarni, who made the biggest score for Lucknow Super Giants? — MR Marsh top-scored with 111 runs. (chunks: 1529293_innings_1)
- A064 [hard; top_scorer] Who led the batting for Kolkata Knight Riders when Kolkata Knight Riders played Sunrisers Hyderabad in IPL 2021, in the game featuring AD Russell? — N Rana top-scored with 80 runs. (chunks: 1254060_innings_1)
- A065 [hard; result] Who won the Royal Challengers Bengaluru vs Delhi Capitals IPL 2024 match featuring C Green, and by what margin? — Royal Challengers Bengaluru won by 47 runs. (chunks: 1426300_summary)
- A066 [hard; result] What was the result of the Chennai Super Kings–Kolkata Knight Riders game featuring Noor Ahmad in IPL 2026? — Chennai Super Kings won by 32 runs. (chunks: 1529265_summary)
- A067 [hard; result] How did the Kolkata Knight Riders and Mumbai Indians match featuring Ashwani Kumar finish in 2025? — Mumbai Indians won by 8 wickets. (chunks: 1473449_summary)
- A068 [hard; innings_score] What total did Sunrisers Hyderabad make against Delhi Capitals in the Sunrisers Hyderabad vs Delhi Capitals IPL 2021 match featuring A Nortje? — Sunrisers Hyderabad scored 134 for 9. (chunks: 1254105_summary, 1254105_innings_1)
- A069 [hard; innings_score] What was Chennai Super Kings's innings score against Delhi Daredevils in the Chennai Super Kings–Delhi Daredevils game featuring G Gambhir? — Chennai Super Kings scored 112 for 9. (chunks: 419155_summary, 419155_innings_1)
- A070 [hard; innings_score] In IPL 2011, how many did Royal Challengers Bangalore score against Mumbai Indians in the Royal Challengers Bangalore and Mumbai Indians match featuring CH Gayle? — Royal Challengers Bangalore scored 185 for 4. (chunks: 501270_summary, 501270_innings_1)
### Set B
- B001 [player_season_runs] How many runs did Jos Buttler score in IPL 2022? — 863
- B002 [player_season_runs] How many runs did Shubman Gill score in IPL 2023? — 890
- B003 [player_season_runs] How many runs did Virat Kohli score in IPL 2024? — 741
- B004 [player_season_runs] How many runs did Sai Sudharsan score in IPL 2025? — 759
- B005 [player_season_runs] How many runs did Vaibhav Suryavanshi score in IPL 2026? — 776
- B006 [player_season_wickets] How many wickets did Yuzvendra Chahal take in IPL 2022? — 27
- B007 [player_season_wickets] How many wickets did Mohammed Shami take in IPL 2023? — 28
- B008 [player_season_wickets] How many wickets did Harshal Patel take in IPL 2024? — 24
- B009 [player_season_wickets] How many wickets did Prasidh Krishna take in IPL 2025? — 25
- B010 [player_season_wickets] How many wickets did Kagiso Rabada take in IPL 2026? — 29
- B011 [season_sixes] How many sixes were hit in IPL 2008? — 622
- B012 [season_sixes] How many sixes were hit in IPL 2009? — 506
- B013 [season_sixes] How many sixes were hit in IPL 2010? — 585
- B014 [season_sixes] How many sixes were hit in IPL 2011? — 639
- B015 [season_sixes] How many sixes were hit in IPL 2012? — 731
- B016 [all_time_runs_leader] Who has hit the most runs in IPL history, and how many? — Virat Kohli: 9336
- B017 [all_time_wickets_leader] Who has hit the most wickets in IPL history, and how many? — Yuzvendra Chahal: 233
- B018 [all_time_sixes_leader] Who has hit the most sixes in IPL history, and how many? — Chris Gayle: 357
- B019 [all_time_highest_total] What is the highest team innings total in IPL history? — Sunrisers Hyderabad: 287 (IPL 2024)
- B020 [all_time_team_wins] Which team has won the most IPL matches, and how many? — Mumbai Indians: 155
- B021 [team_season_wins] How many matches did Mumbai Indians win in IPL 2026? — 4
- B022 [team_season_wins] How many matches did Kolkata Knight Riders win in IPL 2026? — 5
- B023 [team_highest_total] What is Mumbai Indians's highest innings total in IPL? — 247
- B024 [team_highest_total] What is Chennai Super Kings's highest innings total in IPL? — 246
- B025 [venue_match_count] How many matches have been played at Wankhede Stadium? — 132
- B026 [venue_highest_total] What is the highest innings total at M Chinnaswamy Stadium in Bangalore or Bengaluru? — Sunrisers Hyderabad: 287 (IPL 2024)
- B027 [venue_match_count] How many matches have been played at M Chinnaswamy Stadium in Bangalore or Bengaluru? — 104
- B028 [player_runs_comparison] In IPL 2016, who scored more, Virat Kohli or Rohit Sharma? — Virat Kohli: 973; Rohit Sharma: 489; Virat Kohli scored more
- B029 [player_runs_comparison] In IPL 2017, who scored more, David Warner or Shikhar Dhawan? — David Warner: 641; Shikhar Dhawan: 479; David Warner scored more
- B030 [player_runs_comparison] In IPL 2018, who scored more, MS Dhoni or Suresh Raina? — MS Dhoni: 455; Suresh Raina: 445; MS Dhoni scored more
- B031 [player_runs_comparison] In IPL 2019, who scored more, AB de Villiers or Chris Gayle? — AB de Villiers: 442; Chris Gayle: 490; Chris Gayle scored more
- B032 [player_runs_comparison] In IPL 2020, who scored more, KL Rahul or Ajinkya Rahane? — KL Rahul: 670; Ajinkya Rahane: 113; KL Rahul scored more
- B033 [team_season_top_scorer] Who was the top scorer for Sunrisers Hyderabad in IPL 2017? — David Warner: 641
- B034 [team_season_top_scorer] Who was the top scorer for Mumbai Indians in IPL 2019? — Quinton de Kock: 529
- B035 [team_season_top_scorer] Who was the top scorer for Gujarat Titans in IPL 2023? — Shubman Gill: 890
- B036 [team_season_top_bowler] Who was the top wicket-taker for Chennai Super Kings in IPL 2024? — TU Deshpande: 17
- B037 [team_season_top_bowler] Who was the top wicket-taker for Rajasthan Royals in IPL 2022? — Yuzvendra Chahal: 27
- B038 [season_match_count] How many matches were played in IPL 2008? — 58
- B039 [season_match_count] How many matches were played in IPL 2010? — 60
- B040 [season_match_count] How many matches were played in IPL 2016? — 60

## Uncertainties and skips
- V2 B035 (KL Rahul in IPL 2012) was excluded because he has no batting appearance in that Cricsheet season. Code skips any season player query or comparison whose named batter has no batting delivery or whose named bowler bowled no delivery.
- The local match files do not tell us why match numbers are missing or whether the source corpus is complete.
- Low-confidence player names are listed above for manual review; the Cricsheet spelling remains available in `player_source_names` and `question_cricsheet_name`.
