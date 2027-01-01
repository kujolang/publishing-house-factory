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


def overview(state, details=False):
    from reviews import history

    item = read(confined(state, "items/campaign.json"))
    marker = read(confined(state, "factory.json"))
    status = item["status"]
    if (state / "cancel.json").exists() and status != "approval_required":
        status = "cancelled"
    result = {
        "run": state.name,
        "mode": marker.get("mode"),
        "phase": item["phase_index"],
        "attempts": item.get("attempts", {}),
        "status": status,
        "publicationEnabled": False,
        "hashStatus": "pending",
        "calls": 0,
        "cost": 0 if marker.get("mode") == "authored" else None,
    }
    if (state / "provider-budget.json").exists():
        result["calls"] = read(confined(state, "provider-budget.json"))["attempts"]
        result["cost"] = marker["providerPolicy"]["cost"]
    budget = confined(state, "consultation/provider-budget.json")
    if budget.exists():
        result["advisoryCalls"] = read(budget)["attempts"]
        result["calls"] += result["advisoryCalls"]
    if status != "approval_required":
        result["next"] = "npm run factory -- reconcile " + state.name
        return result
    result.update(current(state), hashStatus="verified")
    if (state / "withdrawal.json").exists():
        notice = read(confined(state, "withdrawal.json"))
        require(
            notice["packageSha256"] == result["packageSha256"],
            "Withdrawal checksum changed",
        )
        result.update(
            status="withdrawn",
            next="Start a fresh edition with updated evidence",
            withdrawnClaims=notice["claims"],
        )
        return result
    if result["edition"]:
        data = read(confined(state, "input/edition.json"))
        feedback = history(state, result["packageSha256"])
        covered = {p for r in feedback if r["verdict"] == "pass" for p in r["pieces"]}
        disputed = {p for r in feedback if r["verdict"] != "pass" for p in r["pieces"]}
        covered -= disputed
        result.update(
            reused=read(confined(state, "output/index.json")).get("reused", []),
            pieces=list(data["pieces"]),
            claims=list(data["claims"]),
            uncovered=sorted(set(data["pieces"]) - covered),
            openFindings=sum(len(x["findings"]) for x in feedback),
        )
        if details:
            result.update(document=data, feedback=feedback)
            commission = read(confined(state, "input/commission.json"))
            result["rights"] = [
                {k: s[k] for k in ("id", "rights", "disclosure")}
                for s in commission["sources"] + commission.get("assets", [])
            ]
            if result["parent"]:
                from common import identifier

                old = confined(state.parent, identifier(result["parent"]["run"]))
                if old.exists():
                    require(
                        current(old)["packageSha256"] == result["parent"]["sha256"],
                        "Parent drift",
                    )
                    result["diff"] = compare(old, state)
                    result["priorFindings"] = [
                        {
                            **f,
                            "review": r["id"],
                            "redline": result["diff"]["changed"].get(f["block"]),
                            "disposition": "recheck",
                        }
                        for r in history(old, result["parent"]["sha256"])
                        for f in r["findings"]
                    ]
    return result
