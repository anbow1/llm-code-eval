"""Reference for m1_bradley: shows that every check can be passed. Simplified, not a benchmark for looks."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ---------------------------------------------------------------- materials
def mat(name, color, rough, metal=0.0, image=None, emit=None):
    m = bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    if image:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = image
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m


def paint_image(name, base, spread, n=512):
    """Blotchy paint, darker and browner at the bottom of the image (v = height on the vehicle)."""
    small = 32
    grid = [[random.random() for _ in range(small)] for _ in range(small)]
    px = []
    for y in range(n):
        fy, v = y / n * small, y / n
        y0, ty = int(fy) % small, fy % 1
        mud = max(0.0, 1 - v * 2.6)
        for x in range(n):
            fx = x / n * small
            x0, tx = int(fx) % small, fx % 1
            a = grid[y0][x0] * (1 - tx) + grid[y0][(x0 + 1) % small] * tx
            b = grid[(y0 + 1) % small][x0] * (1 - tx) + grid[(y0 + 1) % small][(x0 + 1) % small] * tx
            k = 1 + spread * (a * (1 - ty) + b * ty - 0.5)
            w = min(1.0, mud * (0.5 + a))
            px += [base[i] * k * (1 - w) + (0.30, 0.22, 0.14)[i] * w for i in range(3)] + [1.0]
    img = bpy.data.images.new(name, n, n)
    img.pixels = px
    img.pack()
    return img


PAINT = mat("paint", (0.12, 0.14, 0.07), 0.72, image=paint_image("paint", (0.36, 0.38, 0.25), 0.35))
DARK = mat("paint_dark", (0.055, 0.065, 0.035), 0.8)
RUBBER = mat("rubber", (0.022, 0.021, 0.02), 0.92)
STEEL = mat("track_steel", (0.16, 0.12, 0.09), 0.55, 0.8)
GUN = mat("gun_metal", (0.035, 0.035, 0.04), 0.4, 0.7)
GLASS = mat("glass", (0.05, 0.07, 0.08), 0.06, 0.2)
LENS = mat("orange_lens", (0.9, 0.22, 0.02), 0.25)
LAMP = mat("lamp", (0.8, 0.8, 0.75), 0.12, 0.4)


# ---------------------------------------------------------------- shapes: each adds to one bmesh in world coordinates
class Part:
    def __init__(self, name, origin=(0, 0, 0), parent=None):
        self.name, self.origin, self.parent, self.bm, self.mats = name, Vector(origin), parent, bmesh.new(), []

    def _done(self, tmp, m, matrix, bevel=0.0, seg=1):
        if bevel:
            bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=bevel, segments=seg, affect="EDGES", clamp_overlap=True)
        if matrix:
            tmp.transform(matrix)
        bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces[:])
        if tmp.calc_volume(signed=True) < 0:  # recalc_face_normals sometimes turns a closed piece inside out
            bmesh.ops.reverse_faces(tmp, faces=tmp.faces[:])
        if m not in self.mats:
            self.mats.append(m)
        for f in tmp.faces:
            f.material_index = self.mats.index(m)
        me = bpy.data.meshes.new("tmp")
        tmp.to_mesh(me)
        tmp.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    def box(self, c, s, m=None, rot=(0, 0, 0), bevel=0.012):
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1)
        bmesh.ops.scale(t, vec=s, verts=t.verts[:])
        r = Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
        self._done(t, m or PAINT, Matrix.Translation(c) @ r, min(bevel, min(s) * 0.3))
        return self

    def cyl(self, c, r, h, m=None, axis="Z", r2=None, n=24, bevel=0.0, tilt=None):
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
        rot = {"Z": Matrix(), "X": Matrix.Rotation(math.pi / 2, 4, "Y"), "Y": Matrix.Rotation(-math.pi / 2, 4, "X")}[axis]
        self._done(t, m or PAINT, Matrix.Translation(c) @ (tilt or Matrix()) @ rot, bevel)
        return self

    def prism(self, pts, y0, y1, m=None, bevel=0.015):
        """An (x, z) outline extruded from y0 to y1."""
        t = bmesh.new()
        f = t.faces.new([t.verts.new((x, y0, z)) for x, z in pts])
        up = bmesh.ops.extrude_face_region(t, geom=[f])["geom"]
        bmesh.ops.translate(t, vec=(0, y1 - y0, 0), verts=[v for v in up if isinstance(v, bmesh.types.BMVert)])
        self._done(t, m or PAINT, None, bevel)
        return self

    def ring(self, c, big, small, m=None, axis="Y", arc=1.0, n=14, k=6):
        """A torus, or a part of one with closed ends (a handle)."""
        t = bmesh.new()
        rows = []
        for i in range(n if arc == 1 else n + 1):
            a = 2 * math.pi * arc * i / n
            rows.append([t.verts.new(((big + small * math.cos(b)) * math.cos(a), small * math.sin(b), (big + small * math.cos(b)) * math.sin(a)))
                         for b in (2 * math.pi * j / k for j in range(k))])
        for i in range(n):
            p, q = rows[i], rows[(i + 1) % len(rows)]
            for j in range(k):
                t.faces.new((p[j], p[(j + 1) % k], q[(j + 1) % k], q[j]))
        if arc != 1:
            t.faces.new(rows[0])
            t.faces.new(rows[-1])
        rot = {"Y": Matrix(), "X": Matrix.Rotation(math.pi / 2, 4, "Z"), "Z": Matrix.Rotation(math.pi / 2, 4, "X")}[axis]
        self._done(t, m or DARK, Matrix.Translation(c) @ rot)
        return self

    def bolts(self, pts, axis="Y", r=0.016, h=0.02, m=None, tilt=None):
        for p in pts:
            self.cyl(p, r, h, m or DARK, axis, n=6, tilt=tilt)
        return self

    def finish(self):
        uv = self.bm.loops.layers.uv.new("UVMap")
        for f in self.bm.faces:
            f.smooth = True
            n = f.normal
            for l in f.loops:
                p = l.vert.co
                l[uv].uv = ((p.x if abs(n.x) < 0.8 else p.y) / 4, min(0.99, max(0.01, p.z / 3.2)))
        self.bm.transform(Matrix.Translation(-self.origin))
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        me.set_sharp_from_angle(angle=math.radians(35))
        o = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(o)
        if self.parent:
            o.parent = self.parent
            o.location = self.origin - Vector(self.parent["at"])
        else:
            o.location = self.origin
        o["at"] = tuple(self.origin)
        return o


# ---------------------------------------------------------------- hull
hull = Part("hull")
hull.prism([(3.0, 0.62), (3.14, 0.95), (3.14, 1.22), (-3.05, 1.22), (-3.05, 0.6), (-2.7, 0.45), (2.55, 0.45)], -0.95, 0.95, bevel=0.03)
hull.prism([(3.18, 1.2), (3.18, 1.36), (1.3, 2.02), (-3.0, 2.08), (-3.12, 1.95), (-3.12, 1.2)], -1.6, 1.6, bevel=0.03)
slope = math.atan2(2.02 - 1.36, 3.18 - 1.3)
tilt = Matrix.Rotation(slope, 4, "Y")
for y0, cols in ((0.13, 4), (-1.42, 5)):          # tiles on the front plate, in two blocks
    for r in range(4):
        for c in range(cols):
            u, y = 0.27 + r * 0.42, y0 + 0.155 + c * 0.315
            x, z = 3.18 - u * math.cos(slope), 1.36 + u * math.sin(slope)
            hull.box((x + 0.035, y, z + 0.06), (0.395, 0.295, 0.1), rot=(0, slope, 0), bevel=0.014)
            hull.bolts([(x + 0.035 + dx * math.cos(slope) + 0.055 * math.sin(slope), y + dy, z + 0.06 - dx * math.sin(slope) + 0.055 * math.cos(slope))
                        for dx in (-0.15, 0.15) for dy in (-0.1, 0.1)], axis="Z", r=0.013, h=0.02, tilt=tilt)
hull.box((3.17, 0, 1.24), (0.1, 2.5, 0.2), bevel=0.03)
hull.bolts([(3.225, -1.1 + i * 0.2, 1.24) for i in range(12)], axis="X")
for y in (-0.5, -0.36, 0.36, 0.5):                # towing eyes and shackles
    hull.box((3.17, y, 0.92), (0.12, 0.05, 0.16), DARK).ring((3.22, y, 0.79), 0.07, 0.018, axis="X")
for s in (1, -1):
    hull.prism([(3.27, 1.0), (3.23, 1.16), (3.1, 1.27), (2.4, 1.3), (2.4, 1.24), (3.05, 1.21), (3.17, 1.12), (3.2, 1.0)], s * 0.98, s * 1.56, bevel=0.01)
    for i in range(5):                            # upper side armour, in panels
        x = 2.02 - i * 1.13
        front = i == 0
        hull.prism([(x + (0.62 if front else 0.555), 1.27), (x + (0.1 if front else 0.555), 1.98), (x - 0.555, 1.98), (x - 0.555, 1.27)], s * 1.6, s * 1.77, bevel=0.014)
        hull.bolts([(x + dx, s * 1.775, z) for dx in (-0.48, -0.16, 0.16) for z in (1.34, 1.62)] + [(x + dx, s * 1.775, 1.9) for dx in (-0.48, -0.2)], r=0.02)
    hull.box((-1.0, s * 1.35, 2.1), (3.2, 0.1, 0.05))
for i in range(9):                                # engine deck, front right
    hull.box((1.02 - i * 0.09, -0.85, 2.075), (0.04, 0.9, 0.04), DARK, rot=(0, 0.5, 0), bevel=0.004)
hull.box((0.66, -0.85, 2.05), (0.95, 1.05, 0.035))
hull.box((-2.1, 0.0, 2.11), (1.0, 1.1, 0.06), bevel=0.02).ring((-2.1, 0.3, 2.16), 0.08, 0.014, axis="Y", arc=0.5)
hull.cyl((-0.35, -0.25, 2.1), 0.86, 0.1, DARK, n=48)
for i in range(18):
    hull.bolts([(-2.9 + i * 0.13, y, 2.085) for y in (-1.25, 1.2)], axis="Z")
for s in (1, -1):
    hull.box((-3.15, s * 1.25, 1.65), (0.12, 0.5, 0.6), bevel=0.02).box((-3.22, s * 1.42, 1.35), (0.03, 0.14, 0.09), LENS, bevel=0.005)
hull_o = hull.finish()

hatch = Part("driver_hatch", (0.98, 0.72, 2.1), hull_o)
hatch.cyl((0.98, 0.72, 2.12), 0.36, 0.09, n=32, bevel=0.015)
for a in (-0.9, -0.3, 0.3, 0.9):
    hatch.box((0.98 + 0.4 * math.cos(a), 0.72 + 0.4 * math.sin(a), 2.12), (0.09, 0.17, 0.09), rot=(0, 0, a)).box(
        (0.98 + 0.447 * math.cos(a), 0.72 + 0.447 * math.sin(a), 2.125), (0.01, 0.13, 0.05), GLASS, rot=(0, 0, a), bevel=0.002)
hatch.ring((0.9, 0.72, 2.17), 0.07, 0.012, arc=0.5).finish()

ramp = Part("ramp", (-3.12, 0, 0.75), hull_o)
ramp.box((-3.17, 0, 1.36), (0.1, 1.9, 1.24), bevel=0.02).box((-3.235, 0.42, 1.4), (0.04, 0.72, 0.95), bevel=0.012)
for y in (-0.8, 0.8):
    ramp.cyl((-3.2, y, 0.8), 0.05, 0.22, DARK, "Y")
ramp.ring((-3.25, 0.18, 1.4), 0.07, 0.012, axis="X", arc=0.5).bolts([(-3.23, y, z) for y in (-0.88, -0.5, -0.1, 0.88) for z in (0.95, 1.4, 1.85)], axis="X").finish()

for s, n in ((1, "L"), (-1, "R")):
    y = s * 1.18
    p = Part(f"headlight_{n}", (3.0, y, 1.6), hull_o)
    p.box((2.86, y, 1.63), (0.04, 0.42, 0.42)).box((2.98, y, 1.83), (0.3, 0.42, 0.03)).box((2.98, y + 0.2, 1.63), (0.3, 0.03, 0.42)).box((2.98, y - 0.2, 1.63), (0.3, 0.03, 0.42))
    p.cyl((2.96, y - s * 0.07, 1.56), 0.085, 0.16, DARK, "X").cyl((3.05, y - s * 0.07, 1.56), 0.07, 0.03, LAMP, "X")
    p.cyl((2.96, y + s * 0.07, 1.73), 0.07, 0.16, DARK, "X").cyl((3.05, y + s * 0.07, 1.73), 0.058, 0.03, LENS, "X").finish()
    k = Part(f"skirt_{n}", (0, s * 1.6, 1.25), hull_o)
    edges = [2.75, 1.75, 0.62, -0.51, -1.64, -2.85]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        k.prism([(a - 0.006, 1.24), (a - (0.45 if i == 0 else 0.006), 0.72), (b + (0.3 if i == 4 else 0.006), 0.72), (b + 0.006, 1.24)], s * 1.73, s * 1.79, bevel=0.01)
        k.bolts([(b + 0.12 + j * (a - b - 0.24) / 4, s * 1.793, 1.18) for j in range(5)])
        for f in (0.3, 0.7):
            k.ring((b + (a - b) * f, s * 1.79, 0.98), 0.065, 0.011, axis="Z", arc=-0.5 if s < 0 else 0.5)
    k.finish()

# ---------------------------------------------------------------- running gear
R, Z = 0.305, 0.375
for s, n in ((1, "L"), (-1, "R")):
    Y = s * 1.25
    for i in range(6):
        x = 1.95 - i * 0.78
        w = Part(f"wheel_{n}{i + 1}", (x, Y, Z), hull_o)
        for d in (-0.12, 0.12):
            w.cyl((x, Y + d, Z), R, 0.13, RUBBER, "Y", n=40, bevel=0.012).cyl((x, Y + d, Z), 0.235, 0.15, None, "Y", n=32, bevel=0.01)
        w.cyl((x, Y + s * 0.205, Z), 0.15, 0.03, DARK, "Y", n=28, bevel=0.008).cyl((x, Y + s * 0.235, Z), 0.075, 0.07, None, "Y", n=20, bevel=0.012)
        w.bolts([(x + 0.115 * math.cos(a), Y + s * 0.222, Z + 0.115 * math.sin(a)) for a in (j * math.pi / 4 for j in range(8))], r=0.014)
        w.finish()
        hx = Part(f"arm_{n}{i + 1}", (x, s * 0.95, 0.6), hull_o)
        hx.box((x + 0.16, s * 0.97, 0.47), (0.42, 0.06, 0.12), DARK, rot=(0, -0.55, 0)).finish()
    sp = Part(f"sprocket_{n}", (2.72, Y, 0.78), hull_o)
    for d in (-0.17, 0.17):
        sp.cyl((2.72, Y + d, 0.78), 0.25, 0.035, STEEL, "Y", n=36)
        for j in range(12):
            a = j * math.pi / 6
            sp.box((2.72 + 0.265 * math.cos(a), Y + d, 0.78 + 0.265 * math.sin(a)), (0.05, 0.03, 0.055), STEEL, rot=(0, -a, 0), bevel=0.006)
    sp.cyl((2.72, Y, 0.78), 0.17, 0.4, None, "Y", n=28, bevel=0.015)
    sp.bolts([(2.72 + 0.12 * math.cos(j * 0.785), Y + s * 0.205, 0.78 + 0.12 * math.sin(j * 0.785)) for j in range(8)]).finish()
    idl = Part(f"idler_{n}", (-2.66, Y, 0.72), hull_o)
    for d in (-0.12, 0.12):
        idl.cyl((-2.66, Y + d, 0.72), 0.27, 0.12, RUBBER, "Y", n=36, bevel=0.01).cyl((-2.66, Y + d, 0.72), 0.2, 0.14, None, "Y", n=28, bevel=0.01)
    idl.cyl((-2.66, Y + s * 0.21, 0.72), 0.07, 0.06, None, "Y").finish()

    # the track: links along a line around wheels, sprocket and idler
    line = [(1.95 - j * 0.1, 0.035) for j in range(40)]
    line += [(-1.95 - 0.55 * u, 0.035 + 0.44 * u ** 1.25) for u in (0.25, 0.5, 0.75, 1)]
    line += [(-2.66 + 0.31 * math.cos(a), 0.72 + 0.31 * math.sin(a)) for a in (math.radians(v) for v in range(-130, -271, -14))]
    line += [(-2.66 + j * 5.38 / 40, 1.03 + 0.06 * j / 40 - 0.05 * math.sin(math.pi * j / 40)) for j in range(1, 41)]
    line += [(2.72 + 0.315 * math.cos(a), 0.78 + 0.315 * math.sin(a)) for a in (math.radians(v) for v in range(80, -61, -14))]
    line += [(2.83 - 0.8 * u, 0.47 - 0.42 * u) for u in (0.33, 0.66)]
    pts = [Vector((a, 0, b)) for a, b in line] + [Vector((line[0][0], 0, line[0][1]))]
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + (b - a).length)
    links = round(acc[-1] / 0.152)

    def at(d):
        d %= acc[-1]
        j = next(q for q in range(1, len(acc)) if acc[q] >= d)
        return pts[j - 1].lerp(pts[j], (d - acc[j - 1]) / max(1e-9, acc[j] - acc[j - 1]))
    t = Part(f"track_{n}", (0, Y, 0), hull_o)
    for j in range(links):
        d = j * acc[-1] / links
        c, v = at(d), at(d + 0.05) - at(d - 0.05)
        a = -math.atan2(v.z, v.x)
        out = Vector((v.z, 0, -v.x)).normalized() * -1
        out = -out if (c - Vector((0, 0, 0.55))).dot(out) < 0 else out
        t.box((c.x, Y, c.z), (0.125, 0.52, 0.035), STEEL, rot=(0, a, 0), bevel=0.006)
        for q in (-0.13, 0.13):
            g = c + out * 0.02
            t.box((g.x, Y + q, g.z), (0.09, 0.2, 0.03), RUBBER, rot=(0, a, 0), bevel=0.008)
        g = c - out * 0.05
        t.box((g.x, Y, g.z), (0.05, 0.03, 0.08), STEEL, rot=(0, a, 0), bevel=0.008)
        for q in (-0.265, 0.265):
            t.cyl((c.x, Y + q * 0.97, c.z), 0.026, 0.03, STEEL, "Y", n=8)
    # stand exactly on the ground
    low = min(v.co.z for v in t.bm.verts)
    t.bm.transform(Matrix.Translation((0, 0, -low)))
    t.finish()

# ---------------------------------------------------------------- turret
T = (-0.35, -0.25, 2.12)
tur = Part("turret", T)
tx, ty = T[0], T[1]
tb = bmesh.new()
low = [(1.0, 0.45), (0.45, 0.95), (-0.75, 0.95), (-1.15, 0.6), (-1.15, -0.6), (-0.75, -0.95), (0.45, -0.95), (1.0, -0.45)]
a = [tb.verts.new((tx + x, ty + y, 2.14)) for x, y in low]
b = [tb.verts.new((tx + x * 0.8 - 0.05, ty + y * 0.82, 2.68)) for x, y in low]
tb.faces.new(a)
tb.faces.new(b)
for i in range(8):
    tb.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
tur._done(tb, PAINT, None, 0.02)
tur.box((tx + 0.7, ty, 2.42), (0.5, 0.62, 0.36), bevel=0.04)
tur.box((tx - 1.2, ty, 2.4), (0.35, 1.5, 0.36), DARK, bevel=0.02)                      # stowage
for i in range(7):
    tur.box((tx - 1.38, ty - 0.66 + i * 0.22, 2.4), (0.03, 0.025, 0.4), bevel=0.005)
for y, r in ((0.32, 0.3), (-0.38, 0.27)):                                               # hatches with vision blocks
    tur.cyl((tx - 0.3, ty + y, 2.73), r, 0.12, n=36, bevel=0.015).cyl((tx - 0.3, ty + y, 2.81), r * 0.8, 0.05, n=36, bevel=0.012)
    for i in range(7):
        q = -1.4 + i * 0.47
        tur.box((tx - 0.3 + r * math.cos(q), ty + y + r * math.sin(q), 2.76), (0.02, 0.09, 0.05), GLASS, rot=(0, 0, q), bevel=0.004)
tur.box((tx + 0.28, ty - 0.35, 2.81), (0.36, 0.42, 0.3), bevel=0.02).box((tx + 0.465, ty - 0.35, 2.84), (0.012, 0.3, 0.15), GLASS, bevel=0.003)
tur.box((tx + 0.22, ty + 0.3, 2.84), (0.3, 0.3, 0.25), bevel=0.02).box((tx + 0.375, ty + 0.3, 2.86), (0.012, 0.2, 0.13), GLASS, bevel=0.003)
for s in (1, -1):                                                                        # smoke grenade launchers
    for i in range(4):
        tur.cyl((tx + 0.98, ty + s * (0.42 + (i % 2) * 0.12), 2.28 + (i // 2) * 0.12), 0.042, 0.2, DARK, "X", n=14,
                tilt=Matrix.Rotation(s * 0.35, 4, "Z") @ Matrix.Rotation(-0.35, 4, "Y"))
tur.bolts([(tx - 0.6 + i * 0.15, ty + s * 0.83, 2.6) for i in range(7) for s in (1, -1)])
tur_o = tur.finish()

barrel = Part("gun_barrel", (tx + 0.95, ty, 2.42), tur_o)
bx = tx + 0.95
barrel.cyl((bx + 0.13, ty, 2.42), 0.13, 0.28, None, "X", r2=0.085, n=28, bevel=0.01).cyl((bx + 1.0, ty, 2.42), 0.036, 1.55, GUN, "X", r2=0.028, n=20)
barrel.cyl((bx + 1.83, ty, 2.42), 0.042, 0.14, GUN, "X", n=20, bevel=0.006)
for i in range(3):
    barrel.cyl((bx + 1.79 + i * 0.04, ty, 2.42), 0.047, 0.014, GUN, "X", n=20)
barrel.finish()
la = Part("launcher", (tx - 0.1, ty + 0.92, 2.4), tur_o)
ly = ty + 1.13
la.box((tx - 0.1, ly, 2.46), (1.2, 0.4, 0.52), bevel=0.04).box((tx + 0.51, ly, 2.46), (0.03, 0.34, 0.46), DARK, bevel=0.01).box((tx - 0.1, ty + 0.9, 2.42), (0.35, 0.2, 0.24), DARK)
la.bolts([(tx - 0.62 + i * 0.26, ly + 0.203, z) for i in range(5) for z in (2.27, 2.65)]).box((tx - 0.5, ly + 0.21, 2.58), (0.1, 0.03, 0.06), DARK).finish()
an = Part("antenna", (tx - 0.85, ty - 0.55, 2.7), tur_o)
an.cyl((tx - 0.85, ty - 0.55, 2.76), 0.045, 0.16, DARK).cyl((tx - 0.85, ty - 0.55, 3.8), 0.009, 2.0, GUN, r2=0.004, n=8).finish()

bpy.ops.export_scene.gltf(filepath="vehicle.glb", export_apply=True)
