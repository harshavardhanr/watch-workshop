"""
Build the static site from every variant in variants/.
  1. ./make_all.sh            (models, art, drawings for every variant)
  2. python make_site.py      (copies outputs into ../docs and writes docs/data/watches.js)
Then host the docs/ folder anywhere static (GitHub Pages, Netlify, Cloudflare Pages, S3…).
"""
import os, sys, json, shutil, base64, zipfile, importlib, subprocess, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(os.path.dirname(ROOT), "docs")   # GitHub Pages serves /docs
SITE_META = {
    "title": "Watch Workshop",
    "owner": "Harsha Vardhan",
    "intro": "Watch designs, drawings and build files. Each design is a parametric CAD model: "
             "3D-print the prototype, then CNC the case in steel.",
}
ORDER = ["field38_9039", "field38_nh36"]   # catalogue order; new variants not listed go first


def size(p):
    n = os.path.getsize(p)
    return f"{n/1e6:.1f} MB" if n > 1e6 else f"{max(1, round(n/1e3))} KB"


def mm(v, d=2):
    return f"{v:.{d}f}".rstrip("0").rstrip(".") if d else f"{v:.0f}"


def zf(v):
    return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.2f}"


def variant_names():
    names = [os.path.basename(p)[:-3] for p in glob.glob(os.path.join(ROOT, "variants", "*.py"))
             if not p.endswith("__init__.py")]
    return sorted(names, key=lambda n: (ORDER.index(n) if n in ORDER else -1, n))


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

    # model: GLB file + JS wrapper so the viewer also works when opened from disk
    cp(os.path.join(out, "assembly_FIELD38.glb"), "model.glb")
    b64 = base64.b64encode(open(os.path.join(out, "assembly_FIELD38.glb"), "rb").read()).decode()
    with open(os.path.join(dst, "model.js"), "w") as f:
        f.write(f'(window.__GLB=window.__GLB||{{}})["{vid}"]="{b64}";')

    # drawings: PDF + PNG previews of every sheet
    pdf = cp(os.path.join(out, "FIELD38_drawings.pdf"), "drawings.pdf")
    subprocess.run(["pdftoppm", "-r", "120", "-png", os.path.join(dst, pdf), os.path.join(dst, "sheet")], check=True)
    sheets = sorted(os.path.basename(p) for p in glob.glob(os.path.join(dst, "sheet-*.png")))
    sheet_titles = ["Case — general arrangement", "Assembly section & stack-up",
                    f"Caseback, {V.RING_NAME}, crown & tube", "Dial artwork & dimensions", "Hands"]

    # artwork
    dials = []
    for c in ("black", "olive", "khaki"):
        dials.append({"name": c.capitalize(), "src": cp(os.path.join(out, "dial", f"dial_preview_{c}.svg"), f"art/dial_{c}.svg")})
    art_files = [cp(os.path.join(out, "dial", "dial_print_layer1_primary_1to1.svg"), "art/dial_print_layer1_primary_1to1.svg"),
                 cp(os.path.join(out, "dial", "dial_print_layer2_secondary_1to1.svg"), "art/dial_print_layer2_secondary_1to1.svg"),
                 cp(os.path.join(out, "hands", "hands_profiles_1to1.svg"), "art/hands_profiles_1to1.svg"),
                 cp(os.path.join(out, "hands", "hands_profiles.dxf"), "art/hands_profiles.dxf")]

    # CAD
    ring = V.RING_NAME.replace(" ", "_")
    stl = [cp(os.path.join(out, f), f"cad/{f}") for f in sorted(os.listdir(out))
           if f.endswith(".stl") and (f.startswith(("case", "caseback", ring)))]
    step = [cp(os.path.join(out, f), f"cad/{f}") for f in
            ("case.step", "caseback.step", f"{ring}.step", "dial_blank.step", "assembly_FIELD38.step")]
    spec_txt = open(os.path.join(ROOT, "variants", V.SPEC_FILE)).read()
    with open(os.path.join(dst, "spec.txt"), "w") as f:
        f.write(spec_txt)

    # everything zip
    zpath = os.path.join(dst, f"{vid}_package.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(out):
            for fn in fs:
                p = os.path.join(r, fn)
                z.write(p, os.path.join(vid, "out", os.path.relpath(p, out)))
        z.write(os.path.join(dst, "spec.txt"), os.path.join(vid, "spec.txt"))
        for fn in ("params.py", "build.py", "drawings.py", "dial_art.py", "hand_art.py", "glb_export.py", "make_all.sh"):
            z.write(os.path.join(ROOT, fn), os.path.join(vid, "src", fn))
        z.write(os.path.join(ROOT, "variants", f"{name}.py"), os.path.join(vid, "src", "variants", f"{name}.py"))

    thumb = os.path.join(ROOT, "thumbs", f"{vid}.png")
    if os.path.exists(thumb):
        cp(thumb, "thumb.png")

    top = max(V.CRYSTAL_Z + V.CRYSTAL_T, V.BEZEL_TOP_Z)
    thick = top - V.CB_BOT_Z
    M = V.META
    def d(rel, label):
        return {"href": f"watches/{vid}/{rel}", "label": label, "size": size(os.path.join(dst, rel))}

    entry = {
        **M,
        "base": f"watches/{vid}/",
        "thumb": f"watches/{vid}/thumb.png" if os.path.exists(thumb) else None,
        "model_js": f"watches/{vid}/model.js",
        "figures": [["Diameter", mm(V.CASE_D, 1), "mm"], ["Thickness", mm(thick, 1), "mm"],
                    ["Lug to lug", mm(V.L2L, 1), "mm"], ["Strap", mm(V.LUG_W, 0), "mm"]],
        "thickness": round(thick, 2),
        "tables": {
            "Case": [["Diameter", f"{V.CASE_D:.1f} mm"], ["Bezel ring", f"{2*V.BEZEL_R:.1f} mm, stepped"],
                     ["Lug to lug", f"{V.L2L:.1f} mm"], ["Lug width", f"{V.LUG_W:.0f} mm, drilled Ø{V.BAR_HOLE_D:.2f}"],
                     ["Total thickness", f"{thick:.2f} mm"],
                     ["Crystal", f"Flat sapphire {V.CRYSTAL_D:.1f} × {V.CRYSTAL_T:.1f} mm"],
                     ["Caseback", "4 × M1.4 screws, radial O-ring"],
                     ["Crown", f"{V.CROWN_D:.1f} mm push-pull at 3"]],
            "Movement interface": [["Movement", V.MOVEMENT], ["Movement Ø", f"{V.MOV_D:.2f} mm"],
                     ["Movement height", f"{V.MOV_H:.2f} mm"],
                     ["Hand posts", f"{V.POST_TOP_Z:.2f} mm above dial face"],
                     ["Stem axis", f"{abs(V.STEM_Z):.2f} mm below dial face"],
                     ["Case bore", f"{V.MOV_BORE_D:.2f} mm"],
                     [V.RING_NAME.capitalize(), f"Ø{V.MRING_ID:.2f} / Ø{V.MRING_OD:.2f} × {V.MRING_H:.2f} mm"],
                     ["Dial", f"{V.DIAL_D:.1f} × {V.DIAL_T:.2f} mm" + (", day-date window" if V.HAS_DATE else ", no date")],
                     ["Hand holes H / M / S", f"{V.HAND_HOLE_H:.2f} / {V.HAND_HOLE_M:.2f} / {V.HAND_HOLE_S:.2f} mm"]],
            "Stack-up (Z from dial-side face)": [
                     ["Crystal top", zf(V.CRYSTAL_Z + V.CRYSTAL_T)], ["Bezel top", zf(V.BEZEL_TOP_Z)],
                     ["Crystal underside", zf(V.CRYSTAL_Z)], ["Seconds hand top ≈", zf(V.SEC_Z + V.HAND_T)],
                     ["Dial face", zf(V.DIAL_T)], ["Stem axis", zf(V.STEM_Z)],
                     ["Movement back", zf(-V.MOV_H)], ["Caseback floor", zf(V.CB_FLOOR_Z)],
                     ["Case bottom", zf(V.CASE_BOT_Z)], ["Caseback outside", zf(V.CB_BOT_Z)]],
        },
        "compare": {"Movement": V.MOVEMENT, "Date": "Day-date at 3" if V.HAS_DATE else "None",
                    "Diameter": f"{V.CASE_D:.1f} mm", "Thickness": f"{thick:.1f} mm",
                    "Lug to lug": f"{V.L2L:.1f} mm", "Lug width": f"{V.LUG_W:.0f} mm",
                    "Crystal": f"{V.CRYSTAL_D:.0f} × {V.CRYSTAL_T:.1f} mm sapphire",
                    "Crown": f"{V.CROWN_D:.1f} mm", "Hand holes": f"{V.HAND_HOLE_H:.2f}/{V.HAND_HOLE_M:.2f}/{V.HAND_HOLE_S:.2f}",
                    "Revision": f"{M['rev']} · {M['date']}"},
        "sheets": [{"src": f"watches/{vid}/{s}", "title": sheet_titles[i] if i < len(sheet_titles) else s}
                   for i, s in enumerate(sheets)],
        "dials": [{"name": x["name"], "src": f"watches/{vid}/{x['src']}"} for x in dials],
        "hands": f"watches/{vid}/art/hands_profiles_1to1.svg",
        "spec": spec_txt,
        "downloads": [
            {"group": "Drawings & spec", "items": [d(pdf, "Drawing set, 5 × A3 (PDF)"), d("spec.txt", "Design spec & build plan (TXT)")]},
            {"group": "For 3D printing (STL)", "items": [d(p, os.path.basename(p)) for p in stl]},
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
