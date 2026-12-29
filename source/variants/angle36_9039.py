"""ANGLE 36 v1 (flat sapphire; kept but hidden on the site) — ANGLE 40's 1919-style driver's cushion brought down to 36 mm around the Miyota 9039.

The 9039 is a 26 mm, 3.9 mm automatic (hand-windable, hacking, true no-date). It is turned 45 degrees so its
stem points to the top-right corner, and the dial is turned so 12 sits over the crown, as on ANGLE 40.
There is no small seconds: the 9039 has central sweep seconds, so the 6 returns to the dial and the
seconds hand is a fine needle with a round counterweight. The casing ring doubles as a spacer: it locates
the 26 mm movement and carries the larger 30.4 mm dial on its top face.

Prototype. Every figure marked VERIFY must be checked on a real 9039 before machining.
"""
import math

STYLE        = "cushion"
MOVEMENT     = "Miyota 9039"
MOV_ROT      = 45.0    # movement turned so its stem points to the top-right corner
DIAL_ROT     = -90.0   # dial 12 sits over the stem (crown at 12, like ANGLE 40)

# ---------------- Movement: Miyota 9039 (movement frame: stem along +X) ----------------
MOV_D_CONFIRMED = True   # Ø26.00 overall, Ø25.60 case-fitting (Miyota drawing 903900C0)
MOV_D        = 26.00
MOV_H        = 3.90
POST_TOP_Z   = 5.64 - MOV_H   # total height with hand posts 5.64 -> 1.74 above the plate (Miyota)
STEM_Z       = -1.53   # stem axis 1.53 below the dial side (Miyota drawing 903900C0)
STEM_CONFIRMED = True
SEC_OFF      = 0.0     # central seconds
CLAMP_ANGS   = (-20.0, 152.0)  # casing-clamp screws CS1 / CS2 at R11.80 (Miyota drawing 903900C0; clamps 082-060)

# ---------------- Case plan (case frame: strap along Y) ----------------
CUSHION_A    = 18.00   # 36.0 mm across the flats
CUSHION_N    = 3.40   # squarer cushion, closer to the 1919/1921 case (was 2.8)
LUG_W        = 18.00
LUG_STYLE    = "solid"
LUG_T        = 2.40
LUG_ROOT_Y   = 15.00   # lug flank starts inside the cushion
BAR_Y        = 20.35   # spring-bar centre (Ø1.5 bars): 1.6 mm strap gap past the cushion bulge at 12/6
LUG_TIP_R    = 1.70    # half-round tip, concentric with the bar hole
BAR_HOLE_D   = 1.00    # drilled through for 18 mm x 1.5 bars (0.8 tips)
SPRING_BAR_D = 1.50
LUG_EDGE_R   = 0.45
L2L          = 2 * (BAR_Y + LUG_TIP_R)    # 44.1
CB_EDGE_R    = 0.55
TOP_EDGE_R   = 0.40
BEZEL_STYLE  = "slope"  # one broad polished slope from the case edge to a round lip at the crystal (was a stepped tier)
BEZEL_INSET  = 0.12     # slope base just inside the case side
BEZEL_BASE_DROP = 0.70  # ...and 0.7 below the case top, so it emerges just inside the rounded edge
BEZEL_LIP    = 0.70     # flat lip round the crystal
BEZEL_EDGE_R = 0.30
BEZEL_TO_EDGE = True   # the slope starts at the case edge: side flows straight into the slope
BEZEL_R      = CUSHION_A - BEZEL_INSET

# ---------------- Heights (Z0 = dial-side face of the 9039 main plate) ----------------
DIAL_T       = 0.65    # custom printed dial (Miyota standard: 0.40)
DIAL_D       = 30.40   # larger than the movement: carried by the movement and the ring's top face
# Miyota frame drawing 903900C0, above the dial seat: hour wheel top 0.90, cannon pinion 1.30, seconds 1.75.
# Hands re-seated for the 0.65 dial: hour 0.15 over the dial, minute 0.15 over the hour, seconds not moved.
HOUR_Z, MIN_Z, SEC_Z = 0.80, 1.15, 1.62
HAND_T       = 0.20
HAND_HUB_H   = 0.03    # flat hubs: keeps the hour hand clear of the minute hand (was 0.10)
SEC_PIPE_H   = 0.18    # seconds-hand pipe below the plate
HAND_CLEARANCE = 0.40  # Miyota minimum, hand to crystal
SHOULDER_Z   = 0.75    # 0.10 over the dial, so a slightly thick print is not pinched (was 0.45)
OPEN_D       = 28.80
REHAUT_D     = 29.20
CRYSTAL_D    = 30.00   # stock flat sapphire 30.0 x 1.5
CRYSTAL_T    = 1.50
CRYSTAL_Z    = round(SEC_Z + HAND_T + HAND_CLEARANCE, 2)   # 2.22
CRYSTAL_BORE_D = 30.40
BEZEL_TOP_Z  = CRYSTAL_Z + CRYSTAL_T + 0.10    # 3.82
MID_TOP_Z    = 1.90   # lower case top, so the slope rises 1.9 to the crystal
LUG_JOIN_Z   = MID_TOP_Z - TOP_EDGE_R - 0.20
BAR_Z        = -3.40   # lug tips turned down 10° so the watch sits into the wrist (tip bottom at the case back)
LUG_DROOP    = 10.0
LUG_PIVOT_Y, LUG_PIVOT_Z = 17.20, 1.30   # the turn happens at the case edge, at the lug-top join
ROTOR_GAP    = 0.40                            # Miyota: 0.40 min clearance behind the movement (rotor)
CB_IN_Z      = -MOV_H - ROTOR_GAP              # -4.30: nothing but air behind the rotor
GASKET_T     = 0.15
SEAT_Z       = CB_IN_Z + GASKET_T              # -4.15
CB_T         = 0.80
CB_BOT_Z     = CB_IN_Z - CB_T                  # -5.10
CASE_BOT_Z   = CB_BOT_Z
BORE_D       = 31.60

# ---------------- Casing ring (spacer) + clamps ----------------
RING_ID      = MOV_D + 0.06
RING_OD      = BORE_D - 0.10
RING_DIAL_R  = DIAL_D / 2 + 0.05   # the dial sits on the ring's top face, inside its lip
RING_STEP_R  = RING_ID / 2 + 1.00  # clamp groove depth (to Ø28.06)
CLAMP_T      = 0.30
CLAMP_TAB_R, CLAMP_SCREW_R, CLAMP_TAB_W = 12.70, 11.80, 2.20
CLAMP_LEDGE_Z = -1.18   # Miyota clamps sit 1.18 below the dial side (section CS1/CS2), far from the rotor
CLAMP_GROOVE_H = 0.45   # internal groove in the ring for the clamp tabs
RING_RELIEF  = (75.0, 3.20, 13.45)   # "avoid casing holder": rim feature 15° from 12H toward 3H (2.5 wide, 0.1 proud)

# ---------------- Caseback ----------------
CB_INSET     = 0.90
SCREW_R      = 17.20
SCREW_ANGS   = (45.0, 135.0, 225.0, 315.0)   # one in each corner; the crown-corner screw sits under the crown tube
SCREW_TAP_DEPTH = 1.00  # blind: leaves steel between the crown-corner hole and the tube bore
SCREW_TAP_D, SCREW_CLR_D, SCREW_HEAD_D, SCREW_CB_DEPTH = 0.75, 1.10, 1.80, 0.35   # M1.0

# ---------------- Crown ----------------
CROWN_ANG    = MOV_ROT
SCALLOP_R    = 0.0
TUBE_BORE_D  = 2.48    # press fit for a 2.50 tube; 9039 stem thread Ø0.90 (tap 10)
CROWN_STEM_HOLE_D = 0.75      # blind hole for the Ø0.90 stem thread (thread in, or drill 1.0 and glue)
CROWN_STEM_HOLE_DEPTH = 2.90  # from the end of the neck; leaves 0.65 under the flat top
CROWN_D, CROWN_T, CROWN_GAP = 5.40, 1.90, 0.45   # flat cone crown close to the corner
CROWN_STYLE  = "cone"   # flat fluted cone from the slim neck to a short fluted rim, flat top
CROWN_CONE_L = 1.15
CROWN_CONE_RN = 1.05
CROWN_NECK_D = 1.90     # slim visible neck across the gap
CROWN_FLUTES = 30
CROWN_FLUTE_D = 0.40

# ---------------- Dial, hands ----------------
DIAL_STYLE   = "1919"
HAND_STYLE   = "heart"
WORDMARK     = "ANGLE"
LEGEND       = "AUTOMATIC"
DIAL_HOLE_D  = 2.00    # Miyota dial drawing 903900D0 (Ø2.00 ±0.04)
SEC_HOLE_D   = 0.0
DIAL_FEET    = ((11.85, 2.83), (-11.60, -3.76))   # DH11 / DH12, Miyota dial drawing 903900D0 (movement frame)
DIAL_FOOT_D, DIAL_FOOT_L = 0.70, 1.60             # Ø0.70 feet, 1.5-1.7 long; fixed by the side screws DS1 / DS2
HAND_HOLE_H, HAND_HOLE_M, HAND_HOLE_S = 1.52, 1.00, 0.17   # Miyota
HOUR_LEN, MIN_LEN, SEC_LEN, SEC_TAIL = 8.90, 12.90, 13.00, 3.00
SUB_R_1919   = 0.0
R_NUM_1919   = 10.64
NUM_SIZE_1919 = 3.07   # first cut 3.66, then -30% (2.56), then +20%
NUM_CONDENSE_1919 = 0.80
NUM_OUTLINE_1919 = 0.15
DIAL_HANDPAINT = True   # extra dial with the print sunk in, for hand painting
PAINT_DEPTH  = 0.10     # recess depth (numeral fills half this); 0.30 left under it
PAINT_WIDEN  = 0.03     # hairlines widened by this per side so they print

# ---------------- Look (linear RGBA for the web model) ----------------
CASE_RGBA    = (0.95, 0.68, 0.34, 1)
DIAL_RGBA    = (0.86, 0.85, 0.82, 1)
PRINT2_RGBA  = (0.66, 0.36, 0.13, 1)
HAND_RGBA    = (0.012, 0.014, 0.022, 1)
SEC_HAND_RGBA = (0.012, 0.014, 0.022, 1)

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

FILE_TAG     = "ANGLE36"
VERIFY_ITEMS = [
    "FROM MIYOTA'S DRAWINGS 903900C0 / 903900D0 (frame for case, dial)",
    "  [x] Ø26.00 overall, Ø25.60 case fitting; stem axis 1.53",
    "  [x] Clamp screws CS1 / CS2 at R11.80 (-20°, 152°); tabs 1.18 deep",
    "  [x] Dial feet Ø0.70 at DH11 / DH12; centre hole Ø2.00",
    "  [x] Rim relief 15° from 12H (avoid casing holder)",
    "STILL TO CONFIRM",
    "  [ ] Hand seat heights with the hand supplier",
    "  [ ] Clamp tab thickness and groove fit on a real 082-060",
    "  [ ] Stem length for the 4.1 mm wall + tube + crown gap",
    "  [ ] Rotor spins freely with the caseback closed"]
MOVEMENT_DUMMY_NAME = "movement_miyota9039_dummy"

DIAL_OPEN_D, WIN_CX, WIN_W, WIN_H = OPEN_D, 0.0, 0.0, 0.0


def cushion_r(theta_deg, a=CUSHION_A, n=CUSHION_N):
    c, s = abs(math.cos(math.radians(theta_deg))), abs(math.sin(math.radians(theta_deg)))
    return a / (c ** n + s ** n) ** (1.0 / n)


VARIANT_ID   = "angle36-9039"
TITLE        = "ANGLE 36 v1 / MIYOTA 9039"
SPEC_FILE    = "angle36_9039_spec.txt"
HAS_DATE     = False
META = {
    "id": VARIANT_ID, "name": "ANGLE 36 v1", "hidden": True, "variant": "Miyota 9039", "rev": "Rev C", "date": "2026-12-29",
    "status": "Prototype",
    "tagline": "ANGLE 40 at 36 mm: crown and 12 on the top-right corner, central seconds. About 9 mm.",
    "movement_line": "Miyota 9039 · automatic, hand-windable · 28,800 vph · about 42 h · hacking · no date",
    "changes": "ANGLE 40 brought down to a 36 mm cushion around the Miyota 9039: central seconds instead of the "
               "small seconds, a spacer casing ring carrying a 30.4 mm dial, 18 mm solid lugs, M1.0 caseback screws. Rev B: takes a 0.65 mm custom dial. Rev C: STEP files rebuilt for strict CAD programs.",
}


MOVEMENT_INFO = {
    "name": "Miyota 9039",
    "maker": "Miyota, part of Citizen Watch Co. · Japan",
    "story": [
        "Miyota is named after the town of Miyota in Nagano, where Citizen opened a movement factory in 1959. "
        "It became a separate brand selling movements to other watchmakers in 1980, and today it powers a large "
        "share of the world's independent and microbrand watches.",
        "The 9000 family arrived in 2009 with the calibre 9015. Miyota describes it as its first new mechanical "
        "movement in about 30 years, and it was a slimmer, faster-beating step up from the long-running 8200 series.",
        "The 9039 is the no-date member of the family, added around 2018. It keeps the 9015's 3.9 mm height and "
        "4 Hz beat, but has no date wheel at all, so there's no phantom crown position, and it uses a lower hand "
        "stack. That lower stack is what lets ANGLE 36 v1 stay under 9 mm with a 0.40 mm air gap behind the rotor.",
        "Miyota supplies the 9000 family with a plastic or metal movement holder and offers a pair of casing clamps "
        "(082-060) as an option. The dial is fixed by two screws in the side of the movement. ANGLE 36 v1 uses its own "
        "brass spacer ring with the optional clamps.",
    ],
    "photos": [
        ["movements/miyota-9039-dial-side.jpg", "Dial side: the hand posts and the plate the dial sits on"],
        ["movements/miyota-9039-rotor-side.jpg", "Back: the rotor, balance and the Miyota 9039 engraving"],
    ],
    "photo_credit": "Photos: Miyota",
    "facts": [
        ["Introduced", "About 2018 (9015 base: 2009)"],
        ["Type", "Automatic, hand-winding, hacking"],
        ["Size", "11½ lignes · Ø26.0 mm"],
        ["Height", "3.90 mm"],
        ["Beat", "28,800 vph (4 Hz)"],
        ["Power reserve", "About 42 h"],
        ["Jewels", "24"],
        ["Crown positions", "2 (wind, set)"],
        ["Clearance", "0.40 mm min. behind the movement and above the hands (Miyota)"],
    ],
    "used_by": "Baltic, Traska, Aquascaphe and many other independent brands.",
    "sources": [
        ["Miyota: Caliber 90 series", "https://miyotamovement.com/cal90series/"],
        ["Caliber Corner: Miyota 9039", "https://calibercorner.com/miyota-caliber-9039/"],
        ["Fratello: Miyota and its movements", "https://www.fratellowatches.com/a-closer-look-at-miyota-and-its-movements-for-microbrands/"],
        ["Miyota: 9015 parts list (casing clamps 082-060)", "https://miyotamovement.com/uploads/product/product_nMFuXZt6GLmVRPN9j3.pdf"],
        ["Monochrome: Miyota 9015 deconstructed", "https://monochrome-watches.com/miyota-9015-automatic-movement-deconstruction-history-miyota-manufacture-technical-perspective"],
    ],
}
