"""ARC 38 MONO — retrograde hours and minutes on one fan, with long coaxial hands, on the Miyota 9039.

The single-fan sibling of ARC 38, in the same case. Both hands share one pivot 10 mm below centre, near 6
o'clock, and sweep one 90-degree fan across the upper half of the dial: minutes on the outer track (18 mm
hand), hours on the inner track (15 mm hand). Both fly back to the left: minutes on the hour, hours at 12.
Seconds on a disc behind a round aperture at the centre; the hands pass over it.

Ideas borrowed from the Ōtsuka Lōtec No. 6 and adapted: coaxial hands pivoted near the edge (long hands,
a lower gear ratio: 90 degrees of hand from 15 degrees of lever), and long wire return springs clamped in
blocks (tunable, nearly even force).

The 9039 stays standard. The module (retro.py) has two trains on one pivot:
  - minute: a snail on the cannon pinion; a lever below it (pin reaching up) whose sector turns a 12-tooth
    pinion low on the minute arbor;
  - hour: a larger snail on the hour pipe; a lever above the minute snail (pin reaching down past the
    minute snail's edge) whose sector turns a 14-tooth pinion on the hour pipe, which runs on the minute
    arbor; one bridge carries the pipe.

Concept, Rev A. Gear teeth are simple trapezoids (module 0.10) for fit and display. Figures marked VERIFY
are to be checked on a real 9039.
"""
import math

STYLE        = "cushion"
DISPLAY      = "retro"
MOVEMENT     = "Miyota 9039"
MOV_ROT      = 0.0     # stem at 3
DIAL_ROT     = 0.0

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
CUSHION_A    = 19.00   # 38.0 mm across the flats
CUSHION_N    = 2.70    # rounder, TV-screen cushion (ANGLE 36 is 3.40)
LUG_W        = 20.00
LUG_STYLE    = "solid"
LUG_T        = 2.80
LUG_ROOT_Y   = 16.00
BAR_Y        = 21.35   # 1.6 mm strap gap past the cushion bulge
LUG_TIP_R    = 1.70
BAR_HOLE_D   = 1.00
SPRING_BAR_D = 1.50
LUG_EDGE_R   = 0.45
L2L          = 2 * (BAR_Y + LUG_TIP_R)    # 46.1
CB_EDGE_R    = 0.55
TOP_EDGE_R   = 0.70    # soft edge round the flat top
BEZEL_STYLE  = "round" # raised round bezel on a flat cushion top
BEZEL_R      = 17.20

# ---------------- Heights (Z0 = dial-side face of the 9039 main plate) ----------------
HOUR_Z, MIN_Z, SEC_Z = 0.50, 0.92, 1.62   # 9039 hand-fitting seats: hour-drive wheel, snail, seconds disc — VERIFY
HAND_T       = 0.20
SEC_PIPE_H   = 0.18
HAND_CLEARANCE = 0.40
DIAL_Z       = 1.85    # dial raised over the module (normally on the movement at Z0)
DIAL_SEAT_Z  = DIAL_Z
DIAL_T       = 0.35
DIAL_D       = 31.00
SHOULDER_Z   = DIAL_Z + DIAL_T + 0.05      # 2.25
HOUR_HAND_Z  = DIAL_Z + DIAL_T + 0.15      # hour hand 0.15 above the dial
MIN_HAND_Z   = HOUR_HAND_Z + 0.30          # minute hand above it on the same pivot
OPEN_D       = 29.60
REHAUT_D     = 30.40
CRYSTAL_D    = 31.00   # stock flat sapphire 31.0 x 1.5
CRYSTAL_T    = 1.50
CRYSTAL_Z    = round(MIN_HAND_Z + HAND_T + 0.06 + HAND_CLEARANCE, 2)   # 3.31
CRYSTAL_BORE_D = 31.40
BEZEL_TOP_Z  = CRYSTAL_Z + CRYSTAL_T + 0.10    # 4.91
MID_TOP_Z    = 3.00    # flat cushion top; the round bezel stands 1.9 above it
LUG_JOIN_Z   = MID_TOP_Z - TOP_EDGE_R - 0.40
BAR_Z        = -2.20
LUG_DROOP    = 8.0
LUG_PIVOT_Y, LUG_PIVOT_Z = 18.20, MID_TOP_Z - TOP_EDGE_R - 0.40
ROTOR_GAP    = 0.40
CB_IN_Z      = -MOV_H - ROTOR_GAP              # -4.30
GASKET_T     = 0.15
SEAT_Z       = CB_IN_Z + GASKET_T
CB_T         = 0.80
CB_BOT_Z     = CB_IN_Z - CB_T                  # -5.10
CASE_BOT_Z   = CB_BOT_Z
BORE_D       = 32.60
# lower side cut back by a chamfer so the 9.7 mm case reads slimmer from the side
UNDERCUT, UNDERCUT_H, UNDERCUT_SHAPE = 1.00, 1.40, "chamfer"
BEZEL_EDGE_BLEND = (0.50, 0.40, 0.30)

# ---------------- Casing ring + clamps ----------------
RING_ID      = MOV_D + 0.06
RING_OD      = BORE_D - 0.10
RING_DIAL_R  = DIAL_D / 2 + 0.05
RING_STEP_R  = RING_ID / 2 + 1.00
CLAMP_T      = 0.30
CLAMP_TAB_R, CLAMP_SCREW_R, CLAMP_TAB_W = 12.70, 11.80, 2.20
CLAMP_LEDGE_Z = -1.18
CLAMP_GROOVE_H = 0.45
RING_RELIEF  = (75.0, 3.20, 13.45)

# ---------------- Caseback ----------------
CB_INSET     = 1.60    # caseback inside the chamfer: 0.6 flat band round it at the bottom
SCREW_R      = 17.90
SCREW_ANGS   = (45.0, 135.0, 225.0, 315.0)
SCREW_TAP_DEPTH = 1.30
SCREW_TAP_D, SCREW_CLR_D, SCREW_HEAD_D, SCREW_CB_DEPTH = 0.75, 1.10, 1.80, 0.35   # M1.0

# ---------------- Crown ----------------
CROWN_ANG    = 0.0
SCALLOP_R    = 0.0
TUBE_BORE_D  = 2.48
CROWN_STEM_HOLE_D = 0.75
CROWN_STEM_HOLE_DEPTH = 2.90
CROWN_D, CROWN_T, CROWN_GAP = 5.20, 2.30, 0.45
CROWN_FLUTES = 24

# ---------------- Dial (one fan: minutes outside, hours inside; seconds aperture) ----------------
DIAL_STYLE   = "retro"
WORDMARK     = "ARC"
WORDMARK_XY, LEGEND_XY = (-7.4, -7.6), (7.4, -7.5)   # either side of the pivot, clear of the hands
DIAL_DOTS    = (4, 8)
LEGEND       = "RETROGRADE"
DIAL_HOLE_D  = 2.00
SEC_HOLE_D   = 0.0
DIAL_FEET    = ((11.85, 2.83), (-11.60, -3.76))   # 9039 dial-foot holes DH11 / DH12: the module plate's feet go here
DIAL_FOOT_D, DIAL_FOOT_L = 0.70, 1.60
MOD_DIAL_FEET = ((12.20, -1.60), (-12.20, 1.60))  # the dial's feet, into the module plate
HAND_HOLE_H, HAND_HOLE_M, HAND_HOLE_S = 1.52, 1.00, 0.17   # Miyota
SEC_APERTURE_D = 4.60

# ---------------- Retrograde module (dial frame, 12 = +Y) ----------------
# Two trains on one pivot 10 below centre. Minute arbor (pinion low) inside the hour pipe (pinion higher).
# Stack: plate · hour snail 0.52 · minute lever 0.72 · minute snail 0.92 · hour lever 1.16 · wires · bridge 1.44.
MOD_PLATE_D, MOD_PLATE_T, MOD_HOLE_D = 25.80, 0.50, 3.00
RETRO_HAND_T = 0.15                        # thin, so a drop loads the gear teeth less
GEAR_MODULE  = 0.10
PINION_R, PINION_TEETH = 0.60, 12          # defaults; each train sets its own below
SECTOR_R, SECTOR_TEETH_FULL = 3.60, 72
LEVER_HOLE_D, LEVER_HUB_R, LEVER_ARM_W, SPRING_W = 0.60, 0.75, 0.50, 0.18
ARBOR_D, DIAL_ARBOR_HOLE = 0.50, 1.10
HAND_Z, HAND_BOSS, HAND_HOLE_R = MIN_HAND_Z, 1.00, 0.40
COCK_Z, COCK_T, COCK_W = 1.44, 0.22, 1.10
PIVOT_C = (0.0, -10.0)
MIN_RETRO = dict(       # minutes: outer track, 0 at the left, flies back on the hour
    arbor_c=PIVOT_C, lever_pivot=(3.719, -9.004), feeler_l=9.00, feeler_ang=120.0, tip_r=0.20,
    pinion_r=0.60, pinion_teeth=12, sector_r=3.25, sector_teeth_full=65,
    coax="arbor", arbor_d=0.50, arbor_top_d=0.40, arbor_step_z=0.96,
    hand_z=MIN_HAND_Z, hand_hole=0.40, hand_boss=1.00, dial_hole=1.10,
    tail_l=1.60, tail_ang=330.0, spring_kind="wire", wire_anchor=(9.88, -6.38), wire_d=0.12, wire_pre=1.30, tail_pin_r=0.15,
    snail_z=MIN_Z, snail_t=0.20, snail_hub_r=0.90, pipe_d=HAND_HOLE_M,      # snail on the cannon pinion
    lever_z=0.72, lever_t=0.16, screw_head=1.20,                          # lever below its snail: pin reaches up
    sweep_start=135.0, sweep=-90.0, cock_foot=None,
    hand_l=18.80, hand_tail=2.30, hand_w=0.42, hand_tip_k=0.28, hand_tip_l=1.20, hand_cw_r=0.60,
    hs_z=0.56, hs_turns=4.0, hs_pillar=(-0.42, -8.01),
    click_r=0.72, click_w=0.085, collar_z=(0.92, 1.14, 1.22, 0.86))
HOUR_RETRO = dict(      # hours: inner track, 12 at the left, flies back at 12 o'clock
    arbor_c=PIVOT_C, lever_pivot=(-3.961, -10.842), feeler_l=9.80, feeler_ang=90.0, tip_r=0.20,
    pinion_r=0.70, pinion_teeth=14, sector_r=3.35, sector_teeth_full=67,
    coax="pipe", pipe_od=0.79, pipe_id=0.44, pipe_z0=1.00,
    hand_z=HOUR_HAND_Z, hand_hole=0.80, hand_boss=1.50, dial_hole=1.10,
    tail_l=1.60, tail_ang=300.0, spring_kind="wire", wire_anchor=(2.95, -11.5), wire_d=0.12, wire_pre=1.30, tail_pin_r=0.15,
    snail_z=0.52, snail_t=0.16, snail_hub_r=1.05, pipe_d=HAND_HOLE_H,       # larger snail on the hour pipe
    lever_z=1.16, lever_t=0.16, screw_head=1.20,                          # lever above the minute snail: pin reaches down
    sweep_start=135.0, sweep=-90.0, cock_foot=(-0.42, -8.01),
    hand_l=15.80, hand_tail=2.00, hand_w=0.80, hand_tip_k=0.40, hand_tip_l=1.60, hand_cw_r=0.72,
    hs_z=1.01, hs_turns=4.0, hs_pillar=(-0.42, -8.01),
    click_r=0.95, click_w=0.14, collar_z=(0.52, 0.70, 0.90, 1.04))
JEWELS, JEWEL_OD, JEWEL_H, PIVOT_D, NECK_D = True, 1.00, 0.30, 0.25, 0.30   # ruby jewels: plate under the minute arbor, cock round the hour pipe
SEC_DISC_R, SEC_DISC_T = 3.00, 0.10
RETRO_POSE   = (10, 10, 30)

# placeholders the shared cushion code reads
HOUR_LEN, MIN_LEN, SEC_LEN, SEC_TAIL = 15.80, 18.80, SEC_DISC_R, 0.0
SUB_R_1919 = 0.0

# ---------------- Look (linear RGBA for the web model) ----------------
CASE_RGBA    = (0.80, 0.81, 0.82, 1)
DIAL_RGBA    = (0.80, 0.79, 0.75, 1)
PRINT2_RGBA  = (0.55, 0.06, 0.03, 1)
HAND_RGBA    = (0.012, 0.014, 0.022, 1)
SEC_HAND_RGBA = (0.020, 0.021, 0.024, 1)
COLOURWAYS   = {"white": ("#f2f0ea", "#16171a", "#c8452c"),
                "black": ("#141518", "#ecebe6", "#e0663f"),
                "sand": ("#d9cfbd", "#1d1c1a", "#b03a24")}

FILE_TAG     = "ARC38M"
VERIFY_ITEMS = [
    "FROM MIYOTA'S DRAWINGS 903900C0 / 903900D0",
    "  [x] Ø26.00 overall, Ø25.60 case fitting; stem axis 1.53",
    "  [x] Clamp screws CS1 / CS2 at R11.80; dial feet at DH11 / DH12",
    "MODULE — TO PROVE ON A 5:1 MODEL, THEN A REAL 9039",
    "  [ ] Nothing on the 9039 dial side stands above Z0 under the plate",
    "  [ ] Hour-pipe and cannon-pinion grip and seats for the two snails",
    "  [ ] Hour pipe running free on the minute arbor; end-shake under the bridge",
    "  [ ] Snail profiles: hands advance evenly, drop cleanly",
    "  [ ] Return-spring force vs the snail's drag on the movement",
    "  [ ] Banking / damping for the fly-back (prototype first)",
    "  [ ] Stem length for the 2.7 mm wall + tube + crown gap"]
MOVEMENT_DUMMY_NAME = "movement_miyota9039_dummy"

DIAL_OPEN_D, WIN_CX, WIN_W, WIN_H = OPEN_D, 0.0, 0.0, 0.0


def cushion_r(theta_deg, a=CUSHION_A, n=CUSHION_N):
    c, s = abs(math.cos(math.radians(theta_deg))), abs(math.sin(math.radians(theta_deg)))
    return a / (c ** n + s ** n) ** (1.0 / n)


VARIANT_ID   = "arc38mono-9039"
TITLE        = "ARC 38 MONO / MIYOTA 9039"
SPEC_FILE    = "arc38mono_9039_spec.txt"
HAS_DATE     = False
META = {
    "id": VARIANT_ID, "name": "ARC 38 MONO", "variant": "Miyota 9039", "rev": "Rev F", "date": "2027-01-01",
    "status": "Concept",
    "variant_label": "One fan (MONO)",
    "parent": "arc38-9039",
    "inspiration": {"text": "MONO stays closest to its inspiration, the Ōtsuka Lōtec No. 6 by Jiro Katayama, Tokyo, whose coaxial hour and minute hands sweep one fan-shaped scale. MONO borrows that idea, coaxial hands on a single fan, and the long wire return springs, in its own layout and its own module on the 9039.", "link": ["Ōtsuka Lōtec No. 6", "https://otsuka-lotec.com/models/277/"]},
    "tagline": "Retrograde hours and minutes on one fan, with long coaxial hands, seconds on a disc. A module on the Miyota 9039.",
    "movement_line": "Miyota 9039 + retrograde hour and minute module · automatic, hand-windable · 28,800 vph · about 42 h",
    "changes": "New design, the single-fan sibling of ARC 38 in the same case: both hands share one pivot near 6 "
               "o'clock and sweep one 90-degree fan, with long coaxial hands and wire return springs. Rev F: the time can now be set backwards safely, the snails are balanced, and the hands are thinner so a drop loads the gears less. Rev E: pinion teeth have a thicker, rounded base so they do not crack. Rev D: the gears have proper watch teeth (the old ones would have jammed), and a small take-up spring on each hand stops it wobbling.",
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
        "stack. That lower stack leaves room on the dial side for ARC 38's retrograde module.",
        "Miyota supplies the 9000 family with a plastic or metal movement holder and offers a pair of casing clamps "
        "(082-060) as an option. The dial is fixed by two screws in the side of the movement. ARC 38 uses its own "
        "brass ring, which also locates the module plate, with the optional clamps.",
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
