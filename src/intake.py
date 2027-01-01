"""Explicit plain language intake with operator-supplied source files."""

from pathlib import Path
import tempfile
from common import read_bytes
from editions import string, require, identifier


def create(target, idea, audience, voice, sources):
    from factory import validate_brief

    path = Path(target).absolute()
    require(not path.exists() and not path.is_symlink(), "Choose a new commission file")
    brief = {
        "schema": "kujo.publishing-house-factory.brief/v1",
        "title": string(idea, 8000).splitlines()[0][:160],
        "objective": idea,
        "voice": voice,
        "audience": audience,
        "constraints": [],
        "sources": [],
    }
    for key, relative, url in sources:
        brief["sources"].append({"id": identifier(key), "path": relative, "url": url})
    with tempfile.NamedTemporaryFile(dir=path.parent) as f:
        import json

        f.write(json.dumps(brief, ensure_ascii=False).encode())
        f.flush()
        validate_brief(f.name)
        with path.open("xb") as out:
            out.write(read_bytes(f.name, 64000))
    return {"commission": str(path), "next": ["plan", str(path)], "calls": 0}


def plan(brief, sources, extras):
    from providers import policy

    if extras:
        data = extras["edition.json"]
        return {
            **data,
            "mode": "authored",
            "calls": 0,
            "destination": "local-review-only",
            "unreviewed": list(data["pieces"]),
        }
    config = policy()
    return {
        "brief": brief,
        "sourceHashes": [x["sha256"] for x in sources],
        "mode": config["provider"],
        "limits": config,
        "outputs": 6,
        "estimatedCalls": [6, 14],
        "destination": "local-review-only",
        "evidence": "Worker mapping and independent review pending",
    }
