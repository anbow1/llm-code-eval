```python
"""M2A2 Bradley IFV - procedural Blender 5.3 build script.
Coordinates: metres, Z up, +X forward, +Y left (photo side)."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

RNG = random.Random(41042)
NP_RNG = np.random.default_rng(41042)

# ------------------------------------------------------------------ scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for block in list(bpy.data.meshes):
    if block.users == 0:
        bpy.data.meshes.remove(block)
for block in list(bpy.data.materials):
    bpy.data.materials.remove(block)


def smooth(a):
    return a * a * (3.0 - 2.0 * a)


def vnoise(H, W, gx, gy, seed, tile_x=True, tile_y=False):
    """Fast bilinear value noise on an HxW grid."""
    rng = np.random.default_rng(seed)
    g = rng.random((gy + 2, gx + 2), dtype=np.float32)
    if tile_x:
        g[:, -2] = g[:, 0]
        g[:, -1] = g[:, 1]
    if tile_y:
        g[-2, :] = g[0, :]
        g[-1, :] = g[1, :]
    ys = np.linspace(0, gy, H, endpoint=False, dtype=np.float32)
    xs = np.linspace(0, gx, W, endpoint=False, dtype=np.float32)
    x0 = np.floor(xs).astype(np.int32)
    y0 = np.floor(ys).astype(np.int32)
    fx = smooth(xs - x0)[None, :]
    fy = smooth(ys - y0)[:, None]
    g00 = g[y0[:, None], x0[None, :]]
    g10 = g[y0[:, None], x0[None, :] + 1]
    g01 = g[y0[:, None] + 1, x0[None, :]]
    g11 = g[y0[:, None] + 1, x0[None, :] + 1]
    return (g00 * (1 - fx) + g10 * fx) * (1 - fy) + (g01 * (1 - fx) + g11 * fx) * fy


def fbm(H, W, gx, gy, seed, octaves=4, tile_x=True, tile_y=False):
    out = np.zeros((H, W), dtype=np.float32)
    amp = 1.0
    tot = 0.0
    for i in range(octaves):
        out += amp * vnoise(H, W, gx << i, gy << i, seed + i * 97, tile_x, tile_y)
        tot += amp
        amp *= 0.52
    return out / tot


import zlib, struct, os, json

TEX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_tex_tmp')


def write_png(path, rgb):
    """Write an 8-bit RGB PNG with only stdlib + numpy."""
    h, w = rgb.shape[:2]
    data = (np.clip(rgb, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
    raw = b''.join(b'\x00' + data[y].tobytes() for y in range(h))
    def chunk(tag, payload):
        return (struct.pack('>I', len(payload)) + tag + payload +
                struct.pack('>I', zlib.crc32(tag + payload) & 0xffffffff))
    png = (b'\x89PNG\r\n\x1a\n' +
           chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) +
           chunk(b'IDAT', zlib.compress(raw, 5)) + chunk(b'IEND', b''))
    with open(path, 'wb') as fh:
        fh.write(png)


def img_from_arrays(name, rgb, rough=None, normal=None):
    """Create packed image(s) from float arrays in [0,1]."""
    os.makedirs(TEX_DIR, exist_ok=True)
    def make(nm, arr, colorspace):
        path = os.path.join(TEX_DIR, nm + '.png')
        write_png(path, arr)
        im = bpy.data.images.load(path, check_existing=False)
        im.name = nm
        im.colorspace_settings.name = colorspace
        im.pack()
        return im
    c = make(name + '_col', rgb, 'sRGB')
    r = make(name + '_rough', np.repeat(rough[:, :, None], 3, axis=2), 'Non-Color') if rough is not None else None
    n = make(name + '_norm', normal, 'Non-Color') if normal is not None else None
    return c, r, n


def normal_from_height(height, strength=2.0):
    gy, gx = np.gradient(height.astype(np.float32))
    nx = -gx * strength
    ny = -gy * strength
    nz = np.ones_like(nx)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    out = np.empty((height.shape[0], height.shape[1], 3), dtype=np.float32)
    out[:, :, 0] = 0.5 + 0.5 * nx / l
    out[:, :, 1] = 0.5 + 0.5 * ny / l
    out[:, :, 2] = 0.5 + 0.5 * nz / l
    return out


# ------------------------------------------------------------------ textures
H, W = 2048, 2048
macro = fbm(H, W, 4, 4, 101, 3)
med = fbm(H, W, 16, 18, 202, 4)
fine = fbm(H, W, 64, 72, 303, 3)
mud_n = fbm(H, W, 10, 14, 404, 4)
streak_n = fbm(H, W, 90, 8, 505, 3)
chalk_n = fbm(H, W, 26, 5, 515, 3)

# Vertical zone: rows 0..0.80H map to z = 0..3.20 m. U spans 4.0 m (tileable).
rv = int(0.80 * H)
z = np.linspace(0.0, 3.20, rv, dtype=np.float32)[:, None]
u = np.linspace(0.0, 4.0, W, dtype=np.float32)[None, :]

panel = (np.floor(u / 0.42) * 1.7 + np.floor(z / 0.36) * 2.3)
panel_hash = np.mod(np.sin(panel * 12.9898) * 43758.5453, 1.0).astype(np.float32)

base = np.empty((H, W, 3), dtype=np.float32)
base[:] = np.array([0.440, 0.420, 0.290], dtype=np.float32)

# per-panel slight green variation, faded sun-bleached upper surfaces
pv = (panel_hash - 0.5) * 0.065 + (macro[:rv] - 0.5) * 0.115 + (med[:rv] - 0.5) * 0.080
fade = np.clip((z - 0.9) / 1.6, 0, 1) * (0.055 + 0.045 * macro[:rv])
col = np.empty((rv, W, 3), dtype=np.float32)
col[:, :, 0] = 0.425 + pv + fade * 1.05
col[:, :, 1] = 0.395 + pv + fade * 0.95
col[:, :, 2] = 0.258 + pv * 0.8 + fade * 1.05

# chalky dust patches and fine dust speckle on sunlit upper faces
dust_col = np.array([0.74, 0.70, 0.56], dtype=np.float32)
chalk_patch = np.clip((med[:rv] - 0.46) * 3.2, 0, 1) * \
              np.clip((macro[:rv] - 0.40) * 2.4, 0, 1) * \
              np.clip((z - 0.85) / 0.65, 0, 1) * 0.56
speck = np.clip((fine[:rv] - 0.52) * 3.8, 0, 1) * \
        np.clip((z - 0.70) / 0.75, 0, 1) * 0.44
dust_up = np.clip(chalk_patch + speck, 0, 0.68)
col = col * (1 - dust_up[:, :, None]) + dust_col[None, None, :] * dust_up[:, :, None]

# dark olive-brown mottles between the dusty patches
dark_patch = np.clip((0.50 - med[:rv]) * 2.8, 0, 1) * \
             np.clip((macro[:rv] - 0.40) * 2.0, 0, 1) * 0.42
col = col * (1 - dark_patch[:, :, None]) + \
      np.array([0.215, 0.200, 0.135], dtype=np.float32)[None, None, :] * dark_patch[:, :, None]

# dust growing toward the ground
dust = np.clip((1.15 - z) / 1.15, 0, 1) ** 1.3 * (0.10 + 0.14 * med[:rv])
col = col * (1 - dust[:, :, None]) + dust_col[None, None, :] * dust[:, :, None]

# fine mottled drips from the top rail and bolt rows, broken up by speckle
streak_h = np.clip((streak_n[:rv] - 0.58) * 3.5, 0, 1) * \
           (0.55 + 0.45 * fine[:rv])
streak_fade = np.zeros_like(z)
for zs, amp in [(1.95, 0.10), (1.62, 0.06), (1.32, 0.04), (1.05, 0.02)]:
    streak_fade += amp * np.exp(-np.maximum(0.0, zs - z) / 0.42) * (z <= zs)
st = np.clip(streak_h * streak_fade, 0, 0.14)
rust_col = np.array([0.20, 0.16, 0.11], dtype=np.float32)
col = col * (1 - st[:, :, None]) + rust_col[None, None, :] * st[:, :, None]

# broad patchy grime and reddish-brown dust, broken into small mottles
grime = np.clip((mud_n[:rv] - 0.34) * 1.6, 0, 1) * \
        (0.45 + 0.55 * med[:rv]) * np.clip((1.75 - z) / 1.2, 0, 1) * 0.36
grime += np.clip((fine[:rv] - 0.64) * 2.5, 0, 1) * 0.11
grime_col = np.array([0.17, 0.135, 0.085], dtype=np.float32)
col = col * (1 - grime[:, :, None]) + grime_col[None, None, :] * grime[:, :, None]

# dried mud with ragged, patchy upper edge and splatter, kept to the lower hull
mud_top = 1.08 + (mud_n[:rv] - 0.5) * 0.55 + (med[:rv] - 0.5) * 0.30
mud_patch = smooth(np.clip((med[:rv] - 0.34) * 2.6, 0, 1))
mud = smooth(np.clip((mud_top - z) / 0.16, 0, 1)) * (0.66 + 0.32 * mud_patch)
splat = np.clip((fine[:rv] - 0.58) * 5.0, 0, 1) * np.clip((1.75 - z) / 1.0, 0, 1) * 0.58
mud = np.clip(mud + splat, 0, 0.94)
mud_col = np.empty((rv, W, 3), dtype=np.float32)
mv = (med[:rv] - 0.5) * 0.09 + (fine[:rv] - 0.5) * 0.05
mud_col[:, :, 0] = 0.135 + mv
mud_col[:, :, 1] = 0.100 + mv * 0.8
mud_col[:, :, 2] = 0.060 + mv * 0.6
col = col * (1 - mud[:, :, None]) + mud_col * mud[:, :, None]

# pale mineral runs on upper side walls and glacis
chalk = np.clip((chalk_n[:rv] - 0.50) * 3.4, 0, 1) * (0.55 + 0.45 * fine[:rv]) * \
        np.clip((z - 1.10) / 0.45, 0, 1) * 0.50
col = col * (1 - chalk[:, :, None]) + np.array([0.82, 0.80, 0.69], dtype=np.float32)[None, None, :] * chalk[:, :, None]

# chipped paint and thin scratches
seam_u = np.abs(np.mod(u + 0.021, 0.42) - 0.21)
seam_z = np.abs(np.mod(z + 0.018, 0.36) - 0.18)
near_seam = np.clip(1.0 - np.minimum(seam_u / 0.025, seam_z / 0.025), 0, 1)
chip = np.clip((fine[:rv] - 0.74) * 6.0, 0, 1) * (0.25 + 0.75 * near_seam)
chip_col = np.array([0.53, 0.53, 0.41], dtype=np.float32)
col = col * (1 - chip[:, :, None] * 0.6) + chip_col[None, None, :] * (chip[:, :, None] * 0.6)
# dirt packed along panel seams
seam_dirt = near_seam * np.clip((med[:rv] - 0.34) * 1.8, 0, 1) * 0.46
col = col * (1 - seam_dirt[:, :, None]) + grime_col[None, None, :] * seam_dirt[:, :, None]

rough = np.full((H, W), 0.70, dtype=np.float32)
rough[:rv] = 0.66 + 0.14 * (med[:rv] - 0.5) + 0.06 * dust + 0.10 * grime
rough[:rv] = rough[:rv] * (1 - mud) + 0.95 * mud
rough[:rv] = rough[:rv] * (1 - chip * 0.6) + 0.38 * chip * 0.6

height = np.zeros((H, W), dtype=np.float32)
height[:rv] = 0.25 * macro[:rv] + 0.22 * med[:rv] + 0.12 * fine[:rv] + 0.55 * mud - 0.2 * chip
height[:rv] += 0.10 * st

# Top zone (rows 0.62H..H): faded, dusty horizontal surfaces
rt = int(0.62 * H)
tz = np.linspace(0, 1, H - rt, dtype=np.float32)[:, None]
top_m = macro[rt:]
top_f = fine[rt:]
top_med = med[rt:]
top_pv = (top_m - 0.5) * 0.12 + (top_med - 0.5) * 0.08
tc = np.empty((H - rt, W, 3), dtype=np.float32)
tc[:, :, 0] = 0.415 + top_pv
tc[:, :, 1] = 0.388 + top_pv
tc[:, :, 2] = 0.252 + top_pv * 0.9
td = np.clip((top_med - 0.44) * 2.1, 0, 0.52) * 0.75 + \
     np.clip((top_f - 0.50) * 3.4, 0, 0.38)
tc = tc * (1 - td[:, :, None]) + dust_col[None, None, :] * td[:, :, None]
t_dark = np.clip((0.48 - top_med) * 2.5, 0, 1) * 0.36
tc = tc * (1 - t_dark[:, :, None]) + \
     np.array([0.215, 0.200, 0.135], dtype=np.float32)[None, None, :] * t_dark[:, :, None]
# weather turret and upper fittings too: dark drips, dust patches, pale mineral runs
nt = min(rv, H) - rt
tst = (st[rt:rv] if nt > 0 else np.zeros((1, W), dtype=np.float32)) * 0.45
tch = (chalk[rt:rv] if nt > 0 else np.zeros((1, W), dtype=np.float32)) * 0.50
tgr = np.clip((mud_n[rt:] - 0.32) * 1.5, 0, 0.48) * (0.5 + 0.5 * top_med)
tc[:nt] = tc[:nt] * (1 - tst[:, :, None]) + rust_col[None, None, :] * tst[:, :, None]
tc[:nt] = tc[:nt] * (1 - tgr[:nt, :, None]) + grime_col[None, None, :] * tgr[:nt, :, None]
tc[:nt] = tc[:nt] * (1 - tch[:, :, None]) + np.array([0.70, 0.68, 0.58], dtype=np.float32)[None, None, :] * tch[:, :, None]
tchip = np.clip((top_f - 0.78) * 5.0, 0, 1) * 0.5
tc = tc * (1 - tchip[:, :, None] * 0.5) + chip_col[None, None, :] * tchip[:, :, None] * 0.5
base[rt:] = tc
rough[rt:rv] = 0.68 + 0.12 * (top_med[:nt] - 0.5) + 0.10 * tst
rough[rv:] = 0.68 + 0.12 * (top_med[nt:] - 0.5)
height[rt:] = 0.25 * top_m + 0.20 * top_med + 0.14 * top_f - 0.12 * tchip

# fine pale chalk flecks on painted upper plates
fleck = np.clip((fine[:rv] - 0.71) * 4.2, 0, 1) * \
        np.clip((z - 0.80) / 0.55, 0, 1)
fcol = np.array([0.78, 0.76, 0.64], dtype=np.float32)
col = col * (1 - fleck[:, :, None] * 0.26) + fcol[None, None, :] * (fleck[:, :, None] * 0.26)

# thin scratches in both zones
for i in range(220):
    x0 = int(NP_RNG.integers(0, W))
    y0 = int(NP_RNG.integers(0, H))
    ln = int(NP_RNG.integers(10, 80))
    slope = NP_RNG.uniform(-0.7, 0.7)
    for t in range(ln):
        xi = int(x0 + t * slope) % W
        yi = min(H - 1, y0 + t)
        if yi < 0:
            continue
        f = 0.28 * (1.0 - t / ln)
        arr = col if yi < rv else base
        arr[yi, xi] = arr[yi, xi] * (1 - f) + np.array([0.60, 0.59, 0.48]) * f
        height[yi, xi] -= 0.10 * (1.0 - t / ln)

base[:rv] = col

norm = normal_from_height(height, strength=1.6)
paint_col, paint_rough, paint_norm = img_from_arrays('paint', base, rough, norm)

# tan / sand paint for hatch interiors and sight housing
tn = fbm(512, 512, 8, 8, 606, 4)
tf = fbm(512, 512, 48, 48, 707, 2)
tan_rgb = np.empty((512, 512, 3), dtype=np.float32)
tv = (tn - 0.5) * 0.14 + (tf - 0.5) * 0.07
tg = np.clip((tn - 0.52) * 1.4, 0, 0.25)
tan_rgb[:, :, 0] = 0.56 + tv - tg * 0.22
tan_rgb[:, :, 1] = 0.46 + tv * 0.9 - tg * 0.20
tan_rgb[:, :, 2] = 0.33 + tv * 0.75 - tg * 0.15
tan_rough = 0.74 + 0.1 * (tn - 0.5)
tan_col, tan_rough_im, tan_norm = img_from_arrays('tan', tan_rgb, tan_rough, normal_from_height(0.3 * tn + 0.2 * tf, 1.2))

# rubber
rn = fbm(512, 512, 12, 12, 808, 4)
rf = fbm(512, 512, 64, 64, 909, 2)
rmud = smooth(np.clip((rn - 0.44) * 2.8, 0, 1)) * 0.78 + \
       np.clip((rf - 0.56) * 3.0, 0, 1) * 0.25
rmud = np.clip(rmud, 0, 0.92)
rub = np.empty((512, 512, 3), dtype=np.float32)
rub[:, :, 0] = 0.095 + 0.04 * (rf - 0.5)
rub[:, :, 1] = 0.090 + 0.04 * (rf - 0.5)
rub[:, :, 2] = 0.082 + 0.035 * (rf - 0.5)
rub = rub * (1 - rmud[:, :, None]) + np.array([0.145, 0.105, 0.062])[None, None, :] * rmud[:, :, None]
rub_rough = 0.82 + 0.13 * rmud + 0.05 * (rf - 0.5)
rub_col, rub_rough_im, rub_norm = img_from_arrays('rubber', rub, rub_rough, normal_from_height(0.4 * rf + 0.3 * rn, 1.4))

# bare / worn steel
sn = fbm(512, 512, 10, 10, 1111, 4)
sf = fbm(512, 512, 60, 60, 1212, 3)
srust = smooth(np.clip((sn - 0.44) * 3.0, 0, 1))
smud = smooth(np.clip((sf - 0.52) * 2.5, 0, 1)) * 0.30
steel = np.empty((512, 512, 3), dtype=np.float32)
steel[:, :, 0] = 0.24 + 0.07 * (sf - 0.5)
steel[:, :, 1] = 0.235 + 0.07 * (sf - 0.5)
steel[:, :, 2] = 0.215 + 0.06 * (sf - 0.5)
steel = steel * (1 - srust[:, :, None]) + np.array([0.37, 0.22, 0.12])[None, None, :] * srust[:, :, None]
steel = steel * (1 - smud[:, :, None]) + np.array([0.15, 0.11, 0.065])[None, None, :] * smud[:, :, None]
steel_rough = 0.38 + 0.45 * srust + 0.35 * smud + 0.08 * (sf - 0.5)
steel_col, steel_rough_im, steel_norm = img_from_arrays('steel', steel, steel_rough, normal_from_height(0.3 * sf + 0.2 * sn, 1.2))


def tex_material(name, col, rough=None, norm=None, metallic=0.0, strength=1.0, tint=(1.0, 1.0, 1.0)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*tint, 1.0)
    bsdf.inputs['Metallic'].default_value = metallic
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = col
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if rough is not None:
        rt = nt.nodes.new('ShaderNodeTexImage')
        rt.image = rough
        nt.links.new(rt.outputs['Color'], bsdf.inputs['Roughness'])
    if norm is not None:
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = strength
        nt.nodes.new('ShaderNodeTexImage').image = norm
        tnode = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image == norm][0]
        nt.links.new(tnode.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def dry_paint_material(name, col, rough, norm, dv=-0.24):
    """Same paint sheet, sampled higher up so low parts stay olive, not caked mud."""
    m = tex_material(name, col, rough, norm)
    nt = m.node_tree
    mapping = nt.nodes.new('ShaderNodeMapping')
    mapping.inputs['Location'].default_value = (0.0, dv, 0.0)
    src = None
    for node in list(nt.nodes):
        if node.type == 'TEX_IMAGE' and node.image in (col, rough, norm):
            if src is None and node.inputs['Vector'].links:
                src = node.inputs['Vector'].links[0].from_socket
            for link in list(node.inputs['Vector'].links):
                nt.links.remove(link)
            nt.links.new(mapping.outputs['Vector'], node.inputs['Vector'])
    if src is None:
        src = nt.nodes.new('ShaderNodeTexCoord').outputs['UV']
    nt.links.new(src, mapping.inputs['Vector'])
    return m


def solid_material(name, color, rough=0.6, metallic=0.0, emission=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metallic
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 0.12
    return m


def dark_paint_material(name, col, rough, norm, mul=0.68):
    """Same weathered paint image, multiplied darker for shadowed housings and nose."""
    m = tex_material(name, col, rough, norm)
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    link = bsdf.inputs['Base Color'].links[0]
    src = link.from_socket
    nt.links.remove(link)
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    mix.inputs['B'].default_value = (mul, mul * 0.97, mul * 0.90, 1.0)
    nt.links.new(src, mix.inputs['A'])
    nt.links.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return m


MAT = {
    'paint': tex_material('Olive_Paint', paint_col, paint_rough, paint_norm),
    'paint_dark': dark_paint_material('Olive_Paint_Shadow', paint_col, paint_rough, paint_norm, 0.34),
    'paint_dry': dry_paint_material('Olive_Paint_Dry', paint_col, paint_rough, paint_norm),
    'paint_skirt': dry_paint_material('Olive_Paint_Skirt', paint_col, paint_rough, paint_norm, -0.13),
    'tan': tex_material('Tan_Paint', tan_col, None, tan_norm),
    'rubber': tex_material('Rubber', rub_col, rub_rough_im, rub_norm),
    'steel': tex_material('Worn_Steel', steel_col, None, steel_norm, metallic=0.55),
    'glass': solid_material('Dark_Glass', (0.035, 0.045, 0.050), 0.07, 0.15),
    'lens': solid_material('Headlamp_Glass', (0.93, 0.92, 0.84), 0.10, 0.18, (0.95, 0.94, 0.85)),
    'orange': solid_material('Orange_Lens', (1.0, 0.40, 0.02), 0.16, 0.0, (1.0, 0.42, 0.02)),
    'red': solid_material('Red_Lens', (0.65, 0.04, 0.025), 0.25, 0.0, (0.5, 0.02, 0.0)),
    'dark': solid_material('Recess_Dark', (0.13, 0.115, 0.095), 0.85),
    'canvas': solid_material('Canvas_Tan', (0.52, 0.44, 0.31), 0.92),
}
MAT['tan'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.74
MAT['steel'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.42


# ------------------------------------------------------------------ geometry helpers
def mesh_obj(name, verts, faces, mat='paint', parent=None, bevel=0.0, segs=2, loc=(0, 0, 0), rot=None, smooth_angle=None):
    me = bpy.data.meshes.new(name + '_mesh')
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    if rot is not None:
        ob.rotation_euler = rot
    if isinstance(mat, (list, tuple)):
        for m in mat:
            ob.data.materials.append(MAT[m] if isinstance(m, str) else m)
    else:
        ob.data.materials.append(MAT[mat] if isinstance(mat, str) else mat)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segs,
                        affect='EDGES', clamp_overlap=True, profile=0.5)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    if parent is not None:
        set_parent(ob, parent)
    return ob


def set_parent(ob, parent):
    """Parent preserving world transform."""
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()
    ob.matrix_world = mw


def box(name, center, size, mat='paint', parent=None, bevel=0.007, rot=None, segs=2):
    dx, dy, dz = (s * 0.5 for s in size)
    v = [(sx * dx, sy * dy, sz * dz)
         for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return mesh_obj(name, v, f, mat, parent, bevel, segs, loc=center, rot=rot)


_BOX_CACHE = {}


def small_box(name, center, size, mat='paint', parent=None, rot=None, bevel=0.004):
    """Bevelled cube from a unit prototype with per-object scale (fast)."""
    rel = min(0.22, max(0.015, bevel / max(1e-4, min(size))))
    key = round(rel, 3)
    if key not in _BOX_CACHE:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=rel, segments=1,
                        affect='EDGES', clamp_overlap=True)
        me = bpy.data.meshes.new('unit_bevel_box')
        bm.to_mesh(me)
        bm.free()
        _BOX_CACHE[key] = me
    ob = bpy.data.objects.new(name, _BOX_CACHE[key].copy())
    bpy.context.collection.objects.link(ob)
    ob.location = center
    ob.scale = size
    if rot is not None:
        ob.rotation_euler = rot
    ob.data.materials.append(MAT[mat] if isinstance(mat, str) else mat)
    if parent is not None:
        set_parent(ob, parent)
    return ob


def prism_xz(name, profile, y0, y1, mat='paint', parent=None, bevel=0.008, segs=2):
    """Extrude an x-z polygon along Y."""
    n = len(profile)
    v = [(x, y0, z) for x, z in profile] + [(x, y1, z) for x, z in profile]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, j + n, i + n))
    return mesh_obj(name, v, f, mat, parent, bevel, segs)


def prism_xy(name, profile, z0, z1, mat='paint', parent=None, bevel=0.008, segs=2):
    """Extrude an x-y polygon along Z."""
    n = len(profile)
    v = [(x, y, z0) for x, y in profile] + [(x, y, z1) for x, y in profile]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, j + n, i + n))
    return mesh_obj(name, v, f, mat, parent, bevel, segs)


def cyl(name, center, radius, depth, axis='Z', mat='paint', parent=None,
        bevel=0.004, segs=20, radius2=None):
    r2 = radius if radius2 is None else radius2
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=radius, radius2=r2, depth=depth)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1,
                        affect='EDGES', clamp_overlap=True)
    me = bpy.data.meshes.new(name + '_mesh')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = center
    if axis == 'Y':
        ob.rotation_euler = (math.pi / 2, 0, 0)
    elif axis == 'X':
        ob.rotation_euler = (0, math.pi / 2, 0)
    ob.data.materials.append(MAT[mat] if isinstance(mat, str) else mat)
    if parent is not None:
        set_parent(ob, parent)
    return ob


def lathe_y(name, center, profile, mat='paint', parent=None, segs=28, flip=False):
    """Revolve (radius, y_offset) profile around local Y axis; weld pole/seam."""
    v = []
    faces = []
    for r, yo in profile:
        for k in range(segs):
            a = 2 * math.pi * k / segs
            v.append((r * math.cos(a), yo, r * math.sin(a)))
    for i in range(len(profile) - 1):
        for k in range(segs):
            k2 = (k + 1) % segs
            a, b = i * segs + k, i * segs + k2
            c, d = (i + 1) * segs + k2, (i + 1) * segs + k
            faces.append((a, d, c, b) if flip else (a, b, c, d))
    me = bpy.data.meshes.new(name + '_mesh')
    me.from_pydata(v, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = center
    ob.data.materials.append(MAT[mat] if isinstance(mat, str) else mat)
    if parent is not None:
        set_parent(ob, parent)
    return ob


def tube(name, points, radius, mat='paint', parent=None, segs=8, closed=False):
    """Sweep a circular section along a polyline."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    v = []
    for i, p in enumerate(pts):
        t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized() if closed else \
            (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((0, 1, 0))
        a = t.cross(up).normalized()
        b = t.cross(a).normalized()
        for k in range(segs):
            ang = 2 * math.pi * k / segs
            q = p + radius * (a * math.cos(ang) + b * math.sin(ang))
            v.append(tuple(q))
    faces = []
    for i in range(n if closed else n - 1):
        i2 = (i + 1) % n
        for k in range(segs):
            k2 = (k + 1) % segs
            faces.append((i * segs + k, i * segs + k2, i2 * segs + k2, i2 * segs + k))
    if not closed:
        faces.append(tuple(range(segs - 1, -1, -1)))
        faces.append(tuple(range((n - 1) * segs, n * segs)))
    return mesh_obj(name, v, faces, mat, parent)


def bolt(name, pos, normal=(0, 1, 0), r=0.012, h=0.010, mat='steel', parent=None):
    """Small hexagonal bolt head with washer."""
    ob = cyl(name, pos, r, h, 'Z', mat, parent, bevel=0.0015, segs=6)
    n = Vector(normal).normalized()
    ob.rotation_euler = Vector((0, 0, 1)).rotation_difference(n).to_euler()
    return ob

# ------------------------------------------------------------------ hull
def merge_to(name, objs, parent=None):
    """Merge a list of mesh objects (world transforms applied) into one named object."""
    bpy.context.view_layer.update()
    bm = bmesh.new()
    mats = []
    for ob in objs:
        me = ob.data
        local = bm.copy()
        bm.free()
        bm = local
        # material remap
        idx = []
        for m in me.materials:
            if m not in mats:
                mats.append(m)
            idx.append(mats.index(m))
        off = len(bm.verts)
        mw = ob.matrix_world
        for v in me.vertices:
            bm.verts.new(mw @ v.co)
        bm.verts.ensure_lookup_table()
        for p in me.polygons:
            try:
                f = bm.faces.new([bm.verts[off + i] for i in p.vertices])
                f.material_index = idx[p.material_index] if idx else 0
            except ValueError:
                pass
    bpy.context.view_layer.update()
    first = objs[0]
    me_new = bpy.data.meshes.new(name + '_mesh')
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me_new)
    bm.free()
    for m in mats:
        me_new.materials.append(m)
    first.data = me_new
    first.name = name
    first.matrix_parent_inverse.identity()
    first.location = (0, 0, 0)
    first.rotation_euler = (0, 0, 0)
    first.scale = (1, 1, 1)
    for ob in objs[1:]:
        bpy.data.objects.remove(ob, do_unlink=True)
    if parent is not None:
        set_parent(first, parent)
    return first


def panel_bolts(prefix, points, normal, parent, r=0.011, h=0.009, mat='steel'):
    """Row of bolts with small random height/angle variation."""
    for i, p in enumerate(points):
        jitter = RNG.uniform(-0.002, 0.002)
        q = (p[0] + normal[0] * jitter, p[1] + normal[1] * jitter, p[2] + normal[2] * jitter)
        bolt(f'{prefix}_{i:03d}', q, normal, r * RNG.uniform(0.9, 1.1), h, mat, parent)


# Main hull body: lower belly and rounded sloping front nose
hull = prism_xz('hull',
                [(-3.22, 0.45), (2.58, 0.45), (3.06, 0.60), (3.23, 0.88),
                 (3.18, 1.16), (3.00, 1.38), (1.48, 2.00), (-3.22, 2.00)],
                -1.06, 1.06, 'paint', bevel=0.014)
prism_xz('hull_upper_deck',
         [(-3.22, 1.28), (3.00, 1.28), (3.00, 1.42), (1.50, 2.02), (-3.22, 2.02)],
         -1.47, 1.47, 'paint', hull, bevel=0.012)

# Front lower nose transverse plate with rivets
prism_xz('nose_plate', [(3.00, 1.38), (3.06, 1.34), (3.24, 0.98), (3.18, 0.94)],
         -1.38, 1.38, 'paint', hull, bevel=0.006)
panel_bolts('nose_rivet', [(3.22 - 0.18 * i, y, 0.98 + 0.36 * i)
                           for i in range(3) for y in np.arange(-1.25, 1.26, 0.20)],
            (0.9, 0, 0.44), hull, r=0.010)

# Glacis: two large angled armoured plates with ERA tiles and bolts
GLACIER_P0 = Vector((1.55, 0.0, 2.02))
GLACIER_P1 = Vector((3.00, 0.0, 1.43))
gd = GLACIER_P1 - GLACIER_P0
GLEN = gd.length
gt = gd.normalized()
gn = Vector((-gt.z, 0.0, gt.x))
GTH = math.atan2(-gt.z, gt.x)


def on_glacis(s, y, off=0.0):
    p = GLACIER_P0 + gt * s + gn * off
    return (p.x, y, p.z)


# base plates
for side, y0, y1 in [('L', -0.035, 1.44), ('R', -1.44, -0.085)]:
    c = on_glacis(GLEN * 0.5, (y0 + y1) * 0.5, 0.015)
    box(f'glacis_plate_{side}', c, (GLEN, y1 - y0, 0.045), 'paint', hull,
        bevel=0.008, rot=(0, GTH, 0))
    # frame bars along edges
    for yy in (y0 + 0.02, y1 - 0.02):
        box(f'glacis_frame_{side}_{yy:+.2f}', on_glacis(GLEN * 0.5, yy, 0.042),
            (GLEN, 0.040, 0.045), 'paint', hull, bevel=0.006, rot=(0, GTH, 0))
    box(f'glacis_front_bar_{side}', on_glacis(GLEN - 0.025, (y0 + y1) * 0.5, 0.042),
        (0.050, y1 - y0, 0.045), 'paint', hull, bevel=0.006, rot=(0, GTH, 0))
    box(f'glacis_rear_bar_{side}', on_glacis(0.025, (y0 + y1) * 0.5, 0.042),
        (0.050, y1 - y0, 0.045), 'paint', hull, bevel=0.006, rot=(0, GTH, 0))

# central raised spine between the two plates
box('glacis_spine', on_glacis(GLEN * 0.5, -0.055, 0.052),
    (GLEN + 0.02, 0.085, 0.072), 'paint', hull, bevel=0.008, rot=(0, GTH, 0))

# ERA/bolt tiles in a bolted grid, seeded slight imperfections
tile_count = 0
for side, y0, y1 in [('L', 0.050, 1.38), ('R', -1.38, -0.160)]:
    # dark recess underlay so seams between plates read as deep shadow
    box(f'glacis_recess_{side}', on_glacis((GLEN - 0.22) * 0.5 + 0.04, (y0 + y1) * 0.5, 0.040),
        (GLEN - 0.30, y1 - y0 + 0.02, 0.006), 'dark', hull,
        bevel=0.002, rot=(0, GTH, 0))
    ncols, nrows = 3, 4
    s_start, s_len = 0.08, GLEN - 0.44
    tw = (y1 - y0) / ncols - 0.012
    tl = s_len / nrows - 0.012
    for i in range(nrows):
        s = s_start + s_len * (i + 0.5) / nrows
        for j in range(ncols):
            y = y0 + (y1 - y0) * (j + 0.5) / ncols
            ds = RNG.uniform(-0.005, 0.005)
            dy = RNG.uniform(-0.005, 0.005)
            th = RNG.uniform(0.026, 0.032)
            c = on_glacis(s + ds, y + dy, 0.043 + th * 0.5)
            rot = (0, GTH, RNG.uniform(-0.010, 0.010))
            box(f'era_{side}_{i}_{j}', c, (tl, tw, th), 'paint', hull,
                rot=rot, bevel=0.003)
            tile_count += 1
            # central raised stiffening rib along the slope
            box(f'era_rib_{side}_{i}_{j}',
                on_glacis(s + ds, y + dy, 0.043 + th + 0.003),
                (tl * 0.80, 0.024, 0.008), 'paint', hull, rot=rot, bevel=0.002)
            # four corner bolts plus one mid pair, with seeded jitter
            k = 0
            for fs in (-0.37, 0.37):
                for fy in (-0.37, 0.37):
                    b = on_glacis(s + ds + fs * tl + RNG.uniform(-0.008, 0.008),
                                  y + dy + fy * tw + RNG.uniform(-0.010, 0.010),
                                  0.043 + th + 0.004)
                    bolt(f'era_bolt_{side}_{i}_{j}_{k}', b, (gn.x, 0, gn.z),
                         0.008, 0.006, 'steel', hull)
                    k += 1
    # subtle lower strip of small square tiles along the front lip of each glacis block
    nsmall = 10
    sw = (y1 - y0) / nsmall - 0.010
    sl = 0.075
    ss = GLEN - 0.095
    for j in range(nsmall):
        y = y0 + (y1 - y0) * (j + 0.5) / nsmall
        ds = RNG.uniform(-0.004, 0.004)
        c = on_glacis(ss + ds, y, 0.052)
        box(f'era_small_{side}_{j}', c, (sl, sw, 0.016), 'paint', hull,
            rot=(0, GTH, RNG.uniform(-0.012, 0.012)), bevel=0.003)
        tile_count += 1
        for fs in (-0.28, 0.28):
            for fy in (-0.28, 0.28):
                b = on_glacis(ss + ds + fs * sl, y + fy * sw, 0.062)
                bolt(f'era_small_bolt_{side}_{j}_{fs}_{fy}', b, (gn.x, 0, gn.z),
                     0.0055, 0.004, 'paint', hull)

# stepped lower nose plate and dark shadow seam beneath the glacis
box('nose_step_shadow', (3.155, 0.0, 1.185), (0.040, 2.12, 0.028), 'paint', hull, bevel=0.004)
prism_xz('nose_lower_plate',
         [(2.96, 0.62), (3.05, 0.66), (3.10, 0.86), (3.10, 1.15), (3.02, 1.17)],
         -1.04, 1.04, 'paint_dry', hull, bevel=0.010)
for s, tag in [(1, 'L'), (-1, 'R')]:
    box(f'nose_divider_{tag}', (3.08, s * 0.44, 0.92), (0.07, 0.06, 0.34),
        'paint_dry', hull, bevel=0.006)
panel_bolts('nose_lower_rivet', [(3.115, y, 0.80) for y in np.arange(-0.92, 0.93, 0.23)],
            (1, 0, 0.3), hull, r=0.011)

# separate round towing bosses, dark backing pockets and hanging U-shackles
for s, tag in [(1, 'L'), (-1, 'R')]:
    yb = s * 0.84
    box(f'nose_tow_pocket_{tag}', (3.108, yb, 0.87), (0.014, 0.36, 0.33),
        'paint_dark', hull, bevel=0.004)
    cyl(f'nose_boss_{tag}', (3.00, yb, 0.87), 0.185, 0.40, 'Y', 'paint_dry', hull,
        bevel=0.030, segs=32)
    cyl(f'nose_boss_ring_{tag}', (3.165, yb, 0.87), 0.215, 0.042, 'X', 'paint_dark', hull,
        bevel=0.010, segs=30)
    cyl(f'nose_boss_cap_{tag}', (3.205, yb, 0.87), 0.195, 0.085, 'X', 'paint_dry', hull,
        bevel=0.028, segs=30)
    for m in range(6):
        a = 2 * math.pi * m / 6 + 0.18 * s
        bolt(f'nose_boss_bolt_{tag}_{m}',
             (3.250, yb + 0.150 * math.cos(a), 0.87 + 0.150 * math.sin(a)),
             (1, 0, 0), 0.0085, 0.006, 'steel', hull)
    for k, dy in enumerate((-0.115, 0.115)):
        yy = yb + dy
        small_box(f'shackle_lug_{tag}_{k}', (3.19, yy, 1.005), (0.065, 0.055, 0.065),
                  'paint_dry', hull, bevel=0.006)
        cyl(f'shackle_pin_{tag}_{k}', (3.215, yy, 0.995), 0.022, 0.085, 'Y', 'paint_dry', hull,
            bevel=0.004, segs=14)
        pts = [(3.185, yy, 0.99), (3.225, yy, 0.965), (3.23, yy, 0.89),
               (3.225, yy, 0.84), (3.185, yy, 0.825)]
        tube(f'shackle_{tag}_{k}', pts, 0.018, 'paint_dry', hull, segs=10)
box('nose_center_bracket', (3.11, 0.0, 0.93), (0.09, 0.62, 0.24), 'paint_dry', hull, bevel=0.008)
panel_bolts('nose_bracket_bolt',
            [(3.16, y, z) for y in (-0.25, -0.08, 0.08, 0.25) for z in (0.85, 1.00)],
            (1, 0, 0), hull, r=0.012)

# smooth rounded tubular mudguards over front of tracks
for s, tag in [(1, 'L'), (-1, 'R')]:
    outer = []
    for k in range(17):
        a = math.pi * k / 16
        outer.append((2.60 + 0.62 * math.cos(a), 0.80 + 0.50 * math.sin(a)))
    inner = [(2.60 + 0.54 * math.cos(math.pi * k / 16),
              0.80 + 0.42 * math.sin(math.pi * k / 16)) for k in range(16, -1, -1)]
    prof = outer + inner
    yc = s * 1.20
    prism_xz(f'mudguard_{tag}', prof, yc - 0.36, yc + 0.36, 'paint', hull,
             bevel=0.012, segs=2)
    # dark rusty two-pad intake visible on front of track bay (ref_4)
    box(f'mudguard_front_frame_{tag}', (3.20, yc, 0.90), (0.04, 0.56, 0.24),
        'paint_dark', hull, bevel=0.006)
    for k, dy in enumerate((-0.135, 0.135)):
        box(f'mudguard_pad_{tag}_{k}', (3.222, yc + dy, 0.91), (0.024, 0.19, 0.145),
            'rubber', hull, bevel=0.005)
        small_box(f'mudguard_pad_bar_{tag}_{k}', (3.236, yc + dy, 0.91),
                  (0.012, 0.165, 0.024), 'steel', hull, bevel=0.002)
        for m, (ddy, ddz) in enumerate(((-0.095, -0.075), (0.095, -0.075),
                                        (-0.095, 0.075), (0.095, 0.075))):
            bolt(f'mudguard_pad_bolt_{tag}_{k}_{m}',
                 (3.230, yc + dy + ddy + RNG.uniform(-0.004, 0.004),
                  0.91 + ddz + RNG.uniform(-0.004, 0.004)),
                 (1, 0, 0), 0.006, 0.004, 'steel', hull)
    # mud flap on front bottom
    small_box(f'mudflap_{tag}', (3.24, yc, 0.80), (0.03, 0.68, 0.09), 'rubber', hull, bevel=0.004)
    for k, xx in enumerate((2.20, 2.62, 3.00)):
        bolt(f'mudguard_bolt_{tag}_{k}', (xx, s * 1.48, 1.30), (0, s, 0.2), 0.010, 0.008, 'steel', hull)

# headlight clusters in dark rounded housings + large round lamps + cables
for s, tag in [(1, 'L'), (-1, 'R')]:
    yc = s * 1.28
    xc, zc = 2.62, 1.76
    parts = []
    # rounded dark olive cowl, open front recess
    parts.append(box(f'hl_{tag}_cowl', (xc, yc, zc), (0.23, 0.24, 0.29),
                     'paint_dark', None, 0.026, segs=3))
    parts.append(box(f'hl_{tag}_recess', (xc + 0.106, yc, zc), (0.020, 0.17, 0.22),
                     'dark', None, 0.008))
    parts.append(box(f'hl_{tag}_stalk', (xc - 0.08, yc, zc - 0.19), (0.08, 0.09, 0.16),
                     'paint_dark', None, 0.008))
    hl = merge_to(f'headlight_{tag}', parts, hull)
    # white headlamp lower inner front, orange turn signal upper outer front
    cyl(f'hl_bezel_{tag}', (xc + 0.105, yc - s * 0.040, zc - 0.056), 0.085, 0.032,
        'X', 'paint_dark', hl, bevel=0.005, segs=24)
    cyl(f'hl_ring_{tag}', (xc + 0.122, yc - s * 0.040, zc - 0.056), 0.071, 0.012,
        'X', 'steel', hl, bevel=0.002, segs=24)
    cyl(f'hl_lens_{tag}', (xc + 0.132, yc - s * 0.040, zc - 0.056), 0.064, 0.016,
        'X', 'lens', hl, bevel=0.003, segs=24)
    cyl(f'hl_lens_rim_{tag}', (xc + 0.134, yc - s * 0.040, zc - 0.056), 0.067, 0.008,
        'X', 'dark', hl, bevel=0.002, segs=24)
    cyl(f'hl_amber_bezel_{tag}', (xc + 0.105, yc + s * 0.042, zc + 0.064), 0.081, 0.032,
        'X', 'paint_dark', hl, bevel=0.005, segs=24)
    cyl(f'hl_amber_{tag}', (xc + 0.128, yc + s * 0.042, zc + 0.064), 0.062, 0.016,
        'X', 'orange', hl, bevel=0.003, segs=24)
    cyl(f'hl_amber_rim_{tag}', (xc + 0.130, yc + s * 0.042, zc + 0.064), 0.065, 0.008,
        'X', 'dark', hl, bevel=0.002, segs=24)
    for k, (dy, dz) in enumerate(((-0.095, -0.125), (0.095, -0.125),
                                  (-0.095, 0.125), (0.095, 0.125))):
        bolt(f'hl_cowl_bolt_{tag}_{k}', (xc + 0.116, yc + dy, zc + dz),
             (1, 0, 0), 0.006, 0.005, 'steel', hl)
    tube(f'hl_cable_{tag}', [(xc - 0.09, yc, zc - 0.13), (xc - 0.12, yc, zc - 0.20),
                             (xc - 0.06, yc + s * 0.04, zc - 0.24), (xc + 0.04, yc + s * 0.06, zc - 0.21)],
         0.009, 'rubber', hl, segs=6)

# upper vertical side armour panels with front chamfer, seams and bolts
for s, tag in [(1, 'L'), (-1, 'R')]:
    prof = [(2.18, s * 1.45), (1.52, s * 1.79), (-2.84, s * 1.79),
            (-3.25, s * 1.56), (-3.25, s * 1.45)]
    if s < 0:
        prof = list(reversed(prof))
    prism_xy(f'side_armour_{tag}', prof, 1.29, 1.95, 'paint', hull, bevel=0.010)
    # sloped front corner triangular face (thin closed wedge)
    fv = [(2.18, s * 1.45, 1.29), (2.18, s * 1.45, 1.76),
          (1.52, s * 1.79, 1.95), (1.52, s * 1.79, 1.29)]
    bv = [(x, y - s * 0.018, z) for x, y, z in fv]
    wv = fv + bv
    wf = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
          (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    mesh_obj(f'side_front_wedge_{tag}', wv, wf, 'paint', hull, bevel=0.006)
    # small square recess near front corner (ref_5)
    small_box(f'side_recess_{tag}', (1.62, s * 1.795, 1.60), (0.085, 0.02, 0.11),
              'dark', hull, bevel=0.002)
    small_box(f'side_recess_lip_{tag}', (1.62, s * 1.80, 1.54), (0.10, 0.035, 0.025),
              'paint', hull, bevel=0.003)
    # large recessed louvered engine intake grille on forward upper side (ref side)
    gx0, gx1, gz0, gz1 = -0.12, 0.64, 1.34, 1.89
    gxm, gzm = (gx0 + gx1) * 0.5, (gz0 + gz1) * 0.5
    box(f'side_grille_recess_{tag}', (gxm, s * 1.788, gzm), (gx1 - gx0, 0.022, gz1 - gz0),
        'dark', hull, bevel=0.004)
    for k, zz in enumerate(np.linspace(gz0 + 0.045, gz1 - 0.045, 8)):
        p = box(f'side_grille_slat_{tag}_{k}', (gxm, s * 1.805, zz),
                (gx1 - gx0 - 0.03, 0.026, 0.034), 'paint_dark', None, bevel=0.004)
        p.rotation_euler[0] = s * 0.34
        p.parent = hull
        bpy.context.view_layer.update()
    for k, (xx, zz) in enumerate(((gx0 - 0.02, gz0), (gx1 + 0.02, gz0),
                                  (gx0 - 0.02, gz1), (gx1 + 0.02, gz1))):
        bolt(f'side_grille_bolt_{tag}_{k}', (xx, s * 1.805, zz),
             (0, s, 0), 0.009, 0.007, 'steel', hull)
    # vertical panel seams and irregular clustered fasteners
    for k, xx in enumerate((-2.50, -1.55, -0.60, 0.90, 1.35)):
        small_box(f'side_seam_{tag}_{k}', (xx, s * 1.792, 1.62), (0.006, 0.006, 0.64),
                  'dark', hull, bevel=0.001)
    small_box(f'side_hseam_{tag}', (-0.64, s * 1.794, 1.63), (4.32, 0.004, 0.004),
              'dark', hull, bevel=0.001)
    k = 0
    for cx in np.arange(-2.75, 1.42, 0.28):
        if gx0 - 0.08 < cx < gx1 + 0.08:
            continue
        for cz in (1.39, 1.70, 1.88):
            if RNG.random() < 0.28:
                continue
            cxj = cx + RNG.uniform(-0.03, 0.03)
            czj = cz + RNG.uniform(-0.025, 0.025)
            small_box(f'side_bracket_{tag}_{k}', (cxj, s * 1.802, czj),
                      (0.065, 0.014, 0.045), 'paint', hull, bevel=0.003)
            for dx in (-0.022, 0.022):
                bolt(f'side_cl_bolt_{tag}_{k}_{dx}', (cxj + dx, s * 1.812, czj),
                     (0, s, 0), 0.0075, 0.006, 'paint_dark', hull)
            k += 1
    for k, xx in enumerate((-2.72, -1.90, -0.95, 0.22, 1.10)):
        pts = [(xx + dx, s * 1.808, 1.78) for dx in (-0.10, 0, 0.10)]
        tube(f'side_tie_loop_{tag}_{k}', pts, 0.011, 'paint', hull, segs=6)
    # small dark access recess near the angled rear corner
    box(f'side_rear_vent_{tag}', (-2.66, s * 1.788, 1.58), (0.22, 0.020, 0.30),
        'dark', hull, bevel=0.003)
    for k, zz in enumerate(np.linspace(1.46, 1.70, 5)):
        small_box(f'side_rear_vent_slat_{tag}_{k}', (-2.66, s * 1.800, zz),
                  (0.19, 0.010, 0.016), 'paint_dark', hull, bevel=0.002)
    # weld bead along top edge
    tube(f'side_weld_{tag}', [(x, s * 1.78, 1.955) for x in np.arange(-2.78, 1.55, 0.25)],
         0.008, 'paint', hull, segs=6)

# ------------------------------------------------------------------ skirts, wheels, tracks
SKIRT_X = [-2.78, -1.86, -0.94, -0.02, 0.90, 1.84]
for s, tag in [(1, 'L'), (-1, 'R')]:
    parts = []
    for i in range(len(SKIRT_X) - 1):
        xa, xb = SKIRT_X[i] + 0.008, SKIRT_X[i + 1] - 0.008
        xm = (xa + xb) * 0.5
        tilt = RNG.uniform(-0.012, 0.012)
        zbot = 0.56 + RNG.uniform(-0.008, 0.008)
        ztop = 1.30 + RNG.uniform(-0.008, 0.008)
        if i == 0:
            prof = [(xa, zbot + 0.08), (xa + 0.22, zbot), (xb, zbot),
                    (xb, ztop), (xa, ztop)]
        elif i == 4:
            prof = [(xa, zbot), (xb - 0.26, zbot), (xb, zbot + 0.20),
                    (xb, ztop), (xa, ztop)]
        else:
            prof = [(xa, zbot), (xb, zbot), (xb, ztop), (xa, ztop)]
        yo = s * (1.54 + tilt)
        p = prism_xz(f'skirt_{tag}_panel_{i}', prof, min(yo, yo + s * 0.045),
                     max(yo, yo + s * 0.045), 'paint_skirt', None, bevel=0.006)
        parts.append(p)
        # prominent scoop-shaped lift handle on each skirt panel
        hy = s * 1.605
        hz = 1.00 + RNG.uniform(-0.015, 0.015)
        box(f'skirt_{tag}_handle_recess_{i}', (xm, s * 1.592, hz - 0.01),
            (0.22, 0.010, 0.085), 'dark', None, bevel=0.003)
        pts = [(xm - 0.135, hy, hz + 0.035), (xm - 0.10, hy + s * 0.055, hz - 0.035),
               (xm, hy + s * 0.070, hz - 0.055), (xm + 0.10, hy + s * 0.055, hz - 0.035),
               (xm + 0.135, hy, hz + 0.035)]
        parts.append(tube(f'skirt_{tag}_handle_{i}', pts, 0.018, 'paint', None, segs=8))
        parts.append(tube(f'skirt_{tag}_handle_wear_{i}',
                          [(p[0], p[1] + s * 0.006, p[2] + 0.012) for p in pts[1:4]],
                          0.006, 'steel', None, segs=6))
        for k, xx in enumerate((xa + 0.05, xb - 0.05)):
            for zz in (0.61, 1.25):
                parts.append(bolt(f'skirt_{tag}_bolt_{i}_{k}_{zz}', (xx, s * 1.59, zz),
                                  (0, s, 0), 0.010, 0.008, 'steel', None))
        # triangular lower tie-down loops
        for k, xx in enumerate((xm - 0.25, xm + 0.25)):
            if xa + 0.06 < xx < xb - 0.06:
                parts.append(tube(f'skirt_{tag}_loop_{i}_{k}',
                                  [(xx - 0.025, s * 1.57, 0.60), (xx, s * 1.61, 0.53),
                                   (xx + 0.025, s * 1.57, 0.60)], 0.009, 'steel', None, segs=6))
    merge_to(f'skirt_{tag}', parts, hull)


def build_wheel(name, x, y, z, parent):
    """Double road wheel with dished steel rims, rubber tyres and hub."""
    parts = []
    for sign in (1, -1):
        def prof(pts):
            return [(r, sign * yo) for r, yo in pts]
        steel_prof = prof([(0.0, 0.022), (0.085, 0.022), (0.095, 0.058),
                           (0.180, 0.072), (0.232, 0.102), (0.238, 0.172),
                           (0.218, 0.180), (0.195, 0.152), (0.168, 0.122),
                           (0.085, 0.112), (0.0, 0.112)])
        rubber_prof = prof([(0.232, 0.030), (0.272, 0.024), (0.299, 0.044),
                            (0.305, 0.102), (0.299, 0.160), (0.272, 0.182),
                            (0.232, 0.176), (0.232, 0.030)])
        parts.append(lathe_y(f'{name}_rim_{sign}', (0, 0, 0), steel_prof, 'paint_dry', None, segs=26))
        parts.append(lathe_y(f'{name}_tyre_{sign}', (0, 0, 0), rubber_prof, 'rubber', None, segs=26))
    parts.append(cyl(f'{name}_hub', (0, 0, 0), 0.082, 0.37, 'Y', 'paint_dry', None,
                     bevel=0.005, segs=20))
    for sign in (1, -1):
        parts.append(cyl(f'{name}_cap_{sign}', (0, sign * 0.195, 0), 0.058, 0.032,
                         'Y', 'steel', None, bevel=0.004, segs=16))
        for k in range(6):
            a = 2 * math.pi * k / 6
            parts.append(bolt(f'{name}_hubbolt_{sign}_{k}',
                              (0.048 * math.cos(a), sign * 0.198, 0.048 * math.sin(a)),
                              (0, sign, 0), 0.008, 0.007, 'steel', None))
    w = merge_to(name, parts, parent)
    w.location = (x, y, z)
    return w


WHEEL_X = [1.75, 1.03, 0.31, -0.41, -1.13, -1.85]
for s, tag in [(1, 'L'), (-1, 'R')]:
    for i, x in enumerate(WHEEL_X):
        build_wheel(f'wheel_{tag}{i + 1}', x, s * 1.20, 0.405, hull)


def build_sprocket(name, x, y, z, parent, teeth=12, is_idler=False):
    """Toothed sprocket/idler with open spoke holes, built in axle-local coords."""
    parts = []
    rroot = 0.285 if not is_idler else 0.305
    rtip = 0.345 if not is_idler else 0.330
    n = teeth
    contour = []
    for k in range(n):
        a0 = 2 * math.pi * k / n
        da = 2 * math.pi / n
        for frac, r in ((0.00, rroot), (0.22, rroot), (0.34, rtip),
                        (0.56, rtip), (0.68, rroot)):
            a = a0 + da * frac
            contour.append((r * math.cos(a), r * math.sin(a)))
    rin = 0.145
    for sign in (-1, 1):
        yo = sign * 0.145
        w = 0.065
        verts = []
        faces = []
        m = len(contour)
        for cx, cz in contour:
            verts.append((cx, yo - w * 0.5, cz))
        for cx, cz in contour:
            ang = math.atan2(cz, cx)
            verts.append((rin * math.cos(ang), yo - w * 0.5, rin * math.sin(ang)))
        for cx, cz in contour:
            verts.append((cx, yo + w * 0.5, cz))
        for cx, cz in contour:
            ang = math.atan2(cz, cx)
            verts.append((rin * math.cos(ang), yo + w * 0.5, rin * math.sin(ang)))
        for i in range(m):
            j = (i + 1) % m
            faces.append((i, j, m + j, m + i))
            faces.append((2 * m + j, 2 * m + i, 3 * m + i, 3 * m + j))
            faces.append((i, 2 * m + i, 2 * m + j, j))
            faces.append((m + j, 3 * m + j, 3 * m + i, m + i))
        parts.append(mesh_obj(f'{name}_ring_{sign}', verts, faces, 'steel', None, bevel=0.004))
    parts.append(cyl(f'{name}_hub', (0, 0, 0), 0.125, 0.37, 'Y', 'paint', None,
                     bevel=0.005, segs=20))
    for k in range(6):
        a = 2 * math.pi * k / 6
        parts.append(small_box(f'{name}_spoke_{k}',
                               (0.205 * math.cos(a), 0, 0.205 * math.sin(a)),
                               (0.17, 0.28, 0.035), 'steel', None,
                               rot=(0, -a, 0), bevel=0.004))
    for sign in (-1, 1):
        parts.append(cyl(f'{name}_cap_{sign}', (0, sign * 0.195, 0), 0.075, 0.03,
                         'Y', 'steel', None, bevel=0.004, segs=16))
        for k in range(6):
            a = 2 * math.pi * k / 6
            parts.append(bolt(f'{name}_bolt_{sign}_{k}',
                              (0.055 * math.cos(a), sign * 0.198, 0.055 * math.sin(a)),
                              (0, sign, 0), 0.009, 0.007, 'steel', None))
    ob = merge_to(name, parts, parent)
    ob.location = (x, y, z)
    return ob


for s, tag in [(1, 'L'), (-1, 'R')]:
    build_sprocket(f'sprocket_{tag}', 2.55, s * 1.20, 0.72, hull, teeth=12)
    build_sprocket(f'idler_{tag}', -2.60, s * 1.20, 0.72, hull, teeth=10, is_idler=True)


# Track link prototype (chamfered boxes in local link coords: +X tangent, +Z outward)
def make_link_proto():
    bm = bmesh.new()
    def add(center, size, mat_idx):
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1.0)
        for v in b.verts:
            v.co = Vector((v.co.x * size[0] + center[0],
                           v.co.y * size[1] + center[1],
                           v.co.z * size[2] + center[2]))
        bmesh.ops.bevel(b, geom=list(b.edges), offset=0.004, segments=1,
                        affect='EDGES', clamp_overlap=True)
        b.verts.index_update()
        off = len(bm.verts)
        for v in b.verts:
            bm.verts.new(v.co)
        bm.verts.ensure_lookup_table()
        for f in b.faces:
            nf = bm.faces.new([bm.verts[off + v.index] for v in f.verts])
            nf.material_index = mat_idx
        b.free()
    add((0, 0, 0), (0.118, 0.43, 0.034), 0)          # link body
    add((0, -0.245, 0.002), (0.140, 0.082, 0.046), 0) # end connector L
    add((0, 0.245, 0.002), (0.140, 0.082, 0.046), 0)  # end connector R
    add((0, -0.11, 0.034), (0.102, 0.195, 0.048), 1)  # rubber pad 1
    add((0, 0.11, 0.034), (0.102, 0.195, 0.048), 1)   # rubber pad 2
    add((0, 0, -0.042), (0.062, 0.045, 0.058), 0)     # guide tooth
    add((-0.058, -0.290, 0.002), (0.032, 0.025, 0.032), 0)
    add((-0.058, 0.290, 0.002), (0.032, 0.025, 0.032), 0)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.verts.index_update()
    return bm


def track_path():
    """Dense closed polyline of the track centre in the x-z plane."""
    pts = []
    def arc(cx, cz, r, a0, a1, steps=26):
        for i in range(steps):
            a = a0 + (a1 - a0) * i / steps
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    def line(p0, p1, steps=18):
        for i in range(steps):
            t = i / steps
            pts.append((p0[0] * (1 - t) + p1[0] * t, p0[1] * (1 - t) + p1[1] * t))
    arc(2.55, 0.72, 0.335, math.pi / 2, -0.68, 24)
    line(pts[-1], (2.16, 0.068), 10)
    line((2.16, 0.068), (-2.16, 0.068), 60)
    line((-2.16, 0.068), (-2.82, 0.50), 10)
    arc(-2.60, 0.72, 0.335, math.pi + 0.68, math.pi / 2, 24)
    line(pts[-1], (2.55, 1.055), 60)
    return pts


def resample_path(pts, n):
    seg = []
    tot = 0.0
    for i in range(len(pts)):
        a = Vector(pts[i])
        b = Vector(pts[(i + 1) % len(pts)])
        d = (b - a).length
        seg.append((a, b, d, tot))
        tot += d
    out = []
    for k in range(n):
        s = tot * k / n
        for a, b, d, t0 in seg:
            if t0 <= s < t0 + d:
                f = (s - t0) / d
                out.append((a.x * (1 - f) + b.x * f, a.y * (1 - f) + b.y * f))
                break
    return out


LINK_PROTO = make_link_proto()
PATH = resample_path(track_path(), 112)
for s, tag in [(1, 'L'), (-1, 'R')]:
    bm_t = bmesh.new()
    yc = s * 1.20
    for k in range(len(PATH)):
        px, pz = PATH[k]
        pnx, pnz = PATH[(k + 1) % len(PATH)]
        ppx, ppz = PATH[k - 1]
        tx, tz = pnx - ppx, pnz - ppz
        ln = math.hypot(tx, tz)
        tx, tz = tx / ln, tz / ln
        nx, nz = -tz, tx
        # outward normal must point down on the bottom run
        ang = -math.atan2(tz, tx) + RNG.uniform(-0.012, 0.012)
        ca, sa = math.cos(ang), math.sin(ang)
        jx = RNG.uniform(-0.002, 0.002)
        jz = RNG.uniform(-0.002, 0.002)
        jy = RNG.uniform(-0.004, 0.004)
        off = len(bm_t.verts)
        for v in LINK_PROTO.verts:
            lx, ly, lz = v.co
            wx = px + jx + lx * ca + lz * sa + nx * lz * 0.0
            wz = pz + jz - lx * sa + lz * ca
            bm_t.verts.new((wx, yc + ly + jy, wz))
        bm_t.verts.ensure_lookup_table()
        for f in LINK_PROTO.faces:
            try:
                nf = bm_t.faces.new([bm_t.verts[off + v.index] for v in f.verts])
                nf.material_index = f.material_index
            except ValueError:
                pass
    me_t = bpy.data.meshes.new(f'track_{tag}_mesh')
    bm_t.to_mesh(me_t)
    bm_t.free()
    me_t.materials.append(MAT['steel'])
    me_t.materials.append(MAT['rubber'])
    ob_t = bpy.data.objects.new(f'track_{tag}', me_t)
    bpy.context.collection.objects.link(ob_t)
    set_parent(ob_t, hull)

# ------------------------------------------------------------------ turret and armament
TX, TY = 0.02, -0.14
TPOS = (TX, TY, 2.02)

# angular turret hull (bottom and top rings, sloped front)
def ring_profile(z, front_x, front_y, cham_x, cham_y, rear_x, rear_y):
    return [(front_x, TY - front_y), (front_x, TY + front_y),
            (cham_x, TY + cham_y), (rear_x + 0.20, TY + rear_y),
            (rear_x, TY + rear_y - 0.16), (rear_x, TY - rear_y + 0.16),
            (rear_x + 0.20, TY - rear_y), (cham_x, TY - cham_y)]


bot = ring_profile(2.02, 1.02, 0.46, 0.68, 0.96, -1.38, 0.96)
top = ring_profile(2.66, 0.66, 0.42, 0.42, 0.92, -1.35, 0.92)
verts = [(x, y, z) for z, ring in ((2.02, bot), (2.66, top)) for x, y in ring]
faces = [tuple(range(7, -1, -1)), tuple(range(8, 16))]
for i in range(8):
    j = (i + 1) % 8
    faces.append((i, j, j + 8, i + 8))
turret = mesh_obj('turret', verts, faces, 'paint', None, bevel=0.012)
turret.location = TPOS
bpy.context.view_layer.update()
# keep the turret mesh in local coordinates around its rotation axis
me = turret.data
for v in me.vertices:
    v.co.x -= TX
    v.co.y -= TY
    v.co.z -= 2.02
me.update()

# turret panel lines and bolts
for k, (x, y, z, sx, sy, sz) in enumerate([
        (0.52, TY + 0.92, 2.30, 0.010, 0.012, 0.50),
        (-0.35, TY + 0.92, 2.30, 0.010, 0.012, 0.50),
        (0.52, TY - 0.92, 2.30, 0.010, 0.012, 0.50),
        (-0.35, TY - 0.92, 2.30, 0.010, 0.012, 0.50)]):
    small_box(f'turret_seam_{k}', (x, y, z), (sx, sy, sz), 'dark', turret, bevel=0.001)
for s in (1, -1):
    panel_bolts(f'turret_bolt_{s}',
                [(xx, TY + s * 0.935, zz) for xx in np.arange(-1.15, 0.45, 0.22)
                 for zz in (2.09, 2.50)], (0, s, 0), turret, r=0.010)

# sloped cheek plates flanking the mantlet, plus mantlet hood
for s, tag in [(1, 'L'), (-1, 'R')]:
    small_box(f'turret_cheek_{tag}', (0.74, TY + s * 0.52, 2.34),
              (0.22, 0.26, 0.36), 'paint', turret, rot=(0, 0.45, s * 0.26), bevel=0.010)
    small_box(f'turret_cheek_rib_{tag}', (0.82, TY + s * 0.60, 2.34),
              (0.04, 0.03, 0.30), 'steel', turret, rot=(0, 0.45, s * 0.26), bevel=0.003)
    for k, zz in enumerate((2.20, 2.46)):
        bolt(f'cheek_bolt_{tag}_{k}', (0.83, TY + s * 0.56, zz), (0.8, s * 0.5, 0.2),
             0.010, 0.008, 'steel', turret)

box('mantlet', (0.86, TY, 2.38), (0.28, 0.34, 0.32), 'paint_dark', turret, bevel=0.012)
box('mantlet_step_lower', (0.97, TY, 2.26), (0.12, 0.40, 0.11), 'paint_dark', turret,
    bevel=0.008, rot=(0, 0.18, 0))
box('mantlet_hood', (0.80, TY, 2.56), (0.38, 0.46, 0.10), 'paint', turret,
    bevel=0.012, rot=(0, 0.22, 0))
box('turret_front_slope', (0.68, TY, 2.50), (0.22, 0.80, 0.09), 'paint', turret,
    bevel=0.010, rot=(0, 0.35, 0))
cyl('mantlet_collar', (1.02, TY, 2.38), 0.115, 0.13, 'X', 'paint_dark', turret,
    bevel=0.008, segs=20)
gun = bpy.data.objects.new('gun_barrel', None)
bpy.context.collection.objects.link(gun)
gun.location = (0.88, TY, 2.38)
set_parent(gun, turret)
cyl('barrel_tube', (1.80, TY, 2.38), 0.030, 1.84, 'X', 'steel', gun,
    bevel=0.003, segs=18, radius2=0.024)
cyl('barrel_sleeve', (1.24, TY, 2.38), 0.048, 0.54, 'X', 'paint_dark', gun,
    bevel=0.004, segs=18)
cyl('muzzle_brake', (2.76, TY, 2.38), 0.040, 0.18, 'X', 'steel', gun,
    bevel=0.004, segs=18)
cyl('muzzle_bore', (2.848, TY, 2.38), 0.012, 0.008, 'X', 'dark', gun,
    bevel=0.0, segs=12)
for i, xx in enumerate((2.715, 2.795)):
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        cyl(f'muzzle_hole_{i}_{k}', (xx, TY + 0.031 * math.cos(a), 2.38 + 0.031 * math.sin(a)),
            0.008, 0.008, 'Y', 'dark', gun, bevel=0.0, segs=8)
cyl('coax_mg', (1.30, TY + 0.11, 2.34), 0.009, 0.72, 'X', 'steel', gun,
    bevel=0.001, segs=10)

# smoke grenade launchers on both turret cheeks
for s, tag in [(1, 'L'), (-1, 'R')]:
    for k in range(4):
        yy = TY + s * (0.56 + 0.055 * (k % 2))
        zz = 2.42 + 0.060 * (k // 2)
        t = cyl(f'smoke_{tag}_{k}', (0.88, yy, zz), 0.034, 0.21, 'X', 'paint',
                turret, bevel=0.003, segs=12)
        t.rotation_euler = (s * 0.42, -0.55, s * 0.24)
        cyl(f'smoke_end_{tag}_{k}', (0.96, yy + s * 0.03, zz + 0.045), 0.026, 0.01,
            'X', 'dark', turret, bevel=0.0, segs=10)

# closed D-shaped gunner's and commander's hatches on the turret roof (TASK.md)
def d_outline(r, flat, nseg=18):
    pts = [(-r, flat), (-r, 0.0)]
    for i in range(1, nseg):
        a = math.pi * (1.0 - i / nseg)
        pts.append((r * math.cos(a), r * math.sin(a)))
    pts += [(r, 0.0), (r, flat)]
    return pts


def closed_hatch(prefix, cx, cy, z0, r, rot_z=0.0):
    """Raised tan coaming with a closed olive D-shaped armoured lid."""
    pts = d_outline(r, -0.06)
    n = len(pts)
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    def tr(p, zz):
        x, y = p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca
        return (cx + x, cy + y, zz)
    # tall closed tan coaming plinth (D-shaped tan rim visible around the lid)
    ch = 0.145 if prefix == 'gunner_hatch' else 0.125
    vo = [tr(p, z0) for p in pts] + [tr(p, z0 + ch) for p in pts]
    fo = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    fo += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    mesh_obj(f'{prefix}_coaming', vo, fo, 'tan', turret, bevel=0.006)
    # closed lid slab with slight crown
    lid_pts = d_outline(r - 0.016, -0.052)
    m = len(lid_pts)
    vl = [tr(p, z0 + ch - 0.008) for p in lid_pts] + \
         [tr((p[0] * 0.96, p[1] * 0.96), z0 + ch + 0.025) for p in lid_pts]
    fl = [tuple(range(m - 1, -1, -1)), tuple(range(m, 2 * m))]
    fl += [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
    mesh_obj(f'{prefix}_lid', vl, fl, 'paint', turret, bevel=0.006)
    box(f'{prefix}_hinge', tr((0, -r - 0.035), z0 + ch - 0.015), (0.24, 0.06, 0.055),
        'paint', turret, rot=(0, 0, rot_z), bevel=0.005)
    tube(f'{prefix}_handle', [tr((-0.10, 0.12), z0 + ch + 0.035),
                              tr((0.0, 0.16), z0 + ch + 0.055),
                              tr((0.10, 0.12), z0 + ch + 0.035)],
         0.009, 'steel', turret, segs=6)
    for k in range(7):
        a = math.pi * (k + 0.5) / 7
        bolt(f'{prefix}_bolt_{k}',
             tr(((r - 0.045) * math.cos(a), (r - 0.045) * math.sin(a)), z0 + ch + 0.026),
             (0, 0, 1), 0.007, 0.006, 'steel', turret)
    # vision blocks set into the curved front of the closed D coaming
    for k, ang in enumerate((0.28, 0.78, 1.30, 1.84, 2.36, 2.86)):
        bx, by = (r + 0.002) * math.cos(ang), (r + 0.002) * math.sin(ang)
        small_box(f'{prefix}_periscope_{k}', tr((bx, by), z0 + ch * 0.62),
                  (0.022, 0.075, 0.048), 'glass', turret,
                  rot=(0, 0, rot_z + ang), bevel=0.002)


closed_hatch('gunner_hatch', 0.48, 0.34, 2.655, 0.36, rot_z=0.0)
closed_hatch('commander_hatch', -0.58, 0.62, 2.655, 0.28, rot_z=math.pi)

# closed arched tan armoured hood over the gunner's hatch (distinctive roof outline)
ha = np.linspace(0.0, math.pi, 14)
arch_out = [(0.48 + 0.34 * math.cos(a), 2.795 + 0.21 * math.sin(a)) for a in ha]
arch_in = [(0.48 + 0.275 * math.cos(a), 2.795 + 0.145 * math.sin(a)) for a in ha[::-1]]
prism_xz('gunner_hatch_arch', arch_out + arch_in, 0.09, 0.59, 'tan', turret, bevel=0.006)
arch_fill = [(0.48 - 0.275, 2.795)] + \
            [(0.48 + 0.275 * math.cos(a), 2.795 + 0.145 * math.sin(a)) for a in ha[::-1]]
prism_xz('gunner_hatch_arch_lid', arch_fill, 0.11, 0.57, 'paint_dark', turret, bevel=0.004)
for k, dx in enumerate((-0.24, 0.24)):
    small_box(f'gunner_hatch_arch_strap_{k}', (0.48 + dx, 0.34, 2.90),
              (0.032, 0.51, 0.14), 'tan', turret, bevel=0.003)

# tall tan/beige sight housing behind the gunner's hatch, with vertical glass panes
box('sight_body', (-0.30, 0.00, 2.77), (0.40, 0.46, 0.50), 'tan', turret, bevel=0.008)
box('sight_top_box', (-0.32, 0.00, 2.995), (0.34, 0.40, 0.055), 'tan', turret, bevel=0.018, segs=3)
box('sight_side_box', (-0.30, 0.16, 2.78), (0.36, 0.09, 0.46), 'tan', turret, bevel=0.006)
# vertical dark glass on the forward face, split by a tan mullion
box('sight_window_frame', (-0.094, 0.00, 2.78), (0.016, 0.37, 0.42), 'tan', turret, bevel=0.003)
box('sight_window', (-0.084, 0.00, 2.78), (0.014, 0.31, 0.36), 'glass', turret, bevel=0.002)
box('sight_window_bar', (-0.075, 0.00, 2.78), (0.012, 0.020, 0.36), 'tan', turret, bevel=0.001)
# matching vertical glass on the left face of the sight tower
box('sight_side_frame', (-0.30, 0.210, 2.78), (0.30, 0.014, 0.42), 'tan', turret, bevel=0.003)
box('sight_side_glass', (-0.30, 0.219, 2.78), (0.24, 0.012, 0.36), 'glass', turret, bevel=0.002)
box('sight_side_mullion', (-0.30, 0.226, 2.78), (0.016, 0.010, 0.36), 'tan', turret, bevel=0.001)
for k, pz in enumerate((2.60, 2.94)):
    small_box(f'sight_strap_{k}', (-0.30, -0.20, pz), (0.40, 0.02, 0.025),
              'steel', turret, bevel=0.003)
# tan upper facing on the tall antenna mount box
box('antenna_mount_tan', (-0.28, TY - 0.72, 2.82), (0.16, 0.18, 0.20),
    'tan', turret, bevel=0.004)

# tall antenna mount box + whip antenna
box('antenna_mount', (-0.28, TY - 0.72, 2.62), (0.21, 0.22, 0.60), 'paint', turret, bevel=0.008)
cyl('antenna_base', (-0.28, TY - 0.72, 2.94), 0.045, 0.06, 'Z', 'steel', turret,
    bevel=0.004, segs=14)
antenna = cyl('antenna', (-0.28, TY - 0.72, 3.76), 0.007, 1.62, 'Z', 'steel',
              turret, bevel=0.0, segs=8, radius2=0.003)
# commander's round lid + small periscope
cyl('cupola_lid', (-0.72, TY - 0.52, 2.63), 0.20, 0.055, 'Z', 'paint', turret,
    bevel=0.006, segs=24)
cyl('cupola_glass', (-0.60, TY - 0.52, 2.65), 0.06, 0.025, 'X', 'glass', turret,
    bevel=0.002, segs=12)
cyl('comm_periscope', (-0.15, TY - 0.50, 2.66), 0.075, 0.14, 'Z', 'paint', turret,
    bevel=0.004, segs=14)

# folded TOW missile launcher pod against the left side of the turret
LC = (-0.20, TY + 1.10, 2.52)
launcher = prism_xz('launcher',
                    [(LC[0] - 0.44, LC[2] - 0.21), (LC[0] + 0.34, LC[2] - 0.21),
                     (LC[0] + 0.43, LC[2] - 0.16), (LC[0] + 0.45, LC[2] - 0.07),
                     (LC[0] + 0.45, LC[2] + 0.10), (LC[0] + 0.42, LC[2] + 0.18),
                     (LC[0] + 0.34, LC[2] + 0.21), (LC[0] - 0.44, LC[2] + 0.21)],
                    LC[1] - 0.17, LC[1] + 0.17, 'paint', turret, bevel=0.026, segs=3)
set_parent(launcher, turret)
box('launcher_front_round', (LC[0] + 0.43, LC[1], LC[2]),
    (0.08, 0.32, 0.38), 'paint', launcher, bevel=0.016)
box('launcher_front_door', (LC[0] + 0.474, LC[1], LC[2]),
    (0.020, 0.28, 0.34), 'paint', launcher, bevel=0.006)
box('launcher_front_seam', (LC[0] + 0.486, LC[1], LC[2]),
    (0.006, 0.008, 0.32), 'dark', launcher, bevel=0.001)
for k, zz in enumerate((LC[2] - 0.13, LC[2] + 0.13)):
    box(f'launcher_front_latch_{k}', (LC[0] + 0.498, LC[1] + 0.115, zz),
        (0.016, 0.030, 0.050), 'steel', launcher, bevel=0.002)
    box(f'launcher_front_hinge_{k}', (LC[0] + 0.498, LC[1] - 0.125, zz),
        (0.018, 0.035, 0.065), 'steel', launcher, bevel=0.003)
box('launcher_outer_panel', (LC[0] - 0.02, LC[1] + 0.172, LC[2]),
    (0.78, 0.025, 0.36), 'paint', launcher, bevel=0.008)
box('launcher_lid_seam', (LC[0] - 0.02, LC[1] + 0.186, LC[2]),
    (0.010, 0.006, 0.34), 'dark', launcher, bevel=0.001)
for k, zz in enumerate((LC[2] - 0.12, LC[2] + 0.12)):
    small_box(f'launcher_latch_{k}', (LC[0] - 0.30, LC[1] + 0.194, zz),
              (0.04, 0.025, 0.10), 'steel', launcher, bevel=0.003)
for k, xx in enumerate((LC[0] - 0.34, LC[0] + 0.28)):
    small_box(f'launcher_hinge_{k}', (xx, LC[1] + 0.18, LC[2] + 0.18),
              (0.08, 0.04, 0.035), 'steel', launcher, bevel=0.003)
panel_bolts('launcher_bolt',
            [(x, LC[1] + 0.188, z) for x in np.arange(LC[0] - 0.36, LC[0] + 0.36, 0.16)
             for z in (LC[2] - 0.14, LC[2] + 0.14)], (0, 1, 0), launcher, r=0.009)

# turret rear bustle and stowage rack
box('turret_bustle', (-1.52, TY, 2.28), (0.40, 1.42, 0.42), 'paint', turret, bevel=0.010)
for k, zz in enumerate((2.12, 2.28, 2.44)):
    small_box(f'bustle_rail_{k}', (-1.78, TY, zz), (0.025, 1.30, 0.022),
              'steel', turret, bevel=0.003)
for k, yy in enumerate((TY - 0.60, TY, TY + 0.60)):
    small_box(f'bustle_post_{k}', (-1.76, yy, 2.28), (0.03, 0.03, 0.40),
              'steel', turret, bevel=0.003)
small_box('turret_red_reflector', (-1.72, TY + 0.48, 2.40), (0.02, 0.12, 0.07),
          'red', turret, bevel=0.002)
box('bustle_tarp_roll', (-1.62, TY - 0.45, 2.52), (0.32, 0.52, 0.16), 'canvas', turret,
    bevel=0.035, segs=3)
for k, yy in enumerate((TY - 0.66, TY - 0.24)):
    tube(f'tarp_strap_{k}', [(-1.78, yy, 2.52), (-1.62, yy, 2.61), (-1.46, yy, 2.52)],
         0.007, 'steel', turret, segs=6)

# ------------------------------------------------------------------ deck, hatches, rear
# driver's hatch front-left
dh = box('driver_hatch', (1.06, 0.86, 2.055), (0.58, 0.58, 0.065), 'paint', hull,
         bevel=0.010)
for k, yy in enumerate((0.66, 0.86, 1.06)):
    small_box(f'driver_periscope_{k}', (1.32, yy, 2.075), (0.035, 0.13, 0.055),
              'glass', dh, bevel=0.003)
tube('driver_handle', [(0.90, 0.75, 2.10), (0.86, 0.86, 2.13), (0.90, 0.97, 2.10)],
     0.010, 'steel', dh, segs=7)
for k, yy in enumerate((0.62, 1.10)):
    small_box(f'driver_hinge_{k}', (0.77, yy, 2.07), (0.08, 0.06, 0.04),
              'steel', dh, bevel=0.003)

# engine deck grilles on front-right roof
box('engine_deck_frame', (0.86, -0.82, 2.045), (1.16, 0.98, 0.045), 'paint', hull,
    bevel=0.008)
for k, yy in enumerate((-1.10, -0.55)):
    small_box(f'grille_recess_{k}', (0.86, yy, 2.068), (0.98, 0.42, 0.015),
              'dark', hull, bevel=0.002)
    for i in range(13):
        small_box(f'grille_slat_{k}_{i}', (0.41 + i * 0.075, yy, 2.080),
                  (0.030, 0.40, 0.018), 'steel', hull, bevel=0.003)
    for xx in (0.40, 1.32):
        small_box(f'grille_latch_{k}_{xx}', (xx, yy, 2.085), (0.05, 0.06, 0.025),
                  'steel', hull, bevel=0.003)

# rear ramp with personnel door, hinges, hooks and taillights
box('rear_bulkhead', (-3.235, 0, 1.26), (0.045, 2.86, 1.46), 'paint', hull, bevel=0.010)
ramp = box('ramp', (-3.27, 0, 1.22), (0.085, 1.70, 1.38), 'paint', hull, bevel=0.012)
small_box('ramp_door_seam', (-3.300, 0.42, 1.12), (0.006, 0.68, 1.12), 'dark', ramp, bevel=0.001)
small_box('ramp_door', (-3.298, 0.42, 1.12), (0.025, 0.64, 1.08), 'paint', ramp, bevel=0.004)
for k, zz in enumerate((0.58, 1.66)):
    small_box(f'ramp_door_hinge_{k}', (-3.295, 0.10, zz), (0.035, 0.06, 0.07),
              'steel', ramp, bevel=0.003)
small_box('ramp_door_handle', (-3.302, 0.10, 1.12), (0.025, 0.05, 0.16),
          'steel', ramp, bevel=0.003)
for k, zz in enumerate((0.72, 1.12, 1.52)):
    small_box(f'ramp_hinge_L_{k}', (-3.265, 0.84, zz), (0.09, 0.07, 0.13),
              'steel', ramp, bevel=0.004)
    small_box(f'ramp_hinge_R_{k}', (-3.265, -0.84, zz), (0.09, 0.07, 0.13),
              'steel', ramp, bevel=0.004)
for s, tag in [(1, 'L'), (-1, 'R')]:
    tube(f'ramp_hook_{tag}', [(-3.25, s * 0.55, 1.82), (-3.29, s * 0.55, 1.90),
                              (-3.29, s * 0.55, 1.96), (-3.25, s * 0.55, 1.94)],
         0.013, 'steel', ramp, segs=7)
    small_box(f'taillight_{tag}', (-3.28, s * 0.98, 1.86), (0.05, 0.13, 0.10),
              'red', hull, bevel=0.003)
    tube(f'rear_tow_{tag}', [(-3.24, s * 1.10, 0.70), (-3.29, s * 1.10, 0.68),
                             (-3.30, s * 1.10, 0.56), (-3.24, s * 1.10, 0.56)],
         0.018, 'steel', hull, segs=8)
panel_bolts('ramp_bolt', [(-3.316, y, z) for y in np.arange(-0.74, 0.75, 0.20)
                          for z in (0.62, 1.80)], (-1, 0, 0), ramp, r=0.010)
# large rounded personnel hatch on the rear ramp, with rim, hinges and latches
rim = cyl('ramp_hatch_rim', (-3.304, -0.08, 1.16), 0.34, 0.016, 'X', 'dark', ramp,
          bevel=0.003, segs=26)
rim.scale = (1.0, 0.84, 1.18)
h = cyl('ramp_hatch', (-3.300, -0.08, 1.16), 0.305, 0.022, 'X', 'paint', ramp,
        bevel=0.008, segs=26)
h.scale = (1.0, 0.84, 1.18)
for k, zz in enumerate((0.88, 1.44)):
    small_box(f'ramp_hatch_latch_{k}', (-3.300, 0.20, zz), (0.024, 0.11, 0.045),
              'steel', ramp, bevel=0.003)
for k, zz in enumerate((0.72, 1.60)):
    tube(f'ramp_hatch_hinge_{k}', [(-3.292, -0.36, zz), (-3.306, -0.36, zz),
                                   (-3.306, -0.24, zz)], 0.012, 'steel', ramp, segs=6)
# oval hatch rim bolts, reinforcing ribs, handle and lower access covers
for k in range(14):
    a = 2 * math.pi * k / 14
    bolt(f'ramp_hatch_bolt_{k}',
         (-3.313, -0.08 + 0.265 * math.cos(a), 1.16 + 0.365 * math.sin(a)),
         (-1, 0, 0), 0.008, 0.006, 'steel', ramp)
small_box('ramp_hatch_rib_h', (-3.312, -0.08, 1.16), (0.012, 0.46, 0.045),
          'paint_dark', ramp, bevel=0.003)
small_box('ramp_hatch_rib_v', (-3.312, -0.08, 1.16), (0.012, 0.045, 0.62),
          'paint_dark', ramp, bevel=0.003)
tube('ramp_hatch_grab', [(-3.308, -0.18, 1.10), (-3.314, -0.18, 1.16),
                         (-3.308, -0.18, 1.22)], 0.010, 'steel', ramp, segs=6)
for s, tag in [(1, 'L'), (-1, 'R')]:
    cyl(f'ramp_access_rim_{tag}', (-3.312, s * 0.44, 0.72), 0.115, 0.012,
        'X', 'paint_dark', ramp, bevel=0.003, segs=18)
    cyl(f'ramp_access_cap_{tag}', (-3.314, s * 0.44, 0.72), 0.095, 0.014,
        'X', 'paint', ramp, bevel=0.003, segs=18)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        bolt(f'ramp_access_bolt_{tag}_{k}',
             (-3.316, s * 0.44 + 0.072 * math.cos(a), 0.72 + 0.072 * math.sin(a)),
             (-1, 0, 0), 0.007, 0.005, 'steel', ramp)
for s, tag in [(1, 'L'), (-1, 'R')]:
    tube(f'ramp_low_tow_{tag}', [(-3.25, s * 0.62, 0.64), (-3.29, s * 0.62, 0.62),
                                 (-3.30, s * 0.62, 0.54), (-3.25, s * 0.62, 0.54)],
         0.018, 'steel', ramp, segs=8)

# roof stowage boxes and tie-downs behind turret
for s, tag in [(1, 'L'), (-1, 'R')]:
    box(f'roof_stowage_{tag}', (-2.20, s * 1.05, 2.09), (1.30, 0.55, 0.14),
        'paint', hull, bevel=0.008)
    box(f'roof_stowage_lid_{tag}', (-2.20, s * 1.05, 2.168), (1.26, 0.51, 0.022),
        'paint', hull, bevel=0.006)
    for k, xx in enumerate((-2.68, -2.20, -1.72)):
        small_box(f'roof_stowage_rib_{tag}_{k}', (xx, s * 1.05, 2.182),
                  (0.022, 0.49, 0.014), 'paint_dark', hull, bevel=0.002)
        small_box(f'roof_stowage_latch_{tag}_{k}', (xx, s * 1.315, 2.12),
                  (0.055, 0.018, 0.065), 'steel', hull, bevel=0.003)
    tube(f'roof_stowage_rail_{tag}',
         [(-2.82, s * 0.76, 2.02), (-1.58, s * 0.76, 2.02)], 0.010, 'steel', hull, segs=6)
for k, xx in enumerate((-2.65, -2.20, -1.75)):
    for s in (1, -1):
        small_box(f'roof_hook_{k}_{s}', (xx, s * 1.36, 2.04), (0.04, 0.04, 0.06),
                  'steel', hull, bevel=0.003)
# rear engine exhaust louvre and tie-down loops on the rear deck
box('rear_exhaust_frame', (-2.92, 0.0, 2.065), (0.46, 1.00, 0.045),
    'paint', hull, bevel=0.007)
box('rear_exhaust_recess', (-2.92, 0.0, 2.090), (0.38, 0.90, 0.010),
    'dark', hull, bevel=0.002)
for i in range(8):
    box(f'rear_exhaust_slat_{i}', (-3.09 + i * 0.048, 0.0, 2.098),
        (0.020, 0.86, 0.012), 'steel', hull, bevel=0.002)
for s, tag in [(1, 'L'), (-1, 'R')]:
    tube(f'rear_deck_tiedown_{tag}', [(-3.10, s * 0.82, 2.04),
                                      (-3.14, s * 0.82, 2.10),
                                      (-3.06, s * 0.82, 2.10),
                                      (-3.10, s * 0.82, 2.04)],
         0.010, 'steel', hull, segs=6)

# ------------------------------------------------------------------ UVs, AO, export
bpy.context.view_layer.update()
MESH_OBJS = [o for o in bpy.data.objects if o.type == 'MESH']
AO_TARGETS = {'hull', 'turret', 'skirt_L', 'skirt_R', 'ramp', 'launcher',
              'driver_hatch', 'headlight_L', 'headlight_R'}

# Weld coincident vertices created by merging parts, so smooth normals and UVs
# are shared across every face and no attribute seams remain at the export.
for ob in MESH_OBJS:
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()

# World-space box projection (512 px/m). Front/rear faces use y as u so dirt
# streaks run straight down; side faces use x as u; upward faces sample the
# faded top zone of the paint sheet. No geometry is split at UV seams.
for ob in MESH_OBJS:
    me = ob.data
    uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    mw = ob.matrix_world
    nm = mw.to_3x3().inverted().transposed()
    for poly in me.polygons:
        poly.use_smooth = True
        n = (nm @ poly.normal).normalized()
        top = n.z > 0.55
        front = abs(n.x) > abs(n.y)
        for li in poly.loop_indices:
            p = mw @ me.vertices[me.loops[li].vertex_index].co
            if top:
                u = p.x / 4.0 + 0.5
                v = 0.04 + (p.y + 1.8) / 3.6 * 0.30
            else:
                u = (p.y if front else p.x) / 4.0 + 0.5
                v = max(0.0, min(1.0, 1.0 - p.z / 4.0))
            uv.data[li].uv = (u, v)

# Fast CPU ambient occlusion via BVH raycasts on the major painted surfaces
AO_OBJS = [o for o in MESH_OBJS if o.name in AO_TARGETS or
           o.name.startswith(('glacis_', 'side_armour_', 'mudguard_', 'hull_upper'))]
ao_verts, ao_polys = [], []
for ob in AO_OBJS:
    off = len(ao_verts)
    mw = ob.matrix_world
    for v in ob.data.vertices:
        ao_verts.append(tuple(mw @ v.co))
    for p in ob.data.polygons:
        ao_polys.append([off + i for i in p.vertices])
bvh = BVHTree.FromPolygons(ao_verts, ao_polys, all_triangles=False)
AO_DIRS = []
for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0),
                   (0.4, 0.4, 0.8), (-0.4, -0.4, 0.8), (0, 0, 1)):
    v = Vector((dx, dy, dz)).normalized()
    AO_DIRS.append(v)
ao_cache = {}
for ob in MESH_OBJS:
    me = ob.data
    ca = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER')
    # per-vertex AO lookup for major objects
    vao = None
    if ob in AO_OBJS:
        vao = []
        mw = ob.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        for i, v in enumerate(me.vertices):
            wp = mw @ v.co
            n = (nm @ v.normal).normalized()
            occ = 0.0
            for d in AO_DIRS:
                if d.dot(n) < -0.15:
                    continue
                hit = bvh.ray_cast(wp + n * 0.012, d, 0.32)
                if hit[0] is not None:
                    dist = (hit[0] - wp).length
                    occ += max(0.0, 1.0 - dist / 0.32)
            vao.append(1.0 - 0.45 * min(1.0, occ / 4.5))
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            a = vao[vi] if vao is not None else 1.0
            ca.data[li].color = (a, a, a, 1.0)

# report and export
tri_count = sum(len(p.vertices) - 2 for o in MESH_OBJS for p in o.data.polygons)
print(f'BUILD SUMMARY objects={len(bpy.data.objects)} meshes={len(MESH_OBJS)} '
      f'tris={tri_count} materials={len(bpy.data.materials)} era_tiles={tile_count}')
bpy.ops.export_scene.gltf(filepath='vehicle.glb', export_format='GLB',
                          export_apply=True, export_vertex_color='ACTIVE', export_normals=True,
                          export_texcoords=True, export_cameras=False, export_lights=False)

import shutil
shutil.rmtree(TEX_DIR, ignore_errors=True)

```