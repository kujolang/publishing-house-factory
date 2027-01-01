"""Compare package checks and time representative offline workloads on one host."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import time
import tracemalloc
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import common
import factory
import inspectors
from editions import prepare, ledger
from bundles import export
from desk import compile_pieces


def sample(fn):
    start = time.perf_counter_ns()
    value = fn()
    return round((time.perf_counter_ns() - start) / 1000000, 3), value


def stats(values):
    return dict(
        ms=values,
        median=statistics.median(values),
        minimum=min(values),
        maximum=max(values),
    )


def tick(directory):
    item = directory / "items/campaign.json"
    common.write(item, {"status": "ready", "phase_index": 0})
    operator = Mock()

    def step(*args):
        i = operator.tick.call_count
        common.write(
            item, {"status": "blocked" if i == 4 else "in_progress", "phase_index": i}
        )
        return {"created_at": f"1970-01-01T00:00:0{i}Z"}

    operator.tick.side_effect = step
    with (
        patch(
            "factory.time.time",
            side_effect=[1.2, 2.01, 2.2, 3.01, 3.2, 4.01, 4.2, 5.01],
        ),
        patch("factory.time.sleep") as sleep,
        contextlib.redirect_stdout(io.StringIO()),
    ):
        assert factory.run_phases(directory, operator)["status"] == "blocked"
        assert sleep.call_count == 4


def main(state, temp):
    prior = "fdc0c631051308d7c2787c6b97eefd9fc8419a88"
    path = temp / "prior.py"
    path.write_bytes(
        subprocess.check_output(["git", "show", prior + ":src/common.py"], cwd=ROOT)
    )
    spec = importlib.util.spec_from_file_location("prior", path)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    expected = common.verify_package(state)
    assert old.verify_package(state) == expected
    before = []
    after = []
    for i in range(7):
        pair = [(old, before), (common, after)]
        for mod, values in pair if i % 2 == 0 else reversed(pair):
            ms, digest = sample(lambda: mod.verify_package(state))
            assert digest == expected
            values.append(ms)
    data = inspectors.load(state)
    assert data["parent"]
    parent = state.parent / data["parent"]["run"]
    sample_root = temp / "history"
    for i in range(1000):
        folder = sample_root / f"run-{i:04d}"
        folder.mkdir(parents=True)
        if i >= 900:
            common.write(folder / "factory.json", {})
            common.write(
                folder / "items/campaign.json", {"phase_index": 1, "status": "ready"}
            )
            common.write(folder / "input/brief.json", {"title": "Library"})

    def history():
        with patch.object(factory, "RUNS", sample_root):
            assert len(factory.status(public=True)) == 100

    def pins():
        assert all(row["ok"] for row in factory.dependency_checks())

    def bundle():
        with tempfile.TemporaryDirectory(dir=temp) as d:
            export(state, Path(d) / "full", "full")

    invalid = temp / "invalid"
    common.write(
        invalid / "output/package.json",
        {
            "schema": "kujo.publishing-house-factory.package/v1",
            "files": [{"path": "output/expected.md", "sha256": "0" * 64}],
        },
    )
    with (invalid / "output/extra").open("wb") as f:
        f.truncate(60 * 1024 * 1024)

    def reject():
        try:
            common.verify_package(invalid)
        except ValueError as e:
            assert "unexpected" in str(e)
            return
        raise AssertionError()

    example = ROOT / "examples/library/corrected.json"
    _, sources, extra = prepare(example)
    claims = extra["commission.json"]["claims"]
    body = {"copy": "é" * 450000}

    def atomic():
        common.write(temp / "request.json", body)

    tasks = {
        "fourSimulatedTicks": lambda: tick(temp / "ticks"),
        "atomicUnicode": atomic,
        "rejectUnlisted60MiB": reject,
        "pins": pins,
        "history1000": history,
        "detail": lambda: inspectors.overview(state, True),
        "sourceIndex": lambda: ledger(claims, {s["id"]: s for s in sources}),
        "plan": lambda: prepare(example),
        "compile": lambda: compile_pieces(temp / "compile", data),
        "correctionDiff": lambda: inspectors.compare(parent, state),
        "fullExport": bundle,
    }
    result = dict(
        platform=platform.system() + " " + platform.machine(),
        python=platform.python_version(),
        baseline=prior,
        manifest=expected,
        files=len(common.read(state / "output/package.json")["files"]),
        before=stats(before),
        after=stats(after),
    )
    for name, fn in tasks.items():
        cold, _ = sample(fn)
        samples = [sample(fn)[0] for _ in range(7)]
        tracemalloc.start()
        fn()
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        result[name] = {"firstMs": cold, "peakPythonBytes": peak, **stats(samples)}
    assert common.read(temp / "request.json") == body
    assert common.verify_package(state) == expected
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        main(factory.run_path(sys.argv[1]), Path(d))
