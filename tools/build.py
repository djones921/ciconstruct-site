"""Builds the static pages of ciconstruct.com from one layout. Run from the repository root:
    python3 tools/build.py
Output goes to the repository root (index.html, capabilities.html, ...). No framework, no build
dependencies: GitHub Pages serves the files as they are."""
from pathlib import Path
import html, datetime

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://ciconstruct.com"
HERO_ART = (ROOT / "tools" / "hero.svg").read_text()
YEAR = datetime.date.today().year

NAV = [("capabilities.html", "Capabilities"), ("projects.html", "Projects"), ("safety.html", "Safety"),
       ("about.html", "About"), ("careers.html", "Careers")]

ICONS = {
    "lab": "M9 3h6M10 3v6L4.5 18.5A2 2 0 0 0 6.2 21.5h11.6a2 2 0 0 0 1.7-3L14 9V3M7 15h10",
    "gmp": "M3 21V10l6 4V10l6 4V6l6 4v11H3zM7 17h2M12 17h2M17 17h2",
    "clean": "M4 4h16v16H4zM4 9h16M9 9v11M15 9v11M8 6.5h.01M12 6.5h.01M16 6.5h.01",
    "mep": "M4 12h5l2-5 3 10 2-5h4",
    "cx": "M9 4h6l1 2h3v15H5V6h3l1-2zM9 13l2 2 4-4",
    "shield": "M12 3l8 3v6c0 5-3.5 8.5-8 9-4.5-.5-8-4-8-9V6l8-3zM9 12l2 2 4-4",
}
def icon(k): return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[k]}"></path></svg>'

def art(kind):
    """Schematic placeholders in the brand palette until project photography is added (one SVG per card)."""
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

def layout(*, path, title, description, body, dark_first=False, extra_head=""):
    nav = "".join(f'<a href="/{h}">{l}</a>' for h, l in NAV) + '<a class="btn" href="/contact.html">Contact us</a>'
    canonical = SITE + ("/" if path == "index.html" else "/" + path)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self' https://*.supabase.co; form-action 'self' mailto:; base-uri 'self'; object-src 'none'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#050505">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cameron Industrial Construction">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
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
    <a class="brand" href="/" aria-label="Cameron Industrial Construction home"><img src="/assets/img/logo-horizontal-dark.png" alt="Cameron Industrial Construction" width="1200" height="299"></a>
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
        <img src="/assets/img/logo-horizontal-dark.png" alt="Cameron Industrial Construction" width="1200" height="299">
        <address>2805 Sweetwill Lane<br>Raleigh, North Carolina 27606<br>Serving the Research Triangle and the US Southeast</address>
      </div>
      <div><h4>Company</h4><ul><li><a href="/capabilities.html">Capabilities</a></li><li><a href="/projects.html">Projects</a></li><li><a href="/safety.html">Safety</a></li><li><a href="/about.html">About</a></li><li><a href="/careers.html">Careers</a></li></ul></div>
      <div><h4>Contact</h4><ul><li><a href="/contact.html">Start a project</a></li><li><a href="/contact.html#subs">Subcontractors and vendors</a></li><li><a href="mailto:ap@ciconstruct.com">ap@ciconstruct.com</a> for invoices</li><li><a href="mailto:ar@ciconstruct.com">ar@ciconstruct.com</a> for remittances</li></ul></div>
      <div><h4>Clients and partners</h4><ul><li><a href="https://projects.ciconstruct.com/" rel="noopener">Project Intelligence sign-in</a></li><li><a href="https://projects.ciconstruct.com/permits/" rel="noopener">Permit requests</a></li><li><a href="/privacy.html">Privacy</a></li></ul></div>
    </div>
    <div class="legal"><span>© {YEAR} Cameron Industrial Construction, Inc. All rights reserved. Formerly StratX Industrial Construction.</span><span>Life sciences and industrial general contracting · Raleigh, NC</span></div>
  </div>
</footer>
<script src="/assets/config.js"></script>
<script src="/assets/site.js"></script>
</body>
</html>
"""

ORG_JSONLD = """<script type="application/ld+json">{"@context":"https://schema.org","@type":"GeneralContractor","name":"Cameron Industrial Construction","alternateName":"StratX Industrial Construction","url":"https://ciconstruct.com/","logo":"https://ciconstruct.com/assets/img/icon-512.png","image":"https://ciconstruct.com/assets/img/og.png","description":"Life sciences and industrial general contractor: GMP manufacturing, laboratory, cleanroom and process utility construction on operating pharmaceutical campuses.","address":{"@type":"PostalAddress","streetAddress":"2805 Sweetwill Lane","addressLocality":"Raleigh","addressRegion":"NC","postalCode":"27606","addressCountry":"US"},"areaServed":["Raleigh-Durham, NC","North Carolina","Southeastern United States"],"email":"drew@ciconstruct.com","sameAs":[]}</script>"""

def section_head(eyebrow, title, intro=None, link=None):
    h = f'<div class="head"><div><span class="eyebrow">{eyebrow}</span><h2>{title}</h2></div>'
    if link: h += f'<a class="arrow" href="{link[0]}">{link[1]} →</a>'
    h += "</div>"
    if intro: h += f'<p class="lead muted">{intro}</p>'
    return h

CAPS = [
    ("gmp", "GMP manufacturing", "Process suites, fill-finish and utility upgrades built to cGMP with clean-build protocols, in and around operating production."),
    ("mep", "Process utilities and mechanical", "WFI, clean steam, purified water, process piping, compressed air and chilled water: coordinated with your equipment vendors and your utilities group."),
    ("clean", "Cleanrooms and controlled spaces", "Classified spaces, pressure cascades, HEPA ceilings and modular wall systems that hold their classification after turnover."),
    ("lab", "Laboratories and QC spaces", "QC and R&D labs, autoclaves and sterilizers, casework, lab gases and RO/DI water, with the paging, data and power that go with them."),
    ("cx", "Commissioning and turnover", "IOQ-ready turnover packages, FAT/SAT coordination and close work with your CQV team so qualification starts on day one."),
    ("shield", "Live-facility construction", "Shutdown planning, permit-to-work control, interstitial and penetration work and daily audits on campuses that never stop running."),
]
def cap_cards(items, dark=False):
    return '<div class="grid c3">' + "".join(f'<div class="card">{icon(k)}<h3>{t}</h3><p>{b}</p></div>' for k, t, b in items) + "</div>"

PROJECTS = [
    ("pipes", "Process mechanical and utilities", "Wastewater reuse facility", "Process mechanical, electrical and controls, insulation and exterior equipment pads for a new water-reuse facility on an operating API campus. Multi-trade, multi-year, under one schedule.", "Clayton, NC · 2026 · GMP-adjacent"),
    ("vessel", "Laboratory and QC", "QC autoclave replacement", "Removal and replacement of a quality-control autoclave inside an operating QC suite: rigging, mechanical clean scope, electrical, data, walls and roofing on a phased plan.", "Clayton, NC · 2026 · Live facility"),
    ("room", "Building systems", "Plant paging and life-safety communications", "Design-assist installation of a site paging system across an operating manufacturing building, with structured cabling and electrical coordinated around production hours.", "Clayton, NC · 2026 · Operating plant"),
    ("grid", "Live-facility remediation", "Interstitial remediation", "Two-phase remediation above a production ceiling: containment, coatings and a sealed cap, executed in short outages with the owner's CQV and EHS teams.", "Clayton, NC · 2026 · Controlled environment"),
    ("pipes", "Process piping", "Acetic acid transfer line", "New chemical transfer piping to a production vessel: stainless piping, valves, passivation, electrical and instrumentation, commissioned with the owner's process engineers.", "Clayton, NC · 2026 · GMP"),
    ("vessel", "Utilities", "Sterilizer clean-steam re-piping and ERC header valve relocation", "Clean-steam modifications to sterilizers and a relocated emergency relief header valve, each delivered inside a planned utility outage.", "Clayton, NC · 2026 · Shutdown work"),
]
def project_cards(items, cls="grid c3"):
    return f'<div class="{cls}">' + "".join(
        f'<a class="pcard" href="/projects.html"><figure>{art(k)}</figure><span class="tag">{tag}</span><h3>{t}</h3><p class="muted">{meta}</p></a>'
        for k, tag, t, _, meta in items) + "</div>"

STEPS = [("01", "Preconstruction", "Budgeting, constructability and long-lead procurement alongside your design team, before design is locked."),
         ("02", "Planning", "Phasing, clean-build plans, shutdown windows and live-facility logistics mapped before mobilization."),
         ("03", "Construction", "Self-performed and trade work under one schedule, with daily cleanliness, permit and safety audits."),
         ("04", "Commissioning and turnover", "Systems tested and documented, turnover packages your validation team can use, and a clean handover.")]
def steps():
    return '<div class="grid c4">' + "".join(f'<div class="card step"><span class="num">{n}</span><h3>{t}</h3><p class="muted">{b}</p></div>' for n, t, b in STEPS) + "</div>"

STATS = [("2019", "Working on the same pharmaceutical campus since"), ("17", "Projects delivered or under way in 2026"), ("100%", "Of our work inside operating facilities"), ("11", "Permit types under our permit-to-work system")]
def stats():
    return '<div class="stats">' + "".join(f'<div class="stat"><b>{v}</b><span>{l}</span></div>' for v, l in STATS) + "</div>"

def contact_form(dark=False):
    return """<form class="contact" method="post" action="/contact.html" novalidate>
  <div class="two">
    <div class="field"><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required></div>
    <div class="field"><label for="f-company">Company</label><input id="f-company" name="company" autocomplete="organization"></div>
  </div>
  <div class="two">
    <div class="field"><label for="f-email">Work e-mail</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
    <div class="field"><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
  </div>
  <div class="field"><label for="f-kind">Regarding</label>
    <select id="f-kind" name="kind"><option>Project inquiry</option><option>Subcontractor or vendor</option><option>Careers</option><option>Other</option></select></div>
  <div class="field"><label for="f-message">Message</label><textarea id="f-message" name="message" rows="5" required></textarea></div>
  <div class="hp" aria-hidden="true"><label for="f-website">Website</label><input id="f-website" name="website" tabindex="-1" autocomplete="off"></div>
  <div><button class="btn" type="submit">Send message</button></div>
  <p class="status" role="status" aria-live="polite"></p>
  <p class="note muted">Your message goes to Brendan Cameron and Drew Jones at ciconstruct.com. We do not share it with anyone else.</p>
</form>"""

# ------------------------------------------------------------------ pages
home = f"""
<section class="hero">{HERO_ART}
  <div class="wrap">
    <span class="eyebrow">Life sciences and industrial construction</span>
    <h1>We build the spaces where science happens.</h1>
    <div class="row"><p class="lead">GMP manufacturing, laboratories, cleanrooms and process utilities, delivered inside operating facilities and ready for qualification from day one.</p><a class="arrow" href="/projects.html">Explore our work →</a></div>
  </div>
</section>
<div class="strip"><div class="wrap"><strong>Who we build for</strong><span>Pharma and biologics</span><span>API manufacturing</span><span>Biotech</span><span>Cell and gene therapy</span><span>Medical devices</span><span>Research and QC laboratories</span></div></div>
<section class="block">
  <div class="wrap">
    <div class="split"><div><span class="eyebrow">Capabilities</span><h2>Built for controlled environments.</h2></div>
      <p class="lead muted">Our teams speak the language of URS documents, airflow and pressure cascades, shutdown windows and change control, so your facility performs the way your science and your production schedule need it to.</p></div>
    <div class="grid c3" style-note="cards">{cap_cards(CAPS)[len('<div class="grid c3">'):-6]}</div>
    <p><a class="arrow" href="/capabilities.html">All capabilities →</a></p>
  </div>
</section>
<section class="block dark" id="projects">
  <div class="wrap">
    {section_head("Featured projects", "Recent work", link=("/projects.html", "View all projects"))}
    {project_cards(PROJECTS[:3])}
  </div>
</section>
<section class="block paper">
  <div class="wrap">
    {section_head("How we work", "From first sketch to qualified space.")}
    {steps()}
  </div>
</section>
<section class="block dark">
  <div class="wrap">
    <div class="split"><div><span class="eyebrow">Safety and quality</span><h2>Clean, safe and documented.</h2></div>
      <p class="lead">Clean-build protocols, a permit-to-work system for every high-risk task, live-facility work on operating campuses and turnover packages your validation team can actually use.</p></div>
    {stats()}
    <p><a class="arrow" href="/safety.html">Our safety program →</a></p>
  </div>
</section>
<section class="block" id="contact">
  <div class="wrap split">
    <div><span class="eyebrow">Contact</span><h2>Planning a lab, utility or GMP project?</h2><p class="lead muted">Bring us in early. We will pressure-test budget, schedule and long-lead equipment before design is locked.</p>
      <p class="muted">Subcontractors and vendors: see <a href="/contact.html#subs">how to work with us</a>.</p></div>
    {contact_form()}
  </div>
</section>
"""
home = home.replace(' style-note="cards"', "")

capabilities = f"""
<section class="page-hero"><div class="wrap"><span class="eyebrow">Capabilities</span><h1>What we build</h1><p class="lead">General contracting and construction management for life sciences and industrial owners, with the trades, controls and documentation that regulated work demands.</p></div></section>
<section class="block"><div class="wrap">{cap_cards(CAPS)}</div></section>
<section class="block dark"><div class="wrap">
  <div class="split"><div><span class="eyebrow">Process utilities</span><h2>Systems we install and modify</h2></div>
  <div><p class="lead">Utility work is where most live-facility projects are won or lost. We plan every tie-in around your production calendar and commission each system with your engineers.</p>
  <div class="util"><span>WFI</span><span>Clean steam</span><span>Purified water</span><span>Process piping</span><span>Nitrogen</span><span>Compressed air</span><span>Chilled water</span><span>Wastewater and reuse</span><span>Clean-in-place</span><span>Electrical and controls</span><span>Instrumentation</span><span>Insulation</span></div></div></div>
</div></section>
<section class="block paper"><div class="wrap">
  {section_head("Delivery", "Delivery methods that fit the work")}
  <div class="grid c3">
    <div class="card"><h3>General contracting</h3><p>Lump-sum or GMP contracts with our own project controls, monthly pay applications and full subcontractor documentation.</p></div>
    <div class="card"><h3>Construction management</h3><p>Preconstruction, procurement and field management on an open-book basis when the scope is still moving.</p></div>
    <div class="card"><h3>Design-assist and small projects</h3><p>Fast-turn projects and change work on existing campuses, from a single valve relocation to a multi-trade suite renovation.</p></div>
  </div>
</div></section>
<section class="block"><div class="wrap">
  {section_head("How we work", "From first sketch to qualified space.")}
  {steps()}
</div></section>
<section class="cta"><div class="wrap"><h2>Have a scope to discuss?</h2><a class="btn" href="/contact.html">Contact us</a></div></section>
"""

projects = f"""
<section class="page-hero"><div class="wrap"><span class="eyebrow">Projects</span><h1>Recent work</h1><p class="lead">A selection of 2026 projects on operating pharmaceutical campuses in North Carolina. Client names are withheld under our confidentiality agreements; references are available on request.</p></div></section>
<section class="block dark"><div class="wrap">
  <div class="grid c2">{"".join(f'<article class="pcard tall"><figure>{art(k)}</figure><span class="tag">{tag}</span><h3>{t}</h3><p>{b}</p><p class="muted">{meta}</p></article>' for k, tag, t, b, meta in PROJECTS)}</div>
</div></section>
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">By the numbers</span><h2>2026 at a glance</h2></div>
  <div><ul class="checks"><li>17 projects delivered or under way, every one inside an operating facility</li><li>Work from a single-day valve relocation to a multi-year process facility</li><li>Mechanical, electrical, controls, insulation, concrete, roofing, walls, rigging and data under one schedule</li><li>Monthly pay applications, lien waivers and insurance tracked for every subcontractor</li></ul></div>
</div></section>
<section class="cta"><div class="wrap"><h2>Want to see a project up close?</h2><a class="btn" href="/contact.html">Request references</a></div></section>
"""

safety = f"""
<section class="page-hero"><div class="wrap"><span class="eyebrow">Safety</span><h1>Clean, safe and documented.</h1><p class="lead">Everything we build sits inside someone else's operating facility. Our safety program is built for that: controlled, permitted and written down.</p></div></section>
<section class="block"><div class="wrap">
  <div class="grid c3">
    <div class="card">{icon("shield")}<h3>Permit-to-work system</h3><p>Hot work, lockout/tagout, confined space, electrical, underground, crane and rigging, elevated work, line break, fire-alarm impairment, cleanroom penetration and safe systems of work: eleven permit types, requested online and issued as signed PDFs filed to the project record.</p></div>
    <div class="card">{icon("cx")}<h3>Daily audits</h3><p>Cleanliness, housekeeping and safety audits every working day, with findings closed out before the next shift.</p></div>
    <div class="card">{icon("clean")}<h3>Clean-build protocols</h3><p>Containment, gowning, material wipe-down and controlled access for work in and next to classified space.</p></div>
    <div class="card">{icon("mep")}<h3>Shutdown and tie-in planning</h3><p>Every utility tie-in planned with your operations and EHS teams, with isolation verified before work starts.</p></div>
    <div class="card">{icon("gmp")}<h3>Subcontractor prequalification</h3><p>Insurance, safety records and certifications checked before mobilization and tracked through the project.</p></div>
    <div class="card">{icon("lab")}<h3>Training and orientation</h3><p>Site-specific orientation for every worker, campus badge compliance and the owner's contractor safety program followed to the letter.</p></div>
  </div>
</div></section>
<section class="block dark"><div class="wrap split">
  <div><span class="eyebrow">Quality</span><h2>Turnover your validation team can use</h2></div>
  <div><p class="lead">Documentation is part of the build, not an afterthought: weld maps and material certs, pressure test records, as-builts and commissioning packages, assembled as the work progresses and handed over ready for IOQ.</p>
  <ul class="checks"><li>Inspection and test plans agreed before the first weld</li><li>Material traceability on process piping</li><li>FAT and SAT coordination with equipment vendors</li><li>Punch and closeout tracked to zero</li></ul></div>
</div></section>
<section class="cta"><div class="wrap"><h2>Need our safety manual or EMR letter?</h2><a class="btn" href="/contact.html">Request documents</a></div></section>
"""

about = f"""
<section class="page-hero"><div class="wrap"><span class="eyebrow">About</span><h1>A life sciences builder from Raleigh, North Carolina</h1><p class="lead">Cameron Industrial Construction is a general contractor and construction manager for pharmaceutical, biotech and industrial owners. We have worked continuously on the same API manufacturing campus in Clayton, North Carolina since 2019, and in 2026 the company took its founder's name, having operated as StratX Industrial Construction.</p></div></section>
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">What we believe</span><h2>Small enough to send the A-team. Experienced enough to run the job.</h2></div>
  <div class="prose"><p>Our clients get the people who priced the work on the site every day. We plan around production, we document as we go, and we treat the owner's operations, quality and EHS teams as part of the project team.</p>
  <p>Behind the field team sits a project-controls system of our own: live reconciliation of every subcontractor invoice, pay application and payment, subcontractor insurance tracked to the day, and an online permit-to-work system. Owners and subcontractors see the same numbers we do.</p></div>
</div></section>
<section class="block paper"><div class="wrap">
  {section_head("Leadership", "Who you will work with")}
  <div class="team">
    <div class="card"><h3>Brendan Cameron</h3><p class="role">President and Construction Manager</p><p class="muted">Leads preconstruction, field operations and client relationships. Brendan has run process, utility and laboratory projects on operating pharmaceutical sites throughout the company's history.</p></div>
    <div class="card"><h3>Drew Jones</h3><p class="role">Project Controls Manager</p><p class="muted">Owns cost, schedule, billing and the project-intelligence platform behind every pay application, subcontractor payment and permit.</p></div>
  </div>
</div></section>
<section class="block dark"><div class="wrap split">
  <div><span class="eyebrow">Where we work</span><h2>The Research Triangle and the Southeast</h2></div>
  <div><p class="lead">Based in Raleigh, we serve the pharmaceutical and biotech corridor from Clayton and Holly Springs to Durham and Greenville, and travel for the right project.</p><address class="muted">2805 Sweetwill Lane, Raleigh, North Carolina 27606</address></div>
</div></section>
<section class="cta"><div class="wrap"><h2>Let's talk about your next project.</h2><a class="btn" href="/contact.html">Contact us</a></div></section>
"""

careers = f"""
<section class="page-hero"><div class="wrap"><span class="eyebrow">Careers</span><h1>Build where it matters</h1><p class="lead">We hire people who are careful, curious and comfortable working inside facilities that make medicine. Field supervisors, project engineers and project managers with life sciences or industrial experience: we would like to hear from you.</p></div></section>
<section class="block"><div class="wrap split">
  <div><span class="eyebrow">Open roles</span><h2>No posted openings right now</h2><p class="muted">We keep a short bench and hire ahead of work. Send a résumé and a note about the projects you are proudest of, and we will keep it on file for the next opening.</p></div>
  <div><h3>What we look for</h3><ul class="checks"><li>Experience on operating pharmaceutical, biotech or industrial sites</li><li>Respect for permits, procedures and the people who run the plant</li><li>Clear writing: daily reports, RFIs and turnover documents are part of the job</li><li>OSHA 30 and a clean safety record</li></ul></div>
</div></section>
<section class="block paper"><div class="wrap split">
  <div><span class="eyebrow">Apply</span><h2>Introduce yourself</h2><p class="muted">Choose "Careers" in the form, tell us about yourself and attach nothing: we will reply with where to send your résumé.</p></div>
  {contact_form()}
</div></section>
"""

contact = f"""
<section class="page-hero"><div class="wrap"><span class="eyebrow">Contact</span><h1>Start a conversation</h1><p class="lead">For projects, references, documents or careers. Messages go directly to Brendan Cameron and Drew Jones and are answered from a ciconstruct.com address.</p></div></section>
<section class="block"><div class="wrap split">
  <div>
    <h3>Office</h3><address class="muted">Cameron Industrial Construction, Inc.<br>2805 Sweetwill Lane<br>Raleigh, North Carolina 27606</address>
    <h3 id="subs">Subcontractors and vendors</h3>
    <p class="muted">Invoices and pay applications: <a href="mailto:ap@ciconstruct.com">ap@ciconstruct.com</a>. Please reference the project number and purchase order on every invoice; we pay through our project-controls platform and match each invoice to its purchase order and approved application.</p>
    <p class="muted">Remittance advice to <a href="mailto:ar@ciconstruct.com">ar@ciconstruct.com</a>. Certificates of insurance, W-9 and ACH forms are collected at onboarding and tracked to expiry.</p>
    <p class="muted">Work permits on our sites are requested online at <a href="https://projects.ciconstruct.com/permits/" rel="noopener">projects.ciconstruct.com/permits</a>; any e-mail address can create an account.</p>
  </div>
  {contact_form()}
</div></section>
"""

privacy = f"""
<section class="page-hero"><div class="wrap"><span class="eyebrow">Privacy</span><h1>Privacy notice</h1><p class="lead">What this website collects, and what it does not.</p></div></section>
<section class="block"><div class="wrap prose">
  <h2>What we collect</h2><p>This site has no advertising, no analytics trackers and no third-party scripts. Pages are served as static files. If you use the contact form, we receive what you type: your name, company, e-mail address, phone number, the subject you chose and your message. The form also records the page it was sent from and the time.</p>
  <h2>How we use it</h2><p>To answer you. Contact messages are delivered to Brendan Cameron and Drew Jones at Cameron Industrial Construction and stored in our project-controls system so we can follow up. We do not sell, rent or share them with anyone outside the company, except as required by law.</p>
  <h2>Cookies</h2><p>This site sets no cookies. Our client and subcontractor portal at projects.ciconstruct.com uses a sign-in session cookie only, for people who sign in.</p>
  <h2>Your choices</h2><p>Ask us to delete your contact message at any time by writing to <a href="mailto:drew@ciconstruct.com">drew@ciconstruct.com</a>.</p>
  <h2>Security</h2><p>The site is served over HTTPS only and loads nothing from third parties. To report a security concern, see <a href="/.well-known/security.txt">security.txt</a>.</p>
  <p class="muted">Last updated {datetime.date.today():%B %Y}.</p>
</div></section>
"""

notfound = """
<section class="page-hero"><div class="wrap"><span class="eyebrow">404</span><h1>That page is not here</h1><p class="lead">The address may have changed. Try the menu above, or <a href="/">go to the home page</a>.</p></div></section>
"""

PAGES = {
    "index.html": ("Cameron Industrial Construction | Life sciences and industrial general contractor, Raleigh NC",
                   "General contractor for GMP manufacturing, laboratories, cleanrooms and process utilities on operating pharmaceutical campuses in North Carolina.", home, ORG_JSONLD),
    "capabilities.html": ("Capabilities | Cameron Industrial Construction", "GMP manufacturing, process utilities, cleanrooms, laboratories, commissioning and live-facility construction for life sciences owners.", capabilities, ""),
    "projects.html": ("Projects | Cameron Industrial Construction", "Recent life sciences construction projects on operating pharmaceutical campuses in North Carolina.", projects, ""),
    "safety.html": ("Safety and quality | Cameron Industrial Construction", "Permit-to-work system, daily audits, clean-build protocols and turnover documentation for construction inside operating facilities.", safety, ""),
    "about.html": ("About | Cameron Industrial Construction", "A Raleigh, North Carolina general contractor for pharmaceutical, biotech and industrial owners, formerly StratX Industrial Construction.", about, ""),
    "careers.html": ("Careers | Cameron Industrial Construction", "Field supervisors, project engineers and project managers with life sciences experience: introduce yourself.", careers, ""),
    "contact.html": ("Contact | Cameron Industrial Construction", "Start a project, request references or reach accounts payable at Cameron Industrial Construction, Raleigh NC.", contact, ""),
    "privacy.html": ("Privacy notice | Cameron Industrial Construction", "What ciconstruct.com collects and how it is used.", privacy, ""),
    "404.html": ("Page not found | Cameron Industrial Construction", "That page is not here.", notfound, '<meta name="robots" content="noindex">'),
}
for path, (title, desc, body, extra) in PAGES.items():
    (ROOT / path).write_text(layout(path=path, title=title, description=desc, body=body, extra_head=extra))

(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
urls = [p for p in PAGES if p != "404.html"]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{SITE}/{'' if u == 'index.html' else u}</loc><lastmod>{datetime.date.today()}</lastmod></url>\n" for u in urls) + "</urlset>\n")
(ROOT / "site.webmanifest").write_text('{"name":"Cameron Industrial Construction","short_name":"Cameron","icons":[{"src":"/assets/img/icon-180.png","sizes":"180x180","type":"image/png"},{"src":"/assets/img/icon-512.png","sizes":"512x512","type":"image/png"}],"theme_color":"#050505","background_color":"#050505","display":"browser","start_url":"/"}\n')
(ROOT / ".well-known").mkdir(exist_ok=True)
(ROOT / ".well-known" / "security.txt").write_text(f"Contact: mailto:drew@ciconstruct.com\nExpires: {YEAR + 1}-12-31T00:00:00.000Z\nPreferred-Languages: en\nCanonical: {SITE}/.well-known/security.txt\n")
(ROOT / "CNAME").write_text("ciconstruct.com\n")
(ROOT / ".nojekyll").write_text("")
print("built", len(PAGES), "pages")
