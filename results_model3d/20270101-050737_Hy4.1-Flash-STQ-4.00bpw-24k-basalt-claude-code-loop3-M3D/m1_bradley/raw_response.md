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

# ---- procedural texture helpers (numpy, made in the script) ----
def _value_noise(rng, H, W, cy, cx):
    g = rng.random((cy + 1, cx), dtype=np.float32)
    xs = np.linspace(0.0, cx, W, endpoint=False, dtype=np.float32)
    ys = np.linspace(0.0, cy, H, endpoint=False, dtype=np.float32)
    x0 = np.floor(xs).astype(np.int32); fx = xs - x0
    y0 = np.floor(ys).astype(np.int32); fy = ys - y0
    x1 = (x0 + 1) % cx
    y1 = np.minimum(y0 + 1, cy)
    fx = fx * fx * (3.0 - 2.0 * fx)
    fy = fy * fy * (3.0 - 2.0 * fy)
    a = g[np.ix_(y0, x0)]; b = g[np.ix_(y0, x1)]
    c = g[np.ix_(y1, x0)]; d = g[np.ix_(y1, x1)]
    fx = fx[None, :]; fy = fy[:, None]
    top = a + (b - a) * fx
    bot = c + (d - c) * fx
    return top + (bot - top) * fy

def _fbm(rng, H, W, specs):
    acc = np.zeros((H, W), dtype=np.float32); nrm = 0.0
    for cy, cx, amp in specs:
        acc += amp * _value_noise(rng, H, W, cy, cx)
        nrm += amp
    return acc / nrm

def _make_image(name, rgb, srgb=True):
    H, W = rgb.shape[:2]
    img = bpy.data.images.new(name, width=W, height=H, alpha=False)
    img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    rgba = np.ones((H, W, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(rgb, 0.0, 1.0)
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    img.file_format = 'PNG'
    return img

def _tex_mat(name, base_img, rough_img=None, norm_img=None, rough=0.7,
             metallic=0.0, norm_strength=0.8, trans=0.0):
    if not isinstance(base_img, (list, tuple)):
        base_img = [base_img]
        rough_img = [rough_img] if rough_img is not None else [None]
        norm_img = [norm_img] if norm_img is not None else [None]
    idx = 0 if len(base_img) == 1 else 0
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links
    b = nodes.get("Principled BSDF")
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if trans > 0:
        for key in ("Transmission Weight", "Transmission"):
            if key in b.inputs:
                b.inputs[key].default_value = trans
                break
    tb = nodes.new("ShaderNodeTexImage"); tb.image = base_img[idx]
    links.new(tb.outputs["Color"], b.inputs["Base Color"])
    if rough_img is not None and rough_img[idx] is not None:
        tr = nodes.new("ShaderNodeTexImage"); tr.image = rough_img[idx]
        sep = nodes.new("ShaderNodeSeparateColor")
        links.new(tr.outputs["Color"], sep.inputs["Color"])
        links.new(sep.outputs["Green"], b.inputs["Roughness"])
    if norm_img is not None and norm_img[idx] is not None:
        tn = nodes.new("ShaderNodeTexImage"); tn.image = norm_img[idx]
        nm = nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = norm_strength
        links.new(tn.outputs["Color"], nm.inputs["Color"])
        links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m

# ---- paint texture: 4 m x 4 m tile, v = world z / 4 (512 px per metre) ----
def _build_paint_images():
    H = W = 2048
    TILE = 4.0
    rng = np.random.default_rng(7101)
    z = ((np.arange(H, dtype=np.float32) + 0.5) / H * TILE)[:, None]
    n_big = _fbm(rng, H, W, [(4, 6, 1.0), (10, 16, 0.7), (26, 42, 0.5)])
    n_mid = _fbm(rng, H, W, [(16, 26, 1.0), (42, 68, 0.7)])
    n_fine = _fbm(rng, H, W, [(120, 190, 1.0), (300, 460, 0.7)])
    n_dust = _fbm(rng, H, W, [(7, 11, 1.0), (22, 36, 0.8), (70, 112, 0.6)])
    base = np.array([0.335, 0.352, 0.238], dtype=np.float32)
    col = base[None, None, :] * (0.78 + 0.42 * n_big)[..., None]
    tint = n_mid - 0.5
    col[..., 0] *= 1.0 + 0.16 * tint
    col[..., 1] *= 1.0 + 0.02 * tint
    col[..., 2] *= 1.0 - 0.18 * tint
    # faded upper surfaces
    fade = np.clip((z - 1.30) / 0.9, 0.0, 1.0) * (0.5 + 0.5 * n_big)
    worn_top = np.array([0.43, 0.42, 0.31], dtype=np.float32)
    col = col * (1.0 - 0.28 * fade)[..., None] + worn_top[None, None, :] * (0.28 * fade)[..., None]
    # dust growing towards the ground, patchy
    dust_h = np.clip((1.55 - z) / 1.05, 0.0, 1.0)
    dust = np.clip(dust_h * (0.35 + 1.05 * n_dust), 0.0, 1.0) * 0.62
    dust_col = np.array([0.455, 0.400, 0.292], dtype=np.float32)
    col = col * (1.0 - dust)[..., None] + dust_col[None, None, :] * dust[..., None]
    # dried mud with a ragged edge and splash above it
    n_edge = _fbm(rng, H, W, [(6, 9, 1.0), (18, 29, 0.75), (52, 86, 0.5)])
    n_cr = _fbm(rng, H, W, [(40, 64, 1.0), (110, 176, 0.7)])
    edge = 0.74 + 0.62 * (n_edge - 0.5) + 0.12 * (n_cr - 0.5)
    mud_band = np.clip((edge - z) / 0.075 + 0.5, 0.0, 1.0)
    n_sp = _fbm(rng, H, W, [(10, 17, 1.0), (30, 52, 0.8), (90, 150, 0.6)])
    splash = np.clip((n_sp - 0.66) / 0.09, 0.0, 1.0) * np.clip((1.40 - z) / 0.55, 0.0, 1.0)
    mud_mask = np.clip(np.maximum(mud_band, splash * 0.9), 0.0, 1.0)
    n_mud = _fbm(rng, H, W, [(14, 24, 1.0), (48, 82, 0.8), (140, 230, 0.6)])
    mud_dark = np.array([0.238, 0.180, 0.114], dtype=np.float32)
    mud_light = np.array([0.392, 0.318, 0.214], dtype=np.float32)
    mcol = mud_dark[None, None, :] + (mud_light - mud_dark)[None, None, :] * (n_mud ** 1.4)[..., None]
    crust = np.clip((mud_mask - 0.25) * (1.0 - mud_mask) * 3.0, 0.0, 1.0)
    crust_col = np.array([0.460, 0.388, 0.276], dtype=np.float32)
    mcol = mcol * (1.0 - 0.40 * crust)[..., None] + crust_col[None, None, :] * (0.40 * crust)[..., None]
    col = col * (1.0 - mud_mask)[..., None] + mcol * mud_mask[..., None]
    # chipped edges, lighter tone (sparse)
    n_chip = _fbm(rng, H, W, [(90, 140, 1.0), (220, 330, 0.9)])
    chip = np.clip((n_chip - 0.88) / 0.05, 0.0, 1.0) * np.clip((z - 0.9) / 0.5, 0.0, 1.0) * 0.55
    worn_col = np.array([0.50, 0.48, 0.34], dtype=np.float32)
    col = col * (1.0 - chip)[..., None] + worn_col[None, None, :] * chip[..., None]
    # thin irregular dirt streaks
    n_st = _fbm(rng, H, W, [(2, 48, 1.0), (5, 110, 0.8)])
    streak = np.clip((n_st - 0.70) / 0.14, 0.0, 1.0) * np.clip((1.75 - z) / 0.8, 0.0, 1.0)
    streak *= 0.20 * (0.35 + 0.9 * n_fine)
    streak_col = np.array([0.20, 0.17, 0.10], dtype=np.float32)
    col = col * (1.0 - streak)[..., None] + streak_col[None, None, :] * streak[..., None]
    base_img = _make_image("paint_base", col, srgb=True)
    # roughness
    rough = 0.72 + 0.10 * (n_dust - 0.5)
    rough = rough * (1.0 - dust * 0.75) + 0.86 * dust * 0.75
    rough = rough * (1.0 - mud_mask) + 0.95 * mud_mask
    rough = np.clip(rough + 0.05 * (n_fine - 0.5), 0.55, 0.98)
    r_img = _make_image("paint_rough", np.stack([rough[::2, ::2]] * 3, axis=-1), srgb=False)
    # normal map from mud/dust height
    hgt = (0.55 * mud_mask + 0.25 * (n_fine - 0.5) + 0.20 * (n_cr - 0.5))[::2, ::2].astype(np.float32)
    gx = (np.roll(hgt, -1, axis=1) - np.roll(hgt, 1, axis=1)) * 2.2
    gy = (np.roll(hgt, -1, axis=0) - np.roll(hgt, 1, axis=0)) * 2.2
    inv = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
    nrm = np.stack([-gx * inv * 0.5 + 0.5, -gy * inv * 0.5 + 0.5, inv * 0.5 + 0.5], axis=-1)
    n_img = _make_image("paint_normal", nrm, srgb=False)
    return base_img, r_img, n_img

def _build_plain_paint_images(name, base_srgb, seed, rough_base=0.78, dirt=0.35):
    H = W = 1024
    TILE = 4.0
    rng = np.random.default_rng(seed)
    z = ((np.arange(H, dtype=np.float32) + 0.5) / H * TILE)[:, None]
    n1 = _fbm(rng, H, W, [(6, 9, 1.0), (16, 26, 0.7), (44, 72, 0.5)])
    n2 = _fbm(rng, H, W, [(40, 64, 1.0), (120, 190, 0.7)])
    base = np.array(base_srgb, dtype=np.float32)
    col = base[None, None, :] * (0.82 + 0.36 * n1)[..., None]
    tint = n2 - 0.5
    col[..., 0] *= 1.0 + 0.10 * tint
    col[..., 2] *= 1.0 - 0.12 * tint
    dh = np.clip((1.35 - z) / 1.0, 0.0, 1.0)
    dust = np.clip(dh * (0.25 + 0.9 * n1), 0.0, 1.0) * dirt
    dust_col = np.array([0.40, 0.35, 0.26], dtype=np.float32)
    col = col * (1.0 - dust)[..., None] + dust_col[None, None, :] * dust[..., None]
    rough = np.clip(rough_base + 0.10 * (n2 - 0.5) + dust * 0.22, 0.5, 0.97)
    bimg = _make_image(name + "_base", col, srgb=True)
    rimg = _make_image(name + "_rough", np.stack([rough] * 3, axis=-1), srgb=False)
    return bimg, rimg

# ---- running gear texture: 1.2 m tile, v = world z / 1.2 ----
def _build_gear_images(name, base_srgb, dust_srgb, dark_srgb, seed,
                       mud_amt=1.0, green_patches=0.0, rough_base=0.80):
    H = W = 1024
    TILE = 1.2
    rng = np.random.default_rng(seed)
    z = ((np.arange(H, dtype=np.float32) + 0.5) / H * TILE)[:, None]
    n_big = _fbm(rng, H, W, [(6, 9, 1.0), (16, 26, 0.7), (44, 72, 0.5)])
    n_med = _fbm(rng, H, W, [(28, 46, 1.0), (80, 130, 0.7)])
    n_fine = _fbm(rng, H, W, [(160, 260, 1.0), (400, 640, 0.7)])
    base = np.array(base_srgb, dtype=np.float32)
    col = base[None, None, :] * (0.74 + 0.52 * n_big)[..., None]
    tint = n_med - 0.5
    col[..., 0] *= 1.0 + 0.18 * tint
    col[..., 2] *= 1.0 - 0.22 * tint
    worn = np.clip((n_med - 0.55) / 0.18, 0.0, 1.0) * 0.55
    dcol = np.array(dark_srgb, dtype=np.float32)
    col = col * (1.0 - worn)[..., None] + dcol[None, None, :] * worn[..., None]
    if green_patches > 0:
        n_gp = _fbm(rng, H, W, [(20, 32, 1.0), (60, 96, 0.8)])
        gp = np.clip((n_gp - 0.60) / 0.08, 0.0, 1.0) * green_patches
        gcol = np.array([0.145, 0.150, 0.078], dtype=np.float32)
        col = col * (1.0 - gp)[..., None] + gcol[None, None, :] * gp[..., None]
    dust_h = np.clip((0.95 - z) / 0.78, 0.0, 1.0)
    dust = np.clip(dust_h * (0.25 + 1.15 * n_big), 0.0, 1.0) * 0.72 * mud_amt
    n_edge = _fbm(rng, H, W, [(5, 8, 1.0), (16, 26, 0.8), (50, 80, 0.6)])
    edge = 0.30 + 0.50 * (n_edge - 0.5)
    mud_band = np.clip((edge - z) / 0.06 + 0.5, 0.0, 1.0) * mud_amt
    mud_mask = np.clip(np.maximum(dust, mud_band * 0.85), 0.0, 1.0)
    dust_c = np.array(dust_srgb, dtype=np.float32)
    dust_n = dust_c[None, None, :] * (0.80 + 0.50 * n_med)[..., None]
    col = col * (1.0 - mud_mask)[..., None] + dust_n * mud_mask[..., None]
    rough = rough_base + 0.10 * (n_fine - 0.5)
    rough = rough * (1.0 - mud_mask * 0.6) + 0.94 * mud_mask * 0.6
    rough = np.clip(rough, 0.50, 0.97)
    bimg = _make_image(name + "_base", col, srgb=True)
    rimg = _make_image(name + "_rough", np.stack([rough] * 3, axis=-1), srgb=False)
    return bimg, rimg

def _build_steel_images(name, base_srgb, seed, rough_base=0.50):
    H = W = 1024
    rng = np.random.default_rng(seed)
    n1 = _fbm(rng, H, W, [(10, 15, 1.0), (30, 48, 0.7), (90, 150, 0.5)])
    n2 = _fbm(rng, H, W, [(50, 80, 1.0), (150, 240, 0.7)])
    base = np.array(base_srgb, dtype=np.float32)
    col = base[None, None, :] * (0.80 + 0.40 * n1)[..., None]
    rust = np.clip((n1 - 0.62) / 0.10, 0.0, 1.0) * 0.35
    rust_c = np.array([0.24, 0.15, 0.08], dtype=np.float32)
    col = col * (1.0 - rust)[..., None] + rust_c[None, None, :] * rust[..., None]
    rough = np.clip(rough_base + 0.14 * (n2 - 0.5) + rust * 0.25, 0.30, 0.92)
    bimg = _make_image(name + "_base", col, srgb=True)
    rimg = _make_image(name + "_rough", np.stack([rough] * 3, axis=-1), srgb=False)
    return bimg, rimg

def _build_mud_images(name, seed):
    H = W = 1024
    rng = np.random.default_rng(seed)
    n1 = _fbm(rng, H, W, [(6, 9, 1.0), (18, 28, 0.7), (54, 84, 0.5)])
    n2 = _fbm(rng, H, W, [(40, 60, 1.0), (120, 180, 0.7)])
    mud_dark = np.array([0.225, 0.170, 0.108], dtype=np.float32)
    mud_light = np.array([0.385, 0.310, 0.208], dtype=np.float32)
    col = mud_dark[None, None, :] + (mud_light - mud_dark)[None, None, :] * (n1 ** 1.3)[..., None]
    crust = np.clip((n2 - 0.55) / 0.15, 0.0, 1.0) * 0.45
    crust_c = np.array([0.455, 0.382, 0.270], dtype=np.float32)
    col = col * (1.0 - crust)[..., None] + crust_c[None, None, :] * crust[..., None]
    rough = np.clip(0.94 + 0.04 * (n2 - 0.5), 0.85, 0.98)
    bimg = _make_image(name + "_base", col, srgb=True)
    rimg = _make_image(name + "_rough", np.stack([rough] * 3, axis=-1), srgb=False)
    return bimg, rimg

PAINT_B, PAINT_R, PAINT_N = _build_paint_images()
M_PAINT   = _tex_mat("paint_olive", PAINT_B, PAINT_R, PAINT_N, norm_strength=0.7)
DP_B, DP_R = _build_plain_paint_images("paint_dark", (0.225, 0.242, 0.158), 7201, 0.82, 0.30)
M_PAINT_D = _tex_mat("paint_dark", DP_B, DP_R)
WP_B, WP_R = _build_plain_paint_images("paint_worn", (0.415, 0.425, 0.295), 7301, 0.62, 0.25)
M_PAINT_W = _tex_mat("paint_worn", WP_B, WP_R)
M_RUBBER  = make_mat("rubber",         (0.018, 0.018, 0.018), 0.0, 0.92)
M_STEEL   = make_mat("bare_steel",     (0.42, 0.41, 0.38),    0.90, 0.42)
SD_B, SD_R = _build_steel_images("steel_dark", (0.165, 0.158, 0.140), 7401, 0.52)
M_STEEL_D = _tex_mat("steel_dark", SD_B, SD_R, metallic=0.70, rough=0.52)
M_GLASS   = make_mat("glass",          (0.55, 0.68, 0.72),    0.0, 0.06, trans=0.6)
M_ORANGE  = make_mat("lens_orange",    (1.0, 0.22, 0.02),     0.0, 0.18, emit=(0.25, 0.04, 0.0))
M_WHITE   = make_mat("lens_white",     (0.92, 0.92, 0.85),    0.0, 0.10)
MUD_B, MUD_R = _build_mud_images("mud", 7501)
M_MUD     = _tex_mat("mud", MUD_B, MUD_R, rough=0.95)
M_CANVAS  = make_mat("stowage",        (0.065, 0.075, 0.038), 0.0, 0.88)
M_MARK    = make_mat("marking",        (0.33, 0.34, 0.25),    0.0, 0.88)
# running gear
WH_B, WH_R = _build_gear_images("wheel_disc", (0.212, 0.182, 0.128),
                                (0.365, 0.318, 0.240), (0.122, 0.104, 0.076), 7601,
                                mud_amt=1.0, green_patches=0.0, rough_base=0.78)
M_WHEEL   = _tex_mat("wheel_disc", WH_B, WH_R)
HU_B, HU_R = _build_gear_images("wheel_hub", (0.165, 0.140, 0.095),
                                (0.32, 0.275, 0.20), (0.085, 0.072, 0.052), 7701,
                                mud_amt=0.85, green_patches=0.0, rough_base=0.80)
M_HUB     = _tex_mat("wheel_hub", HU_B, HU_R)
TL_B, TL_R = _build_gear_images("track_link", (0.175, 0.138, 0.096),
                                (0.315, 0.250, 0.165), (0.095, 0.078, 0.055), 7801,
                                mud_amt=0.95, green_patches=0.0, rough_base=0.72)
M_TRACK_LINK = _tex_mat("track_link", TL_B, TL_R, metallic=0.30, rough=0.72)
TP_B, TP_R = _build_gear_images("track_pad", (0.110, 0.084, 0.060),
                                (0.265, 0.205, 0.135), (0.062, 0.050, 0.038), 7901,
                                mud_amt=1.0, green_patches=0.55, rough_base=0.86)
M_TRACK_PAD  = _tex_mat("track_pad", TP_B, TP_R, metallic=0.10, rough=0.86)
BD_B, BD_R = _build_steel_images("bolt_dust", (0.150, 0.120, 0.085), 8001, 0.78)
M_BOLT_DUST = _tex_mat("bolt_dust", BD_B, BD_R, metallic=0.20, rough=0.78)

# ---------------- geometry helpers ----------------
OBJ_POS = {}

def add_obj(name, bm, mats, loc=(0, 0, 0), parent=None, smooth=False, uv_tile=4.0):
    if not isinstance(mats, (list, tuple)):
        mats = [mats]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    uvl = bm.loops.layers.uv.verify()
    lx, ly, lz = loc
    inv = 1.0 / uv_tile
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for l in f.loops:
            c = l.vert.co
            wx, wy, wz = c.x + lx, c.y + ly, c.z + lz
            if az >= ax and az >= ay:
                if n.z > 0.0:
                    u = wx * inv
                    v = wy * inv * 0.5 + 0.65
                else:
                    u = wx * inv
                    v = wz * inv
            elif ax >= ay:
                u = wy * inv
                v = wz * inv
            else:
                u = wx * inv
                v = wz * inv
            l[uvl].uv = (u, v)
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
SPR_X = 2.92
SPR_Z = 0.76
IDL_X = -2.55
IDL_Z = 0.67
AXLE_Z = 0.72

# ---------------- hull ----------------
# side outline from DIMENSIONS.md (x, z); belly at 0.50 m
hull_prof = [(-2.70, 0.50), (2.40, 0.50), (2.81, 0.62), (3.18, 1.12),
             (3.24, 1.32), (3.21, 1.40), (2.14, 1.98), (1.85, 2.06),
             (-2.90, 2.06), (-3.06, 1.48), (-2.90, 1.16), (-2.80, 1.15),
             (-2.70, 0.69)]
bm = bmesh.new()
add_prism_bm(bm, hull_prof, 2 * HALF_TUB, 0.0, bevel=0.03)
# shoulders between the hull roof and the upper side armour
sh_prof = [(-2.90, 1.16), (0.83, 1.10), (0.83, 1.55), (0.53, 1.94),
           (0.53, 2.00), (-2.90, 2.00), (-3.06, 1.48)]
for s in (-1, 1):
    add_prism_bm(bm, sh_prof, 0.80, s * 1.36, bevel=0.02)
# forward shoulder between roof and front slope, up to the roof front
fwd_sh_prof = [(0.53, 1.95), (2.14, 1.99), (2.14, 1.95), (0.53, 1.95)]
for s in (-1, 1):
    add_prism_bm(bm, fwd_sh_prof, 0.64, s * 1.32, bevel=0.008)
hull = add_obj("hull", bm, M_PAINT, (0, 0, 0))

# rounded lower bow armour between the sprockets, closing the open gap
# under the front plate; from the front-left photograph it hangs down
# about 0.45 m below the old flat slab and carries the tow fittings
bow_prof = [(3.18, 1.12), (3.21, 1.05), (3.23, 0.96), (3.23, 0.82),
            (3.21, 0.68), (3.17, 0.54), (3.10, 0.41), (2.97, 0.31),
            (2.80, 0.24), (2.60, 0.19), (2.40, 0.16), (2.25, 0.17),
            (2.18, 0.28), (2.25, 0.45), (2.40, 0.50), (2.81, 0.62)]
bm_bow = bmesh.new()
add_prism_bm(bm_bow, bow_prof, 1.66, 0.0, bevel=0.025)
lower_bow = add_obj("lower_bow", bm_bow, M_PAINT, (0, 0, 0), parent=hull)

# side armour in two layers, from DIMENSIONS.md
lower_prof = [(3.18, 1.16), (3.20, 1.34), (2.80, 1.55), (-2.83, 1.55), (-2.83, 1.16)]
upper_prof = [(0.83, 1.55), (0.53, 1.94), (-2.83, 1.94), (-2.83, 1.55)]
bm_l = bmesh.new()
bm_u = bmesh.new()
for s in (-1, 1):
    add_prism_bm(bm_l, lower_prof, 0.15, s * 1.695, bevel=0.018)
    add_prism_bm(bm_u, upper_prof, 0.15, s * 1.695, bevel=0.018)
hull_armor_l = add_obj("hull_side_armor_lower", bm_l, M_PAINT, (0, 0, 0), parent=hull)
hull_armor_u = add_obj("hull_side_armor_upper", bm_u, M_PAINT, (0, 0, 0), parent=hull)

# continuous sloped front side armour: from the rear edge of the glacis
# down to the first side-armour panel and the lower row
front_side_prof = [(0.83, 1.55), (2.80, 1.55), (2.14, 1.98), (0.53, 1.94)]
bm_fs = bmesh.new()
for s in (-1, 1):
    add_prism_bm(bm_fs, front_side_prof, 0.64, s * 1.32, bevel=0.018)
hull_armor_f = add_obj("hull_side_armor_front", bm_fs, M_PAINT, (0, 0, 0), parent=hull)

# bolts and panel seams on the side armour
bm_b = bmesh.new()
bm_s = bmesh.new()
for s in (-1, 1):
    for i in range(13):
        bx = -2.70 + i * 0.45
        add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * 1.785, 1.24), rot=ROT_X, segs=8)
        add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * 1.785, 1.47), rot=ROT_X, segs=8)
    for i in range(8):
        bx = -2.70 + i * 0.43
        add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * 1.785, 1.63), rot=ROT_X, segs=8)
        add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * 1.785, 1.87), rot=ROT_X, segs=8)
    for i in range(1, 7):
        sx = -2.45 + i * 0.82
        add_box_bm(bm_s, (0.025, 0.012, 0.39), (sx, s * 1.773, 1.355), bevel=0.004, mat_index=0)
    for i in range(1, 4):
        sx = -2.45 + i * 0.82
        add_box_bm(bm_s, (0.025, 0.012, 0.39), (sx, s * 1.773, 1.745), bevel=0.004, mat_index=0)
add_obj("side_armour_bolts", bm_b, M_STEEL_D, (0, 0, 0), parent=hull_armor_u)
add_obj("side_armour_seams", bm_s, M_PAINT_D, (0, 0, 0), parent=hull_armor_u)

# front sloped plate armour tiles (two blocks) + bolts
SLOPE_X0, SLOPE_Z0 = 2.14, 1.98
slope_dx, slope_dz = 3.21 - 2.14, 1.40 - 1.98
slope_len = math.hypot(slope_dx, slope_dz)
tx, tz = slope_dx / slope_len, slope_dz / slope_len
nx, nz = -tz, tx          # outward normal up-forward
slope_ang = math.degrees(math.atan2(-tz, tx))
ROT_SLOPE = rot_y(slope_ang)

def slope_point(s, off=0.0):
    return (SLOPE_X0 + tx * s + nx * off, SLOPE_Z0 + tz * s + nz * off)

# outboard wings of the sloped front plate above the tracks (y 1.0 to 1.3)
wing_prof = [(1.85, 2.06), (2.14, 1.98), (3.21, 1.40), (3.24, 1.32),
             (3.16, 1.27), (3.16, 1.31), (2.06, 1.91), (1.85, 1.96)]
bm_w = bmesh.new()
for sgn in (-1, 1):
    add_prism_bm(bm_w, wing_prof, 0.30, sgn * 1.15, bevel=0.02)
add_obj("front_slope_wings", bm_w, M_PAINT, (0, 0, 0), parent=hull)

bm_tiles = bmesh.new()
bm_bolts = bmesh.new()
tile_w, tile_l, tile_t = 0.285, 0.34, 0.032
for r in range(3):
    for c in range(4):
        for sgn in (-1, 1):
            s = 0.30 + r * 0.38
            y = sgn * (0.17 + c * 0.32)
            px, pz = slope_point(s, 0.020)
            add_box_bm(bm_tiles, (tile_l, tile_w, tile_t), (px, y, pz), rot=ROT_SLOPE, bevel=0.012)
            for ox in (-0.11, 0.11):
                for oy in (-0.0925, 0.0925):
                    bx, bz = slope_point(s + ox, 0.045)
                    add_cyl_bm(bm_bolts, 0.013, 0.020,
                               center=(bx, y + oy, bz), rot=ROT_SLOPE, segs=8)
hull_tiles = add_obj("front_armour_tiles", bm_tiles, M_PAINT, (0, 0, 0), parent=hull)
hull_tile_bolts = add_obj("front_tile_bolts", bm_bolts, M_STEEL_D, (0, 0, 0), parent=hull)

# lower side skirts (7 plates, one handle each) from DIMENSIONS.md
skirt_prof = [(3.18, 1.12), (3.16, 1.16), (-2.80, 1.16), (-2.70, 0.69), (2.81, 0.69)]
for sgn, nm in ((1, "skirt_L"), (-1, "skirt_R")):
    bm = bmesh.new()
    add_prism_bm(bm, skirt_prof, 0.07, sgn * 1.745, bevel=0.018)
    sk = add_obj(nm, bm, M_PAINT, (0, 0, 0), parent=hull)
    # muddy lower edge
    bm_m = bmesh.new()
    add_box_bm(bm_m, (5.50, 0.066, 0.075), (0.055, sgn * 1.746, 0.7275), bevel=0.008)
    add_obj(nm + "_mud", bm_m, M_MUD, (0, 0, 0), parent=sk)
    # handles
    bm_h = bmesh.new()
    for i in range(7):
        hx = -2.37 + i * 0.85
        add_box_bm(bm_h, (0.30, 0.035, 0.035), (hx, sgn * 1.7825, 0.98), bevel=0.008)
        add_box_bm(bm_h, (0.035, 0.035, 0.10), (hx - 0.13, sgn * 1.7825, 1.03), bevel=0.006)
        add_box_bm(bm_h, (0.035, 0.035, 0.10), (hx + 0.13, sgn * 1.7825, 1.03), bevel=0.006)
    add_obj(nm + "_handles", bm_h, M_PAINT_W, (0, 0, 0), parent=sk)

# front mudguards: thick curved arches over the sprockets, from the nose to the side armour
mg_r_in, mg_r_out = 0.37, 0.59
mg_out_angles = [55 + k * 11 for k in range(6)]       # 55 deg (front) to 110 deg (top)
mg_out = [(SPR_X + mg_r_out * math.cos(math.radians(a)),
           SPR_Z + mg_r_out * math.sin(math.radians(a))) for a in mg_out_angles]
mg_in_angles = [105 - k * 10 for k in range(6)]       # 105 deg down to 55 deg
mg_in = [(SPR_X + mg_r_in * math.cos(math.radians(a)),
          SPR_Z + mg_r_in * math.sin(math.radians(a))) for a in mg_in_angles]
mg_prof = mg_out + [(2.33, 1.34), (2.33, 1.16)] + mg_in
for sgn, nm in ((1, "mudguard_L"), (-1, "mudguard_R")):
    bm = bmesh.new()
    add_prism_bm(bm, mg_prof, 0.72, sgn * 1.42, bevel=0.025)
    add_obj(nm, bm, M_PAINT, (0, 0, 0), parent=hull)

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
# oval door in the ramp: middle y 0.33, 0.71 wide, z 0.78 to 1.92
def ramp_x(z):
    return -3.30 + (z - 0.55) * (0.03 / 1.40)

dy_c, dz_c, dhw, dhh, dr = 0.51, 1.36, 0.36, 0.50, 0.12
door_pts = []
for (cy, cz, a0, a1) in ((dy_c + dhw - dr, dz_c - dhh + dr, -90, 0),
                         (dy_c + dhw - dr, dz_c + dhh - dr, 18, 90),
                         (dy_c - dhw + dr, dz_c + dhh - dr, 108, 180),
                         (dy_c - dhw + dr, dz_c - dhh + dr, 198, 270)):
    for k in range(6):
        a = math.radians(a0 + (a1 - a0) * k / 5.0)
        door_pts.append((cy + dr * math.cos(a), cz + dr * math.sin(a)))
bm = bmesh.new()
vf = [bm.verts.new((ramp_x(z) - 0.045, y, z)) for (y, z) in door_pts]
vb = [bm.verts.new((ramp_x(z) + 0.015, y, z)) for (y, z) in door_pts]
n_d = len(door_pts)
bm.faces.new(vf).material_index = 0
bm.faces.new(vb[::-1]).material_index = 0
for i in range(n_d):
    j = (i + 1) % n_d
    bm.faces.new((vf[i], vb[i], vb[j], vf[j])).material_index = 0
bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.verts[0] in set(vf + vb) and e.verts[1] in set(vf + vb)],
                offset=0.012, segments=1, profile=0.5, affect='EDGES')
ramp_door = add_obj("ramp_door", bm, M_PAINT_D, (0, 0, 0), parent=ramp)
# ramp hardware: hinges, handle, mud band
bm = bmesh.new()
for z in (1.05, 1.65):
    add_cyl_bm(bm, 0.030, 0.20, center=(ramp_x(z) - 0.050, dy_c - dhw - 0.01, z), segs=10)
    add_box_bm(bm, (0.05, 0.05, 0.10), (ramp_x(z) - 0.030, dy_c - dhw + 0.05, z), bevel=0.008)
add_box_bm(bm, (0.04, 0.30, 0.035), (ramp_x(1.30) - 0.055, dy_c + dhw - 0.16, 1.30), bevel=0.008)
add_box_bm(bm, (0.04, 0.045, 0.10), (ramp_x(1.30) - 0.045, dy_c + dhw - 0.29, 1.32), bevel=0.006)
add_box_bm(bm, (0.04, 0.045, 0.10), (ramp_x(1.30) - 0.045, dy_c + dhw - 0.03, 1.32), bevel=0.006)
add_box_bm(bm, (0.05, 1.50, 0.16), (-3.29, 0.0, 0.63), bevel=0.01, mat_index=1)
add_obj("ramp_hardware", bm, [M_STEEL_D, M_MUD], (0, 0, 0), parent=ramp)

# circular rear hatch beside the rectangular door, right half of the rear plate
def hatch_disc(r, x0, x1, yc, zc):
    bmh = bmesh.new()
    n = 40
    vf, vb = [], []
    for k in range(n):
        a = 2 * PI * k / n
        y = yc + r * math.cos(a)
        z = zc + r * math.sin(a)
        vf.append(bmh.verts.new((ramp_x(z) - x0, y, z)))
        vb.append(bmh.verts.new((ramp_x(z) - x1, y, z)))
    bmh.faces.new(vf[::-1])
    bmh.faces.new(vb)
    for i in range(n):
        j = (i + 1) % n
        bmh.faces.new((vf[i], vf[j], vb[j], vb[i]))
    bmesh.ops.bevel(bmh, geom=[e for e in bmh.edges if e.verts[0] in set(vf + vb) and e.verts[1] in set(vf + vb)],
                    offset=0.012, segments=1, profile=0.5, affect='EDGES')
    return bmh

HAT_Y, HAT_Z, HAT_R = -0.41, 1.33, 0.50
bm = hatch_disc(HAT_R + 0.045, 0.045, 0.005, HAT_Y, HAT_Z)
rear_hatch = add_obj("rear_hatch_rim", bm, M_PAINT_D, (0, 0, 0), parent=ramp)
bm = hatch_disc(HAT_R, 0.085, 0.045, HAT_Y, HAT_Z)
rear_hatch = add_obj("rear_hatch", bm, M_PAINT, (0, 0, 0), parent=ramp)
# hatch hardware: hinges, handle bar, central cap
bm = bmesh.new()
for hz in (1.02, 1.64):
    add_cyl_bm(bm, 0.030, 0.13, center=(ramp_x(hz) - 0.03, HAT_Y + 0.535, hz), segs=12)
    add_box_bm(bm, (0.07, 0.05, 0.10), (ramp_x(hz) - 0.02, HAT_Y + 0.495, hz), bevel=0.008)
add_box_bm(bm, (0.035, 0.34, 0.055), (ramp_x(HAT_Z) - 0.05, HAT_Y - 0.14, HAT_Z - 0.17), bevel=0.008)
add_box_bm(bm, (0.035, 0.055, 0.14), (ramp_x(HAT_Z) - 0.05, HAT_Y - 0.30, HAT_Z - 0.10), bevel=0.008)
add_box_bm(bm, (0.035, 0.055, 0.14), (ramp_x(HAT_Z) - 0.05, HAT_Y + 0.02, HAT_Z - 0.10), bevel=0.008)
add_cyl_bm(bm, 0.065, 0.035, center=(ramp_x(HAT_Z) - 0.05, HAT_Y, HAT_Z), rot=ROT_Y, segs=18)
add_obj("rear_hatch_hardware", bm, M_STEEL_D, (0, 0, 0), parent=ramp)

# rear boxes beside the ramp, tail lights above them
for sgn, nm in ((1, "rear_box_L"), (-1, "rear_box_R")):
    bm = bmesh.new()
    add_box_bm(bm, (0.34, 0.62, 0.65), (-3.12, sgn * 1.17, 1.425), bevel=0.022)
    add_box_bm(bm, (0.04, 0.54, 0.57), (-3.30, sgn * 1.17, 1.425), bevel=0.010, mat_index=1)
    add_obj(nm, bm, [M_PAINT, M_PAINT_D], (0, 0, 0), parent=hull)
    bm = bmesh.new()
    add_box_bm(bm, (0.10, 0.16, 0.10), (0, 0, 0), bevel=0.012)
    lt_nm = "rear_light_L" if sgn == 1 else "rear_light_R"
    rl = add_obj(lt_nm, bm, M_STEEL_D, (-3.23, sgn * 1.17, 1.86), parent=hull)
    bm = bmesh.new()
    add_box_bm(bm, (0.03, 0.10, 0.06), (0, 0, 0), bevel=0.006)
    add_obj(lt_nm + "_lens", bm, M_ORANGE, (-3.29, sgn * 1.17, 1.86), parent=rl)

# sloped box-like rear fender housings over the idlers, joining the rear
# side armour to the rear boxes and covering the upper third of the track
rf_prof = [(-3.30, 0.82), (-2.48, 0.82), (-2.72, 1.38), (-3.30, 1.38)]
for sgn, nm in ((1, "rear_fender_L"), (-1, "rear_fender_R")):
    bm = bmesh.new()
    add_prism_bm(bm, rf_prof, 0.80, sgn * 1.40, bevel=0.025)
    add_obj(nm, bm, M_PAINT, (0, 0, 0), parent=hull)

# headlight clusters: closed deep armoured housings, lamps recessed inside the face
HL_POS = (2.77, 1.30, 1.66)
for sgn, nm in ((1, "headlight_L"), (-1, "headlight_R")):
    bm = bmesh.new()
    # closed armoured body, 0.42 high x 0.38 wide x 0.36 deep
    add_box_bm(bm, (0.36, 0.38, 0.42), (-0.04, 0, 0), bevel=0.020)
    # thick front rim around the recessed cavity, sticking forward of the body
    add_box_bm(bm, (0.10, 0.38, 0.08), (0.19, 0, 0.17), bevel=0.012)
    add_box_bm(bm, (0.10, 0.38, 0.08), (0.19, 0, -0.17), bevel=0.012)
    add_box_bm(bm, (0.10, 0.07, 0.26), (0.19, 0.155, 0), bevel=0.012)
    add_box_bm(bm, (0.10, 0.07, 0.26), (0.19, -0.155, 0), bevel=0.012)
    hl = add_obj(nm, bm, M_PAINT, (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hull)
    # dark recessed back plate inside the face, 7 cm behind the rim front
    bm = bmesh.new()
    add_box_bm(bm, (0.02, 0.30, 0.32), (0.145, 0, 0), bevel=0.006)
    add_obj(nm + "_back", bm, M_STEEL_D, (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hl)
    # lamps set well back inside the cavity
    bm = bmesh.new()
    add_cyl_bm(bm, 0.070, 0.020, center=(0.170, -sgn * 0.055, -0.055), rot=ROT_Y, segs=20)
    add_obj(nm + "_lens", bm, M_WHITE, (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hl)
    bm = bmesh.new()
    add_cyl_bm(bm, 0.045, 0.020, center=(0.170, sgn * 0.060, 0.065), rot=ROT_Y, segs=18)
    add_obj(nm + "_orange", bm, M_ORANGE, (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hl)

# towing eyes + hanging shackles on the face of the rounded bow: four eyes
# in two pairs, each with its own U-shaped shackle at most 0.25 m across
SHACK_Y = (-0.68, -0.34, 0.34, 0.68)
EYE_Z = 0.905
SHACK_Z = 0.815
bm_eyes = bmesh.new()
for y in SHACK_Y:
    add_box_bm(bm_eyes, (0.11, 0.13, 0.09), (3.170, y, EYE_Z), bevel=0.010)
    add_cyl_bm(bm_eyes, 0.032, 0.15, center=(3.205, y, EYE_Z), rot=ROT_X, segs=12, bevel=0.005)
shackle_eyes = add_obj("shackle_eyes", bm_eyes, M_STEEL_D, (0, 0, 0), parent=hull)
for i, y in enumerate(SHACK_Y):
    bm = bmesh.new()
    w, h, r = 0.125, 0.15, 0.017
    add_cyl_bm(bm, r, h, center=(0, -w / 2, 0), segs=10)
    add_cyl_bm(bm, r, h, center=(0, w / 2, 0), segs=10)
    add_cyl_bm(bm, r, w, center=(0, 0, -h / 2), rot=ROT_X, segs=10)
    add_cyl_bm(bm, 0.012, w + 0.05, center=(0, 0, h / 2 + 0.01), rot=ROT_X, segs=10)
    add_obj("shackle_%d" % (i + 1), bm, M_STEEL_D, (3.240, y, SHACK_Z), parent=hull)

# ---------------- hull rivets and extra bolts ----------------
bm_rv = bmesh.new()
# side armour edge rivets
for s in (-1, 1):
    for zz in (1.18, 1.53):
        for i in range(20):
            add_cyl_bm(bm_rv, 0.012, 0.025, center=(-2.60 + i * 0.28, s * 1.782, zz), rot=ROT_X, segs=8)
    for zz in (1.58, 1.915):
        for i in range(13):
            add_cyl_bm(bm_rv, 0.012, 0.025, center=(-2.75 + i * 0.28, s * 1.782, zz), rot=ROT_X, segs=8)
# two more bolts on every front armour tile
for r in range(3):
    for c in range(4):
        for sgn in (-1, 1):
            s0 = 0.30 + r * 0.38
            y = sgn * (0.17 + c * 0.32)
            for oy in (-0.0925, 0.0925):
                bx, bz = slope_point(s0, 0.045)
                add_cyl_bm(bm_rv, 0.012, 0.020, center=(bx, y + oy, bz), rot=ROT_SLOPE, segs=8)
# rivets on the wings beside the front plate
for sgn in (-1, 1):
    for s0 in (0.35, 0.50, 0.65, 0.80, 0.95, 1.10):
        for yy in (1.07, 1.25):
            bx, bz = slope_point(s0, 0.060)
            add_cyl_bm(bm_rv, 0.012, 0.020, center=(bx, sgn * yy, bz), rot=ROT_SLOPE, segs=8)
# rivets across the rounded bow
for zz, xx in ((0.58, 3.200), (1.02, 3.232)):
    for i in range(13):
        add_cyl_bm(bm_rv, 0.012, 0.024, center=(xx, -0.72 + i * 0.12, zz), rot=ROT_Y, segs=8)
# ramp and rear hatch rivets
for i in range(0, len(door_pts), 2):
    yy, zz = door_pts[i]
    add_cyl_bm(bm_rv, 0.012, 0.025, center=(ramp_x(zz) - 0.055, yy, zz), rot=ROT_Y, segs=8)
for k in range(12):
    a = 2 * PI * k / 12
    yy = HAT_Y + (HAT_R + 0.02) * math.cos(a)
    zz = HAT_Z + (HAT_R + 0.02) * math.sin(a)
    add_cyl_bm(bm_rv, 0.012, 0.025, center=(ramp_x(zz) - 0.060, yy, zz), rot=ROT_Y, segs=8)
for sgn in (-1, 1):
    for zz in (0.72, 0.94, 1.16, 1.38, 1.60, 1.82):
        add_cyl_bm(bm_rv, 0.014, 0.030, center=(ramp_x(zz) - 0.035, sgn * 0.80, zz), rot=ROT_Y, segs=8)
# headlight housing rivets
for sgn in (-1, 1):
    for yy in (-0.13, 0.13):
        for zz in (-0.16, 0.16):
            add_cyl_bm(bm_rv, 0.011, 0.020, center=(HL_POS[0] + 0.24, sgn * HL_POS[1] + yy, HL_POS[2] + zz),
                       rot=ROT_Y, segs=8)
# mudguard rivets
for sgn in (-1, 1):
    for ad in range(58, 110, 12):
        ar = math.radians(ad)
        add_cyl_bm(bm_rv, 0.013, 0.030, center=(SPR_X + 0.55 * math.cos(ar), sgn * 1.785, SPR_Z + 0.55 * math.sin(ar)),
                   rot=ROT_X, segs=8)
# hull roof edge rivets
for sgn in (-1, 1):
    for i in range(18):
        add_cyl_bm(bm_rv, 0.013, 0.030, center=(-2.75 + i * 0.25, sgn * 0.90, 2.06), segs=8)
hull_rivets = add_obj("hull_rivets", bm_rv, M_STEEL_D, (0, 0, 0), parent=hull)

# ---------------- turret ----------------
TUR_X, TUR_Y, TUR_Z = -0.22, -0.12, 2.08
# turret geometry is built in local coordinates around its rotation axis
tur_prof = [(-0.96, 0.00), (0.70, 0.00), (0.93, 0.27), (0.93, 0.45),
            (0.50, 0.58), (-0.82, 0.58), (-0.98, 0.31)]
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
add_cyl_bm(bm, 0.036, 1.80, center=(0.98, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.055, 0.55, center=(0.30, 0, 0), rot=ROT_Y, segs=16, mat_index=1)
add_cyl_bm(bm, 0.062, 0.16, center=(1.93, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.068, 0.05, center=(1.84, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.068, 0.05, center=(1.99, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
gun_barrel = add_obj("gun_barrel", bm, [M_STEEL_D, M_PAINT_D], TRUNNION, parent=turret)

# twin missile launcher folded on the left (+Y) side
LAUNCH_LOC = (-0.38, 1.01, 2.515)
bm = bmesh.new()
add_box_bm(bm, (1.28, 0.38, 0.57), (0, 0, 0), bevel=0.025)
add_box_bm(bm, (0.06, 0.40, 0.59), (0.64, 0, 0), bevel=0.012, mat_index=1)
launcher = add_obj("launcher", bm, [M_PAINT, M_PAINT_D], LAUNCH_LOC, parent=turret)
# two tube mouths
bm = bmesh.new()
for oy in (-0.085, 0.085):
    add_cyl_bm(bm, 0.065, 0.06, center=(0.03, oy, 0), rot=ROT_Y, segs=16)
add_obj("launcher_tubes", bm, M_STEEL_D, (LAUNCH_LOC[0] + 0.62, LAUNCH_LOC[1], LAUNCH_LOC[2]), parent=launcher)
# rear tube mouths and mounting rail
bm = bmesh.new()
for oy in (-0.085, 0.085):
    add_cyl_bm(bm, 0.070, 0.045, center=(0, oy, 0), rot=ROT_Y, segs=16, mat_index=0)
    add_cyl_bm(bm, 0.050, 0.050, center=(0.003, oy, 0), rot=ROT_Y, segs=16, mat_index=1)
add_box_bm(bm, (0.58, 0.10, 0.08), (0.30, 0, -0.25), bevel=0.012, mat_index=0)
add_obj("launcher_rear", bm, [M_STEEL_D, M_RUBBER], (LAUNCH_LOC[0] - 0.58, LAUNCH_LOC[1], LAUNCH_LOC[2]), parent=launcher)

# raised commander's cupola drum on the turret roof (closed hatch lid flush on top)
bm = bmesh.new()
add_cyl_bm(bm, 0.275, 0.05, center=(0, 0, 0.025), segs=28, bevel=0.012)
add_cyl_bm(bm, 0.262, 0.31, center=(0, 0, 0.205), segs=28, bevel=0.015)
add_cyl_bm(bm, 0.272, 0.035, center=(0, 0, 0.3775), segs=28, bevel=0.010)
add_cyl_bm(bm, 0.240, 0.025, center=(0, 0, 0.4075), segs=24, bevel=0.010, mat_index=0)
# closed hatch lid flush on top of the drum
add_cyl_bm(bm, 0.220, 0.025, center=(0, 0, 0.4325), segs=24, bevel=0.006, mat_index=0)
add_box_bm(bm, (0.16, 0.035, 0.012), (0.10, 0, 0.451), bevel=0.004, mat_index=1)
# vision blocks around the drum
for k in range(6):
    a = math.radians(15 + k * 60)
    vx, vy = 0.260 * math.cos(a), 0.260 * math.sin(a)
    rot = Matrix.Rotation(a + PI / 2, 4, 'Z')
    add_box_bm(bm, (0.045, 0.10, 0.14), (vx, vy, 0.21), rot=rot, bevel=0.008, mat_index=1)
add_obj("commander_cupola", bm, [M_PAINT, M_GLASS], (-0.30, 0.0, 2.66), parent=turret)

# commander / gunner hatches
bm = bmesh.new()
add_cyl_bm(bm, 0.25, 0.12, center=(0, 0, 0.04), segs=20, bevel=0.012)
add_obj("turret_hatch_1", bm, M_PAINT, (-0.82, -0.38, 2.65), parent=turret)
bm = bmesh.new()
add_cyl_bm(bm, 0.24, 0.12, center=(0, 0, 0.04), segs=20, bevel=0.012)
add_obj("turret_hatch_2", bm, M_PAINT, (-0.57, -0.74, 2.65), parent=turret)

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
add_box_bm(bm, (0.62, 1.18, 0.56), (-1.24, 0, 0.43), bevel=0.02)
for j in range(3):
    add_box_bm(bm, (0.64, 0.03, 0.58), (-1.24, -0.54 + j * 0.42, 0.43), bevel=0.005, mat_index=1)
add_obj("turret_stowage", bm, [M_CANVAS, M_PAINT_D], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# gunner sight box: tall housing on the forward left of the turret roof
bm = bmesh.new()
gs_prof = [(-0.21, 0.0), (0.21, 0.0), (0.21, 0.08), (0.06, 0.36), (-0.21, 0.36)]
add_prism_bm(bm, gs_prof, 0.38, 0.0, bevel=0.018)
# roof cap
add_box_bm(bm, (0.26, 0.32, 0.03), (-0.08, 0, 0.375), bevel=0.008)
gs_ang = math.degrees(math.atan2(0.15, 0.28))
ROT_GS = rot_y(-gs_ang)
nxg, nzg = math.cos(math.radians(gs_ang)), math.sin(math.radians(gs_ang))
# dark frame and angled glass on the front face
add_box_bm(bm, (0.025, 0.32, 0.23), (0.135 + nxg * 0.002, 0, 0.22 + nzg * 0.002),
           rot=ROT_GS, bevel=0.006, mat_index=1)
add_box_bm(bm, (0.020, 0.25, 0.18), (0.135 + nxg * 0.018, 0, 0.22 + nzg * 0.018),
           rot=ROT_GS, bevel=0.005, mat_index=2)
add_obj("gunner_sight", bm, [M_PAINT, M_STEEL_D, M_GLASS], (-0.21, 0.30, 2.66), parent=turret)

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
    add_box_bm(bm_b, (0.05, 0.04, 0.14), (-0.85, sgn * 0.74, 0.56), bevel=0.01)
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
for (px, py, pz) in ((0.35, -0.55, 0.60), (-0.72, 0.65, 0.60), (0.38, 0.28, 0.60)):
    add_box_bm(bm, (0.12, 0.14, 0.09), (px, py, pz), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.025, 0.10, 0.055), (px + 0.06, py, pz + 0.005), bevel=0.004, mat_index=1)
add_obj("turret_periscopes", bm, [M_PAINT, M_GLASS], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# turret rivets along the side plates and roof edges (local to turret)
bm_tr = bmesh.new()
for sgn in (-1, 1):
    sy = sgn * 0.872
    for i in range(5):
        for zz in (0.26, 0.42):
            add_cyl_bm(bm_tr, 0.013, 0.025, center=(-0.50 + i * 0.17, sy, zz), rot=ROT_X, segs=8)
for i in range(7):
    for sgn in (-1, 1):
        add_cyl_bm(bm_tr, 0.013, 0.028, center=(-0.75 + i * 0.18, sgn * 0.72, 0.582), segs=8)
add_obj("turret_rivets", bm_tr, M_STEEL_D, (TUR_X, TUR_Y, TUR_Z), parent=turret)

# antenna
ANT_POS = (-0.95, -0.62, 2.66)
bm = bmesh.new()
add_cyl_bm(bm, 0.035, 0.14, center=(0, 0, 0.07), segs=10)
add_cyl_bm(bm, 0.010, 1.45, center=(0, 0, 0.80), segs=8)
antenna = add_obj("antenna", bm, M_STEEL_D, ANT_POS, parent=turret)

# ---------------- running gear ----------------
WHEEL_X = [2.05, 1.31, 0.52, -0.44, -1.16, -1.90]

def build_wheel(name, x, y, is_left):
    bm = bmesh.new()
    # two rubber tyres
    for oy in (-0.145, 0.145):
        add_cyl_bm(bm, WHEEL_R, 0.125, center=(0, oy, 0), rot=ROT_X, segs=26, mat_index=0, bevel=0.02)
    # hub
    add_cyl_bm(bm, 0.14, 0.34, center=(0, 0, 0), rot=ROT_X, segs=20, mat_index=1, bevel=0.01)
    add_cyl_bm(bm, 0.08, 0.38, center=(0, 0, 0), rot=ROT_X, segs=16, mat_index=1, bevel=0.008)
    w = add_obj(name, bm, [M_WHEEL, M_HUB], (x, y * TRACK_Y, WHEEL_Z), parent=hull, uv_tile=1.2)
    # hub bolts on the outer face
    bm = bmesh.new()
    yoff = 0.195 if is_left else -0.195
    for k in range(8):
        a = k * PI / 4
        add_cyl_bm(bm, 0.018, 0.03, center=(0.105 * math.cos(a), yoff, 0.105 * math.sin(a)),
                   rot=ROT_X, segs=8)
    for k in range(6):
        a = k * PI / 3
        add_cyl_bm(bm, 0.016, 0.03, center=(0.058 * math.cos(a), yoff, 0.058 * math.sin(a)),
                   rot=ROT_X, segs=8)
    add_obj(name + "_bolts", bm, M_BOLT_DUST, (x, y * TRACK_Y, WHEEL_Z), parent=w, uv_tile=1.2)
    return w

for i, wx in enumerate(WHEEL_X):
    build_wheel("wheel_L%d" % (i + 1), wx, 1, True)
    build_wheel("wheel_R%d" % (i + 1), wx, -1, False)

def build_sprocket(name, x, y, is_left):
    bm = bmesh.new()
    add_cyl_bm(bm, 0.19, 0.34, center=(0, 0, 0), rot=ROT_X, segs=24, mat_index=0, bevel=0.012)
    add_cyl_bm(bm, 0.09, 0.42, center=(0, 0, 0), rot=ROT_X, segs=16, mat_index=0, bevel=0.008)
    # teeth
    for k in range(12):
        a = k * 2 * PI / 12
        cx = 0.21 * math.cos(a)
        cz = 0.21 * math.sin(a)
        rot = Matrix.Rotation(a, 4, 'Y')
        add_box_bm(bm, (0.08, 0.36, 0.06), (cx, 0, cz), rot=rot, bevel=0.008, mat_index=0)
    # rim bolts on the outer face
    yoff = 0.195 if is_left else -0.195
    for k in range(8):
        a = k * PI / 4
        add_cyl_bm(bm, 0.016, 0.03, center=(0.12 * math.cos(a), yoff, 0.12 * math.sin(a)),
                   rot=ROT_X, segs=8)
    return add_obj(name, bm, M_TRACK_LINK, (x, y * TRACK_Y, SPR_Z), parent=hull, uv_tile=1.2)

def build_idler(name, x, y, is_left):
    bm = bmesh.new()
    add_cyl_bm(bm, 0.22, 0.32, center=(0, 0, 0), rot=ROT_X, segs=24, mat_index=0, bevel=0.015)
    add_cyl_bm(bm, 0.10, 0.40, center=(0, 0, 0), rot=ROT_X, segs=16, mat_index=0, bevel=0.008)
    # rim bolts on the outer face
    yoff = 0.175 if is_left else -0.175
    for k in range(8):
        a = k * PI / 4
        add_cyl_bm(bm, 0.015, 0.03, center=(0.14 * math.cos(a), yoff, 0.14 * math.sin(a)),
                   rot=ROT_X, segs=8)
    return add_obj(name, bm, M_TRACK_LINK, (x, y * TRACK_Y, IDL_Z), parent=hull, uv_tile=1.2)

build_sprocket("sprocket_L", SPR_X, 1, True)
build_sprocket("sprocket_R", SPR_X, -1, False)
build_idler("idler_L", IDL_X, 1, True)
build_idler("idler_R", IDL_X, -1, False)

# track loop centreline (x, z), clockwise seen from +Y
SPR_R = 0.28
IDL_R = 0.26
track_loop = []
for k in range(12):
    ar = math.radians(95 - k * (170.0 / 11.0))
    track_loop.append((SPR_X + SPR_R * math.cos(ar), SPR_Z + SPR_R * math.sin(ar)))
track_loop += [(2.05, 0.065), (-1.90, 0.065)]
for k in range(12):
    ar = math.radians(-120 - k * (150.0 / 11.0))
    track_loop.append((IDL_X + IDL_R * math.cos(ar), IDL_Z + IDL_R * math.sin(ar)))
# close top run
track_loop += [(IDL_X, IDL_Z + IDL_R), (SPR_X, SPR_Z + SPR_R)]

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
    nlinks = max(1, int(round(total / 0.112)))
    pitch = total / nlinks
    link_mat = 0
    for k in range(nlinks):
        d = k * pitch + pitch * 0.5
        acc = 0.0
        for si, (x0, z0, x1, z1, l) in enumerate(segs):
            if d <= acc + l or si == len(segs) - 1:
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
        # guide tooth in the gap between the double wheels
        add_box_bm(bm, (pitch * 0.30, 0.085, 0.075),
                   (px - nx * 0.055, y * TRACK_Y, pz - nz * 0.055), rot=rot, bevel=0.005, mat_index=2)
        # track pin at the joint to the next link
        add_cyl_bm(bm, 0.016, 0.50,
                   center=(px + tx * pitch * 0.5, y * TRACK_Y, pz + tz * pitch * 0.5),
                   rot=ROT_X, segs=8, mat_index=2)
    return add_obj(name, bm, [M_TRACK_LINK, M_TRACK_PAD, M_STEEL_D], (0, 0, 0), parent=hull, uv_tile=1.2)

track_L = build_track("track_L", 1, True)
track_R = build_track("track_R", -1, False)

# ---------------- export ----------------
bpy.ops.export_scene.gltf(filepath="vehicle.glb", export_format='GLB', export_apply=True)
print("BUILD DONE objects:", len(bpy.data.objects))

```