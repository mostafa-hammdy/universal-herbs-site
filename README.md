# يونيفرسال هيربس للتصدير — Universal Herbs for Export

Static bilingual site. Arabic at the root, English under `/en/`. Every page is generated; do not hand-edit the HTML.

## Rebuild

    python3 build/build.py      # writes 37 pages per language

## Where things live

- `build/products.json` — the single product list (29 items). Every product page, card, filter and search index comes from this file. Fix a name, an origin line or a note here, rebuild, done.
  - `origin_claim` drives the origin badge and the Origin row: "own farms and farmer network in Fayoum" gets the own-farm badge, anything else gets "Sourced".
  - `notes` / `notes_en` are the honest caveats and become the product-page description lead. Keep them.
- `build/build.py` — the generator: layout, copy, the botanical-plate SVG engine, and the page builders.
- `assets/css/site.css` — the design system (deep green + cream, Kufi headings, Noto Sans Arabic body).

## Real photos: how to swap one in

Drop a file named after the product id into `assets/img/products/` and rebuild:

    assets/img/products/hibiscus.jpg     -> hibiscus card + hibiscus product page
    assets/img/products/lemongrass.jpg   -> lemongrass card + product page

Accepted: .jpg .jpeg .png .webp. Any size; CSS crops to the same frame everywhere
(`object-fit: cover`, 4:5 on product pages, 1:1 on cards). No code change, no HTML edit.
Remove the file and the botanical plate comes back.

Full-bleed site photos live in `assets/img/site/` and are wired by name in `build/build.py`:
`hibiscus-export.jpg` (export page band), `lot-detail.jpg` (quality page).

**Rule that stays:** no carton, sack or crate carrying another company's brand may appear.
Bulk, unbranded material only. Crop it out or leave the photo out.

## Logo

`assets/img/brand/` holds the final brand files, already trimmed to their ink box:

- `lockup-light.svg` - horizontal lockup, green on cream. Site header.
- `lockup-green.svg` - horizontal lockup, cream on green. Footer and any block on the deep green.
- `mark-green.svg` / `mark-white.svg` - the mark alone, for places without room for the lockup.
- `favicon.svg`, `favicon-32.png`, `favicon-512.png` - wired into every page's head automatically.

Do not recolour these files and do not set a font on them; they are outlined vectors.
Header heights: 46px desktop, 38px under 760px, 34px under 400px.

Palette: deep green #123A2B, cream #F4EEDF, ochre #C0873F.

## Standing rules baked into the copy

- No certificates, no certificate badges, no ISO / HACCP / organic wording anywhere.
- No prices on the site. Every product ends in a request-a-quote action.
- Origin follows `origin_claim`: hibiscus, frankincense, gum arabic, henna, jojoba and the other sourced crops are never presented as Fayoum farm crops.
- No third-party photos or copy.
- Placeholders are labelled: phone, email, WhatsApp and the Fayoum map.

## Screenshots

`shots/` — rendered pages used for review.
