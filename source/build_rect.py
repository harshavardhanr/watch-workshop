"""
Rectangular (Tank-inspired) case model for STYLE == "rect" variants.
  WATCH_VARIANT=forme36_7001 python build_rect.py
Same outputs as build.py: STEP, STL, assembly STEP + GLB in out/<VARIANT_ID>/.
"""
import math, os
import cadquery as cq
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
    """Side bar: full-length rail with curved ends, extruded across its width."""
    tip = CASE_L / 2
    top, bot = BRANC_TOP_Z, CASE_BOT_Z
    pts_top = [(-tip, 0.55), (-(tip - 1.4), top - 0.75), (-(BODY_HALF_L - 0.2), top), (BODY_HALF_L - 0.2, top),
               ((tip - 1.4), top - 0.75), (tip, 0.55)]
    x0 = LUG_W / 2 if sign > 0 else -(LUG_W / 2 + BRANC_W)
    wp = (cq.Workplane("YZ").workplane(offset=x0)
          .moveTo(-tip, -0.55)
          .threePointArc((-(tip - 0.9), bot + 0.42), (-(tip - 2.6), bot))
          .lineTo(tip - 2.6, bot)
          .threePointArc((tip - 0.9, bot + 0.42), (tip, -0.55))
          .lineTo(tip, 0.55)
          .spline([(tip - 1.4, top - 0.62), (BODY_HALF_L - 0.6, top)], includeCurrent=True)
          .lineTo(-(BODY_HALF_L - 0.6), top)
          .spline([(-(tip - 1.4), top - 0.62), (-tip, 0.55)], includeCurrent=True)
          .close())
    b = wp.extrude(BRANC_W)
    b = b.intersect(cq.Workplane("XY").box(60, 60, top - bot + 2, centered=(True, True, False)).translate((0, 0, bot)))
    # round the long top edges
    for r in (1.1, 0.9, 0.7, 0.5):
        try:
            f = b.faces(">Z").edges("|Y").fillet(r)
            if f.val().isValid():
                return f
        except Exception:
            pass
    return b


def make_case():
    body = rrect_solid(LUG_W + 0.4, 2 * BODY_HALF_L, 0.3, CASE_BOT_Z, BEZEL_TOP_Z)
    body = body.faces(">Z").edges().chamfer(0.25)
    case = body.union(brancard(1)).union(brancard(-1))

    # openings from the top
    case = case.cut(rrect_solid(CRYSTAL_W + 0.05, CRYSTAL_L + 0.05, CRYSTAL_R + 0.025, CRYSTAL_Z, BRANC_TOP_Z + 1))
    case = case.cut(rrect_solid(OPEN_W, OPEN_L, OPEN_R, DIAL_T - 0.01, CRYSTAL_Z + 0.01))
    # from the back: movement bore + dial pocket (dial must pass through), up to the rehaut ledge
    case = case.cut(cq.Workplane("XY").workplane(offset=CASE_BOT_Z - 1).circle(MOV_BORE_D / 2).extrude(1 - CASE_BOT_Z))
    case = case.cut(rrect_solid(DIAL_W + 0.10, DIAL_L + 0.10, DIAL_R + 0.05, CASE_BOT_Z - 1, DIAL_T))
    # crown tube bore at 3
    case = case.cut(x_cyl(TUBE_BORE_D, MOV_BORE_D / 2 - 0.4, CASE_W / 2 + 1, 0, STEM_Z))
    # spring-bar holes through the brancards
    zb = bar_z()
    for sy in (1, -1):
        case = case.cut(x_cyl(BAR_HOLE_D, -CASE_W / 2 - 1, CASE_W / 2 + 1, sy * BAR_Y, zb))
    # caseback screw holes
    for (x, y) in CB_SCREW_PTS:
        case = case.cut(cq.Workplane("XY").workplane(offset=CASE_BOT_Z - 0.1).center(x, y)
                        .circle(SCREW_TAP_D / 2).extrude(2.0))
    return case


def bar_z():
    return round((CASE_BOT_Z + 0.9 + BRANC_TOP_Z - 0.9) / 2 - 0.35, 2)


# ------------------------------------------------------------------ caseback, shim, crystal, crown
def cb_outline(z0, z1):
    main = rrect_solid(CASE_W - 0.8, 2 * BODY_HALF_L - 0.2, 1.6, z0, z1)
    ears = None
    for sx in (1, -1):
        e = rrect_solid(BRANC_W - 0.5, 4.6, 1.0, z0, z1, cx=sx * (LUG_W / 2 + BRANC_W / 2 - 0.15), cy=0)
        e = e.union(rrect_solid(BRANC_W - 0.5, 2 * 15.6, 1.0, z0, z1, cx=sx * (LUG_W / 2 + BRANC_W / 2 - 0.15)))
        ears = e if ears is None else ears.union(e)
    return main.union(ears)


def make_caseback():
    cb = cb_outline(CB_BOT_Z, CASE_BOT_Z)
    try:
        cb = cb.faces("<Z").edges().chamfer(0.2)
    except Exception:
        pass
    # flat-gasket groove in the top face
    outer = rrect_solid(2 * (GASKET_IN_X + GASKET_W), 2 * (GASKET_IN_Y + GASKET_W), 1.6, CASE_BOT_Z - GASKET_DEPTH, CASE_BOT_Z + 0.1)
    inner = rrect_solid(2 * GASKET_IN_X, 2 * GASKET_IN_Y, 1.0, CASE_BOT_Z - GASKET_DEPTH - 0.1, CASE_BOT_Z + 0.2)
    cb = cb.cut(outer.cut(inner))
    for (x, y) in CB_SCREW_PTS:
        cb = cb.cut(cq.Workplane("XY").workplane(offset=CB_BOT_Z - 0.1).center(x, y).circle(SCREW_CLR_D / 2).extrude(2))
        cb = cb.cut(cq.Workplane("XY").workplane(offset=CB_BOT_Z - 0.1).center(x, y).circle(SCREW_HEAD_D / 2).extrude(SCREW_CB_DEPTH + 0.1))
    return cb


def make_gasket():
    outer = rrect_solid(2 * (GASKET_IN_X + GASKET_W) - 0.05, 2 * (GASKET_IN_Y + GASKET_W) - 0.05, 1.58, CASE_BOT_Z - GASKET_DEPTH, CASE_BOT_Z + 0.03)
    inner = rrect_solid(2 * GASKET_IN_X + 0.05, 2 * GASKET_IN_Y + 0.05, 1.02, CASE_BOT_Z - GASKET_DEPTH - 0.1, CASE_BOT_Z + 0.2)
    return outer.cut(inner)


def make_movement_ring(h=None):
    """Movement shim: thin ring between caseback and the 7001's back rim."""
    t = SHIM_T if h is None else h
    return (cq.Workplane("XY").workplane(offset=CASE_BOT_Z).circle(MOV_D / 2 - 0.1).circle(MOV_D / 2 - 1.0).extrude(t))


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
        plate = cq.Workplane("XY").polyline(outline).close().extrude(HAND_T)
        if h > 0:
            boss_s = cq.Workplane("XY").circle(boss / 2).extrude(h).translate((0, 0, HAND_T))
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
    case = make_case();          export(case, "case")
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
             ("dial_print_primary", art[0], (0.08, 0.08, 0.09, 1), 0.0, 0.6),
             ("dial_print_secondary", art[1], (0.40, 0.40, 0.42, 1), 0.0, 0.6)]
    for k, (h, _) in hands.items():
        parts.append((f"hand_{k}", h, blue, 1.0, 0.25))
    parts.append(("crystal", crystal, (0.88, 0.94, 1.0, 0.18), 0.0, 0.05))
    export_glb(parts, os.path.join(OUT, "assembly_FIELD38.glb"))
    print("done")
