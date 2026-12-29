"""
Rectangular (Tank-inspired) case model for STYLE == "rect" variants.
  WATCH_VARIANT=forme36_7001 python build_rect.py
Same outputs as build.py: STEP, STL, assembly STEP + GLB in out/<VARIANT_ID>/.
"""
import math, os
import cadquery as cq
from step_fix import clean_ring, tidy
from params import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", VARIANT_ID)
os.makedirs(OUT, exist_ok=True)


def rrect_solid(w, l, r, z0, z1, cx=0.0, cy=0.0):
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, cy)
            .sketch().rect(w, l).vertices().fillet(r).finalize().extrude(z1 - z0))


def x_cyl(d, x0, x1, y=0.0, z=0.0):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0)


# ------------------------------------------------------------------ case
def brancard(sign):
    """Side bar: a stadium in side view — straight rail with full half-round ends (radius = half the
    rail height), symmetric top to bottom — then every edge rounded."""
    tip = CASE_L / 2
    top, bot = BRANC_TOP_Z, CASE_BOT_Z
    r = (top - bot) / 2
    zc = (top + bot) / 2
    x0 = LUG_W / 2 if sign > 0 else -(LUG_W / 2 + BRANC_W)
    droop = globals().get("LUG_DROOP", 0.0)
    if droop:
        # ends turned down about a line across the rail just past the body end, at mid-height
        L0, a = globals().get("BRANC_BEND_Y", BODY_HALF_L + 0.6), math.radians(droop)
        rot = lambda y, z: (L0 + (y - L0) * math.cos(a) + (z - zc) * math.sin(a),
                            zc - (y - L0) * math.sin(a) + (z - zc) * math.cos(a))
        T, M, Bt = rot(tip - r, top), rot(tip, zc), rot(tip - r, bot)
        yt, yb = L0 + r * math.tan(a / 2), L0 - r * math.tan(a / 2)
        m = lambda p: (-p[0], p[1])
        wp = (cq.Workplane("YZ").workplane(offset=x0)
              .moveTo(*m(T)).lineTo(-yt, top).lineTo(yt, top).lineTo(*T)
              .threePointArc(M, Bt)
              .lineTo(yb, bot).lineTo(-yb, bot).lineTo(*m(Bt))
              .threePointArc(m(M), m(T))
              .close())
    else:
        wp = (cq.Workplane("YZ").workplane(offset=x0)
              .moveTo(-(tip - r), top).lineTo(tip - r, top)
              .threePointArc((tip, zc), (tip - r, bot))
              .lineTo(-(tip - r), bot)
              .threePointArc((-tip, zc), (-(tip - r), top))
              .close())
    b = wp.extrude(BRANC_W)
    outer, inner = (">X", "<X") if sign > 0 else ("<X", ">X")
    for ro in (BRANC_EDGE_R, 0.8, 0.6):
        try:
            f = b.faces(outer).edges().fillet(ro).faces(inner).edges().fillet(ro)
            if f.val().isValid():
                return f
        except Exception:
            pass
    return b


def make_case():
    # body is wider than the gap so it fills the rounded inner edges of the side bars
    body = rrect_solid(LUG_W + 2 * BRANC_EDGE_R, 2 * BODY_HALF_L, 0.3, CASE_BOT_Z, BEZEL_TOP_Z)
    body = body.faces(">Z").edges().chamfer(0.25)
    case = body.union(brancard(1)).union(brancard(-1))

    # openings from the top
    case = case.cut(rrect_solid(CRYSTAL_W + 0.05, CRYSTAL_L + 0.05, CRYSTAL_R + 0.025, CRYSTAL_Z, BRANC_TOP_Z + 1))
    case = case.cut(rrect_solid(OPEN_W, OPEN_L, OPEN_R, DIAL_T - 0.01, CRYSTAL_Z + 0.01))
    # from the back: movement bore + dial pocket (dial must pass through), up to the rehaut ledge
    case = case.cut(cq.Workplane("XY").workplane(offset=CASE_BOT_Z - 1).circle(MOV_BORE_D / 2).extrude(1 - CASE_BOT_Z))
    case = case.cut(rrect_solid(DIAL_W + 0.10, DIAL_L + 0.10, DIAL_R + 0.05, CASE_BOT_Z - 1, DIAL_T))
    # flush recess for the rectangular caseback
    case = case.cut(rrect_solid(2 * RECESS_HW, 2 * RECESS_HL, RECESS_R, CASE_BOT_Z - 0.1, SHELF_Z))
    # crown tube bore at 3
    case = case.cut(x_cyl(TUBE_BORE_D, MOV_BORE_D / 2 - 0.4, CASE_W / 2 + 1, 0, STEM_Z))
    # spring-bar holes through the brancards
    yb, zb = bar_pos()
    for sy in (1, -1):
        case = case.cut(x_cyl(BAR_HOLE_D, -CASE_W / 2 - 1, CASE_W / 2 + 1, sy * yb, zb))
    # caseback screw holes
    for (x, y) in CB_SCREW_PTS:
        case = case.cut(cq.Workplane("XY").workplane(offset=SHELF_Z - 0.1).center(x, y)
                        .circle(SCREW_TAP_D / 2).extrude(1.9))
    return case


def bar_pos():
    """Spring-bar centre (Y, Z): mid-height of the rail, moved with the turned-down end if LUG_DROOP."""
    zc = (BRANC_TOP_Z + CASE_BOT_Z) / 2
    droop = globals().get("LUG_DROOP", 0.0)
    if not droop:
        return BAR_Y, round(zc, 3)
    L0 = globals().get("BRANC_BEND_Y", BODY_HALF_L + 0.6)
    a, d = math.radians(droop), BAR_Y - L0
    return round(L0 + d * math.cos(a), 3), round(zc - d * math.sin(a), 3)


def bar_z():
    return bar_pos()[1]


def opening_2d(off=0.0):
    """Footprint of the movement bore + dial pocket (what the gasket must seal around)."""
    c = cq.Workplane("XY").circle(MOV_BORE_D / 2 + off).extrude(1)
    return c.union(rrect_solid(DIAL_W + 0.10 + 2 * off, DIAL_L + 0.10 + 2 * off, DIAL_R + 0.05 + off, 0, 1))


# ------------------------------------------------------------------ caseback, shim, crystal, crown
def make_caseback():
    """Plain rounded rectangle that sits flush in the case-bottom recess; screws inside the plate."""
    cb = rrect_solid(2 * CB_HALF_W, 2 * CB_HALF_L, RECESS_R - 0.05, CB_BOT_Z, CB_TOP_Z)
    try:
        cb = cb.faces("<Z").edges().chamfer(0.15)
    except Exception:
        pass
    for (x, y) in CB_SCREW_PTS:
        cb = cb.cut(cq.Workplane("XY").workplane(offset=CB_BOT_Z - 0.1).center(x, y).circle(SCREW_CLR_D / 2).extrude(2))
        cb = cb.cut(cq.Workplane("XY").workplane(offset=CB_BOT_Z - 0.1).center(x, y).circle(SCREW_HEAD_D / 2).extrude(SCREW_CB_DEPTH + 0.1))
    ring = (cq.Workplane("XY").workplane(offset=CB_BOT_Z - 0.1).circle(7.0).circle(6.8).extrude(0.18))   # light engraved ring
    return cb.cut(ring)


def make_gasket():
    """Die-cut flat gasket: recess outline minus the opening and the screw holes."""
    g = rrect_solid(2 * CB_HALF_W, 2 * CB_HALF_L, RECESS_R - 0.05, CB_TOP_Z, SHELF_Z)
    g = g.cut(opening_2d(0.05).translate((0, 0, CB_TOP_Z - 0.2)))
    for (x, y) in CB_SCREW_PTS:
        g = g.cut(cq.Workplane("XY").workplane(offset=CB_TOP_Z - 0.1).center(x, y).circle(0.55).extrude(1))
    return g


def make_movement_ring(h=None):
    """Movement shim: thin ring between caseback and the 7001's back rim."""
    t = SHIM_T if h is None else h
    return (cq.Workplane("XY").workplane(offset=CB_TOP_Z).circle(MOV_D / 2 - 0.1).circle(MOV_D / 2 - 1.0).extrude(t))


def make_crystal():
    c = rrect_solid(CRYSTAL_W, CRYSTAL_L, CRYSTAL_R, CRYSTAL_Z, CRYSTAL_Z + CRYSTAL_T)
    try:
        c = c.faces(">Z").edges().chamfer(0.12)
    except Exception:
        pass
    return c


def make_crown():
    x0 = CASE_W / 2 + CROWN_GAP
    crown = x_cyl(CROWN_D, x0, x0 + CROWN_T, 0, STEM_Z)
    n = 16                                    # beaded edge
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        y, z = (CROWN_D / 2 + 0.12) * math.cos(a), (CROWN_D / 2 + 0.12) * math.sin(a) + STEM_Z
        crown = crown.cut(x_cyl(0.55, x0 - 0.1, x0 + CROWN_T + 0.1, y, z))
    crown = crown.cut(cq.Workplane("XY").sphere(CABOCHON_D / 2 + 0.05).translate((x0 + CROWN_T + 0.35, 0, STEM_Z)))
    neck = x_cyl(1.9, CASE_W / 2 - 0.2, x0 + 0.01, 0, STEM_Z)
    return crown.union(neck)


def make_cabochon():
    x0 = CASE_W / 2 + CROWN_GAP + CROWN_T
    s = cq.Workplane("XY").sphere(CABOCHON_D / 2).translate((x0 + 0.35, 0, STEM_Z))
    return s.intersect(x_cyl(CABOCHON_D + 1, x0 - 0.6, x0 + 3, 0, STEM_Z))


# ------------------------------------------------------------------ movement, dial, hands
def make_movement():
    m = cq.Workplane("XY").workplane(offset=-MOV_H).circle(MOV_D / 2).extrude(MOV_H)
    posts = cq.Workplane("XY").circle(HAND_HOLE_H / 2 - 0.01).extrude(HOUR_Z + HAND_T + 0.08)
    posts = posts.union(cq.Workplane("XY").circle(HAND_HOLE_M / 2 - 0.01).extrude(POST_TOP_Z))
    posts = posts.union(cq.Workplane("XY").center(0, -SEC_OFF).circle(HAND_HOLE_S / 2 - 0.005).extrude(SEC_Z + HAND_T))
    stem = x_cyl(0.9, MOV_D / 2 - 1, CASE_W / 2 + CROWN_GAP + 1.2, 0, STEM_Z)
    return m, posts.union(stem), None


def make_dial():
    d = rrect_solid(DIAL_W, DIAL_L, DIAL_R, 0, DIAL_T)
    d = d.cut(cq.Workplane("XY").circle(DIAL_HOLE_D / 2).extrude(2).translate((0, 0, -0.5)))
    d = d.cut(cq.Workplane("XY").center(0, -SEC_OFF).circle(SEC_HOLE_D / 2).extrude(2).translate((0, 0, -0.5)))
    return d


def make_dial_print():
    import rect_art
    from build import shapely_extrude
    g = rect_art.geometry()
    return shapely_extrude(g["primary"], DIAL_T, 0.03), shapely_extrude(g["secondary"], DIAL_T, 0.03)


def make_hands():
    import rect_art
    out = {}
    pose = {"hour": -58.0, "minute": 62.0, "seconds": 150.0}
    for name, z, hole, boss, h, centre in (
        ("hour", HOUR_Z, HAND_HOLE_H, 1.84, 0.10, (0, 0)),
        ("minute", MIN_Z, HAND_HOLE_M, 1.44, 0.10, (0, 0)),
        ("seconds", SEC_Z, HAND_HOLE_S, 0.50, -0.18, (0, -SEC_OFF)),
    ):
        outline, _ = rect_art.hand_paths(name)
        plate = cq.Workplane("XY").polyline(clean_ring(outline)).close().extrude(HAND_T)
        if h > 0:
            boss_s = cq.Workplane("XY").circle(boss / 2 - 0.02).extrude(h).translate((0, 0, HAND_T))
        else:
            boss_s = cq.Workplane("XY").circle(boss / 2).extrude(-h).translate((0, 0, h))
        hand = plate.union(boss_s).cut(cq.Workplane("XY").circle(hole / 2).extrude(5).translate((0, 0, -2)))
        hand = hand.rotate((0, 0, 0), (0, 0, 1), pose[name]).translate((centre[0], centre[1], z))
        out[name] = (hand, None)
    return out


def export(obj, name, stl=True):
    cq.exporters.export(obj, os.path.join(OUT, f"{name}.step"))
    if stl:
        cq.exporters.export(obj, os.path.join(OUT, f"{name}.stl"), tolerance=0.01, angularTolerance=0.08)


if __name__ == "__main__":
    case = tidy(make_case());    export(case, "case")
    cb = make_caseback();        export(cb, "caseback")
    shim = make_movement_ring(); export(shim, RING_NAME.replace(" ", "_"))
    for t in (0.10, 0.30):
        export(make_movement_ring(t), f"{RING_NAME.replace(' ', '_')}_{t:.2f}mm")
    gasket = make_gasket();      export(gasket, "caseback_gasket", stl=False)
    crystal = make_crystal();    export(crystal, "crystal_ref", stl=False)
    crown = make_crown();        export(crown, "crown_ref")
    cab = make_cabochon()
    mov, posts, _ = make_movement(); export(mov.union(posts), MOVEMENT_DUMMY)
    dial = make_dial();          export(dial, "dial_blank")
    art = make_dial_print()
    hands = make_hands()
    for k, (h, _) in hands.items():
        export(h, f"hand_{k}")

    C = cq.Color
    steel = C(0.80, 0.81, 0.82)
    assy = cq.Assembly(name=VARIANT_ID.replace("-", "_"))
    for name, obj, col in (("case", case, steel), ("caseback", cb, steel), ("movement_ring", shim, C(0.7, 0.6, 0.4)),
                           ("caseback_gasket", gasket, C(0.05, 0.05, 0.05)), ("crystal", crystal, C(0.85, 0.92, 0.98, 0.25)),
                           ("crown", crown, steel), ("cabochon", cab, C(0.12, 0.2, 0.55)), ("movement", mov, C(0.62, 0.62, 0.60)),
                           ("posts_stem", posts, C(0.7, 0.6, 0.4)), ("dial", dial, C(0.93, 0.92, 0.9)),
                           ("dial_print_primary", art[0], C(0.09, 0.09, 0.1)), ("dial_print_secondary", art[1], C(0.42, 0.42, 0.44))):
        assy.add(obj, name=name, color=col)
    for k, (h, _) in hands.items():
        assy.add(h, name=f"hand_{k}", color=C(0.16, 0.25, 0.56))
    assy.export(os.path.join(OUT, "assembly_FIELD38.step"))

    from glb_export import export_glb
    blue = (0.13, 0.22, 0.55, 1)
    parts = [("case", case, (0.80, 0.81, 0.82, 1), 1.0, 0.28), ("caseback", cb, (0.80, 0.81, 0.82, 1), 1.0, 0.35),
             ("movement_ring", shim, (0.78, 0.66, 0.42, 1), 1.0, 0.4), ("caseback_oring", gasket, (0.05, 0.05, 0.05, 1), 0.0, 0.8),
             ("crown", crown, (0.80, 0.81, 0.82, 1), 1.0, 0.28), ("cabochon", cab, blue, 0.0, 0.15),
             ("movement", mov, (0.70, 0.70, 0.68, 1), 0.9, 0.45), ("posts_stem", posts, (0.78, 0.66, 0.42, 1), 1.0, 0.35),
             ("dial", dial, (0.92, 0.91, 0.88, 1), 0.0, 0.75),
             ("dial_print_primary", art[0], (0.006, 0.006, 0.007, 1), 0.0, 0.6),   # linear: black ink
             ("dial_print_secondary", art[1], (0.12, 0.12, 0.13, 1), 0.0, 0.6)]
    for k, (h, _) in hands.items():
        parts.append((f"hand_{k}", h, blue, 1.0, 0.25))
    parts.append(("crystal", crystal, (0.88, 0.94, 1.0, 0.18), 0.0, 0.05))
    export_glb(parts, os.path.join(OUT, "assembly_FIELD38.glb"), exact=("case", "caseback", "crown", "crystal"))   # smooth-shaded web mesh
    print("done")
