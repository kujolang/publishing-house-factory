"""Read-only projections of verified editions."""

from common import confined, read, verify_package
from editions import require


def current(state):
    checksum = verify_package(state)
    manifest = read(confined(state, "output/package.json"))
    summary = read(confined(state, "summary.json"))
    item = read(confined(state, "items/campaign.json"))
    require(
        checksum == summary["packageSha256"] and item["status"] == "approval_required",
        "Stale review status",
    )
    return {
        "run": state.name,
        "packageSha256": checksum,
        "status": item["status"],
        "edition": manifest.get("edition"),
        "review": manifest.get("review", "model-reviewed"),
        "parent": manifest.get("parent"),
        "publicationEnabled": False,
    }


def load(state):
    result = current(state)
    require(result["edition"], "Requires authored edition")
    return read(confined(state, "input/edition.json"))


def explain(state, key):
    data = load(state)
    require(key in data["claims"], "Unknown claim")
    return {
        "id": key,
        "claim": data["claims"][key],
        "uses": [
            {
                "block": b["id"],
                "field": b["field"],
                "piece": b["piece"],
                "text": b["text"],
                "spans": [s for s in b["spans"] if s["claim"] == key],
            }
            for b in data["blocks"]
            if b["id"] in data["reuses"][key]
        ],
    }


def compare(old, new):
    a, b = load(old), load(new)

    def by_id(data):
        return {x["id"]: x for x in data["blocks"]}

    before, after = by_id(a), by_id(b)
    policy = (
        a["house"] != b["house"]
        or a["locale"] != b["locale"]
        or a["compiler"] != b["compiler"]
    )
    changed = {}
    same = []
    for key in sorted(before.keys() | after.keys()):
        left, right = before.get(key, {}), after.get(key, {})
        if left == right and not policy:
            same.append(key)
            continue
        changed[key] = {
            "before": left.get("text"),
            "after": right.get("text"),
            "reason": "policy, language or compiler"
            if policy
            else "content or supporting evidence",
            "piece": (right or left)["piece"],
        }
    return {
        "from": a["id"],
        "to": b["id"],
        "changed": changed,
        "unchanged": same,
        "staleClaims": sorted(
            k
            for k in a["claims"].keys() | b["claims"].keys()
            if a["claims"].get(k) != b["claims"].get(k)
        ),
        "freshReviewRequired": a["id"] != b["id"],
    }
