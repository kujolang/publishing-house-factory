"""Synthetic review projections only. No decisions are written to actual editions."""

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import write
from inspectors import overview
from reviews import record


class ReviewCoverage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.doc = {
            "pieces": {"lead": {"channel": "article"}, "radio": {"channel": "script"}},
            "claims": {},
            "languageReview": "pending",
            "intent": "translation",
        }
        write(self.root / "input/edition.json", self.doc)
        write(self.root / "output/index.json", {})
        write(self.root / "factory.json", {"mode": "authored"})
        write(
            self.root / "items/campaign.json",
            {"status": "approval_required", "phase_index": 7},
        )
        self.primary = {
            "scope": "primary",
            "pieces": ["lead"],
            "verdict": "pass",
            "findings": [],
        }
        self.language = {**self.primary, "scope": "language"}
        self.adaptation = {**self.primary, "scope": "adaptations", "pieces": ["radio"]}

    def project(self, *records):
        with (
            patch(
                "inspectors.current",
                return_value={"edition": "example", "packageSha256": "example"},
            ),
            patch("reviews.history", return_value=records),
        ):
            return overview(self.root)

    def test_translation_requires_both_reviews(self):
        self.assertIn("lead", self.project(self.primary)["uncovered"])
        self.assertIn("lead", self.project(self.language)["uncovered"])
        self.assertEqual(
            self.project(self.primary, self.language)["uncovered"], ["radio"]
        )
        all_passed = self.project(
            self.primary,
            self.language,
            self.adaptation,
            {**self.language, "pieces": ["radio"]},
        )
        self.assertEqual(all_passed["uncovered"], [])
        self.assertFalse(all_passed["publicationEnabled"])
        self.assertEqual(all_passed["status"], "approval_required")

    def test_disagreement_keeps_scope_open(self):
        dispute = {
            **self.language,
            "verdict": "revise",
            "findings": [{"block": "opening"}],
        }
        status = self.project(self.primary, self.language, dispute)
        self.assertEqual(status["missingReviews"]["lead"], ["language"])
        self.assertEqual(status["openFindings"], 1)

    def test_primary_cannot_clear_an_adaptation(self):
        with (
            patch("reviews.load", return_value=self.doc),
            patch("reviews.current", return_value={"packageSha256": "example"}),
        ):
            with self.assertRaisesRegex(ValueError, "scope"):
                record(
                    self.root,
                    {
                        **self.primary,
                        "pieces": ["radio"],
                        "dimensions": {},
                        "reviewer": "editor",
                        "writer": "author",
                        "packageSha256": "example",
                    },
                )


class SoloReview(unittest.TestCase):
    def test_exact_independent_coverage(self):
        from reviews import solo_review
        data = {"pieces": {"story": {"channel": "article"}}}
        package = dict(edition="abc", packageSha256="sha", status="approval_required",
                       publicationEnabled=False)
        row = dict(id="r", writer="author", reviewer="critic", scope="primary",
                   pieces=["story"], verdict="pass", findings=[])
        with tempfile.TemporaryDirectory() as work, patch("reviews.load", return_value=data), \
                patch("reviews.current", return_value=package), \
                patch("reviews.history", return_value=[row]) as history:
            state = Path(work)
            result = solo_review(state, "Owner", ["critic"])
            self.assertFalse(result["publicationEnabled"])
            self.assertEqual(result["status"], "approval_required")
            for owner, reviewers in [("Critic", ["critic"]), ("Owner", ["other"]),
                                     ("Owner", ["critic", "author"])]:
                with self.assertRaises(ValueError):
                    solo_review(state, owner, reviewers)
            history.return_value.append(dict(row, reviewer="second", verdict="revise"))
            with self.assertRaises(ValueError):
                solo_review(state, "Owner", ["critic"])
            history.return_value.pop()
            (state / "withdrawal.json").touch()
            with self.assertRaises(ValueError):
                solo_review(state, "Owner", ["critic"])
