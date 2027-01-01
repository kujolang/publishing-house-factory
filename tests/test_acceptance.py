import copy
import hashlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from acceptance import criteria, check


class Acceptance(unittest.TestCase):
    def setUp(self):
        self.rows = [
            dict(id=n, expected=title, status="UNTESTED", limitation="fixture")
            for n, title in enumerate(criteria(), 1)
        ]
        name = "docs/QUALIFICATION.md"
        self.rows[0].update(
            status="PASS",
            scope="test",
            commit="1" * 40,
            command="test",
            environment="test",
            observed="test",
            skips=0,
            artifacts={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()},
        )

    def test_incomplete_inventory(self):
        for rows in [self.rows[:-1], [self.rows[0], *self.rows[:-1]]]:
            with self.assertRaises(ValueError):
                check(rows, False)

    def test_unsupported_pass(self):
        for changes in [
            {"artifacts": {}},
            {"skips": 1},
            {"observed": ""},
            {"artifacts": {"docs/QUALIFICATION.md": "0" * 64}},
        ]:
            rows = copy.deepcopy(self.rows)
            rows[0].update(changes)
            with self.assertRaises(ValueError):
                check(rows, False)
