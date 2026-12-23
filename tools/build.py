"""Builds the static pages of ciconstruct.com from the content files in content/ and the layout below.
    python3 tools/build.py
Edit words, projects, people and photos in content/*.yml (through Claude; see CLAUDE.md). Layout, colours and page structure live here and in assets/site.css. Output goes to the
repository root (index.html, capabilities.html, ...); GitHub Pages serves the files as they are."""
from pathlib import Path
import datetime
import hashlib
import os
import shutil
import html as H

import yaml

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://ciconstruct.com"
HERO_ART = (ROOT / "tools" / "hero.svg").read_text()
YEAR = datetime.date.today().year
TODAY = datetime.date.today()


def load(name):
    return yaml.safe_load((ROOT / "content" / f"{name}.yml").read_text()) or {}


S = load("site")
PROJECTS = sorted((yaml.safe_load(p.read_text()) | {"slug": p.stem} for p in (ROOT / "content" / "projects").glob("*.yml")),
                  key=lambda d: (d.get("order", 999), d["title"]))
e = H.escape

ICONS = {
    "lab": "M9 3h6M10 3v6L4.5 18.5A2 2 0 0 0 6.2 21.5h11.6a2 2 0 0 0 1.7-3L14 9V3M7 15h10",
    "gmp": "M3 21V10l6 4V10l6 4V6l6 4v11H3zM7 17h2M12 17h2M17 17h2",
    "clean": "M4 4h16v16H4zM4 9h16M9 9v11M15 9v11M8 6.5h.01M12 6.5h.01M16 6.5h.01",
    "mep": "M4 12h5l2-5 3 10 2-5h4",
    "cx": "M9 4h6l1 2h3v15H5V6h3l1-2zM9 13l2 2 4-4",
    "shield": "M12 3l8 3v6c0 5-3.5 8.5-8 9-4.5-.5-8-4-8-9V6l8-3zM9 12l2 2 4-4",
}
def icon(k): return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS.get(k, ICONS["gmp"])}"></path></svg>'


def art(kind):
    """Schematic placeholder in the brand palette, used when a project has no photograph yet."""
    base = '<svg viewBox="0 0 640 360" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Project illustration"><rect width="640" height="360" fill="#0B0E10"/>'
    if kind == "pipes":
        g = '<g fill="#1F262B"><rect x="60" y="0" width="14" height="360"/><rect x="330" y="0" width="14" height="360"/><rect x="0" y="120" width="640" height="10"/><rect x="0" y="250" width="640" height="10"/></g><g fill="#88A180" opacity=".85"><rect x="150" y="90" width="70" height="40"/><rect x="420" y="225" width="90" height="36"/></g><g fill="#6F88A0" opacity=".85"><rect x="520" y="95" width="60" height="30"/><rect x="230" y="230" width="60" height="30"/></g><g fill="none" stroke="#6F88A0" stroke-width="2"><circle cx="330" cy="125" r="26"/><path d="M304 125h52M330 99v52"/></g>'
    elif kind == "room":
        g = '<g fill="none" stroke="#1F262B" stroke-width="2"><path d="M0 300L320 120 640 300M320 120V360"/><path d="M80 255V345M160 210V345M240 165V345M400 165V345M480 210V345M560 255V345"/></g><rect x="120" y="60" width="120" height="30" fill="#88A180" opacity=".85"/><rect x="420" y="60" width="90" height="30" fill="#6F88A0" opacity=".85"/><g fill="#6F88A0" opacity=".6"><rect x="300" y="150" width="40" height="70"/></g>'
    elif kind == "vessel":
        g = '<g fill="none" stroke="#6F88A0" stroke-width="3"><rect x="250" y="60" width="140" height="220" rx="60"/><path d="M320 280v60M250 170h-80M390 170h80"/></g><g fill="#88A180" opacity=".85"><rect x="110" y="150" width="60" height="40"/><rect x="470" y="150" width="60" height="40"/></g><g fill="#1F262B"><rect x="0" y="340" width="640" height="20"/></g>'
    else:
        g = '<g fill="#1F262B"><rect x="0" y="80" width="640" height="12"/><rect x="0" y="180" width="640" height="12"/><rect x="0" y="280" width="640" height="12"/></g><g fill="#88A180" opacity=".85"><rect x="90" y="60" width="50" height="50"/><rect x="420" y="160" width="50" height="50"/></g><g fill="#6F88A0" opacity=".85"><rect x="260" y="260" width="50" height="50"/><rect x="540" y="60" width="50" height="50"/></g>'
    return base + g + "</svg>"


def figure(p):
    if p.get("image"):
        return f'<figure><img src="{e(p["image"])}" alt="{e(p["title"])}" loading="lazy"></figure>'
    return f'<figure>{art(p.get("art", "grid"))}</figure>'


def layout(*, path, title, description, body, extra_head=""):
    nav = "".join(f'<a href="/{e(n["href"])}">{e(n["label"])}</a>' for n in S["nav"]) + f'<a class="btn" href="/contact.html">{e(S["contact_button"])}</a>'
    canonical = SITE + ("/" if path == "index.html" else "/" + path)
    a = S["address"]
    phone = f"<br>{e(S['phone'])}" if S.get("phone") else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{canonical}">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self' https://*.supabase.co; form-action 'self' mailto:; base-uri 'self'; object-src 'none'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#050505">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(S["company"])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/assets/img/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/img/icon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/icon-180.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="stylesheet" href="/assets/site.css">
{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="/" aria-label="{e(S["company"])} home"><img src="/assets/img/logo-horizontal-dark.png" alt="{e(S["company"])}" width="1200" height="299"></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav" aria-label="Main">{nav}</nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer>
  <div class="wrap">
    <div class="fgrid">
      <div>
        <img src="/assets/img/logo-horizontal-dark.png" alt="{e(S["company"])}" width="1200" height="299">
        <address>{e(a["street"])}<br>{e(a["city"])}, {e(a["state"])} {e(a["zip"])}{phone}<br>{e(S["service_area"])}</address>
      </div>
      <div><h4>Company</h4><ul>{"".join(f'<li><a href="/{e(n["href"])}">{e(n["label"])}</a></li>' for n in S["nav"])}</ul></div>
      <div><h4>Contact</h4><ul><li><a href="/contact.html">Start a project</a></li><li><a href="/contact.html">Subcontractors and vendors</a></li><li><a href="/careers.html">Careers</a></li></ul></div>
      <div><h4>Legal</h4><ul><li><a href="/privacy.html">Privacy notice</a></li><li><a href="/.well-known/security.txt">Security</a></li></ul></div>
    </div>
    <div class="legal"><span>© {YEAR} {e(S["legal_name"])} All rights reserved. Formerly {e(S["former_name"])}.</span><span>{e(S["tagline"])}</span></div>
  </div>
</footer>
<script src="/assets/config.js"></script>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def org_jsonld():
    import json
    a = S["address"]
    return '<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@type": "GeneralContractor", "name": S["company"], "alternateName": S["former_name"],
        "url": SITE + "/", "logo": SITE + "/assets/img/icon-512.png", "image": SITE + "/assets/img/og.png",
        "description": load("home")["description"],
        "address": {"@type": "PostalAddress", "streetAddress": a["street"], "addressLocality": a["city"], "addressRegion": a["state_code"], "postalCode": a["zip"], "addressCountry": "US"},
        "areaServed": ["Raleigh-Durham, NC", "North Carolina", "Southeastern United States"],
        **({"telephone": S["phone"]} if S.get("phone") else {}), "email": S["emails"]["privacy"], "sameAs": []}) + "</script>"


def head(block, link=None, lead=True):
    h = f'<div class="head"><div><span class="eyebrow">{e(block["eyebrow"])}</span><h2>{e(block["title"])}</h2></div>'
    if link: h += f'<a class="arrow" href="{link[0]}">{e(link[1])} →</a>'
    h += "</div>"
    if lead and block.get("lead"): h += f'<p class="lead muted">{e(block["lead"])}</p>'
    return h

def split_head(block, dark=False):
    cls = "lead" if dark else "lead muted"
    return f'<div class="split"><div><span class="eyebrow">{e(block["eyebrow"])}</span><h2>{e(block["title"])}</h2></div><p class="{cls}">{e(block.get("lead", ""))}</p></div>'

def page_hero(h):
    return f'<section class="page-hero"><div class="wrap"><span class="eyebrow">{e(h["eyebrow"])}</span><h1>{e(h["headline"])}</h1><p class="lead">{e(h["lead"])}</p></div></section>'

def cards(items):
    return '<div class="grid c3">' + "".join(f'<div class="card">{icon(i.get("icon", "gmp"))}<h3>{e(i["title"])}</h3><p>{e(i["body"])}</p></div>' for i in items) + "</div>"

def project_cards(items):
    return '<div class="grid c3">' + "".join(
        f'<a class="pcard" href="/projects.html">{figure(p)}<span class="tag">{e(p["tag"])}</span><h3>{e(p["title"])}</h3><p class="muted">{e(p["meta"])}</p></a>' for p in items) + "</div>"

def steps():
    return '<div class="grid c4">' + "".join(f'<div class="card step"><span class="num">{e(s["num"])}</span><h3>{e(s["title"])}</h3><p class="muted">{e(s["body"])}</p></div>' for s in S["steps"]) + "</div>"

def stats():
    return '<div class="stats">' + "".join(f'<div class="stat"><b>{e(s["value"])}</b><span>{e(s["label"])}</span></div>' for s in S["stats"]) + "</div>"

def checks(items):
    return '<ul class="checks">' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"

def cta(block):
    return f'<section class="cta"><div class="wrap"><h2>{e(block["title"])}</h2><a class="btn" href="/contact.html">{e(block["button"])}</a></div></section>'

def contact_form():
    f = S["form"]
    opts = "".join(f"<option>{e(k)}</option>" for k in f["kinds"])
    return f"""<form class="contact" method="post" action="/contact.html" novalidate data-thanks="{e(f["thanks"])}" data-fallback="{e(S["emails"]["fallback"])}">
  <div class="two">
    <div class="field"><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required></div>
    <div class="field"><label for="f-company">Company</label><input id="f-company" name="company" autocomplete="organization"></div>
  </div>
  <div class="two">
    <div class="field"><label for="f-email">Work e-mail</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
    <div class="field"><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
  </div>
  <div class="field"><label for="f-kind">Regarding</label><select id="f-kind" name="kind">{opts}</select></div>
  <div class="field"><label for="f-message">Message</label><textarea id="f-message" name="message" rows="5" required></textarea></div>
  <div class="hp" aria-hidden="true"><label for="f-website">Website</label><input id="f-website" name="website" tabindex="-1" autocomplete="off"></div>
  <div><button class="btn" type="submit">{e(f["button"])}</button></div>
  <p class="status" role="status" aria-live="polite"></p>
  <p class="note muted">{e(f["note"])}</p>
</form>"""


# ------------------------------------------------------------------ pages
def build_home():
    c = load("home"); h = c["hero"]
    featured = [p for p in PROJECTS if p.get("featured")][: c["projects"].get("count", 3)] or PROJECTS[:3]
    body = f"""
<section class="hero">{HERO_ART}
  <div class="wrap">
    <span class="eyebrow">{e(h["eyebrow"])}</span>
    <h1>{e(h["headline"])}</h1>
    <div class="row"><p class="lead">{e(h["lead"])}</p><a class="arrow" href="/{e(h["link_href"])}">{e(h["link_text"])} →</a></div>
  </div>
</section>
<div class="strip"><div class="wrap"><strong>{e(c["sectors_label"])}</strong>{"".join(f"<span>{e(s)}</span>" for s in S["sectors"])}</div></div>
<section class="block"><div class="wrap">
    {split_head(c["capabilities"])}
    {cards(S["capabilities"])}
    <p><a class="arrow" href="/capabilities.html">{e(c["capabilities"]["link_text"])} →</a></p>
</div></section>
<section class="block dark" id="projects"><div class="wrap">
    {head(c["projects"], link=("/projects.html", c["projects"]["link_text"]))}
    {project_cards(featured)}
</div></section>
<section class="block paper"><div class="wrap">
    {head(c["process"])}
    {steps()}
</div></section>
<section class="block dark"><div class="wrap">
    {split_head(c["safety"], dark=True)}
    {stats()}
    <p><a class="arrow" href="/safety.html">{e(c["safety"]["link_text"])} →</a></p>
</div></section>
<section class="block" id="contact"><div class="wrap split">
    <div><span class="eyebrow">{e(c["contact"]["eyebrow"])}</span><h2>{e(c["contact"]["title"])}</h2><p class="lead muted">{e(c["contact"]["lead"])}</p></div>
    {contact_form()}
</div></section>
"""
    return c, body, org_jsonld()


def build_capabilities():
    c = load("capabilities"); u = c["utilities"]
    body = f"""
{page_hero(c["hero"])}
<section class="block"><div class="wrap">{cards(S["capabilities"])}</div></section>
<section class="block dark"><div class="wrap">
  <div class="split"><div><span class="eyebrow">{e(u["eyebrow"])}</span><h2>{e(u["title"])}</h2></div>
  <div><p class="lead">{e(u["lead"])}</p><div class="util">{"".join(f"<span>{e(i)}</span>" for i in u["items"])}</div></div></div>
</div></section>
<section class="block paper"><div class="wrap">
  {head(c["delivery"])}
  <div class="grid c3">{"".join(f'<div class="card"><h3>{e(i["title"])}</h3><p>{e(i["body"])}</p></div>' for i in c["delivery"]["items"])}</div>
</div></section>
<section class="block"><div class="wrap">{head(c["process"])}{steps()}</div></section>
{cta(c["cta"])}
"""
    return c, body, ""


def build_projects():
    c = load("projects"); n = c["numbers"]
    body = f"""
{page_hero(c["hero"])}
<section class="block dark"><div class="wrap">
  <div class="grid c2">{"".join(f'<article class="pcard tall">{figure(p)}<span class="tag">{e(p["tag"])}</span><h3>{e(p["title"])}</h3><p>{e(p["summary"])}</p><p class="muted">{e(p["meta"])}</p></article>' for p in PROJECTS)}</div>
</div></section>
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">{e(n["eyebrow"])}</span><h2>{e(n["title"])}</h2></div>
  <div>{checks(n["items"])}</div>
</div></section>
{cta(c["cta"])}
"""
    return c, body, ""


def build_safety():
    c = load("safety"); q = c["quality"]
    body = f"""
{page_hero(c["hero"])}
<section class="block"><div class="wrap">{cards(c["program"])}</div></section>
<section class="block dark"><div class="wrap split">
  <div><span class="eyebrow">{e(q["eyebrow"])}</span><h2>{e(q["title"])}</h2></div>
  <div><p class="lead">{e(q["lead"])}</p>{checks(q["items"])}</div>
</div></section>
{cta(c["cta"])}
"""
    return c, body, ""


def build_about():
    c = load("about"); b = c["belief"]; L = c["leadership"]; w = c["where"]; a = S["address"]
    def person(p):
        img = f'<img class="portrait" src="{e(p["photo"])}" alt="{e(p["name"])}" loading="lazy">' if p.get("photo") else ""
        return f'<div class="card">{img}<h3>{e(p["name"])}</h3><p class="role">{e(p["role"])}</p><p class="muted">{e(p["bio"])}</p></div>'
    people = "".join(person(p) for p in L["people"])
    body = f"""
{page_hero(c["hero"])}
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">{e(b["eyebrow"])}</span><h2>{e(b["title"])}</h2></div>
  <div class="prose">{"".join(f"<p>{e(t)}</p>" for t in b["paragraphs"])}</div>
</div></section>
<section class="block paper"><div class="wrap">
  {head(L)}
  <div class="team">{people}</div>
</div></section>
<section class="block dark"><div class="wrap split">
  <div><span class="eyebrow">{e(w["eyebrow"])}</span><h2>{e(w["title"])}</h2></div>
  <div><p class="lead">{e(w["lead"])}</p><address class="muted">{e(a["street"])}, {e(a["city"])}, {e(a["state"])} {e(a["zip"])}</address></div>
</div></section>
{cta(c["cta"])}
"""
    return c, body, ""


def build_careers():
    c = load("careers"); o = c["openings"]; lf = c["looking_for"]; ap = c["apply"]
    roles = "".join(f'<div class="card"><h3>{e(r["title"])}</h3><p class="role">{e(r.get("location", ""))}</p><p class="muted">{e(r.get("summary", ""))}</p></div>' for r in o.get("roles") or [])
    openings = (f'<div class="grid c2">{roles}</div>' if roles else "")
    body = f"""
{page_hero(c["hero"])}
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">{e(o["eyebrow"])}</span><h2>{e(o["title"])}</h2><p class="muted">{e(o["body"])}</p>{openings}</div>
  <div><h3>{e(lf["title"])}</h3>{checks(lf["items"])}</div>
</div></section>
<section class="block paper"><div class="wrap split">
  <div><span class="eyebrow">{e(ap["eyebrow"])}</span><h2>{e(ap["title"])}</h2><p class="muted">{e(ap["body"])}</p></div>
  {contact_form()}
</div></section>
"""
    return c, body, ""


def build_contact():
    c = load("contact"); a = S["address"]; x = c["aside"]
    body = f"""
{page_hero(c["hero"])}
<section class="block"><div class="wrap split">
  <div>
    <h3>{e(c["office_title"])}</h3><address class="muted">{e(S["legal_name"])}<br>{e(a["street"])}<br>{e(a["city"])}, {e(a["state"])} {e(a["zip"])}{f"<br>{e(S['phone'])}" if S.get("phone") else ""}</address>
    <h3>{e(x["title"])}</h3>
    <p class="muted">{e(x["body"])}</p>
  </div>
  {contact_form()}
</div></section>
"""
    return c, body, ""


def build_privacy():
    c = load("privacy")
    secs = "".join(f'<h2>{e(s["title"])}</h2><p>{e(s["body"])}</p>' for s in c["sections"])
    body = f"""
{page_hero(c["hero"])}
<section class="block"><div class="wrap prose">{secs}<p class="muted">Privacy questions: <a href="mailto:{e(S["emails"]["privacy"])}">{e(S["emails"]["privacy"])}</a>. Last updated {TODAY:%B %Y}.</p></div></section>
"""
    return c, body, ""


def build_404():
    body = '<section class="page-hero"><div class="wrap"><span class="eyebrow">404</span><h1>That page is not here</h1><p class="lead">The address may have changed. Try the menu above, or <a href="/">go to the home page</a>.</p></div></section>'
    return {"title": f"Page not found | {S['company']}", "description": "That page is not here."}, body, '<meta name="robots" content="noindex">'


HOLDING_CSS = """html,body{margin:0;height:100%;background:#050505;color:#E6E9EB;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
main{min-height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:32px 16px;box-sizing:border-box}
img{width:min(420px,80vw);height:auto}p{margin:28px 0 0;font-size:1.05rem;color:#B8C0C6;max-width:34rem;line-height:1.6}small{margin-top:40px;color:#6F7A82}"""
# With the preview on, the holding page carries the full site's policy: the unlocked page is written into this document.
GATE_CSP = "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self' https://*.supabase.co; form-action 'self' mailto:; base-uri 'self'; object-src 'none'; upgrade-insecure-requests"
PREVIEW_PASSWORD = os.environ.get("PREVIEW_PASSWORD", "")
PREVIEW_SALT = bytes.fromhex("5f0c9a41d27e83b6a4c1e09d7732fb18")   # public by design; the password is the secret
PREVIEW_ITERATIONS = 600_000


def holding_page(gate=False):
    """The whole site as one neutral page while `status: offline` is set in content/site.yml: no navigation, no
    e-mail addresses, no indexing. Every page path serves it so old links do not 404 and nothing else is reachable."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(S["company"])}</title>
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Content-Security-Policy" content="{GATE_CSP if gate else "default-src 'self'; img-src 'self' data:; style-src 'unsafe-inline'; script-src 'none'; base-uri 'self'; object-src 'none'; form-action 'none'"}">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#050505">
<link rel="icon" href="/assets/img/icon-32.png" sizes="32x32" type="image/png">
{'<link rel="stylesheet" href="/assets/holding.css"><link rel="stylesheet" href="/assets/gate.css"><script src="/assets/gate.js"></script>' if gate else "<style>" + HOLDING_CSS + "</style>"}
</head>
<body><main><img src="/assets/img/logo-horizontal-dark.png" alt="{e(S["company"])}" width="1200" height="299">
<p>{e(S.get("offline_message") or "Our website is being prepared and will be back shortly.")}</p>
<small>© {YEAR} {e(S["legal_name"])}</small></main></body>
</html>
"""


PAGES = {"index.html": build_home, "capabilities.html": build_capabilities, "projects.html": build_projects, "safety.html": build_safety,
         "about.html": build_about, "careers.html": build_careers, "contact.html": build_contact, "privacy.html": build_privacy, "404.html": build_404}
OFFLINE = (S.get("status") or "live").strip().lower() == "offline"
# Private preview (offline only): with PREVIEW_PASSWORD set at build time, each real page is encrypted (AES-256-GCM,
# key from PBKDF2-SHA256) into assets/preview/, and the holding page loads assets/gate.js, which asks for the password
# after five quick clicks on the logo and decrypts in the browser. Nothing readable is published. Going live removes it.
GATE = OFFLINE and bool(PREVIEW_PASSWORD)
PREVIEW_DIR = ROOT / "assets" / "preview"
shutil.rmtree(PREVIEW_DIR, ignore_errors=True)
(ROOT / "assets" / "holding.css").unlink(missing_ok=True)
if GATE:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    _key = hashlib.pbkdf2_hmac("sha256", PREVIEW_PASSWORD.encode(), PREVIEW_SALT, PREVIEW_ITERATIONS, 32)
    PREVIEW_DIR.mkdir(parents=True)
    (ROOT / "assets" / "holding.css").write_text(HOLDING_CSS + "\n")
for path, fn in PAGES.items():
    if OFFLINE:
        (ROOT / path).write_text(holding_page(GATE))
        if GATE:
            c, body, extra = fn()
            page = layout(path=path, title=c["title"], description=c["description"], body=body, extra_head=extra)
            iv = os.urandom(12)
            (PREVIEW_DIR / (path[:-5] + ".bin")).write_bytes(iv + AESGCM(_key).encrypt(iv, page.encode(), None))
        continue
    c, body, extra = fn()
    (ROOT / path).write_text(layout(path=path, title=c["title"], description=c["description"], body=body, extra_head=extra))

(ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if OFFLINE else f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
urls = [] if OFFLINE else [p for p in PAGES if p != "404.html"]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{SITE}/{'' if u == 'index.html' else u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
(ROOT / "site.webmanifest").write_text('{"name":"Cameron Industrial Construction","short_name":"Cameron","icons":[{"src":"/assets/img/icon-180.png","sizes":"180x180","type":"image/png"},{"src":"/assets/img/icon-512.png","sizes":"512x512","type":"image/png"}],"theme_color":"#050505","background_color":"#050505","display":"browser","start_url":"/"}\n')
(ROOT / ".well-known").mkdir(exist_ok=True)
(ROOT / ".well-known" / "security.txt").write_text(f"Contact: mailto:{S['emails']['security']}\nExpires: {YEAR + 1}-12-31T00:00:00.000Z\nPreferred-Languages: en\nCanonical: {SITE}/.well-known/security.txt\n")
(ROOT / "CNAME").write_text("ciconstruct.com\n")
(ROOT / ".nojekyll").write_text("")
print("built", len(PAGES), "pages from content/", ("(OFFLINE holding page, private preview on)" if GATE else "(OFFLINE holding page)") if OFFLINE else "")
