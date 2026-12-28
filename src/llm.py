import contextvars
import hashlib
import json
import logging
import os
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from src.config import ROOT

logger = logging.getLogger("cricket.llm")
usage_log = contextvars.ContextVar("usage_log", default=None)
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-20b"


def load_env(path=ROOT / ".env"):
    if not Path(path).exists():
        return
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


load_env()


class LLMUnavailable(Exception):
    pass


def record_usage(item):
    items = usage_log.get()
    if items is not None:
        items.append(item)


class GroqClient:
    def __init__(self, cache_dir=None, enabled=True):
        self.cache_dir = Path(cache_dir or os.environ.get("LLM_CACHE_DIR", ROOT / ".cache" / "llm"))
        self.enabled = enabled
        self.model = os.environ.get("GROQ_MODEL", DEFAULT_MODEL)
        self.lock = threading.Lock()
        self.calls = 0
        self.max_calls = int(os.environ.get("LLM_MAX_CALLS", "100"))

    @property
    def available(self):
        return self.enabled and bool(os.environ.get("GROQ_API_KEY"))

    def complete(self, messages, max_tokens=700):
        if not self.enabled:
            raise LLMUnavailable("LLM calls are turned off.")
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
        if path.exists():
            try:
                saved = json.loads(path.read_text(encoding="utf-8"))
                record_usage({
                    "model": self.model, "cached": True,
                    "input_tokens": 0, "output_tokens": 0, "estimated_cost_usd": 0.0,
                })
                return saved["content"]
            except (OSError, ValueError, KeyError):
                logger.warning("Could not read cached LLM response %s", key)

        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise LLMUnavailable("GROQ_API_KEY is not set.")
        with self.lock:
            if self.calls >= self.max_calls:
                raise LLMUnavailable("The LLM call limit for this process has been reached.")
            self.calls += 1

        request = urllib.request.Request(
            GROQ_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "cricket-intelligence/1.0",
            },
            method="POST",
        )
        data = None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    data = json.loads(response.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as error:
                if error.code in (429, 500, 502, 503, 504) and attempt < 2:
                    time.sleep(2 ** attempt)
                    continue
                raise LLMUnavailable(f"Groq returned HTTP {error.code}.") from error
            except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
                raise LLMUnavailable("Could not reach Groq.") from error
        try:
            content = data["choices"][0]["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise ValueError("empty response")
        except (KeyError, IndexError, TypeError, ValueError) as error:
            raise LLMUnavailable("Groq returned an empty or invalid response.") from error

        usage = data.get("usage") or {}
        input_tokens = int(usage.get("prompt_tokens", 0))
        output_tokens = int(usage.get("completion_tokens", 0))
        record_usage({
            "model": self.model,
            "cached": False,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "estimated_cost_usd": estimate_cost(input_tokens, output_tokens),
        })
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(f".{threading.get_ident()}.tmp")
        temp.write_text(
            json.dumps({"content": content, "model": self.model, "usage": usage}, ensure_ascii=False),
            encoding="utf-8",
        )
        os.replace(temp, path)
        return content

    def json(self, messages, max_tokens=700):
        content = self.complete(messages, max_tokens=max_tokens)
        try:
            result = json.loads(content)
        except ValueError as error:
            raise LLMUnavailable("The LLM did not return valid JSON.") from error
        if not isinstance(result, dict):
            raise LLMUnavailable("The LLM did not return a JSON object.")
        return result


def estimate_cost(input_tokens, output_tokens):
    # Prices are optional because they change. Leave them unset if unknown.
    try:
        input_price = os.environ.get("LLM_INPUT_USD_PER_MILLION")
        output_price = os.environ.get("LLM_OUTPUT_USD_PER_MILLION")
        if input_price is None or output_price is None:
            return None
        return (input_tokens * float(input_price) + output_tokens * float(output_price)) / 1_000_000
    except ValueError:
        return None
