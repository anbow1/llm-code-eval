```python
import bpy, bmesh, math, random
from mathutils import Matrix, Vector

random.seed(42)

# ---------- scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
COLL = bpy.context.scene.collection


def material(name, color, metallic=0.0, rough=0.6, emit=None, emit_strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    return m


M_PAINT = material("paint_olive", (0.095, 0.115, 0.043), 0.0, 0.72)
M_PAINT_L = material("paint_worn", (0.155, 0.175, 0.075), 0.0, 0.65)
M_MUD = material("mud", (0.105, 0.074, 0.045), 0.0, 0.95)
M_TAN = material("paint_interior", (0.40, 0.31, 0.18), 0.0, 0.8)
M_DUST = material("dust", (0.17, 0.155, 0.10), 0.0, 0.95)
M_RUBBER = material("rubber", (0.022, 0.022, 0.024), 0.0, 0.9)
M_STEEL = material("steel", (0.42, 0.42, 0.43), 0.9, 0.38)
M_DARK = material("dark_steel", (0.07, 0.07, 0.075), 0.6, 0.5)
M_GLASS = material("glass", (0.15, 0.24, 0.30), 0.2, 0.06)
M_ORANGE = material("lens_orange", (1.0, 0.30, 0.02), 0.0, 0.2, (1.0, 0.25, 0.02), 1.5)
M_LIGHT = material("lens_white", (0.9, 0.9, 0.82), 0.0, 0.15, (0.9, 0.85, 0.7), 0.6)
M_BLACK = material("black", (0.012, 0.012, 0.012), 0.0, 0.85)


# ---------- helpers ----------
def add_box(bm, center, size, rot=None, bevel=0.0, mat=0, seg=2):
    res = bmesh.ops.create_cube(bm, size=1.0)
    verts = res["verts"]
    M = Matrix.Translation(center) @ (rot if rot is not None else Matrix.Identity(4)) @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    bmesh.ops.transform(bm, matrix=M, verts=verts)
    if bevel > 0.0:
        edges = list({e for v in verts for e in v.link_edges})
        out = bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=seg, affect='EDGES', profile=0.5, clamp_overlap=True)
        faces = set(out["faces"])
    else:
        faces = {f for v in verts for f in v.link_faces}
    for f in faces:
        f.material_index = mat
        f.smooth = False


def add_cyl(bm, center, r, depth, axis='Y', segs=24, r2=None, mat=0, smooth=True, rot=None):
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=(r if r2 is None else r2), depth=depth)
    verts = res["verts"]
    if axis == 'Y':
        R = Matrix.Rotation(-math.pi / 2, 4, 'X')
        adir = Vector((0, 1, 0))
    elif axis == 'X':
        R = Matrix.Rotation(math.pi / 2, 4, 'Y')
        adir = Vector((1, 0, 0))
    else:
        R = Matrix.Identity(4)
        adir = Vector((0, 0, 1))
    if rot is not None:
        R = rot @ R
        adir = (rot.to_3x3() @ adir).normalized()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ R, verts=verts)
    fs = {f for v in verts for f in v.link_faces}
    for f in fs:
        f.material_index = mat
        f.smooth = smooth and abs(f.normal.dot(adir)) < 0.9


def add_prism_y(bm, pts_xz, y0, y1, mat=0, bevel=0.0):
    """Extrude a closed XZ polygon along Y."""
    n = len(pts_xz)
    a = [bm.verts.new((x, y0, z)) for x, z in pts_xz]
    b = [bm.verts.new((x, y1, z)) for x, z in pts_xz]
    faces = []
    faces.append(bm.faces.new(list(reversed(a))))
    faces.append(bm.faces.new(b))
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new((a[i], a[j], b[j], b[i])))
    for f in faces:
        f.material_index = mat
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    if bevel > 0.0:
        edges = list({e for f in faces for e in f.edges})
        out = bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=1, affect='EDGES', profile=0.5, clamp_overlap=True)
        for f in out["faces"]:
            f.material_index = mat
            f.smooth = False


def add_band_y(bm, pts, half, y0, y1, mat=0):
    """Thin closed band following a CCW polygon in XZ, extruded along Y."""
    n = len(pts)
    nrms = []
    for i in range(n):
        x0, z0 = pts[(i - 1) % n]
        x1, z1 = pts[i]
        x2, z2 = pts[(i + 1) % n]
        e1 = (x1 - x0, z1 - z0)
        e2 = (x2 - x1, z2 - z1)
        n1 = (e1[1], -e1[0])
        n2 = (e2[1], -e2[0])
        l1 = math.hypot(*n1) or 1.0
        l2 = math.hypot(*n2) or 1.0
        nx = n1[0] / l1 + n2[0] / l2
        nz = n1[1] / l1 + n2[1] / l2
        ln = math.hypot(nx, nz)
        if ln < 1e-9:
            nx, nz, ln = n1[0] / l1, n1[1] / l1, 1.0
        nrms.append((nx / ln, nz / ln))
    R = []
    for (x, z), (nx, nz) in zip(pts, nrms):
        R.append([bm.verts.new((x - nx * half, y0, z - nz * half)), bm.verts.new((x + nx * half, y0, z + nz * half)),
                  bm.verts.new((x + nx * half, y1, z + nz * half)), bm.verts.new((x - nx * half, y1, z - nz * half))])
    faces = []
    for i in range(n):
        a = R[i]
        b = R[(i + 1) % n]
        for k in range(4):
            faces.append(bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k])))
    for f in faces:
        f.material_index = mat
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)


def add_loft(bm, rings, mat=0, smooth=False, bevel=0.0):
    """Loft between rings of points (same count), with caps."""
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    faces = []
    for r in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new((vr[r][i], vr[r][j], vr[r + 1][j], vr[r + 1][i])))
    faces.append(bm.faces.new(list(reversed(vr[0]))))
    faces.append(bm.faces.new(vr[-1]))
    for f in faces:
        f.material_index = mat
        f.smooth = smooth
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    if bevel > 0.0:
        edges = list({e for f in faces for e in f.edges})
        out = bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=1, affect='EDGES', profile=0.5, clamp_overlap=True)
        for f in out["faces"]:
            f.material_index = mat
            f.smooth = False


def finish(name, bm, mats, parent=None, loc=(0, 0, 0)):
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    COLL.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def add_bolt(name, pos, normal, parent, r=0.021, h=0.022, mat=None, segs=6):
    """Small hex bolt at pos, sticking out along normal."""
    mat = mat or M_DARK
    n = Vector(normal).normalized()
    bm = bmesh.new()
    if abs(n.y) > 0.9:
        add_cyl(bm, (0, 0, 0), r, h, axis='Y', segs=segs, smooth=False)
    else:
        rot = Matrix.Rotation(math.atan2(n.x, n.z), 4, 'Y')
        add_cyl(bm, (0, 0, 0), r, h, axis='Z', segs=segs, smooth=False, rot=rot)
    return finish(name, bm, mat, parent=parent, loc=pos)


# ---------- key dimensions ----------
WHEEL_Z = 0.38
WHEEL_R = 0.305
TRACK_Y = 1.44
TRACK_W = 0.53
WHEEL_X = [1.48, 0.80, 0.12, -0.56, -1.24, -1.92]
SPROCKET_X, SPROCKET_Z, SPROCKET_R = 2.20, 0.78, 0.35
IDLER_X, IDLER_Z, IDLER_R = -2.55, 0.77, 0.31
TRACK_BOTTOM = 0.056
TURRET_ORIGIN = Vector((0.45, -0.12, 2.03))
GUN_ORIGIN_WORLD = Vector((1.40, 0.22, 2.32))
GUN_X_END = 4.05
GUN_LEN = GUN_X_END - GUN_ORIGIN_WORLD.x

# ---------- hull ----------
bm = bmesh.new()
# lower tub with rounded nose
lower = [(-3.275, 0.46), (2.95, 0.46), (3.16, 0.56), (3.275, 0.74), (3.275, 0.88), (3.20, 1.04), (3.02, 1.12), (-3.20, 1.12)]
add_prism_y(bm, lower, -1.08, 1.08, mat=0, bevel=0.04)
# upper hull with sloped front plate
upper = [(3.14, 1.04), (1.82, 2.03), (-3.20, 2.03), (-3.24, 1.04)]
add_prism_y(bm, upper, -1.64, 1.64, mat=0, bevel=0.06)
# rounded front mudguards over the sprockets (both sides)
for s in (1.0, -1.0):
    arc = []
    for i in range(11):
        a = math.radians(8 + 92 * i / 10)
        arc.append((SPROCKET_X + 0.75 * math.cos(a), SPROCKET_Z + 0.75 * math.sin(a)))
    for i in range(11):
        a = math.radians(100 - 92 * i / 10)
        arc.append((SPROCKET_X + 0.64 * math.cos(a), SPROCKET_Z + 0.64 * math.sin(a)))
    y0, y1 = (1.16, 1.79) if s > 0 else (-1.79, -1.16)
    add_prism_y(bm, arc, y0, y1, mat=0)
hull = finish("hull", bm, M_PAINT)

# ramp
bm = bmesh.new()
add_prism_y(bm, [(0.0, 0.0), (0.10, 0.0), (0.34, 1.53), (0.24, 1.53)], -1.02, 1.02, mat=0, bevel=0.03)
ramp = finish("ramp", bm, M_PAINT, parent=hull, loc=(-3.275, 0.0, 0.50))

# side skirts (upper side armour slabs)
skirts = {}
for side, s in (("L", 1.0), ("R", -1.0)):
    bm = bmesh.new()
    add_box(bm, (0, 0, 0), (5.42, 0.125, 1.25), bevel=0.035)
    ob = finish("skirt_" + side, bm, M_PAINT, parent=hull, loc=(-0.40, s * 1.7385, 1.355))
    skirts[side] = ob

# headlights
for side, s in (("L", 1.0), ("R", -1.0)):
    bm = bmesh.new()
    add_box(bm, (0, 0, 0), (0.32, 0.36, 0.38), bevel=0.035)
    add_box(bm, (-0.03, 0, -0.26), (0.26, 0.30, 0.26), bevel=0.02)   # mounting pedestal
    add_cyl(bm, (0.155, -0.045 * s, -0.03), 0.100, 0.04, axis='X', segs=20, mat=1)  # bezel
    add_cyl(bm, (0.18, -0.045 * s, -0.03), 0.082, 0.025, axis='X', segs=20, mat=2)  # clear lens
    add_cyl(bm, (0.155, 0.095 * s, 0.085), 0.068, 0.04, axis='X', segs=20, mat=1)   # bezel
    add_cyl(bm, (0.18, 0.095 * s, 0.085), 0.055, 0.025, axis='X', segs=20, mat=3)   # orange lens
    add_box(bm, (0.18, 0, 0.175), (0.06, 0.38, 0.035), bevel=0.008, mat=1)          # brow
    finish("headlight_" + side, bm, [M_PAINT, M_BLACK, M_LIGHT, M_ORANGE], parent=hull, loc=(2.96, s * 1.30, 1.52))

# driver hatch
bm = bmesh.new()
add_cyl(bm, (0, 0, 0.0), 0.27, 0.09, axis='Z', segs=28)
add_box(bm, (0.10, 0.0, 0.055), (0.16, 0.035, 0.03), bevel=0.008, mat=1)   # handle
add_box(bm, (-0.25, 0.10, 0.02), (0.10, 0.07, 0.06), bevel=0.01, mat=1)    # hinge
finish("driver_hatch", bm, [M_PAINT, M_DARK], parent=hull, loc=(1.55, 0.95, 2.05))

# ---------- hull details ----------
# glacis frame
GL_P0 = Vector((3.14, 0.0, 1.04))
GL_T = Vector((-1.32, 0.0, 0.99)).normalized()
GL_N = Vector((0.60, 0.0, 0.80)).normalized()
R_GL = Matrix.Rotation(math.atan2(GL_N.x, GL_N.z), 4, 'Y')

bm = bmesh.new()
add_box(bm, GL_P0 + GL_T * 0.80 + GL_N * 0.012, (1.56, 2.48, 0.024), rot=R_GL, bevel=0.008)
finish("glacis_plate", bm, M_PAINT, parent=hull)
bm = bmesh.new()
add_box(bm, GL_P0 + GL_T * 0.78 + GL_N * 0.045, (1.50, 0.10, 0.07), rot=R_GL, bevel=0.015)
add_box(bm, GL_P0 - GL_T * 0.03 + GL_N * 0.03, (0.16, 2.50, 0.10), rot=R_GL, bevel=0.02)
finish("glacis_spine", bm, M_PAINT, parent=hull)

# two blocks of rectangular armour tiles with four bolts each
TILE_L, TILE_W, TILE_T = 0.34, 0.36, 0.036
row_s = [0.25, 0.62, 0.99, 1.36]
cols = [0.24, 0.62, 1.00, -0.24, -0.62, -1.00]
for ri, sdist in enumerate(row_s):
    for ci, yy in enumerate(cols):
        c = GL_P0 + GL_T * sdist + GL_N * (0.024 + TILE_T / 2) + Vector((0.0, yy, 0.0))
        bm = bmesh.new()
        add_box(bm, (0, 0, 0), (TILE_L, TILE_W, TILE_T), rot=R_GL, bevel=0.012, seg=1)
        finish("tile_%d_%d" % (ri, ci), bm, M_PAINT, parent=hull, loc=c)
        for k, (lx, ly) in enumerate(((TILE_L / 2 - 0.06, TILE_W / 2 - 0.06), (TILE_L / 2 - 0.06, -TILE_W / 2 + 0.06),
                                      (-TILE_L / 2 + 0.06, TILE_W / 2 - 0.06), (-TILE_L / 2 + 0.06, -TILE_W / 2 + 0.06))):
            bp = c + R_GL @ Vector((lx, ly, TILE_T / 2 + 0.010))
            add_bolt("bolt_g%d%d_%d" % (ri, ci, k), bp, GL_N, hull, r=0.020, h=0.020)

# driver hatch rim bolts and vision blocks
for k in range(6):
    a = 2 * math.pi * k / 6
    add_bolt("bolt_dh_%d" % k, (1.55 + 0.245 * math.cos(a), 0.95 + 0.245 * math.sin(a), 2.098), (0, 0, 1), hull, r=0.018, h=0.018)
for k, yy in enumerate((0.80, 0.95, 1.10)):
    bm = bmesh.new()
    add_box(bm, (0, 0, 0), (0.14, 0.10, 0.08), bevel=0.012)
    add_box(bm, (0.06, 0, 0.015), (0.035, 0.07, 0.045), mat=1)
    finish("periscope_driver_%d" % k, bm, [M_DARK, M_GLASS], parent=hull, loc=(1.72, yy, 2.075))

# front tow shackles on the nose
for side, s in (("L", 1.0), ("R", -1.0)):
    bm = bmesh.new()
    add_box(bm, (-0.045, 0, 0.07), (0.09, 0.24, 0.28), bevel=0.02)       # mount plate
    cy, cz, Rr = 0.0, -0.10, 0.085
    for k in range(12):
        a0 = 2 * math.pi * k / 12
        a1 = 2 * math.pi * (k + 1) / 12
        p0 = Vector((0.02, cy + Rr * math.sin(a0), cz + Rr * math.cos(a0)))
        p1 = Vector((0.02, cy + Rr * math.sin(a1), cz + Rr * math.cos(a1)))
        pm = (p0 + p1) / 2
        tang = (p1 - p0).normalized()
        rot = tang.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        add_cyl(bm, pm, 0.024, (p1 - p0).length + 0.012, axis='Z', segs=8, mat=1, rot=rot)
    add_box(bm, (0.055, cy, cz - Rr + 0.02), (0.06, 0.10, 0.07), bevel=0.015, mat=1)  # pin
    finish("shackle_" + side, bm, [M_DARK, M_STEEL], parent=hull, loc=(3.225, s * 0.62, 0.80))

# skirt ribs, bolts and hanging handles
rib_x = [-2.10, -1.20, -0.30, 0.60, 1.50]
handle_x = [1.85, 1.05, 0.25, -0.55, -1.35, -2.15]
for side, s in (("L", 1.0), ("R", -1.0)):
    sk = skirts[side]
    bm = bmesh.new()
    for rx in rib_x:
        add_box(bm, (rx, s * 0.072, 0.0), (0.028, 0.035, 1.16), bevel=0.008)
    finish("skirt_ribs_" + side, bm, M_PAINT, parent=sk)
    for k, bx in enumerate((-2.45, -1.70, -0.95, -0.20, 0.55, 1.30, 2.05)):
        for row, bz in enumerate((0.54, -0.54)):
            add_bolt("bolt_sk%s_%d_%d" % (side, k, row), (bx, s * 0.070, bz), (0, s, 0), sk, r=0.021, h=0.024)
    for k, hx in enumerate(handle_x):
        bm = bmesh.new()
        for dx in (-0.075, 0.075):
            add_box(bm, (dx, 0, -0.61), (0.028, 0.036, 0.13), bevel=0.008)
        add_box(bm, (0, 0, -0.685), (0.178, 0.036, 0.032), bevel=0.008)
        finish("handle_%s%d" % (side, k), bm, M_DARK, parent=sk, loc=(hx, s * 0.085, 0.0))
    # bolted side plates between the ribs, some worn, plus a muddy bottom strip
    panels = [(-2.40, 0.56, 0), (-1.65, 0.80, 1), (-0.75, 0.80, 0), (0.15, 0.80, 0), (1.05, 0.80, 1), (1.90, 0.74, 0)]
    for k, (px, pw, worn) in enumerate(panels):
        bm = bmesh.new()
        add_box(bm, (0, 0, 0), (pw, 0.024, 1.10), bevel=0.012)
        finish("skirt_panel_%s%d" % (side, k), bm, M_PAINT_L if worn else M_PAINT, parent=sk, loc=(px, s * 0.066, 0.0))
    bm = bmesh.new()
    add_box(bm, (0, 0, 0), (5.40, 0.014, 0.12), bevel=0.005)
    finish("skirt_mud_" + side, bm, M_MUD, parent=sk, loc=(0.0, s * 0.078, -0.56))

# engine deck grilles on the right side of the roof
def grille(gname, cx, cy, sx, sy, nslats):
    bm = bmesh.new()
    add_box(bm, (0, 0, -0.012), (sx - 0.08, sy - 0.08, 0.045), mat=1)
    for dx in (-sx / 2 + 0.035, sx / 2 - 0.035):
        add_box(bm, (dx, 0, 0.025), (0.07, sy, 0.09), bevel=0.012)
    for dy in (-sy / 2 + 0.035, sy / 2 - 0.035):
        add_box(bm, (0, dy, 0.025), (sx - 0.14, 0.07, 0.09), bevel=0.012)
    finish(gname, bm, [M_PAINT, M_BLACK], parent=hull, loc=(cx, cy, 2.03))
    for i in range(nslats):
        yy = -sy / 2 + 0.10 + (sy - 0.20) * i / max(nslats - 1, 1)
        bm = bmesh.new()
        add_box(bm, (0, 0, 0), (sx - 0.14, 0.040, 0.032), rot=Matrix.Rotation(math.radians(-38), 4, 'X'))
        finish("%s_slat%d" % (gname, i), bm, M_DARK, parent=hull, loc=(cx, cy + yy, 2.062))


grille("grille_1", 0.95, -1.30, 0.60, 0.48, 7)
grille("grille_2", 0.25, -1.30, 0.60, 0.48, 7)
grille("grille_3", -0.45, -1.30, 0.60, 0.48, 7)
grille("grille_4", -1.60, -0.88, 1.10, 1.00, 9)

# roof plates, lifting eyes
bm = bmesh.new()
add_box(bm, (0, 0, 0), (0.90, 0.85, 0.035), bevel=0.015)
finish("roof_plate_1", bm, M_PAINT, parent=hull, loc=(-1.35, 0.90, 2.045))
bm = bmesh.new()
add_box(bm, (0, 0, 0), (0.60, 1.05, 0.035), bevel=0.015)
finish("roof_plate_2", bm, M_PAINT, parent=hull, loc=(-2.40, 0.35, 2.045))
for side, s in (("L", 1.0), ("R", -1.0)):
    for j, ex in enumerate((1.30, -2.75)):
        bm = bmesh.new()
        add_box(bm, (-0.06, 0, 0.03), (0.03, 0.03, 0.08))
        add_box(bm, (0.06, 0, 0.03), (0.03, 0.03, 0.08))
        add_box(bm, (0, 0, 0.065), (0.15, 0.03, 0.03))
        finish("lift_eye_%s%d" % (side, j), bm, M_DARK, parent=hull, loc=(ex, s * 1.52, 2.03))

# rear ramp door, hinges, frame, bolts and tail lights (ramp-local coordinates)
RAMP_TILT = math.atan2(0.24, 1.53)
R_DR = Matrix.Rotation(RAMP_TILT, 4, 'Y')
RAMP_N = Vector((-0.988, 0.0, 0.155)).normalized()
door_c = Vector((0.094, 0.0, 0.762))
bm = bmesh.new()
add_box(bm, (0, 0, 0), (0.045, 1.14, 1.24), rot=R_DR, bevel=0.02)
add_box(bm, (-0.028, 0.0, 0.50), (0.07, 0.09, 0.22), rot=R_DR, mat=1)    # hinge 1
add_box(bm, (-0.028, 0.0, -0.50), (0.07, 0.09, 0.22), rot=R_DR, mat=1)   # hinge 2
add_box(bm, (-0.05, 0.42, 0.55), (0.05, 0.26, 0.035), rot=R_DR, mat=1)   # grab handle
add_box(bm, (-0.032, 0.0, 0.30), (0.025, 0.42, 0.18), rot=R_DR, mat=2)   # vision block frame
add_box(bm, (-0.048, 0.0, 0.30), (0.012, 0.32, 0.09), rot=R_DR, mat=3)   # vision glass
finish("ramp_door", bm, [M_PAINT, M_DARK, M_BLACK, M_GLASS], parent=ramp, loc=door_c)
bm = bmesh.new()
for sy in (-0.60, 0.60):
    add_box(bm, (0, sy, 0.0), (0.045, 0.06, 1.34), rot=R_DR, bevel=0.012)
for sz in (-0.64, 0.64):
    add_box(bm, (0, 0, sz), (0.045, 1.26, 0.06), rot=R_DR, bevel=0.012)
finish("ramp_door_frame", bm, M_PAINT, parent=ramp, loc=door_c + Vector((-0.012, 0, 0)))
for k, (ly, lz) in enumerate(((-0.48, 0.55), (0.48, 0.55), (-0.48, -0.55), (0.48, -0.55))):
    bp = door_c + R_DR @ Vector((0.026, ly, lz))
    add_bolt("bolt_ramp_%d" % k, bp, RAMP_N, ramp, r=0.022, h=0.024)
for side, s in (("L", 1.0), ("R", -1.0)):
    bm = bmesh.new()
    add_box(bm, (0, 0, 0), (0.035, 0.13, 0.09), mat=0)
    add_box(bm, (-0.02, 0, 0), (0.015, 0.095, 0.06), mat=1)
    p = Vector((0.24 * 1.22 / 1.53, s * 0.88, 1.22)) + RAMP_N * 0.02
    finish("tail_light_" + side, bm, [M_DARK, M_ORANGE], parent=ramp, loc=p)

# ---------- wheels, sprockets, idlers, tracks ----------
def road_wheel(name, side, s, idx, x):
    bm = bmesh.new()
    for oy in (-0.082, 0.082):
        add_cyl(bm, (0, oy, 0), WHEEL_R, 0.105, axis='Y', segs=32, mat=0)         # rubber rim
        add_cyl(bm, (0, oy, 0), WHEEL_R - 0.06, 0.112, axis='Y', segs=32, mat=1)   # steel disc
    add_cyl(bm, (0, 0, 0), 0.15, 0.25, axis='Y', segs=20, mat=1)                   # centre drum
    for oy in (-0.15, 0.15):
        add_cyl(bm, (0, oy, 0), 0.115, 0.07, axis='Y', segs=20, mat=2)             # hubs
    for oy in (-0.19, 0.19):
        add_cyl(bm, (0, oy, 0), 0.065, 0.035, axis='Y', segs=16, mat=3)            # hub caps
    finish(name, bm, [M_RUBBER, M_PAINT, M_DARK, M_STEEL], parent=hull, loc=(x, s * TRACK_Y, WHEEL_Z))


for side, s in (("L", 1.0), ("R", -1.0)):
    for i, x in enumerate(WHEEL_X, start=1):
        road_wheel("wheel_%s%d" % (side, i), side, s, i, x)


def sprocket(name, side, s):
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0), 0.275, 0.30, axis='Y', segs=28)            # body
    for k in range(12):                                              # teeth
        a = 2 * math.pi * k / 12
        R = Matrix.Rotation(-a, 4, 'Y')
        pos = (math.cos(a) * 0.31, 0.0, math.sin(a) * 0.31)
        add_box(bm, pos, (0.10, 0.25, 0.075), rot=R)
    add_cyl(bm, (0, 0, 0), 0.165, 0.36, axis='Y', segs=20, mat=1)
    for oy in (-0.19, 0.19):
        add_cyl(bm, (0, oy, 0), 0.09, 0.04, axis='Y', segs=16, mat=1)
    finish(name, bm, [M_DARK, M_PAINT], parent=hull, loc=(SPROCKET_X, s * TRACK_Y, SPROCKET_Z))


def idler(name, side, s):
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0), IDLER_R, 0.24, axis='Y', segs=28)          # rubber rim
    for oy in (-0.13, 0.13):
        add_cyl(bm, (0, oy, 0), IDLER_R - 0.06, 0.05, axis='Y', segs=28, mat=1)
    add_cyl(bm, (0, 0, 0), 0.17, 0.34, axis='Y', segs=20, mat=1)
    finish(name, bm, [M_RUBBER, M_PAINT], parent=hull, loc=(IDLER_X, s * TRACK_Y, IDLER_Z))


for side, s in (("L", 1.0), ("R", -1.0)):
    sprocket("sprocket_" + side, side, s)
    idler("idler_" + side, side, s)


# tracks: convex loop around sprocket and idler, bottom run on the ground
def convex_hull(points):
    pts = sorted(set((round(x, 5), round(z, 5)) for x, z in points))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def track_loop():
    pts = []
    rs = SPROCKET_R + 0.02
    ri = IDLER_R + 0.02
    for i in range(48):
        a = 2 * math.pi * i / 48
        pts.append((SPROCKET_X + rs * math.cos(a), SPROCKET_Z + rs * math.sin(a)))
        pts.append((IDLER_X + ri * math.cos(a), IDLER_Z + ri * math.sin(a)))
    for i in range(17):
        pts.append((IDLER_X + (SPROCKET_X - IDLER_X) * i / 16, TRACK_BOTTOM))
    return convex_hull(pts)


TRACK_PATH = track_loop()


def track(name, side, s):
    bm = bmesh.new()
    add_band_y(bm, TRACK_PATH, 0.030, -TRACK_W / 2, TRACK_W / 2, mat=0)
    pts = TRACK_PATH
    n = len(pts)
    seglens = []
    for i in range(n):
        x0, z0 = pts[i]
        x1, z1 = pts[(i + 1) % n]
        seglens.append(math.hypot(x1 - x0, z1 - z0))
    total = sum(seglens)
    count = int(round(total / 0.155))
    step = total / count

    def at(d):
        d = d % total
        for i in range(n):
            if d <= seglens[i] or i == n - 1:
                x0, z0 = pts[i]
                x1, z1 = pts[(i + 1) % n]
                t = min(d / max(seglens[i], 1e-6), 1.0)
                ang = math.atan2(z1 - z0, x1 - x0)
                return x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, ang
            d -= seglens[i]

    for k in range(count):
        x, z, ang = at((k + 0.5) * step)
        tx, tz = math.cos(ang), math.sin(ang)
        nrm = Vector((tz, 0.0, -tx))
        R = Matrix.Rotation(-ang, 4, 'Y')
        c = Vector((x, 0, z))
        add_box(bm, c, (step * 0.86, TRACK_W - 0.012, 0.058), rot=R, mat=0)        # steel link
        add_box(bm, c + nrm * 0.037, (step * 0.80, TRACK_W - 0.09, 0.028), rot=R, mat=1)  # mud-caked pad
        add_box(bm, c - nrm * 0.042, (step * 0.34, 0.048, 0.060), rot=R, mat=0)    # guide horn
    finish(name, bm, [M_DARK, M_MUD], parent=hull, loc=(0, s * TRACK_Y, 0.0))


for side, s in (("L", 1.0), ("R", -1.0)):
    track("track_" + side, side, s)

# ---------- turret ----------
bm = bmesh.new()
base = [(-1.06, -0.78), (-0.92, -0.86), (0.48, -0.86), (1.04, -0.54), (1.14, 0.40), (0.70, 0.84), (-0.90, 0.86), (-1.06, 0.78)]
top = [(-0.96, -0.62), (-0.84, -0.68), (0.36, -0.68), (0.78, -0.44), (0.86, 0.32), (0.54, 0.66), (-0.82, 0.68), (-0.96, 0.62)]
add_loft(bm, [[(x, y, 0.03) for x, y in base], [(x, y, 0.66) for x, y in top]], mat=0, bevel=0.045)
# turret ring collar
add_cyl(bm, (0, 0, 0.0), 0.84, 0.07, axis='Z', segs=32, mat=1)
# mantlet at the front left
add_box(bm, (1.00, 0.34, 0.30), (0.34, 0.48, 0.44), bevel=0.08, seg=3, mat=0)
turret = finish("turret", bm, [M_PAINT, M_DARK], loc=TURRET_ORIGIN)

# gun barrel (origin at trunnion, +X forward)
bm = bmesh.new()
add_cyl(bm, (0.28, 0, 0), 0.056, 0.56, axis='X', segs=20)                 # base sleeve
blen = GUN_LEN - 0.30 - 0.56
add_cyl(bm, (0.56 + blen / 2, 0, 0), 0.035, blen, axis='X', segs=16)      # slim barrel
add_cyl(bm, (GUN_LEN - 0.17, 0, 0), 0.065, 0.34, axis='X', segs=20, mat=0)  # muzzle brake
for bx in (GUN_LEN - 0.27, GUN_LEN - 0.10):
    add_cyl(bm, (bx, 0, 0), 0.056, 0.035, axis='X', segs=20, mat=1)
gun = finish("gun_barrel", bm, [M_DARK, M_STEEL], parent=turret, loc=GUN_ORIGIN_WORLD - TURRET_ORIGIN)

# launcher box on left rear side of turret
bm = bmesh.new()
add_box(bm, (0, 0, 0), (1.10, 0.40, 0.52), bevel=0.045, seg=2)
add_box(bm, (0.10, -0.25, 0.0), (0.70, 0.22, 0.28), bevel=0.02)            # mount bracket to turret
for oy in (-0.09, 0.09):                                                  # twin tube ends
    add_cyl(bm, (-0.53, oy, 0.0), 0.12, 0.08, axis='X', segs=20, mat=1)
    add_cyl(bm, (-0.575, oy, 0.0), 0.085, 0.02, axis='X', segs=20, mat=2)
finish("launcher", bm, [M_PAINT, M_DARK, M_BLACK], parent=turret, loc=(-0.45, 0.97, 0.36))

# commander sight and roof hatches
bm = bmesh.new()
add_box(bm, (-0.22, 0.10, 0.77), (0.46, 0.40, 0.28), bevel=0.025)
finish("commander_sight", bm, M_PAINT, parent=turret)
bm = bmesh.new()
add_box(bm, (0.0, 0.0, 0.0), (0.03, 0.24, 0.15))
finish("sight_glass", bm, M_GLASS, parent=turret, loc=(-0.22 + 0.235, 0.10, 0.80))
bm = bmesh.new()
add_cyl(bm, (0.32, 0.55, 0.69), 0.28, 0.07, axis='Z', segs=28)
finish("hatch_L", bm, M_PAINT, parent=turret)
bm = bmesh.new()
add_cyl(bm, (-0.52, -0.42, 0.69), 0.26, 0.07, axis='Z', segs=28)
finish("hatch_R", bm, M_PAINT, parent=turret)

# antenna
bm = bmesh.new()
add_cyl(bm, (0, 0, 0.50), 0.012, 1.00, axis='Z', segs=8)
finish("antenna", bm, M_DARK, parent=turret, loc=(-0.82, 0.42, 0.68))

# mud on the nose and the foot of the ramp
bm = bmesh.new()
add_box(bm, (0, 0, 0), (0.26, 2.02, 0.07), bevel=0.015)
finish("nose_mud", bm, M_MUD, parent=hull, loc=(3.10, 0.0, 0.495))
bm = bmesh.new()
add_box(bm, (0, 0, 0), (0.11, 2.00, 0.12), bevel=0.015)
finish("ramp_mud", bm, M_MUD, parent=ramp, loc=(0.05, 0.0, 0.06))

# ---------- turret details ----------
# open hatch lids tilted up from their hinges (tan inside faces)
for nm, hx, hy, r in (("L", 0.04, 0.55, 0.265), ("R", -0.78, -0.42, 0.245)):
    th = 0.38
    rot = Matrix.Rotation(-th, 4, 'Y')
    nrm = Vector((-math.sin(th), 0, math.cos(th)))
    c = Vector((hx + r * math.cos(th), hy, 0.685 + r * math.sin(th)))
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0), r, 0.032, axis='Z', segs=24, mat=0, rot=rot)
    add_box(bm, (0, 0, 0), (0.10, 0.16, 0.06), bevel=0.012, mat=1)
    finish("hatch_lid_" + nm, bm, [M_PAINT, M_TAN], parent=turret, loc=c)
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0), r * 0.86, 0.012, axis='Z', segs=24, rot=rot)
    finish("hatch_inner_" + nm, bm, M_TAN, parent=turret, loc=c - nrm * 0.02)

# gunner sight beside the commander sight
bm = bmesh.new()
add_box(bm, (0, 0, 0), (0.36, 0.34, 0.24), bevel=0.025)
finish("gunner_sight", bm, M_PAINT, parent=turret, loc=(0.36, 0.06, 0.73))
bm = bmesh.new()
add_box(bm, (0, 0, 0), (0.03, 0.22, 0.12))
finish("gunner_glass", bm, M_GLASS, parent=turret, loc=(0.36 + 0.185, 0.06, 0.76))

# cupola rings
for nm, cx, cy, r in (("cupola_L", 0.32, 0.55, 0.315), ("cupola_R", -0.52, -0.42, 0.295)):
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0), r, 0.06, axis='Z', segs=28)
    finish(nm, bm, M_PAINT, parent=turret, loc=(cx, cy, 0.672))

# smoke grenade launchers: two clusters of four tubes at the front corners
for side, sy, s in (("L", 0.60, 1.0), ("R", -0.48, -1.0)):
    d = Vector((0.82, 0.28 * s, 0.50)).normalized()
    rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    base = Vector((0.70, sy, 0.52))
    bm = bmesh.new()
    add_box(bm, base + d * 0.02, (0.10, 0.17, 0.17), rot=rot, bevel=0.02)
    finish("smoke_mount_" + side, bm, M_DARK, parent=turret)
    for i, oy in enumerate((-0.048, 0.048)):
        for j, oz in enumerate((-0.048, 0.048)):
            c = base + d * 0.10 + Vector((0.0, oy, oz))
            bm = bmesh.new()
            add_cyl(bm, (0, 0, 0), 0.038, 0.20, axis='Z', segs=16, mat=0, rot=rot)
            add_cyl(bm, d * 0.105, 0.029, 0.03, axis='Z', segs=12, mat=1, rot=rot)
            finish("smoke_%s%d%d" % (side, i, j), bm, [M_DARK, M_BLACK], parent=turret, loc=c)

# stowage basket and boxes at the turret rear
bm = bmesh.new()
for yy in (-0.55, 0.55):
    for zz in (0.50, 0.22):
        add_box(bm, (-1.20, yy, zz), (0.26, 0.032, 0.032))
for zz in (0.50, 0.22):
    add_box(bm, (-1.32, 0.0, zz), (0.032, 1.13, 0.032))
for yy in (-0.55, 0.0, 0.55):
    add_box(bm, (-1.32, yy, 0.36), (0.032, 0.032, 0.31))
add_box(bm, (-1.20, 0.0, 0.215), (0.24, 1.10, 0.025))
finish("stowage_basket", bm, M_DARK, parent=turret)
bm = bmesh.new()
add_box(bm, (0, 0, 0), (0.20, 0.48, 0.25), bevel=0.035)
finish("stowage_1", bm, M_PAINT_L, parent=turret, loc=(-1.19, -0.27, 0.365))
bm = bmesh.new()
add_box(bm, (0, 0, 0), (0.20, 0.48, 0.25), bevel=0.035)
finish("stowage_2", bm, M_PAINT, parent=turret, loc=(-1.19, 0.27, 0.365))
bm = bmesh.new()
add_cyl(bm, (0, 0, 0), 0.065, 0.86, axis='Y', segs=16)
finish("stowage_roll", bm, M_MUD, parent=turret, loc=(-1.18, 0.0, 0.545))

# launcher hinges
for k, hx in enumerate((-0.86, -0.10)):
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0), 0.046, 0.17, axis='X', segs=16)
    add_box(bm, (0, 0.06, 0), (0.12, 0.10, 0.10), bevel=0.015)
    finish("launcher_hinge_%d" % k, bm, M_DARK, parent=turret, loc=(hx, 0.745, 0.38))

# antenna base
bm = bmesh.new()
add_cyl(bm, (0, 0, 0.0), 0.036, 0.10, axis='Z', segs=16)
add_box(bm, (0, 0, -0.03), (0.12, 0.12, 0.05), bevel=0.015)
finish("antenna_base", bm, M_DARK, parent=turret, loc=(-0.82, 0.42, 0.70))

# turret side bolts and mantlet bolts
side_bolts = [(-0.75, 0.805), (-0.45, 0.808), (-0.15, 0.808), (0.15, 0.808), (0.45, 0.808), (0.70, 0.788)]
for k, (bx, by) in enumerate(side_bolts):
    add_bolt("bolt_t_side_%d" % k, (bx, by + 0.006, 0.24), (0, 1, 0), turret, r=0.023, h=0.03)
roof_bolts = [(-0.55, 0.68), (0.05, 0.68), (0.55, 0.56), (0.62, -0.42)]
for k, (bx, by) in enumerate(roof_bolts):
    add_bolt("bolt_t_roof_%d" % k, (bx, by, 0.652), (0, 0, 1), turret, r=0.023, h=0.022)
for k, (dy, dz) in enumerate(((-0.17, 0.14), (0.17, 0.14), (-0.17, -0.14), (0.17, -0.14))):
    add_bolt("bolt_t_man_%d" % k, (1.174, 0.34 + dy, 0.30 + dz), (1, 0, 0), turret, r=0.022, h=0.03)

# wheel lug nuts and sprocket bolts (turn with their part)
for side, s in (("L", 1.0), ("R", -1.0)):
    for i, x in enumerate(WHEEL_X, start=1):
        wname = "wheel_%s%d" % (side, i)
        w = bpy.data.objects[wname]
        for k in range(5):
            a = 2 * math.pi * k / 5
            add_bolt("lug_%s%d_%d" % (side, i, k), (0.085 * math.cos(a), s * 0.19, 0.085 * math.sin(a)), (0, s, 0), w, r=0.017, h=0.03)
    sp = bpy.data.objects["sprocket_" + side]
    for k in range(6):
        a = 2 * math.pi * k / 6
        add_bolt("bolt_sp%s_%d" % (side, k), (0.115 * math.cos(a), s * 0.192, 0.115 * math.sin(a)), (0, s, 0), sp, r=0.021, h=0.03)

# ---------- export ----------
bpy.ops.export_scene.gltf(filepath="vehicle.glb", export_format='GLB', export_apply=True)

```