"""Portable review directories. Trust the inventory digest from a separate channel."""

import hashlib
import json
import os
from pathlib import Path
import tempfile

from common import confined, digest, read, read_bytes, verify_package, write
from editions import require


def export(state, target, mode):
    target = Path(target).absolute()
    require(
        not target.exists() and not target.is_symlink(), "Choose a new export directory"
    )
    require(mode in ("full", "redacted", "diagnostic"), "Unsupported export")
    item = read(confined(state, "items/campaign.json"))
    files = {}
    metadata = {
        "schema": "house.bundle/v1",
        "run": state.name,
        "mode": mode,
        "status": item["status"],
        "externalEffect": False,
        "files": files,
    }
    paths = []
    if mode == "diagnostic":
        require(item["status"] != "approval_required", "Use review export")
        metadata.update(
            phaseIndex=item["phase_index"],
            limitation="No sources, copy, or provider data. Diagnostic status only.",
        )
    else:
        require(not (state / "withdrawal.json").exists(), "Edition withdrawn")
        checksum = verify_package(state)
        require(
            item["status"] == "approval_required"
            and checksum == read(confined(state, "summary.json"))["packageSha256"],
            "Review state mismatch",
        )
        manifest = read(confined(state, "output/package.json"))
        metadata.update(
            packageSha256=checksum,
            parent=manifest.get("parent"),
            review="pending",
            tools=read(confined(state, "factory.json"))["sourcesLockSha256"],
        )
        if mode == "full":
            from editions import check_rights

            sources = read(confined(state, "input/sources.json"))
            if manifest["schema"].endswith("/v2"):
                sources.extend(read(confined(state, "input/edition.json"))["assets"])
                for row in sources:
                    check_rights(row, set())
            require(
                all(s.get("disclosure") in ("export", "hosted") for s in sources),
                "Full evidence export needs explicit disclosure rights",
            )
            paths = manifest["files"] + [
                {"path": "output/package.json", "sha256": checksum}
            ]
        else:
            metadata["limitation"] = (
                "No source, copy or evidence bytes. Cannot verify quotations, meaning, or the original package."
            )
            metadata["pieces"] = [
                {"sha256": r["sha256"], "bytes": r["bytes"]}
                for r in manifest["files"]
                if r["path"].startswith("output/")
            ]
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp) / "review"
        stage.mkdir(mode=0o700)
        for entry in paths:
            name = entry["path"]
            source = confined(state, name)
            raw = read_bytes(source, 64 * 1024 * 1024)
            require(
                hashlib.sha256(raw).hexdigest() == entry["sha256"],
                "Changed during export",
            )
            write(confined(stage, name), raw)
            files[name] = {"sha256": entry["sha256"], "bytes": len(raw)}
        if mode == "full":
            require(verify_package(stage) == checksum, "Export verification failed")
        checksum = digest(write(stage / "bundle.json", metadata))
        verify_bundle(stage, checksum)
        os.rename(stage, target)
    return {"bundle": str(target), "sha256": checksum, "mode": mode}


def verify_bundle(root, checksum):
    root = Path(root)
    path = confined(root, "bundle.json")
    root = path.parent
    raw = read_bytes(path, 8 * 1024 * 1024)
    require(hashlib.sha256(raw).hexdigest() == checksum, "Inventory checksum differs")
    meta = json.loads(raw)
    require(
        meta["schema"] == "house.bundle/v1"
        and meta["mode"] in ("diagnostic", "full", "redacted")
        and meta["externalEffect"] is False,
        "Unsupported bundle",
    )
    pending = dict(meta["files"])
    require(len(pending) <= 4097, "Too many files")
    total = count = 0

    def scan_error(err):
        raise err

    for folder, dirs, names in os.walk(root, onerror=scan_error):
        count += len(dirs) + len(names)
        require(
            count <= 8200 and len(Path(folder).relative_to(root).parts) <= 34,
            "Oversized directory",
        )
        for name in dirs:
            child = Path(folder) / name
            require(
                not child.is_symlink()
                and any(
                    k.startswith(child.relative_to(root).as_posix() + "/")
                    for k in pending
                ),
                "Unexpected directory",
            )
        for name in names:
            file = Path(folder) / name
            if file == path:
                continue
            record = pending.pop(file.relative_to(root).as_posix(), None)
            require(record is not None, "Unexpected file")
            total += record["bytes"]
            require(
                total <= 270 * 1024 * 1024
                and file.lstat().st_size == record["bytes"]
                and digest(file) == record["sha256"],
                "Evidence drift",
            )
    require(not pending, "Incomplete bundle")
    if meta["mode"] == "full":
        require(verify_package(root) == meta["packageSha256"], "Package mismatch")
    else:
        require(not meta["files"], "Unexpected private files")
    return {
        "ok": True,
        "coverage": meta["mode"],
        "limitation": meta.get("limitation"),
        "externalEffect": False,
    }
