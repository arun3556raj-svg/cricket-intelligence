import json
import re

from evals.v1_evaluate_rag import load_results, save_results
from src.aliases import PLAYER_NAMES
from src.config import ROOT
from src.entities import EntityResolver, normalize
from src.routing.router import rule_route
from src.stats.query import StatsEngine

QUESTIONS = ROOT / "evals" / "questions"


def numbers(text):
    return [int(n) for n in re.findall(r"\d+", str(text))]


def matches_gold(gold, result):
    if result["status"] != "answered":
        return False
    value = result["value"]
    if isinstance(value, int):
        if re.fullmatch(r"\d+", gold.strip()):
            return value == int(gold)
        # Highest team innings: "Sunrisers Hyderabad: 287 (IPL 2024)"
        m = re.search(r":\s*(\d+)", gold)
        return bool(m and value == int(m.group(1)) and normalize(gold.split(":")[0]) in normalize(result["answer"]))
    if isinstance(value, dict) and "leaders" in value:
        leader, amount = gold.rsplit(":", 1)
        leader = PLAYER_NAMES.get(leader.strip(), leader.strip())
        return normalize(leader) in [normalize(n) for n in value["leaders"]] and value["amount"] == int(amount)
    if isinstance(value, dict):
        expected = {}
        for part in gold.split(";")[:2]:
            if ":" in part:
                name, amount = part.rsplit(":", 1)
                expected[normalize(name)] = int(amount.strip())
        actual = {normalize(k): v for k, v in value.items()}
        return expected == actual
    return False


def main():
    resolver = EntityResolver()
    stats = StatsEngine(resolver)
    rows = []
    for variant in ("question_fan_name", "question_cricsheet_name"):
        for line in (QUESTIONS / "set_b_stats_v3.jsonl").read_text(encoding="utf-8").splitlines():
            q = json.loads(line)
            question = q[variant]
            info = resolver.resolve(question)
            result = stats.answer(question, info)
            rows.append({
                "id": q["id"], "variant": variant, "question": question,
                "gold": q["gold_answer"], "answer": result["answer"],
                "correct": matches_gold(q["gold_answer"], result),
                "route": rule_route(question, info),
            })

    routing_correct = 0
    routing_total = 0
    for r in rows:
        if r["variant"] == "question_fan_name":
            routing_total += 1
            routing_correct += r["route"] == "stats"
    for line in (QUESTIONS / "set_a_lookup_v4.jsonl").read_text(encoding="utf-8").splitlines():
        q = json.loads(line)
        routing_total += 1
        routing_correct += rule_route(q["question"], resolver.resolve(q["question"])) == "lookup"

    external = json.loads((QUESTIONS / "external_stats_v1.json").read_text(encoding="utf-8"))
    checked = []
    for item in external:
        result = stats.answer(item["question"])
        checked.append({
            **item, "actual": result["value"],
            "correct": result["status"] == "answered" and result["value"] == item["external_value"],
        })

    data = load_results()
    for variant, label in [
        ("question_fan_name", "Set B v3, fan names"),
        ("question_cricsheet_name", "Set B v3, Cricsheet names"),
    ]:
        selected = [r for r in rows if r["variant"] == variant]
        data["stats"][label] = {"correct": sum(r["correct"] for r in selected), "questions": len(selected)}
    data["stats"]["Rule-based routing"] = {"correct": routing_correct, "questions": routing_total}
    data["stats"]["External statistics checks"] = {
        "correct": sum(r["correct"] for r in checked), "questions": len(checked)
    }
    save_results(data)
    (ROOT / "evals/results/stats_details.json").write_text(
        json.dumps({"stats": rows, "external": checked}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# Checking statistics against outside sources",
        "",
        "I checked these answers against published pages, because my Set B answers were calculated from my own data.",
        "",
        "| Check | My answer | Outside value | Same? | Source |",
        "|---|---:|---:|---|---|",
    ]
    for r in checked:
        lines.append(
            f"| {r['label']} | {r['actual']} | {r['external_value']} | "
            f"{'yes' if r['correct'] else 'no'} | [source]({r['source']}) |"
        )
    lines += ["", "Checked on 28 December 2026.", ""]
    for r in checked:
        if not r["correct"]:
            lines.append(f"- {r['label']}: {r.get('note', 'The values differ.')}")
    (ROOT / "docs/external_checks.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    for k, v in data["stats"].items():
        print(k, v)
    for r in rows:
        if not r["correct"]:
            print("DIFF", r["id"], r["variant"], r["gold"], "=>", r["answer"])


if __name__ == "__main__":
    main()
