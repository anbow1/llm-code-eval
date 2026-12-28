```python
"""M2A2 Bradley IFV - procedural Blender 5.3 build script."""
import bpy
import bmesh
import math
import random
from mathutils import Matrix, Vector

random.seed(2024)

# ---------------------------------------------------------------- materials
def make_mat(name, color, rough=0.75, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m

MATS = [
    make_mat("olive_paint", (0.145, 0.165, 0.095), 0.80, 0.03),   # 0
    make_mat("olive_worn",  (0.215, 0.230, 0.140), 0.72, 0.05),   # 1
    make_mat("olive_dark",  (0.100, 0.115, 0.068), 0.84, 0.03),   # 2
    make_mat("dust",        (0.385, 0.325, 0.220), 0.95, 0.0),    # 3
    make_mat("mud",         (0.235, 0.175, 0.110), 0.96, 0.0),    # 4
    make_mat("rubber",      (0.048, 0.047, 0.044), 0.90, 0.0),    # 5
    make_mat("bare_steel",  (0.340, 0.345, 0.350), 0.46, 0.85),   # 6
    make_mat("dark_steel",  (0.120, 0.125, 0.130), 0.55, 0.78),   # 7
    make_mat("glass",       (0.440, 0.530, 0.560), 0.12, 0.15),   # 8
    make_mat("orange_lens", (0.850, 0.290, 0.025), 0.22, 0.05),   # 9
    make_mat("red_lens",    (0.560, 0.045, 0.030), 0.25, 0.05),   # 10
    make_mat("rust_steel",  (0.250, 0.165, 0.095), 0.80, 0.35),   # 11
    make_mat("dust_light",  (0.460, 0.405, 0.290), 0.96, 0.0),    # 12
    make_mat("mud_olive",   (0.210, 0.185, 0.120), 0.96, 0.0),    # 13
    make_mat("dust_olive",  (0.275, 0.255, 0.175), 0.96, 0.0),    # 14
]
(P, W, D, DUST, MUD, RUB, STEEL, DSTEEL, GLASS, ORANGE, RED,
 RUST, DUST2, MUD_O, DUST_O) = range(len(MATS))


# ---------------------------------------------------------------- geometry helpers
class B:
    """Multi-primitive bmesh builder. All dimensions in metres."""
    def __init__(self):
        self.bm = bmesh.new()

    def _tag(self, geom, mat, smooth=False):
        if isinstance(mat, int):
            mat = MATS[mat]
        idx = MATS.index(mat)
        for f in geom:
            if isinstance(f, bmesh.types.BMFace) and f.is_valid:
                f.material_index = idx
                f.smooth = smooth

    def box(self, c, s, mat=P, bevel=0.0, rot=None):
        """Axis aligned box at center c with size s=(sx,sy,sz)."""
        ret = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = ret["verts"]
        M = Matrix.Diagonal((s[0], s[1], s[2], 1.0))
        if rot is not None:
            M = rot @ M
        M = Matrix.Translation(Vector(c)) @ M
        bmesh.ops.transform(self.bm, matrix=M, verts=verts)
        faces = list({f for v in verts for f in v.link_faces})
        if bevel > 0:
            edges = list({e for v in verts for e in v.link_edges})
            res = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel,
                                  segments=1, affect='EDGES', clamp_overlap=True)
            self._tag([f for v in res['verts'] for f in v.link_faces], mat)
        self._tag(faces, mat)
        return verts

    def cyl(self, c, r, depth, mat=P, axis='Z', seg=16, r2=None, bevel=0.0):
        ret = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False,
                                    segments=seg, radius1=r,
                                    radius2=r if r2 is None else r2, depth=depth)
        verts = ret["verts"]
        if axis == 'X':
            R = Matrix.Rotation(math.pi / 2, 4, 'Y')
        elif axis == 'Y':
            R = Matrix.Rotation(math.pi / 2, 4, 'X')
        else:
            R = Matrix.Identity(4)
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ R, verts=verts)
        faces = list({f for v in verts for f in v.link_faces})
        if bevel > 0:
            edges = list({e for v in verts for e in v.link_edges})
            res = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel,
                                  segments=1, affect='EDGES', clamp_overlap=True)
            self._tag([f for v in res['verts'] for f in v.link_faces], mat)
        self._tag(faces, mat)
        return verts

    def prism_xz(self, pts, y0, y1, mat=P, bevel=0.0):
        """Extrude a 2D polygon in (x,z) from y0 to y1."""
        n = len(pts)
        vs = []
        for y in (y0, y1):
            for x, z in pts:
                vs.append(self.bm.verts.new((x, y, z)))
        faces = []
        faces.append(self.bm.faces.new(vs[:n][::-1]))
        faces.append(self.bm.faces.new(vs[n:]))
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new((vs[i], vs[j], vs[n + j], vs[n + i])))
        if bevel > 0:
            edges = list({e for f in faces for e in f.edges})
            res = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel,
                                  segments=1, affect='EDGES', clamp_overlap=True)
            self._tag([f for v in res['verts'] for f in v.link_faces], mat)
        self._tag(faces, mat)

    def prism_yz(self, pts, x0, x1, mat=P, bevel=0.0):
        """Extrude a 2D polygon in (y,z) from x0 to x1."""
        n = len(pts)
        vs = []
        for x in (x0, x1):
            for y, z in pts:
                vs.append(self.bm.verts.new((x, y, z)))
        faces = [self.bm.faces.new(vs[:n]), self.bm.faces.new(vs[n:][::-1])]
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new((vs[i], vs[n + i], vs[n + j], vs[j])))
        if bevel > 0:
            edges = list({e for f in faces for e in f.edges})
            res = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel,
                                  segments=1, affect='EDGES', clamp_overlap=True)
            self._tag([f for v in res['verts'] for f in v.link_faces], mat)
        self._tag(faces, mat)

    def ring(self, c, r_in, r_out, width, mat=P, axis='Y', seg=24):
        """Hollow cylindrical ring (tyre, rim, guide)."""
        if axis == 'Y':
            def P3(a, rad, dy):
                return (c[0] + rad * math.cos(a), c[1] + dy, c[2] + rad * math.sin(a))
        elif axis == 'X':
            def P3(a, rad, dy):
                return (c[0] + dy, c[1] + rad * math.cos(a), c[2] + rad * math.sin(a))
        else:
            def P3(a, rad, dy):
                return (c[0] + rad * math.cos(a), c[1] + rad * math.sin(a), c[2] + dy)
        vs = []
        for dy in (-width / 2, width / 2):
            for rad in (r_in, r_out):
                for i in range(seg):
                    vs.append(self.bm.verts.new(P3(2 * math.pi * i / seg, rad, dy)))
        faces = []
        for k in range(4):
            a = k * seg
            b = ((k + 1) % 4) * seg
            # ring indices: 0=lo_in,1=lo_out,2=hi_in,3=hi_out
            pairs = [(0, 1), (1, 3), (3, 2), (2, 0)]
            i0, i1 = pairs[k]
            for i in range(seg):
                j = (i + 1) % seg
                faces.append(self.bm.faces.new((vs[a + i], vs[a + j],
                                                vs[b + j], vs[b + i])))
        self._tag(faces, mat)

    def loft(self, rings, mat=P, cap=True):
        """Connect equal-length 3D rings into a closed solid."""
        n = len(rings[0])
        vs = [[self.bm.verts.new(p) for p in ring] for ring in rings]
        faces = []
        for r in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                faces.append(self.bm.faces.new((vs[r][i], vs[r][j],
                                                vs[r + 1][j], vs[r + 1][i])))
        if cap:
            faces.append(self.bm.faces.new(vs[0][::-1]))
            faces.append(self.bm.faces.new(vs[-1]))
        self._tag(faces, mat)

    def tube(self, pts, rad, mat=DSTEEL, seg=8, closed=False):
        """Round bar along a polyline (handles, towing eyes, rails)."""
        rings = []
        n = len(pts)
        for i, p in enumerate(pts):
            p = Vector(p)
            if i == 0:
                t = (Vector(pts[1]) - p).normalized()
            elif i == n - 1:
                t = (p - Vector(pts[-2])).normalized()
            else:
                t = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
            up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            u = t.cross(up).normalized()
            v = t.cross(u).normalized()
            rings.append([tuple(p + rad * (math.cos(2 * math.pi * k / seg) * u +
                                           math.sin(2 * math.pi * k / seg) * v))
                          for k in range(seg)])
        self.loft(rings, mat, cap=not closed)

    def rotate(self, matrix):
        bmesh.ops.transform(self.bm, matrix=matrix, verts=self.bm.verts)

    def finish(self, name, loc=(0, 0, 0), parent=None, smooth=False):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in MATS:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.location = Vector(loc)
        if parent is not None:
            obj.parent = parent
        if smooth:
            for p in mesh.polygons:
                p.use_smooth = True
        return obj


def bolt(b, pos, r=0.010, h=0.008, axis='Y', mat=W):
    b.cyl(pos, r, h, mat=mat, axis=axis, seg=6)


def row_bolts(b, p0, p1, count, r=0.010, h=0.008, axis='Y', mat=W):
    for i in range(count):
        t = i / max(1, count - 1)
        p = tuple(p0[k] + t * (p1[k] - p0[k]) for k in range(3))
        bolt(b, p, r, h, axis, mat)


def mirror_pts(pts, s):
    return [(x, s * y, z) for (x, y, z) in pts]


# ---------------------------------------------------------------- scene setup
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for d in list(bpy.data.meshes):
    bpy.data.meshes.remove(d)

# ---------------------------------------------------------------- Constants
HULL_HALF_W = 1.46
SKIRT_Y = 1.62
SIDE_Y = 1.80
WHEEL_X = [1.58, 0.92, 0.26, -0.40, -1.06, -1.72]
WHEEL_Z = 0.355
WHEEL_R = 0.305
TRACK_Y = 1.30
TRACK_W = 0.53
SPROCKET = (2.48, 0.50)
IDLER = (-2.52, 0.48)
TURRET_POS = (-0.20, -0.14, 2.08)

# ---------------------------------------------------------------- dimensions
HULL_HALF_W = 1.46
SKIRT_Y = 1.64
SIDE_Y = 1.71
WHEEL_X = [1.58, 0.92, 0.26, -0.40, -1.06, -1.72]
WHEEL_Z = 0.355
WHEEL_R = 0.305
TRACK_Y = 1.30
TRACK_W = 0.53
SPROCKET = (2.48, 0.47)
IDLER = (-2.52, 0.47)
GLACIS_A = 0.675            # slope of the front upper plate
GLACIS_C = (2.42, 0.0, 1.62)
TURRET_POS = (-0.20, -0.14, 2.08)


def glacis_pt(u, v, w):
    """Point in the frame of the sloped front armour block (u up-slope, v across, w out)."""
    ca, sa = math.cos(GLACIS_A), math.sin(GLACIS_A)
    return (GLACIS_C[0] + ca * u + sa * w,
            GLACIS_C[1] + v,
            GLACIS_C[2] - sa * u + ca * w)


# ---------------------------------------------------------------- hull
def build_hull():
    b = B()
    # lower hull tub between the tracks
    b.prism_xz([(-3.14, 0.47), (2.78, 0.47), (3.14, 0.74),
                (3.14, 1.20), (-3.14, 1.20)], -1.29, 1.29, P)
    # upper hull with sloped front plate
    b.prism_xz([(-3.14, 1.18), (2.92, 1.18), (1.92, 2.02),
                (-3.14, 2.02)], -1.47, 1.47, P)
    # rounded lower nose, central part between mudguards
    b.box((2.98, 0.0, 0.86), (0.34, 2.30, 0.58), P, bevel=0.07)
    b.box((3.13, 0.0, 1.06), (0.08, 2.24, 0.14), W, bevel=0.02)
    # roof lip along upper hull sides
    for s in (1, -1):
        b.box((-0.60, s * 1.46, 2.03), (5.05, 0.07, 0.05), W)
    # towing eyes and shackles on the nose (two pairs)
    for sy in (-0.78, 0.78):
        b.box((3.12, sy, 0.95), (0.07, 0.30, 0.18), DSTEEL, bevel=0.01)
        for dy in (-0.09, 0.09):
            pts = [(3.13, sy + dy - 0.045, 0.94),
                   (3.25, sy + dy - 0.045, 0.92),
                   (3.27, sy + dy, 0.80),
                   (3.25, sy + dy + 0.045, 0.68),
                   (3.13, sy + dy + 0.045, 0.70)]
            b.tube(pts, 0.017, DSTEEL, seg=8)
        b.cyl((3.20, sy, 0.83), 0.020, 0.22, STEEL, axis='Y', seg=8)
    # two large sloped front armour blocks with tiled ERA panels
    rot = Matrix.Rotation(GLACIS_A, 4, 'Y')
    for s in (1, -1):
        vc = s * 0.76
        b.box(glacis_pt(0.0, vc, 0.075), (1.32, 1.38, 0.15), P,
              bevel=0.012, rot=rot)
        # small rectangular tiles, 7 along slope x 6 across
        for iu in range(7):
            for iv in range(6):
                u = -0.55 + iu * 0.183
                v = vc - 0.55 + iv * 0.22
                p = glacis_pt(u, v, 0.165)
                b.box(p, (0.166, 0.202, 0.024),
                      W if (iu + iv) % 5 == 0 else P, bevel=0.004, rot=rot)
                # two bolts per tile
                for du in (-0.055, 0.055):
                    bp = glacis_pt(u + du, v, 0.181)
                    b.cyl(bp, 0.008, 0.008, W, axis='Z', seg=6)
        # heavy bolt rows on the perimeter of the block
        for iu in range(8):
            u = -0.62 + iu * 0.177
            for v in (vc - 0.65, vc + 0.65):
                b.cyl(glacis_pt(u, v, 0.155), 0.010, 0.009, W, axis='Z', seg=6)
        for iv in range(7):
            v = vc - 0.64 + iv * 0.213
            for u in (-0.63, 0.63):
                b.cyl(glacis_pt(u, v, 0.155), 0.010, 0.009, W, axis='Z', seg=6)
    # central divider strip between the two front blocks
    b.box(glacis_pt(0.0, 0.0, 0.09), (1.34, 0.10, 0.18), D, rot=rot)
    # step below the glacis, above the nose
    b.box((2.98, 0.0, 1.22), (0.32, 2.76, 0.12), P, bevel=0.015)
    # engine deck grilles on the right
    b.box((1.35, -0.76, 2.04), (1.30, 1.10, 0.05), DSTEEL)
    for i in range(15):
        x = 0.78 + i * 0.082
        b.box((x, -0.76, 2.075), (0.030, 1.04, 0.025), P)
    # smaller grille near rear right
    b.box((-2.45, -0.80, 2.04), (0.72, 0.90, 0.04), DSTEEL)
    for i in range(8):
        b.box((-2.76 + i * 0.088, -0.80, 2.07), (0.028, 0.85, 0.022), P)
    # roof hatch over troop compartment (closed)
    for cx in (-0.95, -1.75):
        b.box((cx, -0.65, 2.06), (0.58, 0.58, 0.08), P, bevel=0.01)
        b.cyl((cx, -0.65, 2.105), 0.07, 0.02, DSTEEL, axis='Z', seg=10)
    # turret ring collar
    b.cyl((TURRET_POS[0], TURRET_POS[1], 2.05), 1.06, 0.08, DSTEEL, axis='Z', seg=24)
    # dried mud and dust on the lower nose and glacis step
    rng = random.Random(77)
    b.box((3.152, 0.0, 0.64), (0.008, 2.20, 0.12), MUD_O)
    for k in range(14):
        my = rng.uniform(-1.02, 1.02)
        mz = rng.uniform(0.64, 0.88)
        b.box((3.158, my, mz),
              (0.008, rng.uniform(0.06, 0.18), rng.uniform(0.03, 0.08)),
              MUD_O if k % 3 else DUST_O)
    for k in range(10):
        mx = rng.uniform(2.45, 3.02)
        my = rng.choice((-1, 1)) * rng.uniform(0.15, 1.30)
        b.box((mx, my, 1.285),
              (rng.uniform(0.06, 0.16), rng.uniform(0.06, 0.18), 0.006),
              DUST_O)
    # grab handles and tie-down hooks on the hull roof
    for s in (1, -1):
        for x in (-2.80, -1.90, -0.20, 0.65):
            b.tube([(x - 0.10, s * 1.43, 2.05), (x - 0.10, s * 1.43, 2.11),
                    (x + 0.10, s * 1.43, 2.11), (x + 0.10, s * 1.43, 2.05)],
                   0.009, DSTEEL, seg=6)
    # rear stowage bins and exhaust outlet on the upper hull rear
    b.box((-2.75, 0.50, 2.12), (0.68, 0.66, 0.16), P, bevel=0.01)
    b.box((-2.75, -0.10, 2.10), (0.60, 0.38, 0.12), W, bevel=0.008)
    b.box((-3.05, -1.10, 1.88), (0.20, 0.32, 0.28), DSTEEL, bevel=0.01)
    for s in (1, -1):
        b.tube([(-3.14, s * 0.95, 1.02), (-3.25, s * 0.95, 1.02),
                (-3.25, s * 0.95, 1.18), (-3.14, s * 0.95, 1.18)],
               0.015, DSTEEL, seg=6)
    return b.finish("hull")


def build_driver_hatch():
    b = B()
    b.box((0.0, 0.0, 0.0), (0.66, 0.68, 0.11), P, bevel=0.015)
    b.box((0.30, 0.0, 0.02), (0.08, 0.56, 0.07), W)
    for dy in (-0.20, 0.0, 0.20):
        b.box((0.31, dy, 0.085), (0.06, 0.13, 0.055), DSTEEL)
        b.box((0.345, dy, 0.085), (0.012, 0.10, 0.035), GLASS)
    b.tube([(-0.28, -0.24, 0.08), (-0.28, -0.24, 0.13),
            (-0.20, -0.24, 0.13)], 0.010, DSTEEL, seg=6)
    return b.finish("driver_hatch", (1.55, 0.84, 2.09))


def build_ramp():
    b = B()
    # big rear troop ramp, closed
    b.box((0.0, 0.0, 0.0), (0.18, 2.34, 1.42), P, bevel=0.02)
    # reinforcement ribs and frame
    for z in (-0.58, 0.0, 0.58):
        b.box((-0.11, 0.0, z), (0.05, 2.24, 0.08), W)
    for y in (-1.02, 1.02):
        b.box((-0.11, y, 0.0), (0.05, 0.09, 1.36), W)
    # inset personnel door on the left of the ramp
    b.box((-0.145, 0.44, -0.08), (0.045, 0.72, 1.02), P, bevel=0.01)
    b.box((-0.178, 0.74, -0.08), (0.025, 0.04, 0.16), DSTEEL)
    # hinges and latches
    for y in (-0.95, 0.95):
        b.cyl((0.0, y, -0.70), 0.055, 0.18, DSTEEL, axis='Y', seg=10)
        b.box((-0.14, y * 0.72, 0.62), (0.08, 0.12, 0.16), DSTEEL)
    for y in (-0.70, -0.25, 0.25, 0.70):
        row_bolts(b, (-0.14, y, -0.60), (-0.14, y, 0.60), 5,
                  r=0.010, h=0.008, axis='X')
    return b.finish("ramp", (-3.17, 0.0, 1.28))


# ---------------------------------------------------------------- sides
def build_headlight(s):
    b = B()
    y = s * 1.28
    # open protective cage box at top outer corner of the glacis block
    b.box((0.0, 0.0, 0.0), (0.18, 0.29, 0.30), P, bevel=0.008)
    b.box((0.085, 0.0, 0.0), (0.02, 0.25, 0.26), D)
    # round white headlamp below, orange turn signal above
    b.cyl((0.10, -s * 0.045, -0.05), 0.056, 0.04, DSTEEL, axis='X', seg=14)
    b.cyl((0.122, -s * 0.045, -0.05), 0.046, 0.012, GLASS, axis='X', seg=14)
    b.cyl((0.10, s * 0.05, 0.08), 0.046, 0.04, DSTEEL, axis='X', seg=14)
    b.cyl((0.122, s * 0.05, 0.08), 0.039, 0.012, ORANGE, axis='X', seg=14)
    b.box((0.10, 0.0, 0.15), (0.05, 0.29, 0.022), P)
    b.tube([(-0.07, s * 0.15, -0.14), (-0.07, s * 0.17, 0.14),
            (0.09, s * 0.17, 0.14)], 0.008, DSTEEL, seg=6)
    b.rotate(Matrix.Rotation(GLACIS_A, 4, 'Y'))
    return b.finish("headlight_L" if s > 0 else "headlight_R",
                    glacis_pt(-0.42, s * 1.28, 0.25))


def build_skirt(s):
    b = B()
    y0, y1 = (1.63, 1.80) if s > 0 else (-1.80, -1.63)
    yo = s * 1.80
    # tall vertical upper side armour with diagonal front cut
    b.prism_xz([(-3.20, 1.18), (2.18, 1.18), (2.18, 1.40),
                (1.12, 2.06), (-3.20, 2.06)], y0, y1, P, bevel=0.012)
    # angled shoulder plate spanning from the glacis to the side panel
    b.prism_xz([(1.12, 2.06), (2.92, 1.18), (2.18, 1.18)],
               s * 1.47, s * 1.63, W, bevel=0.010)
    row_bolts(b, (1.24, s * 1.645, 1.98), (2.72, s * 1.645, 1.28), 9,
              r=0.009, h=0.007, axis='Y', mat=W)
    # top lip and panel seam strips
    b.box((-1.05, s * 1.765, 2.065), (4.30, 0.09, 0.045), W)
    for x in (-2.40, -1.55, -0.70, 0.15, 0.95):
        b.box((x, s * 1.805, 1.62), (0.012, 0.006, 0.84), D)
        row_bolts(b, (x + 0.055, yo, 1.26), (x + 0.055, yo, 1.98), 6,
                  r=0.0085, h=0.007, axis='Y', mat=W)
        row_bolts(b, (x - 0.055, yo, 1.26), (x - 0.055, yo, 1.98), 6,
                  r=0.0085, h=0.007, axis='Y', mat=W)
    row_bolts(b, (-3.02, yo, 1.99), (1.00, yo, 1.99), 32,
              r=0.0085, h=0.007, axis='Y', mat=W)
    row_bolts(b, (-3.02, yo, 1.25), (2.02, yo, 1.25), 38,
              r=0.0085, h=0.007, axis='Y', mat=W)
    # lower side skirt in six bolted panels with welded U handles
    xs = [1.95, 1.22, 0.49, -0.24, -0.97, -1.70, -2.43]
    rng = random.Random(101 + (1 if s > 0 else 2))
    for i in range(6):
        xc = (xs[i] + xs[i + 1]) * 0.5
        w = xs[i] - xs[i + 1] - 0.025
        pts = [(xc - w / 2, 0.57), (xc + w / 2, 0.57),
               (xc + w / 2, 1.17), (xc - w / 2, 1.17)]
        if i == 0:
            pts[0] = (xc - w / 2, 0.72)
        b.prism_xz(pts, s * 1.62, s * 1.68,
                   D if i % 3 == 2 else P, bevel=0.006)
        hy = s * 1.695
        # curved U handle lying parallel to the skirt
        b.tube([(xc - 0.15, hy - s * 0.02, 1.05),
                (xc - 0.15, hy, 0.96),
                (xc - 0.10, hy, 0.91),
                (xc + 0.10, hy, 0.91),
                (xc + 0.15, hy, 0.96),
                (xc + 0.15, hy - s * 0.02, 1.05)], 0.011, DSTEEL, seg=6)
        for dx in (-w / 2 + 0.06, w / 2 - 0.06):
            for z in (0.64, 1.11):
                bolt(b, (xc + dx, s * 1.685, z), r=0.009, h=0.007,
                     axis='Y', mat=W)
        # soft dust film and a few mud smears along the lower skirt edge
        if i == 0:
            b.box((xc + 0.14, s * 1.682, 0.605), (w * 0.62, 0.005, 0.042), DUST_O)
        else:
            b.box((xc, s * 1.682, 0.605), (w - 0.02, 0.005, 0.045), DUST_O)
        for k in range(2):
            mx = xc + rng.uniform(-w * 0.32, w * 0.32)
            mz_lo = 0.80 if i == 0 else 0.64
            mz = rng.uniform(mz_lo, mz_lo + 0.08)
            b.box((mx, s * 1.683, mz),
                  (rng.uniform(0.05, 0.11), 0.005, rng.uniform(0.02, 0.05)),
                  MUD_O if k == 0 else DUST_O)
    # rounded mudguard over the front of the track
    b.prism_xz([(1.92, 1.42), (2.86, 1.38), (3.20, 1.20),
                (3.20, 0.84), (2.94, 0.82), (2.84, 1.10),
                (1.92, 1.14)], s * 1.06, s * 1.77, P, bevel=0.025)
    # mudguard top rib, front mud flap and subtle mud film
    b.box((2.55, s * 1.42, 1.41), (0.70, 0.62, 0.035), W)
    b.box((3.18, s * 1.42, 0.76), (0.035, 0.62, 0.20), RUB)
    b.box((3.205, s * 1.42, 0.90), (0.008, 0.56, 0.09), MUD_O)
    for k in range(3):
        mx = rng.uniform(2.95, 3.17)
        mz = rng.uniform(0.88, 1.03)
        b.box((mx, s * rng.uniform(1.14, 1.70), mz),
              (rng.uniform(0.04, 0.09), rng.uniform(0.08, 0.16), 0.006),
              DUST_O)
    return b.finish("skirt_L" if s > 0 else "skirt_R")


# ---------------------------------------------------------------- tracks
def track_path():
    """Return closed (x,z) centreline of the track loop, ordered clockwise in XZ."""
    pts = []
    r = 0.435
    # bottom straight
    for i in range(40):
        t = i / 40.0
        pts.append((IDLER[0] + t * (SPROCKET[0] - IDLER[0]), 0.035))
    # front sprocket arc from -90 to +90 degrees
    for i in range(24):
        a = -math.pi / 2 + math.pi * i / 24.0
        pts.append((SPROCKET[0] + r * math.cos(a), SPROCKET[1] + r * math.sin(a)))
    # top straight
    for i in range(40):
        t = i / 40.0
        pts.append((SPROCKET[0] - t * (SPROCKET[0] - IDLER[0]), 0.905))
    # rear idler arc from +90 to +270 degrees
    for i in range(24):
        a = math.pi / 2 + math.pi * i / 24.0
        pts.append((IDLER[0] + r * math.cos(a), IDLER[1] + r * math.sin(a)))
    return pts


def resample_path(pts, pitch):
    cum = [0.0]
    for i in range(len(pts)):
        a, c = pts[i], pts[(i + 1) % len(pts)]
        cum.append(cum[-1] + math.hypot(c[0] - a[0], c[1] - a[1]))
    total = cum[-1]
    n = int(round(total / pitch))
    out = []
    k = 0
    for i in range(n):
        d = i * total / n
        while k < len(pts) - 1 and cum[k + 1] < d:
            k += 1
        seg = cum[k + 1] - cum[k]
        t = (d - cum[k]) / seg if seg > 1e-6 else 0.0
        a, c = pts[k], pts[(k + 1) % len(pts)]
        x = a[0] + t * (c[0] - a[0])
        z = a[1] + t * (c[1] - a[1])
        tx, tz = (c[0] - a[0]) / seg, (c[1] - a[1]) / seg
        out.append((x, z, tx, tz))
    return out


def build_track(s):
    b = B()
    y = s * TRACK_Y
    links = resample_path(track_path(), 0.166)
    rng = random.Random(500 + (1 if s > 0 else 2))
    for (x, z, tx, tz) in links:
        ang = -math.atan2(tz, tx)
        R = Matrix.Rotation(ang, 4, 'Y')
        nx, nz = tz, -tx              # outward normal of the loop
        # steel link shoe
        b.box((x, y, z), (0.152, TRACK_W, 0.032), DSTEEL, rot=R)
        # pair of rubber/steel pads on the ground-contact face
        pad_mat = MUD_O if rng.random() < 0.22 else (DUST_O if rng.random() < 0.30 else RUB)
        for dy in (-0.145, 0.145):
            b.box((x + nx * 0.024, y + dy, z + nz * 0.024),
                  (0.132, 0.195, 0.020), pad_mat, rot=R)
        # guide horn on the inner face
        b.box((x - nx * 0.028, y, z - nz * 0.028),
              (0.075, 0.062, 0.046), STEEL, rot=R)
        if z > 0.16 and rng.random() < 0.22:
            b.box((x + nx * 0.032, y + rng.uniform(-0.18, 0.18),
                   z + nz * 0.032),
                  (rng.uniform(0.04, 0.08), rng.uniform(0.07, 0.14), 0.008),
                  MUD_O, rot=R)
    return b.finish("track_L" if s > 0 else "track_R")


# ---------------------------------------------------------------- running gear
def build_wheel(name, x, z, s):
    b = B()
    for dy in (-0.115, 0.115):
        b.ring((0, dy, 0), 0.20, WHEEL_R, 0.175, RUB, seg=24)
        b.ring((0, dy, 0), 0.105, 0.215, 0.178, P, seg=20)
    b.cyl((0, 0, 0), 0.115, 0.43, P, axis='Y', seg=16)
    b.ring((0, 0, 0), 0.055, 0.105, 0.45, DSTEEL, seg=14)
    b.cyl((0, s * 0.235, 0), 0.088, 0.035, DSTEEL, axis='Y', seg=14)
    for i in range(8):
        a = 2 * math.pi * i / 8
        bolt(b, (0.068 * math.cos(a), s * 0.255, 0.068 * math.sin(a)),
             r=0.009, h=0.008, axis='Y')
    return b.finish(name, (x, s * TRACK_Y, z))


def build_sprocket(s):
    b = B()
    for dy in (-0.115, 0.115):
        b.ring((0, dy, 0), 0.09, 0.305, 0.105, DSTEEL, seg=20)
    for i in range(11):
        a = 2 * math.pi * i / 11
        for dy in (-0.115, 0.115):
            b.box((0.325 * math.cos(a), dy, 0.325 * math.sin(a)),
                  (0.075, 0.10, 0.070), DSTEEL,
                  rot=Matrix.Rotation(-a, 4, 'Y'))
    b.cyl((0, 0, 0), 0.135, 0.42, P, axis='Y', seg=16)
    b.cyl((0, s * 0.235, 0), 0.095, 0.04, DSTEEL, axis='Y', seg=12)
    return b.finish("sprocket_L" if s > 0 else "sprocket_R",
                    (SPROCKET[0], s * TRACK_Y, SPROCKET[1]))


def build_idler(s):
    b = B()
    for dy in (-0.115, 0.115):
        b.ring((0, dy, 0), 0.215, 0.325, 0.175, RUB, seg=24)
        b.ring((0, dy, 0), 0.10, 0.225, 0.178, P, seg=20)
    b.cyl((0, 0, 0), 0.115, 0.43, P, axis='Y', seg=16)
    b.cyl((0, s * 0.235, 0), 0.088, 0.035, DSTEEL, axis='Y', seg=14)
    return b.finish("idler_L" if s > 0 else "idler_R",
                    (IDLER[0], s * TRACK_Y, IDLER[1]))


# ---------------------------------------------------------------- turret
def cyl_dir(b, c, r, length, direction, mat=DSTEEL, seg=10):
    d = Vector(direction).normalized()
    R = Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(b.bm, cap_ends=True, cap_tris=False,
                                segments=seg, radius1=r, radius2=r, depth=length)
    bmesh.ops.transform(b.bm, matrix=Matrix.Translation(Vector(c)) @ R,
                        verts=ret["verts"])
    b._tag(list({f for v in ret["verts"] for f in v.link_faces}), mat)


def build_turret():
    b = B()
    # rotation ring at origin
    b.cyl((0, 0, 0.04), 1.02, 0.08, DSTEEL, axis='Z', seg=24)
    # angular welded turret body
    bot = [(-1.05, -0.82, 0.06), (-0.55, -0.96, 0.06), (0.55, -0.94, 0.06),
           (0.98, -0.58, 0.06), (0.98, 0.58, 0.06), (0.55, 0.94, 0.06),
           (-0.55, 0.96, 0.06), (-1.05, 0.82, 0.06)]
    top = [(-0.98, -0.70, 0.66), (-0.50, -0.84, 0.66), (0.45, -0.82, 0.66),
           (0.80, -0.48, 0.66), (0.80, 0.48, 0.66), (0.45, 0.82, 0.66),
           (-0.50, 0.84, 0.66), (-0.98, 0.70, 0.66)]
    b.loft([bot, top], P)
    # roof plate and edge lip
    b.box((-0.08, 0.0, 0.675), (1.72, 1.48, 0.04), W, bevel=0.008)
    # sloped front cheek plates with bolts
    for s in (1, -1):
        b.box((0.78, s * 0.60, 0.38), (0.36, 0.42, 0.46), P,
              bevel=0.012, rot=Matrix.Rotation(s * 0.28, 4, 'Z'))
        for k in range(3):
            bolt(b, (0.92, s * (0.46 + k * 0.11), 0.20 + k * 0.05),
                 r=0.010, h=0.008, axis='X')
    # gun mantlet housing and trunnion collar
    b.box((0.94, 0.0, 0.34), (0.36, 0.48, 0.34), P, bevel=0.015)
    b.cyl((1.13, 0.0, 0.34), 0.105, 0.12, DSTEEL, axis='X', seg=14)
    b.box((0.98, 0.0, 0.13), (0.20, 0.34, 0.10), D)
    # commander's cupola, right rear, top at local 0.89 = 2.97 m world
    b.cyl((-0.30, -0.42, 0.78), 0.28, 0.19, P, axis='Z', seg=10)
    b.cyl((-0.30, -0.42, 0.875), 0.265, 0.03, W, axis='Z', seg=10)
    for i in range(6):
        a = 2 * math.pi * i / 6
        b.box((-0.30 + 0.26 * math.cos(a), -0.42 + 0.26 * math.sin(a), 0.79),
              (0.07, 0.07, 0.075), GLASS,
              rot=Matrix.Rotation(a, 4, 'Z'))
    b.tube([(-0.44, -0.42, 0.91), (-0.44, -0.42, 0.94),
            (-0.34, -0.42, 0.94)], 0.009, DSTEEL, seg=6)
    # gunner's primary sight box at front right
    b.box((0.26, -0.46, 0.80), (0.34, 0.30, 0.24), P, bevel=0.012)
    b.box((0.44, -0.46, 0.80), (0.02, 0.22, 0.16), DSTEEL)
    b.box((0.455, -0.46, 0.80), (0.01, 0.17, 0.11), GLASS)
    # raised sight housing behind the cupola
    b.box((-0.68, -0.40, 0.77), (0.26, 0.28, 0.20), P, bevel=0.008)
    b.cyl((-0.68, -0.40, 0.88), 0.075, 0.03, DSTEEL, axis='Z', seg=10)
    # hatch on left side of roof (closed)
    b.cyl((-0.05, 0.40, 0.72), 0.25, 0.07, P, axis='Z', seg=12)
    b.cyl((-0.05, 0.40, 0.76), 0.20, 0.02, W, axis='Z', seg=12)
    # smoke grenade launchers: two banks of four forward-angled tubes
    for s in (1, -1):
        for i in range(4):
            dx = 0.66 + (i // 2) * 0.10
            dz = 0.46 + (i % 2) * 0.10
            d = (0.60, s * 0.62, 0.50)
            cyl_dir(b, (dx, s * 0.78, dz), 0.032, 0.19, d, DSTEEL, seg=10)
            cyl_dir(b, (dx + d[0] * 0.095, s * 0.78 + d[1] * 0.095,
                        dz + d[2] * 0.095), 0.024, 0.01, d, D, seg=10)
    # rear stowage basket frame
    b.box((-1.16, 0.0, 0.18), (0.30, 1.56, 0.05), D)
    for z in (0.34, 0.52):
        b.box((-1.30, 0.0, z), (0.03, 1.56, 0.025), P)
        b.box((-1.02, 0.0, z), (0.03, 1.56, 0.025), P)
    for y in (-0.76, -0.38, 0.0, 0.38, 0.76):
        b.box((-1.16, y, 0.36), (0.30, 0.025, 0.36), D)
    # turret side applique panels, bolts and lifting eyes
    for s in (1, -1):
        b.box((-0.25, s * 0.87, 0.36), (1.05, 0.04, 0.34), P, bevel=0.008)
        row_bolts(b, (-0.72, s * 0.895, 0.24), (0.22, s * 0.895, 0.24), 7,
                  r=0.009, h=0.007, axis='Y')
        row_bolts(b, (-0.72, s * 0.895, 0.48), (0.22, s * 0.895, 0.48), 7,
                  r=0.009, h=0.007, axis='Y')
        b.tube([(-0.55, s * 0.86, 0.62), (-0.55, s * 0.94, 0.70),
                (-0.42, s * 0.94, 0.70), (-0.42, s * 0.86, 0.62)],
               0.011, DSTEEL, seg=6)
        b.tube([(0.10, s * 0.88, 0.58), (0.10, s * 0.92, 0.64),
                (0.26, s * 0.92, 0.64), (0.26, s * 0.88, 0.58)],
               0.009, DSTEEL, seg=6)
    # small equipment box on the right side of the turret
    b.box((-0.35, -1.01, 0.34), (0.62, 0.20, 0.32), P, bevel=0.008)
    b.box((-0.35, -1.115, 0.34), (0.56, 0.02, 0.26), W)
    for x in (-0.58, -0.12):
        bolt(b, (x, -1.13, 0.44), r=0.009, h=0.007, axis='Y')
    # dust streaks along the lower turret flanks
    rng = random.Random(313)
    for k in range(14):
        s = 1 if k % 2 else -1
        b.box((rng.uniform(-0.85, 0.45), s * rng.uniform(0.88, 0.95),
               rng.uniform(0.10, 0.20)),
              (rng.uniform(0.05, 0.16), 0.008, rng.uniform(0.03, 0.08)),
              DUST_O if k % 3 else MUD_O)
    return b.finish("turret", TURRET_POS)


def build_gun(turret):
    b = B()
    # thin 25 mm barrel with thermal sleeve and muzzle brake
    b.cyl((1.00, 0.0, 0.0), 0.030, 2.00, DSTEEL, axis='X', seg=14)
    b.cyl((0.78, 0.0, 0.0), 0.044, 1.30, P, axis='X', seg=14)
    for i in range(12):
        b.box((0.24 + i * 0.098, 0.0, 0.044), (0.045, 0.055, 0.008), D)
    b.cyl((2.04, 0.0, 0.0), 0.050, 0.24, DSTEEL, axis='X', seg=14)
    for x in (2.00, 2.10):
        b.box((x, 0.0, 0.0), (0.018, 0.12, 0.035), D)
    b.cyl((2.165, 0.0, 0.0), 0.018, 0.01, D, axis='X', seg=10)
    return b.finish("gun_barrel", (0.95, 0.0, 0.34), turret)


def build_launcher(turret):
    b = B()
    # twin TOW missile launcher folded against the left side of the turret
    b.box((0.0, 0.24, 0.0), (1.22, 0.36, 0.42), P, bevel=0.015)
    b.box((0.0, 0.24, 0.215), (1.18, 0.34, 0.03), W)
    # sloped front fairing
    b.prism_xz([(0.61, -0.21), (0.61, 0.21), (0.72, 0.10), (0.72, -0.10)],
               0.07, 0.41, P, bevel=0.008)
    # rear tube doors and openings
    for dy in (0.145, 0.335):
        b.box((-0.62, dy, 0.0), (0.025, 0.16, 0.34), DSTEEL)
        b.cyl((-0.635, dy, 0.0), 0.068, 0.015, D, axis='X', seg=12)
        b.box((-0.65, dy, 0.0), (0.018, 0.15, 0.32), P)
    # side ribs, latches and hinge brackets
    for x in (-0.45, -0.12, 0.21, 0.50):
        b.box((x, 0.43, 0.0), (0.030, 0.022, 0.40), W)
        bolt(b, (x, 0.445, 0.15), r=0.010, h=0.008, axis='Y')
    b.cyl((0.0, 0.0, -0.11), 0.055, 0.14, DSTEEL, axis='Y', seg=10)
    b.cyl((0.0, 0.0, 0.13), 0.045, 0.14, DSTEEL, axis='Y', seg=10)
    return b.finish("launcher", (-0.24, 0.88, 0.42), turret)


def build_antenna(turret):
    b = B()
    b.cyl((0, 0, 0.05), 0.028, 0.10, DSTEEL, axis='Z', seg=10)
    b.cyl((0, 0, 0.65), 0.006, 1.16, DSTEEL, axis='Z', seg=6)
    return b.finish("antenna", (-0.62, -0.55, 0.85), turret)


# ---------------------------------------------------------------- build all
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for d in list(bpy.data.meshes):
    bpy.data.meshes.remove(d)

turret = build_turret()
build_hull()
build_driver_hatch()
build_ramp()
build_gun(turret)
build_launcher(turret)
build_antenna(turret)
for s in (1, -1):
    tag = "L" if s > 0 else "R"
    build_headlight(s)
    build_skirt(s)
    build_track(s)
    build_sprocket(s)
    build_idler(s)
    for i, x in enumerate(WHEEL_X, 1):
        build_wheel("wheel_%s%d" % (tag, i), x, WHEEL_Z, s)

bpy.ops.export_scene.gltf(filepath="vehicle.glb", export_apply=True,
                          export_yup=True, export_materials='EXPORT')

```