import hashlib
import json
import random
import re
from datetime import date

from src.config import CHUNKS_PATH, ROOT
from src.data.build_database import connect

QUESTIONS = ROOT / "evals" / "questions"


def read(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def split_for(match_id):
    # Keep questions about the same match on the same side of the split.
    value = int(hashlib.sha256(str(match_id).encode("utf-8")).hexdigest(), 16)
    return "dev" if value % 2 == 0 else "test"


SHORT = {
    "Chennai Super Kings": "CSK",
    "Mumbai Indians": "MI",
    "Royal Challengers Bangalore": "RCB",
    "Royal Challengers Bengaluru": "RCB",
    "Kolkata Knight Riders": "KKR",
    "Sunrisers Hyderabad": "SRH",
    "Rajasthan Royals": "RR",
    "Delhi Capitals": "DC",
    "Punjab Kings": "PBKS",
    "Gujarat Titans": "GT",
    "Lucknow Super Giants": "LSG",
}


def main():
    chunks = read(CHUNKS_PATH)
    by_match = {}
    for c in chunks:
        by_match.setdefault(c["match_id"], []).append(c)
    conn = connect()
    matches = {r["match_id"]: dict(r) for r in conn.execute("SELECT * FROM matches")}
    conn.close()

    rows = []
    for old in read(QUESTIONS / "set_a_lookup_v3.jsonl"):
        q = dict(old)
        q["question"] = q["question"].replace("Koilkata", "Kolkata")
        if q["id"] in {"A054", "A057", "A060", "A061", "A063", "A069"}:
            year = matches[q["match_id"]]["year"]
            q["question"] = f"In IPL {year}, " + q["question"][0].lower() + q["question"][1:]
        q["answerable"] = True
        rows.append(q)

    used = {q["match_id"] for q in rows}
    candidates = [
        m for m in matches.values()
        if m["match_id"] not in used and m["team1"] in SHORT and m["team2"] in SHORT
        and len(by_match.get(m["match_id"], [])) == 3
    ]
    candidates.sort(key=lambda m: m["match_id"])
    rng = random.Random(2026)
    selected = rng.sample(candidates, 12)
    for n, m in enumerate(selected, start=71):
        a, b = SHORT[m["team1"]], SHORT[m["team2"]]
        d = date.fromisoformat(m["date"])
        when = f"{d.day} {d.strftime('%B %Y')}"
        cs = by_match[m["match_id"]]
        kind = n % 3
        if kind == 0:
            question = f"Who won {a} vs {b} on {when}?"
            answer = m["result"]
            field = "result"
        elif kind == 1:
            inn = cs[1]
            body = inn["text"].split(". ", 2)[-1]
            team = next(t for t in (m["team1"], m["team2"]) if body.startswith(t))
            found = re.search(r"\. ([^.]+? hit \d+ fours? and \d+ six(?:es)?\.)", body)
            answer = found.group(1)
            question = f"How many boundaries did {SHORT.get(team, team)} hit against {SHORT[m['team2'] if team == m['team1'] else m['team1']]} on {when}?"
            field = "boundaries"
        else:
            question = f"{a} v {b}, {when}: who won the toss?"
            decision = "bowl" if m["toss_decision"] == "field" else "bat"
            answer = f"{m['toss_winner']} won the toss and chose to {decision} first."
            field = "toss"
        gold = [c["chunk_id"] for c in cs if answer in c["text"]]
        if not gold:
            raise ValueError(f"No chunk contains the answer: {answer}")
        rows.append({
            "id": f"A{n:03d}", "question": question, "gold_answer": answer,
            "gold_chunk_ids": gold, "match_id": m["match_id"],
            "field_type": field, "difficulty": "alias", "answerable": True,
        })

    for q in rows:
        q["split"] = split_for(q["match_id"])
        available = {c["chunk_id"]: c for c in by_match[q["match_id"]]}
        if not all(g in available and q["gold_answer"] in available[g]["text"] for g in q["gold_chunk_ids"]):
            raise ValueError(f"Check the gold answer for {q['id']}")
    write(QUESTIONS / "set_a_lookup_v4.jsonl", rows)

    unanswerable = [
        "Who won the IPL 2035 final?",
        "How many sixes did KL Rahul hit in IPL 2030?",
        "Who won the Mumbai Indians vs Chennai Super Kings match on 1 January 2018?",
        "What is the capital of France?",
        "How many runs did KL Rahul score in the 2023 Cricket World Cup?",
        "Who won the toss in the IPL match on Mars in 2018?",
        "How many runs did Zyx Qwerty score in IPL 2019?",
        "What was the ticket price for the Mumbai Indians match in IPL 2018?",
    ]
    write(QUESTIONS / "set_c_unanswerable_v1.jsonl", [
        {"id": f"C{i:03d}", "question": q, "answerable": False}
        for i, q in enumerate(unanswerable, start=1)
    ])
    print(len(rows), "lookup questions written")
    print(len(unanswerable), "unanswerable questions written")


if __name__ == "__main__":
    main()
