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
        es = [e for e in bm.edges if e.verts[0] in vs and e.verts[1] in vs]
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
        es = [e for e in bm.edges if e.verts[0] in vs and e.verts[1] in vs]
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
        es = [e for e in bm.edges if e.verts[0] in vs and e.verts[1] in vs]
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=1, profile=0.5, affect='EDGES')
    return vf + vb

ROT_X = Matrix.Rotation(PI / 2, 4, 'X')
ROT_Y = Matrix.Rotation(PI / 2, 4, 'Y')

def rot_y(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'Y')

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
hull_prof = [(-3.22, 0.45), (2.40, 0.45), (2.85, 0.50), (3.05, 0.62),
             (3.12, 0.78), (3.08, 0.92), (1.55, 2.10), (-3.22, 2.10)]
bm = bmesh.new()
add_prism_bm(bm, hull_prof, 2 * HALF_TUB, 0.0, bevel=0.03)
# upper sponsons above the tracks
for s in (-1, 1):
    add_box_bm(bm, (4.55, 0.85, 0.95), (-0.93, s * 1.32, 1.58), bevel=0.02)
hull = add_obj("hull", bm, M_PAINT, (0, 0, 0))

# upper side armour panels (part of hull), chamfered at the front top corner
armor_prof = [(-3.10, 0.98), (1.62, 0.98), (1.62, 1.62), (1.08, 2.06), (-3.10, 2.06)]
bm = bmesh.new()
for s in (-1, 1):
    add_prism_bm(bm, armor_prof, 0.10, s * 1.72, bevel=0.018)
hull_armor = add_obj("hull_side_armor", bm, M_PAINT, (0, 0, 0), parent=hull)

# bolts and panel seams on the upper side armour
bm_b = bmesh.new()
bm_s = bmesh.new()
for s in (-1, 1):
    for i in range(11):
        bx = -2.95 + i * 0.43
        add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * 1.785, 1.13), rot=ROT_X, segs=8)
    for i in range(10):
        bx = -2.95 + i * 0.43
        add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * 1.785, 1.93), rot=ROT_X, segs=8)
    for i in range(1, 6):
        sx = -2.95 + i * 0.86
        add_box_bm(bm_s, (0.025, 0.012, 1.02), (sx, s * 1.773, 1.52), bevel=0.004, mat_index=0)
add_obj("side_armour_bolts", bm_b, M_STEEL_D, (0, 0, 0), parent=hull_armor)
add_obj("side_armour_seams", bm_s, M_PAINT_D, (0, 0, 0), parent=hull_armor)

# front sloped plate armour tiles (two blocks) + bolts
SLOPE_X0, SLOPE_Z0 = 1.55, 2.10
slope_dx, slope_dz = 3.08 - 1.55, 0.92 - 2.10
slope_len = math.hypot(slope_dx, slope_dz)
tx, tz = slope_dx / slope_len, slope_dz / slope_len
nx, nz = -tz, tx          # outward normal up-forward
slope_ang = math.degrees(math.atan2(-tz, tx))
ROT_SLOPE = rot_y(slope_ang)

def slope_point(s, off=0.0):
    return (SLOPE_X0 + tx * s + nx * off, SLOPE_Z0 + tz * s + nz * off)

# outboard wings of the sloped front plate above the tracks
p0x, p0z = SLOPE_X0, SLOPE_Z0
p1x, p1z = 3.08, 0.92
wing_prof = [(p0x, p0z), (p1x, p1z),
             (p1x - nx * 0.09, p1z - nz * 0.09),
             (p0x - nx * 0.09, p0z - nz * 0.09)]
bm_w = bmesh.new()
for sgn in (-1, 1):
    add_prism_bm(bm_w, wing_prof, 0.64, sgn * 1.32, bevel=0.02)
add_obj("front_slope_wings", bm_w, M_PAINT, (0, 0, 0), parent=hull)

bm_tiles = bmesh.new()
bm_bolts = bmesh.new()
tile_w, tile_l, tile_t = 0.275, 0.275, 0.032
for r in range(5):
    for c in range(4):
        for sgn in (-1, 1):
            s = 0.27 + r * 0.30
            y = sgn * (0.20 + c * 0.30)
            px, pz = slope_point(s, 0.032)
            add_box_bm(bm_tiles, (tile_l, tile_w, tile_t), (px, y, pz), rot=ROT_SLOPE, bevel=0.012)
            for ox in (-0.10, 0.10):
                for oy in (-0.105, 0.105):
                    bx, bz = slope_point(s + ox, 0.032 + 0.020)
                    add_cyl_bm(bm_bolts, 0.013, 0.020,
                               center=(bx, y + oy, bz), rot=ROT_SLOPE, segs=8)
hull_tiles = add_obj("front_armour_tiles", bm_tiles, M_PAINT, (0, 0, 0), parent=hull)
hull_tile_bolts = add_obj("front_tile_bolts", bm_bolts, M_STEEL_D, (0, 0, 0), parent=hull)

# lower side skirts with handles and a muddy lower edge
for sgn, nm in ((1, "skirt_L"), (-1, "skirt_R")):
    bm = bmesh.new()
    add_box_bm(bm, (4.72, 0.07, 0.52), (-0.75, sgn * 1.745, 0.79), bevel=0.018)
    add_box_bm(bm, (4.72, 0.066, 0.11), (-0.75, sgn * 1.746, 0.59), bevel=0.008, mat_index=1)
    sk = add_obj(nm, bm, [M_PAINT, M_MUD], (0, 0, 0), parent=hull)
    # handles
    bm_h = bmesh.new()
    for i in range(6):
        hx = -2.70 + i * 0.78
        # staple handle: horizontal bar + two legs
        add_box_bm(bm_h, (0.30, 0.035, 0.035), (hx, sgn * 1.7825, 0.87), bevel=0.008)
        add_box_bm(bm_h, (0.035, 0.035, 0.10), (hx - 0.13, sgn * 1.7825, 0.92), bevel=0.006)
        add_box_bm(bm_h, (0.035, 0.035, 0.10), (hx + 0.13, sgn * 1.7825, 0.92), bevel=0.006)
    add_obj(nm + "_handles", bm_h, M_PAINT_W, (0, 0, 0), parent=sk)

# front mudguards over the tracks
for sgn, nm in ((1, "mudguard_L"), (-1, "mudguard_R")):
    bm = bmesh.new()
    add_box_bm(bm, (1.60, 0.66, 0.075), (2.18, sgn * 1.33, 1.14), bevel=0.028)
    add_box_bm(bm, (0.38, 0.66, 0.075), (2.98, sgn * 1.33, 0.90),
               rot=Matrix.Rotation(math.radians(38), 4, 'Y'), bevel=0.025)
    add_box_bm(bm, (0.26, 0.62, 0.055), (2.76, sgn * 1.33, 0.76),
               rot=Matrix.Rotation(math.radians(70), 4, 'Y'), bevel=0.02)
    add_obj(nm, bm, [M_PAINT, M_MUD], (0, 0, 0), parent=hull)

# driver hatch (front left roof)
bm = bmesh.new()
add_cyl_bm(bm, 0.275, 0.13, center=(0, 0, 0.045), segs=24, bevel=0.012)
add_box_bm(bm, (0.30, 0.36, 0.055), (0.0, 0.0, 0.125), bevel=0.012)
driver_hatch = add_obj("driver_hatch", bm, M_PAINT, (1.12, 0.60, 2.10), parent=hull)

# engine deck grilles on the right front roof
bm = bmesh.new()
for gy in (-0.38, -0.78):
    add_box_bm(bm, (0.52, 0.30, 0.045), (1.20, gy, 2.11), bevel=0.01)
    for j in range(5):
        add_box_bm(bm, (0.025, 0.27, 0.025), (1.00 + j * 0.10, gy, 2.145), bevel=0.004)
engine_grilles = add_obj("engine_grilles", bm, M_STEEL_D, (0, 0, 0), parent=hull)

# rear troop-compartment roof vent grille
bm = bmesh.new()
add_box_bm(bm, (1.10, 0.90, 0.05), (-2.40, 0.0, 2.12), bevel=0.012)
for j in range(7):
    add_box_bm(bm, (0.98, 0.035, 0.030), (-2.40, -0.33 + j * 0.11, 2.155), bevel=0.006)
for sgn in (-1, 1):
    add_box_bm(bm, (0.22, 0.05, 0.06), (-2.40, sgn * 0.50, 2.13), bevel=0.012)
add_obj("rear_deck_grille", bm, M_STEEL_D, (0, 0, 0), parent=hull)

# rear ramp with door
ramp_prof = [(-3.30, 0.55), (-3.16, 0.55), (-3.14, 1.92), (-3.27, 1.95)]
bm = bmesh.new()
add_prism_bm(bm, ramp_prof, 1.82, 0.0, bevel=0.02)
ramp = add_obj("ramp", bm, M_PAINT, (0, 0, 0), parent=hull)
bm = bmesh.new()
add_box_bm(bm, (0.05, 0.78, 1.05), (-3.29, 0.0, 1.25), bevel=0.012)
add_box_bm(bm, (0.06, 0.10, 1.05), (-3.32, -0.44, 1.25), bevel=0.008)
add_box_bm(bm, (0.06, 0.10, 1.05), (-3.32, 0.44, 1.25), bevel=0.008)
add_box_bm(bm, (0.06, 0.58, 0.09), (-3.32, 0.0, 0.73), bevel=0.008)
add_box_bm(bm, (0.06, 0.58, 0.09), (-3.32, 0.0, 1.77), bevel=0.008)
ramp_door = add_obj("ramp_door", bm, M_PAINT_D, (0, 0, 0), parent=ramp)
# ramp hardware: hinges, handle, mud band, rear lights
bm = bmesh.new()
for z in (0.80, 1.70):
    for y in (-0.48, 0.48):
        add_cyl_bm(bm, 0.030, 0.16, center=(-3.32, y, z), rot=ROT_X, segs=10)
add_box_bm(bm, (0.04, 0.34, 0.035), (-3.33, 0.0, 1.10), bevel=0.008)
add_box_bm(bm, (0.05, 1.50, 0.16), (-3.31, 0.0, 0.63), bevel=0.01, mat_index=1)
add_obj("ramp_hardware", bm, [M_STEEL_D, M_MUD], (0, 0, 0), parent=ramp)
for sgn, nm in ((1, "rear_light_L"), (-1, "rear_light_R")):
    bm = bmesh.new()
    add_box_bm(bm, (0.10, 0.16, 0.10), (0, 0, 0), bevel=0.012)
    rl = add_obj(nm, bm, M_STEEL_D, (-3.24, sgn * 1.35, 1.58), parent=hull)
    bm = bmesh.new()
    add_box_bm(bm, (0.03, 0.10, 0.06), (0, 0, 0), bevel=0.006)
    add_obj(nm + "_lens", bm, M_ORANGE, (-3.30, sgn * 1.35, 1.58), parent=rl)

# headlight clusters in open boxes
HL_POS = (2.34, 1.46, 1.64)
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

# towing eyes + hanging shackles at the rounded nose
bm = bmesh.new()
for sgn in (-1, 1):
    add_box_bm(bm, (0.14, 0.10, 0.24), (3.13, sgn * 0.62, 0.80), bevel=0.015)
    add_cyl_bm(bm, 0.075, 0.10, center=(3.15, sgn * 0.62, 0.72), rot=ROT_Y, segs=14)
    add_box_bm(bm, (0.05, 0.10, 0.22), (3.165, sgn * 0.62, 0.64), bevel=0.012)
    add_box_bm(bm, (0.05, 0.17, 0.045), (3.165, sgn * 0.62, 0.53), bevel=0.012)
towing_eyes = add_obj("towing_eyes", bm, M_STEEL_D, (0, 0, 0), parent=hull)

# ---------------- turret ----------------
TUR_X, TUR_Y, TUR_Z = -0.22, -0.12, 2.08
# turret geometry is built in local coordinates around its rotation axis
tur_prof = [(-0.96, 0.00), (0.70, 0.00), (0.94, 0.22), (0.72, 0.58),
            (-0.82, 0.58), (-0.98, 0.36)]
bm = bmesh.new()
add_prism_bm(bm, tur_prof, 1.68, 0.0, bevel=0.025)
# turret side cheeks / additional angular slabs
add_box_bm(bm, (1.25, 0.10, 0.38), (-0.06, 0.83, 0.32), bevel=0.02)
add_box_bm(bm, (1.25, 0.10, 0.38), (-0.06, -0.83, 0.32), bevel=0.02)
turret = add_obj("turret", bm, M_PAINT, (TUR_X, TUR_Y, TUR_Z), parent=hull)

# mantlet (part of turret)
bm = bmesh.new()
add_box_bm(bm, (0.42, 0.52, 0.30), (0, 0, 0), bevel=0.025)
add_obj("mantlet", bm, M_PAINT_D, (0.42, -0.12, 2.42), parent=turret)

# gun barrel, origin at trunnion
TRUNNION = (0.45, -0.12, 2.42)
bm = bmesh.new()
add_cyl_bm(bm, 0.036, 2.25, center=(1.20, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.055, 0.55, center=(0.30, 0, 0), rot=ROT_Y, segs=16, mat_index=1)
add_cyl_bm(bm, 0.062, 0.20, center=(2.36, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.068, 0.05, center=(2.28, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.068, 0.05, center=(2.45, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
gun_barrel = add_obj("gun_barrel", bm, [M_STEEL_D, M_PAINT_D], TRUNNION, parent=turret)

# twin missile launcher folded on the left (+Y) side
LAUNCH_LOC = (-0.30, 0.78, 2.40)
bm = bmesh.new()
add_box_bm(bm, (1.02, 0.32, 0.46), (0, 0, 0), bevel=0.025)
add_box_bm(bm, (0.06, 0.34, 0.48), (0.50, 0, 0), bevel=0.012, mat_index=1)
launcher = add_obj("launcher", bm, [M_PAINT_D, M_STEEL_D], LAUNCH_LOC, parent=turret)
# two tube mouths
bm = bmesh.new()
for oy in (-0.075, 0.075):
    add_cyl_bm(bm, 0.062, 0.06, center=(0.05, oy, 0), rot=ROT_Y, segs=16)
add_obj("launcher_tubes", bm, M_STEEL_D, (LAUNCH_LOC[0] + 0.50, LAUNCH_LOC[1], LAUNCH_LOC[2]), parent=launcher)
# rear tube mouths and mounting rail
bm = bmesh.new()
for oy in (-0.075, 0.075):
    add_cyl_bm(bm, 0.068, 0.045, center=(0, oy, 0), rot=ROT_Y, segs=16, mat_index=0)
    add_cyl_bm(bm, 0.050, 0.050, center=(0.003, oy, 0), rot=ROT_Y, segs=16, mat_index=1)
add_box_bm(bm, (0.70, 0.10, 0.08), (0.05, 0, -0.25), bevel=0.012, mat_index=0)
add_obj("launcher_rear", bm, [M_STEEL_D, M_RUBBER], (LAUNCH_LOC[0] - 0.50, LAUNCH_LOC[1], LAUNCH_LOC[2]), parent=launcher)

# commander sight / raised cupola (top at 2.97)
bm = bmesh.new()
add_box_bm(bm, (0.38, 0.38, 0.19), (0, 0, 0.095), bevel=0.02)
add_cyl_bm(bm, 0.23, 0.16, center=(0, 0, 0.23), segs=22, bevel=0.012)
add_cyl_bm(bm, 0.14, 0.035, center=(0, 0, 0.2925), segs=18, bevel=0.008)
add_box_bm(bm, (0.06, 0.26, 0.14), (0.20, 0, 0.23), bevel=0.01, mat_index=1)
add_obj("commander_sight", bm, [M_PAINT, M_GLASS], (-0.42, 0.12, 2.66), parent=turret)

# commander / gunner hatches
bm = bmesh.new()
add_cyl_bm(bm, 0.25, 0.12, center=(0, 0, 0.04), segs=20, bevel=0.012)
add_obj("turret_hatch_1", bm, M_PAINT, (-0.82, -0.38, 2.66), parent=turret)
bm = bmesh.new()
add_cyl_bm(bm, 0.24, 0.12, center=(0, 0, 0.04), segs=20, bevel=0.012)
add_obj("turret_hatch_2", bm, M_PAINT, (-0.55, 0.40, 2.66), parent=turret)

# smoke grenade launchers at turret front (local to turret origin)
bm = bmesh.new()
for sgn in (-1, 1):
    for j in range(3):
        rot = Matrix.Rotation(math.radians(30), 4, 'Y') @ Matrix.Rotation(math.radians(sgn * 10), 4, 'Z')
        add_cyl_bm(bm, 0.043, 0.26,
                   center=(0.64 - TUR_X, sgn * (0.50 + j * 0.085), 2.48 - TUR_Z + 0.015 * j),
                   rot=rot, segs=12, mat_index=0)
    add_box_bm(bm, (0.14, 0.28, 0.16),
               (0.57 - TUR_X, sgn * 0.585, 2.42 - TUR_Z), bevel=0.012, mat_index=0)
add_obj("smoke_launchers", bm, M_STEEL_D, (TUR_X, TUR_Y, TUR_Z), parent=turret)

# rear stowage basket (local)
bm = bmesh.new()
add_box_bm(bm, (0.34, 1.18, 0.42), (-1.06, 0, 0.24), bevel=0.02)
for j in range(3):
    add_box_bm(bm, (0.36, 0.03, 0.44), (-1.06, -0.54 + j * 0.42, 0.24), bevel=0.005, mat_index=1)
add_obj("turret_stowage", bm, [M_CANVAS, M_PAINT_D], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# gunner sight box
bm = bmesh.new()
add_box_bm(bm, (0.28, 0.26, 0.22), (0, 0, 0.11), bevel=0.015)
add_box_bm(bm, (0.04, 0.18, 0.12), (0.13, 0, 0.12), bevel=0.006, mat_index=1)
add_obj("gunner_sight", bm, [M_PAINT, M_GLASS], (0.18, -0.48, 2.66), parent=turret)

# turret bolts, lifting eyes and side plates (local to turret)
bm_b = bmesh.new()
bm_p = bmesh.new()
for sgn in (-1, 1):
    sy = sgn * 0.855
    add_box_bm(bm_p, (0.95, 0.035, 0.38), (-0.10, sy, 0.33), bevel=0.012, mat_index=0)
    add_box_bm(bm_p, (0.16, 0.012, 0.10), (-0.45, sy + sgn * 0.022, 0.36), bevel=0.004, mat_index=1)
    for i in range(5):
        for zz in (0.23, 0.43):
            add_cyl_bm(bm_b, 0.016, 0.028, center=(-0.50 + i * 0.20, sy + sgn * 0.018, zz),
                       rot=ROT_X, segs=8)
    # lifting eyes on roof edge
    add_box_bm(bm_b, (0.05, 0.04, 0.14), (-0.85, sgn * 0.74, 0.62), bevel=0.01)
add_obj("turret_bolts", bm_b, M_STEEL_D, (TUR_X, TUR_Y, TUR_Z), parent=turret)
add_obj("turret_side_plates", bm_p, [M_PAINT, M_MARK], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# driver periscopes in front of the hatch
bm = bmesh.new()
for oy in (-0.16, 0.0, 0.16):
    add_box_bm(bm, (0.10, 0.11, 0.09), (0, oy, 0), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.025, 0.085, 0.06), (0.05, oy, 0.005), bevel=0.004, mat_index=1)
add_obj("driver_periscopes", bm, [M_PAINT, M_GLASS], (1.40, 0.62, 2.14), parent=hull)

# turret roof periscopes
bm = bmesh.new()
for (px, py, pz) in ((-0.18, -0.55, 0.60), (-0.85, -0.56, 0.60), (-0.10, 0.42, 0.60)):
    add_box_bm(bm, (0.12, 0.14, 0.09), (px, py, pz), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.025, 0.10, 0.055), (px + 0.06, py, pz + 0.005), bevel=0.004, mat_index=1)
add_obj("turret_periscopes", bm, [M_PAINT, M_GLASS], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# antenna
ANT_POS = (-0.95, -0.62, 2.66)
bm = bmesh.new()
add_cyl_bm(bm, 0.035, 0.14, center=(0, 0, 0.07), segs=10)
add_cyl_bm(bm, 0.010, 1.45, center=(0, 0, 0.80), segs=8)
antenna = add_obj("antenna", bm, M_STEEL_D, ANT_POS, parent=turret)

# ---------------- running gear ----------------
WHEEL_X = [1.70, 1.02, 0.34, -0.34, -1.02, -1.70]

def build_wheel(name, x, y, is_left):
    bm = bmesh.new()
    # two rubber tyres
    for oy in (-0.145, 0.145):
        add_cyl_bm(bm, WHEEL_R, 0.125, center=(0, oy, 0), rot=ROT_X, segs=26, mat_index=0, bevel=0.02)
    # hub
    add_cyl_bm(bm, 0.14, 0.34, center=(0, 0, 0), rot=ROT_X, segs=20, mat_index=1, bevel=0.01)
    add_cyl_bm(bm, 0.08, 0.38, center=(0, 0, 0), rot=ROT_X, segs=16, mat_index=1, bevel=0.008)
    w = add_obj(name, bm, [M_RUBBER, M_PAINT_W], (x, y * TRACK_Y, WHEEL_Z), parent=hull)
    # hub bolts on the outer face
    bm = bmesh.new()
    yoff = 0.195 if is_left else -0.195
    for k in range(8):
        a = k * PI / 4
        add_cyl_bm(bm, 0.018, 0.03, center=(0.105 * math.cos(a), yoff, 0.105 * math.sin(a)),
                   rot=ROT_X, segs=8)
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
for a in (90, 60, 30, 0, -30, -60):
    ar = math.radians(a)
    track_loop.append((SPR_X + 0.33 * math.cos(ar), AXLE_Z + 0.33 * math.sin(ar)))
track_loop += [(2.10, 0.065), (-2.10, 0.065)]
for a in (-120, -150, -180, -210, -240, -270):
    ar = math.radians(a)
    track_loop.append((IDL_X + 0.33 * math.cos(ar), AXLE_Z + 0.33 * math.sin(ar)))
# close top run
track_loop += [(IDL_X, AXLE_Z + 0.33), (SPR_X, AXLE_Z + 0.33)]

def build_track(name, y, is_left):
    bm = bmesh.new()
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
    pitch = total / nlinks
    link_mat = 0
    for k in range(nlinks):
        d = k * pitch + pitch * 0.5
        acc = 0.0
        for (x0, z0, x1, z1, l) in segs:
            if d <= acc + l or (x0, z0, x1, z1, l) is segs[-1]:
                u = (d - acc) / l
                u = max(0.0, min(1.0, u))
                px = x0 + (x1 - x0) * u
                pz = z0 + (z1 - z0) * u
                tx = (x1 - x0) / l
                tz = (z1 - z0) / l
                break
            acc += l
        nx, nz = -tz, tx
        ang = math.degrees(math.atan2(-tz, tx))
        rot = rot_y(ang)
        add_box_bm(bm, (pitch * 0.88, TRACK_W, 0.07), (px, y * TRACK_Y, pz), rot=rot, bevel=0.008, mat_index=link_mat)
        add_box_bm(bm, (pitch * 0.66, 0.40, 0.028),
                   (px + nx * 0.049, y * TRACK_Y, pz + nz * 0.049), rot=rot, bevel=0.005, mat_index=1)
    return add_obj(name, bm, [M_STEEL_D, M_MUD], (0, 0, 0), parent=hull)

track_L = build_track("track_L", 1, True)
track_R = build_track("track_R", -1, False)

# ---------------- export ----------------
bpy.ops.export_scene.gltf(filepath="vehicle.glb", export_format='GLB', export_apply=True)
print("BUILD DONE objects:", len(bpy.data.objects))

```