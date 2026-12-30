"""
Dial artwork and hands for the cushion watches (STYLE == "cushion").
DIAL_STYLE "classic" (CUSHION 35) or "1919" (CUSHION 40: big two-tone numerals, railway track, numbered seconds).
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
F_VINT = FontProperties(fname=os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Federo-Regular.ttf"))
F_BOLD = FontProperties(fname=os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Bitter-ExtraBold-850.ttf"))
_g = globals()
DIAL_STYLE = _g.get("DIAL_STYLE", "classic")
HAND_STYLE = _g.get("HAND_STYLE", "leaf")
WORDMARK = _g.get("WORDMARK", "CUSHION")
LEGEND = _g.get("LEGEND", "HAND WOUND")
_sa = math.radians(_g.get("SEC_ANG", -90.0))
SEC_XY = (round(_g.get("SEC_OFF", 0) * math.cos(_sa), 9), round(_g.get("SEC_OFF", 0) * math.sin(_sa), 9))   # small-seconds centre on the dial
SMALL_SEC = _g.get("SEC_OFF", 0) > 0          # False: central seconds, no sub-dial
HANDS = ("hour", "minute", "seconds") if _g.get("SECONDS", True) else ("hour", "minute")
if DIAL_STYLE == "retro":
    HANDS = ("hour", "minute")   # the two retrograde hands; seconds is a disc
S19 = OPEN_D / 34.60                            # 1919 dial drawn for ANGLE 40; scaled for smaller dials
HS19 = HOUR_LEN / 10.20                         # 1919 hands drawn for ANGLE 40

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
    if DIAL_STYLE == "1919":
        return geometry_1919()
    if DIAL_STYLE == "retro":
        return geometry_retro()
    if DIAL_STYLE == "vintage":
        return geometry_vintage()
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
    prim.append(affinity.translate(text_poly(WORDMARK, 0.82, F_NUM, spacing=0.30), 0, 4.95))
    prim.append(affinity.translate(text_poly("HAND WOUND", 0.38, F_SMALL, spacing=0.18), 0, 3.95))
    vis = Point(0, 0).buffer(DIAL_D / 2, 256)
    return {"primary": unary_union(prim).intersection(vis), "secondary": unary_union(sec).intersection(vis)}


def geometry_1919():
    """Period dial: twelve bold numerals, outlined dark with a gold fill (5 and 7 tucked behind the
    seconds), railway minute track with diamonds at the quarters, numbered small seconds."""
    prim, sec = [], []
    R_OUT, R_IN = OPEN_D / 2 - 0.30, OPEN_D / 2 - 1.10
    prim += [ring(R_OUT, 0.08), ring(R_IN, 0.08)]
    for m in range(60):
        if m % 15 == 0:
            continue
        ang = 90 - 6 * m
        w = 0.17 if m % 5 == 0 else 0.07
        prim.append(seg(polar(R_IN, ang), polar(R_OUT, ang), w))
    rm = (R_IN + R_OUT) / 2
    for q in (0, 15, 30, 45):
        x, y = polar(rm, 90 - 6 * q)
        a_ = math.radians(90 - 6 * q)
        d = affinity.scale(Polygon([(0.48, 0), (0, 0.24), (-0.48, 0), (0, -0.24)]), S19, S19, origin=(0, 0))
        prim.append(affinity.translate(affinity.rotate(d, a_, origin=(0, 0), use_radians=True), x, y))
    sub_c = (0.0, -SEC_OFF)
    sub_keep = Point(*sub_c).buffer(SUB_R_1919 + 0.45, 128) if SMALL_SEC else Point(0, 0).buffer(0)
    numerals = []
    for h in range(1, 13):
        if h == 6 and SMALL_SEC:
            continue
        ang = 90 - 30 * h
        t = text_poly(str(h), NUM_SIZE_1919, F_BOLD)
        t = affinity.scale(t, NUM_CONDENSE_1919, 1.0, origin=(0, 0))
        x, y = polar(R_NUM_1919, ang)
        numerals.append(affinity.translate(t, x, y).difference(sub_keep))
    num = unary_union(numerals)
    prim.append(num)                                   # dark outline
    sec.append(num.buffer(-NUM_OUTLINE_1919, join_style=2))  # gold fill printed on top
    # small seconds: ring, ticks, 10..60
    cx, cy = sub_c
    if SMALL_SEC:
        prim.append(Point(cx, cy).buffer(SUB_R_1919 + 0.04, 128).difference(Point(cx, cy).buffer(SUB_R_1919 - 0.04, 128)))
        for s in range(60):
            ang = 90 - 6 * s
            r0 = SUB_R_1919 - (0.55 if s % 10 == 0 else 0.38 if s % 5 == 0 else 0.22)
            prim.append(seg(polar(r0, ang, cx, cy), polar(SUB_R_1919, ang, cx, cy), 0.12 if s % 5 == 0 else 0.05))
        for s in range(10, 61, 10):
            ang = 90 - 6 * (s % 60)
            x, y = polar(SUB_R_1919 - 1.45, ang, cx, cy)
            prim.append(affinity.translate(text_poly(str(s), 0.95, F_NUM), x, y))
    if WORDMARK:
        prim.append(affinity.translate(text_poly(WORDMARK, 0.80 * S19, F_NUM, spacing=0.30 * S19), 0, 5.2 * S19))
        prim.append(affinity.translate(text_poly(LEGEND, 0.40 * S19, F_SMALL, spacing=0.18 * S19), 0, 4.2 * S19))
    vis = Point(0, 0).buffer(DIAL_D / 2, 256)
    return {"primary": unary_union(prim).intersection(vis), "secondary": unary_union(sec).intersection(vis), "overlay": True}


def geometry_vintage():
    """1920s dial: slim Art Nouveau numerals (Federo, after Feder Grotesk of 1909), a railway minute track with small
    dots outside the hours, a fine inner ring, and a railway-ringed small seconds that takes the place of its numeral."""
    prim, sec = [], []
    k = OPEN_D / 26.60                                 # drawn for the 34 mm watch
    R_OUT, R_IN = OPEN_D / 2 - 0.62, OPEN_D / 2 - 1.22
    prim += [ring(R_OUT, 0.07), ring(R_IN, 0.07)]
    for m in range(60):
        ang = 90 - 6 * m
        prim.append(seg(polar(R_IN, ang), polar(R_OUT, ang), 0.20 if m % 5 == 0 else 0.065))
        if m % 5 == 0:
            prim.append(Point(*polar(OPEN_D / 2 - 0.32, ang)).buffer(0.12, 24))
    cx, cy = SEC_XY
    h_sec = round((90 - _g.get("SEC_ANG", -90.0)) / 30) % 12 or 12
    for h in range(1, 13):
        if h == h_sec:
            continue
        x, y = polar(_g.get("R_NUM_V", 9.95), 90 - 30 * h)
        prim.append(affinity.translate(affinity.scale(text_poly(str(h), _g.get("NUM_SIZE_V", 2.75), F_VINT), 1.0, 1.0, origin=(0, 0)), x, y))
    rs = _g.get("SUB_R_V", 2.95)
    c = Point(cx, cy)
    for r, w in ((rs, 0.07), (rs - 0.42, 0.05)):
        prim.append(c.buffer(r + w / 2, 128).difference(c.buffer(r - w / 2, 128)))
    for s_ in range(60):
        ang = 90 - 6 * s_
        prim.append(seg(polar(rs - 0.42, ang, cx, cy), polar(rs, ang, cx, cy), 0.13 if s_ % 5 == 0 else 0.045))
    for s_ in (15, 30, 45, 60):
        x, y = polar(rs - _g.get("SUB_NUM_IN", 0.98), 90 - 6 * s_, cx, cy)
        prim.append(affinity.translate(text_poly(str(s_), _g.get("SUB_NUM_V", 0.72), F_VINT), x, y))
    if WORDMARK:
        prim.append(affinity.translate(text_poly(WORDMARK, 0.95 * k, F_VINT, spacing=0.32 * k), 0, 5.35 * k))
        prim.append(affinity.translate(text_poly(LEGEND, 0.40 * k, F_VINT, spacing=0.17 * k), 0, 4.35 * k))
    vis = Point(0, 0).buffer(DIAL_D / 2, 256)
    return {"primary": unary_union(prim).intersection(vis), "secondary": Point(0, 0).buffer(0.001)}


def geometry_retro():
    """ARC dial: hours on a 120-degree fan above centre (12 to 12), minutes on one below (0 to 60), both
    flying back at the right-hand end; a seconds track round the central aperture; wordmark and legend at
    9 and 3."""
    import retro as R
    prim, sec = [], []

    def fan(t, n, major, labels, end_accent, dot_along=False):
        mx, my = t.M
        r_in, r_out = t.hand_l - 1.15, t.hand_l + 0.05
        a0, a1 = t.hand_angle(0), t.hand_angle(1)
        prim.append(LineString([polar(r_in, a0 + (a1 - a0) * i / 120, mx, my) for i in range(121)]).buffer(0.035))
        for k in range(n + 1):
            a = t.hand_angle(k / n)
            big = k % major == 0
            r0 = r_in if big else r_in + 0.55
            w = 0.15 if big else 0.06
            prim.append(seg(polar(r0, a, mx, my), polar(r_out, a, mx, my), w))
        for k, txt in labels:
            a = t.hand_angle(k / n)
            g = text_poly(txt, 0.95, F_SMALL)
            x, y = polar(r_in - 0.85, a, mx, my)
            (sec if (k == n and end_accent) else prim).append(affinity.translate(g, x, y))
        if dot_along:      # just past the end of the track (an outer track sits right outside this one)
            sec.append(Point(*polar((r_in + r_out) / 2, a1 + math.copysign(3.2, a1 - a0), mx, my)).buffer(0.20, 32))
        else:
            sec.append(Point(*polar(r_out + 0.45, a1, mx, my)).buffer(0.20, 32))      # fly-back dot
        prim.append(Point(mx, my).buffer(0.95, 64).difference(Point(mx, my).buffer(0.88, 64)))

    fan(R.MIN, 60, 5, [(m, str(m)) for m in range(0, 61, 10)], True)
    fan(R.HOUR, 24, 2, [(0, "12")] + [(2 * h, str(h)) for h in range(2, 11, 2)] + [(24, "12")], True, dot_along=R.HOUR.coax is not None)
    # seconds track round the aperture
    ra = SEC_APERTURE_D / 2
    prim.append(ring(ra + 0.10, 0.05))
    for s_ in range(60):
        a = 90 - 6 * s_
        r1 = ra + (0.75 if s_ % 15 == 0 else 0.50 if s_ % 5 == 0 else 0.32)
        prim.append(seg(polar(ra + 0.22, a), polar(r1, a), 0.11 if s_ % 5 == 0 else 0.045))
    sec.append(seg(polar(ra + 0.22, 90), polar(ra + 0.78, 90), 0.13))
    # wordmark at 9, legend at 3
    if WORDMARK:
        (wx, wy), (lx, ly) = globals().get("WORDMARK_XY", (-8.3, -0.40)), globals().get("LEGEND_XY", (8.3, -0.25))
        prim.append(affinity.translate(text_poly(WORDMARK, 0.95, F_NUM, spacing=0.40), wx, wy))
        prim.append(affinity.translate(text_poly(LEGEND, 0.36, F_SMALL, spacing=0.20), lx, ly))
    # outer hairline and dots at 2, 4, 8, 10
    prim.append(ring(OPEN_D / 2 - 0.45, 0.04))
    for k in globals().get("DIAL_DOTS", (2, 4, 8, 10)):
        x, y = polar(OPEN_D / 2 - 0.95, 90 - 30 * k)
        prim.append(Point(x, y).buffer(0.13, 32))
    vis = Point(0, 0).buffer(DIAL_D / 2, 256).difference(R.dial_cutouts())
    return {"primary": unary_union(prim).intersection(vis), "secondary": unary_union(sec).intersection(vis)}


def dial_base():
    if DIAL_STYLE == "retro":
        import retro as R
        return Point(0, 0).buffer(DIAL_D / 2, 256).difference(R.dial_cutouts())
    base = Point(0, 0).buffer(DIAL_D / 2, 256).difference(Point(0, 0).buffer(DIAL_HOLE_D / 2, 48))
    return base.difference(Point(*SEC_XY).buffer(SEC_HOLE_D / 2, 32)) if SMALL_SEC else base


# ------------------------------------------------------------------ hands: feuille (leaf) hands
def leaf(y0, y1, w):
    """Pointed leaf from y0 to y1, max width w (intersection of two circles)."""
    h = (y1 - y0) / 2
    R = (h * h + (w / 2) ** 2) / w
    d = R - w / 2
    ym = y0 + h
    return Point(-d, ym).buffer(R, 256).intersection(Point(d, ym).buffer(R, 256))


def spade(y0, w, L):
    """Spade/heart head: two lobes toward the centre, point toward the tip."""
    r = w * 0.33
    lobes = unary_union([Point(-w * 0.27, y0).buffer(r, 64), Point(w * 0.27, y0).buffer(r, 64)])
    point = Polygon([(-w * 0.52, y0 + 0.05), (w * 0.52, y0 + 0.05), (0, y0 + L)])
    return unary_union([lobes, point])


def hand_geom(name):
    if DIAL_STYLE == "retro":
        import retro as R
        t = R.HOUR if name == "hour" else R.MIN
        return t.hand_poly(), t.hand_hole
    if HAND_STYLE == "heart":
        return hand_geom_1919(name)
    if HAND_STYLE == "cathedral":
        return hand_geom_cathedral(name)
    if HAND_STYLE == "dauphine":
        return hand_geom_dauphine(name)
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


def hand_geom_1919(name):
    if name == "seconds" and not SMALL_SEC:
        L, T = SEC_LEN, SEC_TAIL          # central sweep seconds: fine needle, round counterweight
        g = unary_union([Polygon([(0.08, -T), (0.08, 0), (0.035, L), (-0.035, L), (-0.08, 0), (-0.08, -T)]),
                         Point(0, 0).buffer(0.34, 48), Point(0, -T + 0.45).buffer(0.42, 48)])
        return g, HAND_HOLE_S
    if name == "seconds":
        L, T = SEC_LEN, SEC_TAIL
        g = unary_union([Polygon([(0.07, -T), (0.07, 0), (0.035, L), (-0.035, L), (-0.07, 0), (-0.07, -T)]),
                         Point(0, 0).buffer(0.32, 48), Point(0, -T).buffer(0.20, 32)])
        return g, HAND_HOLE_S
    if name == "hour":
        L = HOUR_LEN
        k = HS19
        head = spade(L - 2.55 * k, 2.30 * k, 2.55 * k)
        g = unary_union([Point(0, 0).buffer(max(1.55 * k, HAND_HOLE_H / 2 + 0.45), 96), seg((0, 0), (0, L - 2.6 * k), 0.62 * k), head])
        return g, HAND_HOLE_H
    L = MIN_LEN
    k = HS19
    lance = Polygon([(0, L), (0.62 * k, L - 2.4 * k), (0.30 * k, L - 3.1 * k), (-0.30 * k, L - 3.1 * k), (-0.62 * k, L - 2.4 * k)])
    g = unary_union([Point(0, 0).buffer(max(1.15 * k, HAND_HOLE_M / 2 + 0.40), 96),
                     Polygon([(0.34 * k, 0), (0.28 * k, L - 3.0 * k), (-0.28 * k, L - 3.0 * k), (-0.34 * k, 0)]), lance])
    return g, HAND_HOLE_M


def hand_geom_dauphine(name):
    """Dauphine hand: a long pointed kite, widest at the centre hole, with a short pointed tail. The centre ridge is
    made in build_cushion.make_hands."""
    if name == "seconds":
        return hand_geom_cathedral(name)
    L, w, tail, hole = {"hour": (HOUR_LEN, *_g.get("DAUPHINE_HOUR", (2.15, 1.95)), HAND_HOLE_H),
                        "minute": (MIN_LEN, *_g.get("DAUPHINE_MIN", (1.50, 2.05)), HAND_HOLE_M)}[name]
    e = 0.035                                          # the points are blunted to 0.07, not knife-sharp
    return Polygon([(w / 2, 0), (e, L), (-e, L), (-w / 2, 0), (-e, -tail), (e, -tail)]), hole


def _cathedral_parts(name):
    """(outline, luminous panes) of a cathedral hand: a slim neck, an arched window and a fine point."""
    if name == "hour":
        L, y0, w, neck, hub = HOUR_LEN, 2.55, 1.95, 0.42, 1.10
    else:
        L, y0, w, neck, hub = MIN_LEN, 5.10, 1.15, 0.34, 0.85
    tip = 1.75 if name == "hour" else 2.35
    yb = L - tip                                       # shoulder where the window ends
    k = 0.62
    body = Polygon([(neck / 2, y0 - 0.35), (w / 2 * k, y0 + 0.25)] +
                   [(w / 2 * (k + (1 - k) * math.sin(math.pi / 2 * t / 12)), y0 + 0.25 + (yb - 0.55 - y0 - 0.25) * t / 12) for t in range(1, 13)] +
                   [(w / 2 * math.cos(math.pi / 2 * t / 10) ** 0.9 * 1.0 + 0.11 * (1 - math.cos(math.pi / 2 * t / 10)), yb - 0.55 + 0.85 * math.sin(math.pi / 2 * t / 10)) for t in range(1, 11)] +
                   [(0.035, L), (-0.035, L)] +
                   [(-(w / 2 * math.cos(math.pi / 2 * t / 10) ** 0.9 + 0.11 * (1 - math.cos(math.pi / 2 * t / 10))), yb - 0.55 + 0.85 * math.sin(math.pi / 2 * t / 10)) for t in range(10, 0, -1)] +
                   [(-w / 2 * (k + (1 - k) * math.sin(math.pi / 2 * t / 12)), y0 + 0.25 + (yb - 0.55 - y0 - 0.25) * t / 12) for t in range(12, 0, -1)] +
                   [(-w / 2 * k, y0 + 0.25), (-neck / 2, y0 - 0.35)]).buffer(0)
    window = body.buffer(-0.17, join_style=1).intersection(Point(0, 0).buffer(yb + 0.12, 128))
    bars = [seg((-2, y), (2, y), 0.14) for y in ((y0 + (yb - y0) * 0.50,) if name == "hour" else (y0 + (yb - y0) * 0.36, y0 + (yb - y0) * 0.70))]
    if name == "hour":
        bars.append(seg((0, y0 + (yb - y0) * 0.50), (0, L), 0.14))
    panes = window.difference(unary_union(bars)).buffer(-0.02).buffer(0.02)
    out = unary_union([Point(0, 0).buffer(hub, 96), Polygon([(neck / 2 + 0.05, 0), (neck / 2, y0), (-neck / 2, y0), (-neck / 2 - 0.05, 0)]), body])
    return out, panes


def hand_geom_cathedral(name):
    if name == "seconds":
        L, T = SEC_LEN, SEC_TAIL
        g = unary_union([Polygon([(0.075, -T), (0.075, 0), (0.04, L), (-0.04, L), (-0.075, 0), (-0.075, -T)]),
                         Point(0, 0).buffer(0.32, 48), Point(0, -T).buffer(0.17, 32)])
        return g, HAND_HOLE_S
    return _cathedral_parts(name)[0], HAND_HOLE_H if name == "hour" else HAND_HOLE_M


def hand_geom_leaf(name, w_hour, w_min):
    """CUSHION 35's leaf (feuille) hands drawn at this watch's hand lengths, for an alternate finish."""
    if name == "hour":
        return unary_union([leaf(0.55, HOUR_LEN, w_hour), Point(0, 0).buffer(0.95, 96), seg((0, 0), (0, 1.2), 0.42)]), HAND_HOLE_H
    return unary_union([leaf(0.50, MIN_LEN, w_min), Point(0, 0).buffer(0.70, 96), seg((0, 0), (0, 1.2), 0.32)]), HAND_HOLE_M


def hand_geom_baton(name, w):
    """Straight baton hand (stock 'Baton Straight' pairs): a ring boss round the hole, a straight bar of
    width w and a short pointed tip, at this watch's hand lengths."""
    L = HOUR_LEN if name == "hour" else MIN_LEN
    hole = HAND_HOLE_H if name == "hour" else HAND_HOLE_M
    boss = Point(0, 0).buffer(hole / 2 + 0.45, 128)
    tip = 1.0 * w
    bar = Polygon([(-w / 2, 0), (w / 2, 0), (w / 2, L - tip), (0, L), (-w / 2, L - tip)])
    return unary_union([boss, bar]), hole


def hand_fill(name):
    """Gold 'lume' fill inside the dark hand outline (1919 style only)."""
    if HAND_STYLE == "cathedral" and name != "seconds":
        return unary_union([p for p in getattr(_cathedral_parts(name)[1], "geoms", [_cathedral_parts(name)[1]]) if p.area > 0.03])
    if HAND_STYLE != "heart" or name == "seconds":
        return None
    g, _ = hand_geom_1919(name)
    hub = Point(0, 0).buffer((2.0 if name == "hour" else 1.6) * HS19, 64)
    f = g.buffer(-0.15, join_style=2).difference(hub)
    if f.is_empty:
        return None
    if f.geom_type == "MultiPolygon":
        f = max(f.geoms, key=lambda p: p.area) if name == "minute" else unary_union([p for p in f.geoms if p.area > 0.05])
    return f


def hand_outline(name):
    g, _ = hand_geom(name)
    return list(g.simplify(0.003).exterior.coords)[:-1]


COLOURWAYS = _g.get("COLOURWAYS") or ({"white enamel": ("#f4f2ec", "#1b1712", "#d7a06a"),
               "silver": ("#e3e3df", "#161616", "#c98f5c"),
               "black": ("#18181a", "#d6b07c", "#f0e2c8")}
              if DIAL_STYLE == "1919" else
              {"ivory": ("#ece4d2", "#15171c", "#b3261e"),
               "slate": ("#2c3036", "#ece6d6", "#d0473b"),
               "racing green": ("#1f3a2d", "#efe8d4", "#e0b04a")})


def write_svg(path, layers, bg=None, guides=True):
    W = DIAL_D + 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{W}mm" viewBox="{-W/2} {-W/2} {W} {W}">']   # geom_d already flips y for SVG
    if bg:
        out.append(f'<path d="{geom_d(dial_base())}" fill="{bg}" fill-rule="evenodd"/>')
    for g, col in layers:
        out.append(f'<path d="{geom_d(g)}" fill="{col}" fill-rule="evenodd"/>')
    if guides:
        out.append(f'<path d="{geom_d(dial_base())}" fill="none" stroke="#e0218a" stroke-width="0.03"/>')
        out.append(f'<circle r="{OPEN_D/2}" fill="none" stroke="#2196f3" stroke-width="0.03" stroke-dasharray="0.3 0.2"/>')
    out.append("</svg>")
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
    for name in HANDS:
        geom, hd = hand_geom(name)
        msp.add_lwpolyline(list(affinity.translate(geom, x, 0).exterior.coords), close=True, dxfattribs={"layer": "CUT"})
        msp.add_circle((x, 0), hd / 2, dxfattribs={"layer": "HOLE"})
        x += 6.0
    doc.saveas(f"{oh}/hands_profiles.dxf")
    parts, x, tops = [], -6.0, []
    ly = max(2.4, max(-hand_geom(n)[0].bounds[1] for n in HANDS) + 0.8)   # labels clear the tails
    for name in HANDS:
        geom, hd = hand_geom(name)
        p = affinity.translate(geom, x, 0)      # geom_d flips y for SVG, so the tip points up
        tops.append(geom.bounds[3])
        parts.append(f'<path d="{geom_d(p)}" fill="#1c2e6e" stroke="#000" stroke-width="0.02"/>')
        parts.append(f'<circle cx="{x}" cy="0" r="{hd/2}" fill="#fff" stroke="#00f" stroke-width="0.02"/>')
        parts.append(f'<text x="{x}" y="{ly:.2f}" font-size="0.6" text-anchor="middle" font-family="sans-serif">'
                     f'<tspan x="{x}">{name.upper()}</tspan><tspan x="{x}" dy="0.8">Ø{hd:.2f}</tspan></text>')
        x += 6.0
    open(f"{oh}/hands_profiles_1to1.svg", "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="19mm" height="{max(tops) + ly + 2.6:.1f}mm" '
        f'viewBox="-9.5 {-(max(tops) + 1.0):.2f} 19 {max(tops) + ly + 2.6:.2f}">' + "".join(parts) + "</svg>")
    print("angle art written")
