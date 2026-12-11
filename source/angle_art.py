"""
Dial artwork and hands for ANGLE 35 (STYLE == "cushion").
Movement frame: dial centre at origin, 12 o'clock = +Y. The whole dial is turned by MOV_ROT in the case.
Text is outlined (Cardo and Fira Sans, SIL OFL). Outputs SVG print layers, colourway previews, hand DXF.
"""
import math, os
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.font_manager import FontProperties
from params import *
from dial_art import text_poly, geom_d

F_NUM = FontProperties(fname="/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Regular.ttf")
F_SMALL = FontProperties(fname="/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Medium.ttf")

R_TRACK_OUT, R_TRACK_IN = 12.85, 12.05     # railway minute track (visible dial is r 13.1)
R_NUM = 10.25
SUB_R = 2.65


def ring(r, w):
    return Point(0, 0).buffer(r + w / 2, 256).difference(Point(0, 0).buffer(r - w / 2, 256))


def seg(p, q, w):
    return LineString([p, q]).buffer(w / 2, cap_style=2)


def polar(r, ang_deg, cx=0.0, cy=0.0):
    a = math.radians(ang_deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def geometry():
    prim, sec = [], []
    # railway track
    prim += [ring(R_TRACK_OUT, 0.07), ring(R_TRACK_IN, 0.07)]
    for m in range(60):
        ang = 90 - 6 * m
        w = 0.16 if m % 5 == 0 else 0.065
        prim.append(seg(polar(R_TRACK_IN, ang), polar(R_TRACK_OUT, ang), w))
    # hours: Cardo numerals at 12 / 3 / 9, tapered batons elsewhere, small seconds at 6
    for h in range(1, 13):
        ang = 90 - 30 * h
        if h == 6:
            continue
        if h in (12, 3, 9):
            t = text_poly(str(h), 2.45, F_NUM)
            x, y = polar(R_NUM - (0.15 if h == 12 else 0.0), ang)
            prim.append(affinity.translate(t, x, y))
        else:
            p0, p1 = polar(R_TRACK_IN - 2.0, ang), polar(R_TRACK_IN - 0.35, ang)
            a = math.radians(ang)
            nx, ny = -math.sin(a), math.cos(a)
            w0, w1 = 0.16, 0.30
            prim.append(Polygon([(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1),
                                 (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)]))
    # a small red triangle outside 12: the "driver's" reference, the only colour on the dial
    tip = polar(R_TRACK_OUT - 0.05, 90)
    sec.append(Polygon([(tip[0], tip[1] - 0.55), (tip[0] + 0.32, tip[1] + 0.05), (tip[0] - 0.32, tip[1] + 0.05)]))
    # small seconds: fine ring, ticks, 20/40/60 dots
    cx, cy = 0.0, -SEC_OFF
    prim.append(Point(cx, cy).buffer(SUB_R + 0.035, 128).difference(Point(cx, cy).buffer(SUB_R - 0.035, 128)))
    for s in range(60):
        ang = 90 - 6 * s
        r0 = SUB_R - (0.50 if s % 15 == 0 else 0.32 if s % 5 == 0 else 0.2)
        prim.append(seg(polar(r0, ang, cx, cy), polar(SUB_R, ang, cx, cy), 0.11 if s % 5 == 0 else 0.045))
    # wordmark and legend
    prim.append(affinity.translate(text_poly("ANGLE", 0.82, F_NUM, spacing=0.30), 0, 4.95))
    prim.append(affinity.translate(text_poly("HAND WOUND", 0.38, F_SMALL, spacing=0.18), 0, 3.95))
    vis = Point(0, 0).buffer(DIAL_D / 2, 256)
    return {"primary": unary_union(prim).intersection(vis), "secondary": unary_union(sec).intersection(vis)}


def dial_base():
    return (Point(0, 0).buffer(DIAL_D / 2, 256).difference(Point(0, 0).buffer(DIAL_HOLE_D / 2, 48))
            .difference(Point(0, -SEC_OFF).buffer(SEC_HOLE_D / 2, 32)))


# ------------------------------------------------------------------ hands: feuille (leaf) hands
def leaf(y0, y1, w):
    """Pointed leaf from y0 to y1, max width w (intersection of two circles)."""
    h = (y1 - y0) / 2
    R = (h * h + (w / 2) ** 2) / w
    d = R - w / 2
    ym = y0 + h
    return Point(-d, ym).buffer(R, 256).intersection(Point(d, ym).buffer(R, 256))


def hand_geom(name):
    if name == "seconds":
        L, T = SEC_LEN, SEC_TAIL
        g = unary_union([Polygon([(0.065, -T), (0.065, 0), (0.03, L), (-0.03, L), (-0.065, 0), (-0.065, -T)]),
                         Point(0, 0).buffer(0.28, 48), Point(0, -T).buffer(0.17, 32)])
        return g, HAND_HOLE_S
    if name == "hour":
        g = unary_union([leaf(0.55, HOUR_LEN, 1.30), Point(0, 0).buffer(0.95, 96), seg((0, 0), (0, 1.2), 0.42)])
        return g, HAND_HOLE_H
    g = unary_union([leaf(0.50, MIN_LEN, 0.92), Point(0, 0).buffer(0.70, 96), seg((0, 0), (0, 1.2), 0.32)])
    return g, HAND_HOLE_M


def hand_outline(name):
    g, _ = hand_geom(name)
    return list(g.simplify(0.003).exterior.coords)[:-1]


COLOURWAYS = {"ivory": ("#ece4d2", "#15171c", "#b3261e"),
              "slate": ("#2c3036", "#ece6d6", "#d0473b"),
              "racing green": ("#1f3a2d", "#efe8d4", "#e0b04a")}


def write_svg(path, layers, bg=None, guides=True):
    W = DIAL_D + 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{W}mm" viewBox="{-W/2} {-W/2} {W} {W}">',
           '<g transform="scale(1,-1)">']
    if bg:
        out.append(f'<path d="{geom_d(dial_base())}" fill="{bg}" fill-rule="evenodd"/>')
    for g, col in layers:
        out.append(f'<path d="{geom_d(g)}" fill="{col}" fill-rule="evenodd"/>')
    if guides:
        out.append(f'<path d="{geom_d(dial_base())}" fill="none" stroke="#e0218a" stroke-width="0.03"/>')
        out.append(f'<circle r="{OPEN_D/2}" fill="none" stroke="#2196f3" stroke-width="0.03" stroke-dasharray="0.3 0.2"/>')
    out.append("</g></svg>")
    open(path, "w").write("\n".join(out))


if __name__ == "__main__":
    import ezdxf
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", VARIANT_ID)
    od, oh = os.path.join(root, "dial"), os.path.join(root, "hands")
    os.makedirs(od, exist_ok=True); os.makedirs(oh, exist_ok=True)
    g = geometry()
    for name, (bg, p, s) in COLOURWAYS.items():
        write_svg(f"{od}/dial_preview_{name.replace(' ', '_')}.svg", [(g["primary"], p), (g["secondary"], s)], bg=bg, guides=False)
    write_svg(f"{od}/dial_print_layer1_primary_1to1.svg", [(g["primary"], "#000")])
    write_svg(f"{od}/dial_print_layer2_secondary_1to1.svg", [(g["secondary"], "#000")])
    doc = ezdxf.new(); msp = doc.modelspace()
    doc.layers.add("CUT", color=1); doc.layers.add("HOLE", color=5)
    x = -6.0
    for name in ("hour", "minute", "seconds"):
        geom, hd = hand_geom(name)
        msp.add_lwpolyline(list(affinity.translate(geom, x, 0).exterior.coords), close=True, dxfattribs={"layer": "CUT"})
        msp.add_circle((x, 0), hd / 2, dxfattribs={"layer": "HOLE"})
        x += 6.0
    doc.saveas(f"{oh}/hands_profiles.dxf")
    parts, x = [], -6.0
    for name in ("hour", "minute", "seconds"):
        geom, hd = hand_geom(name)
        p = affinity.scale(affinity.translate(geom, x, 0), 1, -1, origin=(0, 0))
        parts.append(f'<path d="{geom_d(p)}" fill="#1c2e6e" stroke="#000" stroke-width="0.02"/>')
        parts.append(f'<circle cx="{x}" cy="0" r="{hd/2}" fill="#fff" stroke="#00f" stroke-width="0.02"/>')
        parts.append(f'<text x="{x}" y="2.4" font-size="0.6" text-anchor="middle" font-family="sans-serif">'
                     f'<tspan x="{x}">{name.upper()}</tspan><tspan x="{x}" dy="0.8">Ø{hd:.2f}</tspan></text>')
        x += 6.0
    open(f"{oh}/hands_profiles_1to1.svg", "w").write(
        '<svg xmlns="http://www.w3.org/2000/svg" width="19mm" height="16mm" viewBox="-9.5 -12.5 19 16">' + "".join(parts) + "</svg>")
    print("angle art written")
