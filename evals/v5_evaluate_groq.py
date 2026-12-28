import json
import os
from datetime import datetime, timezone

from src.answers import CricketAssistant, collect_usage, usage_summary
from src.config import ROOT
from src.llm import GroqClient
from src.retrieval.search import SearchEngine, file_hash, read_jsonl

QUESTIONS = ROOT / "evals/questions/set_h_heldout_v1.jsonl"
OUTPUT = ROOT / "evals/results/groq_heldout_v1.json"

JUDGE_PROMPT = """You check answers about IPL cricket.
Return a JSON object with these fields:
{"correct": true or false, "faithful": true or false, "reason": "one short sentence"}
correct: the answer answers the user's question and agrees with the reference answer. If the reference says the question is unanswerable, only a not-found answer is correct.
faithful: every factual claim in the answer is supported by the supplied evidence. A not-found answer is faithful if it makes no unsupported factual claim.
Judge faithfulness only against the supplied evidence, not against the reference answer."""


class RecordingClient(GroqClient):
    def __init__(self):
        super().__init__()
        self.records = []

    def complete(self, messages, max_tokens=700):
        record = {"messages": messages}
        try:
            content = super().complete(messages, max_tokens=max_tokens)
            record["response"] = content
            return content
        except Exception as error:
            record["error"] = str(error)
            raise
        finally:
            self.records.append(record)


def main():
    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is not set. No Groq evaluation was run.")
    questions = read_jsonl(QUESTIONS)
    client = RecordingClient()
    assistant = CricketAssistant(engine=SearchEngine(), llm=client)
    judge = GroqClient()
    # This evaluation was requested for all 43 questions.
    client.max_calls = 500
    judge.max_calls = 500
    data = {
        "model": client.model,
        "questions_sha256": file_hash(QUESTIONS),
        "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "versions": {},
    }
    if OUTPUT.exists():
        data = json.loads(OUTPUT.read_text(encoding="utf-8"))

    for version in ("v8", "v9", "v10", "auto"):
        if version in data["versions"]:
            continue
        rows = []
        for q in questions:
            client.records = []
            with collect_usage() as usage:
                if version == "auto":
                    result = assistant.ask(q["question"], mode="auto", use_llm=True)
                else:
                    result = assistant.ask(q["question"], mode="lookup", use_llm=True, version=version)
            records = list(client.records)
            evidence = [s.get("text") or s.get("title", "") for s in result.get("sources", [])]
            if q["type"] == "stats":
                evidence.insert(0, "SQL result: " + result["answer"] if result.get("method") == "sql" else "")
            reference = (
                q.get("gold_answer") if q["type"] == "lookup"
                else str(q.get("gold_value")) if q["type"] == "stats"
                else "Unanswerable. The correct response is not found."
            )
            verdict = judge.json([
                {"role": "system", "content": JUDGE_PROMPT},
                {"role": "user", "content": json.dumps({
                    "question": q["question"],
                    "reference": reference,
                    "answer": result["answer"],
                    "evidence": evidence,
                }, ensure_ascii=False)},
            ])
            rows.append({
                "id": q["id"],
                "type": q["type"],
                "question": q["question"],
                "reference": reference,
                "status": result["status"],
                "method": result["method"],
                "answer": result["answer"],
                "sources": [s.get("chunk_id", s["match_id"]) for s in result.get("sources", [])],
                "llm_records": records,
                "usage": usage_summary(usage),
                "judge": verdict,
            })
            print(version, q["id"], result["method"], verdict, flush=True)
        data["versions"][version] = {
            "questions": len(rows),
            "correct": sum(r["judge"].get("correct") is True for r in rows),
            "faithful": sum(r["judge"].get("faithful") is True for r in rows),
            "llm_answers": sum(r["method"] == "llm" for r in rows),
            "per_question": rows,
        }
        OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
