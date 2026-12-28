import argparse
import json
import time
from datetime import datetime, timezone

import numpy as np

from src.config import CHUNKS_PATH, ROOT
from src.retrieval.search import VERSIONS, SearchEngine, file_hash, read_jsonl

QUESTIONS = ROOT / "evals" / "questions" / "set_a_lookup_v4.jsonl"
RESULTS = ROOT / "evals" / "results"


def summarize(rows):
    n = len(rows)
    if not n:
        return {"questions": 0}
    return {
        "questions": n,
        "top1": sum(r["rank"] == 1 for r in rows),
        "top5": sum(r["rank"] is not None and r["rank"] <= 5 for r in rows),
        "mrr": round(sum(1 / r["rank"] if r["rank"] else 0 for r in rows) / n, 4),
        "median_ms": round(float(np.median([r["ms"] for r in rows])), 2),
        "p95_ms": round(float(np.percentile([r["ms"] for r in rows], 95)), 2),
    }


def load_results():
    path = RESULTS / "results.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"retrieval": {}, "answers": {}, "stats": {}}


def save_results(data):
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "results.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    write_table(data)


def fraction(summary, key):
    if not summary or not summary.get("questions"):
        return "-"
    return f"{summary[key]}/{summary['questions']}"


def write_table(data):
    lines = [
        "# Evaluation results",
        "",
        "I measured every retrieval version on the same v4 lookup questions. "
        "Top-1 means the first result contains the answer. Top-5 means one of the first five does. "
        "MRR gives more credit when the first correct result is higher in the list, up to the tenth result.",
        "",
        "| Version | Method | Top-1 | Top-5 | MRR | Easy top-1 | Hard top-1 | Alias top-1 | Median ms |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for version in sorted(data["retrieval"], key=lambda v: int(v[1:]) if v[1:].isdigit() else 99):
        r = data["retrieval"][version]
        s = r["overall"]
        groups = r["groups"]
        lines.append(
            f"| {version} | {r['name']} | {fraction(s, 'top1')} | {fraction(s, 'top5')} | "
            f"{s['mrr']:.3f} | {fraction(groups.get('easy'), 'top1')} | "
            f"{fraction(groups.get('hard'), 'top1')} | {fraction(groups.get('alias'), 'top1')} | "
            f"{s['median_ms']:.1f} |"
        )
    if data.get("answers"):
        lines += [
            "",
            "## Answer checks",
            "",
            "| Version | Method | Questions | Correct | Notes |",
            "|---|---|---:|---:|---|",
        ]
        for key, r in data["answers"].items():
            lines.append(
                f"| {key} | {r['name']} | {r['questions']} | {r['correct']}/{r['questions']} | {r.get('notes', '')} |"
            )
    if data.get("stats"):
        lines += ["", "## Statistics and routing", "", "| Check | Correct |", "|---|---:|"]
        for key, r in data["stats"].items():
            lines.append(f"| {key} | {r['correct']}/{r['questions']} |")
    (RESULTS / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def evaluate(engine, version, questions):
    # Run one question first so model loading is not counted as search time.
    engine.search(questions[0]["question"], version=version, k=10)
    rows = []
    for q in questions:
        start = time.perf_counter()
        found = engine.search(q["question"], version=version, k=10)
        elapsed = (time.perf_counter() - start) * 1000
        ids = [c["chunk_id"] for c in found]
        position = next((i for i, cid in enumerate(ids, start=1) if cid in q["gold_chunk_ids"]), None)
        rows.append({
            "id": q["id"], "difficulty": q["difficulty"], "split": q.get("split"),
            "rank": position, "retrieved": ids[:5], "ms": round(elapsed, 3),
        })
    return {
        "name": VERSIONS[version],
        "overall": summarize(rows),
        "groups": {
            g: summarize([r for r in rows if r["difficulty"] == g])
            for g in ("easy", "hard", "alias")
        },
        "splits": {
            s: summarize([r for r in rows if r["split"] == s])
            for s in ("dev", "test")
        },
        "questions_file": QUESTIONS.name,
        "questions_sha256": file_hash(QUESTIONS),
        "chunks_sha256": file_hash(CHUNKS_PATH),
        "measured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "per_question": rows,
    }


def main():
    parser = argparse.ArgumentParser(description="Measure retrieval versions on the same questions.")
    parser.add_argument("--versions", nargs="+", default=["v1"], choices=list(VERSIONS))
    args = parser.parse_args()
    questions = read_jsonl(QUESTIONS)
    engine = SearchEngine()
    data = load_results()
    for version in args.versions:
        result = evaluate(engine, version, questions)
        data["retrieval"][version] = result
        save_results(data)
        print(version, json.dumps(result["overall"]), flush=True)


if __name__ == "__main__":
    main()
