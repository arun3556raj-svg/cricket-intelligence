from facts_innings import bowler_dot_balls

innings = {"overs": [{"over": 0, "deliveries": [
    {"batter": "KL Rahul", "bowler": "Bumrah", "runs": {"batter": 0, "extras": 0, "total": 0}},
    {"batter": "KL Rahul", "bowler": "Bumrah", "runs": {"batter": 0, "extras": 1, "total": 1}, "extras": {"noballs": 1}},
    {"batter": "KL Rahul", "bowler": "Bumrah", "runs": {"batter": 0, "extras": 1, "total": 1}, "extras": {"wides": 1}},
]}]}

assert bowler_dot_balls(innings) == {"Bumrah": 1}
print("dot ball test passed")