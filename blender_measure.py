"""Runs inside Blender: measures vehicle.glb (JSON) and renders it. Used by tasks_blender.py.

    blender --background --factory-startup --python-exit-code 1 --python blender_measure.py -- vehicle.glb out_dir [shots] [draft]
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

GLB, OUT, *REST = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(OUT)
SHOTS = {  # name: camera position, point it looks at, lens in mm
    "photo": ((8.6, 5.6, 2.1), (0.0, 0.1, 1.3), 42),        # about the view of the reference photo
    "side": ((0.0, 13.5, 1.6), (0.0, 0.0, 1.35), 56),
    "rear": ((-8.2, -6.4, 3.6), (0.0, 0.0, 1.25), 42),
    "detail": ((5.3, 3.3, 3.1), (0.6, 0.0, 1.75), 40),
}


DRAFT_ONLY = {"front": ((9.6, -5.4, 0.75), (0.1, -0.1, 1.4), 44)}  # for the agent's rounds, not judged


def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(GLB))
    bpy.context.view_layer.update()
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and o.data.polygons]


def points(objs, extra=None):
    out = []
    for o in objs:
        m = (extra @ o.matrix_world) if extra else o.matrix_world
        step = max(1, len(o.data.vertices) // 6000)
        out += [m @ o.data.vertices[i].co for i in range(0, len(o.data.vertices), step)]
    return out


def box(pts):
    if not pts:
        return None
    return [[min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]]


def family(o):
    """The object and everything parented below it, meshes only."""
    return [x for x in [o, *o.children_recursive] if x.type == "MESH" and x.data.polygons]


def topology(o):
    """Triangles, separate pieces, and the share of open edges, after joining the vertices glTF splits at sharp edges."""
    me = o.data
    key, ids = {}, []
    for v in me.vertices:
        k = tuple(round(c, 4) for c in v.co)
        ids.append(key.setdefault(k, len(key)))
    root = list(range(len(key)))

    def find(a):
        while root[a] != a:
            root[a] = root[root[a]]
            a = root[a]
        return a
    edges, tris, vol = {}, 0, 0.0
    for p in me.polygons:
        vs = [ids[i] for i in p.vertices]
        tris += len(vs) - 2
        for a, b in zip(vs, vs[1:] + vs[:1]):
            if a != b:
                edges[(min(a, b), max(a, b))] = edges.get((min(a, b), max(a, b)), 0) + 1
                root[find(a)] = find(b)
        c = [me.vertices[i].co for i in p.vertices]
        for i in range(1, len(c) - 1):
            vol += c[0].dot(c[i].cross(c[i + 1])) / 6
    return {"tris": tris, "pieces": len({find(i) for i in ids}), "open": sum(n == 1 for n in edges.values()) / max(1, len(edges)),
            "volume": vol * o.matrix_world.determinant(),
            "print": sum(x * x + 2 * y * y + 3 * z * z for x, y, z in key)}  # tells two builds apart


def streaks(grey):
    """The share of an image (8 x 8 fields) with hard parallel stripes, like a bar code: much more change across than along."""
    import numpy as np
    h, w = grey.shape
    k = max(1, w // 512)
    h, w = h // k, w // k
    g = grey[:h * k, :w * k].reshape(h, k, w, k).mean((1, 3))
    dx, dy = np.abs(np.diff(g, axis=1))[:-1], np.abs(np.diff(g, axis=0))[:, :-1]
    n, bad, s = 0, 0, max(1, min(h, w) // 8)
    for a in range(0, h - s, s):
        for b in range(0, w - s, s):
            x, y = sorted((float(dx[a:a + s, b:b + s].mean()), float(dy[a:a + s, b:b + s].mean())), reverse=True)
            n, bad = n + 1, bad + (x > 2.5 * y and x > 0.012)
    return bad / max(1, n)


def side_top():
    """Looking straight down beside the turret ring: the lowest thing seen between the hull roof and the upper side armour."""
    dg, low = bpy.context.evaluated_depsgraph_get(), 9.0
    for y in (1.35, 1.5, 1.6, -1.35, -1.5, -1.6):
        for x in (-2.2, -1.5, -0.8, -0.1, 0.6, 1.3):
            hit = bpy.context.scene.ray_cast(dg, Vector((x, y, 2.12)), Vector((0, 0, -1)))
            low = min(low, hit[1].z if hit[0] else 0.0)
    return low


def front_hole():
    """Looking from the side between the nose and the turret: the share of points where one looks deep into the vehicle, past the side."""
    dg, seen, deep = bpy.context.evaluated_depsgraph_get(), 0, 0
    for side in (1, -1):
        for z in (1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7):
            for i in range(14):
                hit = bpy.context.scene.ray_cast(dg, Vector((2.9 - i * 0.1, 4 * side, z)), Vector((0, -side, 0)))
                if hit[0]:
                    seen, deep = seen + 1, deep + (hit[1].y * side < 1.0)
    return deep / max(1, seen)


def outlines():
    """The model without its antennas, seen from the side without perspective: rows of cells of 5 cm from the top (z 3.2) down, x from 3.5 back to
    -3.5; g gun, l launcher, t turret, h the rest. And the heights of the hull and of the turret roof along the middle, by rays from above."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    groups = {"g": [], "l": [], "t": [], "h": [], "k": []}
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not o.data.polygons or "antenna" in o.name.lower():
            continue
        up, p = [o.name], o.parent
        while p:
            up.append(p.name)
            p = p.parent
        groups["g" if "gun_barrel" in up else "l" if "launcher" in up else "t" if "turret" in up else "k" if o.name.startswith(("track_", "sprocket_", "wheel_", "idler_")) else "h"].append(o)
    trees = {}
    for k, objs in groups.items():
        vs, fs = [], []
        for o in objs:
            n, m = len(vs), o.matrix_world
            vs += [m @ v.co for v in o.data.vertices]
            fs += [[n + i for i in p.vertices] for p in o.data.polygons]
        if fs:
            trees[k] = BVHTree.FromPolygons(vs, fs)
    # a thin rod (an antenna inside another object) is not part of the turret: a cell of the turret above 3.05 m does not count
    cell = lambda x, z: next((k for k in "gthkl" if k in trees and not (k == "t" and z > 3.05) and trees[k].ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0]), ".")
    side = ["".join(cell(3.475 - 0.05 * i, 3.175 - 0.05 * j) for i in range(140)) for j in range(64)]

    def top(k, x, ys):
        hits = [trees[k].ray_cast(Vector((x, y, 5)), Vector((0, 0, -1)))[0] for y in ys] if k in trees else []
        zs = sorted(h.z for h in hits if h)
        return zs[len(zs) // 2] if zs else None
    xs = [3.1 - 0.1 * i for i in range(62)]
    flank = {}
    for z in (1.35, 1.75):  # how far out the side stands, the median of both sides
        row = []
        for x in xs:
            hits = [trees["h"].ray_cast(Vector((x, 5 * s, z)), Vector((0, -s, 0)))[0] for s in (1, -1)] if "h" in trees else []
            row.append(min((abs(h.y) for h in hits if h), default=None))
        flank[str(z)] = row
    # from the front: y from 2.0 (left side of the vehicle) to -2.0, what stands nearest to the viewer
    def nearest(y, z):
        hits = [(trees[k].ray_cast(Vector((6, y, z)), Vector((-1, 0, 0)))[3], k) for k in trees if not (k == "t" and z > 3.05)]
        hits = [h for h in hits if h[0] is not None]
        return min(hits)[1] if hits else "."
    front = ["".join(nearest(1.975 - 0.05 * i, 3.175 - 0.05 * j) for i in range(80)) for j in range(64)]
    # the track from the front above the lower edge of the mudguards; the mantlet around the gun
    cover = [nearest(s * y, z) == "k" for s in (1, -1) for y in (1.05, 1.15, 1.25, 1.35) for z in (1.0, 1.05, 1.1, 1.15, 1.2)]
    gun = bpy.data.objects.get("gun_barrel")
    collar = None
    if gun and "t" in trees:
        c = gun.matrix_world.translation
        at = [trees["t"].ray_cast(Vector((6, c.y + dy, c.z + dz)), Vector((-1, 0, 0)))[0] for dy, dz in ((0.08, 0), (-0.08, 0), (0, 0.08), (0, -0.08))]
        collar = sorted(h.x for h in at if h)[len([h for h in at if h]) // 2] if any(at) else None
    return {"front": front, "track_bare": sum(cover) / len(cover), "collar": collar, "side": side, "x": xs, "hull_top": [top("h", x, (-0.8, -0.6, -0.4, -0.2, 0.0)) for x in xs], "turret_top": [top("t", x, (-0.8, -0.6, -0.45, -0.3, -0.15)) for x in xs], "flank": flank}


def image_color(socket):
    """The image that feeds a socket: its median colour (0-1) and the share of it where green is not below red, or None."""
    todo, seen = [l.from_node for l in socket.links], set()
    while todo:
        n = todo.pop()
        if n.name in seen:
            continue
        seen.add(n.name)
        if n.type == "TEX_IMAGE" and n.image and n.image.size[0]:
            import numpy as np
            px = np.empty(len(n.image.pixels), dtype=np.float32)
            n.image.pixels.foreach_get(px)
            w, h = n.image.size
            grey = px.reshape(h, w, -1)[:, :, :3].mean(2)
            px = px.reshape(-1, n.image.channels)[::37, :3]
            return {"streaks": streaks(grey), "median": [float(v) for v in np.median(px, axis=0)], "green": float((px[:, 1] >= px[:, 0]).mean())}
        todo += [l.from_node for i in n.inputs for l in i.links]
    return None


def measure():
    objs = load()
    every = {o.name: o for o in bpy.context.scene.objects}
    data = {"objects": {}, "materials": {}, "names": sorted(every)}
    shared = {}
    for o in objs:
        if o.data.name not in shared:
            shared[o.data.name] = topology(o)
    for o in every.values():
        fam = family(o)
        if not fam:
            continue
        own = o in objs
        origin = o.matrix_world.translation
        rec = {"box": box(points(fam)), "own_box": box(points([o])) if own else None, "origin": list(origin),
               "parents": [], "materials": [s.material.name for s in o.material_slots if s.material] if own else [],
               **(shared[o.data.name] if own else {"tris": 0, "pieces": 0, "open": 0, "volume": 0})}
        rec["family_open"] = max(shared[x.data.name]["open"] for x in fam)
        rec["family_tris"] = sum(shared[x.data.name]["tris"] for x in fam)
        p = o.parent
        while p:
            rec["parents"].append(p.name)
            p = p.parent
        if o.name.startswith(("wheel_", "sprocket_", "idler_")):  # turned about its axle it must stay in place
            r = Matrix.Translation(origin) @ Matrix.Rotation(math.radians(47), 4, "Y") @ Matrix.Translation(-origin)
            rec["turned"] = box(points(fam, r))
        if o.name.startswith("track_"):
            low = [p.x for p in points(fam) if p.z < 0.03]
            rec["contact"] = [min(low), max(low)] if low else None  # the part of the track that lies on the ground
        if o.name == "turret":
            r = Matrix.Translation(origin) @ Matrix.Rotation(math.radians(180), 4, "Z") @ Matrix.Translation(-origin)
            rec["turned"] = box(points(fam, r))
        data["objects"][o.name] = rec
    data["side_top"] = side_top()
    data["front_hole"] = front_hole()
    data["outline"] = outlines()
    for m in bpy.data.materials:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
        if b:
            g = lambda k: b.inputs[k].default_value if k in b.inputs else None
            data["materials"][m.name] = {"color": list(g("Base Color"))[:3], "textured": b.inputs["Base Color"].is_linked,
                                         "image": image_color(b.inputs["Base Color"]),
                                         "rough": g("Roughness"), "metal": g("Metallic")}
    data["no_material"] = [o.name for o in objs if not any(s.material for s in o.material_slots)]
    data["box"] = box(points([o for o in objs if o.name != "antenna" and "gun_barrel" not in
                              [o.name, *(q.name for q in _up(o))]]))
    data["low"] = min(p.z for p in points(objs))
    (OUT / "measure.json").write_text(json.dumps(data), encoding="utf-8")


def _up(o):
    while o.parent:
        o = o.parent
        yield o


def render():
    load()
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type in ("CAMERA", "LIGHT"):  # the light and the view are the same for every model
            bpy.data.objects.remove(o)

    def add(name, data):
        o = bpy.data.objects.new(name, data)
        sc.collection.objects.link(o)
        return o
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0))
    dirt = bpy.data.materials.new("studio_ground")
    b = dirt.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.17, 0.13, 0.095, 1)
    b.inputs["Roughness"].default_value = 0.95
    bpy.context.object.data.materials.append(dirt)
    sun = bpy.data.lights.new("studio_sun", "SUN")
    sun.energy, sun.angle, sun.color = 3.2, 0.06, (1, 0.95, 0.87)
    add("studio_sun", sun).rotation_euler = (math.radians(48), 0, math.radians(118))
    w = sc.world or bpy.data.worlds.new("studio")
    sc.world = w
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = (0.62, 0.72, 0.85, 1), 0.75
    cam = add("studio_cam", bpy.data.cameras.new("studio_cam"))
    sc.camera = cam
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "CPU", 28, True
    sc.cycles.max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 100
    shots = dict(SHOTS)
    if "draft" in REST:  # about a third of the time
        sc.render.resolution_percentage, sc.cycles.samples = 75, 16
        shots.update(DRAFT_ONLY)
    for name, (pos, at, lens) in shots.items():
        cam.location, cam.data.lens = pos, lens
        cam.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(OUT / f"{name}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":  # object_measure.py uses the functions of this file
    measure()
    if "shots" in REST:
        render()
