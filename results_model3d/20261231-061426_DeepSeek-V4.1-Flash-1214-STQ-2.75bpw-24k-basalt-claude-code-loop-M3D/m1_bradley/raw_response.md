```python
import bpy, bmesh, math, random
import numpy as np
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

# ---------------- textures (generated with numpy) ----------------
def fft_noise(n, s, seed, sx=None, sy=None):
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((n, n)).astype(np.float32)
    F = np.fft.rfft2(w)
    ky = np.fft.fftfreq(n)[:, None] * n
    kx = np.fft.rfftfreq(n)[None, :] * n
    if sx is None:
        filt = np.exp(-(kx * kx + ky * ky) / (s * s))
    else:
        filt = np.exp(-(kx / sx) ** 2 - (ky / sy) ** 2)
    F *= filt
    out = np.fft.irfft2(F, s=(n, n)).astype(np.float32)
    out -= out.mean()
    out /= (out.std() + 1e-9)
    return out

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def make_image(name, arr, colorspace='sRGB'):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, width=w, height=h, alpha=False, float_buffer=False)
    img.colorspace_settings.name = colorspace
    rgba = np.ones((h, w, 4), dtype=np.float32)
    if arr.ndim == 2:
        rgba[..., 0] = arr
        rgba[..., 1] = arr
        rgba[..., 2] = arr
    else:
        rgba[..., :3] = arr[..., :3]
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img

N = 2048
U1 = ((np.arange(N, dtype=np.float32) + 0.5) / N) * 4.0 - 2.0
V1 = ((np.arange(N, dtype=np.float32) + 0.5) / N) * 4.0
XX = U1[None, :]
ZZ = V1[:, None]

n_big = fft_noise(N, 2.5, 11)
n_med = fft_noise(N, 10.0, 12)
n_sml = fft_noise(N, 40.0, 13)
n_fin = fft_noise(N, 130.0, 14)
n_spl = fft_noise(N, 22.0, 15)
n_str = fft_noise(N, None, 16, sx=420.0, sy=6.0)
n_scr = fft_noise(N, None, 17, sx=5.0, sy=380.0)
n_str2 = fft_noise(N, None, 19, sx=520.0, sy=5.0)

# broad panel variation, faded upper surfaces, darker recess patches
var = 1.0 + 0.085 * n_big + 0.055 * n_med
fade = smoothstep(0.60, 2.20, ZZ) * (0.68 + 0.15 * n_big)
fade = np.clip(fade + 0.12 * smoothstep(0.3, 0.9, 0.5 + 0.5 * n_med) * smoothstep(0.9, 2.0, ZZ), 0.0, 1.0)
recess = smoothstep(0.55, 0.95, 0.5 + 0.5 * n_med) * 0.28

paint_dark = np.array([0.19, 0.195, 0.115], np.float32)
paint_mid = np.array([0.33, 0.345, 0.205], np.float32)
paint_fad = np.array([0.42, 0.435, 0.29], np.float32)
dust_col = np.array([0.50, 0.48, 0.37], np.float32)
rust_col = np.array([0.27, 0.16, 0.085], np.float32)
chip_col = np.array([0.46, 0.46, 0.34], np.float32)
mud_dark = np.array([0.255, 0.16, 0.09], np.float32)
mud_light = np.array([0.425, 0.29, 0.18], np.float32)
mud_rim = np.array([0.54, 0.41, 0.27], np.float32)

base = paint_mid[None, None, :] * var[..., None]
base = base * (1.0 - recess[..., None]) + paint_dark[None, None, :] * recess[..., None]
base = base * (1.0 - fade[..., None]) + paint_fad[None, None, :] * fade[..., None]

# thin pale dust film, stronger up high
dust = np.clip((0.06 + 0.36 * fade) * (0.72 + 0.20 * (0.5 + 0.5 * n_sml) + 0.12 * (0.5 + 0.5 * n_med)), 0.0, 0.45)
base = base * (1.0 - dust[..., None]) + dust_col[None, None, :] * dust[..., None]

# thin vertical dirt and rust streaks
streak = smoothstep(0.35, 1.35, n_str) * smoothstep(0.25, 0.85, 0.5 + 0.5 * n_med)
streak = np.clip(streak * smoothstep(2.9, 0.9, ZZ) * 0.26, 0.0, 0.32)
base = base * (1.0 - streak[..., None]) + rust_col[None, None, :] * streak[..., None]

# thin pale dust runs on the faded upper panels
lstr = smoothstep(0.55, 1.5, n_str2) * smoothstep(0.35, 0.85, 0.5 + 0.5 * n_med)
lstr = np.clip(lstr * smoothstep(0.65, 1.15, ZZ) * smoothstep(2.9, 1.8, ZZ) * 0.26, 0.0, 0.28)
base = base * (1.0 - lstr[..., None]) + dust_col[None, None, :] * lstr[..., None]

# chips and scratches
chip = smoothstep(0.95, 1.40, 0.50 * n_sml + 0.60 * n_fin)
chip = np.clip(chip * (0.22 + 0.35 * smoothstep(0.25, 0.9, 0.5 + 0.5 * n_big)), 0.0, 0.30)
base = base * (1.0 - chip[..., None]) + chip_col[None, None, :] * chip[..., None]
scr = np.clip(smoothstep(1.55, 2.15, n_scr) * 0.16, 0.0, 0.20)
base = base * (1.0 - scr[..., None]) + chip_col[None, None, :] * scr[..., None]

# brown dust veil on the lower part (wheels, skirts, nose, running gear)
lowd = smoothstep(1.15, 0.35, ZZ) * (0.42 + 0.26 * n_med) * 0.62
lowd = np.clip(lowd * (0.72 + 0.28 * (0.5 + 0.5 * n_sml)), 0.0, 0.48)
lowd_col = np.array([0.43, 0.345, 0.235], np.float32)
base = base * (1.0 - lowd[..., None]) + lowd_col[None, None, :] * lowd[..., None]

# ragged dried mud at the bottom, broken up and with splashes up to ~0.9 m
edge = 0.42 + 0.16 * n_big + 0.06 * n_med
mud_core = smoothstep(edge + 0.08, edge - 0.03, ZZ)
mud_core *= 0.84 + 0.16 * smoothstep(-1.0, -0.1, n_med)
splat = smoothstep(0.60, 0.90, n_spl * (0.75 + 0.25 * n_sml)) * smoothstep(0.98, 0.40, ZZ)
spk = smoothstep(0.36, 0.86, n_spl * 0.7 + 0.42) * smoothstep(1.05, 0.35, ZZ) * 0.40
mud = np.clip(mud_core + splat * 0.95 + spk * (0.45 + 0.3 * n_sml), 0.0, 1.0)
mtone = np.clip(0.45 + 0.24 * n_sml + 0.12 * n_fin, 0.0, 1.0)[..., None]
mcol = mud_dark[None, None, :] * (1.0 - mtone) + mud_light[None, None, :] * mtone
rim = np.clip(smoothstep(0.05, 0.35, mud) * (1.0 - smoothstep(0.35, 0.78, mud)), 0.0, 1.0) * 0.5
mcol = mcol * (1.0 - rim[..., None]) + mud_rim[None, None, :] * rim[..., None]
base = base * (1.0 - mud[..., None]) + mcol * mud[..., None]

# roughness: dry paint 0.6-0.8, dust higher, mud 0.95, worn chips lower
rough = 0.72 + 0.05 * n_med + 0.07 * n_sml + 0.10 * fade - 0.10 * dust
rough = np.clip(rough, 0.58, 0.88)
rough = rough * (1.0 - chip * 0.7) + 0.52 * chip * 0.7
rough = rough * (1.0 - mud) + 0.95 * mud
rough = np.clip(rough, 0.0, 1.0)

# normal map from a height field (mud caked, paint grain, chips)
hh = 0.18 * n_fin + 0.12 * n_sml + 0.55 * mud + 0.12 * chip + 0.10 * scr
gy, gx = np.gradient(hh)
nx = -gx * 1.5
ny = -gy * 1.5
nz = np.ones_like(hh)
ln = np.sqrt(nx * nx + ny * ny + nz * nz)
nrm = np.stack([nx / ln, ny / ln, nz / ln], axis=-1) * 0.5 + 0.5

img_paint_c = make_image("paint_base", base, 'sRGB')
img_paint_r = make_image("paint_rough", rough, 'Non-Color')
img_paint_n = make_image("paint_normal", nrm, 'Non-Color')

# steel and rubber use the same world-space atlas at 1024
sl = slice(None, None, 2)
mud_s = mud[sl, sl]
mcol_s = mcol[sl, sl]
fade_s = fade[sl, sl]
lowd_s = lowd[sl, sl]
n_sml_s = n_sml[sl, sl]
n_med_s = n_med[sl, sl]
n_fin_s = n_fin[sl, sl]
chip_s = chip[sl, sl]
dust_s = dust[sl, sl]

steel_a = np.array([0.20, 0.195, 0.175], np.float32)
steel_b = np.array([0.34, 0.29, 0.225], np.float32)
ks = (0.5 + 0.32 * n_med_s)[..., None]
st = steel_a[None, None, :] * (1.0 - ks) + steel_b[None, None, :] * ks
st *= (1.0 + 0.14 * n_fin_s[..., None])
st = st * (1.0 - (0.35 * dust_s)[..., None]) + dust_col[None, None, :] * (0.35 * dust_s)[..., None]
st = st * (1.0 - lowd_s[..., None]) + lowd_col[None, None, :] * lowd_s[..., None]
st = st * (1.0 - mud_s[..., None]) + mcol_s * mud_s[..., None]
st_rough = np.clip(0.46 + 0.10 * n_sml_s + 0.08 * chip_s, 0.30, 0.70)
st_rough = st_rough * (1.0 - mud_s) + 0.95 * mud_s
img_steel_c = make_image("steel_base", np.clip(st, 0, 1), 'sRGB')
img_steel_r = make_image("steel_rough", np.clip(st_rough, 0, 1), 'Non-Color')

rub_a = np.array([0.075, 0.075, 0.070], np.float32)
rub_b = np.array([0.155, 0.135, 0.11], np.float32)
kr = (0.5 + 0.24 * n_sml_s + 0.10 * n_med_s)[..., None]
rb = rub_a[None, None, :] * (1.0 - kr) + rub_b[None, None, :] * kr
rb *= (1.0 + 0.12 * n_fin_s[..., None])
rb = rb * (1.0 - (0.25 * dust_s)[..., None]) + dust_col[None, None, :] * (0.25 * dust_s)[..., None]
rb = rb * (1.0 - lowd_s[..., None]) + lowd_col[None, None, :] * lowd_s[..., None]
mud_r = mud_s * (0.35 + 0.55 * smoothstep(-0.15, 0.55, 0.5 * n_sml_s + 0.5 * n_med_s))
rb = rb * (1.0 - mud_r[..., None]) + mcol_s * mud_r[..., None]
rb_rough = np.clip(0.88 + 0.06 * n_sml_s, 0.75, 0.95)
rb_rough = rb_rough * (1.0 - mud_r) + 0.96 * mud_r
img_rub_c = make_image("rubber_base", np.clip(rb, 0, 1), 'sRGB')
img_rub_r = make_image("rubber_rough", np.clip(rb_rough, 0, 1), 'Non-Color')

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

def make_tex_mat(name, img_c, img_r=None, img_n=None, metallic=0.0, normal_strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Metallic"].default_value = metallic
    tc = nt.nodes.new("ShaderNodeTexImage")
    tc.image = img_c
    tc.location = (-600, 300)
    nt.links.new(tc.outputs["Color"], b.inputs["Base Color"])
    if img_r is not None:
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.image = img_r
        tr.location = (-600, 0)
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        sep.location = (-320, 0)
        nt.links.new(tr.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
    if img_n is not None:
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = img_n
        tn.location = (-600, -320)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.location = (-320, -320)
        nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m

M_PAINT   = make_tex_mat("paint_olive", img_paint_c, img_paint_r, img_paint_n, 0.0, 0.55)
M_PAINT_D = M_PAINT
M_PAINT_W = M_PAINT
M_DISC = make_tex_mat("paint_wheel", img_paint_c, img_paint_r, img_paint_n, 0.0, 0.55)
M_RUBBER  = make_tex_mat("rubber", img_rub_c, img_rub_r)
M_STEEL   = make_tex_mat("bare_steel", img_steel_c, img_steel_r, metallic=0.80)
M_STEEL_D = make_tex_mat("steel_dark", img_steel_c, img_steel_r, metallic=0.55)
M_MUD     = M_RUBBER
M_GLASS   = make_mat("glass",          (0.55, 0.68, 0.72),    0.0, 0.06, trans=0.6)
M_ORANGE  = make_mat("lens_orange",    (1.0, 0.22, 0.02),     0.0, 0.18, emit=(0.25, 0.04, 0.0))
M_WHITE   = make_mat("lens_white",     (0.92, 0.92, 0.85),    0.0, 0.10)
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

def add_tube_bm(bm, pts, radius, segs=10, mat_index=0):
    pts = [Vector(p) for p in pts]
    n = len(pts)
    rings = []
    for i, p in enumerate(pts):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        t.normalize()
        u = Vector((1, 0, 0))
        if abs(t.dot(u)) > 0.9:
            u = Vector((0, 1, 0))
        v = t.cross(u).normalized()
        u = v.cross(t).normalized()
        ring = [bm.verts.new(p + radius * (math.cos(2 * PI * k / segs) * u +
                                          math.sin(2 * PI * k / segs) * v))
                for k in range(segs)]
        rings.append(ring)
    faces = []
    for i in range(n - 1):
        for k in range(segs):
            j = (k + 1) % segs
            faces.append(bm.faces.new((rings[i][k], rings[i][j],
                                       rings[i + 1][j], rings[i + 1][k])))
    faces.append(bm.faces.new(rings[0][::-1]))
    faces.append(bm.faces.new(rings[-1]))
    for f in faces:
        f.material_index = mat_index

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

# upper side armour panels (part of hull) start behind the forward side grille
ARMOR_FRONT_X = 0.25
armor_prof = [(-3.10, 0.98), (ARMOR_FRONT_X, 0.98), (ARMOR_FRONT_X, 2.06), (-3.10, 2.06)]
bm = bmesh.new()
for s in (-1, 1):
    add_prism_bm(bm, armor_prof, 0.10, s * 1.72, bevel=0.018)
hull_armor = add_obj("hull_side_armor", bm, M_PAINT, (0, 0, 0), parent=hull)

# six raised side armour plates per side, each with round bolt heads
bm_p = bmesh.new()
bm_b = bmesh.new()
x0, x1 = -3.10, 0.25
gap = 0.012
plen = ((x1 - x0) - 5 * gap) / 6
for s in (-1, 1):
    for i in range(6):
        cx = x0 + plen / 2 + i * (plen + gap)
        add_box_bm(bm_p, (plen - gap, 0.032, 1.04), (cx, s * 1.776, 1.52), bevel=0.010)
        # 3 bolts along the top edge, 3 along the bottom edge
        for k in range(3):
            bx = cx + (k - 1) * (plen * 0.31)
            for bz in (1.965, 1.075):
                jx = bx + random.uniform(-0.004, 0.004)
                jz = bz + random.uniform(-0.004, 0.004)
                add_cyl_bm(bm_b, 0.014, 0.016,
                           center=(jx, s * 1.792, jz), rot=ROT_X, segs=16, bevel=0.003)
        # bolts beside the two vertical seams
        for ex in (-plen * 0.40, plen * 0.40):
            for bz in (1.38, 1.68):
                jx = cx + ex + random.uniform(-0.003, 0.003)
                jz = bz + random.uniform(-0.004, 0.004)
                add_cyl_bm(bm_b, 0.014, 0.016,
                           center=(jx, s * 1.792, jz), rot=ROT_X, segs=16, bevel=0.003)
add_obj("side_armour_plates", bm_p, M_PAINT, (0, 0, 0), parent=hull_armor)
add_obj("side_armour_bolts", bm_b, M_STEEL_D, (0, 0, 0), parent=hull_armor)

# exposed louvered grille ahead of the upper side armour, above the forward road wheels
GX, GZ, GL, GH = 0.80, 1.55, 1.10, 0.70
bm = bmesh.new()
for s in (-1, 1):
    y = s * 1.758
    add_box_bm(bm, (GL, 0.03, GH), (GX, s * 1.750, GZ), bevel=0.008, mat_index=1)
    add_box_bm(bm, (GL + 0.08, 0.05, 0.06), (GX, y, GZ + GH / 2 + 0.01), bevel=0.012, mat_index=0)
    add_box_bm(bm, (GL + 0.08, 0.05, 0.06), (GX, y, GZ - GH / 2 - 0.01), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.06, 0.05, GH + 0.02), (GX - GL / 2 - 0.01, y, GZ), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.06, 0.05, GH + 0.02), (GX + GL / 2 + 0.01, y, GZ), bevel=0.012, mat_index=0)
    for j in range(7):
        sz = GZ - GH / 2 + 0.065 + j * 0.095
        add_box_bm(bm, (GL - 0.06, 0.04, 0.032), (GX, s * 1.768, sz), bevel=0.006, mat_index=2)
add_obj("side_grilles", bm, [M_PAINT, M_STEEL_D, M_PAINT_D], (0, 0, 0), parent=hull)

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

# two large bolted armour plates on the front slope, split by one centre seam
bm_tiles = bmesh.new()
bm_bolts = bmesh.new()
plate_w, plate_l, plate_t = 0.95, 1.20, 0.030
S_CTR = 0.85
for sgn in (-1, 1):
    yc = sgn * (0.015 + plate_w / 2)
    px, pz = slope_point(S_CTR, plate_t / 2)
    add_box_bm(bm_tiles, (plate_l, plate_w, plate_t),
               (px, yc, pz), rot=ROT_SLOPE, bevel=0.008)
    for r in range(4):
        ds = -0.48 + r * 0.32
        for c in range(5):
            oy = -0.36 + c * 0.18
            bx, bz = slope_point(S_CTR + ds, plate_t + 0.006)
            add_cyl_bm(bm_bolts, 0.0125, 0.018,
                       center=(bx, yc + oy, bz), rot=ROT_SLOPE, segs=12)
hull_tiles = add_obj("front_armour_tiles", bm_tiles, M_PAINT, (0, 0, 0), parent=hull)
hull_tile_bolts = add_obj("front_tile_bolts", bm_bolts, M_STEEL_D, (0, 0, 0), parent=hull)

# lower side skirts with handles and a muddy lower edge
for sgn, nm in ((1, "skirt_L"), (-1, "skirt_R")):
    bm = bmesh.new()
    add_box_bm(bm, (4.72, 0.07, 0.32), (-0.75, sgn * 1.745, 0.92), bevel=0.018)
    add_box_bm(bm, (4.72, 0.066, 0.075), (-0.75, sgn * 1.746, 0.795), bevel=0.008, mat_index=1)
    sk = add_obj(nm, bm, [M_PAINT, M_MUD], (0, 0, 0), parent=hull)
    # handles
    bm_h = bmesh.new()
    for i in range(6):
        hx = -2.70 + i * 0.78
        # staple handle: horizontal bar + two legs
        add_box_bm(bm_h, (0.30, 0.035, 0.035), (hx, sgn * 1.7825, 0.935), bevel=0.008)
        add_box_bm(bm_h, (0.035, 0.035, 0.09), (hx - 0.13, sgn * 1.7825, 0.98), bevel=0.006)
        add_box_bm(bm_h, (0.035, 0.035, 0.09), (hx + 0.13, sgn * 1.7825, 0.98), bevel=0.006)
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
DOOR_Y = 0.50
bm = bmesh.new()
add_box_bm(bm, (0.05, 0.64, 1.08), (-3.29, DOOR_Y, 1.25), bevel=0.012)
add_box_bm(bm, (0.06, 0.075, 1.08), (-3.32, DOOR_Y - 0.335, 1.25), bevel=0.008)
add_box_bm(bm, (0.06, 0.075, 1.08), (-3.32, DOOR_Y + 0.335, 1.25), bevel=0.008)
add_box_bm(bm, (0.06, 0.64, 0.09), (-3.32, DOOR_Y, 0.725), bevel=0.008)
add_box_bm(bm, (0.06, 0.64, 0.09), (-3.32, DOOR_Y, 1.775), bevel=0.008)
ramp_door = add_obj("ramp_door", bm, M_PAINT_D, (0, 0, 0), parent=ramp)

# large rounded hatch on the right half of the rear plate
HATCH_Y = -0.40
bm = bmesh.new()
add_cyl_bm(bm, 0.53, 0.055, center=(-3.305, HATCH_Y, 1.25), rot=ROT_Y, segs=28, mat_index=0, bevel=0.018)
add_cyl_bm(bm, 0.475, 0.05, center=(-3.325, HATCH_Y, 1.25), rot=ROT_Y, segs=28, mat_index=1, bevel=0.015)
add_box_bm(bm, (0.04, 0.30, 0.055), (-3.330, HATCH_Y, 1.22), bevel=0.010, mat_index=2)
for dy in (-0.28, 0.28):
    add_cyl_bm(bm, 0.035, 0.14, center=(-3.335, HATCH_Y + dy, 1.66), rot=ROT_X, segs=10, mat_index=2)
    add_cyl_bm(bm, 0.035, 0.14, center=(-3.335, HATCH_Y + dy, 0.84), rot=ROT_X, segs=10, mat_index=2)
add_obj("rear_hatch", bm, [M_PAINT_D, M_PAINT, M_STEEL_D], (0, 0, 0), parent=ramp)

# rear boxes beside the ramp
for sgn, nm in ((1, "rear_box_L"), (-1, "rear_box_R")):
    bm = bmesh.new()
    add_box_bm(bm, (0.58, 0.62, 0.92), (-3.06, sgn * 1.355, 1.35), bevel=0.025)
    add_box_bm(bm, (0.05, 0.54, 0.04), (-3.325, sgn * 1.355, 1.76), bevel=0.008, mat_index=1)
    add_box_bm(bm, (0.03, 0.10, 0.18), (-3.335, sgn * 1.355, 1.30), bevel=0.008, mat_index=1)
    add_obj(nm, bm, [M_PAINT, M_STEEL_D], (0, 0, 0), parent=hull)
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
    rl = add_obj(nm, bm, M_STEEL_D, (-3.16, sgn * 1.32, 1.86), parent=hull)
    bm = bmesh.new()
    add_box_bm(bm, (0.03, 0.10, 0.06), (0, 0, 0), bevel=0.006)
    add_obj(nm + "_lens", bm, M_ORANGE, (-3.22, sgn * 1.32, 1.86), parent=rl)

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

# towing brackets + four hanging U-shaped shackles at the rounded nose
SHACKLE_Y = (0.42, 0.70)
HALF_W, STOCK, ARM = 0.070, 0.020, 0.090
Z_EYE = 0.745
Z_ARC = Z_EYE - ARM
bm = bmesh.new()
sh_idx = 0
for sgn in (-1, 1):
    for yc0 in SHACKLE_Y:
        yc = sgn * yc0
        # bracket plate on the nose and its horizontal pin
        add_box_bm(bm, (0.08, 0.13, 0.14), (3.135, yc, Z_EYE), bevel=0.012)
        add_cyl_bm(bm, 0.024, 0.13, center=(3.205, yc, Z_EYE), rot=ROT_Y, segs=14)
        add_cyl_bm(bm, 0.030, 0.03, center=(3.145, yc, Z_EYE + 0.085), rot=ROT_Y, segs=10)
        # U-shaped shackle in the YZ plane, hanging below the bow
        bms = bmesh.new()
        bx = 3.185
        pts = [(bx, yc - HALF_W, Z_EYE + 0.006),
               (bx, yc - HALF_W, Z_ARC)]
        for k in range(1, 12):
            a = PI + PI * k / 12
            pts.append((bx, yc + HALF_W * math.cos(a), Z_ARC + HALF_W * math.sin(a)))
        pts.append((bx, yc + HALF_W, Z_ARC))
        pts.append((bx, yc + HALF_W, Z_EYE + 0.006))
        add_tube_bm(bms, pts, STOCK, segs=10)
        # eyes at the two upper arms, around the bracket pin
        for ey in (yc - HALF_W, yc + HALF_W):
            add_cyl_bm(bms, 0.031, 0.050, center=(bx, ey, Z_EYE + 0.006), rot=ROT_Y, segs=12)
        sh_idx += 1
        add_obj("shackle_%d" % sh_idx, bms, M_STEEL_D, (0, 0, 0), parent=hull)
towing_eyes = add_obj("towing_eyes", bm, M_STEEL_D, (0, 0, 0), parent=hull)

# ---------------- turret ----------------
TUR_X, TUR_Y, TUR_Z = -0.22, -0.12, 2.00
TUR_H = 0.86
def tur_half_y(z):
    if z <= 0.30:
        return 0.98 + (0.96 - 0.98) * (z / 0.30)
    if z <= 0.50:
        return 0.96 + (0.92 - 0.96) * ((z - 0.30) / 0.20)
    t = max(0.0, min(1.0, (z - 0.50) / (TUR_H - 0.50)))
    return 0.92 + (0.76 - 0.92) * t

def add_loft_bm(bm, rings, bevel=0.0, mat_index=0):
    loops = []
    for (z, x0, x1, hy) in rings:
        loops.append([bm.verts.new((x0, -hy, z)), bm.verts.new((x1, -hy, z)),
                      bm.verts.new((x1, hy, z)), bm.verts.new((x0, hy, z))])
    faces = [bm.faces.new(loops[0][::-1]), bm.faces.new(loops[-1])]
    for i in range(len(loops) - 1):
        a, b = loops[i], loops[i + 1]
        for k in range(4):
            j = (k + 1) % 4
            faces.append(bm.faces.new((a[k], a[j], b[j], b[k])))
    for f in faces:
        f.material_index = mat_index
    if bevel > 0:
        vs = set(v for lp in loops for v in lp)
        es = [e for e in bm.edges if e.verts[0] in vs and e.verts[1] in vs]
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=2, profile=0.5, affect='EDGES')
    return loops

# turret geometry is built in local coordinates around its rotation axis:
# faceted body taller than one wheel diameter, with sloping upper sides
tur_rings = [(0.00, -1.02, 0.86, 0.98), (0.30, -1.06, 1.15, 0.96),
             (0.50, -1.10, 1.08, 0.92), (TUR_H, -0.98, 0.96, 0.76)]
bm = bmesh.new()
add_loft_bm(bm, tur_rings, bevel=0.025)
turret = add_obj("turret", bm, M_PAINT, (TUR_X, TUR_Y, TUR_Z), parent=hull)

# mantlet (part of turret)
bm = bmesh.new()
add_box_bm(bm, (0.58, 0.56, 0.46), (0, 0, 0), bevel=0.025)
add_obj("mantlet", bm, M_PAINT_D, (0.58, -0.12, 2.46), parent=turret)

# gun barrel, origin at trunnion
TRUNNION = (0.45, -0.12, 2.42)
bm = bmesh.new()
add_cyl_bm(bm, 0.036, 2.25, center=(1.20, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.055, 0.55, center=(0.30, 0, 0), rot=ROT_Y, segs=16, mat_index=1)
add_cyl_bm(bm, 0.062, 0.20, center=(2.36, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.068, 0.05, center=(2.28, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.068, 0.05, center=(2.45, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
gun_barrel = add_obj("gun_barrel", bm, [M_STEEL_D, M_PAINT_D], TRUNNION, parent=turret)

# twin missile launcher folded against the left (+Y) side, overlapping the turret side
LAUNCH_LOC = (-0.05, 0.94, 2.675)
bm = bmesh.new()
add_box_bm(bm, (1.62, 0.44, 0.59), (0, 0, 0), bevel=0.03)
add_box_bm(bm, (0.06, 0.46, 0.58), (0.82, 0, 0), bevel=0.012, mat_index=1)
add_box_bm(bm, (0.06, 0.46, 0.58), (-0.82, 0, 0), bevel=0.012, mat_index=1)
# arm bracket to the turret left side
add_box_bm(bm, (0.50, 0.16, 0.12), (-0.15, -0.24, 0.12), bevel=0.012, mat_index=0)
add_box_bm(bm, (0.20, 0.16, 0.52), (-0.15, -0.24, -0.12), bevel=0.012, mat_index=0)
launcher = add_obj("launcher", bm, [M_PAINT, M_STEEL_D], LAUNCH_LOC, parent=turret)
# two tube mouths
bm = bmesh.new()
for oy in (-0.10, 0.10):
    add_cyl_bm(bm, 0.085, 0.06, center=(0.02, oy, 0), rot=ROT_Y, segs=16)
add_obj("launcher_tubes", bm, M_STEEL_D, (LAUNCH_LOC[0] + 0.82, LAUNCH_LOC[1], LAUNCH_LOC[2]), parent=launcher)
# rear tube mouths
bm = bmesh.new()
for oy in (-0.10, 0.10):
    add_cyl_bm(bm, 0.090, 0.045, center=(0, oy, 0), rot=ROT_Y, segs=16, mat_index=0)
    add_cyl_bm(bm, 0.068, 0.050, center=(-0.003, oy, 0), rot=ROT_Y, segs=16, mat_index=1)
add_obj("launcher_rear", bm, [M_STEEL_D, M_RUBBER], (LAUNCH_LOC[0] - 0.82, LAUNCH_LOC[1], LAUNCH_LOC[2]), parent=launcher)

# commander sight / raised cupola (top at 2.97)
bm = bmesh.new()
add_box_bm(bm, (0.36, 0.36, 0.05), (0, 0, 0.025), bevel=0.018)
add_cyl_bm(bm, 0.23, 0.035, center=(0, 0, 0.058), segs=22, bevel=0.01)
add_cyl_bm(bm, 0.14, 0.015, center=(0, 0, 0.080), segs=18, bevel=0.008)
add_box_bm(bm, (0.05, 0.24, 0.065), (0.185, 0, 0.060), bevel=0.01, mat_index=1)
add_obj("commander_sight", bm, [M_PAINT, M_GLASS], (-0.42, 0.12, 2.86), parent=turret)

# commander / gunner hatches
bm = bmesh.new()
add_cyl_bm(bm, 0.25, 0.05, center=(0, 0, 0.025), segs=20, bevel=0.01)
add_obj("turret_hatch_1", bm, M_PAINT, (-0.75, -0.35, 2.86), parent=turret)
bm = bmesh.new()
add_cyl_bm(bm, 0.24, 0.05, center=(0, 0, 0.025), segs=20, bevel=0.01)
add_obj("turret_hatch_2", bm, M_PAINT, (-0.55, 0.42, 2.86), parent=turret)

# smoke grenade launchers at turret front (local to turret origin)
bm = bmesh.new()
for sgn in (-1, 1):
    for j in range(3):
        rot = Matrix.Rotation(math.radians(30), 4, 'Y') @ Matrix.Rotation(math.radians(sgn * 10), 4, 'Z')
        add_cyl_bm(bm, 0.043, 0.26,
                   center=(1.14, sgn * (0.50 + j * 0.085), 0.48 + 0.015 * j),
                   rot=rot, segs=12, mat_index=0)
    add_box_bm(bm, (0.14, 0.28, 0.16),
               (1.04, sgn * 0.585, 0.42), bevel=0.012, mat_index=0)
add_obj("smoke_launchers", bm, M_STEEL_D, (TUR_X, TUR_Y, TUR_Z), parent=turret)

# rear stowage basket (local)
bm = bmesh.new()
add_box_bm(bm, (0.36, 1.18, 0.50), (-1.10, 0, 0.60), bevel=0.02)
for j in range(3):
    add_box_bm(bm, (0.38, 0.03, 0.52), (-1.10, -0.54 + j * 0.42, 0.60), bevel=0.005, mat_index=1)
add_obj("turret_stowage", bm, [M_CANVAS, M_PAINT_D], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# gunner sight box
bm = bmesh.new()
add_box_bm(bm, (0.28, 0.26, 0.085), (0, 0, 0.042), bevel=0.015)
add_box_bm(bm, (0.04, 0.18, 0.05), (0.13, 0, 0.045), bevel=0.006, mat_index=1)
add_obj("gunner_sight", bm, [M_PAINT, M_GLASS], (0.18, -0.48, 2.86), parent=turret)

# turret bolts, lifting eyes and side plates (local to turret)
bm_b = bmesh.new()
bm_p = bmesh.new()
a_side = math.atan2(0.04, 0.20)
for sgn in (-1, 1):
    rot_side = Matrix.Rotation(sgn * a_side, 4, 'X')
    add_box_bm(bm_p, (1.05, 0.035, 0.42), (-0.10, sgn * 0.965, 0.28), rot=rot_side, bevel=0.012, mat_index=0)
    add_box_bm(bm_p, (0.16, 0.012, 0.10), (-0.45, sgn * 0.985, 0.31), rot=rot_side, bevel=0.004, mat_index=1)
    rot_bolt = rot_side @ ROT_X
    for i in range(5):
        for zz in (0.18, 0.42):
            yy = tur_half_y(zz) + 0.018
            add_cyl_bm(bm_b, 0.016, 0.028, center=(-0.50 + i * 0.20, sgn * yy, zz),
                       rot=rot_bolt, segs=8)
    # lifting eyes on roof edge
    add_box_bm(bm_b, (0.05, 0.04, 0.14), (-0.85, sgn * 0.70, 0.86), bevel=0.01)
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
for (px, py, pz) in ((-0.18, -0.55, 0.885), (-0.85, -0.56, 0.885), (-0.10, 0.42, 0.885)):
    add_box_bm(bm, (0.12, 0.14, 0.09), (px, py, pz), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.025, 0.10, 0.055), (px + 0.06, py, pz + 0.005), bevel=0.004, mat_index=1)
add_obj("turret_periscopes", bm, [M_PAINT, M_GLASS], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# antenna
ANT_POS = (-0.95, -0.62, 2.86)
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
    # painted wheel disc on the outer face, inside the rubber tyre ring
    add_cyl_bm(bm, 0.245, 0.030, center=(0, 0.204 if is_left else -0.204, 0),
               rot=ROT_X, segs=26, mat_index=1, bevel=0.012)
    w = add_obj(name, bm, [M_RUBBER, M_DISC], (x, y * TRACK_Y, WHEEL_Z), parent=hull)
    # hub bolts on the outer face
    bm = bmesh.new()
    yoff = 0.222 if is_left else -0.222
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
# bottom run lies on the ground only under the road wheels and rises on a
# common tangent to the sprocket and the idler
R_RW = WHEEL_Z - 0.065   # wheel radius to track centreline at ground
R_SP = 0.33
dx_t = SPR_X - WHEEL_X[0]
dz_t = AXLE_Z - WHEEL_Z
D_t = math.hypot(dx_t, dz_t)
u_t = (dx_t / D_t, dz_t / D_t)
p_t = (u_t[1], -u_t[0])  # points down-forward
s_t = (R_RW - R_SP) / D_t
n_t = (s_t * u_t[0] + math.sqrt(1 - s_t * s_t) * p_t[0],
       s_t * u_t[1] + math.sqrt(1 - s_t * s_t) * p_t[1])
ang_t = math.degrees(math.atan2(n_t[1], n_t[0]))  # sprocket tangent angle
T_sp = (SPR_X + R_SP * n_t[0], AXLE_Z + R_SP * n_t[1])
T_rw = (WHEEL_X[0] + R_RW * n_t[0], WHEEL_Z + R_RW * n_t[1])

track_loop = []
for k in range(7):
    a = 90.0 + (ang_t - 90.0) * k / 6.0
    ar = math.radians(a)
    track_loop.append((SPR_X + R_SP * math.cos(ar), AXLE_Z + R_SP * math.sin(ar)))
for k in range(0, 3):
    a = ang_t + (-90.0 - ang_t) * k / 2.0
    ar = math.radians(a)
    track_loop.append((WHEEL_X[0] + R_RW * math.cos(ar), WHEEL_Z + R_RW * math.sin(ar)))
# flat bottom under the road wheels
track_loop.append((-WHEEL_X[0], WHEEL_Z - R_RW))
# mirror arcs and tangent to the idler at the rear
for k in range(1, 3):
    a = -90.0 + (-180.0 - ang_t + 90.0) * k / 2.0
    ar = math.radians(a)
    track_loop.append((-WHEEL_X[0] + R_RW * math.cos(ar), WHEEL_Z + R_RW * math.sin(ar)))
for k in range(8):
    a0 = -180.0 - ang_t
    a = a0 + (-270.0 - a0) * k / 7.0
    ar = math.radians(a)
    track_loop.append((IDL_X + R_SP * math.cos(ar), AXLE_Z + R_SP * math.sin(ar)))
# close top run
track_loop += [(IDL_X, AXLE_Z + R_SP), (SPR_X, AXLE_Z + R_SP)]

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

# ---------------- world-space box UVs for the generated atlas ----------------
def assign_uvs():
    bpy.context.view_layer.update()
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        me = ob.data
        if len(me.materials) == 0:
            continue
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        uv = me.uv_layers.active.data
        mw = ob.matrix_world
        nmat = mw.to_3x3()
        for poly in me.polygons:
            n = nmat @ poly.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            mi = poly.material_index
            is_disc = mi < len(me.materials) and me.materials[mi].name.startswith("paint_wheel")
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                p = mw @ me.vertices[vi].co
                if is_disc:
                    # wheel discs sample the dusty low band: ragged mud below, olive above
                    u = ((p.x + 2.0) / 4.0) % 1.0
                    v = 0.10 + 0.20 * (p.z - 0.16)
                elif ay >= ax and ay >= az:
                    u = ((p.x + 2.0) / 4.0) % 1.0
                    v = p.z / 4.0
                elif ax >= ay and ax >= az:
                    u = (p.y + 2.0) / 4.0
                    v = p.z / 4.0
                else:
                    u = ((p.x + 2.0) / 4.0) % 1.0
                    if n.z >= 0.0:
                        v = 0.80 + 0.14 * ((p.y + 2.0) / 4.0)
                    else:
                        v = 0.02 + 0.14 * ((p.y + 2.0) / 4.0)
                uv[li].uv = (u, v)

assign_uvs()

# ---------------- export ----------------
bpy.ops.export_scene.gltf(filepath="vehicle.glb", export_format='GLB', export_apply=True)
print("BUILD DONE objects:", len(bpy.data.objects))

```