"""FORME 36 — rectangular, Tank-inspired dress watch around the ETA/Peseux 7001 (hand-wound, small seconds)."""
STYLE        = "rect"
MOVEMENT     = "ETA/Peseux 7001"

# ---------------- Movement: ETA 7001 ----------------
MOV_D        = 23.30   # mounting diameter (Ranfft Dm); overall quoted 23.7 — VERIFY where the extra sits
MOV_BORE_D   = 23.45
MOV_H        = 2.50
POST_TOP_Z   = 3.74 - MOV_H    # total height 3.74 incl. hand posts -> 1.24 above plate
STEM_Z       = -1.25   # Ranfft "stem height (T) 1.25" — VERIFY reference face on the movement
SEC_OFF      = 6.40    # small seconds at 6: centre distance — VERIFY on the movement before ordering dials

# ---------------- Case (plan) ----------------
CASE_L       = 38.00   # lug tip to lug tip (brancards); 38 so the bar holes sit well inside the round ends
CASE_W       = 27.00   # across the brancards
BRANC_W      = 3.50    # each brancard (side bar) width
LUG_W        = CASE_W - 2 * BRANC_W        # 20 mm strap between the brancards
BODY_HALF_L  = 14.50   # body between the brancards ends here (bezel ends)
BAR_Y        = 16.60   # spring bar position
BAR_HOLE_D   = 0.90
BRANC_EDGE_R = 0.50    # rounding on every outer edge of the side bars

# ---------------- Heights (Z0 = dial-side face of the 7001 main plate) ----------------
DIAL_T       = 0.40    # 7001 seconds pinion sits ~0.4 above the plate: a 0.4 dial is flush
HOUR_Z, MIN_Z, SEC_Z = 0.50, 0.92, 0.50   # hand-plate seats (estimates, H2 hand fitting)
HAND_T       = 0.20
HAND_CLEARANCE = 0.36
CRYSTAL_T    = 1.20    # flat rectangular sapphire, glued
CRYSTAL_Z    = round(POST_TOP_Z + HAND_CLEARANCE, 2)   # 1.60
BEZEL_TOP_Z  = CRYSTAL_Z + CRYSTAL_T                   # 2.80, crystal flush with the bezel ends
BRANC_TOP_Z  = BEZEL_TOP_Z + 0.20                       # brancards stand 0.2 proud
SHIM_T       = 0.20    # movement shim between caseback and movement rim
CB_TOP_Z     = -MOV_H - SHIM_T                          # -2.70 caseback inner face
CB_T         = 0.70
CB_BOT_Z     = CB_TOP_Z - CB_T                          # -3.40
CASE_BOT_Z   = CB_BOT_Z                                 # caseback sits flush in a recess
GASKET_T     = 0.15    # die-cut flat gasket (0.20 sheet, compressed)
SHELF_Z      = CB_TOP_Z + GASKET_T                      # -2.55 recess floor

# ---------------- Openings ----------------
CRYSTAL_W, CRYSTAL_L, CRYSTAL_R = 19.20, 26.00, 1.00
DIAL_W, DIAL_L, DIAL_R = 19.00, 25.60, 1.00
OPEN_W, OPEN_L, OPEN_R = 18.00, 24.80, 0.80            # visible dial (rehaut opening)
DIAL_HOLE_D  = 1.90
SEC_HOLE_D   = 1.00

# ---------------- Hands (ETA 7001: 130/80/17) ----------------
HAND_HOLE_H, HAND_HOLE_M, HAND_HOLE_S = 1.30, 0.80, 0.17
HOUR_LEN, MIN_LEN, SEC_LEN, SEC_TAIL = 5.90, 8.80, 2.35, 0.70   # minute hand must stay inside the 9.0 half-width at 3/9

# ---------------- Crown, tube, caseback ----------------
TUBE_BORE_D  = 1.98    # press fit for a 2.00 tube
CROWN_D, CROWN_T, CROWN_GAP = 4.00, 2.40, 0.30
CABOCHON_D   = 2.20
CB_SCREW_PTS = [(sx * 11.00, sy * 12.95) for sx in (1, -1) for sy in (1, -1)]   # inside the plate, clear of the opening
SCREW_TAP_D, SCREW_CLR_D, SCREW_HEAD_D, SCREW_CB_DEPTH = 0.75, 1.10, 1.70, 0.35   # M1.0
RECESS_HW, RECESS_HL, RECESS_R = 12.30, 14.00, 1.25   # caseback recess in the case bottom
CB_HALF_W, CB_HALF_L = RECESS_HW - 0.05, RECESS_HL - 0.05

# ---------------- Variant identity / site ----------------
VARIANT_ID   = "forme36-7001"
TITLE        = "FORME 36 / ETA 7001"
RING_NAME    = "movement shim"
MOVEMENT_DUMMY = "movement_eta7001_dummy"
SPEC_FILE    = "forme36_7001_spec.txt"
HAS_DATE     = False
META = {
    "id": VARIANT_ID, "name": "FORME 36", "variant": "ETA 7001", "rev": "Rev A", "date": "2026-12-10",
    "status": "Concept", "tagline": "Rectangular, Tank-inspired dress watch. Hand-wound, 6.4 mm thick.",
    "movement_line": "ETA/Peseux 7001 · hand-wound · 21,600 vph · about 42 h · small seconds at 6",
    "changes": "New design: 38 × 27 mm rectangular case with full-length side bars, slightly larger than a large Tank so the 23.3 mm movement fits.",
}

# shared-module compatibility (round-dial names used by dial_art imports)
DIAL_D, DIAL_OPEN_D = DIAL_L, OPEN_L
WIN_CX, WIN_W, WIN_H = 0.0, 0.0, 0.0

# ------------------------------------------------------------------ movement story (site)
MOVEMENT_MODEL = "eta7001"
MOVEMENT_INFO = {
    "name": "ETA/Peseux 7001",
    "maker": "Peseux, then ETA (Swatch Group) · Switzerland",
    "story": [
        "The 7001 was designed by the Fabrique d'Ébauches de Peseux, a movement maker founded in 1923 in Peseux, "
        "in the canton of Neuchâtel. It came out in 1971, when small, slim dress watches were in fashion.",
        "ETA bought Peseux in 1985 and kept building the 7001 with few changes, which is why it is usually called "
        "the ETA/Peseux 7001. It is often quoted at over two million made. Omega's calibre 651 was based on it, "
        "Nomos used it through the 1990s, and it has turned up in Tissot, Longines, Baume & Mercier, Stowa and many others.",
        "At 23.3 mm wide and only 2.5 mm thick, with small seconds at 6, it suits a Tank-style case: it fits inside "
        "the FORME 36's 27 mm width and keeps the watch at 6.4 mm. Being hand-wound, it has no rotor, so the back "
        "is flat and you wind it every morning.",
    ],
    "facts": [
        ["Introduced", "1971 (Peseux), ETA from 1985"],
        ["Type", "Hand-wound, small seconds at 6"],
        ["Size", "10½ lignes · Ø23.3 mm"],
        ["Height", "2.50 mm"],
        ["Beat", "21,600 vph (3 Hz)"],
        ["Power reserve", "About 42 h"],
        ["Jewels", "17"],
        ["Lift angle", "50°"],
    ],
    "used_by": "Omega (cal. 651), Nomos, Tissot, Longines, Baume & Mercier, Stowa and others over five decades.",
    "model_note": "Illustrative model: the real bridge shapes differ. The large ratchet wheel and crown wheel are the 7001's signature from the back.",
    "sources": [
        ["Monochrome: History of the ETA/Peseux 7001", "https://monochrome-watches.com/in-depth-history-eta-peseux-7001-hand-wound-classic-movement-technical-review/"],
        ["Worn & Wound: Caliber spec, Peseux/ETA 7001", "https://wornandwound.com/caliber-spec-peseuxeta-7001/"],
        ["Caliber Corner: ETA 7001", "https://calibercorner.com/eta-caliber-7001/"],
        ["Fratello: The Peseux 7001 revival", "https://fratellowatches.com/the-peseux-7001-revival"],
    ],
}
