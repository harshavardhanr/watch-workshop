"""ANGLE 40 — a 1919-style driver's cushion around the ETA/Unitas 6497-1 (hand-wound, Lepine).

The 6497 is a pocket-watch calibre with the crown at 12 and the small seconds at 6. Turned 45 degrees in
a cushion case, the crown sits at the top-right corner and the crown, the 12 and the seconds form one
diagonal, as on the 1919/1921 cushion watches that inspired it. A modification of CUSHION 35:
same flush caseback, casing ring and clamps, and the same solid lugs (straight flank, round tip around the
spring-bar hole); cushion-shaped stepped bezel; big two-tone numerals and spade hands.

Every 6497 figure marked VERIFY must be checked against ETA's data sheet or a real movement.
"""
import math

STYLE        = "cushion"
MOVEMENT     = "ETA/Unitas 6497-1"
MOV_ROT      = 45.0    # movement turned so its stem points to the top-right corner
DIAL_ROT     = -90.0   # Lepine: dial 12 sits over the stem, small seconds at 6

# ---------------- Movement: ETA/Unitas 6497-1 (movement frame: stem along +X) ----------------
MOV_D_CONFIRMED = True   # 36.60 per ETA, Ranfft and suppliers
MOV_D        = 36.60
MOV_H        = 4.50
POST_TOP_Z   = 1.54    # total height with hand posts 6.04 (supplier data) — VERIFY
STEM_Z       = -1.85   # stem height 1.85 from the dial-side plate face — VERIFY reference face
SEC_OFF      = 11.00   # small-seconds pivot from centre — VERIFY (not published; measure or get ETA sheet)
CLAMP_ANGS   = (90.0, 270.0)   # casing-clamp positions on the movement back — VERIFY on the 6497

# ---------------- Case plan (case frame: strap along Y) ----------------
CUSHION_A    = 21.00   # 42.0 mm across the flats
CUSHION_N    = 2.80
LUG_W        = 20.00
LUG_STYLE    = "solid"
LUG_T        = 2.60
LUG_ROOT_Y   = 17.50   # lug flank starts inside the cushion
BAR_Y        = 23.50   # spring-bar centre (Ø1.78 bars): 1.6 mm strap gap past the cushion bulge at 12/6
LUG_TIP_R    = 1.75    # half-round tip, concentric with the bar hole
BAR_HOLE_D   = 1.10    # drilled through for 20 mm x 1.78 bars
SPRING_BAR_D = 1.78
LUG_EDGE_R   = 0.50
L2L          = 2 * (BAR_Y + LUG_TIP_R)    # 50.5
CB_EDGE_R    = 0.60
TOP_EDGE_R   = 0.80    # middle-case top edge (under the bezel step)
BEZEL_STYLE  = "cushion"
BEZEL_INSET  = 0.90    # stepped cushion bezel, 0.9 inside the middle case
BEZEL_EDGE_R = 1.10
BEZEL_R      = CUSHION_A - BEZEL_INSET   # used in drawings for the bezel outline at the flats

# ---------------- Heights (Z0 = dial-side face of the 6497 main plate) ----------------
DIAL_T       = 0.40
DIAL_D       = 36.50   # sits on the movement, inside the ring lip
HOUR_Z, MIN_Z, SEC_Z = 0.55, 1.05, 0.55   # hand seats (estimates) — VERIFY with the hand supplier
HAND_T       = 0.20
SHOULDER_Z   = 0.45
OPEN_D       = 34.60
REHAUT_D     = 35.00
CRYSTAL_D    = 35.50   # stock flat sapphire 35.5 x 1.8
CRYSTAL_T    = 1.80
CRYSTAL_Z    = 1.90    # 0.36 over the hand posts
CRYSTAL_BORE_D = 35.90
BEZEL_TOP_Z  = CRYSTAL_Z + CRYSTAL_T + 0.10    # 3.80
MID_TOP_Z    = 2.50
LUG_JOIN_Z   = MID_TOP_Z - TOP_EDGE_R - 0.20    # lug flank meets the case side below the rounded top edge
BAR_Z        = -3.60   # lug tips turned down 10° so the watch sits into the wrist
LUG_DROOP    = 10.0
LUG_PIVOT_Y, LUG_PIVOT_Z = 19.60, 1.50   # the turn happens at the case edge, at the lug-top join
CB_IN_Z      = -4.95
GASKET_T     = 0.15
SEAT_Z       = CB_IN_Z + GASKET_T              # -4.80
CB_T         = 0.90
CB_BOT_Z     = CB_IN_Z - CB_T                  # -5.85
CASE_BOT_Z   = CB_BOT_Z
BORE_D       = 38.00

# ---------------- Casing ring + clamps ----------------
RING_ID      = MOV_D + 0.06
RING_OD      = BORE_D - 0.10
RING_DIAL_R  = RING_ID / 2 + 0.02   # the dial (Ø36.5) sits on the movement inside the ring lip
RING_STEP_R  = 18.62
CLAMP_T      = 0.25
CLAMP_TAB_R, CLAMP_SCREW_R, CLAMP_TAB_W = 17.90, 17.55, 1.30

# ---------------- Caseback ----------------
CB_INSET     = 0.90
SCREW_R      = 20.40
SCREW_ANGS   = (45.0, 135.0, 225.0, 315.0)   # one in each corner; the crown-corner screw sits under the crown tube
SCREW_TAP_DEPTH = 1.30  # blind tap drill depth: leaves steel between the crown-corner hole and the tube bore
SCREW_TAP_D, SCREW_CLR_D, SCREW_HEAD_D, SCREW_CB_DEPTH = 0.95, 1.30, 2.00, 0.40   # M1.2

# ---------------- Crown ----------------
CROWN_ANG    = MOV_ROT
SCALLOP_R    = 0.0
TUBE_BORE_D  = 2.48    # press fit for a 2.50 tube (6497 stem thread is Ø1.20)
CROWN_STEM_HOLE_D = 1.00      # blind hole in the crown for the Ø1.20 stem thread (thread in, or drill 1.30 and glue)
CROWN_STEM_HOLE_DEPTH = 3.00  # from the end of the neck; leaves 0.6 under the crown's flat top
CROWN_D, CROWN_T, CROWN_GAP = 6.00, 2.40, 0.45
CROWN_STYLE  = "cone"   # flat fluted cone from the neck to a short fluted rim, flat top (as ANGLE 40 ROUND)
CROWN_CONE_L = 1.55
CROWN_FLUTE_D = 0.45
CROWN_FLUTES = 30

# ---------------- Dial, hands ----------------
DIAL_STYLE   = "1919"
HAND_STYLE   = "heart"
WORDMARK     = "ANGLE"
DIAL_HOLE_D  = 2.50
SEC_HOLE_D   = 1.00
HAND_HOLE_H, HAND_HOLE_M, HAND_HOLE_S = 2.00, 1.15, 0.27   # supplier data
HOUR_LEN, MIN_LEN, SEC_LEN, SEC_TAIL = 10.20, 15.70, 3.90, 1.10
SUB_R_1919   = 4.70
R_NUM_1919   = 12.45
NUM_SIZE_1919 = 4.40   # cap height
NUM_CONDENSE_1919 = 0.80
NUM_OUTLINE_1919 = 0.20

# ---------------- Look (linear RGBA for the web model) ----------------
CASE_RGBA    = (0.95, 0.68, 0.34, 1)    # yellow-gold finish (render); see spec for materials
DIAL_RGBA    = (0.86, 0.85, 0.82, 1)    # white enamel look
PRINT2_RGBA  = (0.66, 0.36, 0.13, 1)    # gold numeral fill and hand fill
HAND_RGBA    = (0.012, 0.014, 0.022, 1) # blackened steel hands
SEC_HAND_RGBA = (0.012, 0.014, 0.022, 1)

FILE_TAG     = "ANGLE40"
MOVEMENT_DUMMY_NAME = "movement_eta6497_dummy"

# compatibility names used by the shared dial_art helpers
DIAL_OPEN_D, WIN_CX, WIN_W, WIN_H = OPEN_D, 0.0, 0.0, 0.0


def cushion_r(theta_deg, a=CUSHION_A, n=CUSHION_N):
    c, s = abs(math.cos(math.radians(theta_deg))), abs(math.sin(math.radians(theta_deg)))
    return a / (c ** n + s ** n) ** (1.0 / n)


VARIANT_ID   = "angle40-6497"
TITLE        = "ANGLE 40 / ETA 6497"
SPEC_FILE    = "angle40_6497_spec.txt"
HAS_DATE     = False
META = {
    "id": VARIANT_ID, "name": "ANGLE 40", "variant": "ETA 6497", "rev": "Rev A", "date": "2026-12-11",
    "status": "Concept",
    "tagline": "1919-style driver's cushion: crown at the top-right corner, 12 and seconds on the diagonal. Hand-wound, 9.7 mm.",
    "movement_line": "ETA/Unitas 6497-1 · hand-wound · Lépine · 18,000 vph · about 46 h · small seconds opposite the crown",
    "changes": "A variation on CUSHION 35 after the 1919 cushion watches: the Lépine 6497 turned 45°, a stepped cushion "
               "bezel, solid lugs with 20 mm spring bars, big two-tone numerals and spade hands.",
}

MOVEMENT_INFO = {
    "name": "ETA/Unitas 6497-1",
    "maker": "Unitas, Tramelan, then ETA (Swatch Group) · Switzerland",
    "story": [
        "Unitas began in Tramelan, in the Swiss Jura, and became part of the A. Reymond group before "
        "joining what is now ETA. Its calibre 6497 dates from about 1950 and was built as a pocket-watch "
        "movement: 16½ lignes, 36.6 mm across, hand-wound.",
        "The 6497 is the Lépine (open-face) version: crown at 12, small seconds at 6. Its twin, the 6498, is "
        "the hunter version with the seconds at 90 degrees to the crown. Large wristwatches made the pair "
        "popular again from the 1990s, and the 6497 is also the standard teaching movement in watchmaking schools.",
        "That Lépine layout is what makes ANGLE 40 possible. The 1919 cushion watches used a small pocket "
        "movement turned in the case, so the crown, the 12 and the seconds line up on a diagonal. The 6497 "
        "does the same thing at wristwatch scale.",
    ],
    "facts": [
        ["Introduced", "About 1950 (Unitas)"],
        ["Type", "Hand-wound, Lépine, small seconds opposite the crown"],
        ["Size", "16½ lignes · Ø36.6 mm"],
        ["Height", "4.50 mm"],
        ["Beat", "18,000 vph (2.5 Hz), 6497-1"],
        ["Power reserve", "About 46 h"],
        ["Jewels", "17"],
        ["Hand holes", "2.00 / 1.15 / 0.27 mm"],
    ],
    "used_by": "Countless pilot's and large-cased watches, many big-crown reissues, and watchmaking schools.",
    "sources": [
        ["ETA: 6497-1 Unitas", "https://www.eta.ch/en/our-products/mechanical-movements/mecaline/eta-mecaline-6497-1-unitas-unavailable"],
        ["Ranfft: Unitas 6497-1", "https://ranfft.org/caliber/10350-Unitas-6497-1"],
        ["Monochrome: History of the 6497 and 6498", "https://monochrome-watches.com/history-eta-unitas-6497-and-6498-hand-wound-lepine-savonette-movements-technical-guide"],
        ["Worn & Wound: Caliber spec, Unitas 6497/6498", "https://wornandwound.com/caliber-spec-unitas-64976498/"],
    ],
}
