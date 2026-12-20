#!/usr/bin/env python3
"""AIRCALL Aircon static site generator.
Reads ../site-config.json + ../content/*.json and writes ../dist/.
Run: python3 src/build.py
"""
import json, os, re, shutil, html
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
CFG = json.load(open(os.path.join(ROOT, "site-config.json"), encoding="utf-8"))
SERV = json.load(open(os.path.join(ROOT, "content/services.json"), encoding="utf-8"))
ART = json.load(open(os.path.join(ROOT, "content/articles.json"), encoding="utf-8"))
LOC = json.load(open(os.path.join(ROOT, "content/locations-policies.json"), encoding="utf-8"))
IMAGES = {m["file"]: m for m in json.load(open(os.path.join(ROOT, "content/images.json"), encoding="utf-8"))}

def img(file, cls="photo", eager=False):
    m = IMAGES[file]
    return ('<img class="%s" src="/assets/images/%s" alt="%s" width="1200" height="800" '
            'loading="%s" decoding="async">') % (cls, file, esc(m["alt"]), "eager" if eager else "lazy")

SERVICE_IMAGES = {
 "aircon-general-servicing-singapore": "tech-indoors.webp",
 "aircon-chemical-wash-singapore": "tech-closeup.webp",
 "aircon-chemical-overhaul-singapore": "tech-drill.webp",
 "aircon-steam-boost-chemical-treatment-singapore": "wall-ac-room.webp",
 "aircon-gas-top-up-singapore": "tech-gauges.webp",
 "aircon-compressor-wash-singapore": "compressor-workshop.webp",
 "aircon-installation-singapore": "hvac-install.webp",
 "aircon-pressure-test-singapore": "tech-hose.webp",
 "aircon-troubleshooting-repair-singapore": "pcb-repair.webp",
 "aircon-ledge-netting": "pigeons-balcony.webp",
 "ledge-wash": "outdoor-sky.webp",
}
CATEGORY_IMAGES = {
 "Ledge Netting": "pigeons-balcony.webp",
 "Aircon Ledge": "outdoor-sky.webp",
 "Bird Control": "pigeon-closeup.webp",
 "Bird Control Singapore": "pigeons-roof.webp",
 "Aircon Repair Singapore": "tech-gauges.webp",
 "Aircon Servicing": "tech-indoors.webp",
 "Aircon Tips & Maintenance": "wall-ac-room.webp",
 "Buying Guides": "living-room.webp",
 "AIRCALL News": "family-couch.webp",
}
def article_image(a):
    return CATEGORY_IMAGES.get(a["category"], "wall-ac-room.webp")

NAME = CFG["business_name"]
DOMAIN = CFG["domain"]
EMAIL = CFG["email"]
PAGES = []  # (url_path, title) for sitemap

def esc(s): return html.escape(str(s), quote=True)
def is_todo(v): return (not v) or str(v).strip().upper().startswith("TODO")

WA_NUM = CFG.get("whatsapp_number_e164", "")
WA_OK = bool(re.fullmatch(r"\d{8,15}", str(WA_NUM).strip()))
def wa_link():
    if WA_OK:
        return "https://wa.me/%s?text=%s" % (WA_NUM.strip(), quote(CFG["whatsapp_prefilled_message"]))
    return "/contact/"  # TODO: set whatsapp_number_e164 in site-config.json, then rebuild

WA_ICON = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
 '<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.2 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.4-.7-2.9-1.2-4.7-4.1-4.9-4.3-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.5c-.1.1-.3.3-.1.6.2.3.8 1.4 1.8 2.2 1.2 1.1 2.3 1.5 2.6 1.6.3.1.5.1.7-.1l1-1.2c.2-.3.4-.2.7-.1l2.1 1c.3.2.5.3.6.4 0 .1 0 .7-.2 1.2z"/></svg>')

def logo_svg(h=44, light=False):
    word = "#ffffff" if light else "#0a2a4d"
    disc = "#ffffff" if light else "#0a2a4d"
    hub = "#0a2a4d" if light else "#ffffff"
    return ('<svg height="%d" viewBox="0 0 210 48" role="img" aria-label="%s logo">'
      '<circle cx="24" cy="24" r="21" fill="%s"/>'
      '<g stroke="#35c4e8" stroke-width="3.4" stroke-linecap="round">'
      '<path d="M24 10v28M12 17l24 14M36 17L12 31"/></g>'
      '<circle cx="24" cy="24" r="4" fill="%s"/>'
      '<text x="54" y="25" font-family="Segoe UI,Arial,sans-serif" font-size="21" font-weight="800" fill="%s">AIRCALL</text>'
      '<text x="55" y="41" font-family="Segoe UI,Arial,sans-serif" font-size="12.5" font-weight="700" letter-spacing="3.5" fill="#0aa6c2">AIRCON</text></svg>') % (h, NAME, disc, hub, word)

ICONS = {
 "snow": '<path d="M24 6v36M8 15l32 18M40 15L8 33" stroke="#0aa6c2" stroke-width="3.4" stroke-linecap="round" fill="none"/>',
 "drop": '<path d="M24 5c7 10 13 16.5 13 24a13 13 0 1 1-26 0c0-7.5 6-14 13-24z" fill="none" stroke="#0aa6c2" stroke-width="3.2"/>',
 "shield": '<path d="M24 4l16 6v12c0 10-7 18-16 22C15 40 8 32 8 22V10z" fill="none" stroke="#0aa6c2" stroke-width="3.2"/><path d="M16 24l6 6 11-12" fill="none" stroke="#22b85c" stroke-width="3.4" stroke-linecap="round"/>',
 "clock": '<circle cx="24" cy="24" r="18" fill="none" stroke="#0aa6c2" stroke-width="3.2"/><path d="M24 14v10l8 5" fill="none" stroke="#0a2a4d" stroke-width="3.4" stroke-linecap="round"/>',
 "tag": '<path d="M6 6h18l18 18-18 18L6 24z" fill="none" stroke="#0aa6c2" stroke-width="3.2"/><circle cx="15" cy="15" r="3.4" fill="#22b85c"/>',
 "home": '<path d="M6 24L24 8l18 16M12 21v19h24V21" fill="none" stroke="#0aa6c2" stroke-width="3.2" stroke-linejoin="round"/>',
 "tool": '<path d="M30 6a10 10 0 0 0-9 15L7 35a5 5 0 0 0 7 7l14-14a10 10 0 0 0 15-9l-8 8-7-2-2-7z" fill="none" stroke="#0aa6c2" stroke-width="3" stroke-linejoin="round"/>',
 "gauge": '<path d="M8 36a18 18 0 1 1 32 0" fill="none" stroke="#0aa6c2" stroke-width="3.2"/><path d="M24 34L34 18" stroke="#0a2a4d" stroke-width="3.4" stroke-linecap="round"/><circle cx="24" cy="34" r="3.4" fill="#22b85c"/>',
 "net": '<rect x="7" y="7" width="34" height="34" rx="4" fill="none" stroke="#0aa6c2" stroke-width="3"/><path d="M7 18h34M7 30h34M18 7v34M30 7v34" stroke="#0aa6c2" stroke-width="2"/>',
 "wind": '<path d="M6 18h24a7 7 0 1 0-7-7M4 27h32a7 7 0 1 1-7 7" fill="none" stroke="#0aa6c2" stroke-width="3.2" stroke-linecap="round"/>',
 "spark": '<path d="M24 4l4 14 14 4-14 4-4 14-4-14-14-4 14-4z" fill="none" stroke="#0aa6c2" stroke-width="3" stroke-linejoin="round"/>',
 "install": '<rect x="5" y="12" width="38" height="17" rx="4" fill="none" stroke="#0aa6c2" stroke-width="3.2"/><path d="M11 36c3 3 7 3 10 0M24 36c3 3 7 3 10 0" fill="none" stroke="#22b85c" stroke-width="3" stroke-linecap="round"/>',
}
def icon(name, size=34):
    return '<svg width="%d" height="%d" viewBox="0 0 48 48" aria-hidden="true">%s</svg>' % (size, size, ICONS.get(name, ICONS["snow"]))

SERVICE_ICONS = ["snow","drop","spark","wind","gauge","install","install","gauge","tool"]

def hero_art():
    return '''<svg viewBox="0 0 520 360" role="img" aria-label="Illustration of a wall-mounted aircon cooling a living room" style="width:100%;height:auto;display:block">
<rect x="8" y="8" width="504" height="344" rx="20" fill="#eaf5fb"/>
<rect x="8" y="286" width="504" height="66" rx="20" fill="#d3e9f4"/>
<rect x="150" y="46" width="220" height="62" rx="14" fill="#ffffff" stroke="#bcd9ea" stroke-width="3"/>
<rect x="166" y="88" width="188" height="7" rx="3.5" fill="#0aa6c2"/>
<circle cx="340" cy="66" r="5" fill="#22b85c"/>
<g stroke="#35c4e8" stroke-width="5" stroke-linecap="round" fill="none" opacity=".85">
<path d="M185 128c-6 22 6 30 0 52"/><path d="M235 128c-6 22 6 30 0 52"/>
<path d="M285 128c-6 22 6 30 0 52"/><path d="M335 128c-6 22 6 30 0 52"/></g>
<g stroke="#0aa6c2" stroke-width="4" stroke-linecap="round"><path d="M96 66v44M74 77l44 22M118 77L74 99"/></g>
<g stroke="#0aa6c2" stroke-width="3.4" stroke-linecap="round"><path d="M432 56v36M414 65l36 18M450 65l-36 18"/></g>
<rect x="120" y="238" width="280" height="58" rx="16" fill="#0d3a68"/>
<rect x="104" y="214" width="72" height="62" rx="14" fill="#14508c"/>
<rect x="344" y="214" width="72" height="62" rx="14" fill="#14508c"/>
<rect x="196" y="222" width="58" height="40" rx="10" fill="#35c4e8"/>
<rect x="266" y="222" width="58" height="40" rx="10" fill="#7fd7ee"/>
<rect x="52" y="196" width="10" height="92" rx="5" fill="#8fb8cf"/>
<path d="M57 196c-16-26-4-44 14-52 2 20-2 40-14 52zm0 0c16-26 4-44-14-52-2 20 2 40 14 52z" fill="#22b85c"/>
<rect x="448" y="150" width="44" height="58" rx="6" fill="#ffffff" stroke="#bcd9ea" stroke-width="3"/>
<path d="M456 196l10-18 8 10 10-22" fill="none" stroke="#0aa6c2" stroke-width="3.4" stroke-linecap="round"/>
</svg>'''

def ledge_art(seed=0, label="Aircon ledge with protective netting illustration"):
    hues = ["#0d3a68","#0a6d8c","#14508c","#07849c","#0a2a4d","#0aa6c2"]
    c = hues[seed % len(hues)]
    birds = ""
    if seed % 3 == 0:
        birds = '<path d="M392 84q10-12 22-2M420 70q9-11 20-2" stroke="#5a7186" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
    return '''<svg viewBox="0 0 520 340" role="img" aria-label="%s" style="width:100%%;height:auto;display:block">
<rect width="520" height="340" fill="#eaf5fb"/>
<rect x="0" y="0" width="520" height="70" fill="#cfe8f5"/>
%s
<rect x="60" y="70" width="400" height="270" fill="#ffffff"/>
<rect x="60" y="70" width="400" height="270" fill="none" stroke="#bcd9ea" stroke-width="3"/>
<rect x="96" y="104" width="120" height="96" rx="6" fill="#dff2f8" stroke="#bcd9ea" stroke-width="3"/>
<rect x="304" y="104" width="120" height="96" rx="6" fill="#dff2f8" stroke="#bcd9ea" stroke-width="3"/>
<rect x="150" y="224" width="220" height="74" rx="10" fill="#f2f8fb" stroke="#9fc6da" stroke-width="3"/>
<circle cx="216" cy="261" r="26" fill="none" stroke="%s" stroke-width="4"/>
<path d="M216 240v42M195 250l42 22M237 250l-42 22" stroke="%s" stroke-width="3.4" stroke-linecap="round"/>
<rect x="262" y="244" width="88" height="9" rx="4.5" fill="#bcd9ea"/><rect x="262" y="262" width="88" height="9" rx="4.5" fill="#bcd9ea"/>
<g stroke="#22b85c" stroke-width="2.2" opacity=".8">
<path d="M130 214v96M170 214v96M210 214v96M250 214v96M290 214v96M330 214v96M370 214v96"/>
<path d="M118 238h284M118 262h284M118 286h284"/></g>
<rect x="118" y="214" width="284" height="96" fill="none" stroke="#189a4a" stroke-width="4"/>
<rect x="104" y="310" width="312" height="14" rx="6" fill="#8fb8cf"/>
</svg>''' % (esc(label), birds, c, c)

ALL_SERVICES = SERV["services"] + SERV["extra_services"]
AREAS = LOC["areas"]
AREA_BY_SLUG = {a["slug"]: a for a in AREAS}
ARTICLES = sorted(ART["articles"], key=lambda a: a["date"], reverse=True)
CATS = []
for a in ARTICLES:
    if a["category"] not in CATS: CATS.append(a["category"])
def cat_slug(c): return re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")

def nav_html():
    svc = "".join('<li><a href="/services/%s/">%s</a></li>' % (s["slug"], esc(s["name"])) for s in SERV["services"])
    svc += '<li><a href="/aircon-ledge-netting/">Bird / Ledge Netting</a></li>'
    svc += '<li><a class="areas" href="/locations/">Service Areas</a></li>'
    return '''<header class="site"><div class="wrap header-in">
<a class="logo" href="/" aria-label="%(name)s home">%(logo)s</a>
<button class="burger" aria-label="Open menu" aria-expanded="false"><span></span><span></span><span></span></button>
<nav class="main" aria-label="Main navigation"><ul>
<li><a class="top" href="/aircon-ledge-netting/">Bird / Ledge Netting <span class="caret">▼</span></a>
<ul class="dropdown"><li><a href="/aircon-ledge-netting/">Bird / Ledge Netting</a></li>
<li><a class="areas" href="/aircon-ledge-netting/locations/">Service Areas</a></li></ul></li>
<li><a class="top" href="/ledge-netting-gallery/">Gallery</a></li>
<li><a class="top" href="/services/">Services <span class="caret">▼</span></a>
<ul class="dropdown">%(svc)s</ul></li>
<li><a class="top" href="/rates/">Rates</a></li>
<li><a class="top" href="/blogs/">Blogs</a></li>
<li><a class="top" href="/testimonials/">Reviews</a></li>
<li><a class="top" href="/contact/">Contact</a></li>
</ul></nav>
<a class="btn btn-wa book-now" href="%(wa)s">%(waicon)s Book Now</a>
</div>
<div class="mobile-menu">
<details><summary>Bird / Ledge Netting</summary><div class="sub">
<a href="/aircon-ledge-netting/">Bird / Ledge Netting</a>
<a href="/aircon-ledge-netting/locations/">Service Areas</a></div></details>
<a href="/ledge-netting-gallery/">Gallery</a>
<details><summary>Services</summary><div class="sub">%(msvc)s</div></details>
<a href="/rates/">Rates</a><a href="/blogs/">Blogs</a>
<a href="/testimonials/">Reviews</a><a href="/contact/">Contact</a>
<a href="%(wa)s" style="color:var(--green-d)">Book Now on WhatsApp</a>
</div></header>''' % {"name": NAME, "logo": logo_svg(), "svc": svc, "wa": wa_link(), "waicon": WA_ICON,
  "msvc": "".join('<a href="/services/%s/">%s</a>' % (s["slug"], esc(s["name"])) for s in SERV["services"]) +
          '<a href="/aircon-ledge-netting/">Bird / Ledge Netting</a><a href="/locations/">Service Areas</a>'}

SOCIAL_ICONS = {
 "facebook": '<path d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.1-.1-2.1-.1-2.1 0-3.6 1.3-3.6 3.7V11H8.3v3h2.4v7z" fill="currentColor"/>',
 "instagram": '<rect x="4" y="4" width="16" height="16" rx="4.5" fill="none" stroke="currentColor" stroke-width="1.9"/><circle cx="12" cy="12" r="3.6" fill="none" stroke="currentColor" stroke-width="1.9"/><circle cx="17" cy="7" r="1.3" fill="currentColor"/>',
 "tiktok": '<path d="M16.6 3c.4 2.2 1.8 3.7 4 4v3c-1.5 0-2.9-.5-4-1.3v6.5a5.9 5.9 0 1 1-5.9-5.9c.3 0 .7 0 1 .1v3.1a2.8 2.8 0 1 0 1.9 2.7V3z" fill="currentColor"/>',
}
def social_html():
    """Social icons, always visible. Real links come from site-config.json;
    until then each icon is a non-link placeholder (no fake/broken URLs)."""
    out = '<div class="socials">'
    for k, label in [("facebook","Facebook"),("instagram","Instagram"),("tiktok","TikTok")]:
        v = CFG.get("social",{}).get(k,"")
        svg = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % SOCIAL_ICONS[k]
        if not is_todo(v) and str(v).startswith("http"):
            out += '<a class="social-ic" href="%s" rel="noopener" aria-label="%s on %s">%s</a>' % (esc(v), NAME, label, svg)
        else:
            out += ('<span class="social-ic is-placeholder" role="img" '
                    'aria-label="%s (link coming soon)" title="%s — link coming soon">%s</span>') % (label, label, svg)
    return out + "</div>"

def footer_html():
    addr = CFG.get("address","")
    addr_html = esc(addr) if not is_todo(addr) else "Singapore"
    phone = CFG.get("phone_display","")
    phone_html = ('<li><a href="%s">WhatsApp %s</a></li>' % (wa_link(), esc(phone))) if not is_todo(phone) else \
                 '<li><a href="%s">WhatsApp us</a></li>' % wa_link()
    legal = CFG.get("legal_name",""); uen = CFG.get("uen","")
    legal_html = esc(legal) if not is_todo(legal) else NAME
    if not is_todo(uen): legal_html += "<br>UEN: " + esc(uen)
    social_block = '<h4 style="margin-top:22px">Follow Us</h4>' + social_html()
    return '''<footer class="site"><div class="wrap"><div class="cols">
<div><a class="logo" href="/" aria-label="%(name)s home">%(logo)s</a>
<p style="margin-top:16px">%(legal)s<br>%(addr)s</p></div>
<div><h4>Contact</h4><ul>%(phone)s
<li><a href="mailto:%(email)s">%(email)s</a></li></ul>%(social)s</div>
<div><h4>Quick Links</h4><ul>
<li><a href="/aircon-ledge-netting/">Bird / Ledge Netting</a></li>
<li><a href="/ledge-netting-gallery/">Gallery</a></li>
<li><a href="/services/">Services</a></li>
<li><a href="/rates/">Rates</a></li>
<li><a href="/blogs/">Blogs</a></li>
<li><a href="/testimonials/">Reviews</a></li>
<li><a href="/contact/">Contact</a></li></ul></div>
<div><h4>Policies</h4><ul>
<li><a href="/privacy-policy/">Privacy Policy</a></li>
<li><a href="/et-policy/">Deposit, Cancellation &amp; Early Termination Policy</a></li>
<li><a href="/warranty/">Service Warranty Terms</a></li>
<li><a href="/locations/">Service Areas</a></li></ul></div>
</div><div class="bottom"><span>© 2026 %(name)s. All rights reserved.</span>
<span>Aircon servicing &amp; ledge netting in Singapore</span></div></div></footer>
<a class="wa-float" href="%(wa)s" aria-label="Chat with us on WhatsApp"><span style="color:#fff;display:grid;place-items:center">%(waicon)s</span></a>
<script src="/assets/app.js" defer></script>''' % {
  "name": NAME, "logo": logo_svg(light=True), "legal": legal_html, "addr": addr_html,
  "phone": phone_html, "email": EMAIL, "social": social_block, "wa": wa_link(), "waicon": WA_ICON}

def layout(url, title, desc, body, schema_extra=""):
    canonical = "https://%s%s" % (DOMAIN, url)
    schema = {"@context":"https://schema.org","@type":"LocalBusiness","name":NAME,
      "url":"https://%s/"%DOMAIN,"email":EMAIL,
      "areaServed":{"@type":"Country","name":"Singapore"},
      "description":"Aircon servicing, chemical wash, repairs and aircon ledge bird netting in Singapore."}
    if WA_OK: schema["telephone"] = "+" + WA_NUM.strip()
    if not is_todo(CFG.get("address","")):
        schema["address"] = {"@type":"PostalAddress","streetAddress":CFG["address"],"addressCountry":"SG"}
    return '''<!DOCTYPE html>
<html lang="en-SG"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<meta property="og:type" content="website">
<meta property="og:site_name" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:image" content="https://%s/assets/og-image.svg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
<script>document.documentElement.classList.add('js');</script>
<script type="application/ld+json">%s</script>%s
</head><body>
%s
<main>%s</main>
%s
</body></html>''' % (esc(title), esc(desc), canonical, NAME, esc(title), esc(desc), canonical,
  DOMAIN, json.dumps(schema), schema_extra, nav_html(), body, footer_html())

def write_page(url, title, desc, body, schema_extra=""):
    PAGES.append(url)
    if url == "/":
        path = os.path.join(DIST, "index.html")
    elif url.endswith(".html"):
        path = os.path.join(DIST, url.strip("/"))
    else:
        path = os.path.join(DIST, url.strip("/"), "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(layout(url, title, desc, body, schema_extra))

def page_hero(title, sub, crumbs=""):
    c = '<div class="crumbs">%s</div>' % crumbs if crumbs else ""
    return '<div class="page-hero"><div class="wrap">%s<h1>%s</h1><p>%s</p></div></div>' % (c, esc(title), esc(sub))

def faq_html(faqs, heading="Frequently Asked Questions"):
    items = ""
    for i, f in enumerate(faqs):
        items += '<details%s><summary>%s</summary><div class="a"><p>%s</p></div></details>' % (
            " open" if i == 0 else "", esc(f["q"]), esc(f["a"]))
    return '''<section class="soft"><div class="wrap">
<div class="section-head center"><span class="eyebrow">FAQ</span><h2>%s</h2></div>
<div class="faq">%s</div></div></section>''' % (esc(heading), items)

def cta_band(title="Ready to Book?", text="Message us on WhatsApp with your aircon type, number of units and preferred timing, and we will confirm the price and slot with you."):
    return '''<section class="band cta-band"><div class="wrap"><h2>%s</h2><p>%s</p>
<a class="btn btn-wa" href="%s">%s Get a Quote on WhatsApp</a></div></section>''' % (
        esc(title), esc(text), wa_link(), WA_ICON)

def service_card(s, idx=0):
    href = "/aircon-ledge-netting/" if s["slug"] == "aircon-ledge-netting" else (
           "/rates/" if s["slug"] == "ledge-wash" else "/services/%s/" % s["slug"])
    return '''<article class="card card-photo"><div class="card-img">%s</div><div class="card-body"><h3>%s</h3>
<p class="price">%s</p><p>%s</p><a class="more" href="%s">Learn More →</a></div></article>''' % (
        img(SERVICE_IMAGES.get(s["slug"], "wall-ac-room.webp")),
        esc(s["name"]), esc(s["from_price"]), esc(s["short"]), href)

def post_card(a):
    return '''<article class="post-card" data-cat="%s"><div class="thumb">%s</div>
<div class="body"><span class="cat">%s</span><h3><a href="/post/%s/" style="color:var(--navy)">%s</a></h3>
<div class="meta">%s · %s min read</div><p>%s</p>
<a class="more" href="/post/%s/" style="font-weight:700">Read More →</a></div></article>''' % (
        esc(a["category"]), img(article_image(a)), esc(a["category"]), a["slug"], esc(a["title"]),
        esc(a["date"]), a["read_minutes"], esc(a["excerpt"]), a["slug"])

# ---------------- HOME ----------------
def build_home():
    featured = [ALL_SERVICES[-2]] + SERV["services"][:3]  # netting, general, chem wash, overhaul
    cards = "".join(service_card(s, i) for i, s in enumerate(featured))
    brand_chips = "".join("<span>%s</span>" % esc(b) for b in CFG["brands_serviced"])
    brands = ('<div class="brands-marquee" aria-label="Brands we service">'
              '<div class="brands-track">%s%s</div></div>' % (brand_chips, brand_chips))
    about = "".join("<p>%s</p>" % esc(p) for p in SERV["about_paragraphs"])
    latest = "".join(post_card(a) for a in ARTICLES[:3])
    trust = [("shield","Transparent Pricing","Prices published upfront"),
             ("clock","Same-Day Slots","Subject to availability"),
             ("home","HDB, Condos & Landed","Homes and commercial spaces"),
             ("net","Ledge Netting Specialists","Bird-proofing for aircon ledges")]
    trust_html = "".join('<div class="item"><div class="ic">%s</div><div><b>%s</b><small>%s</small></div></div>'
                         % (icon(i, 28), esc(t), esc(s)) for i, t, s in trust)
    body = '''<div class="hero"><div class="wrap"><div class="grid">
<div><span class="sub">Aircon Servicing &amp; Ledge Netting in Singapore</span>
<h1>Cool Air, Done Right</h1>
<p>From routine servicing and chemical washes to repairs, installation and bird-proof ledge netting, %(name)s keeps Singapore homes and workplaces comfortably cool — with clear prices agreed before we start.</p>
<div class="cta-row"><a class="btn btn-wa" href="%(wa)s">%(waicon)s Book on WhatsApp</a>
<a class="btn btn-outline" href="/rates/">View Rates</a></div></div>
<div class="hero-art hero-photo">%(art)s
<div class="hero-badge"><b>Servicing from $50/unit</b><small>Published prices · Book on WhatsApp</small></div></div>
</div></div></div>
<div class="trust"><div class="wrap"><div class="box">%(trust)s</div></div></div>
<section><div class="wrap"><div class="section-head center"><span class="eyebrow">What We Do</span>
<h2>Our Services</h2><p class="lead">Popular services for HDB flats, condominiums, landed homes and commercial units across Singapore.</p></div>
<div class="grid4">%(cards)s</div>
<p style="text-align:center;margin-top:30px"><a class="btn btn-navy" href="/services/">See All Services</a></p></div></section>
<section class="soft"><div class="wrap"><div class="section-head center"><span class="eyebrow">All Major Brands</span>
<h2>Brands We Service</h2><p class="lead">Our technicians service wall-mounted, cassette and ducted systems from the brands Singapore homes rely on.</p></div>
%(brands)s</div></section>
<section><div class="wrap"><div class="grid2">
<div><span class="eyebrow">About %(name)s</span><h2>Aircon Care Without the Guesswork</h2>%(about)s
<div class="stat-tiles">
<div><b>11</b><small>Services offered</small></div>
<div><b>32</b><small>Areas covered islandwide</small></div>
<div><b>$50</b><small>Servicing from, per unit</small></div></div>
<a class="btn btn-cyan" href="/contact/">Talk to Our Team</a></div>
<div class="hero-art hero-photo">%(ledge)s</div>
</div></div></section>
%(faq)s
%(cta)s
<section><div class="wrap"><div class="section-head center"><span class="eyebrow">From the Blog</span>
<h2>Latest Articles</h2></div><div class="grid3">%(latest)s</div>
<p style="margin-top:32px;text-align:center"><a class="btn btn-navy" href="/blogs/">Read All Articles</a></p></div></section>
''' % {"name": NAME, "wa": wa_link(), "waicon": WA_ICON, "art": img("hero-family.webp", eager=True), "trust": trust_html,
       "cards": cards, "brands": brands, "about": about, "ledge": img("tech-inspect.webp"),
       "faq": faq_html(SERV["home_faqs"]), "cta": cta_band(), "latest": latest}
    write_page("/", "%s | Aircon Servicing & Repair in Singapore" % NAME,
      "Aircon servicing from $50/unit, chemical wash, repairs, installation and aircon ledge bird netting across Singapore. Transparent prices — book on WhatsApp.", body)

# ---------------- SERVICES ----------------
def build_services_index():
    cards = "".join(service_card(s, i) for i, s in enumerate(ALL_SERVICES))
    body = page_hero("Our Services",
      "Servicing, deep cleaning, repairs, installation and ledge netting for homes and businesses across Singapore. Every price is confirmed with you before work begins.",
      '<a href="/">Home</a> › Services')
    body += '<section><div class="wrap"><div class="grid3">' + cards + '</div></div></section>'
    body += '''<section class="soft"><div class="wrap"><div class="section-head center"><span class="eyebrow">Why %(name)s</span>
<h2>Straightforward Service, Clear Prices</h2></div><div class="grid3">
<article class="card"><div class="ic">%(i1)s</div><h3>Prices Upfront</h3><p>Published rates for the common jobs, and a firm quote before anything extra is done.</p></article>
<article class="card"><div class="ic">%(i2)s</div><h3>All Property Types</h3><p>HDB flats, condominiums, landed homes, offices and retail units, islandwide.</p></article>
<article class="card"><div class="ic">%(i3)s</div><h3>Book in Minutes</h3><p>Send us your unit type and preferred timing on WhatsApp and we will confirm your slot.</p></article>
</div></div></section>''' % {"name": NAME, "i1": icon("tag"), "i2": icon("home"), "i3": icon("clock")}
    body += faq_html(SERV["home_faqs"][:5]) + cta_band()
    write_page("/services/", "Aircon Services in Singapore | %s" % NAME,
      "General servicing, chemical wash and overhaul, gas top-up, installation, repairs and ledge netting. See services and starting prices.", body)

def build_service_detail(s, idx):
    included = "".join("<li>%s</li>" % esc(x) for x in s["included"])
    steps = "".join('<div class="step"><h3>%s</h3><p>%s</p></div>' % (esc(p["title"]), esc(p["text"])) for p in s["process"])
    benefits = "".join("<li>%s</li>" % esc(x) for x in s["benefits"])
    related = [x for x in SERV["services"] if x["slug"] != s["slug"]][:3]
    rel = "".join(service_card(x, i) for i, x in enumerate(related))
    body = page_hero("%s in Singapore" % s["name"], s["intro"],
      '<a href="/">Home</a> › <a href="/services/">Services</a> › %s' % esc(s["name"]))
    body += '''<section><div class="wrap"><div class="grid2">
<div><span class="eyebrow">Starting Price</span><h2>%(price)s</h2>
<p class="lead">Final pricing depends on the number of units and their condition. We confirm the total with you before starting — see the full table on our <a href="/rates/">Rates page</a>.</p>
<a class="btn btn-wa" href="%(wa)s">%(waicon)s Book This Service</a></div>
<div><h2>What's Included</h2><ul class="check">%(included)s</ul></div>
</div></div></section>
<section class="soft"><div class="wrap"><div class="section-head center"><span class="eyebrow">How It Works</span>
<h2>Our Process</h2></div><div class="steps">%(steps)s</div></div></section>
<section><div class="wrap"><div class="grid2">
<div><h2>Why It Helps</h2><ul class="check">%(benefits)s</ul></div>
<div class="hero-art hero-photo">%(art)s</div>
</div></div></section>''' % {"price": esc(s["from_price"]), "wa": wa_link(), "waicon": WA_ICON,
      "included": included, "steps": steps, "benefits": benefits,
      "art": img(SERVICE_IMAGES.get(s["slug"], "wall-ac-room.webp"))}
    body += faq_html(s["faqs"], "%s — FAQs" % s["name"])
    body += '''<section><div class="wrap"><div class="section-head"><h2>Related Services</h2></div>
<div class="grid3">%s</div></div></section>''' % rel
    body += cta_band("Book Your %s" % s["name"])
    write_page("/services/%s/" % s["slug"], "%s Singapore | %s | %s" % (s["name"], s["from_price"], NAME),
      "%s in Singapore, %s. %s" % (s["name"], s["from_price"], s["short"]), body)

# ---------------- NETTING + GALLERY ----------------
def build_netting():
    n = SERV["netting"]; pr = CFG["pricing"]
    problems = "".join("<li>%s</li>" % esc(x) for x in n["problems"])
    mats = ""
    for m in n["materials"]:
        pts = "".join("<li>%s</li>" % esc(x) for x in m["points"])
        mats += '<article class="card"><h3>%s</h3><p class="price">%s</p><ul class="check">%s</ul></article>' % (
            esc(m["name"]), esc(m["price"]), pts)
    included = "".join("<li>%s</li>" % esc(x) for x in n["included"])
    steps = "".join('<div class="step"><h3>%s</h3><p>%s</p></div>' % (esc(p["title"]), esc(p["text"])) for p in n["process"])
    areas = "".join('<a href="/aircon-ledge-netting/locations/%s/">%s <small>%s</small></a>' % (a["slug"], esc(a["name"]), esc(a["region"])) for a in AREAS)
    body = page_hero("Aircon Ledge Bird Netting", n["intro"],
      '<a href="/">Home</a> › Bird / Ledge Netting')
    body += '''<section><div class="wrap"><div class="grid2">
<div><span class="eyebrow">Installation from $%(hdpe)s</span><h2>Keep Pigeons Off Your Ledge for Good</h2>
<p class="lead">A properly fitted net closes the ledge to birds while keeping airflow to your condenser. Every installation includes a ledge clean before the net goes up.</p>
<a class="btn btn-wa" href="%(wa)s">%(waicon)s Get a Netting Quote</a>
<a class="btn btn-navy" href="/ledge-netting-gallery/" style="margin-left:10px">See the Gallery</a></div>
<div class="hero-art hero-photo">%(art)s</div></div></div></section>
<section class="soft"><div class="wrap"><div class="grid2">
<div><h2>Problems a Netted Ledge Solves</h2><ul class="check">%(problems)s</ul></div>
<div><h2>What's Included</h2><ul class="check">%(included)s</ul></div>
</div></div></section>
<section><div class="wrap"><div class="section-head center"><span class="eyebrow">Materials</span>
<h2>Choose Your Netting</h2><p class="lead">Final pricing depends on ledge size and access; we confirm it after a site check or clear photos.</p></div>
<div class="grid2">%(mats)s</div></div></section>
<section class="soft"><div class="wrap"><div class="section-head center"><span class="eyebrow">How It Works</span>
<h2>Installation Process</h2></div><div class="steps">%(steps)s</div></div></section>
<section><div class="wrap"><div class="section-head"><span class="eyebrow">Coverage</span>
<h2>Ledge Netting Service Areas</h2></div><div class="area-grid">%(areas)s</div></div></section>
''' % {"hdpe": pr["netting_hdpe_from"], "wa": wa_link(), "waicon": WA_ICON, "art": img("pigeons-ledge.webp"),
       "problems": problems, "included": included, "mats": mats, "steps": steps, "areas": areas}
    body += faq_html(n["faqs"], "Ledge Netting — FAQs") + cta_band("Protect Your Ledge Today")
    write_page("/aircon-ledge-netting/", "Aircon Ledge Bird Netting Singapore | From $%s | %s" % (pr["netting_hdpe_from"], NAME),
      "HDPE and stainless steel aircon ledge netting for HDB and condo homes in Singapore, from $%s with ledge cleaning included." % pr["netting_hdpe_from"], body)

def build_gallery():
    shots = [
      ("pigeons-balcony.webp", "Pigeons gathering on a balcony railing"),
      ("outdoor-sky.webp", "Outdoor condenser unit mounted high on a building wall"),
      ("tech-inspect.webp", "Technician inspecting an outdoor unit before servicing"),
      ("brick-building.webp", "Aircon units across a brick residential building"),
      ("pigeon-closeup.webp", "A pigeon perched on an urban balcony"),
      ("residential-unit.webp", "Outdoor unit installed on a home's exterior wall"),
      ("tech-hose.webp", "Checking hose connections during outdoor unit maintenance"),
      ("ladder-unit.webp", "Condenser and piping on a building wall"),
      ("pigeons-ledge.webp", "Pigeons resting on a building ledge"),
      ("hvac-install.webp", "Newly installed outdoor HVAC units"),
      ("old-house-units.webp", "Aircon units across a residential building exterior"),
      ("tech-rooftop.webp", "Rooftop aircon repair in progress"),
    ]
    figs = "".join('<figure tabindex="0"><div class="art">%s</div><figcaption>%s</figcaption></figure>'
                   % (img(f), esc(c)) for f, c in shots)
    body = page_hero("Ledge Netting Gallery",
      "A look at aircon ledges, outdoor units and the pigeon problem netting solves. Send us a photo of your ledge on WhatsApp for a quote.",
      '<a href="/">Home</a> › Gallery')
    body += '''<section><div class="wrap"><div class="gallery">%s</div>
<div class="note" style="margin-top:28px">Representative stock photos are shown. Photos of completed jobs will be added here as customers give permission to share them.</div>
</div></section>''' % figs
    body += '''<div class="lightbox" id="lightbox" role="dialog" aria-label="Image viewer"><div class="inner">
<button class="close" aria-label="Close">✕</button><div id="lightbox-body"></div>
<div class="cap" id="lightbox-cap"></div></div></div>'''
    body += cta_band("Want Your Ledge Looking Like This?")
    write_page("/ledge-netting-gallery/", "Aircon Ledge Netting Gallery | %s" % NAME,
      "See examples of aircon ledges, outdoor units and bird netting for HDB and condo homes in Singapore.", body)

# ---------------- RATES ----------------
def price_table(rows, unit_labels):
    head = "".join('<th class="num">%s</th>' % esc(u) for u in unit_labels)
    trs = ""
    for label, vals in rows:
        cells = ""
        for i in range(len(unit_labels)):
            cells += '<td class="num">%s</td>' % (("$%s" % vals[i]) if i < len(vals) else "Quote")
        trs += "<tr><td><b>%s</b></td>%s</tr>" % (esc(label), cells)
    return '<div class="table-scroll"><table><tr><th>Service</th>%s</tr>%s</table></div>' % (head, trs)

def build_rates():
    pr = CFG["pricing"]; w = pr["wall_mounted"]; c = pr["cassette_ducted"]; o = pr["other"]
    units = ["1 Unit","2 Units","3 Units","4 Units","5 Units","6 Units"]
    wall = price_table([
        ("General Servicing (one-time)", w["general_1_time"]),
        ("General Servicing — 4-time package", w["general_4_time_package"]),
        ("General Servicing — 8-time package", w["general_8_time_package"]),
        ("Chemical Wash", w["chemical_wash"]),
        ("Steam-Boost Chemical Treatment", w["steam_boost"]),
        ("Chemical Overhaul", w["chemical_overhaul"]),
    ], units)
    cass = price_table([
        ("General Servicing", c["general"]),
        ("Steam-Boost Chemical Treatment", c["steam_boost"]),
        ("Chemical Overhaul", c["chemical_overhaul"]),
    ], units)
    other_rows = [
        ("Gas Top-Up — R22", "$%s" % o["gas_r22"]), ("Gas Top-Up — R32", "$%s" % o["gas_r32"]),
        ("Gas Top-Up — R410A", "$%s" % o["gas_r410a"]),
        ("Compressor Wash", "$%s/unit" % o["compressor_wash_per_unit"]),
        ("Pressure Test", "from $%s" % o["pressure_test_from"]),
        ("Ledge Wash", "$%s/unit" % pr["ledge_wash_per_unit"]),
        ("Bird / Ledge Netting — HDPE", "from $%s" % pr["netting_hdpe_from"]),
        ("Bird / Ledge Netting — Stainless Steel", "from $%s" % pr["netting_stainless_from"]),
        ("Aircon Installation", "Quote on WhatsApp"),
        ("Troubleshooting & Repair", "Quote on WhatsApp"),
    ]
    other = '<div class="table-scroll"><table><tr><th>Service</th><th class="num">Price</th></tr>%s</table></div>' % "".join(
        '<tr><td><b>%s</b></td><td class="num">%s</td></tr>' % (esc(a), esc(b)) for a, b in other_rows)
    body = page_hero("Aircon Servicing Rates 2026",
      "Published prices in Singapore dollars. The total for your job is confirmed with you before work starts — no surprises afterwards.",
      '<a href="/">Home</a> › Rates')
    body += '''<section><div class="wrap"><div data-tabs>
<div class="tabs" role="tablist">
<button class="tab-btn active" data-target="tab-wall">Wall-Mounted Units</button>
<button class="tab-btn" data-target="tab-cassette">Cassette &amp; Ducted</button>
<button class="tab-btn" data-target="tab-other">Other Services</button></div>
<div class="tab-panel active" id="tab-wall">%(wall)s
<p style="margin-top:16px;color:var(--muted)">Package prices cover the stated number of visits for the same units. Chemical overhaul for 4 or more units is quoted based on condition.</p></div>
<div class="tab-panel" id="tab-cassette">%(cass)s
<p style="margin-top:16px;color:var(--muted)">Cassette and ducted chemical overhaul for 4 or more units is quoted based on access and condition.</p></div>
<div class="tab-panel" id="tab-other">%(other)s</div>
</div>
<div class="note" style="margin-top:28px"><b>Good to know:</b> prices above are starting points for standard jobs. If your unit needs parts or extra work, we explain the options and cost first, and only proceed with your approval. Same-day appointments are subject to availability.</div>
</div></section>''' % {"wall": wall, "cass": cass, "other": other}
    body += faq_html(SERV["home_faqs"][:4], "Pricing — FAQs") + cta_band("Not Sure Which Service You Need?")
    write_page("/rates/", "Aircon Servicing Rates Singapore 2026 | %s" % NAME,
      "General servicing from $50/unit, chemical wash from $60, overhaul from $120, packages and ledge netting from $480. Full published price tables.", body)

# ---------------- REVIEWS / CONTACT / POLICIES / 404 ----------------
def build_reviews():
    reviews = CFG.get("reviews", [])
    summary = CFG.get("google_rating_summary", "")
    if reviews:
        cards = ""
        for r in reviews:
            stars = "★" * int(r.get("rating", 5)) + "☆" * (5 - int(r.get("rating", 5)))
            cards += '''<article class="card review-card"><div class="stars">%s</div>
<p>%s</p><b style="color:var(--navy)">%s</b><small style="color:var(--muted)">%s%s</small></article>''' % (
                stars, esc(r["text"]), esc(r["name"]),
                (" · " + esc(r["area"])) if r.get("area") else "",
                (" · via " + esc(r["source"])) if r.get("source") else "")
        inner = '<div class="grid3">%s</div>' % cards
        if not is_todo(summary):
            inner = '<p class="lead" style="text-align:center;margin-bottom:30px">%s</p>' % esc(summary) + inner
    else:
        inner = '''<div class="empty-state"><h3>Customer Reviews Coming Soon</h3>
<p>We are collecting reviews from our first customers. Verified reviews will be published here exactly as customers wrote them — we do not post made-up testimonials.</p>
<p>Used our service recently? We would love to hear how we did — message us on WhatsApp or email <a href="mailto:%s">%s</a>.</p></div>''' % (EMAIL, EMAIL)
    body = page_hero("Customer Reviews", "What Singapore homeowners say about our aircon servicing and ledge netting work.",
      '<a href="/">Home</a> › Reviews')
    body += '<section><div class="wrap">%s</div></section>' % inner
    body += cta_band("Experience It Yourself")
    write_page("/testimonials/", "Customer Reviews | %s" % NAME,
      "Verified customer reviews for %s aircon servicing and ledge netting in Singapore." % NAME, body)

def build_contact():
    phone = CFG.get("phone_display", ""); addr = CFG.get("address", "")
    hours = CFG.get("opening_hours", ""); map_url = CFG.get("google_map_embed_url", "")
    phone_html = esc(phone) if not is_todo(phone) else "Message us on WhatsApp"
    addr_html = esc(addr) if not is_todo(addr) else "Singapore (islandwide service)"
    hours_html = esc(hours) if not is_todo(hours) else "Message us any time — we reply during operating hours"
    if not is_todo(map_url):
        map_html = '<div class="map-ph" style="padding:0"><iframe src="%s" loading="lazy" title="Map to %s"></iframe></div>' % (esc(map_url), NAME)
    else:
        map_html = '<div class="map-ph"><div><h3>Service Coverage: Islandwide</h3><p>We cover HDB, condo, landed and commercial properties across Singapore.<br>See our <a href="/locations/">service areas</a> for your neighbourhood.</p></div></div>'
    body = page_hero("Contact Us", "The fastest way to reach us is WhatsApp — send your aircon type, number of units and preferred timing, and we will confirm price and slot.",
      '<a href="/">Home</a> › Contact')
    body += '''<section><div class="wrap"><div class="grid2">
<div>
<div class="contact-card" style="margin-bottom:22px"><h3>WhatsApp</h3>
<p>%(phone)s</p><a class="btn btn-wa" href="%(wa)s">%(waicon)s Chat on WhatsApp</a></div>
<div class="contact-card" style="margin-bottom:22px"><h3>Email</h3>
<p><a href="mailto:%(email)s">%(email)s</a></p></div>
<div class="contact-card" style="margin-bottom:22px"><h3>Address &amp; Hours</h3>
<p>%(addr)s<br>%(hours)s</p></div>
<div class="contact-card"><h3>Follow Us</h3>
<p>Find us on social media for aircon tips and updates.</p>%(social)s</div>
</div>
<div>%(map)s</div>
</div></div></section>''' % {"phone": phone_html, "wa": wa_link(), "waicon": WA_ICON,
      "email": EMAIL, "addr": addr_html, "hours": hours_html, "map": map_html,
      "social": social_html()}
    body += cta_band("Ready When You Are")
    write_page("/contact/", "Contact %s | WhatsApp & Email" % NAME,
      "Contact %s for aircon servicing and ledge netting in Singapore. WhatsApp booking and email %s." % (NAME, EMAIL), body)

def build_policy(url, key, desc):
    p = LOC["policies"][key]
    secs = ""
    for s in p["sections"]:
        secs += "<h2>%s</h2>%s" % (esc(s["heading"]), "".join("<p>%s</p>" % esc(x) for x in s["paragraphs"]))
        if s.get("list"):
            secs += '<ul class="check">%s</ul>' % "".join("<li>%s</li>" % esc(x) for x in s["list"])
    body = page_hero(p["title"], "Last updated: December 2026. Questions about this policy? Email %s." % EMAIL,
      '<a href="/">Home</a> › %s' % esc(p["title"]))
    body += '<section><div class="wrap"><div class="article">%s</div></div></section>' % secs
    write_page(url, "%s | %s" % (p["title"], NAME), desc, body)

def build_404():
    body = '''<section><div class="wrap" style="text-align:center;padding:40px 0">
<span class="eyebrow">404</span><h1>Page Not Found</h1>
<p class="lead">The page you are looking for may have moved. Try our services, rates or blog instead.</p>
<p><a class="btn btn-navy" href="/">Back to Home</a>
<a class="btn btn-wa" href="%s" style="margin-left:10px">%s WhatsApp Us</a></p></div></section>''' % (wa_link(), WA_ICON)
    write_page("/404.html", "Page Not Found | %s" % NAME, "The page you requested could not be found.", body)

# ---------------- LOCATIONS ----------------
def area_grid(prefix):
    return "".join('<a href="%s%s/">%s <small>%s</small></a>' % (prefix, a["slug"], esc(a["name"]), esc(a["region"])) for a in AREAS)

def build_locations():
    body = page_hero("Aircon Service Areas",
      "We provide aircon servicing, repairs, installation and ledge netting across Singapore. Choose your area for local details and prices.",
      '<a href="/">Home</a> › Service Areas')
    body += '<section><div class="wrap"><div class="area-grid">%s</div></div></section>' % area_grid("/locations/")
    body += cta_band("Don't See Your Area?")
    write_page("/locations/", "Aircon Service Areas in Singapore | %s" % NAME,
      "Aircon servicing and repairs across 32 Singapore neighbourhoods, from Woodlands to Tampines and Jurong to Pasir Ris.", body)

    body = page_hero("Ledge Netting Service Areas",
      "Bird-proof aircon ledge netting for HDB and condo homes across Singapore. Choose your area for local details.",
      '<a href="/">Home</a> › <a href="/aircon-ledge-netting/">Ledge Netting</a> › Service Areas')
    body += '<section><div class="wrap"><div class="area-grid">%s</div></div></section>' % area_grid("/aircon-ledge-netting/locations/")
    body += cta_band("Protect Your Ledge")
    write_page("/aircon-ledge-netting/locations/", "Ledge Netting Service Areas | %s" % NAME,
      "Aircon ledge bird netting installation across 32 Singapore neighbourhoods, HDPE from $480.", body)

    svc_rows = "".join('<li><a href="/services/%s/">%s</a> — %s</li>' % (s["slug"], esc(s["name"]), esc(s["from_price"])) for s in SERV["services"])
    for a in AREAS:
        nearby = "".join('<a href="/locations/%s/">%s <small>%s</small></a>' % (n, esc(AREA_BY_SLUG[n]["name"]), esc(AREA_BY_SLUG[n]["region"]))
                         for n in a["nearby"] if n in AREA_BY_SLUG)
        faqs = [{"q": f["q"].replace("{area}", a["name"]), "a": f["a"].replace("{area}", a["name"])} for f in LOC["location_faqs"]]
        body = page_hero("Aircon Servicing in %s" % a["name"],
          "General servicing from $50/unit, chemical wash, repairs and installation for %s homes and businesses." % a["name"],
          '<a href="/">Home</a> › <a href="/locations/">Service Areas</a> › %s' % esc(a["name"]))
        body += '''<section><div class="wrap"><div class="grid2">
<div><h2>Aircon Care for %(area)s Homes</h2><p>%(blurb)s</p>
<p>Whether your unit needs a routine service, a deep chemical clean or a repair, our team covers %(area)s and the surrounding %(region)s neighbourhoods. Prices are published on our <a href="/rates/">Rates page</a> and confirmed before we begin.</p>
<a class="btn btn-wa" href="%(wa)s">%(waicon)s Book in %(area)s</a></div>
<div><h2>Services &amp; Starting Prices</h2><ul class="check">%(svc)s</ul>
<p>Also available in %(area)s: <a href="/aircon-ledge-netting/locations/%(slug)s/">aircon ledge bird netting</a> from $480.</p></div>
</div></div></section>
<section class="soft"><div class="wrap"><div class="section-head"><h2>Nearby Areas We Cover</h2></div>
<div class="area-grid">%(nearby)s</div></div></section>''' % {
          "area": esc(a["name"]), "blurb": esc(a["blurb"]), "region": esc(a["region"].lower()),
          "wa": wa_link(), "waicon": WA_ICON, "svc": svc_rows, "slug": a["slug"], "nearby": nearby}
        body += faq_html(faqs, "Aircon Servicing in %s — FAQs" % a["name"])
        body += cta_band("Book Aircon Servicing in %s" % a["name"])
        write_page("/locations/%s/" % a["slug"], "Aircon Servicing %s | From $50/Unit | %s" % (a["name"], NAME),
          "Aircon servicing, chemical wash and repairs in %s, Singapore. General servicing from $50/unit — book on WhatsApp." % a["name"], body)

        nearby_n = "".join('<a href="/aircon-ledge-netting/locations/%s/">%s <small>%s</small></a>' % (n, esc(AREA_BY_SLUG[n]["name"]), esc(AREA_BY_SLUG[n]["region"]))
                           for n in a["nearby"] if n in AREA_BY_SLUG)
        faqs_n = [{"q": f["q"].replace("{area}", a["name"]), "a": f["a"].replace("{area}", a["name"])} for f in LOC["netting_location_faqs"]]
        pr = CFG["pricing"]
        body = page_hero("Aircon Ledge Netting in %s" % a["name"],
          "HDPE netting from $%s and stainless steel from $%s for %s HDB and condo ledges, ledge cleaning included." % (
              pr["netting_hdpe_from"], pr["netting_stainless_from"], a["name"]),
          '<a href="/">Home</a> › <a href="/aircon-ledge-netting/">Ledge Netting</a> › %s' % esc(a["name"]))
        body += '''<section><div class="wrap"><div class="grid2">
<div><h2>Bird-Proof Your %(area)s Ledge</h2><p>%(blurb)s</p>
<p>Pigeons nesting on the ledge leave droppings that stain walls, block drainage and can damage the condenser. A fitted net keeps birds out permanently while airflow to your unit stays unobstructed. See materials and process on our <a href="/aircon-ledge-netting/">ledge netting page</a>.</p>
<a class="btn btn-wa" href="%(wa)s">%(waicon)s Get a Quote in %(area)s</a></div>
<div class="hero-art hero-photo">%(art)s</div>
</div></div></section>
<section class="soft"><div class="wrap"><div class="section-head"><h2>Nearby Areas We Cover</h2></div>
<div class="area-grid">%(nearby)s</div></div></section>''' % {
          "area": esc(a["name"]), "blurb": esc(a["blurb"]), "wa": wa_link(), "waicon": WA_ICON,
           "art": img(["outdoor-sky.webp","brick-building.webp","residential-unit.webp","ladder-unit.webp","old-house-units.webp","pigeons-ledge.webp"][sum(a["slug"].encode()) % 6]),
          "nearby": nearby_n}
        body += faq_html(faqs_n, "Ledge Netting in %s — FAQs" % a["name"])
        body += cta_band("Protect Your %s Ledge" % a["name"])
        write_page("/aircon-ledge-netting/locations/%s/" % a["slug"],
          "Aircon Ledge Netting %s | From $%s | %s" % (a["name"], pr["netting_hdpe_from"], NAME),
          "Bird-proof aircon ledge netting in %s, Singapore. HDPE from $%s with ledge cleaning included." % (a["name"], pr["netting_hdpe_from"]), body)

# ---------------- BLOG ----------------
def build_blog():
    pills = '<button class="pill active" data-cat="All">All</button>' + "".join(
        '<button class="pill" data-cat="%s">%s</button>' % (esc(c), esc(c)) for c in CATS)
    cards = "".join(post_card(a) for a in ARTICLES)
    body = page_hero("Blog & Guides",
      "Practical guides on aircon care, servicing costs and keeping pigeons off your ledge, written for Singapore homeowners.",
      '<a href="/">Home</a> › Blogs')
    body += '''<section><div class="wrap"><div class="pills">%s</div>
<p id="post-count" style="color:var(--muted);font-weight:650"></p>
<div class="grid3" id="post-list">%s</div>
<div class="pager"><button id="pg-prev">← Prev</button><span id="pg-info"></span><button id="pg-next">Next →</button></div>
</div></section>''' % (pills, cards)
    body += cta_band("Need Help With Your Aircon?")
    write_page("/blogs/", "Aircon & Ledge Netting Blog | %s" % NAME,
      "Guides on aircon servicing, repairs, costs and bird-proof ledge netting for Singapore HDB and condo homeowners.", body)

    for c in CATS:
        arts = [a for a in ARTICLES if a["category"] == c]
        body = page_hero(c, "Articles in the %s category." % c,
          '<a href="/">Home</a> › <a href="/blogs/">Blogs</a> › %s' % esc(c))
        body += '<section><div class="wrap"><div class="grid3">%s</div></div></section>' % "".join(post_card(a) for a in arts)
        body += cta_band("Need Help With Your Aircon?")
        write_page("/post/category/%s/" % cat_slug(c), "%s Articles | %s Blog" % (c, NAME),
          "%s guides and articles from %s, Singapore." % (c, NAME), body)

    for a in ARTICLES:
        secs = ""
        for s in a["sections"]:
            secs += "<h2>%s</h2>%s" % (esc(s["heading"]), "".join("<p>%s</p>" % esc(p) for p in s["paragraphs"]))
        related = [x for x in ARTICLES if x["category"] == a["category"] and x["slug"] != a["slug"]][:3]
        if len(related) < 3:
            related += [x for x in ARTICLES if x not in related and x["slug"] != a["slug"]][:3 - len(related)]
        schema = {"@context":"https://schema.org","@type":"Article","headline":a["title"],
          "datePublished":a["date"],"author":{"@type":"Organization","name":NAME},
          "publisher":{"@type":"Organization","name":NAME}}
        body = '''<div class="page-hero"><div class="wrap">
<div class="crumbs"><a href="/">Home</a> › <a href="/blogs/">Blogs</a> › <a href="/post/category/%s/">%s</a></div>
<h1>%s</h1><p>%s · %s min read</p></div></div>''' % (
            cat_slug(a["category"]), esc(a["category"]), esc(a["title"]), esc(a["date"]), a["read_minutes"])
        body += '<section><div class="wrap"><article class="article"><p class="lead">%s</p><figure class="article-img">%s</figure>%s</article></div></section>' % (
            esc(a["excerpt"]), img(article_image(a)), secs)
        body += faq_html(a["faqs"], "Common Questions")
        body += '''<section><div class="wrap"><div class="section-head"><h2>Related Articles</h2></div>
<div class="grid3">%s</div></div></section>''' % "".join(post_card(x) for x in related)
        body += cta_band("Questions About Your Aircon or Ledge?")
        write_page("/post/%s/" % a["slug"], "%s | %s" % (a["title"], NAME), a["excerpt"], body,
          '<script type="application/ld+json">%s</script>' % json.dumps(schema))

# ---------------- ASSETS / SEO FILES / MAIN ----------------
def build_assets():
    assets = os.path.join(DIST, "assets"); os.makedirs(assets, exist_ok=True)
    shutil.copy(os.path.join(ROOT, "src/style.css"), os.path.join(assets, "style.css"))
    shutil.copy(os.path.join(ROOT, "src/app.js"), os.path.join(assets, "app.js"))
    img_src = os.path.join(ROOT, "assets", "images")
    img_dst = os.path.join(assets, "images"); os.makedirs(img_dst, exist_ok=True)
    for fn in sorted(os.listdir(img_src)):
        if fn.lower().endswith((".webp", ".jpg", ".jpeg", ".png")):
            shutil.copy(os.path.join(img_src, fn), os.path.join(img_dst, fn))
    favicon = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
      '<circle cx="24" cy="24" r="23" fill="#0a2a4d"/>'
      '<g stroke="#35c4e8" stroke-width="3.6" stroke-linecap="round"><path d="M24 9v30M11 16.5l26 15M37 16.5l-26 15"/></g>'
      '<circle cx="24" cy="24" r="4.4" fill="#fff"/></svg>')
    open(os.path.join(assets, "favicon.svg"), "w").write(favicon)
    open(os.path.join(assets, "logo.svg"), "w").write(
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 48">%s</svg>' % logo_svg()[logo_svg().find(">")+1:-6])
    og = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630">'
      '<rect width="1200" height="630" fill="#0a2a4d"/>'
      '<g stroke="#35c4e8" stroke-width="10" stroke-linecap="round"><path d="M180 190v250M72 252l216 125M288 252L72 377"/></g>'
      '<circle cx="180" cy="315" r="26" fill="#fff"/>'
      '<text x="360" y="300" font-family="Arial,sans-serif" font-size="96" font-weight="800" fill="#ffffff">AIRCALL</text>'
      '<text x="364" y="372" font-family="Arial,sans-serif" font-size="44" font-weight="700" letter-spacing="16" fill="#35c4e8">AIRCON</text>'
      '<text x="364" y="452" font-family="Arial,sans-serif" font-size="36" fill="#cfe4f3">Aircon Servicing &amp; Ledge Netting · Singapore</text></svg>')
    open(os.path.join(assets, "og-image.svg"), "w").write(og)
    urls = [u for u in PAGES if not u.endswith("404.html")]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append("<url><loc>https://%s%s</loc></url>" % (DOMAIN, u))
    sm.append("</urlset>")
    open(os.path.join(DIST, "sitemap.xml"), "w").write("\n".join(sm))
    open(os.path.join(DIST, "robots.txt"), "w").write(
      "User-agent: *\nAllow: /\n\nSitemap: https://%s/sitemap.xml\n" % DOMAIN)
    open(os.path.join(DIST, "_headers"), "w").write(
      "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
      "  X-Frame-Options: SAMEORIGIN\n/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n")
    open(os.path.join(DIST, "_redirects"), "w").write(
      "/gallery /ledge-netting-gallery/ 301\n/gallery/ /ledge-netting-gallery/ 301\n"
      "/reviews /testimonials/ 301\n/reviews/ /testimonials/ 301\n"
      "/service-areas /locations/ 301\n/service-areas/ /locations/ 301\n")

def main():
    if os.path.isdir(DIST): shutil.rmtree(DIST)
    os.makedirs(DIST)
    build_home()
    build_services_index()
    for i, s in enumerate(SERV["services"]): build_service_detail(s, i)
    build_netting(); build_gallery(); build_rates()
    build_reviews(); build_contact()
    build_policy("/privacy-policy/", "privacy", "How %s collects, uses and protects your personal data." % NAME)
    build_policy("/et-policy/", "deposit_cancellation", "Deposit, cancellation and early termination terms for %s services." % NAME)
    build_policy("/warranty/", "warranty", "Service warranty terms for %s aircon servicing and netting work." % NAME)
    build_locations(); build_blog(); build_404()
    build_assets()
    print("Built %d pages into %s" % (len(PAGES), DIST))

if __name__ == "__main__":
    main()
