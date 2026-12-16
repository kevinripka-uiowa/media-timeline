# Inflection Points

Two interactive timelines of the moments that changed how people make media.

- **Media timeline** (`media-timeline.html`): language and visual roots branching into writing, audio, graphic design, web, photo, video, XR and AI.
- **AI timeline** (`ai-timeline.html`, "AI Inflection Points in Media Creation"): AI models as the root, branching into research, computer use, writing, voice, images, design, video, code and XR.

Live site: https://kevinripka-uiowa.github.io/media-timeline/

## How it's built

- `media-timeline.html` is hand-edited. Events live in the `const D=[...]` array.
- `ai-timeline.html` is generated. `python3 ai-build/build.py <media-artifact-url>` copies the media page's design, takes its AI rows, and adds the rows in `ai-build/out_*.json` and `extra.json`. `fixes.json`, `manual_lanes.json` and `drop.json` adjust them. Edit those files rather than the generated page.
- **On the horizon** (AI page only): after the last point, scrolling on or clicking "On the horizon" zooms out to a 2027 outlook. Its content lives in `ai-build/horizon.json`. Each item names the timeline titles that lead to it (`from`), which become clickable chips. The media page has the same code with an empty `HORIZON`, so it stays off there.
- `docs/` is the GitHub Pages site. `python3 make_site.py` rebuilds `docs/media.html` and `docs/ai.html` from the two root pages, giving them a full HTML document and site-relative cross-links. `docs/index.html` is the hand-written chooser page. `docs/ai.html` is also dressed as part of kevinripka.com: `make_site.py` adds the website's header (with "AI timeline" last in the menu) and lays the site's Swiss style over the timeline's design, and it drops the "All timelines" link. On phones the header collapses to a menu button that opens a full-screen menu, as on the website. The lane colors stay. The root `ai-timeline.html` is unchanged.

On the AI page the 2022–now stretch scales with its event count (`PX_PER_EVENT` in `build.py`), and the lane lines and both "Now" markers sit just after the latest event, so new rows lengthen the timeline.

After changing either timeline, run `python3 make_site.py` and commit `docs/`.

## Keeping it current

The Monday "Weekly media digest" task flags news that might belong on either timeline. It writes proposed rows to `timeline-candidates/YYYY-MM-DD.json` (kept out of git). Each entry says which timeline, whether it's a new row or an update to an existing one, and why, plus a full row in the format below. New AI-page rows go in `ai-build/extra.json` (or a new `out_*.json` added to `build.py`); media-page rows go straight into `media-timeline.html`. Then rebuild, run `make_site.py`, check, and push.

Row format: `[lane, year, date label, title, note, professionals, public, flags (k = key, c = contested), sources, kind (tool/practice/fix)]`.
