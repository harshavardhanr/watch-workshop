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
  clockwise turn), so each hand moves evenly.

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
POSE = _g.get("RETRO_POSE", (10, 10, 30))            # h, m, s shown in the model


def rot2(v, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def gear_poly(r_pitch, n_teeth, module=None, hole=0.0, c=(0.0, 0.0), phase=0.0):
    """Simple trapezoid-tooth gear outline (display and fit checks; real teeth to the cutter maker's profile)."""
    module = module or GEAR_MODULE
    ra, rf = r_pitch + module, r_pitch - 1.25 * module
    pts = []
    for i in range(n_teeth):
        a0 = 2 * math.pi * i / n_teeth + math.radians(phase)
        da = 2 * math.pi / n_teeth
        for f_, r in ((0.00, rf), (0.18, rf), (0.32, ra), (0.68, ra), (0.82, rf)):
            a = a0 + f_ * da
            pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    g = Polygon(pts)
    if hole:
        g = g.difference(Point(*c).buffer(hole / 2, 48))
    return g


def ext(geom, z0, h):
    polys = [geom] if geom.geom_type == "Polygon" else [p for p in geom.geoms if p.geom_type == "Polygon"]
    solids = []
    for p in polys:
        p = solid_outline(p).simplify(0.002)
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
    def snail_poly(self):
        pitch = [tuple(rot2(self.tip(i / 360.0), float(i))) for i in range(361)]   # undo the snail's clockwise turn
        arc = [tuple(self.tip(1 - k / 20.0)) for k in range(1, 20)]                # step: back along the pin's own arc
        ring_ = Polygon(pitch + arc)
        if not ring_.is_valid:
            ring_ = ring_.buffer(0)
        body = ring_.buffer(-self.tip_r, 64)
        relief = LineString([tuple(self.tip(0)), tuple(self.tip(1))]).buffer(self.tip_r + 0.06, cap_style=1)
        body = body.difference(relief.difference(Point(0, 0).buffer(np.linalg.norm(self.tip(0)) - self.tip_r, 128)))
        hub = Point(0, 0).buffer(self.snail_hub_r, 96)
        return unary_union([body, hub]).difference(Point(0, 0).buffer(self.pipe_d / 2, 48))

    def lever_poly(self):
        P, tip = self.P, self.tip(0)
        hub = Point(*P).buffer(LEVER_HUB_R, 64)
        arm = LineString([tuple(P), tuple(tip)]).buffer(LEVER_ARM_W / 2, cap_style=2)
        tipc = Point(*tip).buffer(self.tip_r + 0.10, 48)
        a_m = self.a_m()
        SECTOR_R, SECTOR_TEETH_FULL = self.sector_r, self.sector_teeth_full
        b0, b1 = sorted((a_m, a_m - self.ldir * self.swing))    # contact runs round the sector against the lever's turn
        a0, a1 = b0 - 5.0, b1 + 5.0
        tail = LineString([tuple(P), tuple(self.tail_tip(0))]).buffer(LEVER_ARM_W / 2, cap_style=1)
        web = Polygon([tuple(P)] + [tuple(P + (SECTOR_R - 0.55) * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]))
                                    for a in np.linspace(a0, a1, 24)])
        pitch = 360.0 / SECTOR_TEETH_FULL
        teeth = gear_poly(SECTOR_R, SECTOR_TEETH_FULL, c=tuple(P), phase=(a_m - 0.5 * pitch) % pitch)   # a tooth on the line of centres
        band = Polygon([tuple(P)] + [tuple(P + (SECTOR_R + 0.3) * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]))
                                     for a in np.linspace(a0, a1, 48)])
        sector = teeth.intersection(band).difference(Point(*P).buffer(SECTOR_R - 0.55, 128))
        g = unary_union([hub, arm, tipc, tail, web, sector]).difference(Point(*P).buffer(LEVER_HOLE_D / 2, 48))
        lw = Polygon([tuple(P + r * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]))
                      for r, a in ((1.1, a0 + 4), (SECTOR_R - 0.95, a0 + 4), (SECTOR_R - 0.95, a1 - 4), (1.1, a1 - 4))])
        return g.difference(lw)

    def pinion_poly(self):
        ph = (self.a_m() + 180.0) % (360.0 / self.pinion_teeth)      # a gap faces the lever on the line of centres
        bore = self.pipe_od if self.coax == "pipe" else self.arbor_d
        return gear_poly(self.pinion_r, self.pinion_teeth, c=tuple(self.M), hole=bore, phase=ph)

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
        return zrot(ext(self.snail_poly(), self.snail_z, self.snail_t), -360.0 * u)

    def lever(self, u):
        L = ext(self.lever_poly(), self.lever_z, self.lever_t)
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
            arb = cylz(self.pivot_d / 2, pz + 0.02, MOD_PLATE_T + 0.01, x, y).union(           # lower pivot in the plate jewel
                cylz(self.arbor_d / 2, MOD_PLATE_T + 0.02, COCK_Z - 0.02, x, y)).union(        # body, 0.02 end shake each end
                cylz(self.neck_d / 2, COCK_Z - 0.03, hz + HAND_T + 0.06, x, y))                 # neck through the cock jewel; hand seat
        elif self.jewels and self.coax == "arbor":
            arb = cylz(self.pivot_d / 2, pz + 0.02, MOD_PLATE_T + 0.01, x, y).union(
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
        pin = ext(self.pinion_poly(), self.lever_z, self.lever_t)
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
    return unary_union([Point(0, 0).buffer(SEC_APERTURE_D / 2, 96)] + [Point(*t.M).buffer(t.dial_hole / 2, 32) for t in TRAINS])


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
