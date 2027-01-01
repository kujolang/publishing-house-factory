"""Check the signed-off evidence inventory independently of the development tests."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "docs/acceptance.json"


def criteria():
    text = (
        (ROOT / "docs/PUBLISHING-HOUSE-UPGRADE-MEGAPROMPT.md")
        .read_text()
        .split("## 16.")[1]
        .split("## 17.")[0]
    )
    rows = re.findall(r"^(\d+)\. (.+)$", text, re.M)
    if [int(n) for n, _ in rows] != list(range(1, 19)):
        raise ValueError("Expected 18 ordered criteria")
    return [title for n, title in rows]


def check(rows, strict):
    counts = dict.fromkeys(["PASS", "FAIL", "BLOCKED", "UNTESTED"], 0)
    titles = criteria()
    if [x["id"] for x in rows] != list(range(1, 19)):
        raise ValueError("Missing, reordered or duplicate criteria")
    checked = set()
    for title, row in zip(titles, rows):
        status = row["status"]
        counts[status] += 1
        if (
            title != row["expected"]
            or not row["limitation"].strip()
            and status != "PASS"
        ):
            raise ValueError(f"Incomplete criterion {row['id']}")
        if status == "UNTESTED":
            continue
        if not all(
            row[k].strip()
            for k in ("scope", "command", "environment", "observed", "commit")
        ):
            raise ValueError("Incomplete evidence")
        if not re.fullmatch("[0-9a-f]{40}", row["commit"]):
            raise ValueError("Missing source commit")
        if status == "PASS" and (row["skips"] != 0 or not row["artifacts"]):
            raise ValueError("Unexpected skips or missing evidence")
        for path, sha in row["artifacts"].items():
            file = (ROOT / path).resolve()
            if (
                not file.is_relative_to(ROOT / "docs")
                or hashlib.sha256(file.read_bytes()).hexdigest() != sha
            ):
                raise ValueError(f"Stale evidence for {title}")
        if strict and status == "PASS" and row["commit"] not in checked:
            checked.add(row["commit"])
            subprocess.run(
                [
                    "git",
                    "diff",
                    "--exit-code",
                    row["commit"],
                    "--",
                    "src",
                    "scripts",
                    "bin",
                    "web",
                    "packs",
                    "tests",
                    "skills",
                    ".github",
                    "examples",
                    "sources.lock.json",
                    "package*.json",
                ],
                cwd=ROOT,
                check=True,
                stdout=subprocess.DEVNULL,
            )
    print(json.dumps(counts))
    if strict and counts["PASS"] != 18:
        raise SystemExit("Qualification incomplete")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--strict", action="store_true")
    check(json.loads(LEDGER.read_text()), p.parse_args().strict)
