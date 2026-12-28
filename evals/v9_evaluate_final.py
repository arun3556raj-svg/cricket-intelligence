import json
import subprocess
import time
from datetime import datetime, timezone

from evals.v1_evaluate_rag import summarize
from src.answers import CricketAssistant
from src.config import CHUNKS_PATH, ROOT
from src.llm import GroqClient
from src.retrieval.search import VERSIONS, SearchEngine, file_hash, read_jsonl

QUESTIONS = ROOT / "evals/questions/set_f_final_v1.jsonl"
OUTPUT = ROOT / "evals/results/final_20_v1.json"
TABLE = ROOT / "evals/results/final_20_v1.md"


def answer_correct(q, result):
    if q["type"] == "unanswerable":
        return result["status"] == "not_found"
    if result["status"] != "answered":
        return False
    if q["type"] == "stats":
        return result.get("value") == q["gold_value"]
    return (
        q["gold_answer"] in result["answer"]
        and any(s["match_id"] == q["match_id"] for s in result["sources"])
    )


def count(rows):
    return {"correct": sum(bool(r["correct"]) for r in rows), "questions": len(rows)}


def main():
    if OUTPUT.exists():
        raise SystemExit("The held-out set has already been run. I kept the first results.")
    questions = read_jsonl(QUESTIONS)
    lookup = [q for q in questions if q["type"] == "lookup"]
    engine = SearchEngine()
    assistant = CricketAssistant(engine=engine, llm=GroqClient(enabled=False))
    data = {
        "questions_sha256": file_hash(QUESTIONS),
        "chunks_sha256": file_hash(CHUNKS_PATH),
        "code_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "retrieval": {},
        "answers": {},
    }

    # Warm up models with a question outside the held-out set.
    engine.search("Who won CSK vs MI on 21 May 2013?", version="v10", k=10)

    for version in VERSIONS:
        rows = []
        answers = []
        for q in lookup:
            start = time.perf_counter()
            found = engine.search(q["question"], version=version, k=10)
            elapsed = (time.perf_counter() - start) * 1000
            ids = [c["chunk_id"] for c in found]
            position = next((i for i, cid in enumerate(ids, 1) if cid in q["gold_chunk_ids"]), None)
            rows.append({
                "id": q["id"], "category": q["category"], "rank": position,
                "retrieved": ids[:5], "ms": round(elapsed, 3),
            })
            result = assistant.ask(q["question"], mode="lookup", use_llm=False, version=version)
            answers.append({
                "id": q["id"], "type": q["type"], "category": q["category"],
                "status": result["status"], "answer": result["answer"],
                "correct": answer_correct(q, result),
            })
        data["retrieval"][version] = {
            "name": VERSIONS[version],
            "overall": summarize(rows),
            "groups": {g: summarize([r for r in rows if r["category"] == g]) for g in ("natural", "typo")},
            "per_question": rows,
        }
        data["answers"][version] = {
            **count(answers),
            "groups": {g: count([r for r in answers if r["category"] == g]) for g in ("natural", "typo")},
            "per_question": answers,
        }
        print(version, data["retrieval"][version]["overall"], "answers", count(answers), flush=True)

    auto = []
    for q in questions:
        result = assistant.ask(q["question"], mode="auto", use_llm=False)
        auto.append({
            "id": q["id"], "type": q["type"], "category": q["category"],
            "question": q["question"], "route": result["route"],
            "status": result["status"], "answer": result["answer"],
            "correct": answer_correct(q, result),
        })
    data["auto"] = {
        kind: count([r for r in auto if r["type"] == kind])
        for kind in ("lookup", "stats", "unanswerable")
    }
    data["auto"]["all"] = count(auto)
    data["auto_per_question"] = auto
    data["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Final test on 20 new questions",
        "",
        "I saved these 20 questions in a commit before running them. I ran every version once and kept the system unchanged.",
        "The answer column checks the answer copied from match text, without Groq.",
        "",
        "| Version | Method | Top-1 | Top-5 | MRR | Natural top-1 | Typo top-1 | Correct lookup answers |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for v, r in data["retrieval"].items():
        s = r["overall"]
        n, t = r["groups"]["natural"], r["groups"]["typo"]
        a = data["answers"][v]
        lines.append(
            f"| {v} | {r['name']} | {s['top1']}/{s['questions']} | {s['top5']}/{s['questions']} | "
            f"{s['mrr']:.3f} | {n['top1']}/{n['questions']} | {t['top1']}/{t['questions']} | "
            f"{a['correct']}/{a['questions']} |"
        )
    lines += ["", "## Chatbot with automatic routing", "", "| Questions | Correct |", "|---|---:|"]
    for kind, label in [
        ("lookup", "Match lookup"), ("stats", "Statistics"),
        ("unanswerable", "Should return not found"), ("all", "All"),
    ]:
        r = data["auto"][kind]
        lines.append(f"| {label} | {r['correct']}/{r['questions']} |")
    TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
