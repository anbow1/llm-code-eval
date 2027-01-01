"""Runs inside Blender: measures the model of any object against its object.json and renders it. Used by object_model.py.

    blender --background --factory-startup --python-exit-code 1 --python object_measure.py -- model.glb out_dir object.json [shots] [draft]

For every part it writes the outline from the side, the front and above (lowest and highest point in each of many columns), without perspective
and without what is fixed to it as an object of its own: bolts and struts below the body do not change the body's outline. Only a part that is an empty is measured with all below it.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_measure as BM  # noqa: E402  reads GLB and OUT from the same arguments
from object_model import VIEWS, all_parts, load  # noqa: E402

SPEC = load(Path(BM.REST[0]))
COLUMNS = 240
SIZE = SPEC["size"]
BIG = max(SIZE)


def mesh_of(objs):
    """Points and edges of some objects in world coordinates."""
    pts, edges, n = [], [], 0
    for o in objs:
        me = o.data
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        m = np.array(o.matrix_world)
        v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        e = np.empty(len(me.edges) * 2, dtype=np.int64)
        me.edges.foreach_get("vertices", e)
        pts.append(v)
        edges.append(e.reshape(-1, 2) + n)
        n += len(v)
    return (np.concatenate(pts), np.concatenate(edges)) if pts else (np.zeros((0, 3)), np.zeros((0, 2), dtype=np.int64))


def profile(pts, edges, u, v):
    """In each column along axis u: the lowest and the highest v of the outline. The outline of triangles lies on their edges."""
    a, b = pts[edges[:, 0]], pts[edges[:, 1]]
    swap = a[:, u] > b[:, u]
    a[swap], b[swap] = b[swap].copy(), a[swap].copy()
    lo, hi = float(pts[:, u].min()), float(pts[:, u].max())
    low, high = [], []
    for i in range(COLUMNS):
        x = lo + (hi - lo) * (i + 0.5) / COLUMNS
        m = (a[:, u] <= x) & (b[:, u] >= x) & (b[:, u] > a[:, u])
        if not m.any():
            low.append(None)
            high.append(None)
            continue
        z = a[m, v] + (b[m, v] - a[m, v]) * (x - a[m, u]) / (b[m, u] - a[m, u])
        low.append(round(float(z.min()), 4))
        high.append(round(float(z.max()), 4))
    return {"from": lo, "to": hi, "low": low, "high": high}


def measure():
    objs = BM.load()
    every = {o.name: o for o in bpy.context.scene.objects}
    names = {p["name"] for p in all_parts(SPEC)}
    shared = {}
    for o in objs:
        if o.data.name not in shared:
            shared[o.data.name] = BM.topology(o)
    owner = {}  # every mesh belongs to the nearest part above it that object.json names
    for o in objs:
        p = o
        while p and p.name not in names:
            p = p.parent
        owner[o.name] = p.name if p else None
    data = {"objects": {}, "names": sorted(every), "parts": {}, "materials": {}}
    for o in objs:
        t = shared[o.data.name]
        data["objects"][o.name] = {"box": BM.box(BM.points([o])), "origin": list(o.matrix_world.translation), "part": owner[o.name],
                                   "materials": [s.material.name for s in o.material_slots if s.material], **t}
    for name in sorted(names & set(every)):
        mine = [o for o in objs if owner[o.name] == name]
        if not mine:
            continue
        all_of_it = BM.box(BM.points(mine))
        pts, edges = mesh_of([every[name]] if every[name] in objs else mine)
        origin = every[name].matrix_world.translation
        up, p = [], every[name].parent
        while p:
            up.append(p.name)
            p = p.parent
        data["parts"][name] = {"box": [pts.min(0).tolist(), pts.max(0).tolist()], "all_box": all_of_it, "origin": list(origin), "parents": up, "mean": pts.mean(0).tolist(),
                               "tris": sum(shared[o.data.name]["tris"] for o in mine), "open": max(shared[o.data.name]["open"] for o in mine),
                               "volume": sum(shared[o.data.name]["volume"] for o in mine),
                               "reach": [float(np.sqrt(((np.delete(pts, k, 1) - np.delete(np.array(origin), k)) ** 2).sum(1)).max()) for k in range(3)],
                               "views": {w: profile(pts, edges, *VIEWS[w]) for w in VIEWS}}
    for m in bpy.data.materials:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
        if b:
            g = lambda k: b.inputs[k].default_value if k in b.inputs else None
            data["materials"][m.name] = {"color": list(g("Base Color"))[:3], "textured": b.inputs["Base Color"].is_linked, "image": BM.image_color(b.inputs["Base Color"]),
                                         "rough": g("Roughness"), "metal": g("Metallic")}
    data["no_material"] = [o.name for o in objs if not any(s.material for s in o.material_slots)]
    out = set(SPEC["not_in_size"])
    inside = [o for o in objs if owner[o.name] not in out and "antenna" not in o.name.lower()]
    data["box"], data["low"] = BM.box(BM.points(inside or objs)), min(p.z for p in BM.points(objs))
    (BM.OUT / "measure.json").write_text(json.dumps(data), encoding="utf-8")


def camera(azimuth, height, lens=45):
    """Position and target for a view of the whole object as object.json describes it, so that the camera is the same for every version.
    azimuth: 0 = from the front, 90 = from its left side; height: degrees above the horizon."""
    lo, hi = SPEC["box"]
    at = (Vector(lo) + Vector(hi)) / 2
    L, W, H = (c / 2 for c in SIZE)
    # the body has to fill the picture; a rotor may reach a little beyond it
    corners = [Vector((x * L, y * W, H + z * H)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    corners += [at + 0.6 * (Vector((x, y, z)) - at) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    a, h = math.radians(azimuth), math.radians(height)
    d = Vector((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
    rot = (-d).to_track_quat("-Z", "Y").to_matrix().transposed()
    wide, tall = 18 / lens, 18 / lens * 9 / 16
    far = 0.0
    for c in corners:
        p = rot @ (c - at)
        far = max(far, p.z + abs(p.x) / wide / 0.92, p.z + abs(p.y) / tall / 0.90)
    return at + d * far, at, lens


def render():
    BM.load()
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)

    def add(name, data):
        o = bpy.data.objects.new(name, data)
        sc.collection.objects.link(o)
        return o
    if SPEC["ground"]:
        bpy.ops.mesh.primitive_plane_add(size=40 * BIG, location=(0, 0, 0))
        g = bpy.data.materials.new("studio_ground")
        b = g.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.16, 0.15, 0.14, 1)
        b.inputs["Roughness"].default_value = 0.95
        bpy.context.object.data.materials.append(g)
    sun = bpy.data.lights.new("studio_sun", "SUN")
    sun.energy, sun.angle, sun.color = 3.2, 0.06, (1, 0.95, 0.87)
    add("studio_sun", sun).rotation_euler = (math.radians(48), 0, math.radians(118))
    w = sc.world or bpy.data.worlds.new("studio")
    sc.world = w
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = (0.62, 0.72, 0.85, 1), 0.75
    cam = add("studio_cam", bpy.data.cameras.new("studio_cam"))
    cam.data.clip_start, cam.data.clip_end = BIG / 1000, BIG * 100
    sc.camera = cam
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = "CPU", 28, True, 4
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 100
    if "draft" in BM.REST:
        sc.render.resolution_percentage, sc.cycles.samples = 75, 16
    for name, (azimuth, height) in SPEC["cameras"].items():
        pos, at, lens = camera(azimuth, height)
        cam.location, cam.data.lens = pos, lens
        cam.rotation_euler = (at - pos).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(BM.OUT / f"{name}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    measure()
    if "shots" in BM.REST:
        render()
