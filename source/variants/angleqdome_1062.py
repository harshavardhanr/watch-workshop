"""ANGLE Q DOME — ANGLE Q (28 mm, Ronda 1062) with a domed acrylic, as ANGLE 36 v2 is to v1.

A low domed acrylic sits on a 1.0 ledge; because it rises over the centre it can sit lower at its edge than the
flat sapphire, so the bezel comes down with it. The case side stops lower, so the bezel slope is longer, and the
underside is chamfered, with a plug-in caseback sealed by an O-ring: from the side the case reads as a slim band
under the dome. Same 1062, crown, dial layout, hands and 14 mm lugs as ANGLE Q.

Prototype. Every figure marked VERIFY must be checked against Ronda's drawings and a real 1062.
"""
import math

STYLE        = "cushion"
MOVEMENT     = "Ronda 1062"
MOV_ROT      = 45.0    # movement turned so its stem points to the top-right corner
DIAL_ROT     = -90.0   # dial 12 sits over the stem (crown and 12 on one diagonal, like ANGLE 36)

# ---------------- Movement: Ronda 1062 Slimtech (movement frame: stem along +X) ----------------
MOV_D_CONFIRMED = True   # Ronda case drawing 1062/1063 (6.75 x 8 ligne)
MOV_OUTLINE  = "ronda"   # true Ronda outline, not a circle with flats: R7.65 sides, tangent flanks, capped ends
RONDA_R_SIDE = 7.65      # round sides at 3 and 9: 15.30 wide
RONDA_CAP    = {"flange": (9.25, 9.10),   # dial-side plate, 0.40 thick: R9.25 ends cut flat at 9.10 -> 18.20 long
                "body":   (9.05, 8.90)}   # body below it: R9.05 / 8.90 -> 17.80 long
RONDA_CORNER_X = 3.65    # where the end arcs meet the flanks (7.30 across)
MOV_D        = 18.20   # dial-side plate, 12-6 (Ø18.20 -0.40)
MOV_FIT_D    = 17.80   # body below the plate, 12-6 (Ø17.80 -0.30)
MOV_FLAT     = 15.30   # width at 3 / 9 (round sides R7.65)
MOV_FLAT_AXIS = "x"    # the 15.30 width runs 3-9; the stem leaves at 3
MOV_REST     = 0.40    # the dial-side plate is 0.40 thick; it sits on a ledge in the ring
MOV_H        = 1.90    # Ronda: 1.90 +0.10/0 (battery flush with the back)
MOV_H_MAX    = 2.00
POST_TOP_Z   = 1.68    # hand fitting height 0 (H0): cannon pinion top above the dial seat — VERIFY (Ronda hand-height table)
STEM_Z       = -0.75   # Ronda case drawing: stem axis 0.75 below the dial side, stem Ø0.90 in a Ø0.92 hole
STEM_CONFIRMED = True
SEC_OFF      = 0.0
SECONDS      = False   # two hands
CLAMP_ANGS   = ()      # no clamps: the ring locates the movement, the caseback holds it

# ---------------- Case plan (case frame: strap along Y) ----------------
CUSHION_A    = 14.00   # 28.0 mm across the flats
CUSHION_N    = 3.40    # same squarer cushion as ANGLE 36
LUG_W        = 14.00
LUG_STYLE    = "solid"
LUG_T        = 2.20
LUG_ROOT_Y   = 11.45   # lug flank starts inside the cushion
SPRING_BAR_D = 1.50
BAR_Y        = 16.25   # spring-bar centre: 1.5 mm strap gap past the cushion bulge at 12/6
LUG_TIP_R    = 1.50    # half-round tip, concentric with the bar hole
BAR_HOLE_D   = 1.00    # drilled through for 14 mm x 1.5 bars (0.8 tips)
LUG_EDGE_R   = 0.40
LUG_SOFT     = {"R": 1.9, "top_z": 0.6, "bot_z": -2.05}   # Rev B: straight lug, soft corner where its outer face meets the band
L2L          = 2 * (BAR_Y + LUG_TIP_R)    # 35.5
CB_EDGE_R    = 0.45
TOP_EDGE_R   = 0.35
BEZEL_STYLE  = "slope"
BEZEL_INSET  = 0.12
BEZEL_BASE_DROP = 0.60
BEZEL_LIP    = 0.80   # wider lip round the acrylic: keeps 0.7 steel at the top (0.60 on ANGLE Q)
BEZEL_EDGE_R = 0.25
BEZEL_TO_EDGE = True   # the slope starts at the case edge: side flows straight into the slope
BEZEL_R      = CUSHION_A - BEZEL_INSET

# ---------------- Heights (Z0 = dial-side face of the 1062, the dial seat) ----------------
DIAL_T       = 0.30    # Ronda dial for hand fitting height 0 (H0)
DIAL_D       = 22.90   # larger than the movement: carried by the movement and the ring's top face
HOUR_Z, MIN_Z = 0.60, 1.43   # hand plates; H0: hour wheel 0.60 over the dial seat (Cousins), cannon top 1.68 — VERIFY
SEC_Z        = MIN_Z   # unused (no seconds hand)
HAND_T       = 0.15
HAND_CLEARANCE = 0.30  # cannon pinion to crystal
SHOULDER_Z   = 0.35
OPEN_D       = 20.90   # wider crystal ledge: 1.0 under the acrylic (flat: 21.30 / 21.70 cone)
REHAUT_D     = 20.91   # straight inner wall from the shoulder up to the ledge
CRYSTAL_STYLE = "dome"
CRYSTAL_DOME = dict(D=23.00, H=1.50, E=1.00, T=1.00, W=0.60)   # low dome, Ø23.0 pressed into a Ø22.9 bore
CRYSTAL_BORE_D = 22.90
CRYSTAL_D    = CRYSTAL_BORE_D
CRYSTAL_T    = CRYSTAL_DOME["H"]
def _ledge_z():
    """Lowest ledge that keeps the dome's underside 0.30 over the cannon pinion and both hands
    (the dome rises towards the centre, so the minute-hand tip is the tight point)."""
    import math
    d = CRYSTAL_DOME; ri = CRYSTAL_BORE_D / 2 - d["W"]; h = d["H"] - d["T"]
    Ri = (ri ** 2 + h ** 2) / (2 * h)
    rise = lambda r: math.sqrt(Ri ** 2 - r ** 2) - math.sqrt(Ri ** 2 - ri ** 2)
    z = max(MIN_Z + HAND_T + HAND_CLEARANCE - rise(MIN_LEN), POST_TOP_Z + HAND_CLEARANCE - rise(0.0),
            HOUR_Z + HAND_T + HAND_CLEARANCE - rise(HOUR_LEN))
    return math.ceil(z * 100) / 100
BEZEL_EDGE_BLEND = (0.40, 0.32, 0.25)   # side-to-slope and side-to-chamfer blends
MID_TOP_Z    = 0.90    # case side stops lower than ANGLE Q (1.35), so the slope rises about 1.9 to the acrylic
LUG_JOIN_Z   = MID_TOP_Z - TOP_EDGE_R + 0.25   # lug top meets the side near its top edge
BAR_Z        = -1.35   # lug tips turned down 10° so the watch sits into the wrist
LUG_DROOP    = 10.0
LUG_PIVOT_Y, LUG_PIVOT_Z = 13.00, MID_TOP_Z - 0.10   # the turn happens at the case edge, at the lug-top join
CB_IN_Z      = -2.15   # Ronda: 0.15 min from the movement back to the caseback, on a movement up to 2.00 high
GASKET_T     = 0.15
SEAT_Z       = CB_IN_Z + GASKET_T              # -2.00
CB_T         = 0.70
CB_BOT_Z     = CB_IN_Z - CB_T                  # -2.85
CASE_BOT_Z   = CB_BOT_Z
BORE_D       = 24.00
CB_STYLE     = "plug"
UNDERCUT     = 1.20    # a straight chamfer pulls the bottom in 1.2...
UNDERCUT_H   = 0.90    # ...over the lowest 0.9: about 37 degrees off the horizontal, as ANGLE 36 v2
UNDERCUT_SHAPE = "chamfer"
PLUG_SPLIT_Z = -2.20   # case bottom face / top of the caseback flange (flange 0.65 thick)
PLUG_IN_R    = 9.50    # collar inner radius: clear of the 1062 (its outline reaches r9.10)
RING_BOT_Z   = -1.25   # casing ring shortened to sit on the collar (still holds 0.85 of the movement body)
ORING_CS, ORING_GROOVE_D = 0.50, 0.40   # 0.5 mm O-ring, radial seal on the Ø24.0 bore
PLUG_EDGE_LAND = 0.30  # flange edge gets a 0.3 upright land (no knife edge)

# ---------------- Casing ring (spacer) ----------------
RING_FIT_CLEAR = 0.05
RING_ID      = MOV_FLAT + RING_FIT_CLEAR       # 3-9 across the bore (the bore follows the Ronda outline)
RING_OD      = BORE_D - 0.10
RING_DIAL_R  = DIAL_D / 2 + 0.05
RING_STEP_R  = RING_ID / 2
CLAMP_T      = 0.30    # unused

# ---------------- Caseback ----------------
CB_INSET     = 0.80
SCREW_R      = 13.10
SCREW_ANGS   = (53.0, 127.0, 233.0, 307.0)   # near the corners, 8° off the diagonals so the crown corner stays clear
SCREW_TAP_DEPTH = 0.85
SCREW_TAP_D, SCREW_CLR_D, SCREW_HEAD_D, SCREW_CB_DEPTH = 0.75, 1.10, 1.80, 0.30   # M1.0

# ---------------- Crown ----------------
CROWN_ANG    = MOV_ROT
SCALLOP_R    = 0.0
TUBE_BORE_D  = 1.60    # press fit for a 1.6 tube; 1062 stem thread Ø0.90 (tap 10)
CROWN_STEM_HOLE_D = 0.75
CROWN_STEM_HOLE_DEPTH = 2.20
CROWN_D, CROWN_T, CROWN_GAP = 3.80, 1.50, 0.20
CROWN_STYLE  = "cone"   # flat fluted cone from the slim neck to a short fluted rim, flat top
CROWN_CONE_L = 0.90
CROWN_CONE_RN = 0.80
CROWN_NECK_D = 1.50     # 1.5 neck in the 1.6 tube bore: leaves 0.37 round the stem hole
CROWN_FLUTES = 24
CROWN_FLUTE_D = 0.30

# ---------------- Dial, hands ----------------
DIAL_STYLE   = "1919"
HAND_STYLE   = "heart"
WORDMARK     = "ANGLE"
LEGEND       = "QUARTZ"
DIAL_HOLE_D  = 1.60    # clears the Ø1.20 hour wheel
SEC_HOLE_D   = 0.0
DIAL_FEET    = ((-1.90, 8.234), (-3.00, -7.90))   # Ronda case drawing, dial side (12 = +Y, stem = +X)
DIAL_FOOT_D, DIAL_FOOT_L = 0.50, 1.00             # foot size not on the drawing — VERIFY
HAND_HOLE_H, HAND_HOLE_M, HAND_HOLE_S = 1.20, 0.70, 0.20   # Ronda 120 / 70
HOUR_LEN, MIN_LEN, SEC_LEN, SEC_TAIL = 6.45, 9.35, 9.4, 2.2
CRYSTAL_Z    = _ledge_z()                       # 1.76 (1.98 for the flat sapphire)
BEZEL_TOP_Z  = CRYSTAL_Z + CRYSTAL_DOME["E"] + 0.05   # 2.81: the case stops just above the acrylic's edge
SUB_R_1919   = 0.0
R_NUM_1919   = 7.87
NUM_SIZE_1919 = 2.27
NUM_CONDENSE_1919 = 0.80
NUM_OUTLINE_1919 = 0.14
DIAL_HANDPAINT = True   # extra dial with the print sunk in, for hand painting
PAINT_DEPTH  = 0.10     # recess depth (numeral fills half this); 0.20 left under it
PAINT_WIDEN  = 0.03     # hairlines widened by this per side so they print

# ---------------- Look (linear RGBA for the web model) ----------------
CASE_RGBA    = (0.95, 0.68, 0.34, 1)
DIAL_RGBA    = (0.86, 0.85, 0.82, 1)
PRINT2_RGBA  = (0.66, 0.36, 0.13, 1)
HAND_RGBA    = (0.012, 0.014, 0.022, 1)

# Alternate finish for the 3D view (a tab at the top right of the viewer): parts recoloured in the
# browser, linear RGB. Steel case and crown, ivory dial, black numerals, blued hands, red seconds,
# as on CUSHION 35.
FINISH_NAME  = "Gold"
_ST, _BLUE, _IVORY, _INK = (0.80, 0.81, 0.82), (0.03, 0.05, 0.22), (0.78, 0.72, 0.60), (0.006, 0.007, 0.010)
FINISHES     = {"Steel": {"case": _ST, "caseback": _ST, "crown": _ST, "dial": _IVORY,
                          "dial_print_primary": _INK, "dial_print_secondary": _INK,
                          "hand_hour": _BLUE, "hand_minute": _BLUE, "hand_hour_fill": _BLUE, "hand_minute_fill": _BLUE,
                          "hand_seconds": (0.42, 0.02, 0.02), "hand_seconds_fill": (0.42, 0.02, 0.02)}}
# The Steel finish swaps in blued straight baton hands (stock "Baton Straight" pairs, slim 0.50 width),
# at this watch's hand lengths and holes; built as hand_hour_alt / hand_minute_alt, exported as hand_*_baton.
ALT_BATON_W  = 0.50
FINISH_VIS   = {"Gold": {"hand_hour_alt": False, "hand_minute_alt": False},
                "Steel": {"hand_hour": False, "hand_minute": False, "hand_hour_fill": False, "hand_minute_fill": False}}

FILE_TAG     = "ANGLEQDOME"
VERIFY_ITEMS = [
    "FROM RONDA'S CASE DRAWING (1062/1063)",
    "  [x] Outline: R7.65 sides, 15.30 x 18.20 plate, 17.80 body",
    "  [x] 1.90 +0.10 high; 0.40 plate; 0.15 min to the back",
    "  [x] Stem Ø0.90 at 0.75 below the dial side",
    "  [x] Dial feet at (-1.90, 8.23) and (-3.00, -7.90)",
    "  [x] Hands 1.20 / 0.70; battery 6.80 x 1.65 (321)",
    "  [x] H0: hour wheel 0.60 over the dial seat (Cousins)",
    "STILL TO CONFIRM (Ronda hand-height table + a real 1062)",
    "  [ ] Cannon pinion top for H0 (modelled 1.68); dial 0.30",
    "  [ ] Dial-foot diameter (modelled 0.50); centre hole Ø1.60",
    "  [ ] Max hand size for the 1062 (11.6 mm minute hand)",
    "  [ ] Stem length for the wall + tube + crown gap"]
MOVEMENT_DUMMY_NAME = "movement_ronda1062_dummy"

DIAL_OPEN_D, WIN_CX, WIN_W, WIN_H = OPEN_D, 0.0, 0.0, 0.0


def cushion_r(theta_deg, a=CUSHION_A, n=CUSHION_N):
    c, s = abs(math.cos(math.radians(theta_deg))), abs(math.sin(math.radians(theta_deg)))
    return a / (c ** n + s ** n) ** (1.0 / n)


VARIANT_ID   = "angleqdome-1062"
TITLE        = "ANGLE Q DOME / RONDA 1062"
SPEC_FILE    = "angleqdome_1062_spec.txt"
HAS_DATE     = False
META = {
    "id": VARIANT_ID, "name": "ANGLE Q DOME", "variant": "Ronda 1062", "rev": "Rev B", "date": "2026-12-27",
    "status": "Prototype",
    "parent": "angleq-1062",
    "variant_label": "Domed acrylic",
    "tagline": "ANGLE Q with a low domed acrylic: a longer bezel slope and a chamfered underside, so the side reads as a slim band. 5.7 mm at the bezel.",
    "movement_line": "Ronda 1062 Slimtech · Swiss quartz · 2 hands · 1.90 mm · battery SR616SW (321)",
    "changes": "New variant: ANGLE Q with a low domed acrylic on a 1.0 ledge, a lower case side, a chamfered "
               "underside and a plug-in O-ring caseback, as ANGLE 36 v2.",
}


MOVEMENT_INFO = {
    "name": "Ronda 1062",
    "maker": "Ronda AG · Lausen, Switzerland",
    "story": [
        "Ronda was founded in 1946 by William Mosset in Lausen, near Basel, as a maker of mechanical movement parts. "
        "It turned to quartz in the 1970s and is now one of the largest independent Swiss makers of quartz movements, "
        "still family-owned.",
        "Slimtech is Ronda's line of extra-small and slim movements. The 1062 is the two-hand member of the "
        "6¾ x 8''' family, alongside the 1063 (central seconds), 1064 and 1069 (small seconds at 6.3 mm).",
        "At 1.90 mm it is about half the height of the Miyota 9039, and there is no rotor to clear, which is what "
        "lets ANGLE Q close up to about 5.9 mm. It is a repairable metal movement and cuts its consumption by about 70% "
        "when the crown is pulled out, which saves the battery while it sits in a drawer.",
        "It comes as 'Swiss Made' (gold plated, 4 jewels) or 'Swiss Parts' (nickel, 1 jewel) and is sold in the UK "
        "through material houses such as Cousins.",
    ],
    "facts": [
        ["Type", "Analogue quartz, hours and minutes"],
        ["Size", "6¾ x 8 lignes · 15.30 x 18.20 mm"],
        ["Height", "1.90 mm (+0.10)"],
        ["Hands", "Hour 1.20 · minute 0.70"],
        ["Battery", "SR616SW (321)"],
        ["Crown positions", "2 (run, set)"],
        ["Stem thread", "Ø0.90"],
        ["Rate", "−10 / +20 s per month (Ronda)"],
    ],
    "used_by": "Slim fashion and dress watches; the Slimtech family is used widely by Swiss and independent brands.",
    "sources": [
        ["Ronda: technical instructions 1062 / 1063 / 1064 / 1069 (via Cousins UK)", "https://www.cousinsuk.com/PDF/categories/571_Ronda1062,1063,1064,1069NEW.pdf"],
        ["Watchbase: Ronda 1062", "https://watchbase.com/ronda/caliber/1062"],
        ["Cousins UK: Ronda 1000 series documents", "https://www.cousinsuk.com/document/category/ronda-1000-series"],
    ],
}
