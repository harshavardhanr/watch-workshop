"""Shared helpers for the drawing scripts."""
import os, math
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon as MPoly
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib

from params import *


OUT = None
A3 = (420 / 25.4, 297 / 25.4)
INK = "#111"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7})


# ------------------------------------------------------------------ geometry helpers
def edges_to_lines(compound, n=40):
    if compound is None or compound.IsNull():
        return []
    BRepLib.BuildCurves3d_s(compound)
    lines = []
    for e in cq.Shape.cast(compound).Edges():
        L = e.Length()
        k = max(2, min(n, int(L * 6) + 2))
        if e.geomType() == "LINE":
            k = 2
        pts = [e.positionAt(t) for t in np.linspace(0, 1, k)]
        lines.append(np.array([(p.x, p.y) for p in pts]))
    return lines


def hlr(obj, view_dir, x_dir):
    shape = obj.val() if isinstance(obj, cq.Workplane) else obj
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*view_dir), gp_Dir(*x_dir))))
    algo.Update(); algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    vis = edges_to_lines(h.VCompound()) + edges_to_lines(h.OutLineVCompound()) + edges_to_lines(h.Rg1LineVCompound())
    hid = edges_to_lines(h.HCompound()) + edges_to_lines(h.OutLineHCompound())
    return vis, hid


def chain_edges(w, proj):
    """Ordered polyline for a wire: each edge sampled, flipped when needed to follow on."""
    segs = []
    for e in w.Edges():
        k = 2 if e.geomType() == "LINE" else 24
        segs.append([proj(p) for p in (e.positionAt(t) for t in np.linspace(0, 1, k))])
    if not segs:
        return np.zeros((0, 2))
    pts = list(segs[0])
    rest = segs[1:]
    if rest:
        d = lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
        s0 = segs[0]
        # orient the first segment so that it leads into one of the others
        best_end = min(min(d(s0[-1], r[0]), d(s0[-1], r[-1])) for r in rest)
        best_start = min(min(d(s0[0], r[0]), d(s0[0], r[-1])) for r in rest)
        if best_start < best_end:
            pts = pts[::-1]
    while rest:
        end = pts[-1]
        i, flip = min(((i, f) for i in range(len(rest)) for f in (False, True)),
                      key=lambda t: (lambda s: (s[0] - end[0]) ** 2 + (s[1] - end[1]) ** 2)(rest[t[0]][-1] if t[1] else rest[t[0]][0]))
        s = rest.pop(i)
        pts += (s[::-1] if flip else s)[1:]
    return np.array(pts)


def section_xz(obj, y=0.0):
    """Cross-section faces of obj on the plane Y=y, returned as lists of (x,z) rings."""
    shape = obj.val() if isinstance(obj, cq.Workplane) else obj
    if isinstance(obj, cq.Workplane) and len(obj.vals()) > 1:
        shape = cq.Compound.makeCompound(obj.vals())
    plane = cq.Face.makePlane(200, 200, basePnt=(0, y, 0), dir=(0, 1, 0))
    sec = shape.intersect(plane)
    rings = []
    for f in sec.Faces():
        for w in [f.outerWire()] + f.innerWires():
            rings.append(chain_edges(w, lambda p: (p.x, p.z)))
    return sec, rings


# ------------------------------------------------------------------ sheet helpers
def sheet(title, number, scale_note):
    fig = plt.figure(figsize=A3)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.axis("off")
    ax.add_patch(plt.Rectangle((10, 10), 400, 277, fill=False, lw=0.8, color=INK))
    # title block
    tb = [(300, 10, 110, 30)]
    ax.add_patch(plt.Rectangle((290, 10), 120, 34, fill=False, lw=0.6, color=INK))
    ax.text(293, 36, TITLE, fontsize=12, weight="bold")
    ax.text(293, 29, title, fontsize=9)
    ax.text(293, 22, f"Sheet {number}   ·   {scale_note}   ·   units mm", fontsize=7)
    ax.text(293, 16, "Third-angle projection · general tol. ±0.05 unless noted", fontsize=6.5)
    ax.text(293, 12.5, f"{META['rev']} · {META['date']} · Harsha Vardhan", fontsize=6.5, color="#555")
    return fig, ax


def view(fig, x, y, w, h, cx, cy, scale):
    """Axes placed at paper mm (x,y,w,h); data units mm at given scale, centred on (cx,cy)."""
    a = fig.add_axes([x / 420, y / 297, w / 420, h / 297])
    a.set_xlim(cx - w / 2 / scale, cx + w / 2 / scale)
    a.set_ylim(cy - h / 2 / scale, cy + h / 2 / scale)
    a.set_aspect("equal"); a.axis("off")
    return a


def draw_lines(a, vis, hid=None, lw=0.5):
    for l in vis:
        a.plot(l[:, 0], l[:, 1], color=INK, lw=lw, solid_capstyle="round")
    for l in hid or []:
        a.plot(l[:, 0], l[:, 1], color="#888", lw=0.3, ls=(0, (2, 1.5)))


def draw_section(a, rings, face="#d9d9d9", hatch="////", lw=0.6, ec=INK):
    for r in rings:
        a.add_patch(MPoly(r, closed=True, fc=face, ec=ec, lw=lw, hatch=hatch))


def dim(a, p1, p2, off, text=None, fs=6.5, axis="h", ext=True):
    """Linear dimension between p1,p2 offset perpendicular by off (data units)."""
    (x1, y1), (x2, y2) = p1, p2
    if axis == "h":
        yy = max(y1, y2) + off if off > 0 else min(y1, y2) + off
        q1, q2 = (x1, yy), (x2, yy)
        val = abs(x2 - x1)
        if ext:
            a.plot([x1, x1], [y1, yy + 0.6 * np.sign(off)], color=INK, lw=0.25)
            a.plot([x2, x2], [y2, yy + 0.6 * np.sign(off)], color=INK, lw=0.25)
        tx, ty, rot = (x1 + x2) / 2, yy + 0.25, 0
        va = "bottom"
    else:
        xx = max(x1, x2) + off if off > 0 else min(x1, x2) + off
        q1, q2 = (xx, y1), (xx, y2)
        val = abs(y2 - y1)
        if ext:
            a.plot([x1, xx + 0.6 * np.sign(off)], [y1, y1], color=INK, lw=0.25)
            a.plot([x2, xx + 0.6 * np.sign(off)], [y2, y2], color=INK, lw=0.25)
        tx, ty, rot = xx - 0.25, (y1 + y2) / 2, 90
        va = "bottom"
    a.annotate("", q1, q2, arrowprops=dict(arrowstyle="<|-|>", lw=0.35, color=INK, mutation_scale=4,
                                           shrinkA=0, shrinkB=0))
    a.text(tx, ty, text or f"{val:.2f}", fontsize=fs, ha="center", va=va, rotation=rot,
           bbox=dict(fc="white", ec="none", pad=0.2))


def note(a, xy, txy, text, fs=6.3):
    a.annotate(text, xy, txy, fontsize=fs, arrowprops=dict(arrowstyle="-", lw=0.3, color=INK),
               bbox=dict(fc="white", ec="none", pad=0.3), va="center")


def label(ax, x, y, text, fs=8.5):
    ax.text(x, y, text, fontsize=fs, weight="bold")


def fill(a, geom, fc, ec="none", lw=0):
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    for p in polys:
        if p.geom_type != "Polygon": continue
        from matplotlib.path import Path
        verts, codes = [], []
        for ringc in [p.exterior] + list(p.interiors):
            c = list(ringc.coords); verts += c
            codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        from matplotlib.patches import PathPatch
        a.add_patch(PathPatch(Path(verts, codes), fc=fc, ec=ec, lw=lw))


def section_yz(obj, x=0.0):
    """Cross-section on the plane X=x, returned as (y, z) rings."""
    shape = obj.val() if isinstance(obj, cq.Workplane) else obj
    if isinstance(obj, cq.Workplane) and len(obj.vals()) > 1:
        shape = cq.Compound.makeCompound(obj.vals())
    plane = cq.Face.makePlane(200, 200, basePnt=(x, 0, 0), dir=(1, 0, 0))
    sec = shape.intersect(plane)
    rings = []
    for f in sec.Faces():
        for w in [f.outerWire()] + f.innerWires():
            rings.append(chain_edges(w, lambda p: (p.y, p.z)))
    return sec, rings
