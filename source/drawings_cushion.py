"""Dimensioned A3 drawing set for STYLE == "cushion" variants (CUSHION 35 / ETA 7001, ANGLE 40 / ETA 6497)."""
from shapely.geometry import Point
import os, math
import cadquery as cq
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from drawlib import *
import build_cushion as B
_MS = "M1.0" if SCREW_TAP_D < 0.85 else "M1.2"
DEEP_X = B._g.get("SCREW_TAP_DEPTHS", {})

pdf_path = os.path.join(B.OUT, f"{B.FILE_TAG}_drawings.pdf")
WIRE = B.LUG_STYLE == "wire"
CUSH_BEZEL = B.BEZEL_STYLE == "cushion"
CROWN_TXT = "at 3" if abs(CROWN_ANG) < 1 else f"at the {'top' if CROWN_ANG > 0 else 'bottom'}-right corner ({abs(CROWN_ANG):.0f}°)"
WALL_CROWN = cushion_r(CROWN_ANG) - BORE_D / 2
HAS_CLAMPS = bool(CLAMP_ANGS)
THREAD = B.CB_STYLE == "thread"
EARS = B.CB_STYLE == "ears"
PLUG = B.CB_STYLE == "plug"
SNAP = B.SNAP
SPACER = B.HOLDING == "spacer"
SECS = B.SECONDS
RETRO = B._g.get("DISPLAY") == "retro"
NS = 4 if RETRO else 3
print("building shapes…")
P = B.all_parts()
case, cb, ring, clamps = P["case"], P["caseback"], P["casing_ring"], P["clamps"]
gasket, crystal, cgasket, crown = P["caseback_gasket"], P["crystal"], P["crystal_gasket"], P["crown"]
mov, dial = P["movement"], P["dial"]
TOP = BEZEL_TOP_Z
THICK = max(TOP, CRYSTAL_Z + CRYSTAL_T) - CB_BOT_Z      # a domed crystal can stand above the bezel
f = lambda v: f"{v:+.2f}".replace("-", "−")
pdf = PdfPages(pdf_path)


def mesh_outline(obj, proj, tol=0.06):
    """Silhouette of obj projected with proj(v)->(u,w): union of tessellated triangles. Fast stand-in for HLR."""
    from shapely.geometry import Polygon as SP
    from shapely.ops import unary_union
    vals = obj.vals() if isinstance(obj, cq.Workplane) else [obj]
    tris = []
    for v in vals:
        verts, faces = v.tessellate(tol, 0.2)
        pts = [proj(p) for p in verts]
        for i, j, k in faces:
            t = SP([pts[i], pts[j], pts[k]])
            if t.area > 1e-6:
                tris.append(t)
    return unary_union(tris).buffer(0.002).buffer(-0.002)


def draw_geom(a, g, lw=0.5, color=INK, ls="-"):
    polys = [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]
    for p in polys:
        for r in [p.exterior] + list(p.interiors):
            xs, ys = zip(*r.coords)
            a.plot(xs, ys, color=color, lw=lw, ls=ls, solid_capstyle="round")


def circ(a, r, lw=0.4, ls="-", color=INK, cx=0.0, cy=0.0):
    t = [2 * math.pi * i / 240 for i in range(241)]
    a.plot([cx + r * math.cos(x) for x in t], [cy + r * math.sin(x) for x in t], color=color, lw=lw, ls=ls)


def turned(obj, deg):
    return obj.rotate((0, 0, 0), (0, 0, 1), deg)


# ================================================================== SHEET 1: general arrangement
print("sheet 1…")
S = 3.0 if CUSHION_A < 19 else 2.4
fig, ax = sheet("Case — general arrangement", f"1/{NS}", f"scale {S:g}:1")
a = view(fig, 15, 70, 160, 210, 0, 0, S)
draw_geom(a, mesh_outline(case.union(crown), lambda p: (p.x, p.y)))
for r in ((() if CUSH_BEZEL else (BEZEL_R,)) + (CRYSTAL_BORE_D / 2, OPEN_D / 2)):
    circ(a, r, lw=0.35)
if CUSH_BEZEL:
    draw_geom(a, B.cushion_poly(a=CUSHION_A - BEZEL_INSET), lw=0.35)
if not WIRE:
    for sy in (1, -1):
        for sx in (1, -1):
            x0 = LUG_W / 2 if sx > 0 else -(LUG_W / 2 + LUG_T)
            a.plot([x0, x0 + LUG_T], [sy * BAR_Y, sy * BAR_Y], color="#888", lw=0.25, ls=(0, (2, 1.5)))
a.plot([-20, 20], [0, 0], color="#c33", lw=0.25, ls="-.")
a.plot([0, 0], [-24, 24], color="#c33", lw=0.25, ls="-.")
a.plot([0, (B.CROWN_R0 + 1) * B.UX], [0, (B.CROWN_R0 + 1) * B.UY], color="#c33", lw=0.25, ls="-.")
LUG_OUT = (WIRE_X + WIRE_D / 2) if WIRE else (LUG_W / 2 + LUG_T)
dim(a, (-CUSHION_A, -12), (CUSHION_A, -12), -13.5, f"{2*CUSHION_A:.1f}")
dim(a, (-LUG_OUT, L2L / 2), (-LUG_OUT, -L2L / 2), -(CUSHION_A - LUG_OUT + 1.5), f"{L2L:.1f} lug to lug", axis="v")
SW = (2 * WIRE_X - WIRE_D) if WIRE else LUG_W
dim(a, (-SW / 2, L2L / 2), (SW / 2, L2L / 2), 1.2, f"{SW:.0f} strap")
if CUSH_BEZEL:
    dim(a, (-(CUSHION_A - BEZEL_INSET), 6), (CUSHION_A - BEZEL_INSET, 6), 0, f"bezel {2*(CUSHION_A-BEZEL_INSET):.1f} across flats", ext=False, fs=5.8)
else:
    dim(a, (-BEZEL_R, 6), (BEZEL_R, 6), 0, f"bezel Ø{2*BEZEL_R:.1f}", ext=False, fs=5.8)
dim(a, (-OPEN_D / 2, 2), (OPEN_D / 2, 2), 0, f"opening Ø{OPEN_D:.2f}", ext=False, fs=5.8)
cx_, cy_ = (B.CROWN_R0 + 1.0) * B.UX, (B.CROWN_R0 + 1.0) * B.UY
note(a, (cx_, cy_), (cx_ + 3, cy_ - 9), ("cone " if B._g.get("CROWN_STYLE") == "cone" else "") + f"crown {CROWN_TXT}, Ø{CROWN_D:.1f}\n{CROWN_GAP:.2f} off the case")
if WIRE:
    note(a, (WIRE_X, WIRE_BAR_Y), (WIRE_X + 7, WIRE_BAR_Y + 3), f"fixed wire lugs Ø{WIRE_D:.1f},\nbars at ±{WIRE_BAR_Y:.2f}")
else:
    note(a, (LUG_W / 2 + LUG_T, BAR_Y), (LUG_W / 2 + LUG_T + 6, BAR_Y + 2.5), f"bars ±{BAR_Y:.2f}\nØ{BAR_HOLE_D:.2f} drilled")
a.text(-CUSHION_A - 3.5, L2L / 2 + 3.5, (("movement turned 45°: 12 beside the crown, small seconds at 3" if SEC_OFF > 0 and B.SEC_ANG == 0 else "movement turned 45°: crown, 12 and small seconds on one diagonal" if SEC_OFF > 0 else "movement turned 45°: crown and 12 on one diagonal, central seconds" if SECS else "movement turned 45°: crown and 12 on one diagonal, two hands") if MOV_ROT
                                         else ("12 at the top, crown at 3: one fan for hours and minutes, hands pivoted near 6, seconds at the centre"
                                               if B.HOUR_RETRO.get("coax") else "12 at the top, crown at 3: hour fan above centre, minute fan below, seconds at the centre") if RETRO
                                         else "12 at the top, crown at 3, small seconds at 6"), fontsize=6)
for xx, yy in ((-(CUSHION_A + 1.5) * B.UX, -(CUSHION_A + 1.5) * B.UY), ((B.CROWN_R0 + CROWN_T + 1.5) * B.UX, (B.CROWN_R0 + CROWN_T + 1.5) * B.UY)):
    a.text(xx, yy, "A", fontsize=9, weight="bold", color="#c33", ha="center", va="center")
label(ax, 20, 280, "TOP VIEW")

a = view(fig, 180, 205, 220, 72, 0, -0.3, S)
draw_geom(a, mesh_outline(case.union(crown).union(cb), lambda p: (p.y, p.z)))
for sy in (1, -1):
    circ(a, (WIRE_D if WIRE else BAR_HOLE_D) / 2, lw=0.35, cx=sy * BAR_Y, cy=BAR_Z)
a.plot([-L2L / 2, L2L / 2], [MID_TOP_Z, MID_TOP_Z], color="#888", lw=0.2, ls=(0, (2, 1.5)))
dim(a, (-L2L / 2, CB_BOT_Z), (-L2L / 2, TOP), -2.5, f"{THICK:.2f}", axis="v")
dim(a, (L2L / 2, BAR_Z), (L2L / 2, CB_BOT_Z), 2.5, f"{BAR_Z-CB_BOT_Z:.2f}", axis="v", fs=5.8)
if WIRE:
    note(a, (BAR_Y, BAR_Z), (BAR_Y - 6, CB_BOT_Z - 2.5), f"fixed bar Ø{WIRE_D:.1f} at Z {f(BAR_Z)}: strap gap {WIRE_BAR_Y-WIRE_D/2-CUSHION_A:.2f}\n(pass-through or sewn strap; no spring bars)")
    note(a, (19.6, MID_TOP_Z + 0.6), (6, TOP + 2.2), f"stepped cushion bezel: {BEZEL_INSET:.1f} in, R{BEZEL_EDGE_R:.1f} top edge" if CUSH_BEZEL else "one polished slope from the case edge,\nthen a fine round step round the crystal")
else:
    _ry = B._g.get("LUG_ROOT_Y", 14.0)
    note(a, (BAR_Y, BAR_Z), (BAR_Y - 2.0, CB_BOT_Z - 2.6), f"tip R{LUG_TIP_R:.2f} concentric with the bar hole:\n{LUG_TIP_R-BAR_HOLE_D/2:.2f} steel all round")
    note(a, (_ry + 1.6, LUG_JOIN_Z), (_ry - 11.5, TOP + 2.3), f"lug top meets the side at Z {f(LUG_JOIN_Z)},\nbelow the R{TOP_EDGE_R:.1f} top edge")
label(ax, 185, 280, "SIDE VIEW (from the right)")

a = view(fig, 180, 70, 220, 128, 0, 0, S)
draw_geom(a, mesh_outline(case.union(crown), lambda p: (-p.x, p.y)))
from shapely import affinity as _aff
if THREAD:
    circ(a, CUSHION_A - 0.4, lw=0.25, color="#888")
elif EARS:
    draw_geom(a, _aff.scale(B.ear_shape(), -1, 1, origin=(0, 0)), lw=0.45)
elif PLUG:
    _foot = B.cushion_poly().buffer(-B.UNDERCUT, 128)
    draw_geom(a, _aff.scale(_foot, -1, 1, origin=(0, 0)), lw=0.45)
else:
    draw_geom(a, _aff.scale(B.caseback_poly(), -1, 1, origin=(0, 0)), lw=0.45)
for (x, y) in B.screw_pts():
    circ(a, SCREW_HEAD_D / 2, lw=0.35, cx=-x, cy=y); circ(a, SCREW_CLR_D / 2, lw=0.25, cx=-x, cy=y)
for r in (9.0, 8.4):
    circ(a, r, lw=0.2, color="#888")
for (x, y), ang in zip(B.screw_pts(), SCREW_ANGS):
    a.plot([0, -x], [0, y], color="#c33", lw=0.2, ls="-.")
from shapely.geometry import Point as _P
if EARS:
    _x, _y = B.screw_pts()[0]
    note(a, (-_x, _y), (CUSHION_A + 1.5, CUSHION_A + 3.5),
         f"4 × {_MS} into the lug roots at X ±{abs(_x):.2f}, Y ±{abs(_y):.2f}\n"
         f"tap {SCREW_TAP_D-0.0:.2f} has {math.hypot(_x,_y)-SCREW_TAP_D/2-BORE_D/2:.2f} to the bore, ~0.9 to each lug face")
    note(a, (-12.6, -9.5), (6, -CUSHION_A - 6.5), f"round caseback with four ears under the lug roots;\nears sit {B.EAR_POCKET:.2f} up in pockets in the lugs.\nNo screws in the case wall ({CUSHION_A-BORE_D/2:.2f} thick)")
elif THREAD:
    note(a, (-(CUSHION_A - 0.35) * 0.866, (CUSHION_A - 0.35) * 0.5), (CUSHION_A + 1.5, CUSHION_A + 3.5),
         f"screw-down caseback, thread M{B.THREAD_D:.1f} × {B._g.get('THREAD_PITCH', 0.5):.1f} (modelled),\n"
         f"{B._g.get('CB_NOTCHES', 6)} spanner notches; flange Ø{2*CUSHION_A:.1f} on a flat gasket")
    note(a, (-12.6, -9.5), (6, -CUSHION_A - 6.5), f"no caseback screws: the case wall is only\n{CUSHION_A-BORE_D/2:.2f} at the movement, {CUSHION_A-B.thread_radii()[1]:.2f} at the thread")
elif PLUG:
    if SNAP:
        note(a, (-13.9 * math.cos(math.radians(105)), 13.9 * math.sin(math.radians(105))), (CUSHION_A + 1.5, CUSHION_A + 3.5),
             f"snap back, no screws: 3 spring fingers on the lip\nat {', '.join(f'{x:.0f}°' for x in SNAP['angs'])}, each springs in {SNAP['grip']:.2f}")
        note(a, (CUSHION_A - 0.4, 0), (CUSHION_A + 3.0, -3.5), f"opening notch {SNAP['knife'][1]:.0f} × {SNAP['knife'][2]:.2f}\nfor a case knife")
        _pa, _pr = math.radians(SNAP["pin"][0]), SNAP["pin"][1]
        circ(a, SNAP["pin"][2] / 2, lw=0.3, ls=(0, (2, 1.5)), cx=-_pr * math.cos(_pa), cy=_pr * math.sin(_pa))
        note(a, (-_pr * math.cos(_pa), _pr * math.sin(_pa)), (CUSHION_A + 1.5, -CUSHION_A - 1.5), f"Ø{SNAP['pin'][2]:.2f} key pin (inside):\nthe back fits one way only")
    _m = 0 if SNAP else min(_foot.exterior.distance(_P(x, y)) - SCREW_HEAD_D / 2 for x, y in B.screw_pts())
    if not SNAP: note(a, (-B.screw_pts()[0][0], B.screw_pts()[0][1]), (CUSHION_A + 1.5, CUSHION_A + 3.5),
         f"{len(SCREW_ANGS)} × {_MS} at R{SCREW_R:.2f} through the flange into the case corners\n"
         f"heads ≥{_m:.2f} inside the flange edge, tap to bore {SCREW_R-SCREW_TAP_D/2-BORE_D/2:.2f}")
    note(a, (-12.6, -9.5), (6, -CUSHION_A - 6.5),
         f"{'snap-on' if SNAP else 'plug-in'} caseback: its flange is the bottom of the {'chamfered' if B.UNDERCUT_SHAPE == 'chamfer' else 'curved'}\nunderside (side pulled in {B.UNDERCUT:.1f} over the lowest {B.UNDERCUT_H:.2f});\n"
         f"collar into the Ø{B.LIP_BORE_D:.2f} bore with a {B.ORING_CS:.1f} O-ring")
else:
    _m = min(B.caseback_poly().exterior.distance(_P(x, y)) - SCREW_HEAD_D / 2 for x, y in B.screw_pts())
    note(a, (-B.screw_pts()[0][0], B.screw_pts()[0][1]), (CUSHION_A + 1.5, CUSHION_A + 3.5),
         f"{len(SCREW_ANGS)} × {_MS} at R{SCREW_R:.2f}, {', '.join(f'{x:.0f}°' for x in SCREW_ANGS)}\n"
         f"heads ≥{_m:.2f} inside the edge, wall to bore {SCREW_R-SCREW_TAP_D/2-BORE_D/2:.2f}")
    note(a, (-12.6, -9.5), (6, -CUSHION_A - 6.5), "cushion-shaped caseback,\nflush in a matching recess (0.05 clear)")
label(ax, 185, 200, "BACK VIEW (mirrored left to right)")
pdf.savefig(fig); plt.close(fig)

# ================================================================== SHEET 2: section through crown axis + lug
print("sheet 2…")
fig, ax = sheet("Sections & stack-up", f"2/{NS}", "scale 8:1 / 5:1")
S = 8.0
rot = -CROWN_ANG                                   # crown axis -> +X
a = view(fig, 15, 150, 270, 128, 0.0, -0.4, S)
cols = [(case, "#cfd3d6", "////"), (cb, "#cfd3d6", "\\\\\\\\"), (gasket, "#222", ""), (ring, "#c9a865", ""),
        (clamps, "#9aa0a6", ""), (mov, "#e6e2d3", ""), (dial, "#f1ead9", ""), (crystal, "#dbeefa", ""),
        (cgasket, "#222", ""), (crown, "#cfd3d6", "xx")]
for obj, fc, ht in [c for c in cols if c[0] is not None]:
    _, rings = section_xz(turned(obj, rot), 0.0); draw_section(a, rings, face=fc, hatch=ht, lw=0.3)
a.add_patch(plt.Rectangle((MOV_D / 2 - 1, STEM_Z - 0.45), B.CROWN_R0 + 0.8 - MOV_D / 2 + 1, 0.9, fc="#c9a865", ec=INK, lw=0.3, zorder=5))
a.set_xlim(-1.5, max(21.5, B.CROWN_R0 + CROWN_T + 1.0))
note(a, (RING_OD / 2 - 0.3, SHOULDER_Z - 0.2), (3.0, TOP + 1.2),
     f"movement rim bears on the case step at Z0; dial sits free in its pocket ({SHOULDER_Z - DIAL_T:.2f} below the shoulder)" if SPACER else
     f"casing ring bears on the case shoulder; dial sits free ({SHOULDER_Z - DIAL_T:.2f} below the shoulder)")
note(a, (cushion_r(CROWN_ANG) - 0.5, STEM_Z - 1.6), (cushion_r(CROWN_ANG) - 4, CB_BOT_Z - 1.4), f"wall along the crown axis {WALL_CROWN:.2f}")
note(a, (B.CROWN_R0 + 1.0, STEM_Z), (B.CROWN_R0 - 2, TOP + 1.0), f"stem axis Z {f(STEM_Z)}" + ("" if B._g.get("STEM_CONFIRMED") else " (VERIFY)") + f"\ntube bore Ø{TUBE_BORE_D:.2f}")
label(ax, 20, 280, "SECTION A–A through the crown axis (half)")

a = view(fig, 15, 30, 270, 112, 0.0, -0.6, 5.0)
xs = WIRE_X if WIRE else LUG_W / 2 + LUG_T / 2
for obj, fc, ht in ((case, "#cfd3d6", "////"), (cb, "#cfd3d6", "\\\\\\\\")):
    _, rings = section_yz(obj, xs); draw_section(a, rings, face=fc, hatch=ht, lw=0.3)
a.set_xlim(-1, max(24, BAR_Y + 3))
if WIRE:
    note(a, (BAR_Y, BAR_Z), (BAR_Y - 4, CB_BOT_Z - 1.2), f"wire arm Ø{WIRE_D:.1f} from Y {WIRE_ROOT_Y:.1f}, Z {f(WIRE_ROOT_Z)} to the bar at Y {WIRE_BAR_Y:.2f}, Z {f(WIRE_BAR_Z)}\n"
         f"strap gap past the cushion bulge {WIRE_BAR_Y-WIRE_D/2-CUSHION_A:.2f}; arms laser-welded, or machined integral")
else:
    dim(a, (BAR_Y, CB_BOT_Z), (BAR_Y + LUG_TIP_R, CB_BOT_Z), -1.2, f"R{LUG_TIP_R:.2f}", fs=5.6)
    dim(a, (CUSHION_A, -4.8), (BAR_Y, -4.8), 0, f"{BAR_Y-CUSHION_A:.2f}", ext=False, fs=5.6)
    note(a, (BAR_Y, BAR_Z), (BAR_Y + 0.6, TOP), f"bar Ø{BAR_HOLE_D:.2f} at Y {BAR_Y:.2f}, Z {f(BAR_Z)}\nstrap gap past the cushion bulge {BAR_Y-CUSHION_A-B._g.get('SPRING_BAR_D', 1.5)/2:.2f} (Ø{B._g.get('SPRING_BAR_D', 1.5):.2f} bars)")
label(ax, 20, 144, f"SECTION B–B through a lug (X = {xs:.2f})")

DOME = B._g.get("CRYSTAL_STYLE") == "dome"
levels = [*([(CRYSTAL_Z + CRYSTAL_T, "dome top (acrylic)"), (B.BEZEL_TOP_Z, "bezel top")] if DOME else
            [(TOP, "bezel top"), (CRYSTAL_Z + CRYSTAL_T, "crystal top")]), (MID_TOP_Z, "cushion top"),
          (CRYSTAL_Z, "crystal ledge (acrylic seat)" if DOME else "crystal underside"), (POST_TOP_Z, "hand posts top"), (SHOULDER_Z, "case shoulder"),
          *([(B.HAND_Z + getattr(B, "RETRO_HAND_T", HAND_T), "hands top"), (B.DIAL_Z + DIAL_T, "dial face"), (B.DIAL_Z, "dial underside"),
             (B.SEC_Z + B.SEC_DISC_T, "seconds disc top"), (B.COCK_Z, "hand-pipe bridge" if B.HOUR_RETRO.get("coax") else "hand-arbor cocks"),
             (B.MIN_RETRO["lever_z"], "minute lever plane"), (B.MIN_RETRO["snail_z"], "minute snail plane"),
             (B.HOUR_RETRO["lever_z"], "hour lever plane"), (B.HOUR_RETRO["snail_z"], "hour snail plane"),
             (B.MOD_PLATE_T, "module plate top")] if RETRO else [(DIAL_T, "dial face")]),
          (0, "Z0 movement dial face"), (STEM_Z, "stem axis"), (-MOV_H, "movement back"),
          *([(B.CLAMP_LEDGE_Z - CLAMP_T - 0.12, "clamp screw heads")] if HAS_CLAMPS else []),
          *([(B.THREAD_TOP_Z, "top of caseback thread"), (CB_IN_Z, "caseback floor = spacer bottom"),
             (CASE_BOT_Z, "case bottom (gasket)"), (CB_BOT_Z, "caseback bottom")] if THREAD else
            [(CB_IN_Z, "caseback floor = spacer bottom"), (CASE_BOT_Z, "case bottom (gasket)"),
             (CB_BOT_Z, "caseback bottom")] if EARS else
            [(B.RING_BOT_Z, "collar top = ring bottom"), (CB_IN_Z, "caseback floor (rotor gap)" if "ROTOR_GAP" in B._g else "caseback floor"),
             (B.PLUG_SPLIT_Z, "case bottom = flange top"), (CB_BOT_Z, "caseback bottom")] if PLUG else
            [(SEAT_Z, "recess floor (gasket)"), (CB_IN_Z, "caseback inner = ring bottom"), (CB_BOT_Z, "caseback / case bottom")])]
ax.text(298, 272, "\n".join(["STACK-UP (Z, mm)", ""] + [f"{t:<28}{f(z):>7}" for z, t in levels] +
                            ["", f"{'Total thickness':<28}{THICK:>7.2f}", "",
                             (f"Dome clears the seconds-hand tip by {B.dome_underside_z(B.SEC_LEN)-SEC_Z-HAND_T:.2f}." if DOME and SECS and not SEC_OFF > 0 else
                             f"Dome clears the minute-hand tip by {B.dome_underside_z(MIN_LEN)-MIN_Z-HAND_T:.2f}." if DOME and SEC_OFF > 0 else
                             f"Crystal clears the posts by {CRYSTAL_Z-POST_TOP_Z:.2f}." if (SEC_OFF > 0 or not SECS) else f"Crystal clears the seconds hand by {CRYSTAL_Z-SEC_Z-HAND_T:.2f}."),
                             f"A {(-MOV_H)-CB_IN_Z:.2f} spacer presses the movement up." if SPACER else
                             f"Caseback clears the movement back by {(-MOV_H)-CB_IN_Z:.2f}." if not HAS_CLAMPS else
                             f"Clamp heads clear the caseback by {(B.CLAMP_LEDGE_Z-CLAMP_T-0.12)-CB_IN_Z:.2f}." if B.CLAMP_LEDGE_Z <= -MOV_H else f"Rotor: nothing within {(-MOV_H)-CB_IN_Z:.2f} of the movement back.",
                             "Hand seat heights are estimates:",
                             "confirm with the hand supplier."]),
        fontsize=6.8, va="top", family="DejaVu Sans Mono")
pdf.savefig(fig); plt.close(fig)

# ================================================================== SHEET 3: ring, clamps, fits, verify
print("sheet 3…")
fig, ax = sheet("Casing ring, clamps, fits & checks" if HAS_CLAMPS else "Spacer, fits & checks" if SPACER else "Casing ring, fits & checks", f"3/{NS}", "scale 6:1")
if SPACER:
    # edge detail: how the movement is held and the caseback closes, section away from the crown
    a = view(fig, 15, 175, 190, 100, CUSHION_A - 2.6, (CB_BOT_Z + SHOULDER_Z) / 2 + 0.3, 13.0)
    for obj, fc, ht in ((case, "#cfd3d6", "////"), (cb, "#cfd3d6", "\\\\\\\\"), (gasket, "#222", ""), (ring, "#c9a865", ""),
                        (mov, "#e6e2d3", ""), (dial, "#f1ead9", "")):
        _, rings = section_xz(turned(obj, -CROWN_ANG + 180), 0.0); draw_section(a, rings, face=fc, hatch=ht, lw=0.3)
    a.set_xlim(CUSHION_A - 6.6, CUSHION_A + 1.2)
    note(a, (B.DIAL_POCKET_D / 2 + 0.12, 0.0), (CUSHION_A - 6.4, SHOULDER_Z + 0.9),
         f"movement rim on the case step at Z0: {MOV_D/2-B.DIAL_POCKET_D/2:.2f} band (bore Ø{BORE_D:.2f}, pocket Ø{B.DIAL_POCKET_D:.2f})")
    note(a, (MOV_D / 2 - 0.6, CB_IN_Z + 0.15), (CUSHION_A - 6.4, CB_BOT_Z - 0.55),
         f"spacer {(-MOV_H)-CB_IN_Z:.2f} thick, Ø{B.SPACER_ID:.1f} / Ø{MOV_D-0.1:.2f}: presses the movement up")
    if THREAD:
        note(a, (B.THREAD_D / 2, (B.THREAD_TOP_Z + CASE_BOT_Z) / 2), (CUSHION_A + 0.3, B.THREAD_TOP_Z + 0.9),
             f"thread M{B.THREAD_D:.1f} × {B._g.get('THREAD_PITCH', 0.5):.1f}, {B.THREAD_TOP_Z-CASE_BOT_Z:.2f} long\nwall {CUSHION_A-B.thread_radii()[1]:.2f}; collar {B.thread_radii()[2]-BORE_D/2:.2f} at the root")
    else:
        note(a, (CUSHION_A - 0.8, CASE_BOT_Z - GASKET_T / 2), (CUSHION_A + 0.3, B.CB_BOT_Z + 0.2 if False else CASE_BOT_Z + 1.2),
             f"snap back: lip {B.LIP_BORE_D/2-0.03-B.PLUG_IN_R:.2f} thick in a Ø{B.LIP_BORE_D:.2f} bore,\nwall outside it {CUSHION_A-B.LIP_BORE_D/2:.2f}; opening notch shown" if SNAP else f"caseback plate on a flat gasket ring;\ncentring boss Ø{BORE_D-0.06:.2f}; screws in the lugs")
    note(a, (CUSHION_A, -1.5), (CUSHION_A + 0.3, -0.6), f"wall {CUSHION_A-BORE_D/2:.2f} at the movement")
    label(ax, 20, 280, "EDGE DETAIL — half section, 13:1 (holding and caseback)")
    a = view(fig, 215, 175, 185, 100, 0, 0, 2.1)
    draw_geom(a, mesh_outline(turned(ring, -MOV_ROT), lambda p: (p.x, -p.y)), lw=0.4)
    circ(a, MOV_D / 2, lw=0.3, ls=(0, (3, 2)), color="#666")
    a.text(MOV_D / 2 + 2.5, -MOV_D / 2,
           f"Spacer from the back (brass or POM).\nIt sits on the caseback floor and bears on the\n{MOVEMENT}'s back rim, r {B.SPACER_ID/2:.1f} to {MOV_D/2-0.05:.2f}: VERIFY\nnothing on the movement back is proud there.\nNo ring, no clamps: the caseback presses the spacer.", fontsize=5.2)
    label(ax, 220, 280, "SPACER FROM THE BACK")
else:
  a = view(fig, 15, 175, 190, 100, (RING_ID + RING_OD) / 4, (CB_IN_Z + SHOULDER_Z) / 2, 14.0 if MOV_H < 3 else 13.0)
  r0 = turned(ring, -MOV_ROT + 90)             # section away from the stem slot and the clamps
  _, rings = section_xz(r0, 0.0); draw_section(a, rings, face="#c9a865", hatch="", lw=0.4)
  dim(a, (RING_ID / 2, -MOV_H), (RING_OD / 2, -MOV_H), -0.9, f"{(RING_OD-RING_ID)/2:.2f}", fs=5.6)
  _rc = (RING_ID + RING_OD) / 4
  note(a, (RING_ID / 2, -1.2), (_rc - 4.4, CB_IN_Z + 0.4), f"ID Ø{RING_ID:.2f} (movement Ø{MOV_D:.2f}, VERIFY)" if not B.MOV_FLAT else
       (f"bore follows the Ronda outline: {MOV_D:.2f} plate in a {B.MOV_REST:.2f} pocket, {B.MOV_FIT_D:.2f} body below (+0.05)"
        if B._g.get("MOV_OUTLINE") == "ronda" else
        f"bore Ø{B.MOV_FIT_D+0.05:.2f} above the step, Ø{MOV_D+0.05:.2f} below; flats {B.MOV_FLAT+0.05:.2f} apart"))
  note(a, (RING_OD / 2, -1.0), (_rc + 2.2, -2.0), f"OD Ø{RING_OD:.2f}\nin bore Ø{BORE_D:.2f}")
  note(a, (RING_DIAL_R, 0.0), (_rc - 4.0, SHOULDER_Z + 1.2), f"dial seat Ø{2*RING_DIAL_R:.2f}, dial Ø{DIAL_D:.2f} sits free")
  label(ax, 20, 280, "CASING RING — half section, 14:1 (brass or POM)")

  a = view(fig, 215, 175, 185, 100, 0, 0, 3.0 if RING_OD < 30 else 2.1)
  draw_geom(a, mesh_outline(turned(ring, -MOV_ROT), lambda p: (p.x, -p.y)), lw=0.4)
  if HAS_CLAMPS:
      circ(a, MOV_D / 2, lw=0.3, ls=(0, (3, 2)), color="#666")
      draw_geom(a, mesh_outline(turned(clamps, -MOV_ROT), lambda p: (p.x, -p.y)), lw=0.45)
      for ang in CLAMP_ANGS:
          rr = RING_OD / 2 + 1.8
          a.text(rr * math.cos(math.radians(ang)), -rr * math.sin(math.radians(ang)), f"{ang:.0f}°", fontsize=6, ha="center")
      a.text(RING_OD / 2 + 2.5, -RING_OD / 2, f"Back of movement, movement frame (stem → right).\nClamp screws M1.0 into the {MOVEMENT}\ncasing-clamp holes — VERIFY positions.", fontsize=5.2)
      label(ax, 220, 280, "CLAMPS ON THE RING (from the back)")
  else:
      draw_geom(a, mesh_outline(turned(mov, -MOV_ROT), lambda p: (p.x, -p.y)), lw=0.3, color="#666", ls=(0, (3, 2)))
      a.text(RING_OD / 2 + 2.5, -RING_OD / 2,
             f"Back of the ring, movement frame\n(stem → right). The bore follows\nthe {MOVEMENT}'s outline:\n" +
             (f"15.30 wide (R7.65 sides);\n{MOV_D:.2f} long at the dial-side plate,\n{B.MOV_FIT_D:.2f} below it: it cannot turn.\nThe plate sits on a ledge {B.MOV_REST:.2f}\nbelow the dial side; the movement\ngoes in from the dial side.\nNo clamps: the caseback\npresses the ring." if B._g.get("MOV_OUTLINE") == "ronda" else
              f"Ø{B.MOV_FIT_D:.2f} / Ø{MOV_D:.2f}, {B.MOV_FLAT:.2f} across the flats,\nso it cannot turn. Step {B.MOV_REST:.2f} below the dial side.\nNo clamps: the caseback presses the ring."),
             fontsize=5.2)
      label(ax, 220, 280, "CASING RING FROM THE BACK")

ax.text(20, 165, "\n".join([
    "FITS AND TOLERANCES (to confirm with the case maker)",
    (f"  Movement bore        Ø{BORE_D:.2f}  +0.02 / 0     movement Ø{MOV_D:.2f}; dial pocket Ø{B.DIAL_POCKET_D:.2f}" if SPACER else
     f"  Back bore            Ø{BORE_D:.2f}  +0.02 / 0     casing ring Ø{RING_OD:.2f}  0 / −0.02"),
    *([f"  Casing ring bore     Ø{RING_ID:.2f}  +0.03 / 0     movement Ø{MOV_D:.2f}; never under Ø{RING_ID:.2f}"] if not SPACER and not B.MOV_FLAT and B._g.get("RING_ID") else []),
    (f"  Crystal bore         Ø{CRYSTAL_BORE_D:.2f}  +0.01 / 0     domed acrylic Ø{B._g['CRYSTAL_DOME']['D']:.1f} snap-in, no gasket" if B._g.get("CRYSTAL_STYLE") == "dome" else
     f"  Crystal bore         Ø{CRYSTAL_BORE_D:.2f}  +0.01 / 0     stock sapphire Ø{CRYSTAL_D:.2f} × {CRYSTAL_T:.2f} + 0.20 gasket"),
    f"  Conical rehaut       Ø{OPEN_D:.2f} → Ø{REHAUT_D:.2f}, Z {f(SHOULDER_Z)} → {f(CRYSTAL_Z)}",
    f"  Crown tube bore      Ø{TUBE_BORE_D:.2f}  +0.01 / 0     press fit, tube Ø{TUBE_BORE_D+0.02:.2f} (supplier part)",
    (f"  Wire lugs            Ø{WIRE_D:.2f} round, fixed bar; laser-welded wire or machined integral" if WIRE else
     f"  Spring-bar holes     Ø{BAR_HOLE_D:.2f}  +0.03 / 0     drilled through both lugs, one setup"),
    *([f"  Caseback thread      M{B.THREAD_D:.1f} × {B._g.get('THREAD_PITCH', 0.5):.1f}, modelled, 0.04 clearance per side, {B.THREAD_TOP_Z-CASE_BOT_Z:.2f} long; flat gasket {GASKET_T:.2f}"] if THREAD else
      [f"  Caseback screws      {_MS} × 0.25, tap drill Ø{SCREW_TAP_D:.2f}, {B._g.get('SCREW_TAP_DEPTH', 1.3):.1f} deep, 4 places in the lug roots",
       f"  Ear pockets          {B.EAR_POCKET:.2f} deep in the lug undersides, outline +0.05; flat gasket {GASKET_T:.2f}"] if EARS else
      [f"  Caseback collar      Ø{B.LIP_BORE_D-0.06:.2f} -0.02 in the Ø{B.LIP_BORE_D:.2f} bore; O-ring {B.ORING_CS:.2f} section, groove {B.ORING_GROOVE_D:.2f} deep",
       f"  Snap                 ridges {SNAP['grip']:.2f} (radius) over the Ø{B.LIP_BORE_D:.2f} bore, groove {SNAP['groove']:.2f} deep at Z {f(SNAP['z'])}; leave 0.02 on and hand-fit" if SNAP else
       f"  Screw holes          {_MS} × 0.25, tap drill Ø{SCREW_TAP_D:.2f}, {B._g.get('SCREW_TAP_DEPTH', 1.0):.2f} deep from Z {f(B.PLUG_SPLIT_Z)}, {len(SCREW_ANGS) - len(DEEP_X)} places" + "".join(f"; {v:.2f} at the crown corner" for v in DEEP_X.values()),
       (f"  Underside            straight chamfer {B.UNDERCUT:.2f} in over the lowest {B.UNDERCUT_H:.2f}, sharp edges broken 0.05; flange and case cut as one" if B.UNDERCUT_SHAPE == "chamfer" else f"  Underside            side curves in {B.UNDERCUT:.2f} over the lowest {B.UNDERCUT_H:.2f} (quarter ellipse), flange and case cut as one")] if PLUG else
      [f"  Caseback recess      outline +0.05, floor Z {f(SEAT_Z)} ±0.01",
       f"  Screw holes          {_MS} × 0.25, tap drill Ø{SCREW_TAP_D:.2f}, {min(1.6, B._g.get('SCREW_TAP_DEPTH', 2.1)):.1f} deep, {len(SCREW_ANGS)} places"]),
    "  Edges                break 0.05 unless a radius is modelled",
    "",
    "FINISH",
    ("  Bezel, case and wire lugs polished all over. Caseback: circular brush with engraved rings." if WIRE else
     ("  Bezel slope, sides and lugs polished. Caseback: circular brush with engraved rings." if B._g.get("BEZEL_TO_EDGE") else
      "  Cushion top: radial brush. Bezel, sides, lugs: polished. Caseback: circular brush with engraved rings.")),
    "",
    "MATERIAL",
    ("  Case and caseback 316L (gold PVD or plating for the gold look), or 18k for a precious version."
     if WIRE else "  Case and caseback 316L.") + "",
    ("  Spacer brass (CuZn39Pb3) or POM." if SPACER else "  Casing ring brass (CuZn39Pb3) or POM.") + (" Clamps stainless." if HAS_CLAMPS else ""),
]), fontsize=6.8, va="top", family="DejaVu Sans Mono")
ax.text(225, 165, "\n".join([
    *(B._g.get("VERIFY_ITEMS") or [
    f"VERIFY ON A REAL {MOVEMENT} / {MOVEMENT.split()[0].split('/')[0].upper()} DATA SHEET BEFORE CUTTING METAL",
    f"  [ ] Mounting diameter {MOV_D:.2f}" + (" (sources also quote 23.7)" if abs(MOV_D - 23.3) < 0.5 else ""),
    f"  [ ] Stem axis {abs(STEM_Z):.2f} below the dial-side plate face",
    (f"  [ ] Small seconds {SEC_OFF:.2f} from centre" + (" (at 3 on the dial)" if B.SEC_ANG == 0 else " (opposite the crown)" if B.DIAL_ROT else " (below centre)")
     if SEC_OFF > 0 else "  [ ] Clamp positions and rim-step height (rotor must clear)"),
    f"  [ ] Hand holes {HAND_HOLE_H:.2f} / {HAND_HOLE_M:.2f} / {HAND_HOLE_S:.2f} and seat heights",
    "  [ ] Casing-clamp screw positions and thread",
    f"  [ ] Dial-foot positions (dial Ø{DIAL_D:.1f})",
    f"  [ ] Stem length for a {WALL_CROWN:.1f} mm wall + tube + crown gap"]),
    "",
    "THEN",
    "  1. SLA print the case, ring and caseback; fit movement, dial, hands, crown.",
    "  2. Update this drawing with the measured values.",
    "  3. Send STEP + this PDF to a watch case maker for a DFM review.",
]), fontsize=6.8, va="top", family="DejaVu Sans Mono")
pdf.savefig(fig); plt.close(fig)

if RETRO:
    import numpy as np
    import retro as R
    from shapely import affinity as _aff2
    fig, ax = sheet("Retrograde module", f"4/{NS}", "scale 7:1")
    a = view(fig, 15, 40, 255, 235, 0.0, 0.0, 7.0)
    circ(a, R.MOD_PLATE_D / 2, lw=0.5)
    circ(a, MOV_D / 2, lw=0.25, ls=(0, (3, 2)), color="#888")
    for (x, y) in R.MOD_DIAL_FEET:
        circ(a, DIAL_FOOT_D / 2 + 0.03, lw=0.3, cx=x, cy=y)
    for (x, y) in DIAL_FEET:
        circ(a, DIAL_FOOT_D / 2, lw=0.3, cx=x, cy=y, color="#888")
    circ(a, R.SEC_DISC_R, lw=0.3, ls=(0, (1, 1.5)), color="#555")
    for t, col in ((R.HOUR, "#1c5f8a"), (R.MIN, INK)):
        draw_geom(a, t.snail_poly(), lw=0.6, color=col)
        if t.has_click():
            draw_geom(a, Point(0, 0).buffer(t.click_r, 96).difference(t.beak(0.005)), lw=0.4, color="#9a6a10")
        lev = t.lever_poly()
        draw_geom(a, lev, lw=0.6, color=col)
        draw_geom(a, _aff2.rotate(lev, t.lever_rot(1), origin=tuple(t.P)), lw=0.3, color="#888", ls=(0, (3, 2)))
        path = [t.tip(u) for u in np.linspace(0, 1, 40)]
        a.plot([p[0] for p in path], [p[1] for p in path], color="#c33", lw=0.6)
        draw_geom(a, t.pinion_poly(), lw=0.5, color=col)
        draw_geom(a, t.spring_poly(0), lw=0.5, color="#1c2e6e")
        hp_ = t.hs_path(0)
        a.plot([p[0] for p in hp_], [p[1] for p in hp_], color="#7a3fa0", lw=0.35)
        if t.is_wire():
            wp = t.wire_path(1)
            a.plot([p[0] for p in wp], [p[1] for p in wp], color="#1c2e6e", lw=0.3, ls=(0, (3, 2)))
        for u in (0, 1):
            hp = _aff2.rotate(t.hand_poly(), t.hand_angle(u) - 90.0, origin=(0, 0))
            draw_geom(a, _aff2.translate(hp, *t.M), lw=0.3, color="#aaa", ls=(0, (3, 2)))
        if t.cock_foot is not None:
            draw_geom(a, t.cock_poly(), lw=0.3, color="#4a7", ls=(0, (2, 1)))
        if t.jewels:                                                     # jewels at the hand arbor (plate and/or cock)
            a.add_patch(plt.Circle(tuple(t.M), t.cock_jewel_od() / 2 if t.coax == "pipe" else t.jewel_od / 2, fill=False, lw=0.6, color="#b0123c"))
    H_, M_ = R.HOUR, R.MIN
    if H_.coax:
        note(a, tuple(M_.P), (6.6, -2.4), f"minute lever, below its snail: pin reaches up;\nturns {M_.swing:.0f}° anticlockwise over the hour")
        note(a, tuple(H_.P), (-13.2, 9.6), f"hour lever, above the minute snail: its pin reaches down\npast the minute snail's edge to the larger hour snail; {H_.swing:.0f}° over 12 h")
        note(a, tuple(M_.tip(0.5)), (6.6, 2.6), f"pins Ø{2*M_.tip_r:.2f} (red: their paths)\nminute r {np.linalg.norm(M_.tip(0)):.2f} → {np.linalg.norm(M_.tip(1)):.2f}, hour r {np.linalg.norm(H_.tip(0)):.2f} → {np.linalg.norm(H_.tip(1)):.2f}")
        note(a, tuple(M_.M), (-13.2, -9.4), f"one pivot: minute arbor ({M_.pinion_teeth} T pinion, low) inside the hour pipe\n({H_.pinion_teeth} T pinion, higher). 90° of hand from {M_.swing:.0f}° of lever, m {R.GEAR_MODULE:.2f}")
        _A = M_.wire_axis()[0]; _Lw = float(np.linalg.norm(M_.wire_contact(0.5) - _A))
        note(a, tuple(_A), (6.6, -11.4), f"return springs: music wire Ø{M_.wire_d:.2f}, {_Lw:.1f} free, clamped in a\nscrewed block, pressing a pin on the lever tail (dashed: bent at the end)")
        note(a, tuple(H_.cock_foot), (-13.2, -12.8), "one bridge carries the hour pipe in a jewel;\nthe minute arbor's foot runs in a plate jewel (red)" if H_.jewels else "one bridge carries the hour pipe")
        note(a, (0.0, 1.4), (6.6, 7.0), "two snails on the centre: hour snail on the hour pipe\n(Z %.2f), minute snail on the cannon pinion (Z %.2f)" % (H_.snail_z, M_.snail_z))
        a.text(-13.0, -15.6, "Module from the dial side (12 up, crown right). Hour train blue, minute train black. Levers at the start solid,\n"
               "at the end dashed; hands at both ends dashed. Plate Ø%.2f × %.2f, feet in the 9039's dial-foot holes (grey)." % (R.MOD_PLATE_D, R.MOD_PLATE_T), fontsize=5.6)
    else:
        note(a, tuple(M_.P), (6.6, -3.0), f"minute lever on a shoulder screw: turns {M_.swing:.0f}° clockwise\nover the hour; pin rides the minute snail")
        note(a, tuple(H_.P), (-13.2, 5.8), f"hour lever: turns {H_.swing:.0f}° anticlockwise over 12 h;\npin rides the hour snail (below the minute snail)")
        note(a, tuple(M_.tip(0.5)), (6.6, 1.4), f"pins Ø{2*M_.tip_r:.2f} (red: their paths)\nminute r {np.linalg.norm(M_.tip(0)):.2f} → {np.linalg.norm(M_.tip(1)):.2f}, hour r {np.linalg.norm(H_.tip(0)):.2f} → {np.linalg.norm(H_.tip(1)):.2f}")
        note(a, tuple(M_.M + np.array([0.0, -0.7])), (-13.2, -9.0), f"minute pinion {M_.pinion_teeth} T, m {R.GEAR_MODULE:.2f}; sector r {M_.sector_r:.2f};\ncentres {np.linalg.norm(M_.P-M_.M):.2f}; lever {M_.feeler_l:.1f} long; 120°, 2° a minute")
        note(a, tuple(H_.M + np.array([0.0, 0.7])), (-13.2, 9.6), f"hour pinion {H_.pinion_teeth} T, sector r {H_.sector_r:.2f}, lever {H_.feeler_l:.1f} long;\nhand sweeps 120°, 10° an hour, flies back at 12")
        if M_.is_wire():
            _A = M_.wire_axis()[0]; _Lw = float(np.linalg.norm(M_.wire_contact(0.5) - _A))
            note(a, tuple(_A), (6.6, -11.0), f"return springs: music wire Ø{M_.wire_d:.2f}, {_Lw:.1f} free, clamped in a\nscrewed block, pressing a pin on the lever tail (dashed: bent at the end)")
        else:
            note(a, tuple(M_.spring_stud), (6.6, -11.0), "blade return springs on the lever tails:\nwound as the hands advance, they fly them back")
        note(a, tuple(M_.cock_foot), (-13.2, -12.4), "cocks carry the arbors' top jewels; plate jewels under them (red)" if M_.jewels else "cocks carry the top pivots of the hand arbors")
        note(a, (0.0, -1.6), (6.6, 7.2), "two snails on the centre: hour snail on the hour pipe\n(Z %.2f), minute snail on the cannon pinion (Z %.2f)" % (H_.snail_z, M_.snail_z))
        a.text(-13.0, -13.9, "Module from the dial side (12 up, crown right). Hour train blue, minute train black. Levers at the start solid,\n"
               "at the end dashed; hands at both ends dashed. Plate Ø%.2f × %.2f, feet in the 9039's dial-foot holes (grey)." % (R.MOD_PLATE_D, R.MOD_PLATE_T), fontsize=5.6)
    label(ax, 20, 280, "RETROGRADE MODULE — plan, 7:1")
    c2 = fig.add_axes([290 / 420, 185 / 297, 115 / 420, 70 / 297])
    uu = np.linspace(0, 1, 121)
    c2.plot(uu * 60, [np.linalg.norm(M_.tip(u)) - M_.tip_r for u in uu], color=INK, lw=0.8, label="minute snail")
    c2.plot(uu * 60, [np.linalg.norm(H_.tip(u)) - H_.tip_r for u in uu], color="#1c5f8a", lw=0.8, label="hour snail")
    c2.set_xlabel("minutes (hour snail: × 12)", fontsize=6); c2.set_ylabel("snail radius at the pin (mm)", fontsize=6); c2.tick_params(labelsize=5.5)
    c2.legend(fontsize=5.5, frameon=False, loc="upper left")
    c2.set_title("Snail rise over the period: the hands move evenly", fontsize=6.5)
    ax.text(290, 170, "\n".join([
        "PARTS (module), per train x 2",
        "  module plate      brass, Ø%.2f × %.2f, 2 feet" % (R.MOD_PLATE_D, R.MOD_PLATE_T),
        "  snail             spring steel, hardened, tempered, polished",
        "  snail collar      steel, pressed on the movement's pipe; one",
        "                    notch for the snail's finger. Slips only when",
        "                    set back past 0 (%.0f min / %.0f h gf.mm)" % (M_.click_torque()[1], H_.click_torque()[1]),
        ("  lever             steel, sector r %.2f / %.2f, pin Ø%.2f" % (M_.sector_r, H_.sector_r, 2 * M_.tip_r)) if H_.coax else
        ("  lever             steel, sector r %.2f / %.2f, pin Ø%.2f" % (M_.sector_r, H_.sector_r, 2 * M_.tip_r)),
        "  lever length      %.1f minute / %.1f hour (pivot to pin)" % (M_.feeler_l, H_.feeler_l),
        *(["  minute arbor      steel Ø%.2f / %.2f, pinion %d T" % (M_.arbor_d, M_.arbor_top_d, M_.pinion_teeth),
           "  hour pipe         steel Ø%.2f, pinion %d T" % (H_.pipe_od, H_.pinion_teeth)] if H_.coax else
          [("  hand arbor        steel Ø%.2f, pivot Ø%.2f, neck Ø%.2f" % (M_.arbor_d, M_.pivot_d, M_.neck_d)) if M_.jewels else
           ("  hand arbor        steel Ø%.2f, pinion %d T" % (R.ARBOR_D, R.PINION_TEETH))]),
        *((["  jewels            ruby Ø%.2f × %.2f: plate (minute arbor)," % (M_.jewel_od, M_.jewel_h),
            "                    bridge Ø%.2f round the hour pipe" % H_.cock_jewel_od()] if H_.coax else
           ["  jewels            ruby Ø%.2f, 2 per arbor (plate, cock)" % M_.jewel_od]) if M_.jewels else []),
        ("  return spring     music wire Ø%.2f in a block" % M_.wire_d) if M_.is_wire() else "  return spring     blued spring-steel blade",
        "  take-up spring    hairspring strip %.2f × %.2f, %.0f turns," % (R.HS_T, R.HS_H, M_.hs_turns),
        "                    %.0f long, outer r %.2f, wound %.0f° (purple)" % (M_.hs_length(), R.HS_R, R.HS_PRE),
        "  hands             aluminium, %.2f thick" % R.HAND_T,
        "  bridge            brass, rhodium, on a pillar" if H_.coax else "  cock              brass, rhodium, on a pillar",
        "  shoulder screw    for the lever",
        "  seconds disc      on the 9039 seconds arbor",
        "",
        "Z LEVELS",
        "  plate 0-%.2f  hour snail %.2f  hour lever %.2f" % (R.MOD_PLATE_T, H_.snail_z, H_.lever_z),
        "  minute snail %.2f  minute lever %.2f  %s %.2f" % (M_.snail_z, M_.lever_z, "bridge" if H_.coax else "cocks", R.COCK_Z),
        "  seconds disc %.2f  dial %.2f  hands %.2f" % (R.SEC_Z, R.DIAL_Z, H_.hand_z) + (" / %.2f" % M_.hand_z if H_.coax else ""),
        "",
        "PROVE FIRST: print the module at 5:1 and turn the",
        "pipes by hand.",
        "",
        "TEETH  cycloidal, module %.2f, BS 978 style: epicycloid" % R.GEAR_MODULE,
        "  flanks on the levers; pinion leaves %.2f m wide, round" % R.LEAF_K,
        "  tops and bases (no inside corner under R0.03).",
        "  Silver steel, hardened and tempered, not brass. Play",
        "  about 3° at the hand, held to one side by the",
        "  take-up springs.",
    ]), fontsize=6.2, va="top", family="DejaVu Sans Mono")
    pdf.savefig(fig); plt.close(fig)
pdf.close()
print("wrote", pdf_path)
