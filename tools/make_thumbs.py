"""Save a thumbnail (thumbs/<id>.jpg, 800 x 500) of each template's live demo.

usage:  python tools/make_thumbs.py            only the thumbnails that are missing
        python tools/make_thumbs.py --all      redo every thumbnail
        python tools/make_thumbs.py plumbing   redo just the ids you name

Needs, only for this tool:  pip install playwright pillow pyyaml  and a Chromium or Chrome browser.
Set CHROME=/path/to/chrome if Playwright's own browser isn't installed.
"""
import io
import os
import pathlib
import sys

import yaml
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
# The catalog shows no prices, so any price in a demo's text is swapped for a dash before the picture is taken.
NO_PRICES = """() => {
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) n.nodeValue = n.nodeValue.replace(/[$\u20ac\u00a3]\s?\d[\d,.]*/g, "\u2014");
  return !/[$\u20ac\u00a3]\s?\d/.test(document.body.innerText);
}"""
HIDE = ".mws-dock,.mws-chat,.bar{display:none!important}html{scroll-behavior:auto!important}"


def main(args):
    entries = yaml.safe_load((ROOT / "templates.yml").read_text(encoding="utf-8"))["templates"]
    names = [a for a in args if not a.startswith("--")]
    todo = [t for t in entries if (t["id"] in names) if names] if names else [
        t for t in entries if "--all" in args or not (ROOT / "thumbs" / f"{t['id']}.jpg").exists()]
    if not todo:
        print("every thumbnail already exists (use --all to redo them)")
        return
    (ROOT / "thumbs").mkdir(exist_ok=True)
    with sync_playwright() as pw:
        kw = {"executable_path": os.environ["CHROME"], "args": ["--no-sandbox"]} if os.environ.get("CHROME") else {}
        browser = pw.chromium.launch(**kw)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        for t in todo:
            page.goto(t["demo"], wait_until="networkidle")
            page.add_style_tag(content=HIDE)
            if not page.evaluate(NO_PRICES):
                sys.exit(f"{t['id']}: a price is still visible on the page")
            page.evaluate("window.scrollTo(0,0)")
            page.wait_for_function("[...document.images].filter(i=>i.loading!=='lazy').every(i=>i.complete)", timeout=15000)
            page.wait_for_timeout(600)
            shot = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
            shot = shot.crop((0, 0, 1440, 900)).resize((800, 500), Image.LANCZOS)
            shot.save(ROOT / "thumbs" / f"{t['id']}.jpg", quality=84, optimize=True, progressive=True)
            print("saved", t["id"])
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1:])
