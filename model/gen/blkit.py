"""Thin CSG helpers over Blender's exact boolean solver.

Every part in housekit.py is described as an ordered list of add/sub primitives.
Blender is used only as a boolean engine; nothing here depends on a .blend file.
"""
import bpy, bmesh, math


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _new_cube():
    bpy.ops.mesh.primitive_cube_add(size=1)
    return bpy.context.object


def box(x0, y0, z0, x1, y1, z1, name="box"):
    o = _new_cube()
    o.name = name
    o.scale = (x1 - x0, y1 - y0, z1 - z0)
    o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bpy.ops.object.transform_apply(location=True, scale=True)
    return o


def cyl(x, y, z0, z1, d, name="cyl", seg=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=d / 2,
                                        depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    o = bpy.context.object
    o.name = name
    bpy.ops.object.transform_apply(location=True, scale=True)
    return o


def _apply(a, b, op):
    m = a.modifiers.new("bool", "BOOLEAN")
    m.object = b
    m.operation = op
    m.solver = "EXACT"
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(b, do_unlink=True)
    return a


EPS = 0.005   # additive primitives are inflated by this much per face, so that
              # solids which are meant to touch actually interpenetrate. Exact
              # booleans leave an internal face behind when two operands only
              # kiss, and that is what makes a part non-manifold.


_N = [0]


def _inflate(o, e=None):
    """Grow a primitive by `e` on every face, about its own bounding-box centre.

    Each successive primitive gets a very slightly different epsilon. Nested
    boxes that share an outer face would otherwise stay exactly coplanar after
    inflation, and coplanar union operands are what the exact solver chokes on.
    """
    if e is None:
        _N[0] += 1
        e = EPS * (1.0 + 0.017 * (_N[0] % 23))
    vs = [v.co for v in o.data.vertices]
    lo = [min(v[i] for v in vs) for i in range(3)]
    hi = [max(v[i] for v in vs) for i in range(3)]
    for v in o.data.vertices:
        for i in range(3):
            d = hi[i] - lo[i]
            if d < 1e-9:
                continue
            c = (lo[i] + hi[i]) / 2
            v.co[i] = c + (v.co[i] - c) * (d + 2 * e) / d
    o.data.update()
    return o


def build(ops, name="part"):
    """ops: list of ('+'|'-', object). All unions are applied before any cut,
    so a cutter never has to resolve against half-built geometry."""
    adds = [o for s, o in ops if s == "+"]
    cuts = [o for s, o in ops if s == "-"]
    base, adds = adds[0], adds[1:]
    base.name = name
    for o in adds:
        _apply(base, _inflate(o), "UNION")
    for o in cuts:
        _apply(base, o, "DIFFERENCE")
    bpy.context.view_layer.objects.active = base
    me = base.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me)
    bm.free()
    return base


def check(obj):
    """Return (n_boundary_edges, n_nonmanifold_edges) for a built part."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bnd = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    non = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    bm.free()
    return bnd, non


def export_stl(obj, path):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True,
                          global_scale=1.0, ascii_format=False)


def bbox(obj):
    vs = [obj.matrix_world @ v.co for v in obj.data.vertices]
    lo = [min(v[i] for v in vs) for i in range(3)]
    hi = [max(v[i] for v in vs) for i in range(3)]
    return lo, hi
