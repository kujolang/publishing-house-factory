"""Record attributable review input without changing a sealed package or granting authority."""

from common import confined, identifier, read, tool, write
from editions import fields, identity, require, string
from editorial import DIMENSIONS
from inspectors import current, load


def editorial_scope(piece):
    return "primary" if piece["channel"] in ("article", "chapter") else "adaptations"


def missing_reviews(data, feedback):
    """An adverse judgment stays open for this edition, even after another pass."""
    missing = {}
    for key, piece in data["pieces"].items():
        required = {editorial_scope(piece)}
        if (
            data.get("intent") == "translation"
            or data.get("languageReview") == "pending"
        ):
            required.add("language")
        decisions = [r for r in feedback if key in r["pieces"]]
        passed = {r["scope"] for r in decisions if r["verdict"] == "pass"}
        challenged = {r["scope"] for r in decisions if r["verdict"] != "pass"}
        remaining = (required - passed) | challenged
        if remaining:
            missing[key] = sorted(remaining)
    return missing


def record(state, feedback):
    require(not (state / "withdrawal.json").exists(), "Edition withdrawn")
    data = load(state)
    checksum = current(state)["packageSha256"]
    fields(
        feedback,
        "packageSha256 reviewer writer scope pieces dimensions findings verdict",
    )
    require(feedback["packageSha256"] == checksum, "Stale feedback checksum")
    reviewer = identifier(feedback["reviewer"])
    require(
        reviewer != identifier(feedback["writer"])
        and reviewer not in ("author", "review-intake"),
        "Self-review refused",
    )
    require(
        feedback["scope"] in ("primary", "adaptations", "language"),
        "Choose a review scope",
    )
    pieces = feedback["pieces"]
    require(
        isinstance(pieces, list)
        and pieces
        and len(set(pieces)) == len(pieces)
        and set(pieces) <= data["pieces"].keys(),
        "Unknown coverage",
    )
    require(
        feedback["scope"] == "language"
        or all(
            editorial_scope(data["pieces"][key]) == feedback["scope"] for key in pieces
        ),
        "Review scope does not match the selected pieces",
    )
    ratings = feedback["dimensions"]
    require(
        set(ratings) == set(DIMENSIONS)
        and all(
            r in ("EXCEPTIONAL", "STRONG", "ADEQUATE", "WEAK", "FAILED", "UNVERIFIED")
            for r in ratings.values()
        ),
        "Rate all eight dimensions",
    )
    findings = feedback["findings"]
    require(isinstance(findings, list) and len(findings) <= 50, "Too many findings")
    blocks = {b["id"]: b for b in data["blocks"] if b["piece"] in pieces}
    for f in findings:
        fields(f, "block severity evidence correction disposition")
        require(
            f["block"] in blocks
            and f["severity"] in ("blocking", "major", "minor")
            and f["disposition"] == "open",
            "Finding needs a covered passage, severity and open disposition",
        )
        string(f["evidence"])
        string(f["correction"])
    verdict = feedback["verdict"]
    require(verdict in ("revise", "blocked", "pass"), "Unsupported judgment")
    if verdict == "pass":
        require(
            not findings
            and not set(ratings.values()) & {"WEAK", "FAILED", "UNVERIFIED"},
            "Failed review cannot pass",
        )
    else:
        require(findings, "Describe the requested correction")
    key = "review-" + identity(feedback)[:32]
    path = confined(state, "feedback/" + key + ".json")
    if not path.exists():
        require(len(list(path.parent.glob("*.json"))) < 100, "Review history full")
        tool(
            state,
            "bluepencil",
            "review",
            {
                "reviewer_id": reviewer,
                "artifact_id": "artifact-index",
                "rubric_version": "publishing-house-quality-rubric-v1",
                "verdict": verdict,
                "dimensions": ratings,
                "requested_changes": [f["correction"] for f in findings],
                "blocking_findings": [
                    f["evidence"] for f in findings if f["severity"] == "blocking"
                ],
                "provenance": [
                    {
                        "kind": "operator-supplied-review",
                        "source": key,
                        "checksum": checksum,
                    }
                ],
            },
            record_id=key,
            artifact=state / "output/index.json",
            actor=reviewer,
        )
        write(path, feedback)
    require(read(path) == feedback, "Review history changed")
    return {"id": key, "verdict": verdict, "publicationEnabled": False}


def history(state, checksum):
    result = []
    for path in sorted(confined(state, "feedback").glob("*.json")):
        require(len(result) < 100, "Too many reviews")
        row = read(confined(state, "feedback/" + path.name), 256000)
        require(
            path.stem == "review-" + identity(row)[:32]
            and row["packageSha256"] == checksum,
            "Stale or changed review",
        )
        record = read(confined(state, "bluepencil/records/" + path.name))
        require(
            record["actor"] == row["reviewer"]
            and record["payload"]["provenance"][0]["checksum"] == checksum
            and record["payload"]["verdict"] == row["verdict"],
            "BluePencil mismatch",
        )
        result.append({"id": path.stem, **row})
    return result


def withdraw(state, checksum, reason, source=None):
    status = current(state)
    require(
        status["edition"] and status["packageSha256"] == checksum,
        "Specify the verified authored edition checksum",
    )
    data = load(state)
    if source:
        require(source in data["sources"], "Unknown source")
    affected = [
        key
        for key, c in data["claims"].items()
        if source is None or any(s["source"] == source for s in c["evidence"])
    ]
    notice = {
        "packageSha256": checksum,
        "reason": string(reason),
        "source": source,
        "claims": affected,
        "blocks": sorted({block for key in affected for block in data["reuses"][key]})
        if source
        else [b["id"] for b in data["blocks"]],
        "status": "withdrawn",
        "externalEffect": False,
    }
    path = confined(state, "withdrawal.json")
    if path.exists():
        require(read(path) == notice, "Existing withdrawal is immutable")
    else:
        write(path, notice)
    return notice


def solo_review(state, owner, agents):
    """Project existing independent feedback without approving the edition."""
    data = load(state)
    package = current(state)
    require(package.get("edition") and not (state / "withdrawal.json").exists(),
            "Expected a current authored edition")
    feedback = history(state, package["packageSha256"])
    identities = {identifier(name).casefold() for name in agents}
    writers = {row["writer"].strip().casefold() for row in feedback}
    require(owner.strip() and owner.strip().casefold() not in identities
            and not identities.intersection(writers), "Use independent agents")
    selected = [row for row in feedback if row["reviewer"].casefold() in identities]
    require(selected and not missing_reviews(data, selected)
            and all(row["verdict"] == "pass" and not row["findings"] for row in feedback),
            "Incomplete or disputed independent review")
    return {
        **package,
        "reviewerType": "agent",
        "feedback": [
            {key: row[key] for key in ("id", "reviewer", "writer", "scope", "pieces")}
            for row in selected
        ],
    }
