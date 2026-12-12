"""
Parametric watch model. Run:  WATCH_VARIANT=field38_9039 python build.py
Outputs STEP (for CNC / CAD), STL (for printing) and a GLB assembly.
"""
import math, os
import cadquery as cq
from params import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", VARIANT_ID)
os.makedirs(OUT, exist_ok=True)


def revolve(pts):
    """Revolve an (r, z) polygon 360 deg about the Z axis."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def x_cyl(d, x0, x1, y=0.0, z=0.0):
    """Cylinder along X."""
    return (cq.Workplane("YZ").workplane(offset=x0).center(y, z)
            .circle(d / 2).extrude(x1 - x0))


# ------------------------------------------------------------------ case
def make_lug(sign):
    """make_lug_straight, then turned down LUG_DROOP degrees about a line across the lug at the case
    edge (LUG_PIVOT_Y / _Z), and trimmed so nothing rises above the middle case inside the case edge."""
    lug = make_lug_straight(sign)
    droop = globals().get("LUG_DROOP", 0.0)
    if droop:
        s = sign
        lug = lug.rotate((0, s * LUG_PIVOT_Y, LUG_PIVOT_Z), (1, s * LUG_PIVOT_Y, LUG_PIVOT_Z), -s * droop)
        lug = lug.cut(cq.Workplane("XY").workplane(offset=MIDCASE_TOP_Z - LUG_DROP).circle(CASE_D / 2).extrude(10))
    return lug


def make_lug_straight(sign):
    """One lug in the original Rev A/B silhouette; only the tip is changed: its two corners are
    rounded (LUG_TIP_R) so the end reads as a soft round instead of a square edge.
    sign=+1 for the 12 o'clock side, -1 for 6 o'clock (built at +X)."""
    tip = globals().get("L2L_STRAIGHT", L2L) / 2
    s = sign
    # the lug top runs down into the case side below its top edge, so the rim stays unbroken
    join_z = MIDCASE_TOP_Z - LUG_DROP
    lug = (cq.Workplane("YZ").workplane(offset=LUG_W / 2)
           .moveTo(s * 12.0, CASE_BOT_Z)
           .lineTo(s * 20.6, CASE_BOT_Z + 0.5)
           .spline([(s * tip, LUG_TIP_BOT)], tangents=[(s, 0.06), (0.0, 1.0)], includeCurrent=True)
           .lineTo(s * tip, LUG_TIP_TOP)
           .spline([(s * (tip - 1.6), LUG_TIP_TOP + 1.0), (s * (tip - 4.5), join_z - 0.35),
                    (s * 14.0, join_z)], tangents=[(-s * 0.6, 1.0), (-s, 0.0)], includeCurrent=True)
           .lineTo(s * 12.0, join_z)
           .close()).extrude(LUG_T)

    def tip_edges(obj):
        return [ed for ed in obj.edges().vals()
                if abs(abs(ed.Center().y) - tip) < 0.05 and abs(ed.Center().z - BAR_Z) > 0.5]

    for r in (LUG_TIP_R, LUG_TIP_R * 0.8, 0.8):
        try:
            f = lug.newObject(tip_edges(lug)).fillet(r)
            if f.val().isValid():
                lug = f
                break
        except Exception:
            pass
    # soften the face edges a touch so nothing reads as a sharp edge
    for r in (LUG_EDGE_R, 0.25, 0.15):
        try:
            f = lug.faces(">X").edges().fillet(r).faces("<X").edges().fillet(r)
            if f.val().isValid():
                return f
        except Exception:
            pass
    return lug


def make_case():
    R = CASE_D / 2
    # body runs down to the caseback's outer face; the caseback sits flush in a recess
    outer = revolve([
        (0, CB_BOT_Z), (R - 0.45, CB_BOT_Z), (R, CB_BOT_Z + 0.45),
        (R, MIDCASE_TOP_Z - 0.2), (R - 0.2, MIDCASE_TOP_Z),
        (BEZEL_R, MIDCASE_TOP_Z), (BEZEL_R, BEZEL_TOP_Z - 0.5),
        (BEZEL_R - 0.5, BEZEL_TOP_Z), (0, BEZEL_TOP_Z),
    ])
    lugs = None
    for s in (1, -1):
        l = make_lug(s)
        l = l.union(l.mirror("YZ"))
        lugs = l if lugs is None else lugs.union(l)
    body = outer.union(lugs)

    inner = revolve([
        (0, CASE_BOT_Z - 0.1), (CB_BORE_D / 2, CASE_BOT_Z - 0.1),
        (CB_BORE_D / 2, CB_STEP_Z), (MOV_BORE_D / 2, CB_STEP_Z),
        (MOV_BORE_D / 2, DIAL_T), (DIAL_OPEN_D / 2, DIAL_T),
        (CRYSTAL_LEDGE_D / 2, CRYSTAL_Z), (CRYSTAL_BORE_D / 2, CRYSTAL_Z),
        (CRYSTAL_BORE_D / 2, BEZEL_TOP_Z + 0.1), (0, BEZEL_TOP_Z + 0.1),
    ])
    body = body.cut(inner)
    # flush recess for the caseback flange: its floor (CASE_BOT_Z) is the old case bottom
    body = body.cut(cq.Workplane("XY").workplane(offset=CB_BOT_Z - 0.1)
                    .circle(CB_OD / 2 + 0.05).extrude(CASE_BOT_Z - CB_BOT_Z + 0.1))

    # crown tube bore at 3 o'clock
    body = body.cut(x_cyl(TUBE_BORE_D, MOV_BORE_D / 2 - 0.5, R + 3, 0, STEM_Z))
    # drilled lugs
    for s in (1, -1):
        body = body.cut(x_cyl(BAR_HOLE_D, -(LUG_W / 2 + LUG_T + 1), LUG_W / 2 + LUG_T + 1,
                              s * BAR_Y, BAR_Z))
    # caseback screw holes, tapped into the recess floor
    for p in screw_points():
        body = body.cut(cq.Workplane("XY").workplane(offset=CASE_BOT_Z - 0.1)
                        .center(*p).circle(SCREW_TAP_D / 2).extrude(2.7))
    return body


def screw_points():
    pts = []
    for sy in (1, -1):
        for sx in (1, -1):
            a = math.radians(SCREW_ANG)
            pts.append((sx * SCREW_R * math.sin(a), sy * SCREW_R * math.cos(a)))
    return pts


# ------------------------------------------------------------------ caseback
def make_caseback():
    cb = revolve([
        (0, CB_BOT_Z), (CB_OD / 2 - 0.6, CB_BOT_Z), (CB_OD / 2, CB_BOT_Z + 0.5),
        (CB_OD / 2, CASE_BOT_Z), (CB_SPIGOT_OD / 2, CASE_BOT_Z),
        (CB_SPIGOT_OD / 2, CB_SPIGOT_TOP), (CB_SPIGOT_ID / 2, CB_SPIGOT_TOP),
        (CB_SPIGOT_ID / 2, CB_FLOOR_Z), (0, CB_FLOOR_Z),
    ])
    gz = (CASE_BOT_Z + CB_SPIGOT_TOP) / 2
    groove = revolve([
        (ORING_ROOT_D / 2, gz - ORING_W / 2), (CB_SPIGOT_OD / 2 + 0.1, gz - ORING_W / 2),
        (CB_SPIGOT_OD / 2 + 0.1, gz + ORING_W / 2), (ORING_ROOT_D / 2, gz + ORING_W / 2),
    ])
    cb = cb.cut(groove)
    for p in screw_points():
        cb = cb.cut(cq.Workplane("XY").workplane(offset=CB_BOT_Z - 0.1).center(*p)
                    .circle(SCREW_CLR_D / 2).extrude(2))
        cb = cb.cut(cq.Workplane("XY").workplane(offset=CB_BOT_Z - 0.1).center(*p)
                    .circle(SCREW_HEAD_D / 2).extrude(SCREW_CB_DEPTH + 0.1))
    # concentric decoration ring on the back (light engrave)
    ring = revolve([(9.0, CB_BOT_Z - 0.1), (9.3, CB_BOT_Z - 0.1),
                    (9.3, CB_BOT_Z + 0.08), (9.0, CB_BOT_Z + 0.08)])
    return cb.cut(ring)


def make_oring():
    gz = (CASE_BOT_Z + CB_SPIGOT_TOP) / 2
    return (cq.Workplane("XZ").center(ORING_ROOT_D / 2 + ORING_CS / 2, gz)
            .circle(ORING_CS / 2).revolve(360, (-ORING_ROOT_D / 2 - ORING_CS / 2, 0, 0),
                                          (-ORING_ROOT_D / 2 - ORING_CS / 2, 1, 0)))


def make_movement_ring(h=None):
    """Our movement holder: locates the 9039 radially, carries the dial rim, sits on the caseback spigot."""
    top = MRING_TOP_Z if h is None else CB_SPIGOT_TOP + h
    ring = revolve([(MRING_ID / 2, CB_SPIGOT_TOP), (MRING_OD / 2, CB_SPIGOT_TOP),
                    (MRING_OD / 2, top), (MRING_ID / 2, top)])
    if STEM_SLOT_D and top > STEM_Z:
        ring = ring.cut(x_cyl(STEM_SLOT_D, MRING_ID / 2 - 0.5, MRING_OD / 2 + 0.5, 0, STEM_Z))
    return ring


# ------------------------------------------------------------------ crystal, crown
def make_crystal():
    c = cq.Workplane("XY").workplane(offset=CRYSTAL_Z).circle(CRYSTAL_D / 2).extrude(CRYSTAL_T)
    return c.faces(">Z").edges().chamfer(0.15)


def make_crystal_gasket():
    return revolve([(CRYSTAL_D / 2, CRYSTAL_Z), (CRYSTAL_BORE_D / 2, CRYSTAL_Z),
                    (CRYSTAL_BORE_D / 2, BEZEL_TOP_Z), (CRYSTAL_D / 2, BEZEL_TOP_Z)])


def make_crown():
    x0 = CASE_D / 2 + CROWN_GAP
    crown = x_cyl(CROWN_D, x0, x0 + CROWN_T, 0, STEM_Z)
    crown = crown.faces(">X").edges().chamfer(0.35)
    # coin-edge knurl
    n = 36
    for i in range(n):
        a = 2 * math.pi * i / n
        y, z = (CROWN_D / 2) * math.cos(a), (CROWN_D / 2) * math.sin(a) + STEM_Z
        crown = crown.cut(x_cyl(0.36, x0 + 0.35, x0 + CROWN_T - 0.35, y, z))
    neck = x_cyl(2.9, CASE_D / 2 - 0.3, x0 + 0.01, 0, STEM_Z)   # tube stub / crown pipe
    return crown.union(neck)


# ------------------------------------------------------------------ movement dummy
def make_movement():
    m = cq.Workplane("XY").workplane(offset=-MOV_H).circle(MOV_D / 2).extrude(MOV_H)
    # stepped hand posts: hour-wheel pipe, cannon pinion, seconds pivot
    posts = cq.Workplane("XY").circle(HAND_HOLE_H / 2 - 0.01).extrude(HOUR_Z + HAND_T + (0.08 if HAND_COLLETS["hour"][1] < 0 else 0.0))
    posts = posts.union(cq.Workplane("XY").circle(HAND_HOLE_M / 2 - 0.01).extrude(MIN_Z + HAND_T + (0.1 if HAND_COLLETS["minute"][1] < 0 else 0.0)))
    posts = posts.union(cq.Workplane("XY").circle(HAND_HOLE_S / 2 - 0.005).extrude(POST_TOP_Z))
    stem = x_cyl(0.9, MOV_D / 2 - 1, CASE_D / 2 + CROWN_GAP + 1.5, 0, STEM_Z)
    spacer = None
    if SPACER_D:
        spacer = revolve([(MOV_D / 2, -SPACER_H), (SPACER_D / 2, -SPACER_H), (SPACER_D / 2, 0), (MOV_D / 2, 0)])
        spacer = spacer.cut(x_cyl(1.6, MOV_D / 2 - 0.5, SPACER_D / 2 + 0.5, 0, STEM_Z))
    return m, posts.union(stem), spacer


# ------------------------------------------------------------------ dial
def make_dial():
    d = cq.Workplane("XY").circle(DIAL_D / 2).circle(DIAL_HOLE_D / 2).extrude(DIAL_T)
    if not HAS_DATE:
        return d
    win = (cq.Workplane("XY").center(WIN_CX, 0).rect(WIN_W, WIN_H).extrude(DIAL_T + 1)
           .translate((0, 0, -0.5)))
    win = win.edges("|Z").fillet(0.25)
    return d.cut(win)


def make_dial_print():
    """Raised artwork (numerals + track) used for the 3D preview only."""
    import dial_art as art
    g = art.geometry()
    return shapely_extrude(g["primary"], DIAL_T, 0.03), shapely_extrude(g["secondary"], DIAL_T, 0.03)


def shapely_extrude(geom, z, h):
    polys = [geom] if geom.geom_type == "Polygon" else [p for p in geom.geoms if p.geom_type == "Polygon"]
    solids = []
    for p in polys:
        p = p.simplify(0.005)
        if p.area < 1e-4:
            continue
        outer = [cq.Vector(x, y, z) for x, y in list(p.exterior.coords)[:-1]]
        w_out = cq.Wire.makePolygon(outer, close=True)
        inners = [cq.Wire.makePolygon([cq.Vector(x, y, z) for x, y in list(i.coords)[:-1]], close=True)
                  for i in p.interiors]
        face = cq.Face.makeFromWires(w_out, inners)
        solids.append(cq.Solid.extrudeLinear(face, cq.Vector(0, 0, h)))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


# ------------------------------------------------------------------ hands
def make_hands():
    import hand_art as ha
    out = {}
    for name, z, hole, collet_od, collet_h in (
        ("hour", HOUR_Z, HAND_HOLE_H, *HAND_COLLETS["hour"]),      # h<0: boss on top
        ("minute", MIN_Z, HAND_HOLE_M, *HAND_COLLETS["minute"]),
        ("seconds", SEC_Z, HAND_HOLE_S, *HAND_COLLETS["seconds"]),
    ):
        outline, holes = ha.hand_paths(name)
        rot = {"hour": -60.0, "minute": 60.0, "seconds": 162.0}[name]   # ~10:10:27 pose
        plate = cq.Workplane("XY").polyline(outline).close().extrude(HAND_T)
        for h in holes:
            plate = plate.cut(cq.Workplane("XY").polyline(h).close().extrude(HAND_T).translate((0, 0, 0)))
        if collet_h > 0:
            collet = cq.Workplane("XY").circle(collet_od / 2).extrude(collet_h).translate((0, 0, -collet_h))
        else:
            collet = cq.Workplane("XY").circle(collet_od / 2).extrude(-collet_h).translate((0, 0, HAND_T))
        hand = plate.union(collet)
        hand = hand.cut(cq.Workplane("XY").circle(hole / 2).extrude(5).translate((0, 0, -2)))
        lume = None
        for h in holes:
            l = cq.Workplane("XY").polyline(h).close().extrude(HAND_T * 0.95)
            lume = l if lume is None else lume.union(l)
        hand = hand.rotate((0, 0, 0), (0, 0, 1), rot).translate((0, 0, z))
        if lume is not None:
            lume = lume.rotate((0, 0, 0), (0, 0, 1), rot).translate((0, 0, z))
        out[name] = (hand, lume)
    return out


# ------------------------------------------------------------------ export
def export(obj, name, stl=True):
    cq.exporters.export(obj, os.path.join(OUT, f"{name}.step"))
    if stl:
        cq.exporters.export(obj, os.path.join(OUT, f"{name}.stl"), tolerance=0.01, angularTolerance=0.08)


if __name__ == "__main__":
    case = make_case();               export(case, "case")
    cb = make_caseback();             export(cb, "caseback")
    ring = make_movement_ring();      export(ring, RING_NAME.replace(" ", "_"))
    for h in RING_VARIANTS:                         # heights to try at dry-fit
        export(make_movement_ring(h), f"{RING_NAME.replace(' ', '_')}_{h:.2f}mm", stl=True)
    crystal = make_crystal();         export(crystal, "crystal_ref", stl=False)
    gasket = make_crystal_gasket()
    oring = make_oring()
    crown = make_crown();             export(crown, "crown_ref")
    mov, posts, spacer = make_movement()
    export(mov.union(posts) if spacer is None else mov.union(posts).union(spacer), MOVEMENT_DUMMY)
    dial = make_dial();               export(dial, "dial_blank")
    art = make_dial_print()
    hands = make_hands()
    for k, (h, l) in hands.items():
        export(h, f"hand_{k}")

    C = cq.Color
    assy = cq.Assembly(name=VARIANT_ID.replace("-", "_"))
    steel = C(0.78, 0.79, 0.80)
    assy.add(case, name="case", color=steel)
    assy.add(cb, name="caseback", color=steel)
    assy.add(ring, name="movement_ring", color=C(0.15, 0.15, 0.15))
    if spacer is not None:
        assy.add(spacer, name="dial_spacer", color=C(0.45, 0.47, 0.50))
    assy.add(oring, name="caseback_oring", color=C(0.05, 0.05, 0.05))
    assy.add(gasket, name="crystal_gasket", color=C(0.05, 0.05, 0.05))
    assy.add(crystal, name="crystal", color=C(0.85, 0.92, 0.98, 0.25))
    assy.add(crown, name="crown", color=steel)
    assy.add(mov, name="movement", color=C(0.62, 0.62, 0.60))
    assy.add(posts, name="posts_stem", color=C(0.70, 0.60, 0.40))
    assy.add(dial, name="dial", color=C(0.09, 0.10, 0.09))
    assy.add(art[0], name="dial_print_primary", color=C(0.93, 0.91, 0.84))
    assy.add(art[1], name="dial_print_secondary", color=C(0.66, 0.64, 0.59))
    hand_col = C(0.90, 0.90, 0.88)
    for k, (h, l) in hands.items():
        assy.add(h, name=f"hand_{k}", color=C(0.85, 0.35, 0.10) if k == "seconds" else hand_col)
        if l is not None:
            assy.add(l, name=f"lume_{k}", color=C(0.93, 0.91, 0.80))
    assy.export(os.path.join(OUT, "assembly_FIELD38.step"))

    from glb_export import export_glb
    parts = [
        ("case", case, (0.80, 0.81, 0.82, 1), 1.0, 0.32),
        ("caseback", cb, (0.80, 0.81, 0.82, 1), 1.0, 0.38),
        ("movement_ring", ring, (0.20, 0.20, 0.22, 1), 0.0, 0.7),
        ("caseback_oring", oring, (0.05, 0.05, 0.05, 1), 0.0, 0.8),
        ("crystal_gasket", gasket, (0.25, 0.25, 0.25, 1), 0.0, 0.8),
        ("crown", crown, (0.80, 0.81, 0.82, 1), 1.0, 0.30),
        ("movement", mov, (0.70, 0.70, 0.68, 1), 0.9, 0.45),
    ] + ([("dial_spacer", spacer, (0.45, 0.47, 0.50, 1), 0.0, 0.6)] if spacer is not None else []) + [
        ("posts_stem", posts, (0.78, 0.66, 0.42, 1), 1.0, 0.35),
        ("dial", dial, (0.010, 0.012, 0.010, 1), 0.0, 0.85),   # linear values: near-black
        ("dial_print_primary", art[0], (0.92, 0.89, 0.81, 1), 0.0, 0.7),
        ("dial_print_secondary", art[1], (0.66, 0.64, 0.59, 1), 0.0, 0.7),
    ]
    for k, (h, l) in hands.items():
        col = (0.88, 0.42, 0.16, 1) if k == "seconds" else (0.88, 0.88, 0.86, 1)
        parts.append((f"hand_{k}", h, col, 1.0 if k != "seconds" else 0.2, 0.3))
        if l is not None:
            parts.append((f"lume_{k}", l, (0.92, 0.90, 0.80, 1), 0.0, 0.7))
    parts.append(("crystal", crystal, (0.88, 0.94, 1.0, 0.18), 0.0, 0.05))
    export_glb(parts, os.path.join(OUT, "assembly_FIELD38.glb"), exact=("case", "caseback", "crown", "crystal"))   # smooth-shaded web mesh
    print("done")
