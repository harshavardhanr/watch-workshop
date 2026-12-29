"""ANGLE CIRC — the ANGLE layout in a 40 mm round case, around the same ETA/Unitas 6497-1.

Same idea as ANGLE 40: the Lepine 6497 turned 45 degrees so the crown sits at 1:30 with the 12 pointing at it
and the small seconds opposite. The case is round and 40 mm, 2 mm smaller than the cushion. A 36.6 mm
movement leaves only 1.65 mm of wall in a 40 mm circle, so there is no casing ring, no clamps and no
caseback screws: the movement sits straight in the case bore with its dial-side rim on a step, a spacer
presses it up, and a screw-down caseback with a threaded collar closes the case. The bezel slope runs
from the case edge to the crystal, as on ANGLE 36 and ANGLE Q.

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
CLAMP_ANGS   = ()      # no clamps: the spacer and caseback hold the movement
HOLDING      = "spacer"
CB_STYLE     = "thread"  # screw-down caseback with a threaded collar
#   # casing-clamp positions on the movement back — VERIFY on the 6497

# ---------------- Case plan (case frame: strap along Y) ----------------
CUSHION_A    = 20.00   # 40.0 mm round
CUSHION_N    = 2.00    # n = 2: a circle
LUG_W        = 18.00   # 18 mm: with 20 mm lugs the 1:30 crown would touch the top-right lug on a 40 mm circle
LUG_STYLE    = "solid"
LUG_T        = 2.60
LUG_ROOT_Y   = 15.00   # lug flank starts inside the cushion
BAR_Y        = 22.50   # spring-bar centre (Ø1.78 bars): 1.6 mm strap gap past the cushion bulge at 12/6
LUG_TIP_R    = 1.75    # half-round tip, concentric with the bar hole
BAR_HOLE_D   = 1.10    # drilled through for 18 mm x 1.78 bars
SPRING_BAR_D = 1.78
LUG_EDGE_R   = 0.50
L2L          = 2 * (BAR_Y + LUG_TIP_R)    # 48.5
CB_EDGE_R    = 0.60
TOP_EDGE_R   = 0.40    # middle-case top edge (under the bezel step)
BEZEL_STYLE  = "slope"
BEZEL_TO_EDGE = True   # the slope starts at the case edge
BEZEL_LIP    = 0.60
BEZEL_BASE_DROP = 0.70
BEZEL_INSET  = 0.12    # stepped cushion bezel, 0.9 inside the middle case
BEZEL_EDGE_R = 0.30
BEZEL_R      = CUSHION_A - BEZEL_INSET   # used in drawings for the bezel outline at the flats

# ---------------- Heights (Z0 = dial-side face of the 6497 main plate) ----------------
DIAL_T       = 0.40
DIAL_D       = 36.00   # sits on the movement inside its pocket; the movement rim outside it bears on the case step
DIAL_POCKET_D = 36.10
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
LUG_PIVOT_Y, LUG_PIVOT_Z = 17.10, 1.90   # the turn happens at the case edge, at the lug-top join
CB_IN_Z      = -4.80   # caseback floor; a 0.30 spacer between it and the movement back rim
GASKET_T     = 0.15
CASE_BOT_Z   = -4.95   # case bottom face; the caseback flange screws up against it on a flat gasket
SEAT_Z       = CASE_BOT_Z
CB_BOT_Z     = -5.60
CB_T         = CB_IN_Z - CB_BOT_Z
BORE_D       = 36.70   # the movement fits the case bore directly
THREAD_D     = 38.20   # caseback thread M38.2 x 0.5, modelled, 1.15 long (about 2.3 turns)
THREAD_PITCH = 0.50
THREAD_CLR   = 0.04    # radial clearance on each part (0.08 total)
CASE_BOT_EDGE_R = 0.30 # smaller round on the case's bottom edge: keeps wall outside the thread
THREAD_TOP_Z = -3.80
SPACER_ID    = 34.00

# ---------------- Casing ring + clamps ----------------
RING_ID      = SPACER_ID   # the "ring" is the spacer behind the movement
RING_OD      = MOV_D - 0.10
RING_DIAL_R  = DIAL_POCKET_D / 2
RING_STEP_R  = 18.62
CLAMP_T      = 0.25
CLAMP_TAB_R, CLAMP_SCREW_R, CLAMP_TAB_W = 17.90, 17.55, 1.30

# ---------------- Caseback ----------------
CB_INSET     = 0.90
SCREW_R      = 20.40
SCREW_ANGS   = ()      # screw-down caseback, no screws
#   # one in each corner; the crown-corner screw sits under the crown tube
SCREW_TAP_DEPTH = 1.30
SCREW_TAP_D, SCREW_CLR_D, SCREW_HEAD_D, SCREW_CB_DEPTH = 0.75, 1.10, 1.80, 0.30   # M1.0

# ---------------- Crown ----------------
CROWN_ANG    = MOV_ROT
SCALLOP_R    = 0.0
TUBE_BORE_D  = 2.48    # press fit for a 2.50 tube (6497 stem thread is Ø1.20)
CROWN_STEM_HOLE_D = 1.00      # blind hole in the crown for the Ø1.20 stem thread (thread in, or drill 1.30 and glue)
CROWN_STEM_HOLE_DEPTH = 3.00  # from the end of the neck; leaves 0.6 under the crown's flat top
CROWN_D, CROWN_T, CROWN_GAP = 6.00, 2.40, 0.30
CROWN_STYLE  = "cone"   # deep fluted cone from the neck to a short fluted rim, flat top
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
DIAL_HANDPAINT = True   # extra dial with the print sunk in, for hand painting
PAINT_DEPTH  = 0.10     # recess depth (numeral fills half this); 0.30 left under it
PAINT_WIDEN  = 0.03     # hairlines widened by this per side so they print

# ---------------- Look (linear RGBA for the web model) ----------------
CASE_RGBA    = (0.80, 0.81, 0.82, 1)    # polished steel (render)
DIAL_RGBA    = (0.86, 0.85, 0.82, 1)    # white enamel look
PRINT2_RGBA  = (0.023, 0.069, 0.275, 1) # blued-steel numeral fill and hand fill, to go with the steel case
COLOURWAYS   = {"white enamel": ("#f4f2ec", "#1b1712", "#2a4a8f"),
                "silver": ("#e3e3df", "#161616", "#2a4a8f"),
                "black": ("#18181a", "#e4e4e2", "#8fa6d4")}
HAND_RGBA    = (0.012, 0.014, 0.022, 1) # blackened steel hands
SEC_HAND_RGBA = (0.012, 0.014, 0.022, 1)

FILE_TAG     = "ANGLECIRC"
MOVEMENT_DUMMY_NAME = "movement_eta6497_dummy"
VERIFY_ITEMS = [
    "VERIFY ON A REAL 6497-1 / ETA DATA SHEET BEFORE CUTTING METAL",
    "  [x] Mounting diameter 36.60, height 4.50",
    "  [ ] Stem axis 1.85 below the dial-side plate face",
    "  [ ] Small seconds 11.00 from centre (opposite the crown)",
    "  [ ] Hand holes 2.00 / 1.15 / 0.27 and seat heights",
    "  [ ] Dial-side rim free for a 0.25 band on the case step",
    "  [ ] Movement back flat for the spacer (r 17.0 to 18.25)",
    "  [ ] Dial-foot positions (dial Ø36.0)",
    "  [ ] Stem length for a 1.65 mm wall + tube + crown gap",
    "  [ ] Caseback thread with the case maker (M38.2 x 0.5)"]

# compatibility names used by the shared dial_art helpers
DIAL_OPEN_D, WIN_CX, WIN_W, WIN_H = OPEN_D, 0.0, 0.0, 0.0


def cushion_r(theta_deg, a=CUSHION_A, n=CUSHION_N):
    c, s = abs(math.cos(math.radians(theta_deg))), abs(math.sin(math.radians(theta_deg)))
    return a / (c ** n + s ** n) ** (1.0 / n)


VARIANT_ID   = "anglecirc-6497"
TITLE        = "ANGLE CIRC / ETA 6497"
SPEC_FILE    = "anglecirc_6497_spec.txt"
HAS_DATE     = False
META = {
    "id": VARIANT_ID, "name": "ANGLE CIRC", "variant": "ETA 6497", "rev": "Rev B", "date": "2026-12-29",
    "status": "Prototype",
    "tagline": "The ANGLE layout in a 40 mm round steel case: crown at 1:30, 12 and seconds on the diagonal. Hand-wound, 9.4 mm.",
    "movement_line": "ETA/Unitas 6497-1 · hand-wound · Lépine · 18,000 vph · about 46 h · small seconds opposite the crown",
    "changes": "ANGLE 40 taken into a 40 mm round steel case, with a cone crown: the movement straight in the case bore on a spacer, a screw-down caseback, "
               "and a bezel slope from the case edge to the crystal. Rev B: STEP files rebuilt for strict CAD programs.",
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
        "That Lépine layout is what makes the ANGLE 40 watches possible. The 1919 cushion watches used a small pocket "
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
