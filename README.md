# Template catalog

One page that lists every small-business website template, with a thumbnail, a live demo link and a repository link for each.

**Live page:** https://martialsystems.github.io/template-catalog/

All businesses shown are fictional demos. The catalog shows no prices.

## Add a template

1. Open [`templates.yml`](templates.yml) and copy one `- id: ...` entry at the bottom of the list. Change `id`, `name`, `group`, `blurb`, `demo` and `repo`.
2. Save its thumbnail with `python tools/make_thumbs.py` (it screenshots the live demo and fills in any missing `thumbs/<id>.jpg`), or put your own 800 x 500 picture there with that name.
3. Push to `main`. The page tests, builds and publishes itself in about a minute.

A new `group` name starts a new heading on the page. Put it in `site.group_order` to choose where it sits.

## How it works

- `templates.yml` holds the text and the list. `templates/index.html` is the page. `build.py` joins them into `_site/`.
- No JavaScript, no external fonts, no tracking. The thumbnails are the only images.
- `tools/make_thumbs.py` swaps any price it finds on a demo for a dash before taking the picture, because the catalog shows no prices. It needs `pip install playwright` and Chrome (set `CHROME=/path/to/chrome`). It is not needed to build the page.
- Tests: `python -m unittest discover tests` checks every entry has all fields and a thumbnail, ids are unique, no prices are in the data or the page, and the page has one card per entry.

Build on your computer: `pip install -r requirements.txt && python build.py`, then open `_site/index.html`.

## License

Copyright (c) 2026 Martial Systems LLC. All rights reserved. See [LICENSE](LICENSE). Concept by Martial Web Studios.
