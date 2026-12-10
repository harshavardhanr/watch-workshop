"""Dimensioned A3 drawing set for STYLE == "rect" variants."""
import os, math
import numpy as np
import cadquery as cq
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from shapely import affinity
from drawlib import *
import build_rect as B
import rect_art

pdf_path = os.path.join(B.OUT, "FIELD38_drawings.pdf")
print("building shapes…")
case = B.make_case(); cb = B.make_caseback(); shim = B.make_movement_ring(); crystal = B.make_crystal()
crown = B.make_crown(); cab = B.make_cabochon(); gasket = B.make_gasket()
mov, posts, _ = B.make_movement(); dial = B.make_dial(); hands = B.make_hands()
TOP = BRANC_TOP_Z
THICK = TOP - CB_BOT_Z
pdf = PdfPages(pdf_path)
f = lambda v: f"{v:+.2f}".replace("-", "−")

# ================================================================== SHEET 1: case GA
print("sheet 1…")
fig, ax = sheet("Case — general arrangement", "1/5", "scale 3:1")
S = 3.0
a = view(fig, 15, 75, 150, 210, 0, 0, S)
vis, _ = hlr(case.union(crown), (0, 0, 1), (1, 0, 0))
draw_lines(a, vis)
a.plot([-17, 17], [0, 0], color="#c33", lw=0.25, ls="-.")
a.plot([0, 0], [-21, 21], color="#c33", lw=0.25, ls="-.")
dim(a, (-CASE_W / 2, -CASE_L / 2), (CASE_W / 2, -CASE_L / 2), -2.2, f"{CASE_W:.1f}")
dim(a, (-LUG_W / 2, CASE_L / 2), (LUG_W / 2, CASE_L / 2), 1.4, f"{LUG_W:.1f} strap")
dim(a, (-CASE_W / 2, -CASE_L / 2), (-CASE_W / 2, CASE_L / 2), -3.0, f"{CASE_L:.1f}", axis="v")
dim(a, (CASE_W / 2, -BODY_HALF_L), (CASE_W / 2, BODY_HALF_L), 4.6, f"{2*BODY_HALF_L:.1f} body", axis="v")
dim(a, (-OPEN_W / 2, 4.0), (OPEN_W / 2, 4.0), 0, f"{OPEN_W:.2f} dial opening", ext=False)
dim(a, (-CRYSTAL_W / 2, -CRYSTAL_L / 2), (CRYSTAL_W / 2, -CRYSTAL_L / 2), -0.9, f"crystal {CRYSTAL_W:.2f} × {CRYSTAL_L:.2f} R{CRYSTAL_R:.1f}", fs=5.6)
dim(a, (5.0, BAR_Y), (5.0, -BAR_Y), 0, f"{2*BAR_Y:.2f} bars", axis="v", ext=False, fs=5.8)
for xx in (-15.5, 15.5):
    a.text(xx, 0.8, "A", fontsize=9, weight="bold", color="#c33", ha="center")
label(ax, 20, 280, "TOP VIEW")

a = view(fig, 175, 200, 225, 80, 0, 0, S)
vis, _ = hlr(case.union(crown).union(cab), (1, 0, 0), (0, 1, 0))
draw_lines(a, vis)
dim(a, (-CASE_L / 2, CB_BOT_Z), (-CASE_L / 2, TOP), -2.0, f"{THICK:.2f}", axis="v")
vis_cb, _ = hlr(cb, (1, 0, 0), (0, 1, 0)); draw_lines(a, vis_cb, lw=0.35)
dim(a, (-CASE_L / 2, CASE_BOT_Z), (CASE_L / 2, CASE_BOT_Z), -(CASE_BOT_Z - CB_BOT_Z) - 2.0, f"{CASE_L:.1f}")
note(a, (BAR_Y, B.bar_z()), (21, 4.2), f"spring bar Ø{BAR_HOLE_D:.2f} drilled, Z {f(B.bar_z())}")
label(ax, 180, 280, "SIDE VIEW (from 3 o'clock — crown toward viewer)")

a = view(fig, 175, 125, 225, 70, 0, 0, S)
vis, _ = hlr(case.union(crown).union(cab).union(cb), (0, -1, 0), (1, 0, 0))
draw_lines(a, vis)
dim(a, (-CASE_W / 2, CB_BOT_Z), (CASE_W / 2, CB_BOT_Z), -2.0, f"{CASE_W:.1f}")
label(ax, 180, 195, "END VIEW (from 6 o'clock)")

a = view(fig, 175, 52, 225, 70, 0, 0, S)
_, rings = section_xz(case, 0.0); draw_section(a, rings)
_, rings = section_xz(cb, 0.0); draw_section(a, rings, hatch="\\\\\\\\")
dim(a, (-MOV_BORE_D / 2, -1.6), (MOV_BORE_D / 2, -1.6), 0, f"Ø{MOV_BORE_D:.2f} movement bore", ext=False)
dim(a, (CASE_W / 2, CB_BOT_Z), (CASE_W / 2, STEM_Z), 2.2, f"{STEM_Z-CB_BOT_Z:.2f}", axis="v")
note(a, (CASE_W / 2 - 0.8, STEM_Z), (16.5, 3.4), f"tube bore Ø{TUBE_BORE_D:.2f}, stem axis Z {f(STEM_Z)}")
label(ax, 180, 122, "SECTION A–A (through crown axis)")
ax.text(20, 68, "\n".join([
    "NOTES",
    f"1. Datum Z0 = dial-side face of the ETA 7001 main plate. Dial seat (rehaut underside) Z0 + {DIAL_T:.2f}.",
    f"2. Stem axis {abs(STEM_Z):.2f} below Z0 (Ranfft T) — VERIFY on the movement before machining.",
    "3. Movement bore and dial pocket centred on the crystal opening within 0.02.",
    "4. Crystal: flat rectangular sapphire, glued (UV adhesive) into the pocket on a 0.025 gap.",
    "5. Production: 316L. Wire-EDM or 5-axis mill; brancard tops polished, body brushed.",
    "6. Spring-bar holes drilled through the brancards; strap 20 mm.",
]), fontsize=6.8, va="top")
pdf.savefig(fig); plt.close(fig)

# ================================================================== SHEET 2: assembly sections + stack
print("sheet 2…")
fig, ax = sheet("Assembly sections & stack-up", "2/5", "scale 8:1")
S = 8.0
a = view(fig, 15, 150, 270, 128, 0.0, -0.3, S)
cols = [(case, "#cfd3d6", "////"), (cb, "#cfd3d6", "\\\\\\\\"), (shim, "#c9a865", ""), (gasket, "#222", ""),
        (mov, "#e6e2d3", ""), (dial, "#f3f2ee", ""), (crystal, "#dbeefa", ""), (crown, "#cfd3d6", "xx"), (cab, "#2a3f8f", "")]
for obj, fc, ht in cols:
    _, rings = section_xz(obj, 0.0); draw_section(a, rings, face=fc, hatch=ht, lw=0.3)
a.add_patch(plt.Rectangle((MOV_D / 2 - 1, STEM_Z - 0.45), CASE_W / 2 + CROWN_GAP + 1.2 - MOV_D / 2 + 1, 0.9, fc="#c9a865", ec=INK, lw=0.3, zorder=5))
a.set_xlim(-2, 18.5)
label(ax, 20, 280, "SECTION A–A through crown axis (half)")

a = view(fig, 15, 32, 270, 115, 0.0, -0.3, S)
for obj, fc, ht in cols[:7]:
    _, rings = section_yz(obj, 0.0); draw_section(a, rings, face=fc, hatch=ht, lw=0.3)
for k, (h, _) in hands.items():
    _, rings = section_yz(h, 0.0); draw_section(a, rings, face="#2a3f8f", hatch="", lw=0.2)
a.set_xlim(-19, 1.5)
note(a, (-SEC_OFF, SEC_Z + 0.1), (-9.5, 4.2), f"small seconds at 6, {SEC_OFF:.2f} from centre (VERIFY)")
label(ax, 20, 146, "SECTION B–B through 12–6 axis (6 o'clock half)")
levels = [(TOP, "brancard top"), (BEZEL_TOP_Z, "crystal / bezel top"), (CRYSTAL_Z, "crystal underside"),
          (POST_TOP_Z, "hand posts top"), (DIAL_T, "dial face"), (0, "Z0 movement dial face"), (STEM_Z, "stem axis"),
          (-MOV_H, "movement back"), (SHELF_Z, "recess floor (gasket)"), (CB_TOP_Z, "caseback inner face"),
          (CB_BOT_Z, "caseback / case bottom (flush)")]
ax.text(300, 270, "\n".join(["STACK-UP (Z, mm)", ""] + [f"{t:<24}{f(z):>7}" for z, t in levels] +
                            ["", f"{'Total thickness':<24}{THICK:>7.2f}", "",
                             "Hand heights are estimated from", "the 3.74 mm total height (posts).",
                             f"{HAND_CLEARANCE:.2f} clearance to the crystal.",
                             f"Minute hand {MIN_LEN:.2f}: stays inside the",
                             f"{OPEN_W/2:.2f} half-width of the opening at 3/9."]),
        fontsize=7.0, va="top", family="DejaVu Sans Mono")
pdf.savefig(fig); plt.close(fig)

# ================================================================== SHEET 3: caseback, shim, crown
print("sheet 3…")
fig, ax = sheet("Caseback, movement shim, crown", "3/5", "scale 3:1 / 8:1")
a = view(fig, 15, 75, 150, 205, 0, 0, 3.0)
vis, _ = hlr(cb, (0, 0, -1), (1, 0, 0)); draw_lines(a, vis)
vis, hid = hlr(case, (0, 0, -1), (1, 0, 0)); draw_lines(a, [], vis)
dim(a, (-CB_HALF_W, -CB_HALF_L), (CB_HALF_W, -CB_HALF_L), -4.0, f"{2*CB_HALF_W:.2f}")
dim(a, (CB_HALF_W, -CB_HALF_L), (CB_HALF_W, CB_HALF_L), 2.6, f"{2*CB_HALF_L:.2f}", axis="v")
note(a, (CB_SCREW_PTS[0][0], -CB_SCREW_PTS[0][1]), (4, -22), f"4× M1.0: Ø{SCREW_CLR_D:.2f} thru, cbore Ø{SCREW_HEAD_D:.2f}×{SCREW_CB_DEPTH:.2f}")
note(a, (CB_HALF_W, CB_HALF_L - 2), (2, 19.5), f"plate {CB_T:.2f} thick, R{RECESS_R-0.05:.2f}, flush in a {SHELF_Z - CASE_BOT_Z:.2f} deep recess\n({2*RECESS_HW:.2f} × {2*RECESS_HL:.2f}); die-cut flat gasket {GASKET_T:.2f} under it")
label(ax, 20, 280, "CASEBACK — outside view, flush in the case (case dashed)")
a = view(fig, 175, 175, 225, 100, 13.0, STEM_Z, 8.0)
_, rings = section_xz(case, 0.0); draw_section(a, rings, lw=0.4)
_, rings = section_xz(crown, 0.0); draw_section(a, rings, face="#b9bec2", hatch="xx", lw=0.4)
_, rings = section_xz(cab, 0.0); draw_section(a, rings, face="#2a3f8f", hatch="", lw=0.4)
_, rings = section_xz(cb, 0.0); draw_section(a, rings, hatch="\\\\\\\\", lw=0.4)
_, rings = section_xz(shim, 0.0); draw_section(a, rings, face="#c9a865", hatch="", lw=0.4)
_, rings = section_xz(mov, 0.0); draw_section(a, rings, face="#e6e2d3", hatch="", lw=0.4)
dim(a, (CASE_W / 2 + CROWN_GAP, STEM_Z + CROWN_D / 2), (CASE_W / 2 + CROWN_GAP + CROWN_T, STEM_Z + CROWN_D / 2), 0.5, f"{CROWN_T:.2f}")
dim(a, (CASE_W / 2 + CROWN_GAP + CROWN_T, STEM_Z - CROWN_D / 2), (CASE_W / 2 + CROWN_GAP + CROWN_T, STEM_Z + CROWN_D / 2), 1.8, f"Ø{CROWN_D:.1f}", axis="v")
note(a, (MOV_D / 2 - 0.5, CB_TOP_Z + SHIM_T / 2), (9.5, CB_BOT_Z - 1.0), f"movement shim {SHIM_T:.2f} (0.10 / 0.30 variants)")
label(ax, 180, 280, "CROWN / TUBE / SHIM DETAIL 8:1")
ax.text(180, 160, "\n".join([
    "BOUGHT PARTS",
    f"• ETA/Peseux 7001 (hands 130/80/17). Sources: Swiss resellers / eBay; ETA supply is limited.",
    f"• Crown: Ø{CROWN_D:.1f} beaded, cabochon Ø{CABOCHON_D:.1f} (synthetic spinel or sapphire), tap to suit 7001 stem.",
    f"• Crown tube Ø2.00, bore Ø{TUBE_BORE_D:.2f} press fit.",
    f"• Crystal: flat sapphire {CRYSTAL_W:.1f} × {CRYSTAL_L:.1f} × {CRYSTAL_T:.1f}, corner R{CRYSTAL_R:.1f}, inner AR — glued.",
    f"• Caseback gasket: die-cut from 0.20 mm NBR/PTFE sheet (shape in caseback_gasket.step).",
    "• 4 × M1.0 × 2.0 caseback screws, stainless.",
    "• 2 × 20 mm spring bars, Ø1.5 with Ø0.8 tips.",
    "",
    "SHIM: sits between the caseback and the 7001's back rim so the movement",
    "is clamped between the dial ledge and the caseback. Print 0.10 / 0.20 / 0.30",
    "and use the one where the caseback seats with light pressure.",
]), fontsize=7, va="top")
pdf.savefig(fig); plt.close(fig)

# ================================================================== SHEET 4: dial
print("sheet 4…")
fig, ax = sheet("Dial artwork & dimensions", "4/5", "scale 8:1")
g = rect_art.geometry()
a = view(fig, 15, 30, 260, 250, 0, 0, 8.0)
fill(a, rect_art.dial_base(), "#ecebe6", ec=INK, lw=0.4)
fill(a, g["primary"], "#16171a"); fill(a, g["secondary"], "#6b6c70")
from matplotlib.patches import PathPatch
op = rect_art.rrect(OPEN_W, OPEN_L, OPEN_R)
xs, ys = op.exterior.xy; a.plot(xs, ys, color="#2a8cff", lw=0.5, ls=(0, (3, 2)))
dim(a, (-DIAL_W / 2, -DIAL_L / 2), (DIAL_W / 2, -DIAL_L / 2), -0.8, f"{DIAL_W:.2f} dial")
dim(a, (-DIAL_W / 2, -DIAL_L / 2), (-DIAL_W / 2, DIAL_L / 2), -0.8, f"{DIAL_L:.2f} dial", axis="v")
dim(a, (-OPEN_W / 2, DIAL_L / 2), (OPEN_W / 2, DIAL_L / 2), 0.6, f"{OPEN_W:.2f} visible")
dim(a, (DIAL_W / 2, 0), (DIAL_W / 2, -SEC_OFF), 0.9, f"{SEC_OFF:.2f}", axis="v")
label(ax, 20, 280, "DIAL — silver colourway (blue dashed = visible edge)")
ax.text(285, 270, "\n".join([
    "DIAL SPEC", "",
    f"Blank {DIAL_W:.2f} × {DIAL_L:.2f} × {DIAL_T:.2f} brass, R{DIAL_R:.1f}",
    f"Centre hole Ø{DIAL_HOLE_D:.2f}, seconds hole Ø{SEC_HOLE_D:.2f}",
    f"Small seconds {SEC_OFF:.2f} below centre — VERIFY",
    "  on the movement (print 1:1 on paper first).",
    "The 7001's seconds pinion sits about 0.4 above the",
    "  plate, so a 0.4 dial needs no recess.",
    "Feet: 7001 dial-foot positions; dial dots work",
    "  for the prototype.", "",
    "Layers (1:1 SVG, outlined): primary = track,",
    "  numerals, batons, sub-dial; secondary = wordmark.",
    "Numerals: Cardo (SIL OFL), cap 2.20.", "",
    "Colourways: silver / black / champagne.",
    "'FORME' is a placeholder wordmark.",
]), fontsize=7.2, va="top")
pdf.savefig(fig); plt.close(fig)

# ================================================================== SHEET 5: hands
print("sheet 5…")
fig, ax = sheet("Hands — profiles", "5/5", "scale 10:1")
a = view(fig, 15, 40, 260, 240, 0, 3.0, 10.0)
for (name, xo) in zip(("hour", "minute", "seconds"), (-6, 0, 6)):
    plate, _, hd = rect_art.hand_geom(name)
    fill(a, affinity.translate(plate, xo, 0), "#2a3f8f", ec=INK, lw=0.4)
    a.add_patch(plt.Circle((xo, 0), hd / 2, fc="white", ec="#00f", lw=0.4))
    L = {"hour": HOUR_LEN, "minute": MIN_LEN, "seconds": SEC_LEN}[name]
    dim(a, (xo + 1.3, 0), (xo + 1.3, L), 0.4, f"{L:.2f}", axis="v")
    a.text(xo, -1.6, f"{name.upper()}\nhole Ø{hd:.2f}", ha="center", va="top", fontsize=7, weight="bold")
label(ax, 20, 280, "HAND PROFILES — sword, blued steel")
ax.text(292, 270, "\n".join([
    "HAND SPEC", "",
    "Pinion holes (ETA 7001 130/80/17):",
    f"  hour {HAND_HOLE_H:.2f} · minute {HAND_HOLE_M:.2f} · seconds {HAND_HOLE_S:.2f}",
    f"Plate {HAND_T:.2f}, steel, heat-blued (or PVD blue).", "",
    f"Minute {MIN_LEN:.2f}: must stay inside the opening",
    f"  half-width ({OPEN_W/2:.2f}) at 3 and 9.",
    f"Hour {HOUR_LEN:.2f}: ends at the batons.",
    f"Seconds {SEC_LEN:.2f}, tail {SEC_TAIL:.2f}.", "",
    "Prototype: off-the-shelf 7001 sword set,",
    "  trimmed to length.",
    "Production: hands_profiles.dxf to a hand maker.",
]), fontsize=7.2, va="top")
pdf.savefig(fig); plt.close(fig)
pdf.close()
print("wrote", pdf_path)
