import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timezone

from src.answers import CricketAssistant, collect_usage, usage_summary
from src.config import ROOT
from src.llm import GROQ_URL, GroqClient
from src.retrieval.search import SearchEngine, file_hash, read_jsonl

QUESTIONS = ROOT / "evals/questions/set_h_heldout_v1.jsonl"
OUTPUT = ROOT / "evals/results/groq_heldout_v1.json"

JUDGE_PROMPT = """You check answers about IPL cricket.
Return a JSON object with these fields:
{"correct": true or false, "faithful": true or false, "reason": "one short sentence"}
correct: the answer answers the user's question and agrees with the reference answer. If the reference says the question is unanswerable, only a not-found answer is correct.
faithful: every factual claim in the answer is supported by the supplied evidence. A not-found answer is faithful if it makes no unsupported factual claim.
Judge faithfulness only against the supplied evidence, not against the reference answer."""


@contextmanager
def wait_for_rate_limits():
    # Groq can ask me to wait longer than the app's normal retries.
    original = urllib.request.urlopen

    def open_request(request, *args, **kwargs):
        if not isinstance(request, urllib.request.Request) or request.full_url != GROQ_URL:
            return original(request, *args, **kwargs)
        for attempt in range(11):
            try:
                return original(request, *args, **kwargs)
            except urllib.error.HTTPError as error:
                if error.code != 429 or attempt == 10:
                    raise
                try:
                    delay = float(error.headers.get("retry-after", ""))
                except (TypeError, ValueError):
                    delay = 15.0
                # A long wait usually means the daily limit. Keep partial results.
                if delay > 120:
                    raise
                delay = max(delay, 1.0) + 1.0
                print(f"Groq rate limit. Waiting {delay:.1f} seconds.", flush=True)
                time.sleep(delay)

    urllib.request.urlopen = open_request
    try:
        yield
    finally:
        urllib.request.urlopen = original


class RecordingClient(GroqClient):
    def __init__(self):
        super().__init__()
        self.records = []

    def complete(self, messages, max_tokens=700):
        record = {"messages": messages}
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0,
            "max_completion_tokens": max_tokens,
            "response_format": {"type": "json_object"},
        }
        key = hashlib.sha256(
            json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        path = self.cache_dir / f"{key}.json"
        record["cached"] = path.exists()
        try:
            content = super().complete(messages, max_tokens=max_tokens)
            record["response"] = content
            record["cache_key"] = key
            if path.exists():
                saved = json.loads(path.read_text(encoding="utf-8"))
                usage = saved.get("usage") or {}
                record["original_tokens"] = {
                    "input_tokens": usage.get("prompt_tokens", 0),
                    "output_tokens": usage.get("completion_tokens", 0),
                }
            return content
        except Exception as error:
            record["error"] = str(error)
            raise
        finally:
            self.records.append(record)


def save(data):
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUTPUT.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, OUTPUT)


def interrupted(records):
    for record in records:
        error = record.get("error", "")
        if error and error not in (
            "Groq returned an empty or invalid response.",
            "The LLM did not return valid JSON.",
            "The LLM did not return a JSON object.",
        ):
            return error
    return None


def main():
    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is not set. No Groq evaluation was run.")
    questions = read_jsonl(QUESTIONS)
    client = RecordingClient()
    assistant = CricketAssistant(engine=SearchEngine(), llm=client)
    judge = RecordingClient()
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

    partial = data.setdefault("partial", {})
    for version in ("v8", "v9", "v10", "auto"):
        if version in data["versions"]:
            continue
        rows = partial.setdefault(version, [])
        done = {r["id"] for r in rows}
        for q in questions:
            if q["id"] in done:
                continue
            client.records = []
            judge.records = []
            with collect_usage() as usage:
                if version == "auto":
                    result = assistant.ask(q["question"], mode="auto", use_llm=True)
                else:
                    result = assistant.ask(q["question"], mode="lookup", use_llm=True, version=version)
            records = list(client.records)
            error = interrupted(records)
            if error:
                save(data)
                raise SystemExit(f"Stopped at {version} {q['id']}: {error} Run again to resume with the cache.")
            evidence = [s.get("text") or s.get("title", "") for s in result.get("sources", [])]
            if q["type"] == "stats":
                evidence.insert(0, "SQL result: " + result["answer"] if result.get("method") == "sql" else "")
            reference = (
                q.get("gold_answer") if q["type"] == "lookup"
                else str(q.get("gold_value")) if q["type"] == "stats"
                else "Unanswerable. The correct response is not found."
            )
            try:
                with collect_usage() as judge_usage:
                    verdict = judge.json([
                        {"role": "system", "content": JUDGE_PROMPT},
                        {"role": "user", "content": json.dumps({
                            "question": q["question"],
                            "reference": reference,
                            "answer": result["answer"],
                            "evidence": evidence,
                        }, ensure_ascii=False)},
                    ])
            except Exception as error:
                save(data)
                raise SystemExit(f"Judge stopped at {version} {q['id']}: {error} Run again to resume with the cache.") from error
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
                "usage": result.get("usage", usage_summary(usage)),
                "judge": verdict,
                "judge_usage": usage_summary(judge_usage),
                "judge_records": [
                    {k: v for k, v in r.items() if k != "messages"} for r in judge.records
                ],
            })
            save(data)
            print(version, q["id"], result["method"], verdict, flush=True)
        data["versions"][version] = {
            "questions": len(rows),
            "correct": sum(r["judge"].get("correct") is True for r in rows),
            "faithful": sum(r["judge"].get("faithful") is True for r in rows),
            "llm_answers": sum(r["method"] == "llm" for r in rows),
            "per_question": rows,
        }
        partial.pop(version, None)
        if not partial:
            data.pop("partial", None)
        save(data)


if __name__ == "__main__":
    with wait_for_rate_limits():
        main()
