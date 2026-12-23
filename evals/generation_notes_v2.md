# IPL evaluation set v2 generation report

## Counts and templates
- Set A: 40 questions.
- Set B: 40 questions.
- Questions per template/type:
- Set A `boundaries`: 4
- Set A `dot_balls`: 4
- Set A `extras`: 4
- Set A `innings_score`: 3
- Set A `officials`: 4
- Set A `player_of_match`: 4
- Set A `powerplay`: 4
- Set A `result`: 3
- Set A `top_bowler`: 3
- Set A `top_scorer`: 3
- Set A `toss`: 4
- Set B `all time high total`: 1
- Set B `all time leader runs`: 1
- Set B `all time leader wickets`: 1
- Set B `all time sixes`: 1
- Set B `all-time no-result files`: 1
- Set B `all-time sixes leader`: 1
- Set B `all-time super-over files`: 1
- Set B `bowler wickets by season form 1`: 4
- Set B `bowler wickets by season form 2`: 4
- Set B `compare two season players`: 5
- Set B `file count`: 1
- Set B `player runs by season form 1`: 4
- Set B `player runs by season form 2`: 4
- Set B `season six total`: 4
- Set B `team all-time high`: 1
- Set B `team best season`: 1
- Set B `team file count`: 1
- Set B `team wins by season`: 1
- Set B `venue high total`: 1
- Set B `venue matches`: 2

## Season inventory and match counts
Seasons are derived from the `info.season` values in all JSON files found in `data/raw`.
| Season | Match files | No result | Files containing a super over |
|---|---:|---:|---:|
| 2007/08 | 58 | 0 | 0 |
| 2009 | 57 | 1 | 1 |
| 2009/10 | 60 | 1 | 1 |
| 2011 | 73 | 1 | 0 |
| 2012 | 74 | 0 | 0 |
| 2013 | 76 | 2 | 2 |
| 2014 | 60 | 1 | 1 |
| 2015 | 59 | 3 | 1 |
| 2016 | 60 | 0 | 0 |
| 2017 | 59 | 1 | 1 |
| 2018 | 60 | 0 | 0 |
| 2019 | 60 | 3 | 2 |
| 2020/21 | 60 | 4 | 4 |
| 2021 | 60 | 1 | 1 |
| 2022 | 74 | 0 | 0 |
| 2023 | 74 | 1 | 0 |
| 2024 | 71 | 0 | 0 |
| 2025 | 74 | 4 | 1 |
| 2026 | 74 | 2 | 1 |

“Matches played” here means the count of raw `.json` match files whose `info.season` equals the season. It counts each file once, including tied/no-result matches and matches with a super over; super-over innings are excluded only from innings statistics. Thus it is a file count, not a count of decided matches or innings. There are 1243 JSON files present. This count cannot establish whether source files are missing; it only describes the local folder. The 2007/08 and 2009 values are shown in the table above.

## First-set ambiguity audit
Using each original question's named teams and season, plus any date or venue actually stated, 14 of the original 30 questions matched more than one raw match.
- What was Sunrisers Hyderabad's innings score against Royal Challengers Bangalore in IPL 2016? — 3 raw matches fit.
- What was Mumbai Indians's innings score against Rajasthan Royals in IPL 2020/21? — 2 raw matches fit.
- Who was the top scorer for Gujarat Titans vs Mumbai Indians in IPL 2023? — 3 raw matches fit.

## Fan-name confidence
Low-confidence Cricsheet player names to review: none.
High confidence marks a recognized full name in the local mapping. Unmapped Cricsheet initials retain their source form and are marked low.

## Ten independent raw-loop cross-checks
- PASS: season match files — aggregate 58, direct loop 58.
- PASS: season no-result files — aggregate 0, direct loop 0.
- PASS: season files with super over — aggregate 0, direct loop 0.
- PASS: season six total — aggregate 622, direct loop 622.
- PASS: all-time highest total — aggregate 287, direct loop 287.
- PASS: Mumbai wins in first data season — aggregate 7, direct loop 7.
- PASS: busiest venue file count — aggregate 132, direct loop 132.
- PASS: Virat Kohli all-time batter runs — aggregate 9336, direct loop 9336.
- PASS: Yuzvendra Chahal all-time bowler wickets — aggregate 233, direct loop 233.
- PASS: all-time dot balls — aggregate 106303, direct loop 106303.

## All questions with gold answers
### Set A
- A001 [toss] At the Punjab Cricket Association Stadium, Mohali, Chandigarh game between Kings XI Punjab and Royal Challengers Bangalore in IPL 2013, who called the toss and what did they choose on 6 May 2013? — Kings XI Punjab won the toss and chose to bowl first. (chunks: 598064_summary)
- A002 [toss] For Mumbai Indians v Delhi Daredevils in IPL 2007/08 at Dr DY Patil Sports Academy, Navi Mumbai, what was the toss decision on 4 May 2008? — Delhi Daredevils won the toss and chose to bowl first. (chunks: 336004_summary)
- A003 [toss] Who won the toss in the Royal Challengers Bangalore–Deccan Chargers match at Newlands, Cape Town during IPL 2009, and did they bat or bowl on 22 April 2009? — Deccan Chargers won the toss and chose to bat first. (chunks: 392188_summary)
- A004 [toss] Remind me what happened at the toss when Delhi Daredevils played Rajasthan Royals at Feroz Shah Kotla, Delhi in 2009/10. on 31 March 2010? — Delhi Daredevils won the toss and chose to bat first. (chunks: 419134_summary)
- A005 [player_of_match] Who got player of the match when Royal Challengers Bengaluru met Rajasthan Royals at Barsapara Cricket Stadium, Guwahati in IPL 2026 on 10 April 2026? — V Suryavanshi was the player of the match. (chunks: 1527689_summary)
- A006 [player_of_match] At MA Chidambaram Stadium, who was the standout player in Chennai Super Kings v Pune Warriors during IPL 2011 on 25 April 2011? — MEK Hussey was the player of the match. (chunks: 501226_summary)
- A007 [player_of_match] Who took the match award in the Sunrisers Hyderabad–Mumbai Indians game at Rajiv Gandhi International Stadium, Uppal in 2015 on 17 May 2015? — MJ McClenaghan was the player of the match. (chunks: 829815_summary)
- A008 [player_of_match] Which player won the award after Chennai Super Kings played Lucknow Super Giants at MA Chidambaram Stadium in IPL 2024 on 23 April 2024? — MP Stoinis was the player of the match. (chunks: 1426277_summary)
- A009 [officials] Who umpired Deccan Chargers v Kings XI Punjab at Rajiv Gandhi International Stadium, Uppal in IPL 2011 on 16 April 2011? — The umpires were RE Koertzen and S Ravi, and the match referee was D Govindjee. (chunks: 501212_summary)
- A010 [officials] Can you name the match referee for Delhi Capitals against Kolkata Knight Riders at Arun Jaitley Stadium in 2026 on 8 May 2026? — The umpires were Nitin Menon and R Pandit, and the match referee was Amit Sharma. (chunks: 1529294_summary)
- A011 [officials] Who were the umpires when Rajasthan Royals faced Kolkata Knight Riders at Eden Gardens, Kolkata during IPL 2018 on 15 May 2018? — The umpires were AK Chaudhary and HDPK Dharmasena, and the match referee was M Nayyar. (chunks: 1136609_summary)
- A012 [officials] Who was in the officials' team for Rising Pune Supergiant–Royal Challengers Bangalore at Maharashtra Cricket Association Stadium, Pune in IPL 2017 on 29 April 2017? — The umpires were KN Ananthapadmanabhan and M Erasmus, and the match referee was Chinmay Sharma. (chunks: 1082624_summary)
- A013 [powerplay] What did Kolkata Knight Riders put up in the first six against Delhi Daredevils at Shaheed Veer Narayan Singh International Stadium, Raipur in IPL 2013 on 1 May 2013? — Kolkata Knight Riders scored 37 for 3 in the powerplay (the first 6 overs). (chunks: 598040_innings_1)
- A014 [powerplay] How did Chennai Super Kings's powerplay go in the Chennai Super Kings–Rajasthan Royals match at Sheikh Zayed Stadium, Abu Dhabi in 2020/21 on 19 October 2020? — Chennai Super Kings scored 43 for 2 in the powerplay (the first 6 overs). (chunks: 1216533_innings_1)
- A015 [powerplay] Runs and wickets in Punjab Kings's first six overs against Sunrisers Hyderabad at Rajiv Gandhi International Stadium, Uppal, IPL 2024 on 19 May 2024? — Punjab Kings scored 61 for 0 in the powerplay (the first 6 overs). (chunks: 1426307_innings_1)
- A016 [powerplay] What was Punjab Kings's score after six overs when they played Gujarat Titans at Narendra Modi Stadium, Ahmedabad in 2025 on 25 March 2025? — Punjab Kings scored 73 for 1 in the powerplay (the first 6 overs). (chunks: 1473442_innings_1)
- A017 [boundaries] How many fours and maximums did Rajasthan Royals hit against Chennai Super Kings at MA Chidambaram Stadium in IPL 2007/08 on 24 May 2008? — Rajasthan Royals hit 20 fours and 9 sixes. (chunks: 336033_innings_1)
- A018 [boundaries] Count the boundaries for Kolkata Knight Riders in the Kolkata Knight Riders–Delhi Capitals game at Narendra Modi Stadium, Ahmedabad, 2021. on 29 April 2021? — Kolkata Knight Riders hit 10 fours and 7 sixes. (chunks: 1254082_innings_1)
- A019 [boundaries] How often did Kolkata Knight Riders find the rope for four or six against Gujarat Lions at Green Park, Kanpur in 2016 on 19 May 2016? — Kolkata Knight Riders hit 10 fours and 4 sixes. (chunks: 981001_innings_1)
- A020 [boundaries] What were Chennai Super Kings's four and six counts versus Mumbai Indians at Wankhede Stadium, Mumbai in IPL 2012 on 6 May 2012? — Chennai Super Kings hit 13 fours and 8 sixes. (chunks: 548355_innings_1)
- A021 [dot_balls] How many dot balls were bowled in the Pune Warriors–Rajasthan Royals match at Maharashtra Cricket Association Stadium, Pune in IPL 2013 on 11 April 2013? — 44 dot balls were bowled against Rajasthan Royals in total. (chunks: 598009_innings_1)
- A022 [dot_balls] At Rajiv Gandhi International Stadium, Uppal, how many deliveries went for no run when Chennai Super Kings played Sunrisers Hyderabad in 2024 on 5 April 2024? — 39 dot balls were bowled against Chennai Super Kings in total. (chunks: 1422136_innings_1)
- A023 [dot_balls] What was the total dot-ball count in Kings XI Punjab versus Deccan Chargers at Punjab Cricket Association Stadium, Mohali, Chandigarh, IPL 2007/08 on 23 May 2008? — 48 dot balls were bowled against Deccan Chargers in total. (chunks: 336031_innings_1)
- A024 [dot_balls] How many scoreless balls were there in the Royal Challengers Bangalore–Chennai Super Kings game at Maharashtra Cricket Association Stadium, Pune in 2022 on 4 May 2022? — 41 dot balls were bowled against Royal Challengers Bangalore in total. (chunks: 1304095_innings_1)
- A025 [extras] Break down the extras Pune Warriors got against Mumbai Indians at Wankhede Stadium, Mumbai in IPL 2011 on 20 April 2011? — Pune Warriors received 12 extras (wides 2, no-balls 4, byes 0, leg-byes 6). (chunks: 501218_innings_1)
- A026 [extras] How many wides, byes and other extras did Delhi Capitals receive versus Kolkata Knight Riders at Sharjah Cricket Stadium, 2020/21 on 3 October 2020? — Delhi Capitals received 2 extras (wides 2, no-balls 0, byes 0, leg-byes 0). (chunks: 1216515_innings_1)
- A027 [extras] What extras did Royal Challengers Bangalore give away? I mean receive, against Rajasthan Royals at Maharashtra Cricket Association Stadium, Pune in IPL 2015. on 20 May 2015? — Royal Challengers Bangalore received 12 extras (wides 5, no-balls 0, byes 4, leg-byes 3). (chunks: 829819_innings_1)
- A028 [extras] Can you give me Punjab Kings's extras tally from the Punjab Kings–Rajasthan Royals match at Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh in 2024 on 13 April 2024? — Punjab Kings received 8 extras (wides 5, no-balls 1, byes 0, leg-byes 2). (chunks: 1426265_innings_1)
- A029 [top_bowler] Who did the damage with the ball against Sunrisers Hyderabad in the Sunrisers Hyderabad–Kolkata Knight Riders game at Rajiv Gandhi International Stadium, Uppal, IPL 2017 on 30 April 2017? — CR Woakes was the top wicket-taker against Sunrisers Hyderabad with 1 wicket. (chunks: 1082627_innings_1)
- A030 [top_bowler] Who took the most wickets against Pune Warriors at Wankhede Stadium, Mumbai when Mumbai Indians met Pune Warriors in 2012 on 6 April 2012? — SL Malinga and MM Patel were the joint top wicket-takers against Pune Warriors with 2 wickets each. (chunks: 548308_innings_1)
- A031 [top_bowler] Best bowling wicket haul in Mumbai Indians v Lucknow Super Giants at Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow, IPL 2024—who had it on 30 April 2024? — Mohsin Khan was the top wicket-taker against Mumbai Indians with 2 wickets. (chunks: 1426286_innings_1)
- A032 [top_scorer] Who made the biggest score for Royal Challengers Bangalore against Rajasthan Royals at M Chinnaswamy Stadium, Bengaluru in IPL 2015 on 29 April 2015? — AB de Villiers top-scored with 57 runs. (chunks: 829763_innings_1)
- A033 [top_scorer] Who led the batting for Delhi Daredevils in the Delhi Daredevils–Royal Challengers Bangalore match at Shaheed Veer Narayan Singh International Stadium, Raipur, 2016 on 22 May 2016? — Q de Kock top-scored with 60 runs. (chunks: 981011_innings_1)
- A034 [top_scorer] Who was Mumbai Indians's top run-getter against Sunrisers Hyderabad at Wankhede Stadium, Mumbai in 2015 on 25 April 2015? — LMP Simmons top-scored with 51 runs. (chunks: 829751_innings_1)
- A035 [result] Who came out on top in Royal Challengers Bangalore v Chennai Super Kings at Dubai International Cricket Stadium in IPL 2020/21, and by what margin on 25 October 2020? — Chennai Super Kings won by 8 wickets. (chunks: 1216544_summary)
- A036 [result] What was the result of the Rajasthan Royals–Royal Challengers Bangalore game at Sheikh Zayed Stadium, Abu Dhabi during 2014 on 26 April 2014? — Rajasthan Royals won by 6 wickets. (chunks: 729305_summary)
- A037 [result] How did the match at Wankhede Stadium, Mumbai between Mumbai Indians and Kings XI Punjab finish in IPL 2017 on 11 May 2017? — Kings XI Punjab won by 7 runs. (chunks: 1082641_summary)
- A038 [innings_score] What total did Lucknow Super Giants post against Royal Challengers Bengaluru at Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow in IPL 2026 on 7 May 2026? — Lucknow Super Giants scored 209 for 3. (chunks: 1529293_summary, 1529293_innings_1)
- A039 [innings_score] How many did Punjab Kings make in their innings versus Chennai Super Kings at Wankhede Stadium, Mumbai, 2021 on 16 April 2021? — Punjab Kings scored 106 for 8. (chunks: 1254065_summary, 1254065_innings_1)
- A040 [innings_score] What was Rajasthan Royals's score in the Rajasthan Royals–Sunrisers Hyderabad match at Rajiv Gandhi International Stadium, Uppal in IPL 2023 on 2 April 2023? — Rajasthan Royals scored 203 for 5. (chunks: 1359478_summary, 1359478_innings_1)
### Set B
- B001 [player_season_runs] How many IPL runs did Shaun Marsh score in 2007/08? — 616
- B002 [bowler_season_wickets] How many wickets did Sohail Tanvir take in IPL 2007/08? — 22
- B003 [player_season_runs] What was Matthew Hayden's run tally for IPL 2009? — 572
- B004 [bowler_season_wickets] What was Rudra Pratap Singh's wicket tally in IPL 2009? — 23
- B005 [player_season_runs] How many IPL runs did Sachin Tendulkar score in 2009/10? — 618
- B006 [bowler_season_wickets] How many wickets did Pragyan Ojha take in IPL 2009/10? — 21
- B007 [player_season_runs] What was Chris Gayle's run tally for IPL 2011? — 608
- B008 [bowler_season_wickets] What was Lasith Malinga's wicket tally in IPL 2011? — 28
- B009 [player_season_runs] How many IPL runs did Chris Gayle score in 2012? — 733
- B010 [bowler_season_wickets] How many wickets did Morne Morkel take in IPL 2012? — 25
- B011 [player_season_runs] What was Michael Hussey's run tally for IPL 2013? — 733
- B012 [bowler_season_wickets] What was Dwayne Bravo's wicket tally in IPL 2013? — 32
- B013 [player_season_runs] How many IPL runs did Robin Uthappa score in 2014? — 660
- B014 [bowler_season_wickets] How many wickets did Mohit Sharma take in IPL 2014? — 23
- B015 [player_season_runs] What was David Warner's run tally for IPL 2015? — 562
- B016 [bowler_season_wickets] What was Dwayne Bravo's wicket tally in IPL 2015? — 26
- B017 [season_sixes] How many sixes were hit across IPL 2007/08? — 622
- B018 [season_sixes] How many sixes were hit across IPL 2009? — 506
- B019 [season_sixes] How many sixes were hit across IPL 2009/10? — 585
- B020 [season_sixes] How many sixes were hit across IPL 2011? — 639
- B021 [all_time_runs] Who has the most runs in the IPL data, and how many? — Virat Kohli: 9336
- B022 [all_time_wickets] Who has the most wickets in the IPL data, and how many? — Yuzvendra Chahal: 233
- B023 [all_time_sixes] How many sixes were hit across all IPL seasons in these files? — 15755
- B024 [all_time_highest_total] What is the highest team innings total in the raw IPL files? — Sunrisers Hyderabad: 287 (2024)
- B025 [all_time_match_files] How many match files are in the raw IPL folder? — 1243
- B026 [all_time_sixes_leader] Who has hit the most sixes across these IPL seasons, and how many? — Chris Gayle: 357
- B027 [all_time_no_result_files] How many raw match files have no winner recorded? — 25
- B028 [all_time_super_over_matches] How many match files include a super over? — 16
- B029 [venue_match_count] How many matches are in the files for Wankhede Stadium, Mumbai? — 132
- B030 [venue_highest_total] What was the biggest innings total at M Chinnaswamy Stadium, Bengaluru? — Sunrisers Hyderabad: 287 (2024)
- B031 [player_runs_comparison] In IPL 2007/08, who scored more runs, Virat Kohli or Rohit Sharma? — Virat Kohli: 165; Rohit Sharma: 404; Rohit Sharma scored more
- B032 [player_runs_comparison] In IPL 2009, who scored more runs, MS Dhoni or Suresh Raina? — MS Dhoni: 332; Suresh Raina: 434; Suresh Raina scored more
- B033 [player_runs_comparison] In IPL 2009/10, who scored more runs, David Warner or Shikhar Dhawan? — David Warner: 282; Shikhar Dhawan: 191; David Warner scored more
- B034 [player_runs_comparison] In IPL 2011, who scored more runs, AB de Villiers or Chris Gayle? — AB de Villiers: 312; Chris Gayle: 608; Chris Gayle scored more
- B035 [player_runs_comparison] In IPL 2012, who scored more runs, KL Rahul or Ajinkya Rahane? — KL Rahul: 0; Ajinkya Rahane: 560; Ajinkya Rahane scored more
- B036 [team_season_wins] How many games did Mumbai Indians win in IPL 2026? — 4
- B037 [team_highest_total] What is Mumbai Indians' highest innings total in these IPL files? — 247
- B038 [team_best_season_wins] What is Mumbai Indians' highest win count in a single season? — 13 (2013)
- B039 [team_match_count] How many IPL match files include Mumbai Indians? — 291
- B040 [venue_match_count] How many IPL match files list M Chinnaswamy Stadium, Bengaluru? — 62

## Uncertainties and skips
- A super-over match is counted once in match-file totals. Super-over innings are excluded from every innings-derived batting, bowling, boundary and dot-ball aggregate.
- “No result” means `info.outcome` has no `winner` key; ties with an eliminator are counted as no-result under that specific definition.
- Venue questions use the exact `info.venue` string, and venue match counts include every raw match file at that ground.
- Any unavailable leader full name is recorded at low confidence for manual review.
