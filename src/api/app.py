import html
import json
import logging
import os
import threading
import time
import uuid
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.config import MATCHES_PATH, ROOT
from src.data.build_database import connect

logger = logging.getLogger("cricket.api")


def setup_logging():
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)


class HistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=2000)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    mode: Literal["auto", "agent"] = "auto"
    use_llm: bool = True
    history: list[HistoryItem] = Field(default_factory=list, max_length=10)


class RateLimiter:
    def __init__(self, limit, window=60):
        self.limit = limit
        self.window = window
        self.events = defaultdict(deque)
        self.lock = threading.Lock()

    def allow(self, key):
        now = time.monotonic()
        with self.lock:
            events = self.events[key]
            while events and now - events[0] >= self.window:
                events.popleft()
            if len(events) >= self.limit:
                return False
            events.append(now)
            if len(self.events) > 10000:
                for k in list(self.events):
                    if not self.events[k] or now - self.events[k][-1] >= self.window:
                        del self.events[k]
            return True


def create_app(assistant=None):
    setup_logging()

    @asynccontextmanager
    async def lifespan(app):
        if app.state.assistant is None:
            from src.answers import CricketAssistant
            app.state.assistant = CricketAssistant()
            if os.environ.get("PRELOAD_MODELS", "1") == "1":
                app.state.assistant.engine.load_dense()
                app.state.assistant.engine.load_reranker()
        yield

    app = FastAPI(title="Cricket Intelligence", lifespan=lifespan)
    app.state.assistant = assistant
    limiter = RateLimiter(int(os.environ.get("RATE_LIMIT_PER_MINUTE", "30")))
    model_lock = threading.Lock()
    metrics = {"requests": 0, "errors": 0, "llm_calls": 0, "cached_calls": 0,
               "input_tokens": 0, "output_tokens": 0}
    metrics_lock = threading.Lock()

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        request_id = uuid.uuid4().hex[:12]
        request.state.request_id = request_id
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            logger.exception(json.dumps({"event": "request_error", "request_id": request_id}))
            response = JSONResponse(
                status_code=500,
                content={"detail": "Something went wrong while answering. Try again.", "request_id": request_id},
            )
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        with metrics_lock:
            metrics["requests"] += 1
            if response.status_code >= 500:
                metrics["errors"] += 1
        logger.info(json.dumps({
            "event": "request", "request_id": request_id, "method": request.method,
            "path": request.url.path, "status": response.status_code, "latency_ms": elapsed,
        }))
        return response

    def get_assistant():
        if app.state.assistant is None:
            raise HTTPException(status_code=503, detail="The assistant is starting.")
        return app.state.assistant

    @app.get("/api/health")
    def health():
        a = get_assistant()
        conn = connect()
        try:
            meta = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM metadata")}
        finally:
            conn.close()
        return {
            "status": "ok",
            "matches": int(meta["match_count"]),
            "first_date": meta["first_date"],
            "last_date": meta["last_date"],
            "llm_available": a.llm.available,
        }

    @app.get("/api/metrics")
    def get_metrics():
        with metrics_lock:
            return dict(metrics)

    @app.post("/api/ask")
    def ask(body: AskRequest, request: Request):
        question = body.question.strip()
        if not question:
            raise HTTPException(status_code=422, detail="Write a question first.")
        client = request.client.host if request.client else "unknown"
        if not limiter.allow(client):
            raise HTTPException(status_code=429, detail="Too many questions. Wait a minute and try again.")
        a = get_assistant()
        start = time.perf_counter()
        with model_lock:
            result = a.ask(
                question, mode=body.mode, use_llm=body.use_llm,
                history=[h.model_dump() for h in body.history],
            )
        result["latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
        result["request_id"] = request.state.request_id
        usage = result.get("usage", {})
        with metrics_lock:
            for key in ("llm_calls", "cached_calls", "input_tokens", "output_tokens"):
                metrics[key] += usage.get(key, 0)
        logger.info(json.dumps({
            "event": "answer", "request_id": request.state.request_id,
            "route": result["route"], "status": result["status"],
            "method": result["method"], "latency_ms": result["latency_ms"],
            **usage,
        }))
        return result

    match_cache = {}

    @app.get("/api/matches/{match_id}")
    def get_match(match_id: str, request: Request):
        a = get_assistant()
        if match_id not in a.engine._matches:
            raise HTTPException(status_code=404, detail="Match not found.")
        if not match_cache:
            with open(MATCHES_PATH, encoding="utf-8") as f:
                for line in f:
                    row = json.loads(line)
                    match_cache[row["match_id"]] = row["text"]
        data = {**a.source(match_id), "text": match_cache.get(match_id, "")}
        if "text/html" in request.headers.get("accept", ""):
            paragraphs = "".join(f"<p>{html.escape(line)}</p>" for line in data["text"].splitlines())
            return HTMLResponse(
                '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width, initial-scale=1">'
                f"<title>{html.escape(data['title'])}</title>"
                '<link rel="stylesheet" href="/style.css"></head><body><main>'
                '<p><a href="/">Back to questions</a></p>'
                f"<h1>{html.escape(data['title'])}</h1>{paragraphs}"
                f"<footer>Cricsheet match ID: {html.escape(match_id)}</footer>"
                "</main></body></html>"
            )
        return data

    app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="web")
    return app


app = create_app()
