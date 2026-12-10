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


def export_glb(parts, path):
    """parts: list of (name, cq object, (r,g,b,a), metal, rough)."""
    scene = trimesh.Scene()
    R = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])   # Z-up -> Y-up
    for name, obj, rgba, metal, rough in parts:
        m = to_mesh(obj)
        m.apply_transform(R)
        mat = trimesh.visual.material.PBRMaterial(
            name=name, baseColorFactor=[int(c * 255) for c in rgba],
            metallicFactor=metal, roughnessFactor=rough,
            alphaMode="BLEND" if rgba[3] < 1 else "OPAQUE", doubleSided=True)
        m.visual = trimesh.visual.TextureVisuals(material=mat)
        scene.add_geometry(m, node_name=name, geom_name=name)
    scene.export(path)
