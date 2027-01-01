"""Operator-requested, local format advice. An advisory memo has no review authority."""

from common import confined, identifier, read, write
from editions import require
from editorial import obj, array, TEXT, propose
from inspectors import current, load
from providers import policy, local_digest


def consult(state, piece):
    from factory import now

    cfg = policy()
    require(
        cfg["provider"] == "ollama",
        "Specialist consultation requires an explicit local model",
    )
    require(not (state / "withdrawal.json").exists(), "Edition withdrawn")
    data = load(state)
    checksum = current(state)["packageSha256"]
    require(identifier(piece) in data["pieces"], "Unknown piece")
    part = data["pieces"][piece]
    role = part.get("role")
    require(role in cfg["roles"], "Specialist not configured for this edition")
    root = confined(state, "consultation")
    if not (root / "factory.json").exists():
        write(
            root / "factory.json",
            {
                "startedAt": now(),
                "providerPolicy": cfg,
                "modelDigest": local_digest(cfg),
                "packageSha256": checksum,
            },
        )
    require(
        read(confined(root, "factory.json"))["packageSha256"] == checksum,
        "Changed edition",
    )
    if (state / "cancel.json").exists():
        raise ValueError("Cancelled")
    blocks = [b for b in data["blocks"] if b["piece"] == piece]
    context = {
        "packageSha256": checksum,
        "piece": piece,
        "channel": part["channel"],
        "language": data["locale"],
        "style": data["house"]["effective"],
        "blocks": blocks,
        "claims": {
            k: c
            for k, c in data["claims"].items()
            if set(data["reuses"][k]) & set(part["blocks"])
        },
    }
    schema = obj(
        {"notes": array(obj({"block": TEXT, "reason": TEXT, "suggestion": TEXT}))}
    )
    memo = propose(
        root,
        piece,
        role,
        "Suggest at most three specific format improvements. Preserve all limitations and evidence. Use only the exact supplied block identifiers. Never judge approval or publish.",
        context,
        schema,
    )
    require(
        len(memo["notes"]) <= 3
        and all(n["block"] in part["blocks"] for n in memo["notes"]),
        "Invalid specialist passage",
    )
    return {
        "packageSha256": checksum,
        "role": role,
        "advice": memo["notes"],
        "reviewAuthority": False,
    }
