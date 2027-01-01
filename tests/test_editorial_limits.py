"""Coverage for the editorial and privacy pass."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import ROOT, write, read
from editions import prepare, ledger
from books import markup


class Limits(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name).resolve()
        shutil.copytree(ROOT / "examples/library", self.work / "example")
        self.path = self.work / "example/brief.json"
        self.b = read(self.path)

    def plan(self):
        return prepare(write(self.path, self.b))[2]["edition.json"]

    def test_declared_calculation(self):
        source = "At one branch, 24 of 60 places were taken in May."
        sources = {"roll": {"text": source, "sha256": "fixture"}}
        claim = dict(
            id="ratio",
            kind="calculation",
            text="40.0 percent",
            qualification="of places in May at one branch",
            calculation=dict(
                operation="percent", operands=[24, 60], units="percent", period="May"
            ),
            evidence=[dict(source="roll", quote=source)],
        )
        self.assertIn("ratio", ledger([claim], sources))
        claim["text"] = "50.0 percent"
        with self.assertRaisesRegex(ValueError, "Calculation"):
            ledger([claim], sources)
        claim["calculation"]["operands"] = [24, 48]
        with self.assertRaisesRegex(ValueError, "operands"):
            ledger([claim], sources)

    def test_dropped_qualification(self):
        self.b["claims"][0]["qualification"] = "at every event"
        with self.assertRaisesRegex(ValueError, "Qualification"):
            self.plan()

    def test_unmarked_number_is_flagged(self):
        p = self.path.with_name("copy.md")
        write(
            p,
            p.read_text().replace(
                "What makes a library feel welcoming?",
                "Linden Library draws 24 people to every event.",
            ),
        )
        self.assertIn("short", [x["block"] for x in self.plan()["flags"]])

    def test_unselected_copy_and_roles(self):
        self.b["select"] = ["invite"]
        plan = self.plan()
        self.assertEqual(list(plan["pieces"]), ["invite"])
        self.assertEqual(plan["pieces"]["invite"]["role"], "social-community-editor")
        self.assertNotIn("count", plan["claims"])

    def test_private_reference_in_scope(self):
        self.b["sources"][0]["disclosure"] = "local"
        self.b["client"] = {"voice": "Calm", "name": "Private A"}
        first = self.plan()
        self.b["client"] = {"name": "Private B"}
        second = self.plan()
        self.assertNotEqual(first["contentId"], second["contentId"])
        self.assertNotIn("Private A", str(second))

    def test_blocks_and_format(self):
        for raw in [
            "# A title",
            "- One\n- Two",
            "> A note",
            "A [link](https://example.org)",
            "Some `code`",
        ]:
            self.assertNotIn(
                "<script", markup({"id": "copy", "text": raw, "kind": "instruction"})
            )
        self.b["caseStudy"] = True
        with self.assertRaisesRegex(ValueError, "consent"):
            self.plan()

    def test_output_limit_applies_to_heading(self):
        self.b["options"] = {"limits": {"article": 50}}
        with self.assertRaisesRegex(ValueError, "limit"):
            self.plan()

    def test_image_disclosure_and_caption(self):
        brief = read(ROOT / "docs/reading.json")
        brief["assets"][0]["caption"] = "guaranteed success"
        for f in ["factory-floor.png", "reading.md", "REVIEW.md"]:
            shutil.copy(ROOT / "docs" / f, self.work / f)
        with self.assertRaisesRegex(ValueError, "Forbidden"):
            prepare(write(self.work / "book.json", brief))
