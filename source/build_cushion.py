"""
Cushion-case model for STYLE == "cushion" variants (CUSHION 35 / ETA 7001, CUSHION 40 / Unitas 6497).
  WATCH_VARIANT=cushion35_7001 python3 build_cushion.py
Outputs STEP/STL per part plus assembly STEP + GLB in out/<VARIANT_ID>/.

Frames: the case frame has the strap along Y. Movement, casing ring, clamps, dial and hands are built in
the movement frame (stem +X) and turned by MOV_ROT into the case. The dial and hands are drawn in the dial
frame (12 = +Y) and turned by DIAL_ROT onto the movement first: 0 for the 7001 (crown at 3), -90 for the
Lepine 6497 (crown at 12, seconds at 6).
"""
import math, os
import cadquery as cq
from step_fix import clean_ring, solid_outline, tidy
from shapely.geometry import Polygon, Point
from params import *

_g = globals()
DIAL_ROT = _g.get("DIAL_ROT", 0.0)
BEZEL_STYLE = _g.get("BEZEL_STYLE", "round")
LUG_STYLE = _g.get("LUG_STYLE", "solid")
LUG_SOFT = _g.get("LUG_SOFT")                       # {"R", "top_z", "bot_z"}: straight lug with a softened corner at the case side
FILE_TAG = _g.get("FILE_TAG", "CUSHION")
CLAMP_TAB_R, CLAMP_SCREW_R, CLAMP_TAB_W = _g.get("CLAMP_TAB_R", 11.85), _g.get("CLAMP_SCREW_R", 11.25), _g.get("CLAMP_TAB_W", 1.9)
CROWN_FLUTES = _g.get("CROWN_FLUTES", 20)
TUBE_OD_CLEAR = _g.get("TUBE_OD_CLEAR", 0.0)
CLAMP_LEDGE_Z = _g.get("CLAMP_LEDGE_Z", -MOV_H)   # ring ledge the clamps hook under; -MOV_H = on the movement back
CLAMP_GROOVE_H = _g.get("CLAMP_GROOVE_H")          # set: clamps hook into an internal groove in the ring (Miyota)
RING_RELIEF = _g.get("RING_RELIEF")                # (angle in movement frame, width, outer radius): bore relief
DIAL_FEET = _g.get("DIAL_FEET", ())                # dial-foot positions in the movement frame (12H = +Y, stem = +X)
SECONDS = _g.get("SECONDS", True)                  # False: two hands, no seconds hand or arbor
MOV_FLAT = _g.get("MOV_FLAT")                      # shaped (6.75 x 8 ligne) movement: width across the flats (along Y)
MOV_FIT_D = _g.get("MOV_FIT_D", MOV_D)             # case-fitting diameter above the movement rest
MOV_REST = _g.get("MOV_REST", 0.0)                 # depth of the case-fitting step below the dial side
MOV_FLAT_AXIS = _g.get("MOV_FLAT_AXIS", "y")       # "x": flats at 3H / 9H (the stem leaves through a flat)
CB_STYLE = _g.get("CB_STYLE", "screws")            # "thread": screw-down caseback with a threaded collar
HOLDING = _g.get("HOLDING", "ring")                # "spacer": movement in the case bore, pressed up by a spacer
UNDERCUT = _g.get("UNDERCUT", 0.0)                 # the case side curves in by this much at the very bottom...
UNDERCUT_H = _g.get("UNDERCUT_H", 2.6)             # ...over this height
UNDERCUT_SHAPE = _g.get("UNDERCUT_SHAPE", "curve") # "curve": quarter ellipse tangent to the side; "chamfer": straight bevel
PLUG_SPLIT_Z = _g.get("PLUG_SPLIT_Z", -4.40)       # CB_STYLE "plug": case bottom face = top of the caseback flange
PLUG_IN_R = _g.get("PLUG_IN_R", 13.60)             # inner radius of the caseback's collar (clear of the rotor)
RING_BOT_Z = _g.get("RING_BOT_Z", CB_IN_Z)         # bottom of the casing ring (it sits on the collar for "plug")
ORING_CS, ORING_GROOVE_D = _g.get("ORING_CS", 0.50), _g.get("ORING_GROOVE_D", 0.40)
SEC_ANG = _g.get("SEC_ANG", -90.0)                 # small seconds in the dial frame: -90 = at 6, 0 = at 3
SUB_SINK = _g.get("SUB_SINK", 0.0)                 # small-seconds dial sunk this far into the dial...
SUB_SINK_R = _g.get("SUB_R_V", 2.95) + 0.14        # ...inside this radius
LIP_BORE_D = _g.get("LIP_BORE_D", BORE_D)           # bore the caseback lip enters: wider than BORE_D when the movement sits straight in the case
SNAP = _g.get("SNAP")                              # two-part snap case: ridges on the caseback lip, groove in the bore, no screws
MOV_FLANGE = _g.get("MOV_FLANGE")                  # rim on the movement's dial side: it rests on a ledge in the ring
DIAL_SEAT_Z = _g.get("DIAL_SEAT_Z", 0.0)           # dial seat on the ring (raised over a dial-side module)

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


def resample_aligned(poly, n=240):
    """Like resample, but every outline starts on the +X axis and runs anticlockwise, so lofted sections line up."""
    from shapely.geometry import LinearRing, LineString
    ring = LinearRing(poly.exterior.coords)
    if not ring.is_ccw:
        ring = LinearRing(list(ring.coords)[::-1])
    L = ring.length
    s0 = ring.project(Point(ring.bounds[2] + 1.0, 0.0))
    return [ring.interpolate((s0 + L * i / n) % L).coords[0] for i in range(n)]


def outline_wire(poly, z, n=240):
    """Closed outline as four spline quarters that meet on the X and Y axes. A single closed curve gives faces that
    wrap right round the case and close on themselves; strict CAD kernels drop such a face when it is trimmed."""
    pts = resample_aligned(poly, n)
    q = n // 4
    x0, y0, x1, y1 = poly.bounds
    snap = {0: (x1, 0.0), q: (0.0, y1), 2 * q: (x0, 0.0), 3 * q: (0.0, y0)}
    for i, v in snap.items():
        assert math.hypot(pts[i][0] - v[0], pts[i][1] - v[1]) < 0.02, "outline is not symmetrical about the axes"
        pts[i] = v
    P = [cq.Vector(x, y, z) for x, y in pts]
    tan = [cq.Vector(0, 1, 0), cq.Vector(-1, 0, 0), cq.Vector(0, -1, 0), cq.Vector(1, 0, 0)]
    return cq.Wire.assembleEdges([cq.Edge.makeSpline([P[(k * q + i) % n] for i in range(q + 1)], tangents=[tan[k], tan[(k + 1) % 4]])
                                  for k in range(4)])


def circle_wire(r, z):
    """Circle as four arcs starting on +X, to loft against outline_wire."""
    V = lambda d: cq.Vector(r * math.cos(math.radians(d)), r * math.sin(math.radians(d)), z)
    return cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(V(90 * k), V(90 * k + 45), V(90 * k + 90)) for k in range(4)])


def undercut_offset(z):
    """How far the outline is pulled in at height z: 0 above the undercut, UNDERCUT at the case bottom."""
    if not UNDERCUT:
        return 0.0
    s_ = (CB_BOT_Z + UNDERCUT_H - z) / UNDERCUT_H
    if s_ <= 0:
        return 0.0
    s_ = min(s_, 1.0)
    if UNDERCUT_SHAPE == "chamfer":
        return UNDERCUT * s_
    return UNDERCUT * (1 - math.sqrt(max(0.0, 1 - s_ * s_)))


def undercut_body(z1, n=240):
    """Case body with the lower side curved in: lofted cushion sections below CB_BOT_Z + UNDERCUT_H, straight above."""
    zt = CB_BOT_Z + UNDERCUT_H
    fr = ([1.0, 0.0] if UNDERCUT_SHAPE == "chamfer" else
          [1.0, 0.995, 0.98, 0.955, 0.92, 0.87, 0.80, 0.71, 0.60, 0.47, 0.33, 0.18, 0.0])
    wires = []
    for f_ in fr:
        z = zt - f_ * UNDERCUT_H
        d = undercut_offset(z) if f_ < 1.0 else UNDERCUT
        poly = cushion_poly().buffer(-d, 128) if d > 1e-6 else cushion_poly()
        wires.append(outline_wire(poly, z, n))
    low = cq.Solid.makeLoft(wires, UNDERCUT_SHAPE == "chamfer")
    face = cq.Face.makeFromWires(outline_wire(cushion_poly(), zt, n))
    up = cq.Solid.extrudeLinear(face, cq.Vector(0, 0, z1 - zt))
    return cq.Workplane("XY").newObject([low]).union(cq.Workplane("XY").newObject([up])).clean()


def spline_solid(poly, z0, z1, n=240):
    if SCALLOP_R > 0:        # the crown scallop breaks the symmetry: one closed curve
        wire = cq.Wire.assembleEdges([cq.Edge.makeSpline([cq.Vector(x, y, z0) for x, y in resample(poly, n)], periodic=True)])
    else:
        wire = outline_wire(poly, z0, n)
    face = cq.Face.makeFromWires(wire)
    return cq.Workplane("XY").newObject([cq.Solid.extrudeLinear(face, cq.Vector(0, 0, z1 - z0))])


def cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def thread_ridge(r_root, r_crest, z0, z1, pitch=None):
    """Right-hand 60-degree thread ridge on the Z axis between r_root and r_crest, trimmed to z0..z1.
    Every helix starts at angle 0 at the same base height, so the case's groove and the caseback's ridge
    are in phase and screw together."""
    pitch = pitch or _g.get("THREAD_PITCH", 0.5)
    zb = CASE_BOT_Z - 2 * pitch * math.ceil(2.0 / pitch / 2)      # common start, a whole number of turns below
    h = z1 - zb + pitch
    helix = cq.Wire.makeHelix(pitch, h, r_root, center=cq.Vector(0, 0, zb))
    w_crest = pitch / 8
    w_root = w_crest + 2 * (r_crest - r_root) * math.tan(math.radians(30))
    pts = [(r_root, zb - w_root / 2), (r_crest, zb - w_crest / 2), (r_crest, zb + w_crest / 2), (r_root, zb + w_root / 2)]
    prof = cq.Wire.makePolygon([cq.Vector(x, 0, z) for x, z in pts], close=True)
    ridge = cq.Solid.sweep(prof, [], helix, makeSolid=True, isFrenet=True)
    return cq.Workplane("XY").newObject([ridge]).intersect(cyl(r_crest + 0.2, z0, z1)).cut(cyl(r_root - 0.5, z0 - 1, z1 + 1))


def thread_radii():
    """(case bore, case groove crest, caseback core, caseback crest) for the screw-down caseback."""
    p, c = _g.get("THREAD_PITCH", 0.5), _g.get("THREAD_CLR", 0.04)
    D2 = THREAD_D / 2
    return D2 - 0.5413 * p + c, D2 + c, D2 - 0.6134 * p - c, D2 - c


def axis_cyl(d, r0, r1, z, ux=UX, uy=UY):
    """Cylinder along the radial direction (ux, uy) from radius r0 to r1 at height z."""
    c = cq.Workplane("YZ").workplane(offset=r0).center(0, z).circle(d / 2).extrude(r1 - r0)
    return c.rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(uy, ux)))


def x_cyl(d, x0, x1, y=0.0, z=0.0):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0)


FILLET_USED = {}


def fine_fillet(obj, edges, r):
    """Edge rounding with a tight fit. The kernel's default lets a blend's border sit up to 1e-4 off its neighbours,
    which strict CAD kernels (working to 1e-5) reject: they then drop the neighbouring face on import."""
    from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
    from OCP.ChFi3d import ChFi3d_FilletShape
    for t3 in (1e-6, 3e-6):
        mk = BRepFilletAPI_MakeFillet(obj.val().wrapped, ChFi3d_FilletShape.ChFi3d_Rational)
        mk.SetParams(1e-2, 1e-4, 1e-6, t3, 1e-6, 1e-3)
        for e in edges:
            mk.Add(r, e.wrapped)
        try:
            mk.Build()
            if mk.IsDone():
                sh = cq.Shape.cast(mk.Shape())
                if sh.isValid():
                    sols = sh.Solids()
                    return obj.newObject([sols[0] if len(sols) == 1 else sh])
        except Exception:
            pass
    raise ValueError("fillet failed")


def fading_fillet(obj, edges, radii, r0, xi, tag=None):
    """Round the lug's edges, but let the rounding fade to r0 along the small strap-side curve (x < xi), so that curve
    runs into the band as a clean corner instead of rolling away from it."""
    from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
    from OCP.ChFi3d import ChFi3d_FilletShape
    lo = lambda e: min(e.startPoint().x, e.endPoint().x)
    hi = lambda e: max(e.startPoint().x, e.endPoint().x)
    lug = [e for e in edges if hi(e) > xi + 0.05 or lo(e) > xi - 0.05]
    arc = lambda e: abs(hi(e) - xi) < 0.02 and lo(e) < xi - 0.05
    for r in radii:
        for t3 in (1e-6, 3e-6):
            mk = BRepFilletAPI_MakeFillet(obj.val().wrapped, ChFi3d_FilletShape.ChFi3d_Rational)
            mk.SetParams(1e-2, 1e-4, 1e-6, t3, 1e-6, 1e-3)
            for e in lug:
                mk.Add(r, e.wrapped)
            for c in range(1, mk.NbContours() + 1):
                ed = [cq.Edge(mk.Edge(c, k)) for k in range(1, mk.NbEdges(c) + 1)]
                for k, e in enumerate(ed):
                    if hi(e) < xi - 0.05:
                        mk.SetRadius(r0, c, k + 1)                     # the part that ends inside the case
                    elif arc(e):
                        from_lug = k > 0 and hi(ed[k - 1]) > xi - 0.02 and not arc(ed[k - 1])
                        mk.SetRadius(*((r, r0) if from_lug else (r0, r)), c, k + 1)
            try:
                mk.Build()
                if mk.IsDone():
                    sh = cq.Shape.cast(mk.Shape())
                    if sh.isValid() and len(sh.Solids()) == 1:
                        if tag:
                            FILLET_USED[tag] = r
                        return obj.newObject([sh.Solids()[0]])
            except Exception:
                pass
    raise ValueError("fading fillet failed")


def try_fillet(obj, sel, radii, tag=None):
    for r in radii:
        try:
            f = fine_fillet(obj, sel(obj).vals(), r)
            if tag:
                FILLET_USED[tag] = r
            return f
        except Exception:
            pass
    return obj


# ------------------------------------------------------------------ case
def cushion_y(x, a=CUSHION_A, n=CUSHION_N):
    return a * (1 - (abs(x) / a) ** n) ** (1 / n)


def soft_lug(sign_y, sign_x):
    """Straight lug whose corner with the case side is softened. The lug's outer face, top and underside are all straight;
    only the corner between its outer face and the upright band is a small arc (R). The lug grows from the upright band
    alone: its underside starts at the band's lower edge and runs straight onto the round tip, so the chamfer passes
    unbroken beneath it. The top keeps the line and angle of lug()."""
    H = LUG_SOFT
    R, r = H["R"], LUG_TIP_R
    xi, xo = LUG_W / 2, LUG_W / 2 + LUG_T
    # the straight lug's top line, as lug() makes it (drawn level, then turned down by LUG_DROOP)
    a0 = math.radians(_g.get("LUG_DROOP", 0.0)); py, pz = _g.get("LUG_PIVOT_Y", 0.0), _g.get("LUG_PIVOT_Z", 0.0)
    turn = lambda y, z, k: (py + (y - py) * math.cos(a0) - k * (z - pz) * math.sin(a0), pz + k * (y - py) * math.sin(a0) + (z - pz) * math.cos(a0))
    cy, cz = turn(BAR_Y, BAR_Z, 1)
    qy, qz = _g.get("LUG_ROOT_Y", 14.0), LUG_JOIN_Z
    th = math.atan2(qz - cz, qy - cy) - math.acos(r / math.hypot(qy - cy, qz - cz))
    T1, Q1 = turn(cy + r * math.cos(th), cz + r * math.sin(th), -1), turn(qy, qz, -1)
    y_ref = cushion_y(xo)
    zt0 = T1[1] + (Q1[1] - T1[1]) * (y_ref - T1[0]) / (Q1[0] - T1[0])
    from shapely.geometry import LinearRing
    ring = LinearRing(cushion_poly().buffer(-H.get("sink", 0.003), 128).exterior.coords)
    lo, hi = 10.0, 40.0
    for _ in range(60):
        yc = (lo + hi) / 2
        if ring.distance(Point(xo + R, yc)) < R: lo = yc
        else: hi = yc
    q = ring.interpolate(ring.project(Point(xo + R, yc)))
    ang = math.atan2(q.y - yc, q.x - (xo + R)) % (2 * math.pi)
    am = (math.pi + ang) / 2
    mid = (xo + R + R * math.cos(am), yc + R * math.sin(am))
    tx, ty, ux, uy = -math.sin(ang), math.cos(ang), math.cos(ang), math.sin(ang)
    r2, da = 1.5, math.radians(100)                # past the band the outline turns inwards, so edges die out inside
    c2 = (q.x + ux * r2, q.y + uy * r2)
    on2 = lambda e: (c2[0] - ux * r2 * math.cos(e) + tx * r2 * math.sin(e), c2[1] - uy * r2 * math.cos(e) + ty * r2 * math.sin(e))
    m2, e2 = on2(da / 2), on2(da)
    yt = BAR_Y + r + 1
    plan = (cq.Workplane("XY").workplane(offset=-7).moveTo(xi, yt).lineTo(xo, yt).lineTo(xo, yc)
            .threePointArc(mid, (q.x, q.y)).threePointArc(m2, e2))
    x1 = max(q.x, m2[0], e2[0]) + 0.3
    Ri = H.get("R_in", 0.0)
    if Ri:            # a smaller arc in the strap-side corner, between the lug's inner face and the band
        ring = LinearRing(cushion_poly().buffer(-H.get("sink_in", 0.0008), 128).exterior.coords)
        lo, hi = 10.0, 40.0
        for _ in range(60):
            yi = (lo + hi) / 2
            if ring.distance(Point(xi - Ri, yi)) < Ri: lo = yi
            else: hi = yi
        qi = ring.interpolate(ring.project(Point(xi - Ri, yi)))
        ai = math.atan2(qi.y - yi, qi.x - (xi - Ri))
        vx, vy, sx, sy = math.cos(ai), math.sin(ai), math.sin(ai), -math.cos(ai)      # outward from the arc; along it, away from the lug
        ri, di = H.get("r_tail", 0.9), math.radians(100)
        oni = lambda e: (qi.x + vx * ri * (1 - math.cos(e)) + sx * ri * math.sin(e), qi.y + vy * ri * (1 - math.cos(e)) + sy * ri * math.sin(e))
        mi, ei = oni(di / 2), oni(di)
        midi = (xi - Ri + Ri * math.cos(ai / 2), yi + Ri * math.sin(ai / 2))
        plan = plan.lineTo(xi, cushion_y(xi) - 2.2).lineTo(*ei).threePointArc(mi, (qi.x, qi.y)).threePointArc(midi, (xi, yi)).close().extrude(10)
        x0i = min(qi.x, mi[0], ei[0]) - 0.2
    else:
        plan = plan.lineTo(xi, cushion_y(xi) - 2.2).close().extrude(10)

    def tangent(y0, z0, up):          # the straight line from (y0, z0) onto the round tip
        du, dz = BAR_Y - y0, BAR_Z - z0
        dd = math.hypot(du, dz); base, half = math.atan2(dz, du), math.asin(r / dd)
        t_ = base + half if up else base - half
        L = math.sqrt(dd * dd - r * r)
        return t_, (y0 + L * math.cos(t_), z0 + L * math.sin(t_))
    wires, k = [], H.get("stations", 15)
    xs = [(xi - 0.25) + (x1 - xi + 0.25) * i / (k - 1) for i in range(k)]
    if Ri:
        xs = [x0i + (xi - x0i) * i / 7 for i in range(7)] + [xi + (x1 - xi) * i / (k - 1) for i in range(k)]
    for x in xs:
        w = min(1.0, max(0.0, (x - xo) / (q.x - xo)))
        # on the strap side w stays 0: the lug's flat top runs straight into the corner
        w = w * w * (3 - 2 * w)      # 0 across the lug, 1 where the corner meets the band
        yb = cushion_y(x)
        yt0 = y_ref + (yb - y_ref) * w
        zt = zt0 + (H["top_z"] - zt0) * w
        tu, pu = tangent(yt0, zt, True)
        zr = H["bot_z"]              # underside at the band: lower on the strap side, so the small curve runs down to the band's lower edge
        if Ri and "in_z" in H:
            u = min(1.0, max(0.0, (x1 - x) / (x1 - xi)))      # eased back to the plain height across the lug
            zr += (H["in_z"] - zr) * u * u * (3 - 2 * u)
        tl, pl = tangent(yb, zr, False)
        bt, bb_ = max(0.9, yt0 - yb + 0.9), 0.6
        V = lambda y_, z_: cq.Vector(x, y_, z_)
        a_, b_ = V(yt0 - bt, zt - bt * math.tan(tu)), V(yb - bb_, zr - bb_ * math.tan(tl))
        ta = (math.atan2(pu[1] - BAR_Z, pu[0] - BAR_Y) + math.atan2(pl[1] - BAR_Z, pl[0] - BAR_Y)) / 2
        PU, PL = V(*pu), V(*pl)
        wires.append(cq.Wire.assembleEdges([cq.Edge.makeLine(b_, PL), cq.Edge.makeThreePointArc(PL, V(BAR_Y + r * math.cos(ta), BAR_Z + r * math.sin(ta)), PU),
                                            cq.Edge.makeLine(PU, a_), cq.Edge.makeLine(a_, b_)]))
    l = plan.intersect(cq.Workplane("XY").newObject([cq.Solid.makeLoft(wires, False)]))

    def rim(o):       # every edge of the outer wall and of the strap-side face, except where they end inside the case
        keep = []
        for e in o.edges().vals():
            c, t = e.positionAt(0.5), e.tangentAt(0.5)
            if abs(t.x) > 0.97: continue                                # smooth run of the flanks onto the tip
            if abs(t.z) > 0.97 and e.geomType() == "LINE": continue      # upright seams: smooth, or inside the case
            if c.y < cushion_y(min(abs(c.x), CUSHION_A - 0.01)) - 0.45: continue
            keep.append(e)
        return o.newObject(keep)
    if Ri and "in_z" in H:
        l = fading_fillet(l, rim(l).vals(), (LUG_EDGE_R, 0.40, 0.35, 0.30), H.get("fade", 0.05), xi, tag="lug_soft")
    else:
        l = try_fillet(l, rim, (LUG_EDGE_R, 0.40, 0.35, 0.30, 0.25), tag="lug_soft")
    if sign_x < 0: l = l.mirror("YZ")
    if sign_y < 0: l = l.mirror("XZ")
    return l


def lug(sign_y, sign_x):
    """One lug: flat underside, half-round tip concentric with the bar hole, and a straight top flank that
    leaves the tip circle tangentially and runs into the case side below the rounded top edge.
    No inflection anywhere, so the top reads as one smooth line. Every edge softened."""
    if LUG_SOFT:
        return soft_lug(sign_y, sign_x)
    s = sign_y
    r = LUG_TIP_R
    cy, cz = BAR_Y, BAR_Z
    qy, qz = _g.get("LUG_ROOT_Y", 14.0), LUG_JOIN_Z   # inside the cushion for every lug face
    droop = _g.get("LUG_DROOP", 0.0)    # degrees the lug turns down from the case edge; BAR_Y / BAR_Z are final
    if droop:
        py, pz = LUG_PIVOT_Y, LUG_PIVOT_Z
        a0 = math.radians(droop)           # undo the turn to get the straight lug's bar position
        du, dz0 = cy - py, cz - pz
        cy, cz = py + du * math.cos(a0) - dz0 * math.sin(a0), pz + du * math.sin(a0) + dz0 * math.cos(a0)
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
                l = f
                break
        except Exception:
            pass
    if droop:      # turn the lug down about a line across it at the case edge
        l = l.rotate((0, s * LUG_PIVOT_Y, LUG_PIVOT_Z), (1, s * LUG_PIVOT_Y, LUG_PIVOT_Z), -s * droop)
    return l


def wire_loops():
    """U-shaped loop lugs swept as one continuous wire: each arm leaves the middle of the case side,
    eases down in a gentle S to the bar height, then turns through a rounded plan-view bend into the
    bar and back. No corners anywhere."""
    r, rc = WIRE_D / 2, WIRE_RC
    out = None
    if _g.get("WIRE_FLAT"):
        # a flat bent loop (straight arms, round bends, straight bar) tilted down from the case: true cylinders and tori
        dy, dz = WIRE_BAR_Y - WIRE_ROOT_Y, WIRE_BAR_Z - WIRE_ROOT_Z
        L, tilt, X = math.hypot(dy, dz), math.degrees(math.atan2(dz, dy)), WIRE_X
        V = cq.Vector
        path = cq.Wire.assembleEdges([
            cq.Edge.makeLine(V(-X, 0, 0), V(-X, L - rc, 0)),
            cq.Edge.makeThreePointArc(V(-X, L - rc, 0), V(-X + rc * (1 - math.sqrt(0.5)), L - rc * (1 - math.sqrt(0.5)), 0), V(-X + rc, L, 0)),
            cq.Edge.makeLine(V(-X + rc, L, 0), V(X - rc, L, 0)),
            cq.Edge.makeThreePointArc(V(X - rc, L, 0), V(X - rc * (1 - math.sqrt(0.5)), L - rc * (1 - math.sqrt(0.5)), 0), V(X, L - rc, 0)),
            cq.Edge.makeLine(V(X, L - rc, 0), V(X, 0, 0))])
        loop = cq.Workplane("XY").newObject([cq.Solid.sweep(cq.Wire.makeCircle(r, V(-X, 0, 0), V(0, 1, 0)), [], path, makeSolid=True, isFrenet=False, transitionMode="round")])
        loop = loop.rotate((0, 0, 0), (1, 0, 0), tilt).translate((0, WIRE_ROOT_Y, WIRE_ROOT_Z))
        return loop.union(loop.rotate((0, 0, 0), (0, 0, 1), 180))
    for sy in (1, -1):
        y0, z0, yb, zb, X = WIRE_ROOT_Y, WIRE_ROOT_Z, WIRE_BAR_Y, WIRE_BAR_Z, WIRE_X
        ya = yb - rc                       # where each arm reaches bar height and starts its bend
        V = lambda x, y, z: cq.Vector(x, sy * y, z)
        k = 0.7071
        edges = [
            cq.Edge.makeSpline([V(-X, y0, z0), V(-X, (y0 + ya) / 2, (z0 + zb) / 2), V(-X, ya, zb)],
                               tangents=[V(0, 1, 0), V(0, 1, 0)]),
            cq.Edge.makeThreePointArc(V(-X, ya, zb), V(-X + rc * (1 - k), ya + rc * k, zb), V(-X + rc, yb, zb)),
            cq.Edge.makeLine(V(-X + rc, yb, zb), V(X - rc, yb, zb)),
            cq.Edge.makeThreePointArc(V(X - rc, yb, zb), V(X - rc * (1 - k), ya + rc * k, zb), V(X, ya, zb)),
            cq.Edge.makeSpline([V(X, ya, zb), V(X, (y0 + ya) / 2, (z0 + zb) / 2), V(X, y0, z0)],
                               tangents=[V(0, -1, 0), V(0, -1, 0)]),
        ]
        path = cq.Wire.assembleEdges(edges)
        prof = cq.Wire.makeCircle(r, V(-X, y0, z0), V(0, 1, 0))
        loop = cq.Workplane("XY").newObject([cq.Solid.sweep(prof, [], path, makeSolid=True, isFrenet=False, transitionMode="round")])
        out = loop if out is None else out.union(loop)
    return out


def wire_lugs():
    """Fixed wire lugs, period style: two arms leave the case side and hook down to a solid bar.
    The bar is the strap bar (no spring bars). Joints rounded with spheres."""
    if _g.get("WIRE_RC"):
        return wire_loops()
    r = WIRE_D / 2
    out = None
    for sy in (1, -1):
        parts = []
        for sx in (1, -1):
            x = sx * WIRE_X
            p0 = cq.Vector(x, sy * WIRE_ROOT_Y, WIRE_ROOT_Z)
            p1 = cq.Vector(x, sy * WIRE_BAR_Y, WIRE_BAR_Z)
            t0 = cq.Vector(0, sy * 1.0, 0.15)
            t1 = cq.Vector(0, sy * 0.30, -1.0)
            path = cq.Wire.assembleEdges([cq.Edge.makeSpline([p0, p1], tangents=[t0, t1])])
            prof = cq.Wire.makeCircle(r, p0, t0.normalized())
            arm = cq.Solid.sweep(prof, [], path, True, True)
            parts.append(cq.Workplane("XY").newObject([arm]))
            parts.append(cq.Workplane("XY").newObject([cq.Solid.makeSphere(r, cq.Vector(x, sy * WIRE_BAR_Y, WIRE_BAR_Z), angleDegrees1=-90, angleDegrees2=90)]))
        bar = x_cyl(WIRE_D, -WIRE_X, WIRE_X, sy * WIRE_BAR_Y, WIRE_BAR_Z)
        l = bar
        for p in parts:
            l = l.union(p)
        out = l if out is None else out.union(l)
    return out


def make_case():
    round_case = abs(CUSHION_N - 2.0) < 1e-9 and not UNDERCUT and SCALLOP_R == 0     # n = 2: a true circle
    body = (undercut_body(MID_TOP_Z) if UNDERCUT else cyl(CUSHION_A, CASE_BOT_Z, MID_TOP_Z) if round_case else
            spline_solid(cushion_poly(), CASE_BOT_Z, MID_TOP_Z))
    to_edge = BEZEL_STYLE == "slope" and _g.get("BEZEL_TO_EDGE")
    if not to_edge:
        body = try_fillet(body, lambda o: o.faces(">Z").edges(), (TOP_EDGE_R, 0.8, 0.6))
    if not UNDERCUT:
        body = try_fillet(body, lambda o: o.faces("<Z").edges(), (_g.get("CASE_BOT_EDGE_R", CB_EDGE_R), 0.4))
    elif UNDERCUT_SHAPE == "chamfer":
        # side-to-chamfer edge blended with the same radius as the side-to-slope edge at the top
        zt = CB_BOT_Z + UNDERCUT_H

        def lower_seam(o):
            keep = [e for e in o.edges().vals() if e.geomType() != "LINE" and abs(e.Center().z - zt) < 0.05 and e.Length() > 15]
            return o.newObject(keep)
        body = try_fillet(body, lower_seam, _g.get("BEZEL_EDGE_BLEND", (0.9, 0.7, 0.5, 0.35)), tag="bottom_seam")
    if to_edge:
        # the slope starts at the case edge itself: one surface from the side up to the crystal lip,
        # the side-to-slope edge rounded so the side flows straight into the slope
        rl = CRYSTAL_BORE_D / 2 + _g.get("BEZEL_LIP", 0.8)
        st_ = _g.get("BEZEL_STEP")          # fine round step carrying the crystal: the slope stops st_["h"] below the bezel top
        z_sl = BEZEL_TOP_Z - (st_["h"] if st_ else 0.0)
        if round_case:
            slope = cq.Solid.makeCone(CUSHION_A, rl, z_sl - MID_TOP_Z, cq.Vector(0, 0, MID_TOP_Z), cq.Vector(0, 0, 1))
        else:
            slope = cq.Solid.makeLoft([outline_wire(cushion_poly(), MID_TOP_Z), circle_wire(rl, z_sl)], True)
        bezel = cq.Workplane("XY").newObject([slope])
        if not st_:
            bezel = try_fillet(bezel, lambda o: o.faces(">Z").edges(), (BEZEL_EDGE_R, 0.25, 0.15))
        case = body.union(bezel).clean()
        if st_:
            step = cyl(CRYSTAL_BORE_D / 2 + st_["w"], z_sl - 0.3, BEZEL_TOP_Z)
            case = case.union(try_fillet(step, lambda o: o.faces(">Z").edges(), (0.20, 0.15, 0.10)))

        def seam(o):
            keep = [e for e in o.edges().vals() if e.geomType() != "LINE" and abs(e.Center().z - MID_TOP_Z) < 0.05 and e.Length() > 15]
            return o.newObject(keep)
        case = try_fillet(case, seam, _g.get("BEZEL_EDGE_BLEND", (0.9, 0.7, 0.5, 0.35)), tag="top_seam")
        bezel = None
    elif BEZEL_STYLE == "slope":
        # 1919-style sloped bezel: one polished band lofted from the cushion edge up to a round lip at the crystal
        z0 = MID_TOP_Z - _g.get("BEZEL_BASE_DROP", 0.3)     # base edge buried in the case side, below its top fillet
        w0 = outline_wire(cushion_poly(a=CUSHION_A - BEZEL_INSET), z0)
        rl = CRYSTAL_BORE_D / 2 + _g.get("BEZEL_LIP", 0.8)
        w1 = circle_wire(rl, BEZEL_TOP_Z)
        bezel = cq.Workplane("XY").newObject([cq.Solid.makeLoft([w0, w1], True)])
        bezel = try_fillet(bezel, lambda o: o.faces(">Z").edges(), (BEZEL_EDGE_R, 0.25, 0.15))
    elif BEZEL_STYLE == "cushion":
        # stepped cushion bezel: a second, smaller cushion tier with a soft top edge
        bezel = spline_solid(cushion_poly(a=CUSHION_A - BEZEL_INSET), MID_TOP_Z - 0.3, BEZEL_TOP_Z)
        bezel = try_fillet(bezel, lambda o: o.faces(">Z").edges(), (BEZEL_EDGE_R, 0.8, 0.6))
    else:
        bezel = cyl(BEZEL_R, MID_TOP_Z - 0.3, BEZEL_TOP_Z)
        bezel = try_fillet(bezel, lambda o: o.faces(">Z").edges(), (0.55, 0.4))
    if bezel is not None:
        case = body.union(bezel)
    if LUG_STYLE == "wire":
        case = case.union(wire_lugs())
    else:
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
    if HOLDING == "spacer":
        # the movement sits straight in the case bore; its dial-side rim bears on a step at Z0,
        # the dial sits in a pocket above it
        case = case.cut(cyl(BORE_D / 2, CASE_BOT_Z - 1, 0.0))
        case = case.cut(cyl(DIAL_POCKET_D / 2, -0.01, SHOULDER_Z))
        if LIP_BORE_D > BORE_D:
            case = case.cut(cyl(LIP_BORE_D / 2, CASE_BOT_Z - 1, RING_BOT_Z + 0.05))
    else:
        case = case.cut(cyl(BORE_D / 2, CASE_BOT_Z - 1, SHOULDER_Z))
    if CB_STYLE == "thread":
        r_bore, r_groove, _, _ = thread_radii()        # internal thread, modelled
        case = case.cut(cyl(r_bore, CASE_BOT_Z - 1, THREAD_TOP_Z))
        case = case.cut(thread_ridge(r_bore - 0.02, r_groove, CASE_BOT_Z - 0.3, THREAD_TOP_Z))
    elif CB_STYLE == "ears":       # shallow pockets in the lug undersides for the caseback's screw ears
        case = case.cut(shapely_extrude(ear_pads().buffer(0.05), CASE_BOT_Z - 1, 1 + EAR_POCKET))
        for x, y in screw_pts():
            case = case.cut(cyl(SCREW_TAP_D / 2, CASE_BOT_Z, CASE_BOT_Z + EAR_POCKET + SCREW_TAP_DEPTH, x, y))
    elif CB_STYLE == "plug":       # the caseback's flange takes the bottom of the curve: remove it from the case
        case = case.cut(plug_flange_zone())
        if SNAP:
            case = case.cut(snap_ring_solid(LIP_BORE_D / 2 - 0.3, LIP_BORE_D / 2 + SNAP["groove"], SNAP["h"] + 0.10, 0.0))
            a, r, d, h = SNAP["pin"]
            x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
            pin = cyl(d / 2, PLUG_SPLIT_Z - h, PLUG_SPLIT_Z + 0.2, x, y)
            case = case.union(try_fillet(pin, lambda o: o.faces("<Z").edges(), (0.12, 0.08)))
    else:
        case = case.cut(spline_solid(caseback_poly(extra=0.05), CASE_BOT_Z - 0.5, SEAT_Z))

    # crown tube, spring-bar holes, caseback screw holes
    case = case.cut(axis_cyl(TUBE_BORE_D, BORE_D / 2 - 0.5, CROWN_R0 + 0.5, STEM_Z))
    if LUG_STYLE != "wire":
        for sy in (1, -1):
            case = case.cut(x_cyl(BAR_HOLE_D, -(LUG_W / 2 + LUG_T + 1), LUG_W / 2 + LUG_T + 1, sy * BAR_Y, BAR_Z))
    for a in SCREW_ANGS:
        x, y = SCREW_R * math.cos(math.radians(a)), SCREW_R * math.sin(math.radians(a))
        z_tap = PLUG_SPLIT_Z if CB_STYLE == "plug" else SEAT_Z
        case = case.cut(cyl(SCREW_TAP_D / 2, z_tap - 0.1, z_tap + _g.get("SCREW_TAP_DEPTHS", {}).get(a, _g.get("SCREW_TAP_DEPTH", 2.1)), x, y))
    sols = case.solids().vals()
    if len(sols) > 1:      # drop slivers left by boolean joins (e.g. where a wire lug meets its bar)
        big = max(sols, key=lambda v: v.Volume())
        if all(v.Volume() < 0.1 for v in sols if v is not big):
            case = cq.Workplane("XY").newObject([big])
    if not case.val().isValid():          # a blend can leave a face slightly out of tolerance: repair it
        from OCP.ShapeFix import ShapeFix_Shape
        fx = ShapeFix_Shape(case.val().wrapped); fx.SetPrecision(1e-4); fx.Perform()
        fixed = cq.Shape.cast(fx.Shape())
        if fixed.isValid() and len(fixed.Solids()) == 1:
            case = case.newObject([fixed])
    return case


# ------------------------------------------------------------------ caseback, gasket, crystal, crown
def ear_shape():
    """Caseback outline for CB_STYLE "ears": the round plate plus four ears reaching under the lug roots."""
    from shapely.geometry import Point, box
    shape = Point(0, 0).buffer(CUSHION_A, 256)
    w = EAR_W / 2
    for x, y in screw_pts():
        y0 = math.copysign(BORE_D / 2 - 1.0, y)
        shape = shape.union(box(x - w, min(y0, y), x + w, max(y0, y))).union(Point(x, y).buffer(w, 64))
    return shape.buffer(0.4, 64).buffer(-0.4, 64).buffer(-0.2, 64).buffer(0.2, 64)


def ear_pads():
    """The part of each ear outside the gasket ring, raised into a pocket in the lug underside."""
    from shapely.geometry import Point
    return ear_shape().difference(Point(0, 0).buffer(CUSHION_A - 0.3, 256))


def screw_pts():
    if CB_STYLE == "ears":
        return list(EAR_SCREWS)
    return [(SCREW_R * math.cos(math.radians(a)), SCREW_R * math.sin(math.radians(a))) for a in SCREW_ANGS]


def make_caseback_thread():
    """Screw-down caseback: a flange as wide as the case, a solid floor and a thin threaded collar that
    rises round the bottom of the movement into the case's threaded bore (thread modelled plain)."""
    ftop = CASE_BOT_Z - GASKET_T
    cb = cyl(CUSHION_A, CB_BOT_Z, ftop)
    cb = try_fillet(cb, lambda o: o.faces("<Z").edges(), (CB_EDGE_R, 0.4))
    _, _, r_core, r_crest = thread_radii()
    top = THREAD_TOP_Z - 0.05
    cb = cb.union(cyl(r_core, ftop - 0.01, CB_IN_Z))
    cb = cb.union(cyl(r_core, CB_IN_Z - 0.01, top).cut(cyl(BORE_D / 2, CB_IN_Z - 0.1, THREAD_TOP_Z)))
    # external thread, modelled; a short plain relief above the flange so it screws fully home
    cb = cb.union(thread_ridge(r_core - 0.02, r_crest, ftop + 0.20, top))
    n = _g.get("CB_NOTCHES", 6)          # spanner notches round the back edge
    for i in range(n):
        a = math.radians(i * 360 / n + 30)
        cb = cb.cut(cq.Workplane("XY").box(1.2, 1.4, 0.6).translate((0, 0, CB_BOT_Z))
                    .rotate((0, 0, 0), (0, 0, 1), math.degrees(a) - 90)
                    .translate(((CUSHION_A - 0.35) * math.cos(a), (CUSHION_A - 0.35) * math.sin(a), 0)))
    for r in (9.0, 8.4):
        cb = cb.cut(cyl(r + 0.06, CB_BOT_Z - 0.1, CB_BOT_Z + 0.06).cut(cyl(r - 0.06, CB_BOT_Z - 0.2, CB_BOT_Z + 0.2)))
    return cb


def make_caseback_ears():
    """Flat caseback with four screw ears under the lug roots: a round plate on a flat gasket, a short
    centring boss into the bore (its top is the floor for the movement spacer), raised pads under the
    ears that sit in pockets in the lugs, and four M1.0 screws up into the lugs."""
    ftop = CASE_BOT_Z - GASKET_T
    cb = shapely_extrude(ear_shape(), CB_BOT_Z, ftop - CB_BOT_Z)
    cb = try_fillet(cb, lambda o: o.faces("<Z").edges(), (CB_EDGE_R, 0.4, 0.25))
    pad_top = CASE_BOT_Z + EAR_POCKET - 0.02
    cb = cb.union(shapely_extrude(ear_pads(), ftop - 0.01, pad_top - ftop + 0.01))
    cb = cb.union(cyl(BORE_D / 2 - 0.03, ftop - 0.01, CB_IN_Z))
    for x, y in screw_pts():
        cb = cb.cut(cyl(SCREW_CLR_D / 2, CB_BOT_Z - 0.1, pad_top + 0.1, x, y))
        cb = cb.cut(cyl(SCREW_HEAD_D / 2, CB_BOT_Z - 0.1, CB_BOT_Z + SCREW_CB_DEPTH, x, y))
    for r in (9.0, 8.4):
        cb = cb.cut(cyl(r + 0.06, CB_BOT_Z - 0.1, CB_BOT_Z + 0.06).cut(cyl(r - 0.06, CB_BOT_Z - 0.2, CB_BOT_Z + 0.2)))
    return cb


def plug_flange_zone():
    """Everything below the split inside the undercut outline (lug parts outside it stay with the case)."""
    return undercut_body(CB_BOT_Z + UNDERCUT_H + 0.5).intersect(cq.Workplane("XY").box(80, 80, 20).translate((0, 0, PLUG_SPLIT_Z - 10)))


def snap_ring_solid(r0, r1, h, dz=0.0):
    """Ring from r0 out to r1 with a 45-degree-flanked crest at the snap height, h tall at r_bore."""
    z, rb = SNAP["z"] + dz, LIP_BORE_D / 2
    e = min(r1 - rb, h / 2 - 0.03) if r1 > rb else 0.0
    pts = [(r0, z - h / 2), (rb, z - h / 2), (r1, z - h / 2 + (r1 - rb) * 1.0), (r1, z + h / 2 - (r1 - rb) * 1.0), (rb, z + h / 2), (r0, z + h / 2)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def sector(a0, a1, r0, r1, z0, z1):
    """Part of a ring between two angles (degrees)."""
    R, am = r1 * 1.6, math.radians((a0 + a1) / 2)
    w = [(0, 0)] + [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in (a0, (a0 + a1) / 2, a1)]
    return cyl(r1, z0, z1).cut(cyl(r0, z0 - 1, z1 + 1)).intersect(cq.Workplane("XY").workplane(offset=z0).polyline(w).close().extrude(z1 - z0))


def snap_ridges():
    """Three short ridges on the lip. Between them the lip can spring inwards as the back goes on."""
    r0, r1 = LIP_BORE_D / 2 - 0.25, LIP_BORE_D / 2 + SNAP["grip"]
    ring = snap_ring_solid(r0, r1, SNAP["h"])
    out = None
    for a in SNAP["angs"]:
        t = math.radians(SNAP["span"] / 2); R = 30.0
        wedge = (cq.Workplane("XY").workplane(offset=SNAP["z"] - 1).polyline([(0, 0), (R * math.cos(t), -R * math.sin(t)), (R * math.cos(t), R * math.sin(t))])
                 .close().extrude(2).rotate((0, 0, 0), (0, 0, 1), a))
        part = ring.intersect(wedge)
        out = part if out is None else out.union(part)
    return out


def oring_groove_z():
    """Height of the O-ring. ORING_ON_FLANGE puts the groove right on the flange, so all the collar left over is the lip."""
    if _g.get("ORING_ON_FLANGE"):
        return PLUG_SPLIT_Z + _g.get("ORING_W", ORING_CS + 0.08) / 2
    return (PLUG_SPLIT_Z + RING_BOT_Z) / 2


def make_caseback_plug():
    """Caseback that plugs into the bore: a flange that finishes the curved underside, a floor under the rotor,
    and a collar up the bore carrying an O-ring (radial seal) with the casing ring sitting on its top.
    Four screws through the flange into the case corners."""
    flange = undercut_body(CB_BOT_Z + UNDERCUT_H + 0.5).intersect(
        cq.Workplane("XY").box(80, 80, 20).translate((0, 0, PLUG_SPLIT_Z - 10)))
    land = _g.get("PLUG_EDGE_LAND", 0.0)
    if land:     # vertical land at the flange edge instead of a knife edge: a small shadow line at the joint
        zl = PLUG_SPLIT_Z - land
        keep = spline_solid(cushion_poly().buffer(-undercut_offset(zl), 128), zl - 0.01, PLUG_SPLIT_Z + 0.1)
        band = cq.Workplane("XY").box(80, 80, land + 0.01).translate((0, 0, zl + land / 2 + 0.005))
        flange = flange.cut(band.cut(keep))
    if PLUG_SPLIT_Z > CB_IN_Z + 1e-6:       # the joint is above the floor: the back is a shallow cup, hollow down to the floor
        cb = flange.cut(cyl(PLUG_IN_R, CB_IN_Z, PLUG_SPLIT_Z + 1))
    else:
        cb = flange.union(cyl(PLUG_IN_R + 0.01, PLUG_SPLIT_Z - 0.01, CB_IN_Z))
    r_out = LIP_BORE_D / 2 - 0.03
    cb = cb.union(cyl(r_out, PLUG_SPLIT_Z - 0.01, RING_BOT_Z).cut(cyl(PLUG_IN_R, PLUG_SPLIT_Z - 1, RING_BOT_Z + 1)))
    zg, w = oring_groove_z(), _g.get("ORING_W", ORING_CS + 0.08)
    cb = cb.cut(cyl(r_out + 0.1, zg - w / 2, zg + w / 2).cut(cyl(r_out - ORING_GROOVE_D, zg - 1, zg + 1)))
    if SNAP:
        f_ = SNAP["finger"]                # free each ridge on a spring finger: a slot underneath and a slit at its end
        rm = LIP_BORE_D / 2
        for ang in SNAP["angs"]:
            tip = ang + SNAP["span"] / 2 + 1.5
            root = ang - math.degrees(f_["L"] / rm)
            sl = math.degrees(f_["slit"] / rm)
            cb = cb.cut(sector(root, tip + sl, PLUG_IN_R - 0.3, rm + 0.3, f_["floor"], f_["floor"] + f_["slot"]))
            cb = cb.cut(sector(tip, tip + sl, PLUG_IN_R - 0.3, rm + 0.3, f_["floor"], RING_BOT_Z + 0.3))
            cb = cb.cut(sector(root, tip + sl, PLUG_IN_R - 0.3, rm + 0.3, RING_BOT_Z - f_["drop"], RING_BOT_Z + 0.3))
        cb = cb.union(snap_ridges())
        zc = STEM_Z - SNAP.get("stem_drop", TUBE_BORE_D / 2 + 0.10)                # gap in the lip where the stem and tube pass
        cb = cb.cut(cq.Workplane("XY").box(4.0, SNAP["stem_w"], 3.0).translate((LIP_BORE_D / 2, 0, zc + 1.5)).rotate((0, 0, 0), (0, 0, 1), CROWN_ANG))
        a, r, d, h = SNAP["pin"]          # blind hole for the key, so the lid only goes on one way
        cb = cb.cut(cyl(d / 2 + 0.05, PLUG_SPLIT_Z - h - 0.10, PLUG_SPLIT_Z + 0.1, r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))
        a, w_, h_, dp = SNAP["knife"]     # opening notch at the joint
        re_ = cushion_r(a) - undercut_offset(PLUG_SPLIT_Z)
        cb = cb.cut(cq.Workplane("XY").box(2 * dp, w_, 2 * h_).edges("|Z").fillet(0.4).translate((re_, 0, PLUG_SPLIT_Z)).rotate((0, 0, 0), (0, 0, 1), a))
    for x, y in screw_pts():
        cb = cb.cut(cyl(SCREW_CLR_D / 2, CB_BOT_Z - 0.1, PLUG_SPLIT_Z + 0.1, x, y))
        cb = cb.cut(cyl(SCREW_HEAD_D / 2, CB_BOT_Z - 0.1, CB_BOT_Z + SCREW_CB_DEPTH, x, y))
    for r in (9.0, 8.4):
        cb = cb.cut(cyl(r + 0.06, CB_BOT_Z - 0.1, CB_BOT_Z + 0.06).cut(cyl(r - 0.06, CB_BOT_Z - 0.2, CB_BOT_Z + 0.2)))
    return cb


def make_caseback():
    if CB_STYLE == "plug":
        return make_caseback_plug()
    if CB_STYLE == "ears":
        return make_caseback_ears()
    if CB_STYLE == "thread":
        return make_caseback_thread()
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
    if CB_STYLE == "plug":       # O-ring in the collar groove, sealing against the bore
        zg, r_out = oring_groove_z(), LIP_BORE_D / 2 - 0.01
        return cyl(r_out, zg - ORING_CS / 2, zg + ORING_CS / 2).cut(cyl(r_out - ORING_CS, zg - 1, zg + 1))
    if CB_STYLE == "ears":       # flat ring gasket between the plate and the case bottom
        return cyl(CUSHION_A - 0.4, CASE_BOT_Z - GASKET_T, CASE_BOT_Z).cut(cyl(BORE_D / 2 + 0.05, CASE_BOT_Z - 1, CASE_BOT_Z + 1))
    if CB_STYLE == "thread":     # flat gasket between the caseback flange and the case bottom
        return cyl(CUSHION_A - 0.4, CASE_BOT_Z - GASKET_T, CASE_BOT_Z).cut(cyl(thread_radii()[1] + 0.05, CASE_BOT_Z - 1, CASE_BOT_Z + 1))
    g = spline_solid(caseback_poly(), CB_IN_Z, SEAT_Z)
    g = g.cut(cyl(BORE_D / 2 + 0.05, CB_IN_Z - 0.1, SEAT_Z + 0.1))
    for x, y in screw_pts():
        g = g.cut(cyl(0.65, CB_IN_Z - 0.1, SEAT_Z + 0.1, x, y))
    return g


def make_crystal():
    if _g.get("CRYSTAL_STYLE") == "dome":          # the domed acrylic is the watch's own crystal
        return _dome_solid()
    c = cyl(CRYSTAL_D / 2, CRYSTAL_Z, CRYSTAL_Z + CRYSTAL_T)
    return try_fillet(c, lambda o: o.faces(">Z").edges(), (0.15,))


def dome_profile():
    """Domed acrylic (snap-in, no gasket): outer radius R (the bore; the stock crystal is ~0.1 larger and
    is compressed in), a straight edge E high, a spherical dome to H above the seat, constant wall T,
    and a flat ring W wide underneath that sits on the crystal ledge. Returns the two sphere fits."""
    d = _g["CRYSTAL_DOME"]
    R, z0 = CRYSTAL_BORE_D / 2, CRYSTAL_Z
    zt, zE = z0 + d["H"], z0 + d["E"]
    zc = (zt ** 2 - zE ** 2 - R ** 2) / (2 * (zt - zE)); Ro = zt - zc          # outer sphere through apex and rim
    ri, zi = R - d["W"], z0
    zti = zt - d["T"]
    zci = (zti ** 2 - zi ** 2 - ri ** 2) / (2 * (zti - zi)); Ri = zti - zci    # inner sphere through the seat ring and apex - T
    return R, z0, zE, zt, zc, Ro, ri, zti, zci, Ri


def dome_underside_z(r):
    R, z0, zE, zt, zc, Ro, ri, zti, zci, Ri = dome_profile()
    return z0 if r >= ri else zci + math.sqrt(Ri ** 2 - r ** 2)


def make_crystal_dome():
    """The domed acrylic as an alternative to a flat crystal (shown by a viewer tab)."""
    if not _g.get("CRYSTAL_DOME") or _g.get("CRYSTAL_STYLE") == "dome":
        return None
    return _dome_solid()


def _dome_solid():
    R, z0, zE, zt, zc, Ro, ri, zti, zci, Ri = dome_profile()
    mo = (R / 2, zc + math.sqrt(Ro ** 2 - (R / 2) ** 2))
    mi = (ri / 2, zci + math.sqrt(Ri ** 2 - (ri / 2) ** 2))
    prof = (cq.Workplane("XZ").moveTo(0, zt).threePointArc(mo, (R, zE)).lineTo(R, z0).lineTo(ri, z0)
            .threePointArc(mi, (0, zti)).close())
    return prof.revolve(360, (0, 0, 0), (0, 1, 0))


def make_crystal_gasket():
    if _g.get("CRYSTAL_STYLE") == "dome":          # snap-in acrylic: no gasket
        return None
    return cyl(CRYSTAL_BORE_D / 2, CRYSTAL_Z, CRYSTAL_Z + CRYSTAL_T - 0.1).cut(cyl(CRYSTAL_D / 2, CRYSTAL_Z - 0.1, CRYSTAL_Z + 2))


def make_crown():
    """Fluted crown with a gently domed end, on the scallop axis."""
    r0, r1 = CROWN_R0, CROWN_R0 + CROWN_T
    if _g.get("CROWN_STYLE") == "cone":
        c = cone_crown(r0, r1)
        return finish_crown(c, r0)
    if _g.get("CROWN_STYLE") == "onion":
        return finish_crown(onion_crown(r0, r1), r0)
    d_in = _g.get("CROWN_D_IN")      # set: conical crown, Ø d_in at the case side widening to CROWN_D at the end
    if d_in:
        cone = cq.Solid.makeCone(d_in / 2, CROWN_D / 2, CROWN_T, cq.Vector(r0, 0, STEM_Z), cq.Vector(1, 0, 0))
        c = cq.Workplane("XY").newObject([cone])
    else:
        c = cq.Workplane("YZ").workplane(offset=r0).center(0, STEM_Z).circle(CROWN_D / 2).extrude(CROWN_T)
    c = try_fillet(c, lambda o: o.faces(">X").edges(), (0.45, 0.3))
    c = try_fillet(c, lambda o: o.faces("<X").edges(), (0.2,))
    n = CROWN_FLUTES
    fd = _g.get("CROWN_FLUTE_D", min(0.6, CROWN_D * 0.1))
    off = 0.1 if "CROWN_FLUTE_D" not in _g else _g["CROWN_FLUTE_D"] * 0.2
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        if d_in:   # flutes follow the cone
            x0, x1 = r0 + 0.25, r1 - 0.45
            fr0 = d_in / 2 + (CROWN_D - d_in) / 2 * (x0 - r0) / CROWN_T + off
            fr1 = d_in / 2 + (CROWN_D - d_in) / 2 * (x1 - r0) / CROWN_T + off
            p0 = cq.Vector(x0, fr0 * math.cos(a), fr0 * math.sin(a) + STEM_Z)
            p1 = cq.Vector(x1, fr1 * math.cos(a), fr1 * math.sin(a) + STEM_Z)
            c = c.cut(cq.Workplane("XY").newObject([cq.Solid.makeCylinder(fd / 2, (p1 - p0).Length, p0, (p1 - p0).normalized())]))
        else:
            fr = CROWN_D / 2 + off
            y, z = fr * math.cos(a), fr * math.sin(a) + STEM_Z
            c = c.cut(x_cyl(fd, r0 + 0.25, r1 - 0.45, y, z))
    return finish_crown(c, r0)


def cone_crown(r0, r1):
    """Cone crown: a deep fluted cone from a small neck out to a short fluted rim with a flat top,
    the flutes running on through the rim's top edge."""
    R, rn = CROWN_D / 2, _g.get("CROWN_CONE_RN", TUBE_BORE_D / 2 + 0.05)
    cl, ch = _g.get("CROWN_CONE_L", 0.65 * CROWN_T), 0.22
    pts = [(r0, STEM_Z), (r0, STEM_Z + rn), (r0 + cl, STEM_Z + R), (r1 - ch, STEM_Z + R), (r1, STEM_Z + R - ch), (r1, STEM_Z)]
    c = cq.Workplane("XZ").polyline(pts).close().revolve(360, (r0 - 1, STEM_Z), (r1 + 1, STEM_Z))
    c = try_fillet(c, lambda o: o.edges(cq.selectors.NearestToPointSelector((r0 + cl, 0, STEM_Z + R))), (0.25, 0.15))
    n, fd = CROWN_FLUTES, _g.get("CROWN_FLUTE_D", 0.45)
    off = 0.05
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        ca, sa = math.cos(a), math.sin(a)
        xa = r0 + 0.25
        ra = rn + (R - rn) * 0.25 / cl + off
        p0 = cq.Vector(xa, ra * ca, ra * sa + STEM_Z)
        p1 = cq.Vector(r0 + cl, (R + off) * ca, (R + off) * sa + STEM_Z)
        c = c.cut(cq.Workplane("XY").newObject([cq.Solid.makeCylinder(fd / 2, (p1 - p0).Length, p0, (p1 - p0).normalized())]))
        c = c.cut(cq.Workplane("XY").newObject([cq.Solid.makeSphere(fd / 2, cq.Vector(*p1.toTuple()), angleDegrees1=-90, angleDegrees2=90)]))
        c = c.cut(x_cyl(fd, r0 + cl, r1 + 0.2, (R + off) * ca, (R + off) * sa + STEM_Z))
    return c


def onion_crown(r0, r1):
    """Onion crown: a ribbed bulb on a short collar, tapering to a small smooth button. Arcs and straight lines only."""
    R, L, lc, rb = CROWN_D / 2, r1 - r0, 0.30, 1.0
    q, th = 1.12, math.radians(48)                     # bulb arc radius; where the arc runs onto the taper
    yc, xm = R - q, lc + q
    at = lambda rad, a: (xm + rad * math.sin(a), yc + rad * math.cos(a))      # a = angle past the widest point
    xe, ye = at(q, th)
    xt = xe + (ye - rb) / math.tan(th)                 # taper ends at the button
    V = lambda x, y: (r0 + x, STEM_Z + y)
    c = (cq.Workplane("XZ").moveTo(*V(0, 0)).lineTo(*V(0, yc)).lineTo(*V(lc, yc)).threePointArc(V(*at(q, -math.radians(20))), V(xe, ye))
         .lineTo(*V(xt, rb)).lineTo(*V(L - 0.12, rb)).lineTo(*V(L, rb - 0.12)).lineTo(*V(L, 0)).close()
         .revolve(360, (r0 - 1, STEM_Z), (r1 + 1, STEM_Z)))
    n, rf = CROWN_FLUTES, CROWN_FLUTE_D / 2
    off = q + 0.10
    P = lambda a: cq.Vector(r0 + at(off, a)[0], 0, STEM_Z + at(off, a)[1])
    a0 = -math.radians(62)
    p1, d1 = P(th), cq.Vector(math.cos(th), 0, -math.sin(th))
    path = cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(P(a0), P((a0 + th) / 2), p1), cq.Edge.makeLine(p1, p1 + d1 * (1.15 * (ye - rb) / math.sin(th)))])
    g = cq.Workplane("XY").newObject([cq.Solid.sweep(cq.Wire.makeCircle(rf, P(a0), path.tangentAt(0)), [], path, makeSolid=True, isFrenet=False)])
    for i in range(n):
        c = c.cut(g.rotate((r0, 0, STEM_Z), (r1, 0, STEM_Z), 360.0 * i / n))
    return c


def finish_crown(c, r0):
    nd = _g.get("CROWN_NECK_D")
    if nd:      # slim visible neck spanning the gap, running on into the tube bore
        n0 = r0 - CROWN_GAP - _g.get("CROWN_NECK_IN", 1.2)      # how far the neck runs into the case
        neck = x_cyl(nd, n0, r0 + 0.01, 0, STEM_Z)
    else:
        n0 = r0 - 1.2
        neck = x_cyl(TUBE_BORE_D - 0.08, n0, r0 + 0.01, 0, STEM_Z)
    c = c.union(neck)
    hole = _g.get("CROWN_STEM_HOLE_D")
    if hole:   # blind hole for the winding stem: thread it in, or open it up and glue
        c = c.cut(x_cyl(hole, n0 - 0.1, n0 + CROWN_STEM_HOLE_DEPTH, 0, STEM_Z))
    return c.rotate((0, 0, 0), (0, 0, 1), CROWN_ANG)


# ------------------------------------------------------------------ casing ring, clamps, movement (movement frame)
def mrot(obj):
    return obj.rotate((0, 0, 0), (0, 0, 1), ROT)


def drot(obj):
    """dial frame -> movement frame -> case"""
    return mrot(obj.rotate((0, 0, 0), (0, 0, 1), DIAL_ROT))


SEC_DIAL = (round(SEC_OFF * math.cos(math.radians(SEC_ANG)), 9), round(SEC_OFF * math.sin(math.radians(SEC_ANG)), 9))
_a = math.radians(DIAL_ROT + SEC_ANG)
SEC_MOV = (SEC_OFF * math.cos(_a), SEC_OFF * math.sin(_a))   # seconds pivot in the movement frame


def make_casing_ring():
    """Movement holder: locates the 7001 radially, carries the dial edge, bears on the case shoulder,
    and is pressed up by the caseback. The dial sits in its pocket and is never clamped."""
    if MOV_FLAT:
        return make_shaped_ring()
    if HOLDING == "spacer":      # spacer ring between the caseback floor and the movement's back rim
        return mrot(cyl(MOV_D / 2 - 0.05, CB_IN_Z, -MOV_H).cut(cyl(SPACER_ID / 2, CB_IN_Z - 1, 1)))
    if CLAMP_GROOVE_H:   # internal groove for the movement's own casing clamps
        g0 = CLAMP_LEDGE_Z - CLAMP_GROOVE_H
        prof = [(RING_ID / 2, DIAL_SEAT_Z), (RING_DIAL_R, DIAL_SEAT_Z), (RING_DIAL_R, SHOULDER_Z), (RING_OD / 2, SHOULDER_Z),
                (RING_OD / 2, RING_BOT_Z), (RING_ID / 2, RING_BOT_Z), (RING_ID / 2, g0), (RING_STEP_R, g0),
                (RING_STEP_R, CLAMP_LEDGE_Z), (RING_ID / 2, CLAMP_LEDGE_Z)]
    else:
        prof = [(RING_ID / 2, DIAL_SEAT_Z), (RING_DIAL_R, DIAL_SEAT_Z), (RING_DIAL_R, SHOULDER_Z), (RING_OD / 2, SHOULDER_Z),
                (RING_OD / 2, CB_IN_Z), (RING_STEP_R, CB_IN_Z), (RING_STEP_R, CLAMP_LEDGE_Z), (RING_ID / 2, CLAMP_LEDGE_Z)]
    if MOV_FLANGE:       # the movement drops in from the dial side: its rim rests on a ledge, clamps hold it from behind
        rf, zf = MOV_FLANGE["D"] / 2 + 0.03, -MOV_FLANGE["H"]
        prof = [(rf, DIAL_SEAT_Z), (RING_DIAL_R, DIAL_SEAT_Z), (RING_DIAL_R, SHOULDER_Z), (RING_OD / 2, SHOULDER_Z), (RING_OD / 2, RING_BOT_Z),
                (RING_STEP_R, RING_BOT_Z), (RING_STEP_R, -MOV_H), (RING_ID / 2, -MOV_H), (RING_ID / 2, zf), (rf, zf)]
    ring = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
    # stem slot (movement frame +X)
    _sl = RING_OD / 2 - RING_ID / 2 + 1.0          # stem slot through the whole wall, whatever the ring's width
    _sx = (RING_ID / 2 - 0.5 + RING_OD / 2 + 0.5) / 2 if _sl > 4.0 else RING_OD / 2 - 1.0   # unchanged for rings up to 3 mm wide
    ring = ring.cut(cq.Workplane("XY").box(max(4.0, _sl), 1.7, 1.7).translate((_sx, 0, STEM_Z)))
    if RING_RELIEF:      # clear a feature on the movement rim ("avoid casing holder")
        ang, w, r_out = RING_RELIEF
        rel = cq.Workplane("XY").box(r_out - RING_ID / 2 + 0.6, w, -CB_IN_Z + 0.2).translate(
            ((RING_ID / 2 - 0.6 + r_out) / 2, 0, CB_IN_Z / 2 - 0.1))
        ring = ring.cut(rel.rotate((0, 0, 0), (0, 0, 1), ang))
    return mrot(ring)


def shaped(d, flat, z0, z1):
    """Round outline of diameter d with two flats `flat` apart: at 12H / 6H, or at 3H / 9H if MOV_FLAT_AXIS is "x"."""
    bx, by = (flat, d + 1) if MOV_FLAT_AXIS == "x" else (d + 1, flat)
    return cyl(d / 2, z0, z1).intersect(cq.Workplane("XY").box(bx, by, z1 - z0).translate((0, 0, (z0 + z1) / 2)))


def ronda_outline(part):
    """Ronda 6.75 x 8 ligne outline (technical drawing 1062/1063), movement frame, 12H = +Y, stem at +X:
    round sides R7.65 at 3 and 9 (15.30 wide), straight flanks tangent to them, and flat-topped arcs at
    12 and 6 - R9.25 / 9.10 for the dial-side plate (18.20 long, part="flange"), R9.05 / 8.90 for the
    body below it (17.80 long, part="body")."""
    from shapely.geometry import Point, box
    from shapely.ops import unary_union
    rs = RONDA_R_SIDE
    rc, half = RONDA_CAP[part]
    cx = RONDA_CORNER_X
    caps = [Point(0, 0).buffer(rc, 512).intersection(box(-cx, 5.0, cx, half)),
            Point(0, 0).buffer(rc, 512).intersection(box(-cx, -half, cx, -5.0))]
    return unary_union([Point(0, 0).buffer(rs, 512)] + caps).convex_hull


def ronda_bore(part, d, z0, z1):
    """The outline above, d larger all round, drawn with true arcs and lines."""
    rs, (rc, half) = RONDA_R_SIDE, RONDA_CAP[part]
    corner = math.atan2(math.sqrt(rc ** 2 - RONDA_CORNER_X ** 2), RONDA_CORNER_X)
    th = corner - math.acos(rs / rc)                          # direction of the flank's normal
    P = lambda r, a: (r * math.cos(a), r * math.sin(a))
    R, C, H = rs + d, rc + d, half + d
    t = P(R, th)                                              # side arc runs onto the flank
    a1 = th + math.acos(R / C)
    k = P(C, a1)                                              # flank meets the cap arc
    a2 = math.asin(H / C)
    f = P(C, a2)                                              # cap arc meets the flat
    m = P(C, (a1 + a2) / 2)
    w = (cq.Workplane("XY").workplane(offset=z0).moveTo(t[0], -t[1]).threePointArc((R, 0), t).lineTo(*k).threePointArc(m, f)
         .lineTo(-f[0], f[1]).threePointArc((-m[0], m[1]), (-k[0], k[1])).lineTo(-t[0], t[1]).threePointArc((-R, 0), (-t[0], -t[1]))
         .lineTo(-k[0], -k[1]).threePointArc((-m[0], -m[1]), (-f[0], -f[1])).lineTo(f[0], -f[1]).threePointArc((m[0], -m[1]), (k[0], -k[1])).close())
    return w.extrude(z1 - z0)


def outline_solid(poly, z0, z1):
    return shapely_extrude(poly, z0, z1 - z0)


def make_shaped_ring():
    """Spacer ring for a small shaped quartz movement: the bore follows the movement's flats, so it cannot turn.
    The movement goes in from the back; its case-fitting step bears on the ledge at -MOV_REST. The dial sits
    on the movement and the ring's top face, inside its lip; the ring's rim bears on the case shoulder."""
    prof = [(0.0, 0.0), (RING_DIAL_R, 0.0), (RING_DIAL_R, SHOULDER_Z), (RING_OD / 2, SHOULDER_Z),
            (RING_OD / 2, RING_BOT_Z), (0.0, RING_BOT_Z)]
    ring = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
    c = _g.get("RING_FIT_CLEAR", 0.05)
    if _g.get("MOV_OUTLINE") == "ronda":
        # the dial-side plate (flange) is the larger outline: it sits in a pocket at the top of the ring,
        # on a ledge at -MOV_REST; the movement drops into the ring from the dial side
        ring = ring.cut(ronda_bore("flange", c / 2, -MOV_REST, 0.5))
        ring = ring.cut(ronda_bore("body", c / 2, RING_BOT_Z - 0.5, 0.5))
    else:
        ring = ring.cut(shaped(MOV_FIT_D + c, MOV_FLAT + c, -MOV_REST - 0.001, 0.5))
        ring = ring.cut(shaped(MOV_D + c, MOV_FLAT + c, RING_BOT_Z - 0.5, -MOV_REST))
    # stem slot (movement frame +X), from the movement edge out through the rim, open at the top so no
    # thin bridge is left over the stem (the dial covers it)
    x0, x1 = (MOV_FLAT if MOV_FLAT_AXIS == "x" else MOV_FIT_D) / 2 - 0.5, RING_OD / 2 + 0.5
    if _g.get("MOV_OUTLINE") == "ronda":
        x0 = RONDA_R_SIDE - 0.5
    z0, z1 = STEM_Z - 0.6, SHOULDER_Z + 0.5
    ring = ring.cut(cq.Workplane("XY").box(x1 - x0, 1.3, z1 - z0).translate(((x0 + x1) / 2, 0, (z0 + z1) / 2)))
    return mrot(ring)


def make_clamps():
    """Two casing clamps screwed to the movement back, hooking over the ring's back face."""
    if not CLAMP_ANGS:
        return None
    out = None
    for a in CLAMP_ANGS:
        tab = (cq.Workplane("XY").workplane(offset=CLAMP_LEDGE_Z - CLAMP_T).center(CLAMP_TAB_R, 0)
               .rect(CLAMP_TAB_W, 1.8).extrude(CLAMP_T))
        tab = try_fillet(tab, lambda o: o.edges("|Z"), (0.4, 0.25))
        head = cyl(0.65, CLAMP_LEDGE_Z - CLAMP_T - 0.12, CLAMP_LEDGE_Z - CLAMP_T, CLAMP_SCREW_R, 0)
        head = head.cut(cq.Workplane("XY").box(1.6, 0.18, 0.1).translate((CLAMP_SCREW_R, 0, CLAMP_LEDGE_Z - CLAMP_T - 0.09)))
        part = tab.union(head).rotate((0, 0, 0), (0, 0, 1), a)
        out = part if out is None else out.union(part)
    return mrot(out)


def make_movement():
    if _g.get("MOV_OUTLINE") == "ronda":
        m = outline_solid(ronda_outline("flange"), -MOV_REST, 0.0).union(outline_solid(ronda_outline("body"), -MOV_H, -MOV_REST + 0.001))
    elif MOV_FLAT:
        m = shaped(MOV_FIT_D, MOV_FLAT, -MOV_REST, 0.0).union(shaped(MOV_D, MOV_FLAT, -MOV_H, -MOV_REST))
    else:
        m = cyl(MOV_D / 2, -MOV_H, 0.0)
        if MOV_FLANGE:
            m = m.union(cyl(MOV_FLANGE["D"] / 2, -MOV_FLANGE["H"], 0.0))
    posts = cyl(HAND_HOLE_H / 2 - 0.01, 0, HOUR_Z + HAND_T + 0.08)
    if not SECONDS:      # two hands: the cannon pinion is the top post
        posts = posts.union(cyl(HAND_HOLE_M / 2 - 0.01, 0, POST_TOP_Z))
    elif SEC_OFF > 0:      # small seconds: the cannon pinion is the top post
        posts = posts.union(cyl(HAND_HOLE_M / 2 - 0.01, 0, POST_TOP_Z))
        posts = posts.union(cyl(HAND_HOLE_S / 2 - 0.005, 0, SEC_Z + HAND_T, *SEC_MOV))
    else:                # central seconds: the seconds arbor runs up through the cannon pinion
        posts = posts.union(cyl(HAND_HOLE_M / 2 - 0.01, 0, MIN_Z + HAND_T + 0.08))
        posts = posts.union(cyl(HAND_HOLE_S / 2 - 0.005, 0, POST_TOP_Z))
    edge = MOV_FLAT / 2 if (MOV_FLAT and MOV_FLAT_AXIS == "x") else MOV_D / 2
    if _g.get("MOV_OUTLINE") == "ronda":
        edge = RONDA_R_SIDE
    stem = x_cyl(0.9, edge - 1.0, CROWN_R0 + 0.8, 0, STEM_Z)
    for (fx, fy) in DIAL_FEET:     # dial-foot holes in the dummy
        m = m.cut(cyl(_g.get("DIAL_FOOT_D", 0.7) / 2 + 0.05, -_g.get("DIAL_FOOT_L", 1.6) - 0.2, 0.01, fx, fy))
    return mrot(m), mrot(posts.union(stem))


def make_dial():
    d = cyl(DIAL_D / 2, 0, DIAL_T)
    d = d.cut(cyl(DIAL_HOLE_D / 2, -0.5, 1))
    if SEC_OFF > 0:
        d = d.cut(cyl(SEC_HOLE_D / 2, -0.5, 1, *SEC_DIAL))
        if SUB_SINK:      # sunken seconds: the hand runs below the hour hand
            d = d.cut(cyl(SUB_SINK_R, DIAL_T - SUB_SINK, DIAL_T + 1, *SEC_DIAL))
    d = drot(d)
    for (fx, fy) in DIAL_FEET:     # feet are placed in the movement frame
        d = d.union(mrot(cyl(_g.get("DIAL_FOOT_D", 0.7) / 2, -_g.get("DIAL_FOOT_L", 1.6), 0.01, fx, fy)))
    return d


def shapely_extrude(geom, z, h):
    polys = [geom] if geom.geom_type == "Polygon" else [p for p in geom.geoms if p.geom_type == "Polygon"]
    solids = []
    for p in polys:
        p = solid_outline(p, 1e-5).simplify(0.005)
        if p.area < 1e-4:
            continue
        outer = cq.Wire.makePolygon([cq.Vector(x, y, z) for x, y in clean_ring(list(p.exterior.coords)[:-1])], close=True)
        inners = [cq.Wire.makePolygon([cq.Vector(x, y, z) for x, y in clean_ring(list(i.coords)[:-1])], close=True) for i in p.interiors]
        solids.append(cq.Solid.extrudeLinear(cq.Face.makeFromWires(outer, inners), cq.Vector(0, 0, h)))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def make_dial_print():
    import cushion_art
    g = cushion_art.geometry()
    z2 = DIAL_T + (0.031 if g.get("overlay") else 0.001)       # overlay: secondary ink printed on top of the primary
    prim = g["primary"]
    if SUB_SINK:
        well = Point(*SEC_DIAL).buffer(SUB_SINK_R, 128)
        low = shapely_extrude(prim.intersection(well), DIAL_T - SUB_SINK, 0.03)
        up = shapely_extrude(prim.difference(well), DIAL_T, 0.03)
        ink = cq.Workplane("XY").newObject([cq.Compound.makeCompound(low.solids().vals() + up.solids().vals())])
    else:
        ink = shapely_extrude(prim, DIAL_T, 0.03)
    return drot(ink), drot(shapely_extrude(g["secondary"], z2, 0.025))


def make_dial_handpaint():
    """Alternative dial for hand painting: everything that is printed is sunk into the dial face instead.
    Where a second colour is printed over the first (the numerals' fill), that area is sunk half as deep,
    so the dark outline is a deeper groove round a raised fill and the step marks where one colour meets
    the other. Hairlines are widened slightly (PAINT_WIDEN per side) so they print and take paint."""
    import cushion_art
    from shapely.ops import unary_union
    depth = _g.get("PAINT_DEPTH", round(DIAL_T / 2, 2))
    widen = _g.get("PAINT_WIDEN", 0.03)
    g = cushion_art.geometry()
    prim, sec = g["primary"], g["secondary"]
    shallow = prim.intersection(sec).buffer(-0.05).buffer(0.03) if g.get("overlay") else Polygon()   # never touches the face
    deep = unary_union([prim, sec]).buffer(widen, join_style=2, mitre_limit=2.0).difference(shallow)
    face = Point(0, 0).buffer(DIAL_D / 2 - 0.05, 256)
    deep, shallow = deep.intersection(face), shallow.intersection(face)
    if SUB_SINK:
        well = Point(*SEC_DIAL).buffer(SUB_SINK_R, 128)
        d = make_dial().cut(drot(shapely_extrude(deep.difference(well.buffer(0.05)), DIAL_T - depth, depth + 0.2)))
        d = d.cut(drot(shapely_extrude(deep.intersection(well.buffer(-0.02)), DIAL_T - SUB_SINK - depth, depth + 0.05)))
    else:
        d = make_dial().cut(drot(shapely_extrude(deep, DIAL_T - depth, depth + 0.2)))
    if not shallow.is_empty:
        # cut a touch wider than the fill so it overlaps the deeper groove (no slivers left between them)
        d = d.cut(drot(shapely_extrude(shallow.buffer(0.015), DIAL_T - round(depth / 2, 2), depth + 0.2)))
    return d


def make_practice_dials():
    """Thicker copies of the plain and hand-paint dials (PRACTICE_DIAL_T) for printing and painting practice.
    They do NOT fit the watch: the extra thickness would hit the hour hand and the case shoulder.
    No feet, so they print flat."""
    t = _g.get("PRACTICE_DIAL_T")
    if not t:
        return {}
    global DIAL_T, DIAL_FEET
    keep = DIAL_T, DIAL_FEET
    DIAL_T, DIAL_FEET = t, ()
    try:
        out = {f"dial_practice_{t:.1f}mm": make_dial()}
        if _g.get("DIAL_HANDPAINT"):
            out[f"dial_handpaint_practice_{t:.1f}mm"] = make_dial_handpaint()
    finally:
        DIAL_T, DIAL_FEET = keep
    return out


HAND_POSE = {"hour": -52.0, "minute": 58.0, "seconds": 140.0}   # about 10:10 on the dial


def make_hands():
    import cushion_art
    out = {}
    for name, z, hole, boss, h, centre in (
        ("hour", HOUR_Z, HAND_HOLE_H, 1.90, _g.get("HAND_HUB_H", 0.10), (0, 0)),
        ("minute", MIN_Z, HAND_HOLE_M, 1.40, _g.get("HAND_HUB_H", 0.10), (0, 0)),
        ("seconds", SEC_Z, HAND_HOLE_S, 0.50, -0.18 if SEC_OFF > 0 else -_g.get("SEC_PIPE_H", 0.18), SEC_DIAL),
    ):
        if name == "seconds" and not SECONDS:
            continue
        outline = cushion_art.hand_outline(name)
        plate = cq.Workplane("XY").polyline(clean_ring(outline)).close().extrude(HAND_T)
        if _g.get("HAND_STYLE") == "dauphine" and name != "seconds":
            # two flat facets falling from a ridge along the hand to a thin edge at its widest point; no raised hub
            w_, e_ = max(p[0] for p in outline), _g.get("DAUPHINE_EDGE_T", 0.05)
            X = 2 * w_; zX = HAND_T - (HAND_T - e_) * X / w_
            roof = (cq.Workplane("XZ").workplane(offset=-40).polyline([(-X, zX), (0, HAND_T), (X, zX), (X, -1), (-X, -1)]).close().extrude(80))
            plate = plate.intersect(roof)
            hand = plate.cut(cyl(hole / 2, -2, 3)).rotate((0, 0, 0), (0, 0, 1), HAND_POSE[name]).translate((centre[0], centre[1], z))
            out[name] = drot(hand)
            continue
        if h > 0:
            boss_s = cyl(boss / 2 - _g.get("HAND_HUB_INSET", 0.0), HAND_T, HAND_T + h)
        else:
            boss_s = cyl(boss / 2, h, 0)
        hand = plate.union(boss_s).cut(cyl(hole / 2, -2, 3))
        hand = hand.rotate((0, 0, 0), (0, 0, 1), HAND_POSE[name]).translate((centre[0], centre[1], z))
        out[name] = drot(hand)
        fill = cushion_art.hand_fill(name)
        if fill is not None:
            f = shapely_extrude(fill, HAND_T, 0.03)
            f = f.rotate((0, 0, 0), (0, 0, 1), HAND_POSE[name]).translate((centre[0], centre[1], z))
            out[name + "_fill"] = drot(f)
    return out


def make_alt_hands():
    """Hands for the alternate finish in the web viewer, shown in place of the spade and lance when that
    finish is selected: straight batons (ALT_BATON_W) or CUSHION 35's leaf hands (ALT_LEAF_W)."""
    import cushion_art
    baton = _g.get("ALT_BATON_W")
    out = {}
    for name, z, hole, boss in (("hour", HOUR_Z, HAND_HOLE_H, 1.90), ("minute", MIN_Z, HAND_HOLE_M, 1.40)):
        if baton:
            g, _ = cushion_art.hand_geom_baton(name, baton)
            boss = hole + 0.9
        else:
            g, _ = cushion_art.hand_geom_leaf(name, *_g["ALT_LEAF_W"])
        plate = cq.Workplane("XY").polyline(clean_ring(list(g.simplify(0.003).exterior.coords)[:-1])).close().extrude(HAND_T)
        hand = plate.union(cyl(boss / 2, HAND_T, HAND_T + _g.get("HAND_HUB_H", 0.10))).cut(cyl(hole / 2, -2, 3))
        out[f"hand_{name}_alt"] = drot(hand.rotate((0, 0, 0), (0, 0, 1), HAND_POSE[name]).translate((0, 0, z)))
    return out


def export(obj, name, stl=True):
    cq.exporters.export(obj, os.path.join(OUT, f"{name}.step"))
    if stl:
        cq.exporters.export(obj, os.path.join(OUT, f"{name}.stl"), tolerance=0.01, angularTolerance=0.08)


def all_parts():
    case = tidy(make_case()); cb = tidy(make_caseback()); ring = make_casing_ring(); clamps = make_clamps()
    gasket = make_gasket(); crystal = make_crystal(); cgasket = make_crystal_gasket(); crown = make_crown()
    dome = make_crystal_dome()
    mov, posts = make_movement(); dial = make_dial(); art = make_dial_print(); hands = make_hands()
    return dict(case=case, caseback=cb, casing_ring=ring, clamps=clamps, caseback_gasket=gasket, crystal=crystal,
                crystal_dome=dome,
                crystal_gasket=cgasket, crown=crown, movement=mov, posts_stem=posts, dial=dial,
                dial_print_primary=art[0], dial_print_secondary=art[1],
                **{f"hand_{k}": v for k, v in hands.items()})


EXTRA_EXPORTS, EXTRA_MATS = [], {}
if _g.get("DISPLAY") == "retro":
    # retrograde module on the dial side (retro.py): its own dial, hands and module parts
    import retro as _R

    def make_dial():
        return drot(_R.dial_solid())

    def make_dial_print():
        import cushion_art
        g = cushion_art.geometry()
        z = DIAL_Z + DIAL_T
        return drot(shapely_extrude(g["primary"], z, 0.03)), drot(shapely_extrude(g["secondary"], z + 0.001, 0.03))

    def make_hands():
        return {k: drot(v) for k, v in _R.hands().items()}

    _all_parts_base = all_parts

    def all_parts():
        P = _all_parts_base()
        P.update({k: drot(v) for k, v in _R.module_parts().items()})
        return P

    _BRASS, _STEEL, _BLUE = ((0.70, 0.52, 0.25, 1), 1.0, 0.40), ((0.74, 0.75, 0.77, 1), 1.0, 0.25), ((0.03, 0.05, 0.22, 1), 1.0, 0.25)
    EXTRA_MATS = dict(module_plate=((0.78, 0.66, 0.40, 1), 1.0, 0.55))
    for _n in ("hour", "minute"):
        EXTRA_MATS.update({f"{_n}_snail": ((0.80, 0.81, 0.83, 1), 1.0, 0.15), f"{_n}_lever": _STEEL, f"{_n}_lever_screw": _BLUE,
                           f"{_n}_spring": _BLUE, f"{_n}_hairspring": _BLUE, f"{_n}_collar": ((0.84, 0.66, 0.34, 1), 1.0, 0.25), f"{_n}_arbor": _STEEL, f"{_n}_cock": ((0.80, 0.80, 0.78, 1), 1.0, 0.35)})
        if (MIN_RETRO if _n == "minute" else HOUR_RETRO).get("spring_kind") == "wire":
            EXTRA_MATS[f"{_n}_spring_block"] = ((0.80, 0.80, 0.78, 1), 1.0, 0.35)
        _t = _R.HOUR if _n == "hour" else _R.MIN
        _jp, _jc = _t.jewel_parts()
        for _k, _j in (("plate_jewel", _jp), ("cock_jewel", _jc)):
            if _j is not None:
                EXTRA_MATS[f"{_n}_{_k}"] = ((0.55, 0.02, 0.06, 1), 0.1, 0.15)
    EXTRA_EXPORTS = list(EXTRA_MATS)


if __name__ == "__main__":
    P = all_parts()
    P = {k: v for k, v in P.items() if v is not None}
    for name in ("case", "caseback", "casing_ring", "clamps", "crown", "dial", "hand_hour", "hand_minute", "hand_seconds", *EXTRA_EXPORTS):
        if name in P and not name.endswith("_print"):
            export(P[name], name)
    for name in ("caseback_gasket", "crystal", "crystal_gasket"):
        if P.get(name) is not None:
            export(P[name], name + ("_ref" if name == "crystal" else ""), stl=False)
    if "crystal_dome" in P:
        export(P["crystal_dome"], "crystal_dome_acrylic_ref", stl=False)
    export(P["movement"].union(P["posts_stem"]), MOVEMENT_DUMMY_NAME)
    if _g.get("DIAL_HANDPAINT"):
        export(make_dial_handpaint(), "dial_handpaint")
    for k, v in make_practice_dials().items():
        export(v, k)
    ALT = make_alt_hands() if (_g.get("ALT_LEAF_W") or _g.get("ALT_BATON_W")) else {}
    for k, v in ALT.items():
        export(v, k.replace("_alt", "_baton" if _g.get("ALT_BATON_W") else "_leaf"))

    C = cq.Color
    steel = C(0.80, 0.81, 0.82)
    cols = dict(case=steel, caseback=steel, casing_ring=C(0.75, 0.62, 0.38), clamps=C(0.6, 0.6, 0.62),
                caseback_gasket=C(0.05, 0.05, 0.05), crystal=C(0.85, 0.92, 0.98, 0.25), crystal_gasket=C(0.05, 0.05, 0.05),
                crown=steel, movement=C(0.62, 0.62, 0.60), posts_stem=C(0.7, 0.6, 0.4), dial=C(0.90, 0.87, 0.80),
                dial_print_primary=C(0.08, 0.09, 0.12), dial_print_secondary=C(0.6, 0.1, 0.1),
                hand_hour=C(0.1, 0.16, 0.45), hand_minute=C(0.1, 0.16, 0.45), hand_seconds=C(0.6, 0.1, 0.1))
    assy = cq.Assembly(name=VARIANT_ID.replace("-", "_"))
    for k, v in P.items():
        assy.add(v, name=k, color=cols.get(k, C(0.8, 0.6, 0.3)))
    assy.export(os.path.join(OUT, f"assembly_{FILE_TAG}.step"))

    from glb_export import export_glb
    st = _g.get("CASE_RGBA", (0.80, 0.81, 0.82, 1))
    blued = _g.get("HAND_RGBA", (0.03, 0.05, 0.22, 1))
    red = _g.get("PRINT2_RGBA", (0.42, 0.02, 0.02, 1))
    sec_rgba = _g.get("SEC_HAND_RGBA", red)
    mats = dict(case=(st, 1.0, 0.26), caseback=(st, 1.0, 0.34), casing_ring=((0.70, 0.52, 0.25, 1), 1.0, 0.45),
                clamps=((0.55, 0.56, 0.58, 1), 1.0, 0.35), caseback_gasket=((0.03, 0.03, 0.03, 1), 0.0, 0.8),
                crystal_gasket=((0.03, 0.03, 0.03, 1), 0.0, 0.8), crown=(st, 1.0, 0.26),
                movement=((0.62, 0.62, 0.60, 1), 0.9, 0.45), posts_stem=((0.70, 0.52, 0.25, 1), 1.0, 0.35),
                dial=(_g.get("DIAL_RGBA", (0.78, 0.72, 0.60, 1)), 0.0, 0.70),   # linear: warm ivory by default
                dial_print_primary=((0.006, 0.007, 0.010, 1), 0.0, 0.6),  # linear: near-black ink
                dial_print_secondary=(red, 0.0, 0.6),
                hand_hour=(blued, 1.0, 0.22), hand_minute=(blued, 1.0, 0.22), hand_seconds=(sec_rgba, 0.6, 0.3),
                hand_hour_fill=(red, 0.3, 0.45), hand_minute_fill=(red, 0.3, 0.45), hand_seconds_fill=(red, 0.3, 0.45),
                crystal=((0.88, 0.94, 1.0, 0.18), 0.0, 0.05), crystal_dome=((0.90, 0.95, 1.0, 0.18), 0.0, 0.03),
                hand_hour_alt=((0.03, 0.05, 0.22, 1), 1.0, 0.22), hand_minute_alt=((0.03, 0.05, 0.22, 1), 1.0, 0.22))
    mats.update(EXTRA_MATS)
    P = {**P, **ALT}
    glass = [k for k in ("crystal", "crystal_dome") if k in P]
    order = [k for k in P if k not in glass] + glass
    export_glb([(k, P[k], *mats[k]) for k in order], os.path.join(OUT, f"assembly_{FILE_TAG}.glb"),
               exact={"case": (0.008, 0.10), "crown": (0.008, 0.10), "caseback": (0.02, 0.2)})
    print("done")
