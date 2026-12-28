innings = {
    "overs": [
        {"over": 0, "deliveries": [
            {"runs": {"total": 1}, "extras": {"wides": 1}},
            {"runs": {"total": 2}, "extras": {"byes": 2}},
            {"runs": {"total": 0}}
        ]},
        {"over": 1, "deliveries": [
            {"runs": {"total": 2}, "extras": {"noballs": 1}},
            {"runs": {"total": 7}, "extras": {"wides": 2}},
            {"runs": {"total": 2}, "extras": {"legbyes": 2}},
            {"runs": {"total": 5}, "extras": {"penalty": 5}}
        ]}
    ]
}

def extras(innings):
    kinds = {"wides": 0, "noballs": 0, "byes": 0, "legbyes": 0, "penalty": 0}
    for over in innings["overs"]:
        for delivery in over["deliveries"]:
            for kind in delivery.get("extras", {}):
                kinds[kind] += delivery["extras"][kind]
    return kinds
print(extras(innings))

