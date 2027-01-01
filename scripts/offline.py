"""Exercise public fixtures. Run after setup, with outbound network disabled."""

import json
import tempfile
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]


def factory(*args):
    return json.loads(
        subprocess.check_output([sys.executable, "src/factory.py", *args], cwd=root)
    )


with tempfile.TemporaryDirectory() as scratch:
    work = Path(scratch)
    app = work / "verify.pyz"
    verifier = subprocess.check_output(
        [sys.executable, "scripts/build-verifier.py", str(app)], cwd=root, text=True
    ).strip()
    first = factory("run", "examples/library/brief.json")
    second = factory("revise", first["run"], "examples/library/corrected.json")
    jobs = [first, second]
    for item in jobs:
        info = factory("inspect", item["run"])
        assert (
            info["calls"] == 0
            and info["review"] == "unverified"
            and info["status"] == "approval_required"
        )
        assert factory("verify", item["run"])["packageSha256"] == item["packageSha256"]
    assert "invite.md" in info["reused"] and "article.md" not in info["reused"]
    delta = factory("diff", first["run"], second["run"])
    assert len(delta["changed"]) == 9 and len(delta["unchanged"]) == 8
    for block in delta["changed"].values():
        assert (
            "42 people" in block["before"]
            and "24 people attended a pilot at one branch" in block["after"]
        )
    results = {}
    for mode in ["full", "redacted"]:
        receipt = factory("export", second["run"], str(work / mode), "--mode", mode)
        args = [sys.executable, "-I", "-S", str(app), mode, receipt["sha256"]]
        result = json.loads(
            subprocess.check_output(args, cwd=work, env={"HOME": str(work)})
        )
        assert result["ok"] and result["coverage"] == mode
        results[mode] = receipt["sha256"]
        (work / mode / "extra").write_text("unexpected")
        assert (
            subprocess.run(
                args, cwd=work, env={"HOME": str(work)}, capture_output=True
            ).returncode
            != 0
        )
    print(
        json.dumps(
            dict(
                jobs=jobs,
                reused=info["reused"],
                delta=delta,
                verifier=verifier,
                bundles=results,
            ),
            indent=2,
        )
    )
