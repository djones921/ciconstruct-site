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
import json
import re

import yaml

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://ciconstruct.com"
HERO_ART = (ROOT / "tools" / "hero.svg").read_text()


def load(name):
    return yaml.safe_load((ROOT / "content" / f"{name}.yml").read_text()) or {}


S = load("site")
TODAY = S["content_date"]            # a fixed date so that rebuilding without a content change produces identical files
YEAR = datetime.date.today().year


def load_dir(name):
    return sorted((yaml.safe_load(f.read_text()) | {"slug": f.stem} for f in (ROOT / "content" / name).glob("*.yml")),
                  key=lambda d: (d.get("order", 999), d["slug"]))


SERVICES, MARKETS, AREAS, POSTS = load_dir("services"), load_dir("markets"), load_dir("areas"), load_dir("insights")
SVC = {x["slug"]: x for x in SERVICES}
POST = {x["slug"]: x for x in POSTS}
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



def asset(path):
    """Asset URL with a content hash, so a browser can never show a stale stylesheet or script after a deploy."""
    return f"/assets/{path}?v={hashlib.sha1((ROOT / 'assets' / path).read_bytes()).hexdigest()[:8]}"


def url(path):
    return SITE + "/" + path


ORG_ID, WEB_ID = SITE + "/#organization", SITE + "/#website"


def org_node():
    a = S["address"]
    n = {"@type": "GeneralContractor", "@id": ORG_ID, "name": S["company"], "legalName": S["legal_name"], "alternateName": S["former_name"],
         "url": SITE + "/", "logo": SITE + "/assets/img/icon-512.png", "image": SITE + "/assets/img/og.png",
         "description": load("home")["description"],
         "address": {"@type": "PostalAddress", "streetAddress": a["street"], "addressLocality": a["city"], "addressRegion": a["state_code"], "postalCode": a["zip"], "addressCountry": "US"},
         "areaServed": [{"@type": "City", "name": t, "containedInPlace": {"@type": "State", "name": "North Carolina"}} for t in load("areas")["towns"]],
         "knowsAbout": [x["label"] for x in SERVICES],
         "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Construction services", "itemListElement": [
             {"@type": "Offer", "itemOffered": {"@id": url(f"capabilities/{x['slug']}/") + "#service"}} for x in SERVICES]}}
    if S.get("phone"): n["telephone"] = S["phone"]
    if S.get("geo"): n["geo"] = {"@type": "GeoCoordinates", "latitude": S["geo"]["lat"], "longitude": S["geo"]["lng"]}
    if S.get("hours"): n["openingHoursSpecification"] = [{"@type": "OpeningHoursSpecification", "dayOfWeek": h["days"], "opens": h["opens"], "closes": h["closes"]} for h in S["hours"]]
    if S.get("license"): n["hasCredential"] = {"@type": "EducationalOccupationalCredential", "credentialCategory": "license", "name": S["license"]["name"] + ", " + S["license"]["classification"] + " classification", "identifier": S["license"]["number"],
                                                 "recognizedBy": {"@type": "Organization", "name": "North Carolina Licensing Board for General Contractors"}}
    same = [u for u in (S.get("profiles") or {}).values() if u]
    if same: n["sameAs"] = same
    return n


def graph(path, title, description, kind, crumbs, extra):
    page_id = url(path) + "#webpage"
    nodes = [org_node(),
             {"@type": "WebSite", "@id": WEB_ID, "url": SITE + "/", "name": S["company"], "publisher": {"@id": ORG_ID}, "inLanguage": "en-US"},
             {"@type": kind, "@id": page_id, "url": url(path), "name": title, "description": description, "isPartOf": {"@id": WEB_ID},
              "about": {"@id": ORG_ID}, "inLanguage": "en-US", "dateModified": str(TODAY)}]
    if crumbs:
        nodes[-1]["breadcrumb"] = {"@id": url(path) + "#breadcrumb"}
        nodes.append({"@type": "BreadcrumbList", "@id": url(path) + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": url(pth)} for i, (n, pth) in enumerate([("Home", "")] + crumbs)]})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": nodes + extra}, ensure_ascii=False) + "</script>"


def faq_node(path, faqs):
    return {"@type": "FAQPage", "@id": url(path) + "#faq", "isPartOf": {"@id": url(path) + "#webpage"}, "mainEntity": [
        {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in faqs]}


def layout(*, path, title, description, body, extra_head="", noindex=False):
    nav = "".join(f'<a href="/{e(n["href"])}">{e(n["label"])}</a>' for n in S["nav"]) + f'<a class="btn" href="/contact/">{e(S["contact_button"])}</a>'
    canonical = url(path)
    a = S["address"]
    phone = f"<br>{e(S['phone'])}" if S.get("phone") else ""
    hrs = "".join(f"<br>{e(h['label'])}" for h in S.get("hours") or [])
    lic = f"<br>{e(S['license']['name'])} {e(S['license']['number'])} · {e(S['license']['classification'])}" if S.get("license") else ""
    flist = lambda items: "".join(f'<li><a href="/{h}">{e(l)}</a></li>' for l, h in items)
    return f"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{canonical}">'}
<meta http-equiv="Content-Security-Policy" content="{GATE_CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#050505">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_US">
<meta property="og:site_name" content="{e(S["company"])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/assets/img/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/img/icon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/icon-180.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/montserrat-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{asset("site.css")}">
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
        <img src="/assets/img/logo-horizontal-dark.png" alt="{e(S["company"])}" width="1200" height="299" loading="lazy">
        <address>{e(S["legal_name"])}<br>{e(a["street"])}<br>{e(a["city"])}, {e(a["state"])} {e(a["zip"])}{phone}{hrs}{lic}<br>{e(S["service_area"])}</address>
      </div>
      <div><h2>Capabilities</h2><ul>{flist([(x["label"], f"capabilities/{x['slug']}/") for x in SERVICES])}</ul></div>
      <div><h2>Markets and areas</h2><ul>{flist([(x["label"], f"markets/{x['slug']}/") for x in MARKETS] + [("Service areas", "service-areas/")] + [(x["place"], f"service-areas/{x['slug']}/") for x in AREAS])}</ul></div>
      <div><h2>Company</h2><ul>{flist([("Projects", "projects/"), ("Safety and quality", "safety/"), ("About", "about/"), ("Insights", "insights/"), ("FAQ", "faq/"), ("Subcontractors and vendors", "subcontractors/"), ("Careers", "careers/"), ("Contact", "contact/"), ("Privacy notice", "privacy/")])}</ul></div>
    </div>
    <div class="legal"><span>© {YEAR} {e(S["legal_name"])} All rights reserved. Formerly {e(S["former_name"])}.</span><span>{e(S["tagline"])}</span></div>
  </div>
</footer>
<script src="/assets/config.js"></script>
<script src="{asset("site.js")}"></script>
</body>
</html>
"""


def crumbs_html(crumbs):
    if not crumbs: return ""
    items = [("Home", "")] + crumbs
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(
        f'<li aria-current="page">{e(n)}</li>' if i == len(items) - 1 else f'<li><a href="/{p}">{e(n)}</a></li>' for i, (n, p) in enumerate(items)) + "</ol></nav>"

def head(block, link=None, lead=True):
    h = f'<div class="head"><div><span class="eyebrow">{e(block["eyebrow"])}</span><h2>{e(block["title"])}</h2></div>'
    if link: h += f'<a class="arrow" href="{link[0]}">{e(link[1])} →</a>'
    h += "</div>"
    if lead and block.get("lead"): h += f'<p class="lead muted">{e(block["lead"])}</p>'
    return h

def split_head(block, dark=False):
    cls = "lead" if dark else "lead muted"
    return f'<div class="split"><div><span class="eyebrow">{e(block["eyebrow"])}</span><h2>{e(block["title"])}</h2></div><p class="{cls}">{e(block.get("lead", ""))}</p></div>'

def page_hero(h, crumbs=None):
    return f'<section class="page-hero"><div class="wrap">{crumbs_html(crumbs)}<span class="eyebrow">{e(h["eyebrow"])}</span><h1>{e(h["headline"])}</h1><p class="lead">{e(h["lead"])}</p></div></section>'

def cards(items):
    return '<div class="grid c3">' + "".join(f'<div class="card">{icon(i.get("icon", "gmp"))}<h3>{e(i["title"])}</h3><p>{e(i["body"])}</p></div>' for i in items) + "</div>"

def link_cards(items, cols=3):
    """items: (href, title, body, icon or None)"""
    return f'<div class="grid c{cols}">' + "".join(
        f'<a class="card link" href="/{h}">{icon(ic) if ic else ""}<h3>{e(t)}</h3><p>{e(b)}</p></a>' for h, t, b, ic in items) + "</div>"

def service_cards(slugs=None):
    return link_cards([(f"capabilities/{x['slug']}/", x["label"], x["card"], x["icon"]) for x in SERVICES if slugs is None or x["slug"] in slugs])

def project_cards(items):
    return '<div class="grid c3">' + "".join(
        f'<a class="pcard" href="/projects/{p["slug"]}/">{figure(p)}<span class="tag">{e(p["tag"])}</span><h3>{e(p["title"])}</h3><p class="muted">{e(p["meta"])}</p></a>' for p in items) + "</div>"

def post_cards(items):
    return link_cards([(f"insights/{x['slug']}/", x["h1"], x["lead"], None) for x in items])

def steps():
    return '<div class="grid c4">' + "".join(f'<div class="card step"><span class="num">{e(s["num"])}</span><h3>{e(s["title"])}</h3><p class="muted">{e(s["body"])}</p></div>' for s in S["steps"]) + "</div>"

def stats():
    return '<div class="stats">' + "".join(f'<div class="stat"><b>{e(s["value"])}</b><span>{e(s["label"])}</span></div>' for s in S["stats"]) + "</div>"

def checks(items):
    return '<ul class="checks">' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"

def faq_html(faqs):
    return '<div class="faq">' + "".join(f'<div><h3>{e(f["q"])}</h3><p>{e(f["a"])}</p></div>' for f in faqs) + "</div>"

def cta(block):
    return f'<section class="cta"><div class="wrap"><h2>{e(block["title"])}</h2><a class="btn" href="/contact/">{e(block["button"])}</a></div></section>'

def contact_form():
    f = S["form"]
    opts = "".join(f"<option>{e(k)}</option>" for k in f["kinds"])
    return f"""<form class="contact" method="post" action="/contact/" novalidate data-thanks="{e(f["thanks"])}" data-fallback="{e(S["emails"]["fallback"])}">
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
# Each builder returns: meta (title, description), body, breadcrumb trail [(name, path)], schema.org page type, extra graph nodes.
def build_home():
    c = load("home"); h = c["hero"]; ar = c["areas"]
    featured = [p for p in PROJECTS if p.get("featured")][: c["projects"].get("count", 3)] or PROJECTS[:3]
    towns = load("areas")["towns"]
    body = f"""
<section class="hero">{HERO_ART}
  <div class="wrap">
    <span class="eyebrow">{e(h["eyebrow"])}</span>
    <h1>{e(h["headline"])}</h1>
    <div class="row"><p class="lead">{e(h["lead"])}</p><a class="arrow" href="/{e(h["link_href"])}">{e(h["link_text"])} →</a></div>
  </div>
</section>
<div class="strip"><div class="wrap"><strong>{e(c["sectors_label"])}</strong>{"".join(f'<a href="/markets/{m["slug"]}/">{e(m["label"])}</a>' for m in MARKETS)}</div></div>
<section class="block"><div class="wrap">
    {split_head(c["capabilities"])}
    {service_cards()}
    <p class="more"><a class="arrow" href="/capabilities/">{e(c["capabilities"]["link_text"])} →</a></p>
</div></section>
<section class="block dark" id="projects"><div class="wrap">
    {head(c["projects"], link=("/projects/", c["projects"]["link_text"]))}
    {project_cards(featured)}
</div></section>
<section class="block paper"><div class="wrap">
    {head(c["process"])}
    {steps()}
</div></section>
<section class="block dark"><div class="wrap">
    {split_head(c["safety"], dark=True)}
    {stats()}
    <p class="more"><a class="arrow" href="/safety/">{e(c["safety"]["link_text"])} →</a></p>
</div></section>
<section class="block"><div class="wrap split">
    <div><span class="eyebrow">{e(ar["eyebrow"])}</span><h2>{e(ar["title"])}</h2></div>
    <div><p class="lead muted">{e(ar["lead"])}</p><p>We serve owners in {e(", ".join(towns[:-1]))} and {e(towns[-1])}.</p>
    <p class="more">{" ".join(f'<a class="arrow" href="/service-areas/{x["slug"]}/">{e(x["place"])} →</a>' for x in AREAS)} <a class="arrow" href="/service-areas/">All service areas →</a></p></div>
</div></section>
<section class="block paper"><div class="wrap">
    {head(c["insights"], link=("/insights/", c["insights"]["link_text"]))}
    {post_cards(POSTS[:3])}
</div></section>
<section class="block" id="contact"><div class="wrap split">
    <div><span class="eyebrow">{e(c["contact"]["eyebrow"])}</span><h2>{e(c["contact"]["title"])}</h2><p class="lead muted">{e(c["contact"]["lead"])}</p></div>
    {contact_form()}
</div></section>
"""
    return c, body, [], "WebPage", []


def build_capabilities():
    c = load("capabilities"); u = c["utilities"]; crumbs = [("Capabilities", "capabilities/")]
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block"><div class="wrap">{service_cards()}</div></section>
<section class="block dark"><div class="wrap">
  <div class="split"><div><span class="eyebrow">{e(u["eyebrow"])}</span><h2>{e(u["title"])}</h2></div>
  <div><p class="lead">{e(u["lead"])}</p><div class="util">{"".join(f"<span>{e(i)}</span>" for i in u["items"])}</div></div></div>
</div></section>
<section class="block paper"><div class="wrap">
  {head(c["markets"])}
  {link_cards([(f"markets/{m['slug']}/", m["label"], m["card"], None) for m in MARKETS])}
</div></section>
<section class="block"><div class="wrap">
  {head(c["delivery"])}
  <div class="grid c3">{"".join(f'<div class="card"><h3>{e(i["title"])}</h3><p>{e(i["body"])}</p></div>' for i in c["delivery"]["items"])}</div>
</div></section>
<section class="block dark"><div class="wrap">{head(c["process"])}{steps()}</div></section>
{cta(c["cta"])}
"""
    items = {"@type": "ItemList", "@id": url("capabilities/") + "#services", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": url(f"capabilities/{x['slug']}/"), "name": x["label"]} for i, x in enumerate(SERVICES)]}
    return c, body, crumbs, "CollectionPage", [items]


def related_block(services, article=None, title="Related capabilities"):
    items = [(f"capabilities/{s}/", SVC[s]["label"], SVC[s]["card"], SVC[s]["icon"]) for s in services]
    extra = ""
    if article:
        a = POST[article]
        extra = f'<p class="more">Further reading: <a href="/insights/{a["slug"]}/">{e(a["h1"])}</a>. Ready to talk? <a href="/contact/">Contact our team</a>.</p>'
    return f'<section class="block paper"><div class="wrap"><div class="head"><div><span class="eyebrow">Related</span><h2>{e(title)}</h2></div></div>{link_cards(items)}{extra}</div></section>'


def detail(c, path, crumbs, kind_node=None, related_title="Related capabilities"):
    """Shared layout for a service, market or town page."""
    hero = {"eyebrow": c["eyebrow"], "headline": c["h1"], "lead": c["lead"]}
    secs = "".join(f'<div><h3>{e(s["title"])}</h3>{"".join(f"<p>{e(t)}</p>" for t in s["body"])}</div>' for s in c.get("sections") or [])
    why = f'<section class="block dark"><div class="wrap split"><div><span class="eyebrow">Why Cameron</span><h2>What you get</h2></div><div>{checks(c["why"])}</div></div></section>' if c.get("why") else ""
    body = f"""
{page_hero(hero, crumbs)}
<section class="block"><div class="wrap split">
  <div class="prose">{"".join(f"<p>{e(t)}</p>" for t in c["intro"])}</div>
  <div><h2 class="h3">{e(c["scope_title"])}</h2>{checks(c["scope"])}</div>
</div></section>
<section class="block paper"><div class="wrap"><div class="grid c2 prose-grid">{secs}</div></div></section>
{why}
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">FAQ</span><h2>Common questions</h2></div>
  {faq_html(c["faqs"])}
</div></section>
{related_block(c.get("related") or c.get("services"), c.get("article"), related_title)}
{cta({"title": "Have a scope to discuss?", "button": "Contact us"})}
"""
    nodes = [faq_node(path, c["faqs"])] + ([kind_node] if kind_node else [])
    return c, body, crumbs, "WebPage", nodes


def build_service(c):
    path = f"capabilities/{c['slug']}/"
    node = {"@type": "Service", "@id": url(path) + "#service", "name": c["label"], "serviceType": c["label"], "description": c["description"],
            "provider": {"@id": ORG_ID}, "areaServed": {"@type": "State", "name": "North Carolina"}, "url": url(path)}
    return detail(c, path, [("Capabilities", "capabilities/"), (c["label"], path)], node)


def build_market(c):
    path = f"markets/{c['slug']}/"
    return detail(c, path, [("Capabilities", "capabilities/"), (c["label"], path)], None, "Capabilities for this market")


def build_area(c):
    path = f"service-areas/{c['slug']}/"
    return detail(c, path, [("Service areas", "service-areas/"), (c["place"], path)], None, "What we build here")


def build_areas():
    c = load("areas"); crumbs = [("Service areas", "service-areas/")]
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block"><div class="wrap split">
  <div class="prose">{"".join(f"<p>{e(t)}</p>" for t in c["intro"])}</div>
  <div><h2 class="h3">{e(c["towns_title"])}</h2><div class="util">{"".join(f"<span>{e(t)}</span>" for t in c["towns"])}</div></div>
</div></section>
<section class="block paper"><div class="wrap">
  <div class="head"><div><span class="eyebrow">Local pages</span><h2>Where we work most</h2></div></div>
  {link_cards([(f"service-areas/{x['slug']}/", x["place"], x["lead"], None) for x in AREAS], 2)}
</div></section>
<section class="block"><div class="wrap"><div class="head"><div><span class="eyebrow">Capabilities</span><h2>What we build across the region</h2></div></div>{service_cards()}</div></section>
{cta(c["cta"])}
"""
    items = {"@type": "ItemList", "@id": url("service-areas/") + "#areas", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": url(f"service-areas/{x['slug']}/"), "name": x["place"]} for i, x in enumerate(AREAS)]}
    return c, body, crumbs, "CollectionPage", [items]


def build_projects():
    c = load("projects"); n = c["numbers"]; crumbs = [("Projects", "projects/")]
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block dark"><div class="wrap">
  <div class="grid c2">{"".join(f'<a class="pcard tall" href="/projects/{p["slug"]}/">{figure(p)}<span class="tag">{e(p["tag"])}</span><h3>{e(p["title"])}</h3><p>{e(p["summary"])}</p><p class="muted">{e(p["meta"])}</p></a>' for p in PROJECTS)}</div>
</div></section>
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">{e(n["eyebrow"])}</span><h2>{e(n["title"])}</h2></div>
  <div>{checks(n["items"])}</div>
</div></section>
{cta(c["cta"])}
"""
    items = {"@type": "ItemList", "@id": url("projects/") + "#projects", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": url(f"projects/{p['slug']}/"), "name": p["title"]} for i, p in enumerate(PROJECTS)]}
    return c, body, crumbs, "CollectionPage", [items]


def build_project(p):
    path = f"projects/{p['slug']}/"; crumbs = [("Projects", "projects/"), (p["title"], path)]
    place, year, setting = [x.strip() for x in p["meta"].split("·")]
    c = {"title": p["page_title"], "description": p["page_description"]}
    body = f"""
{page_hero({"eyebrow": p["tag"], "headline": p["title"], "lead": p["summary"]}, crumbs)}
<section class="block"><div class="wrap split">
  <div class="pcard tall">{figure(p)}</div>
  <div><h2 class="h3">Project facts</h2>
  <dl class="facts"><div><dt>Location</dt><dd>{e(place)}</dd></div><div><dt>Year</dt><dd>{e(year)}</dd></div><div><dt>Setting</dt><dd>{e(setting)}</dd></div><div><dt>Scope</dt><dd>{e(p["tag"])}</dd></div><div><dt>Client</dt><dd>Withheld under confidentiality. References on request.</dd></div></dl>
  </div>
</div></section>
{related_block(p["services"], None, "Capabilities on this project")}
{cta({"title": "Want to see a project up close?", "button": "Request references"})}
"""
    node = {"@type": "CreativeWork", "@id": url(path) + "#project", "name": p["title"], "description": p["summary"], "creator": {"@id": ORG_ID},
            "locationCreated": {"@type": "Place", "name": place}, "dateCreated": year, "genre": p["tag"]}
    return c, body, crumbs, "WebPage", [node]


def build_safety():
    c = load("safety"); q = c["quality"]; crumbs = [("Safety and quality", "safety/")]
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block"><div class="wrap">{cards(c["program"])}</div></section>
<section class="block dark"><div class="wrap split">
  <div><span class="eyebrow">{e(q["eyebrow"])}</span><h2>{e(q["title"])}</h2></div>
  <div><p class="lead">{e(q["lead"])}</p>{checks(q["items"])}</div>
</div></section>
{related_block(["live-facility-construction", "commissioning-and-turnover", "cleanroom-construction"], "building-inside-an-operating-plant")}
{cta(c["cta"])}
"""
    return c, body, crumbs, "WebPage", []


def build_about():
    c = load("about"); b = c["belief"]; L = c["leadership"]; w = c["where"]; a = S["address"]; crumbs = [("About", "about/")]
    def person(p):
        img = f'<img class="portrait" src="{e(p["photo"])}" alt="{e(p["name"])}" loading="lazy" width="240" height="240">' if p.get("photo") else ""
        return f'<div class="card">{img}<h3>{e(p["name"])}</h3><p class="role">{e(p["role"])}</p><p class="muted">{e(p["bio"])}</p></div>'
    people = "".join(person(p) for p in L["people"])
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">{e(b["eyebrow"])}</span><h2>{e(b["title"])}</h2></div>
  <div class="prose">{"".join(f"<p>{e(t)}</p>" for t in b["paragraphs"])}<p>See <a href="/capabilities/">what we build</a>, <a href="/projects/">recent projects</a> and <a href="/safety/">how we manage safety and quality</a>.</p></div>
</div></section>
<section class="block paper"><div class="wrap">
  {head(L)}
  <div class="team">{people}</div>
</div></section>
<section class="block dark"><div class="wrap split">
  <div><span class="eyebrow">{e(w["eyebrow"])}</span><h2>{e(w["title"])}</h2></div>
  <div><p class="lead">{e(w["lead"])}</p><address class="muted">{e(a["street"])}, {e(a["city"])}, {e(a["state"])} {e(a["zip"])}</address><p class="more"><a class="arrow" href="/service-areas/">Service areas →</a></p></div>
</div></section>
{cta(c["cta"])}
"""
    lead = L["people"][0]
    person_node = {"@type": "Person", "@id": SITE + "/about/#principal", "name": lead["name"], "jobTitle": lead["role"], "worksFor": {"@id": ORG_ID}}
    return c, body, crumbs, "AboutPage", [person_node]


def build_careers():
    c = load("careers"); o = c["openings"]; lf = c["looking_for"]; ap = c["apply"]; crumbs = [("Careers", "careers/")]
    roles = "".join(f'<div class="card"><h3>{e(r["title"])}</h3><p class="role">{e(r.get("location", ""))}</p><p class="muted">{e(r.get("summary", ""))}</p></div>' for r in o.get("roles") or [])
    openings = (f'<div class="grid c2">{roles}</div>' if roles else "")
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">{e(o["eyebrow"])}</span><h2>{e(o["title"])}</h2><p class="muted">{e(o["body"])}</p>{openings}</div>
  <div><h3>{e(lf["title"])}</h3>{checks(lf["items"])}</div>
</div></section>
<section class="block paper"><div class="wrap split">
  <div><span class="eyebrow">{e(ap["eyebrow"])}</span><h2>{e(ap["title"])}</h2><p class="muted">{e(ap["body"])}</p></div>
  {contact_form()}
</div></section>
"""
    return c, body, crumbs, "WebPage", []


def build_subcontractors():
    c = load("subcontractors"); x = c["expect"]; ap = c["apply"]; crumbs = [("Subcontractors and vendors", "subcontractors/")]
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">{e(x["eyebrow"])}</span><h2>{e(x["title"])}</h2><p class="more">Read about our <a href="/safety/">safety and quality program</a>.</p></div>
  <div>{checks(x["items"])}</div>
</div></section>
<section class="block paper"><div class="wrap split">
  <div><span class="eyebrow">{e(ap["eyebrow"])}</span><h2>{e(ap["title"])}</h2><p class="muted">{e(ap["body"])}</p></div>
  {contact_form()}
</div></section>
"""
    return c, body, crumbs, "WebPage", []


def build_contact():
    c = load("contact"); a = S["address"]; x = c["aside"]; crumbs = [("Contact", "contact/")]
    hours = "".join(f"<br>{e(h['label'])}" for h in S.get("hours") or [])
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block"><div class="wrap split">
  <div>
    <h2 class="h3">{e(c["office_title"])}</h2><address class="muted">{e(S["legal_name"])}<br>{e(a["street"])}<br>{e(a["city"])}, {e(a["state"])} {e(a["zip"])}{f"<br>{e(S['phone'])}" if S.get("phone") else ""}{hours}</address>
    <h2 class="h3">{e(x["title"])}</h2>
    <p class="muted">{e(x["body"])}</p>
  </div>
  {contact_form()}
</div></section>
"""
    return c, body, crumbs, "ContactPage", []


def build_faq():
    c = load("faq"); crumbs = [("FAQ", "faq/")]
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block"><div class="wrap">{faq_html(c["faqs"])}</div></section>
{related_block(["construction-management", "live-facility-construction", "commissioning-and-turnover"], "choosing-a-pharmaceutical-general-contractor", "Where to go next")}
{cta(c["cta"])}
"""
    return c, body, crumbs, "WebPage", [faq_node("faq/", c["faqs"])]


def build_insights():
    c = load("insights"); crumbs = [("Insights", "insights/")]
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block"><div class="wrap">{post_cards(POSTS)}</div></section>
{cta(c["cta"])}
"""
    items = {"@type": "ItemList", "@id": url("insights/") + "#posts", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": url(f"insights/{x['slug']}/"), "name": x["h1"]} for i, x in enumerate(POSTS)]}
    return c, body, crumbs, "CollectionPage", [items]


def build_post(c):
    path = f"insights/{c['slug']}/"; crumbs = [("Insights", "insights/"), (c["h1"], path)]
    text = "".join(f'<h2>{e(s["h"])}</h2>' + "".join(f"<p>{e(t)}</p>" for t in s["p"]) for s in c["sections"])
    links = " and ".join(f'<a href="/capabilities/{s}/">{e(SVC[s]["label"].lower())}</a>' for s in c["services"])
    body = f"""
<section class="page-hero"><div class="wrap">{crumbs_html(crumbs)}<span class="eyebrow">Insights</span><h1 class="article">{e(c["h1"])}</h1><p class="lead">{e(c["lead"])}</p><p class="byline">{e(S["company"])} · <time datetime="{c["date"]}">{c["date"]:%B %-d, %Y}</time></p></div></section>
<section class="block"><div class="wrap"><article class="prose">{text}
<p class="more">Cameron Industrial Construction is a Raleigh general contractor for pharmaceutical and industrial owners. Related services: {links}. To discuss a project, <a href="/contact/">contact our team</a>.</p></article></div></section>
{related_block(c["services"], None)}
{cta({"title": "Have a project to talk through?", "button": "Contact us"})}
"""
    words = sum(len(t.split()) for s in c["sections"] for t in s["p"])
    node = {"@type": "Article", "@id": url(path) + "#article", "headline": c["h1"], "description": c["description"], "datePublished": str(c["date"]),
            "dateModified": str(c["date"]), "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID}, "mainEntityOfPage": {"@id": url(path) + "#webpage"},
            "image": SITE + "/assets/img/og.png", "wordCount": words, "inLanguage": "en-US"}
    return c, body, crumbs, "WebPage", [node]


def build_privacy():
    c = load("privacy"); crumbs = [("Privacy notice", "privacy/")]
    secs = "".join(f'<h2>{e(s["title"])}</h2><p>{e(s["body"])}</p>' for s in c["sections"])
    body = f"""
{page_hero(c["hero"], crumbs)}
<section class="block"><div class="wrap prose">{secs}<p class="muted">Privacy questions: <a href="mailto:{e(S["emails"]["privacy"])}">{e(S["emails"]["privacy"])}</a>. Last updated {TODAY:%B %Y}.</p></div></section>
"""
    return c, body, crumbs, "WebPage", []


def build_404():
    body = '<section class="page-hero"><div class="wrap"><span class="eyebrow">404</span><h1>That page is not here</h1><p class="lead">The address may have changed. Try the menu above, or <a href="/">go to the home page</a>.</p></div></section>'
    return {"title": f"Page not found | {S['company']}", "description": "That page is not here."}, body, None, None, []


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



# path -> builder. A path ending in "/" is written as <path>index.html; lastmod is the article date or the content date.
PAGES = {"": build_home, "capabilities/": build_capabilities}
PAGES |= {f"capabilities/{x['slug']}/": (lambda x=x: build_service(x)) for x in SERVICES}
PAGES |= {f"markets/{x['slug']}/": (lambda x=x: build_market(x)) for x in MARKETS}
PAGES |= {"projects/": build_projects} | {f"projects/{p['slug']}/": (lambda p=p: build_project(p)) for p in PROJECTS}
PAGES |= {"service-areas/": build_areas} | {f"service-areas/{x['slug']}/": (lambda x=x: build_area(x)) for x in AREAS}
PAGES |= {"safety/": build_safety, "about/": build_about, "insights/": build_insights}
PAGES |= {f"insights/{x['slug']}/": (lambda x=x: build_post(x)) for x in POSTS}
PAGES |= {"faq/": build_faq, "subcontractors/": build_subcontractors, "careers/": build_careers, "contact/": build_contact, "privacy/": build_privacy, "404.html": build_404}
LASTMOD = {f"insights/{x['slug']}/": x["date"] for x in POSTS}


def out_file(path):
    return ROOT / (path + "index.html" if path == "" or path.endswith("/") else path)


def render(path, fn):
    c, body, crumbs, kind, nodes = fn()
    if path == "404.html":
        return c, layout(path=path, title=c["title"], description=c["description"], body=body, noindex=True)
    page = layout(path=path, title=c["title"], description=c["description"], body=body,
                  extra_head=graph(path, c["title"], c["description"], kind, crumbs, nodes))
    return c, page


def validate(path, c, page):
    """Build-time checks from the SEO program. A failure stops the build so a bad page can never be deployed."""
    errs = []
    if path != "404.html":
        if len(c["title"]) > 60: errs.append(f"title is {len(c['title'])} characters (limit 60)")
        if not 140 <= len(c["description"]) <= 160: errs.append(f"description is {len(c['description'])} characters (140 to 160)")
    if len(re.findall(r"<h1[ >]", page)) != 1: errs.append("page must have exactly one h1")
    visible = re.sub(r"<script.*?</script>", "", page, flags=re.S)
    if "\u2014" in page: errs.append("em dash in output")
    if re.search(r"\[[A-Z ]{3,}\]|TODO|lorem ipsum|XXXX", visible, flags=re.I): errs.append("placeholder text in output")
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, flags=re.S):
        g = json.loads(block)["@graph"]; ids = {n["@id"] for n in g if "@id" in n}
        def refs(o):
            if isinstance(o, dict):
                if set(o) == {"@id"}: yield o["@id"]
                for v in o.values(): yield from refs(v)
            elif isinstance(o, list):
                for v in o: yield from refs(v)
        missing = {r for r in refs(g) if r not in ids and not r.endswith("#service")}
        if missing: errs.append(f"schema @id not defined on the page: {sorted(missing)}")
    return [f"{path or '/'}: {x}" for x in errs]


OFFLINE = (os.environ.get("SITE_STATUS") or S.get("status") or "live").strip().lower() == "offline"   # SITE_STATUS lets CI test the live build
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
    (ROOT / "assets" / "holding.css").write_text(HOLDING_CSS + "\n")

problems, inventory = [], []
for path, fn in PAGES.items():
    c, page = render(path, fn)
    problems += validate(path, c, page)
    text = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style|svg|header|footer).*?</\1>", " ", page, flags=re.S))
    inventory.append((path or "/", len(c["title"]), len(c["description"]), len(text.split()), page.count("application/ld+json")))
    f = out_file(path); f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(holding_page(GATE) if OFFLINE else page)
    if GATE:
        b = PREVIEW_DIR / (str(f.relative_to(ROOT))[:-5] + ".bin"); b.parent.mkdir(parents=True, exist_ok=True)
        iv = os.urandom(12)
        b.write_bytes(iv + AESGCM(_key).encrypt(iv, page.encode(), None))
if problems:
    raise SystemExit("SEO checks failed:\n  " + "\n  ".join(problems))
(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs" / "page-inventory.csv").write_text("path,title_chars,description_chars,body_words,schema_blocks\n" + "".join(",".join(map(str, r)) + "\n" for r in inventory))

CRAWLERS = ["Googlebot", "Bingbot", "DuckDuckBot", "Applebot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "CCBot"]
robots_live = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in CRAWLERS) + f"User-agent: *\nAllow: /\nDisallow: /assets/preview/\nDisallow: /docs/\n\nSitemap: {SITE}/sitemap.xml\n"
(ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if OFFLINE else robots_live)
urls = [] if OFFLINE else [p for p in PAGES if p != "404.html"]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{url(u)}</loc><lastmod>{LASTMOD.get(u, TODAY)}</lastmod></url>\n" for u in urls) + "</urlset>\n")
a = S["address"]
llms = (f"# {S['company']}\n\n> {load('home')['description']}\n\n{S['legal_name']}, formerly {S['former_name']}. {a['street']}, {a['city']}, {a['state_code']} {a['zip']}. {S['service_area']}.\n\n"
        "## Capabilities\n" + "".join(f"- [{x['label']}]({url('capabilities/' + x['slug'] + '/')}): {x['card']}\n" for x in SERVICES) +
        "\n## Markets\n" + "".join(f"- [{x['label']}]({url('markets/' + x['slug'] + '/')}): {x['card']}\n" for x in MARKETS) +
        "\n## Service areas\n" + "".join(f"- [{x['place']}]({url('service-areas/' + x['slug'] + '/')}): {x['lead']}\n" for x in AREAS) +
        "\n## Insights\n" + "".join(f"- [{x['h1']}]({url('insights/' + x['slug'] + '/')}): {x['lead']}\n" for x in POSTS) +
        f"\n## Company\n- [Projects]({url('projects/')})\n- [Safety and quality]({url('safety/')})\n- [About]({url('about/')})\n- [FAQ]({url('faq/')})\n- [Contact]({url('contact/')})\n")
for name, text in (("llms.txt", llms), ("humans.txt", f"/* TEAM */\n{S['legal_name']}\n{a['city']}, {a['state']}, USA\n\n/* SITE */\nStatic HTML generated from content files. No trackers, no third-party scripts.\nLast update: {TODAY}\n")):
    (ROOT / name).unlink(missing_ok=True) if OFFLINE else (ROOT / name).write_text(text)
(ROOT / "site.webmanifest").write_text('{"name":"Cameron Industrial Construction","short_name":"Cameron","icons":[{"src":"/assets/img/icon-180.png","sizes":"180x180","type":"image/png"},{"src":"/assets/img/icon-512.png","sizes":"512x512","type":"image/png"}],"theme_color":"#050505","background_color":"#050505","display":"browser","start_url":"/"}\n')
(ROOT / ".well-known").mkdir(exist_ok=True)
(ROOT / ".well-known" / "security.txt").write_text(f"Contact: mailto:{S['emails']['security']}\nExpires: {YEAR + 1}-12-31T00:00:00.000Z\nPreferred-Languages: en\nCanonical: {SITE}/.well-known/security.txt\n")
(ROOT / "CNAME").write_text("ciconstruct.com\n")
(ROOT / ".nojekyll").write_text("")
print("built", len(PAGES), "pages from content/", ("(OFFLINE holding page, private preview on)" if GATE else "(OFFLINE holding page)") if OFFLINE else "")
