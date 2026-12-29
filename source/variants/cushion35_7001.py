"""CUSHION 35 — cushion-case dress watch around the ETA/Peseux 7001 (hand-wound, small seconds).

Conventional layout: 12 at the top, crown at 3, small seconds at 6. (Rev A turned the movement
45 degrees as a driver's watch; Rev B squares it up.)

Lessons carried over from FIELD 38 / FORME 36:
  - every edge softened, modest radii (0.4-0.5 on lugs, 1.0 cushion top edge), no sharp tips
  - spring-bar holes concentric with the half-round lug tips, 1.3 mm of steel all round
  - lug tops run into the case side below the top edge, so the cushion's rim is unbroken
  - caseback flush in a recess; screws in the cushion's corners, heads well inside
  - movement held by a casing ring + clamps (not clamped through the dial), dial sits free
  - standard round sapphire with a gasket, so the crystal is a stock part, not a custom cut
Every 7001 figure marked VERIFY must be checked against ETA's casing drawing or a real movement.
"""
import math

STYLE        = "cushion"
MOVEMENT     = "ETA/Peseux 7001"
MOV_ROT      = 0.0     # movement square in the case: crown at 3, small seconds at 6

# ---------------- Movement: ETA 7001 (movement frame: stem along +X, 12 o'clock +Y) ----------------
MOV_D        = 23.30   # mounting diameter — VERIFY (some sources quote 23.7 overall)
MOV_H        = 2.50
POST_TOP_Z   = 1.24    # hand posts above the plate
STEM_Z       = -1.25   # stem axis below the dial-side plate face — VERIFY reference face
SEC_OFF      = 6.40    # small-seconds pivot below centre — VERIFY before ordering dials
CLAMP_ANGS   = (125.0, 305.0)   # casing-clamp screw positions on the movement back — VERIFY on the 7001

# ---------------- Case plan (case frame: strap along Y) ----------------
CUSHION_A    = 17.50   # half-width across the flats -> 35.0 mm cushion
CUSHION_N    = 2.80    # superellipse exponent: 2 = circle, higher = squarer
LUG_W        = 18.00
LUG_T        = 2.50    # lug thickness (each)
BAR_Y        = 19.85   # spring-bar centre: 1.6 mm strap gap past the cushion bulge at 12/6
LUG_TIP_R    = 1.75    # half-round lug tip, concentric with the bar hole
BAR_HOLE_D   = 1.00    # drilled through for 1.5 mm bars with 0.8 tips (0.1 play)
L2L          = 2 * (BAR_Y + LUG_TIP_R)          # 42.7
LUG_EDGE_R   = 0.45
CB_EDGE_R    = 0.60    # case bottom edge
TOP_EDGE_R   = 1.00    # cushion top edge
BEZEL_R      = 15.50   # raised round bezel, Ø31.0

# ---------------- Heights (Z0 = dial-side face of the 7001 main plate) ----------------
DIAL_T       = 0.40
DIAL_D       = 27.00
HOUR_Z, MIN_Z, SEC_Z = 0.50, 0.92, 0.50   # hand-plate seats (estimates) — VERIFY with the hand maker
HAND_T       = 0.20
HAND_HUB_INSET = 0.02   # hub just inside the outline, so no hair-thin edges are made
SHOULDER_Z   = 0.45    # case shoulder the casing ring bears on; dial top is 0.05 below (dial not clamped)
OPEN_D       = 26.20   # visible dial at the shoulder
REHAUT_D     = 26.80   # opening at the crystal seat (shallow conical rehaut)
CRYSTAL_D    = 28.00   # stock round flat sapphire 28.0 x 1.5
CRYSTAL_T    = 1.50
CRYSTAL_Z    = 1.60    # 0.36 over the hand posts
CRYSTAL_BORE_D = 28.40 # 0.2 radial crystal gasket (press fit)
BEZEL_TOP_Z  = CRYSTAL_Z + CRYSTAL_T + 0.10    # 3.20, crystal sits 0.1 below the bezel top
MID_TOP_Z    = 2.20    # cushion top surface
LUG_JOIN_Z   = MID_TOP_Z - TOP_EDGE_R - 0.20    # lug top meets the case side below the rounded top edge
BAR_Z        = -2.05   # lug tips turned down 10° so the watch sits into the wrist (tip bottom at the case back)
LUG_DROOP    = 10.0
LUG_PIVOT_Y, LUG_PIVOT_Z = 16.00, 1.00   # the turn happens at the case edge, at the lug-top join
CB_IN_Z      = -2.95   # caseback inner face = casing ring bottom
GASKET_T     = 0.15
SEAT_Z       = CB_IN_Z + GASKET_T                # -2.80 recess floor
CB_T         = 0.85
CB_BOT_Z     = CB_IN_Z - CB_T                    # -3.80, flush with the case bottom
CASE_BOT_Z   = CB_BOT_Z
BORE_D       = 28.40   # back bore for the casing ring (ring + dial go in from the back)

# ---------------- Casing ring (movement holder) + clamps ----------------
RING_ID      = MOV_D + 0.06
RING_OD      = BORE_D - 0.10
RING_DIAL_R  = DIAL_D / 2 + 0.08   # dial pocket in the ring top
RING_STEP_R  = 13.00               # inside this the ring back is flush with the movement back
CLAMP_T      = 0.25

# ---------------- Caseback ----------------
CB_INSET     = 1.60    # caseback outline = cushion outline inset by this
SCREW_R      = 15.55
SCREW_ANGS   = (45.0, 135.0, 225.0, 315.0)    # in the cushion's corners, where there is most steel
SCREW_TAP_D, SCREW_CLR_D, SCREW_HEAD_D, SCREW_CB_DEPTH = 0.95, 1.30, 2.00, 0.40   # M1.2

# ---------------- Crown ----------------
CROWN_ANG    = MOV_ROT  # crown direction in the case frame
SCALLOP_R    = 0.0     # no scallop: the crown sits against the flat side at 3
TUBE_BORE_D  = 1.98    # press fit for a 2.00 tube — VERIFY tube for the 7001 stem
CROWN_D, CROWN_T, CROWN_GAP = 4.20, 2.30, 0.30

# ---------------- Dial openings, hands ----------------
DIAL_HOLE_D  = 1.90
SEC_HOLE_D   = 1.00
HAND_HOLE_H, HAND_HOLE_M, HAND_HOLE_S = 1.30, 0.80, 0.17   # VERIFY 7001 hand sizes with the supplier
HOUR_LEN, MIN_LEN, SEC_LEN, SEC_TAIL = 7.20, 11.40, 2.40, 0.75


# build/art options (CUSHION 40 overrides these)
FILE_TAG     = "CUSHION35"
WORDMARK     = "CUSHION"
DIAL_ROT     = 0.0        # dial relative to the movement (deg)
DIAL_STYLE   = "classic"  # railway track, Cardo 12/3/9, batons
HAND_STYLE   = "leaf"
BEZEL_STYLE  = "round"
LUG_STYLE    = "solid"
CLAMP_TAB_R, CLAMP_SCREW_R, CLAMP_TAB_W = 11.85, 11.25, 1.9
MOVEMENT_DUMMY_NAME = "movement_eta7001_dummy"

# compatibility names used by the shared dial_art helpers
DIAL_OPEN_D, WIN_CX, WIN_W, WIN_H = OPEN_D, 0.0, 0.0, 0.0


def cushion_r(theta_deg, a=CUSHION_A, n=CUSHION_N):
    c, s = abs(math.cos(math.radians(theta_deg))), abs(math.sin(math.radians(theta_deg)))
    return a / (c ** n + s ** n) ** (1.0 / n)


# ---------------- Variant identity ----------------
VARIANT_ID   = "cushion35-7001"
TITLE        = "CUSHION 35 / ETA 7001"
SPEC_FILE    = "cushion35_7001_spec.txt"
HAS_DATE     = False
META = {
    "id": VARIANT_ID, "name": "CUSHION 35", "variant": "ETA 7001", "rev": "Rev C", "date": "2026-12-29",
    "status": "Concept", "tagline": "Cushion-case dress watch with a round bezel, crown at 3, small seconds at 6. Hand-wound, 7.0 mm.",
    "movement_line": "ETA/Peseux 7001 · hand-wound · 21,600 vph · about 42 h · small seconds at 6",
    "changes": "Rev B: movement squared up (crown at 3, seconds at 6), corner scallop and caseback notch removed, "
               "caseback screws moved to the corners. Casing ring and clamps, stock round sapphire, flush caseback. Rev C: STEP files rebuilt for strict CAD programs.",
}

from variants.forme36_7001 import MOVEMENT_INFO as _MI
MOVEMENT_INFO = dict(_MI)
MOVEMENT_INFO["story"] = _MI["story"][:2] + [
    "At 23.3 mm wide and 2.5 mm thick, with small seconds at 6, it sits in a casing ring inside the 35 mm "
    "cushion and keeps the watch at 7.0 mm. Being hand-wound, there is no rotor: you wind it at the crown "
    "at 3 each morning.",
]
