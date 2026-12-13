"""
FIELD 38 — master parameters. Movement: Miyota 9039 (automatic, no date).

Coordinate system (all mm):
  X -> 3 o'clock (crown side), Y -> 12 o'clock, Z -> up toward the crystal.
  Z = 0 is the DIAL-SIDE FACE OF THE MOVEMENT MAIN PLATE.

Edit values here and re-run build.py and drawings.py. Values marked VERIFY
should be measured on your actual movement / bought parts before the first print.
"""
import math

MOVEMENT     = "Miyota 9039"

# ---------------- Movement: Miyota 9039 ----------------
MOV_D        = 26.00   # overall diameter (Miyota spec sheet)
MOV_H        = 3.90    # movement height (Miyota spec)
POST_TOP_Z   = 5.64 - MOV_H   # total height incl. hand posts 5.64 -> posts 1.74 above plate
STEM_Z       = -1.53   # VERIFY: stem axis below dial-side face (community figure for the 9015 family)

# Movement ring (our own part; replaces Miyota's plastic holder 500-002)
MRING_ID     = 26.05   # radial location of the movement
MRING_OD     = 29.40   # sits in the 29.50 case bore
STEM_SLOT_D  = 1.60    # hole through the ring for the stem at 3 o'clock

# ---------------- Dial ----------------
DIAL_D       = 28.50   # standard "Seiko-size" dial blank; feet cut, fitted with dial dots
DIAL_T       = 0.40
DIAL_HOLE_D  = 2.60    # VERIFY against a donor dial / hour-wheel pipe
HAS_DATE     = False   # 9039 has no date: no aperture
WIN_CX, WIN_W, WIN_H = 10.60, 4.90, 2.20   # only used if HAS_DATE

# ---------------- Hands (Miyota 152/100/17) ----------------
HAND_HOLE_H  = 1.52
HAND_HOLE_M  = 1.00
HAND_HOLE_S  = 0.17
HAND_T       = 0.20
HOUR_LEN     = 8.40
MIN_LEN      = 12.60
SEC_LEN      = 13.00
SEC_TAIL     = 3.60
# approximate hand-plate seat heights (Miyota stack 450 / 400 / 900 micron, total 1.75)
HOUR_Z, MIN_Z, SEC_Z = 0.50, 0.92, 1.62
HAND_CLEARANCE = 0.40  # Miyota minimum, hand to crystal

# ---------------- Case ----------------
CASE_D       = 38.00
LUG_W        = 20.00
LUG_T        = 2.40
L2L          = 46.00
BAR_Y        = 21.30
BAR_HOLE_D   = 1.10
LUG_TIP_R    = 1.20    # rounds the two corners of the lug tip
LUG_DROP     = 0.70    # lug top meets the case side this far below the case top
LUG_EDGE_R   = 0.35    # light softening of the lug face edges

CRYSTAL_D    = 31.00
CRYSTAL_T    = 1.50    # flat sapphire
CRYSTAL_Z    = round(SEC_Z + HAND_T + HAND_CLEARANCE, 2)   # crystal underside = 2.22
BEZEL_TOP_Z  = CRYSTAL_Z + CRYSTAL_T                      # crystal flush with bezel top
MIDCASE_TOP_Z= BEZEL_TOP_Z - 1.05
BEZEL_R      = 18.20
CRYSTAL_BORE_D = 31.50 # 0.30 I-type glass gasket, ~0.05/side compression
CRYSTAL_LEDGE_D = 30.20

MOV_BORE_D   = 29.50
DIAL_OPEN_D  = 27.90
CB_BORE_D    = 31.10

TUBE_BORE_D  = 2.48    # press fit for a 2.50 smooth tube (resin: 2.50 + adhesive)
CROWN_D      = 5.00
CROWN_T      = 2.80
CROWN_GAP    = 0.40

# ---------------- Caseback (4-screw, radial O-ring) ----------------
ROTOR_GAP    = 0.25
CB_PLATE_T   = 0.80
CB_FLOOR_Z   = -MOV_H - ROTOR_GAP            # -4.15
CB_BOT_Z     = CB_FLOOR_Z - CB_PLATE_T       # -4.95
CB_FLANGE_T  = 0.97
CASE_BOT_Z   = CB_BOT_Z + CB_FLANGE_T        # -3.98
CB_SPIGOT_TOP= CASE_BOT_Z + 1.40             # -2.58 (room for the O-ring groove)
CB_STEP_Z    = CB_SPIGOT_TOP + 0.10
MRING_H      = -CB_SPIGOT_TOP                # ring runs from spigot top to Z0
CB_OD        = 35.80   # flange sits flush in a Ø35.90 recess in the case bottom
CB_SPIGOT_OD = 31.00
CB_SPIGOT_ID = 26.40   # clears the 26.00 movement
ORING_ROOT_D = 30.00
ORING_W      = 0.90
ORING_CS     = 0.70
SCREW_R      = 16.40
SCREW_ANG    = 40.0
SCREW_TAP_D  = 0.75    # M1.0
SCREW_CLR_D  = 1.10
SCREW_HEAD_D = 1.70
SCREW_CB_DEPTH = 0.35

# ---------------- Lugs (side profile heights) ----------------
LUG_TIP_BOT  = CASE_BOT_Z + 1.00
LUG_TIP_TOP  = -0.35
BAR_Z        = round((LUG_TIP_BOT + LUG_TIP_TOP) / 2, 2)

# Lugs turned down 10° at the case edge so the watch sits into the wrist. The lug is drawn straight
# (L2L_STRAIGHT, bar at the straight position) and turned about a line at the case edge, level with
# the bar; BAR_Y / BAR_Z / L2L below are the final, turned values.
LUG_DROOP    = 10.0
LUG_PIVOT_Y, LUG_PIVOT_Z = CASE_D / 2, BAR_Z
L2L_STRAIGHT = L2L


def _turn(y, z, a=-LUG_DROOP):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    dy, dz = y - LUG_PIVOT_Y, z - LUG_PIVOT_Z
    return LUG_PIVOT_Y + dy * c - dz * s, LUG_PIVOT_Z + dy * s + dz * c


BAR_Y, BAR_Z = (round(v, 3) for v in _turn(BAR_Y, BAR_Z))
L2L          = round(2 * _turn(L2L_STRAIGHT / 2, LUG_TIP_TOP)[0], 2)


# ---------------- Variant identity, site metadata, variant-specific text ----------------
VARIANT_ID   = "field38-9039"
TITLE        = "FIELD 38 / MIYOTA 9039"
MRING_TOP_Z  = 0.0
SPACER_D, SPACER_H = None, None
RING_NAME    = "movement ring"
RING_VARIANTS = [round(MRING_H - 0.10, 2), round(MRING_H + 0.10, 2)]
HAND_COLLETS = {"hour": (2.30, -0.10), "minute": (1.60, -0.12), "seconds": (0.60, 0.22)}  # (OD, h): h<0 boss on top
MOVEMENT_DUMMY = "movement_miyota9039_dummy"
SPEC_FILE    = "field38_9039_spec.txt"
TXT = {
    "datum": f"1. Datum Z0 = dial-side face of the Miyota 9039 main plate. Dial seat (rehaut underside) is Z0 + {DIAL_T:.2f}.",
    "stem": f"2. Stem axis {abs(STEM_Z):.2f} below Z0 — VERIFY on the movement before machining. Tube bore on this axis ±0.03.",
    "ring_note": f"movement ring {MRING_H:.2f} tall (±0.10 variants)",
    "ring_detail": [f"Movement ring Ø{MRING_ID:.2f} / Ø{MRING_OD:.2f}, stem hole Ø{STEM_SLOT_D:.2f}",
                    f"  height {MRING_H:.2f} (spigot top to Z0)"],
    "crown": f"• Crown + tube: push-pull, threaded tap 10 for the Miyota 9015/9039 stem (065-A05), smooth tube Ø2.50 (bore Ø{TUBE_BORE_D:.2f}).",
    "ring_bom": "• Movement ring: SLA resin for the prototype, Delrin (POM) or brass for production.",
    "hand_height": ["Hand seat heights are estimated", "from Miyota's 5.64 mm total height;"],
    "dial_feet": ["No date — clean dial, all 12 numerals.", "Feet: a 28.5 Seiko-size blank works with its",
                  "  feet cut off and dial dots. For production,", "  ask the dial maker for Miyota 9015/9039 feet",
                  "  (same feet on both movements)."],
    "hand_holes": "Pinion holes (Miyota 152/100/17):",
    "hand_fit": ["Hands fitted with a hand press; keep", f"  {HAND_CLEARANCE:.2f} min. to the crystal (Miyota)."],
}
META = {
    "id": VARIANT_ID, "name": "FIELD 38", "variant": "Miyota 9039", "rev": "Rev B", "date": "2026-12-10",
    "status": "Current", "tagline": "Time-only 38 mm field watch, 8.7 mm thick. Clean dial, no date.",
    "movement_line": "Miyota 9039 · automatic · 28,800 vph · 42 h · hacking · no date",
    "changes": "Moved from the Seiko NH36 to the Miyota 9039: 3.1 mm thinner, date removed, own movement ring, 1.5 mm crystal flush with the bezel.",
}

# ------------------------------------------------------------------ movement story (site)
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
        "stack. That lower stack is the main reason the FIELD 38 gets down to 8.7 mm.",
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
    ],
    "used_by": "Baltic, Traska, Aquascaphe and many other independent brands.",
    "sources": [
        ["Miyota: Caliber 90 series", "https://miyotamovement.com/cal90series/"],
        ["Caliber Corner: Miyota 9039", "https://calibercorner.com/miyota-caliber-9039/"],
        ["Fratello: Miyota and its movements", "https://www.fratellowatches.com/a-closer-look-at-miyota-and-its-movements-for-microbrands/"],
        ["Monochrome: Miyota 9015 deconstructed", "https://monochrome-watches.com/miyota-9015-automatic-movement-deconstruction-history-miyota-manufacture-technical-perspective"],
    ],
}
