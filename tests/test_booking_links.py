import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from books import markup


class BookingLinks(unittest.TestCase):
    def render(self, url, channel="email", field="cta"):
        text = "Réserver <ici> & confirmer — " + url
        html = markup(dict(id="offer", channel=channel, field=field, text=text, kind="fact"))
        node = ElementTree.fromstring(html)
        self.assertEqual("".join(node.itertext()), text)
        return node.findall("a")

    def test_preserves_destination_and_visible_copy(self):
        url = "https://example.org/walk(1)?a=1&b=2%20places#book"
        for channel in ("email", "article", "landing", "post"):
            links = self.render(url, channel, "body" if channel == "post" else "cta")
            self.assertEqual([a.get("href") for a in links], [url])
            if channel != "post":
                self.assertIn("Réserver", links[0].text)

    def test_text_stays_inert_without_an_explicit_valid_destination(self):
        for url in ("http://example.org", "javascript:void(0)", "https://",
                    "https://name@example.org", "https://example.org:bad/",
                    "https://[", 'https://example.org/" extra', "https://example.org/x y"):
            self.assertEqual(self.render(url), [])
        self.assertEqual(self.render("https://example.org", "article", "body"), [])
