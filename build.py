"""Build the catalog page from templates.yml.   Usage: python build.py   (writes _site/)"""
import html
import pathlib
import shutil
import sys

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "_site"
REQUIRED = ("id", "name", "group", "blurb", "demo", "repo")


def fail(msg):
    sys.exit(f"templates.yml: {msg}")


def load():
    data = yaml.safe_load((ROOT / "templates.yml").read_text(encoding="utf-8"))
    for key in ("site", "templates"):
        if key not in data:
            fail(f"missing the '{key}:' section")
    seen = set()
    for t in data["templates"]:
        for f in REQUIRED:
            if not str(t.get(f, "")).strip():
                fail(f"entry {t.get('id') or t.get('name') or '?'} is missing '{f}'")
        if t["id"] in seen:
            fail(f"id '{t['id']}' is used twice")
        seen.add(t["id"])
        for f in ("demo", "repo"):
            if not str(t[f]).startswith("https://"):
                fail(f"{t['id']}: '{f}' must be an https:// address")
        thumb = ROOT / "thumbs" / f"{t['id']}.jpg"
        if not thumb.exists():
            fail(f"{t['id']}: thumbnail thumbs/{t['id']}.jpg is missing (run: python tools/make_thumbs.py)")
        t["thumb"] = f"thumbs/{t['id']}.jpg"
    return data


def grouped(data):
    order = list(data["site"].get("group_order", []))
    groups = {}
    for t in data["templates"]:
        groups.setdefault(t["group"], []).append(t)
    names = [g for g in order if g in groups] + [g for g in groups if g not in order]
    return [(g, groups[g]) for g in names]


def main():
    data = load()
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape(["html"]), undefined=StrictUndefined)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "thumbs", OUT / "thumbs")
    page = env.get_template("index.html").render(site=data["site"], groups=grouped(data), count=len(data["templates"]))
    (OUT / "index.html").write_text(page, encoding="utf-8")
    base = data["site"]["url"]
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n", encoding="utf-8")
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{html.escape(base)}</loc></url></urlset>\n', encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    (OUT / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#1f2937"/><rect x="7" y="7" width="8" height="8" rx="1.5" fill="#f59e0b"/><rect x="17" y="7" width="8" height="8" rx="1.5" fill="#fff"/><rect x="7" y="17" width="8" height="8" rx="1.5" fill="#fff"/><rect x="17" y="17" width="8" height="8" rx="1.5" fill="#fff" opacity=".55"/></svg>', encoding="utf-8")
    print(f"built the catalog: {len(data['templates'])} templates -> {OUT}")


if __name__ == "__main__":
    main()
