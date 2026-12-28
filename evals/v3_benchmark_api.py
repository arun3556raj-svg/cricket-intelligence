import json
import platform
import time

import numpy as np
from fastapi.testclient import TestClient

from src.answers import CricketAssistant
from src.api.app import create_app
from src.config import ROOT
from src.llm import GroqClient

QUESTIONS = [
    "How many sixes did KL Rahul hit in 2018?",
    "Who won CSK vs MI on 21 May 2013?",
    "How many runs did Virat Kohli score in IPL 2016?",
    "Who was player of the match when Mumbai Indians played Kolkata Knight Riders on 22 March 2010?",
    "Who won the IPL 2035 final?",
]


def main():
    start = time.perf_counter()
    assistant = CricketAssistant(llm=GroqClient(enabled=False))
    assistant.engine.load_dense()
    assistant.engine.load_reranker()
    startup = time.perf_counter() - start

    rows = []
    with TestClient(create_app(assistant)) as client:
        client.post("/api/ask", json={"question": QUESTIONS[1], "use_llm": False})
        for _ in range(3):
            for question in QUESTIONS:
                begin = time.perf_counter()
                response = client.post("/api/ask", json={"question": question, "use_llm": False})
                elapsed = (time.perf_counter() - begin) * 1000
                response.raise_for_status()
                data = response.json()
                rows.append({
                    "question": question, "route": data["route"],
                    "status": data["status"], "ms": round(elapsed, 2),
                    "usage": data["usage"],
                })

    def summary(selected):
        values = [r["ms"] for r in selected]
        return {
            "requests": len(values),
            "median_ms": round(float(np.median(values)), 2),
            "p95_ms": round(float(np.percentile(values, 95)), 2),
        }

    report = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "startup_seconds": round(startup, 2),
        "all": summary(rows),
        "stats": summary([r for r in rows if r["route"] == "stats"]),
        "lookup": summary([r for r in rows if r["route"] == "lookup"]),
        "llm_calls": sum(r["usage"]["llm_calls"] for r in rows),
        "rows": rows,
    }
    path = ROOT / "evals/results/api_benchmark.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
