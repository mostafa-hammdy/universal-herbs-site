# Live site audit log

One entry per audit run. Checked against https://mostafa-hammdy.github.io/universal-herbs-site/

| Date (Cairo) | Checked | Found | Fixed | Commit |
|---|---|---|---|---|
| 2026-12-06 | First pass: every page and asset, product photography, quote form | 12 products had no photograph; quote form posted nowhere (action="#"); contact page carried "design form" and "placeholder map" wording | 12 photographs sourced (Wikimedia Commons, CC BY-SA / public domain) with credit lines; form now hands off to mail with the filled fields; placeholder wording replaced with the real map link | see git log |

Rules every audit applies: no certificates, badges, ISO/HACCP/organic wording; no prices; every product ends in request-a-quote; origin badge follows each product's origin_claim; botanical names only from `build/products.json`; no third-party brands in photos; every photo has a statable licence in `build/photo-credits.json` with a credit line for CC BY / CC BY-SA.
| 2026-12-06 (late) | Contact page and quote form | WhatsApp row showed a label with no number; map slot was an empty frame; form posted nowhere | WhatsApp row now shows the number and links to wa.me; static OpenStreetMap of Fayoum Ring Road with attribution, linked to Google Maps; form now opens WhatsApp with every field filled, with an email fallback carrying the same text | this commit |
| 2026-12-06 (night) | Image weight: all 29 product photos, hero, about photo and map | 4.3 MB of product JPEGs (coriander 432 KB, cumin 420 KB); site photos 700 KB | Every photograph re-encoded to long edge ≤1400px, JPEG q82, metadata stripped, ~200 KB ceiling (products 4.2→3.2 MB, site 700→476 KB), same filenames so no markup changed. Checked sharp at 300px card and 560×700 product size. `build/optimise-images.py` reruns the pass | cffe836 |
| 2026-12-06 (night) | Two weak product photos: jojoba showed the living bush, henna showed the plant | Neither showed the traded form | Jojoba → public-domain photograph of cold-pressed jojoba oil in a clear vial (Simmondsia chinensis, no brand). Henna → public-domain photograph of green henna powder (Lawsonia inermis). Both species checked against the file pages; register and README rows updated | this commit |
