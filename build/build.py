#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site generator for Universal Herbs for Export.
Source of truth: build/products.json  ->  every page in the site.
Run:  python3 build/build.py
"""
import json, os, html, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, "build", "products.json"), encoding="utf-8"))

# ---------------------------------------------------------------- content map
SECTIONS = {
    "medicinal_aromatic": ("أعشاب طبية وعطرية", "Medicinal & aromatic herbs"),
    "spices_and_seeds":   ("توابل وبذور", "Spices & seeds"),
    "industrial_seed":    ("بذور صناعية", "Industrial seed"),
    "food":               ("مواد غذائية", "Food"),
    "gums_dyes":          ("صموغ وأصباغ", "Gums & dyes"),
}
SECTION_ORDER = ["medicinal_aromatic", "spices_and_seeds", "industrial_seed", "food", "gums_dyes"]

PART_AR = {
    "dried calyces": "الكؤوس المجففة",
    "dried leaves and aerial parts": "الأوراق والأجزاء الهوائية المجففة",
    "dried leaves": "الأوراق المجففة",
    "dried leaves and flowering tops": "الأوراق والقِمم الزهرية المجففة",
    "dried leaves and seed": "الأوراق والبذور المجففة",
    "dried herb (leaf) and seed": "العشب (الأوراق) والبذور المجففة",
    "dried flower heads": "رؤوس الأزهار المجففة",
    "roots": "الجذور",
    "seeds": "البذور",
    "seed and leaf": "الحب والورق",
    "dried fruits (pods), whole, crushed or powdered": "الثمار (القرون) المجففة، كاملة أو مجروشة أو مطحونة",
    "seeds and pressed oil": "البذور والزيت المعصور",
    "seeds and cold-pressed oil": "البذور والزيت المعصور على البارد",
    "dried seeds": "البذور الجافة",
    "fruit": "الثمار",
    "resin (oleo-gum-resin) tears": "الراتنج (دموع)",
    "gum (dried exudate)": "الصمغ (الإفراز الجاف)",
    "dried powdered leaves": "الأوراق المجففة المطحونة",
    "leaf and seed": "الورق والحب",
}
FORM_AR = {
    "seed and leaf": "حب وورق، كل واحد على حدة",
    "leaf and seed": "ورق وحب، كل واحد على حدة",
}

# botanical plate: (kind, params) per product id
PLATES = {
    "hibiscus":     ("flower", dict(petals=5, plen=44, pw=26, centre=9, dots=6, leaves=2)),
    "basil":        ("sprig",  dict(leaves=6, ll=52, lw=30, spread=42)),
    "spearmint":    ("sprig",  dict(leaves=8, ll=44, lw=22, spread=34)),
    "marjoram":     ("sprig",  dict(leaves=9, ll=34, lw=18, spread=28, buds=True)),
    "parsley":      ("sprig",  dict(leaves=7, ll=46, lw=38, spread=44)),
    "dill":         ("umbel",  dict(rays=12, r=52, fine=1)),
    "chamomile":    ("flower", dict(petals=16, plen=30, pw=9, centre=13, dots=0, leaves=2, feather=1)),
    "lemongrass":   ("blades", dict(n=7)),
    "arugula":      ("sprig",  dict(leaves=6, ll=54, lw=40, spread=48, lobed=True)),
    "liquorice":    ("root",   dict()),
    "cumin":        ("umbel",  dict(rays=9, r=44, fine=0, seed="oval")),
    "caraway":      ("umbel",  dict(rays=8, r=40, fine=1, seed="crescent")),
    "fennel":       ("umbel",  dict(rays=13, r=58, fine=1, seed="ribbed")),
    "anise":        ("umbel",  dict(rays=10, r=38, fine=1, seed="round")),
    "nigella":      ("flower", dict(petals=6, plen=40, pw=18, centre=6, dots=0, leaves=3, feather=1)),
    "fenugreek":    ("pod",    dict(pods=3, plen=86, pwid=13)),
    "coriander":    ("seedleaf", dict(leaves=5, ll=40, lw=30, seeds=6)),
    "chili":        ("pod",    dict(pods=3, plen=78, pwid=20, curved=1)),
    "castor":       ("palmate",dict()),
    "onion-seed":   ("umbel",  dict(rays=14, r=46, fine=0, seed="round", globe=1)),
    "radish-seed":  ("pod",    dict(pods=4, plen=52, pwid=24, round=1)),
    "jojoba":       ("seeds",  dict(n=5, shape="bean")),
    "faba-bean":    ("pod",    dict(pods=2, plen=110, pwid=30, beans=3)),
    "dry-bean":     ("seeds",  dict(n=5, shape="kidney")),
    "sesame":       ("pod",    dict(pods=5, plen=60, pwid=11)),
    "dates":        ("cluster",dict()),
    "frankincense": ("resin",  dict(n=6, rough=1)),
    "gum-arabic":   ("resin",  dict(n=7, rough=0)),
    "henna":        ("sprig",  dict(leaves=8, ll=38, lw=20, spread=30)),
}

def _leaf(x, y, deg, s, w=1.0):
    return ('<g transform="translate(%s %s) rotate(%s) scale(%s %s)">'
            '<path d="M0 0C18 -14 44 -12 58 0C44 12 18 14 0 0Z"/>'
            '<path d="M4 0H52" opacity=".55"/></g>') % (x, y, deg, s, s * w)

def _seeds(shape, cx, cy, n, size=1.0, spread=90):
    out = []
    import math
    for i in range(n):
        a = -90 + (i - (n - 1) / 2) * (spread / max(n - 1, 1))
        r = 52 * size
        x = cx + math.cos(math.radians(a)) * r
        y = cy + math.sin(math.radians(a)) * r
        rot = a + 90
        if shape == "oval":
            out.append('<ellipse cx="%.1f" cy="%.1f" rx="7" ry="13" transform="rotate(%.1f %.1f %.1f)"/>' % (x, y, rot, x, y))
        elif shape == "round":
            out.append('<circle cx="%.1f" cy="%.1f" r="7.5"/>' % (x, y))
        elif shape == "crescent":
            out.append('<path d="M%.1f %.1f q10 -8 18 2 q-8 10 -18 -2Z" transform="rotate(%.1f %.1f %.1f)"/>' % (x - 9, y - 5, rot, x, y))
        elif shape == "ribbed":
            out.append('<path d="M%.1f %.1f q7 -16 14 0 q-7 18 -14 0Z" transform="rotate(%.1f %.1f %.1f)"/>' % (x - 7, y - 8, rot, x, y))
        elif shape == "bean":
            out.append('<path d="M%.1f %.1f q14 -9 22 3 q-3 14 -16 12 q-11 -3 -6 -15Z" transform="rotate(%.1f %.1f %.1f)"/>' % (x - 11, y - 7, rot, x, y))
        elif shape == "kidney":
            out.append('<path d="M%.1f %.1f q16 -10 20 6 q3 14 -11 14 q-13 0 -13 -10 q0 -7 4 -10Z" transform="rotate(%.1f %.1f %.1f)"/>' % (x - 10, y - 8, rot, x, y))
    return "".join(out)

def plate(product):
    kind, p = PLATES.get(product["id"], ("sprig", dict(leaves=6, ll=44, lw=26, spread=36)))
    lang = product.get("_lang", "en")
    label = ("رسم نباتي لـ" + product["arabic_name"]) if lang == "ar" else ("Botanical illustration of " + product["english_name"])
    g = []
    g.append('<circle cx="160" cy="196" r="118" fill="#E4D3B0" opacity=".30"/>')
    if kind == "sprig":
        g.append('<path d="M160 350C156 300 164 250 160 96"/>')
        n = p["leaves"]
        for i in range(n):
            y = 300 - i * (200 / n)
            side = -1 if i % 2 else 1
            s = 0.75 + 0.35 * (1 - i / n)
            g.append(_leaf(160, y, -24 * side, s * (p["ll"] / 52.0), p["lw"] / 30.0))
        if p.get("buds"):
            for i in range(4):
                g.append('<circle cx="%d" cy="%d" r="3"/>' % (150 + i * 7, 108 - i * 6))
    elif kind == "umbel":
        r = p["r"]
        g.append('<path d="M160 350V196"/>')
        for i in range(p["rays"]):
            a = -90 + (i - (p["rays"] - 1) / 2) * (150 / max(p["rays"] - 1, 1))
            import math
            x = 160 + math.cos(math.radians(a)) * r
            y = 196 + math.sin(math.radians(a)) * r * 0.62
            g.append('<path d="M160 196L%.1f %.1f" opacity=".8"/>' % (x, y))
            if p.get("globe"):
                g.append('<circle cx="%.1f" cy="%.1f" r="3.4"/>' % (x, y))
            elif p.get("seed"):
                g.append('<ellipse cx="%.1f" cy="%.1f" rx="3.6" ry="6" transform="rotate(%.1f %.1f %.1f)"/>' % (x, y, a + 90, x, y))
            else:
                g.append('<circle cx="%.1f" cy="%.1f" r="2.6"/>' % (x, y))
        if p.get("fine"):
            g.append('<path d="M160 300C140 290 128 274 124 256M160 300C180 290 192 274 196 256M160 320C142 312 132 300 128 286M160 320C178 312 188 300 192 286" opacity=".55"/>')
        else:
            g.append(_leaf(160, 300, 150, 0.6, 0.55) + _leaf(160, 290, 30, 0.6, 0.55))
        g.append(_seeds(p.get("seed") or "round", 160, 150, 5, 0.55, 60) if p.get("seed") else "")
    elif kind == "flower":
        import math
        g.append('<path d="M160 350V196"/>')
        g.append(_leaf(160, 300, 150, 0.7, 0.6) + _leaf(160, 276, 30, 0.7, 0.6))
        for i in range(p["petals"]):
            a = i * (360.0 / p["petals"])
            g.append('<ellipse cx="160" cy="%d" rx="%s" ry="%s" transform="rotate(%.2f 160 176)"/>'
                     % (176 - p["plen"], p["pw"] / 2.0, p["plen"] / 2.0, a))
        g.append('<circle cx="160" cy="176" r="%d"/>' % p["centre"])
        for i in range(p.get("dots", 0)):
            a = i * (360.0 / max(p.get("dots", 1), 1))
            g.append('<circle cx="%.1f" cy="%.1f" r="2.2"/>' % (160 + math.cos(math.radians(a)) * p["centre"] * 0.55, 176 + math.sin(math.radians(a)) * p["centre"] * 0.55))
        if p.get("feather"):
            g.append('<path d="M160 320C138 312 126 296 122 276M160 330C182 322 194 306 198 286" opacity=".5"/>')
    elif kind == "pod":
        for i in range(p["pods"]):
            dx = (i - (p["pods"] - 1) / 2.0) * 46
            bend = 26 if p.get("curved") else 10
            g.append('<path d="M%.1f 330C%.1f 280 %.1f 210 %.1f 150" opacity=".9"/>' % (160 + dx, 160 + dx - bend, 160 + dx + bend, 160 + dx * 1.2))
            g.append('<path d="M%.1f 300C%.1f 250 %.1f 200 %.1f 168" transform="translate(%d 0)" opacity=".35"/>' % (160 + dx, 160 + dx, 160 + dx, 160 + dx, 0))
            for b in range(p.get("beans", 0)):
                g.append('<ellipse cx="%.1f" cy="%d" rx="%s" ry="%s"/>' % (160 + dx + (b - 1) * 10, 200 + b * 34, p["pwid"] / 2.4, 13))
        g.append(_leaf(160, 330, 160, 0.7, 0.7) + _leaf(160, 320, 20, 0.7, 0.7))
    elif kind == "seeds":
        g.append(_seeds(p["shape"], 160, 200, p["n"], 1.0, 120))
        g.append('<path d="M96 300C120 286 140 268 150 244" opacity=".45"/>')
        g.append('<path d="M224 300C200 286 180 268 170 244" opacity=".45"/>')
        g.append(_leaf(120, 300, -30, 0.55, 0.6) + _leaf(200, 300, 210, 0.55, 0.6))
    elif kind == "blades":
        for i in range(p["n"]):
            dx = (i - (p["n"] - 1) / 2.0) * 12
            tipx = 160 + dx * 3.2
            g.append('<path d="M%.1f 340C%.1f 270 %.1f 180 %.1f 96" opacity="%.2f"/>' % (160 + dx, 160 + dx * 1.2, tipx, tipx, 0.55 + 0.06 * (i % 3)))
    elif kind == "root":
        g.append('<path d="M160 96v40"/>')
        for i in range(3):
            g.append(_leaf(160, 130, -40 + i * 40, 0.55, 0.6))
        g.append('<path d="M150 136C150 200 156 260 160 330C164 260 170 200 170 136Z"/>')
        g.append('<path d="M156 200C140 210 128 226 122 246M164 232C180 242 192 258 198 278M158 270C146 280 138 294 134 308" opacity=".6"/>')
    elif kind == "resin":
        import math
        for i in range(p["n"]):
            a = -90 + i * (360.0 / p["n"])
            x = 160 + math.cos(math.radians(a)) * (34 + (i % 3) * 12)
            y = 210 + math.sin(math.radians(a)) * (30 + (i % 2) * 14)
            r = 15 + (i % 3) * 4
            if p.get("rough"):
                g.append('<path d="M%.1f %.1f l%.1f -%.1f l%.1f %.1f l-%.1f %.1f Z"/>' % (x - r, y, r * .8, r * 1.1, r * .9, r * .4, r * .6, r * .8))
            else:
                g.append('<circle cx="%.1f" cy="%.1f" r="%d"/>' % (x, y, r))
        g.append('<path d="M60 300C90 290 120 286 150 292" opacity=".4"/>')
    elif kind == "cluster":
        g.append('<path d="M160 84V150"/>')
        for i in range(9):
            import math
            a = -70 + i * 17
            x = 160 + math.cos(math.radians(a)) * (26 + (i % 3) * 12)
            y = 160 + i * 18
            g.append('<ellipse cx="%.1f" cy="%.1f" rx="10" ry="16" transform="rotate(%d %.1f %.1f)"/>' % (x, y, -12 + (i % 4) * 8, x, y))
        g.append('<path d="M160 150C130 190 118 230 116 268M160 150C190 190 202 230 204 268" opacity=".45"/>')
    elif kind == "palmate":
        import math
        g.append('<path d="M160 350V230"/>')
        for i in range(7):
            a = -140 + i * 27
            g.append('<path d="M160 230C%.1f %.1f %.1f %.1f %.1f %.1f" opacity=".9"/>' % (
                160 + math.cos(math.radians(a)) * 40, 230 + math.sin(math.radians(a)) * 40,
                160 + math.cos(math.radians(a)) * 80, 230 + math.sin(math.radians(a)) * 70,
                160 + math.cos(math.radians(a)) * 96, 230 + math.sin(math.radians(a)) * 96))
        for i in range(3):
            g.append('<circle cx="%d" cy="%d" r="9"/>' % (146 + i * 14, 262 + (i % 2) * 16))
    elif kind == "seedleaf":
        g.append('<path d="M160 350C156 300 164 250 160 120"/>')
        for i in range(p["leaves"]):
            y = 290 - i * 40
            side = -1 if i % 2 else 1
            g.append(_leaf(160, y, -26 * side, 0.7, p["lw"] / 30.0))
        g.append(_seeds("round", 160, 120, p["seeds"], 0.5, 70))

    return ('<svg class="plate" viewBox="0 0 320 400" role="img" aria-label="%s">'
            '<g fill="none" stroke="currentColor" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round">%s</g></svg>'
            ) % (html.escape(label), "".join(g))

# ---------------------------------------------------------------- helpers
def esc(s): return html.escape(s or "", quote=True)

def is_own(p): return p["origin_claim"].lower().startswith("own farms")
def origin_badge(p, lang):
    return ("من مزارع الفيوم" if lang == "ar" else "Fayoum farms") if is_own(p) else ("مصدر مختار" if lang == "ar" else "Sourced")
def part_of(p, lang):
    pt = p.get("part_traded")
    if not pt: return "حسب الطلب" if lang == "ar" else "Upon request"
    return PART_AR.get(pt, pt) if lang == "ar" else pt
def form_of(p, lang):
    tf = p.get("traded_form")
    if tf: return FORM_AR.get(tf, tf) if lang == "ar" else tf
    return part_of(p, lang)
def sec_name(p, lang): return SECTIONS[p["section"]][0 if lang == "ar" else 1]
def pname(p, lang): return p["arabic_name"] if lang == "ar" else p["english_name"]

NAV = [
    ("products.html", "المنتجات", "Products"),
    ("why-fayoum.html", "لماذا الفيوم", "Why Fayoum"),
    ("quality.html", "الجودة والتتبع", "Quality"),
    ("export.html", "التصدير والشحن", "Export"),
    ("about.html", "عن الشركة", "About"),
]

T = {
 "ar": dict(
   quote="اطلب عرض سعر", brand="يونيفرسال هيربس", brand_en="Universal Herbs for Export",
   logo="الشعار", skip="تخطَّ إلى المحتوى", menu="القائمة", lang_label="اللغة",
   all="كل المنتجات", search="ابحث بالاسم العربي أو الإنجليزي أو الاسم العلمي",
   search_label="بحث في المنتجات", filter_label="تصفية حسب القسم", no_results="لا يوجد منتج مطابق. جرّب كلمة أخرى.",
   home="الرئيسية", products="المنتجات", part="الجزء المتداول", moq="الحد الأدنى للطلب",
   container="حاوية 40 قدم كاملة", ports="بورسعيد · السفاجا · الإسكندرية",
   placeholder="بيانات مؤقتة", ph="مؤقت", img="صورة مؤقتة",
   footer_note="© 2026 يونيفرسال هيربس للتصدير",
   site="الموقع", sections="الأقسام", contact="التواصل", address="دائري الفيوم، محافظة الفيوم، مصر",
   phone="الهاتف", email="البريد", whatsapp="واتساب",
   rights="© 2026 يونيفرسال هيربس للتصدير · مدينة الفيوم، مصر",
 ),
 "en": dict(
   quote="Request a quote", brand="Universal Herbs", brand_en="Universal Herbs for Export",
   logo="Logo", skip="Skip to content", menu="Menu", lang_label="Language",
   all="All products", search="Search by English, Arabic or botanical name",
   search_label="Search products", filter_label="Filter by section", no_results="No product matches that. Try another word.",
   home="Home", products="Products", part="Part traded", moq="Minimum order",
   container="1 full 40ft container", ports="Port Said · Safaga · Alexandria",
   placeholder="Placeholder", ph="ph", img="Placeholder image",
   footer_note="© 2026 Universal Herbs for Export",
   site="Site", sections="Sections", contact="Contact", address="Fayoum Ring Road, Fayoum Governorate, Egypt",
   phone="Phone", email="Email", whatsapp="WhatsApp",
   rights="© 2026 Universal Herbs for Export · Fayoum City, Egypt",
 ),
}


IMG_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "img")
BRAND_DIR = os.path.join(IMG_ROOT, "brand")

def brand_mark(pre, on_dark=False, title=""):
    """Logo slots. Header: lockup-light.svg (green on cream) or lockup-green.svg (cream on green).
    Mark alone: mark-green.svg / mark-white.svg. All trimmed to their ink box."""
    name = "lockup-green.svg" if on_dark else "lockup-light.svg"
    f = os.path.join(BRAND_DIR, name)
    if os.path.exists(f):
        return '<img class="brand-lockup" src="%sassets/img/brand/%s" alt="%s" width="824" height="225">' % (
            pre, name, esc(title or "Universal Herbs for Export"))
    return '<span class="logo-ph"%s><span>LOGO</span></span>' % (' title="%s"' % esc(title) if title else "")

def favicon_links(pre):
    links = []
    for n, rel in (("favicon.svg", "icon"), ("favicon-32.png", "icon"), ("favicon-512.png", "apple-touch-icon")):
        if os.path.exists(os.path.join(BRAND_DIR, n)):
            links.append('<link rel="%s" href="%sassets/img/brand/%s">' % (rel, pre, n))
    return "".join(links)

SITE_URL = "https://mostafa-hammdy.github.io/universal-herbs-site/"


def head(lang, title, desc, path, extra="", og_image=""):
    pre = "../" if lang == "en" else ""
    t = T[lang]
    ar_url, en_url = SITE_URL + path, SITE_URL + "en/" + path
    canon = en_url if lang == "en" else ar_url
    img = SITE_URL + (og_image or "assets/img/site/og.jpg")
    dims = "" if og_image else '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
    site_name = "يونيفرسال هيربس للتصدير" if lang == "ar" else "Universal Herbs for Export"
    return """<!DOCTYPE html>
<html lang="%(lang)s" dir="%(dir)s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(canon)s">
<link rel="alternate" hreflang="ar" href="%(ar)s">
<link rel="alternate" hreflang="en" href="%(en)s">
<link rel="alternate" hreflang="x-default" href="%(ar)s">
<meta property="og:type" content="website">
<meta property="og:site_name" content="%(site_name)s">
<meta property="og:locale" content="%(locale)s">
<meta property="og:locale:alternate" content="%(alt_locale)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(canon)s">
<meta property="og:image" content="%(img)s">
%(dims)s<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="%(title)s">
<meta name="twitter:description" content="%(desc)s">
<meta name="twitter:image" content="%(img)s">
<link rel="stylesheet" href="%(pre)sassets/css/site.css">
%(fav)s
</head>
<body class="lang-%(lang)s" data-base="%(pre)s">
<a class="skip" href="#main">%(skip)s</a>
""" % dict(lang=lang, dir="rtl" if lang == "ar" else "ltr", title=esc(title), desc=esc(desc), pre=pre,
           skip=t["skip"], fav=favicon_links(pre), canon=canon, ar=ar_url, en=en_url, img=img, dims=dims,
           site_name=site_name, locale="ar_EG" if lang == "ar" else "en_GB",
           alt_locale="en_GB" if lang == "ar" else "ar_EG") + extra

def header(lang, path):
    t = T[lang]
    pre = "../" if lang == "en" else ""
    other = path if lang == "en" else ("en/" + path)   # the other language's twin
    lp = ""                                           # page links stay in this language
    nav = "".join(
        '<a href="%s%s"%s>%s</a>' % (lp, href, ' aria-current="page"' if href == path else "", label[0 if lang == "ar" else 1])
        for href, *label in NAV)
    return """
<header class="site-header">
  <div class="wrap header-in">
    <a class="brand" href="index.html">
      %(mark)s
      <span class="brand-txt sr-only">
        <span class="brand-ar"%(ardir)s>%(brand)s</span>
        <span class="brand-en">%(brand_en)s</span>
      </span>
    </a>
    <nav class="nav" aria-label="%(menu)s">%(nav)s</nav>
    <div class="lang-switch" aria-label="%(lang_label)s">
      <a href="%(self)s"%(ar_on)s lang="ar" hreflang="ar">AR</a>
      <a href="%(other)s"%(en_on)s lang="en" hreflang="en">EN</a>
    </div>
    <a class="btn btn-green btn-header" href="contact.html">%(quote)s</a>
    <details class="mnav">
      <summary aria-label="%(menu)s"><svg width="20" height="20" aria-hidden="true"><use href="#i-menu"/></svg></summary>
      <nav aria-label="%(menu)s">
        %(mnav_links)s
        <a class="mnav-quote" href="contact.html">%(quote)s</a>
      </nav>
    </details>
  </div>
</header>
""" % dict(pre=pre, logo=t["logo"], mark=brand_mark(pre, title=t["logo"]), brand=t["brand"], brand_en=t["brand_en"],
           ardir=' dir="rtl"' if lang == "en" else "", nav=nav, menu=t["menu"], lang_label=t["lang_label"],
           self=("" if lang == "ar" else "../") + path, other=other,
           ar_on=' class="on" aria-current="page"' if lang == "ar" else "",
           en_on=' class="on" aria-current="page"' if lang == "en" else "", quote=t["quote"],
           mnav_links="".join('<a href="%s%s"%s>%s</a>' % (lp, href, ' aria-current="page"' if href == path else "", label[0 if lang == "ar" else 1]) for href, *label in NAV + [("faq.html", "أسئلة شائعة", "FAQ"), ("contact.html", "اتصل بنا", "Contact")]))

SPRITE = """<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
<symbol id="i-sprout" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21v-8"/><path d="M12 13c0-3.3-2.7-6-6-6 0 3.3 2.7 6 6 6Z"/><path d="M12 13c0-3.3 2.7-6 6-6 0 3.3-2.7 6-6 6Z"/></symbol>
<symbol id="i-pin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-6.1 7-11a7 7 0 1 0-14 0c0 4.9 7 11 7 11Z"/><circle cx="12" cy="10" r="2.6"/></symbol>
<symbol id="i-box" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 8.5 12 4l9 4.5v7L12 20l-9-4.5v-7Z"/><path d="M3 8.5 12 13l9-4.5"/><path d="M12 13v7"/></symbol>
<symbol id="i-ship" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 14.5 12 12l9 2.5-2.2 6H5.2L3 14.5Z"/><path d="M7 12V7.5h10V12"/><path d="M12 3.5V7.5"/><path d="M2.5 20.5h19"/></symbol>
<symbol id="i-globe" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17"/><path d="M12 3.5c2.4 2.4 3.6 5.3 3.6 8.5S14.4 18.1 12 20.5c-2.4-2.4-3.6-5.3-3.6-8.5S9.6 5.9 12 3.5Z"/></symbol>
<symbol id="i-menu" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M3.5 7h17M3.5 12h17M3.5 17h17"/></symbol>
<symbol id="i-doc" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3.5h8l4 4v13H6z"/><path d="M14 3.5v4h4"/><path d="M9 12h6M9 16h6"/></symbol>
<symbol id="i-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></symbol>
</svg>"""

def arrow():
    return '<svg class="arw" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h15"/><path d="M13 6l6 6-6 6"/></svg>'


IMG_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "img")
PHOTO_EXT = (".jpg", ".jpeg", ".png", ".webp")

CREDITS_PATH = os.path.join(ROOT, "build", "photo-credits.json")
CREDITS = json.load(open(CREDITS_PATH, encoding="utf-8")) if os.path.exists(CREDITS_PATH) else {}


def credit_line(pid, lang):
    """Short attribution for CC BY / CC BY-SA photography, per licence terms."""
    c = CREDITS.get(pid) or {}
    if not c.get("credit_required"):
        return ""
    who, lic, src = c.get("author", ""), c.get("licence", ""), c.get("source", "")
    label = "الصورة" if lang == "ar" else "Photo"
    txt = "%s: %s, %s, via %s" % (label, who, lic, src) if lang == "ar" else "%s: %s, %s, via %s" % (label, who, lic, src)
    return '<p class="photo-credit" dir="ltr">%s</p>' % esc(txt)


def photo_for(pid):
    """Drop assets/img/products/<product-id>.jpg to replace the botanical plate with a photo."""
    for ext in PHOTO_EXT:
        f = os.path.join(IMG_ROOT, "products", pid + ext)
        if os.path.exists(f):
            return pid + ext
    return None

def photo_tag(pre, ph, alt, cls=""):
    return '<img class="%s" src="%sassets/img/products/%s" alt="%s" decoding="async">' % (
        cls, pre, ph, esc(alt))

def type_plate(p, lang):
    """No photograph: the botanical name set as the panel, no drawing."""
    return ('<div class="type-plate"><span class="tp-latin" dir="ltr">%s</span></div>'
            % esc(p["latin_name"]))

def about_photo(lang):
    pre = "../" if lang == "en" else ""
    alt = ("كركديه مجفف سائب في دفعة جاهزة للتصدير" if lang == "ar" else "Dried hibiscus in bulk, a lot ready for export")
    return '<img class="about-photo" src="%sassets/img/site/hibiscus-export.jpg" alt="%s" loading="lazy" decoding="async">' % (pre, esc(alt))

def fayoum_photo(lang):
    """Why-Fayoum panel: a real photograph of farming in Fayoum, with its CC credit."""
    pre = "../" if lang == "en" else ""
    alt = ("حصاد القمح في الفيوم" if lang == "ar" else "Wheat harvest in Fayoum")
    c = CREDITS.get("fayoum-fields") or {}
    img = '<img class="about-photo" src="%sassets/img/site/fayoum-fields.jpg" alt="%s" loading="lazy" decoding="async">' % (pre, esc(alt))
    credit = '<figcaption class="photo-credit" dir="ltr">%s: %s, %s, via %s</figcaption>' % (
        "الصورة" if lang == "ar" else "Photo", esc(c.get("author", "")), esc(c.get("licence", "")), esc(c.get("source", "")))
    return img, credit


def card(p, lang):
    pre = "../" if lang == "en" else ""
    t = T[lang]
    primary, secondary = pname(p, lang), pname(p, "en" if lang == "ar" else "ar")
    sec_cls = " ar-name" if lang == "en" else ""
    return """
      <li class="card-item" data-section="%(section)s">
        <a class="card" href="product-%(id)s.html" data-search="%(search)s">
          <div class="card-media%(tint)s">
            %(plate)s
            <span class="badge">%(badge)s</span>%(phnote)s
          </div>
          <div class="card-body">
            <div class="card-name"><h3>%(primary)s</h3><span class="en-name%(sec_cls)s"%(secdir)s>%(secondary)s</span></div>
            <div class="card-latin latin" dir="ltr">%(latin)s</div>
            <div class="card-foot"><span class="part">%(part)s</span><span class="q">%(quote)s %(arrow)s</span></div>
          </div>
        </a>
      </li>""" % dict(
        section=p["section"], pre=pre, id=p["id"],
        search=esc((p["arabic_name"] + " " + p["english_name"] + " " + p["latin_name"] + " " + sec_name(p, lang)).lower()),
        tint=((" tint-" + ("a", "b", "c", "d")[abs(hash(p["id"])) % 4]) if not photo_for(p["id"]) else ""),
        plate=(photo_tag(pre, photo_for(p["id"]), ("%s — صورة المنتج" % p["arabic_name"]) if lang == "ar" else "%s — product photograph" % p["english_name"])
               if photo_for(p["id"]) else type_plate(p, lang)),
        phnote="",
        badge=origin_badge(p, lang),
        primary=esc(primary), secondary=esc(secondary), sec_cls=sec_cls,
        secdir=' dir="rtl"' if lang == "en" else "",
        latin=esc(p["latin_name"]), part=esc(part_of(p, lang)), quote=("عرض سعر" if lang == "ar" else "Quote"), arrow=arrow())

def footer(lang, path):
    t = T[lang]
    pre = "../" if lang == "en" else ""
    lp = ""
    nav = "".join('<li><a href="%s%s">%s</a></li>' % (lp, h, l[0 if lang == "ar" else 1]) for h, *l in NAV)
    secs = "".join('<li><a href="%sproducts.html#%s">%s</a></li>' % (lp, k, v[0 if lang == "ar" else 1]) for k, v in SECTIONS.items())
    return """
<footer class="site-footer" id="contact">
  <div class="wrap">
    <div class="footer-in">
      <div class="footer-brand">
        <div class="brand">
          %(mark)s
          <span class="brand-txt sr-only">
            <span class="brand-ar"%(ardir)s>%(brand)s</span>
            <span class="brand-en">%(brand_en)s</span>
          </span>
        </div>
        <p>%(tagline)s</p>
      </div>
      <div class="f-col"><h2 class="f-h">%(site)s</h2><ul>%(nav)s<li><a href="contact.html">%(contact_page)s</a></li></ul></div>
      <div class="f-col"><h2 class="f-h">%(sections)s</h2><ul>%(secs)s</ul></div>
      <div class="f-col"><h2 class="f-h">%(contact)s</h2><ul>
        <li>%(address)s</li>
        <li><a href="tel:+201001357319" dir="ltr">0100 135 7319</a></li>
        <li><a href="mailto:universalherbsadel@gmail.com" dir="ltr">universalherbsadel@gmail.com</a></li>
        <li><a href="https://wa.me/201001357319" target="_blank" rel="noopener">%(whatsapp)s</a></li>
      </ul></div>
    </div>
    <div class="footer-bottom">
      <span>%(rights)s</span>
      <span>%(note)s</span>
      <div class="lang-switch">
        <a href="%(self_ar)s"%(ar_on)s lang="ar" hreflang="ar">AR</a>
        <a href="%(self_en)s"%(en_on)s lang="en" hreflang="en">EN</a>
      </div>
    </div>
  </div>
</footer>
</body>
</html>
""" % dict(ardir=' dir="rtl"' if lang == "en" else "", mark=brand_mark("../" if lang == "en" else "", on_dark=True),
           brand=t["brand"], brand_en=t["brand_en"],
           tagline=("شركة تصدير أعشاب وتوابل وصموغ وبقوليات من مدينة الفيوم، مصر. تأسست 2025." if lang == "ar"
                    else "Exporter of herbs, spices, gums and food crops from Fayoum City, Egypt. Established 2025."),
           site=t["site"], nav=nav, contact_page=("اتصل بنا" if lang == "ar" else "Contact"), sections=t["sections"], secs=secs,
           contact=t["contact"], address=t["address"], ph=t["ph"], whatsapp=t["whatsapp"], rights=t["rights"], note=t["footer_note"],
           pre=pre, self_ar=("" if lang == "ar" else "../") + path, self_en=("en/" if lang == "ar" else "") + path,
           ar_on=' class="on" aria-current="page"' if lang == "ar" else "",
           en_on=' class="on" aria-current="page"' if lang == "en" else "")

def page_hero(lang, eyebrow, h1, lead, crumb=None):
    crumbs = ""
    if crumb:
        crumbs = '<nav class="crumbs" aria-label="%s">%s</nav>' % ("مسار التصفح" if lang == "ar" else "Breadcrumb", crumb)
    return """
<section class="page-hero">
  <div class="wrap">
    %(crumbs)s
    <div class="page-hero-in">
      <div class="eyebrow"><span dir="ltr">%(eyebrow)s</span></div>
      <h1>%(h1)s</h1>
      <p class="page-lead">%(lead)s</p>
    </div>
  </div>
</section>
""" % dict(crumbs=crumbs, eyebrow=esc(eyebrow), h1=h1, lead=lead)

def quote_band(lang):
    if lang == "ar":
        h, p = "أرسل احتياجك، ونرسل لك عرض سعر مكتوب", "المنتج، الكمية التقريبية، التعبئة المطلوبة، وميناء الوصول — يكفي هذا لنرسل لك عرضاً كاملاً."
        fine, wa, btn = "الأسعار لا تُنشر على الموقع — كل طلب يُسعَّر على حدة.", "مراسلة على واتساب", "اطلب عرض سعر"
    else:
        h, p = "Tell us what you need, and we send a written quotation", "The product, an approximate quantity, the packing you want and your destination port — that is enough for a full offer."
        fine, wa, btn = "Prices are not published — every enquiry is quoted individually.", "Message us on WhatsApp", "Request a quote"
    return """
<section class="quote-band">
  <div class="wrap quote-in">
    <h2>%(h)s</h2>
    <p>%(p)s</p>
    <div class="row">
      <a class="btn btn-primary" href="contact.html">%(btn)s %(arrow)s</a>
      <a class="btn btn-ghost" href="https://wa.me/201001357319" target="_blank" rel="noopener">%(wa)s</a>
    </div>
    <div class="fine">%(fine)s</div>
  </div>
</section>
""" % dict(h=h, p=p, btn=btn, arrow=arrow(), wa=wa, fine=fine)

# ---------------------------------------------------------------- art
def hero_bg(lang):
    """Botanical line shapes behind the hero: cream on the deep green, kept off the text."""
    def umbel(x, y, rot, sc):
        return ('<g transform="translate(%s %s) rotate(%s) scale(%s)">'
                '<path d="M0 132C-2 88 2 44 0 0"/>'
                '<path d="M0 0-52-30M0 0-30-46M0 0-8-54M0 0 16-52M0 0 40-40M0 0 56-24"/>'
                '<circle cx="-52" cy="-30" r="3.4"/><circle cx="-30" cy="-46" r="3.4"/>'
                '<circle cx="-8" cy="-54" r="3.4"/><circle cx="16" cy="-52" r="3.4"/>'
                '<circle cx="40" cy="-40" r="3.4"/><circle cx="56" cy="-24" r="3.4"/></g>') % (x, y, rot, sc)

    def sprig(x, y, rot, sc):
        return ('<g transform="translate(%s %s) rotate(%s) scale(%s)">'
                '<path d="M0 150C7 104 3 50 0 0"/>'
                '<path d="M0 42c-27-3-44-17-48-40 25 3 44 15 48 40Z"/>'
                '<path d="M0 76c27-3 44-17 48-40-25 3-44 15-48 40Z"/>'
                '<path d="M0 110c-24-3-39-15-43-35 23 3 39 13 43 35Z"/></g>') % (x, y, rot, sc)

    def frond(x, y, rot, sc):
        needles = "".join('<path d="M0 %d l%s %d"/>' % (t, -26 if i % 2 else 26, -14) for i, t in enumerate(range(18, 168, 18)))
        return ('<g transform="translate(%s %s) rotate(%s) scale(%s)">'
                '<path d="M0 186C15 132 11 62 0 0"/>%s</g>') % (x, y, rot, sc, needles)

    def ear(x, y, rot, sc):
        seeds = "".join('<path d="M0 %d c%s -6 %s -12 %s -18"/>' % (t, -12 if i % 2 else 12, -16 if i % 2 else 16, -18 if i % 2 else 18)
                        for i, t in enumerate(range(16, 150, 22)))
        return ('<g transform="translate(%s %s) rotate(%s) scale(%s)">'
                '<path d="M0 168C4 116 2 54 0 0"/>%s</g>') % (x, y, rot, sc, seeds)

    def flower(x, y, rot, sc):
        petals = "".join('<path d="M0 0c-31-15-45-44-34-73 27 7 43 31 34 73Z" transform="rotate(%d)"/>' % a
                         for a in (0, 72, 144, 216, 288))
        return ('<g transform="translate(%s %s) rotate(%s) scale(%s)">%s'
                '<circle cx="0" cy="0" r="7"/><path d="M0 8C2 34 0 56 0 78"/></g>') % (x, y, rot, sc, petals)

    def pods(x, y, rot, sc):
        pod = "".join('<ellipse cx="%d" cy="%d" rx="9" ry="5" transform="rotate(-28 %d %d)"/>' % (dx, dy, dx, dy)
                      for dx, dy in ((-14, 34), (14, 52), (-13, 72), (14, 90), (-12, 110)))
        return ('<g transform="translate(%s %s) rotate(%s) scale(%s)">'
                '<path d="M0 148C3 100 1 50 0 0"/>%s</g>') % (x, y, rot, sc, pod)

    wide_en = "".join([
        sprig(46, 96, 14, 0.9),
        umbel(392, 118, 6, 0.62),
        ear(676, 74, -18, 0.6),
        frond(44, 852, -8, 0.95),
        pods(300, 806, 10, 0.8),
        ear(700, 858, 8, 0.7),
        flower(1396, 118, 0, 0.6),
        frond(1402, 846, 190, 0.7),
    ])
    narrow_en = "".join([
        sprig(18, 34, 10, 0.5),
        umbel(392, 118, -8, 0.42),
        pods(30, 690, 8, 0.45),
        flower(372, 640, 0, 0.4),
    ])
    if lang == "ar":
        wide = '<g transform="translate(1440 0) scale(-1 1)">%s</g>' % wide_en
        narrow = '<g transform="translate(390 0) scale(-1 1)">%s</g>' % narrow_en
    else:
        wide, narrow = wide_en, narrow_en
    return ('<div class="hero-bg" aria-hidden="true">'
            '<svg class="wide" viewBox="0 0 1440 860" preserveAspectRatio="xMidYMid slice" focusable="false">'
            '<g stroke="#F4EEDF" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.15" opacity=".17">%s</g></svg>'
            '<svg class="narrow" viewBox="0 0 390 760" preserveAspectRatio="xMidYMid slice" focusable="false">'
            '<g stroke="#F4EEDF" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.1" opacity=".15">%s</g></svg></div>'
            ) % (wide, narrow)


def hero_art():
    return """<svg class="art" viewBox="0 0 500 540" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
<g stroke="#8B7850" fill="none" stroke-linecap="round" stroke-linejoin="round">
<circle cx="252" cy="280" r="196" stroke-width="1" opacity=".28"/><circle cx="252" cy="280" r="150" stroke-width="1" opacity=".16"/>
<path d="M252 505c-24-72 18-128 0-202s20-132 0-206" stroke-width="1.7" opacity=".8"/>
<g stroke-width="1.2" opacity=".72"><path d="M252 300c-40-6-66-30-70-64 38 2 66 24 70 64Z"/><path d="M252 236c40-6 66-30 70-64-38 2-66 24-70 64Z"/><path d="M252 372c-40-6-66-30-70-64 38 2 66 24 70 64Z"/><path d="M252 436c40-6 66-30 70-64-38 2-66 24-70 64Z"/><path d="M252 168c-38-4-62-26-66-58 36 2 62 22 66 58Z"/><path d="M252 112c-2-24 12-40 38-44-2 24-16 40-38 44Z"/></g>
<g stroke-width="1" opacity=".45"><path d="M252 505c40 22 96 30 150 22"/><circle cx="418" cy="520" r="3"/><circle cx="446" cy="510" r="2.2"/><circle cx="70" cy="196" r="2.4"/></g>
</g></svg>"""

def fields_art():
    return """<svg class="art" viewBox="0 0 600 480" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
<defs><pattern id="rows" width="96" height="40" patternUnits="userSpaceOnUse"><path d="M0 20Q24 8 48 20T96 20" fill="none" stroke="#A99368" stroke-width="1.1" opacity=".5"/></pattern></defs>
<rect width="600" height="480" fill="url(#rows)"/>
<g fill="none" stroke="#8B7850" opacity=".55"><path d="M300 60v120" stroke-width="1.2"/><circle cx="300" cy="150" r="46" stroke-width="1"/><path d="M60 400c120-26 360-26 480 0" stroke-width="1.2"/></g></svg>"""


def export_art(lang):
    f = os.path.join(IMG_ROOT, "site", "hibiscus-export.jpg")
    if os.path.exists(f):
        alt = ("كركديه مجفف سائب على مشمع تجفيف قبل التعبئة" if lang == "ar"
               else "Bulk dried hibiscus on a drying sheet before packing")
        return '<img src="%sassets/img/site/hibiscus-export.jpg" alt="%s" loading="lazy" decoding="async">' % ("../" if lang == "en" else "", esc(alt))
    return port_art()

def port_art():
    return """<svg class="art" viewBox="0 0 600 380" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
<g fill="none" stroke="#8B7850" stroke-linecap="round" stroke-linejoin="round">
<path d="M0 300h600" stroke-width="1.2" opacity=".45"/>
<path d="M0 330q30 -8 60 0t60 0 60 0 60 0 60 0 60 0 60 0 60 0 60 0 60 0" stroke-width="1" opacity=".3"/>
<path d="M150 300l30 -34h60l30 34" stroke-width="1.3"/><path d="M180 266v-18h60v18" stroke-width="1.1" opacity=".7"/>
<path d="M420 300l22 -26h44l22 26" stroke-width="1.3" opacity=".8"/>
<path d="M300 120v120" stroke-width="1.1" opacity=".5"/><circle cx="300" cy="110" r="18" stroke-width="1" opacity=".6"/>
<path d="M120 150h60M120 170h60M120 190h44" stroke-width="1" opacity=".35"/>
</g></svg>"""

# ---------------------------------------------------------------- pages
def products_section_block(lang, section, products, show_head=True, index=False):
    t = T[lang]
    pre = "../" if lang == "en" else ""
    cards = "".join(card(p, lang) for p in products)
    head = ""
    if show_head:
        head = """
      <div class="group-head">
        <h2>%s</h2><span class="rule"></span>
        <span class="count">%d %s</span>
      </div>""" % (SECTIONS[section][0 if lang == "ar" else 1], len(products), "صنف" if lang == "ar" else "products")
    return """
    <section class="group" id="%(section)s" aria-labelledby="h-%(section)s">
      %(head)s
      <ul class="grid" data-grid="%(section)s">%(cards)s</ul>
    </section>""" % dict(section=section, head=head, cards=cards)

def build_home(lang):
    t = T[lang]
    pre = "../" if lang == "en" else ""
    if lang == "ar":
        h1 = "أعشاب وتوابل وبقوليات من <em>الفيوم</em>"
        lead = ("أعشاب وتوابل وصموغ من الفيوم، تُفرز وتُعبأ عندنا، وتُشحن بالحاوية الكاملة.")
        ctas = ('<a class="btn btn-primary" href="contact.html">اطلب عرض سعر %s</a>'
                '<a class="btn btn-ghost" href="products.html">تصفح الكتالوج</a>') % arrow()
        meta = "<span>الفيوم، مصر</span><i></i><span>تصدير إلى المغرب والسعودية</span><i></i><span>الحد الأدنى: حاوية 40 قدم</span>"
        trust = [("i-sprout", "مزارعنا في الفيوم", "زراعة وحصاد تحت إشرافنا"),
                 ("i-pin", "مصادر مختارة", "كل صنف مكتوب عليه مصدره"),
                 ("i-box", "حاوية 40 قدم", "الحد الأدنى للطلب"),
                 ("i-ship", "ثلاثة موانئ", "بورسعيد · السفاجا · الإسكندرية"),
                 ("i-globe", "المغرب والسعودية", "ومفتوحون لكل الدول")]
        sec_lead = ("ريحان ونعناع وبردقوش وبابونج وبقدونس وشمر من مزارعنا وشبكة مزارعي الفيوم، وكركديه من أسوان والسودان، "
                    "وكمون وكزبرة وينسون، وصموغ وراتنجات وحنة. تسعة وعشرون صنفاً في خمسة أقسام، كل صنف مكتوب عليه الجزء "
                    "المتداول ومصدره، والمواصفات تُرسل مع عرض السعر.")
        about_h = "الفيوم: أرض زراعية، ومزارعون نعرفهم بالاسم"
        about_p = ("يونيفرسال هيربس للتصدير شركة مقرها مدينة الفيوم، تأسست في 2025، تعمل على محصولات مزارعها الخاصة "
                   "وشبكة من المزارعين المحليين. والكركديه والصموغ والراتنجات ليست محصول الفيوم: نأتي بها من مصادر "
                   "في أسوان والسودان والصومال، ونكتب ذلك على كل صنف بدلاً من أن نخلطه بمحصولنا.")
        qual = [("01", "من الحقل إلى الحاوية", "نجهّز كل دفعة بمواصفات مكتوبة: الجزء المستخدم، درجة الفرز، الرطوبة، والتعبئة."),
                ("02", "سجل لكل دفعة", "المزرعة، تاريخ الحصاد، الفرز، والتعبئة — مكتوبة ومرتبطة بالشحنة."),
                ("03", "مستندات عند الطلب", "أوراق الشحن والمستندات المطلوبة تُجهَّز مع كل عرض سعر.")]
        about_btn, qual_btn = "عن الشركة", "الجودة والتتبع"
    else:
        h1 = "Herbs, spices and pulses from <em>Fayoum</em>"
        lead = ("Herbs, spices and gums from Fayoum, graded and packed here, shipped by the full container.")
        ctas = ('<a class="btn btn-primary" href="contact.html">Request a quote %s</a>'
                '<a class="btn btn-ghost" href="products.html">See the catalogue</a>') % arrow()
        meta = "<span>Fayoum, Egypt</span><i></i><span>Exporting to Morocco &amp; Saudi Arabia</span><i></i><span>Minimum order: 1 &times; 40ft container</span>"
        trust = [("i-sprout", "Fayoum farms", "Grown and harvested by us"),
                 ("i-pin", "Selected sources", "Every product states its origin"),
                 ("i-box", "1 &times; 40ft container", "Minimum order"),
                 ("i-ship", "Three ports", "Port Said · Safaga · Alexandria"),
                 ("i-globe", "Morocco &amp; Saudi Arabia", "Open to buyers in every country")]
        sec_lead = ("Basil, spearmint, marjoram, chamomile, parsley and fennel from our own farms and grower network; hibiscus "
                    "from Aswan and Sudan; cumin, coriander and anise; gums, resins and henna. Twenty-nine products in five "
                    "sections, each one stating its part traded and its origin, the specification travelling with the quotation.")
        about_h = "Fayoum: farmland, and growers we know by name"
        about_p = ("Universal Herbs for Export is based in Fayoum City, established in 2025, working the crops of our own "
                   "farms and of a network of local growers. The hibiscus, the gums and the resins are not Fayoum crops: "
                   "they come from sources in Aswan, Sudan and Somalia, and every product says so rather than borrowing "
                   "the farm's name.")
        qual = [("01", "Field to container", "Each lot is prepared to a written specification: plant part, grade, moisture and packing."),
                ("02", "A record per batch", "Farm, harvest date, grading and packing, written down and tied to the shipment."),
                ("03", "Documents on request", "Shipping and export documents are prepared with every quotation.")]
        about_btn, qual_btn = "About the company", "Quality &amp; traceability"

    groups = "".join(products_section_block(lang, s, [p for p in DATA if p["section"] == s])
                     for s in SECTION_ORDER)
    trust_html = "".join("""
    <div class="trust-item"><svg width="21" height="21" aria-hidden="true"><use href="#%s"/></svg>
      <div><b>%s</b><span>%s</span></div></div>""" % (icon, b, s) for icon, b, s in trust)
    qual_html = "".join("""
        <div class="point"><span class="n">%s</span><div><b>%s</b><span>%s</span></div></div>""" % q for q in qual)

    doc = head(lang, ("يونيفرسال هيربس للتصدير — أعشاب وتوابل وصموغ من الفيوم" if lang == "ar" else
                      "Universal Herbs for Export — herbs, spices and gums from Fayoum"),
               ("تصدير الأعشاب والتوابل والصموغ والبقوليات من الفيوم، مصر. حاوية 40 قدم، شحن من بورسعيد والسفاجا والإسكندرية." if lang == "ar" else
                "Egyptian exporter of herbs, spices, gums and food crops from Fayoum. Full 40ft containers from Port Said, Safaga and Alexandria."),
               "index.html", SPRITE)
    doc += header(lang, "index.html")
    doc += """
<main id="main">
<section class="hero">%(bg)s
  <div class="wrap hero-in">
    <div>
      <div class="eyebrow"><span dir="ltr">Fayoum &middot; Egypt</span></div>
      <h1>%(h1)s</h1>
      <p class="hero-lead">%(lead)s</p>
      <div class="hero-cta">%(ctas)s</div>
      <div class="hero-meta">%(meta)s</div>
    </div>
    <div class="hero-visual hero-photo"><img src="%(pre)sassets/img/site/hero-fennel.jpg" alt="%(hero_alt)s" decoding="async"><div class="hero-tag">%(tag)s</div></div>
  </div>
</section>

<section class="trust" aria-label="%(trust_label)s">
  <div class="wrap trust-in">%(trust)s</div>
</section>

<section class="section" id="catalogue">
  <div class="wrap">
    <div class="section-head">
      <div><div class="eyebrow"><span dir="ltr">Catalogue</span></div><h2>%(cat_h)s</h2></div>
      <p class="lead">%(sec_lead)s</p>
    </div>
    %(groups)s
    <div class="group-foot"><a class="btn btn-outline" href="products.html">%(all)s %(arrow)s</a></div>
  </div>
</section>

<section class="section about" id="about">
  <div class="wrap about-in">
    <div class="about-art about-art--photo">%(fields)s</div>
    <div>
      <div class="eyebrow"><span dir="ltr">Origin</span></div>
      <h2>%(about_h)s</h2>
      <p>%(about_p)s</p>
      <div class="points">%(qual)s</div>
      <p class="more"><a class="btn btn-outline" href="about.html">%(about_btn)s</a> <a class="btn btn-link" href="quality.html">%(qual_btn)s %(arrow)s</a></p>
    </div>
  </div>
</section>
%(quote)s
</main>
%(footer)s""" % dict(h1=h1, lead=lead, ctas=ctas, meta=meta, bg="", art=hero_art(), tag=("<b>شمر</b> من مزارع الفيوم" if lang == "ar" else "<b>Fennel</b> from our Fayoum farms"),
                     pre=("../" if lang == "en" else ""),
                     hero_alt=("شمر مجفف في طبق فخاري، دفعة جاهزة للتصدير" if lang == "ar" else "Dried fennel in a terracotta bowl, a lot ready for export"),
                     trust_label="لماذا نحن" if lang == "ar" else "Why us", trust=trust_html,
                     cat_h="محاصيلنا" if lang == "ar" else "What we supply", sec_lead=sec_lead, groups=groups,
                     all=t["all"], arrow=arrow(), fields=about_photo(lang), about_h=about_h, about_p=about_p,
                     qual=qual_html, about_btn=about_btn, qual_btn=qual_btn, quote=quote_band(lang), footer=footer(lang, "index.html"))
    return doc

def build_products(lang):
    t = T[lang]
    if lang == "ar":
        h1 = "الكتالوج"
        lead = "تسعة وعشرون صنفاً في خمسة أقسام. صفِّ حسب القسم أو ابحث بالاسم العربي أو الإنجليزي أو الاسم العلمي."
        chips = [("all", "كل المنتجات")] + [(k, v[0]) for k, v in SECTIONS.items()]
        search_ph = "اكتب اسم المنتج…"
    else:
        h1 = "The catalogue"
        lead = "Twenty-nine products in five sections. Filter by section, or search by English, Arabic or botanical name."
        chips = [("all", "All products")] + [(k, v[1]) for k, v in SECTIONS.items()]
        search_ph = "Type a product name…"
    chip_html = "".join('<button type="button" class="chip-btn%s" data-filter="%s" aria-pressed="%s">%s</button>'
                        % (" on" if k == "all" else "", k, "true" if k == "all" else "false", label) for k, label in chips)
    groups = "".join(products_section_block(lang, s, [p for p in DATA if p["section"] == s]) for s in SECTION_ORDER)
    doc = head(lang, ("الكتالوج — يونيفرسال هيربس" if lang == "ar" else "Catalogue — Universal Herbs"),
               ("كل منتجات يونيفرسال هيربس: أعشاب وتوابل وبذور وصموغ، مع القسم والجزء المتداول." if lang == "ar" else
                "The full Universal Herbs catalogue: herbs, spices, seeds and gums, with section and part traded."),
               "products.html", SPRITE)
    doc += header(lang, "products.html")
    doc += """
<main id="main">
%(hero)s
<section class="section products-index">
  <div class="wrap">
    <div class="filter-bar">
      <div class="filter-row" role="group" aria-label="%(filter_label)s">%(chips)s</div>
      <div class="search-row">
        <label class="sr-only" for="q">%(search_label)s</label>
        <input id="q" type="search" placeholder="%(search_ph)s" autocomplete="off" aria-describedby="q-hint">
        <span id="q-hint" class="sr-only">%(search)s</span>
      </div>
    </div>
    <p class="no-results" id="no-results" hidden>%(no_results)s</p>
    %(groups)s
  </div>
</section>
%(quote)s
</main>
<script>
(function(){
  var q = document.getElementById('q');
  var chips = [].slice.call(document.querySelectorAll('.chip-btn'));
  var items = [].slice.call(document.querySelectorAll('.card-item'));
  var groups = [].slice.call(document.querySelectorAll('.group'));
  var none = document.getElementById('no-results');
  var state = {filter: 'all', text: ''};
  function apply(){
    var shown = 0;
    items.forEach(function(li){
      var okSection = state.filter === 'all' || li.getAttribute('data-section') === state.filter;
      var link = li.querySelector('.card');
      var okText = !state.text || (link.getAttribute('data-search') || '').indexOf(state.text) !== -1;
      var show = okSection && okText;
      li.hidden = !show;
      if (show) shown++;
    });
    groups.forEach(function(g){
      var any = g.querySelector('.card-item:not([hidden])');
      g.hidden = !any;
    });
    none.hidden = shown !== 0;
  }
  chips.forEach(function(b){
    b.addEventListener('click', function(){
      chips.forEach(function(x){ x.classList.remove('on'); x.setAttribute('aria-pressed','false'); });
      b.classList.add('on'); b.setAttribute('aria-pressed','true');
      state.filter = b.getAttribute('data-filter');
      apply();
    });
  });
  q.addEventListener('input', function(){
    state.text = q.value.trim().toLowerCase();
    apply();
  });
})();
</script>
%(footer)s""" % dict(hero=page_hero(lang, "Catalogue", h1, lead), filter_label=t["filter_label"], chips=chip_html,
                     search_label=t["search_label"], search_ph=esc(search_ph), search=t["search"], no_results=t["no_results"],
                     groups=groups, quote=quote_band(lang), footer=footer(lang, "products.html"))
    return doc

def build_product(p, lang):
    t = T[lang]
    name = pname(p, lang)
    crumb = ('<a href="index.html">%s</a><span class="sep">/</span><a href="products.html">%s</a><span class="sep">/</span><span class="here">%s</span>'
             % (t["home"], t["products"], esc(name)))
    if lang == "ar":
        tail = "تُفرز وتُعبأ بمواصفات مكتوبة لكل شحنة، والحد الأدنى للطلب حاوية 40 قدم كاملة."
        desc = "%s — %s. %s" % (name, part_of(p, lang), tail)
        chips = [part_of(p, lang), origin_badge(p, lang), "حاوية 40 قدم"]
        spec_title, spec_lead = "بيانات المنتج", "الإطار الثابت لكل صنف. الأرقام والدرجات تُتفق لكل شحنة وتُكتب في عرض السعر."
        note_label = "ملاحظة"
        rel_title = "منتجات أخرى في نفس القسم"
        all_btn = "كل المنتجات"
        rows = [("الاسم العلمي", '<span class="latin" dir="ltr">%s</span>' % esc(p["latin_name"])),
                ("الاسم التجاري", esc(p["english_name"])),
                ("الجزء المتداول", esc(part_of(p, lang))),
                ("أشكال التوريد", esc(form_of(p, lang))),
                ("المصدر", esc(p["origin_claim_ar"] or p["origin_claim"])),
                ("التعبئة", "25 كجم أكياس ورقية متعددة الطبقات · 20 كجم كراتين · أو بحسب طلب المشتري"),
                ("الحد الأدنى للطلب", "حاوية 40 قدم كاملة"),
                ("الشحن", "بورسعيد · السفاجا · الإسكندرية"),
                ("التتبع", "سجل لكل دفعة: المزرعة، تاريخ الحصاد، الفرز، التعبئة")]
        steps = [("01", "أرسل طلبك", "المنتج، الكمية التقريبية، التعبئة المطلوبة، وميناء الوصول."),
                 ("02", "عرض سعر مكتوب", "نرد بالمواصفات والتعبئة والسعر ومدة التحضير في مستند واحد."),
                 ("03", "التحضير والشحن", "نجهّز الدفعة ونحمّل الحاوية من الميناء المتفق عليه.")]
        cta = "اطلب عرض سعر"
    else:
        tail = "Graded and packed to a written specification for each shipment; minimum order is one full 40ft container."
        desc = "%s — %s. %s" % (name, part_of(p, "en"), tail)
        chips = [part_of(p, lang), origin_badge(p, lang), "40ft container"]
        spec_title, spec_lead = "Product data", "The fixed frame for this product. Figures and grades are agreed for each shipment and written into the quotation."
        note_label = "Note"
        rel_title = "More in this section"
        all_btn = "All products"
        rows = [("Botanical name", '<span class="latin">%s</span>' % esc(p["latin_name"])),
                ("Trade name", esc(p["english_name"])),
                ("Part traded", esc(part_of(p, lang))),
                ("Traded form", esc(form_of(p, lang))),
                ("Origin", esc(p["origin_claim"])),
                ("Packing", "25 kg multi-wall paper bags &middot; 20 kg cartons &middot; or to the buyer's request"),
                ("Minimum order", "1 full 40ft container"),
                ("Shipping", "Port Said &middot; Safaga &middot; Alexandria"),
                ("Traceability", "A record per lot: farm, harvest date, grading, packing")]
        steps = [("01", "Send your enquiry", "Product, approximate quantity, the packing you want and your destination port."),
                 ("02", "Written quotation", "We reply with specification, packing, price and preparation time in one document."),
                 ("03", "Preparation &amp; shipping", "We prepare the lot and load the container at the agreed port.")]
        cta = "Request a quote"
    rows_html = "".join('<div class="spec-row"><dt>%s</dt><dd>%s</dd></div>' % r for r in rows)
    note = p.get("notes_en" if lang == "en" else "notes")
    note_html = ('<div class="note-box"><b>%s</b><p>%s</p></div>' % (note_label, esc(note))) if note else ""
    steps_html = "".join('<div class="step"><div class="n">%s</div><h3>%s</h3><p>%s</p></div>' % s for s in steps)
    same = [x for x in DATA if x["section"] == p["section"] and x["id"] != p["id"]][:3]
    rel = "".join(card(x, lang) for x in same)
    doc = head(lang, ("%s — يونيفرسال هيربس" % name if lang == "ar" else "%s — Universal Herbs" % name),
               desc, "product-%s.html" % p["id"], SPRITE,
               og_image=("assets/img/products/%s" % photo_for(p["id"])) if photo_for(p["id"]) else "")
    doc += header(lang, "product-%s.html" % p["id"])
    doc += """
<main id="main">
<div class="wrap">%(hero)s</div>
<section class="p-hero">
  <div class="wrap p-hero-in">
    <figure class="p-fig"><div class="p-media%(mcls)s">%(plate)s</div>%(phnote)s</figure>
    <div class="p-head">
      <div class="eyebrow"><span dir="ltr">%(section)s</span></div>
      <h1>%(name)s</h1>
      <div class="p-latin latin"%(ldir)s>%(latin)s</div>
      <p class="p-desc">%(desc)s</p>
      <div class="p-chips">%(chips)s</div>
      <div class="p-cta"><a class="btn btn-green" href="contact.html">%(cta)s %(arrow)s</a>
        <a class="btn btn-outline" href="products.html">%(all)s</a></div>
    </div>
  </div>
</section>

<section class="spec-wrap">
  <div class="wrap">
    <div class="spec-grid">
      <div class="spec-intro">
        <div class="eyebrow"><span dir="ltr">Specification</span></div>
        <h2>%(spec_title)s</h2>
        <p>%(spec_lead)s</p>
        %(note)s
      </div>
      <dl class="spec">%(rows)s</dl>
    </div>
  </div>
</section>

<section class="process">
  <div class="wrap">
    <div class="eyebrow"><span dir="ltr">How to order</span></div>
    <h2>%(proc_h)s</h2>
    <div class="steps">%(steps)s</div>
  </div>
</section>

<section class="related">
  <div class="wrap">
    <div class="section-head">
      <div><div class="eyebrow"><span dir="ltr">%(rel_eb)s</span></div><h2>%(rel_title)s</h2></div>
      <a class="btn btn-outline" href="products.html">%(all)s</a>
    </div>
    <ul class="grid">%(rel)s</ul>
  </div>
</section>
%(quote)s
</main>
%(footer)s""" % dict(hero='<nav class="crumbs" aria-label="%s">%s</nav>' % ("مسار التصفح" if lang == "ar" else "Breadcrumb", crumb),
                     plate=(photo_tag("../" if lang == "en" else "", photo_for(p["id"]), ("%s — صورة المنتج" % p["arabic_name"]) if lang == "ar" else "%s — product photograph" % p["english_name"])
                            if photo_for(p["id"]) else type_plate(p, lang)),
                     mcls=("" if photo_for(p["id"]) else " p-media--type"),
                     phnote=credit_line(p["id"], lang),
                     img=t["img"], section=esc(SECTIONS[p["section"]][1]), name=esc(name),
                     ldir=' dir="ltr"' if lang == "ar" else "", latin=esc(p["latin_name"]), desc=esc(desc),
                     chips="".join('<span class="chip">%s</span>' % c for c in chips), cta=cta, arrow=arrow(),
                     all=all_btn, spec_title=spec_title, spec_lead=spec_lead, note=note_html, rows=rows_html,
                     proc_h=("من الطلب إلى الحاوية" if lang == "ar" else "From enquiry to container"), steps=steps_html,
                     rel_eb="Also in this section" if lang == "en" else "من نفس القسم", rel_title=rel_title, rel=rel,
                     quote=quote_band(lang), footer=footer(lang, "product-%s.html" % p["id"]))
    return doc

# ---------------------------------------------------------------- inner pages
def simple_page(lang, path, title, desc, body):
    return head(lang, title, desc, path, SPRITE) + header(lang, path) + '\n<main id="main">\n' + body + quote_band(lang) + '</main>\n' + footer(lang, path)

def build_about(lang):
    if lang == "ar":
        body = page_hero(lang, "About", "شركة تصدير من مدينة الفيوم",
            "يونيفرسال هيربس للتصدير تأسست في 2025 في مدينة الفيوم، وتعمل على محصولات مزارعها وشبكة مزارعي المحافظة، مع مصادر مختارة لما لا يُزرع في الفيوم.") + """
<section class="section">
  <div class="wrap about-in">
    <div>
      <div class="eyebrow"><span dir="ltr">Who we are</span></div>
      <h2>شركة صغيرة، تعرف كل صنف بالاسم</h2>
      <p>نحن شركة تصدير مقرها مدينة الفيوم، تأسست في 2025. نعمل على محصولات مزارعنا الخاصة وشبكة من المزارعين المحليين في المحافظة، ونشتري الباقي من مصادر مختارة نعرفها بالاسم.</p>
      <p>لا نبيع قوائم طويلة بلا تفاصيل. كل صنف في الكتالوج مكتوب عليه الجزء المتداول ومصدره، والمواصفات تُتفق لكل شحنة وتُكتب في عرض السعر قبل أن تتحرك أي حاوية.</p>
      <div class="points">
        <div class="point"><span class="n">01</span><div><b>مزارعنا</b><span>ريحان، نعناع، بردقوش، بابونج، بقدونس، ليمون جراس، كمون، كراوية، شمر، ينسون وكزبرة.</span></div></div>
        <div class="point"><span class="n">02</span><div><b>شبكة المزارعين</b><span>مزارعون في المحافظة نتعامل معهم مباشرة، ونعرف أرضهم ومحصولهم.</span></div></div>
        <div class="point"><span class="n">03</span><div><b>ما لا نزرعه</b><span>الكركديه والصموغ والراتنجات والحنة والجوجوبا من مصادر خارج الفيوم، ونكتب ذلك بوضوح.</span></div></div>
      </div>
      <p class="more"><a class="btn btn-outline" href="why-fayoum.html">لماذا الفيوم</a></p>
    </div>
    <div class="about-art about-art--photo">%(fields)s</div>
  </div>
</section>""" % dict(fields=about_photo(lang))
        title = "عن الشركة — يونيفرسال هيربس"
        desc = "يونيفرسال هيربس للتصدير: شركة تصدير أعشاب وتوابل وصموغ من مدينة الفيوم، مصر، تأسست 2025."
    else:
        body = page_hero(lang, "About", "An export company from Fayoum City",
            "Universal Herbs for Export was established in 2025 in Fayoum City, working the crops of our own farms and of a network of growers in the governorate, with selected sources for what Fayoum does not grow.") + """
<section class="section">
  <div class="wrap about-in">
    <div>
      <div class="eyebrow"><span>Who we are</span></div>
      <h2>A small company that knows every product by name</h2>
      <p>We are an export company based in Fayoum City, established in 2025. We work the crops of our own farms and of a network of local growers, and we buy the rest from selected sources we can name.</p>
      <p>We do not sell long lists without detail. Every product in the catalogue states its part traded and where it comes from, and the specification is agreed per shipment and written into the quotation before any container moves.</p>
      <div class="points">
        <div class="point"><span class="n">01</span><div><b>Our farms</b><span>Basil, spearmint, marjoram, chamomile, parsley, lemongrass, cumin, caraway, fennel, anise and coriander.</span></div></div>
        <div class="point"><span class="n">02</span><div><b>The grower network</b><span>Growers across the governorate we deal with directly, whose land and crop we know.</span></div></div>
        <div class="point"><span class="n">03</span><div><b>What we do not grow</b><span>Hibiscus, gums, resins, henna and jojoba come from sources outside Fayoum, and we say so plainly.</span></div></div>
      </div>
      <p class="more"><a class="btn btn-outline" href="why-fayoum.html">Why Fayoum</a></p>
    </div>
    <div class="about-art about-art--photo">%(fields)s</div>
  </div>
</section>""" % dict(fields=about_photo(lang))
        title = "About — Universal Herbs"
        desc = "Universal Herbs for Export: an exporter of herbs, spices and gums based in Fayoum City, Egypt, established 2025."
    return simple_page(lang, "about.html", title, desc, body)

def build_why(lang):
    if lang == "ar":
        cards = [("المناخ", "منخفض تحيط به الصحراء، شمس قوية ورطوبة منخفضة معظم العام. هذا يجعل التجفيف الطبيعي ممكناً، ويقلل فرص التلف بعد الحصاد."),
                 ("الأرض والمياه", "أرض زراعية قديمة يسقيها بحر يوسف وبحيرة قارون، وتُزرع على مدار السنة بمحاصيل متنوعة."),
                 ("المزارعون", "زراعة الأعشاب هنا تقليد متوارث: حصاد في التوقيت المناسب، تجفيف في الظل أو الشمس، وفرز يدوي.")]
        body = page_hero(lang, "Origin", "لماذا الفيوم",
            "الفيوم منخفض زراعي جنوب غرب القاهرة تحيط به الصحراء، يسقيه بحر يوسف وبحيرة قارون. مناخ جاف وشمس قوية، وأرض زُرعت بالأعشاب والحبوب قروناً.") + """
<section class="section">
  <div class="wrap">
    <div class="split">
      <div class="prose">
        <div class="eyebrow"><span dir="ltr">The place</span></div>
        <h2>منخفض واحد، ومحصول مختلف</h2>
        <p>الفيوم ليست واحة رملية؛ هي منخفض زراعي واسع تحيط به الصحراء من كل الجهات، يدخله بحر يوسف من النيل ويمر ببحيرة قارون. هذا الموقع يعطيها شيئاً لا يوجد في الساحل: شمس قوية، هواء جاف، وتربة مستقرة.</p>
        <p>للمحاصيل الطبية والعطرية هذه الظروف مهمة قبل الزراعة نفسها: النبات الذي يُحصَد في جو جاف يصل إلى المجفف أسرع، ويحتفظ باللون والزيت العطري أكثر مما لو قُطع في رطوبة عالية.</p>
      </div>
      <figure class="art-cell"><div class="about-art tall about-art--photo">%(fields)s</div>%(fields_credit)s</figure>
    </div>
    <div class="cards3">%(cards)s</div>
    <div class="note-box wide"><b>ما لا يُزرع في الفيوم</b>
      <p>الكركديه محصول أسوان والصعيد والسودان، والصموغ والراتنجات تأتي من السودان والصومال وعُمان واليمن، والجوجوبا محصول زيتي صناعي. لا نضع عليها اسم الفيوم، بل نكتب المصدر على كل صفحة منتج.</p></div>
    <p class="more"><a class="btn btn-outline" href="products.html">الكتالوج كامل</a> <a class="btn btn-link" href="quality.html">كيف نتابع الجودة %(arrow)s</a></p>
  </div>
</section>""" % dict(fields=fayoum_photo(lang)[0], fields_credit=fayoum_photo(lang)[1],
                      cards="".join('<div class="mini-card"><h3>%s</h3><p>%s</p></div>' % c for c in cards),
                      arrow=arrow())
        title = "لماذا الفيوم — يونيفرسال هيربس"
        desc = "الفيوم: منخفض زراعي بمناخ جاف وشمس قوية، وتقليد قديم في زراعة الأعشاب. لماذا يهم هذا المشتري."
    else:
        cards = [("Climate", "A desert-ringed depression: strong sun and low humidity for most of the year. Natural drying is practical and post-harvest loss is lower."),
                 ("Land and water", "Old agricultural land watered by the Bahr Yusuf canal and Lake Qarun, cropped all year round."),
                 ("The growers", "Herb growing here is a handed-down craft: harvest at the right moment, dry in shade or sun, sort by hand.")]
        body = page_hero(lang, "Origin", "Why Fayoum",
            "Fayoum is an agricultural depression south-west of Cairo, ringed by desert and watered by the Bahr Yusuf canal and Lake Qarun. Dry air, strong sun, and land that has grown herbs and grain for centuries.") + """
<section class="section">
  <div class="wrap">
    <div class="split">
      <div class="prose">
        <div class="eyebrow"><span>The place</span></div>
        <h2>One depression, a different crop</h2>
        <p>Fayoum is not a sand oasis. It is a wide agricultural basin with desert on every side, fed from the Nile through the Bahr Yusuf canal and draining into Lake Qarun. That position gives it what the coast does not: strong sun, dry air and steady soil.</p>
        <p>For medicinal and aromatic crops those conditions matter before the farming even starts. A plant cut in dry weather reaches the drier sooner and holds its colour and volatile oil better than one cut in humid air.</p>
      </div>
      <figure class="art-cell"><div class="about-art tall about-art--photo">%(fields)s</div>%(fields_credit)s</figure>
    </div>
    <div class="cards3">%(cards)s</div>
    <div class="note-box wide"><b>What Fayoum does not grow</b>
      <p>Hibiscus belongs to Aswan, Upper Egypt and Sudan. The gums and resins come from Sudan, Somalia, Oman and Yemen, and jojoba is an industrial oilseed. We do not put the Fayoum name on them; the source is written on every product page.</p></div>
    <p class="more"><a class="btn btn-outline" href="products.html">See the catalogue</a> <a class="btn btn-link" href="quality.html">How we follow quality %(arrow)s</a></p>
  </div>
</section>""" % dict(fields=fayoum_photo(lang)[0], fields_credit=fayoum_photo(lang)[1],
                      cards="".join('<div class="mini-card"><h3>%s</h3><p>%s</p></div>' % c for c in cards),
                      arrow=arrow())
        title = "Why Fayoum — Universal Herbs"
        desc = "Fayoum: a desert-ringed agricultural depression with dry air and strong sun, and a long craft of herb growing. Why that matters to a buyer."
    return simple_page(lang, "why-fayoum.html", title, desc, body)

def build_quality(lang):
    if lang == "ar":
        steps = [("01", "المزرعة والحصاد", "نتفق على موعد الحصاد وطريقة القطع قبل أسبوع من التنفيذ، ونستلم في نفس اليوم."),
                 ("02", "الفرز والتدقيق", "فرز للشوائب والأجزاء غير المطلوبة، وتدقيق للرطوبة واللون أمام المشرف."),
                 ("03", "العينات", "نحتفظ بعينة من كل دفعة قبل التعبئة، ونرسل عينات للمشتري عند الطلب."),
                 ("04", "التعبئة والتحميل", "تعبئة بالوزن المتفق عليه، وتحميل الحاوية مع صور وتاريخ لكل خطوة.")]
        rec = ["اسم المزرعة وصاحبها", "تاريخ الحصاد وطريقة التجفيف", "درجة الفرز والرطوبة المقاسة",
               "الوزن الصافي وعدد العبوات", "تاريخ التعبئة ورقم الحاوية"]
        docs = ["فاتورة تجارية وقائمة تعبئة", "شهادة منشأ", "شهادة صحة نباتية", "بوليصة شحن",
                "مستندات إضافية يطلبها المشتري، تُذكر في عرض السعر"]
        body = page_hero(lang, "Quality", "الجودة والتتبع",
            "من الحقل إلى الحاوية: خطوات مكتوبة، وسجل لكل دفعة. الجودة عندنا إجراءات وورق، لا شعارات على الصفحة.") + """
<section class="section">
  <div class="wrap">
    <div class="eyebrow"><span dir="ltr">Farm to port</span></div>
    <h2>أربع خطوات، وسجل واحد</h2>
    <div class="steps four">%(steps)s</div>
  </div>
</section>
<section class="section alt">
  <div class="wrap split">
    <div>
      <div class="eyebrow"><span dir="ltr">Batch record</span></div>
      <h2>ماذا يحتوي سجل الدفعة</h2>
      <p>كل دفعة تُسجَّل قبل أن تُغادر المخزن. السجل يبقى عندنا، ونسخة منه تُرسل مع مستندات الشحنة.</p>
      <ul class="ticks">%(rec)s</ul>
    </div>
    <div>
      <div class="eyebrow"><span dir="ltr">Documents</span></div>
      <h2>المستندات المتاحة</h2>
      <p>تُجهَّز مع عرض السعر، ويُتفق على الإضافي منها قبل التحميل.</p>
      <ul class="ticks">%(docs)s</ul>
    </div>
  </div>
</section>
""" % dict(steps="".join('<div class="step"><div class="n">%s</div><h3>%s</h3><p>%s</p></div>' % s for s in steps),
                      rec="".join('<li>%s</li>' % x for x in rec), docs="".join('<li>%s</li>' % x for x in docs),
                      fig_alt=("دفعة ورق مجفف قبل الفرز والتعبئة" if lang == "ar" else "A dried-leaf lot before grading and packing"),
                      fig_cap=("صورة دفعة: المادة الورقية المجففة قبل الفرز والتعبئة." if lang == "ar"
                               else "A lot photo: dried leaf before grading and packing."))
        title = "الجودة والتتبع — يونيفرسال هيربس"
        desc = "كيف نتابع الجودة من الحقل إلى الحاوية: فرز، عينات، سجل لكل دفعة، ومستندات عند الطلب."
    else:
        steps = [("01", "Farm and harvest", "Harvest date and cutting method agreed a week ahead; we receive the same day."),
                 ("02", "Grading and checks", "Foreign matter and off-parts removed; moisture and colour checked in front of the supervisor."),
                 ("03", "Samples", "A sample of every lot is kept before packing, and sent to the buyer on request."),
                 ("04", "Packing and loading", "Packed to the agreed weight and loaded with photos and a date at every step.")]
        rec = ["Farm name and grower", "Harvest date and drying method", "Grade and measured moisture",
               "Net weight and number of units", "Packing date and container number"]
        docs = ["Commercial invoice and packing list", "Certificate of origin", "Phytosanitary certificate", "Bill of lading",
                "Any further document the buyer asks for, named in the quotation"]
        body = page_hero(lang, "Quality", "Quality and traceability",
            "Field to container: written steps and a record per lot. Quality here is procedure and paperwork, not badges on a page.") + """
<section class="section">
  <div class="wrap">
    <div class="eyebrow"><span>Farm to port</span></div>
    <h2>Four steps, one record</h2>
    <div class="steps four">%(steps)s</div>
  </div>
</section>
<section class="section alt">
  <div class="wrap split">
    <div>
      <div class="eyebrow"><span>Batch record</span></div>
      <h2>What a batch record holds</h2>
      <p>Every lot is written down before it leaves the store. The record stays with us, and a copy travels with the shipment documents.</p>
      <ul class="ticks">%(rec)s</ul>
    </div>
    <div>
      <div class="eyebrow"><span>Documents</span></div>
      <h2>Documents available</h2>
      <p>Prepared with the quotation; anything extra is agreed before loading.</p>
      <ul class="ticks">%(docs)s</ul>
    </div>
  </div>
</section>
""" % dict(steps="".join('<div class="step"><div class="n">%s</div><h3>%s</h3><p>%s</p></div>' % s for s in steps),
                      rec="".join('<li>%s</li>' % x for x in rec), docs="".join('<li>%s</li>' % x for x in docs),
                      fig_alt=("دفعة ورق مجفف قبل الفرز والتعبئة" if lang == "ar" else "A dried-leaf lot before grading and packing"),
                      fig_cap=("صورة دفعة: المادة الورقية المجففة قبل الفرز والتعبئة." if lang == "ar"
                               else "A lot photo: dried leaf before grading and packing."))
        title = "Quality and traceability — Universal Herbs"
        desc = "How we follow quality from field to container: grading, samples, a record per lot, and documents on request."
    return simple_page(lang, "quality.html", title, desc, body)

def build_export(lang):
    if lang == "ar":
        packs = [("25 كجم", "أكياس ورقية متعددة الطبقات، مناسبة للأعشاب والتوابل."),
                 ("20 كجم", "كراتين مقواة، للأسواق التي تطلب وحدات أصغر."),
                 ("حسب الطلب", "تعبئة خاصة أو علامة المشتري، تُتفق في عرض السعر.")]
        ports = [("بورسعيد", "البحر المتوسط — مدخل قناة السويس"),
                 ("الإسكندرية", "البحر المتوسط — أكبر ميناء تجاري مصري"),
                 ("السفاجا", "البحر الأحمر — أسواق الخليج وآسيا")]
        docs = ["فاتورة تجارية وقائمة تعبئة", "شهادة منشأ", "شهادة صحة نباتية", "بوليصة شحن", "أي مستند إضافي يُتفق عليه مسبقاً"]
        body = page_hero(lang, "Export", "التصدير والشحن",
            "الحد الأدنى للطلب حاوية 40 قدم كاملة، من بورسعيد أو السفاجا أو الإسكندرية، إلى المغرب والسعودية وأي سوق يفتح بابه.") + """
<section class="section">
  <div class="wrap">
    <div class="eyebrow"><span dir="ltr">Packing</span></div>
    <h2>التعبئة</h2>
    <div class="cards3">%(packs)s</div>
    <div class="eyebrow mt"><span dir="ltr">Ports</span></div>
    <h2>ثلاثة موانئ</h2>
    <div class="cards3">%(ports)s</div>
    <div class="port-art">%(art)s</div>
    <div class="split mt">
      <div>
        <div class="eyebrow"><span dir="ltr">Timing</span></div>
        <h2>مدة التحضير</h2>
        <p>تُحدَّد في عرض السعر بحسب المحصول والدرجة والموسم، وتُكتب كتاريخ تحميل متفق عليه قبل تثبيت الطلب.</p>
        <p>الأسعار وشروط الدفع تُتفق لكل شحنة على حدة.</p>
      </div>
      <div>
        <div class="eyebrow"><span dir="ltr">Documents</span></div>
        <h2>مستندات الشحنة</h2>
        <ul class="ticks">%(docs)s</ul>
      </div>
    </div>
  </div>
</section>""" % dict(packs="".join('<div class="mini-card"><h3>%s</h3><p>%s</p></div>' % c for c in packs),
                      ports="".join('<div class="mini-card"><h3>%s</h3><p>%s</p></div>' % c for c in ports),
                      art=export_art(lang), docs="".join('<li>%s</li>' % x for x in docs))
        title = "التصدير والشحن — يونيفرسال هيربس"
        desc = "حاوية 40 قدم، تعبئة 25 كجم أو 20 كجم، شحن من بورسعيد والسفاجا والإسكندرية، ومستندات الشحنة."
    else:
        packs = [("25 kg", "Multi-wall paper bags, for herbs and spices."),
                 ("20 kg", "Reinforced cartons, for markets that want smaller units."),
                 ("To request", "Own packing or the buyer's label, agreed in the quotation.")]
        ports = [("Port Said", "Mediterranean — at the mouth of the Suez Canal"),
                 ("Alexandria", "Mediterranean — Egypt's largest commercial port"),
                 ("Safaga", "Red Sea — for Gulf and Asian markets")]
        docs = ["Commercial invoice and packing list", "Certificate of origin", "Phytosanitary certificate", "Bill of lading", "Any further document agreed in advance"]
        body = page_hero(lang, "Export", "Export and shipping",
            "Minimum order is one full 40ft container, shipped from Port Said, Safaga or Alexandria, to Morocco and Saudi Arabia and any market that opens its door.") + """
<section class="section">
  <div class="wrap">
    <div class="eyebrow"><span>Packing</span></div>
    <h2>Packing</h2>
    <div class="cards3">%(packs)s</div>
    <div class="eyebrow mt"><span>Ports</span></div>
    <h2>Three ports</h2>
    <div class="cards3">%(ports)s</div>
    <div class="port-art">%(art)s</div>
    <div class="split mt">
      <div>
        <div class="eyebrow"><span>Timing</span></div>
        <h2>Lead time</h2>
        <p>Confirmed in the quotation, according to the crop, the grade and the season, and written as an agreed loading date before the order is fixed.</p>
        <p>Prices and payment terms are agreed per shipment.</p>
      </div>
      <div>
        <div class="eyebrow"><span>Documents</span></div>
        <h2>Shipment documents</h2>
        <ul class="ticks">%(docs)s</ul>
      </div>
    </div>
  </div>
</section>""" % dict(packs="".join('<div class="mini-card"><h3>%s</h3><p>%s</p></div>' % c for c in packs),
                      ports="".join('<div class="mini-card"><h3>%s</h3><p>%s</p></div>' % c for c in ports),
                      art=export_art(lang), docs="".join('<li>%s</li>' % x for x in docs))
        title = "Export and shipping — Universal Herbs"
        desc = "40ft containers, 25 kg bags or 20 kg cartons, shipped from Port Said, Safaga and Alexandria, with shipment documents."
    return simple_page(lang, "export.html", title, desc, body)

def build_contact(lang):
    opts = "".join('<option value="%s">%s</option>' % (esc(p["id"]), esc(pname(p, lang))) for p in DATA)
    if lang == "ar":
        labels = dict(name="الاسم", company="الشركة", country="الدولة", product="المنتج", qty="الكمية التقريبية",
                      pack="التعبئة المطلوبة", port="ميناء الوصول", msg="رسالتك", send="إرسال الطلب",
                      note="عند الإرسال يفتح النموذج تطبيق البريد لديك برسالة جاهزة إلى universalherbsadel@gmail.com تحمل هذه الحقول. إن لم يفتح، استخدم البريد أو واتساب المجاورين.",
                      reach="طرق التواصل", map="الموقع على الخريطة", form_h="نموذج الطلب", form_p="كل ما نحتاجه لنجهّز لك عرضاً هو هذه الحقول. الحقول المعلَّمة بـ * مطلوبة.",
                      ph_map="موقع الشركة على الخريطة", map_link="افتح الموقع على خرائط جوجل")
        body = page_hero(lang, "Contact", "اطلب عرض سعر",
            "املأ الحقول وسنعود إليك بعرض مكتوب: المواصفات، التعبئة، السعر، ومدة التحضير.") + """
<section class="section" id="form">
  <div class="wrap contact-grid">
    <div>
      <div class="eyebrow"><span dir="ltr">Enquiry</span></div>
      <h2>%(form_h)s</h2>
      <p class="muted">%(form_p)s</p>
      <form class="qform" action="mailto:universalherbsadel@gmail.com" method="post" enctype="text/plain" data-quote-form novalidate>
        <div class="field"><label for="f-name">%(name)s *</label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
        <div class="field"><label for="f-company">%(company)s</label><input id="f-company" name="company" type="text" autocomplete="organization"></div>
        <div class="field"><label for="f-country">%(country)s *</label><input id="f-country" name="country" type="text" autocomplete="country-name" required></div>
        <div class="field"><label for="f-product">%(product)s *</label><select id="f-product" name="product" required>
          <option value="">—</option>%(opts)s<option value="other">%(other)s</option></select></div>
        <div class="field"><label for="f-qty">%(qty)s</label><input id="f-qty" name="quantity" type="text" inputmode="text" placeholder="—"></div>
        <div class="field"><label for="f-pack">%(pack)s</label><input id="f-pack" name="packing" type="text"></div>
        <div class="field"><label for="f-port">%(port)s *</label><input id="f-port" name="port" type="text" required></div>
        <div class="field wide"><label for="f-msg">%(msg)s</label><textarea id="f-msg" name="message" rows="5"></textarea></div>
        <div class="field wide"><button class="btn btn-green" type="submit">%(send)s</button>
          <p class="form-note">%(note)s</p></div>
      </form>
<script>
(function(){
  var NL = String.fromCharCode(10);
  var WA = 'https://wa.me/201001357319';
  var MAIL = 'universalherbsadel@gmail.com';
  var form = document.querySelector('[data-quote-form]');
  if (!form) return;
  var isAr = (document.documentElement.lang || '').indexOf('ar') === 0;
  form.addEventListener('submit', function(e){
    e.preventDefault();
    if (!form.checkValidity()) { form.reportValidity(); return; }
    var lines = [], product = '';
    [].slice.call(form.querySelectorAll('input, select, textarea')).forEach(function(f){
      if (!f.value) return;
      var box = f.closest('.field'), lab = box && box.querySelector('label');
      var name = lab ? lab.textContent.replace(/[* ]+$/, '').trim() : f.name;
      if (f.name === 'product') { var o = f.options[f.selectedIndex]; product = o ? o.text.trim() : ''; }
      lines.push(name + ': ' + f.value);
    });
    var subject = (isAr ? 'طلب عرض سعر' : 'Quote request') + (product ? ' - ' + product : '');
    var intro = isAr ? 'طلب عرض سعر من موقع يونيفرسال هيربس' : 'Quote request from the Universal Herbs website';
    var body = intro + NL + NL + lines.join(NL);
    var mail = 'mailto:' + MAIL + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    var wa = WA + '?text=' + encodeURIComponent(subject + NL + NL + body);
    var note = form.querySelector('.form-note');
    if (note) {
      note.innerHTML = (isAr ? 'اختر طريقة الإرسال: ' : 'Choose how to send it: ')
        + '<a class="send-wa" href="' + wa + '" target="_blank" rel="noopener">' + (isAr ? 'واتساب' : 'WhatsApp') + '</a>'
        + ' &middot; <a class="send-mail" href="' + mail + '">' + (isAr ? 'البريد الإلكتروني' : 'email') + '</a>';
    }
    window.open(wa, '_blank', 'noopener');
  });
})();
</script>
    </div>
    <aside class="contact-side">
      <h2>%(reach)s</h2>
      <ul class="contact-list">
        <li><span class="lab">%(addr)s</span><span>دائري الفيوم، محافظة الفيوم، مصر</span></li>
        <li><span class="lab">%(phone)s</span><a href="tel:+201001357319" dir="ltr">0100 135 7319</a></li>
        <li><span class="lab">%(email)s</span><a href="mailto:universalherbsadel@gmail.com" dir="ltr">universalherbsadel@gmail.com</a></li>
        <li><span class="lab">%(wa)s</span><a href="https://wa.me/201001357319" target="_blank" rel="noopener" dir="ltr">0100 135 7319</a></li>
      </ul>
      <a class="map-embed" href="https://www.google.com/maps/search/?api=1&amp;query=Fayoum+Ring+Road,+Fayoum,+Egypt" target="_blank" rel="noopener">
        <img src="%(pre)sassets/img/site/fayoum-map.jpg" alt="%(ph_map)s" width="900" height="900" loading="lazy" decoding="async">
        <span class="map-credit">© OpenStreetMap contributors</span>
      </a>
      <p class="map-link"><a href="https://www.google.com/maps/search/?api=1&amp;query=Fayoum+Ring+Road,+Fayoum,+Egypt" target="_blank" rel="noopener">%(map_link)s</a></p>
    </aside>
  </div>
</section>""" % dict(form_h=labels["form_h"], form_p=labels["form_p"], name=labels["name"], company=labels["company"],
                      country=labels["country"], product=labels["product"], other=("منتج آخر" ), qty=labels["qty"],
                      pack=labels["pack"], port=labels["port"], msg=labels["msg"], send=labels["send"], note=labels["note"],
                      opts=opts, reach=labels["reach"], addr="العنوان", phone=labels["name"] and "الهاتف", email="البريد",
                      wa="واتساب", ph_map=labels["ph_map"], map_link=labels["map_link"], pre=("" if lang == "ar" else "../"))
        title = "اتصل بنا — يونيفرسال هيربس"
        desc = "اطلب عرض سعر: الاسم، الشركة، الدولة، المنتج، الكمية، التعبئة، وميناء الوصول."
    else:
        labels = dict(form_h="Enquiry form", form_p="These fields are all we need to prepare an offer. Fields marked * are required.",
                      note="Sending opens your mail app with these fields ready in a message to universalherbsadel@gmail.com. If nothing opens, use the email or WhatsApp links beside the form.",
                      reach="How to reach us", ph_map="Find us on the map", map_link="Open the location in Google Maps")
        body = page_hero(lang, "Contact", "Request a quote",
            "Fill in the fields and we come back with a written offer: specification, packing, price and preparation time.") + """
<section class="section" id="form">
  <div class="wrap contact-grid">
    <div>
      <div class="eyebrow"><span>Enquiry</span></div>
      <h2>%(form_h)s</h2>
      <p class="muted">%(form_p)s</p>
      <form class="qform" action="mailto:universalherbsadel@gmail.com" method="post" enctype="text/plain" data-quote-form novalidate>
        <div class="field"><label for="f-name">Name *</label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
        <div class="field"><label for="f-company">Company</label><input id="f-company" name="company" type="text" autocomplete="organization"></div>
        <div class="field"><label for="f-country">Country *</label><input id="f-country" name="country" type="text" autocomplete="country-name" required></div>
        <div class="field"><label for="f-product">Product *</label><select id="f-product" name="product" required>
          <option value="">—</option>%(opts)s<option value="other">Other / several products</option></select></div>
        <div class="field"><label for="f-qty">Approximate quantity</label><input id="f-qty" name="quantity" type="text"></div>
        <div class="field"><label for="f-pack">Packing required</label><input id="f-pack" name="packing" type="text"></div>
        <div class="field"><label for="f-port">Destination port *</label><input id="f-port" name="port" type="text" required></div>
        <div class="field wide"><label for="f-msg">Message</label><textarea id="f-msg" name="message" rows="5"></textarea></div>
        <div class="field wide"><button class="btn btn-green" type="submit">Send enquiry</button>
          <p class="form-note">%(note)s</p></div>
      </form>
<script>
(function(){
  var NL = String.fromCharCode(10);
  var WA = 'https://wa.me/201001357319';
  var MAIL = 'universalherbsadel@gmail.com';
  var form = document.querySelector('[data-quote-form]');
  if (!form) return;
  var isAr = (document.documentElement.lang || '').indexOf('ar') === 0;
  form.addEventListener('submit', function(e){
    e.preventDefault();
    if (!form.checkValidity()) { form.reportValidity(); return; }
    var lines = [], product = '';
    [].slice.call(form.querySelectorAll('input, select, textarea')).forEach(function(f){
      if (!f.value) return;
      var box = f.closest('.field'), lab = box && box.querySelector('label');
      var name = lab ? lab.textContent.replace(/[* ]+$/, '').trim() : f.name;
      if (f.name === 'product') { var o = f.options[f.selectedIndex]; product = o ? o.text.trim() : ''; }
      lines.push(name + ': ' + f.value);
    });
    var subject = (isAr ? 'طلب عرض سعر' : 'Quote request') + (product ? ' - ' + product : '');
    var intro = isAr ? 'طلب عرض سعر من موقع يونيفرسال هيربس' : 'Quote request from the Universal Herbs website';
    var body = intro + NL + NL + lines.join(NL);
    var mail = 'mailto:' + MAIL + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    var wa = WA + '?text=' + encodeURIComponent(subject + NL + NL + body);
    var note = form.querySelector('.form-note');
    if (note) {
      note.innerHTML = (isAr ? 'اختر طريقة الإرسال: ' : 'Choose how to send it: ')
        + '<a class="send-wa" href="' + wa + '" target="_blank" rel="noopener">' + (isAr ? 'واتساب' : 'WhatsApp') + '</a>'
        + ' &middot; <a class="send-mail" href="' + mail + '">' + (isAr ? 'البريد الإلكتروني' : 'email') + '</a>';
    }
    window.open(wa, '_blank', 'noopener');
  });
})();
</script>
    </div>
    <aside class="contact-side">
      <h2>%(reach)s</h2>
      <ul class="contact-list">
        <li><span class="lab">Address</span><span>Fayoum Ring Road, Fayoum Governorate, Egypt</span></li>
        <li><span class="lab">Phone</span><a href="tel:+201001357319">0100 135 7319</a></li>
        <li><span class="lab">Email</span><a href="mailto:universalherbsadel@gmail.com">universalherbsadel@gmail.com</a></li>
        <li><span class="lab">WhatsApp</span><a href="https://wa.me/201001357319" target="_blank" rel="noopener">Message us on WhatsApp</a></li>
      </ul>
      <a class="map-embed" href="https://www.google.com/maps/search/?api=1&amp;query=Fayoum+Ring+Road,+Fayoum,+Egypt" target="_blank" rel="noopener">
        <img src="%(pre)sassets/img/site/fayoum-map.jpg" alt="%(ph_map)s" width="900" height="900" loading="lazy" decoding="async">
        <span class="map-credit">© OpenStreetMap contributors</span>
      </a>
      <p class="map-link"><a href="https://www.google.com/maps/search/?api=1&amp;query=Fayoum+Ring+Road,+Fayoum,+Egypt" target="_blank" rel="noopener">%(map_link)s</a></p>
    </aside>
  </div>
</section>""" % dict(form_h=labels["form_h"], form_p=labels["form_p"], note=labels["note"], opts=opts, reach=labels["reach"], ph_map=labels["ph_map"], map_link=labels["map_link"], pre=("" if lang == "ar" else "../"))
        title = "Contact — Universal Herbs"
        desc = "Request a quote: name, company, country, product, quantity, packing and destination port."
    return simple_page(lang, "contact.html", title, desc, body)

def build_faq(lang):
    if lang == "ar":
        qa = [("ما هو الحد الأدنى للطلب؟", "حاوية 40 قدم كاملة. لا نبيع أقل من ذلك للتصدير، لأن التحميل والوثائق تُحسب لكل حاوية."),
              ("ما مدة التحضير؟", "تُحدَّد في عرض السعر بحسب المحصول والدرجة والموسم، وتُكتب كتاريخ تحميل متفق عليه قبل تثبيت الطلب."),
              ("كيف تُدفع الشحنة؟", "شروط الدفع تُتفق لكل طلب وتُكتب في عرض السعر. لا نطلب أي دفع على الموقع."),
              ("هل يمكن الحصول على عينة؟", "نعم، عند الطلب. تكلفة الشحن تُتفق مع الطلب نفسه، وتُخصم من قيمة الشحنة عند تأكيدها."),
              ("ما المستندات التي ترسلها مع الشحنة؟", "فاتورة تجارية وقائمة تعبئة، شهادة منشأ، شهادة صحة نباتية، وبوليصة شحن. أي مستند إضافي يُذكر في عرض السعر."),
              ("ما شروط الشحن؟", "الشحن من بورسعيد أو السفاجا أو الإسكندرية. شروط التجارة الدولية (إنكوترمز) تُتفق في عرض السعر."),
              ("هل الأسعار معروضة على الموقع؟", "لا. كل طلب يُسعَّر على حدة لأن السعر يتبع المحصول والدرجة والتعبئة وميناء الوصول."),
              ("هل كل المنتجات من الفيوم؟", "لا. الأعشاب والتوابل المزروعة عندنا من الفيوم، أما الكركديه والصموغ والراتنجات والحنة والجوجوبا فمن مصادر أخرى مكتوبة على صفحة كل منتج.")]
        body = page_hero(lang, "FAQ", "أسئلة يطرحها المشترون",
            "الحد الأدنى، مدة التحضير، الدفع، العينات، المستندات، وشروط الشحن. إن لم تجد سؤالك، اكتبه في نموذج العرض.") + """
<section class="section">
  <div class="wrap narrow">
    <div class="faq">%(qa)s</div>
  </div>
</section>""" % dict(qa="".join('<details class="faq-item"><summary>%s</summary><div class="faq-body"><p>%s</p></div></details>' % x for x in qa))
        title = "أسئلة شائعة — يونيفرسال هيربس"
        desc = "أسئلة المشترين: الحد الأدنى للطلب، مدة التحضير، الدفع، العينات، المستندات، وشروط الشحن."
    else:
        qa = [("What is the minimum order?", "One full 40ft container. We do not ship smaller export lots, because loading and documents are counted per container."),
              ("What is the lead time?", "Confirmed in the quotation according to the crop, the grade and the season, and written as an agreed loading date before the order is fixed."),
              ("How is a shipment paid for?", "Payment terms are agreed per order and written into the quotation. Nothing is paid through this website."),
              ("Can I get a sample?", "Yes, on request. Courier cost is agreed with the request and deducted from the order when it is confirmed."),
              ("Which documents travel with the shipment?", "Commercial invoice and packing list, certificate of origin, phytosanitary certificate and bill of lading. Any further document is named in the quotation."),
              ("What are the shipping terms?", "Shipped from Port Said, Safaga or Alexandria. Incoterms are agreed in the quotation."),
              ("Are prices shown on the site?", "No. Every enquiry is quoted individually, because price follows the crop, the grade, the packing and the destination port."),
              ("Is everything grown in Fayoum?", "No. The herbs and spices we grow are Fayoum crops. Hibiscus, gums, resins, henna and jojoba come from other sources, stated on each product page.")]
        body = page_hero(lang, "FAQ", "Questions importers ask",
            "Minimum order, lead time, payment, samples, documents and shipping terms. If your question is not here, put it in the quote form.") + """
<section class="section">
  <div class="wrap narrow">
    <div class="faq">%(qa)s</div>
  </div>
</section>""" % dict(qa="".join('<details class="faq-item"><summary>%s</summary><div class="faq-body"><p>%s</p></div></details>' % x for x in qa))
        title = "FAQ — Universal Herbs"
        desc = "Importer questions: minimum order, lead time, payment, samples, documents and shipping terms."
    return simple_page(lang, "faq.html", title, desc, body)

# ---------------------------------------------------------------- main
def main():
    os.makedirs(os.path.join(ROOT, "en"), exist_ok=True)
    pages = []
    for lang in ("ar", "en"):
        for p in DATA: p["_lang"] = lang
        out = (lambda name: os.path.join(ROOT, name)) if lang == "ar" else (lambda name: os.path.join(ROOT, "en", name))
        build = {
            "index.html": build_home(lang),
            "products.html": build_products(lang),
            "about.html": build_about(lang),
            "why-fayoum.html": build_why(lang),
            "quality.html": build_quality(lang),
            "export.html": build_export(lang),
            "contact.html": build_contact(lang),
            "faq.html": build_faq(lang),
        }
        for p in DATA:
            build["product-%s.html" % p["id"]] = build_product(p, lang)
        for name, doc in build.items():
            with open(out(name), "w", encoding="utf-8") as f:
                f.write(doc)
            pages.append(out(name))

    # robots.txt and sitemap.xml: every page, both languages, with hreflang pairs
    names = ["index.html", "products.html", "why-fayoum.html", "quality.html", "export.html",
             "about.html", "contact.html", "faq.html"] + ["product-%s.html" % p["id"] for p in DATA]
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % SITE_URL)
    rows = []
    for n in names:
        ar, en = SITE_URL + n, SITE_URL + "en/" + n
        alts = ('<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
                '<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
                '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>') % (ar, en, ar)
        for loc in (ar, en):
            rows.append("<url><loc>%s</loc>%s</url>" % (loc, alts))
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n%s\n</urlset>\n' % "\n".join(rows))
    print("wrote %d pages, sitemap.xml (%d urls), robots.txt" % (len(pages), len(rows)))

if __name__ == "__main__":
    main()
