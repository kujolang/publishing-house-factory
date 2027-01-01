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
            original = advance(old)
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
