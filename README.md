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
`hibiscus-export.jpg` (export page band). The quality page band was removed at the client's request.

**Rule that stays:** no carton, sack or crate carrying another company's brand may appear.
Bulk, unbranded material only. Crop it out or leave the photo out.

## Photography: what is on the site now

Twenty of the 29 products carry a photograph; the other nine show the typographic panel
(product name and botanical name on a cream plate, no drawing). Every photo drops out the same way: delete `assets/img/products/<id>.jpg` and rebuild.

**The client's own photos (3)** - keep these, do not replace with stock:

| Product | File | Note |
|---|---|---|
| `hibiscus` | `hibiscus.jpg` | Client's own lot photo (bulk hibiscus) |
| `lemongrass` | `lemongrass.jpg` | Client's own product photo (glass bowl) |
| `fennel` | `fennel.jpg` | Client's own product photo (terracotta bowl) |

**Free-licence stock (14)** - temporary, to be replaced with the client's own shots before the
site goes on a real domain. All from Pexels under the Pexels Licence (free for commercial use,
no attribution required, image may not be sold unaltered or used to imply endorsement).
Each one was chosen because its own caption names the plant and the subject was checked
against the botanical name on that product page.

| Product id | Caption on the source page | Source page |
|---|---|---|
| `basil` | Fresh basil leaves, close up | https://www.pexels.com/photo/fresh-organic-basil-leaves-background-35971056/ |
| `spearmint` | Spearmint leaves, close-up | https://www.pexels.com/photo/spearmint-in-close-up-photography-12109741/ |
| `marjoram` | Dried marjoram herb in a spoon | https://www.pexels.com/photo/close-up-of-marjoram-herb-in-teaspoon-35809382/ |
| `parsley` | Fresh parsley leaves | https://www.pexels.com/photo/fresh-green-parsley-leaves-in-abundance-38571488/ |
| `dill` | Fresh dill herb foliage | https://www.pexels.com/photo/close-up-of-fresh-green-dill-herb-foliage-31508565/ |
| `chamomile` | Dried chamomile flower heads on a beige surface | https://www.pexels.com/photo/delicate-chamomile-flower-heads-placed-on-beige-surface-6774540/ |
| `cumin` | Close-up of cumin seeds | https://www.pexels.com/photo/close-up-of-cumin-seeds-essential-indian-spice-40347172/ |
| `nigella` | Nigella sativa seeds on a spoon | https://www.pexels.com/photo/close-up-of-nigella-sativa-seeds-on-spoon-35809380/ |
| `coriander` | Coriander seeds on a dark surface | https://www.pexels.com/photo/coriander-seeds-on-black-surface-14430641/ |
| `chili` | Close-up of dried red chilli peppers | https://www.pexels.com/photo/close-up-of-dried-red-chili-peppers-30688211/ |
| `faba-bean` | Dried fava beans piled together | https://www.pexels.com/photo/close-up-of-fava-beans-piled-together-30688215/ |
| `dry-bean` | Pile of dried white beans | https://www.pexels.com/photo/273838/ |
| `sesame` | Heap of raw sesame seeds | https://www.pexels.com/photo/close-up-of-heap-of-raw-sesame-seeds-41270637/ |
| `dates` | Dried dates on a white surface | https://www.pexels.com/photo/dried-dates-on-white-surface-12042620/ |
Machine-readable copy of the same list, with photo ids: `build/photo-credits.json`.

**Wikimedia Commons (3)** - CC BY-SA and public domain. CC BY-SA requires attribution, so each
product page carries a one-line credit under the photo and the same details are in
`build/photo-credits.json` (author, licence, licence URL, file page).

| Product id | File page | Author | Licence |
|---|---|---|---|
| `caraway` | https://commons.wikimedia.org/wiki/File:Caraway_Seed.jpg | OttawaAC | CC BY-SA 3.0 |
| `liquorice` | https://commons.wikimedia.org/wiki/File:Glycyrrhiza_glabra_(Pile_of_Spanish_wood_chips).jpg | Erin Silversmith | CC BY-SA 4.0 |
| `frankincense` | https://commons.wikimedia.org/wiki/File:Frankincense.JPG | Gaius Cornelius | Public domain |

**Still on the typographic panel (9)** - no free-licence photo has been verified as the right
species and the right traded form yet: anise, fenugreek, castor seed, onion seed, radish seed,
arugula, jojoba, gum arabic, henna. A wrong species is worse than no photo: Commons only offers
star anise (Illicium verum) for anise, and a botanical drawing for jojoba.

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
