from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import KUJO, ROOT, read, write, verify_package
from editions import prepare, ledger
from factory import initialize, advance
from inspectors import compare, explain
from bundles import export, verify_bundle

EXAMPLE = ROOT / "examples/library"


class EditionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        shutil.copytree(EXAMPLE, self.root / "library")
        self.path = self.root / "library/brief.json"
        self.data = read(self.path)

    def test_pack_policy(self):
        for pack in ("technical", "community", "guide"):
            self.data["pack"] = pack
            write(self.path, self.data)
            plan = prepare(self.path)[2]["edition.json"]
            self.assertEqual(plan["review"], "pending")
        for options in (
            {"limits": {"post": 281}},
            {"limits": {"post": 10}},
            {"forbidden": []},
            {"roles": []},
        ):
            self.data["options"] = options
            with self.assertRaises(ValueError):
                prepare(write(self.path, self.data))

    def test_conflict_and_unmapped(self):
        self.data["claims"][0]["evidence"][0]["relation"] = "conflicts"
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            prepare(write(self.path, self.data))
        self.data = read(EXAMPLE / "brief.json")
        self.data["blocks"][2]["kind"] = "fact"
        with self.assertRaisesRegex(ValueError, "Unsupported fact"):
            prepare(write(self.path, self.data))

    def test_repeated_unicode(self):
        claim = self.data["claims"][0]
        e = claim["evidence"][0]
        text = "ë\r\n" + e["quote"]
        sources = {"register": {"text": text * 2, "sha256": "example"}}
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            ledger([claim], sources)
        e["start"] = len(text) + 3
        self.assertEqual(
            ledger([claim], sources)["count"]["evidence"][0]["end"], len(text) * 2
        )

    def test_rights(self):
        for changes in (
            {"uses": ["post"]},
            {"rights": "unknown"},
            {"expires": "2000-01-01"},
            {"embargo": "2999-01-01"},
        ):
            data = read(EXAMPLE / "brief.json")
            data["sources"][0].update(changes)
            with self.assertRaises(ValueError):
                prepare(write(self.path, data))

    @unittest.skipUnless(KUJO.is_file(), "Run setup for canonical operator")
    def test_real_correction_and_portable_copy(self):
        with patch("factory.RUNS", self.root / "runs"):
            old = initialize(self.path)
            from common import tool
            from factory import runner_lock

            with runner_lock(old):
                with self.assertRaisesRegex(ValueError, "runner is active"):
                    advance(old)
            write(old / "cancel.json", {"requested": True})
            self.assertEqual(advance(old)["status"], "cancelled")
            real_write = write

            def interrupted(path, value):
                if str(path).endswith("tool-receipts/dossier/source-lost.json"):
                    raise OSError("simulated interruption after canonical commit")
                return real_write(path, value)

            payload = {
                "locator": "urn:local:lost",
                "source_type": "local-document",
                "retrieved_at": "2026-12-30T00:00:00Z",
                "provenance": [{"kind": "test", "source": "register"}],
            }

            def replay():
                return tool(
                    old, "dossier", "source add", payload, record_id="source-lost"
                )

            with patch("common.write", side_effect=interrupted):
                with self.assertRaisesRegex(OSError, "simulated interruption"):
                    replay()
            record = old / "dossier/records/source-lost.json"
            before = record.read_bytes()
            payload["locator"] = "urn:local:different"
            with self.assertRaisesRegex(ValueError, "Conflicting"):
                replay()
            payload["locator"] = "urn:local:lost"
            self.assertTrue(replay()["reconciled"])
            self.assertEqual(record.read_bytes(), before)
            original = advance(old, resume=True)
            self.assertEqual(original["status"], "approval_required")
            new = initialize(
                self.path.with_name("corrected.json"),
                {"run": old.name, "sha256": original["packageSha256"]},
            )
            self.assertEqual(advance(new)["status"], "approval_required")
        self.assertEqual(verify_package(old), original["packageSha256"])
        delta = compare(old, new)
        self.assertEqual(
            set(delta["changed"]), {x["block"] for x in explain(old, "count")["uses"]}
        )
        self.assertIn("question", delta["unchanged"])
        self.assertTrue(delta["freshReviewRequired"])
        for change in delta["changed"].values():
            self.assertIn("42 people", change["before"])
            self.assertIn("24 people attended a pilot at one branch", change["after"])
        self.assertFalse((new / "proposals").exists())
        from reviews import record
        from inspectors import overview
        from inspection_mcp import query
        from editorial import DIMENSIONS

        feedback = dict(
            packageSha256=original["packageSha256"],
            writer="fixture-writer",
            reviewer="fixture-reader",
            scope="primary",
            pieces=["article"],
            dimensions=dict.fromkeys(DIMENSIONS, "UNVERIFIED"),
            verdict="revise",
            findings=[
                dict(
                    block="lead",
                    severity="major",
                    evidence="Fictional corrected register",
                    correction="Update count",
                    disposition="open",
                )
            ],
        )
        with self.assertRaisesRegex(ValueError, "Stale"):
            record(new, feedback)
        with self.assertRaisesRegex(ValueError, "Self-review"):
            record(old, {**feedback, "writer": "fixture-reader"})
        with self.assertRaisesRegex(ValueError, "cannot pass"):
            record(old, {**feedback, "verdict": "pass"})
        self.assertEqual(record(old, feedback), record(old, feedback))
        self.assertEqual(overview(old)["openFindings"], 1)
        self.assertEqual(overview(new)["openFindings"], 0)
        self.assertIn("invite.md", overview(new)["reused"])
        self.assertNotIn("article.md", overview(new)["reused"])
        self.assertIn(
            "24 people", overview(new, True)["priorFindings"][0]["redline"]["after"]
        )
        from reviews import withdraw

        notice = withdraw(
            old, original["packageSha256"], "Superseded count", "register"
        )
        self.assertEqual(set(notice["blocks"]), set(delta["changed"]))
        self.assertEqual(overview(old)["status"], "withdrawn")
        with self.assertRaisesRegex(ValueError, "withdrawn"):
            export(old, self.root / "refused", "full")
        with patch("inspection_mcp.RUNS", self.root / "runs"):
            self.assertEqual(query("house_inspect", {"run": new.name}), overview(new))
            trace = query("house_trace", {"run": new.name, "claim": "count"})
            self.assertNotIn("quote", trace["sources"][0])
            self.assertEqual(set(trace["uses"]), set(delta["changed"]))
        for mode in ("full", "redacted"):
            root = self.root / mode
            sha = export(new, root, mode)["sha256"]
            self.assertTrue(verify_bundle(root, sha)["ok"])
            if mode == "redacted":
                self.assertEqual(len(list(root.iterdir())), 1)
            extra = write(root / "extra", "unexpected")
            with self.assertRaises(ValueError):
                verify_bundle(root, sha)
            extra.unlink()
            if mode == "full":
                p = root / "input/sources/register.txt"
                write(p, "edited")
                with self.assertRaises(ValueError):
                    verify_bundle(root, sha)
                p.unlink()
                with self.assertRaises(ValueError):
                    verify_bundle(root, sha)


class BookTests(unittest.TestCase):
    def test_reader_package(self):
        import books
        import io
        import zipfile
        from xml.etree import ElementTree as ET

        extra = prepare(ROOT / "docs/reading.json")[2]
        assets = {"floor.png": extra["assets/floor.png"]}
        output = books.book(extra["edition.json"], assets)
        self.assertEqual(output, books.book(extra["edition.json"], assets))
        with zipfile.ZipFile(io.BytesIO(output["edition.epub"])) as z:
            self.assertEqual(z.namelist()[0], "mimetype")
            self.assertEqual(z.getinfo("mimetype").compress_type, zipfile.ZIP_STORED)
            self.assertEqual(z.read("EPUB/floor.png"), assets["floor.png"])
            for name in z.namelist():
                if name.endswith((".xml", ".opf", ".xhtml")):
                    ET.fromstring(z.read(name))
            self.assertIn(b'alt="Campaign stations', z.read("EPUB/chapter-1.xhtml"))
            self.assertIn(b"<pre", z.read("EPUB/chapter-2.xhtml"))

    def test_translation_and_conflict(self):
        plan = prepare(EXAMPLE / "es.json")[2]["edition.json"]
        self.assertEqual(plan["locale"], "es")
        self.assertIn("una sola sucursal", plan["blocks"][1]["text"])
        self.assertEqual(plan["review"], "pending")
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            prepare(EXAMPLE / "conflict.json")
