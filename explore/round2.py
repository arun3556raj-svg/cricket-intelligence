innings = {
    "team": "Lucknow",
    "overs": [
        {"over": 0, "deliveries": [
            {"batter": "KL Rahul", "bowler": "Bumrah", "runs": {"batter": 4, "extras": 0, "total": 4}},
            {"batter": "KL Rahul", "bowler": "Bumrah", "runs": {"batter": 0, "extras": 1, "total": 1}, "extras": {"wides": 1}},
            {"batter": "KL Rahul", "bowler": "Bumrah", "runs": {"batter": 0, "extras": 0, "total": 0},
             "wickets": [{"kind": "bowled", "player_out": "KL Rahul"}]}
        ]},
        {"over": 1, "deliveries": [
            {"batter": "Pooran", "bowler": "Chahar", "runs": {"batter": 6, "extras": 0, "total": 6}},
            {"batter": "Pooran", "bowler": "Chahar", "runs": {"batter": 0, "extras": 0, "total": 0},
             "wickets": [{"kind": "run out", "player_out": "Pooran"}]},
            {"batter": "Hooda", "bowler": "Chahar", "runs": {"batter": 0, "extras": 0, "total": 0},
             "wickets": [{"kind": "retired hurt", "player_out": "Hooda"}]}
        ]}
    ]
}


bowler_wickets = {}

for over in innings["overs"]:
    for delivery in over["deliveries"]:
        if "wickets" in delivery:
            for wicket in delivery["wickets"]:
                if wicket["kind"] in ["caught", "bowled", "lbw", "caught and bowled", "stumped", "hit wicket"]:
                    bowler = delivery["bowler"]
                    if bowler in bowler_wickets:
                        bowler_wickets[bowler] += 1
                    else:
                        bowler_wickets[bowler] = 1

print(bowler_wickets)