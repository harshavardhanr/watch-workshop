"""
Rectangular dial artwork and sword hands for STYLE == "rect" variants.
mm, dial centre at origin, 12 o'clock = +Y. Text is outlined (Cardo, SIL OFL).
"""
import math, os
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.font_manager import FontProperties
from params import *
from dial_art import text_poly, geom_d

F_NUM = FontProperties(fname="/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Regular.ttf")
F_SMALL = FontProperties(fname="/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Medium.ttf")


def rrect(w, l, r, cx=0.0, cy=0.0):
    return box(cx - w / 2 + r, cy - l / 2 + r, cx + w / 2 - r, cy + l / 2 - r).buffer(r, 32)


def ray_hit(a, b, ang):
    """Point where a ray from the centre at ang (deg, 0 = 3 o'clock) meets the rectangle |x|=a, |y|=b."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    t = min(a / abs(c) if abs(c) > 1e-9 else 1e9, b / abs(s) if abs(s) > 1e-9 else 1e9)
    return c * t, s * t


def seg(p, q, w):
    return LineString([p, q]).buffer(w / 2, cap_style=2)


def outline(geom, w):
    return geom.exterior.buffer(w / 2) if geom.geom_type == "Polygon" else geom.boundary.buffer(w / 2)


# track geometry
TR_OUT_W, TR_OUT_L = OPEN_W - 1.10, OPEN_L - 1.10
TR_IN_W, TR_IN_L = TR_OUT_W - 1.70, TR_OUT_L - 1.70
SUB_R = 2.55


def geometry():
    prim, sec = [], []
    ao, bo = TR_OUT_W / 2, TR_OUT_L / 2
    ai, bi = TR_IN_W / 2, TR_IN_L / 2
    prim.append(outline(rrect(TR_OUT_W, TR_OUT_L, 0.5), 0.08))
    prim.append(outline(rrect(TR_IN_W, TR_IN_L, 0.3), 0.08))
    for m in range(60):
        ang = 90 - 6 * m
        po, pi = ray_hit(ao, bo, ang), ray_hit(ai, bi, ang)
        prim.append(seg(pi, po, 0.16 if m % 5 == 0 else 0.07))
    # hour markers: numerals at 12 / 3 / 9, batons elsewhere, small seconds at 6
    for h in range(1, 13):
        ang = 90 - 30 * h
        if h == 6:
            continue
        if h in (12, 3, 9):
            t = text_poly(str(h), 2.20, F_NUM)
            minx, miny, maxx, maxy = t.bounds
            hw, hh = (maxx - minx) / 2, (maxy - miny) / 2
            gap = 0.45
            px, py = ray_hit(ai - gap - hw, bi - gap - hh, ang)
            prim.append(affinity.translate(t, px, py))
        else:
            p1 = ray_hit(ai - 0.35, bi - 0.35, ang)
            d = math.hypot(*p1)
            p0 = (p1[0] * (d - 1.7) / d, p1[1] * (d - 1.7) / d)
            prim.append(seg(p0, p1, 0.34))
    # small seconds
    cx, cy = 0.0, -SEC_OFF
    prim.append(Point(cx, cy).buffer(SUB_R + 0.04, 96).difference(Point(cx, cy).buffer(SUB_R - 0.04, 96)))
    for s in range(60):
        a = math.radians(90 - 6 * s)
        r0 = SUB_R - (0.55 if s % 15 == 0 else 0.35 if s % 5 == 0 else 0.22)
        w = 0.12 if s % 5 == 0 else 0.05
        prim.append(seg((cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
                        (cx + SUB_R * math.cos(a), cy + SUB_R * math.sin(a)), w))
    # wordmark (placeholder) and legend
    sec.append(affinity.translate(text_poly("FORME", 0.78, F_NUM, spacing=0.22), 0, 4.9))
    sec.append(affinity.translate(text_poly("HAND WOUND", 0.40, F_SMALL, spacing=0.16), 0, 3.85))
    vis = rrect(DIAL_W, DIAL_L, DIAL_R)
    return {"primary": unary_union(prim).intersection(vis), "secondary": unary_union(sec).intersection(vis)}


def dial_base():
    return (rrect(DIAL_W, DIAL_L, DIAL_R).difference(Point(0, 0).buffer(DIAL_HOLE_D / 2, 48))
            .difference(Point(0, -SEC_OFF).buffer(SEC_HOLE_D / 2, 32)))


COLOURWAYS = {"silver": ("#ecebe6", "#16171a", "#6b6c70"),
              "black": ("#131416", "#ebe6d8", "#a9a497"),
              "champagne": ("#e2d4b4", "#1d1a15", "#6e5a3a")}


def write_svg(path, layers, bg=None, guides=True):
    W, L = DIAL_W + 2, DIAL_L + 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{L}mm" viewBox="{-W/2} {-L/2} {W} {L}">']
    if bg:
        out.append(f'<path d="{geom_d(dial_base())}" fill="{bg}" fill-rule="evenodd"/>')
    for g, col in layers:
        out.append(f'<path d="{geom_d(g)}" fill="{col}" fill-rule="evenodd"/>')
    if guides:
        out.append(f'<path d="{geom_d(dial_base())}" fill="none" stroke="#e0218a" stroke-width="0.03"/>')
        out.append(f'<path d="{geom_d(rrect(OPEN_W, OPEN_L, OPEN_R))}" fill="none" stroke="#2196f3" stroke-width="0.03" stroke-dasharray="0.3 0.2"/>')
    out.append("</svg>")
    open(path, "w").write("\n".join(out))


# ------------------------------------------------------------------ hands
SPEC = {"hour": (HOUR_LEN, 0.56, 0.92, HAND_HOLE_H), "minute": (MIN_LEN, 0.44, 0.72, HAND_HOLE_M)}


def hand_geom(name):
    if name == "seconds":
        L, T = SEC_LEN, SEC_TAIL
        plate = unary_union([Polygon([(0.07, -T), (0.07, 0), (0.035, L), (-0.035, L), (-0.07, 0), (-0.07, -T)]),
                             Point(0, 0).buffer(0.30, 48), Point(0, -T).buffer(0.16, 24)])
        return plate, [], HAND_HOLE_S
    L, w, rb, hole = SPEC[name]
    sword = Polygon([(0, L), (w, 0.34 * L), (0.32 * w, rb * 0.9), (-0.32 * w, rb * 0.9), (-w, 0.34 * L)])
    return unary_union([sword, Point(0, 0).buffer(rb, 64)]), [], hole


def hand_paths(name):
    plate, holes, _ = hand_geom(name)
    return list(plate.exterior.coords)[:-1], []


if __name__ == "__main__":
    import ezdxf
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", VARIANT_ID)
    od, oh = os.path.join(root, "dial"), os.path.join(root, "hands")
    os.makedirs(od, exist_ok=True); os.makedirs(oh, exist_ok=True)
    g = geometry()
    for name, (bg, p, s) in COLOURWAYS.items():
        write_svg(f"{od}/dial_preview_{name}.svg", [(g["primary"], p), (g["secondary"], s)], bg=bg, guides=False)
    write_svg(f"{od}/dial_print_layer1_primary_1to1.svg", [(g["primary"], "#000")])
    write_svg(f"{od}/dial_print_layer2_secondary_1to1.svg", [(g["secondary"], "#000")])
    parts, x = [], -5.0
    doc = ezdxf.new(); msp = doc.modelspace()
    doc.layers.add("CUT", color=1); doc.layers.add("HOLE", color=5)
    for name in ("hour", "minute", "seconds"):
        plate, _, hd = hand_geom(name)
        p = affinity.translate(plate, x, 0)
        parts.append(f'<path d="{geom_d(p)}" fill="#2a3f8f" stroke="#000" stroke-width="0.02"/>')
        parts.append(f'<circle cx="{x}" cy="0" r="{hd/2}" fill="#fff" stroke="#00f" stroke-width="0.02"/>')
        parts.append(f'<text x="{x}" y="2.6" font-size="0.6" text-anchor="middle" font-family="sans-serif">'
                     f'<tspan x="{x}">{name.upper()}</tspan><tspan x="{x}" dy="0.8">Ø{hd:.2f}</tspan></text>')
        msp.add_lwpolyline(list(p.exterior.coords), close=True, dxfattribs={"layer": "CUT"})
        msp.add_circle((x, 0), hd / 2, dxfattribs={"layer": "HOLE"})
        x += 5.0
    open(f"{oh}/hands_profiles_1to1.svg", "w").write(
        '<svg xmlns="http://www.w3.org/2000/svg" width="16mm" height="16mm" viewBox="-8 -11.5 16 16">' + "".join(parts) + "</svg>")
    doc.saveas(f"{oh}/hands_profiles.dxf")
    print("rect art written")
