import argparse
import json

from evals.v1_evaluate_rag import QUESTIONS, load_results, save_results
from src.answers import CricketAssistant
from src.config import ROOT
from src.llm import GroqClient
from src.retrieval.search import read_jsonl


def main():
    parser = argparse.ArgumentParser(description="Check final answers and questions that should return not found.")
    parser.add_argument("--llm", action="store_true", help="Use Groq for a small sample.")
    parser.add_argument("--limit", type=int, default=5, help="Number of questions for the Groq sample.")
    parser.add_argument("--allow-long-run", action="store_true", help="Allow more than 10 Groq questions.")
    args = parser.parse_args()

    questions = read_jsonl(QUESTIONS)
    unanswerable = read_jsonl(ROOT / "evals/questions/set_c_unanswerable_v1.jsonl")
    data = load_results()

    if args.llm:
        if args.limit > 10 and not args.allow_long_run:
            raise SystemExit("Use --allow-long-run only after agreeing to a longer Groq run.")
        llm = GroqClient()
        if not llm.available:
            raise SystemExit("GROQ_API_KEY is not set. No Groq evaluation was run.")
        assistant = CricketAssistant(llm=llm)
        sample = questions[::max(1, len(questions) // args.limit)][:args.limit]
        for version in ("v8", "v10"):
            rows = []
            for q in sample:
                r = assistant.ask(q["question"], mode="lookup", use_llm=True, version=version)
                # The generated wording can differ, so count an answer as correct
                # when it cites a gold chunk and contains the numbers in the gold answer.
                import re
                cited = {s.get("chunk_id") for s in r["sources"]}
                gold_numbers = set(re.findall(r"\d+", q["gold_answer"]))
                answer_numbers = set(re.findall(r"\d+", r["answer"]))
                correct = (
                    r["status"] == "answered"
                    and bool(cited & set(q["gold_chunk_ids"]))
                    and gold_numbers <= answer_numbers
                    and r["method"] == "llm"
                )
                rows.append({"id": q["id"], "answer": r["answer"], "method": r["method"], "correct": correct})
            data["answers"][f"{version}-llm"] = {
                "name": f"{version} with Groq, small sample",
                "questions": len(rows),
                "correct": sum(r["correct"] for r in rows),
                "notes": "Automatic check of citation and numbers; review the saved answers too.",
                "per_question": rows,
            }
            print(version, data["answers"][f"{version}-llm"]["correct"], "/", len(rows))
    else:
        assistant = CricketAssistant(llm=GroqClient(enabled=False))
        rows = []
        for q in questions:
            r = assistant.ask(q["question"], use_llm=False)
            correct = (
                r["status"] == "answered"
                and q["gold_answer"] in r["answer"]
                and any(s["match_id"] == q["match_id"] for s in r["sources"])
            )
            rows.append({"id": q["id"], "status": r["status"], "answer": r["answer"], "correct": correct})
        data["answers"]["v10-extractive"] = {
            "name": "v10, answer copied from match text",
            "questions": len(rows),
            "correct": sum(r["correct"] for r in rows),
            "notes": "No LLM used.",
            "per_question": rows,
        }
        refused = []
        for q in unanswerable:
            r = assistant.ask(q["question"], use_llm=False)
            refused.append({
                "id": q["id"], "question": q["question"], "status": r["status"],
                "answer": r["answer"], "correct": r["status"] == "not_found",
            })
        data["answers"]["unanswerable"] = {
            "name": "Questions that should return not found",
            "questions": len(refused),
            "correct": sum(r["correct"] for r in refused),
            "notes": "Only an explicit not-found answer counts as correct.",
            "per_question": refused,
        }
        for key in ("v10-extractive", "unanswerable"):
            r = data["answers"][key]
            print(key, r["correct"], "/", r["questions"])
            for row in r["per_question"]:
                if not row["correct"]:
                    print(json.dumps(row, ensure_ascii=False))
    save_results(data)


if __name__ == "__main__":
    main()
