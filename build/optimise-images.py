#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recompress the site's photographs in place.

Long edge max 1400px, JPEG quality ~82, metadata stripped, filenames unchanged
so no HTML has to change. Target: under about 200 KB per file.

Run: python3 build/optimise-images.py
"""
import os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = [os.path.join(ROOT, "assets", "img", "products"), os.path.join(ROOT, "assets", "img", "site")]
MAX_EDGE = 1400
TARGET = 200 * 1024          # soft ceiling per file
TARGET_SITE = 210 * 1024     # full-bleed photos sit larger on the page
QUALITY = 82
# The map is fine line art on raster: keep more quality so street names stay legible.
SPECIAL = {"fayoum-map.jpg": 82}


def optimise(path, target=TARGET):
    before = os.path.getsize(path)
    im = Image.open(path)
    im = im.convert("RGB")
    w, h = im.size
    scale = min(1.0, MAX_EDGE / float(max(w, h)))
    if scale < 1.0:
        im = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
    name = os.path.basename(path)
    q = SPECIAL.get(name, QUALITY)
    im.save(path, "JPEG", quality=q, optimize=True, progressive=True, subsampling="4:2:0")
    # Over target at full quality: keep the quality and step the long edge down instead,
    # which holds up far better at card size than a low-quality full-size encode.
    if os.path.getsize(path) > target:
        for edge in (1200, 1050, 900, 800, 700):
            tw, th = im.size
            sc = min(1.0, edge / float(max(tw, th)))
            im2 = im.resize((max(1, round(tw * sc)), max(1, round(th * sc))), Image.LANCZOS)
            im2.save(path, "JPEG", quality=q, optimize=True, progressive=True, subsampling="4:2:0")
            if os.path.getsize(path) <= target:
                break
    after = os.path.getsize(path)
    im2 = Image.open(path)
    print("%-26s %7.0f KB -> %6.0f KB  %dx%d q=%d" % (name, before / 1024.0, after / 1024.0, im2.size[0], im2.size[1], q))


def main():
    total_before = total_after = 0
    for d in DIRS:
        for f in sorted(os.listdir(d)):
            if not f.lower().endswith((".jpg", ".jpeg")):
                continue
            p = os.path.join(d, f)
            total_before += os.path.getsize(p)
            optimise(p, TARGET_SITE if d.endswith("site") else TARGET)
            total_after += os.path.getsize(p)
    print("total %.2f MB -> %.2f MB" % (total_before / 1048576.0, total_after / 1048576.0))


if __name__ == "__main__":
    main()
