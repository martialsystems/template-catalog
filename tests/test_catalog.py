"""Checks for the catalog data and the built page. Run: python -m unittest discover tests"""
import pathlib
import re
import subprocess
import sys
import unittest

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

DATA = yaml.safe_load((ROOT / "templates.yml").read_text(encoding="utf-8"))


class Data(unittest.TestCase):
    def test_every_entry_has_every_field_and_a_thumbnail(self):
        data = build.load()
        for t in data["templates"]:
            for f in build.REQUIRED:
                self.assertTrue(str(t[f]).strip(), (t["id"], f))
            self.assertTrue((ROOT / t["thumb"]).exists(), t["id"])

    def test_ids_are_unique_and_links_are_https(self):
        ids = [t["id"] for t in DATA["templates"]]
        self.assertEqual(len(ids), len(set(ids)))
        for t in DATA["templates"]:
            self.assertTrue(t["demo"].startswith("https://") and t["repo"].startswith("https://github.com/"), t["id"])

    def test_no_prices_anywhere_in_the_data(self):
        text = (ROOT / "templates.yml").read_text(encoding="utf-8")
        body = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))
        self.assertNotRegex(body, r"[$€£]\s?\d|\b\d+\s?(usd|dollars)\b|per (month|year|hour)")

    def test_the_dental_demo_is_listed_under_medical_and_wellness(self):
        dental = [t for t in DATA["templates"] if t["id"] == "dental"]
        self.assertEqual(len(dental), 1)
        self.assertEqual(dental[0]["group"], "Medical & Wellness")

    def test_groups_follow_the_order_in_the_data_file(self):
        names = [g for g, _ in build.grouped(DATA)]
        order = DATA["site"]["group_order"]
        self.assertEqual(names[:len(order)], [g for g in order if g in names])
        self.assertEqual(sum(len(items) for _, items in build.grouped(DATA)), len(DATA["templates"]))


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, str(ROOT / "build.py")], check=True, capture_output=True)
        cls.html = (ROOT / "_site" / "index.html").read_text(encoding="utf-8")

    def test_one_card_per_entry_with_both_links(self):
        self.assertEqual(self.html.count('<article class="card">'), len(DATA["templates"]))
        for t in DATA["templates"]:
            self.assertIn(f'href="{t["demo"]}"', self.html)
            self.assertIn(f'href="{t["repo"]}"', self.html)
            self.assertIn(f'src="thumbs/{t["id"]}.jpg"', self.html)

    def test_page_shows_no_prices(self):
        text = re.sub(r"<style.*?</style>", "", self.html, flags=re.S)
        self.assertNotRegex(text, r"\$\s?\d")

    def test_every_image_has_a_file_and_alt_text(self):
        for src in re.findall(r'<img src="([^"]+)"', self.html):
            self.assertTrue((ROOT / "_site" / src).exists(), src)
        self.assertEqual(len(re.findall(r"<img ", self.html)), len(re.findall(r"<img [^>]*alt=\"[^\"]+\"", self.html)))


if __name__ == "__main__":
    unittest.main()
