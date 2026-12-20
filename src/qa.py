#!/usr/bin/env python3
"""QA: count pages by type, check internal links, check TODO leakage."""
import os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")

html_files = []
for dp, _, fns in os.walk(DIST):
    for fn in fns:
        if fn.endswith(".html"):
            html_files.append(os.path.join(dp, fn))

def url_of(path):
    rel = os.path.relpath(path, DIST)
    if rel == "index.html": return "/"
    if rel.endswith("/index.html"): return "/" + rel[:-len("index.html")]
    return "/" + rel

urls = {url_of(p) for p in html_files}
def kind(u):
    if u == "/": return "home"
    if u == "/404.html": return "404"
    if re.match(r"^/services/[^/]+/$", u): return "service detail"
    if u == "/services/": return "services index"
    if re.match(r"^/locations/[^/]+/$", u): return "location (service)"
    if re.match(r"^/aircon-ledge-netting/locations/[^/]+/$", u): return "location (netting)"
    if re.match(r"^/post/category/[^/]+/$", u): return "blog category"
    if re.match(r"^/post/[^/]+/$", u): return "blog article"
    return "core/other"

counts = Counter(kind(u) for u in urls)
print("Total HTML pages:", len(urls))
for k, v in sorted(counts.items()): print("  %-20s %d" % (k, v))

# internal link check
broken = []
href_re = re.compile(r'(?:href|src)="([^"]+)"')
for p in html_files:
    text = open(p, encoding="utf-8").read()
    for link in href_re.findall(text):
        if link.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
            continue
        target = link.split("#")[0].split("?")[0]
        if not target: continue
        if target.startswith("/assets/") or target in ("/sitemap.xml", "/robots.txt"):
            if not os.path.exists(os.path.join(DIST, target.strip("/"))):
                broken.append((url_of(p), link))
            continue
        if target not in urls:
            broken.append((url_of(p), link))
print("Broken internal links:", len(broken))
for b in broken[:20]: print("  ", b)

# forbidden / placeholder leakage
bad_words = ["coogle", "8671 6888", "202568886K", "Woodlands Square", "TODO"]
hits = Counter()
for p in html_files:
    text = open(p, encoding="utf-8").read().lower()
    for w in bad_words:
        if w.lower() in text: hits[w] += 1
print("Leakage check (pages containing):", dict(hits) or "none")

# title/meta presence
missing = 0
for p in html_files:
    t = open(p, encoding="utf-8").read()
    if "<title>" not in t or 'name="description"' not in t or 'rel="canonical"' not in t:
        missing += 1
print("Pages missing title/meta/canonical:", missing)

# v5 checks: ledge-wash price consistency, token leakage, category count
import json as _json
_cfg=_json.load(open(os.path.join(ROOT,"site-config.json"),encoding="utf-8"))
_lw="$%s" % _cfg["pricing"]["ledge_wash_per_unit"]
ledge_bad=[]; token_bad=[]; ledge_ok=0
for pth in html_files:
    t=open(pth,encoding="utf-8").read()
    if "{ledge_wash}" in t: token_bad.append(url_of(pth))
    ledge_ok += t.count(_lw)
    # any "$180" near the words ledge wash/cleaning is an inconsistency
    plain=re.sub(r"<[^>]+>"," ",t).lower()
    if re.search(r"ledge (wash|cleaning)\b[^.]{0,35}\$180", plain):
        ledge_bad.append(url_of(pth))
cats=[u for u in urls if u.startswith("/post/category/")]
print("Ledge wash price (%s) occurrences:" % _lw, ledge_ok)
print("Pages with inconsistent ledge-wash $180:", len(ledge_bad), ledge_bad[:10])
print("Pages with leaked {ledge_wash} token:", len(token_bad))
print("Blog category pages:", len(cats), sorted(cats))
sys.exit(1 if broken or missing or hits.get("coogle") or ledge_bad or token_bad else 0)
