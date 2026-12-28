import argparse
import csv
import json
import logging
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from src.answers import CricketAssistant
from src.config import ROOT
from src.llm import GroqClient
from src.retrieval.search import file_hash

OUTPUT = ROOT / "evals/results/final_v1.json"
TABLE = ROOT / "evals/results/final_v1.md"


def load_questions(path):
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or "question" not in reader.fieldnames:
                raise SystemExit("The CSV file needs a column named question.")
            rows = [
                {"question": (r.get("question") or "").strip(),
                 "expected": (r.get("expected") or "").strip()}
                for r in reader
            ]
    else:
        rows = [
            {"question": line.strip(), "expected": ""}
            for line in path.read_text(encoding="utf-8-sig").splitlines()
        ]
    rows = [r for r in rows if r["question"]]
    if not rows:
        raise SystemExit("The file has no questions.")
    return rows


class LLMFailures(logging.Handler):
    def __init__(self):
        super().__init__(level=logging.WARNING)
        self.failed = False

    def emit(self, record):
        if record.getMessage().startswith("Using text extraction because the LLM call failed"):
            self.failed = True


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def main():
    parser = argparse.ArgumentParser(
        description="Save answers to my final questions so I can check them myself."
    )
    parser.add_argument("questions", type=Path, help="Text file with one question per line, or a CSV file.")
    parser.add_argument("--llm", action="store_true", help="Use Groq to write lookup answers.")
    args = parser.parse_args()

    if OUTPUT.exists() or TABLE.exists():
        raise SystemExit("The final questions have already been run. I kept the first results.")
    questions = load_questions(args.questions)
    llm = GroqClient(enabled=args.llm)
    if args.llm and not llm.available:
        raise SystemExit("GROQ_API_KEY is not set. No final evaluation was run.")

    assistant = CricketAssistant(llm=llm)
    failures = LLMFailures()
    logger = logging.getLogger("cricket.answers")
    logger.addHandler(failures)
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = []
    try:
        for number, q in enumerate(questions, 1):
            result = assistant.ask(q["question"], mode="auto", use_llm=args.llm)
            if failures.failed:
                raise SystemExit(
                    f"Groq failed on question {number}. I didn't save a final result. "
                    "Run the same command again to reuse cached responses."
                )
            rows.append({
                "number": number,
                **q,
                "status": result["status"],
                "answer": result["answer"],
                "route": result["route"],
                "method": result["method"],
                "sources": [
                    {"title": s["title"], "chunk_id": s.get("chunk_id"), "match_id": s["match_id"]}
                    for s in result.get("sources", [])
                ],
                "usage": result.get("usage", {}),
                "correct": None,
            })
            print(f"{number}. {result['answer']}", flush=True)
    finally:
        logger.removeHandler(failures)

    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    data = {
        "questions_file": args.questions.name,
        "questions_sha256": file_hash(args.questions),
        "code_commit": commit,
        "started_at": started,
        "finished_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "use_llm": args.llm,
        "answers": rows,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Final questions",
        "",
        "I saved these answers without changing the system. I need to check each answer myself.",
        "",
        "| Number | Question | Expected answer | My app's answer | Source |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        sources = "; ".join(dict.fromkeys(s["title"] for s in r["sources"][:3]))
        if len(r["sources"]) > 3:
            sources += f"; and {len(r['sources']) - 3} more"
        lines.append(
            f"| {r['number']} | {cell(r['question'])} | {cell(r['expected'])} | "
            f"{cell(r['answer'])} | {cell(sources)} |"
        )
    TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Saved {len(rows)} answers to {TABLE}")


if __name__ == "__main__":
    main()
