"""Build the GitHub Pages site in docs/ from the two timeline pages.

The timeline files at the repo root are also published as claude.ai artifacts,
so they link to each other by artifact URL and have no document skeleton.
This script wraps each one in a full HTML document and points the cross-links
at the sibling pages instead.

The AI page (docs/ai.html) is also dressed as part of kevinripka.com: it gets
the website's header, with "AI timeline" last in the menu, and the website's
Swiss style (white, Helvetica Neue, square corners, Swiss red), laid over the
timeline's own design. The root ai-timeline.html stays as built. The style and
header live here, so they survive every rebuild.

Run:  python3 make_site.py
"""
import os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, "docs")

LINKS = {
    "https://claude.ai/artifact/1GYYHwmKqSViwLFY6UBo7L": "media.html",  # media timeline
    "https://claude.ai/artifact/15LaTNWog8TtK7zQmnGXyd": "ai.html",     # AI timeline
}
# (source, output, description, dress as part of kevinripka.com)
PAGES = [
    ("media-timeline.html", "media.html",
     "How people have made and shared meaning, from the first spoken words to machine-made media.", False),
    ("ai-timeline.html", "ai.html",
     "Inflection points for media creation as machines learned to make media, from Lovelace's 1843 notes to today's models.", True),
]

HOME_LINK = ('<a class="home-link" href="./" '
             'style="position:fixed;left:12px;bottom:12px;z-index:50;font:600 13px/1 var(--body);'
             'color:var(--fg);background:var(--surface);border:1px solid var(--line);border-radius:999px;'
             'padding:8px 12px;text-decoration:none">← All timelines</a>')

# The website the header points to. Change it here if the site moves.
SITE = "https://kevinripka.com"

SITE_HEADER = f"""<header class="site-top">
  <a class="name" href="{SITE}/">Kevin Ripka</a>
  <nav aria-label="Main">
    <a href="{SITE}/ai/">AI in Media Education</a>
    <a href="{SITE}/teaching/">Teaching</a>
    <a href="{SITE}/work/">Work</a>
    <a href="{SITE}/about/">About</a>
    <a href="ai.html" aria-current="page">AI timeline</a>
  </nav>
</header>"""

# Keeps the timeline below the header, whatever height the header wraps to.
SITE_SCRIPT = """<script>
(function () {
  var h = document.querySelector('.site-top');
  function fit() { document.documentElement.style.setProperty('--sh', h.offsetHeight + 'px'); }
  fit(); addEventListener('resize', fit);
  if (document.fonts) document.fonts.ready.then(fit);
})();
// Phones: a button that opens the nav as a full-screen overlay (same as kevinripka.com).
(function () {
  var top = document.querySelector('.site-top'), nav = top.querySelector('nav');
  var root = document.documentElement;
  nav.id = 'site-nav';
  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'menu-btn';
  btn.setAttribute('aria-controls', 'site-nav');
  btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-label', 'Menu');
  btn.innerHTML = '<span class="mb"></span><span class="mb"></span>';
  top.appendChild(btn);
  root.classList.add('has-menu');
  function isOpen() { return root.classList.contains('menu-open'); }
  function set(open) {
    root.classList.toggle('menu-open', open);
    btn.setAttribute('aria-expanded', String(open));
    btn.setAttribute('aria-label', open ? 'Close menu' : 'Menu');
    if (open) nav.querySelector('a').focus();
  }
  btn.addEventListener('click', function () { set(!isOpen()); });
  nav.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
  // capture phase, so the timeline's own keys don't act while the menu is open
  document.addEventListener('keydown', function (e) {
    if (!isOpen()) return;
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); set(false); btn.focus(); return; }
    if (e.key === 'Tab') {
      var items = [].slice.call(nav.querySelectorAll('a')).concat(btn);
      var i = items.indexOf(document.activeElement);
      if (e.shiftKey && i <= 0) { e.preventDefault(); items[items.length - 1].focus(); }
      else if (!e.shiftKey && i === items.length - 1) { e.preventDefault(); items[0].focus(); }
      return;
    }
    e.stopPropagation();
  }, true);
  matchMedia('(max-width: 760px)').addEventListener('change', function (m) { if (!m.matches) set(false); });
})();
</script>"""

# The kevinripka.com style, laid over the timeline's design. Lane colors stay:
# they are the data. Everything else moves to the site's tokens.
SITE_CSS = """<style>
/* kevinripka.com style (added by make_site.py) */
:root[data-theme="light"]{
  --bg:#FFFFFF; --surface:#FFFFFF; --fg:#111111; --muted:#6B6B6B; --line:#D9D9DC; --band:#F7F7F8; --scrim:rgba(17,17,17,.38);
  --ai:#111111; --red:#E4002B; --blue:#002FA7;
  --display:"Helvetica Neue",Helvetica,Arial,sans-serif;
  --body:"Helvetica Neue",Helvetica,Arial,sans-serif;
  --mono:"Helvetica Neue",Helvetica,Arial,sans-serif;
  color-scheme:light;
}
body{-webkit-font-smoothing:antialiased}

/* website header */
.site-top{position:fixed;top:0;left:0;right:0;z-index:35;display:grid;grid-template-columns:repeat(12,1fr);column-gap:20px;align-items:baseline;
  padding:18px 40px 14px;background:#fff;border-bottom:1px solid #111;font-family:var(--body);font-size:16px;line-height:1.45;color:#111}
.site-top a{color:inherit;text-decoration:none}
.site-top .name{grid-column:1 / 5;font-weight:700}
.site-top nav{grid-column:5 / 13;display:flex;flex-wrap:wrap;gap:4px 28px;font-size:14px}
.site-top nav a:hover{color:var(--red)}
.site-top nav a[aria-current="page"]{color:var(--red);font-weight:700}
@media (max-width:760px){
  .site-top{padding:18px 20px 14px}
  .site-top nav{grid-column:1 / 13;margin-top:6px;gap:4px 18px}
}
/* phones: a menu button opens the nav as a full-screen overlay, as on kevinripka.com
   (the script adds .has-menu and the button; without it the nav wraps as above) */
.menu-btn{display:none}
@media (max-width:760px){
  .has-menu .site-top{align-items:center;padding-top:14px;padding-bottom:12px}
  .has-menu .site-top .name{grid-column:1 / 11;grid-row:1;position:relative;z-index:31}
  .has-menu .menu-btn{display:block;grid-column:11 / 13;grid-row:1;justify-self:end;position:relative;z-index:31;
    width:44px;height:36px;margin-right:-8px;padding:0;border:0;background:none;color:#111;cursor:pointer}
  .menu-btn .mb{position:absolute;left:8px;right:8px;height:3px;background:currentColor;transition:transform .2s,top .2s}
  .menu-btn .mb:nth-child(1){top:11px}
  .menu-btn .mb:nth-child(2){top:22px}
  .menu-btn:focus-visible,.site-top a:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
  .menu-open .menu-btn .mb:nth-child(1){top:16px;transform:rotate(45deg)}
  .menu-open .menu-btn .mb:nth-child(2){top:16px;transform:rotate(-45deg)}
  .has-menu .site-top nav{position:fixed;inset:0;z-index:30;margin:0;background:#fff;
    display:flex;flex-direction:column;flex-wrap:nowrap;gap:0;padding:88px 20px 40px;overflow-y:auto;
    font-size:clamp(34px,10vw,56px);font-weight:700;letter-spacing:-.035em;line-height:1;
    visibility:hidden;opacity:0;transition:opacity .15s,visibility 0s .15s}
  .has-menu .site-top nav a{border-top:1px solid #111;padding:14px 0 18px}
  .has-menu .site-top nav a:last-child{border-bottom:1px solid #111}
  .menu-open .site-top nav{visibility:visible;opacity:1;transition:opacity .15s}
  .menu-open .site-top nav a{animation:menuRiso .4s steps(4) both}
  .menu-open .site-top nav a:nth-child(2){animation-delay:.04s}
  .menu-open .site-top nav a:nth-child(3){animation-delay:.08s}
  .menu-open .site-top nav a:nth-child(4){animation-delay:.12s}
  .menu-open .site-top nav a:nth-child(5){animation-delay:.16s}
}
@keyframes menuRiso{
  0%{text-shadow:.06em 0 var(--red),-.06em 0 var(--blue);transform:translateX(-.04em)}
  50%{text-shadow:-.04em 0 var(--red),.03em 0 var(--blue);transform:translateX(.02em)}
  100%{text-shadow:none;transform:none}
}
@media (prefers-reduced-motion:reduce){
  .menu-open .site-top nav a{animation:none}
  .has-menu .site-top nav,.menu-btn .mb{transition:none}
}
.app{top:var(--sh,53px)}
/* line the timeline's edges up with the site's 40px margin (20px on phones) */
.bar,.overview,.horizon{padding-left:max(40px,env(safe-area-inset-left,0px));padding-right:max(40px,env(safe-area-inset-right,0px))}
@media (max-width:760px){.bar,.overview,.horizon{padding-left:max(20px,env(safe-area-inset-left,0px));padding-right:max(20px,env(safe-area-inset-right,0px))}}

/* square, flat, hairline */
.btn,.kinds,.kinds button,.card,.hz-card,.hz-from button,.eras button,.d-ov,.d-tools input,.c-flag,.x,.hint,.lane-go,.progress i{border-radius:0}
.btn{border-color:#111;font-weight:700}
.btn:hover{border-color:var(--red);color:var(--red)}
.kinds{border-color:#111}
.kinds button[aria-pressed="true"]{background:#111;color:#fff}
.card{border:1px solid #111;border-top:4px solid var(--c);box-shadow:none}
.hz-card{border-color:var(--line)}
.progress i{background:var(--red)}
.now{border-left-color:var(--red);opacity:1}
.now span{color:var(--red);font-weight:700}

/* type */
.brand{font-weight:700;letter-spacing:-.01em}
.axis .era{font-weight:700;letter-spacing:.04em;border-left-color:#111}
.axis .tick,.c-date,.d-list li .yr,.d-list summary span{font-variant-numeric:tabular-nums}
.ov-head h1{font-weight:700;font-size:clamp(38px,5.8vw,88px);line-height:.92;letter-spacing:-.045em}
.hz-head h2,.card h2,.hz-card h3,.d-head h2{font-weight:700;letter-spacing:-.02em}
.xlink a{color:var(--red);text-decoration:none}
.xlink a:hover{text-decoration:underline;text-decoration-thickness:2px}
.hint{background:var(--red);color:#fff}
.hint:hover{background:#111}

/* glitch on the move: riso misregistration while the overview zooms away */
.overview.leaving h1,.horizon.leaving h2{text-shadow:4px 0 var(--red),-4px 0 var(--blue)}
@media (prefers-reduced-motion:reduce){.overview.leaving h1,.horizon.leaving h2{text-shadow:none}}
</style>"""

FONT_LINKS = re.compile(r'<link rel="(?:preconnect|stylesheet)" href="https://fonts\.(?:googleapis|gstatic)\.com[^>]*>\n?')


def wrap(src, desc, site):
    s = open(os.path.join(ROOT, src), encoding="utf-8").read()
    for url, rel in LINKS.items():
        s = s.replace(f'href="{url}" target="_top"', f'href="{rel}"').replace(f'href="{url}"', f'href="{rel}"')
    assert "claude.ai/artifact" not in s, f"{src}: unreplaced artifact link"
    head_end = s.index("</style>") + len("</style>")
    head, body = s[:head_end], s[head_end:]
    if site:
        head = FONT_LINKS.sub("", head) + "\n" + SITE_CSS
        return ("<!doctype html>\n<html lang=\"en\" data-theme=\"light\">\n<head>\n<meta charset=\"utf-8\">\n"
                "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
                f"<meta name=\"description\" content=\"{desc}\">\n"
                f"{head}\n</head>\n<body>\n{SITE_HEADER}\n{body}\n{SITE_SCRIPT}\n</body>\n</html>\n")
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            f"<meta name=\"description\" content=\"{desc}\">\n"
            f"{head}\n</head>\n<body>\n{body}\n{HOME_LINK}\n</body>\n</html>\n")


os.makedirs(DOCS, exist_ok=True)
for src, out, desc, site in PAGES:
    open(os.path.join(DOCS, out), "w", encoding="utf-8").write(wrap(src, desc, site))
    print("wrote docs/" + out)
open(os.path.join(DOCS, ".nojekyll"), "w").close()
