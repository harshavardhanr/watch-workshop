"""Dimensioned drawing set (A3 PDF) generated from the same models."""
import os, math
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon as MPoly
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib
import build as B
from params import *
import dial_art, hand_art

OUT = B.OUT
A3 = (420 / 25.4, 297 / 25.4)
INK = "#111"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7})


# ------------------------------------------------------------------ geometry helpers
def edges_to_lines(compound, n=40):
    if compound is None or compound.IsNull():
        return []
    BRepLib.BuildCurves3d_s(compound)
    lines = []
    for e in cq.Shape.cast(compound).Edges():
        L = e.Length()
        k = max(2, min(n, int(L * 6) + 2))
        if e.geomType() == "LINE":
            k = 2
        pts = [e.positionAt(t) for t in np.linspace(0, 1, k)]
        lines.append(np.array([(p.x, p.y) for p in pts]))
    return lines


def hlr(obj, view_dir, x_dir):
    shape = obj.val() if isinstance(obj, cq.Workplane) else obj
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*view_dir), gp_Dir(*x_dir))))
    algo.Update(); algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    vis = edges_to_lines(h.VCompound()) + edges_to_lines(h.OutLineVCompound()) + edges_to_lines(h.Rg1LineVCompound())
    hid = edges_to_lines(h.HCompound()) + edges_to_lines(h.OutLineHCompound())
    return vis, hid


def chain_edges(w, proj):
    """Ordered polyline for a wire: each edge sampled, flipped when needed to follow on."""
    segs = []
    for e in w.Edges():
        k = 2 if e.geomType() == "LINE" else 24
        segs.append([proj(p) for p in (e.positionAt(t) for t in np.linspace(0, 1, k))])
    if not segs:
        return np.zeros((0, 2))
    pts = list(segs[0])
    rest = segs[1:]
    if rest:
        d = lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
        s0 = segs[0]
        # orient the first segment so that it leads into one of the others
        best_end = min(min(d(s0[-1], r[0]), d(s0[-1], r[-1])) for r in rest)
        best_start = min(min(d(s0[0], r[0]), d(s0[0], r[-1])) for r in rest)
        if best_start < best_end:
            pts = pts[::-1]
    while rest:
        end = pts[-1]
        i, flip = min(((i, f) for i in range(len(rest)) for f in (False, True)),
                      key=lambda t: (lambda s: (s[0] - end[0]) ** 2 + (s[1] - end[1]) ** 2)(rest[t[0]][-1] if t[1] else rest[t[0]][0]))
        s = rest.pop(i)
        pts += (s[::-1] if flip else s)[1:]
    return np.array(pts)


def section_xz(obj, y=0.0):
    """Cross-section faces of obj on the plane Y=y, returned as lists of (x,z) rings."""
    shape = obj.val() if isinstance(obj, cq.Workplane) else obj
    if isinstance(obj, cq.Workplane) and len(obj.vals()) > 1:
        shape = cq.Compound.makeCompound(obj.vals())
    plane = cq.Face.makePlane(200, 200, basePnt=(0, y, 0), dir=(0, 1, 0))
    sec = shape.intersect(plane)
    rings = []
    for f in sec.Faces():
        for w in [f.outerWire()] + f.innerWires():
            rings.append(chain_edges(w, lambda p: (p.x, p.z)))
    return sec, rings


# ------------------------------------------------------------------ sheet helpers
def sheet(title, number, scale_note):
    fig = plt.figure(figsize=A3)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.axis("off")
    ax.add_patch(plt.Rectangle((10, 10), 400, 277, fill=False, lw=0.8, color=INK))
    # title block
    tb = [(300, 10, 110, 30)]
    ax.add_patch(plt.Rectangle((290, 10), 120, 34, fill=False, lw=0.6, color=INK))
    ax.text(293, 36, TITLE, fontsize=12, weight="bold")
    ax.text(293, 29, title, fontsize=9)
    ax.text(293, 22, f"Sheet {number}   ·   {scale_note}   ·   units mm", fontsize=7)
    ax.text(293, 16, "Third-angle projection · general tol. ±0.05 unless noted", fontsize=6.5)
    ax.text(293, 12.5, f"{META['rev']} · {META['date']} · Harsha Vardhan", fontsize=6.5, color="#555")
    return fig, ax


def view(fig, x, y, w, h, cx, cy, scale):
    """Axes placed at paper mm (x,y,w,h); data units mm at given scale, centred on (cx,cy)."""
    a = fig.add_axes([x / 420, y / 297, w / 420, h / 297])
    a.set_xlim(cx - w / 2 / scale, cx + w / 2 / scale)
    a.set_ylim(cy - h / 2 / scale, cy + h / 2 / scale)
    a.set_aspect("equal"); a.axis("off")
    return a


def draw_lines(a, vis, hid=None, lw=0.5):
    for l in vis:
        a.plot(l[:, 0], l[:, 1], color=INK, lw=lw, solid_capstyle="round")
    for l in hid or []:
        a.plot(l[:, 0], l[:, 1], color="#888", lw=0.3, ls=(0, (2, 1.5)))


def draw_section(a, rings, face="#d9d9d9", hatch="////", lw=0.6, ec=INK):
    for r in rings:
        a.add_patch(MPoly(r, closed=True, fc=face, ec=ec, lw=lw, hatch=hatch))


def dim(a, p1, p2, off, text=None, fs=6.5, axis="h", ext=True):
    """Linear dimension between p1,p2 offset perpendicular by off (data units)."""
    (x1, y1), (x2, y2) = p1, p2
    if axis == "h":
        yy = max(y1, y2) + off if off > 0 else min(y1, y2) + off
        q1, q2 = (x1, yy), (x2, yy)
        val = abs(x2 - x1)
        if ext:
            a.plot([x1, x1], [y1, yy + 0.6 * np.sign(off)], color=INK, lw=0.25)
            a.plot([x2, x2], [y2, yy + 0.6 * np.sign(off)], color=INK, lw=0.25)
        tx, ty, rot = (x1 + x2) / 2, yy + 0.25, 0
        va = "bottom"
    else:
        xx = max(x1, x2) + off if off > 0 else min(x1, x2) + off
        q1, q2 = (xx, y1), (xx, y2)
        val = abs(y2 - y1)
        if ext:
            a.plot([x1, xx + 0.6 * np.sign(off)], [y1, y1], color=INK, lw=0.25)
            a.plot([x2, xx + 0.6 * np.sign(off)], [y2, y2], color=INK, lw=0.25)
        tx, ty, rot = xx - 0.25, (y1 + y2) / 2, 90
        va = "bottom"
    a.annotate("", q1, q2, arrowprops=dict(arrowstyle="<|-|>", lw=0.35, color=INK, mutation_scale=4,
                                           shrinkA=0, shrinkB=0))
    a.text(tx, ty, text or f"{val:.2f}", fontsize=fs, ha="center", va=va, rotation=rot,
           bbox=dict(fc="white", ec="none", pad=0.2))


def note(a, xy, txy, text, fs=6.3):
    a.annotate(text, xy, txy, fontsize=fs, arrowprops=dict(arrowstyle="-", lw=0.3, color=INK),
               bbox=dict(fc="white", ec="none", pad=0.3), va="center")


def label(ax, x, y, text, fs=8.5):
    ax.text(x, y, text, fontsize=fs, weight="bold")


# ------------------------------------------------------------------ build shapes
print("building shapes…")
case = B.make_case(); cb = B.make_caseback(); ring = B.make_movement_ring()
crystal = B.make_crystal(); gasket = B.make_crystal_gasket(); crown = B.make_crown()
mov, posts, spacer = B.make_movement(); dial = B.make_dial(); oring = B.make_oring()
hands = B.make_hands()

pdf_path = os.path.join(OUT, "FIELD38_drawings.pdf")
pdf = PdfPages(pdf_path)

# ================================================================== SHEET 1: case GA
fig, ax = sheet("Case — general arrangement", "1/5", "scale 3:1")
S = 3.0
print("sheet 1…")
# top view
a = view(fig, 15, 110, 175, 175, 0, 0, S)
vis, _ = hlr(case, (0, 0, 1), (1, 0, 0))
draw_lines(a, vis)
a.plot([-25, 25], [0, 0], color="#c33", lw=0.25, ls="-.")
a.plot([0, 0], [-25, 25], color="#c33", lw=0.25, ls="-.")
dim(a, (-CASE_D / 2, 0), (CASE_D / 2, 0), -27.5, f"Ø{CASE_D:.1f}")
dim(a, (-LUG_W / 2, L2L / 2), (LUG_W / 2, L2L / 2), 1.6, f"{LUG_W:.1f} lug width")
dim(a, (-(LUG_W / 2 + LUG_T), -L2L / 2), (LUG_W / 2 + LUG_T, -L2L / 2), -1.6)
dim(a, (-LUG_W / 2 - LUG_T, -L2L / 2), (-LUG_W / 2 - LUG_T, L2L / 2), -10.5, f"{L2L:.1f} L2L", axis="v")
dim(a, (0, 0), (0, BAR_Y), 4.0, f"{BAR_Y:.2f} bar", axis="v")
note(a, (-CRYSTAL_BORE_D / 2 * 0.707, CRYSTAL_BORE_D / 2 * 0.707), (-27, 21), f"crystal bore Ø{CRYSTAL_BORE_D:.2f}")
note(a, (DIAL_OPEN_D / 2 * 0.6, -DIAL_OPEN_D / 2 * 0.8), (9, -27), f"dial opening Ø{DIAL_OPEN_D:.2f}")
label(ax, 20, 280, "TOP VIEW")
for xx in (-26, 26):
    a.text(xx, 0.8, "A", fontsize=9, weight="bold", color="#c33", ha="center")
    a.annotate("", (xx, -2.5), (xx, 0), arrowprops=dict(arrowstyle="-|>", color="#c33", lw=0.6))

# side view from 6 o'clock (looking +Y) -> shows crown on right
a = view(fig, 200, 205, 200, 75, 0, -1, S)
vis, hid = hlr(case.union(crown), (0, -1, 0), (1, 0, 0))
draw_lines(a, vis)
dim(a, (-CASE_D / 2, CB_BOT_Z), (-CASE_D / 2, BEZEL_TOP_Z), -3, f"{BEZEL_TOP_Z-CB_BOT_Z:.2f}", axis="v")
dim(a, (CASE_D / 2 + CROWN_GAP, STEM_Z), (CASE_D / 2 + CROWN_GAP + CROWN_T, STEM_Z), CROWN_D / 2 + 1.5, f"crown {CROWN_T:.1f}")
dim(a, (CASE_D / 2 + CROWN_GAP + CROWN_T, STEM_Z - CROWN_D / 2), (CASE_D / 2 + CROWN_GAP + CROWN_T, STEM_Z + CROWN_D / 2), 2.5, f"Ø{CROWN_D:.1f}", axis="v")
label(ax, 205, 280, "SIDE VIEW (from 6 o'clock)")
a = view(fig, 200, 130, 200, 75, 0, -1, S)
vis, hid = hlr(case.union(crown), (1, 0, 0), (0, 1, 0))
draw_lines(a, vis)
dim(a, (-L2L / 2, CASE_BOT_Z + 1.6), (L2L / 2, CASE_BOT_Z + 1.6), -(1.6 + 3.2), f"{L2L:.1f}")
note(a, (BAR_Y, BAR_Z), (27, 3.5), f"spring-bar hole Ø{BAR_HOLE_D:.2f} thru,\n{abs(BAR_Z):.2f} below Z0")
label(ax, 205, 205, "SIDE VIEW (from 3 o'clock, crown toward viewer)")

# section A-A through crown axis (XZ plane)
a = view(fig, 200, 50, 200, 80, 0, -1, S)
sec, rings = section_xz(case, 0.0)
draw_section(a, rings)
vis, _ = hlr(case.cut(cq.Workplane("XY").box(80, 80, 40).translate((0, -40, 0))), (0, -1, 0), (1, 0, 0))
draw_lines(a, vis, lw=0.25)
r = lambda d: d / 2
dim(a, (-r(MOV_BORE_D), CB_STEP_Z + 0.75), (r(MOV_BORE_D), CB_STEP_Z + 0.75), 0, f"Ø{MOV_BORE_D:.2f} movement bore (H7)", ext=False)
dim(a, (-r(CB_BORE_D), CASE_BOT_Z), (r(CB_BORE_D), CASE_BOT_Z), -2.2, f"Ø{CB_BORE_D:.2f} caseback bore")
dim(a, (-r(CRYSTAL_BORE_D), BEZEL_TOP_Z), (r(CRYSTAL_BORE_D), BEZEL_TOP_Z), 2.6, f"Ø{CRYSTAL_BORE_D:.2f} crystal bore")
dim(a, (-r(DIAL_OPEN_D), DIAL_T), (r(DIAL_OPEN_D), DIAL_T), (BEZEL_TOP_Z - DIAL_T) + 5.6, f"Ø{DIAL_OPEN_D:.2f} dial opening")
dim(a, (r(CASE_D), CASE_BOT_Z), (r(CASE_D), STEM_Z), 3.2, f"{STEM_Z-CASE_BOT_Z:.2f}", axis="v")
dim(a, (-r(MOV_BORE_D), DIAL_T), (-r(MOV_BORE_D), CRYSTAL_Z), -6.5, f"{CRYSTAL_Z-DIAL_T:.2f}", axis="v")
dim(a, (-r(MOV_BORE_D), CASE_BOT_Z), (-r(MOV_BORE_D), DIAL_T), -9.5, f"{DIAL_T-CASE_BOT_Z:.2f} dial seat", axis="v")
dim(a, (-r(CB_BORE_D), CASE_BOT_Z), (-r(CB_BORE_D), CB_STEP_Z), -12.0, f"{CB_STEP_Z-CASE_BOT_Z:.2f}", axis="v")
note(a, (r(CASE_D) - 2, STEM_Z), (24, 6.5), f"crown tube bore Ø{TUBE_BORE_D:.2f}\naxis {abs(STEM_Z)+DIAL_T:.2f} below dial seat")
label(ax, 205, 128, "SECTION A–A (through crown axis)")

ax.text(20, 95, "\n".join([
    "NOTES",
    TXT["datum"],
    TXT["stem"],
    "3. Movement bore and caseback bore concentric within 0.02. Crystal bore Ra ≤ 0.4.",
    "4. Prototype (SLA resin): open movement bore to Ø29.55, ream crown tube bore, tap M1.0 by hand.",
    "5. Production: 316L, CNC turned + milled lugs. Bezel top + flanks brushed, chamfers polished.",
    "6. Spring-bar holes drilled through Ø1.10, deburr both sides.",
    "7. Break all sharp edges 0.05–0.1 unless chamfer shown.",
]), fontsize=7, va="top", family="DejaVu Sans")
pdf.savefig(fig); plt.close(fig)

# ================================================================== SHEET 2: assembly section + stack-up
print("sheet 2…")
fig, ax = sheet("Assembly section & vertical stack-up", "2/5", "scale 9:1")
S = 9.0
a = view(fig, 15, 60, 265, 210, 11.7, -1.0, S)
colors = [(case, "#cfd3d6", "////"), (cb, "#cfd3d6", "\\\\\\\\"), (ring, "#555", ""),
          *([(spacer, "#9aa0a6", "....")] if spacer is not None else []),
          (mov, "#e6e2d3", ""), (dial, "#2a2d28", ""),
          (crystal, "#dbeefa", ""), (gasket, "#222", ""), (oring, "#222", ""), (crown, "#cfd3d6", "xx"),
          (posts, "#c9a865", "")]
for obj, fc, ht in colors:
    _, rings = section_xz(obj, 0.0)
    draw_section(a, rings, face=fc, hatch=ht, lw=0.35)
for k, (h, l) in hands.items():
    _, rings = section_xz(h, 0.0)
    draw_section(a, rings, face="#d96a2e" if k == "seconds" else "#eee", hatch="", lw=0.3)
a.add_patch(plt.Rectangle((MOV_D / 2 - 1, STEM_Z - 0.45), CASE_D / 2 + CROWN_GAP + 2.5 - MOV_D / 2, 0.9, fc="#c9a865", ec=INK, lw=0.3, zorder=5))
X = 23.0
f = lambda v: f"{v:+.2f}".replace("-", "−")
TOP = CRYSTAL_Z + CRYSTAL_T
levels = [(TOP, f"crystal top / bezel top {f(TOP)}"), (CRYSTAL_Z, f"crystal underside {f(CRYSTAL_Z)}"),
          (SEC_Z + HAND_T, f"seconds hand ≈ {f(SEC_Z + HAND_T)}"), (DIAL_T, f"dial face / rehaut seat {f(DIAL_T)}"),
          (0, "Z0 movement dial face"), (STEM_Z, f"stem axis {f(STEM_Z)}"), 
          (CB_SPIGOT_TOP, f"spigot top {f(CB_SPIGOT_TOP)}"),
          *([(-SPACER_H, f"spacer bottom (VERIFY) {f(-SPACER_H)}")] if SPACER_H else []), (-MOV_H, f"movement back {f(-MOV_H)}"),
          (CB_FLOOR_Z, f"caseback floor {f(CB_FLOOR_Z)}"), (CASE_BOT_Z, f"caseback seat (recess) {f(CASE_BOT_Z)}"), (CB_BOT_Z, f"case / caseback flush {f(CB_BOT_Z)}")]
for z, t in levels:
    a.plot([-3, 23.6], [z, z], color="#2a6fdb", lw=0.2, ls=(0, (4, 2)))
ly = 99
for z, t in sorted(levels, key=lambda v: -v[0]):
    ly = min(z, ly - 0.42)
    a.text(23.8, ly, t, fontsize=6.4, va="center", color="#1a4fa0")
note(a, (5, (CRYSTAL_Z + SEC_Z + HAND_T) / 2), (2, 3.4), f"{CRYSTAL_Z-SEC_Z-HAND_T:.2f} hand clearance")
note(a, (10.5, (CB_FLOOR_Z - MOV_H) / 2 - 0.0), (4, -8.2), f"{-MOV_H-CB_FLOOR_Z:.2f} rotor clearance")
note(a, (13.95, 0.4), (8.5, 1.5), "dial clamped on 0.30 rim")
note(a, (14.35, CB_SPIGOT_TOP / 2), (6.5, -2.2), TXT["ring_note"])
note(a, (15.27, (CASE_BOT_Z + CB_SPIGOT_TOP) / 2), (17.5, CB_BOT_Z - 1.6), f"O-ring {ORING_CS:.1f} CS, ID ≈ 29.5")
label(ax, 20, 280, "SECTION THROUGH CROWN AXIS — half view (12 o'clock side removed)")
ax.text(330, 200, "\n".join([
    "STACK-UP (Z, mm)",
    "",
    f"Case & caseback (flush) {f(CB_BOT_Z)}",
    f"Caseback seat (recess)  {f(CASE_BOT_Z)}",
    f"Caseback floor          {f(CB_FLOOR_Z)}",
    f"Movement back           {f(-MOV_H)}",
    f"Spigot top              {f(CB_SPIGOT_TOP)}",
    f"Stem axis               {f(STEM_Z)}",
    "Z0 dial-side face        0.00",
    f"Dial face / seat        {f(DIAL_T)}",
    f"Hand posts top          {f(POST_TOP_Z)}",
    f"Seconds hand top       ≈{f(SEC_Z + HAND_T)}",
    f"Crystal underside       {f(CRYSTAL_Z)}",
    f"Crystal / bezel top     {f(TOP)}",
    "",
    f"Total thickness         {TOP - CB_BOT_Z:.2f}",
    "",
    *TXT["hand_height"],
    "check the first build with a",
    "depth gauge before ordering",
    "sapphire.",
]), fontsize=7.2, va="top", family="DejaVu Sans Mono")
pdf.savefig(fig); plt.close(fig)

# ================================================================== SHEET 3: caseback, ring, crown detail
print("sheet 3…")
fig, ax = sheet("Caseback, movement ring, crown & tube", "3/5", "scale 3:1 / 14:1 / 6:1")
a = view(fig, 15, 120, 170, 160, 0, 0, 3.0)
vis, hid = hlr(cb, (0, 0, -1), (1, 0, 0))
draw_lines(a, vis)
for (x, y) in B.screw_points():
    a.plot([x], [-y], "+", color="#c33", ms=4, mew=0.4)
a.add_patch(plt.Circle((0, 0), SCREW_R, fill=False, ls="-.", lw=0.25, color="#c33"))
dim(a, (-CB_OD / 2, 0), (CB_OD / 2, 0), -21, f"Ø{CB_OD:.1f}")
note(a, (SCREW_R * math.sin(math.radians(SCREW_ANG)), -SCREW_R * math.cos(math.radians(SCREW_ANG))), (14, -24),
     f"4× Ø{SCREW_CLR_D:.2f} thru, cbore Ø{SCREW_HEAD_D:.2f}×{SCREW_CB_DEPTH:.2f}\non PCD Ø{2*SCREW_R:.1f}, ±{SCREW_ANG:.0f}° from 12–6")
label(ax, 20, 280, "CASEBACK — outside view")

a = view(fig, 195, 150, 205, 128, 14.6, -2.6, 14.0)
_, rings = section_xz(cb, 0.0); draw_section(a, rings, face="#cfd3d6", lw=0.4)
_, rings = section_xz(ring, 0.0); draw_section(a, rings, face="#666", hatch="", lw=0.4)
_, rings = section_xz(oring, 0.0); draw_section(a, rings, face="#222", hatch="", lw=0.3)
dim(a, (CB_OD / 2, CB_BOT_Z), (CB_OD / 2, CASE_BOT_Z), 0.4, f"{CASE_BOT_Z-CB_BOT_Z:.2f}", axis="v")
dim(a, (CB_SPIGOT_OD / 2, CASE_BOT_Z), (CB_SPIGOT_OD / 2, CB_SPIGOT_TOP), 1.2, f"{CB_SPIGOT_TOP-CASE_BOT_Z:.2f}", axis="v")
dim(a, (11.0, CB_BOT_Z), (11.0, CB_FLOOR_Z), 0, f"{CB_FLOOR_Z-CB_BOT_Z:.2f}", axis="v")
dim(a, (CB_SPIGOT_ID / 2, CB_BOT_Z), (CB_SPIGOT_OD / 2, CB_BOT_Z), -0.6, f"spigot wall {(CB_SPIGOT_OD-CB_SPIGOT_ID)/2:.2f}")
a.text(9.6, 1.6, "\n".join([f"Spigot Ø{CB_SPIGOT_OD:.2f} g6 / bore Ø{CB_SPIGOT_ID:.2f}",
    f"Flange Ø{CB_OD:.2f}, flush in Ø{CB_OD+0.1:.2f} recess", f"O-ring groove root Ø{ORING_ROOT_D:.2f} × {ORING_W:.2f} wide",
    *TXT["ring_detail"]]), fontsize=6.4, va="top")
label(ax, 200, 280, "CASEBACK + MOVEMENT RING — half section 14:1")

a = view(fig, 195, 50, 205, 90, 21.0, STEM_Z, 6.0)
_, rings = section_xz(case, 0.0); draw_section(a, rings, face="#cfd3d6", lw=0.4)
_, rings = section_xz(crown, 0.0); draw_section(a, rings, face="#b9bec2", hatch="xx", lw=0.4)
a.add_patch(plt.Rectangle((MOV_D / 2 - 1, STEM_Z - 0.45), CASE_D / 2 + CROWN_GAP + 2.5 - MOV_D / 2, 0.9, fc="#c9a865", ec=INK, lw=0.3, zorder=5))
dim(a, (MOV_BORE_D / 2, STEM_Z - TUBE_BORE_D / 2), (MOV_BORE_D / 2, STEM_Z + TUBE_BORE_D / 2), -0.6, f"Ø{TUBE_BORE_D:.2f}", axis="v")
dim(a, (CASE_D / 2, STEM_Z + CROWN_D / 2), (CASE_D / 2 + CROWN_GAP, STEM_Z + CROWN_D / 2), 0.6, f"{CROWN_GAP:.2f}")
label(ax, 200, 142, "CROWN / TUBE DETAIL 6:1 (crown is a bought part — shown for reference)")

ax.text(20, 108, "\n".join([
    "BOUGHT PARTS — match the model to what arrives",
    TXT["crown"],
    "  Re-measure the tube OD and update TUBE_BORE_D before machining.",
    f"• Caseback O-ring: {ORING_CS:.1f} mm cross-section, ID ≈ 29.5 mm (NBR or FKM). 4× M1.0 × 3 screws, A2/A4.",
    f"• Crystal: flat sapphire Ø{CRYSTAL_D:.1f} × {CRYSTAL_T:.1f}, inner AR, with I-type glass gasket 0.30 wall.",
    TXT["ring_bom"],
    "",
    "Screw-down caseback alternative for the CNC case: M33 × 0.5 thread on the spigot, 4-notch",
    "or flat-face key, flat gasket under the flange. Swap only the caseback and the recess.",
]), fontsize=7, va="top")
pdf.savefig(fig); plt.close(fig)

# ================================================================== SHEET 4: dial
print("sheet 4…")
fig, ax = sheet("Dial artwork & dimensions", "4/5", "scale 6:1")
g = dial_art.geometry()
a = view(fig, 15, 30, 250, 250, 0, 0, 6.0)
from shapely.geometry import Point
def fill(a, geom, fc, ec="none", lw=0):
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    for p in polys:
        if p.geom_type != "Polygon": continue
        from matplotlib.path import Path
        verts, codes = [], []
        for ringc in [p.exterior] + list(p.interiors):
            c = list(ringc.coords); verts += c
            codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        from matplotlib.patches import PathPatch
        a.add_patch(PathPatch(Path(verts, codes), fc=fc, ec=ec, lw=lw))
base = Point(0, 0).buffer(DIAL_D / 2, 256).difference(dial_art.window_shape(0)).difference(Point(0, 0).buffer(DIAL_HOLE_D / 2, 64))
fill(a, base, "#1c1e1b")
fill(a, g["primary"], "#ebe4cf"); fill(a, g["secondary"], "#a9a497")
a.add_patch(plt.Circle((0, 0), DIAL_OPEN_D / 2, fill=False, ls=(0, (3, 2)), lw=0.4, color="#2a8cff"))
dim(a, (-DIAL_D / 2, 0), (DIAL_D / 2, 0), -15.6, f"Ø{DIAL_D:.2f} dial  ×  {DIAL_T:.2f} thick")
dim(a, (-DIAL_OPEN_D / 2, 0), (DIAL_OPEN_D / 2, 0), 15.3, f"Ø{DIAL_OPEN_D:.2f} visible (rehaut)")
if HAS_DATE:
    dim(a, (WIN_CX - WIN_W / 2, WIN_H / 2), (WIN_CX + WIN_W / 2, WIN_H / 2), 1.2, f"{WIN_W:.2f}")
    dim(a, (WIN_CX + WIN_W / 2, -WIN_H / 2), (WIN_CX + WIN_W / 2, WIN_H / 2), 1.0, f"{WIN_H:.2f}", axis="v")
label(ax, 20, 280, "DIAL — black/cream colourway (blue dashed = visible edge)")
ax.text(278, 270, "\n".join([
    "DIAL SPEC",
    "",
    f"Blank: Ø{DIAL_D:.2f} × {DIAL_T:.2f} brass, centre hole Ø{DIAL_HOLE_D:.2f}",
    *TXT["dial_feet"],
    "",
    "Print layers (1:1 SVG, outlined text):",
    "  layer 1 primary — numerals, track, frame",
    "  layer 2 secondary — 24 h ring, legend",
    "Numerals: Fira Sans SemiBold, cap 2.30",
    "24 h ring: Fira Sans Medium, cap 0.95",
    "",
    "Finish options",
    "  matte black #1C1E1B / cream print",
    "  olive #3E4433 / cream + tan",
    "  khaki #CBB88F / black + rust",
    "Lume: BGW9 or C3 on 5-min markers",
    "  and hands (optional numerals).",
    "",
    "Placeholder wordmark 'FIELD 38' at 12 —",
    "replace with your own mark.",
]), fontsize=7.2, va="top")
pdf.savefig(fig); plt.close(fig)

# ================================================================== SHEET 5: hands
print("sheet 5…")
fig, ax = sheet("Hands — profiles & fitting", "5/5", "scale 8:1")
x0 = [-9, 0, 9]
a = view(fig, 15, 40, 270, 240, 0, 2.0, 8.0)
for (name, xo) in zip(("hour", "minute", "seconds"), x0):
    plate, holes, hd = hand_art.hand_geom(name)
    from shapely import affinity
    p = affinity.translate(plate, xo, 0)
    fill(a, p, "#e8e8e6", ec=INK, lw=0.4)
    for h in holes:
        fill(a, affinity.translate(h, xo, 0), "#d8efb8", ec="#3a7d0a", lw=0.3)
    a.add_patch(plt.Circle((xo, 0), hd / 2, fc="white", ec="#00f", lw=0.4))
    L = {"hour": HOUR_LEN, "minute": MIN_LEN, "seconds": SEC_LEN}[name]
    dim(a, (xo + 1.6, 0), (xo + 1.6, L), 0.6, f"{L:.2f}", axis="v")
    a.text(xo, -2.2 if name != "seconds" else -SEC_TAIL - 1.2, f"{name.upper()}\nhole Ø{hd:.2f}",
           ha="center", va="top", fontsize=7, weight="bold")
dim(a, (x0[2] - 1.6, -SEC_TAIL), (x0[2] - 1.6, 0), -0.4, f"{SEC_TAIL:.2f}", axis="v")
label(ax, 20, 280, "HAND PROFILES (green = lume channels)")
ax.text(292, 270, "\n".join([
    "HAND SPEC",
    "",
    TXT["hand_holes"],
    f"  hour {HAND_HOLE_H:.2f} · minute {HAND_HOLE_M:.2f} · seconds {HAND_HOLE_S:.2f}",
    f"Plate thickness {HAND_T:.2f}, brass or steel",
    *TXT["hand_fit"],
    "",
    "Lengths vs dial:",
    f"  hour {HOUR_LEN:.2f} → ends just inside numerals",
    f"  minute {MIN_LEN:.2f} → onto the minute track",
    f"  seconds {SEC_LEN:.2f} → to the outer track line",
    "",
    "Finish: white or polished with C3/BGW9",
    "  lume; seconds in orange #D9622B.",
    "",
    "Making them:",
    "  prototype — closest NH-fit set off the",
    "  shelf (pencil/syringe style), or SLA-print",
    "  plates and glue onto donor collets.",
    "  production — send hands_profiles.dxf to",
    "  a custom hand maker (photo-etched plate,",
    "  pressed collet). Typical MOQ 100–300 sets.",
]), fontsize=7.2, va="top")
pdf.savefig(fig); plt.close(fig)
pdf.close()
print("wrote", pdf_path)
