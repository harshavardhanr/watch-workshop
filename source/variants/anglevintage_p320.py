"""ANGLE VINTAGE — a 1920s-style driver's cushion around a vintage Peseux 320 (hand-wound, small seconds).

The ANGLE layout (crown in the corner, 12 beside it) with the parts of the period: wire lugs, ANGLE 36 v2's cone crown, a high
domed acrylic, dauphine hands and a two-part snap case. The case, bezel and lugs are one piece; the back is a lid whose
lip clicks into the bore. No screws. The Peseux has its seconds at 90 degrees to the stem, so on this turned dial they sit at 3.

Ranfft's figures: 23.70 overall, 23.30 case fitting, 3.10 high, stem T 1.50, F 1.00, hands 1.30 / 0.80 / 0.21.
Everything marked VERIFY must be measured on a real movement.
"""
import math

STYLE        = "cushion"
MOVEMENT     = "Peseux 320"
MOV_ROT      = 45.0    # stem to the top-right corner
DIAL_ROT     = -90.0   # 12 beside the crown
SEC_ANG      = 0.0     # small seconds at the dial's 3 (dial frame, degrees from 3 o'clock)

# ---------------- Movement (movement frame: stem along +X) ----------------
MOV_D        = 23.30
MOV_FLANGE   = dict(D=23.70, H=1.00)   # rim on the dial side — VERIFY
MOV_D_CONFIRMED = True
MOV_H        = 3.10
POST_TOP_Z   = 1.55    # VERIFY
STEM_Z       = -1.50   # VERIFY which face it is measured from
SEC_OFF      = 6.50    # VERIFY
CLAMP_ANGS   = (125.0, 305.0)          # VERIFY

# ---------------- Case plan (strap along Y) ----------------
CUSHION_A    = 17.00   # 34.0 mm across the flats
CUSHION_N    = 2.80
LUG_STYLE    = "wire"
WIRE_D       = 1.80
LUG_W        = 18.00
LUG_T        = WIRE_D
WIRE_X       = LUG_W / 2 + WIRE_D / 2
WIRE_ROOT_Y, WIRE_ROOT_Z = 14.60, -1.15
WIRE_BAR_Y, WIRE_BAR_Z = 19.50, -2.95
WIRE_RC      = 2.00
WIRE_FLAT    = True    # a flat bent loop, tilted down
BAR_Y, BAR_Z = WIRE_BAR_Y, WIRE_BAR_Z
LUG_TIP_R, BAR_HOLE_D = WIRE_D / 2, 0.0
LUG_EDGE_R   = 0.0
L2L          = 2 * (WIRE_BAR_Y + WIRE_D / 2)     # 40.8

# ---------------- Heights (Z0 = dial-side face of the main plate) ----------------
DIAL_T       = 0.65    # custom printed dial
DIAL_D       = 27.40
HOUR_Z, MIN_Z, SEC_Z = 0.85, 1.17, 0.52   # VERIFY; the seconds hand runs 0.13 below the hour hand
SUB_SINK     = 0.25    # small-seconds dial sunk into the 0.65 dial, leaving 0.40 under it
HAND_T       = 0.20
HAND_HUB_H   = 0.03
HAND_HUB_INSET = 0.02
HOUR_LEN, MIN_LEN, SEC_LEN, SEC_TAIL = 7.60, 11.70, 2.35, 0.80
SHOULDER_Z   = 0.75
OPEN_D       = 26.60
REHAUT_D     = 26.61
CRYSTAL_STYLE = "dome"
CRYSTAL_DOME = dict(D=28.5, H=2.60, E=0.90, T=1.00, W=0.60)   # high period dome
CRYSTAL_BORE_D = 28.40
CRYSTAL_D    = CRYSTAL_BORE_D
CRYSTAL_T    = CRYSTAL_DOME["H"]
CRYSTAL_Z    = 1.40
BEZEL_STYLE  = "slope"
BEZEL_TO_EDGE = True
BEZEL_STEP   = dict(w=0.55, h=0.35)       # a fine round step carries the crystal, above the slope
BEZEL_LIP    = 0.85
BEZEL_EDGE_R = 0.20
BEZEL_EDGE_BLEND = (1.10, 0.9, 0.7, 0.5)  # soft, pillow-like edge between side and slope
BEZEL_TOP_Z  = CRYSTAL_Z + CRYSTAL_DOME["E"] + 0.05     # 2.30
MID_TOP_Z    = 0.45
BEZEL_INSET, BEZEL_R = 0.0, CRYSTAL_BORE_D / 2 + 0.55
TOP_EDGE_R   = 0.80
CB_EDGE_R    = 0.40
LUG_JOIN_Z   = 0.0
CB_IN_Z      = -3.60
GASKET_T     = 0.15
SEAT_Z       = CB_IN_Z + GASKET_T
CB_T         = 0.75
CB_BOT_Z     = CB_IN_Z - CB_T             # -4.35
CASE_BOT_Z   = CB_BOT_Z
BORE_D       = 28.40

# ---------------- Two-part snap case ----------------
CB_STYLE     = "plug"
UNDERCUT, UNDERCUT_H, UNDERCUT_SHAPE = 1.90, 1.60, "chamfer"
PLUG_SPLIT_Z = CB_IN_Z                      # joint between the two parts
PLUG_EDGE_LAND = 0.25
PLUG_IN_R    = 13.55                      # lip 0.62 thick
RING_BOT_Z   = -1.95                      # lip top; the casing ring sits on it
ORING_CS, ORING_GROOVE_D = 0.40, 0.32
ORING_W, ORING_ON_FLANGE = 0.45, True
# Three spring fingers cut in the lip, each with a short ridge at its free end that clicks into a groove in the bore.
# grip = how far each ridge has to spring in (radius). A finger is a small cantilever along the lip:
# strain = 1.5 * grip * lip thickness / length^2 = 0.13 % at 6.0 to the ridge, so 316L stays springy (about 250 MPa).
SNAP = dict(z=-2.32, h=0.34, grip=0.05, groove=0.12, angs=(105.0, 225.0, 345.0), span=11.0,
            finger=dict(L=6.0, slot=0.35, slit=0.40, floor=-3.05, drop=0.08),
            pin=(225.0, 16.10, 0.80, 0.35),        # key: angle, radius, diameter, height
            stem_w=2.70,                                   # gap in the lip for the winding stem and crown tube
            knife=(180.0, 5.0, 0.35, 0.90))        # opening notch: angle, width, height, depth
SCREW_ANGS   = ()
SCREW_R      = 0.0
CB_INSET     = 0.90
SCREW_TAP_D, SCREW_CLR_D, SCREW_HEAD_D, SCREW_CB_DEPTH = 0.95, 1.30, 2.00, 0.30

# ---------------- Casing ring + clamps ----------------
RING_ID      = MOV_D + 0.06
RING_OD      = BORE_D - 0.10
RING_DIAL_R  = DIAL_D / 2 + 0.05
RING_STEP_R  = PLUG_IN_R - 0.10           # inside the lip the ring runs down level with the movement back
CLAMP_T      = 0.20
CLAMP_TAB_R, CLAMP_SCREW_R, CLAMP_TAB_W = 11.85, 11.05, 1.90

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
CROWN_STEM_HOLE_D = 0.75
CROWN_STEM_HOLE_DEPTH = 2.90
PRINT_CROWN  = True

# ---------------- Dial, hands ----------------
DIAL_STYLE   = "vintage"
HAND_STYLE   = "dauphine"
DAUPHINE_HOUR, DAUPHINE_MIN = (2.15, 1.95), (1.50, 2.05)   # width at the hole, tail length
DAUPHINE_EDGE_T = 0.05  # ridge 0.20 high, falling to this at the widest point
WORDMARK     = "ANGLE"
LEGEND       = "HAND WOUND"
DIAL_HOLE_D  = 1.90
SEC_HOLE_D   = 1.00
HAND_HOLE_H, HAND_HOLE_M, HAND_HOLE_S = 1.30, 0.80, 0.21
DIAL_HANDPAINT = True
PAINT_DEPTH, PAINT_WIDEN = 0.10, 0.03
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

FILE_TAG     = "ANGLEVINTAGE"
MOVEMENT_DUMMY_NAME = "movement_peseux320_dummy"
VERIFY_ITEMS = [
    "MEASURE ON YOUR OWN PESEUX 320 BEFORE MAKING PARTS",
    "  [ ] Case fitting Ø23.30, rim Ø23.70 and how deep the rim is (1.00)",
    "  [ ] Height 3.10 without the hand posts",
    "  [ ] Stem axis 1.50 below the dial side",
    "  [ ] Centre to small-seconds post (6.50 is an estimate)",
    "  [ ] Hour wheel, cannon pinion and seconds post heights over the plate",
    "  [ ] Hand holes 1.30 / 0.80 / 0.21",
    "  [ ] Dial-foot positions; casing-screw positions",
    "  [ ] Stem length and thread for the crown"]
DIAL_OPEN_D, WIN_CX, WIN_W, WIN_H = OPEN_D, 0.0, 0.0, 0.0


def cushion_r(theta_deg, a=CUSHION_A, n=CUSHION_N):
    c, s = abs(math.cos(math.radians(theta_deg))), abs(math.sin(math.radians(theta_deg)))
    return a / (c ** n + s ** n) ** (1.0 / n)


VARIANT_ID   = "anglevintage-p320"
TITLE        = "ANGLE VINTAGE / PESEUX 320"
SPEC_FILE    = "anglevintage_p320_spec.txt"
HAS_DATE     = False
META = {
    "id": VARIANT_ID, "name": "ANGLE VINTAGE", "variant": "Peseux 320", "rev": "Rev B", "date": "2026-12-30",
    "status": "Exploration", "variant_label": "34 mm · Peseux 320",
    "tagline": "A 34 mm driver's cushion with wire lugs, dauphine hands and a two-part snap case, around a vintage hand-wound Peseux.",
    "movement_line": "Peseux 320 · hand-wound · 18,000 vph · about 47 h · small seconds at 3 on the turned dial",
    "changes": "First exploration: the ANGLE layout in 1920s dress. The case, bezel and lugs are one part and the back snaps on. Rev B: dauphine hands, the cone crown from ANGLE 36 v2 and a sunken seconds dial.",
}
MOVEMENT_INFO = {
    "name": "Peseux 320",
    "maker": "Fabrique d'Ébauches de Peseux · Switzerland",
    "story": [
        "The movement maker in Peseux, near Neuchâtel, was registered in 1923 and joined the Ébauches SA group in the early 1930s, "
        "while carrying on under its own name. The 320 arrived around 1950 and was used by many smaller brands.",
        "It is a flat hand-wound calibre with the small seconds driven straight from the train. It is the same width as the later "
        "ETA/Peseux 7001 and 0.6 mm thicker, so a different casing ring would let this case take the newer movement.",
        "Its seconds sit at 90 degrees to the stem. With the crown in the corner and the 12 beside it, they land at 3.",
    ],
    "facts": [["Introduced", "About 1950"], ["Type", "Hand-wound, small seconds"], ["Size", "10½ lignes · Ø23.3 mm case fitting"],
              ["Height", "3.10 mm"], ["Beat", "18,000 vph (2.5 Hz)"], ["Power reserve", "About 47 h"], ["Jewels", "17 (most)"],
              ["Shock protection", "Incabloc on some, none on others"]],
    "used_by": "Many mid-century dress watches, often under the retailer's own name.",
    "sources": [["Ranfft DB: Peseux 320", "https://ranfft.org/caliber/8869-Peseux-320"],
                ["Caliber Corner: Peseux 320", "https://calibercorner.com/peseux-caliber-320/"],
                ["17jewels.info: Peseux 320", "https://17jewels.info/movements/p/peseux/peseux-320/"]],
}
