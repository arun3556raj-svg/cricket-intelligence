import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))



from src.data.sentences import (result_sentence, toss_sentence, player_of_match_sentence,
                       officials_sentence, top_scorer_sentence, top_bowler_sentence,
                       innings_paragraph, boundary_counts, total_runs)

from src.data.facts_innings import split_innings, wickets_lost, batter_runs, extras_breakdown

ok = 0
problems = []

for path in (ROOT / "data/raw").glob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    try:
        info = data["info"]
        result_sentence(info)
        toss_sentence(info)
        player_of_match_sentence(info)
        officials_sentence(info)
        main, supers = split_innings(data["innings"])
        for innings in main:
            wickets_lost(innings)
            top_scorer_sentence(innings)
            top_bowler_sentence(innings)
            innings_paragraph(innings)
            fours, sixes = boundary_counts(innings)
            assert sum(batter_runs(innings).values()) + sum(extras_breakdown(innings).values()) == total_runs(innings), "batter runs plus extras differ from total"
            assert 4 * fours + 6 * sixes <= total_runs(innings), "boundary runs exceed total"
        ok += 1
    except Exception as error:
        problems.append((path.stem, repr(error)))

print(ok, "matches ok")
print(len(problems), "problems")
for item in problems[:10]:
    print(item)