"""Compact GLB for the web viewer: one mesh per part, Y-up, metres->mm kept (units = mm)."""
import numpy as np
import trimesh
import cadquery as cq


def to_mesh(obj, tol=0.01, ang=0.15):
    shape = obj.val() if isinstance(obj, cq.Workplane) else obj
    if isinstance(obj, cq.Workplane) and len(obj.vals()) > 1:
        shape = cq.Compound.makeCompound(obj.vals())
    verts, tris = shape.tessellate(tol, ang)
    v = np.array([(p.x, p.y, p.z) for p in verts])
    f = np.array(tris)
    return trimesh.Trimesh(vertices=v, faces=f, process=True)


def to_mesh_exact(obj, tol=0.008, ang=0.10):
    """Fine mesh with normals evaluated on the CAD surface at each mesh node (via its UV coordinates).
    Vertices are not shared across CAD faces, so sharp edges stay sharp and long thin triangles on
    curved faces shade smoothly (no faceting pattern)."""
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.BRep import BRep_Tool
    from OCP.TopLoc import TopLoc_Location
    from OCP.BRepGProp import BRepGProp_Face
    from OCP.gp import gp_Pnt, gp_Vec
    from OCP.TopAbs import TopAbs_REVERSED
    shape = obj.val() if isinstance(obj, cq.Workplane) else obj
    if isinstance(obj, cq.Workplane) and len(obj.vals()) > 1:
        shape = cq.Compound.makeCompound(obj.vals())
    BRepMesh_IncrementalMesh(shape.wrapped, tol, False, ang, True)
    V, N, F = [], [], []
    for face in shape.Faces():
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face.wrapped, loc)
        if tri is None:
            continue
        trsf = loc.Transformation()
        rev = face.wrapped.Orientation() == TopAbs_REVERSED
        prop = BRepGProp_Face(face.wrapped)
        base = len(V)
        p, n = gp_Pnt(), gp_Vec()
        has_uv = tri.HasUVNodes()
        for i in range(1, tri.NbNodes() + 1):
            q = tri.Node(i).Transformed(trsf)
            V.append((q.X(), q.Y(), q.Z()))
            if has_uv:
                uv = tri.UVNode(i)
                prop.Normal(uv.X(), uv.Y(), p, n)
                if n.Magnitude() > 1e-12:
                    n.Normalize()
                    n.Transform(trsf)
                    N.append((n.X(), n.Y(), n.Z()))
                    continue
            N.append((0.0, 0.0, 0.0))
        for i in range(1, tri.NbTriangles() + 1):
            a, b, c = tri.Triangle(i).Get()
            if rev:
                b, c = c, b
            F.append((a - 1 + base, b - 1 + base, c - 1 + base))
    V, N, F = np.array(V), np.array(N), np.array(F)
    m = trimesh.Trimesh(vertices=V, faces=F, process=False)
    bad = np.linalg.norm(N, axis=1) < 0.5                 # fall back to mesh normals where UV was missing
    if bad.any():
        N[bad] = m.vertex_normals[bad]
    m = trimesh.Trimesh(vertices=V, faces=F, vertex_normals=N, process=False)
    return m


def export_glb(parts, path, exact=()):
    """parts: list of (name, cq object, (r,g,b,a), metal, rough)."""
    scene = trimesh.Scene()
    R = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])   # Z-up -> Y-up
    for name, obj, rgba, metal, rough in parts:
        if isinstance(exact, dict) and name in exact:
            m = to_mesh_exact(obj, *exact[name])
        elif name in exact:
            m = to_mesh_exact(obj)
        else:
            try:                                   # every part gets per-face normals: flat faces stay flat
                m = to_mesh_exact(obj, 0.01, 0.15)
            except Exception:
                m = to_mesh(obj)
        m.apply_transform(R)
        mat = trimesh.visual.material.PBRMaterial(
            name=name, baseColorFactor=[int(c * 255) for c in rgba],
            metallicFactor=metal, roughnessFactor=rough,
            alphaMode="BLEND" if rgba[3] < 1 else "OPAQUE", doubleSided=True)
        m.visual = trimesh.visual.TextureVisuals(material=mat)
        scene.add_geometry(m, node_name=name, geom_name=name)
    scene.export(path, file_type="glb", include_normals=True)
