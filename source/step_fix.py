"""Clean-up before a part is written to STEP, so strict CAD programs open it without losing faces.

clean_ring    drops points that sit almost on top of the previous one, so no near-zero edges are made
refit_edges   re-solves free-form edges that sit off the faces they bound (strict kernels work to 1e-5 mm)
"""
import math

import cadquery as cq
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Curve2d, BRepAdaptor_Surface

TOL = 3e-6


def clean_ring(coords, tol=0.004):
    """Closed outline (list of points, first point not repeated) without edges shorter than tol."""
    out = []
    for p in coords:
        if not out or math.dist(p[:2], out[-1][:2]) >= tol:
            out.append(p)
    while len(out) > 3 and math.dist(out[0][:2], out[-1][:2]) < tol:
        out.pop()
    return out


def solid_outline(poly, sliver=0.002):
    """Shapely polygon without hairline holes (left where two drawn arcs almost meet)."""
    from shapely.geometry import Polygon
    return Polygon(poly.exterior.coords, [i.coords for i in poly.interiors if Polygon(i).area > sliver])


def edge_dev(e, f, n=20):
    """Largest distance between an edge's 3D curve and the same edge on the face's surface."""
    su, c, c2 = BRepAdaptor_Surface(f.wrapped), BRepAdaptor_Curve(e.wrapped), BRepAdaptor_Curve2d(e.wrapped, f.wrapped)
    a, b = c.FirstParameter(), c.LastParameter()
    m = 0.0
    for k in range(n + 1):
        t = a + (b - a) * k / n
        uv = c2.Value(t)
        m = max(m, c.Value(t).Distance(su.Value(uv.X(), uv.Y())))
    return m


def _nearest(surf, p):
    from OCP.GeomAPI import GeomAPI_ProjectPointOnSurf
    from OCP.GeomLProp import GeomLProp_SLProps
    pr = GeomAPI_ProjectPointOnSurf(p, surf)
    u, v = pr.LowerDistanceParameters()
    q = pr.NearestPoint()
    return q, GeomLProp_SLProps(surf, u, v, 1, 1e-9).Normal()


def _onto_both(s1, s2, p):
    """The point nearest to p that lies on both surfaces."""
    from OCP.gp import gp_Pnt
    for _ in range(8):
        (q1, n1), (q2, n2) = _nearest(s1, p), _nearest(s2, p)
        d1 = sum((getattr(q1, k)() - getattr(p, k)()) * getattr(n1, k)() for k in "XYZ")
        d2 = sum((getattr(q2, k)() - getattr(p, k)()) * getattr(n2, k)() for k in "XYZ")
        if max(abs(d1), abs(d2)) < 1e-9:
            break
        c = n1.Dot(n2)
        det = 1 - c * c
        if det < 1e-6:                       # surfaces nearly tangent here: split the difference
            a, b = d1 / 2, d2 / 2
        else:
            a, b = (d1 - c * d2) / det, (d2 - c * d1) / det
        p = gp_Pnt(*(getattr(p, k)() + a * getattr(n1, k)() + b * getattr(n2, k)() for k in "XYZ"))
    return p


def refit_edges(shape, tol=TOL):
    """Returns (shape, number of edges re-solved)."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
    from OCP.BRepTools import BRepTools_ReShape
    from OCP.GeomAPI import GeomAPI_Interpolate
    from OCP.ShapeFix import ShapeFix_Shape
    from OCP.TColgp import TColgp_HArray1OfPnt
    from OCP.TopAbs import TopAbs_Orientation
    from OCP.TopExp import TopExp
    faces = shape.Faces()
    users = {}
    for f in faces:
        for e in f.Edges():
            users.setdefault(e.hashCode(), [e, []])[1].append(f)
    rs, n_fix = BRepTools_ReShape(), 0
    for e, fs in users.values():
        if len(fs) != 2 or e.geomType() == "LINE" or max(edge_dev(e, f) for f in fs) <= tol:
            continue
        fwd = cq.Edge(e.wrapped.Oriented(TopAbs_Orientation.TopAbs_FORWARD))
        c = BRepAdaptor_Curve(fwd.wrapped)
        a, b = c.FirstParameter(), c.LastParameter()
        s1, s2 = (BRep_Tool.Surface_s(f.wrapped) for f in fs)
        n = int(min(1200, max(24, e.Length() / 0.12)))
        v1, v2 = TopExp.FirstVertex_s(fwd.wrapped), TopExp.LastVertex_s(fwd.wrapped)
        loop = v1.IsSame(v2)
        pts = [_onto_both(s1, s2, c.Value(a + (b - a) * k / n)) for k in range(1, n)]
        pts = [BRep_Tool.Pnt_s(v1)] + pts + ([] if loop else [BRep_Tool.Pnt_s(v2)])
        arr = TColgp_HArray1OfPnt(1, len(pts))
        for i, p in enumerate(pts):
            arr.SetValue(i + 1, p)
        it = GeomAPI_Interpolate(arr, loop, 1e-9)
        it.Perform()
        if not it.IsDone():
            continue
        mk = BRepBuilderAPI_MakeEdge(it.Curve(), v1, v2)
        if mk.IsDone():
            rs.Replace(fwd.wrapped, mk.Edge())
            n_fix += 1
    if not n_fix:
        return shape, 0
    new = rs.Apply(shape.wrapped)
    fx = ShapeFix_Shape(new)
    fx.SetPrecision(1e-6)
    fx.SetMaxTolerance(1e-4)
    fx.Perform()
    out = cq.Shape.cast(fx.Shape())
    if not out.isValid() or len(out.Solids()) != len(shape.Solids()) or len(out.Faces()) != len(faces):
        return shape, 0
    return out, n_fix


def worst(shape):
    return max((edge_dev(e, f) for f in shape.Faces() for e in f.Edges()), default=0.0)


def round_trip(shape):
    """The shape as another program would read it: written to STEP and read back."""
    import os
    import tempfile
    fd, path = tempfile.mkstemp(suffix=".step")
    os.close(fd)
    try:
        cq.exporters.export(cq.Workplane(obj=shape), path)
        return cq.importers.importStep(path).val()
    finally:
        os.remove(path)


def tidy(obj, passes=5, goal=8e-6):
    """Workplane in, workplane out. Repeats the repair until the saved file itself measures clean, and keeps the best."""
    if len(obj.vals()) != 1 or not obj.val().Solids():
        return obj
    best = obj.val()
    s = round_trip(best)
    low = worst(s)
    for _ in range(passes):
        if low <= goal:
            break
        s, n = refit_edges(s)
        s = round_trip(s)
        w = worst(s)
        if w < low and s.isValid() and len(s.Solids()) == len(best.Solids()):
            best, low = s, w
        if not n:
            break
    return obj.newObject([best])
