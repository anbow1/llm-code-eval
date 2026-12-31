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

# ---------------- procedural surface images ----------------
# One shared world-space triplanar atlas (2048x2048, 180 px/m) so that dust,
# mud, streaks and wheel grime line up across every part of the vehicle.
AT = 2048
S_AT = 180.0
REG_TOP   = (0, 0, 1296, 720)     # x in [-3.6,3.6], y in [-2.0,2.0]
REG_SIDE  = (0, 736, 1296, 576)   # x in [-3.6,3.6], z in [0.0,3.2]
REG_FRONT = (1312, 0, 720, 576)   # y in [-2.0,2.0], z in [0.0,3.2]

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def noise2(u, v, cell, seed, period=128):
    rng = np.random.default_rng(seed)
    g = rng.random((period, period), dtype=np.float32)
    a, b = u / cell, v / cell
    ia, ib = np.floor(a).astype(np.int32), np.floor(b).astype(np.int32)
    fa, fb = a - ia, b - ib
    fa, fb = fa * fa * (3.0 - 2.0 * fa), fb * fb * (3.0 - 2.0 * fb)
    ia, ib = ia % period, ib % period
    ia1, ib1 = (ia + 1) % period, (ib + 1) % period
    g00, g10 = g[ib, ia], g[ib, ia1]
    g01, g11 = g[ib1, ia], g[ib1, ia1]
    return (g00 * (1 - fa) + g10 * fa) * (1 - fb) + (g01 * (1 - fa) + g11 * fa) * fb

def fbm2(u, v, cells, seed):
    out = np.zeros_like(u, dtype=np.float32)
    wsum = 0.0
    for i, c in enumerate(cells):
        w = 0.55 ** i
        out += w * noise2(u, v, c, seed + i * 31)
        wsum += w
    out /= wsum
    return np.clip((out - 0.5) * 1.75 + 0.5, 0.0, 1.0)

def srgb_encode(x):
    x = np.clip(x, 0.0, 1.0)
    return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1.0 / 2.4) - 0.055)

def region_fields(u, v, X, Y, Z, is_side, is_top, seed):
    """Compose all dirt and wear layers for one projection region."""
    nb = fbm2(u, v, (0.68, 0.35), seed + 1)       # 0.3-0.8 m patches
    nm = fbm2(u, v, (0.24, 0.11), seed + 5)       # medium mottling
    nf = fbm2(u, v, (0.075, 0.032), seed + 11)    # clumps / small patches
    ns = fbm2(u, v, (0.020, 0.011), seed + 17)    # 1-3 cm speckles
    nc = fbm2(u, v, (0.13, 0.065), seed + 23)     # 5-15 cm mud clumps
    streak_n = noise2(u, v * 0.065, 0.038, seed + 29)

    # faded upper surfaces and slightly different olive per panel
    fade = smoothstep(1.50, 2.25, Z) * (0.35 + 0.65 * nm) * 0.55
    glacis = smoothstep(0.65, 1.55, X) * smoothstep(1.18, 1.62, Z)
    dust_raw = 0.70 * nb + 0.22 * nm + 0.08 * nf + 0.26 * glacis + 0.03 * fade - 0.05
    dust = smoothstep(0.45, 0.66, dust_raw)

    # caked mud band: thicker around tow hooks and lower outer fender corners,
    # with a sharp ragged clumped edge and sparse higher splashes
    front = smoothstep(1.60, 3.05, X)
    hook = np.exp(-((X - 3.12) / 0.46) ** 2) * np.exp(-((np.abs(Y) - 0.62) / 0.58) ** 2)
    corner = np.exp(-((X - 2.94) / 0.44) ** 2) * np.exp(-((np.abs(Y) - 1.44) / 0.46) ** 2)
    mud_top = (0.55 + 0.12 * front + 0.26 * hook + 0.23 * corner
               + 0.22 * (nc - 0.5) + 0.15 * (nf - 0.5) + 0.07 * (ns - 0.5))
    mud = smoothstep(mud_top + 0.030, mud_top - 0.040, Z)
    mud *= smoothstep(0.28, 0.50, 0.55 * nc + 0.45 * nf + 0.16)
    splash = smoothstep(0.72, 0.88, 0.58 * nc + 0.42 * nf) * smoothstep(mud_top + 0.38, mud_top + 0.05, Z)
    mud = np.maximum(mud, splash * 0.80)

    # tan mud around the rims and lower halves of the six road wheels
    rim = np.zeros_like(Z, dtype=np.float32)
    if is_side:
        circles = [(1.70, 0.405, 0.305), (1.02, 0.405, 0.305), (0.34, 0.405, 0.305),
                   (-0.34, 0.405, 0.305), (-1.02, 0.405, 0.305), (-1.70, 0.405, 0.305),
                   (2.26, 0.52, 0.215), (-2.28, 0.66, 0.295)]
        for cx, cz, rad in circles:
            rr = np.sqrt((X - cx) ** 2 + (Z - cz) ** 2)
            ring = np.exp(-((rr - rad * 0.88) / (rad * 0.18)) ** 2)
            ring *= smoothstep(cz + 0.06, cz - 0.27, Z)
            rim = np.maximum(rim, ring)
        rim *= smoothstep(0.42, 0.68, 0.52 * nc + 0.48 * nf)

    # thin vertical dirt streaks under bolt rows and panel edges (vertical faces only)
    row_mask = np.zeros_like(Z, dtype=np.float32)
    for rz in (1.09, 1.34, 1.78, 1.99, 0.87):
        row_mask = np.maximum(row_mask,
                              smoothstep(rz + 0.01, rz - 0.05, Z) *
                              smoothstep(rz - 0.42, rz - 0.08, Z))
    streak = np.zeros_like(Z, dtype=np.float32)
    if not is_top:
        streak = smoothstep(0.64, 0.87, streak_n) * (0.16 + 0.84 * row_mask)
        streak *= (1.0 - mud * 0.85) * smoothstep(0.55, 1.0, Z)

    # chipped lighter paint and dry scratches
    chip = smoothstep(0.78, 0.92, ns) * smoothstep(0.48, 0.78, nf) * (0.35 + 0.65 * fade)

    # ground dust rising from the bottom
    gnd = smoothstep(1.45, 0.25, Z) * (0.45 + 0.55 * nb)

    ol = np.array([0.090, 0.100, 0.047], np.float32)
    fade_c = np.array([0.132, 0.130, 0.074], np.float32)
    dust_a = np.array([0.174, 0.178, 0.120], np.float32)
    dust_b = np.array([0.218, 0.214, 0.144], np.float32)
    mud_a = np.array([0.075, 0.048, 0.028], np.float32)
    mud_b = np.array([0.225, 0.155, 0.094], np.float32)
    gnd_c = np.array([0.160, 0.122, 0.074], np.float32)
    rim_c = np.array([0.225, 0.162, 0.098], np.float32)
    chip_c = np.array([0.195, 0.196, 0.122], np.float32)

    col = ol * (0.86 + 0.28 * nb)[..., None]
    col = col * (1 - fade[..., None]) + fade_c * fade[..., None]
    dc = dust_a * (1 - nm[..., None]) + dust_b * nm[..., None]
    dm = (dust * (0.72 + 0.18 * glacis))[..., None]
    col = col * (1 - dm) + dc * dm
    speck = (smoothstep(0.70, 0.87, ns) - 0.45 * smoothstep(0.70, 0.87, 1.0 - ns))
    sp = (speck * 0.135 * (0.10 + 0.90 * glacis))[..., None]
    col = col + sp * np.array([1.0, 0.96, 0.82], np.float32)
    gm = (gnd * 0.46)[..., None]
    col = col * (1 - gm) + gnd_c * gm
    col = col * (1 - 0.34 * streak[..., None])
    cm = (chip * 0.55)[..., None]
    col = col * (1 - cm) + chip_c * cm
    mc = mud_a * (1 - nc[..., None]) + mud_b * nc[..., None]
    col = col * (1 - mud[..., None]) + mc * mud[..., None]
    rm = (rim * 0.80)[..., None]
    col = col * (1 - rm) + rim_c * rm

    rough = np.clip(0.71 + 0.06 * nm - 0.07 * fade + 0.11 * dust + 0.24 * mud
                    + 0.06 * gnd - 0.11 * chip, 0.55, 0.97)
    bump = 0.58 * mud + 0.15 * dust + 0.15 * nc + 0.10 * ns + 0.05 * rim

    # rubber: dark with irregular 5-20 cm dusty olive-grey / brown patches,
    # tan caked mud concentrated around the rims and lower halves
    rub = np.array([0.028, 0.029, 0.027], np.float32) * (0.60 + 0.75 * nf)[..., None]
    wp = smoothstep(0.34, 0.66, 0.56 * nm + 0.44 * nc)
    wg = np.array([0.135, 0.133, 0.102], np.float32)
    rub = rub * (1 - (wp * 0.62)[..., None]) + wg * (wp * 0.62)[..., None]
    rg = np.clip(gnd * 0.22 + dust * 0.10, 0.0, 0.36)[..., None]
    rub = rub * (1 - rg) + gnd_c * rg
    wb = smoothstep(0.42, 0.65, 0.50 * nf + 0.50 * nc) * mud
    rub = rub * (1 - (wb * 0.72)[..., None]) + mc * (wb * 0.72)[..., None]
    rub = rub * (1 - (rim * 0.92)[..., None]) + rim_c * (rim * 0.92)[..., None]
    rough_r = np.clip(0.88 + 0.09 * (wb + rim), 0.82, 0.98)

    # dark recessed steel: stays dark, only patchy dust and mud
    std = np.array([0.048, 0.049, 0.045], np.float32) * (0.70 + 0.55 * nf)[..., None]
    sm = np.clip(dust * 0.12 + gnd * 0.22, 0.0, 0.32)[..., None]
    std = std * (1 - sm) + np.array([0.145, 0.120, 0.088], np.float32) * sm
    std = std * (1 - (mud * 0.65)[..., None]) + (mc * 0.82) * (mud * 0.65)[..., None]
    rough_s = np.clip(0.48 + 0.34 * (mud + gnd * 0.5) + 0.08 * dust, 0.40, 0.95)

    # tracks: worn bare steel with brown dust and dried mud in patches
    trk = np.array([0.105, 0.101, 0.090], np.float32) * (0.65 + 0.70 * nf)[..., None]
    tm = np.clip(dust * 0.35 + gnd * 0.50, 0.0, 0.65)[..., None]
    trk = trk * (1 - tm) + np.array([0.175, 0.140, 0.098], np.float32) * tm
    trk = trk * (1 - (mud * 0.80)[..., None]) + mc * (mud * 0.80)[..., None]
    rough_t = np.clip(0.44 + 0.40 * (mud + gnd * 0.5) + 0.16 * dust, 0.36, 0.96)

    # wheel hubs / lugs: dusty olive-grey with tan mud
    wh = col * np.array([1.02, 1.00, 0.99], np.float32) + (0.012 * nm)[..., None]

    return dict(col=col, wh=wh, rub=rub, std=std, trk=trk, mud=mc, noise=nc,
                rough=rough, rough_r=rough_r, rough_s=rough_s, rough_t=rough_t, bump=bump)

# fill the three atlas projections
F = {k: np.zeros((AT, AT, 3), np.float32) for k in ("col", "wh", "rub", "std", "trk", "mud")}
R = {k: np.zeros((AT, AT), np.float32) for k in ("paint", "rubber", "steel", "track")}
BUMP = np.zeros((AT, AT), np.float32)
REGIONS = (
    (REG_TOP,   False, True,  200),
    (REG_SIDE,  True,  False, 600),
    (REG_FRONT, False, False, 1000),
)
for (u0, v0, w, h), is_side, is_top, sd in REGIONS:
    if u0 == REG_TOP[0] and v0 == REG_TOP[1]:
        uu = np.linspace(-3.6, 3.6, w, dtype=np.float32)[None, :]
        vv = np.linspace(-2.0, 2.0, h, dtype=np.float32)[:, None]
        X = np.broadcast_to(uu, (h, w))
        Y = np.broadcast_to(vv, (h, w))
        Z = np.broadcast_to(np.where(X > 0.7, 1.75, 2.10), (h, w)).astype(np.float32)
        u, v = X, Y
    elif v0 == REG_SIDE[1]:
        uu = np.linspace(-3.6, 3.6, w, dtype=np.float32)[None, :]
        vv = np.linspace(0.0, 3.2, h, dtype=np.float32)[:, None]
        X = np.broadcast_to(uu, (h, w))
        Z = np.broadcast_to(vv, (h, w))
        Y = np.full((h, w), 1.8, np.float32)
        u, v = X, Z
    else:
        uu = np.linspace(-2.0, 2.0, w, dtype=np.float32)[None, :]
        vv = np.linspace(0.0, 3.2, h, dtype=np.float32)[:, None]
        Y = np.broadcast_to(uu, (h, w))
        Z = np.broadcast_to(vv, (h, w))
        X = np.full((h, w), 3.1, np.float32)
        u, v = Y, Z
    fld = region_fields(u, v, X, Y, Z, is_side, is_top, sd)
    for k in F:
        F[k][v0:v0 + h, u0:u0 + w] = fld[k]
    R["paint"][v0:v0 + h, u0:u0 + w] = fld["rough"]
    R["rubber"][v0:v0 + h, u0:u0 + w] = fld["rough_r"]
    R["steel"][v0:v0 + h, u0:u0 + w] = fld["rough_s"]
    R["track"][v0:v0 + h, u0:u0 + w] = fld["rough_t"]
    BUMP[v0:v0 + h, u0:u0 + w] = fld["bump"]

# normal map from the mud / dust height field
gy, gx = np.gradient(BUMP)
NORM = np.stack((-gx * 2.4, -gy * 2.4, np.ones_like(gx)), axis=2)
NORM /= np.linalg.norm(NORM, axis=2, keepdims=True)
NORM = NORM * 0.5 + 0.5

def make_image(name, data, is_color=True, half=False):
    if half:
        data = data[::2, ::2]
    h, w = data.shape[:2]
    img = bpy.data.images.new(name, width=w, height=h, alpha=True)
    if not is_color:
        img.colorspace_settings.name = 'Non-Color'
    if data.ndim == 2:
        arr = np.repeat(data[..., None], 3, axis=2)
    else:
        arr = data
    if is_color:
        arr = srgb_encode(arr)
    rgba = np.empty((h, w, 4), np.float32)
    rgba[..., :3] = np.clip(arr, 0.0, 1.0)
    rgba[..., 3] = 1.0
    img.pixels.foreach_set(np.ascontiguousarray(rgba).ravel())
    img.pack()
    return img

IMG_PAINT   = make_image("paint_base",  F["col"], True)
IMG_WORN    = make_image("paint_worn",  F["wh"], True)
IMG_DARK    = make_image("paint_dark",  F["col"] * 0.66, True)
IMG_RUBBER  = make_image("rubber_base", F["rub"], True, half=True)
IMG_STEEL   = make_image("steel_dark",  F["std"], True, half=True)
IMG_TRACK   = make_image("track_dust",  F["trk"], True, half=True)
IMG_MUD     = make_image("mud_dry",     F["mud"], True, half=True)
IMG_ROUGH   = make_image("paint_rough", R["paint"], False, half=True)
IMG_ROUGH_R = make_image("rubber_rough", R["rubber"], False, half=True)
IMG_ROUGH_S = make_image("steel_rough", R["steel"], False, half=True)
IMG_ROUGH_T = make_image("track_rough", R["track"], False, half=True)
IMG_NORM    = make_image("paint_normal", NORM, False, half=True)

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

def tex_mat(name, col_img, rough_img=None, norm_img=None, metallic=0.0):
    m = make_mat(name, (1, 1, 1), metallic=metallic)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexImage")
    tc.image = col_img
    nt.links.new(tc.outputs["Color"], b.inputs["Base Color"])
    if rough_img is not None:
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.image = rough_img
        nt.links.new(tr.outputs["Color"], b.inputs["Roughness"])
    if norm_img is not None:
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = norm_img
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.55
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m

M_PAINT   = tex_mat("paint_olive",    IMG_PAINT, IMG_ROUGH, IMG_NORM)
M_PAINT_D = tex_mat("paint_dark",     IMG_DARK,  IMG_ROUGH, IMG_NORM)
M_PAINT_W = tex_mat("paint_worn",     IMG_WORN,  IMG_ROUGH, IMG_NORM)
M_RUBBER  = tex_mat("rubber",         IMG_RUBBER, IMG_ROUGH_R)
M_STEEL   = tex_mat("bare_steel",     IMG_PAINT, IMG_ROUGH, IMG_NORM, metallic=0.55)
M_STEEL_D = tex_mat("steel_dark",     IMG_STEEL, IMG_ROUGH_S)
M_TRACK   = tex_mat("track_dusty",    IMG_TRACK, IMG_ROUGH_T)
M_MUD     = tex_mat("mud",            IMG_MUD, IMG_ROUGH)
M_GLASS   = make_mat("glass",         (0.55, 0.68, 0.72),    0.0, 0.06, trans=0.6)
M_ORANGE  = make_mat("lens_orange",   (1.0, 0.22, 0.02),     0.0, 0.18, emit=(0.25, 0.04, 0.0))
M_WHITE   = make_mat("lens_white",    (0.92, 0.92, 0.85),    0.0, 0.10)
M_CANVAS  = tex_mat("stowage",        IMG_DARK, IMG_ROUGH)
M_MARK    = make_mat("marking",       (0.33, 0.34, 0.25),    0.0, 0.88)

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

def add_tube_loop_bm(bm, pts, radius, ref=(1, 0, 0), segs=10, mat_index=0):
    """Closed smooth tube swept along a 3D polyline (round forged rings)."""
    n = len(pts)
    refv = Vector(ref)
    rings = []
    for i in range(n):
        p = Vector(pts[i])
        tang = (Vector(pts[(i + 1) % n]) - Vector(pts[(i - 1) % n])).normalized()
        u = tang.cross(refv).normalized()
        v = tang.cross(u).normalized()
        rings.append([bm.verts.new(p + radius * (math.cos(2 * PI * j / segs) * u +
                                                 math.sin(2 * PI * j / segs) * v))
                      for j in range(segs)])
    for i in range(n):
        ni = (i + 1) % n
        for j in range(segs):
            nj = (j + 1) % segs
            f = bm.faces.new((rings[i][j], rings[i][nj], rings[ni][nj], rings[ni][j]))
            f.material_index = mat_index
    return rings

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
IDL_X, IDL_Z, IDL_R = 2.26, 0.52, 0.215      # small front idler
SPR_X, SPR_Z, SPR_R = -2.28, 0.66, 0.295     # large rear drive sprocket

# ---------------- hull ----------------
hull_prof = [(-3.22, 0.45), (2.40, 0.45), (2.85, 0.50), (3.05, 0.62),
             (3.13, 0.78), (3.16, 0.98), (3.12, 1.18), (3.08, 1.40),
             (0.78, 2.10), (-3.22, 2.10)]
bm = bmesh.new()
add_prism_bm(bm, hull_prof, 2 * HALF_TUB, 0.0, bevel=0.03)
# upper sponsons above the tracks
for s in (-1, 1):
    add_box_bm(bm, (3.98, 0.85, 0.95), (-1.21, s * 1.32, 1.58), bevel=0.02)
# solid sloping front cheeks filling the triangle beneath the shallow glacis
cheek_prof = [(0.78, 1.06), (3.08, 1.22), (3.08, 1.40), (0.78, 2.10)]
for s in (-1, 1):
    add_prism_bm(bm, cheek_prof, 0.62, s * 1.31, bevel=0.025)
hull = add_obj("hull", bm, M_PAINT, (0, 0, 0))

# upper side armour panels (part of hull), starting behind the sloped front cheek
armor_prof = [(-3.10, 1.02), (1.22, 1.02), (0.52, 2.06), (-3.10, 2.06)]
bm = bmesh.new()
for s in (-1, 1):
    add_prism_bm(bm, armor_prof, 0.10, s * 1.72, bevel=0.018)
hull_armor = add_obj("hull_side_armor", bm, M_PAINT, (0, 0, 0), parent=hull)

# recessed louvered engine intake grille in the forward upper side band,
# plus dense ERA tile mounting lugs and border bolt heads
GX0, GX1 = -0.72, 0.42          # grille length 1.14 m
GZ0, GZ1 = 1.08, 1.86           # grille height 0.78 m
SEAMS = (-2.09, -1.23, -0.37, 0.49)

def armor_front_x(z):
    return 0.52 + (2.06 - z) / 1.04 * 0.70

bm_g = bmesh.new()      # [backing, frame, slats]
bm_b = bmesh.new()      # bolt heads
bm_s = bmesh.new()      # vertical seams
bm_l = bmesh.new()      # [lug plates, lug pins]
for s in (-1, 1):
    # dark recessed grille backing with raised frame and horizontal louvers
    add_box_bm(bm_g, (GX1 - GX0, 0.014, GZ1 - GZ0),
               ((GX0 + GX1) / 2, s * 1.769, (GZ0 + GZ1) / 2), bevel=0.003, mat_index=0)
    fw = 0.038
    for zc in (GZ0 + fw / 2, GZ1 - fw / 2):
        add_box_bm(bm_g, (GX1 - GX0 + 2 * fw, 0.048, fw),
                   ((GX0 + GX1) / 2, s * 1.790, zc), bevel=0.008, mat_index=1)
    for xc in (GX0 - fw / 2, GX1 + fw / 2):
        add_box_bm(bm_g, (fw, 0.048, GZ1 - GZ0),
                   (xc, s * 1.790, (GZ0 + GZ1) / 2), bevel=0.008, mat_index=1)
    for j in range(7):
        zc = GZ0 + 0.065 + j * ((GZ1 - GZ0 - 0.13) / 6.0)
        add_box_bm(bm_g, (GX1 - GX0 - 0.012, 0.052, 0.048),
                   ((GX0 + GX1) / 2, s * 1.793, zc),
                   rot=Matrix.Rotation(math.radians(s * 20), 4, 'X'),
                   bevel=0.006, mat_index=2)
    # panel seams (skip those hidden behind the grille)
    for sx in SEAMS:
        if GX0 - 0.03 < sx < GX1 + 0.03:
            continue
        add_box_bm(bm_s, (0.022, 0.012, 1.02), (sx, s * 1.773, 1.54), bevel=0.004)
    # two horizontal rows of small raised rectangular mounting lugs
    for zc in (1.34, 1.78):
        xf = armor_front_x(zc) - 0.11
        x = -2.98
        while x <= xf:
            in_grille = (GX0 - 0.07 < x < GX1 + 0.07) and (GZ0 - 0.05 < zc < GZ1 + 0.05)
            near_seam = any(abs(x - sx) < 0.055 for sx in SEAMS)
            if not in_grille and not near_seam:
                jx = random.uniform(-0.006, 0.006)
                jz = random.uniform(-0.004, 0.004)
                add_box_bm(bm_l, (0.070, 0.036, 0.056),
                           (x + jx, s * 1.785, zc + jz), bevel=0.006, mat_index=0)
                add_cyl_bm(bm_l, 0.009, 0.008,
                           center=(x + jx, s * 1.805, zc + jz),
                           rot=ROT_X, segs=8, mat_index=1)
            x += 0.25
    # dense round bolt heads along top, bottom and vertical panel edges
    for zc in (1.09, 1.99):
        x = -3.02
        while x <= armor_front_x(zc) - 0.09:
            if not (GX0 - 0.05 < x < GX1 + 0.05 and GZ0 - 0.04 < zc < GZ1 + 0.04):
                add_cyl_bm(bm_b, 0.011, 0.020, center=(x, s * 1.780, zc),
                           rot=ROT_X, segs=8)
            x += 0.17
    for sx in SEAMS:
        for zc in (1.18, 1.40, 1.62, 1.84):
            if not (GX0 - 0.05 < sx < GX1 + 0.05 and GZ0 - 0.04 < zc < GZ1 + 0.04):
                for ox in (-0.055, 0.055):
                    add_cyl_bm(bm_b, 0.010, 0.018, center=(sx + ox, s * 1.780, zc),
                               rot=ROT_X, segs=8)
    # sparse smaller bolts between the lug rows
    for i in range(9):
        bx = -2.90 + i * 0.43
        if not (GX0 - 0.05 < bx < GX1 + 0.05) and bx < armor_front_x(1.56) - 0.08:
            add_cyl_bm(bm_b, 0.010, 0.018, center=(bx, s * 1.780, 1.56),
                       rot=ROT_X, segs=8)
add_obj("side_armour_grilles", bm_g, [M_STEEL_D, M_PAINT, M_PAINT_D], (0, 0, 0), parent=hull_armor)
add_obj("side_armour_bolts", bm_b, M_STEEL_D, (0, 0, 0), parent=hull_armor)
add_obj("side_armour_seams", bm_s, M_PAINT_D, (0, 0, 0), parent=hull_armor)
add_obj("side_armour_lugs", bm_l, [M_PAINT_W, M_PAINT_D], (0, 0, 0), parent=hull_armor)

# shallow upper glacis: two large almost flat panels meeting at one raised central seam
SLOPE_X0, SLOPE_Z0 = 3.08, 1.40
slope_dx, slope_dz = 0.78 - 3.08, 2.10 - 1.40
slope_len = math.hypot(slope_dx, slope_dz)
tx, tz = slope_dx / slope_len, slope_dz / slope_len
nx, nz = tz, -tx          # outward normal up-forward
slope_ang = math.degrees(math.atan2(tz, -tx))
ROT_SLOPE = rot_y(slope_ang)

def slope_point(s, off=0.0):
    return (SLOPE_X0 + tx * s + nx * off, SLOPE_Z0 + tz * s + nz * off)

bm_panels = bmesh.new()
bm_bolts = bmesh.new()
for sgn in (-1, 1):
    px, pz = slope_point(slope_len * 0.5, 0.032)
    add_box_bm(bm_panels, (slope_len - 0.04, 1.30, 0.055), (px, sgn * 0.70, pz),
               rot=ROT_SLOPE, bevel=0.015)
# raised central seam with narrow flanking grooves, and a thin front lip
px, pz = slope_point(slope_len * 0.5, 0.058)
add_box_bm(bm_panels, (slope_len - 0.02, 0.10, 0.075), (px, 0.0, pz),
           rot=ROT_SLOPE, bevel=0.015, mat_index=1)
for gy in (-0.072, 0.072):
    px, pz = slope_point(slope_len * 0.5, 0.061)
    add_box_bm(bm_panels, (slope_len - 0.02, 0.022, 0.018), (px, gy, pz),
               rot=ROT_SLOPE, bevel=0.004, mat_index=2)
# narrow grooves marking the outer and upper borders of the two large plates
for gy in (-1.37, 1.37):
    px, pz = slope_point(slope_len * 0.5, 0.061)
    add_box_bm(bm_panels, (slope_len - 0.04, 0.025, 0.018), (px, gy, pz),
               rot=ROT_SLOPE, bevel=0.004, mat_index=2)
px, pz = slope_point(slope_len - 0.02, 0.061)
add_box_bm(bm_panels, (0.025, 2.76, 0.018), (px, 0.0, pz),
           rot=ROT_SLOPE, bevel=0.004, mat_index=2)
px, pz = slope_point(0.045, 0.045)
add_box_bm(bm_panels, (0.10, 2.78, 0.055), (px, 0.0, pz),
           rot=ROT_SLOPE, bevel=0.012)
# sparse small bolt heads across the two panels
for s in (0.16, 1.20, 2.24):
    ys = (-1.26, -0.90, -0.50, -0.18, 0.18, 0.50, 0.90, 1.26) if s != 1.20 else (-1.08, -0.36, 0.36, 1.08)
    for y in ys:
        bx, bz = slope_point(s, 0.064)
        add_cyl_bm(bm_bolts, 0.011, 0.018, center=(bx, y, bz), rot=ROT_SLOPE, segs=8)
hull_tiles = add_obj("front_armour_panels", bm_panels, [M_PAINT, M_PAINT_W, M_PAINT_D], (0, 0, 0), parent=hull)
hull_tile_bolts = add_obj("front_tile_bolts", bm_bolts, M_STEEL_D, (0, 0, 0), parent=hull)

# lower side skirts with handles and a muddy lower edge
for sgn, nm in ((1, "skirt_L"), (-1, "skirt_R")):
    bm = bmesh.new()
    add_box_bm(bm, (4.45, 0.07, 0.52), (0.05, sgn * 1.745, 0.79), bevel=0.018)
    add_box_bm(bm, (4.45, 0.066, 0.11), (0.05, sgn * 1.746, 0.59), bevel=0.008, mat_index=1)
    sk = add_obj(nm, bm, [M_PAINT, M_MUD], (0, 0, 0), parent=hull)
    # handles
    bm_h = bmesh.new()
    for i in range(6):
        hx = -1.70 + i * 0.68
        # staple handle: horizontal bar + two legs
        add_box_bm(bm_h, (0.30, 0.035, 0.035), (hx, sgn * 1.7825, 0.87), bevel=0.008)
        add_box_bm(bm_h, (0.035, 0.035, 0.10), (hx - 0.13, sgn * 1.7825, 0.92), bevel=0.006)
        add_box_bm(bm_h, (0.035, 0.035, 0.10), (hx + 0.13, sgn * 1.7825, 0.92), bevel=0.006)
    add_obj(nm + "_handles", bm_h, M_PAINT_W, (0, 0, 0), parent=sk)

# thick rounded armoured mudguard blisters over the front of each track
for sgn, nm in ((1, "mudguard_L"), (-1, "mudguard_R")):
    bm = bmesh.new()
    fprof = [(1.96, 1.10), (1.96, 1.26), (2.62, 1.28), (2.82, 1.26),
             (2.95, 1.21), (3.04, 1.12), (3.08, 1.00), (3.07, 0.84),
             (3.00, 0.73), (2.84, 0.69), (2.28, 0.69), (2.10, 0.82)]
    add_prism_bm(bm, fprof, 0.64, yc=sgn * 1.34, bevel=0.035)
    # vertical outer face wrapping down beside the front track
    wprof = [(2.22, 0.72), (2.32, 1.20), (2.80, 1.24), (2.97, 1.13),
             (3.02, 0.98), (3.00, 0.72)]
    add_prism_bm(bm, wprof, 0.055, yc=sgn * 1.655, bevel=0.025)
    # dark recessed access opening at the lower front of the blister
    add_box_bm(bm, (0.04, 0.34, 0.17), (3.075, sgn * 1.34, 0.80),
               bevel=0.008, mat_index=2)
    for oy in (-0.10, 0.10):
        add_box_bm(bm, (0.025, 0.025, 0.17), (3.095, sgn * 1.34 + oy, 0.80),
                   bevel=0.005, mat_index=2)
    add_obj(nm, bm, [M_PAINT, M_MUD, M_STEEL_D], (0, 0, 0), parent=hull)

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

def add_round_plate_x(bm, x0, x1, yc, zc, w, h, r, segs=6, mat_index=0):
    """Closed rounded-rectangle plate in the YZ plane, extruded along X."""
    hw, hh = w / 2.0, h / 2.0
    r = min(r, hw * 0.9, hh * 0.9)
    prof = []
    for cy, cz, a0 in ((hw - r, hh - r, 0), (-hw + r, hh - r, 90),
                       (-hw + r, -hh + r, 180), (hw - r, -hh + r, 270)):
        for i in range(segs + 1):
            a = math.radians(a0 + 90.0 * i / segs)
            prof.append((yc + cy + r * math.cos(a), zc + cz + r * math.sin(a)))
    n = len(prof)
    vf = [bm.verts.new((x0, y, z)) for y, z in prof]
    vb = [bm.verts.new((x1, y, z)) for y, z in prof]
    faces = [bm.faces.new(vf[::-1]), bm.faces.new(vb)]
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new((vf[i], vf[j], vb[j], vb[i])))
    for f in faces:
        f.material_index = mat_index
    return vf + vb

# rear ramp: wide full troop door, round personnel door on the right of the
# rear view (-Y) and a large rounded-square panel on the left (+Y)
ramp_prof = [(-3.30, 0.55), (-3.16, 0.55), (-3.14, 1.92), (-3.27, 1.95)]
bm = bmesh.new()
add_prism_bm(bm, ramp_prof, 2.80, 0.0, bevel=0.02)
ramp = add_obj("ramp", bm, M_PAINT, (0, 0, 0), parent=hull)

# oval/round personnel door (0.90 m diameter) in the right half from behind
bm = bmesh.new()
add_cyl_bm(bm, 0.465, 0.045, center=(-3.315, -0.62, 1.25), rot=ROT_Y, segs=32, bevel=0.010)
add_cyl_bm(bm, 0.405, 0.020, center=(-3.345, -0.62, 1.25), rot=ROT_Y, segs=32, bevel=0.006, mat_index=1)
# door hinges and latch handle
for zz in (0.98, 1.52):
    add_box_bm(bm, (0.055, 0.09, 0.09), (-3.345, -1.06, zz), bevel=0.010, mat_index=2)
add_box_bm(bm, (0.06, 0.22, 0.035), (-3.355, -0.35, 1.25), bevel=0.008, mat_index=2)
ramp_door = add_obj("ramp_door", bm, [M_PAINT, M_PAINT_D, M_STEEL_D], (0, 0, 0), parent=ramp)

# large rounded-square panel in the left half from behind
bm = bmesh.new()
add_round_plate_x(bm, -3.345, -3.295, 0.62, 1.25, 0.98, 1.06, 0.14, segs=5)
for zz in (0.90, 1.58):
    add_box_bm(bm, (0.045, 0.07, 0.08), (-3.355, 1.08, zz), bevel=0.008, mat_index=1)
add_box_bm(bm, (0.05, 0.16, 0.03), (-3.36, 0.20, 1.20), bevel=0.006, mat_index=1)
add_obj("ramp_square_panel", bm, [M_PAINT, M_STEEL_D], (0, 0, 0), parent=ramp)

# ramp hardware: outer frame, hinges, mud band, towing rings
bm = bmesh.new()
for z in (0.80, 1.70):
    for y in (-1.28, 1.28):
        add_cyl_bm(bm, 0.030, 0.16, center=(-3.32, y, z), rot=ROT_X, segs=10)
add_box_bm(bm, (0.05, 1.20, 0.14), (-3.30, 0.0, 0.61), bevel=0.01, mat_index=1)
for y in (-0.90, 0.90):
    add_cyl_bm(bm, 0.055, 0.035, center=(-3.33, y, 0.62), rot=ROT_Y, segs=16, mat_index=0)
    add_cyl_bm(bm, 0.045, 0.035, center=(-3.33, y, 0.56), rot=ROT_Y, segs=16, mat_index=0)
add_obj("ramp_hardware", bm, [M_STEEL_D, M_MUD], (0, 0, 0), parent=ramp)

# rear stowage boxes flanking the ramp, with tail lights above them
for sgn, nm in ((1, "rear_box_L"), (-1, "rear_box_R")):
    bm = bmesh.new()
    add_box_bm(bm, (0.28, 0.36, 0.72), (-3.24, sgn * 1.56, 1.44), bevel=0.025)
    add_box_bm(bm, (0.03, 0.28, 0.05), (-3.38, sgn * 1.56, 1.68), bevel=0.008, mat_index=1)
    add_box_bm(bm, (0.03, 0.28, 0.05), (-3.38, sgn * 1.56, 1.20), bevel=0.008, mat_index=1)
    add_obj(nm, bm, [M_PAINT, M_STEEL_D], (0, 0, 0), parent=hull)
    bm = bmesh.new()
    add_cyl_bm(bm, 0.085, 0.10, center=(0, 0, 0), rot=ROT_Y, segs=18, bevel=0.010)
    rl = add_obj("rear_light_" + ("L" if sgn > 0 else "R"), bm,
                 M_STEEL_D, (-3.28, sgn * 1.56, 1.92), parent=hull)
    bm = bmesh.new()
    add_cyl_bm(bm, 0.065, 0.025, center=(-0.05, 0, 0), rot=ROT_Y, segs=16)
    add_obj("rear_light_" + ("L" if sgn > 0 else "R") + "_lens", bm,
            M_ORANGE, (-3.28, sgn * 1.56, 1.92), parent=rl)

# tall narrow vertical armoured headlight boxes at both glacis corners
HL_POS = (2.74, 1.44, 1.62)
for sgn, nm in ((1, "headlight_L"), (-1, "headlight_R")):
    bm = bmesh.new()
    # tall narrow open box facing +X: dark back plate, four walls, raised outer cheek
    add_box_bm(bm, (0.035, 0.42, 0.44), (-0.105, 0, 0), bevel=0.008, mat_index=1)
    add_box_bm(bm, (0.24, 0.42, 0.035), (0.0, 0, 0.215), bevel=0.010)
    add_box_bm(bm, (0.24, 0.42, 0.035), (0.0, 0, -0.215), bevel=0.010)
    add_box_bm(bm, (0.24, 0.035, 0.46), (0.0, -0.192, 0), bevel=0.010)
    add_box_bm(bm, (0.24, 0.045, 0.50), (0.0, sgn * 0.205, 0.01), bevel=0.012)
    hl = add_obj(nm, bm, [M_PAINT, M_STEEL_D], (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hull)
    # large round white lamp low and inboard, smaller orange lamp stacked above and outboard
    bm = bmesh.new()
    add_cyl_bm(bm, 0.092, 0.04, center=(0.00, -sgn * 0.065, -0.015), rot=ROT_Y, segs=20, mat_index=1)
    add_cyl_bm(bm, 0.078, 0.05, center=(0.025, -sgn * 0.065, -0.015), rot=ROT_Y, segs=20)
    add_obj(nm + "_lens", bm, [M_WHITE, M_STEEL_D],
            (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hl)
    bm = bmesh.new()
    add_cyl_bm(bm, 0.078, 0.04, center=(0.00, sgn * 0.065, 0.135), rot=ROT_Y, segs=18, mat_index=1)
    add_cyl_bm(bm, 0.064, 0.05, center=(0.025, sgn * 0.065, 0.135), rot=ROT_Y, segs=18)
    add_obj(nm + "_orange", bm, [M_ORANGE, M_STEEL_D],
            (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hl)

# paired heavy hanging D-ring towing shackles on rectangular clevis plates
ring_outline = [(-0.036, 0.028), (0.0, 0.034), (0.036, 0.028),
                (0.062, -0.010), (0.070, -0.084), (0.066, -0.124),
                (0.050, -0.154), (0.021, -0.170), (0.0, -0.174),
                (-0.021, -0.170), (-0.050, -0.154), (-0.066, -0.124),
                (-0.070, -0.084), (-0.062, -0.010)]
bm_c = bmesh.new()
shackle_n = 0
for sgn in (-1, 1):
    for dy in (-0.11, 0.11):
        shackle_n += 1
        yc = sgn * 0.62 + dy
        zpin = 0.82
        tilt = math.radians(random.uniform(-3.0, 3.0))
        ct, st = math.cos(tilt), math.sin(tilt)
        # rectangular clevis plate with two upper mounting bolts
        add_box_bm(bm_c, (0.055, 0.105, 0.24), (3.140, yc, zpin + 0.075), bevel=0.012, mat_index=0)
        for oy in (-0.036, 0.036):
            add_cyl_bm(bm_c, 0.013, 0.022, center=(3.172, yc + oy, zpin + 0.16),
                       rot=ROT_Y, segs=8, mat_index=1)
        # forward ears, transverse pin and retaining nut
        for ox in (3.172, 3.210):
            add_box_bm(bm_c, (0.018, 0.072, 0.085), (ox, yc, zpin), bevel=0.005, mat_index=0)
        add_cyl_bm(bm_c, 0.017, 0.105, center=(3.175, yc, zpin), rot=ROT_Y, segs=12, mat_index=1)
        add_cyl_bm(bm_c, 0.028, 0.022, center=(3.226, yc, zpin), rot=ROT_Y, segs=6, mat_index=1)
        # individual hanging D-ring: forged eye boss and thick U-shaped loop
        bm = bmesh.new()
        add_cyl_bm(bm, 0.034, 0.042, center=(3.192, yc, zpin), rot=ROT_Y, segs=16, mat_index=0)
        pts = []
        for py, pz in ring_outline:
            pts.append((3.192, yc + py * ct - pz * st, zpin + py * st + pz * ct))
        add_tube_loop_bm(bm, pts, 0.018, ref=(1, 0, 0), segs=10, mat_index=0)
        add_obj("shackle_%d" % shackle_n, bm, M_PAINT, (0, 0, 0), parent=hull)
add_obj("towing_clevises", bm_c, [M_PAINT, M_STEEL_D], (0, 0, 0), parent=hull)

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

# TOW launcher folded against the left (+Y) turret side: one low, compact
# armoured box enclosing both missile tubes, with covered tube mouths
LAUNCH_LOC = (-0.36, 0.98, 2.40)
LT = rot_y(3.0)
bm = bmesh.new()
# short inboard mounting arm from the turret side (turret-local, untilted)
add_box_bm(bm, (0.38, 0.34, 0.16), (-0.08, -0.40, -0.16), bevel=0.018, mat_index=1)
add_cyl_bm(bm, 0.065, 0.16, center=(-0.08, -0.40, -0.22), rot=ROT_Y, segs=12, mat_index=1)
pre = set(bm.verts)
# flat-sided rectangular armoured housing (about 0.3 of hull width, low on the turret)
add_box_bm(bm, (1.00, 0.72, 0.50), (0, 0, 0), bevel=0.040)
# rounded closed front cap; both missile-tube doors are enclosed at the rear
add_box_bm(bm, (0.08, 0.70, 0.48), (0.50, 0, 0), bevel=0.035)
for oy in (-0.17, 0.17):
    add_box_bm(bm, (0.032, 0.28, 0.31), (-0.505, oy, 0), bevel=0.018, mat_index=1)
    add_box_bm(bm, (0.018, 0.22, 0.25), (-0.520, oy, 0), bevel=0.012, mat_index=2)
# D-shaped rounded vertical cover on the outboard face (one clean prism)
dprof = [(0.45, -0.205), (0.45, 0.205), (0.26, 0.205)]
for k in range(1, 12):
    a = math.radians(90 + 180 * k / 12)
    dprof.append((0.26 + 0.205 * math.cos(a), 0.205 * math.sin(a)))
add_prism_bm(bm, dprof, 0.038, yc=0.375, bevel=0.008)
add_box_bm(bm, (0.055, 0.030, 0.09), (-0.06, 0.375, 0.05), bevel=0.007, mat_index=1)
add_box_bm(bm, (0.17, 0.035, 0.030), (-0.28, 0.375, -0.05), bevel=0.007, mat_index=1)
add_box_bm(bm, (0.94, 0.73, 0.045), (0, 0, -0.260), bevel=0.012)
for v in bm.verts:
    if v not in pre:
        v.co = LT @ v.co
launcher = add_obj("launcher", bm, [M_PAINT, M_PAINT_D, M_RUBBER], LAUNCH_LOC, parent=turret)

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

def add_ring_bm(bm, ro, ri, d, segs=30, mat_index=0):
    """Closed annular wheel rim with its axle along Y."""
    vf, vf_i, vb, vb_i = [], [], [], []
    for i in range(segs):
        a = 2 * PI * i / segs
        co, si = math.cos(a), math.sin(a)
        vf.append(bm.verts.new((ro * co, -d / 2, ro * si)))
        vf_i.append(bm.verts.new((ri * co, -d / 2, ri * si)))
        vb.append(bm.verts.new((ro * co, d / 2, ro * si)))
        vb_i.append(bm.verts.new((ri * co, d / 2, ri * si)))
    faces = []
    for i in range(segs):
        j = (i + 1) % segs
        faces.append(bm.faces.new((vf[i], vf[j], vf_i[j], vf_i[i])))
        faces.append(bm.faces.new((vb_i[i], vb_i[j], vb[j], vb[i])))
        faces.append(bm.faces.new((vf[i], vb[i], vb[j], vf[j])))
        faces.append(bm.faces.new((vf_i[i], vf_i[j], vb_i[j], vb_i[i])))
    for f in faces:
        f.material_index = mat_index

def build_sprocket(name, x, y, is_left):
    bm = bmesh.new()
    # perforated toothed wheel: rim ring, hub and six spokes leave open holes
    add_ring_bm(bm, SPR_R, SPR_R - 0.085, 0.32, segs=32)
    add_cyl_bm(bm, 0.095, 0.44, center=(0, 0, 0), rot=ROT_X, segs=20, bevel=0.008)
    for k in range(6):
        a = k * 2 * PI / 6
        rot = Matrix.Rotation(-a, 4, 'Y')
        add_box_bm(bm, (0.19, 0.26, 0.055), (0.16 * math.cos(a), 0, 0.16 * math.sin(a)),
                   rot=rot, bevel=0.008)
    for k in range(12):
        a = k * 2 * PI / 12
        rot = Matrix.Rotation(-a, 4, 'Y')
        add_box_bm(bm, (0.095, 0.36, 0.065),
                   ((SPR_R + 0.022) * math.cos(a), 0, (SPR_R + 0.022) * math.sin(a)),
                   rot=rot, bevel=0.008)
    return add_obj(name, bm, M_TRACK, (x, y * TRACK_Y, SPR_Z), parent=hull)

def build_idler(name, x, y, is_left):
    bm = bmesh.new()
    add_cyl_bm(bm, IDL_R, 0.32, center=(0, 0, 0), rot=ROT_X, segs=26, bevel=0.018)
    add_cyl_bm(bm, 0.095, 0.40, center=(0, 0, 0), rot=ROT_X, segs=18, bevel=0.008)
    add_cyl_bm(bm, 0.145, 0.34, center=(0, 0, 0), rot=ROT_X, segs=20, bevel=0.008)
    return add_obj(name, bm, M_TRACK, (x, y * TRACK_Y, IDL_Z), parent=hull)

build_sprocket("sprocket_L", SPR_X, 1, True)
build_sprocket("sprocket_R", SPR_X, -1, False)
build_idler("idler_L", IDL_X, 1, True)
build_idler("idler_R", IDL_X, -1, False)

# track centreline: convex hull of the road wheels, front idler and rear
# sprocket. It lies flat on the ground only under the six road wheels and
# rises in smooth tangents to the idler and the sprocket.
track_circles = [(IDL_X, IDL_Z, IDL_R + 0.04)]
track_circles += [(wx, WHEEL_Z, WHEEL_R + 0.035) for wx in WHEEL_X]
track_circles += [(SPR_X, SPR_Z, SPR_R + 0.05)]
cloud = []
for cx, cz, r in track_circles:
    for k in range(48):
        a = k * 2 * PI / 48
        cloud.append((cx + r * math.cos(a), cz + r * math.sin(a)))

def convex_hull(pts):
    pts = sorted(set(pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]   # counter-clockwise

track_loop = convex_hull(cloud)[::-1]  # clockwise: outward normal is (-tz, tx)

def build_track(name, y, is_left):
    bm = bmesh.new()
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
    nlinks = int(round(total / 0.13))
    pitch = total / nlinks
    for k in range(nlinks):
        d = k * pitch + pitch * 0.5
        acc = 0.0
        for (x0, z0, x1, z1, l) in segs:
            if d <= acc + l or (x0, z0, x1, z1, l) is segs[-1]:
                u = max(0.0, min(1.0, (d - acc) / l))
                px = x0 + (x1 - x0) * u
                pz = z0 + (z1 - z0) * u
                tx = (x1 - x0) / l
                tz = (z1 - z0) / l
                break
            acc += l
        nx, nz = -tz, tx
        ang = math.degrees(math.atan2(-tz, tx))
        rot = rot_y(ang)
        add_box_bm(bm, (pitch * 0.88, TRACK_W, 0.07), (px, y * TRACK_Y, pz), rot=rot, bevel=0.008)
        add_box_bm(bm, (pitch * 0.66, 0.40, 0.028),
                   (px + nx * 0.049, y * TRACK_Y, pz + nz * 0.049), rot=rot, bevel=0.005, mat_index=1)
    return add_obj(name, bm, [M_TRACK, M_MUD], (0, 0, 0), parent=hull)

track_L = build_track("track_L", 1, True)
track_R = build_track("track_R", -1, False)

# ---------------- world-space triplanar atlas UVs ----------------
def assign_atlas_uvs():
    bpy.context.view_layer.update()
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        me = ob.data
        uvl = me.uv_layers.new(name="UVMap")
        mw = ob.matrix_world
        nm = mw.to_3x3()
        for poly in me.polygons:
            n = (nm @ poly.normal).normalized()
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            if az >= ax and az >= ay:
                u0, v0, w, h = REG_TOP
                proj = 0
            elif ay >= ax:
                u0, v0, w, h = REG_SIDE
                proj = 1
            else:
                u0, v0, w, h = REG_FRONT
                proj = 2
            for li in poly.loop_indices:
                p = mw @ me.vertices[me.loops[li].vertex_index].co
                if proj == 0:
                    uu, vv = p.x + 3.6, p.y + 2.0
                elif proj == 1:
                    uu, vv = p.x + 3.6, p.z
                else:
                    uu, vv = p.y + 2.0, p.z
                px = min(max(uu * S_AT, 1.0), w - 2.0)
                py = min(max(vv * S_AT, 1.0), h - 2.0)
                uvl.data[li].uv = ((u0 + px) / AT, (v0 + py) / AT)

assign_atlas_uvs()

# ---------------- export ----------------
bpy.ops.export_scene.gltf(filepath="vehicle.glb", export_format='GLB', export_apply=True)
print("BUILD DONE objects:", len(bpy.data.objects))

```