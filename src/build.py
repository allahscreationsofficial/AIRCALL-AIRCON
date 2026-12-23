#!/usr/bin/env python3
"""AIRCALL Aircon static site generator (v6).
Reads ../site-config.json + ../content/*.json and writes ../dist/.
Run: python3 src/build.py
All copy is original; photos are licensed stock plus client-supplied
photos of completed work (see IMAGE-CREDITS.md);
service icons are original inline SVG drawn for this project.
"""
import json, os, re, shutil, html, datetime
from urllib.parse import quote

USE_CARD_VARIANTS = False  # TEMP 2026-12-23: QC variant images not uploaded yet; set True after upload
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
CFG = json.load(open(os.path.join(ROOT, "site-config.json"), encoding="utf-8"))
SERV = json.load(open(os.path.join(ROOT, "content/services.json"), encoding="utf-8"))
ART = json.load(open(os.path.join(ROOT, "content/articles.json"), encoding="utf-8"))
LOC = json.load(open(os.path.join(ROOT, "content/locations-policies.json"), encoding="utf-8"))
IMAGES = {m["file"]: m for m in json.load(open(os.path.join(ROOT, "content/images.json"), encoding="utf-8"))}
PR = CFG["pricing"]
LEDGE_WASH = "$%s" % PR["ledge_wash_per_unit"]

NAME = CFG["business_name"]
DOMAIN = CFG["domain"]
EMAIL = CFG["email"]
PAGES = []
USED_IMAGES = set()
_PAGE_FAQS = []
BUILD_DATE = datetime.date.today().isoformat()

def esc(s):
    return html.escape(str(s).replace("{ledge_wash}", LEDGE_WASH), quote=True)
def is_todo(v): return (not v) or str(v).strip().upper().startswith("TODO")

def img(file, cls="photo", eager=False, card=False):
    m = IMAGES[file]
    USED_IMAGES.add(file)
    srcset = ""
    if card and USE_CARD_VARIANTS:
        base = file[:-len(".webp")] if file.endswith(".webp") else file
        variants = []
        for w in (480, 800):
            vf = "%s-%d.webp" % (base, w)
            if os.path.exists(os.path.join(ROOT, "assets", "images", vf)):
                variants.append("/assets/images/%s %dw" % (vf, w)); USED_IMAGES.add(vf)
        if variants:
            variants.append("/assets/images/%s %dw" % (file, m.get("width", 1200)))
            srcset = (' srcset="%s" sizes="(max-width:680px) 100vw, '
                      '(max-width:1020px) 50vw, 400px"') % ", ".join(variants)
    return ('<img class="%s" src="/assets/images/%s"%s alt="%s" width="%s" height="%s" '
            'loading="%s" decoding="async">') % (
        cls, file, srcset, esc(m["alt"]), m.get("width", 1200), m.get("height", 800),
        "eager" if eager else "lazy")

WA_NUM = CFG.get("whatsapp_number_e164", "")
WA_OK = bool(re.fullmatch(r"\d{8,15}", str(WA_NUM).strip()))
def wa_link():
    if WA_OK:
        return "https://wa.me/%s?text=%s" % (WA_NUM.strip(), quote(CFG["whatsapp_prefilled_message"]))
    return "/contact/"  # TODO: set whatsapp_number_e164 in site-config.json, then rebuild

PHONE = CFG.get("phone_display", "")
PHONE_OK = not is_todo(PHONE)
def tel_link():
    digits = re.sub(r"\D", "", str(PHONE))
    if digits and not digits.startswith("65"): digits = "65" + digits
    return "tel:+" + digits

WA_ICON = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
 '<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.2 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.4-.7-2.9-1.2-4.7-4.1-4.9-4.3-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.5c-.1.1-.3.3-.1.6.2.3.8 1.4 1.8 2.2 1.2 1.1 2.3 1.5 2.6 1.6.3.1.5.1.7-.1l1-1.2c.2-.3.4-.2.7-.1l2.1 1c.3.2.5.3.6.4 0 .1 0 .7-.2 1.2z"/></svg>')

WA_ICON_SM = WA_ICON.replace('width="18" height="18"', 'width="16" height="16"')
WA_ICON_BIG = WA_ICON.replace('width="18" height="18"', 'width="27" height="27"')

def logo_img(cls="logo-img"):
    return ('<picture><source srcset="/assets/logo.webp" type="image/webp">'
      '<img class="%s" src="/assets/logo.png" alt="Aircall Aircon" width="272" height="168"></picture>') % cls

def logo_svg(light=False):
    """Compact one-line wordmark (~150x28 rendered, small in header)."""
    word = "#ffffff" if light else "#111111"
    return ('<svg height="28" viewBox="0 0 196 32" role="img" aria-label="%s logo">'
      '<circle cx="15" cy="16" r="13" fill="#0a6dbe"/>'
      '<g stroke="#ffffff" stroke-width="2.4" stroke-linecap="round">'
      '<path d="M15 7v18M7.2 11.5l15.6 9M22.8 11.5l-15.6 9"/></g>'
      '<circle cx="15" cy="16" r="2.6" fill="#bfe6f7"/>'
      '<text x="35" y="21" font-family="Inter,Arial,sans-serif" font-size="16.5" font-weight="800" fill="%s">AIRCALL</text>'
      '<text x="112" y="21" font-family="Inter,Arial,sans-serif" font-size="16.5" font-weight="600" fill="#0a6dbe">AIRCON</text></svg>') % (NAME, word)

# ---- original line icons (drawn for this project) ----
_B = "#0a6dbe"
ICONS = {
 "snow": '<g stroke="%s" stroke-width="2.6" stroke-linecap="round" fill="none"><path d="M24 5v38M7.5 14.5l33 19M40.5 14.5l-33 19"/><path d="M24 5l-5 6M24 5l5 6M24 43l-5-6M24 43l5-6"/></g>' % _B,
 "drop": '<path d="M24 4c7.5 10.5 13.5 17.5 13.5 25a13.5 13.5 0 1 1-27 0C10.5 21.5 16.5 14.5 24 4z" fill="none" stroke="%s" stroke-width="2.6"/><path d="M17.5 29a6.5 6.5 0 0 0 5 7" fill="none" stroke="%s" stroke-width="2.4" stroke-linecap="round"/>' % (_B, _B),
 "shield": '<path d="M24 3.5l16.5 6v12.5c0 10.5-7.2 18.8-16.5 22.5C14.7 40.8 7.5 32.5 7.5 22V9.5z" fill="none" stroke="%s" stroke-width="2.6"/><path d="M15.5 24l6 6 11-12" fill="none" stroke="%s" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>' % (_B, _B),
 "clock": '<circle cx="24" cy="24" r="18.5" fill="none" stroke="%s" stroke-width="2.6"/><path d="M24 13.5V24l8 5" fill="none" stroke="%s" stroke-width="2.8" stroke-linecap="round"/>' % (_B, _B),
 "tag": '<path d="M6 6h17.5L42 24.5 24.5 42 6 23.5z" fill="none" stroke="%s" stroke-width="2.6" stroke-linejoin="round"/><circle cx="15" cy="15" r="3.2" fill="%s"/>' % (_B, _B),
 "home": '<path d="M5.5 24L24 7.5 42.5 24M11.5 20.5V41h25V20.5" fill="none" stroke="%s" stroke-width="2.6" stroke-linejoin="round"/><path d="M19.5 41V31h9v10" fill="none" stroke="%s" stroke-width="2.4"/>' % (_B, _B),
 "tool": '<path d="M30.5 5.5a10.5 10.5 0 0 0-9.6 15.4L6.6 35.2a5.2 5.2 0 0 0 7.3 7.3l14.3-14.3A10.5 10.5 0 0 0 43.5 18l-8.3 8.3-7.4-2-2-7.4z" fill="none" stroke="%s" stroke-width="2.5" stroke-linejoin="round"/>' % _B,
 "gauge": '<path d="M7 37a19 19 0 1 1 34 0" fill="none" stroke="%s" stroke-width="2.6"/><path d="M24 35L35 17" stroke="%s" stroke-width="2.8" stroke-linecap="round"/><circle cx="24" cy="35" r="3.4" fill="%s"/><path d="M10 29h4M38 29h-4M24 12v4" stroke="%s" stroke-width="2.2" stroke-linecap="round"/>' % (_B, _B, _B, _B),
 "net": '<rect x="6.5" y="6.5" width="35" height="35" rx="3" fill="none" stroke="%s" stroke-width="2.6"/><path d="M6.5 18h35M6.5 30h35M18 6.5v35M30 6.5v35" stroke="%s" stroke-width="1.8"/>' % (_B, _B),
 "wind": '<path d="M5 17h25a7.5 7.5 0 1 0-7.5-7.5M3.5 27h33a7.5 7.5 0 1 1-7.5 7.5M6 37h14" fill="none" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>' % _B,
 "spark": '<path d="M24 3.5l4.2 15.3L43.5 23l-15.3 4.2L24 42.5l-4.2-15.3L4.5 23l15.3-4.2z" fill="none" stroke="%s" stroke-width="2.5" stroke-linejoin="round"/>' % _B,
 "install": '<rect x="4.5" y="11" width="39" height="18" rx="4" fill="none" stroke="%s" stroke-width="2.6"/><path d="M10 23h28M10 36.5c3.2 3.2 7.3 3.2 10.5 0M26 36.5c3.2 3.2 7.3 3.2 10.5 0" fill="none" stroke="%s" stroke-width="2.4" stroke-linecap="round"/>' % (_B, _B),
 "fan": '<circle cx="24" cy="24" r="19" fill="none" stroke="%s" stroke-width="2.6"/><path d="M24 24c0-6 2-11 7-13 1 6-1 11-7 13zm0 0c5.5 2.5 11 2.5 15-1-4.5-4-10.5-3.5-15 1zm0 0c-5.5 2.5-8.5 7-8.5 12.5C21 36 24 30.5 24 24z" fill="none" stroke="%s" stroke-width="2.2" stroke-linejoin="round"/><circle cx="24" cy="24" r="2.6" fill="%s"/>' % (_B, _B, _B),
 "wash": '<path d="M8 40h32M12 40V22l12-9 12 9v18" fill="none" stroke="%s" stroke-width="2.6" stroke-linejoin="round"/><path d="M17 27c2.5-2.5 5-2.5 7 0s4.5 2.5 7 0M17 33c2.5-2.5 5-2.5 7 0s4.5 2.5 7 0" fill="none" stroke="%s" stroke-width="2.3" stroke-linecap="round"/>' % (_B, _B),
 "pin": '<path d="M24 43S10 31.5 10 19.5a14 14 0 1 1 28 0C38 31.5 24 43 24 43z" fill="none" stroke="%s" stroke-width="2.6"/><circle cx="24" cy="19.5" r="5" fill="none" stroke="%s" stroke-width="2.4"/>' % (_B, _B),
 "train": '<rect x="11" y="5" width="26" height="27" rx="6" fill="none" stroke="%s" stroke-width="2.6"/><path d="M11 20h26M17 38l-4 6M31 38l4 6" stroke="%s" stroke-width="2.4" stroke-linecap="round"/><circle cx="18" cy="26.5" r="2" fill="%s"/><circle cx="30" cy="26.5" r="2" fill="%s"/>' % (_B, _B, _B, _B),
}
def icon(name, size=40):
    return '<svg width="%d" height="%d" viewBox="0 0 48 48" aria-hidden="true">%s</svg>' % (size, size, ICONS.get(name, ICONS["snow"]))

SERVICE_ICON = {
 "aircon-ledge-netting": "net",
 "ledge-wash": "wash",
 "aircon-general-servicing-singapore": "snow",
 "aircon-chemical-wash-singapore": "drop",
 "aircon-chemical-overhaul-singapore": "spark",
 "aircon-steam-boost-chemical-treatment-singapore": "wind",
 "aircon-gas-top-up-singapore": "gauge",
 "aircon-compressor-wash-singapore": "fan",
 "aircon-installation-singapore": "install",
 "aircon-pressure-test-singapore": "gauge",
 "aircon-troubleshooting-repair-singapore": "tool",
}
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
 "aircon-ledge-netting": "work-netting-after.webp",
 "ledge-wash": "work-ledge-wash.webp",
}
CATEGORY_IMAGES = {
 "Bird Control": "pigeons-balcony.webp",
 "Aircon Ledge": "outdoor-sky.webp",
 "Aircon Repair Singapore": "tech-gauges.webp",
 "Aircon Servicing": "tech-indoors.webp",
 "Aircon Tips & Maintenance": "wall-ac-room.webp",
 "Buying Guides": "living-room.webp",
}
def article_image(a):
    return CATEGORY_IMAGES.get(a["category"], "wall-ac-room.webp")

EXTRA = {s["slug"]: s for s in SERV["extra_services"]}
# Reference order: netting, ledge wash first, then the 9 services.
ALL_SERVICES = [EXTRA["aircon-ledge-netting"], EXTRA["ledge-wash"]] + SERV["services"]
AREAS = LOC["areas"]
AREA_BY_SLUG = {a["slug"]: a for a in AREAS}
REGION_ORDER = ["North", "North-East", "East", "Central", "West", "South"]
ARTICLES = sorted(ART["articles"], key=lambda a: a["date"], reverse=True)
CAT_ORDER = ["Bird Control", "Aircon Ledge", "Aircon Servicing",
             "Aircon Repair Singapore", "Aircon Tips & Maintenance", "Buying Guides"]
CATS = [c for c in CAT_ORDER if any(a["category"] == c for a in ARTICLES)]
for a in ARTICLES:
    if a["category"] not in CATS: CATS.append(a["category"])
def cat_slug(c): return re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")
def fmt_date(d):
    y, m, dd = d.split("-")
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    return "%s %s %s" % (int(dd), months[int(m)-1], y)

def service_href(s):
    if s["slug"] == "aircon-ledge-netting": return "/aircon-ledge-netting/"
    if s["slug"] == "ledge-wash": return "/rates/#ledge-wash"
    return "/services/%s/" % s["slug"]

def nav_html():
    svc = "".join('<li><a href="%s">%s</a></li>' % (service_href(s), esc(s["name"])) for s in ALL_SERVICES)
    svc += '<li><a class="areas" href="/locations/">Service Areas</a></li>'
    msvc = "".join('<a href="%s">%s</a>' % (service_href(s), esc(s["name"])) for s in ALL_SERVICES)
    msvc += '<a href="/locations/">Service Areas</a>'
    return '''<header class="site"><div class="wrap header-in">
<a class="logo" href="/" aria-label="%(name)s home">%(logo)s</a>
<nav class="main" aria-label="Main navigation"><ul>
<li class="has-dd"><a class="top" href="/aircon-ledge-netting/" aria-haspopup="true" aria-expanded="false">Bird / Ledge Netting <svg class="caret" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M5 9l7 7 7-7"/></svg></a>
<ul class="dropdown"><li><a href="/aircon-ledge-netting/">Bird / Ledge Netting</a></li>
<li><a class="areas" href="/aircon-ledge-netting/locations/">Service Areas</a></li></ul></li>
<li><a class="top" href="/ledge-netting-gallery/">Gallery</a></li>
<li class="has-dd"><a class="top" href="/services/" aria-haspopup="true" aria-expanded="false">Services <svg class="caret" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M5 9l7 7 7-7"/></svg></a>
<ul class="dropdown">%(svc)s</ul></li>
<li><a class="top" href="/rates/">Rates</a></li>
<li><a class="top" href="/blogs/">Blogs</a></li>
<li><a class="top" href="/testimonials/">Reviews</a></li>
<li><a class="top" href="/contact/">Contact</a></li>
</ul></nav>
<a class="btn btn-wa book-now" href="%(wa)s">%(waicon)s Book Now</a>
<button class="burger" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-menu"><span></span><span></span><span></span></button>
</div>
<div class="mobile-menu" id="mobile-menu">
<details><summary>Bird / Ledge Netting</summary><div class="sub">
<a href="/aircon-ledge-netting/">Bird / Ledge Netting</a>
<a href="/aircon-ledge-netting/locations/">Service Areas</a></div></details>
<a href="/ledge-netting-gallery/">Gallery</a>
<details><summary>Services</summary><div class="sub">%(msvc)s</div></details>
<a href="/rates/">Rates</a><a href="/blogs/">Blogs</a>
<a href="/testimonials/">Reviews</a><a href="/contact/">Contact</a>
<a href="%(wa)s" style="color:var(--green-d)">Book Now on WhatsApp</a>
</div></header>''' % {"name": NAME, "logo": logo_img(), "svc": svc, "msvc": msvc, "wa": wa_link(), "waicon": WA_ICON_SM}

SOCIAL_ICONS = {
 "facebook": '<path d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.1-.1-2.1-.1-2.1 0-3.6 1.3-3.6 3.7V11H8.3v3h2.4v7z" fill="currentColor"/>',
 "instagram": '<rect x="4" y="4" width="16" height="16" rx="4.5" fill="none" stroke="currentColor" stroke-width="1.9"/><circle cx="12" cy="12" r="3.6" fill="none" stroke="currentColor" stroke-width="1.9"/><circle cx="17" cy="7" r="1.3" fill="currentColor"/>',
 "tiktok": '<path d="M16.6 3c.4 2.2 1.8 3.7 4 4v3c-1.5 0-2.9-.5-4-1.3v6.5a5.9 5.9 0 1 1-5.9-5.9c.3 0 .7 0 1 .1v3.1a2.8 2.8 0 1 0 1.9 2.7V3z" fill="currentColor"/>',
}
def social_html():
    out = '<div class="socials">'
    for k, label in [("facebook","Facebook"),("tiktok","TikTok")]:
        v = CFG.get("social",{}).get(k,"")
        svg = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % SOCIAL_ICONS[k]
        if not is_todo(v) and str(v).startswith("http"):
            out += '<a class="social-ic" href="%s" rel="noopener" aria-label="%s on %s">%s</a>' % (esc(v), NAME, label, svg)
        else:
            out += ('<span class="social-ic is-placeholder" role="img" '
                    'aria-label="%s (link coming soon)" title="%s — link coming soon">%s</span>') % (label, label, svg)
    out += ('<a class="social-ic" href="%s" rel="noopener" aria-label="Chat with %s on WhatsApp">'
            '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">%s</svg></a>') % (
            wa_link(), NAME, WA_ICON[WA_ICON.find(">")+1:-6])
    return out + "</div>"

def footer_html():
    addr = CFG.get("address","")
    addr_html = esc(addr) if not is_todo(addr) else "Singapore<br>Islandwide service"
    hours = CFG.get("opening_hours","")
    hours_html = ("".join("<br>" + esc(part.strip()) for part in hours.split("·"))) if not is_todo(hours) else ""
    legal = CFG.get("legal_name",""); uen = CFG.get("uen","")
    # Structure ready for legal name + registration no.; nothing invented in public.
    legal_html = esc(legal) if not is_todo(legal) else NAME
    if not is_todo(uen): legal_html += "<br>Reg. No. " + esc(uen)
    phone_html = ('<li><a href="%s">Call %s</a></li>' % (tel_link(), esc(PHONE))) if PHONE_OK else ""
    return '''<footer class="site"><div class="wrap"><div class="cols">
<div><a class="logo logo-plate" href="/" aria-label="%(name)s home">%(logo)s</a>
<p class="foot-legal">%(legal)s</p>
<p>Aircon servicing, repairs, installation and aircon ledge bird netting across Singapore.</p></div>
<div><h2 class="foot-h">Address</h2><p>%(addr)s%(hours)s</p></div>
<div><h2 class="foot-h">Contact</h2><ul>
<li><a href="%(wa)s">WhatsApp us</a></li>%(phone)s
<li><a href="mailto:%(email)s">%(email)s</a></li></ul>%(social)s</div>
<div><h2 class="foot-h">Quick Links</h2><ul class="quick">
<li><a href="/aircon-ledge-netting/">Bird / Ledge Netting</a></li>
<li><a href="/ledge-netting-gallery/">Gallery</a></li>
<li><a href="/services/">Services</a></li>
<li><a href="/rates/">Rates</a></li>
<li><a href="/blogs/">Blogs</a></li>
<li><a href="/testimonials/">Reviews</a></li>
<li><a href="/contact/">Contact</a></li>
<li><a href="/locations/">Service Areas</a></li>
<li><a href="/privacy-policy/">Privacy Policy</a></li>
<li><a href="/et-policy/">Deposit &amp; Cancellation Policy</a></li>
<li><a href="/warranty/">Service Warranty Terms</a></li></ul></div>
</div><div class="bottom"><span>© 2026 %(name)s. All rights reserved.</span>
<span>Aircon servicing &amp; ledge netting in Singapore</span></div></div></footer>
<a class="wa-float" href="%(wa)s" aria-label="Chat with us on WhatsApp"><span style="color:#fff;display:grid;place-items:center">%(waicon)s</span></a>
<script src="/assets/app.js?v=13" defer></script>''' % {
  "name": NAME, "logo": logo_img("logo-img foot-logo"), "legal": legal_html, "addr": addr_html,
  "hours": hours_html, "phone": phone_html, "email": EMAIL, "social": social_html(),
  "wa": wa_link(), "waicon": WA_ICON_BIG}

def _external_links(html_text):
    """External links open in a new tab with noopener (WhatsApp, socials, sources)."""
    def fix(m):
        tag = m.group(0)
        if 'target=' not in tag:
            tag = tag.replace('<a ', '<a target="_blank" ', 1)
        if 'rel=' not in tag:
            tag = tag.replace('<a ', '<a rel="noopener noreferrer" ', 1)
        elif 'noopener' not in tag:
            tag = re.sub(r'rel="([^"]*)"', r'rel="\1 noopener noreferrer"', tag, count=1)
        return tag
    return re.sub(r'<a [^>]*href="https?://[^"]*"[^>]*>', fix, html_text)

def layout(url, title, desc, body, schema_extra="", noindex=False, og_type="website", published=None):
    canonical = "https://%s%s" % (DOMAIN, url)
    addr_m = re.match(r"(.+?),\s*Singapore\s+(\d{6})\s*$", CFG.get("address", ""))
    if addr_m:
        address = {"@type": "PostalAddress", "streetAddress": addr_m.group(1),
                   "addressLocality": "Singapore", "postalCode": addr_m.group(2),
                   "addressCountry": "SG"}
    else:
        address = {"@type": "PostalAddress", "streetAddress": CFG.get("address", ""),
                   "addressLocality": "Singapore", "addressCountry": "SG"}
    schema = {"@context": "https://schema.org", "@type": "LocalBusiness",
      "@id": "https://%s/#business" % DOMAIN, "name": NAME,
      "legalName": CFG.get("legal_name", NAME),
      "url": "https://%s/" % DOMAIN, "email": EMAIL,
      "logo": "https://%s/assets/logo.png" % DOMAIN,
      "image": "https://%s/assets/og-image.png" % DOMAIN,
      "priceRange": "$$",
      "areaServed": {"@type": "Country", "name": "Singapore"},
      "address": address,
      "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "name": "Customer Care",
         "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
         "opens": "00:00", "closes": "23:59"},
        {"@type": "OpeningHoursSpecification", "name": "Servicing & Repair",
         "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
         "opens": "09:00", "closes": "18:00"},
        {"@type": "OpeningHoursSpecification", "name": "Installation",
         "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
         "opens": "09:00", "closes": "18:00"},
        {"@type": "OpeningHoursSpecification", "name": "Installation",
         "dayOfWeek": ["Saturday"], "opens": "09:00", "closes": "13:00"}],
      "description": "Aircon servicing, chemical wash, repairs and aircon ledge bird netting in Singapore."}
    if WA_OK: schema["telephone"] = "+" + WA_NUM.strip()
    same_as = [v for v in CFG.get("social", {}).values()
               if not is_todo(v) and str(v).startswith("http")]
    if same_as: schema["sameAs"] = same_as
    preload = ('\n<link rel="preload" as="image" href="/assets/images/hero-family-desktop.webp" media="(min-width:681px)">'
               '\n<link rel="preload" as="image" href="/assets/images/hero-family-mobile.webp" media="(max-width:680px)">'
               if url == "/" else "")
    robots = '\n<meta name="robots" content="noindex, follow">' if noindex else ""
    canon = "" if noindex else '\n<link rel="canonical" href="%s">' % canonical
    article_meta = ""
    if og_type == "article" and published:
        article_meta = ('\n<meta property="article:published_time" content="%s">'
                        '\n<meta property="article:modified_time" content="%s">') % (published, published)
    page = '''<!DOCTYPE html>
<html lang="en-SG"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">%s%s
<meta name="theme-color" content="#0a6dbe">
<meta property="og:type" content="%s">
<meta property="og:locale" content="en_SG">
<meta property="og:site_name" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:image" content="https://%s/assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="%s — aircon servicing and ledge netting in Singapore">%s
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.png" type="image/png" sizes="256x256">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v=13">%s
<script>document.documentElement.classList.add('js');</script>
<script type="application/ld+json">%s</script>%s
</head><body>
<a class="skip-link" href="#main">Skip to content</a>
%s
<main id="main" tabindex="-1">%s</main>
%s
</body></html>''' % (esc(title), esc(desc), robots, canon, og_type, NAME, esc(title), esc(desc),
  canonical, DOMAIN, NAME, article_meta, preload, json.dumps(schema), schema_extra,
  nav_html(), body, footer_html())
    return _external_links(page)

def write_page(url, title, desc, body, schema_extra="", noindex=False,
               og_type="website", published=None, lastmod=None):
    PAGES.append((url, lastmod or BUILD_DATE))
    if _PAGE_FAQS:
        faq_schema = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question",
                          "name": f["q"].replace("{ledge_wash}", LEDGE_WASH),
                          "acceptedAnswer": {"@type": "Answer",
                            "text": f["a"].replace("{ledge_wash}", LEDGE_WASH)}}
                         for f in _PAGE_FAQS]}
        schema_extra += '<script type="application/ld+json">%s</script>' % json.dumps(faq_schema)
        del _PAGE_FAQS[:]
    if url == "/":
        path = os.path.join(DIST, "index.html")
    elif url.endswith(".html"):
        path = os.path.join(DIST, url.strip("/"))
    else:
        path = os.path.join(DIST, url.strip("/"), "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(layout(url, title, desc, body, schema_extra, noindex, og_type, published))

def page_head(title, sub="", back=None):
    b = '<p class="back-link"><a href="%s">← %s</a></p>' % (back[0], esc(back[1])) if back else ""
    s = "<p class=\"page-sub\">%s</p>" % esc(sub) if sub else ""
    return '<div class="page-head"><div class="wrap">%s<h1>%s</h1>%s</div></div>' % (b, esc(title), s)

def faq_html(faqs, heading="Frequently Asked Questions"):
    _PAGE_FAQS.extend(faqs)
    items = ""
    for i, f in enumerate(faqs):
        items += '<details%s><summary>%s</summary><div class="a"><p>%s</p></div></details>' % (
            " open" if i == 0 else "", esc(f["q"]), esc(f["a"]))
    return '''<section class="faq-section"><div class="wrap"><div class="faq-wrap">
<h2 class="center">%s</h2><div class="faq">%s</div></div></div></section>''' % (esc(heading), items)

def cta_band(title="Ready to Book?",
             text="Message us on WhatsApp with your aircon type, number of units and preferred timing, and we will confirm the price and slot with you."):
    return '''<section class="cta-band"><div class="wrap"><h2>%s</h2><p>%s</p>
<div class="cta-row center"><a class="btn btn-wa" href="%s">%s Get a Quote on WhatsApp</a>
<a class="btn btn-outline-w" href="/rates/">View Rates</a></div></div></section>''' % (
        esc(title), esc(text), wa_link(), WA_ICON)

def price_line(s):
    if s["slug"] == "aircon-ledge-netting":
        return "from $%s · ledge wash included" % PR["netting_hdpe_from"]
    if s["slug"] == "aircon-compressor-wash-singapore":
        return "$%s/unit · $%s add-on" % (PR["other"]["compressor_wash_per_unit"],
                                          PR["condenser_wash_addon"]["addon_price"])
    if s["slug"] == "ledge-wash":
        return "%s/unit" % LEDGE_WASH
    fp = s["from_price"]
    if fp.startswith("$"):
        fp = "from " + fp
    return esc(fp)

def service_card(s, show_price=True):
    price = '<p class="price">%s</p>' % price_line(s) if show_price else ""
    return '''<article class="card icon-card"><div class="ic">%s</div><h3>%s</h3>
%s<p>%s</p><a class="more" href="%s">Learn More →</a></article>''' % (
        icon(SERVICE_ICON.get(s["slug"], "snow"), 44), esc(s["name"]), price,
        esc(s["short"]), service_href(s))

def post_card(a, with_image=False, image=None):
    if with_image:
        return '''<article class="post-card" data-cat="%s"><a class="thumb" href="/post/%s/">%s</a>
<div class="body"><span class="cat-text">%s</span><div class="meta">%s</div><h3><a href="/post/%s/">%s</a></h3>
<p>%s</p><a class="more" href="/post/%s/">Read More →</a></div></article>''' % (
            esc(a["category"]), a["slug"], img(image or article_image(a), card=True), esc(a["category"]),
            fmt_date(a["date"]), a["slug"], esc(a["title"]), esc(a["excerpt"]), a["slug"])
    return '''<article class="post-card text-card" data-cat="%s"><div class="body">
<span class="cat-text">%s</span><h3><a href="/post/%s/">%s</a></h3>
<div class="meta">%s · %s min read</div><p>%s</p>
<a class="more" href="/post/%s/">Read More →</a></div></article>''' % (
        esc(a["category"]), esc(a["category"]), a["slug"], esc(a["title"]),
        fmt_date(a["date"]), a["read_minutes"], esc(a["excerpt"]), a["slug"])

def unit_table(rows, price_head="Price", label_head="Unit(s)"):
    """Vertical two-column table: label | price, plus 7+ quote row handled by caller rows."""
    trs = "".join('<tr><td>%s</td><td class="num">%s</td></tr>' % (esc(a), b) for a, b in rows)
    return ('<div class="table-scroll narrow"><table><tr><th>%s</th>'
            '<th class="num">%s</th></tr>%s</table></div>' % (esc(label_head), esc(price_head), trs))

def units_rows(vals, quote_from=None):
    rows = [("%d Unit%s" % (i + 1, "s" if i else ""), "$%s" % v) for i, v in enumerate(vals)]
    if quote_from:
        rows.append(("%d or more" % quote_from,
                     '<a href="%s">WhatsApp for quote</a>' % wa_link()))
    return rows

WARRANTY_SCOPE = {
 "aircon-general-servicing-singapore": "water leaking caused by insufficient cleaning",
 "aircon-chemical-wash-singapore": "water leaking caused by insufficient cleaning",
 "aircon-chemical-overhaul-singapore": "water leaking caused by insufficient cleaning",
 "aircon-steam-boost-chemical-treatment-singapore": "water leaking caused by insufficient cleaning",
 "aircon-gas-top-up-singapore": "the top-up workmanship (an underlying leak is covered only if we repair it)",
 "aircon-compressor-wash-singapore": "the condenser wash workmanship",
 "aircon-installation-singapore": "our installation workmanship",
 "aircon-pressure-test-singapore": "the test findings and any repair we carry out from them",
 "aircon-troubleshooting-repair-singapore": "the repair work, with the exact period confirmed on your service report",
}
def warranty_line(text):
    # text is authored in build.py (may contain one internal link); not user input
    return '<p class="warranty-line"><b>Warranty:</b> %s</p>' % text

# ---------------- HOME ----------------
def build_home():
    featured = [EXTRA["aircon-ledge-netting"]] + SERV["services"][:3]
    cards = "".join(service_card(s) for s in featured)
    def brand_cell(b):
        slug = re.sub(r"[^a-z0-9]+", "-", b.lower()).strip("-")
        svg = lambda inner, w=40, h=40: ('<svg class="bw-svg" width="%d" height="%d" '
            'viewBox="0 0 %d %d" aria-hidden="true" focusable="false">%s</svg>' % (w, h, w, h, inner))
        if b == "LG":
            # Stylised L/G face inside the maroon ring, grey wordmark beside it.
            mark = svg('<circle cx="20" cy="20" r="17.5" fill="none" stroke="#a50034" stroke-width="2.6"/>'
                       '<path d="M28.5 13.8A8.6 8.6 0 1 0 28.5 26.2" fill="none" stroke="#a50034" stroke-width="2.5" stroke-linecap="round"/>'
                       '<path d="M19.5 12.2v15.6h8.2" fill="none" stroke="#a50034" stroke-width="2.9" stroke-linecap="square"/>'
                       '<circle cx="26.6" cy="12.6" r="2.1" fill="#a50034"/>')
            label = mark + '<span class="bw-lgt">LG</span>'
        elif b == "Mitsubishi Electric":
            mark = svg('<g fill="#e60012">'
                       '<polygon points="20,2 24.6,11.5 20,21 15.4,11.5"/>'
                       '<polygon points="3.6,29.6 9.8,29 20,21 14.3,21.4"/>'
                       '<polygon points="36.4,29.6 25.7,21.4 20,21 30.2,29"/></g>')
            label = mark + '<span class="bw-two">MITSUBISHI<small>ELECTRIC</small></span>'
        elif b == "Daikin":
            label = svg('<polygon points="4,5 20,20 4,35" fill="#0097d7"/>', 26, 40) + 'DAIKIN'
        elif b == "Samsung":
            label = svg('<ellipse cx="52" cy="20" rx="50" ry="17" fill="#1428a0"/>'
                        '<text x="52" y="25" text-anchor="middle" font-family="Inter,Arial,sans-serif" '
                        'font-size="13.5" font-weight="700" letter-spacing="2.5" fill="#fff">SAMSUNG</text>', 104, 40)
        elif b == "EuropAce":
            label = svg('<ellipse cx="54" cy="20" rx="52" ry="17" fill="none" stroke="#c8102e" stroke-width="2.2"/>'
                        '<text x="54" y="26" text-anchor="middle" font-family="Inter,Arial,sans-serif" '
                        'font-size="16" font-weight="700" font-style="italic" fill="#c8102e">EuropAce</text>', 108, 40)
        elif b == "York":
            label = svg('<rect x="2" y="6" width="28" height="28" rx="4" fill="#003da5"/>'
                        '<text x="16" y="28" text-anchor="middle" font-family="Inter,Arial,sans-serif" '
                        'font-size="19" font-weight="800" fill="#fff">Y</text>', 32, 40) + 'YORK'
        elif b == "Hitachi":
            label = svg('<circle cx="20" cy="20" r="16.5" fill="none" stroke="#e60012" stroke-width="2.6"/>'
                        '<path d="M14.5 11v18M25.5 11v18M14.5 20h11" stroke="#e60012" stroke-width="2.8" fill="none"/>') + 'HITACHI'
        elif b == "Midea":
            label = svg('<path d="M31 12a12 12 0 1 0 3 10" fill="none" stroke="#0097d7" stroke-width="3" stroke-linecap="round"/>'
                        '<circle cx="20" cy="20" r="4" fill="#0097d7"/>') + 'Midea'
        elif b == "Fujitsu":
            label = 'FUJITSU' + svg('<path d="M4 20c5-8 11-8 16 0s11 8 16 0c-5-8-11-8-16 0s-11 8-16 0z" '
                                    'fill="none" stroke="#e60012" stroke-width="2.4"/>', 40, 40)
        else:
            label = b
        return '<span class="brand-card bw-%s">%s</span>' % (slug, label)
    brand_cells = "".join(brand_cell(b) for b in CFG["brands_serviced"])
    partners = CFG.get("partners") or []
    partners_html = ""
    if partners:  # structure ready; only rendered with real partner data from config
        cells = ""
        for p in partners:
            if p.get("logo_url"):
                inner = '<img src="%s" alt="%s" loading="lazy">' % (esc(p["logo_url"]), esc(p["name"]))
            else:
                inner = esc(p["name"])
            if p.get("url"):
                cells += '<a class="partner-cell" href="%s" rel="noopener">%s</a>' % (esc(p["url"]), inner)
            else:
                cells += '<span class="partner-cell">%s</span>' % inner
        partners_html = '''<section class="partners"><div class="wrap">
<h2 class="center">Partners We Work With</h2>
<div class="brand-grid">%s</div></div></section>''' % cells
    about = "".join("<p>%s</p>" % esc(p) for p in SERV["about_paragraphs"])
    _pool = ["pigeons-balcony.webp", "tech-indoors.webp", "wall-ac-room.webp",
             "outdoor-sky.webp", "living-room.webp", "tech-gauges.webp"]
    latest = "".join(post_card(a, with_image=True, image=_pool[i % len(_pool)])
                     for i, a in enumerate(ARTICLES[:3]))
    trust = [("tag", "Transparent Pricing"), ("clock", "Same-Day Slots Subject to Availability"),
             ("home", "HDB, Condos, Landed & Commercial"), ("net", "Ledge Netting Specialists")]
    trust_html = "".join('<div class="item"><span class="ic">%s</span><b>%s</b></div>'
                         % (icon(i, 26), esc(t)) for i, t in trust)
    for _f in ("hero-family", "hero-ac", "hero-sky"):
        USED_IMAGES.add(_f + "-desktop.webp"); USED_IMAGES.add(_f + "-mobile.webp")
    slides = "".join(
        '<div class="slide s%d"><picture>'
        '<source media="(max-width:680px)" srcset="/assets/images/%s-mobile.webp">'
        '<img class="photo" src="/assets/images/%s-desktop.webp" alt="" width="1920" height="900" '
        'loading="%s" decoding="async"%s></picture></div>'
        % (i + 1, f, f, "eager" if i == 0 else "lazy",
           ' fetchpriority="high"' if i == 0 else "")
        for i, f in enumerate(["hero-family", "hero-ac", "hero-sky"]))
    body = '''<div class="hero"><div class="slides" aria-hidden="true">%(slides)s</div>
<div class="hero-shade"></div><div class="wrap"><div class="hero-in">
<h1>Cool Homes,<br>Honest Prices</h1>
<p class="hero-strip">Aircon servicing &amp; ledge netting across Singapore — from $50/unit</p>
<a class="btn btn-outline-w" href="%(wa)s">%(waicon)s Get a Quote</a>
</div></div></div>
<div class="trust"><div class="wrap"><div class="box">%(trust)s</div></div></div>
<section><div class="wrap"><h2 class="left">Our Services</h2>
<div class="grid4">%(cards)s</div></div></section>
<section class="brands"><div class="wrap">
<h2 class="center">Brands We Service</h2>
<p class="center muted brands-sub">We service all major aircon brands across Singapore.</p>
<div class="brand-grid">%(brands)s</div></div></section>
%(partners)s
<section><div class="wrap"><div class="grid2 about-grid">
<div class="collage"><div class="collage-main">%(about_img)s</div>
<div class="collage-small">%(about_img2)s</div>
<div class="stat-card"><b>32</b><small>Areas covered islandwide</small></div></div>
<div><h2 class="left">About %(name)s</h2>%(about)s
<p class="about-stats"><b>11</b> services offered · servicing from <b>$50</b> per unit</p>
<div class="cta-row"><a class="btn btn-wa" href="%(wa)s">%(waicon)s WhatsApp Us</a>
<a class="btn btn-outline-n" href="/services/">Our Services</a></div></div>
</div></div></section>
%(faq)s
%(cta)s
<section><div class="wrap"><div class="head-row"><h2 class="left">Latest Articles</h2>
<a class="view-all" href="/blogs/">View All →</a></div>
<div class="grid3">%(latest)s</div></div></section>
''' % {"name": NAME, "wa": wa_link(), "waicon": WA_ICON, "slides": slides, "trust": trust_html,
       "cards": cards, "brands": brand_cells, "partners": partners_html, "about": about,
       "about_img": img("tech-inspect.webp", card=True), "about_img2": img("family-couch.webp", card=True),
       "faq": faq_html(SERV["home_faqs"]), "cta": cta_band(), "latest": latest}
    write_page("/", "%s | Aircon Servicing & Repair in Singapore" % NAME,
      "Aircon servicing from $50/unit, chemical wash, repairs, installation and aircon ledge bird netting across Singapore. Transparent prices — book on WhatsApp.", body)

# ---------------- SERVICES ----------------
def build_services_index():
    wide = ""
    for s in ALL_SERVICES[:2]:
        wide += '''<article class="wide-card"><div class="wide-img">%s</div>
<div><h3>%s</h3><p>%s</p><a class="more" href="%s">Learn More →</a></div></article>''' % (
            img(SERVICE_IMAGES[s["slug"]], card=True), esc(s["name"]), esc(s["short"]), service_href(s))
    cards = "".join(service_card(s, show_price=False) for s in ALL_SERVICES[2:])
    body = page_head("Our Services",
      "Professional aircon servicing and ledge netting for HDB, condos, landed and commercial spaces across Singapore.")
    body += '''<section class="tight"><div class="wrap"><div class="grid2 wide-row">%s</div>
<div class="grid3">%s</div></div></section>''' % (wide, cards)
    write_page("/services/", "Aircon Services in Singapore | %s" % NAME,
      "General servicing, chemical wash and overhaul, gas top-up, installation, repairs and ledge netting. See services and starting prices.", body)

def service_rates_html(s):
    """Per-service vertical rate table(s) + warranty line, from central config."""
    w, c, o = PR["wall_mounted"], PR["cassette_ducted"], PR["other"]
    slug = s["slug"]; out = ""
    def block(title, rows, head="Price", note=""):
        return "<h3>%s</h3>%s%s" % (esc(title), unit_table(rows, head), note)
    if slug == "aircon-general-servicing-singapore":
        out += block("Wall-Mounted — One-Time", units_rows(w["general_1_time"], 7))
        out += block("Wall-Mounted — 4-Time Package", units_rows(w["general_4_time_package"], 7), "Package Price",
                     '<p class="perks">%s</p>' % esc(" · ".join(PR["package_perks"])))
        out += block("Wall-Mounted — 8-Time Package", units_rows(w["general_8_time_package"], 7), "Package Price",
                     '<p class="perks">%s · Best value</p>' % esc(" · ".join(PR["package_perks"])))
        out += ('<p class="note-line"><b>Package terms:</b> package visits cover the same '
                'number and type of units booked; package validity and visit scheduling are '
                'confirmed at booking on WhatsApp. Each package visit carries the same '
                '7-day warranty against water leaking caused by insufficient cleaning.</p>')
        out += block("Cassette & Ducted", units_rows(c["general"], 7))
    elif slug == "aircon-chemical-wash-singapore":
        out += block("Wall-Mounted", units_rows(w["chemical_wash"], 7))
    elif slug == "aircon-chemical-overhaul-singapore":
        out += block("Wall-Mounted", units_rows(w["chemical_overhaul"], 4))
        out += block("Cassette & Ducted", units_rows(c["chemical_overhaul"], 4))
        out += '<p class="note-line">Additional $%s per unit if capacity exceeds %s BTU.</p>' % (
            PR["btu_surcharge"]["amount_per_unit"], format(PR["btu_surcharge"]["threshold_btu"], ","))
    elif slug == "aircon-steam-boost-chemical-treatment-singapore":
        out += block("Wall-Mounted", units_rows(w["steam_boost"], 7))
        out += block("Cassette & Ducted", units_rows(c["steam_boost"], 7))
    elif slug == "aircon-gas-top-up-singapore":
        out += unit_table([("R22", "$%s" % o["gas_r22"]), ("R32", "$%s" % o["gas_r32"]),
                           ("R410A", "$%s" % o["gas_r410a"])], label_head="Refrigerant")
        out += ('<p class="note-line">If gas keeps dropping, a '
                '<a href="/services/aircon-pressure-test-singapore/">pressure test</a> finds the leak first.</p>')
    elif slug == "aircon-compressor-wash-singapore":
        ad = PR["condenser_wash_addon"]
        out += unit_table([("Standalone, per unit", "$%s" % o["compressor_wash_per_unit"]),
                           ("Add-on with another service, per unit",
                            "$%s <s>u.p. $%s</s>" % (ad["addon_price"], ad["usual_price"]))])
        out += '<p class="note-line">u.p. = usual price. Add-on price applies when booked with another service in the same visit.</p>'
    elif slug == "aircon-installation-singapore":
        out += unit_table([("Site survey & sizing", "Quote on WhatsApp"),
                           ("New system installation", "Quote on WhatsApp"),
                           ("Replacement of existing system", "Quote on WhatsApp")])
    elif slug == "aircon-pressure-test-singapore":
        rows = [("%d System%s" % (i + 1, "s" if i else ""), "$%s" % v)
                for i, v in enumerate(PR["pressure_test_tiers"])]
        rows.append(("5 or more systems", '<a href="%s">WhatsApp for quote</a>' % wa_link()))
        out += unit_table(rows)
    elif slug == "aircon-troubleshooting-repair-singapore":
        d = PR["diagnostic_fee"]
        out += unit_table([("Diagnostic visit", "$%s" % d["amount"]),
                           ("Diagnostic fee if repair proceeds", "Waived" if d["waived_if_repair_proceeds"] else "$%s" % d["amount"]),
                           ("Repair works", "Quoted before we start")])
    if s.get("warranty"):
        scope = WARRANTY_SCOPE.get(slug, "workmanship")
        period = s["warranty"].replace(" days", "-day").replace(" months", "-month")
        out += warranty_line("%s warranty covering %s. " % (period, scope) +
                             'See our <a href="/warranty/">warranty terms</a>.')
    return out

def build_service_detail(s):
    included = "".join("<li>%s</li>" % esc(x) for x in s["included"])
    benefits = "".join("<li>%s</li>" % esc(x) for x in s["benefits"])
    related = [x for x in ALL_SERVICES if x["slug"] != s["slug"]][:3]
    rel = "".join(service_card(x) for x in related)
    body = page_head("%s in Singapore" % s["name"], "", back=("/services/", "All Services"))
    body += '''<section class="tight"><div class="wrap">
<div class="svc-hero"><div class="ic">%(icon)s</div><div>
<h2>%(name)s</h2><p class="svc-price">%(price)s</p><p>%(intro)s</p>
<div class="cta-row"><a class="btn btn-wa" href="%(wa)s">%(waicon)s Book on WhatsApp</a>
<a class="btn btn-outline-n" href="/rates/">View All Rates</a></div></div></div>
<h2 class="left">What's Included</h2><ul class="check two-col">%(included)s</ul>
<h2 class="left">Benefits</h2><ul class="check two-col">%(benefits)s</ul>
<h2 class="left">Rates</h2>%(rates)s
</div></section>''' % {"icon": icon(SERVICE_ICON.get(s["slug"], "snow"), 54),
      "name": esc(s["name"]), "price": price_line(s), "intro": esc(s["intro"]),
      "wa": wa_link(), "waicon": WA_ICON, "included": included,
      "benefits": benefits, "rates": service_rates_html(s)}
    body += faq_html(s["faqs"], "%s — FAQs" % s["name"])
    body += '''<section><div class="wrap"><h2 class="left">Related Services</h2>
<div class="grid3">%s</div></div></section>''' % rel
    body += cta_band("Book Your %s" % s["name"])
    write_page("/services/%s/" % s["slug"], "%s | %s | %s" % (s["name"], price_line(s), NAME),
      "%s in Singapore, %s. %s" % (s["name"], price_line(s), s["short"]), body)

def lightbox_html():
    return ('<div class="lightbox" id="lightbox" role="dialog" aria-modal="true" '
            'aria-label="Image viewer"><div class="inner">'
            '<button class="close" aria-label="Close image viewer">✕</button>'
            '<div id="lightbox-body"></div><div class="cap" id="lightbox-cap"></div></div></div>')

# ---------------- NETTING + GALLERY ----------------
def group_buy_table():
    rows = [("Single ledge", "from $%s" % PR["netting_hdpe_from"], "from $%s" % PR["netting_stainless_from"])]
    for g in PR["netting_group_buy"]:
        rows.append((g["units"] + " (neighbours together)",
                     "from $%s/unit" % g["hdpe_from"], "from $%s/unit" % g["stainless_from"]))
    trs = "".join("<tr><td>%s</td><td class=\"num\">%s</td><td class=\"num\">%s</td></tr>" % (esc(a), b, c)
                  for a, b, c in rows)
    return ('<div class="table-scroll"><table><tr><th>Booking</th><th class="num">HDPE</th>'
            '<th class="num">Stainless Steel</th></tr>%s</table></div>' % trs)

def build_netting():
    n = SERV["netting"]
    problems = "".join("<li>%s</li>" % esc(x) for x in n["problems"])
    included = "".join("<li>%s</li>" % esc(x) for x in n["included"])
    steps = "".join('<li><b>%s.</b> %s</li>' % (esc(p["title"]), esc(p["text"])) for p in n["process"])
    comp_rows = ""
    for r in n.get("comparison", []):
        comp_rows += "<tr><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % (
            esc(r["label"]), esc(r["hdpe"]), esc(r["stainless"]))
    comparison = ('<div class="table-scroll"><table><tr><th></th><th>HDPE Netting</th>'
                  '<th>Stainless Steel Netting</th></tr>%s</table></div>' % comp_rows) if comp_rows else ""
    read_more_slugs = ["complete-bird-netting-guide-materials-installation",
                       "ledge-netting-guide-hdb-condo-owners", "bird-netting-cost-singapore-2026",
                       "hdb-netting-installation-steps-cost", "diy-vs-professional-netting",
                       "bird-netting-vs-bird-spikes", "neighbour-group-buy-netting-savings"]
    by_slug = {a["slug"]: a for a in ARTICLES}
    read_more = "".join('<li><a href="/post/%s/">%s</a></li>' % (s, esc(by_slug[s]["title"]))
                        for s in read_more_slugs if s in by_slug)
    where = ", ".join('<a href="/aircon-ledge-netting/locations/%s/">%s</a>' % (a["slug"], esc(a["name"]))
                      for a in AREAS[:10])
    areas = "".join('<a href="/aircon-ledge-netting/locations/%s/">%s <small>%s</small></a>'
                    % (a["slug"], esc(a["name"]), esc(a["region"])) for a in AREAS)
    body = '''<div class="full-hero">%s</div>
<section class="tight"><div class="wrap"><article class="article wide">
<h1>Bird Netting Installation in Singapore for HDB and Condo Aircon Ledges</h1>
<p class="lead">Pigeons on your aircon ledge? We fit HDPE and stainless steel bird netting so they cannot land or nest — from $%s, with the ledge wash included in every installation.</p>
<p>%s</p>
<ul class="check">
<li>HDPE netting from $%s · stainless steel from $%s</li>
<li>Ledge wash included with every netting installation (standalone ledge wash: %s per unit)</li>
<li>Neighbours booking together pay less per unit — see group-buy rates below</li>
<li>12-month workmanship warranty on netting installation</li>
<li>Quote from a photo of your ledge on WhatsApp</li></ul>
<h2>Why Netting Works When Spikes and Gel Don't</h2>
<p>Spikes and gel only cover the outer edge of a ledge, and pigeons learn to nest around them. Netting closes the whole opening, so there is nothing left to land on. It also keeps droppings off the outdoor unit, the copper pipes and the ledges below.</p>
<ul class="check">%s</ul>
<h2>Materials and Prices</h2>%s
<p>Final price depends on ledge size, access and the material you choose. Every installation includes the ledge wash, so droppings and nesting debris are cleared before the net goes up.</p>
<h3>Group-Buy Rates</h3>%s
<p>Each household pays for its own ledge; the per-unit rate drops when neighbours in the same block or estate book together.</p>
<h2>What's Included</h2><ul class="check">%s</ul>
<h2>How Installation Works</h2><ol class="steps-list">%s</ol>
<h2>Before and After</h2>
<div class="ba-pair"><figure class="lb-fig" tabindex="0" role="button" aria-label="View larger image: ledge before netting">%s<figcaption>Before — open ledge, birds can land and nest (our work)</figcaption></figure>
<figure class="lb-fig" tabindex="0" role="button" aria-label="View larger image: ledge after netting">%s<figcaption>After — netting fitted, ledge closed to birds, airflow kept (our work)</figcaption></figure></div>
<p>See more examples in our <a href="/ledge-netting-gallery/">ledge netting gallery</a>.</p>
<h2>Is Bird Netting Allowed in HDB and Condos?</h2>
<ul class="check">
<li><b>HDB:</b> rules differ between blocks, so check current HDB or Town Council guidance for your block before installation. Keep the netting within your unit's ledge boundary, avoid altering the facade, and keep any approval or guidance in writing. We can describe the proposed fitting if they ask for details.</li>
<li><b>Condo:</b> check your MCST house rules before booking — many estates allow ledge netting, and stainless steel is a common choice for a neater finish.</li>
<li><b>Landed:</b> netting can usually be fitted wherever the outdoor unit sits, subject to safe access.</li></ul>
<h2>Where We Install</h2>
<p>Islandwide, including %s. See <a href="/aircon-ledge-netting/locations/">all service areas</a>.</p>
</article></div></section>
<section class="tight"><div class="wrap"><h2 class="left">Ledge Netting Service Areas</h2>
<div class="area-grid">%s</div></div></section>
''' % (img("work-netting-prism.webp", eager=True), PR["netting_hdpe_from"], esc(n["intro"]),
       PR["netting_hdpe_from"], PR["netting_stainless_from"], LEDGE_WASH, problems,
       comparison, group_buy_table(), included, steps,
       img("work-netting-before.webp"), img("work-netting-after.webp"), where, areas)
    body += faq_html(n["faqs"], "Ledge Netting — FAQs")
    body += '''<section class="tight"><div class="wrap"><div class="faq-wrap">
<h2 class="left">Read More</h2><ul class="read-more">%s</ul></div></div></section>''' % read_more
    body += cta_band("Ready to Get Your Ledge Netted?")
    body += lightbox_html()
    write_page("/aircon-ledge-netting/", "Aircon Ledge Bird Netting Singapore | From $%s | %s" % (PR["netting_hdpe_from"], NAME),
      "HDPE and stainless steel aircon ledge netting for HDB and condo homes in Singapore, from $%s with ledge wash included." % PR["netting_hdpe_from"], body)

def build_gallery():
    pairs = [("work-netting-before.webp", "work-netting-after.webp", "our work"),
             ("pigeons-ledge.webp", "residential-unit.webp", "representative photo"),
             ("pigeon-closeup.webp", "ladder-unit.webp", "representative photo")]
    ba = ""
    for i, (b, a, label) in enumerate(pairs):
        ba += '''<div class="ba-pair"><figure class="lb-fig" tabindex="0" role="button" aria-label="View larger image: before, %s"><div class="art">%s</div>
<figcaption>Before — %s</figcaption></figure>
<figure class="lb-fig" tabindex="0" role="button" aria-label="View larger image: after, %s"><div class="art">%s</div>
<figcaption>After — %s</figcaption></figure></div>''' % (label, img(b), label, label, img(a), label)
    shots = [("work-netting-after.webp","Our work — ledge netting fitted"),
             ("work-netting-prism.webp","Our work — netting across a full ledge"),
             ("work-ledge-wash.webp","Our work — ledge wash in progress"),
             ("work-ledge-before-wash.webp","Our work — droppings cleared from a dirty ledge"),
             ("work-ledge-pipes.webp","Our work — ledge cleaned around pipes and trunking"),
             ("work-netting-before.webp","Our work — ledge before netting"),
             ("pigeons-balcony.webp","Representative photo"),
             ("outdoor-sky.webp","Representative photo"),
             ("tech-inspect.webp","Representative photo"),
             ("pigeon-closeup.webp","Representative photo"),
             ("residential-unit.webp","Representative photo"),
             ("ladder-unit.webp","Representative photo")]
    figs = "".join('<figure class="lb-fig" tabindex="0" role="button" '
                   'aria-label="View larger image: %s"><div class="art">%s</div>'
                   '<figcaption>%s</figcaption></figure>' % (esc(cap), img(f), esc(cap)) for f, cap in shots)
    without = [
      ("pigeons-ledge.webp", "Droppings build up around the outdoor unit"),
      ("pigeon-closeup.webp", "Birds return to the same roosting spot daily"),
      ("brick-building.webp", "Staining spreads down the building facade"),
      ("old-house-units.webp", "Debris collects around condensers and pipes"),
      ("pigeons-balcony.webp", "Nesting material blocks drainage points"),
      ("pigeons-roof.webp", "Noise and odour drift into the home"),
    ]
    wfigs = "".join('<figure class="lb-fig" tabindex="0" role="button" '
                    'aria-label="View larger image: %s"><div class="art">%s</div>'
                    '<figcaption>%s</figcaption></figure>' % (esc(c), img(f), esc(c)) for f, c in without)
    body = page_head("Ledge Netting Gallery",
      "Aircon ledges, outdoor units and the pigeon problem netting solves. Send us a photo of your ledge on WhatsApp for a quote.")
    body += '''<section class="tight"><div class="wrap">
<h2 class="left">Before &amp; After</h2>
<p class="muted">How a ledge changes once netting is fitted. The first pair and the photos marked &ldquo;our work&rdquo; are from completed jobs; the rest are representative stock photos.</p>
%s
<ul class="check two-col">
<li>Birds can no longer land or nest on the ledge</li>
<li>Droppings and debris stay off the outdoor unit</li>
<li>Airflow to the condenser is maintained</li>
<li>Ledge wash included with every installation</li></ul>
</div></section>''' % ba
    body += cta_band("Want Your Ledge Protected?")
    body += '''<section class="tight"><div class="wrap">
<h2 class="left">Ledges &amp; Outdoor Units</h2>
<div class="gallery">%s</div>
<h2 class="left" style="margin-top:56px">What Happens Without Netting</h2>
<div class="gallery">%s</div>
<div class="note" style="margin-top:28px">Photos marked &ldquo;our work&rdquo; show completed jobs. The remaining photos are representative stock photos illustrating typical ledges and conditions.</div>
</div></section>''' % (figs, wfigs)
    body += cta_band("Want Your Ledge Protected?")
    body += lightbox_html()
    write_page("/ledge-netting-gallery/", "Aircon Ledge Netting Gallery | %s" % NAME,
      "See examples of aircon ledges, outdoor units and bird netting for HDB and condo homes in Singapore.", body)

# ---------------- RATES ----------------
def rates_section(title, intro, tables_html, warranty=None):
    w = warranty_line(warranty) if warranty else ""
    i = "<p>%s</p>" % esc(intro) if intro else ""
    return '<div class="rates-block"><h3>%s</h3>%s%s%s</div>' % (esc(title), i, tables_html, w)

def build_rates():
    w, c, o = PR["wall_mounted"], PR["cassette_ducted"], PR["other"]
    ad = PR["condenser_wash_addon"]
    body = page_head("Aircon Servicing Rates 2026",
      "Transparent, upfront pricing in Singapore dollars — no hidden fees. The total for your job is confirmed before work starts.")
    body += '''<section class="tight"><div class="wrap">
<div class="rates-banner" id="ledge-wash"><div>
<h2>Aircon Ledge Wash — %s/unit</h2>
<p>Standalone ledge washing at %s per unit. Book ledge netting and the ledge wash is included in the installation.</p>
<p class="addon-line">Add-on: Outdoor Condenser Chemical Wash <b>$%s</b> per unit <s>u.p. $%s</s> (u.p. = usual price)</p>
<p class="warranty-line"><b>Warranty:</b> 7-day warranty covering the ledge wash workmanship. See our <a href="/warranty/">warranty terms</a>.</p>
</div><div class="rates-banner-img">%s</div></div>
<div class="note"><b>Pricing notes:</b> Prices shown are in SGD; your final quote is confirmed on WhatsApp before work begins. If transport, parking, tax or any other charge applies to your job, it will be stated in that confirmed quote — nothing is added afterwards without your approval. The only published surcharge is the BTU surcharge on chemical overhaul for units above 17,000 BTU, shown with those tables below.</div>
<h2 class="left">Wall-Mounted Aircon Servicing</h2>
%s%s%s
<p class="note-line"><b>Package terms:</b> package visits cover the same number and type of units booked; package validity and visit scheduling are confirmed at booking on WhatsApp. Free troubleshooting during the package period covers diagnosis of faults on the packaged units; parts and repair work are quoted before we start.</p>
%s%s%s
<h2 class="left">Cassette &amp; Ducted Aircon Servicing</h2>
%s%s%s
<h2 class="left">Gas Top-Up &amp; Pressure Test</h2>
<div class="grid2 rates-duo"><div><h3>Gas Top-Up</h3>%s
<p class="warranty-line"><b>Warranty:</b> 7-day warranty covering the top-up workmanship; an underlying leak is covered only if we repair it.</p></div>
<div><h3>Pressure Test</h3>%s
<p class="warranty-line"><b>Warranty:</b> 7-day warranty covering the test findings and any repair we carry out from them.</p></div></div>
<h2 class="left">Bird / Ledge Netting</h2>
%s
<p class="note-line">Ledge wash is included with every netting installation. Standalone ledge wash: %s per unit.</p>
<p class="warranty-line"><b>Warranty:</b> 12-month workmanship warranty on netting installation. See our <a href="/warranty/">warranty terms</a>.</p>
<h2 class="left">Other Services</h2>
%s
<p class="warranty-line"><b>Warranty:</b> Outdoor condenser chemical wash — 7-day warranty covering the wash workmanship. Aircon installation — 12-month warranty covering our installation workmanship. Troubleshooting &amp; repair — 7–30-day warranty depending on repair scope, confirmed on your service report. See our <a href="/warranty/">warranty terms</a>.</p>
<div class="note" style="margin-top:28px"><b>Good to know:</b> prices are starting points for standard jobs. If your unit needs parts or extra work, we explain the options and cost first, and only proceed with your approval. Same-day slots are subject to availability; servicing runs Mon–Sat and installation Mon–Fri plus Sat mornings, so same-day job slots are not available on Sundays (customer care still replies daily).</div>
</div></section>''' % (
      LEDGE_WASH, LEDGE_WASH, ad["addon_price"], ad["usual_price"], img("work-ledge-wash.webp"),
      rates_section("General Servicing", "", unit_table(units_rows(w["general_1_time"], 7)),
                    "7-day warranty covering water leaking caused by insufficient cleaning."),
      rates_section("General Servicing — 4-Time Package", "",
                    unit_table(units_rows(w["general_4_time_package"], 7), "Package Price") +
                    '<p class="perks">%s</p>' % esc(" · ".join(PR["package_perks"])),
                    "Each package visit: 7-day warranty covering water leaking caused by insufficient cleaning."),
      rates_section("General Servicing — 8-Time Package", "",
                    unit_table(units_rows(w["general_8_time_package"], 7), "Package Price") +
                    '<p class="perks">%s · Best value</p>' % esc(" · ".join(PR["package_perks"])),
                    "Each package visit: 7-day warranty covering water leaking caused by insufficient cleaning."),
      rates_section("Chemical Wash",
                    "A thorough clean of the coil, blower and drainage to remove dirt, mould and odour.",
                    unit_table(units_rows(w["chemical_wash"], 7)),
                    "7-day warranty covering water leaking caused by insufficient cleaning."),
      rates_section("Steam-Boost Chemical Treatment",
                    "High-temperature steam with coil cleanser, targeting biofilm and mould standard cleaning misses.",
                    unit_table(units_rows(w["steam_boost"], 7)),
                    "90-day warranty covering water leaking caused by insufficient cleaning."),
      rates_section("Chemical Overhaul",
                    "Full strip-down deep clean for heavily soiled units — fan coil, blower and drainage fully cleaned and reassembled.",
                    unit_table(units_rows(w["chemical_overhaul"], 4)) +
                    '<p class="note-line">Additional $%s per unit if capacity exceeds %s BTU.</p>' % (
                        PR["btu_surcharge"]["amount_per_unit"],
                        format(PR["btu_surcharge"]["threshold_btu"], ",")),
                    "90-day warranty covering water leaking caused by insufficient cleaning."),
      rates_section("General Servicing", "", unit_table(units_rows(c["general"], 7)),
                    "7-day warranty covering water leaking caused by insufficient cleaning."),
      rates_section("Steam-Boost Chemical Treatment", "", unit_table(units_rows(c["steam_boost"], 7)),
                    "90-day warranty covering water leaking caused by insufficient cleaning."),
      rates_section("Chemical Overhaul",
                    "Additional $%s per unit if capacity exceeds %s BTU (chemical overhaul only)." % (
                        PR["btu_surcharge"]["amount_per_unit"],
                        format(PR["btu_surcharge"]["threshold_btu"], ",")),
                    unit_table(units_rows(c["chemical_overhaul"], 4)),
                    "90-day warranty covering water leaking caused by insufficient cleaning."),
      unit_table([("R22", "$%s" % o["gas_r22"]), ("R32", "$%s" % o["gas_r32"]),
                  ("R410A", "$%s" % o["gas_r410a"])], label_head="Refrigerant"),
      unit_table([("%d System%s" % (i + 1, "s" if i else ""), "$%s" % v)
                  for i, v in enumerate(PR["pressure_test_tiers"])] +
                 [("5 or more systems", '<a href="%s">WhatsApp for quote</a>' % wa_link())]),
      group_buy_table(), LEDGE_WASH,
      unit_table([("Outdoor Condenser Chemical Wash", "$%s/unit" % o["compressor_wash_per_unit"]),
                  ("Condenser wash add-on (with another service)",
                   "$%s/unit <s>u.p. $%s</s>" % (ad["addon_price"], ad["usual_price"])),
                  ("Aircon Installation", "Quote on WhatsApp"),
                  ("Troubleshooting & Repair",
                   "Diagnostic $%s, waived if repair proceeds" % PR["diagnostic_fee"]["amount"])]))
    write_page("/rates/", "Aircon Servicing Rates Singapore 2026 | %s" % NAME,
      "General servicing from $50/unit, chemical wash from $60, overhaul from $120, packages, ledge wash %s and netting from $480. Full published price tables." % LEDGE_WASH, body)

# ---------------- REVIEWS / CONTACT / POLICIES / 404 ----------------
def build_reviews():
    reviews = CFG.get("reviews", [])
    summary = CFG.get("google_rating_summary", "")
    if reviews:
        cards = ""
        for r in reviews:
            stars = "★" * int(r.get("rating", 5)) + "☆" * (5 - int(r.get("rating", 5)))
            cards += '''<article class="card review-card"><div class="stars">%s</div>
<p>%s</p><b>%s</b><small>%s%s</small></article>''' % (
                stars, esc(r["text"]), esc(r["name"]),
                (" · " + esc(r["area"])) if r.get("area") else "",
                (" · via " + esc(r["source"])) if r.get("source") else "")
        inner = ""
        if not is_todo(summary):
            inner += '<div class="rating-summary"><b>%s</b></div>' % esc(summary)
        inner += '<div class="grid3">%s</div>' % cards
    else:
        # Structure ready (rating summary + review cards are config-driven);
        # stays empty until real reviews are added to site-config.json.
        inner = '''<div class="empty-state"><h3>Customer Reviews Coming Soon</h3>
<p>We are collecting reviews from our first customers. Verified reviews will be published here exactly as customers wrote them — we do not post made-up testimonials.</p>
<p>Used our service recently? We would love to hear how we did — message us on WhatsApp or email <a href="mailto:%s">%s</a>.</p></div>''' % (EMAIL, EMAIL)
    subtitle = ("What Singapore homeowners say about our aircon servicing and ledge netting work."
                if reviews else
                "Verified customer reviews will appear here as we collect them from our first customers.")
    body = page_head("Customer Reviews", subtitle)
    body += '<section class="tight"><div class="wrap">%s</div></section>' % inner
    body += cta_band("Experience It Yourself")
    write_page("/testimonials/", "Customer Reviews | %s" % NAME,
      "Verified customer reviews for %s aircon servicing and ledge netting in Singapore." % NAME, body)

def build_contact():
    addr = CFG.get("address", ""); hours = CFG.get("opening_hours", "")
    map_url = CFG.get("google_map_embed_url", "")
    phone_html = esc(PHONE) if PHONE_OK else "Message us on WhatsApp"
    addr_html = esc(addr) if not is_todo(addr) else "Singapore (islandwide service)"
    if not is_todo(hours):
        rows = ""
        for part in hours.split("·"):
            part = part.strip()
            if ":" in part:
                k, v = part.split(":", 1)
                rows += "<tr><td><b>%s</b></td><td>%s</td></tr>" % (esc(k.strip()), esc(v.strip()))
            else:
                rows += "<tr><td colspan=\"2\">%s</td></tr>" % esc(part)
        hours_html = '<table class="hours-table">%s</table>' % rows
    else:
        hours_html = "Message us any time — we reply during operating hours"
    if not is_todo(map_url):
        map_html = '<div class="map-ph" style="padding:0"><iframe src="%s" loading="lazy" title="Map to %s"></iframe></div>' % (esc(map_url), NAME)
    else:
        map_html = '<div class="map-ph"><div><h3>Service Coverage: Islandwide</h3><p>We cover HDB, condo, landed and commercial properties across Singapore.<br>See our <a href="/locations/">service areas</a> for your neighbourhood.</p></div></div>'
    call_btn = ('<a class="btn btn-outline-n" href="%s">Call %s</a>' % (tel_link(), esc(PHONE))) if PHONE_OK else ""
    body = page_head("Contact Us",
      "The fastest way to reach us is WhatsApp — send your aircon type, number of units and preferred timing, and we will confirm price and slot.")
    body += '''<section class="tight"><div class="wrap"><div class="grid2 contact-grid">
<div>
<div class="contact-card contact-logo-card" style="margin-bottom:18px">%(logo)s</div>
<div class="contact-card" style="margin-bottom:18px"><h3>WhatsApp</h3>
<p>%(phone)s</p><div class="cta-row"><a class="btn btn-wa" href="%(wa)s">%(waicon)s Chat on WhatsApp</a>%(call)s</div></div>
<div class="contact-card" style="margin-bottom:18px"><h3>Email</h3>
<p><a href="mailto:%(email)s">%(email)s</a></p></div>
<div class="contact-card" style="margin-bottom:18px"><h3>Address &amp; Hours</h3>
<p>%(addr)s</p>%(hours)s</div>
<div class="contact-card"><h3>Follow Us</h3>
<p>Find us on social media for aircon tips and updates.</p>%(social)s</div>
</div>
<div>%(map)s</div>
</div></div></section>''' % {"phone": phone_html, "wa": wa_link(), "waicon": WA_ICON, "logo": logo_img("logo-img contact-logo"),
      "call": call_btn, "email": EMAIL, "addr": addr_html, "hours": hours_html,
      "map": map_html, "social": social_html()}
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
    body = page_head(p["title"], "Last updated: December 2026. Questions about this policy? Email %s." % EMAIL)
    body += '<section class="tight"><div class="wrap"><div class="article">%s</div></div></section>' % secs
    write_page(url, "%s | %s" % (p["title"], NAME), desc, body)

def build_404():
    body = '''<section><div class="wrap" style="text-align:center;padding:40px 0">
<h1>Page Not Found</h1>
<p class="lead">The page you are looking for may have moved. Try our services, rates or blog instead.</p>
<div class="cta-row center notfound-btns"><a class="btn btn-navy" href="/">Back to Home</a>
<a class="btn btn-wa" href="%s">%s WhatsApp Us</a></div></div></section>''' % (wa_link(), WA_ICON)
    write_page("/404.html", "Page Not Found | %s" % NAME, "The page you requested could not be found.", body, noindex=True)

# ---------------- LOCATIONS ----------------
def area_grid(prefix, areas=None):
    return "".join('<a href="%s%s/">%s <small>%s</small></a>' % (prefix, a["slug"], esc(a["name"]), esc(a["region"]))
                   for a in (areas if areas is not None else AREAS))

def region_groups(prefix):
    out = ""
    for region in REGION_ORDER:
        group = [a for a in AREAS if a["region"] == region]
        if group:
            out += '<h2 class="left region-head">%s</h2><div class="area-grid">%s</div>' % (
                esc(region), area_grid(prefix, group))
    return out

def why_choose_html(area_name):
    items = [("tag", "Published Prices", "Rates are listed upfront and confirmed before we start."),
             ("clock", "Flexible Slots", "Same-day appointments subject to availability in %s." % area_name),
             ("shield", "Warranty Cover", 'Every job carries the warranty period and scope stated in our <a href="/warranty/">warranty terms</a>.')]
    return '<div class="grid3">%s</div>' % "".join(
        '<article class="card icon-card"><div class="ic">%s</div><h3>%s</h3><p>%s</p></article>'
        % (icon(i, 40), esc(t), x) for i, t, x in items)

def location_common(a, netting=False):
    """Sub-areas, areas covered, MRT, services, why-choose-us, other areas."""
    prefix = "/aircon-ledge-netting/locations/" if netting else "/locations/"
    subs = "".join('<div class="sub-card">%s<b>%s</b></div>' % (icon("pin", 24), esc(s))
                   for s in a.get("sub_areas", []))
    mrt = "".join('<li>%s</li>' % esc(m) for m in a.get("mrt", []))
    covered = ", ".join(esc(s) for s in a.get("sub_areas", []))
    featured = [EXTRA["aircon-ledge-netting"]] + SERV["services"][:2] if netting else \
               SERV["services"][:3]
    svc_cards = "".join(service_card(s) for s in featured)
    others = [x for x in AREAS if x["slug"] != a["slug"]]
    return '''<h2 class="left">Areas We Cover in %(area)s</h2>
<div class="grid4 sub-grid">%(subs)s</div>
<p>Our team covers %(covered)s and the rest of %(area)s, for HDB flats, condominiums, landed homes and commercial units.</p>
<h2 class="left">Nearest MRT Stations</h2>
<div class="mrt-box"><span class="ic">%(train)s</span><ul>%(mrt)s</ul></div>
<h2 class="left">Our Services</h2><div class="grid3">%(svc)s</div>
<p><a class="more" href="/services/">See all 11 services →</a></p>
<h2 class="left">Why Choose %(name)s</h2>%(why)s
<h2 class="left">Other Areas We Serve</h2>
<div class="area-grid">%(others)s</div>''' % {
      "area": esc(a["name"]), "subs": subs, "covered": covered, "train": icon("train", 30),
      "mrt": mrt, "svc": svc_cards, "name": NAME, "why": why_choose_html(a["name"]),
      "others": area_grid(prefix, others)}

def build_locations():
    body = page_head("Aircon Service Areas",
      "We provide aircon servicing, repairs, installation and ledge netting across 32 towns and estates islandwide. Choose your area for local details and prices.")
    body += '<section class="tight"><div class="wrap">%s</div></section>' % region_groups("/locations/")
    body += cta_band("Don't See Your Area?")
    write_page("/locations/", "Aircon Service Areas in Singapore | %s" % NAME,
      "Aircon servicing and repairs across 32 Singapore neighbourhoods, from Woodlands to Tampines and Jurong to Pasir Ris.", body)

    body = page_head("Ledge Netting Service Areas",
      "Bird-proof aircon ledge netting for HDB and condo homes across Singapore. Choose your area for local details.")
    body += '<section class="tight"><div class="wrap">%s</div></section>' % region_groups("/aircon-ledge-netting/locations/")
    body += cta_band("Protect Your Ledge")
    write_page("/aircon-ledge-netting/locations/", "Ledge Netting Service Areas | %s" % NAME,
      "Aircon ledge bird netting installation across 32 Singapore neighbourhoods, HDPE from $480.", body)

    call_btn = ('<a class="btn btn-outline-n" href="%s">Call %s</a>' % (tel_link(), esc(PHONE))) if PHONE_OK \
               else '<a class="btn btn-outline-n" href="/rates/">View Rates</a>'
    for a in AREAS:
        faqs = [{"q": f["q"].replace("{area}", a["name"]), "a": f["a"].replace("{area}", a["name"])}
                for f in LOC["location_faqs"]]
        body = page_head("Aircon Servicing in %s" % a["name"],
          "General servicing from $50/unit, chemical wash, repairs and installation for %s homes and businesses." % a["name"],
          back=("/locations/", "All Service Areas"))
        body += '''<section class="tight"><div class="wrap">
<div class="cta-row" style="margin-bottom:28px"><a class="btn btn-wa" href="%(wa)s">%(waicon)s WhatsApp Us</a>%(call)s</div>
<h2 class="left">Aircon Care for %(area)s Homes</h2><p>%(blurb)s</p>
<p>Whether your unit needs a routine service, a deep chemical clean or a repair, our team covers %(area)s and the surrounding %(region)s neighbourhoods. Prices are published on our <a href="/rates/">Rates page</a> and confirmed before we begin. Also available in %(area)s: <a href="/aircon-ledge-netting/locations/%(slug)s/">aircon ledge bird netting</a> from $480, ledge wash included.</p>
%(common)s
</div></section>''' % {"wa": wa_link(), "waicon": WA_ICON, "call": call_btn,
          "area": esc(a["name"]), "blurb": esc(a["blurb"]), "region": esc(a["region"]),
          "slug": a["slug"], "common": location_common(a, netting=False)}
        body += faq_html(faqs, "Aircon Servicing in %s — FAQs" % a["name"])
        body += cta_band("Book Aircon Servicing in %s" % a["name"])
        write_page("/locations/%s/" % a["slug"], "Aircon Servicing in %s | From $50 | %s" % (a["name"], NAME),
          "Aircon servicing, chemical wash and repairs in %s, Singapore. General servicing from $50/unit — book on WhatsApp." % a["name"], body)

        faqs_n = [{"q": f["q"].replace("{area}", a["name"]), "a": f["a"].replace("{area}", a["name"])}
                  for f in LOC["netting_location_faqs"]]
        body = page_head("Aircon Ledge Netting in %s" % a["name"],
          "HDPE netting from $%s and stainless steel from $%s for %s HDB and condo ledges, ledge wash included." % (
              PR["netting_hdpe_from"], PR["netting_stainless_from"], a["name"]),
          back=("/aircon-ledge-netting/locations/", "All Netting Areas"))
        body += '''<section class="tight"><div class="wrap">
<div class="cta-row" style="margin-bottom:28px"><a class="btn btn-wa" href="%(wa)s">%(waicon)s WhatsApp Us</a>%(call)s</div>
<div class="grid2"><div>
<h2 class="left">Bird-Proof Your %(area)s Ledge</h2><p>%(blurb)s</p>
<p>Pigeons nesting on the ledge leave droppings that stain walls, block drainage and can damage the condenser. A fitted net keeps birds out while airflow to your unit stays unobstructed. See materials, group-buy rates and process on our <a href="/aircon-ledge-netting/">ledge netting page</a>. Standalone ledge wash is %(ledge)s per unit, and it is included free with every netting installation.</p>
</div><div class="hero-photo plain-photo">%(art)s</div></div>
%(common)s
</div></section>''' % {"wa": wa_link(), "waicon": WA_ICON, "call": call_btn,
          "area": esc(a["name"]), "blurb": esc(a["blurb"]), "ledge": LEDGE_WASH,
          "art": img(["outdoor-sky.webp","brick-building.webp","residential-unit.webp",
                      "ladder-unit.webp","old-house-units.webp","pigeons-ledge.webp"][sum(a["slug"].encode()) % 6]),
          "common": location_common(a, netting=True)}
        body += faq_html(faqs_n, "Ledge Netting in %s — FAQs" % a["name"])
        body += cta_band("Protect Your %s Ledge" % a["name"])
        write_page("/aircon-ledge-netting/locations/%s/" % a["slug"],
          "Ledge Netting in %s | From $%s | %s" % (a["name"], PR["netting_hdpe_from"], NAME),
          "Bird-proof aircon ledge netting in %s, Singapore. HDPE from $%s with ledge wash included." % (a["name"], PR["netting_hdpe_from"]), body)

# ---------------- BLOG ----------------
def blog_price_table():
    o = PR["other"]
    rows = [("General servicing", "from $50/unit"), ("Chemical wash", "from $60/unit"),
            ("Chemical overhaul", "from $120/unit"), ("Steam-Boost treatment", "from $80/unit"),
            ("Gas top-up (R22 / R32 / R410A)", "$%s / $%s / $%s" % (o["gas_r22"], o["gas_r32"], o["gas_r410a"])),
            ("Pressure test", "from $%s" % PR["pressure_test_tiers"][0]),
            ("Ledge wash (standalone)", "%s/unit" % LEDGE_WASH),
            ("Ledge netting — HDPE / stainless", "from $%s / $%s" % (PR["netting_hdpe_from"], PR["netting_stainless_from"]))]
    return unit_table(rows)

def build_blog():
    pills = '<button class="pill active" data-cat="All" aria-pressed="true">All</button>' + "".join(
        '<button class="pill" data-cat="%s" aria-pressed="false">%s</button>' % (esc(c), esc(c)) for c in CATS)
    cards = "".join(post_card(a) for a in ARTICLES)
    body = page_head("Blog & Guides",
      "Practical guides on aircon care, servicing costs and keeping pigeons off your ledge, written for Singapore homeowners.")
    body += '''<section class="tight"><div class="wrap"><div class="pills">%s</div>
<p id="post-count" class="muted" style="font-weight:600" aria-live="polite">%d articles</p>
<div class="grid3" id="post-list">%s</div>
<div class="pager"><button id="pg-prev">← Prev</button><span id="pg-info"></span><button id="pg-next">Next →</button></div>
</div></section>''' % (pills, len(ARTICLES), cards)
    body += cta_band("Need Help With Your Aircon?")
    write_page("/blogs/", "Aircon & Ledge Netting Blog | %s" % NAME,
      "Guides on aircon servicing, repairs, costs and bird-proof ledge netting for Singapore HDB and condo homeowners.", body)

    for c in CATS:
        arts = [a for a in ARTICLES if a["category"] == c]
        body = page_head(c, "Articles in the %s category." % c, back=("/blogs/", "All Articles"))
        body += '<section class="tight"><div class="wrap"><div class="grid3">%s</div></div></section>' % \
                "".join(post_card(a) for a in arts)
        body += cta_band("Need Help With Your Aircon?")
        write_page("/post/category/%s/" % cat_slug(c), "%s Articles | %s Blog" % (c, NAME),
          "%s guides and articles from %s, Singapore." % (c, NAME), body)

    ordered = sorted(ARTICLES, key=lambda a: a["date"])  # oldest -> newest for prev/next
    for idx, a in enumerate(ordered):
        secs = ""
        for s in a["sections"]:
            secs += "<h2>%s</h2>%s" % (esc(s["heading"]),
                                       "".join("<p>%s</p>" % esc(p) for p in s["paragraphs"]))
        related = [x for x in ARTICLES if x["category"] == a["category"] and x["slug"] != a["slug"]][:3]
        if len(related) < 3:
            related += [x for x in ARTICLES if x not in related and x["slug"] != a["slug"]][:3 - len(related)]
        schema = {"@context":"https://schema.org","@type":"Article","headline":a["title"],
          "image":"https://%s/assets/images/%s" % (DOMAIN, article_image(a)),
          "datePublished":a["date"],"dateModified":a["date"],
          "mainEntityOfPage":{"@type":"WebPage","@id":"https://%s/post/%s/" % (DOMAIN, a["slug"])},
          "author":{"@type":"Organization","name":NAME},
          "publisher":{"@type":"Organization","name":NAME,
                       "logo":{"@type":"ImageObject","url":"https://%s/assets/logo.png" % DOMAIN}}}
        quick = ('<div class="callout quick"><b>Quick Answer</b><p>%s</p></div>' % esc(a["quick_answer"])) \
                if a.get("quick_answer") else ""
        facts = ""
        if a.get("key_facts"):
            facts = '<div class="callout facts"><b>Key Facts</b><ul>%s</ul></div>' % "".join(
                "<li>%s</li>" % esc(f) for f in a["key_facts"])
        prev_a = ordered[idx - 1] if idx > 0 else None
        next_a = ordered[idx + 1] if idx + 1 < len(ordered) else None
        prev_html = ('<a class="pn prev" href="/post/%s/"><small>← Previous</small><b>%s</b></a>'
                     % (prev_a["slug"], esc(prev_a["title"]))) if prev_a else "<span></span>"
        next_html = ('<a class="pn next" href="/post/%s/"><small>Next →</small><b>%s</b></a>'
                     % (next_a["slug"], esc(next_a["title"]))) if next_a else "<span></span>"
        body = '''<section class="article-section"><div class="wrap"><article class="article">
<p class="back-link"><a href="/blogs/">← All Articles</a></p>
<a class="cat-pill" href="/post/category/%s/">%s</a>
<h1>%s</h1>
<p class="byline">By %s Team · %s · %s min read</p>
%s%s
<figure class="article-img">%s<figcaption>%s (representative photo)</figcaption></figure>
%s
<h2>Our Prices at a Glance</h2>%s
<p>Full tables are on our <a href="/rates/">Rates page</a>; your total is confirmed before work starts.</p>
<h2>Sources &amp; Further Reading</h2>
<ul class="sources">
<li><a href="https://www.hdb.gov.sg/" rel="noopener">Housing &amp; Development Board (HDB)</a> — flat and ledge guidance for homeowners</li>
<li><a href="https://www.nea.gov.sg/" rel="noopener">National Environment Agency (NEA)</a> — pest and bird management guidance</li>
<li><a href="/rates/">%s Rates</a> — the published prices quoted in this article</li></ul>
</article></div></section>''' % (
            cat_slug(a["category"]), esc(a["category"]), esc(a["title"]), NAME,
            fmt_date(a["date"]), a["read_minutes"], quick, facts,
            img(article_image(a)), esc(IMAGES[article_image(a)]["alt"]), secs,
            blog_price_table(), NAME)
        body += faq_html(a["faqs"], "Common Questions")
        body += '''<section class="tight"><div class="wrap">
<div class="prev-next">%s%s</div>
<h2 class="left">Related Articles</h2>
<div class="grid3">%s</div></div></section>''' % (
            prev_html, next_html, "".join(post_card(x, with_image=True) for x in related))
        body += cta_band("Questions About Your Aircon or Ledge?")
        write_page("/post/%s/" % a["slug"], "%s | %s" % (a["title"], NAME), a["excerpt"], body,
          '<script type="application/ld+json">%s</script>' % json.dumps(schema),
          og_type="article", published=a["date"], lastmod=a["date"])

# ---------------- ASSETS / SEO FILES / MAIN ----------------
OLD_AREA_SLUGS = {"downtown": "downtown-core-marina-bay-outram",
                  "orchard": "orchard-river-valley-newton",
                  "kallang": "kallang-whampoa"}
OLD_CATEGORIES = {"ledge-netting": "bird-control",
                  "bird-control-singapore": "bird-control",
                  "aircall-news": "bird-control"}

def build_assets():
    assets = os.path.join(DIST, "assets"); os.makedirs(assets, exist_ok=True)
    shutil.copy(os.path.join(ROOT, "src/style.css"), os.path.join(assets, "style.css"))
    shutil.copy(os.path.join(ROOT, "src/app.js"), os.path.join(assets, "app.js"))
    img_src = os.path.join(ROOT, "assets", "images")
    img_dst = os.path.join(assets, "images"); os.makedirs(img_dst, exist_ok=True)
    # Only images actually referenced by a page are published; unused source
    # photos stay in the repo but out of dist/.
    for fn in sorted(USED_IMAGES):
        shutil.copy(os.path.join(img_src, fn), os.path.join(img_dst, fn))
    for fn in ["logo.png", "logo-small.png", "logo-small.webp",
               "favicon.png", "apple-touch-icon.png", "og-image.png"]:
        shutil.copy(os.path.join(ROOT, "assets", fn), os.path.join(assets, fn))
    urls = [(u, lm) for u, lm in PAGES if not u.endswith("404.html")]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, lm in urls:
        sm.append("<url><loc>https://%s%s</loc><lastmod>%s</lastmod></url>" % (DOMAIN, u, lm))
    sm.append("</urlset>")
    open(os.path.join(DIST, "sitemap.xml"), "w").write("\n".join(sm))
    open(os.path.join(DIST, "robots.txt"), "w").write(
      "User-agent: *\nAllow: /\n\nSitemap: https://%s/sitemap.xml\n" % DOMAIN)
    # Cache: HTML revalidates; versioned CSS/JS immutable; images/logo/favicon
    # 30 days (filenames are not versioned, so a replaced photo must not be
    # pinned for a year). CSP allows Google Fonts + Maps embed + the small
    # inline 'js' class script; everything else is same-origin.
    open(os.path.join(DIST, "_headers"), "w").write(
      "/*\n"
      "  X-Content-Type-Options: nosniff\n"
      "  Referrer-Policy: strict-origin-when-cross-origin\n"
      "  X-Frame-Options: SAMEORIGIN\n"
      "  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()\n"
      "  Content-Security-Policy: default-src 'self'; base-uri 'self'; form-action 'self'; "
      "frame-ancestors 'self'; object-src 'none'; img-src 'self' data: https:; "
      "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
      "font-src 'self' https://fonts.gstatic.com; script-src 'self' 'unsafe-inline'; "
      "frame-src https://www.google.com https://maps.google.com; connect-src 'self'\n"
      "  Cache-Control: public, max-age=0, must-revalidate\n"
      "/assets/style.css\n  Cache-Control: public, max-age=31536000, immutable\n"
      "/assets/app.js\n  Cache-Control: public, max-age=31536000, immutable\n"
      "/assets/images/*\n  Cache-Control: public, max-age=2592000\n"
      "/assets/logo.png\n  Cache-Control: public, max-age=2592000\n"
      "/assets/logo.png\n  Cache-Control: public, max-age=2592000\n"
      "/assets/logo.webp\n  Cache-Control: public, max-age=2592000\n"
      "/assets/favicon.png\n  Cache-Control: public, max-age=2592000\n"
      "/assets/apple-touch-icon.png\n  Cache-Control: public, max-age=2592000\n"
      "/assets/og-image.png\n  Cache-Control: public, max-age=2592000\n")
    redirects = ["/gallery /ledge-netting-gallery/ 301", "/gallery/ /ledge-netting-gallery/ 301",
                 "/reviews /testimonials/ 301", "/reviews/ /testimonials/ 301",
                 "/service-areas /locations/ 301", "/service-areas/ /locations/ 301"]
    for old, new in OLD_AREA_SLUGS.items():
        redirects.append("/locations/%s /locations/%s/ 301" % (old, new))
        redirects.append("/locations/%s/ /locations/%s/ 301" % (old, new))
        redirects.append("/aircon-ledge-netting/locations/%s /aircon-ledge-netting/locations/%s/ 301" % (old, new))
        redirects.append("/aircon-ledge-netting/locations/%s/ /aircon-ledge-netting/locations/%s/ 301" % (old, new))
    for old, new in OLD_CATEGORIES.items():
        redirects.append("/post/category/%s /post/category/%s/ 301" % (old, new))
        redirects.append("/post/category/%s/ /post/category/%s/ 301" % (old, new))
    open(os.path.join(DIST, "_redirects"), "w").write("\n".join(redirects) + "\n")

def main():
    if os.path.isdir(DIST): shutil.rmtree(DIST)
    os.makedirs(DIST)
    build_home()
    build_services_index()
    for s in SERV["services"]: build_service_detail(s)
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
