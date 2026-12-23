match = {
    "info": {"teams": ["Lucknow", "Mumbai"], "overs": 20},
    "innings": [
        {
            "team": "Lucknow",
            "overs": [
                {"over": 0, "deliveries": [
                    {"batter": "KL Rahul", "bowler": "Bumrah", "runs": {"batter": 4, "extras": 0, "total": 4}},
                    {"batter": "KL Rahul", "bowler": "Bumrah", "runs": {"batter": 0, "extras": 1, "total": 1}}
                ]},
                {"over": 1, "deliveries": [
                    {"batter": "Pooran", "bowler": "Chahar", "runs": {"batter": 6, "extras": 0, "total": 6}}
                ]}
            ]
        }
    ]
}


totals = {}

innings = match["innings"][0]
for over in innings["overs"]:
    for delivery in over["deliveries"]:
        batter = delivery["batter"]
        runs = delivery["runs"]["batter"]
        if batter in totals:
            totals[batter] += runs
        else:
            totals[batter] = runs
        totals[batter] = totals.get(batter, 0) + runs
print(totals)
        