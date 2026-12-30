"""Two-page machining drawing (case, caseback) drawn from the exported STEP files, for sending to a CNC shop."""
import os, math
import drawlib
from drawlib import *
import build_cushion as B

out = B.OUT
pdf_path = os.path.join(out, f"{B.FILE_TAG}_machining_drawing.pdf")
case = cq.importers.importStep(os.path.join(out, "case.step"))
cb = cq.importers.importStep(os.path.join(out, "caseback.step"))
pdf = PdfPages(pdf_path)
RED = "#c33"
_e2l = drawlib.edges_to_lines
def _smooth(c, n=400):          # fine curves, without the seam lines where a closed surface starts and ends
    if c is None or c.IsNull(): return []
    drawlib.BRepLib.BuildCurves3d_s(c)
    es = [e for e in cq.Shape.cast(c).Edges() if e.Length() > 1e-3]      # hidden-line removal can leave zero-length edges
    if not es: return []
    return [l for l in _e2l(cq.Compound.makeCompound(es).wrapped, n) if not (len(l) and (abs(l[:, 1]).max() < 0.02 or abs(l[:, 0]).max() < 0.02))]
drawlib.edges_to_lines = _smooth
R_TAP = SCREW_R
_W = B._g.get("ORING_W", B.ORING_CS + 0.08); _LIP = B.RING_BOT_Z - (B.oring_groove_z() + _W / 2)
MS = "M1.0" if SCREW_TAP_D < 0.85 else "M1.2"
D_CROWN = B._g.get("SCREW_TAP_DEPTHS", {}).get(45.0, SCREW_TAP_DEPTH)      # the crown corner can only take a short hole
bb = case.val().BoundingBox(); cbb = cb.val().BoundingBox()
FL = B.PLUG_SPLIT_Z if hasattr(B, "PLUG_SPLIT_Z") else B._g["PLUG_SPLIT_Z"]
TOP = bb.zmax


def page(title, n, part, scale, rest):
    fig = plt.figure(figsize=A3)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.axis("off")
    ax.add_patch(plt.Rectangle((10, 10), 400, 277, fill=False, lw=0.8, color=INK))
    ax.add_patch(plt.Rectangle((270, 10), 140, 46, fill=False, lw=0.6, color=INK))
    ax.text(273, 48, f"{META['name']}: {title}", fontsize=12, weight="bold")
    rows = [("Part file", part), ("Material", "Stainless steel 316L"), ("Quantity", "1"),
            ("Finish", f"Outside brushed, Ra 1.6; {rest} as machined"),
            ("General tolerance", "±0.05 mm unless marked"),
            ("Sheet", f"{n}/2 · {scale} · mm · {META['rev']} · {META['date']}")]
    for i, (k, v) in enumerate(rows):
        ax.text(273, 42 - i * 5.4, k, fontsize=6.6, color="#555"); ax.text(302, 42 - i * 5.4, v, fontsize=6.6)
    return fig, ax


def head(ax, x, y, t, sub=None):
    ax.text(x, y, t, fontsize=8.5, weight="bold")
    if sub: ax.text(x, y - 4.5, sub, fontsize=6.2, color="#555")


def center(a, r, ang=0):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for u, v in ((c, s), (-s, c)):
        a.plot([-r * u, r * u], [-r * v, r * v], color=RED, lw=0.25, ls="-.")


def leader(a, p, q, t, ha="left", fs=6.4, weight="normal"):
    a.annotate(t, xy=p, xytext=q, fontsize=fs, ha=ha, va="center", weight=weight, annotation_clip=False,
               arrowprops=dict(arrowstyle="-|>,head_length=0.25,head_width=0.09", lw=0.35, color=INK, shrinkA=1, shrinkB=0))


def table(ax, x, y, title, rows, w=(46, 34)):
    ax.text(x, y, title, fontsize=8.5, weight="bold")
    for i, r in enumerate(rows):
        yy = y - 6.5 - i * 5.6
        ax.plot([x, x + 130], [yy - 1.8, yy - 1.8], color="#bbb", lw=0.3)
        ax.text(x, yy, r[0], fontsize=6.6, weight="bold" if r[3:] else "normal")
        ax.text(x + w[0], yy, r[1], fontsize=6.6, weight="bold" if r[3:] else "normal")
        ax.text(x + w[0] + w[1], yy, r[2], fontsize=6.6)


# ---------------------------------------------------------------- page 1: case
fig, ax = page("CASE", 1, "case.step", "scales as marked", "bores and threads")
S = 2.5
head(ax, 18, 278, "FRONT (crystal side)", "2.5:1")
a = view(fig, 15, 148, 125, 124, 0, 0, S)
draw_lines(a, hlr(case, (0, 0, 1), (1, 0, 0))[0], lw=0.45); center(a, 23)
u = math.sqrt(0.5)
a.plot([-23 * u, 24 * u], [-23 * u, 24 * u], color=RED, lw=0.3, ls="-.")
a.text(25 * u, 25 * u, "A", color=RED, weight="bold", fontsize=8, ha="center", va="center"); a.text(-24.3 * u, -24.3 * u, "A", color=RED, weight="bold", fontsize=8, ha="center", va="center")
dim(a, (-18, 0), (18, 0), -23.0, "36.00")
dim(a, (-11.4, L2L / 2), (-11.4, -L2L / 2), -9.2, f"{L2L:.2f}", axis="v")
dim(a, (-LUG_W / 2, L2L / 2), (LUG_W / 2, L2L / 2), 0.8, f"{LUG_W:.2f}")
if B.LUG_SOFT and B.LUG_SOFT.get("R_in"): leader(a, (-LUG_W / 2 + 0.25, -18.0), (-3.9, -20.6), f"R{B.LUG_SOFT['R_in']:.2f} inner corner,\n4 places", ha="center")
if B.LUG_SOFT: leader(a, (12.1, -17.1), (18.7, -20.4), f"R{B.LUG_SOFT['R']:.2f} case side\nto lug, 4 places")
head(ax, 148, 278, "BACK (caseback side)", "2.5:1")
a = view(fig, 143, 148, 125, 124, 0, 0, S)
draw_lines(a, hlr(case, (0, 0, -1), (-1, 0, 0))[0], lw=0.45); center(a, 23); center(a, 19.5, 45)
leader(a, (R_TAP * u, R_TAP * u), (15.5, 22.6), f"3 × {MS} × 0.25\n(Ø{SCREW_TAP_D:.2f} drilled)\n{SCREW_TAP_DEPTH:.2f} deep")
leader(a, (-R_TAP * u, R_TAP * u), (-19.6, 20.6), f"crown corner: 1 × {MS}\n{D_CROWN:.2f} deep MAX", ha="center")
dim(a, (-R_TAP * u, -R_TAP * u), (R_TAP * u, -R_TAP * u), -11.3, f"{2*R_TAP*u:.2f}")
dim(a, (R_TAP * u, R_TAP * u), (R_TAP * u, -R_TAP * u), 7.6, f"{2*R_TAP*u:.2f}", axis="v")
head(ax, 280, 278, "SIDE (from the right)", "2.5:1")
a = view(fig, 277, 222, 130, 48, 0, -0.8, S)
# hidden-line removal leaves out the chamfer's lower edge and lets blind holes show through it: draw the true outline instead
_zb = FL + (1.75 - (FL - CB_BOT_Z)) - 0.2
draw_lines(a, [l for l in hlr(case, (1, 0, 0), (0, 1, 0))[0] if not (l[:, 1].max() < _zb + 0.15 and abs(l[:, 0]).max() < 16.5 and np.ptp(l[:, 1]) > 0.3)], lw=0.45)
import trimesh, shapely
_m = trimesh.load(os.path.join(out, "case.stl")); _t = _m.triangles[:, :, 1:]
_p, _q = _t[:, 1] - _t[:, 0], _t[:, 2] - _t[:, 0]; _t = _t[abs(_p[:, 0] * _q[:, 1] - _p[:, 1] * _q[:, 0]) > 1e-7]
_o = shapely.union_all(shapely.polygons(_t)).buffer(0.004).buffer(-0.004)
for _r in (_o.geoms if hasattr(_o, "geoms") else [_o]):
    if _r.area > 1: a.plot(*np.array(_r.exterior.coords).T, color=INK, lw=0.45)
dim(a, (-BAR_Y, B.BAR_Z), (BAR_Y, B.BAR_Z), -4.6, f"{2*BAR_Y:.2f}")
leader(a, (BAR_Y - .3, B.BAR_Z + .4), (15.5, 5.6), f"Ø{BAR_HOLE_D:.2f} +0.03 / 0\nthrough both lugs, 4 places", ha="center")
dim(a, (-21.9, bb.zmin), (-17, TOP), -2.4, f"{bb.zlen:.2f}", axis="v")

SA = 5.0
head(ax, 18, 134, "SECTION A–A (corner to corner, through the crown hole)", "5:1")
a = view(fig, 15, 54, 252, 74, 1.5, -0.9, SA)
rc = case.rotate((0, 0, 0), (0, 0, 1), -45)
draw_section(a, section_xz(rc)[1], face="#e4e4e4", hatch="/////", lw=0.55)
a.plot([0, 0], [-6.6, 5.2], color=RED, lw=0.25, ls="-."); a.plot([13, 25], [STEM_Z, STEM_Z], color=RED, lw=0.25, ls="-.")
dim(a, (-CRYSTAL_BORE_D / 2, TOP), (CRYSTAL_BORE_D / 2, TOP), 1.7, f"Ø{CRYSTAL_BORE_D:.2f} +0.01 / 0")
dim(a, (-OPEN_D / 2, SHOULDER_Z), (OPEN_D / 2, SHOULDER_Z), 0, f"Ø{OPEN_D:.2f}", ext=False)
dim(a, (-BORE_D / 2, FL), (BORE_D / 2, FL), -1.7, f"Ø{BORE_D:.2f} +0.02 / 0")
dim(a, (-20.2, FL), (-15.2, TOP), -2.6, f"{TOP-FL:.2f}", axis="v")
dim(a, (BORE_D / 2 - 3.3, FL), (BORE_D / 2 - 3.3, SHOULDER_Z), 0, f"{SHOULDER_Z-FL:.2f}", axis="v", ext=False)
a.plot([BORE_D / 2 - 4, BORE_D / 2], [FL, FL], color=INK, lw=0.25)
dim(a, (-CRYSTAL_BORE_D / 2 + 3.1, CRYSTAL_Z), (-CRYSTAL_BORE_D / 2 + 3.1, TOP), 0, f"{TOP-CRYSTAL_Z:.2f}", axis="v", ext=False)
a.plot([-CRYSTAL_BORE_D / 2, -CRYSTAL_BORE_D / 2 + 3.8], [TOP, TOP], color=INK, lw=0.25); a.plot([-OPEN_D / 2, -CRYSTAL_BORE_D / 2 + 3.8], [CRYSTAL_Z, CRYSTAL_Z], color=INK, lw=0.25)
leader(a, (19.6, STEM_Z + TUBE_BORE_D / 2), (20.3, 4.3), f"Ø{TUBE_BORE_D:.2f} +0.01 / 0\nthrough, at 45°", ha="center")
dim(a, (R_TAP + 1.5, FL), (20.9, STEM_Z), 2.3, f"{STEM_Z-FL:.2f}", axis="v")
leader(a, (R_TAP, FL + 0.1), (20.0, -7.0), f"{MS} × 0.25, Ø{SCREW_TAP_D:.2f} drill\n{D_CROWN:.2f} deep MAX (crown corner)", ha="center")
leader(a, (-R_TAP, FL + 0.1), (-20.0, -7.0), f"{MS} × 0.25, Ø{SCREW_TAP_D:.2f} drill\n{SCREW_TAP_DEPTH:.2f} deep (other 3)", ha="center")

SB = 8.0
head(ax, 280, 215, "SECTION AT THE FLATS (one side)", "8:1")
a = view(fig, 277, 141, 130, 70, 15.4, -0.3, SB)
draw_section(a, section_xz(case)[1], face="#e4e4e4", hatch="/////", lw=0.55); a.set_xlim(12.2, 24)
dim(a, (OPEN_D / 2, CRYSTAL_Z), (CRYSTAL_BORE_D / 2, CRYSTAL_Z), 1.4, f"{(CRYSTAL_BORE_D-OPEN_D)/2:.2f}")
dim(a, (18, 0.8), (15.9, TOP), 1.7, f"{TOP-0.8:.2f}", axis="v")
zc = FL + (1.75 - (FL - CB_BOT_Z))
dim(a, (16.6, FL), (18, zc), 2.9, f"{zc-FL:.2f}", axis="v")
leader(a, (17.95, zc - .1), (19.3, -1.6), "R0.5 above and below\nthe upright band", ha="left")
leader(a, (BORE_D / 2, SHOULDER_Z), (13.4, -2.0), "inside corner\nR0.10 max", ha="center")

table(ax, 270, 135, "CRITICAL DIMENSIONS", [
    ("Crystal bore", f"Ø{CRYSTAL_BORE_D:.2f}  +0.01 / 0", "acrylic crystal presses in", 1),
    ("Back bore", f"Ø{BORE_D:.2f}  +0.02 / 0", "takes the caseback collar", 1),
    ("Crown tube hole", f"Ø{TUBE_BORE_D:.2f}  +0.01 / 0", "2.50 tube presses in", 1),
    ("Spring bar holes", f"Ø{BAR_HOLE_D:.2f}  +0.03 / 0", "4 places, in line", 1),
    ("Screw holes, 3 corners", f"3 × {MS} × 0.25", f"{SCREW_TAP_DEPTH:.2f} deep, blind", 1),
    ("Screw hole, crown corner", f"1 × {MS} × 0.25", f"{D_CROWN:.2f} deep MAX, blind", 1)])
ax.text(270, 92, "NOTES", fontsize=8.5, weight="bold")
ax.text(270, 88.5, f"1. The screw holes in the 3D file are drill size (Ø{SCREW_TAP_D:.2f}). They need tapping.\n"
        f"2. Crown corner: {D_CROWN:.2f} includes the drill point. The crown tube hole is just above.\n"
        f"3. If {MS} cannot be tapped, ask before machining.\n"
        "4. Brush the outside only. Do not brush or polish the bores or ledge.\n"
        "5. Inside corners in the crystal and back bores: R0.10 max.\n"
        "6. Break sharp edges 0.05 max. Remove all burrs.\n"
        "7. The 3D file sets every shape and size not shown here.", fontsize=6.6, va="top", linespacing=1.55)
pdf.savefig(fig); plt.close(fig)

# ---------------------------------------------------------------- page 2: caseback
fig, ax = page("CASEBACK", 2, "caseback.step", "scales as marked", "inside and collar")
S = 3.0
for x0, t, vd, xd in ((18, "OUTSIDE", (0, 0, -1), (-1, 0, 0)), (152, "INSIDE", (0, 0, 1), (1, 0, 0))):
    head(ax, x0, 278, t, "3:1")
    a = view(fig, x0 - 3, 150, 130, 122, 0, 0, S)
    draw_lines(a, hlr(cb, vd, xd)[0], lw=0.45); center(a, 18.5); center(a, 19.3, 45)
    if t == "OUTSIDE":
        dim(a, (-cbb.xlen / 2, 0), (cbb.xlen / 2, 0), -18.3, f"{cbb.xlen:.2f}")
        dim(a, (R_TAP * u, R_TAP * u), (R_TAP * u, -R_TAP * u), 7.0, f"{2*R_TAP*u:.2f}", axis="v")
        leader(a, (-R_TAP * u, R_TAP * u), (-14.5, 18.2), f"4 × Ø{SCREW_CLR_D:.2f} through,\nØ{SCREW_HEAD_D:.2f} × {SCREW_CB_DEPTH:.2f} deep", ha="center")
        a.annotate("2 engraved rings, Ø16.8\nand Ø18.0 (centres),\n0.12 wide, 0.06 deep", xy=(-7.2, 5.4), xytext=(0, 0), fontsize=6.2, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1.5), arrowprops=dict(arrowstyle="-|>,head_length=0.25,head_width=0.09", lw=0.35, color=INK))
    else:
        a.plot([-20 * u, 20 * u], [-20 * u, 20 * u], color=RED, lw=0.3, ls="-.")
        for s in (1, -1): a.text(s * 20.8 * u, s * 20.8 * u, "B", color=RED, weight="bold", fontsize=8, ha="center", va="center")
head(ax, 18, 143, "SECTION B–B (corner to corner)", "6:1, inside face up")
rb = cb.rotate((0, 0, 0), (0, 0, 1), -45); rings = section_xz(rb)[1]
a = view(fig, 15, 108, 250, 28, 0, -4.3, 6.0)
draw_section(a, rings, face="#e4e4e4", hatch="/////", lw=0.55)
dim(a, (-31.54 / 2, -3.6), (31.54 / 2, -3.6), 0.8, "Ø31.54 0 / −0.02")
head(ax, 18, 100, "EDGE DETAIL", "20:1")
a = view(fig, 15, 12, 250, 84, 16.6, -4.35, 20.0)
draw_section(a, rings, face="#e4e4e4", hatch="////", lw=0.6); a.set_xlim(12.0, 22.85)
a.set_xlim(16.6 - 6.25, 16.6 + 6.25)
yb, yt = CB_BOT_Z, cbb.zmax
dim(a, (31.54 / 2, yb), (31.54 / 2, yt), 5.6, f"{yt-yb:.2f}", axis="v")
dim(a, (12.75, yb), (12.75, CB_IN_Z), 0, f"{CB_IN_Z-yb:.2f}", axis="v", ext=False)
xo = max(p[0] for r in rings for p in r)
dim(a, (xo - .5, yb), (xo, FL), 0.55, f"{FL-yb:.2f}", axis="v")
leader(a, (31.54 / 2, -3.65), (16.7, -2.75), "Ø31.54  0 / −0.02", weight="bold")
leader(a, (30.74 / 2, -4.05), (17.6, -3.2), f"O-ring groove Ø30.74 × {_W:.2f} wide,\nright on the flange; {_LIP:.2f} lip above")
leader(a, (13.6, -3.8), (12.2, -2.9), "Ø27.20", ha="center")
leader(a, (R_TAP + SCREW_CLR_D / 2, -4.6), (17.45, -5.75), f"Ø{SCREW_CLR_D:.2f}", ha="center")
leader(a, (R_TAP - SCREW_HEAD_D / 2, -4.95), (15.2, -5.75), f"Ø{SCREW_HEAD_D:.2f} × {SCREW_CB_DEPTH:.2f} deep", ha="center")
table(ax, 275, 270, "CRITICAL DIMENSIONS", [
    ("Collar", "Ø31.54  0 / −0.02", "fits the case's Ø31.60 bore", 1),
    ("O-ring groove", f"Ø30.74 × {_W:.2f}", f"{_LIP:.2f} lip above it, for a 0.5 mm O-ring", 1),
    ("Screw holes", f"4 × Ø{SCREW_CLR_D:.2f}, plain", "no threads in this part", 1),
    ("Flange thickness", f"{FL-yb:.2f} ±0.05", f"{FL-yb-SCREW_CB_DEPTH:.2f} left under the heads", 1)], w=(34, 40))
ax.text(275, 226, "NOTES", fontsize=8.5, weight="bold")
ax.text(275, 222.5, "1. No threads in this part.\n"
        "2. Check that it fits into the case by hand before shipping.\n"
        "3. With the screws in, its edge must line up with the case\n"
        "    all round (the slope runs on from one part to the other).\n"
        "4. Brush the outside face only. Leave the collar as machined.\n"
        "5. Break sharp edges 0.05 max. Remove all burrs.\n"
        "6. The 3D file sets every shape and size not shown here.", fontsize=6.6, va="top", linespacing=1.55)
pdf.savefig(fig); plt.close(fig)
pdf.close(); print("wrote", pdf_path)
