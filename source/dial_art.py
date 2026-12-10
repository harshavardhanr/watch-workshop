"""
Dial artwork geometry (mm, dial centre at origin, 12 o'clock = +Y).
Everything is built as shapely polygons so the SVG print files and the
3D preview use exactly the same outlines. Text is converted to outlines.
"""
import math
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
from params import DIAL_D, DIAL_OPEN_D, WIN_CX, WIN_W, WIN_H, DIAL_HOLE_D, HAS_DATE

FONT_DIR = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/"
F_NUM = FontProperties(fname=FONT_DIR + "FiraSans-SemiBold.ttf")
F_SMALL = FontProperties(fname=FONT_DIR + "FiraSans-Medium.ttf")

R_NUM, CAP_NUM = 10.55, 2.30          # hour numerals
R_24, CAP_24 = 7.05, 0.95             # 24-hour ring
R_TRACK_IN, R_TRACK_OUT = 12.55, 13.55
LINE = 0.10


def text_poly(s, cap, font, spacing=0.0):
    """Outline text -> shapely geometry, centred on its bounding box, scaled to cap height."""
    glyphs = []
    x = 0.0
    for ch in s:
        if ch == " ":
            x += 0.3 * 100
            continue
        tp = TextPath((x, 0), ch, size=100, prop=font)
        rings = [Polygon(p) for p in tp.to_polygons() if len(p) > 2]
        # even-odd composition: sort by area, xor
        g = Polygon()
        for r in sorted(rings, key=lambda r: -abs(r.area)):
            r = r.buffer(0)
            g = g.symmetric_difference(r)
        glyphs.append(g)
        bx = tp.get_extents()
        x = bx.x1 + spacing * 100 + 6
    geom = unary_union(glyphs)
    ref = TextPath((0, 0), "0", size=100, prop=font).get_extents()
    k = cap / ref.height
    geom = affinity.scale(geom, k, k, origin=(0, 0))
    minx, miny, maxx, maxy = geom.bounds
    return affinity.translate(geom, -(minx + maxx) / 2, -(miny + maxy) / 2)


def at(geom, r, ang_deg):
    a = math.radians(ang_deg)
    return affinity.translate(geom, r * math.cos(a), r * math.sin(a))


def ring(r, w):
    return Point(0, 0).buffer(r + w / 2, 256).difference(Point(0, 0).buffer(r - w / 2, 256))


def window_shape(pad=0.0):
    if not HAS_DATE:
        return Polygon()
    b = box(WIN_CX - WIN_W / 2 - pad, -WIN_H / 2 - pad, WIN_CX + WIN_W / 2 + pad, WIN_H / 2 + pad)
    return b.buffer(-0.25, join_style=1).buffer(0.25, join_style=1) if pad == 0 else b


def geometry():
    """Return {'primary': geom, 'secondary': geom, 'window': geom}."""
    prim, sec = [], []

    # hour numerals, upright (field style), 3 replaced by the day-date window
    for h in range(1, 13):
        if h == 3 and HAS_DATE:
            continue
        ang = 90 - 30 * h
        prim.append(at(text_poly(str(h), CAP_NUM, F_NUM), R_NUM, ang))

    # 24-hour inner ring, 15 omitted for the window
    for h in range(13, 25):
        if h == 15 and HAS_DATE:
            continue
        ang = 90 - 30 * (h - 12)
        sec.append(at(text_poly(str(h), CAP_24, F_SMALL), R_24, ang))

    # railroad minute track
    win_keepout = box(WIN_CX - WIN_W / 2 - 0.35, -WIN_H / 2 - 0.35, 14.5, WIN_H / 2 + 0.35) if HAS_DATE else Polygon()
    prim.append(ring(R_TRACK_OUT, LINE))
    prim.append(ring(R_TRACK_IN, LINE).difference(win_keepout))
    for m in range(60):
        ang = 90 - 6 * m
        if m % 5 == 0:
            if m == 0:   # inverted triangle at 12
                tri = Polygon([(0, R_TRACK_IN - 0.35), (-0.62, R_TRACK_OUT), (0.62, R_TRACK_OUT)])
                prim.append(tri)
                continue
            r0 = 13.28 if (m == 15 and HAS_DATE) else R_TRACK_IN - 0.10
            mk = box(-0.20, r0, 0.20, R_TRACK_OUT)
        else:
            mk = box(-LINE * 0.6, R_TRACK_IN, LINE * 0.6, R_TRACK_OUT)
        prim.append(affinity.rotate(mk, ang - 90, origin=(0, 0)))

    # day-date window frame
    if HAS_DATE:
        prim.append(window_shape(0.18).difference(window_shape(0.0)))

    # wordmark + legend (placeholders — swap for your own mark)
    prim.append(affinity.translate(text_poly("FIELD 38", 0.80, F_NUM, spacing=0.10), 0, 4.30))
    sec.append(affinity.translate(text_poly("AUTOMATIC", 0.50, F_SMALL, spacing=0.14), 0, -4.35))

    visible = Point(0, 0).buffer(DIAL_D / 2, 256).difference(window_shape(0.0))
    return {
        "primary": unary_union(prim).intersection(visible),
        "secondary": unary_union(sec).intersection(visible),
        "window": window_shape(0.0),
    }


# ------------------------------------------------------------------ SVG writer
def _poly_d(p):
    def ring_d(coords):
        pts = list(coords)
        return "M" + " L".join(f"{x:.4f},{-y:.4f}" for x, y in pts) + " Z"
    d = ring_d(p.exterior.coords)
    for i in p.interiors:
        d += " " + ring_d(i.coords)
    return d


def geom_d(g):
    if g.is_empty:
        return ""
    polys = [g] if g.geom_type == "Polygon" else [x for x in g.geoms if x.geom_type == "Polygon"]
    return " ".join(_poly_d(p) for p in polys)


def write_svg(path, layers, bg=None, show_cut=True, size=34.0):
    """layers: list of (geom, colour). 1 SVG unit = 1 mm, true scale."""
    h = size / 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}mm" height="{size}mm" '
           f'viewBox="{-h} {-h} {size} {size}">']
    if bg:
        d = geom_d(Point(0, 0).buffer(DIAL_D / 2, 256).difference(window_shape(0.0))
                   .difference(Point(0, 0).buffer(DIAL_HOLE_D / 2, 64)))
        out.append(f'<path d="{d}" fill="{bg}" fill-rule="evenodd"/>')
    for g, col in layers:
        out.append(f'<path d="{geom_d(g)}" fill="{col}" fill-rule="evenodd"/>')
    if show_cut:
        out.append(f'<circle cx="0" cy="0" r="{DIAL_D/2}" fill="none" stroke="#e0218a" stroke-width="0.03"/>')
        out.append(f'<circle cx="0" cy="0" r="{DIAL_OPEN_D/2}" fill="none" stroke="#2196f3" '
                   f'stroke-width="0.03" stroke-dasharray="0.3 0.2"/>')
        out.append(f'<circle cx="0" cy="0" r="{DIAL_HOLE_D/2}" fill="none" stroke="#e0218a" stroke-width="0.03"/>')
        out.append(f'<path d="{geom_d(window_shape(0.0))}" fill="none" stroke="#e0218a" stroke-width="0.03"/>')
    out.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    import os
    from params import VARIANT_ID
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", VARIANT_ID, "dial")
    os.makedirs(od, exist_ok=True)
    g = geometry()
    write_svg(f"{od}/dial_preview_black.svg", [(g["primary"], "#ebe4cf"), (g["secondary"], "#a9a497")],
              bg="#1c1e1b", show_cut=False)
    write_svg(f"{od}/dial_preview_olive.svg", [(g["primary"], "#ebe4cf"), (g["secondary"], "#c9a46a")],
              bg="#3e4433", show_cut=False)
    write_svg(f"{od}/dial_preview_khaki.svg", [(g["primary"], "#1d1d1b"), (g["secondary"], "#8a3b1e")],
              bg="#cbb88f", show_cut=False)
    write_svg(f"{od}/dial_print_layer1_primary_1to1.svg", [(g["primary"], "#000000")])
    write_svg(f"{od}/dial_print_layer2_secondary_1to1.svg", [(g["secondary"], "#000000")])
    print("dial art written")
