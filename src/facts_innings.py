# Facts about one innings (one team's turn to bat).

def wickets_lost(innings):
    lost = 0
    for over in innings["overs"]:
        for delivery in over["deliveries"]:
            if "wickets" in delivery:
                for wicket in delivery["wickets"]:
                    if wicket["kind"] != "retired hurt":
                        lost += 1
    return lost


def total_runs(innings):
    total = 0
    for over in innings["overs"]:
        for delivery in over["deliveries"]:
            total += delivery["runs"]["total"]
    return total


def split_innings(innings_list):
    main = []
    super = []
    for innings in innings_list:
        if innings.get("super_over"):
            super.append(innings)
        else:
            main.append(innings)
    return main, super


def batter_runs(innings):
    runs = {}
    for over in innings["overs"]:
        for delivery in over["deliveries"]:
            batter = delivery["batter"]
            scored = delivery["runs"]["batter"]
            if batter in runs:
                runs[batter] += scored
            else:
                runs[batter] = scored
    return runs


BOWLER_KINDS = ["caught", "bowled", "lbw", "caught and bowled", "stumped", "hit wicket"]

def bowler_wickets(innings):
    taken = {}
    for over in innings["overs"]:
        for delivery in over["deliveries"]:
            if "wickets" in delivery:
                for wicket in delivery["wickets"]:
                    if wicket["kind"] in BOWLER_KINDS:
                        bowler = delivery["bowler"]
                        if bowler in taken:
                            taken[bowler] += 1
                        else:
                            taken[bowler] = 1
    return taken

def bowler_dot_balls(innings):
    dots = {}
    for over in innings["overs"]:
        for delivery in over["deliveries"]:
            extras = delivery.get("extras", {})
            is_dot = delivery["runs"]["batter"] == 0 and "wides" not in extras and "noballs" not in extras
            bowler = delivery["bowler"]
            if bowler not in dots:
                dots[bowler] = 0
            if is_dot:
                dots[bowler] += 1
    return dots

def top_dot_bowlers(innings):
    return highest(bowler_dot_balls(innings))

def highest(counts):
    best = -1
    names = []
    for name in counts:
        if counts[name] > best:
            best = counts[name]
            names = [name]
        elif counts[name] == best:
            names.append(name)
    return names, best

def top_scorers(innings):
    return highest(batter_runs(innings))

def top_bowlers(innings):
    return highest(bowler_wickets(innings))


def powerplay_score(innings):
    runs = 0
    wickets = 0
    for over in innings["overs"]:
        if over["over"] > 5:
            continue
        for delivery in over["deliveries"]:
            runs += delivery["runs"]["total"]
            if "wickets" in delivery:
                for wicket in delivery["wickets"]:
                    if wicket["kind"] != "retired hurt":
                        wickets += 1
    return runs, wickets

def reached_over_six(innings):
    for over in innings["overs"]:
        if over["over"] == 5:
            return True
    return False


def boundary_counts(innings):
    fours = 0
    sixes = 0
    for over in innings["overs"]:
        for delivery in over["deliveries"]:
            if "non_boundary" in delivery["runs"]:
                continue
            scored = delivery["runs"]["batter"]
            if scored == 4:
                fours += 1
            elif scored == 6:
                sixes += 1
    return fours, sixes

def extras_breakdown(innings):
    kinds = {"wides": 0, "noballs": 0, "byes": 0, "legbyes": 0, "penalty": 0}
    for over in innings["overs"]:
        for delivery in over["deliveries"]:
            for kind in delivery.get("extras", {}):
                kinds[kind] += delivery["extras"][kind]
    return kinds


def total_dot_balls(innings):
    counts = bowler_dot_balls(innings)
    total = 0
    for bowler in counts:
        total += counts[bowler]
    return total