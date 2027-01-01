"""
Build the static site from every variant in variants/.
  1. ./make_all.sh            (models, art, drawings for every variant)
  2. python make_site.py      (copies outputs into site/ and writes site/data/watches.js)
Then host the site/ folder anywhere static (GitHub Pages, Netlify, Cloudflare Pages, S3…).
"""
import os, sys, json, re, math, shutil, base64, zipfile, importlib, subprocess, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.environ.get("SITE_DIR") or (os.path.join(os.path.dirname(ROOT), "docs")
        if os.path.isdir(os.path.join(os.path.dirname(ROOT), "docs")) else os.path.join(ROOT, "site"))
SITE_META = {
    "title": "Watch Workshop",
    "intro": "Watch designs, drawings and build files. Each design is a parametric CAD model: "
             "3D-print the prototype, then CNC the case in steel.",
}
ORDER = ["forme36_7001", "field38_9039", "angle40_6497", "anglecirc_6497"]   # catalogue order; new variants not listed go first
SHOW = set(filter(None, os.environ.get("SITE_SHOW", "").split(",")))   # e.g. SITE_SHOW=angle36_9039 for a private preview
HIDDEN = {"field38_nh36", "angle40_6497"}   # kept in source/variants but not shown on the site


def size(p):
    n = os.path.getsize(p)
    return f"{n/1e6:.1f} MB" if n > 1e6 else f"{max(1, round(n/1e3))} KB"


def mm(v, d=2):
    return f"{v:.{d}f}".rstrip("0").rstrip(".") if d else f"{v:.0f}"


def zf(v):
    return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.2f}"


RETRO_FILES = {"dial": "dial with the seconds aperture and the two arbor holes",
               "hand_hour": "retrograde hour hand", "hand_minute": "retrograde minute hand", "hand_seconds": "seconds disc",
               "module_plate": "module plate"}
for _n in ("hour", "minute"):
    RETRO_FILES.update({f"{_n}_snail": f"{_n} snail", f"{_n}_lever": f"{_n} lever with its feeler pin",
                        f"{_n}_arbor": f"{_n}-hand arbor and pinion", f"{_n}_cock": f"{_n} cock",
                        f"{_n}_spring": f"{_n} return spring", f"{_n}_hairspring": f"{_n}-hand take-up spring and collet", f"{_n}_collar": f"{_n} snail drive collar", f"{_n}_lever_screw": f"{_n} lever shoulder screw",
                        f"{_n}_spring_block": f"{_n} spring block (clamps the wire)",
                        f"{_n}_plate_jewel": f"{_n}-arbor jewel in the plate", f"{_n}_cock_jewel": f"{_n} jewel in the cock"})


def _retro_gear(c, V):
    pr, sr = c.get("pinion_r", V.PINION_R), c.get("sector_r", V.SECTOR_R)
    return pr, sr, c.get("pinion_teeth", V.PINION_TEETH), abs(c["sweep"]) * pr / sr


def retro_levels(V):
    H, M = V.HOUR_RETRO, V.MIN_RETRO
    coax = bool(H.get("coax"))
    rows = [["Minute hand", zf(M.get("hand_z", V.HAND_Z))], ["Hour hand", zf(H.get("hand_z", V.HAND_Z))]] if coax else [["Hands", zf(V.HAND_Z)]]
    rows += [["Dial face", zf(V.DIAL_Z + V.DIAL_T)], ["Dial underside", zf(V.DIAL_Z)], ["Seconds disc", zf(V.SEC_Z)],
             ["Hour-pipe bridge" if coax else "Hand-arbor cocks", zf(V.COCK_Z)]]
    parts = [("Minute lever", M["lever_z"]), ("Minute snail", M["snail_z"]), ("Hour lever", H["lever_z"]), ("Hour snail", H["snail_z"])]
    for c, n in ((M, "Minute"), (H, "Hour")):
        if c.get("spring_kind") == "wire":
            parts.append((f"{n} return wire", c["lever_z"] + c["lever_t"] + 0.04))
    rows += [[n, zf(z)] for n, z in sorted(parts, key=lambda p: -p[1])]
    return rows + [["Module plate top", zf(V.MOD_PLATE_T)]]


def retro_table(V):
    H, M = V.HOUR_RETRO, V.MIN_RETRO
    hpr, hsr, hpt, hsw = _retro_gear(H, V)
    mpr, msr, mpt, msw = _retro_gear(M, V)
    wire = M.get("spring_kind") == "wire"
    spring = (f"Music wire Ø{M['wire_d']:.2f}, about 6.5 mm free, clamped in a screwed block and pressing a pin on each lever's tail: "
              "the force changes little over the sweep and is tuned by bending the wire" if wire else "Blade springs on the lever tails")
    if H.get("coax"):
        rows = [["Display", f"Hours and minutes on one {abs(M['sweep']):.0f}° fan across the upper dial, minutes outside, hours inside; "
                            "both fly back to the left; seconds on a disc at the centre"],
                ["Module plate", f"Brass Ø{V.MOD_PLATE_D:.1f} × {V.MOD_PLATE_T:.2f} mm on the 9039 dial side, feet in its dial-foot holes"],
                ["Hands", f"Coaxial on one pivot {abs(M['arbor_c'][1]):.1f} mm below centre: minute {M['hand_l']:.1f} mm on the arbor, "
                          f"hour {H['hand_l']:.1f} mm on a pipe running on it; one bridge"],
                ["Minutes", f"Snail on the cannon pinion; the minute lever, below its snail, turns {msw:.0f}° and its sector "
                            f"(r {msr:.2f}) turns a {mpt}-tooth pinion low on the minute arbor {abs(M['sweep']):.0f}°; flies back on the hour"],
                ["Hours", f"Larger snail on the hour pipe; the hour lever, above the minute snail, reaches down past it, turns {hsw:.0f}° "
                          f"and its sector (r {hsr:.2f}) turns a {hpt}-tooth pinion on the hour pipe {abs(H['sweep']):.0f}°; flies back at 12"]]
    else:
        rows = [["Display", f"Hours on a {abs(H['sweep']):.0f}° fan above centre, minutes on a {abs(M['sweep']):.0f}° fan below; both fly back; seconds on a disc at the centre"],
                ["Module plate", f"Brass Ø{V.MOD_PLATE_D:.1f} × {V.MOD_PLATE_T:.2f} mm on the 9039 dial side, feet in its dial-foot holes"],
                ["Hours", f"Snail on the hour pipe, one turn in 12 h; the hour lever turns {hsw:.0f}° and its sector turns the hour-hand pinion {abs(H['sweep']):.0f}°; flies back at 12"],
                ["Minutes", f"Snail on the cannon pinion, one turn an hour; the minute lever turns {msw:.0f}° and its sector turns the minute-hand pinion {abs(M['sweep']):.0f}°; flies back on the hour"],
                ["Hands", f"{H['hand_l']:.1f} mm each, on arbors {abs(H['arbor_c'][1]):.1f} mm above and below centre"]]
    rows += [["Gearing", f"Module {V.GEAR_MODULE:.2f}, cycloidal watch teeth (BS 978 style); hand turns {abs(M['sweep']) / msw:.1f}× the lever"],
             ["Return springs", spring],
             ["Turning back", "Each snail rides on a collar with a one-way finger: if the hands reach 0 while being set backwards they wait there, and pick up again in the right place going forwards"],
             ["Take-up springs", "A light flat spiral on each hand's arbor, cut down from a hairspring, keeps the gear teeth pressed one way so the hands do not wobble"],
             ["Status", "Concept: prove the mechanism on a 5:1 print before making parts"]]
    return rows


def variant_names():
    names = [os.path.basename(p)[:-3] for p in glob.glob(os.path.join(ROOT, "variants", "*.py"))
             if not p.endswith("__init__.py")
             and (os.path.basename(p)[:-3] not in HIDDEN or os.path.basename(p)[:-3] in SHOW)]
    return sorted(names, key=lambda n: (ORDER.index(n) if n in ORDER else -1, n))


def info(V):
    """Headline figures, spec tables and comparison row for one variant."""
    hands = (f"{V.HAND_HOLE_H:.2f} / {V.HAND_HOLE_M:.2f} / {V.HAND_HOLE_S:.2f} mm" if getattr(V, "SECONDS", True)
             else f"{V.HAND_HOLE_H:.2f} / {V.HAND_HOLE_M:.2f} mm")
    if getattr(V, "STYLE", "round") == "cushion":
        dome = getattr(V, "CRYSTAL_STYLE", "flat") == "dome"
        thick = max(V.BEZEL_TOP_Z, V.CRYSTAL_Z + V.CRYSTAL_T) - V.CB_BOT_Z      # a dome can stand above the bezel
        corner = 2 * V.cushion_r(45)
        rnd = abs(V.CUSHION_N - 2.0) < 1e-6
        figures = [["Diameter" if rnd else "Cushion", mm(2 * V.CUSHION_A, 1), "mm"], ["Thickness", mm(thick, 1), "mm"],
                   ["Lug to lug", mm(V.L2L, 1), "mm"], ["Strap", mm(V.LUG_W, 0), "mm"]]
        tables = {
            "Case": [(["Diameter", f"{2*V.CUSHION_A:.1f} mm round"] if rnd else
                      ["Cushion", f"{2*V.CUSHION_A:.1f} mm across the flats, {corner:.1f} across the corners"]),
                     (["Bezel", "Sloped, one polished band from the case edge" + (" to a fine round step at the crystal" if getattr(V, "BEZEL_STEP", None) else " to a round lip at the crystal")]
                      if getattr(V, "BEZEL_STYLE", "round") == "slope" else
                      ["Bezel", f"Stepped cushion bezel, {V.BEZEL_INSET:.1f} mm in, polished"]
                      if getattr(V, "BEZEL_STYLE", "round") == "cushion" else
                      ["Bezel", f"Round, Ø{2*V.BEZEL_R:.1f} mm, raised"]),
                     ["Lug to lug", f"{V.L2L:.1f} mm"],
                     (["Lugs", f"Fixed wire lugs Ø{V.WIRE_D:.1f} mm, {2*V.WIRE_X-V.WIRE_D:.0f} mm between the arms, fixed bar"]
                      if getattr(V, "LUG_STYLE", "solid") == "wire" else
                      ["Lug width", f"{V.LUG_W:.0f} mm, drilled Ø{V.BAR_HOLE_D:.2f}, {V.LUG_TIP_R-V.BAR_HOLE_D/2:.2f} steel round the hole"]),
                     (["Total thickness", f"{thick:.2f} mm at the top of the dome; case {V.BEZEL_TOP_Z - V.CB_BOT_Z:.2f} mm to the bezel"]
                      if dome else ["Total thickness", f"{thick:.2f} mm"]),
                     (["Crystal", f"Domed acrylic Ø{V.CRYSTAL_DOME['D']:.1f}, snap-in, no gasket; {V.CRYSTAL_DOME['H']:.1f} mm high from its ledge"]
                      if dome else ["Crystal", f"Stock flat sapphire Ø{V.CRYSTAL_D:.1f} × {V.CRYSTAL_T:.1f} mm, pressed on a gasket"]),
                     (["Caseback", f"Screw-down, thread M{V.THREAD_D:.1f} × 0.5, flange Ø{2*V.CUSHION_A:.0f} mm on a flat gasket, spanner notches"]
                      if getattr(V, "CB_STYLE", "screws") == "thread" else
                      ["Caseback", "Round plate on a flat gasket, with four ears under the lug roots: 4 × M1.0 screws into the lugs"]
                      if getattr(V, "CB_STYLE", "screws") == "ears" else
                      ["Case construction", f"Two parts, no screws: case, bezel and lugs in one; the back snaps on with three spring fingers, a {V.ORING_CS:.1f} mm O-ring and a key pin"]
                      if getattr(V, "SNAP", None) else
                      ["Caseback", f"Plugs into the bore with a {V.ORING_CS:.1f} mm O-ring; its flange forms the bottom of the {'chamfered' if getattr(V, 'UNDERCUT_SHAPE', '') == 'chamfer' else 'curved'} underside ({V.UNDERCUT:.1f} mm in over the lowest {V.UNDERCUT_H:.2f} mm); {len(V.SCREW_ANGS)} × {'M1.0' if V.SCREW_TAP_D < 0.85 else 'M1.2'} screws in the corners"]
                      if getattr(V, "CB_STYLE", "screws") == "plug" else
                      ["Caseback", f"Flush cushion plate, {len(V.SCREW_ANGS)} × {'M1.0' if V.SCREW_TAP_D < 0.85 else 'M1.2'} screws in the corners, flat gasket"
                      + (", notched round the crown scallop" if V.SCALLOP_R > 0 else "")]),
                     ["Crown", f"Ø{V.CROWN_D:.1f} × {V.CROWN_T:.1f} mm " + ("ribbed onion crown on a slim neck, " if getattr(V, "CROWN_STYLE", "") == "onion" else "cone crown: a deep fluted cone from the neck to a short fluted rim, " if getattr(V, "CROWN_STYLE", "") == "cone" else ("slightly conical, Ø" + f"{V.CROWN_D_IN:.1f} to Ø{V.CROWN_D:.1f}, on a slim neck, ") if getattr(V, "CROWN_D_IN", None) else "coin-edge on a slim neck, " if getattr(V, "CROWN_NECK_D", None) else "fluted, ") + (f"in a corner scallop at {abs(V.CROWN_ANG):.0f}°" if V.SCALLOP_R > 0
                                                                   else "push-pull at 3" if abs(V.CROWN_ANG) < 1
                                                                   else f"push-pull at the top-right corner ({abs(V.CROWN_ANG):.0f}°)")]],
            "Movement interface": [["Movement", V.MOVEMENT]] + ([["Rotation in the case", f"{abs(V.MOV_ROT):.0f}°"]] if V.MOV_ROT else []) + [
                     ["Movement Ø", f"{V.MOV_D:.2f} mm" + ("" if getattr(V, "MOV_D_CONFIRMED", False) else " (verify)")], ["Movement height", f"{V.MOV_H:.2f} mm"],
                     ["Hand posts", f"{V.POST_TOP_Z:.2f} mm above dial face"],
                     ["Stem axis", f"{abs(V.STEM_Z):.2f} mm below dial face (verify)"],
                     (["Seconds", f"Disc on the seconds arbor, seen through a Ø{V.SEC_APERTURE_D:.1f} mm aperture"] if getattr(V, "DISPLAY", "") == "retro" else
                      ["Small seconds", f"{V.SEC_OFF:.2f} mm from centre (verify)"] if V.SEC_OFF > 0 else
                      ["Seconds", "Central"] if getattr(V, "SECONDS", True) else ["Seconds", "None (two hands)"]),
                     (["Casing ring", f"Ø{V.RING_ID:.2f} / Ø{V.RING_OD:.2f} mm, with 2 clamps"
                      + (" at the movement rim (verify)" if getattr(V, "CLAMP_LEDGE_Z", -V.MOV_H) > -V.MOV_H else "")]
                      if V.CLAMP_ANGS else
                      ["Holding", f"Movement straight in the Ø{V.BORE_D:.2f} case bore, rim on a step; {(-V.MOV_H)-V.CB_IN_Z:.2f} mm spacer behind, no clamps"]
                      if getattr(V, "HOLDING", "ring") == "spacer" else
                      ["Casing ring", f"Ø{V.RING_OD:.2f} mm spacer; shaped bore locks the movement, no clamps"]),
                     (["Dial", f"Ø{V.DIAL_D:.1f} × {V.DIAL_T:.2f} mm, raised {V.DIAL_Z:.2f} over the module on the ring; feet into the module plate"]
                      if getattr(V, "DISPLAY", "") == "retro" else
                      ["Dial", f"Ø{V.DIAL_D:.1f} × {V.DIAL_T:.2f} mm, " + ("in a pocket above the movement" if getattr(V, "HOLDING", "ring") == "spacer" else "centred by the ring") + "; dial feet to be added"]),
                     ["Hand holes H / M / S" if getattr(V, "SECONDS", True) else "Hand holes H / M", hands]],
            "Stack-up (Z from dial-side face)": [
                     *([["Dome top (acrylic)", zf(V.CRYSTAL_Z + V.CRYSTAL_T)], ["Bezel top", zf(V.BEZEL_TOP_Z)]] if dome else
                       [["Bezel top", zf(V.BEZEL_TOP_Z)], ["Crystal top", zf(V.CRYSTAL_Z + V.CRYSTAL_T)]]),
                     ["Cushion top", zf(V.MID_TOP_Z)], ["Crystal ledge (acrylic seat)" if dome else "Crystal underside", zf(V.CRYSTAL_Z)],
                     ["Hand posts top", zf(V.POST_TOP_Z)], ["Case shoulder", zf(V.SHOULDER_Z)],
                     *(retro_levels(V) if getattr(V, "DISPLAY", "") == "retro" else [["Dial face", zf(V.DIAL_T)]]),
                     ["Stem axis", zf(V.STEM_Z)], ["Movement back", zf(-V.MOV_H)],
                     *([["Caseback collar top (ring bottom)", zf(V.RING_BOT_Z)]] if getattr(V, "CB_STYLE", "") == "plug" else []),
                     ["Caseback inner face", zf(V.CB_IN_Z) + (f" (rotor gap {-V.MOV_H - V.CB_IN_Z:.2f})" if hasattr(V, "ROTOR_GAP") else "")],
                     *([["Case bottom (flange top)", zf(V.PLUG_SPLIT_Z)]] if getattr(V, "CB_STYLE", "") == "plug" else []),
                     ["Case & caseback (flush)" if getattr(V, "CB_STYLE", "") != "plug" else "Caseback bottom", zf(V.CB_BOT_Z)]],
        }
        if getattr(V, "DISPLAY", "") == "retro":
            import importlib as _il, sys as _sys
            tables["Retrograde module"] = retro_table(V)

        compare = {"Movement": V.MOVEMENT, "Date": "None", "Case size": f"{2*V.CUSHION_A:.1f} mm cushion",
                   "Thickness": f"{thick:.1f} mm", "Lug to lug": f"{V.L2L:.1f} mm", "Lug width": f"{V.LUG_W:.0f} mm",
                   "Crystal": (f"Ø{V.CRYSTAL_DOME['D']:.1f} mm domed acrylic" if getattr(V, "CRYSTAL_STYLE", "") == "dome" else
                               f"Ø{V.CRYSTAL_D:.0f} × {V.CRYSTAL_T:.1f} mm sapphire"),
                   "Crown": f"{V.CROWN_D:.1f} mm", "Hand holes": hands.replace(" mm", "")}
        return figures, tables, compare, thick
    if getattr(V, "STYLE", "round") == "rect":
        thick = V.BRANC_TOP_Z - V.CB_BOT_Z
        figures = [["Length", mm(V.CASE_L, 1), "mm"], ["Width", mm(V.CASE_W, 1), "mm"],
                   ["Thickness", mm(thick, 1), "mm"], ["Strap", mm(V.LUG_W, 0), "mm"]]
        tables = {
            "Case": [["Length × width", f"{V.CASE_L:.1f} × {V.CASE_W:.1f} mm"], ["Side bars (brancards)", f"{V.BRANC_W:.1f} mm, full length"],
                     ["Strap width", f"{V.LUG_W:.0f} mm, drilled Ø{V.BAR_HOLE_D:.2f}"], ["Total thickness", f"{thick:.2f} mm"],
                     ["Crystal", f"Flat sapphire {V.CRYSTAL_W:.1f} × {V.CRYSTAL_L:.1f} × {V.CRYSTAL_T:.1f} mm, glued"],
                     ["Dial opening", f"{V.OPEN_W:.1f} × {V.OPEN_L:.1f} mm"],
                     ["Caseback", "Flush rectangular plate, 4 × M1.0 screws, die-cut gasket"],
                     ["Crown", f"{V.CROWN_D:.1f} mm beaded, cabochon"]],
            "Movement interface": [["Movement", V.MOVEMENT], ["Movement Ø", f"{V.MOV_D:.2f} mm"],
                     ["Movement height", f"{V.MOV_H:.2f} mm"], ["Hand posts", f"{V.POST_TOP_Z:.2f} mm above dial face"],
                     ["Stem axis", f"{abs(V.STEM_Z):.2f} mm below dial face (verify)"],
                     ["Small seconds", f"at 6, {V.SEC_OFF:.2f} mm from centre (verify)"],
                     ["Case bore", f"{V.MOV_BORE_D:.2f} mm"],
                     ["Dial", f"{V.DIAL_W:.1f} × {V.DIAL_L:.1f} × {V.DIAL_T:.2f} mm"],
                     ["Hand holes H / M / S" if getattr(V, "SECONDS", True) else "Hand holes H / M", hands]],
            "Stack-up (Z from dial-side face)": [
                     ["Brancard top", zf(V.BRANC_TOP_Z)], ["Crystal / bezel top", zf(V.BEZEL_TOP_Z)],
                     ["Crystal underside", zf(V.CRYSTAL_Z)], ["Hand posts top", zf(V.POST_TOP_Z)],
                     *([["Hands", zf(V.HAND_Z)], ["Dial face", zf(V.DIAL_Z + V.DIAL_T)], ["Dial underside", zf(V.DIAL_Z)],
                        ["Seconds disc", zf(V.SEC_Z)], ["Hand-arbor cocks", zf(V.COCK_Z)],
                        ["Minute lever", zf(V.MIN_RETRO["lever_z"])], ["Minute snail", zf(V.MIN_RETRO["snail_z"])],
                        ["Hour lever", zf(V.HOUR_RETRO["lever_z"])], ["Hour snail", zf(V.HOUR_RETRO["snail_z"])],
                        ["Module plate top", zf(V.MOD_PLATE_T)]]
                       if getattr(V, "DISPLAY", "") == "retro" else [["Dial face", zf(V.DIAL_T)]]),
                     ["Stem axis", zf(V.STEM_Z)], ["Movement back", zf(-V.MOV_H)],
                     ["Caseback inner face", zf(V.CB_TOP_Z)], ["Caseback outside (flush)", zf(V.CB_BOT_Z)]],
        }
        if getattr(V, "DISPLAY", "") == "retro":
            import importlib as _il, sys as _sys
            tables["Retrograde module"] = [
                ["Display", f"Hours on a disc in a window at 12; minutes on a {V.SWEEP:.0f}° fan below centre, flying back at 60; seconds on a disc at the centre"],
                ["Module plate", f"Brass Ø{V.MOD_PLATE_D:.1f} × {V.MOD_PLATE_T:.2f} mm on the 9039 dial side, feet in its dial-foot holes"],
                ["Hours", f"Wheel on the hour pipe drives the hour disc 1:1 ({V.HOUR_GEAR_TEETH} T each, module {V.GEAR_MODULE:.2f})"],
                ["Minutes", f"Snail on the cannon pinion, one turn an hour; rack lever turns {V.SWEEP*V.PINION_R/V.SECTOR_R:.0f}° and its sector turns the {V.PINION_TEETH}-tooth hand pinion {V.SWEEP:.0f}°"],
                ["Fly-back", "At the hour the feeler drops off the snail's step; the return spring flies the lever and hand back to 0"],
                ["Hand", f"{V.MIN_HAND_L:.1f} mm on its own arbor {abs(V.MIN_PIVOT[1]):.1f} mm below centre, 2° a minute"],
                ["Status", "Concept: prove the mechanism on a 5:1 print before making parts"]]
        compare = {"Movement": V.MOVEMENT, "Date": "None", "Case size": f"{V.CASE_L:.1f} × {V.CASE_W:.1f} mm",
                   "Thickness": f"{thick:.1f} mm", "Lug to lug": f"{V.CASE_L:.1f} mm", "Lug width": f"{V.LUG_W:.0f} mm",
                   "Crystal": f"{V.CRYSTAL_W:.1f} × {V.CRYSTAL_L:.1f} × {V.CRYSTAL_T:.1f} mm sapphire",
                   "Crown": f"{V.CROWN_D:.1f} mm", "Hand holes": hands.replace(" mm", "")}
        return figures, tables, compare, thick
    top = max(V.CRYSTAL_Z + V.CRYSTAL_T, V.BEZEL_TOP_Z)
    thick = top - V.CB_BOT_Z
    figures = [["Diameter", mm(V.CASE_D, 1), "mm"], ["Thickness", mm(thick, 1), "mm"],
               ["Lug to lug", mm(V.L2L, 1), "mm"], ["Strap", mm(V.LUG_W, 0), "mm"]]
    tables = {
        "Case": [["Diameter", f"{V.CASE_D:.1f} mm"], ["Bezel ring", f"{2*V.BEZEL_R:.1f} mm, stepped"],
                 ["Lug to lug", f"{V.L2L:.1f} mm"], ["Lug width", f"{V.LUG_W:.0f} mm, drilled Ø{V.BAR_HOLE_D:.2f}"],
                 ["Total thickness", f"{thick:.2f} mm"],
                 ["Crystal", f"Flat sapphire {V.CRYSTAL_D:.1f} × {V.CRYSTAL_T:.1f} mm"],
                 ["Caseback", "Flush in a recess, 4 × M1.0 screws, radial O-ring"],
                 ["Crown", f"{V.CROWN_D:.1f} mm push-pull at 3"]],
        "Movement interface": [["Movement", V.MOVEMENT], ["Movement Ø", f"{V.MOV_D:.2f} mm"],
                 ["Movement height", f"{V.MOV_H:.2f} mm"],
                 ["Hand posts", f"{V.POST_TOP_Z:.2f} mm above dial face"],
                 ["Stem axis", f"{abs(V.STEM_Z):.2f} mm below dial face"],
                 ["Case bore", f"{V.MOV_BORE_D:.2f} mm"],
                 [V.RING_NAME.capitalize(), f"Ø{V.MRING_ID:.2f} / Ø{V.MRING_OD:.2f} × {V.MRING_H:.2f} mm"],
                 ["Dial", f"{V.DIAL_D:.1f} × {V.DIAL_T:.2f} mm" + (", day-date window" if V.HAS_DATE else ", no date")],
                 ["Hand holes H / M / S" if getattr(V, "SECONDS", True) else "Hand holes H / M", hands]],
        "Stack-up (Z from dial-side face)": [
                 ["Crystal top", zf(V.CRYSTAL_Z + V.CRYSTAL_T)], ["Bezel top", zf(V.BEZEL_TOP_Z)],
                 ["Crystal underside", zf(V.CRYSTAL_Z)], ["Seconds hand top ≈", zf(V.SEC_Z + V.HAND_T)],
                 ["Dial face", zf(V.DIAL_T)], ["Stem axis", zf(V.STEM_Z)],
                 ["Movement back", zf(-V.MOV_H)], ["Caseback floor", zf(V.CB_FLOOR_Z)],
                 ["Caseback seat (recess)", zf(V.CASE_BOT_Z)], ["Case & caseback (flush)", zf(V.CB_BOT_Z)]],
    }
    compare = {"Movement": V.MOVEMENT, "Date": "Day-date at 3" if V.HAS_DATE else "None",
               "Case size": f"Ø{V.CASE_D:.1f} mm", "Thickness": f"{thick:.1f} mm",
               "Lug to lug": f"{V.L2L:.1f} mm", "Lug width": f"{V.LUG_W:.0f} mm",
               "Crystal": f"Ø{V.CRYSTAL_D:.0f} × {V.CRYSTAL_T:.1f} mm sapphire",
               "Crown": f"{V.CROWN_D:.1f} mm", "Hand holes": hands.replace(" mm", "")}
    return figures, tables, compare, thick


def build_entry(name):
    sys.path.insert(0, ROOT)
    V = importlib.import_module(f"variants.{name}")
    vid = V.VARIANT_ID
    out = os.path.join(ROOT, "out", vid)
    dst = os.path.join(SITE, "watches", vid)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(dst)

    def cp(src, rel):
        p = os.path.join(dst, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copy(src, p)
        return rel

    style = getattr(V, "STYLE", "round")
    stem_name = getattr(V, "FILE_TAG", "FIELD38") if style == "cushion" else "FIELD38"
    # model: GLB file + JS wrapper so the viewer also works when opened from disk
    cp(os.path.join(out, f"assembly_{stem_name}.glb"), "model.glb")
    b64 = base64.b64encode(open(os.path.join(out, f"assembly_{stem_name}.glb"), "rb").read()).decode()
    with open(os.path.join(dst, "model.js"), "w") as f:
        f.write(f'(window.__GLB=window.__GLB||{{}})["{vid}"]="{b64}";')

    # drawings: PDF + PNG previews of every sheet
    pdf = cp(os.path.join(out, f"{stem_name}_drawings.pdf"), "drawings.pdf")
    subprocess.run(["pdftoppm", "-r", "120", "-png", os.path.join(dst, pdf), os.path.join(dst, "sheet")], check=True)
    sheets = sorted(os.path.basename(p) for p in glob.glob(os.path.join(dst, "sheet-*.png")))
    sheet_titles = (["Case — general arrangement", "Sections & stack-up",
                     "Casing ring, clamps, fits & checks" if V.CLAMP_ANGS else "Casing ring, fits & checks"]
                    if style == "cushion" else
                    ["Case — general arrangement", "Assembly sections & stack-up", "Caseback, movement shim, crown",
                     "Dial artwork & dimensions", "Hands"] if getattr(V, "STYLE", "round") == "rect" else
                    ["Case — general arrangement", "Assembly section & stack-up",
                     f"Caseback, {V.RING_NAME}, crown & tube", "Dial artwork & dimensions", "Hands"])

    # machining drawing: case and caseback only, for a CNC shop
    msrc = os.path.join(out, f"{stem_name}_machining_drawing.pdf")
    machining = cp(msrc, "machining_drawing.pdf") if os.path.exists(msrc) else None

    # artwork
    dials = []
    order = ["white_enamel", "ivory", "slate", "racing_green", "silver", "black", "olive", "khaki", "champagne"]
    found = [os.path.basename(p)[len("dial_preview_"):-4] for p in glob.glob(os.path.join(out, "dial", "dial_preview_*.svg"))]
    for c in sorted(found, key=lambda n: order.index(n) if n in order else 99):
        dials.append({"name": c.replace("_", " ").capitalize(), "src": cp(os.path.join(out, "dial", f"dial_preview_{c}.svg"), f"art/dial_{c}.svg")})
    art_files = [cp(os.path.join(out, "dial", "dial_print_layer1_primary_1to1.svg"), "art/dial_print_layer1_primary_1to1.svg"),
                 cp(os.path.join(out, "dial", "dial_print_layer2_secondary_1to1.svg"), "art/dial_print_layer2_secondary_1to1.svg"),
                 cp(os.path.join(out, "hands", "hands_profiles_1to1.svg"), "art/hands_profiles_1to1.svg"),
                 cp(os.path.join(out, "hands", "hands_profiles.dxf"), "art/hands_profiles.dxf")]

    # CAD
    ring = "casing_ring" if style == "cushion" else V.RING_NAME.replace(" ", "_")
    stl = [cp(os.path.join(out, f), f"cad/{f}") for f in sorted(os.listdir(out))
           if f.endswith(".stl") and (f.startswith(("case", "caseback", ring, "clamps"))
                                      or (f == "crown.stl" and getattr(V, "PRINT_CROWN", False))
                                      or (f in ("dial.stl", "dial_handpaint.stl") and getattr(V, "DIAL_HANDPAINT", False))
                                      or (f.startswith(("dial_practice_", "dial_handpaint_practice_")) and f.endswith(".stl"))
                                      or (getattr(V, "DISPLAY", "") == "retro" and f[:-4] in RETRO_FILES))]
    STL_LABEL = {"dial.stl": "dial.stl — plain dial, for printed artwork",
                 "dial_handpaint.stl": "dial_handpaint.stl — dial with the artwork sunk in, to hand paint"}
    for f in os.listdir(out):
        m = re.match(r"dial_(handpaint_)?practice_([\d.]+)mm\.stl$", f)
        if m:
            STL_LABEL[f] = f"{f} — {m.group(2)} mm practice {'hand-paint ' if m.group(1) else ''}dial, does not fit the watch"
    step_names = (("case.step", "caseback.step", "casing_ring.step", "clamps.step", "crown.step", "dial.step",
                   "caseback_gasket.step", "crystal_gasket.step", f"assembly_{stem_name}.step") if style == "cushion" else
                  ("case.step", "caseback.step", f"{ring}.step", "dial_blank.step", "assembly_FIELD38.step"))
    if getattr(V, "DISPLAY", "") == "retro":
        step_names = step_names[:-1] + tuple(f"{n}.step" for n in RETRO_FILES) + step_names[-1:]
        step_names = tuple(dict.fromkeys(step_names))
        for n in RETRO_FILES:
            STL_LABEL[f"{n}.stl"] = f"{n}.stl — " + RETRO_FILES[n]
    step = [cp(os.path.join(out, f), f"cad/{f}") for f in step_names if os.path.exists(os.path.join(out, f))]
    spec_txt = open(os.path.join(ROOT, "variants", V.SPEC_FILE)).read()
    with open(os.path.join(dst, "spec.txt"), "w") as f:
        f.write(spec_txt)

    # resin print pack: the parts to print, sorted, with a brief for the printer (variants that have one)
    pack = None
    brief = os.path.join(ROOT, "variants", f"{name}_print_brief.txt")
    if os.path.exists(brief):
        tag = V.META["name"].replace(" ", "_").replace("ANGLE_36", "ANGLE36").replace("ANGLE_Q", "ANGLEQ")
        base = f"{tag}_{V.META['rev'].replace(' ', '')}_resin_print_pack"
        pack = f"{tag}_resin_print_pack.zip"
        sets = {"1_print": ("case", "caseback", "casing_ring", "crown"), "2_optional": ("dial", "dial_handpaint", "clamps", V.MOVEMENT_DUMMY_NAME),
                "3_reference_do_not_print": ("hand_hour", "hand_minute", "hand_seconds")}
        with zipfile.ZipFile(os.path.join(dst, pack), "w", zipfile.ZIP_DEFLATED) as z:
            z.write(brief, f"{base}/README_print_brief.txt")
            for folder, names in sets.items():
                for n in names:
                    if not os.path.exists(os.path.join(out, n + ".stl")): continue        # no clamps or seconds hand on some
                    z.write(os.path.join(out, n + ".stl"), f"{base}/{folder}/{tag}_{'movement_dummy' if n == V.MOVEMENT_DUMMY_NAME else n}.stl")
            for n in sets["1_print"]:
                z.write(os.path.join(out, n + ".step"), f"{base}/STEP/{tag}_{n}.step")
            z.write(os.path.join(dst, "drawings.pdf"), f"{base}/{tag}_drawings.pdf")
            z.write(os.path.join(dst, "spec.txt"), f"{base}/{tag}_spec.txt")

    # everything zip
    zpath = os.path.join(dst, f"{vid}_package.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(out):
            for fn in fs:
                p = os.path.join(r, fn)
                z.write(p, os.path.join(vid, "out", os.path.relpath(p, out)))
        z.write(os.path.join(dst, "spec.txt"), os.path.join(vid, "spec.txt"))
        for fn in ("params.py", "build.py", "drawings.py", "dial_art.py", "hand_art.py", "glb_export.py", "make_all.sh",
                   "build_rect.py", "drawings_rect.py", "rect_art.py", "drawlib.py", "step_fix.py",
                   "build_cushion.py", "drawings_cushion.py", "drawings_order.py", "cushion_art.py", "retro.py",
                   "fonts/Federo-Regular.ttf", "fonts/Federo-LICENSE.txt"):
            z.write(os.path.join(ROOT, fn), os.path.join(vid, "src", fn))
        z.write(os.path.join(ROOT, "variants", f"{name}.py"), os.path.join(vid, "src", "variants", f"{name}.py"))

    def seconds_info(V):
        """Seconds pivot in viewer coordinates (Y-up: x, -y of the case) and beats per second, for the ticking hand."""
        if not getattr(V, "SECONDS", True):
            return None
        m = re.search(r"([\d,]+)\s*vph", json.dumps(V.META) + str(getattr(V, "MOVEMENT_INFO", "")))
        if not m:
            return None
        off = float(getattr(V, "SEC_OFF", 0.0) or 0.0)
        a = math.radians(float(getattr(V, "DIAL_ROT", 0.0)) + float(getattr(V, "MOV_ROT", 0.0)))
        a += math.radians(float(getattr(V, "SEC_ANG", -90.0)))
        x, y = off * math.cos(a), off * math.sin(a)           # the small-seconds centre, turned by the dial and movement
        return {"pivot": [round(x, 4), round(-y, 4)], "bps": int(m.group(1).replace(",", "")) // 3600}

    def hand_pose(V):
        """Where the exported hands point, in degrees clockwise from the dial's 12, so the viewer can turn them to the
        real time. Matches HAND_POSE in build_cushion.py and the poses in build.py and build_rect.py."""
        if getattr(V, "DISPLAY", None) == "retro":      # the trains carry their own pose (u0); the seconds disc is built at RETRO_POSE
            return {"seconds": 6.0 * getattr(V, "RETRO_POSE", (10, 10, 30))[2]}
        return {"cushion": {"hour": 52.0, "minute": 302.0, "seconds": 220.0},
                "rect": {"hour": 58.0, "minute": 298.0, "seconds": 210.0}}.get(getattr(V, "STYLE", "round"),
               {"hour": 60.0, "minute": 300.0, "seconds": 198.0})

    def retro_info(V):
        """Retrograde motion for the viewer's 'Show retrograde' mode, worked out from the variant's own numbers
        (same formulas as retro.Retro): pivots in case coordinates (x, y; the page turns y into the viewer's -z),
        degrees per unit of each train's period, and the pose the model was exported at."""
        if getattr(V, "DISPLAY", None) != "retro":
            return None
        assert float(getattr(V, "DIAL_ROT", 0)) == 0 and float(getattr(V, "MOV_ROT", 0)) == 0, "retro viewer assumes an unturned dial"
        h, m, sec = getattr(V, "RETRO_POSE", (10, 10, 30))
        mf = m + sec / 60.0
        uh, um = ((h % 12) + mf / 60.0) / 12.0, mf / 60.0
        r = lambda v: [round(float(v[0]), 4), round(float(v[1]), 4)]
        trains = []
        for name, c, u0, period in (("hour", V.HOUR_RETRO, uh, 43200), ("minute", V.MIN_RETRO, um, 3600)):
            swing = abs(c["sweep"]) * c.get("pinion_r", V.PINION_R) / c.get("sector_r", V.SECTOR_R)
            ldir = -1.0 if c["sweep"] > 0 else 1.0
            ta = math.radians(c["tail_ang"])
            if c.get("spring_kind") == "wire":      # the wire bends about its block; the viewer swings it to follow the tail pin
                arm, stud = (c["tail_l"] * math.cos(ta), c["tail_l"] * math.sin(ta)), c["wire_anchor"]
            else:
                arm = (c["tail_l"] * math.cos(ta) + c["spring_press_off"][0], c["tail_l"] * math.sin(ta) + c["spring_press_off"][1])
                stud = c["spring_stud"]
            trains.append({"name": name, "period": period, "u0": round(u0, 6),
                           "lever_pivot": r(c["lever_pivot"]), "arbor": r(c["arbor_c"]), "stud": r(stud), "spring_arm": r(arm),
                           "click": "click_r" in c, "hs": [round((c["pipe_od"] if c.get("coax") == "pipe" else c.get("arbor_d", V.ARBOR_D)) / 2 + 0.13, 3), 1.05],
                           "lever_deg": round(ldir * swing, 4), "hand_deg": round(float(c["sweep"]), 4)})
        # explode: each module part rises with its own height, so the layers separate in their real order
        ex = {"module_plate": [0, -4.4]}
        cock_z = V.COCK_Z
        for name, c in (("hour", V.HOUR_RETRO), ("minute", V.MIN_RETRO)):
            lz = c["lever_z"]; wz = lz + c["lever_t"] + 0.04
            for part, z in (("snail", c["snail_z"]), ("lever", lz), ("lever_screw", lz), ("arbor", lz),
                            ("spring", wz if c.get("spring_kind") == "wire" else lz), ("spring_block", wz), ("cock", cock_z),
                            ("hairspring", c["hs_z"]), ("collar", c["snail_z"] + 0.1), ("plate_jewel", 0.2), ("cock_jewel", cock_z)):
                ex[f"{name}_{part}"] = [0, round(-4.4 + 3.2 * z, 2)]
        cy = 0.35 * (V.HOUR_RETRO["arbor_c"][1] + V.MIN_RETRO["arbor_c"][1]) / 2     # frame the module, not the dial centre
        return {"pose": [h, m, sec], "trains": trains, "explode": ex, "center": [0.0, round(cy, 2)]}

    for ph in (getattr(V, "MOVEMENT_INFO", None) or {}).get("photos", []):     # shared movement photos
        os.makedirs(os.path.join(SITE, os.path.dirname(ph[0])), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, ph[0]), os.path.join(SITE, ph[0]))

    thumb = os.path.join(ROOT, "thumbs", f"{vid}.png")
    if os.path.exists(thumb):
        cp(thumb, "thumb.png")

    figures, tables, compare, thick = info(V)
    M = V.META
    def d(rel, label):
        return {"href": f"watches/{vid}/{rel}", "label": label, "size": size(os.path.join(dst, rel))}

    entry = {
        **M,
        "base": f"watches/{vid}/",
        "thumb": f"watches/{vid}/thumb.png" if os.path.exists(thumb) else None,
        "model_js": f"watches/{vid}/model.js",
        "view_scale": round(max(1.0, float(getattr(V, "L2L", getattr(V, "CASE_L", 44.0))) / 44.0), 3),
        "finishes": ([{"name": getattr(V, "FINISH_NAME", "Gold"),
                       "visible": getattr(V, "FINISH_VIS", {}).get(getattr(V, "FINISH_NAME", "Gold"), {})}] +
                     [{"name": k, "colors": {p: [round(c, 4) for c in rgb[:3]] for p, rgb in cols.items()},
                       "visible": getattr(V, "FINISH_VIS", {}).get(k, {})}
                      for k, cols in V.FINISHES.items()]) if getattr(V, "FINISHES", None) else None,
        "finish_label": getattr(V, "FINISH_LABEL", "Finish"),
        "seconds": seconds_info(V),
        "hand_pose": hand_pose(V),
        "retro": retro_info(V),
        "movement": getattr(V, "MOVEMENT_INFO", None),
        "figures": figures,
        "thickness": round(thick, 2),
        "tables": tables,
        "compare": {**compare, "Revision": f"{M['rev']} · {M['date']}"},
        **({"machining": f"watches/{vid}/{machining}"} if machining else {}),
        "sheets": [{"src": f"watches/{vid}/{s}", "title": sheet_titles[i] if i < len(sheet_titles) else s}
                   for i, s in enumerate(sheets)],
        "dials": [{"name": x["name"], "src": f"watches/{vid}/{x['src']}"} for x in dials],
        "hands": f"watches/{vid}/art/hands_profiles_1to1.svg",
        "spec": spec_txt,
        "downloads": [
            {"group": "Drawings & spec", "items": [d(pdf, f"Drawing set, {len(sheets)} × A3 (PDF)"), *([d(machining, "Machining drawing: case and caseback, 2 × A3 (PDF)")] if machining else []),
                                                         d("spec.txt", "Design spec & build plan (TXT)")]},
            {"group": "For 3D printing (STL)", "items": ([d(pack, "Resin print pack: all parts, STEP files, drawings and print brief (ZIP)")] if pack else []) + [d(p, STL_LABEL.get(os.path.basename(p), os.path.basename(p))) for p in stl]},
            {"group": "For CNC & CAD (STEP)", "items": [d(p, os.path.basename(p)) for p in step] + [d("model.glb", "assembly preview (GLB)")]},
            {"group": "Dial & hands artwork", "items": [d(p, os.path.basename(p)) for p in art_files]},
            {"group": "Everything", "items": [d(os.path.basename(zpath), "Complete package incl. source (ZIP)")]},
        ],
    }
    return entry


if __name__ == "__main__":
    os.makedirs(os.path.join(SITE, "data"), exist_ok=True)
    entries = [build_entry(n) for n in variant_names()]
    with open(os.path.join(SITE, "data", "watches.js"), "w") as f:
        f.write("window.WORKSHOP = " + json.dumps({"site": SITE_META, "watches": entries}, ensure_ascii=False, indent=1) + ";\n")
    print("site built:", [e["id"] for e in entries])
