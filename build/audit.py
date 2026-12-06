#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static audit of the generated site: links, assets, language twins, head tags.

Run after `python3 build/build.py`:

    python3 build/audit.py            # local file checks
    python3 build/audit.py --live     # also fetch every page from the live host

Exit code 1 when anything fails.
"""
import os, re, sys, json, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://mostafa-hammdy.github.io/universal-herbs-site/"
ATTR = re.compile(r'(?:href|src)\s*=\s*"([^"]+)"')
CSS_URL = re.compile(r'url\(\s*[\'"]?([^\'")]+)')

problems = []


def pages():
    out = []
    for name in sorted(os.listdir(ROOT)):
        if name.endswith(".html"):
            out.append(name)
    for name in sorted(os.listdir(os.path.join(ROOT, "en"))):
        if name.endswith(".html"):
            out.append("en/" + name)
    return out


def resolve(page, ref):
    ref = ref.split("#")[0].split("?")[0]
    if not ref or ref.startswith(("http://", "https://", "mailto:", "tel:", "//", "data:")):
        return None
    base = os.path.dirname(os.path.join(ROOT, page))
    return os.path.normpath(os.path.join(base, ref))


def check_links(page, html):
    for ref in ATTR.findall(html):
        if "'" in ref or '"' in ref or " " in ref:   # built at runtime by page script
            continue
        path = resolve(page, ref)
        if path is None:
            continue
        if not os.path.exists(path):
            problems.append("%s: missing target %s" % (page, ref))
        elif path.endswith(".html"):
            # a page link must stay in its own language; only the language switch crosses
            rel = os.path.relpath(path, ROOT)
            if rel != twin_of(page) and (rel.startswith("en/") != page.startswith("en/")):
                problems.append("%s: link %s points at the other language" % (page, ref))


def twin_of(page):
    if page.startswith("en/"):
        return page[3:]
    return "en/" + page


def check_head(page, html):
    for tag, pat in (
        ("title", r"<title>[^<]+</title>"),
        ("description", r'<meta name="description" content="[^"]+"'),
        ("canonical", r'<link rel="canonical" href="[^"]+"'),
        ("og:title", r'<meta property="og:title"'),
        ("og:description", r'<meta property="og:description"'),
        ("og:url", r'<meta property="og:url"'),
        ("og:image", r'<meta property="og:image"'),
        ("hreflang ar", r'<link rel="alternate" hreflang="ar"'),
        ("hreflang en", r'<link rel="alternate" hreflang="en"'),
        ("hreflang x-default", r'<link rel="alternate" hreflang="x-default"'),
        ("favicon", r'rel="icon"'),
    ):
        if not re.search(pat, html):
            problems.append("%s: head missing %s" % (page, tag))


def check_parity():
    ar = {n for n in os.listdir(ROOT) if n.endswith(".html")}
    en = {n for n in os.listdir(os.path.join(ROOT, "en")) if n.endswith(".html")}
    for n in sorted(ar - en):
        problems.append("language parity: %s exists in Arabic only" % n)
    for n in sorted(en - ar):
        problems.append("language parity: en/%s exists in English only" % n)


def check_hreflang_targets(page, html):
    ar_path = page[3:] if page.startswith("en/") else page
    want = {"ar": SITE + ar_path, "en": SITE + "en/" + ar_path, "x-default": SITE + ar_path}
    seen = set()
    for m in re.finditer(r'<link rel="alternate" hreflang="(ar|en|x-default)" href="([^"]+)"', html):
        seen.add(m.group(1))
        if m.group(2) != want[m.group(1)]:
            problems.append("%s: hreflang %s points at %s, expected %s" % (page, m.group(1), m.group(2), want[m.group(1)]))
    for k in want:
        if k not in seen:
            problems.append("%s: hreflang %s missing" % (page, k))


def check_css():
    css = open(os.path.join(ROOT, "assets", "css", "site.css"), encoding="utf-8").read()
    for ref in CSS_URL.findall(css):
        if ref.startswith(("http", "data:")):
            continue
        p = os.path.normpath(os.path.join(ROOT, "assets", "css", ref))
        if not os.path.exists(p):
            problems.append("site.css: missing %s" % ref)


def live_check(pgs):
    for page in pgs:
        url = SITE + page
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "UniversalHerbsAudit/1.0"})
            code = urllib.request.urlopen(req, timeout=20).status
        except urllib.error.HTTPError as e:
            code = e.code
        except Exception as e:
            code = "ERR %s" % e
        if code != 200:
            problems.append("live %s -> %s" % (url, code))


def main():
    pgs = pages()
    for page in pgs:
        html = open(os.path.join(ROOT, page), encoding="utf-8").read()
        check_links(page, html)
        check_head(page, html)
        check_hreflang_targets(page, html)
    check_parity()
    check_css()
    if "--live" in sys.argv:
        live_check(pgs)
    print("checked %d pages" % len(pgs))
    if problems:
        print("%d problem(s):" % len(problems))
        for p in problems:
            print("  -", p)
        return 1
    print("no problems found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
