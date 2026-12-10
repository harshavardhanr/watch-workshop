"""
Hand profiles (mm). Hand points to +Y, pinion centre at origin.
Field-style pencil hands with open lume channels; lollipop seconds with counterweight.
"""
import math
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from params import HOUR_LEN, MIN_LEN, SEC_LEN, SEC_TAIL, HAND_HOLE_H, HAND_HOLE_M, HAND_HOLE_S

SPEC = {
    # name: (length, half-width, boss radius, tip length, slot half-width, slot start, hole)
    "hour":   (HOUR_LEN, 0.72, 1.20, 1.25, 0.40, 2.05, HAND_HOLE_H),
    "minute": (MIN_LEN,  0.55, 0.88, 1.55, 0.28, 1.85, HAND_HOLE_M),
}


def pencil(name):
    L, w, rb, tl, sw, s0, hole = SPEC[name]
    body = Polygon([(w, 0), (w, L - tl), (0, L), (-w, L - tl), (-w, 0)])
    plate = unary_union([body, Point(0, 0).buffer(rb, 96)])
    slot = Polygon([(sw, s0), (sw, L - tl - 0.35), (0, L - 0.55 - tl * 0.25),
                    (-sw, L - tl - 0.35), (-sw, s0)])
    slot = slot.buffer(-0.06, join_style=2).buffer(0.06)
    return plate, [slot], hole


def seconds():
    L, T = SEC_LEN, SEC_TAIL
    shaft = Polygon([(0.15, -T + 0.6), (0.15, 0), (0.09, L), (-0.09, L), (-0.15, 0), (-0.15, -T + 0.6)])
    boss = Point(0, 0).buffer(0.55, 64)
    lolly = Point(0, L - 3.0).buffer(0.62, 64)
    cw = Point(0, -T + 0.85).buffer(0.80, 64)
    plate = unary_union([shaft, boss, lolly, cw])
    lume = [Point(0, L - 3.0).buffer(0.40, 48)]
    return plate, lume, HAND_HOLE_S


def hand_geom(name):
    if name == "seconds":
        return seconds()
    return pencil(name)


def hand_paths(name):
    plate, holes, _ = hand_geom(name)
    outline = list(plate.exterior.coords)[:-1]
    hp = [list(h.exterior.coords)[:-1] for h in holes]
    return outline, hp


if __name__ == "__main__":
    import os, ezdxf
    from dial_art import geom_d
    from params import VARIANT_ID
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", VARIANT_ID, "hands")
    os.makedirs(od, exist_ok=True)
    # SVG sheet, 1:1, cut lines (outline + pinion hole) and lume areas
    parts = []
    x = -6
    doc = ezdxf.new()
    msp = doc.modelspace()
    doc.layers.add("CUT", color=1); doc.layers.add("LUME", color=2); doc.layers.add("HOLE", color=5)
    for name in ("hour", "minute", "seconds"):
        plate, holes, hole_d = hand_geom(name)
        from shapely import affinity
        p = affinity.translate(plate, x, 0)
        hs = [affinity.translate(h, x, 0) for h in holes]
        cut = p.difference(unary_union(hs)) if hs else p
        parts.append(f'<path d="{geom_d(cut)}" fill="#d9d9d9" stroke="#000" stroke-width="0.02" fill-rule="evenodd"/>')
        for h in hs:
            parts.append(f'<path d="{geom_d(h)}" fill="#cfe8b0" stroke="#3a7d0a" stroke-width="0.02"/>')
        parts.append(f'<circle cx="{x}" cy="0" r="{hole_d/2}" fill="#fff" stroke="#00f" stroke-width="0.02"/>')
        parts.append(f'<text x="{x}" y="{4.6}" font-size="0.75" text-anchor="middle" font-family="sans-serif">'
                     f'<tspan x="{x}">{name.upper()}</tspan><tspan x="{x}" dy="1.0">Ø{hole_d:.2f}</tspan></text>')
        msp.add_lwpolyline(list(p.exterior.coords), close=True, dxfattribs={"layer": "CUT"})
        for h in hs:
            msp.add_lwpolyline(list(h.exterior.coords), close=True, dxfattribs={"layer": "LUME"})
        msp.add_circle((x, 0), hole_d / 2, dxfattribs={"layer": "HOLE"})
        x += 6
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="24mm" height="24mm" viewBox="-12 -15 24 22.5">'
           '<g transform="scale(1,1)">' + "\n".join(parts) + "</g></svg>")
    # geom_d flips Y; text uses SVG coords, so place labels below (positive y)
    with open(f"{od}/hands_profiles_1to1.svg", "w") as f:
        f.write(svg)
    doc.saveas(f"{od}/hands_profiles.dxf")
    print("hands written")
