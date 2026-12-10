"""FIELD 38 — Rev A: Seiko/TMI NH36A, day-date at 3. Superseded by the Miyota 9039 version."""
MOVEMENT     = "Seiko NH36A"
MOV_D        = 27.40
MOV_H        = 5.32
POST_TOP_Z   = 7.55 - MOV_H
STEM_Z       = -1.92
SPACER_D     = 29.36   # stock dial-holding spacer
SPACER_H     = 3.00    # VERIFY

DIAL_D, DIAL_T, DIAL_HOLE_D = 28.50, 0.40, 2.60
HAS_DATE     = True
WIN_CX, WIN_W, WIN_H = 10.60, 4.90, 2.20

HAND_HOLE_H, HAND_HOLE_M, HAND_HOLE_S = 1.50, 0.90, 0.20
HAND_T       = 0.20
HOUR_LEN, MIN_LEN, SEC_LEN, SEC_TAIL = 8.40, 12.60, 13.00, 3.60
HOUR_Z, MIN_Z, SEC_Z = 1.05, 1.60, 2.15
HAND_CLEARANCE = 0.50
HAND_COLLETS = {"hour": (2.30, 0.55), "minute": (1.55, 0.33), "seconds": (0.70, 0.25)}

CASE_D, LUG_W, LUG_T, L2L = 38.00, 20.00, 2.40, 46.00
BAR_Y, BAR_HOLE_D = 21.30, 1.10
LUG_TIP_R    = 1.20
LUG_DROP     = 0.70    # lug top meets the case side this far below the case top
LUG_EDGE_R   = 0.35
CRYSTAL_D, CRYSTAL_T, CRYSTAL_Z = 31.00, 2.00, 2.85
BEZEL_TOP_Z  = 4.65    # crystal stands 0.2 proud
MIDCASE_TOP_Z= 3.40
BEZEL_R      = 18.20
CRYSTAL_BORE_D, CRYSTAL_LEDGE_D = 31.50, 30.20
MOV_BORE_D, DIAL_OPEN_D, CB_BORE_D = 29.50, 27.90, 31.10
TUBE_BORE_D  = 2.48
CROWN_D, CROWN_T, CROWN_GAP = 6.00, 3.00, 0.40

CASE_BOT_Z   = -6.00
CB_STEP_Z    = -4.40
CB_OD        = 35.80   # flange sits flush in a Ø35.90 recess in the case bottom
CB_BOT_Z     = -6.95
CB_SPIGOT_OD, CB_SPIGOT_ID, CB_SPIGOT_TOP = 31.00, 27.80, -4.50
CB_FLOOR_Z   = -5.75
ROTOR_GAP    = round(-MOV_H - CB_FLOOR_Z, 2)
ORING_ROOT_D, ORING_W, ORING_CS = 30.00, 0.90, 0.70
SCREW_R, SCREW_ANG = 16.40, 40.0
SCREW_TAP_D, SCREW_CLR_D, SCREW_HEAD_D, SCREW_CB_DEPTH = 0.75, 1.10, 1.70, 0.35   # M1.0

# retaining ring under the stock spacer
MRING_ID, MRING_OD = CB_SPIGOT_ID, MOV_BORE_D - 0.20
MRING_TOP_Z  = -SPACER_H
MRING_H      = MRING_TOP_Z - CB_SPIGOT_TOP
STEM_SLOT_D  = 0.0
RING_NAME    = "retaining ring"
RING_VARIANTS = [1.00, 1.25, 1.75, 2.00]

LUG_TIP_BOT, LUG_TIP_TOP = -4.00, -1.30
BAR_Z        = -2.60

VARIANT_ID   = "field38-nh36"
TITLE        = "FIELD 38 / SEIKO NH36"
MOVEMENT_DUMMY = "movement_nh36_dummy"
SPEC_FILE    = "field38_nh36_spec.txt"
TXT = {
    "datum": f"1. Datum Z0 = dial-side face of the NH36 main plate. Dial seat (rehaut underside) is Z0 + {DIAL_T:.2f}.",
    "stem": f"2. Stem axis {abs(STEM_Z):.2f} below Z0 (TMI drawing). Crown tube bore on this axis ±0.03.",
    "ring_note": "retaining ring — print set 1.0–2.0",
    "ring_detail": [f"Retaining ring Ø{MRING_ID:.2f} / Ø{MRING_OD:.2f}",
                    f"  height = {-CB_SPIGOT_TOP:.2f} − measured spacer height"],
    "crown": f"• Crown + tube: push-pull, threaded for the NH35/36 stem, smooth tube Ø2.50 (bore Ø{TUBE_BORE_D:.2f}).",
    "ring_bom": "• Retaining ring: SLA resin for the prototype, Delrin (POM) or brass for production.",
    "hand_height": ["Hand seat heights are estimated", "from the 7.55 mm post height;"],
    "dial_feet": ["Feet: Seiko NH 3 o'clock pattern — dial dots", "  for the prototype, or NH35/36 feet.",
                  "Day-date aperture at 3: rounded rect R0.25.", "  VERIFY window position against your",
                  "  movement (paper print first)."],
    "hand_holes": "Pinion holes (TMI 150/90/20):",
    "hand_fit": ["Collets pressed on — max fitting force", "  hour / minute < 50 N, seconds < 30 N (TMI)."],
}
META = {
    "id": VARIANT_ID, "name": "FIELD 38", "variant": "Seiko NH36", "rev": "Rev A", "date": "2026-12-09",
    "status": "Superseded", "tagline": "The first pass: 38 mm field watch with day-date, 11.8 mm thick.",
    "movement_line": "Seiko NH36A · automatic · 21,600 vph · 41 h · hacking · day-date",
    "changes": "First design. Replaced by the Miyota 9039 version because of thickness.",
}
