```python
import bpy, bmesh, math, random
from mathutils import Matrix, Vector

random.seed(1234)
PI = math.pi

# ---------------- scene reset ----------------
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for me in list(bpy.data.meshes):
    bpy.data.meshes.remove(me)
for mat in list(bpy.data.materials):
    bpy.data.materials.remove(mat)

# ---------------- materials ----------------
def make_mat(name, color, metallic=0.0, rough=0.7, trans=0.0, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if trans > 0:
        for key in ("Transmission Weight", "Transmission"):
            if key in b.inputs:
                b.inputs[key].default_value = trans
                break
    if emit is not None:
        for key in ("Emission Color", "Emission"):
            if key in b.inputs:
                b.inputs[key].default_value = (*emit, 1.0)
                break
    return m

M_PAINT   = make_mat("paint_olive",    (0.092, 0.100, 0.048), 0.0, 0.74)
M_PAINT_D = make_mat("paint_dark",     (0.052, 0.058, 0.028), 0.0, 0.80)
M_PAINT_W = make_mat("paint_worn",     (0.148, 0.155, 0.080), 0.0, 0.64)
M_RUBBER  = make_mat("rubber",         (0.018, 0.018, 0.018), 0.0, 0.92)
M_STEEL   = make_mat("bare_steel",     (0.42, 0.41, 0.38),    0.90, 0.42)
M_STEEL_D = make_mat("steel_dark",     (0.11, 0.11, 0.10),    0.85, 0.50)
M_GLASS   = make_mat("glass",          (0.55, 0.68, 0.72),    0.0, 0.06, trans=0.6)
M_ORANGE  = make_mat("lens_orange",    (1.0, 0.22, 0.02),     0.0, 0.18, emit=(0.25, 0.04, 0.0))
M_WHITE   = make_mat("lens_white",     (0.92, 0.92, 0.85),    0.0, 0.10)
M_MUD     = make_mat("mud",            (0.20, 0.14, 0.085),  0.0, 0.95)
M_CANVAS  = make_mat("stowage",        (0.065, 0.075, 0.038), 0.0, 0.88)
M_MARK    = make_mat("marking",        (0.33, 0.34, 0.25),    0.0, 0.88)

# ---------------- geometry helpers ----------------
OBJ_POS = {}

def add_obj(name, bm, mats, loc=(0, 0, 0), parent=None, smooth=False):
    if not isinstance(mats, (list, tuple)):
        mats = [mats]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    if smooth:
        for f in bm.faces:
            f.smooth = True
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if parent is not None:
        ob.parent = parent
        p = OBJ_POS[parent.name]
        ob.location = (loc[0] - p[0], loc[1] - p[1], loc[2] - p[2])
    OBJ_POS[name] = loc
    return ob

def add_box_bm(bm, size, center=(0, 0, 0), rot=None, bevel=0.0, mat_index=0):
    M = Matrix.Translation(center)
    if rot is not None:
        M = M @ rot
    M = M @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    vs = res['verts']
    faces = set()
    for v in vs:
        for f in v.link_faces:
            faces.add(f)
    for f in faces:
        f.material_index = mat_index
    if bevel > 0:
        es = list(dict.fromkeys(e for v in vs for e in v.link_edges))
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=1, profile=0.5, affect='EDGES')
    return vs

def add_cyl_bm(bm, r, d, center=(0, 0, 0), rot=None, segs=18, mat_index=0, r2=None, bevel=0.0):
    M = Matrix.Translation(center)
    if rot is not None:
        M = M @ rot
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                                radius1=r, radius2=r if r2 is None else r2,
                                depth=d, matrix=M)
    vs = res['verts']
    faces = set()
    for v in vs:
        for f in v.link_faces:
            faces.add(f)
    for f in faces:
        f.material_index = mat_index
    if bevel > 0:
        es = list(dict.fromkeys(e for v in vs for e in v.link_edges))
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=1, profile=0.5, affect='EDGES')
    return vs

def add_prism_bm(bm, prof, width, yc=0.0, bevel=0.0, mat_index=0):
    n = len(prof)
    vf = [bm.verts.new((x, yc - width / 2, z)) for x, z in prof]
    vb = [bm.verts.new((x, yc + width / 2, z)) for x, z in prof]
    faces = [bm.faces.new(vf[::-1]), bm.faces.new(vb)]
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new((vf[i], vf[j], vb[j], vb[i])))
    for f in faces:
        f.material_index = mat_index
    if bevel > 0:
        vs = set(vf + vb)
        es = list(dict.fromkeys(e for v in vs for e in v.link_edges))
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=1, profile=0.5, affect='EDGES')
    return vf + vb

ROT_X = Matrix.Rotation(PI / 2, 4, 'X')
ROT_Y = Matrix.Rotation(PI / 2, 4, 'Y')

def rot_y(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'Y')

def add_lathe_bm(bm, prof, axis='Y', center=(0, 0, 0), segs=40, mat_index=0, scale=(1, 1), closed=False):
    """Body of revolution from (position on the axis, radius) points; closed=True makes a ring, else the ends are capped."""
    rings = []
    for u, r in prof:
        ring = []
        for k in range(segs):
            a = 2 * PI * k / segs
            c, s = r * math.cos(a) * scale[0], r * math.sin(a) * scale[1]
            q = {'X': (u, c, s), 'Y': (c, u, s), 'Z': (c, s, u)}[axis]
            ring.append(bm.verts.new((center[0] + q[0], center[1] + q[1], center[2] + q[2])))
        rings.append(ring)
    faces = []
    for ra, rb in zip(rings, rings[1:] + (rings[:1] if closed else [])):
        for k in range(segs):
            j = (k + 1) % segs
            faces.append(bm.faces.new((ra[k], ra[j], rb[j], rb[k])))
    if not closed:
        faces += [bm.faces.new(rings[0]), bm.faces.new(rings[-1])]
    for f in faces:
        f.material_index = mat_index

def smooth_path(ctrl, step, closed=False):
    """Catmull-Rom curve through the control points, resampled at an even spacing."""
    P = [Vector(c) for c in ctrl]
    n = len(P)
    raw = []
    for i in range(n if closed else n - 1):
        if closed:
            a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        else:
            b, c = P[i], P[i + 1]
            a = P[i - 1] if i > 0 else 2 * b - c
            d = P[i + 2] if i + 2 < n else 2 * c - b
        for k in range(16):
            t = k / 16
            raw.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    raw.append(P[0].copy() if closed else P[-1].copy())
    total = sum((q - p).length for p, q in zip(raw, raw[1:]))
    m = max(3, round(total / step))
    out, i, acc = [], 0, 0.0
    for k in range(m if closed else m + 1):
        want = total * k / m
        while i < len(raw) - 2 and acc + (raw[i + 1] - raw[i]).length < want:
            acc += (raw[i + 1] - raw[i]).length
            i += 1
        l = (raw[i + 1] - raw[i]).length
        out.append(raw[i].lerp(raw[i + 1], min(1.0, (want - acc) / l)))
    return out

def add_tube_bm(bm, path, r, up, segs=10, closed=False, strands=0, lay=0.0, mat_index=0):
    """Round bar along a path lying in a plane with normal 'up'; with strands it is a twisted rope (lay = radians per metre)."""
    up = Vector(up).normalized()
    n, rings, dist = len(path), [], 0.0
    for i, p in enumerate(path):
        a = path[i - 1] if (i > 0 or closed) else p
        b = path[(i + 1) % n] if (i < n - 1 or closed) else p
        side = up.cross((b - a).normalized()).normalized()
        if i > 0:
            dist += (p - path[i - 1]).length
        ring = []
        for k in range(segs):
            t = 2 * PI * k / segs
            q = r if not strands else r * (0.86 + 0.14 * abs(math.cos(strands / 2 * (t - lay * dist))))
            ring.append(bm.verts.new(p + side * (q * math.cos(t)) + up * (q * math.sin(t))))
        rings.append(ring)
    faces = []
    for ra, rb in zip(rings, rings[1:] + (rings[:1] if closed else [])):
        for k in range(segs):
            j = (k + 1) % segs
            faces.append(bm.faces.new((ra[k], ra[j], rb[j], rb[k])))
    if not closed:
        faces += [bm.faces.new(rings[0]), bm.faces.new(rings[-1])]
    for f in faces:
        f.material_index = mat_index
        f.smooth = True

def shade_round(ob, deg=32):
    """Smooth shading that keeps the real corners sharp."""
    ob.data.shade_smooth()
    ob.data.set_sharp_from_angle(angle=math.radians(deg))
    return ob

# ---------------- main dimensions ----------------
HALF_TUB = 1.00
TRACK_Y = 1.28
TRACK_W = 0.53
WHEEL_R = 0.305
WHEEL_Z = 0.405
SPR_X = 2.62
IDL_X = -2.62
AXLE_Z = 0.72

# ---------------- hull ----------------
ROOF_Z = 2.00
# the front rises in two steps: tile plate (about 22 deg), then the shallower deck up to the roof
NOSE_X, NOSE_Z = 2.97, 1.29
DECK_X0, DECK_Z0 = 1.75, 1.84
DECK_X1 = 1.10

def deck_z(x):
    """Height of the hull's upper surface along its length."""
    if x >= DECK_X0:
        return DECK_Z0 + (DECK_X0 - x) * (DECK_Z0 - NOSE_Z) / (NOSE_X - DECK_X0)
    return min(ROOF_Z, DECK_Z0 + (DECK_X0 - x) * (ROOF_Z - DECK_Z0) / (DECK_X0 - DECK_X1))

def interp(pts, x):
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        if xa <= x <= xb:
            return za + (zb - za) * (x - xa) / (xb - xa)
    return pts[0][1] if x < pts[0][0] else pts[-1][1]

def add_strip_bm(bm, x0, x1, top, bot, yc, width, bevel=0.0):
    """Plate between two outlines (x ascending), cut at x0 and x1."""
    def cut(pts):
        return [(x0, interp(pts, x0))] + [p for p in pts if x0 + 0.02 < p[0] < x1 - 0.02] + [(x1, interp(pts, x1))]
    return add_prism_bm(bm, cut(bot) + cut(top)[::-1], width, yc, bevel=bevel)

def add_loft_bm(bm, loops, bevel=0.0, min_angle=25, mat_index=0):
    """Closed body through loops of 3D points with equal counts; only real corners are bevelled."""
    rings = [[bm.verts.new(p) for p in lp] for lp in loops]
    n = len(rings[0])
    faces = [bm.faces.new(rings[0]), bm.faces.new(rings[-1][::-1])]
    for ra, rb in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new((ra[i], rb[i], rb[j], ra[j])))
    for f in faces:
        f.material_index = mat_index
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    if bevel > 0:
        es = {e for f in faces for e in f.edges if e.calc_face_angle(0.0) > math.radians(min_angle)}
        bmesh.ops.bevel(bm, geom=list(es), offset=bevel, segments=2, profile=0.5, affect='EDGES')

hull_prof = [(-3.22, 0.45), (2.40, 0.45), (2.85, 0.50), (3.05, 0.62), (3.12, 0.78), (3.11, 0.98),
             (NOSE_X, 1.15), (NOSE_X, NOSE_Z), (DECK_X0, DECK_Z0), (DECK_X1, ROOF_Z), (-3.22, ROOF_Z)]
bm = bmesh.new()
add_prism_bm(bm, hull_prof, 2 * HALF_TUB, 0.0, bevel=0.012)
# sponsons above the tracks: a lower body with a flat ledge along the whole side, and from the turret back
# a narrower upper body, whose roof slopes down to the set-back upper wall
SHELF_Z, ARM_TOP, WALL_Y = 1.47, 1.825, 1.60
SIDE_END = -2.90   # the side armour ends here; the rear boxes stand out behind it
for s in (-1, 1):
    loops = []
    for x, yi in ((NOSE_X, 1.34), (2.46, 1.34), (DECK_X0, 1.34), (1.46, 1.34), (DECK_X1, 1.15), (SIDE_END - 0.03, 1.15)):
        zi = deck_z(x)
        zo = min(SHELF_Z, zi - 0.02)
        loops.append([(x, s * y, z) for y, z in ((0.985, 1.13), (1.675, 1.13), (1.675, zo), (1.45, zo), (yi, zi), (0.985, zi))])
    add_loft_bm(bm, loops, bevel=0.010)
    loops = []
    for x, yi, zo in ((1.58, 1.34, SHELF_Z + 0.01), (1.30, 1.27, ARM_TOP), (DECK_X1, 1.15, ARM_TOP), (SIDE_END - 0.04, 1.15, ARM_TOP)):
        loops.append([(x, s * y, z) for y, z in ((yi, 1.40), (WALL_Y, 1.40), (WALL_Y, zo), (yi, deck_z(x)))])
    add_loft_bm(bm, loops, bevel=0.010)
hull = add_obj("hull", bm, M_PAINT, (0, 0, 0))

# upper side armour in two layers: a thick band along the whole side, its front top corner cut off,
# and above its ledge the set-back wall panels from the turret to the rear
JOINT_Z, BAND_TOP = 1.11, 1.50
BAND_OUT, WALL_OUT = 1.785, 1.68
BAND_X = [3.17, 2.28, 1.44, 0.72, 0.00, -0.76, -1.52, -2.32, SIDE_END]
OUT_TOP = [(SIDE_END, BAND_TOP), (2.84, BAND_TOP), (3.17, 1.23)]
OUT_BOT = [(SIDE_END, JOINT_Z), (3.17, JOINT_Z)]
WALL_X = [1.56, 0.72, 0.00, -0.76, -1.52, -2.32, SIDE_END]
WALL_TOP = [(SIDE_END, ARM_TOP + 0.01), (1.26, ARM_TOP + 0.01), (1.56, BAND_TOP + 0.01)]
WALL_BOT = [(SIDE_END, 1.48), (1.56, 1.48)]
bm = bmesh.new()
bm_b = bmesh.new()
for s in (-1, 1):
    for xs, top, bot, out, thick, rows in ((BAND_X, OUT_TOP, OUT_BOT, BAND_OUT, 0.11, (1.17, 1.44)),
                                           (WALL_X, WALL_TOP, WALL_BOT, WALL_OUT, 0.09, (1.56, 1.77))):
        for x1, x0 in zip(xs, xs[1:]):
            add_strip_bm(bm, x0 + 0.004, x1 - 0.004, top, bot, s * (out - thick / 2), thick, bevel=0.012)
            # bolts near the edges of each panel
            for bx in (x0 + 0.08, (x0 + x1) / 2, x1 - 0.08):
                for bz in rows:
                    if bz < interp(top, bx) - 0.04:
                        add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * out, bz), rot=ROT_X, segs=8)
hull_armor = add_obj("hull_side_armor", bm, M_PAINT, (0, 0, 0), parent=hull)
add_obj("side_armour_bolts", bm_b, M_PAINT, (0, 0, 0), parent=hull_armor)

# front plate: two thick armour blocks with a blunt lip, covered with bolted tiles
SLOPE_X0, SLOPE_Z0 = 1.75, 1.92
slope_dx, slope_dz = 3.04 - SLOPE_X0, 1.40 - SLOPE_Z0
slope_len = math.hypot(slope_dx, slope_dz)
tx, tz = slope_dx / slope_len, slope_dz / slope_len
nx, nz = -tz, tx          # outward normal up-forward
ROT_SLOPE = rot_y(math.degrees(math.atan2(-tz, tx)))

def slope_point(s, off=0.0):
    return (SLOPE_X0 + tx * s + nx * off, SLOPE_Z0 + tz * s + nz * off)

block_prof = [(3.04, 1.40), (SLOPE_X0, SLOPE_Z0), (SLOPE_X0, 1.76), (2.92, 1.22), (3.08, 1.16)]
bm_w = bmesh.new()
bm_tiles = bmesh.new()
bm_bolts = bmesh.new()
for ya, yb, cols in ((-1.30, 0.17, 5), (0.21, 1.30, 4)):
    add_prism_bm(bm_w, block_prof, yb - ya, (ya + yb) / 2, bevel=0.015)
    pw, pl = (yb - ya - 0.02) / cols, (slope_len - 0.03) / 5
    for c in range(cols):   # the blunt lip is tiled as well
        add_box_bm(bm_tiles, (0.03, pw - 0.014, 0.20), (3.062, ya + 0.01 + (c + 0.5) * pw, 1.28),
                   rot=rot_y(-9.5), bevel=0.008)
    for r in range(5):
        for c in range(cols):
            s = 0.015 + (r + 0.5) * pl
            y = ya + 0.01 + (c + 0.5) * pw
            px, pz = slope_point(s, 0.012)
            add_box_bm(bm_tiles, (pl - 0.014, pw - 0.014, 0.032), (px, y, pz), rot=ROT_SLOPE, bevel=0.008)
            for ox in (-0.10, 0.10):
                for oy in (-0.10, 0.10):
                    bx, bz = slope_point(s + ox, 0.032)
                    add_cyl_bm(bm_bolts, 0.013, 0.020, center=(bx, y + oy, bz), rot=ROT_SLOPE, segs=8)
add_obj("front_armour_blocks", bm_w, M_PAINT, (0, 0, 0), parent=hull)
hull_tiles = add_obj("front_armour_tiles", bm_tiles, M_PAINT, (0, 0, 0), parent=hull)
hull_tile_bolts = add_obj("front_tile_bolts", bm_bolts, M_PAINT, (0, 0, 0), parent=hull)

# lower side skirts: thinner plates hanging set back under the band, front edge cut back over the sprocket
SKIRT_TOP = [(SIDE_END, JOINT_Z + 0.005), (3.14, JOINT_Z + 0.005)]
SKIRT_BOT = [(SIDE_END, 0.80), (-2.361, 0.80), (-2.359, 0.62), (2.66, 0.62), (3.14, 1.03)]
SKIRT_X = [3.14, 2.28, 1.50, 0.72, -0.06, -0.84, -1.62, -2.36, SIDE_END]
rnd_h = random.Random(77)
for sgn, nm in ((1, "skirt_L"), (-1, "skirt_R")):
    bm = bmesh.new()
    for x1, x0 in zip(SKIRT_X, SKIRT_X[1:]):
        add_strip_bm(bm, x0 + 0.005, x1 - 0.005, SKIRT_TOP, SKIRT_BOT, sgn * 1.6975, 0.045, bevel=0.010)
    sk = add_obj(nm, bm, M_PAINT, (0, 0, 0), parent=hull)
    # handles, one on each plate
    bm_h = bmesh.new()
    bm_s = bmesh.new()
    for x1, x0 in zip(SKIRT_X, SKIRT_X[1:]):
        hx = (x0 + x1) / 2 - (0.06 if x1 > 3 else 0.0)
        # bent round bar, hanging a little towards its middle, on two welded feet
        droop = 0.030 + 0.006 * rnd_h.uniform(-1, 1)
        wall = 1.7215
        ctrl = [(-0.135, wall, 0.925), (-0.135, wall + 0.040, 0.918), (-0.118, wall + 0.056, 0.895), (-0.060, wall + 0.058, 0.880 - droop / 2),
                (0.0, wall + 0.058, 0.880 - droop * 0.7), (0.060, wall + 0.058, 0.880 - droop / 2), (0.118, wall + 0.056, 0.895),
                (0.135, wall + 0.040, 0.918), (0.135, wall, 0.925)]
        add_tube_bm(bm_h, smooth_path([(hx + x, sgn * y, z) for x, y, z in ctrl], 0.014), 0.0125, (0, 0.35, 1), segs=10)
        for ox in (-0.135, 0.135):
            add_box_bm(bm_h, (0.052, 0.012, 0.062), (hx + ox, sgn * (wall + 0.003), 0.925), bevel=0.003)
        # row of bolts along the upper edge of the plate
        for t in (0.12, 0.37, 0.63, 0.88):
            bx = x0 + (x1 - x0) * t + rnd_h.uniform(-0.004, 0.004)
            add_cyl_bm(bm_s, 0.012, 0.018, center=(bx, sgn * (wall + 0.005), 1.070 + rnd_h.uniform(-0.003, 0.003)), rot=ROT_X, segs=6, bevel=0.002)
    add_obj(nm + "_bolts", bm_s, M_PAINT, (0, 0, 0), parent=sk)
    add_obj(nm + "_handles", bm_h, M_PAINT_W, (0, 0, 0), parent=sk)

# front mudguards: a rounded shell over the front of each track
for sgn, nm in ((1, "mudguard_L"), (-1, "mudguard_R")):
    arc = [math.radians(a) for a in range(95, 4, -9)]
    prof = [(2.71 + 0.450 * math.cos(a), 0.72 + 0.450 * math.sin(a)) for a in arc]
    prof += [(2.71 + 0.415 * math.cos(a), 0.72 + 0.415 * math.sin(a)) for a in reversed(arc)]
    bm = bmesh.new()
    add_prism_bm(bm, prof, 0.66, sgn * 1.345, bevel=0.008)
    add_obj(nm, bm, [M_PAINT, M_MUD], (0, 0, 0), parent=hull)

# driver hatch (front left), lying on the sloped deck behind the tiles
DECK_ANG = math.atan2(ROOF_Z - DECK_Z0, DECK_X0 - DECK_X1)
bm = bmesh.new()
add_cyl_bm(bm, 0.275, 0.13, center=(0, 0, 0.045), segs=24, bevel=0.012)
add_box_bm(bm, (0.30, 0.36, 0.055), (0.0, 0.0, 0.125), bevel=0.012)
driver_hatch = add_obj("driver_hatch", bm, M_PAINT, (1.34, 0.62, deck_z(1.34)), parent=hull)
driver_hatch.rotation_euler = (0, DECK_ANG, 0)

# engine deck grilles on the right of the sloped deck
bm = bmesh.new()
for gy in (-0.38, -0.78):
    add_box_bm(bm, (0.52, 0.30, 0.045), (0, gy, 0.01), bevel=0.01)
    for j in range(5):
        add_box_bm(bm, (0.025, 0.27, 0.025), (-0.20 + j * 0.10, gy, 0.045), bevel=0.004)
engine_grilles = add_obj("engine_grilles", bm, M_STEEL_D, (1.42, 0, deck_z(1.42)), parent=hull)
engine_grilles.rotation_euler = (0, DECK_ANG, 0)

# rear troop-compartment roof vent grille
bm = bmesh.new()
add_box_bm(bm, (1.10, 0.90, 0.05), (-2.55, 0.0, ROOF_Z + 0.02), bevel=0.012)
for j in range(7):
    add_box_bm(bm, (0.98, 0.035, 0.030), (-2.55, -0.33 + j * 0.11, ROOF_Z + 0.055), bevel=0.006)
for sgn in (-1, 1):
    add_box_bm(bm, (0.22, 0.05, 0.06), (-2.55, sgn * 0.50, ROOF_Z + 0.03), bevel=0.012)
add_obj("rear_deck_grille", bm, M_STEEL_D, (0, 0, 0), parent=hull)

# rear ramp, plain plate with an almost oval door in its left half (+Y)
def ramp_x(z):
    """Rear face of the leaning ramp."""
    return -3.30 + 0.03 * (z - 0.55) / 1.40

DOOR_Y, DOOR_Z, DOOR_W, DOOR_H = 0.372, 1.25, 0.784, 1.12

def add_oval_plate(bm, grow, x_out, x_in, bevel, mat_index=0):
    """Plate with strongly rounded corners lying on the ramp, x measured from the ramp's face."""
    hw, hh, r = DOOR_W / 2 + grow, DOOR_H / 2 + grow, 0.34 + grow
    pts = []
    for k, (sy, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(11):
            a = PI / 2 * (k + j / 10)
            pts.append((DOOR_Y + sy * (hw - r) + r * math.cos(a), DOOR_Z + sz * (hh - r) + r * math.sin(a)))
    add_loft_bm(bm, [[(ramp_x(z) + off, y, z) for y, z in pts] for off in (x_in, x_out)],
                bevel=bevel, min_angle=40, mat_index=mat_index)

ramp_prof = [(-3.30, 0.55), (-3.16, 0.55), (-3.14, 1.92), (-3.27, 1.95)]
bm = bmesh.new()
add_prism_bm(bm, ramp_prof, 1.82, 0.0, bevel=0.02)
add_oval_plate(bm, 0.012, -0.002, 0.03, 0.0, mat_index=1)     # dark seam around the door
ramp = add_obj("ramp", bm, [M_PAINT, M_PAINT_D], (0, 0, 0), parent=hull)
bm = bmesh.new()
add_oval_plate(bm, 0.0, -0.016, 0.02, 0.005)
ramp_door = add_obj("ramp_door", bm, M_PAINT, (0, 0, 0), parent=ramp)
# two short hinges on the door's right side, a small handle at its left
bm = bmesh.new()
hinge_y = DOOR_Y - DOOR_W / 2 - 0.012
for z in (0.98, 1.52):
    x = ramp_x(z)
    add_cyl_bm(bm, 0.017, 0.12, center=(x - 0.022, hinge_y, z), segs=12, bevel=0.003)
    for sy in (-1, 1):
        add_box_bm(bm, (0.022, 0.11, 0.07), (x - 0.014, hinge_y + sy * 0.06, z), bevel=0.005)
hx = ramp_x(1.25)
add_cyl_bm(bm, 0.028, 0.03, center=(hx - 0.020, 0.66, 1.25), rot=ROT_Y, segs=14, bevel=0.004)
add_box_bm(bm, (0.014, 0.028, 0.17), (hx - 0.036, 0.66, 1.19), bevel=0.005)
add_obj("ramp_hardware", bm, M_PAINT, (0, 0, 0), parent=ramp)

# tow cable: a thick wire rope in an upright oval loop on the right half of the ramp, both eye ends at the bottom
CABLE_R = 0.025
def on_ramp(y, z, off):
    return Vector((ramp_x(z) - off, y, z))
RAMP_N = Vector((-1, 0, 0.03 / 1.40)).normalized()
CB_Y, CB_Z, CB_W, CB_H = -0.500, 1.205, 0.315, 0.475     # middle and half size of the loop's centre line
def cable_oval(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return (CB_Y + CB_W * math.copysign(abs(c) ** 0.80, c), CB_Z + CB_H * math.copysign(abs(s) ** 0.80, s))
yz = [(-0.585, 0.915), (-0.510, 0.930), (-0.410, 0.960), (-0.295, 1.015), (-0.215, 1.105)]
yz += [cable_oval(a) for a in range(8, 279, 15)]
yz += [(-0.420, 0.733), (-0.335, 0.752)]
cable_path = smooth_path([on_ramp(y, z, 0.040) for y, z in yz], 0.016)
bm = bmesh.new()
add_tube_bm(bm, cable_path, CABLE_R, RAMP_N, segs=24, strands=6, lay=26.0)
# pressed sleeves and thick eyes at both ends
for tip, prev in ((cable_path[0], cable_path[6]), (cable_path[-1], cable_path[-7])):
    d = (tip - prev).normalized()
    add_tube_bm(bm, [prev, prev + d * 0.006, tip + d * 0.022, tip + d * 0.028], 0.032, RAMP_N, segs=18)
    side = RAMP_N.cross(d)
    ring = [tip + d * (0.076 + 0.056 * math.cos(2 * PI * k / 28)) + side * (0.044 * math.sin(2 * PI * k / 28)) for k in range(28)]
    add_tube_bm(bm, ring, 0.017, RAMP_N, segs=10, closed=True)
add_obj("tow_cable", bm, M_STEEL_D, (0, 0, 0), parent=ramp)
# clamps: a foot on the ramp, a strap over the cable, two bolts
bm = bmesh.new()
for a in (14, 52, 128, 188):
    y, z = cable_oval(a)
    ya, za = cable_oval(a - 3)
    yb, zb = cable_oval(a + 3)
    turn = Matrix.Rotation(math.atan2(zb - za, yb - ya), 4, 'X')
    acr = turn @ Vector((0, 0, 1))
    add_box_bm(bm, (0.014, 0.046, 0.150), on_ramp(y, z, 0.005), rot=turn, bevel=0.003)
    add_box_bm(bm, (0.012, 0.036, 0.074), on_ramp(y, z, 0.070), rot=turn, bevel=0.004)
    for s in (-1, 1):
        add_box_bm(bm, (0.064, 0.036, 0.012), on_ramp(y, z, 0.041) + acr * (s * 0.034), rot=turn, bevel=0.003)
        add_cyl_bm(bm, 0.011, 0.016, center=on_ramp(y, z, 0.018) + acr * (s * 0.056), rot=ROT_Y, segs=6, bevel=0.002)
add_obj("tow_cable_clamps", bm, M_PAINT, (0, 0, 0), parent=ramp)
# bolts with washers around the edge of the ramp, hinge blocks and two lashing rings at its lower edge
rnd = random.Random(505)
bm = bmesh.new()
spots = [(sy * 0.876, 0.70 + 0.158 * i) for sy in (-1, 1) for i in range(8)]
spots += [(-0.76 + 0.169 * i, 1.885) for i in range(10)]
for y, z in spots:
    y, z = y + rnd.uniform(-0.004, 0.004), z + rnd.uniform(-0.004, 0.004)
    add_cyl_bm(bm, 0.019, 0.008, center=on_ramp(y, z, 0.002), rot=ROT_Y, segs=12)
    add_cyl_bm(bm, 0.012, 0.020, center=on_ramp(y, z, 0.009), rot=ROT_Y, segs=6, bevel=0.002)
add_obj("ramp_bolts", bm, M_PAINT, (0, 0, 0), parent=ramp)
bm = bmesh.new()
for y in (-0.80, -0.30, 0.10, 0.80):
    add_box_bm(bm, (0.030, 0.13, 0.060), on_ramp(y, 0.605, 0.010), bevel=0.006)
    add_cyl_bm(bm, 0.022, 0.16, center=on_ramp(y, 0.580, 0.018), rot=ROT_X, segs=14, bevel=0.004)
for y in (-0.55, 0.45):
    add_box_bm(bm, (0.026, 0.150, 0.070), on_ramp(y, 0.622, 0.008), bevel=0.006)
    for s in (-1, 1):
        add_box_bm(bm, (0.060, 0.018, 0.052), on_ramp(y + s * 0.028, 0.618, 0.042), bevel=0.005)
        add_cyl_bm(bm, 0.011, 0.014, center=on_ramp(y + s * 0.058, 0.622, 0.024), rot=ROT_Y, segs=6)
    add_cyl_bm(bm, 0.010, 0.090, center=on_ramp(y, 0.612, 0.050), rot=ROT_X, segs=10)
    ring = [on_ramp(y, 0.612, 0.050) + Vector((0, 0.050 * math.sin(2 * PI * k / 24), -0.048 + 0.050 * math.cos(2 * PI * k / 24)))
            for k in range(24)]
    add_tube_bm(bm, ring, 0.011, RAMP_N, segs=8, closed=True)
add_obj("ramp_lower_fittings", bm, M_PAINT, (0, 0, 0), parent=ramp)

# rear stowage boxes over the tracks, their outer top corner cut off; mud flap below, tail lamp on top
BOX_X0, BOX_X1 = -3.342, SIDE_END - 0.02
BOX_Y0, BOX_Y1, BOX_Z0, BOX_Z1 = 0.99, 1.70, 1.02, 1.66
BOX_PROF = [(BOX_Y0, BOX_Z0), (BOX_Y1, BOX_Z0), (BOX_Y1, 1.40), (1.46, BOX_Z1), (BOX_Y0, BOX_Z1)]
for sgn, side in ((1, "L"), (-1, "R")):
    bm = bmesh.new()
    add_loft_bm(bm, [[(x, sgn * y, z) for y, z in BOX_PROF] for x in (BOX_X0 + 0.014, BOX_X1)], bevel=0.014)
    # the rear wall is a lid, a little smaller than the box
    cy, cz = 1.33, 1.32
    lid = [(cy + (y - cy) * 0.94, cz + (z - cz) * 0.94) for y, z in BOX_PROF]
    add_loft_bm(bm, [[(x, sgn * y, z) for y, z in lid] for x in (BOX_X0, BOX_X0 + 0.03)], bevel=0.006)
    # lid bolts and two hinges at the outer edge
    for y, z in ((1.07, 1.08), (1.33, 1.08), (1.60, 1.08), (1.07, 1.34), (1.07, 1.59), (1.40, 1.59)):
        add_cyl_bm(bm, 0.012, 0.018, center=(BOX_X0 - 0.003, sgn * y, z), rot=ROT_Y, segs=6, bevel=0.002)
    for z in (1.15, 1.32):
        add_cyl_bm(bm, 0.014, 0.085, center=(BOX_X0 + 0.004, sgn * 1.668, z), segs=12, bevel=0.003)
        add_box_bm(bm, (0.012, 0.060, 0.060), (BOX_X0, sgn * 1.632, z), bevel=0.003)
    box = add_obj("rear_box_" + side, bm, M_PAINT, (0, 0, 0), parent=hull)
    bm = bmesh.new()
    add_box_bm(bm, (0.025, 0.60, 0.33), (-3.10, sgn * 1.35, 0.875), rot=rot_y(5), bevel=0.008)
    add_obj("rear_flap_" + side, bm, M_PAINT_D, (0, 0, 0), parent=box)
    # hooded lamp housing at the inner edge
    ly, lz = sgn * 1.135, 1.775
    bm = bmesh.new()
    add_box_bm(bm, (0.33, 0.25, 0.23), (-3.095, ly, lz), bevel=0.012)
    add_box_bm(bm, (0.32, 0.27, 0.025), (-3.17, ly, lz + 0.123), bevel=0.008)
    for sy in (-1, 1):
        add_box_bm(bm, (0.30, 0.022, 0.24), (-3.16, ly + sy * 0.124, lz), bevel=0.007)
    add_cyl_bm(bm, 0.090, 0.05, center=(-3.275, ly, lz), rot=ROT_Y, segs=24, bevel=0.006, mat_index=1)
    rl = add_obj("rear_light_" + side, bm, [M_PAINT, M_STEEL_D], (0, 0, 0), parent=box)
    bm = bmesh.new()
    add_box_bm(bm, (0.018, 0.105, 0.040), (-3.302, ly, lz + 0.028), bevel=0.006)
    add_obj("rear_light_%s_lens" % side, bm, M_ORANGE, (0, 0, 0), parent=rl)

# headlight clusters in open boxes
HL_POS = (2.80, 1.08, 1.64)
for sgn, nm in ((1, "headlight_L"), (-1, "headlight_R")):
    bm = bmesh.new()
    # open box facing +X: dark back plate and four walls
    add_box_bm(bm, (0.035, 0.42, 0.34), (-0.085, 0, 0), bevel=0.008, mat_index=1)
    add_box_bm(bm, (0.20, 0.42, 0.035), (0.0, 0, 0.153), bevel=0.010)
    add_box_bm(bm, (0.20, 0.42, 0.035), (0.0, 0, -0.153), bevel=0.010)
    add_box_bm(bm, (0.20, 0.035, 0.34), (0.0, 0.192, 0), bevel=0.010)
    add_box_bm(bm, (0.20, 0.035, 0.34), (0.0, -0.192, 0), bevel=0.010)
    hl = add_obj(nm, bm, [M_PAINT, M_STEEL_D], (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hull)
    bm = bmesh.new()
    add_cyl_bm(bm, 0.075, 0.045, center=(0.03, -sgn * 0.055, -0.015), rot=ROT_Y, segs=20)
    add_obj(nm + "_lens", bm, M_WHITE, (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hl)
    bm = bmesh.new()
    add_cyl_bm(bm, 0.055, 0.05, center=(0.03, sgn * 0.125, 0.03), rot=ROT_Y, segs=18)
    add_obj(nm + "_orange", bm, M_ORANGE, (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hl)

# two pairs of towing eyes on the nose, each with a U-shaped shackle hanging from its pin
NOSE_FACE = [(0.62, 3.05), (0.78, 3.12), (0.98, 3.11), (1.15, 2.97)]
for i, (y, z, swing, twist) in enumerate(((0.70, 0.985, 3, 5), (0.46, 0.950, 0, -4), (-0.46, 0.955, 1, 3), (-0.70, 0.980, 4, -6))):
    bm = bmesh.new()
    face = interp(NOSE_FACE, z)
    pin = Vector((face + 0.052, y, z))
    # welded foot and an eye plate with a round end
    add_box_bm(bm, (0.030, 0.100, 0.074), (face + 0.004, y, z), bevel=0.006)
    add_box_bm(bm, (0.060, 0.040, 0.058), (face + 0.024, y, z), bevel=0.006)
    add_cyl_bm(bm, 0.032, 0.042, center=pin, rot=ROT_X, segs=20, bevel=0.005)
    add_cyl_bm(bm, 0.014, 0.146, center=pin, rot=ROT_X, segs=14, bevel=0.003)
    add_cyl_bm(bm, 0.022, 0.018, center=pin + Vector((0, 0.074, 0)), rot=ROT_X, segs=6, bevel=0.003)
    add_cyl_bm(bm, 0.020, 0.012, center=pin + Vector((0, -0.074, 0)), rot=ROT_X, segs=16, bevel=0.003)
    # the shackle: two bosses around the pin and a bow that widens downwards
    turn = Matrix.Rotation(math.radians(-swing), 4, 'Y') @ Matrix.Rotation(math.radians(twist), 4, 'Z')
    bow = [(-0.044, -0.004), (-0.047, -0.045), (-0.058, -0.090), (-0.050, -0.132), (-0.027, -0.158), (0.0, -0.167),
           (0.027, -0.158), (0.050, -0.132), (0.058, -0.090), (0.047, -0.045), (0.044, -0.004)]
    path = [pin + turn @ q for q in smooth_path([(0, u, w) for u, w in bow], 0.012)]
    add_tube_bm(bm, path, 0.0155, turn @ Vector((1, 0, 0)), segs=12)
    for s in (-1, 1):
        add_cyl_bm(bm, 0.027, 0.028, center=pin + turn @ Vector((0, s * 0.045, 0)), rot=turn @ ROT_X, segs=18, bevel=0.004)
    add_obj("shackle_%d" % (i + 1), bm, M_PAINT, (0, 0, 0), parent=hull)

# row of bolts across the top of the nose, under the lip of the armour blocks
rnd_n = random.Random(31)
bm = bmesh.new()
for i in range(14):
    z = 1.045
    n_out = Vector((0.17, 0, 0.14)).normalized()
    c = Vector((interp(NOSE_FACE, z), -0.88 + i * 1.76 / 13 + rnd_n.uniform(-0.005, 0.005), z)) + n_out * 0.004
    add_cyl_bm(bm, 0.014, 0.020, center=c, rot=n_out.to_track_quat('Z', 'Y').to_matrix().to_4x4(), segs=6, bevel=0.002)
add_obj("nose_bolts", bm, M_PAINT, (0, 0, 0), parent=hull)

# ---------------- turret ----------------
TUR_X, TUR_Y, TUR_Z = -0.47, -0.12, 2.04
TUR_TOP = 2.72
# turret geometry is built in local coordinates around its rotation axis:
# a faceted front, steep side walls and a rounded rear, standing on a narrow dark ring
GUN_GAP = 0.215   # half the width of the recess for the gun mount
def tur_loop(z, front, corner, y_side, rear_a, back):
    """Outline seen from above: front edge with the recess (its rear wall at x = back), corner facet, side, half ellipse."""
    pts = [(front[0], -front[1], z), (front[0], -GUN_GAP, z), (back, -GUN_GAP + 0.01, z), (back, GUN_GAP - 0.01, z),
           (front[0], GUN_GAP, z), (front[0], front[1], z), (corner[0], corner[1], z)]
    for a in range(90, 271, 12):
        ar = math.radians(a)
        pts.append((-0.45 + rear_a * math.cos(ar), y_side * math.sin(ar), z))
    pts.append((corner[0], -corner[1], z))
    return pts

bm = bmesh.new()
add_loft_bm(bm, [tur_loop(0.08, (0.98, 0.42), (0.62, 0.80), 0.82, 0.64, 0.95),
                 tur_loop(0.21, (1.134, 0.42), (0.734, 0.865), 0.885, 0.705, 1.09),
                 tur_loop(0.24, (1.17, 0.42), (0.76, 0.88), 0.90, 0.72, 0.80),
                 tur_loop(TUR_TOP - TUR_Z, (0.82, 0.38), (0.52, 0.76), 0.80, 0.63, 0.70)], bevel=0.012)
add_cyl_bm(bm, 0.78, 0.16, center=(0, 0, 0.03), segs=48, mat_index=1)
turret = add_obj("turret", bm, [M_PAINT, M_RUBBER], (TUR_X, TUR_Y, TUR_Z), parent=hull)

# gun mount: a rounded bulge in the recess, tapering like a blunt cone into the sleeve of the gun
bm = bmesh.new()
add_lathe_bm(bm, [(0.21, 0.120), (0.24, 0.142), (0.32, 0.158), (0.42, 0.163), (0.52, 0.158), (0.60, 0.146), (0.67, 0.128),
                  (0.73, 0.108), (0.77, 0.094), (0.785, 0.086), (0.788, 0.070)], axis='X', scale=(1.14, 1.0), segs=40)
shade_round(add_obj("mantlet", bm, M_PAINT, (0, -0.12, 2.45), parent=turret), 40)

# gun barrel, origin at trunnion
GUN_TIP = 2.10
TRUNNION = (0.45, -0.12, 2.45)
bm = bmesh.new()
MUZZLE = GUN_TIP - TRUNNION[0]    # distance from the trunnion to the muzzle
add_cyl_bm(bm, 0.034, MUZZLE - 0.03, center=((MUZZLE - 0.03) / 2, 0, 0), rot=ROT_Y, segs=16, mat_index=0, r2=0.025)
add_lathe_bm(bm, [(0.05, 0.066), (0.50, 0.064), (0.51, 0.060), (0.515, 0.052), (0.60, 0.048), (0.608, 0.042)], axis='X', segs=24, mat_index=1)
add_cyl_bm(bm, 0.033, 0.13, center=(MUZZLE - 0.065, 0, 0), rot=ROT_Y, segs=16, mat_index=0, bevel=0.005)
gun_barrel = shade_round(add_obj("gun_barrel", bm, [M_STEEL_D, M_PAINT_D], TRUNNION, parent=turret))

# twin missile launcher folded on the left (+Y) side
LAUNCH_LOC = (-0.16, 0.93, 2.44)
bm = bmesh.new()
add_box_bm(bm, (1.16, 0.34, 0.54), (0, 0, 0), bevel=0.025)
add_box_bm(bm, (0.06, 0.36, 0.56), (0.57, 0, 0), bevel=0.012, mat_index=1)
launcher = add_obj("launcher", bm, [M_PAINT_D, M_STEEL_D], LAUNCH_LOC, parent=turret)
# two tube mouths
bm = bmesh.new()
for oy in (-0.075, 0.075):
    add_cyl_bm(bm, 0.062, 0.06, center=(0.05, oy, 0), rot=ROT_Y, segs=16)
add_obj("launcher_tubes", bm, M_STEEL_D, (LAUNCH_LOC[0] + 0.57, LAUNCH_LOC[1], LAUNCH_LOC[2]), parent=launcher)
# rear tube mouths and mounting rail
bm = bmesh.new()
for oy in (-0.075, 0.075):
    add_cyl_bm(bm, 0.068, 0.045, center=(0, oy, 0), rot=ROT_Y, segs=16, mat_index=0)
    add_cyl_bm(bm, 0.050, 0.050, center=(0.003, oy, 0), rot=ROT_Y, segs=16, mat_index=1)
add_box_bm(bm, (0.80, 0.10, 0.08), (0.55, 0, -0.29), bevel=0.012, mat_index=0)
add_obj("launcher_rear", bm, [M_STEEL_D, M_RUBBER], (LAUNCH_LOC[0] - 0.57, LAUNCH_LOC[1], LAUNCH_LOC[2]), parent=launcher)

# large sight housing directly inboard of the launcher (its cap is the highest point, 2.97)
SIGHT_Y, SIGHT_W, SIGHT_X0, SIGHT_X1 = 0.345, 0.48, -0.49, 0.05
bm = bmesh.new()
# body behind the window, roof sloping down a little at the rear; side walls, sill and hood form the window frame
add_prism_bm(bm, [(SIGHT_X0, -0.03), (-0.06, -0.03), (-0.06, 0.225), (-0.40, 0.225), (SIGHT_X0, 0.165)], SIGHT_W, 0.0, bevel=0.012)
for sy in (-1, 1):
    add_box_bm(bm, (0.13, 0.040, 0.255), (SIGHT_X1 - 0.065, sy * (SIGHT_W / 2 - 0.020), 0.0975), bevel=0.008)
add_box_bm(bm, (0.136, SIGHT_W + 0.006, 0.055), (SIGHT_X1 - 0.065, 0, -0.005), bevel=0.008)
add_box_bm(bm, (0.16, SIGHT_W + 0.006, 0.028), (SIGHT_X1 - 0.065, 0, 0.214), bevel=0.008)
add_box_bm(bm, (0.09, 0.028, 0.19), (SIGHT_X1 - 0.075, 0.05, 0.112), bevel=0.006)
add_box_bm(bm, (0.02, SIGHT_W - 0.07, 0.19), (-0.052, 0, 0.112), mat_index=1)
# flat round cap
add_lathe_bm(bm, [(0.205, 0.150), (0.229, 0.150), (0.231, 0.172), (0.234, 0.176), (0.245, 0.176), (0.250, 0.170)],
             axis='Z', center=(-0.235, 0, 0), segs=40)
# opened flap doors, hinged at the front corners of the frame
for sy in (-1, 1):
    ang = Matrix.Rotation(sy * math.radians(38), 4, 'Z')
    hinge = Vector((SIGHT_X1 - 0.002, sy * (SIGHT_W / 2 + 0.004), 0.120))
    add_box_bm(bm, (0.19, 0.020, 0.200), hinge + ang @ Vector((0.098, 0, 0)), rot=ang, bevel=0.007)
    add_cyl_bm(bm, 0.012, 0.19, center=hinge, segs=12)
add_obj("gunner_sight", bm, [M_PAINT, M_GLASS], (0, SIGHT_Y, TUR_TOP), parent=turret)

# commander / gunner hatches
bm = bmesh.new()
add_cyl_bm(bm, 0.27, 0.12, center=(0, 0, 0.04), segs=24, bevel=0.012)
add_obj("turret_hatch_1", bm, M_PAINT, (-0.95, -0.38, TUR_TOP), parent=turret)
bm = bmesh.new()
add_cyl_bm(bm, 0.27, 0.12, center=(0, 0, 0.04), segs=24, bevel=0.012)
add_obj("turret_hatch_2", bm, M_PAINT, (-0.86, 0.26, TUR_TOP), parent=turret)

# smoke grenade launchers on the front corner facets
bm = bmesh.new()
for sgn in (-1, 1):
    for j in range(3):
        rot = Matrix.Rotation(math.radians(30), 4, 'Y') @ Matrix.Rotation(math.radians(sgn * 10), 4, 'Z')
        add_cyl_bm(bm, 0.043, 0.26,
                   center=(0.54 - TUR_X - 0.03 * j, sgn * (0.50 + j * 0.085), 2.48 - TUR_Z + 0.015 * j),
                   rot=rot, segs=12, mat_index=0)
    add_box_bm(bm, (0.16, 0.28, 0.16),
               (0.44 - TUR_X, sgn * 0.585, 2.42 - TUR_Z), bevel=0.012, mat_index=0)
add_obj("smoke_launchers", bm, M_STEEL_D, (TUR_X, TUR_Y, TUR_Z), parent=turret)

# rear stowage: a curved bin that follows the rounded rear
def bin_loop(z, grow):
    pts = []
    for ra, rb, angs in ((0.60, 0.76, range(118, 243, 8)), (1.02 + grow, 0.98 + grow, range(238, 117, -8))):
        for a in angs:
            ar = math.radians(a)
            pts.append((-0.45 + ra * math.cos(ar), rb * math.sin(ar), z))
    return pts
bm = bmesh.new()
add_loft_bm(bm, [bin_loop(0.16, 0.0), bin_loop(0.58, 0.0)], bevel=0.015, min_angle=40)
for a in (125, 147, 169, 191, 213, 235):
    ar = math.radians(a)
    c = (-0.45 + 1.02 * math.cos(ar), 0.98 * math.sin(ar), 0.37)
    add_box_bm(bm, (0.03, 0.035, 0.44), c, rot=Matrix.Rotation(ar, 4, 'Z'), bevel=0.005, mat_index=1)
add_obj("turret_stowage", bm, [M_CANVAS, M_PAINT_D], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# turret bolts, lifting eyes and side plates (local to turret), lying on the leaning side walls
bm_b = bmesh.new()
bm_p = bmesh.new()
for sgn in (-1, 1):
    lean = Matrix.Rotation(sgn * math.atan2(0.10, 0.44), 4, 'X')
    base = Matrix.Translation((0, sgn * 0.862, 0.44)) @ lean
    def on_wall(x, out, up):
        return base @ Vector((x, sgn * out, up))
    add_box_bm(bm_p, (1.05, 0.035, 0.34), on_wall(0.10, 0.0, 0.0), rot=lean, bevel=0.012, mat_index=0)
    add_box_bm(bm_p, (0.16, 0.012, 0.10), on_wall(-0.28, 0.022, 0.03), rot=lean, bevel=0.004, mat_index=1)
    for i in range(5):
        for up in (-0.11, 0.11):
            add_cyl_bm(bm_b, 0.016, 0.028, center=on_wall(-0.32 + i * 0.21, 0.018, up),
                       rot=lean @ ROT_X, segs=8)
    # lifting eyes on roof edge
    add_box_bm(bm_b, (0.05, 0.04, 0.14), (-0.50, sgn * 0.70, 0.72), bevel=0.01)
add_obj("turret_bolts", bm_b, M_PAINT, (TUR_X, TUR_Y, TUR_Z), parent=turret)
add_obj("turret_side_plates", bm_p, [M_PAINT, M_MARK], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# driver periscopes in front of the hatch
bm = bmesh.new()
for oy in (-0.16, 0.0, 0.16):
    add_box_bm(bm, (0.10, 0.11, 0.12), (0, oy, 0), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.025, 0.085, 0.06), (0.05, oy, 0.02), bevel=0.004, mat_index=1)
add_obj("driver_periscopes", bm, [M_PAINT, M_GLASS], (1.68, 0.62, deck_z(1.68) + 0.05), parent=hull)

# turret roof periscopes
bm = bmesh.new()
for (px, py, pz) in ((-0.05, -0.60, 0.70), (-0.08, 0.60, 0.70), (0.55, -0.30, 0.70)):
    add_box_bm(bm, (0.12, 0.14, 0.09), (px, py, pz), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.025, 0.10, 0.055), (px + 0.06, py, pz + 0.005), bevel=0.004, mat_index=1)
add_obj("turret_periscopes", bm, [M_PAINT, M_GLASS], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# antenna
ANT_POS = (-1.25, -0.52, TUR_TOP)
bm = bmesh.new()
add_cyl_bm(bm, 0.035, 0.14, center=(0, 0, 0.07), segs=10)
add_cyl_bm(bm, 0.010, 1.45, center=(0, 0, 0.80), segs=8)
antenna = add_obj("antenna", bm, M_STEEL_D, ANT_POS, parent=turret)

# ---------------- running gear ----------------
WHEEL_X = [1.70, 1.02, 0.34, -0.34, -1.02, -1.70]

# outer half of the metal wheel, from the middle outwards: (distance from the middle, radius)
WHEEL_HALF = [(0.055, 0.100), (0.070, 0.220), (0.080, 0.262), (0.085, 0.268), (0.209, 0.268), (0.217, 0.264),
              (0.219, 0.256), (0.215, 0.244), (0.200, 0.238), (0.150, 0.230), (0.128, 0.216), (0.118, 0.195),
              (0.120, 0.165), (0.134, 0.138), (0.146, 0.130), (0.160, 0.126), (0.163, 0.122), (0.163, 0.088),
              (0.170, 0.082), (0.238, 0.076), (0.250, 0.068), (0.252, 0.048), (0.268, 0.044), (0.273, 0.036)]
TYRE = [(0.084, 0.264), (0.084, 0.292), (0.088, 0.300), (0.097, WHEEL_R), (0.193, WHEEL_R), (0.202, 0.300),
        (0.206, 0.292), (0.206, 0.264)]

def build_wheel(name, x, y, is_left):
    bm = bmesh.new()
    # rim, dished disc and hub of both halves in one body, and a rubber tyre around each half
    add_lathe_bm(bm, [(-u, r) for u, r in reversed(WHEEL_HALF)] + WHEEL_HALF, mat_index=1)
    for s in (-1, 1):
        add_lathe_bm(bm, [(s * u, r) for u, r in TYRE], closed=True, mat_index=0)
    w = add_obj(name, bm, [M_RUBBER, M_PAINT_W], (x, y * TRACK_Y, WHEEL_Z), parent=hull)
    shade_round(w)
    # bolt circle on the flange, close around the hub
    bm = bmesh.new()
    yoff = 0.169 if is_left else -0.169
    for k in range(10):
        a = k * PI / 5
        add_cyl_bm(bm, 0.013, 0.026, center=(0.104 * math.cos(a), yoff, 0.104 * math.sin(a)),
                   rot=ROT_X, segs=6)
    add_obj(name + "_bolts", bm, M_STEEL_D, (x, y * TRACK_Y, WHEEL_Z), parent=w)
    return w

for i, wx in enumerate(WHEEL_X):
    build_wheel("wheel_L%d" % (i + 1), wx, 1, True)
    build_wheel("wheel_R%d" % (i + 1), wx, -1, False)

def build_sprocket(name, x, y, is_left):
    bm = bmesh.new()
    add_cyl_bm(bm, 0.24, 0.34, center=(0, 0, 0), rot=ROT_X, segs=24, mat_index=0, bevel=0.012)
    add_cyl_bm(bm, 0.10, 0.42, center=(0, 0, 0), rot=ROT_X, segs=16, mat_index=0, bevel=0.008)
    # teeth
    for k in range(12):
        a = k * 2 * PI / 12
        cx = 0.30 * math.cos(a)
        cz = 0.30 * math.sin(a)
        rot = Matrix.Rotation(a, 4, 'Y')
        add_box_bm(bm, (0.10, 0.36, 0.07), (cx, 0, cz), rot=rot, bevel=0.008, mat_index=0)
    for k in range(10):   # bolts around the hub, on the outside
        a = k * PI / 5
        add_cyl_bm(bm, 0.015, 0.024, center=(0.165 * math.cos(a), y * 0.178, 0.165 * math.sin(a)), rot=ROT_X, segs=6)
    return add_obj(name, bm, M_STEEL_D, (x, y * TRACK_Y, AXLE_Z), parent=hull)

def build_idler(name, x, y, is_left):
    bm = bmesh.new()
    add_cyl_bm(bm, 0.27, 0.32, center=(0, 0, 0), rot=ROT_X, segs=24, mat_index=0, bevel=0.015)
    add_cyl_bm(bm, 0.10, 0.40, center=(0, 0, 0), rot=ROT_X, segs=16, mat_index=0, bevel=0.008)
    return add_obj(name, bm, M_STEEL_D, (x, y * TRACK_Y, AXLE_Z), parent=hull)

build_sprocket("sprocket_L", SPR_X, 1, True)
build_sprocket("sprocket_R", SPR_X, -1, False)
build_idler("idler_L", IDL_X, 1, True)
build_idler("idler_R", IDL_X, -1, False)

# track loop centreline (x, z), clockwise seen from +Y
track_loop = []
def loop_arc(cx, cz, r, angles):
    for a in angles:
        ar = math.radians(a)
        track_loop.append((cx + r * math.cos(ar), cz + r * math.sin(ar)))
loop_arc(SPR_X, AXLE_Z, 0.33, (90, 75, 60, 45, 30, 15, 0, -15, -30, -45, -60, -69))
loop_arc(WHEEL_X[0], WHEEL_Z, 0.34, (-69, -76, -83, -90))
loop_arc(WHEEL_X[-1], WHEEL_Z, 0.34, (-90, -97, -104, -111))
loop_arc(IDL_X, AXLE_Z, 0.33, (-111, -120, -135, -150, -165, -180, -195, -210, -225, -240, -255, -270))

def build_track(name, y, is_left):
    global TRACK_PITCH
    bm = bmesh.new()
    part = bpy.data.meshes.new("track_part")
    # cumulative perimeter
    pts = track_loop
    segs = []
    total = 0.0
    for i in range(len(pts)):
        x0, z0 = pts[i]
        x1, z1 = pts[(i + 1) % len(pts)]
        l = math.hypot(x1 - x0, z1 - z0)
        if l > 1e-6:
            segs.append((x0, z0, x1, z1, l))
            total += l
    nlinks = 88
    pitch = TRACK_PITCH = total / nlinks
    def at(d):
        """Position and direction on the loop at a distance along it."""
        d %= total
        for (x0, z0, x1, z1, l) in segs:
            if d <= l:
                break
            d -= l
        u = min(1.0, d / l)
        return x0 + (x1 - x0) * u, z0 + (z1 - z0) * u, (x1 - x0) / l, (z1 - z0) / l
    rnd = random.Random(900 + is_left)
    yc = y * TRACK_Y
    for k in range(nlinks):
        d0 = (k + 0.5) * pitch
        px, pz, tx, tz = at(d0)
        nx, nz = -tz, tx
        rot = rot_y(math.degrees(math.atan2(-tz, tx)))
        def put(size, off, dy, bevel, mat):
            piece = bmesh.new()
            add_box_bm(piece, size, (px + nx * off, yc + dy, pz + nz * off), rot=rot, bevel=bevel)
            track_uv(piece, mat)
            piece.to_mesh(part)
            piece.free()
            bm.from_mesh(part)
        def track_uv(piece, mat):
            """Image position from the place on the link; the image is 22 links long and has a band for each kind of surface."""
            uv = piece.loops.layers.uv.new("UVMap")
            piece.normal_update()
            for f in piece.faces:
                ft, fn, fy = f.normal.x * tx + f.normal.z * tz, f.normal.x * nx + f.normal.z * nz, abs(f.normal.y)
                outer = fn > 0.8
                band = {1: 1, 2: 0}.get(mat, 2) if outer else 2
                for lp in f.loops:
                    q = lp.vert.co
                    along = d0 + (q.x - px) * tx + (q.z - pz) * tz
                    up, across = (q.x - px) * nx + (q.z - pz) * nz, q.y - yc
                    if abs(fn) > max(abs(ft), fy):
                        a, b = along, across
                    elif fy >= abs(ft):
                        a, b = along, up + 0.12 * (1 if f.normal.y > 0 else -1)
                    else:
                        a, b = d0 + across, up + 0.03
                    lp[uv].uv = (a / (22 * pitch), (band + 0.5 + b / TRACK_W) * 341 / 1024)
        put((pitch * 0.88, TRACK_W - 0.030, 0.07), 0.0, 0.0, 0.008, 0)
        put((pitch * 0.80, 0.470, 0.020), 0.034, 0.0, 0.004, 1)       # mud between the pads
        for s in (-1, 1):                                             # two rubber pads
            put((pitch * (0.70 + rnd.uniform(-0.02, 0.02)), 0.208, 0.034), 0.046 - rnd.uniform(0.0, 0.003), s * 0.116, 0.007, 2)
        if min(math.hypot(px - SPR_X, pz - AXLE_Z), math.hypot(px - IDL_X, pz - AXLE_Z)) > 0.37:
            put((pitch * 0.50, 0.040, 0.060), -0.060, 0.0, 0.010, 0)   # guide tooth between the wheel halves
        # connectors over the pin ends, at the joint to the next link
        d0 = (k + 1.0) * pitch
        px, pz, tx, tz = at(d0)
        nx, nz = -tz, tx
        rot = rot_y(math.degrees(math.atan2(-tz, tx)))
        for s in (-1, 1):
            put((pitch * 0.62, 0.046, 0.064), 0.004, s * (TRACK_W / 2 - 0.023), 0.012, 0)
    bpy.data.meshes.remove(part)
    return add_obj(name, bm, [M_STEEL_D, M_MUD, M_RUBBER], (0, 0, 0), parent=hull)

track_L = build_track("track_L", 1, True)
track_R = build_track("track_R", -1, False)

# ---------------- surface images ----------------
# All painted parts share two atlases that are projected in world space (left and right side in the first; top, front
# and rear in the second), so that dust and mud depend on the real height and lie in the real corners.
import numpy as np
from mathutils.bvhtree import BVHTree

import threading
from concurrent.futures import ThreadPoolExecutor
RNG = threading.local()      # each view has its own seeded generator, so the threads cannot change the result
RNG.gen = np.random.default_rng(4711)
bpy.context.view_layer.update()

def noise(shape, size, stretch=(1.0, 1.0)):
    """Seamless soft noise, about -1 to 1, with blobs of 'size' pixels; stretch = (down, across)."""
    h, w = shape
    fy = np.fft.fftfreq(h)[:, None] * size * stretch[0]
    fx = np.fft.rfftfreq(w)[None, :] * size * stretch[1]
    f2 = fy * fy + fx * fx
    amp = np.exp(-3.0 * f2)
    amp[0, 0] = 0
    n = np.fft.irfft2(amp * np.exp(2j * PI * RNG.gen.random(amp.shape)), s=shape)
    return (n / (2.0 * n.std())).astype(np.float32)

def fractal(shape, size, octaves=4, gain=0.6):
    out, a = np.zeros(shape, np.float32), 1.0
    for _ in range(octaves):
        out += a * noise(shape, size)
        size, a = size / 2.2, a * gain
    return out / (2.0 * out.std())

def blur(a, sigma):
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None, :]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (PI * sigma) ** 2 * (fy * fy + fx * fx)), s=a.shape).astype(np.float32)

def step01(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)

def mix(col, other, t):
    return col + (np.asarray(other, np.float32) - col) * t[..., None]

def save_image(name, rgb, srgb):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.update()
    img.pack()
    return img

def surface_images(name, col, rough, height):
    """Base colour, roughness and a normal map from a height in pixels."""
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    r = np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], -1)
    return (save_image(name + "_color", col, True), save_image(name + "_rough", r, False),
            save_image(name + "_normal", n * 0.5 + 0.5, False))

def image_mat(name, imgs, tint=None):
    m = make_mat(name, (0.1, 0.1, 0.05))
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tex = []
    for im in imgs:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = im
        tex.append(t)
    if tint is None:
        nt.links.new(tex[0].outputs["Color"], b.inputs["Base Color"])
    else:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        mx.inputs[7].default_value = (*tint, 1.0)
        nt.links.new(tex[0].outputs["Color"], mx.inputs[6])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex[1].outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[1], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex[2].outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m

OLIVE, OLIVE_LIGHT = (0.342, 0.352, 0.205), (0.47, 0.47, 0.32)
DUST, MUD, MUD_DARK, MUD_DRY = (0.495, 0.440, 0.325), (0.440, 0.338, 0.255), (0.310, 0.235, 0.178), (0.540, 0.440, 0.345)

# the visible surface of the model from five directions, measured with rays on every second pixel
RUNNING = ("track_", "wheel_", "sprocket_", "idler_", "antenna")
verts, polys = [], []
for ob in bpy.data.objects:
    if ob.type == 'MESH' and not ob.name.startswith(RUNNING):
        base = len(verts)
        verts += [ob.matrix_world @ v.co for v in ob.data.vertices]
        polys += [[base + i for i in p.vertices] for p in ob.data.polygons]
BVH = BVHTree.FromPolygons(verts, polys)
PX = 2048 / 6.8          # pixels per metre: sides and top
PF = 1024 / 3.68         # front and rear

def scan(rows, cols, scale, u0, v0, to_point, direction, far):
    """Distance along the view axis (towards the viewer is larger) of each pixel, -1 where there is nothing.
    Every fourth pixel is measured first; the places between are measured only where the surface is not flat."""
    d, out, cast = Vector(direction), np.full((rows // 2, cols // 2), -1.0, np.float32), BVH.ray_cast
    def measure(rr, cc):
        res = np.empty(len(rr), np.float32)
        us, vs = (u0 + (2 * cc + 1) / scale).tolist(), (v0 + (2 * rr + 1) / scale).tolist()
        for i, (u, v) in enumerate(zip(us, vs)):
            t = cast(to_point(u, v), d)[3]
            res[i] = -1.0 if t is None else far - t
        out[rr, cc] = res
    rr, cc = np.mgrid[0:rows // 2:2, 0:cols // 2:2]
    measure(rr.ravel(), cc.ravel())
    c = np.pad(out[::2, ::2], 1, mode="edge")
    m = c[1:-1, 1:-1]
    bend = np.maximum(np.abs(c[:-2, 1:-1] + c[2:, 1:-1] - 2 * m), np.abs(c[1:-1, :-2] + c[1:-1, 2:] - 2 * m)) > 0.0015
    p = np.pad(bend, 1)
    bend = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    right, down = c[1:-1, 2:], c[2:, 1:-1]
    out[::2, 1::2], out[1::2, ::2] = (m + right) / 2, (m + down) / 2
    out[1::2, 1::2] = (right + down) / 2
    todo = np.repeat(np.repeat(bend, 2, 0), 2, 1)
    todo[::2, ::2] = False
    measure(*np.nonzero(todo))
    return np.repeat(np.repeat(out, 2, 0), 2, 1)

SIDE_H, TOP_H = 1024, 1108
left = scan(900, 2048, PX, -3.4, 0, lambda u, v: (u, 4, v), (0, -1, 0), 4)
right = scan(900, 2048, PX, -3.4, 0, lambda u, v: (u, -4, v), (0, 1, 0), 4)
above = scan(TOP_H, 2048, PX, -3.4, -1.84, lambda u, v: (u, v, 5), (0, 0, -1), 5)
front = scan(832, 1024, PF, -1.84, 0, lambda u, v: (5, u, v), (-1, 0, 0), 5)
rear = scan(832, 1024, PF, -1.84, 0, lambda u, v: (-5, u, v), (1, 0, 0), 5)

def relief(h):
    """Corner and edge masks of one view, and dirt that has run down from everything that sticks out."""
    solid = h > -0.5
    h = np.where(solid, h, 0.0)
    near = blur(h, 5) / np.maximum(blur(solid.astype(np.float32), 5), 0.05)
    hs = blur(h, 0.8)
    wide = blur(h, 16) / np.maximum(blur(solid.astype(np.float32), 16), 0.05)
    corner = np.clip((near - hs) / 0.012, 0, 1) * 0.6 + np.clip((wide - hs) / 0.05, 0, 1) * 0.4
    edge = np.clip((hs - near) / 0.008, 0, 1)
    return corner * solid, edge * solid

def runs(source, length):
    """Smear a mask downwards (towards lower rows), fading over 'length' pixels."""
    out, acc, k = np.zeros_like(source), np.zeros(source.shape[1], np.float32), math.exp(-1 / length)
    for r in range(source.shape[0] - 1, -1, -1):
        acc = np.maximum(acc * k, source[r])
        out[r] = acc
    return out

def paint_view(h, z, tone, level):
    """Colour, roughness and height of one view. z = height above the ground per pixel; level = 1 for surfaces seen from above."""
    sh = z.shape
    corner, edge = relief(h)
    big, mid, fine, grain = fractal(sh, 190, 3), fractal(sh, 60, 4), fractal(sh, 14, 3), noise(sh, 2.2)
    cloud = fractal(sh, 110, 5, 0.65)
    col = np.empty((*sh, 3), np.float32)
    col[:] = OLIVE
    col *= (1 + tone + 0.085 * big + 0.045 * mid + 0.025 * fine + 0.020 * grain)[..., None]
    col[..., 0] *= 1 + 0.025 * cloud          # slightly browner and greener places
    # thin film of dust, thicker towards the ground and in corners, with a cloudy edge
    low = 1 - step01(z + 0.13 * cloud + 0.05 * mid, 0.78, 1.25)
    film = 0.10 + 0.04 * level + 0.50 * low + (0.30 - 0.12 * level) * corner
    film *= np.clip(0.95 + 0.55 * cloud + 0.25 * mid + 0.15 * fine, 0.15, 2.0)
    # dirt washed down below bolts and edges
    if not level:
        streak = np.clip(noise(sh, 5, (16, 1)) + 0.4 * mid, 0, 1)
        col = mix(col, (0.225, 0.215, 0.145), runs(corner * (corner > 0.35), 26) * streak * 0.40)
        film += 0.16 * runs(edge * (edge > 0.5), 40) * np.clip(noise(sh, 6, (14, 1)), 0, 1)
    col *= (1 - 0.22 * corner)[..., None]
    film = np.clip(film, 0, 0.75)
    col = mix(col, DUST, film)
    # chipped edges
    chip = edge * step01(fine + 0.5 * grain + 0.3 * mid, 0.25, 0.7)
    col = mix(col, OLIVE_LIGHT, 0.55 * chip)
    # dried splashes with a ragged edge
    reach = 1 - step01(z, 0.45, 1.05)
    lump = 0.55 * fine + 0.55 * mid + 0.45 * cloud + 0.18 * grain
    splash = step01(lump, 1.45 - 1.15 * reach, 1.75 - 1.15 * reach) * (z < 1.5)
    col = mix(col, np.asarray(MUD) * (1 + 0.14 * fine + 0.05 * grain)[..., None], 0.80 * splash)
    rough = 0.70 + 0.05 * mid + 0.03 * fine + 0.18 * film
    rough = rough + (0.95 - rough) * splash - 0.08 * chip
    return col, rough, 0.10 * grain + 0.25 * fine + 0.9 * splash * (1 + 0.5 * fine)

def tones(index, spread):
    """One small random brightness step for each plate number."""
    return (RNG.gen.uniform(-spread, spread, 97).astype(np.float32))[index % 97]

GX = (np.arange(2048) + 0.5) / PX - 3.4
def side_view(h):
    z = np.broadcast_to(((np.arange(SIDE_H) + 0.5) / PX)[:, None], (SIDE_H, 2048)).astype(np.float32)
    x = np.broadcast_to(GX[None], z.shape)
    skirt = np.searchsorted(SKIRT_X[::-1], x)
    band = 20 + np.searchsorted(BAND_X[::-1], x)
    wall = 40 + np.searchsorted(WALL_X[::-1], x)
    idx = np.where(z < JOINT_Z, skirt, np.where(z < BAND_TOP, band, np.where((z < 1.835) & (x < 1.56), wall, 60)))
    full = np.full(z.shape, -1.0, np.float32)
    full[:h.shape[0]] = h
    return paint_view(full, z, tones(idx, 0.055), 0)

def end_view(h):
    rows = 2048 - TOP_H
    z = np.broadcast_to(((np.arange(rows) + 0.5) / PF)[:, None], (rows, 1024)).astype(np.float32)
    full = np.full(z.shape, -1.0, np.float32)
    full[:h.shape[0]] = h
    return paint_view(full, z, np.zeros_like(z), 0)

def top_view(h):
    y = np.broadcast_to(((np.arange(TOP_H) + 0.5) / PX - 1.84)[:, None], h.shape)
    x = np.broadcast_to(GX[None], h.shape)
    row = np.floor((x - SLOPE_X0) / tx / ((slope_len - 0.03) / 5))
    col = np.where(y < 0.19, np.floor((y + 1.29) / 0.29), 5 + np.floor((y - 0.22) / 0.2675))
    tile = (x > SLOPE_X0) & (np.abs(y) < 1.3) & (h > 1.3)
    idx = np.where(tile, 1 + row * 9 + col, 0).astype(int) % 97
    return paint_view(h, np.where(h > 0, h, 2.0).astype(np.float32), tones(idx, 0.05) * tile, 1)

def seeded(job):
    make, h, seed = job
    RNG.gen = np.random.default_rng(seed)
    return make(h)

with ThreadPoolExecutor(4) as pool:
    vl, vr, vt, vf, vb = pool.map(seeded, ((side_view, left, 11), (side_view, right, 12), (top_view, above, 13),
                                           (end_view, front, 14), (end_view, rear, 15)))
# a few pale runs where water has dried on the rear half of the left side
run_rnd = random.Random(88)
for _ in range(7):
    c, r0 = (run_rnd.uniform(-2.5, -0.9) + 3.4) * PX, int(run_rnd.uniform(1.38, 1.49) * PX)
    r1, w, k = r0 - int(run_rnd.uniform(0.10, 0.34) * PX), run_rnd.uniform(0.7, 1.4), run_rnd.uniform(0.25, 0.5)
    for r in range(r0, r1, -1):
        c += run_rnd.gauss(0.0, 0.30)
        q = np.arange(int(c) - 5, int(c) + 6)
        t = np.exp(-((q - c) / w) ** 2) * k * run_rnd.uniform(0.6, 1.0) * min(1.0, (r - r1) / 25)
        vl[0][r, q] = mix(vl[0][r, q], (0.66, 0.66, 0.58), t.astype(np.float32))
IMG_SIDE = surface_images("paint_side", *[np.concatenate(p, 0) for p in zip(vl, vr)])
IMG_TOP = surface_images("paint_top", *[np.concatenate((t, np.concatenate(p, 1)), 0) for t, *p in zip(vt, vf, vb)])

def paint_pair(name, tint=None):
    return image_mat(name + "_side", IMG_SIDE, tint), image_mat(name + "_top", IMG_TOP, tint)

PAINTS = {M_PAINT.name: paint_pair("paint_olive_dirty"), M_PAINT_D.name: paint_pair("paint_dark_dirty", (0.84, 0.86, 0.84)),
          M_PAINT_W.name: paint_pair("paint_worn_dirty", (1.0, 0.98, 0.95)), M_CANVAS.name: paint_pair("stowage_dirty", (0.78, 0.80, 0.80))}

def project_paint(ob):
    """World-space box projection into the two paint atlases."""
    me = ob.data
    if not any(m and m.name in PAINTS for m in me.materials):
        return
    np_, nl = len(me.polygons), len(me.loops)
    mw = np.array(ob.matrix_world, np.float64)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    nrm = np.empty(np_ * 3, np.float32); me.polygons.foreach_get("normal", nrm)
    nrm = nrm.reshape(-1, 3) @ mw[:3, :3].T
    vi = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", vi)
    lt = np.empty(np_, np.int32); me.polygons.foreach_get("loop_total", lt)
    mi = np.empty(np_, np.int32); me.polygons.foreach_get("material_index", mi)
    a = np.abs(nrm)
    axis = np.where(a[:, 1] >= np.maximum(a[:, 0], a[:, 2]), 0, np.where(a[:, 2] >= a[:, 0], 2, 3))
    kind = np.where(axis == 0, np.where(nrm[:, 1] > 0, 0, 1), np.where(axis == 3, np.where(nrm[:, 0] > 0, 3, 4), 2))
    k = np.repeat(kind, lt)
    x, y, z = co[vi].T
    u = np.where(k < 3, (x + 3.4) * PX, (y + 1.84) * PF + np.where(k == 4, 1024, 0))
    v = np.choose(k, [z * PX, z * PX + SIDE_H, (y + 1.84) * PX, z * PF + TOP_H, z * PF + TOP_H])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", (np.stack([u, v], -1) / 2048).astype(np.float32).ravel())
    old, new, where = list(me.materials), [], {}
    for i, m in enumerate(old):
        pair = PAINTS.get(m.name, (m, m))
        for t in (0, 1):
            if pair[t] not in new:
                new.append(pair[t])
            where[i, t] = new.index(pair[t])
    me.materials.clear()
    for m in new:
        me.materials.append(m)
    lut = np.array([[where[i, 0], where[i, 1]] for i in range(len(old))], np.int32)
    me.polygons.foreach_set("material_index", lut[mi, (kind > 1).astype(int)])
    me.update()

for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and not ob.name.startswith(RUNNING):
        project_paint(ob)

# ---------------- track image: 22 links long, three bands: pad faces, mud between the pads, link edges ----------------
TW, TH, TB = 2048, 1024, 341
def track_images():
    sh = (TH, TW)
    big, mid, fine, grain = fractal(sh, 150, 3), fractal(sh, 34, 4), fractal(sh, 9, 3), noise(sh, 2.0)
    link = np.floor(np.arange(TW) / TW * 22).astype(int)
    amount = np.broadcast_to(RNG.gen.uniform(-1, 1, 22)[link][None], sh)
    lump = 0.6 * mid + 0.35 * fine + 0.35 * big + 0.12 * grain
    mud = np.empty((*sh, 3), np.float32)
    mud[:] = MUD
    mud = mix(mud, MUD_DARK, 0.75 * step01(-lump, 0.05, 1.0))
    mud = mix(mud, MUD_DRY, 0.55 * step01(lump + 0.3 * big, 0.2, 1.2))
    mud *= (1 + 0.06 * grain)[..., None]
    # distance to the edge of the pads, in metres
    s = (np.arange(TW) / TW * 22 % 1.0 - 0.5) * TRACK_PITCH
    y = (np.arange(TH) % TB / TB - 0.5) * TRACK_W
    d = np.minimum(0.35 * TRACK_PITCH - np.abs(s)[None], 0.104 - np.abs(np.abs(y) - 0.116)[:, None])
    band = np.minimum(np.arange(TH) // TB, 2)[:, None]
    pad = step01(d - 0.011 - 0.017 * lump - 0.007 * amount, -0.0015, 0.0025)
    steel = step01(-lump - 0.22 * amount, 0.22, 0.42)
    bare = np.where(band == 0, pad, np.where(band == 1, 0.0, steel)).astype(np.float32)
    dark = np.where((band == 0)[..., None], np.float32((0.150, 0.145, 0.138)), np.float32((0.215, 0.200, 0.180)))
    dark = dark * (1 + 0.12 * fine + 0.10 * grain)[..., None]
    dark = mix(dark, MUD, np.clip(0.17 + 0.14 * mid + 0.08 * fine, 0.03, 0.6))
    col = mud * (1 - bare[..., None]) + dark * bare[..., None]
    rough = 0.95 - bare * np.where(band == 0, 0.10, 0.35)
    return surface_images("track", col, rough.astype(np.float32), (1 - bare) * (2.2 + 1.6 * mid + 0.9 * fine) + 0.12 * grain)

M_TRACK = image_mat("track_muddy", track_images())
for ob in (track_L, track_R):
    ob.data.materials.clear()
    ob.data.materials.append(M_TRACK)
    ob.data.polygons.foreach_set("material_index", np.zeros(len(ob.data.polygons), np.int32))

# ---------------- wheel image: road wheel on the left half, sprocket and idler on the right half ----------------
WS = 1024 / 0.86
def wheel_images():
    sh = (1024, 1024)
    c = (np.arange(1024) + 0.5 - 512) / WS
    r = np.hypot(c[None], c[:, None]).astype(np.float32)
    out = []
    for kind in (0, 1):
        big, mid, fine, grain = fractal(sh, 260, 3), fractal(sh, 70, 4), fractal(sh, 16, 3), noise(sh, 2.4)
        lump = 0.5 * mid + 0.4 * fine + 0.35 * big + 0.1 * grain
        col = np.empty((*sh, 3), np.float32)
        col[:] = (0.385, 0.360, 0.235) if kind == 0 else (0.250, 0.235, 0.205)
        col *= (1 + 0.07 * big + 0.05 * fine + 0.03 * grain)[..., None]
        col = mix(col, DUST, np.clip(0.42 + 0.18 * mid + 0.14 * big, 0, 0.8))
        # mud gathers in the dish next to the rim and around the hub
        ring = np.exp(-((r - 0.222) / 0.030) ** 2) + 0.7 * np.exp(-((r - 0.132) / 0.018) ** 2)
        t = 0.85 - 0.95 * ring if kind == 0 else 0.10 + 0 * ring
        cake = step01(lump, t - 0.15, t + 0.25)
        rough = 0.74 + 0.04 * fine
        if kind == 0:
            tyre = step01(r, 0.2625, 0.2645)
            rubber = np.float32((0.155, 0.150, 0.142)) * (1 + 0.08 * fine + 0.06 * grain)[..., None]
            rubber = mix(rubber, MUD, np.clip(0.20 + 0.18 * mid + 0.10 * big, 0.03, 0.6))
            col = col * (1 - tyre[..., None]) + rubber * tyre[..., None]
            rough = rough + tyre * 0.14
            cake = np.maximum(cake, step01(lump + 6 * (r - 0.295), 0.75, 1.0) * tyre)
        col = mix(col, np.asarray(MUD) * (1 + 0.16 * fine + 0.10 * mid)[..., None], 0.85 * cake)
        out.append((col, rough + (0.95 - rough) * cake, 0.12 * grain + 0.3 * fine + 1.6 * cake * (1 + 0.6 * fine)))
    return surface_images("wheel", *[np.concatenate(p, 1) for p in zip(*out)])

M_WHEEL = image_mat("wheel_dusty", wheel_images())
turn_rnd = random.Random(64)
for ob in list(bpy.data.objects):
    if ob.type != 'MESH' or not ob.name.startswith(("wheel_", "sprocket_", "idler_")):
        continue
    me = ob.data
    if not ob.name.endswith("_bolts"):
        turn = turn_rnd.uniform(0, 2 * PI)
    half = 0 if ob.name.startswith("wheel_") else 1
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi)
    a = np.arctan2(co[:, 2], co[:, 0]) + turn
    r = np.hypot(co[:, 0], co[:, 2])
    if half == 0:      # spread the tread of the tyre outwards
        r = r + np.where(r > 0.301, 0.20 - np.abs(co[:, 1]), 0) * 0.9
    u, v = 0.5 + r * np.cos(a) / 0.86, 0.5 + r * np.sin(a) / 0.86
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.stack([(u + half) / 2, v], -1)[vi].astype(np.float32).ravel())
    me.materials.clear()
    me.materials.append(M_WHEEL)
    me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))

# ---------------- export ----------------
bpy.ops.export_scene.gltf(filepath="vehicle.glb", export_format='GLB', export_apply=True,
                          export_image_format='JPEG', export_image_quality=90)
print("BUILD DONE objects:", len(bpy.data.objects))

```