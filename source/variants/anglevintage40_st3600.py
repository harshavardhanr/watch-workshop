"""ANGLE VINTAGE — the 1920s-style ANGLE around a Seagull ST3600 (a hand-wound copy of the Unitas 6497).

At 36.6 mm the movement sets the size: it sits straight in the case bore, as in ANGLE CIRC, and the case is 40 mm. The
small seconds are opposite the stem, so crown, 12 and seconds share one diagonal and the seconds land at 6.
The snap back is the 34 mm watch's; its lip runs outside the movement, so the back adds almost nothing to the height.
Everything marked VERIFY must be measured on a real movement.
"""
import math

STYLE        = "cushion"
MOVEMENT     = "Seagull ST3600"
MOV_ROT      = 45.0    # stem to the top-right corner
DIAL_ROT     = -90.0   # 12 beside the crown
SEC_ANG      = -90.0   # small seconds at the dial's 6, opposite the crown

# ---------------- Movement (movement frame: stem along +X) ----------------
MOV_D        = 36.60
MOV_FLANGE   = None
HOLDING      = "spacer"  # straight in the case bore: its dial-side rim bears on a step, a thin spacer presses from behind
MOV_D_CONFIRMED = True
MOV_H        = 4.50
POST_TOP_Z   = 1.54    # VERIFY
STEM_Z       = -1.85   # VERIFY
SEC_OFF      = 11.00   # VERIFY
CLAMP_ANGS   = ()

# ---------------- Case plan (strap along Y) ----------------
CUSHION_A    = 20.00   # 40.0 mm across the flats
CUSHION_N    = 2.80
LUG_STYLE    = "wire"
WIRE_D       = 2.00
LUG_W        = 20.00
LUG_T        = WIRE_D
WIRE_X       = LUG_W / 2 + WIRE_D / 2
WIRE_ROOT_Y, WIRE_ROOT_Z = 17.40, -1.45
WIRE_BAR_Y, WIRE_BAR_Z = 22.60, -3.60
WIRE_RC      = 2.20
WIRE_FLAT    = True    # a flat bent loop, tilted down
BAR_Y, BAR_Z = WIRE_BAR_Y, WIRE_BAR_Z
LUG_TIP_R, BAR_HOLE_D = WIRE_D / 2, 0.0
LUG_EDGE_R   = 0.0
L2L          = 2 * (WIRE_BAR_Y + WIRE_D / 2)     # 47.2

# ---------------- Heights (Z0 = dial-side face of the main plate) ----------------
DIAL_T       = 0.65    # custom printed dial
DIAL_D       = 35.00
DIAL_POCKET_D = 35.10
HOUR_Z, MIN_Z, SEC_Z = 0.85, 1.20, 0.52   # VERIFY; the seconds hand runs 0.13 below the hour hand
SUB_SINK     = 0.25    # small-seconds dial sunk into the 0.65 dial, leaving 0.40 under it
HAND_T       = 0.20
HAND_HUB_H   = 0.03
HAND_HUB_INSET = 0.02
HOUR_LEN, MIN_LEN, SEC_LEN, SEC_TAIL = 9.40, 14.10, 2.95, 1.00
SHOULDER_Z   = 0.75
OPEN_D       = 32.00
REHAUT_D     = 32.01
CRYSTAL_STYLE = "dome"
CRYSTAL_DOME = dict(D=34.1, H=2.80, E=0.90, T=1.00, W=0.60)   # high period dome
CRYSTAL_BORE_D = 34.00
CRYSTAL_D    = CRYSTAL_BORE_D
CRYSTAL_T    = CRYSTAL_DOME["H"]
CRYSTAL_Z    = 1.45
BEZEL_STYLE  = "slope"
BEZEL_TO_EDGE = True
BEZEL_STEP   = dict(w=0.55, h=0.35)       # a fine round step carries the crystal, above the slope
BEZEL_LIP    = 0.85
BEZEL_EDGE_R = 0.20
BEZEL_EDGE_BLEND = (0.50, 0.40, 0.30)     # R0.5 where the side meets the slope and the chamfer, as on ANGLE 36 v2
BEZEL_TOP_Z  = CRYSTAL_Z + CRYSTAL_DOME["E"] + 0.05     # 2.30
MID_TOP_Z    = -0.20   # the slope starts low on the side, just above the crown tube, so the upright side is a slim band
BEZEL_INSET, BEZEL_R = 0.0, CRYSTAL_BORE_D / 2 + 0.55
TOP_EDGE_R   = 0.80
CB_EDGE_R    = 0.40
LUG_JOIN_Z   = 0.0
CB_IN_Z      = -4.80
GASKET_T     = 0.15
SEAT_Z       = CB_IN_Z + GASKET_T
CB_T         = 0.80
CB_BOT_Z     = CB_IN_Z - CB_T             # -4.35
CASE_BOT_Z   = CB_BOT_Z
BORE_D       = 36.70   # the movement fits the case bore directly
LIP_BORE_D   = 38.00   # wider bore behind it for the back's lip

# ---------------- Two-part snap case ----------------
CB_STYLE     = "plug"
UNDERCUT, UNDERCUT_H, UNDERCUT_SHAPE = 1.87, 2.00, "chamfer"   # starts at Z -3.60; leaves 0.5 of wall at the movement's back edge
PLUG_SPLIT_Z = -3.95                      # joint, up in the chamfer: the back is a shallow cup round the movement
PLUG_EDGE_LAND = 0.25
PLUG_IN_R    = 18.38                      # lip 0.59 thick, 0.08 clear of the movement
RING_BOT_Z   = -2.30                      # lip top
ORING_CS, ORING_GROOVE_D = 0.40, 0.32
ORING_W, ORING_ON_FLANGE = 0.45, True
# Three spring fingers cut in the lip, each with a short ridge at its free end that clicks into a groove in the bore.
# grip = how far each ridge has to spring in (radius). A finger is a small cantilever along the lip:
# strain = 1.5 * grip * lip thickness / length^2 = 0.12 % at 6.0 to the ridge, so 316L stays springy (about 250 MPa).
SNAP = dict(z=-2.67, h=0.34, grip=0.05, groove=0.12, angs=(105.0, 225.0, 345.0), span=11.0,
            finger=dict(L=6.0, slot=0.35, slit=0.40, floor=-3.40, drop=0.08),
            pin=(225.0, 20.30, 0.80, 0.35),        # key: angle, radius, diameter, height
            stem_w=2.70, stem_drop=0.80,                   # gap in the lip for the winding stem
            knife=(180.0, 5.0, 0.35, 0.45))        # opening notch: angle, width, height, depth
SCREW_ANGS   = ()
SCREW_R      = 0.0
CB_INSET     = 0.90
SCREW_TAP_D, SCREW_CLR_D, SCREW_HEAD_D, SCREW_CB_DEPTH = 0.95, 1.30, 2.00, 0.30

# ---------------- Casing ring + clamps ----------------
RING_ID      = 34.00
SPACER_ID    = RING_ID   # the "ring" is the spacer behind the movement
RING_OD      = MOV_D - 0.10
RING_DIAL_R  = DIAL_POCKET_D / 2
RING_STEP_R  = PLUG_IN_R - 0.10           # inside the lip the ring runs down level with the movement back
CLAMP_T      = 0.20
CLAMP_TAB_R, CLAMP_SCREW_R, CLAMP_TAB_W = 17.90, 17.55, 1.30

# ---------------- Crown ----------------
CROWN_ANG    = MOV_ROT
SCALLOP_R    = 0.0
TUBE_BORE_D  = 2.48    # press fit for a 2.50 tube
CROWN_STYLE  = "cone"  # ANGLE 36 v2's thicker crown, unchanged: a flat fluted cone, a short fluted rim and a flat top
CROWN_D, CROWN_T, CROWN_GAP = 5.40, 2.40, 0.15
CROWN_CONE_L = 1.15
CROWN_CONE_RN = 1.05
CROWN_NECK_D = 1.90
CROWN_NECK_IN = 1.50
CROWN_FLUTES = 30
CROWN_FLUTE_D = 0.40
CROWN_STEM_HOLE_D = 1.00    # opened up for the thicker ST3600 stem — VERIFY
CROWN_STEM_HOLE_DEPTH = 2.90
PRINT_CROWN  = True

# ---------------- Dial, hands ----------------
DIAL_STYLE   = "vintage"
HAND_STYLE   = "dauphine"
DAUPHINE_HOUR, DAUPHINE_MIN = (3.00, 2.70), (2.00, 2.75)   # width at the hole, tail length
DAUPHINE_EDGE_T = 0.05  # ridge 0.20 high, falling to this at the widest point
WORDMARK     = "ANGLE"
LEGEND       = "HAND WOUND"
DIAL_HOLE_D  = 2.50
SEC_HOLE_D   = 1.00
HAND_HOLE_H, HAND_HOLE_M, HAND_HOLE_S = 2.00, 1.15, 0.27   # 6497 sizes — VERIFY
DIAL_HANDPAINT = True
PAINT_DEPTH, PAINT_WIDEN = 0.10, 0.03
R_NUM_V, NUM_SIZE_V = 12.15, 3.25     # numerals: radius, height
SUB_R_V, SUB_NUM_V, SUB_NUM_IN = 3.60, 0.85, 1.12
COLOURWAYS   = {"silver": ("#dcdad3", "#15151a", "#c9b583"),
                "white enamel": ("#f3f0e6", "#15151a", "#c9b583"),
                "black": ("#17171a", "#e2cf9c", "#e2cf9c")}

# ---------------- Look (linear RGB) ----------------
_ST, _GOLD = (0.80, 0.81, 0.82), (0.95, 0.68, 0.34)
_BLACK, _INK, _CREAM = (0.020, 0.020, 0.024), (0.008, 0.008, 0.011), (0.70, 0.55, 0.29)
CASE_RGBA    = (*_ST, 1)
DIAL_RGBA    = (0.68, 0.67, 0.63, 1)
PRINT2_RGBA  = (*_CREAM, 1)
HAND_RGBA    = (*_BLACK, 1)
SEC_HAND_RGBA = (*_BLACK, 1)
FINISH_NAME  = "Silver dial"
FINISH_LABEL = "Look"
_B = {"case": _ST, "caseback": _ST, "crown": _ST}
FINISHES     = {
    "Gold": {"case": _GOLD, "caseback": _GOLD, "crown": _GOLD, "dial": (0.87, 0.84, 0.76),
             "hand_hour": _GOLD, "hand_minute": _GOLD, "hand_seconds": _GOLD},
    "Black dial": {**_B, "dial": (0.010, 0.010, 0.012), "dial_print_primary": _CREAM,
                   "hand_hour": _ST, "hand_minute": _ST, "hand_seconds": _CREAM}}

FILE_TAG     = "ANGLEVINTAGE40"
MOVEMENT_DUMMY_NAME = "movement_st3600_dummy"
VERIFY_ITEMS = [
    "MEASURE ON A REAL ST3600 BEFORE MAKING PARTS",
    "  [ ] Case fitting Ø36.60 and height 4.50",
    "  [ ] Stem axis 1.85 below the dial side; stem thread",
    "  [ ] Centre to small-seconds post (11.00 is an estimate)",
    "  [ ] Hour wheel, cannon pinion and seconds post heights over the plate",
    "  [ ] Hand holes 2.00 / 1.15 / 0.27",
    "  [ ] Dial-foot positions",
    "  [ ] Back rim clear from r 17.0 to 18.25, where the spacer presses"]
DIAL_OPEN_D, WIN_CX, WIN_W, WIN_H = OPEN_D, 0.0, 0.0, 0.0


def cushion_r(theta_deg, a=CUSHION_A, n=CUSHION_N):
    c, s = abs(math.cos(math.radians(theta_deg))), abs(math.sin(math.radians(theta_deg)))
    return a / (c ** n + s ** n) ** (1.0 / n)


VARIANT_ID   = "anglevintage40-st3600"
TITLE        = "ANGLE VINTAGE / SEAGULL ST3600"
SPEC_FILE    = "anglevintage40_st3600_spec.txt"
HAS_DATE     = False
META = {
    "id": VARIANT_ID, "name": "ANGLE VINTAGE", "variant": "Seagull ST3600", "rev": "Rev B", "date": "2026-12-30",
    "status": "Exploration",
    "tagline": "A 40 mm driver's cushion with wire lugs, dauphine hands and a two-part snap case, around the hand-wound Seagull ST3600.",
    "movement_line": "Seagull ST3600 · hand-wound · 21,600 vph · 40 h or more · small seconds at 6, opposite the crown",
    "changes": "ANGLE VINTAGE taken up to 40 mm for the Seagull ST3600. Same two-part snap case, dauphine hands and cone crown. Rev B: a longer slope above and a deeper chamfer below, so the upright side is a third slimmer.",
}
MOVEMENT_INFO = {
    "name": "Seagull ST3600",
    "maker": "Tianjin Seagull · China",
    "story": [
        "The ST3600 is Seagull's version of the Unitas 6497, a large hand-wound movement first made for pocket watches. It has the "
        "same size and layout, with Seagull's own bridges, and runs a little faster than the first 6497.",
        "It is cheap, new and easy to replace, and many people learn watchmaking on one. That makes it a sensible movement for a first "
        "metal case.",
        "Its small seconds sit opposite the stem. Turned 45 degrees, the crown, the 12 and the seconds fall on one diagonal, as on "
        "ANGLE 40 and ANGLE CIRC. The sister calibre ST3620 puts them at 90 degrees instead, which on this dial would be at 3.",
    ],
    "facts": [["Type", "Hand-wound, small seconds"], ["Size", "16½ lignes · Ø36.6 mm"], ["Height", "4.50 mm"], ["Beat", "21,600 vph (3 Hz)"],
              ["Power reserve", "Sellers quote 40 to 56 h"], ["Jewels", "17"], ["Hacking", "No"]],
    "used_by": "Many pilot-style and home-built watches.",
    "sources": [["Ranfft DB: Sea-Gull ST-3600", "https://ranfft.org/caliber/13667-ST-3600"],
                ["Rotate: Seagull ST3600", "https://rotatewatches.com/products/st3600-6497-1-style-movement"]],
}
