import contextlib
import json
import sys

# MCP is a standard way for AI apps to call tools.
# This server reads one JSON message per line from standard input.

TOOLS = [
    {
        "name": "cricket_stats",
        "description": "Calculate an IPL statistic, for example how many sixes KL Rahul hit in 2018.",
        "inputSchema": {
            "type": "object",
            "properties": {"question": {"type": "string", "minLength": 1, "maxLength": 500}},
            "required": ["question"],
        },
    },
    {
        "name": "cricket_lookup",
        "description": "Find a detail about one IPL match and return the source match.",
        "inputSchema": {
            "type": "object",
            "properties": {"question": {"type": "string", "minLength": 1, "maxLength": 500}},
            "required": ["question"],
        },
    },
]


class MCPServer:
    def __init__(self, assistant=None):
        self.assistant = assistant

    def get_assistant(self):
        if self.assistant is None:
            from src.answers import CricketAssistant
            from src.llm import GroqClient
            self.assistant = CricketAssistant(llm=GroqClient(enabled=False))
        return self.assistant

    def handle(self, message):
        method = message.get("method")
        request_id = message.get("id")
        if request_id is None:
            return None
        try:
            if method == "initialize":
                requested = (message.get("params") or {}).get("protocolVersion", "2024-11-05")
                result = {
                    "protocolVersion": requested,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "cricket-intelligence", "version": "1.0"},
                }
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": TOOLS}
            elif method == "tools/call":
                params = message.get("params") or {}
                name = params.get("name")
                question = (params.get("arguments") or {}).get("question")
                if name not in {"cricket_stats", "cricket_lookup"}:
                    raise ValueError("Unknown tool.")
                if not isinstance(question, str) or not question.strip() or len(question) > 500:
                    raise ValueError("Give a question between 1 and 500 characters.")
                mode = "stats" if name == "cricket_stats" else "lookup"
                with contextlib.redirect_stdout(sys.stderr):
                    answer = self.get_assistant().ask(question, mode=mode, use_llm=False)
                result = {
                    "content": [{"type": "text", "text": json.dumps(answer, ensure_ascii=False)}],
                    "isError": False,
                }
            else:
                return {
                    "jsonrpc": "2.0", "id": request_id,
                    "error": {"code": -32601, "message": f"Unknown method: {method}"},
                }
            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        except (ValueError, TypeError) as error:
            return {
                "jsonrpc": "2.0", "id": request_id,
                "error": {"code": -32602, "message": str(error)},
            }


def main():
    server = MCPServer()
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            message = json.loads(line)
        except ValueError:
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Invalid JSON."}}
        else:
            response = server.handle(message)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
