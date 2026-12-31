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

# ---------------- materials & procedural textures ----------------
import numpy as np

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

# tileable smooth value noise: cu cells across width, cv cells across height
def tn(n, cu, cv, rng, nh=None):
    if nh is None:
        nh = n
    g = rng.random((cv, cu)).astype(np.float32)
    ys = np.arange(nh, dtype=np.float32) * (cv / nh)
    xs = np.arange(n, dtype=np.float32) * (cu / n)
    y0 = np.floor(ys).astype(np.int32) % cv
    y1 = (y0 + 1) % cv
    fy = ys - np.floor(ys)
    x0 = np.floor(xs).astype(np.int32) % cu
    x1 = (x0 + 1) % cu
    fx = xs - np.floor(xs)
    fy = fy * fy * (3.0 - 2.0 * fy)
    fx = fx * fx * (3.0 - 2.0 * fx)
    a = g[np.ix_(y0, x0)]; b = g[np.ix_(y0, x1)]
    c = g[np.ix_(y1, x0)]; d = g[np.ix_(y1, x1)]
    fx2 = fx[None, :]; fy2 = fy[:, None]
    return (a * (1.0 - fx2) + b * fx2) * (1.0 - fy2) + (c * (1.0 - fx2) + d * fx2) * fy2

def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def new_img(name, arr, colorspace='sRGB'):
    h, w = arr.shape[0], arr.shape[1]
    img = bpy.data.images.new(name, width=w, height=h, alpha=False)
    img.colorspace_settings.name = colorspace
    px = np.ones((h, w, 4), dtype=np.float32)
    if arr.ndim == 2:
        px[..., 0] = arr; px[..., 1] = arr; px[..., 2] = arr
    else:
        px[..., :3] = arr[..., :3]
    img.pixels.foreach_set(px.ravel())
    img.update()
    return img

def normal_map(arr, strength):
    gx = (np.roll(arr, -1, axis=1) - np.roll(arr, 1, axis=1)) * strength
    gy = (np.roll(arr, -1, axis=0) - np.roll(arr, 1, axis=0)) * strength
    nx = -gx; ny = -gy; nz = np.ones_like(arr)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / ln * 0.5 + 0.5, ny / ln * 0.5 + 0.5, nz / ln * 0.5 + 0.5], axis=-1)

def make_tex_mat(name, col_img, rough_img=None, norm_img=None, metallic=0.0, rough=0.7,
                 normal_strength=0.6, trans=0.0, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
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
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.image = col_img
    tc.extension = 'REPEAT'; tc.interpolation = 'Linear'
    nt.links.new(tc.outputs["Color"], b.inputs["Base Color"])
    if rough_img is not None:
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = rough_img
        tr.extension = 'REPEAT'; tr.interpolation = 'Linear'
        nt.links.new(tr.outputs["Color"], b.inputs["Roughness"])
    if norm_img is not None:
        tn1 = nt.nodes.new("ShaderNodeTexImage"); tn1.image = norm_img
        tn1.extension = 'REPEAT'; tn1.interpolation = 'Linear'
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(tn1.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m

# ---- paint / dirt texture layers (shared noise) ----
rng = np.random.default_rng(20240607)
W = 1024
zr = ((np.arange(W, dtype=np.float32) + 0.5) / W * 3.0)[:, None]
n_low = tn(W, 3, 3, rng)
n_panel = tn(W, 6, 4, rng)
n_med = tn(W, 14, 14, rng)
n_clump = tn(W, 24, 20, rng)
n_hi = tn(W, 64, 48, rng)
n_fine = tn(W, 170, 128, rng)
n_streak = tn(W, 90, 3, rng)
m_brown = np.array([0.47, 0.40, 0.30], dtype=np.float32)
m_dark = np.array([0.37, 0.32, 0.24], dtype=np.float32)
m_grey = np.array([0.51, 0.48, 0.41], dtype=np.float32)
t_mud = np.clip(n_med * 1.25 - 0.12, 0.0, 1.0)[..., None]
t_grey = sstep(0.50, 0.85, n_low)[..., None]
mud_col_base = (m_brown * (1.0 - t_mud) + m_dark * t_mud) * (1.0 - t_grey * 0.5) + m_grey * t_grey * 0.5
mud_col_base *= (0.85 + 0.30 * n_fine[..., None])
dust_col_base = np.array([0.51, 0.47, 0.38], dtype=np.float32) * (0.86 + 0.28 * n_fine[..., None])

def paint_layers(base, dust_scale=1.0, mud_scale=1.0, fade=True):
    col = np.broadcast_to(np.array(base, dtype=np.float32), (W, W, 3)).copy()
    vv = 1.0 + 0.09 * (n_low - 0.5) + 0.07 * (n_panel - 0.5) + 0.04 * (n_med - 0.5)
    col *= vv[..., None]
    col[..., 1] += 0.024 * (n_low - 0.5) + 0.014 * (n_panel - 0.5)
    col[..., 2] += 0.020 * (n_med - 0.5)
    if fade:
        fd = sstep(1.25, 2.75, zr)[..., None]
        col = col * (1.0 + 0.10 * fd) + np.array([0.015, 0.015, 0.012], dtype=np.float32) * fd
    streak = sstep(0.66, 0.94, n_streak) * sstep(1.9, 0.55, zr) * 0.11
    col *= (1.0 - streak[..., None])
    chip = np.clip(sstep(0.86, 0.95, n_fine) * 0.55 + sstep(0.78, 0.92, n_hi) * 0.25, 0.0, 1.0) * 0.30
    col = col * (1.0 + 0.28 * chip[..., None]) + np.array([0.04, 0.04, 0.035], dtype=np.float32) * chip[..., None]
    dust_h = sstep(0.98, 0.72, zr)
    dval = dust_h * dust_scale * 1.25 + (n_clump - 0.5) * 0.75 + (n_med - 0.5) * 0.35 - 0.22
    dust = sstep(0.18, 0.72, dval) * (0.55 + 0.45 * sstep(0.0, 0.55, n_hi))
    col = col * (1.0 - dust[..., None] * 0.82) + dust_col_base * dust[..., None] * 0.82
    mud_h = sstep(0.90, 0.68, zr)
    mval = mud_h * mud_scale * 1.35 + (n_clump - 0.5) * 0.95 + (n_hi - 0.5) * 0.55 - 0.28
    mud = sstep(0.25, 0.68, mval)
    col = col * (1.0 - mud[..., None]) + mud_col_base * mud[..., None]
    col = np.clip(col, 0.0, 1.0)
    rough = np.full((W, W), 0.72, dtype=np.float32) + 0.10 * (n_med - 0.5) + 0.06 * (n_hi - 0.5)
    rough = rough * (1.0 - dust * 0.85) + 0.88 * dust * 0.85
    rough = rough * (1.0 - mud) + 0.96 * mud
    rough = np.clip(rough - chip * 0.12, 0.38, 0.98)
    hgt = 0.30 * n_med + 0.22 * n_hi + 0.12 * n_fine + mud * (0.40 * n_clump + 0.35 * n_hi)
    return col.astype(np.float32), rough.astype(np.float32), hgt

paint_base, paint_rough, paint_hgt = paint_layers((0.380, 0.390, 0.297))
paint_dark, _, _ = paint_layers((0.248, 0.257, 0.194), dust_scale=1.05, mud_scale=1.05)
paint_worn, _, _ = paint_layers((0.425, 0.437, 0.332), dust_scale=0.9, mud_scale=0.9)
canvas_base, _, _ = paint_layers((0.335, 0.345, 0.265), dust_scale=0.8, mud_scale=0.8)
img_paint = new_img("paint_basecolor", paint_base, 'sRGB')
img_paint_d = new_img("paint_dark_basecolor", paint_dark, 'sRGB')
img_paint_w = new_img("paint_worn_basecolor", paint_worn, 'sRGB')
img_canvas = new_img("canvas_basecolor", canvas_base, 'sRGB')
img_paint_rough = new_img("paint_roughness", paint_rough, 'Non-Color')
img_paint_norm = new_img("paint_normal", normal_map(paint_hgt, 3.5), 'Non-Color')

# ---- rubber (tyres) ----
WR = 512
zr2 = ((np.arange(WR, dtype=np.float32) + 0.5) / WR * 3.0)[:, None]
r_c = tn(WR, 20, 18, rng); r_m = tn(WR, 12, 12, rng); r_f = tn(WR, 80, 64, rng)
rt_mud_h = sstep(0.74, 0.52, zr2)
rt_mval = rt_mud_h * 1.45 + (r_c - 0.5) * 0.9 + (r_f - 0.5) * 0.5 - 0.20
rt_mud = sstep(0.25, 0.68, rt_mval)
rt_dust_h = sstep(1.05, 0.80, zr2)
rt_dust = sstep(0.25, 0.75, rt_dust_h + (r_m - 0.5) * 0.5) * 0.35
rub_base = np.broadcast_to(np.array([0.115, 0.115, 0.115], dtype=np.float32), (WR, WR, 3)).copy()
rub_base *= (0.85 + 0.3 * r_m[..., None])
rm_t = np.clip(r_m * 1.2 - 0.1, 0.0, 1.0)[..., None]
rmud = (m_brown * (1.0 - rm_t) + m_dark * rm_t) * (0.85 + 0.30 * r_f[..., None])
rub = rub_base * (1.0 - rt_dust[..., None]) + dust_col_base[:WR, :WR] * rt_dust[..., None] * 0.6
rub = rub * (1.0 - rt_mud[..., None]) + rmud * rt_mud[..., None]
rub = np.clip(rub, 0.0, 1.0).astype(np.float32)
rub_rough = np.clip(0.90 + 0.06 * rt_mud + 0.04 * (r_f - 0.5), 0.80, 0.98).astype(np.float32)
rub_hgt = rt_mud * (0.4 * r_c + 0.3 * r_f)
img_rub = new_img("rubber_basecolor", rub, 'sRGB')
img_rub_rough = new_img("rubber_roughness", rub_rough, 'Non-Color')
img_rub_norm = new_img("rubber_normal", normal_map(rub_hgt, 3.0), 'Non-Color')

# ---- steel (track links, sprocket, bolts) ----
st_c = tn(WR, 22, 20, rng); st_m = tn(WR, 10, 10, rng); st_f = tn(WR, 78, 64, rng)
st_base = np.broadcast_to(np.array([0.175, 0.175, 0.160], dtype=np.float32), (WR, WR, 3)).copy()
st_base *= (0.80 + 0.40 * st_m[..., None])
rust = sstep(0.55, 0.85, st_c)[..., None] * 0.45
st_base = st_base * (1.0 - rust) + np.array([0.30, 0.18, 0.10], dtype=np.float32) * rust
st_dust_h = sstep(1.35, 0.85, zr2)
st_dust = sstep(0.20, 0.72, st_dust_h * 1.1 + (st_c - 0.5) * 0.6 - 0.20) * 0.75
st_mud_h = sstep(1.18, 0.92, zr2)
st_mval = st_mud_h * 1.5 + (st_c - 0.5) * 0.95 + (st_f - 0.5) * 0.55 - 0.25
st_mud = sstep(0.25, 0.68, st_mval)
st_t = np.clip(st_m * 1.2 - 0.1, 0.0, 1.0)[..., None]
stmud = (m_brown * (1.0 - st_t) + m_dark * st_t) * (0.85 + 0.30 * st_f[..., None])
st = st_base * (1.0 - st_dust[..., None]) + dust_col_base[:WR, :WR] * st_dust[..., None]
st = st * (1.0 - st_mud[..., None]) + stmud * st_mud[..., None]
st = np.clip(st, 0.0, 1.0).astype(np.float32)
st_rough = np.clip(0.46 + 0.38 * st_dust + 0.12 * st_mud + 0.08 * (st_f - 0.5), 0.35, 0.96).astype(np.float32)
st_hgt = st_mud * (0.4 * st_c + 0.3 * st_f)
img_steel = new_img("steel_basecolor", st, 'sRGB')
img_steel_rough = new_img("steel_roughness", st_rough, 'Non-Color')
img_steel_norm = new_img("steel_normal", normal_map(st_hgt, 3.0), 'Non-Color')

# ---- mud (track pads) ----
mu_c = tn(WR, 18, 18, rng); mu_m = tn(WR, 7, 7, rng); mu_f = tn(WR, 70, 70, rng)
mu_t = np.clip(mu_m * 1.25 - 0.12, 0.0, 1.0)[..., None]
mud = (m_brown * (1.0 - mu_t) + m_dark * mu_t) * (0.82 + 0.36 * mu_f[..., None])
mud = np.clip(mud, 0.0, 1.0).astype(np.float32)
mud_rough = np.clip(0.92 + 0.06 * mu_c + 0.04 * (mu_f - 0.5), 0.85, 0.99).astype(np.float32)
img_mud = new_img("mud_basecolor", mud, 'sRGB')
img_mud_rough = new_img("mud_roughness", mud_rough, 'Non-Color')
img_mud_norm = new_img("mud_normal", normal_map(mu_c * 0.6 + mu_f * 0.4, 2.5), 'Non-Color')

M_PAINT   = make_tex_mat("paint_olive",  img_paint, img_paint_rough, img_paint_norm, 0.0, 0.74, 0.6)
M_PAINT_D = make_tex_mat("paint_dark",   img_paint_d, img_paint_rough, img_paint_norm, 0.0, 0.78, 0.6)
M_PAINT_W = make_tex_mat("paint_worn",   img_paint_w, img_paint_rough, img_paint_norm, 0.0, 0.66, 0.6)
M_RUBBER  = make_tex_mat("rubber",       img_rub, img_rub_rough, img_rub_norm, 0.0, 0.92, 0.5)
M_STEEL   = make_mat("bare_steel",     (0.42, 0.41, 0.38),    0.90, 0.42)
M_STEEL_D = make_tex_mat("steel_dark", img_steel, img_steel_rough, img_steel_norm, 0.35, 0.50, 0.5)
M_GLASS   = make_mat("glass",          (0.55, 0.68, 0.72),    0.0, 0.06, trans=0.6)
M_ORANGE  = make_mat("lens_orange",    (1.0, 0.22, 0.02),     0.0, 0.18, emit=(0.25, 0.04, 0.0))
M_WHITE   = make_mat("lens_white",     (0.92, 0.92, 0.85),    0.0, 0.10)
M_MUD     = make_tex_mat("mud",       img_mud, img_mud_rough, img_mud_norm, 0.0, 0.95, 0.5)
M_CANVAS  = make_tex_mat("stowage",   img_canvas, img_paint_rough, img_paint_norm, 0.0, 0.86, 0.6)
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

def add_prism_x_bm(bm, prof_yz, x0, x1, bevel=0.0, mat_index=0):
    n = len(prof_yz)
    vf = [bm.verts.new((x0, y, z)) for y, z in prof_yz]
    vb = [bm.verts.new((x1, y, z)) for y, z in prof_yz]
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

def add_tube_bm(bm, path, r, segs=10, mat_index=0):
    n = len(path)
    rings = []
    prev_n = None
    for i, p in enumerate(path):
        if i == 0:
            t = path[1] - path[0]
        elif i == n - 1:
            t = path[-1] - path[-2]
        else:
            t = path[i + 1] - path[i - 1]
        t.normalize()
        if prev_n is None:
            ref = Vector((0.0, 0.0, 1.0))
            if abs(t.dot(ref)) > 0.9:
                ref = Vector((1.0, 0.0, 0.0))
            nvec = ref - t * ref.dot(t)
        else:
            nvec = prev_n - t * prev_n.dot(t)
        nvec.normalize()
        prev_n = nvec
        bvec = t.cross(nvec)
        ring = []
        for k in range(segs):
            a = 2 * PI * k / segs
            ring.append(bm.verts.new(p + (nvec * math.cos(a) + bvec * math.sin(a)) * r))
        rings.append(ring)
    for i in range(n - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(segs):
            k2 = (k + 1) % segs
            f = bm.faces.new((a[k], a[k2], b[k2], b[k]))
            f.material_index = mat_index
    f0 = bm.faces.new(rings[0][::-1]); f0.material_index = mat_index
    f1 = bm.faces.new(rings[-1]); f1.material_index = mat_index

def rounded_rect_prof(x0, x1, z0, z1, r, n=4):
    pts = []
    corners = [(x1 - r, z0 + r, -90, 0), (x1 - r, z1 - r, 0, 90),
               (x0 + r, z1 - r, 90, 180), (x0 + r, z0 + r, 180, 270)]
    for cx, cz, a0, a1 in corners:
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts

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
ROOF_Z = 1.84
SP_Z0, SP_Z1 = 0.98, 1.82
# recessed side grille opening in the upper side armour
GX0, GX1, GZ0, GZ1 = 0.28, 1.04, 1.04, 1.64
GY_CAV = 1.60
hull_prof = [(-3.22, 0.45), (2.40, 0.45), (2.85, 0.50), (3.05, 0.62),
             (3.12, 0.78), (3.08, 0.92), (1.42, ROOF_Z), (-3.22, ROOF_Z)]
bm = bmesh.new()
add_prism_bm(bm, hull_prof, 2 * HALF_TUB, 0.0, bevel=0.03)
# upper sponsons above the tracks, split around the grille pocket
SPX0, SPX1 = -3.205, 1.345
SPY0, SPY1 = 0.895, 1.745
SPZ0, SPZ1 = SP_Z0, SP_Z1
for s in (-1, 1):
    yc = s * 1.32
    # left (rear) and right (front) full-height pieces
    add_box_bm(bm, (GX0 - SPX0, 0.85, SPZ1 - SPZ0),
               ((SPX0 + GX0) / 2, yc, (SPZ0 + SPZ1) / 2), bevel=0.02)
    add_box_bm(bm, (SPX1 - GX1, 0.85, SPZ1 - SPZ0),
               ((GX1 + SPX1) / 2, yc, (SPZ0 + SPZ1) / 2), bevel=0.02)
    xm = (GX0 + GX1) / 2
    # below and above the pocket
    add_box_bm(bm, (GX1 - GX0, 0.85, GZ0 - SPZ0),
               (xm, yc, (SPZ0 + GZ0) / 2), bevel=0.02)
    add_box_bm(bm, (GX1 - GX0, 0.85, SPZ1 - GZ1),
               (xm, yc, (GZ1 + SPZ1) / 2), bevel=0.02)
    # material behind the pocket, from inner face to the pocket back wall
    ym = s * ((SPY0 + GY_CAV) / 2)
    add_box_bm(bm, (GX1 - GX0, GY_CAV - SPY0, GZ1 - GZ0),
               (xm, ym, (GZ0 + GZ1) / 2), bevel=0.02)
hull = add_obj("hull", bm, M_PAINT, (0, 0, 0))

# upper side armour panels (part of hull), chamfered at the front top corner,
# built around the recessed grille opening
armor_A = [(-3.10, 0.98), (GX0, 0.98), (GX0, SP_Z1), (-3.10, SP_Z1)]
armor_B = [(GX1, 0.98), (1.62, 0.98), (1.62, 1.38), (1.08, SP_Z1), (GX1, SP_Z1)]
armor_C = [(GX0, 0.98), (GX1, 0.98), (GX1, GZ0), (GX0, GZ0)]
armor_D = [(GX0, GZ1), (GX1, GZ1), (GX1, SP_Z1), (GX0, SP_Z1)]
bm = bmesh.new()
for s in (-1, 1):
    for prof in (armor_A, armor_B, armor_C, armor_D):
        add_prism_bm(bm, prof, 0.10, s * 1.72, bevel=0.018)
hull_armor = add_obj("hull_side_armor", bm, M_PAINT, (0, 0, 0), parent=hull)

# recessed louvered side grilles
gxm = (GX0 + GX1) / 2
gzm = (GZ0 + GZ1) / 2
for s, nm in ((1, "side_grille_L"), (-1, "side_grille_R")):
    bm_g = bmesh.new()
    # dark liner: back plate and four cavity walls
    add_box_bm(bm_g, (GX1 - GX0, 0.03, GZ1 - GZ0), (gxm, s * 1.615, gzm), bevel=0.004, mat_index=1)
    add_box_bm(bm_g, (GX1 - GX0, 0.14, 0.025), (gxm, s * 1.70, GZ1 - 0.0125), bevel=0.004, mat_index=1)
    add_box_bm(bm_g, (GX1 - GX0, 0.14, 0.025), (gxm, s * 1.70, GZ0 + 0.0125), bevel=0.004, mat_index=1)
    add_box_bm(bm_g, (0.025, 0.14, GZ1 - GZ0), (GX0 + 0.0125, s * 1.70, gzm), bevel=0.004, mat_index=1)
    add_box_bm(bm_g, (0.025, 0.14, GZ1 - GZ0), (GX1 - 0.0125, s * 1.70, gzm), bevel=0.004, mat_index=1)
    # seven horizontal slats set ~10 cm behind the outer face (y = 1.77)
    slat_len = (GX1 - GX0) - 0.08
    slat_h = 0.055
    slat_gap = ((GZ1 - GZ0 - 0.06) - slat_h) / 6.0
    rot_slat = Matrix.Rotation(math.radians(s * 22), 4, 'X')
    for j in range(7):
        zc = GZ0 + 0.03 + slat_h / 2 + j * (slat_h + slat_gap)
        add_box_bm(bm_g, (slat_len, 0.035, slat_h), (gxm, s * 1.675, zc),
                   rot=rot_slat, bevel=0.004, mat_index=2)
    # outer frame rim around the opening
    add_box_bm(bm_g, (GX1 - GX0 + 0.10, 0.03, 0.045), (gxm, s * 1.78, GZ1 + 0.0175),
               bevel=0.008, mat_index=0)
    add_box_bm(bm_g, (GX1 - GX0 + 0.10, 0.03, 0.045), (gxm, s * 1.78, GZ0 - 0.0175),
               bevel=0.008, mat_index=0)
    add_box_bm(bm_g, (0.045, 0.03, GZ1 - GZ0 + 0.10), (GX0 - 0.0175, s * 1.78, gzm),
               bevel=0.008, mat_index=0)
    add_box_bm(bm_g, (0.045, 0.03, GZ1 - GZ0 + 0.10), (GX1 + 0.0175, s * 1.78, gzm),
               bevel=0.008, mat_index=0)
    # frame corner bolts
    for bx in (GX0 - 0.0175, GX1 + 0.0175):
        for bz in (GZ0 - 0.0175, GZ1 + 0.0175):
            add_cyl_bm(bm_g, 0.014, 0.018, center=(bx, s * 1.795, bz), rot=ROT_X, segs=8, mat_index=1)
    add_obj(nm, bm_g, [M_PAINT, M_STEEL_D, M_PAINT_D], (0, 0, 0), parent=hull_armor)

# bolts and panel seams on the upper side armour
bm_b = bmesh.new()
bm_s = bmesh.new()
for s in (-1, 1):
    for i in range(11):
        bx = -2.95 + i * 0.43
        if not (GX0 - 0.02 < bx < GX1 + 0.02):
            add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * 1.785, 1.10), rot=ROT_X, segs=8)
    for i in range(10):
        bx = -2.95 + i * 0.43
        add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * 1.785, 1.70), rot=ROT_X, segs=8)
    for i in range(1, 6):
        sx = -2.95 + i * 0.86
        if not (GX0 - 0.05 < sx < GX1 + 0.05):
            add_box_bm(bm_s, (0.025, 0.012, 0.78), (sx, s * 1.773, 1.40), bevel=0.004, mat_index=0)
add_obj("side_armour_bolts", bm_b, M_STEEL_D, (0, 0, 0), parent=hull_armor)
add_obj("side_armour_seams", bm_s, M_PAINT_D, (0, 0, 0), parent=hull_armor)

# front sloped plate armour tiles (two blocks) + bolts
SLOPE_X0, SLOPE_Z0 = 1.42, ROOF_Z
slope_dx, slope_dz = 3.08 - SLOPE_X0, 0.92 - SLOPE_Z0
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
tile_w, tile_l, tile_t = 0.275, 0.275, 0.022
for r in range(5):
    for c in range(4):
        for sgn in (-1, 1):
            s = 0.27 + r * 0.29
            y = sgn * (0.20 + c * 0.29)
            px, pz = slope_point(s, tile_t / 2)
            add_box_bm(bm_tiles, (tile_l, tile_w, tile_t), (px, y, pz), rot=ROT_SLOPE, bevel=0.004)
            for ox in (-0.10, 0.10):
                for oy in (-0.105, 0.105):
                    bx, bz = slope_point(s + ox, tile_t + 0.008)
                    add_cyl_bm(bm_bolts, 0.013, 0.018,
                               center=(bx, y + oy, bz), rot=ROT_SLOPE, segs=8)
hull_tiles = add_obj("front_armour_tiles", bm_tiles, M_PAINT, (0, 0, 0), parent=hull)
hull_tile_bolts = add_obj("front_tile_bolts", bm_bolts, M_STEEL_D, (0, 0, 0), parent=hull)

# lower side skirts with handles and a muddy lower edge
for sgn, nm in ((1, "skirt_L"), (-1, "skirt_R")):
    bm = bmesh.new()
    add_box_bm(bm, (4.72, 0.07, 0.32), (-0.75, sgn * 1.745, 0.84), bevel=0.018)
    add_box_bm(bm, (4.72, 0.066, 0.10), (-0.75, sgn * 1.746, 0.73), bevel=0.008, mat_index=0)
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

# front mudguards: one curved fender hugging the front sprocket
MG_A0, MG_A1 = 95.0, -15.0
MG_RO, MG_RI = 0.48, 0.43
mg_n = 9
mg_out = []
mg_in = []
for i in range(mg_n + 1):
    a = math.radians(MG_A0 + (MG_A1 - MG_A0) * i / mg_n)
    mg_out.append((SPR_X + MG_RO * math.cos(a), AXLE_Z + MG_RO * math.sin(a)))
    mg_in.append((SPR_X + MG_RI * math.cos(a), AXLE_Z + MG_RI * math.sin(a)))
mg_prof = mg_out + mg_in[::-1]
for sgn, nm in ((1, "mudguard_L"), (-1, "mudguard_R")):
    bm = bmesh.new()
    add_prism_bm(bm, mg_prof, 0.60, sgn * 1.33, bevel=0.022)
    add_obj(nm, bm, [M_PAINT, M_MUD], (0, 0, 0), parent=hull, smooth=True)

# driver hatch (front left roof)
bm = bmesh.new()
add_cyl_bm(bm, 0.275, 0.13, center=(0, 0, 0.045), segs=24, bevel=0.012)
add_box_bm(bm, (0.30, 0.36, 0.055), (0.0, 0.0, 0.125), bevel=0.012)
driver_hatch = add_obj("driver_hatch", bm, M_PAINT, (1.12, 0.60, ROOF_Z), parent=hull)

# engine deck grilles on the right front roof
bm = bmesh.new()
for gy in (-0.38, -0.78):
    add_box_bm(bm, (0.52, 0.30, 0.045), (1.20, gy, ROOF_Z + 0.01), bevel=0.01)
    for j in range(5):
        add_box_bm(bm, (0.025, 0.27, 0.025), (1.00 + j * 0.10, gy, ROOF_Z + 0.045), bevel=0.004)
engine_grilles = add_obj("engine_grilles", bm, M_STEEL_D, (0, 0, 0), parent=hull)

# rear troop-compartment roof vent grille
bm = bmesh.new()
add_box_bm(bm, (1.10, 0.90, 0.05), (-2.40, 0.0, ROOF_Z + 0.02), bevel=0.012)
for j in range(7):
    add_box_bm(bm, (0.98, 0.035, 0.030), (-2.40, -0.33 + j * 0.11, ROOF_Z + 0.055), bevel=0.006)
for sgn in (-1, 1):
    add_box_bm(bm, (0.22, 0.05, 0.06), (-2.40, sgn * 0.50, ROOF_Z + 0.03), bevel=0.012)
add_obj("rear_deck_grille", bm, M_STEEL_D, (0, 0, 0), parent=hull)

# rear ramp with door
ramp_prof = [(-3.30, 0.55), (-3.16, 0.55), (-3.14, 1.65), (-3.27, 1.68)]
bm = bmesh.new()
add_prism_bm(bm, ramp_prof, 1.82, 0.0, bevel=0.02)
ramp = add_obj("ramp", bm, M_PAINT, (0, 0, 0), parent=hull)
# rectangular door on the left (+Y) half of the ramp
bm = bmesh.new()
add_box_bm(bm, (0.05, 0.62, 0.90), (-3.30, 0.50, 1.15), bevel=0.012)
ramp_door = add_obj("ramp_door", bm, M_PAINT_D, (0, 0, 0), parent=ramp)
# large closed circular hatch on the right (-Y) half of the rear plate
bm = bmesh.new()
add_cyl_bm(bm, 0.44, 0.06, center=(-3.30, -0.45, 1.15), rot=ROT_Y, segs=32, mat_index=0)
add_cyl_bm(bm, 0.37, 0.075, center=(-3.315, -0.45, 1.15), rot=ROT_Y, segs=32, mat_index=1)
add_box_bm(bm, (0.02, 0.16, 0.045), (-3.355, -0.62, 1.00), bevel=0.006, mat_index=0)
rear_hatch = add_obj("rear_hatch", bm, [M_PAINT, M_PAINT_D], (0, 0, 0), parent=ramp)
# ramp hardware: hinges, handle, mud band, rear lights
bm = bmesh.new()
for z in (0.80, 1.50):
    add_cyl_bm(bm, 0.028, 0.16, center=(-3.33, 0.84, z), segs=10)
add_box_bm(bm, (0.04, 0.30, 0.035), (-3.335, 0.50, 1.03), bevel=0.008)
add_box_bm(bm, (0.05, 1.50, 0.16), (-3.31, 0.0, 0.63), bevel=0.01, mat_index=0)
add_obj("ramp_hardware", bm, [M_STEEL_D, M_MUD], (0, 0, 0), parent=ramp)
# large armoured rear boxes flanking the ramp, chamfered top outer corner
RX0, RX1 = -3.36, -2.78
for sgn, nm in ((1, "rear_box_L"), (-1, "rear_box_R")):
    prof = [(sgn * 0.96, 0.62), (sgn * 1.58, 0.62), (sgn * 1.58, 1.28),
            (sgn * 1.40, 1.42), (sgn * 0.96, 1.42)]
    if sgn < 0:
        prof = prof[::-1]
    bm = bmesh.new()
    add_prism_x_bm(bm, prof, RX0, RX1, bevel=0.018)
    add_obj(nm, bm, [M_PAINT, M_MUD], (0, 0, 0), parent=hull)
for sgn, nm in ((1, "rear_light_L"), (-1, "rear_light_R")):
    bm = bmesh.new()
    add_box_bm(bm, (0.10, 0.16, 0.10), (0, 0, 0), bevel=0.012)
    rl = add_obj(nm, bm, M_STEEL_D, (-3.10, sgn * 1.35, 1.51), parent=hull)
    bm = bmesh.new()
    add_box_bm(bm, (0.03, 0.10, 0.06), (0, 0, 0), bevel=0.006)
    add_obj(nm + "_lens", bm, M_ORANGE, (-3.155, sgn * 1.35, 1.51), parent=rl)

# headlight clusters in open boxes
HL_POS = (2.34, 1.46, 1.50)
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

# rounded steel U-shackles hanging down and forward from tow brackets on the nose
SH_ALPHA = math.radians(18.0)
SH_TOP_X, SH_TOP_Z = 3.165, 0.855
SH_W = 0.16
SH_RC = SH_W / 2
SH_L = 0.14
SH_TUBE_R = 0.018
sh_e1 = Vector((0.0, 1.0, 0.0))
sh_e2 = Vector((math.sin(SH_ALPHA), 0.0, -math.cos(SH_ALPHA)))
for nm, sy in (("shackle_1", 0.46), ("shackle_2", 0.69),
               ("shackle_3", -0.46), ("shackle_4", -0.69)):
    top = Vector((SH_TOP_X, sy, SH_TOP_Z))
    def uv(u, v, top=top):
        return top + sh_e1 * u + sh_e2 * v
    path = []
    for i in range(3):
        path.append(uv(-SH_RC, SH_L * i / 2.0))
    nseg = 10
    for j in range(1, nseg):
        a = math.pi + math.pi * j / nseg
        path.append(uv(SH_RC * math.cos(a), SH_L + SH_RC * math.sin(a)))
    path.append(uv(SH_RC, SH_L))
    path.append(uv(SH_RC, SH_L / 2.0))
    path.append(uv(SH_RC, 0.0))
    bm = bmesh.new()
    # tow bracket block on the nose
    add_box_bm(bm, (0.08, 0.11, 0.09), (3.118, sy, 0.87), bevel=0.012, mat_index=1)
    # pin through the shackle eyes
    add_cyl_bm(bm, 0.017, 0.18, center=(SH_TOP_X, sy, SH_TOP_Z), rot=ROT_X, segs=12, mat_index=0)
    # U-shaped bow
    add_tube_bm(bm, path, SH_TUBE_R, segs=10, mat_index=1)
    add_obj(nm, bm, [M_STEEL_D, M_PAINT_W], (0, 0, 0), parent=hull)

# ---------------- turret ----------------
TUR_X, TUR_Y, TUR_Z = -0.22, -0.12, ROOF_Z - 0.02
TUR_H = 0.88
TUR_TOP = TUR_Z + TUR_H
# turret geometry is built in local coordinates around its rotation axis
tur_prof = [(-0.98, 0.00), (0.84, 0.00), (0.98, 0.14), (0.94, 0.72),
            (0.78, TUR_H), (-0.86, TUR_H), (-1.00, 0.58)]
bm = bmesh.new()
add_prism_bm(bm, tur_prof, 1.68, 0.0, bevel=0.025)
# turret side cheeks / tall boxy shoulder slabs
add_box_bm(bm, (1.25, 0.10, 0.80), (-0.06, 0.83, 0.44), bevel=0.02)
add_box_bm(bm, (1.25, 0.10, 0.80), (-0.06, -0.83, 0.44), bevel=0.02)
turret = add_obj("turret", bm, M_PAINT, (TUR_X, TUR_Y, TUR_Z), parent=hull)

# mantlet (part of turret)
bm = bmesh.new()
add_box_bm(bm, (0.42, 0.52, 0.30), (0, 0, 0), bevel=0.025)
add_obj("mantlet", bm, M_PAINT_D, (0.42, -0.12, 2.42), parent=turret)

# gun barrel, origin at trunnion
TRUNNION = (0.45, -0.12, 2.42)
bm = bmesh.new()
add_cyl_bm(bm, 0.030, 1.41, center=(0.705, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.045, 0.34, center=(0.17, 0, 0), rot=ROT_Y, segs=16, mat_index=1)
add_cyl_bm(bm, 0.052, 0.20, center=(1.53, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.056, 0.035, center=(1.46, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.056, 0.035, center=(1.60, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
gun_barrel = add_obj("gun_barrel", bm, [M_STEEL_D, M_PAINT_D], TRUNNION, parent=turret)

# twin missile launcher folded on the left (+Y) side: tall rounded box
LAUNCH_LOC = (-0.28, 0.99, 2.35)
bm = bmesh.new()
laprof = rounded_rect_prof(-0.56, 0.56, -0.36, 0.36, 0.08, n=4)
add_prism_bm(bm, laprof, 0.42, 0.0, bevel=0.012)
# front lid plate
add_box_bm(bm, (0.07, 0.44, 0.74), (0.545, 0, 0), bevel=0.012, mat_index=0)
launcher = add_obj("launcher", bm, [M_PAINT_D, M_STEEL_D], LAUNCH_LOC, parent=turret)
# two tube mouths
bm = bmesh.new()
for oy in (-0.075, 0.075):
    add_cyl_bm(bm, 0.062, 0.06, center=(0.05, oy, 0), rot=ROT_Y, segs=16)
add_obj("launcher_tubes", bm, M_STEEL_D, (LAUNCH_LOC[0] + 0.57, LAUNCH_LOC[1], LAUNCH_LOC[2]), parent=launcher)
# rear tube mouths and mounting bracket under the box
bm = bmesh.new()
for oy in (-0.075, 0.075):
    add_cyl_bm(bm, 0.068, 0.045, center=(0, oy, 0), rot=ROT_Y, segs=16, mat_index=0)
    add_cyl_bm(bm, 0.050, 0.050, center=(0.003, oy, 0), rot=ROT_Y, segs=16, mat_index=1)
add_box_bm(bm, (0.62, 0.42, 0.09), (0.28, 0, -0.405), bevel=0.012, mat_index=0)
add_obj("launcher_rear", bm, [M_STEEL_D, M_RUBBER], (LAUNCH_LOC[0] - 0.57, LAUNCH_LOC[1], LAUNCH_LOC[2]), parent=launcher)

# commander sight / raised cupola (top at 2.97)
bm = bmesh.new()
add_box_bm(bm, (0.38, 0.38, 0.16), (0, 0, 0.08), bevel=0.02)
add_cyl_bm(bm, 0.23, 0.14, center=(0, 0, 0.19), segs=22, bevel=0.012)
add_cyl_bm(bm, 0.14, 0.028, center=(0, 0, 0.256), segs=18, bevel=0.008)
add_box_bm(bm, (0.06, 0.26, 0.12), (0.20, 0, 0.19), bevel=0.01, mat_index=1)
add_obj("commander_sight", bm, [M_PAINT, M_GLASS], (-0.42, 0.12, TUR_TOP), parent=turret)

# commander / gunner hatches
bm = bmesh.new()
add_cyl_bm(bm, 0.25, 0.12, center=(0, 0, 0.04), segs=20, bevel=0.012)
add_obj("turret_hatch_1", bm, M_PAINT, (-0.82, -0.38, TUR_TOP), parent=turret)
bm = bmesh.new()
add_cyl_bm(bm, 0.24, 0.12, center=(0, 0, 0.04), segs=20, bevel=0.012)
add_obj("turret_hatch_2", bm, M_PAINT, (-0.55, 0.40, TUR_TOP), parent=turret)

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
add_box_bm(bm, (0.34, 1.18, 0.42), (-1.06, 0, 0.50), bevel=0.02)
for j in range(3):
    add_box_bm(bm, (0.36, 0.03, 0.44), (-1.06, -0.54 + j * 0.42, 0.50), bevel=0.005, mat_index=1)
add_obj("turret_stowage", bm, [M_CANVAS, M_PAINT_D], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# gunner sight box
bm = bmesh.new()
add_box_bm(bm, (0.28, 0.26, 0.22), (0, 0, 0.11), bevel=0.015)
add_box_bm(bm, (0.04, 0.18, 0.12), (0.13, 0, 0.12), bevel=0.006, mat_index=1)
add_obj("gunner_sight", bm, [M_PAINT, M_GLASS], (0.18, -0.48, TUR_TOP), parent=turret)

# turret bolts, lifting eyes and side plates (local to turret)
bm_b = bmesh.new()
bm_p = bmesh.new()
for sgn in (-1, 1):
    sy = sgn * 0.855
    add_box_bm(bm_p, (0.95, 0.035, 0.78), (-0.10, sy, 0.47), bevel=0.012, mat_index=0)
    add_box_bm(bm_p, (0.16, 0.012, 0.10), (-0.45, sy + sgn * 0.022, 0.50), bevel=0.004, mat_index=1)
    for i in range(5):
        for zz in (0.24, 0.72):
            add_cyl_bm(bm_b, 0.016, 0.028, center=(-0.50 + i * 0.20, sy + sgn * 0.018, zz),
                       rot=ROT_X, segs=8)
    # lifting eyes on roof edge
    add_box_bm(bm_b, (0.05, 0.04, 0.14), (-0.85, sgn * 0.74, 0.91), bevel=0.01)
add_obj("turret_bolts", bm_b, M_STEEL_D, (TUR_X, TUR_Y, TUR_Z), parent=turret)
add_obj("turret_side_plates", bm_p, [M_PAINT, M_MARK], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# driver periscopes in front of the hatch
bm = bmesh.new()
for oy in (-0.16, 0.0, 0.16):
    add_box_bm(bm, (0.10, 0.11, 0.09), (0, oy, 0), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.025, 0.085, 0.06), (0.05, oy, 0.005), bevel=0.004, mat_index=1)
add_obj("driver_periscopes", bm, [M_PAINT, M_GLASS], (1.40, 0.62, ROOF_Z + 0.04), parent=hull)

# turret roof periscopes
bm = bmesh.new()
for (px, py, pz) in ((-0.18, -0.55, 0.92), (-0.85, -0.56, 0.92), (-0.10, 0.42, 0.92)):
    add_box_bm(bm, (0.12, 0.14, 0.09), (px, py, pz), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.025, 0.10, 0.055), (px + 0.06, py, pz + 0.005), bevel=0.004, mat_index=1)
add_obj("turret_periscopes", bm, [M_PAINT, M_GLASS], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# antenna
ANT_POS = (-0.95, -0.62, TUR_TOP)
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

# ---------------- UVs: box projection in world space ----------------
# u tiles horizontally (~2.2 m per tile), v is world height / 3 m so the dirt
# gradient in the images always sits at the right height on every part.
def box_uv_all():
    bpy.context.view_layer.update()
    S = 0.45
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        me = ob.data
        if len(me.polygons) == 0:
            continue
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        uvl = me.uv_layers.active
        nv = len(me.vertices)
        co = np.empty(nv * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(nv, 3)
        Mw = np.array(ob.matrix_world, dtype=np.float64)
        world = co @ Mw[:3, :3].T + Mw[:3, 3]
        npol = len(me.polygons)
        pn = np.empty(npol * 3, dtype=np.float32)
        me.polygons.foreach_get("normal", pn)
        pn = pn.reshape(npol, 3) @ Mw[:3, :3].T
        use_y = np.abs(pn[:, 0]) < np.abs(pn[:, 1])
        lt = np.empty(npol, dtype=np.int32)
        me.polygons.foreach_get("loop_total", lt)
        ls = np.empty(npol, dtype=np.int32)
        me.polygons.foreach_get("loop_start", ls)
        nloops = len(me.loops)
        vi = np.empty(nloops, dtype=np.int32)
        me.loops.foreach_get("vertex_index", vi)
        # side faces (normal along Y) slide along X; front/back faces slide along Y
        use_x_l = np.repeat(use_y, lt)
        order = vi
        uh = np.where(use_x_l, world[order, 0], world[order, 1])
        u = uh * S + np.where(use_x_l, 0.0, 0.37)
        v = np.clip(world[order, 2] / 3.0, 0.0, 1.0)
        uv = np.empty((nloops, 2), dtype=np.float32)
        uv[:, 0] = u
        uv[:, 1] = v
        uvl.data.foreach_set("uv", uv.ravel())
        me.update()

box_uv_all()

# ---------------- export ----------------
bpy.ops.export_scene.gltf(filepath="vehicle.glb", export_format='GLB', export_apply=True)
print("BUILD DONE objects:", len(bpy.data.objects))

```