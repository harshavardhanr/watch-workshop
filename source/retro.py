"""
Retrograde hour-and-minute module for DISPLAY == "retro" cushion variants (ARC 38 on the Miyota 9039).

Display (dial frame, 12 = +Y, all on the 9039 dial side, Z0 = movement dial seat):
  - hours on a 120-degree fan above centre, minutes on a 120-degree fan below centre. Each hand sweeps
    left to right and flies back: the hour hand at 12 o'clock, the minute hand on the hour.
  - seconds on a disc pressed on the seconds arbor, seen through a round aperture at the centre.

Each retrograde train is the same mechanism (class Retro):
  a snail (spiral cam) pressed on one of the 9039's pipes turns with it (the cannon pinion once an hour
  for minutes, the hour pipe once in 12 hours for hours). A lever on a shoulder screw rides the snail with
  a pin; its toothed sector turns a pinion on the hand's own arbor through the sweep. At the end of the
  period the pin drops off the snail's step and a blade spring on the lever's tail flies lever and hand
  back. The snail is generated from the motion it must produce (the pin's path, unwound by the snail's own
  clockwise turn), so each hand moves evenly. Watch teeth need a little play, so a light spiral spring on each
  hand's arbor (a cut-down hairspring) keeps the teeth pressed the same way and the hand steady.

Stacking (bottom up): plate · hour snail · hour lever · minute snail · minute lever · cocks · seconds disc
· dial. Each lever lives in its own plane just above its snail; only its pin reaches down to the snail.
"""
import math
import numpy as np
import cadquery as cq
from step_fix import clean_ring, solid_outline
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from shapely import affinity
from params import *

_g = globals()
HAND_T = _g.get("RETRO_HAND_T", HAND_T)               # thickness of the retrograde hands
POSE = _g.get("RETRO_POSE", (10, 10, 30))            # h, m, s shown in the model


CLICK_D, CLICK_PRE = 0.10, 0.03                            # one-way drive: notch depth; how far the finger is pre-bent
HS_T, HS_H = _g.get("HS_T", 0.02), _g.get("HS_H", 0.10)   # take-up spring strip: thickness, height
HS_R, HS_PRE = 1.05, _g.get("HS_PRE", 90.0)               # outer coil radius; degrees it is wound at the hand's start
HS_E, HS_SLOT = 200000.0, 0.16                            # N/mm2 (hairspring alloy); slot width in the pillar


def rot2(v, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


# -- gear teeth: watch teeth in the style of BS 978 part 2. Lever sectors: epicycloidal flanks above the pitch circle,
#    radial below it. Pinions: radial leaves with round tops, LEAF_K modules wide at the pitch circle.
LEAF_K = _g.get("LEAF_K", 1.25)
ROOT_GAP, ROOT_R = 0.015, 0.03                   # running clearance at the pinion's roots; smallest inside radius there
END_CUT = 0.34                                   # a part wheel ends this many pitches beyond its last tooth's middle


def addendum_factor(n_wheel, n_pinion):
    """Theoretical cycloidal addendum of the wheel, in modules."""
    r = n_wheel / n_pinion
    k, th = 1 + 2 * r, 1.0
    for _ in range(200):
        b = math.atan2(math.sin(th), k - math.cos(th))
        th = math.pi / n_pinion + 2 * r * b
    return n_pinion / 4 * (1 - k + math.sqrt(1 + k * k - 2 * k * math.cos(th)))


def wheel_teeth(r, n, n_pinion, i0=0, i1=None):
    """Teeth i0..i1 of an n-tooth wheel of pitch radius r, centred on the origin, tooth 0 on +X. A part wheel (i1 given)
    ends in the gap beyond its last teeth, so every tooth is whole."""
    m = 2 * r / n
    rg, ra = n_pinion * m / 4, r + 0.95 * addendum_factor(n, n_pinion) * m
    rf, h = r - math.pi / 2 * m, math.pi / 4 * m / r
    fl, t = [(rf, h)], 0.0
    while True:                                   # epicycloid flank from the pitch circle out
        x = (r + rg) * math.cos(t) - rg * math.cos((r + rg) / rg * t)
        y = (r + rg) * math.sin(t) - rg * math.sin((r + rg) / rg * t)
        rr, an = math.hypot(x, y), math.atan2(y, x)
        if rr >= ra or h - an <= 0:
            break
        if t == 0.0 or rr - fl[-1][0] > 0.012:
            fl.append((rr, h - an))
        t += 0.002
    fl.append((ra, max(0.0, h - an)))
    full = i1 is None
    pts = []
    if not full:
        pts += [(0.0, 0.0), (rf * math.cos(2 * math.pi * (i0 - END_CUT) / n), rf * math.sin(2 * math.pi * (i0 - END_CUT) / n))]
    for i in range(i0, n if full else i1 + 1):
        a0 = 2 * math.pi * i / n
        pts += [(q * math.cos(a0 - a), q * math.sin(a0 - a)) for q, a in fl] + [(q * math.cos(a0 + a), q * math.sin(a0 + a)) for q, a in fl[::-1]]
    if not full:
        pts.append((rf * math.cos(2 * math.pi * (i1 + END_CUT) / n), rf * math.sin(2 * math.pi * (i1 + END_CUT) / n)))
    return Polygon(pts).buffer(0)


def pinion_leaves(r, n, n_wheel, bore):
    """Pinion with radial leaves and round tops, leaf 0 on +X."""
    m = 2 * r / n
    rf = r - (0.95 * addendum_factor(n_wheel, n) + 0.4) * m
    h = LEAF_K * m / 2 / r                         # half leaf angle at the pitch circle
    xc, rc = r * math.cos(h), r * math.sin(h)
    top = [(xc + rc * math.cos(t), rc * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 13)]
    leaf = Polygon([(0.0, 0.0)] + top)
    g = unary_union([Point(0, 0).buffer(rf, 32)] + [affinity.rotate(leaf, 360.0 * i / n, origin=(0, 0)) for i in range(n)])
    # Round, thickened roots: fill the gaps between the leaves up to ROOT_GAP from the space the wheel's teeth sweep,
    # the hand resting against either side of its play, then round that hollow to what a cutter can leave.
    cd, rw = r + r * n_wheel / n, r * n_wheel / n
    step, phi = 360.0 / n, math.degrees((math.pi / 2 - LEAF_K) * m / 2 / r)
    wheel = affinity.rotate(wheel_teeth(rw, n_wheel, n, -3, 3), 180.0, origin=(0, 0)).difference(Point(0, 0).buffer(rw - 1.4 * m, 128))
    sweep = []
    for a in np.linspace(-2.5 * step, 2.5 * step, 121):        # wheel rolls round the pinion; a leaf gap meets a wheel tooth
        w = affinity.translate(affinity.rotate(wheel, -a * n / n_wheel, origin=(0, 0)), cd, 0)
        sweep += [affinity.rotate(w, -a + e, origin=(0, 0)) for e in (-phi, 0.0, phi)]
    sweep = unary_union(sweep).buffer(ROOT_GAP, 8)
    near = Point(0, 0).buffer(1.4 * r, 64).intersection(Polygon([(0, 0)] + [(2 * r * math.cos(math.radians(q)), 2 * r * math.sin(math.radians(q)))
                                                                           for q in np.linspace(-step, step, 9)]))
    hollow = near.intersection(sweep).buffer(ROOT_R, 16).buffer(-ROOT_R, 16)        # smooth inside corners of the hollow
    hollow = affinity.rotate(unary_union([hollow, affinity.scale(hollow, 1, -1, origin=(0, 0))]), step / 2, origin=(0, 0))
    allh = unary_union([affinity.rotate(hollow, step * i, origin=(0, 0)) for i in range(n)])
    fill = Point(0, 0).buffer(r, 64).difference(allh)
    g = unary_union([g, fill]).buffer(0)
    g = g.buffer(ROOT_R, 16).buffer(-ROOT_R, 16)               # every inside corner at least ROOT_R
    return g.difference(Point(0, 0).buffer(bore / 2, 32))


def ext(geom, z0, h, tol=0.002):
    polys = [geom] if geom.geom_type == "Polygon" else [p for p in geom.geoms if p.geom_type == "Polygon"]
    solids = []
    for p in polys:
        p = solid_outline(p).simplify(tol)
        if p.area < 1e-4:
            continue
        outer = cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in clean_ring(list(p.exterior.coords)[:-1])], close=True)
        inner = [cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in clean_ring(list(i.coords)[:-1])], close=True) for i in p.interiors]
        solids.append(cq.Solid.extrudeLinear(cq.Face.makeFromWires(outer, inner), cq.Vector(0, 0, h)))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def cylz(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def zrot(obj, deg, c=(0.0, 0.0)):
    return obj.rotate((c[0], c[1], 0), (c[0], c[1], 1), deg)


class Retro:
    """One retrograde train. u is the fraction of its period (0..1): minutes/60 or hours/12."""

    def __init__(self, name, cfg):
        self.name = name
        for k, v in cfg.items():
            setattr(self, k, v)
        self.P = np.array(self.lever_pivot, dtype=float)
        self.M = np.array(self.arbor_c, dtype=float)
        # per-train gearing and hand fitting (default: the variant's shared values)
        for k, dflt in (("pinion_r", "PINION_R"), ("pinion_teeth", "PINION_TEETH"), ("sector_r", "SECTOR_R"),
                        ("sector_teeth_full", "SECTOR_TEETH_FULL"), ("arbor_d", "ARBOR_D"), ("hand_z", "HAND_Z"),
                        ("hand_hole", "HAND_HOLE_R"), ("hand_boss", "HAND_BOSS"), ("dial_hole", "DIAL_ARBOR_HOLE")):
            if not hasattr(self, k):
                setattr(self, k, _g[dflt])
        self.coax = getattr(self, "coax", None)                       # None, "arbor" (inner) or "pipe" (outer, on the arbor)
        # jewel bearings: a plate jewel under the arbor's lower pivot, a cock jewel round its neck (or round the hour pipe)
        self.jewels = getattr(self, "jewels", _g.get("JEWELS", False))
        self.jewel_od = getattr(self, "jewel_od", _g.get("JEWEL_OD", 1.00))
        self.jewel_h = getattr(self, "jewel_h", _g.get("JEWEL_H", 0.30))
        self.pivot_d = getattr(self, "pivot_d", _g.get("PIVOT_D", 0.25))      # lower pivot, in the plate jewel
        self.neck_d = getattr(self, "neck_d", _g.get("NECK_D", 0.30))         # upper journal, through the cock jewel to the hand
        self.cock_foot = getattr(self, "cock_foot", None)
        self.swing = abs(self.sweep) * self.pinion_r / self.sector_r  # degrees the lever turns over the period
        self.ldir = -1.0 if self.sweep > 0 else 1.0                   # the lever turns opposite to the pinion

    # -- motion
    def lever_rot(self, u):
        return self.ldir * self.swing * u

    def tip(self, u):
        t0 = self.P + self.feeler_l * np.array([math.cos(math.radians(self.feeler_ang)), math.sin(math.radians(self.feeler_ang))])
        return self.P + rot2(t0 - self.P, self.lever_rot(u))

    def hand_angle(self, u):
        return self.sweep_start + self.sweep * u

    def a_m(self):
        d = self.M - self.P
        return math.degrees(math.atan2(d[1], d[0]))

    def tail_tip(self, u=0.0):
        arm = self.tail_l * np.array([math.cos(math.radians(self.tail_ang)), math.sin(math.radians(self.tail_ang))])
        return self.P + rot2(arm, self.lever_rot(u))

    # -- 2D profiles at u = 0
    def snail_poly(self, blank=False):
        pitch = [tuple(rot2(self.tip(i / 360.0), float(i))) for i in range(361)]   # undo the snail's clockwise turn
        arc = [tuple(self.tip(1 - k / 20.0)) for k in range(1, 20)]                # step: back along the pin's own arc
        ring_ = Polygon(pitch + arc)
        if not ring_.is_valid:
            ring_ = ring_.buffer(0)
        body = ring_.buffer(-self.tip_r, 64)
        relief = LineString([tuple(self.tip(0)), tuple(self.tip(1))]).buffer(self.tip_r + 0.06, cap_style=1)
        body = body.difference(relief.difference(Point(0, 0).buffer(np.linalg.norm(self.tip(0)) - self.tip_r, 128)))
        hub = Point(0, 0).buffer(self.snail_hub_r, 96)
        full = unary_union([body, hub])
        if not self.has_click():
            return full.difference(Point(0, 0).buffer(self.pipe_d / 2, 48))
        return full if blank else self._clutch_cut(full)

    # -- one-way drive: the snail rides loose on a collar fixed to the movement's pipe. A springy finger cut into the snail
    #    drops into the collar's single notch. Forwards its square face locks; backwards, if the step meets the pin, the
    #    sloped face lifts out and the collar turns on alone. One notch: it can only catch again in the right place.
    def has_click(self):
        return hasattr(self, "click_r")

    def click_ang(self):
        """(beak, root) angles of the finger in the snail's own frame: on its high side, away from the step."""
        a0 = math.degrees(math.atan2(self.tip(0)[1], self.tip(0)[0]))
        return a0 - 180.0, a0 - 30.0

    def _sector(self, r0, r1, a0, a1):
        q = [(r1 * math.cos(math.radians(a)), r1 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, int(abs(a1 - a0) / 2.5) + 2)]
        return Polygon(q + [(r0 * math.cos(math.radians(a)), r0 * math.sin(math.radians(a))) for a in np.linspace(a1, a0, int(abs(a1 - a0) / 2.5) + 2)])

    def beak(self, grow=0.0):
        """Square face on the anticlockwise side (the collar drives it clockwise), 45 degree slope on the other."""
        a = math.radians(self.click_ang()[0])
        e, t = np.array([math.cos(a), math.sin(a)]), np.array([math.sin(a), -math.cos(a)])      # outward, clockwise
        r, d = self.click_r, CLICK_D
        pts = [(r + 0.06, 0.0), (r - d, 0.0), (r - d, 0.05), (r + 0.02, 0.07 + d), (r + 0.06, 0.07 + d)]
        g = Polygon([tuple(e * x + t * y) for x, y in pts])
        return g.buffer(grow, join_style=2) if grow else g

    def _clutch_cut(self, full):
        r, w = self.click_r, self.click_w
        ab, ar = self.click_ang()
        g = full.difference(Point(0, 0).buffer(r + 0.01, 96))
        out_, tip = r + 0.02 + w + CLICK_D + 0.06, 0.07 + CLICK_D                                           # room to lift; finger's end past the beak
        free = ab - math.degrees((tip + 0.12) / r)                                                          # clear gap beyond the finger's end
        slot = self._sector(r + 0.02 + w, out_, free, ar)
        end = self._sector(r - 0.05, out_, free, ab + 2.0)
        under = self._sector(r - 0.05, r + 0.02, ab - 2.0, ar - 6.0)
        rc = r + 0.02 + w + (CLICK_D + 0.06) / 2
        rootpt = Point(rc * math.cos(math.radians(ar)), rc * math.sin(math.radians(ar))).buffer((CLICK_D + 0.06) / 2, 16)
        g = g.difference(unary_union([slot, end, under, rootpt]))
        finger = self._sector(r + 0.02, r + 0.02 + w, ab - math.degrees(tip / r), ab + 8.0)
        g = unary_union([g, self.beak().difference(Point(0, 0).buffer(r - CLICK_D + 0.004, 96)), finger]).buffer(0)
        return g.difference(self._poise(g, full))

    def _poise(self, g, full):
        """Two windows on the heavy side, sized so the snail's centre of gravity sits on its axis."""
        if not hasattr(self, "_win"):
            inner = self.click_r + 0.02 + self.click_w + CLICK_D + 0.05 + 0.35
            zone = full.buffer(-0.45, 32).difference(Point(0, 0).buffer(inner, 96))

            def win(c, h):
                h = min(max(h, 5.0), 165.0)
                z = zone.intersection(self._sector(0.0, 12.0, c - h, c + h))
                spoke = LineString([(0, 0), (12 * math.cos(math.radians(c)), 12 * math.sin(math.radians(c)))]).buffer(0.25)
                return z.difference(spoke).buffer(-0.12, 16).buffer(0.12, 16)

            def mom(x):
                q = g.difference(win(*x))
                return np.array([q.centroid.x, q.centroid.y]) * q.area
            m0 = np.array([g.centroid.x, g.centroid.y]) * g.area
            x = np.array([math.degrees(math.atan2(m0[1], m0[0])), 40.0])
            best = (np.linalg.norm(mom(x)), x)
            for h in np.arange(20.0, 125.0, 5.0):
                for c in np.arange(-60.0, 61.0, 6.0):
                    y = np.array([x[0] + c, h]); v = np.linalg.norm(mom(y))
                    if v < best[0]:
                        best = (v, y)
            st = 2.0
            while st > 0.05:
                moved = False
                for d in ((st, 0), (-st, 0), (0, st), (0, -st)):
                    y = best[1] + np.array(d); v = np.linalg.norm(mom(y))
                    if v < best[0]:
                        best, moved = (v, y), True
                if not moved:
                    st /= 2
            self._win, self._win_left = win(*best[1]), best[0] / max(np.linalg.norm(m0), 1e-9)
        return self._win

    def click_torque(self, mu=0.15):
        """(N at the beak, gf.mm to slip, MPa in the finger) at full lift."""
        L = (self.click_r + 0.02 + self.click_w / 2) * math.radians(self.click_ang()[1] - self.click_ang()[0])
        k, d = 200000 * self.snail_t * self.click_w ** 3 / 4 / L ** 3, CLICK_D + CLICK_PRE
        return k * d, k * d * (1 + mu) / (1 - mu) * self.click_r * 101.97, 1.5 * 200000 * self.click_w * d / L ** 2

    def collar(self, u):
        z0, z1, z2, rl = self.collar_z
        c = cylz(self.click_r, z0, z1).union(cylz(rl, z1, z2)).cut(cylz(self.pipe_d / 2, -1, 3))
        return zrot(c.cut(ext(self.beak(0.005), z0 - 0.01, z1 - z0 + 0.01, tol=0.0004)), -360.0 * u)

    def lever_poly(self):
        P, tip = self.P, self.tip(0)
        hub = Point(*P).buffer(LEVER_HUB_R, 64)
        arm = LineString([tuple(P), tuple(tip)]).buffer(LEVER_ARM_W / 2, cap_style=2)
        tipc = Point(*tip).buffer(self.tip_r + 0.10, 48)
        a_m = self.a_m()
        SECTOR_R, SECTOR_TEETH_FULL = self.sector_r, self.sector_teeth_full
        b0, b1 = sorted((a_m, a_m - self.ldir * self.swing))    # contact runs round the sector against the lever's turn
        pitch = 360.0 / SECTOR_TEETH_FULL                       # one whole tooth to spare beyond the travel at each end
        n_up = math.ceil(self.swing / pitch - 1e-6) + 1
        i0, i1 = (-n_up, 1) if self.ldir > 0 else (-1, n_up)
        a0, a1 = a_m + (i0 - END_CUT) * pitch, a_m + (i1 + END_CUT) * pitch
        tail = LineString([tuple(P), tuple(self.tail_tip(0))]).buffer(LEVER_ARM_W / 2, cap_style=1)
        web = Polygon([tuple(P)] + [tuple(P + (SECTOR_R - 0.55) * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]))
                                    for a in np.linspace(a0, a1, 24)])
        teeth = wheel_teeth(SECTOR_R, SECTOR_TEETH_FULL, self.pinion_teeth, i0, i1)                     # tooth 0 on the line of centres
        teeth = affinity.translate(affinity.rotate(teeth, a_m, origin=(0, 0)), *P)
        sector = teeth.difference(Point(*P).buffer(SECTOR_R - 0.55, 128))
        sector = sector.buffer(ROOT_R, 16).buffer(-ROOT_R, 16)         # rounded tooth roots
        g = unary_union([hub, arm, tipc, tail, web, sector]).difference(Point(*P).buffer(LEVER_HOLE_D / 2, 48))
        lw = Polygon([tuple(P + r * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]))
                      for r, a in ((1.1, a0 + 4), (SECTOR_R - 0.95, a0 + 4), (SECTOR_R - 0.95, a1 - 4), (1.1, a1 - 4))])
        return g.difference(lw)

    def pinion_poly(self, inset=0.0):
        ph = self.a_m() + 180.0 + 180.0 / self.pinion_teeth          # a gap faces the lever on the line of centres
        bore = (self.pipe_od if self.coax == "pipe" else self.arbor_d) - inset
        g = pinion_leaves(self.pinion_r, self.pinion_teeth, self.sector_teeth_full, bore)
        return affinity.translate(affinity.rotate(g, ph, origin=(0, 0)), *self.M)

    # -- take-up spring: a flat spiral (a cut-down hairspring) on a collet on the hand's arbor, its outer end held in a slot
    #    in the cock pillar. It always turns the hand back towards its start, so the gear play stays on one side.
    def has_hairspring(self):
        return hasattr(self, "hs_z")

    def hs_collet_r(self):
        return (self.pipe_od if self.coax == "pipe" else self.arbor_d) / 2 + 0.13

    def hs_tail(self):
        """(end of the spiral, pillar centre): the outer coil leaves on a tangent that runs to the pillar's centre."""
        F = np.array(self.hs_pillar, dtype=float)
        d = F - self.M
        D, sg = np.linalg.norm(d), -math.copysign(1.0, self.sweep)
        a = math.degrees(math.atan2(d[1], d[0])) - sg * math.degrees(math.acos(HS_R / D))
        return a, F, sg

    def hs_path(self, u):
        """Centre line at time u: an even spiral from the collet to HS_R, then the straight tail into the pillar."""
        a1, F, sg = self.hs_tail()
        r0 = self.hs_collet_r() + HS_T / 2 - 0.004
        turn = 360.0 * self.hs_turns + abs(self.sweep) * u       # winds tighter as the hand advances
        k = np.linspace(0, 1, int(turn / 7.5) + 1)
        pts = [tuple(self.M + (r0 + (HS_R - r0) * q) * np.array([math.cos(math.radians(a1 - sg * turn * (1 - q))),
                                                                 math.sin(math.radians(a1 - sg * turn * (1 - q)))])) for q in k]
        e = np.array(pts[-1])
        g = (F - e) / np.linalg.norm(F - e)
        return pts + [tuple(F - g * (0.70 - 0.25))]              # 0.25 into the pillar

    def hs_length(self):
        r0 = self.hs_collet_r()
        return 2 * math.pi * self.hs_turns * (r0 + HS_R) / 2

    def hs_torque(self, u):
        """gf.mm at the hand, trying to turn it back to its start."""
        kk = HS_E * HS_H * HS_T ** 3 / 12 / self.hs_length()     # N.mm per radian
        return kk * math.radians(HS_PRE + abs(self.sweep) * u) * 101.97

    def hairspring(self, u):
        x, y = self.M
        strip = LineString(self.hs_path(u)).buffer(HS_T / 2, cap_style=2, join_style=1, resolution=2)
        rb = self.hs_collet_r() - 0.13
        col = cylz(self.hs_collet_r(), self.hs_z - 0.01, self.hs_z + HS_H + 0.01, x, y).cut(cylz(rb, -1, 3, x, y))
        return ext(strip, self.hs_z, HS_H, tol=0.0004).union(col)

    def hs_slot(self):
        """Saw slot in the pillar, open at the bottom so the cock drops over the spring's tail."""
        p = np.array(self.hs_path(0)[-2:])
        g = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0])
        a, b = p[1] - 0.6 * g, p[1] + 0.04 * g
        return ext(LineString([tuple(a), tuple(b)]).buffer(HS_SLOT / 2, cap_style=2), MOD_PLATE_T - 0.01, self.hs_z + HS_H + 0.05 - MOD_PLATE_T)

    # -- wire return spring: a straight wire clamped in a block, pressing on a pin standing up from the lever's
    #    tail, in its own layer just above the lever. Long free length, so the force barely changes over the sweep.
    def is_wire(self):
        return getattr(self, "spring_kind", "blade") == "wire"

    def fly_dir(self, u):
        """Unit direction the wire pushes the tail pin: against the lever's advance."""
        q = self.tail_tip(u) - self.P
        perp = np.array([-q[1], q[0]]) / np.linalg.norm(q)
        return -self.ldir * perp

    def wire_contact(self, u):
        return self.tail_tip(u) - (self.tail_pin_r + self.wire_d / 2) * self.fly_dir(u)

    def wire_axis(self):
        A = np.array(self.wire_anchor, dtype=float)
        free = self.wire_contact(0.0) + self.wire_pre * self.fly_dir(0.0)       # where the unloaded wire would sit
        a = (free - A) / np.linalg.norm(free - A)
        return A, a, np.array([-a[1], a[0]])

    def wire_path(self, u, n=40, over=0.35):
        """Centre line of the bent wire: a tip-loaded cantilever from the block through the contact."""
        A, a, nrm = self.wire_axis()
        K = self.wire_contact(u) - A
        L, d = float(K @ a), float(K @ nrm)
        pts = []
        for x in np.linspace(0.0, L + over, n):
            y = d * x * x * (3 * L - x) / (2 * L ** 3) if x <= L else d + 1.5 * d / L * (x - L)
            pts.append(tuple(A + x * a + y * nrm))
        return pts

    def wire_deflection(self, u):
        A, a, nrm = self.wire_axis()
        return float((self.wire_contact(u) - A) @ nrm)

    def block_poly(self):
        A, a, nrm = self.wire_axis()
        c = A - 0.55 * a
        return Polygon([tuple(c + sx * 0.60 * a + sy * 0.42 * nrm) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).difference(
            Point(*self.block_screw()).buffer(0.30, 32))

    def block_screw(self):
        A, a, nrm = self.wire_axis()
        return tuple(A - 0.75 * a)

    def wire_z(self):
        return self.lever_z + self.lever_t + 0.04

    def spring_poly(self, u=0.0):
        if self.is_wire():
            return unary_union([LineString(self.wire_path(u)).buffer(self.wire_d / 2, cap_style=1, join_style=1),
                                self.block_poly(), Point(*self.tail_tip(u)).buffer(self.tail_pin_r, 32)])
        tt = self.tail_tip(u)
        s = np.array(self.spring_stud, dtype=float)
        end = tt + rot2(np.array(self.spring_press_off), self.lever_rot(u))
        blade = LineString([tuple(s), tuple((s + end) / 2 + np.array(self.spring_bow)), tuple(end)]).buffer(SPRING_W / 2, cap_style=1, join_style=1)
        return unary_union([blade, Point(*s).buffer(0.55, 48)]).difference(Point(*s).buffer(0.25, 32))

    def hand_poly(self):
        """Hand in its own frame (pivot at origin, pointing +Y), with a round counterweight."""
        L, T, w = self.hand_l, self.hand_tail, self.hand_w
        bar = Polygon([(-w / 2, 0), (w / 2, 0), (w * self.hand_tip_k, L - self.hand_tip_l), (0, L), (-w * self.hand_tip_k, L - self.hand_tip_l)])
        tail = LineString([(0, 0), (0, -T)]).buffer(w * 0.45, cap_style=2)
        cw = Point(0, -T).buffer(self.hand_cw_r, 64)
        boss = Point(0, 0).buffer(self.hand_boss / 2, 64)
        return unary_union([bar, tail, cw, boss]).difference(Point(0, 0).buffer(self.hand_hole / 2, 48))

    def cock_poly(self):
        x0, y0 = self.cock_foot
        x1, y1 = self.M
        arm = LineString([(x0, y0), (x1, y1)]).buffer(COCK_W / 2, cap_style=1)
        boss = max(0.75, self.cock_jewel_od() / 2 + 0.25) if self.jewels else 0.75
        arm = arm.union(Point(x0, y0).buffer(0.85, 48)).union(Point(x1, y1).buffer(boss, 48))
        if self.jewels:
            hole = self.cock_jewel_od() / 2                            # the jewel is pressed into the cock
        else:
            hole = (self.pipe_od / 2 + 0.03) if self.coax == "pipe" else (self.arbor_d / 2 + 0.02)
        return arm.difference(Point(x1, y1).buffer(hole, 32)).difference(Point(x0, y0).buffer(0.30, 32))

    # -- solids
    def snail(self, u):
        return zrot(ext(self.snail_poly(), self.snail_z, self.snail_t, tol=0.001 if self.has_click() else 0.002), -360.0 * u)

    def lever(self, u):
        L = ext(self.lever_poly(), self.lever_z, self.lever_t, tol=0.0006)
        tx, ty = self.tip(0)
        if self.lever_z > self.snail_z:                       # lever above its snail: pin reaches down
            pin = cylz(self.tip_r, self.snail_z + 0.02, self.lever_z + 0.01, tx, ty)
        else:                                                 # lever below its snail: pin reaches up
            pin = cylz(self.tip_r, self.lever_z + self.lever_t - 0.01, self.snail_z + self.snail_t - 0.02, tx, ty)
        L = L.union(pin)
        if self.is_wire():                                    # tail pin up into the wire's layer
            qx, qy = self.tail_tip(0)
            L = L.union(cylz(self.tail_pin_r, self.lever_z + self.lever_t - 0.01, self.wire_z() + self.wire_d + 0.05, qx, qy))
        return zrot(L, self.lever_rot(u), tuple(self.P))

    def lever_screw(self):
        x, y = self.P
        z1 = self.lever_z + self.lever_t + 0.02
        post = cylz(LEVER_HOLE_D / 2 - 0.02, MOD_PLATE_T - 0.40, z1, x, y)
        head = cylz(self.screw_head / 2, z1, z1 + 0.14, x, y)
        head = head.cut(cq.Workplane("XY").box(self.screw_head + 0.2, 0.16, 0.1).translate((x, y, z1 + 0.12)))
        return post.union(head)

    def spring(self, u):
        if self.is_wire():
            z0 = self.wire_z()
            return ext(LineString(self.wire_path(u)).buffer(self.wire_d / 2, cap_style=1, join_style=1), z0, self.wire_d)
        x, y = self.spring_stud
        blade = ext(self.spring_poly(u), self.lever_z, self.lever_t)
        return blade.union(cylz(0.24, MOD_PLATE_T - 0.40, self.lever_z + self.lever_t + 0.1, x, y))

    def arbor(self, u):
        x, y = self.M
        hz = self.hand_z
        pz = MOD_PLATE_T - self.jewel_h                                # plate jewel seat
        if self.jewels and self.coax is None:
            arb = cylz(self.pivot_d / 2, pz + 0.02, MOD_PLATE_T + 0.03, x, y).union(           # lower pivot in the plate jewel
                cylz(self.arbor_d / 2, MOD_PLATE_T + 0.02, COCK_Z - 0.02, x, y)).union(        # body, 0.02 end shake each end
                cylz(self.neck_d / 2, COCK_Z - 0.03, hz + HAND_T + 0.06, x, y))                 # neck through the cock jewel; hand seat
        elif self.jewels and self.coax == "arbor":
            arb = cylz(self.pivot_d / 2, pz + 0.02, MOD_PLATE_T + 0.03, x, y).union(
                cylz(self.arbor_d / 2, MOD_PLATE_T + 0.02, self.arbor_step_z, x, y)).union(
                cylz(self.arbor_top_d / 2, self.arbor_step_z - 0.01, hz - 0.02, x, y)).union(
                cylz(self.hand_hole / 2 - 0.005, hz - 0.03, hz + HAND_T + 0.06, x, y))
        elif self.coax == "pipe":         # hour pipe running on the minute arbor, carrying the hour pinion and hand
            arb = cylz(self.pipe_od / 2, self.pipe_z0, hz + HAND_T + 0.06, x, y).cut(cylz(self.pipe_id / 2, -1, 9, x, y))
        elif self.coax == "arbor":        # minute arbor: pinion low down, thin top running inside the hour pipe
            arb = cylz(self.arbor_d / 2, MOD_PLATE_T - 0.30, self.arbor_step_z, x, y).union(
                cylz(self.arbor_top_d / 2, self.arbor_step_z - 0.01, hz - 0.02, x, y)).union(
                cylz(self.hand_hole / 2 - 0.005, hz - 0.03, hz + HAND_T + 0.06, x, y))
        else:
            arb = cylz(self.arbor_d / 2, MOD_PLATE_T - 0.30, hz - 0.02, x, y).union(
                cylz(self.hand_hole / 2 - 0.005, hz - 0.03, hz + HAND_T + 0.06, x, y))      # hand seat
        pin = ext(self.pinion_poly(0.06), self.lever_z, self.lever_t, tol=0.0006)
        return zrot(arb.union(pin), self.hand_angle(u) - self.hand_angle(0), (x, y))

    def cock_jewel_od(self):
        return (self.pipe_od + 0.50) if self.coax == "pipe" else self.jewel_od

    def jewel_parts(self):
        """Ruby jewels: (plate jewel, cock jewel); either may be None."""
        x, y = self.M
        plate = cock = None
        if self.jewels and self.coax != "pipe":
            plate = cylz(self.jewel_od / 2, MOD_PLATE_T - self.jewel_h, MOD_PLATE_T, x, y).cut(cylz(self.pivot_d / 2 + 0.01, -1, 3, x, y))
        if self.jewels and self.cock_foot is not None:
            bore = (self.pipe_od + 0.01) if self.coax == "pipe" else (self.neck_d + 0.01)
            cock = cylz(self.cock_jewel_od() / 2, COCK_Z, COCK_Z + COCK_T, x, y).cut(cylz(bore / 2, -1, 3, x, y))
        return plate, cock

    def jewels_solid(self):
        ps = [p for p in self.jewel_parts() if p is not None]
        if not ps:
            return None
        out = ps[0]
        for p in ps[1:]:
            out = out.union(p)
        return out

    def spring_block(self):
        z1 = self.wire_z() + self.wire_d + 0.12
        b = ext(self.block_poly(), MOD_PLATE_T, z1 - MOD_PLATE_T)
        x, y = self.block_screw()
        b = b.union(cylz(0.29, MOD_PLATE_T - 0.40, z1, x, y)).union(cylz(0.55, z1, z1 + 0.12, x, y))
        return b

    def cock(self):
        x0, y0 = self.cock_foot
        c = ext(self.cock_poly(), COCK_Z, COCK_T)
        pillar = cylz(0.70, MOD_PLATE_T, COCK_Z + 0.01, x0, y0).cut(cylz(0.30, -1, 3, x0, y0))
        for t in TRAINS:                                       # the take-up springs' outer ends are held in this pillar
            if t.has_hairspring() and np.allclose(t.hs_pillar, self.cock_foot):
                pillar = pillar.cut(t.hs_slot())
        screw = cylz(0.29, MOD_PLATE_T - 0.40, COCK_Z + COCK_T, x0, y0)
        head = cylz(0.60, COCK_Z + COCK_T, COCK_Z + COCK_T + 0.14, x0, y0)
        return c.union(pillar).union(head).union(screw)

    def hand(self, u):
        hz = self.hand_z
        h = ext(self.hand_poly(), hz, HAND_T).union(cylz(self.hand_boss / 2 - 0.02, hz + HAND_T, hz + HAND_T + 0.06).cut(cylz(self.hand_hole / 2, -1, 4)))
        h = h.rotate((0, 0, 0), (0, 0, 1), self.hand_angle(u) - 90.0)
        return h.translate((self.M[0], self.M[1], 0))

    def plate_holes(self):
        st = (self.block_screw(), 0.60) if self.is_wire() else (tuple(self.spring_stud), 0.48)
        out = [(tuple(self.P), LEVER_HOLE_D - 0.04), st]
        if self.cock_foot is not None:
            out.append((tuple(self.cock_foot), 0.60))
        if self.coax != "pipe":
            out.append((tuple(self.M), (self.pivot_d + 0.30) if self.jewels else (self.arbor_d + 0.02)))
        return out

    def plate_seats(self):
        """(xy, diameter, depth from the top) counterbores: jewel seats."""
        return [(tuple(self.M), self.jewel_od, self.jewel_h)] if (self.jewels and self.coax != "pipe") else []


MIN = Retro("minute", MIN_RETRO)
HOUR = Retro("hour", HOUR_RETRO)
TRAINS = (HOUR, MIN)


def _uv(h, m, s):
    mf = m + s / 60.0
    return ((h % 12) + mf / 60.0) / 12.0, mf / 60.0


# ------------------------------------------------------------------ parts (dial frame; the builder turns them into the case)
def module_plate():
    """Brass module plate on the 9039 dial side, held by feet in the movement's dial-foot holes."""
    p = cylz(MOD_PLATE_D / 2, 0.0, MOD_PLATE_T).cut(cylz(MOD_HOLE_D / 2, -1, 1))
    for (x, y) in DIAL_FEET:
        p = p.union(cylz(DIAL_FOOT_D / 2, -DIAL_FOOT_L, 0.01, x, y))
    for (x, y) in MOD_DIAL_FEET:
        p = p.cut(cylz(DIAL_FOOT_D / 2 + 0.03, -1, 1, x, y))
    for t in TRAINS:
        for (x, y), d in t.plate_holes():
            p = p.cut(cylz(d / 2, -1, 1, x, y))
        for (x, y), d, h in t.plate_seats():
            p = p.cut(cylz(d / 2, MOD_PLATE_T - h, 1, x, y))
    return p


def seconds_disc(s):
    d = cylz(SEC_DISC_R, SEC_Z, SEC_Z + SEC_DISC_T).union(cylz(0.30, SEC_Z - 0.18, SEC_Z)).cut(cylz(HAND_HOLE_S / 2, -1, 3))
    return zrot(d, -6.0 * s)


def seconds_disc_print(s):
    L = SEC_APERTURE_D / 2 - 0.12
    g = unary_union([Polygon([(-0.11, 0.45), (0.11, 0.45), (0.05, L), (-0.05, L)]), Point(0, 0).buffer(0.24, 32)]).difference(Point(0, 0).buffer(HAND_HOLE_S / 2, 16))
    return zrot(ext(g, SEC_Z + SEC_DISC_T, 0.02), -6.0 * s)


def dial_cutouts():
    """Openings in the dial: seconds aperture and the two hand-arbor holes."""
    g = unary_union([Point(0, 0).buffer(SEC_APERTURE_D / 2, 96)] + [Point(*t.M).buffer(t.dial_hole / 2, 32) for t in TRAINS])
    if "OPEN_PIVOT_R" in globals():            # optional round window on the gears and springs at a shared hand pivot
        g = unary_union([g, Point(*MIN.M).buffer(OPEN_PIVOT_R, 128)])
    return g


def dial_solid():
    d = cylz(DIAL_D / 2, DIAL_Z, DIAL_Z + DIAL_T)
    d = d.cut(ext(dial_cutouts(), DIAL_Z - 0.1, DIAL_T + 0.2))
    for (x, y) in MOD_DIAL_FEET:
        d = d.union(cylz(DIAL_FOOT_D / 2, 0.05, DIAL_Z + 0.01, x, y))     # into the plate's holes
    return d


def module_parts(h=None, m=None, s=None):
    H, Mn, S = POSE if h is None else (h, m, s)
    uh, um = _uv(H, Mn, S)
    out = dict(module_plate=module_plate())
    for t, u in ((HOUR, uh), (MIN, um)):
        n = t.name
        out.update({f"{n}_snail": t.snail(u), f"{n}_lever": t.lever(u), f"{n}_lever_screw": t.lever_screw(),
                    f"{n}_spring": t.spring(u), f"{n}_arbor": t.arbor(u)})
        if t.has_click():
            out[f"{n}_collar"] = t.collar(u)
        if t.has_hairspring():
            out[f"{n}_hairspring"] = t.hairspring(u)
        if t.cock_foot is not None:
            out[f"{n}_cock"] = t.cock()
        if t.is_wire():
            out[f"{n}_spring_block"] = t.spring_block()
        jp, jc = t.jewel_parts()
        if jp is not None:
            out[f"{n}_plate_jewel"] = jp
        if jc is not None:
            out[f"{n}_cock_jewel"] = jc
    return out


def hands(h=None, m=None, s=None):
    H, Mn, S = POSE if h is None else (h, m, s)
    uh, um = _uv(H, Mn, S)
    return {"hour": HOUR.hand(uh), "minute": MIN.hand(um), "seconds": seconds_disc(S), "seconds_fill": seconds_disc_print(S)}
