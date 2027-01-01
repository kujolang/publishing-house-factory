"""Authored editions use the canonical operator and record outstanding judgments."""

from datetime import datetime, timedelta
from pathlib import Path
import books
from common import (
    read_bytes,
    confined,
    digest,
    package_files,
    read,
    tool,
    verify_package,
    write,
)
from editions import identity, require
from editorial import DIMENSIONS


def edition(state, brief):
    data = read(confined(state, "input/edition.json"))
    checksum = data.pop("id")
    require(identity(data) == checksum == brief["edition"], "Edition identity changed")
    data["id"] = checksum
    require(
        digest(confined(state, "input/manuscript.md")) == data["manuscriptSha256"]
        and identity(read(confined(state, "input/commission.json")))
        == data["commissionSha256"],
        "Author inputs changed",
    )
    for image in data["assets"]:
        require(
            digest(confined(state, "input/assets/" + image["id"] + ".png"))
            == image["sha256"],
            "Asset changed",
        )
    return data


def unverified(state, path, artifact, key):
    tool(
        state,
        "bluepencil",
        "review",
        {
            "reviewer_id": "review-intake",
            "artifact_id": artifact,
            "rubric_version": "publishing-house-quality-rubric-v1",
            "verdict": "unverified",
            "dimensions": dict.fromkeys(DIMENSIONS, "UNVERIFIED"),
            "blocking_findings": [],
            "requested_changes": [],
            "provenance": [
                {
                    "kind": "awaiting-review",
                    "source": path.name,
                    "checksum": digest(path),
                }
            ],
        },
        record_id=key,
        artifact=path,
        actor="review-intake",
    )


def dossier(state, sources, claims):
    for s in sources.values():
        tool(
            state,
            "dossier",
            "source add",
            {
                "locator": s["origin"],
                "source_type": "local-document",
                "retrieved_at": s["capturedAt"],
                "provenance": [
                    {
                        "kind": "captured-source",
                        "source": s["preservedPath"],
                        "checksum": s["sha256"],
                    }
                ],
            },
            record_id="source-" + s["id"],
        )
    for key, c in claims.items():
        tool(
            state,
            "dossier",
            "claim add",
            {
                "claim_text": c["text"] + " " + c["qualification"],
                "claim_kind": "observation",
                "material": True,
                "provenance": [
                    {"kind": "annotation", "source": "input/commission.json"}
                ],
            },
            record_id="claim-" + key,
        )
        for index, e in enumerate(c["evidence"]):
            s = sources[e["source"]]
            tool(
                state,
                "dossier",
                "evidence attach",
                {
                    "claim_id": "claim-" + key,
                    "source_id": "source-" + s["id"],
                    "source_location": f"Unicode [{e['start']},{e['end']})",
                    "captured_support": e["quote"],
                    "checksum": s["sha256"],
                    "classification": "observed",
                    "reviewed_by": "exact-excerpt-check",
                    "retrieved_at": s["capturedAt"],
                    "qualification": c["qualification"],
                    "provenance": [
                        {"kind": "captured-source", "source": s["preservedPath"]}
                    ],
                },
                record_id=f"evidence-{key}-{index}",
            )


def compile_pieces(state, data):
    out = state / "output"
    inventory = {}
    images = {img["block"]: img for img in data["assets"]}
    assets = {
        img["id"] + ".png": read_bytes(
            confined(state, "input/assets/" + img["id"] + ".png"), 2000000
        )
        for img in images.values()
    }
    for name, value in {**assets, **books.book(data, assets)}.items():
        inventory[name] = digest(write(out / "pieces" / name, value))
    for key, piece in data["pieces"].items():
        blocks = [x for x in data["blocks"] if x["piece"] == key]
        text = "\n\n".join(x["text"] for x in blocks) + "\n"
        files = {key + ".md": text}
        if piece["channel"] == "email":
            files[key + ".txt"] = text
        if piece["channel"] == "script":
            files[key + ".json"] = {
                "schema": "house.cues/v1",
                "cues": [
                    {
                        "order": i,
                        "block": b["id"],
                        "copy": b["text"],
                        "evidence": b["spans"],
                    }
                    for i, b in enumerate(blocks, 1)
                ],
                "edition": data["id"],
                "externalEffect": False,
            }
        files[key + ".html"] = books.page(
            data, data["title"], "<main>" + books.body(blocks, images) + "</main>"
        )
        for name, value in files.items():
            inventory[name] = digest(write(out / "pieces" / name, value))
    return inventory


def perform(state, phase, brief, sources):
    data = edition(state, brief)
    require(
        {k: s["sha256"] for k, s in sources.items()} == data["sources"],
        "Source identity changed",
    )
    out = state / "output"
    if phase == "commissioning":
        return {
            "edition": data["id"],
            "mode": "authored",
            "pieces": data["pieces"],
            "calls": 0,
            "policy": data["house"],
        }
    if phase == "evidence-dossier":
        dossier(state, sources, data["claims"])
        return {
            "claims": data["claims"],
            "reuses": data["reuses"],
            "flags": data["flags"],
        }
    if phase == "primary-piece":
        path = write(
            out / "manuscript.md", "\n\n".join(b["text"] for b in data["blocks"]) + "\n"
        )
        tool(
            state,
            "galleypack",
            "add",
            {
                "artifact_kind": "manuscript",
                "title": brief["title"],
                "claim_ids": ["claim-" + k for k in data["claims"]],
                "provenance": [
                    {
                        "kind": "authored",
                        "source": "input/manuscript.md",
                        "checksum": data["manuscriptSha256"],
                    }
                ],
            },
            record_id="artifact-manuscript",
            artifact=path,
            actor="author",
        )
        return {"sha256": digest(path)}
    if phase == "asset-production":
        return {
            "mode": "local" if data["assets"] else "text-only",
            "assets": data["assets"],
            "externalAssets": False,
        }
    if phase == "editorial-review":
        unverified(
            state, out / "manuscript.md", "artifact-manuscript", "review-primary"
        )
        return {
            "verdict": "unverified",
            "humanApproval": False,
            "requires": "Independent editorial review",
        }
    if phase == "adaptation":
        index = write(
            out / "index.json",
            {
                "schema": "house.pieces/v1",
                "edition": data["id"],
                "files": compile_pieces(state, data),
                "blocks": data["blocks"],
            },
        )
        tool(
            state,
            "galleypack",
            "add",
            {
                "artifact_kind": "adaptations",
                "parent_artifact_id": "artifact-manuscript",
                "provenance": [
                    {
                        "kind": "compilation",
                        "source": "output/manuscript.md",
                        "checksum": digest(out / "manuscript.md"),
                    }
                ],
            },
            record_id="artifact-index",
            artifact=index,
            actor="production-editor",
        )
        return {"index": digest(index)}
    require(phase == "format-production", "Unsupported phase")
    unverified(state, out / "index.json", "artifact-index", "review-formats")
    result = {
        "schema": "kujo.publishing-house-factory.package/v2",
        "edition": data["id"],
        "parent": data["parent"],
        "title": brief["title"],
        "status": "AWAITING_HUMAN_REVIEW",
        "review": "unverified",
        "externalEffect": False,
        "files": package_files(state),
    }
    path = write(out / "package.json", result)
    tool(
        state,
        "galleypack",
        "freeze",
        {
            "package_id": "campaign",
            "package_version": "1",
            "artifact_ids": ["artifact-manuscript", "artifact-index"],
            "review_ids": ["review-primary", "review-formats"],
            "provenance": [{"kind": "local-edition", "source": "package.json"}],
        },
        record_id="package-campaign-frozen",
        artifact=path,
        actor="production-editor",
    )
    captured = datetime.fromisoformat(
        next(iter(sources.values()))["capturedAt"].replace("Z", "+00:00")
    )
    tool(
        state,
        "versionseal",
        "request",
        {
            "package_id": "campaign",
            "package_version": "1",
            "manifest_checksum": digest(path),
            "destinations": ["local-review-only"],
            "actions": ["publish"],
            "requested_by": "production-editor",
            "expires_at": (captured + timedelta(days=7))
            .isoformat()
            .replace("+00:00", "Z"),
            "unresolved_queries": [
                "Independent editorial review and human judgment pending."
            ],
            "provenance": [
                {"kind": "local-review-candidate", "source": "package.json"}
            ],
        },
        record_id="request-campaign-approval",
        actor="production-editor",
    )
    verify_package(state)
    return result
