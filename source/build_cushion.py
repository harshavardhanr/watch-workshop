"""
Cushion-case model for STYLE == "cushion" variants (ANGLE 35 / ETA 7001).
  WATCH_VARIANT=angle35_7001 python3 build_cushion.py
Outputs STEP/STL per part plus assembly STEP + GLB in out/<VARIANT_ID>/.

Frames: the case frame has the strap along Y. Movement, casing ring, clamps, dial and hands are built in
the movement frame (stem +X, 12 o'clock +Y) and turned by MOV_ROT into the case.
"""
import math, os
import cadquery as cq
from shapely.geometry import Polygon, Point
from params import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", VARIANT_ID)
os.makedirs(OUT, exist_ok=True)

ROT = MOV_ROT
CA = math.radians(CROWN_ANG)
UX, UY = math.cos(CA), math.sin(CA)                   # crown direction (case frame)
SCALLOP_C = 16.90 + SCALLOP_R                          # scallop axis (only if SCALLOP_R > 0)
SCALLOP_XY = (SCALLOP_C * UX, SCALLOP_C * UY)
# crown inner face: clears the scallop walls by 0.2, or the case side by CROWN_GAP when there is no scallop
CROWN_R0 = 17.75 if SCALLOP_R > 0 else cushion_r(CROWN_ANG) + CROWN_GAP


# ------------------------------------------------------------------ 2D outlines
def cushion_poly(a=CUSHION_A, n=CUSHION_N, k=720):
    pts = []
    for i in range(k):
        t = 360.0 * i / k
        r = cushion_r(t, a, n)
        pts.append((r * math.cos(math.radians(t)), r * math.sin(math.radians(t))))
    return Polygon(pts)


def caseback_poly(extra=0.0):
    """Caseback outline: cushion inset by CB_INSET, with a notch round the crown scallop, corners eased."""
    p = cushion_poly().buffer(-(CB_INSET - extra), 128)
    if SCALLOP_R > 0:
        p = p.difference(Point(*SCALLOP_XY).buffer(SCALLOP_R + 0.80 - extra, 128))
    return p.buffer(-0.6, 64).buffer(0.6, 64)


def resample(poly, n=240):
    ring = poly.exterior
    L = ring.length
    return [ring.interpolate(L * i / n).coords[0] for i in range(n)]


def spline_solid(poly, z0, z1, n=240):
    pts = [cq.Vector(x, y, z0) for x, y in resample(poly, n)]
    edge = cq.Edge.makeSpline(pts, periodic=True)
    face = cq.Face.makeFromWires(cq.Wire.assembleEdges([edge]))
    return cq.Workplane("XY").newObject([cq.Solid.extrudeLinear(face, cq.Vector(0, 0, z1 - z0))])


def cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def axis_cyl(d, r0, r1, z, ux=UX, uy=UY):
    """Cylinder along the radial direction (ux, uy) from radius r0 to r1 at height z."""
    c = cq.Workplane("YZ").workplane(offset=r0).center(0, z).circle(d / 2).extrude(r1 - r0)
    return c.rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(uy, ux)))


def x_cyl(d, x0, x1, y=0.0, z=0.0):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0)


def try_fillet(obj, sel, radii):
    for r in radii:
        try:
            f = sel(obj).fillet(r)
            if f.val().isValid():
                return f
        except Exception:
            pass
    return obj


# ------------------------------------------------------------------ case
def lug(sign_y, sign_x):
    """One lug: flat underside, half-round tip concentric with the bar hole, and a straight top flank that
    leaves the tip circle tangentially and runs into the case side below the rounded top edge.
    No inflection anywhere, so the top reads as one smooth line. Every edge softened."""
    s = sign_y
    r = LUG_TIP_R
    cy, cz = BAR_Y, BAR_Z
    qy, qz = 14.0, LUG_JOIN_Z                         # inside the cushion for every lug face
    # upper tangent point from Q to the tip circle (local frame u = s*y)
    du, dz = qy - cy, qz - cz
    d = math.hypot(du, dz)
    phi = math.atan2(dz, du)
    alpha = math.acos(r / d)
    cands = [phi - alpha, phi + alpha]
    t = max(cands, key=lambda a: math.sin(a))
    tu, tz = cy + r * math.cos(t), cz + r * math.sin(t)
    tm = (-math.pi / 2 + t) / 2                        # arc midpoint, through the outermost tip
    mu, mz = cy + r * math.cos(tm), cz + r * math.sin(tm)
    x0 = LUG_W / 2 if sign_x > 0 else -(LUG_W / 2 + LUG_T)
    wp = (cq.Workplane("YZ").workplane(offset=x0)
          .moveTo(s * qy, cz - r)
          .lineTo(s * cy, cz - r)
          .threePointArc((s * mu, mz), (s * tu, tz))
          .lineTo(s * qy, qz)
          .close())
    l = wp.extrude(LUG_T)
    for rr in (LUG_EDGE_R, 0.35, 0.25):
        try:
            f = l.faces(">X").edges().fillet(rr).faces("<X").edges().fillet(rr)
            if f.val().isValid():
                return f
        except Exception:
            pass
    return l


def make_case():
    body = spline_solid(cushion_poly(), CASE_BOT_Z, MID_TOP_Z)
    body = try_fillet(body, lambda o: o.faces(">Z").edges(), (TOP_EDGE_R, 0.8, 0.6))
    body = try_fillet(body, lambda o: o.faces("<Z").edges(), (CB_EDGE_R, 0.4))
    bezel = cyl(BEZEL_R, MID_TOP_Z - 0.3, BEZEL_TOP_Z)
    bezel = try_fillet(bezel, lambda o: o.faces(">Z").edges(), (0.55, 0.4))
    case = body.union(bezel)
    for sy in (1, -1):
        for sx in (1, -1):
            case = case.union(lug(sy, sx))

    # crown scallop (vertical), its edges eased
    if SCALLOP_R > 0:
        case = case.cut(cyl(SCALLOP_R, CASE_BOT_Z - 1, BEZEL_TOP_Z + 1, *SCALLOP_XY))

        def scallop_edges(o):
            sx, sy = SCALLOP_XY
            keep = [e for e in o.edges().vals()
                    if abs(math.hypot(e.Center().x - sx, e.Center().y - sy) - SCALLOP_R) < 0.6 and e.geomType() != "LINE"]
            return o.newObject(keep)
        case = try_fillet(case, scallop_edges, (0.40, 0.30, 0.20))

    # openings: crystal bore, conical rehaut, shoulder, back bore, caseback recess
    case = case.cut(cyl(CRYSTAL_BORE_D / 2, CRYSTAL_Z, BEZEL_TOP_Z + 1))
    cone = cq.Solid.makeCone(OPEN_D / 2, REHAUT_D / 2, CRYSTAL_Z - SHOULDER_Z + 0.002,
                             cq.Vector(0, 0, SHOULDER_Z - 0.001), cq.Vector(0, 0, 1))
    case = case.cut(cq.Workplane("XY").newObject([cone]))
    case = case.cut(cyl(BORE_D / 2, CASE_BOT_Z - 1, SHOULDER_Z))
    case = case.cut(spline_solid(caseback_poly(extra=0.05), CASE_BOT_Z - 0.5, SEAT_Z))

    # crown tube, spring-bar holes, caseback screw holes
    case = case.cut(axis_cyl(TUBE_BORE_D, BORE_D / 2 - 0.5, CROWN_R0 + 0.5, STEM_Z))
    for sy in (1, -1):
        case = case.cut(x_cyl(BAR_HOLE_D, -(LUG_W / 2 + LUG_T + 1), LUG_W / 2 + LUG_T + 1, sy * BAR_Y, BAR_Z))
    for a in SCREW_ANGS:
        x, y = SCREW_R * math.cos(math.radians(a)), SCREW_R * math.sin(math.radians(a))
        case = case.cut(cyl(SCREW_TAP_D / 2, SEAT_Z - 0.1, SEAT_Z + 2.1, x, y))
    return case


# ------------------------------------------------------------------ caseback, gasket, crystal, crown
def screw_pts():
    return [(SCREW_R * math.cos(math.radians(a)), SCREW_R * math.sin(math.radians(a))) for a in SCREW_ANGS]


def make_caseback():
    cb = spline_solid(caseback_poly(), CB_BOT_Z, CB_IN_Z)
    cb = try_fillet(cb, lambda o: o.faces("<Z").edges(), (0.25, 0.15))
    for x, y in screw_pts():
        cb = cb.cut(cyl(SCREW_CLR_D / 2, CB_BOT_Z - 0.1, CB_IN_Z + 0.1, x, y))
        cb = cb.cut(cyl(SCREW_HEAD_D / 2, CB_BOT_Z - 0.1, CB_BOT_Z + SCREW_CB_DEPTH, x, y))
    # engraving: two fine concentric rings and a short line pointing to 12 (dial frame)
    for r in (9.0, 8.4):
        cb = cb.cut(cyl(r + 0.06, CB_BOT_Z - 0.1, CB_BOT_Z + 0.06).cut(cyl(r - 0.06, CB_BOT_Z - 0.2, CB_BOT_Z + 0.2)))
    return cb


def make_gasket():
    g = spline_solid(caseback_poly(), CB_IN_Z, SEAT_Z)
    g = g.cut(cyl(BORE_D / 2 + 0.05, CB_IN_Z - 0.1, SEAT_Z + 0.1))
    for x, y in screw_pts():
        g = g.cut(cyl(0.65, CB_IN_Z - 0.1, SEAT_Z + 0.1, x, y))
    return g


def make_crystal():
    c = cyl(CRYSTAL_D / 2, CRYSTAL_Z, CRYSTAL_Z + CRYSTAL_T)
    return try_fillet(c, lambda o: o.faces(">Z").edges(), (0.15,))


def make_crystal_gasket():
    return cyl(CRYSTAL_BORE_D / 2, CRYSTAL_Z, CRYSTAL_Z + CRYSTAL_T - 0.1).cut(cyl(CRYSTAL_D / 2, CRYSTAL_Z - 0.1, CRYSTAL_Z + 2))


def make_crown():
    """Fluted crown with a gently domed end, on the scallop axis."""
    r0, r1 = CROWN_R0, CROWN_R0 + CROWN_T
    c = cq.Workplane("YZ").workplane(offset=r0).center(0, STEM_Z).circle(CROWN_D / 2).extrude(CROWN_T)
    c = try_fillet(c, lambda o: o.faces(">X").edges(), (0.45, 0.3))
    c = try_fillet(c, lambda o: o.faces("<X").edges(), (0.2,))
    n = 20
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        y, z = (CROWN_D / 2 + 0.1) * math.cos(a), (CROWN_D / 2 + 0.1) * math.sin(a) + STEM_Z
        c = c.cut(x_cyl(0.42, r0 + 0.25, r1 - 0.45, y, z))
    neck = x_cyl(1.9, r0 - 1.2, r0 + 0.01, 0, STEM_Z)
    c = c.union(neck)
    return c.rotate((0, 0, 0), (0, 0, 1), CROWN_ANG)


# ------------------------------------------------------------------ casing ring, clamps, movement (movement frame)
def mrot(obj):
    return obj.rotate((0, 0, 0), (0, 0, 1), ROT)


def make_casing_ring():
    """Movement holder: locates the 7001 radially, carries the dial edge, bears on the case shoulder,
    and is pressed up by the caseback. The dial sits in its pocket and is never clamped."""
    prof = [(RING_ID / 2, 0.0), (RING_DIAL_R, 0.0), (RING_DIAL_R, SHOULDER_Z), (RING_OD / 2, SHOULDER_Z),
            (RING_OD / 2, CB_IN_Z), (RING_STEP_R, CB_IN_Z), (RING_STEP_R, -MOV_H), (RING_ID / 2, -MOV_H)]
    ring = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
    # stem slot (movement frame +X)
    ring = ring.cut(cq.Workplane("XY").box(4.0, 1.7, 1.7).translate((RING_OD / 2 - 1.0, 0, STEM_Z)))
    return mrot(ring)


def make_clamps():
    """Two casing clamps screwed to the movement back, hooking over the ring's back face."""
    out = None
    for a in CLAMP_ANGS:
        tab = (cq.Workplane("XY").workplane(offset=-MOV_H - CLAMP_T).center(11.85, 0)
               .rect(1.9, 1.8).extrude(CLAMP_T))
        tab = try_fillet(tab, lambda o: o.edges("|Z"), (0.4,))
        head = cyl(0.65, -MOV_H - CLAMP_T - 0.12, -MOV_H - CLAMP_T, 11.25, 0)
        head = head.cut(cq.Workplane("XY").box(1.6, 0.18, 0.1).translate((11.25, 0, -MOV_H - CLAMP_T - 0.09)))
        part = tab.union(head).rotate((0, 0, 0), (0, 0, 1), a)
        out = part if out is None else out.union(part)
    return mrot(out)


def make_movement():
    m = cyl(MOV_D / 2, -MOV_H, 0.0)
    posts = cyl(HAND_HOLE_H / 2 - 0.01, 0, HOUR_Z + HAND_T + 0.08)
    posts = posts.union(cyl(HAND_HOLE_M / 2 - 0.01, 0, POST_TOP_Z))
    posts = posts.union(cyl(HAND_HOLE_S / 2 - 0.005, 0, SEC_Z + HAND_T, 0, -SEC_OFF))
    stem = x_cyl(0.9, MOV_D / 2 - 1.0, CROWN_R0 + 0.8, 0, STEM_Z)
    return mrot(m), mrot(posts.union(stem))


def make_dial():
    d = cyl(DIAL_D / 2, 0, DIAL_T)
    d = d.cut(cyl(DIAL_HOLE_D / 2, -0.5, 1))
    d = d.cut(cyl(SEC_HOLE_D / 2, -0.5, 1, 0, -SEC_OFF))
    return mrot(d)


def shapely_extrude(geom, z, h):
    polys = [geom] if geom.geom_type == "Polygon" else [p for p in geom.geoms if p.geom_type == "Polygon"]
    solids = []
    for p in polys:
        p = p.simplify(0.005)
        if p.area < 1e-4:
            continue
        outer = cq.Wire.makePolygon([cq.Vector(x, y, z) for x, y in list(p.exterior.coords)[:-1]], close=True)
        inners = [cq.Wire.makePolygon([cq.Vector(x, y, z) for x, y in list(i.coords)[:-1]], close=True) for i in p.interiors]
        solids.append(cq.Solid.extrudeLinear(cq.Face.makeFromWires(outer, inners), cq.Vector(0, 0, h)))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def make_dial_print():
    import angle_art
    g = angle_art.geometry()
    return mrot(shapely_extrude(g["primary"], DIAL_T, 0.03)), mrot(shapely_extrude(g["secondary"], DIAL_T + 0.001, 0.03))


HAND_POSE = {"hour": -52.0, "minute": 58.0, "seconds": 140.0}   # about 10:10 on the dial


def make_hands():
    import angle_art
    out = {}
    for name, z, hole, boss, h, centre in (
        ("hour", HOUR_Z, HAND_HOLE_H, 1.90, 0.10, (0, 0)),
        ("minute", MIN_Z, HAND_HOLE_M, 1.40, 0.10, (0, 0)),
        ("seconds", SEC_Z, HAND_HOLE_S, 0.50, -0.18, (0, -SEC_OFF)),
    ):
        outline = angle_art.hand_outline(name)
        plate = cq.Workplane("XY").polyline(outline).close().extrude(HAND_T)
        if h > 0:
            boss_s = cyl(boss / 2, HAND_T, HAND_T + h)
        else:
            boss_s = cyl(boss / 2, h, 0)
        hand = plate.union(boss_s).cut(cyl(hole / 2, -2, 3))
        hand = hand.rotate((0, 0, 0), (0, 0, 1), HAND_POSE[name]).translate((centre[0], centre[1], z))
        out[name] = mrot(hand)
    return out


def export(obj, name, stl=True):
    cq.exporters.export(obj, os.path.join(OUT, f"{name}.step"))
    if stl:
        cq.exporters.export(obj, os.path.join(OUT, f"{name}.stl"), tolerance=0.01, angularTolerance=0.08)


def all_parts():
    case = make_case(); cb = make_caseback(); ring = make_casing_ring(); clamps = make_clamps()
    gasket = make_gasket(); crystal = make_crystal(); cgasket = make_crystal_gasket(); crown = make_crown()
    mov, posts = make_movement(); dial = make_dial(); art = make_dial_print(); hands = make_hands()
    return dict(case=case, caseback=cb, casing_ring=ring, clamps=clamps, caseback_gasket=gasket, crystal=crystal,
                crystal_gasket=cgasket, crown=crown, movement=mov, posts_stem=posts, dial=dial,
                dial_print_primary=art[0], dial_print_secondary=art[1],
                **{f"hand_{k}": v for k, v in hands.items()})


if __name__ == "__main__":
    P = all_parts()
    for name in ("case", "caseback", "casing_ring", "clamps", "crown", "dial", "hand_hour", "hand_minute", "hand_seconds"):
        export(P[name], name)
    for name in ("caseback_gasket", "crystal", "crystal_gasket"):
        export(P[name], name + ("_ref" if name == "crystal" else ""), stl=False)
    export(P["movement"].union(P["posts_stem"]), "movement_eta7001_dummy")

    C = cq.Color
    steel = C(0.80, 0.81, 0.82)
    cols = dict(case=steel, caseback=steel, casing_ring=C(0.75, 0.62, 0.38), clamps=C(0.6, 0.6, 0.62),
                caseback_gasket=C(0.05, 0.05, 0.05), crystal=C(0.85, 0.92, 0.98, 0.25), crystal_gasket=C(0.05, 0.05, 0.05),
                crown=steel, movement=C(0.62, 0.62, 0.60), posts_stem=C(0.7, 0.6, 0.4), dial=C(0.90, 0.87, 0.80),
                dial_print_primary=C(0.08, 0.09, 0.12), dial_print_secondary=C(0.6, 0.1, 0.1),
                hand_hour=C(0.1, 0.16, 0.45), hand_minute=C(0.1, 0.16, 0.45), hand_seconds=C(0.6, 0.1, 0.1))
    assy = cq.Assembly(name=VARIANT_ID.replace("-", "_"))
    for k, v in P.items():
        assy.add(v, name=k, color=cols[k])
    assy.export(os.path.join(OUT, "assembly_ANGLE35.step"))

    from glb_export import export_glb
    st = (0.80, 0.81, 0.82, 1)
    blued = (0.03, 0.05, 0.22, 1)
    red = (0.42, 0.02, 0.02, 1)
    mats = dict(case=(st, 1.0, 0.26), caseback=(st, 1.0, 0.34), casing_ring=((0.70, 0.52, 0.25, 1), 1.0, 0.45),
                clamps=((0.55, 0.56, 0.58, 1), 1.0, 0.35), caseback_gasket=((0.03, 0.03, 0.03, 1), 0.0, 0.8),
                crystal_gasket=((0.03, 0.03, 0.03, 1), 0.0, 0.8), crown=(st, 1.0, 0.26),
                movement=((0.62, 0.62, 0.60, 1), 0.9, 0.45), posts_stem=((0.70, 0.52, 0.25, 1), 1.0, 0.35),
                dial=((0.78, 0.72, 0.60, 1), 0.0, 0.70),                  # linear: warm ivory
                dial_print_primary=((0.006, 0.007, 0.010, 1), 0.0, 0.6),  # linear: near-black ink
                dial_print_secondary=(red, 0.0, 0.6),
                hand_hour=(blued, 1.0, 0.22), hand_minute=(blued, 1.0, 0.22), hand_seconds=(red, 0.6, 0.3),
                crystal=((0.88, 0.94, 1.0, 0.18), 0.0, 0.05))
    order = [k for k in P if k != "crystal"] + ["crystal"]
    export_glb([(k, P[k], *mats[k]) for k in order], os.path.join(OUT, "assembly_ANGLE35.glb"),
               exact=("case", "crown"))
    print("done")
