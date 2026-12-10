"""Illustrative 3D movement models for the web viewer (not manufacturer drawings).

Z-up with the caseback side facing +Z; the dial side is z = 0 and below. The stem points to -X, so seen
from the back the crown sits on the left, as on a real movement.

    python3 movement_model.py miyota9039 out/field38-9039/movement.glb
    python3 movement_model.py eta7001    out/forme36-7001/movement.glb
"""
import math
import sys

import cadquery as cq
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

from glb_export import export_glb

# materials: (rgba linear, metal, rough)
RHODIUM = ((0.60, 0.61, 0.63, 1), 1.0, 0.38)
ROTOR = ((0.72, 0.73, 0.75, 1), 1.0, 0.22)
STEEL = ((0.55, 0.57, 0.60, 1), 1.0, 0.25)
GOLD = ((0.80, 0.55, 0.22, 1), 1.0, 0.30)
BLUED = ((0.06, 0.09, 0.30, 1), 1.0, 0.30)
RUBY = ((0.45, 0.01, 0.03, 1), 0.0, 0.08)
BRASS = ((0.70, 0.52, 0.25, 1), 1.0, 0.35)


def C(x, y, r):
    return Point(x, y).buffer(r, 96)


def ext(geom, z, h):
    """Extrude a shapely (Multi)Polygon between z and z+h."""
    polys = [geom] if geom.geom_type == "Polygon" else [p for p in geom.geoms if p.geom_type == "Polygon"]
    solids = []
    for p in polys:
        p = p.simplify(0.004)
        if p.area < 1e-4:
            continue
        outer = [cq.Vector(x, y, z) for x, y in list(p.exterior.coords)[:-1]]
        inner = [cq.Wire.makePolygon([cq.Vector(x, y, z) for x, y in list(i.coords)[:-1]], close=True)
                 for i in p.interiors]
        face = cq.Face.makeFromWires(cq.Wire.makePolygon(outer, close=True), inner)
        solids.append(cq.Solid.extrudeLinear(face, cq.Vector(0, 0, h)))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def gear(x, y, r, n, depth=None, hole=0.0, spokes=0):
    depth = depth or max(0.12, r * 0.07)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        da = 2 * math.pi / n
        for f, rr in ((0.0, r - depth), (0.18, r), (0.50, r), (0.68, r - depth)):
            pts.append((x + rr * math.cos(a + f * da), y + rr * math.sin(a + f * da)))
    g = Polygon(pts)
    if spokes:
        rim_in = r - depth - max(0.35, r * 0.18)
        win = C(x, y, rim_in).difference(C(x, y, max(hole + 0.35, r * 0.22)))
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            arm = affinity.rotate(box(0, -max(0.12, r * 0.07), rim_in + 0.1, max(0.12, r * 0.07)),
                                  a, origin=(0, 0), use_radians=True)
            win = win.difference(affinity.translate(arm, x, y))
        g = g.difference(win)
    if hole:
        g = g.difference(C(x, y, hole))
    return g


def balance(x, y, r):
    ring = C(x, y, r).difference(C(x, y, r - 0.42))
    arms = unary_union([affinity.translate(affinity.rotate(box(-r + 0.2, -0.16, r - 0.2, 0.16), a, origin=(0, 0)), x, y)
                        for a in (0, 120, 240)])
    # timing screws / weights on the rim
    weights = unary_union([C(x + (r - 0.1) * math.cos(math.radians(a)), y + (r - 0.1) * math.sin(math.radians(a)), 0.32)
                           for a in range(15, 360, 30)])
    return unary_union([ring, arms, C(x, y, 0.55), weights])


def hairspring(x, y, r0, r1, turns):
    pts = []
    n = int(turns * 90)
    for i in range(n + 1):
        t = i / n
        a = 2 * math.pi * turns * t
        rr = r0 + (r1 - r0) * t
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return LineString(pts).buffer(0.045, 6)


def text(s, x, y, size, angle=0, weight="bold"):
    fp = FontProperties(family="DejaVu Sans", weight=weight)
    tp = TextPath((0, 0), s, size=size, prop=fp)
    polys = []
    for poly in tp.to_polygons():
        if len(poly) >= 3:
            polys.append(Polygon(poly).buffer(0))
    # even-odd: letters with counters
    shape = None
    for p in sorted(polys, key=lambda p: -p.area):
        shape = p if shape is None else (shape.difference(p) if shape.contains(p) else shape.union(p))
    b = shape.bounds
    shape = affinity.translate(shape, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)
    return affinity.translate(affinity.rotate(shape, angle, origin=(0, 0)), x, y)


def screw(x, y, z, r=0.62, h=0.22, ang=30):
    head = cq.Workplane("XY").workplane(offset=z).center(x, y).circle(r).extrude(h)
    head = head.edges(">Z").fillet(min(0.12, h * 0.5))
    slot = (cq.Workplane("XY").workplane(offset=z + h * 0.45).center(x, y)
            .rect(2 * r + 0.2, 0.16).extrude(h).rotate((x, y, 0), (x, y, 1), ang))
    return head.cut(slot)


def jewel(x, y, z, r=0.42):
    j = cq.Workplane("XY").workplane(offset=z).center(x, y).circle(r).circle(0.08).extrude(0.07)
    return j


def chaton(x, y, z, r=0.75):
    return cq.Workplane("XY").workplane(offset=z).center(x, y).circle(r).circle(0.45).extrude(0.06)


def union(items):
    items = [i for i in items if i is not None]
    out = items[0]
    for i in items[1:]:
        out = out.union(i)
    return out


def stem(r_mov, z):
    s = cq.Workplane("YZ").workplane(offset=-(r_mov + 4.5)).center(0, z).circle(0.45).extrude(r_mov + 4.5 - r_mov + 1.2)
    sq = cq.Workplane("YZ").workplane(offset=-(r_mov - 1.0)).center(0, z).rect(0.7, 0.7).extrude(0.9)
    return s.union(sq)


# --------------------------------------------------------------------------- Miyota 9039
def miyota9039():
    R, H = 13.0, 3.90
    parts = []
    plate_top, bridge_top = 1.35, 2.55
    bx, by, br = 6.4, -6.6, 4.25                      # balance (visible, lower right from the back)
    plate = C(0, 0, R).difference(box(-R - 1, -0.7, -R + 0.9, 0.7))
    parts.append(("main_plate", ext(plate, 0, plate_top), *RHODIUM))

    gap = 0.22
    win = C(bx, by, br + 0.55)
    mainb = C(0, 0, R - 0.45).difference(win.buffer(gap))
    # split the bridge into an automatic bridge and a train bridge with a visible joint line
    cut = LineString([(-1, 13), (2.2, 2.0), (13, -1.5)]).buffer(gap / 2)
    pieces = list(mainb.difference(cut).geoms) if mainb.difference(cut).geom_type == "MultiPolygon" else [mainb.difference(cut)]
    for i, p in enumerate(sorted(pieces, key=lambda p: -p.area)):
        parts.append((f"bridge_{i+1}", ext(p, plate_top, bridge_top - plate_top), *RHODIUM))

    # balance, hairspring, cock
    parts.append(("balance_wheel", ext(balance(bx, by, br), plate_top + 0.25, 0.42), *GOLD))
    parts.append(("hairspring", ext(hairspring(bx, by, 0.75, 2.9, 11), plate_top + 0.75, 0.16), *BLUED))
    cock = unary_union([C(bx, by, 1.55),
                        affinity.rotate(box(bx, by - 1.0, bx + 6.0, by + 1.0), -50, origin=(bx, by))]).intersection(C(0, 0, R - 0.45))
    parts.append(("balance_cock", ext(cock, bridge_top - 0.05, 0.55), *RHODIUM))
    parts.append(("regulator", ext(affinity.rotate(box(bx - 0.25, by, bx + 0.25, by + 3.2), 35, origin=(bx, by)), bridge_top + 0.5, 0.1), *STEEL))

    top = bridge_top
    jewels = [(bx, by, bridge_top + 0.5), (3.6, 4.8, top), (8.6, 1.6, top), (2.0, -3.4, top), (10.2, -3.2, top)]
    for i, (x, y, z) in enumerate(jewels):
        parts.append((f"chaton_{i}", chaton(x, y, z), *GOLD))
        parts.append((f"jewel_{i}", jewel(x, y, z + 0.06), *RUBY))
    screws = [(11.2, 2.6, top), (6.8, 9.6, top), (1.2, -11.6, top), (10.4, -7.8, bridge_top + 0.5), (-3.2, -11.4, top),
              (-10.6, 5.8, top)]
    parts.append(("screws", union([screw(x, y, z, ang=37 * i) for i, (x, y, z) in enumerate(screws)]), *STEEL))

    # winding train under the rotor: ratchet wheel + reversing wheels (shown when the rotor is hidden)
    parts.append(("ratchet_wheel", ext(gear(-4.6, 4.2, 4.0, 48, spokes=0, hole=0.45), top, 0.32), *STEEL))
    parts.append(("reversing_wheels", ext(unary_union([gear(-1.0, -3.6, 1.9, 26, hole=0.25, spokes=4),
                                                       gear(2.5, -0.8, 1.5, 20, hole=0.2, spokes=4)]), top, 0.2), *GOLD))
    parts.append(("wheel_screws", union([screw(-4.6, 4.2, top + 0.32, r=0.8, h=0.22, ang=10)]), *STEEL))

    # rotor: half disc with a heavy rim, ball-bearing hub, raised wordmark
    rz = top + 0.45
    half = Polygon([(0, 0)] + [(14 * math.cos(math.radians(a)), 14 * math.sin(math.radians(a))) for a in range(65, 246, 3)])
    disc = C(0, 0, R - 0.3).intersection(half).difference(C(0, 0, 2.3))
    rim = C(0, 0, R - 0.3).difference(C(0, 0, R - 2.0)).intersection(half)
    parts.append(("rotor", union([ext(disc, rz, 0.45), ext(rim, rz - 0.25, 0.85)]), *ROTOR))
    hub = (cq.Workplane("XY").workplane(offset=rz - 0.2).circle(2.5).circle(0.6).extrude(0.85))
    parts.append(("rotor_bearing", hub.union(union([screw(1.55 * math.cos(math.radians(a)), 1.55 * math.sin(math.radians(a)),
                                                           rz + 0.65, r=0.38, h=0.15, ang=a) for a in (30, 150, 270)])), *STEEL))
    word = unary_union([text("MIYOTA", -5.0, 3.4, 1.55, angle=-25), text("JAPAN", -4.8, -1.0, 0.85, angle=-25),
                        text("24 JEWELS", -6.6, -3.0, 0.7, angle=-25, weight="normal")])
    parts.append(("rotor_engraving", ext(word, rz + 0.45, 0.05), *GOLD))

    # dial side: hand pipes and stem
    pipes = union([cq.Workplane("XY").workplane(offset=-1.74).circle(r).extrude(1.74 + 0.1 * i)
                   for i, r in enumerate((0.76, 0.50, 0.12))])
    parts.append(("hand_pipes", pipes, *BRASS))
    parts.append(("stem", stem(R, 0.9), *STEEL))
    return parts, {"R": R, "H": H, "rotor": True}


# --------------------------------------------------------------------------- ETA / Peseux 7001
def eta7001():
    R, H = 11.65, 2.50
    parts = []
    plate_top, top = 0.95, 1.95
    bx, by, br = 4.6, -5.4, 3.75                      # balance lower right from the back
    plate = C(0, 0, R).difference(box(-R - 1, -0.6, -R + 0.8, 0.6))
    parts.append(("main_plate", ext(plate, 0, plate_top), *RHODIUM))

    gap = 0.24
    win = C(bx, by, br + 0.5).buffer(gap)
    whole = C(0, 0, R - 0.4).difference(win)
    barrel = whole.intersection(box(-R, 0.6, R, R))                        # top half
    train = whole.intersection(box(-R, -R, R, 0.6 - gap)).difference(box(bx - 1.2, -R, R, 0.6))   # lower left
    third = whole.intersection(box(bx - 1.2 + gap, -1.2, R, 0.6 - gap))    # small piece right of centre
    parts.append(("barrel_bridge", ext(barrel, plate_top, top - plate_top), *RHODIUM))
    parts.append(("train_bridge", ext(train, plate_top, top - plate_top), *RHODIUM))
    if third.area > 0.5:
        parts.append(("fourth_wheel_bridge", ext(third, plate_top, top - plate_top), *RHODIUM))

    # winding: ratchet wheel + crown wheel on the barrel bridge (the 7001's signature look)
    parts.append(("ratchet_wheel", ext(gear(1.4, 5.0, 4.1, 56, hole=0.5), top, 0.30), *STEEL))
    parts.append(("crown_wheel", ext(gear(-5.1, 5.6, 2.05, 28, hole=0.3), top, 0.26), *STEEL))
    parts.append(("click", ext(affinity.rotate(box(4.6, 7.4, 7.6, 7.9), -20, origin=(5.6, 7.6)), top, 0.18), *STEEL))
    parts.append(("wheel_screws", union([screw(1.4, 5.0, top + 0.30, r=0.95, h=0.24, ang=20),
                                         screw(-5.1, 5.6, top + 0.26, r=0.62, h=0.2, ang=80)]), *STEEL))

    # balance + cock
    parts.append(("balance_wheel", ext(balance(bx, by, br), plate_top + 0.15, 0.36), *GOLD))
    parts.append(("hairspring", ext(hairspring(bx, by, 0.7, 2.55, 10), plate_top + 0.6, 0.14), *BLUED))
    cock = unary_union([C(bx, by, 1.4), affinity.rotate(box(bx, by - 0.95, bx + 5.5, by + 0.95), 70, origin=(bx, by))])
    cock = cock.intersection(C(0, 0, R - 0.4))
    parts.append(("balance_cock", ext(cock, top - 0.05, 0.45), *RHODIUM))
    parts.append(("regulator", ext(affinity.rotate(box(bx - 0.22, by, bx + 0.22, by + 2.8), 150, origin=(bx, by)), top + 0.4, 0.09), *STEEL))

    jewels = [(bx, by, top + 0.4), (-2.0, -2.6, top), (-4.4, -5.6, top), (0.6, -7.4, top), (6.9, -0.4, top)]
    for i, (x, y, z) in enumerate(jewels):
        parts.append((f"chaton_{i}", chaton(x, y, z, r=0.68), *GOLD))
        parts.append((f"jewel_{i}", jewel(x, y, z + 0.06, r=0.38), *RUBY))
    screws = [(-8.6, 3.0, top), (7.8, 6.6, top), (-8.0, -4.4, top), (-2.6, -9.6, top), (9.6, -1.0, top),
              (bx + 2.0, by + 3.4, top + 0.4)]
    parts.append(("screws", union([screw(x, y, z, r=0.55, h=0.2, ang=41 * i) for i, (x, y, z) in enumerate(screws)]), *STEEL))
    word = unary_union([text("17", -4.4, -2.4, 1.1), text("SEVENTEEN JEWELS", -3.6, -0.55, 0.62, weight="normal")])
    parts.append(("bridge_engraving", ext(word, top, 0.04), *GOLD))

    # dial side: centre pipes + small-seconds pivot at 6 (dial side, mirrored here)
    pipes = union([cq.Workplane("XY").workplane(offset=-1.24).circle(r).extrude(1.24 + 0.1 * i)
                   for i, r in enumerate((0.65, 0.40))])
    pipes = pipes.union(cq.Workplane("XY").workplane(offset=-0.9).center(0, -6.4).circle(0.1).extrude(0.9))
    parts.append(("hand_pipes", pipes, *BRASS))
    parts.append(("stem", stem(R, 0.7), *STEEL))
    return parts, {"R": R, "H": H, "rotor": False}


MODELS = {"miyota9039": miyota9039, "eta7001": eta7001}

if __name__ == "__main__":
    kind, path = sys.argv[1], sys.argv[2]
    parts, meta = MODELS[kind]()
    flat = [(n, o, rgba, m, r) for n, o, rgba, m, r in parts]
    for n, o, *_ in flat:
        v = o.val() if len(o.vals()) == 1 else cq.Compound.makeCompound(o.vals())
        if not v.isValid():
            print("warning: invalid", n)
    export_glb(flat, path)
    print("wrote", path, len(flat), "parts")
