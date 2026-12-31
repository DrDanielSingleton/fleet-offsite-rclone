import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin


ROOT = Path(__file__).resolve().parents[1]


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self._href = None
        self._text = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href = dict(attrs).get("href")
            self._text = []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._href is not None:
            self.links.append(("".join(self._text).strip(), self._href))
            self._href = None


def links_in(filename):
    parser = LinkParser()
    parser.feed((ROOT / filename).read_text(encoding="utf-8"))
    return dict(parser.links)


class NavigationTests(unittest.TestCase):
    def test_home_links_to_privacy_policy_under_each_hosting_prefix(self):
        href = links_in("index.html")["Privacy policy"]
        self.assertTrue((ROOT / "privacy.html").is_file())
        for base in ("https://example.test/", "https://example.test/project/"):
            with self.subTest(base=base):
                self.assertEqual(urljoin(base, href), base + "privacy.html")

    def test_privacy_policy_links_back_to_home_under_each_hosting_prefix(self):
        href = links_in("privacy.html")["Back to fleet-offsite-rclone"]
        self.assertTrue((ROOT / "index.html").is_file())
        for base in ("https://example.test/", "https://example.test/project/"):
            with self.subTest(base=base):
                self.assertEqual(urljoin(base + "privacy.html", href), base)


if __name__ == "__main__":
    unittest.main()
