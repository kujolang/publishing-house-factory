"""Synthetic worker replies only. No network or login."""

from pathlib import Path
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import write
from factory import now, validate_brief
from intake import create
from providers import policy
from editorial import propose, TEXT, obj


class Providers(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve()
        env = patch.dict(
            os.environ,
            {
                "PUBLISHING_PROVIDER": "ollama",
                "PUBLISHING_MODEL": "fixture",
                "PUBLISHING_MAX_CALLS": "1",
            },
            clear=True,
        )
        env.start()
        self.addCleanup(env.stop)
        write(
            self.root / "factory.json",
            {"startedAt": now(), "providerPolicy": policy(), "modelDigest": "fixture"},
        )
        write(self.root / "contracts/commissioning-editor/AGENT.md", "Editorial test")
        role = patch("providers.DEPS", self.root)
        role.start()
        self.addCleanup(role.stop)
        (self.root / "contracts").rename(self.root / "kujo-agents")
        (self.root / "kujo-agents/publishing-house").mkdir()
        (self.root / "kujo-agents/commissioning-editor").rename(
            self.root / "kujo-agents/publishing-house/commissioning-editor"
        )
        mock = patch("providers.local_digest", return_value="fixture")
        mock.start()
        self.addCleanup(mock.stop)

    def call(self, key="commission", task="Outline"):
        return propose(
            self.root, key, "commissioning-editor", task, {}, obj({"angle": TEXT})
        )

    def test_cache_limits_and_policy(self):
        with patch(
            "providers.local_api",
            return_value={"done": True, "response": '{"angle":"Sample"}'},
        ) as provider:
            self.assertEqual(self.call(), self.call())
            self.assertEqual(provider.call_count, 1)
            with self.assertRaisesRegex(ValueError, "cache"):
                self.call(task="Other")
            with self.assertRaisesRegex(ValueError, "budget"):
                self.call(key="second")
            os.environ["PUBLISHING_MODEL"] = "different"
            with self.assertRaisesRegex(ValueError, "policy"):
                self.call()
            self.assertEqual(provider.call_count, 1)

    def test_malformed_and_cancelled(self):
        with patch(
            "providers.local_api", return_value={"done": True, "response": "{}"}
        ):
            with self.assertRaises(ValueError):
                self.call()
            self.assertFalse((self.root / "proposals/commission.json").exists())
            write(self.root / "cancel.json", {})
            with self.assertRaisesRegex(ValueError, "Cancelled"):
                self.call()

    def test_unknown_price_or_remote(self):
        with patch.dict(
            os.environ, PUBLISHING_PROVIDER="codex", PUBLISHING_MAX_COST="0"
        ):
            with self.assertRaisesRegex(ValueError, "ceilings"):
                policy()
        for k, v in [
            ("PUBLISHING_ENDPOINT", "https://example.org"),
            ("PUBLISHING_MODEL", "test:cloud"),
            ("PUBLISHING_PROVIDER", "other"),
        ]:
            with patch.dict(os.environ, {k: v}):
                with self.assertRaises(ValueError):
                    policy()

    def test_idea(self):
        write(self.root / "source.txt", "Source text")
        path = self.root / "commission.json"
        create(
            path,
            "Explain a library trial",
            "Local families",
            "Direct",
            [("trial", "source.txt", "https://example.org/trial")],
        )
        self.assertEqual(
            validate_brief(path)[0]["objective"], "Explain a library trial"
        )
        self.assertFalse((self.root / "requests").exists())
