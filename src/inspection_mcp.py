"""Small, read-only newline JSON-RPC server over stdio."""

import json
import sys
from common import RUNS, confined, identifier
from inspectors import overview, load, compare

TOOLS = {
    "house_inspect": (
        "Inspect run status, coverage and verified package identity",
        ["run"],
    ),
    "house_trace": (
        "Return claim IDs, evidence offsets and reuse locations without source text",
        ["run", "claim"],
    ),
    "house_diff": (
        "List changed and unchanged blocks across two verified editions",
        ["old", "new"],
    ),
}


def run(key):
    return confined(RUNS, identifier(key))


def query(name, args):
    if set(args) != set(TOOLS[name][1]):
        raise ValueError("Unexpected arguments")
    if name == "house_inspect":
        return overview(run(args["run"]))
    if name == "house_trace":
        data = load(run(args["run"]))
        key = identifier(args["claim"])
        return {
            "claim": key,
            "uses": data["reuses"][key],
            "sources": [
                {k: e[k] for k in ("source", "start", "end", "sha256")}
                for e in data["claims"][key]["evidence"]
            ],
        }
    delta = compare(run(args["old"]), run(args["new"]))
    delta["changed"] = list(delta["changed"])
    return delta


def reply(request):
    if "id" not in request:
        return None
    msg = {"jsonrpc": "2.0", "id": request["id"]}
    method = request.get("method")
    if method == "initialize":
        result = {
            "protocolVersion": "2025-06-18",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "publishing-house", "version": "1.0.0"},
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {
            "tools": [
                {
                    "name": name,
                    "description": desc,
                    "inputSchema": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {k: {"type": "string"} for k in keys},
                        "required": keys,
                    },
                    "annotations": {"readOnlyHint": True},
                }
                for name, (desc, keys) in TOOLS.items()
            ]
        }
    elif method == "tools/call":
        try:
            params = request["params"]
            text = json.dumps(
                query(params["name"], params["arguments"]), separators=(",", ":")
            )
            if len(text) > 65536:
                raise ValueError("Large result")
            result = {"content": [{"type": "text", "text": text}]}
        except (KeyError, IndexError, TypeError, ValueError, OSError):
            result = {
                "isError": True,
                "content": [
                    {
                        "type": "text",
                        "text": "Cannot inspect this request. Verify the local run and identifiers.",
                    }
                ],
            }
    else:
        return {**msg, "error": {"code": -32601, "message": "Method not found"}}
    return {**msg, "result": result}


if __name__ == "__main__":
    while line := sys.stdin.buffer.readline(65537):
        if len(line) > 65536:
            break
        try:
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError()
            output = reply(value)
        except (ValueError, RecursionError):
            output = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "Invalid JSON"},
            }
        if output:
            print(json.dumps(output), flush=True)
