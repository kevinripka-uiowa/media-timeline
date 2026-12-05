"""Build the GitHub Pages site in docs/ from the two timeline pages.

The timeline files at the repo root are also published as claude.ai artifacts,
so they link to each other by artifact URL and have no document skeleton.
This script wraps each one in a full HTML document and points the cross-links
at the sibling pages instead.

Run:  python3 make_site.py
"""
import os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, "docs")

LINKS = {
    "https://claude.ai/artifact/1GYYHwmKqSViwLFY6UBo7L": "media.html",  # media timeline
    "https://claude.ai/artifact/15LaTNWog8TtK7zQmnGXyd": "ai.html",     # AI timeline
}
PAGES = [
    ("media-timeline.html", "media.html",
     "How people have made and shared meaning, from the first spoken words to machine-made media."),
    ("ai-timeline.html", "ai.html",
     "Inflection points for media creation as machines learned to make media, from Lovelace's 1843 notes to today's models."),
]

HOME_LINK = ('<a class="home-link" href="./" '
             'style="position:fixed;left:12px;bottom:12px;z-index:50;font:600 13px/1 var(--body);'
             'color:var(--fg);background:var(--surface);border:1px solid var(--line);border-radius:999px;'
             'padding:8px 12px;text-decoration:none">← All timelines</a>')


def wrap(src, desc):
    s = open(os.path.join(ROOT, src), encoding="utf-8").read()
    for url, rel in LINKS.items():
        s = s.replace(f'href="{url}" target="_top"', f'href="{rel}"').replace(f'href="{url}"', f'href="{rel}"')
    assert "claude.ai/artifact" not in s, f"{src}: unreplaced artifact link"
    head_end = s.index("</style>") + len("</style>")
    head, body = s[:head_end], s[head_end:]
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            f"<meta name=\"description\" content=\"{desc}\">\n"
            f"{head}\n</head>\n<body>\n{body}\n{HOME_LINK}\n</body>\n</html>\n")


os.makedirs(DOCS, exist_ok=True)
for src, out, desc in PAGES:
    open(os.path.join(DOCS, out), "w", encoding="utf-8").write(wrap(src, desc))
    print("wrote docs/" + out)
open(os.path.join(DOCS, ".nojekyll"), "w").close()
