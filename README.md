# Watch Workshop

Watch designs, drawings and build files. Each design is a parametric CAD model: 3D-print the prototype, then CNC the case in steel.

**Site:** https://harshavardhanr.github.io/watch-workshop/ (once GitHub Pages is on, see below)

| Design | Movement | Thickness | Status |
|---|---|---|---|
| ANGLE 36 v1 (hidden on the site, files kept) · Miyota 9039 | Miyota 9039, automatic, hand-windable, central seconds | 8.92 mm (36 mm cushion, sloped bezel) | Prototype (Rev A) |
| ANGLE 36 v2 · Miyota 9039 | Miyota 9039, automatic, hand-windable, central seconds | 8.17 mm to the bezel, 9.12 mm at the dome (36 mm cushion, domed acrylic, chamfered underside) | Prototype (Rev B) |
| ANGLE Q · Ronda 1062 | Ronda 1062 Slimtech, Swiss quartz, hours and minutes; two variants: flat sapphire, or domed acrylic | 5.93 mm; dome 5.66 mm at the bezel, 6.11 mm over the dome (28 mm cushion, 14 mm lugs) | Prototype (Rev B) |
| ARC 38 · Miyota 9039 | Miyota 9039 + retrograde hour and minute module, automatic; two variants: two fans, or one fan with coaxial hands (MONO). Long levers and jewelled hand arbors. Inspired by the Ōtsuka Lōtec No. 6 | 9.71 mm, MONO 10.01 mm (38 mm cushion, raised round bezel) | Concept (Rev B) |
| ANGLE CIRC · ETA 6497 | ETA/Unitas 6497, hand-wound, small seconds | 9.40 mm (40 mm round, steel, screw-down back) | Prototype (Rev A) |
| CUSHION 35 · ETA 7001 | ETA/Peseux 7001, hand-wound, small seconds | 7.0 mm (35 mm cushion) | Concept (Rev B) |
| FORME 36 · ETA 7001 | ETA/Peseux 7001, hand-wound, small seconds | 6.4 mm (37 × 27 mm rectangular) | Concept (Rev A) |
| FIELD 38 · Miyota 9039 | Miyota 9039, automatic, no date | 8.7 mm | Current (Rev B) |

## Layout

```
docs/      the website (GitHub Pages serves this folder)
  index.html            catalogue, comparison, detail pages, 3D viewer
  data/watches.js       every design's data
  watches/<id>/         model, drawings (PDF + PNG), artwork, STL, STEP, spec, package zip
source/    the CAD pipeline that generates everything in docs/
  variants/             one config file per design
  build.py              round case, caseback, ring, dial, hands -> STEP / STL / GLB
  build_rect.py         rectangular (Tank-style) case with side bars, used when a variant sets STYLE = "rect"
  build_cushion.py      cushion case with casing ring and clamps, used when a variant sets STYLE = "cushion"
  drawings.py, drawings_rect.py, drawings_cushion.py   A3 drawing sets (round / rectangular / cushion)
  dial_art.py, hand_art.py, rect_art.py, cushion_art.py   dial print layers and hand profiles (SVG, DXF)
  retro.py              retrograde module (snails, levers, pinions, wire springs), used when a variant sets DISPLAY = "retro"
  fonts/                Bitter ExtraBold instance (SIL OFL) for the ANGLE numerals
  make_all.sh           regenerate every variant
  make_site.py          copy outputs into docs/ and rewrite data/watches.js
```

## Turning on the site

Settings → Pages → Build and deployment → Source: **Deploy from a branch** → Branch: **main**, folder **/docs** → Save. The site appears at the address above a minute or two later.

You can also open `docs/index.html` straight from disk. Everything works offline except the fonts and three.js, which load from a CDN.

## Adding or changing a design

1. Copy the closest config in `source/variants/` (e.g. `field38_9039.py` → `diver40.py`).
2. Change `VARIANT_ID` (used in the link), `TITLE`, `META` (name, variant, rev, date, status, tagline, movement line, changes) and the dimensions. Write a spec text file and point `SPEC_FILE` at it.
3. Rebuild:

```
cd source
pip install cadquery shapely trimesh matplotlib ezdxf playwright   # plus poppler for pdftoppm
./make_all.sh          # models, art and drawings for every variant -> source/out/
python make_site.py    # copies into ../docs and rewrites docs/data/watches.js
```

One variant only: `WATCH_VARIANT=field38_9039 python build.py && WATCH_VARIANT=field38_9039 python drawings.py`.

Catalogue thumbnails come from `tools/thumb.py`, which renders each GLB to `thumbs/<id>.png` (`thumb_far.html` frames the larger cases, `thumb_face.html` gives the face-on view). It needs a local web server and a copy of three.js; see `tools/thumb.html`.
