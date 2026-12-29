```python
"""M2A2 Bradley IFV - procedural Blender 5.3 build script."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler

SEED = 20240517
rng = random.Random(SEED)
np_rng = np.random.default_rng(SEED)

# ---- scene reset ----
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'

# ---- constants (metres) ----
PPM = 176.0
WHEEL_X = [2.05, 1.30, 0.52, -0.24, -0.98, -1.70]
WHEEL_Z = 0.33
WHEEL_R = 0.305
TRACK_Y = 1.435
TRACK_W = 0.53
SPROCKET = (2.74, 0.45)
IDLER = (-2.50, 0.43)
TURRET_ORIGIN = (-0.12, -0.16, 2.04)
GUN_TRUNNION = (0.66, -0.18, 2.36)

TEX = 2048
ATLAS_M = 6.8  # x span mapped to side region

def box_uv(world_co, normal):
    """Consistent box-projected UV with atlas regions for height-aware dirt."""
    x, y, z = world_co
    ax, ay, az = abs(normal[0]), abs(normal[1]), abs(normal[2])
    if ay >= ax and ay >= az:  # side (XZ) -> region u:0..2048, v:0..1024
        return ((x + 3.4) / 6.8, (z / 3.2) * 0.5)
    if ax >= ay and ax >= az:  # front/rear (YZ) -> region u:0..1024, v:1024..2048
        return (((y + 1.9) / 3.8) * 0.5, 0.5 + (z / 3.2) * 0.5)
    # top/bottom (XY) -> region u:1024..2048, v:1024..2048
    return (0.5 + (x + 3.4) / 6.8 * 0.5, 0.5 + (y + 1.9) / 3.8 * 0.5)

def assign_world_uv(obj, scale=1.0):
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uv = me.uv_layers.active.data
    mw = obj.matrix_world
    for poly in me.polygons:
        n = (mw.to_3x3().inverted_safe().transposed() @ poly.normal).normalized()
        for li in poly.loop_indices:
            wco = mw @ me.vertices[me.loops[li].vertex_index].co
            u, v = box_uv(wco, n)
            uv[li].uv = (u * scale, v * scale)

def assign_side_uv(obj):
    """Project sloped glacis parts from the side so v always tracks real height."""
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uv = me.uv_layers.active.data
    mw = obj.matrix_world
    for li in range(len(me.loops)):
        wco = mw @ me.vertices[me.loops[li].vertex_index].co
        uv[li].uv = ((wco.x + 3.4) / 6.8, (wco.z / 3.2) * 0.5)

# ---- numpy noise helpers ----
def value_noise(h, w, cells_y, cells_x, seed):
    r = np.random.default_rng(seed)
    g = r.random((cells_y + 1, cells_x + 1), dtype=np.float32)
    g[-1, :] = g[0, :]
    g[:, -1] = g[:, 0]
    ys = np.linspace(0, cells_y, h, endpoint=False, dtype=np.float32)
    xs = np.linspace(0, cells_x, w, endpoint=False, dtype=np.float32)
    yi = ys.astype(np.int32); xi = xs.astype(np.int32)
    yf = ys - yi; xf = xs - xi
    yf = yf * yf * (3 - 2 * yf); xf = xf * xf * (3 - 2 * xf)
    a = g[yi[:, None], xi[None, :]]
    b = g[yi[:, None], xi[None, :] + 1]
    c = g[yi[:, None] + 1, xi[None, :]]
    d = g[yi[:, None] + 1, xi[None, :] + 1]
    return (a * (1 - xf)[None, :] + b * xf[None, :]) * (1 - yf)[:, None] + \
           (c * (1 - xf)[None, :] + d * xf[None, :]) * yf[:, None]

def fbm(h, w, base, octaves, seed):
    out = np.zeros((h, w), dtype=np.float32)
    amp = 1.0; tot = 0.0
    for o in range(octaves):
        out += amp * value_noise(h, w, base * (2 ** o), base * (2 ** o), seed + o * 97)
        tot += amp
        amp *= 0.52
    return out / tot

def save_img(name, rgb, is_data=False):
    """rgb: HxWx3 float 0..1 -> packed PNG image."""
    arr = np.clip(rgb, 0, 1)
    h, w, c = arr.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color' if is_data else 'sRGB'
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = arr
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    assert img.packed_file is not None, name
    return img

def height_from_v(v):
    """Return approximate world height z from atlas v coordinate."""
    return np.where(v < 0.5, v * 6.4, (v - 0.5) * 6.4)

def make_paint_textures():
    H = W = TEX
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W; v = yy / W
    z = height_from_v(v)
    n1 = fbm(H, W, 4, 4, 11)
    n2 = fbm(H, W, 16, 3, 29)
    n3 = fbm(H, W, 64, 2, 73)
    fine = np.random.default_rng(91).random((H, W), dtype=np.float32)
    # panel tint variation (large blocky noise)
    panel = value_noise(H, W, 9, 11, 131)
    dust_n = fbm(H, W, 8, 4, 211)
    mud_n = fbm(H, W, 12, 4, 307)
    # vertical dirt streaks
    streak = value_noise(H, W, 3, 96, 401) * 0.7 + value_noise(H, W, 6, 220, 409) * 0.3
    streak = np.clip((streak - 0.56) * 3.2, 0, 1)
    # base olive green (sRGB values)
    base = np.array([0.340, 0.362, 0.248], dtype=np.float32)
    albedo = np.empty((H, W, 3), dtype=np.float32)
    albedo[:] = base * (0.88 + 0.24 * panel[:, :, None])
    # sun fade on upper surfaces (top atlas region v>0.5 and u>0.5)
    top_region = ((u > 0.5) & (v > 0.5)).astype(np.float32)
    fade = (0.10 * n1 + 0.06) * top_region + 0.05 * np.clip((z - 1.4) / 1.5, 0, 1)
    albedo += fade[:, :, None] * np.array([0.12, 0.115, 0.085], dtype=np.float32)
    # grain and chipping
    albedo += (n2 - 0.5)[:, :, None] * 0.055 + (n3 - 0.5)[:, :, None] * 0.035
    chip = np.clip((n3 * 0.6 + fine * 0.4 - 0.74) * 5.0, 0, 1)
    albedo += chip[:, :, None] * np.array([0.13, 0.125, 0.095], dtype=np.float32)
    # ragged height coordinate breaks up horizontal dirt contours on sloped plates
    z_eff = z + 0.24 * (n2 - 0.5) + 0.14 * (mud_n - 0.5)
    # dust grows towards ground and mottles upper horizontal surfaces
    dust = np.clip((1.75 - z_eff) / 1.40, 0, 1) * 0.56 + top_region * 0.24
    dust += np.clip((z - 1.00) / 0.75, 0, 1) * 0.20 * (1 - top_region)
    dust = np.clip(dust * (0.28 + 1.15 * dust_n), 0, 0.62)
    dust_col = np.array([0.54, 0.55, 0.41], dtype=np.float32)
    albedo = albedo * (1 - dust[:, :, None]) + dust_col * dust[:, :, None]
    # dried mud with ragged edge on lowest part, skirts and mudguards
    mud_edge = 1.10 + 0.34 * (mud_n - 0.5) + 0.18 * (n2 - 0.5)
    mud = np.clip((mud_edge - z_eff) / 0.32, 0, 1) * (0.70 + 0.30 * n3)
    mud_col = np.array([0.36, 0.26, 0.16], dtype=np.float32) * (0.70 + 0.55 * n2[:, :, None])
    albedo = albedo * (1 - mud[:, :, None]) + mud_col * mud[:, :, None]
    # mud spatters higher up on the front and sides
    spatter = np.clip((n3 * 0.62 + mud_n * 0.38 - 0.58) * 4.4, 0, 1) * np.clip((1.35 - z) / 1.1, 0, 1)
    albedo = albedo * (1 - 0.58*spatter[:, :, None]) + mud_col * (0.58*spatter[:, :, None])
    # vertical dirt/rust streaks below bolt rows and edges
    st = streak * np.clip((1.45 - z) / 0.9, 0, 1) * (0.35 + 0.65 * n1)
    bolt_x = np.exp(-((np.mod(u * 6.8, 0.24) - 0.12) / 0.025) ** 2)
    st = np.clip(st + 0.20 * bolt_x * np.clip((1.45 - z) / 0.8, 0, 1) * n3, 0, 1)
    albedo = albedo * (1 - 0.36 * st[:, :, None]) + np.array([0.22, 0.16, 0.10]) * (0.36 * st[:, :, None])
    # sparse thin chalky drips starting at the top edge of upper side armour
    drip = np.clip((value_noise(H, W, 2, 260, 517) - 0.63) * 5.0, 0, 1)
    drip += 0.8 * np.clip((value_noise(H, W, 3, 480, 523) - 0.75) * 6.0, 0, 1)
    white = np.clip(drip, 0, 1)
    white *= ((z > 1.10) & (z < 1.89) & (v < 0.5)).astype(np.float32)
    white *= np.clip((z - 1.10) / 0.35, 0, 1) * (0.40 + 0.60 * value_noise(H, W, 8, 30, 529))
    albedo = albedo * (1 - 0.85 * white[:, :, None]) + np.array([0.86, 0.85, 0.77]) * (0.85 * white[:, :, None])
    # light grime streaks under bolts on the upper side plate
    side_grime = streak * ((z > 1.15) & (z < 1.88) & (v < 0.5)).astype(np.float32) * 0.18
    albedo = albedo * (1 - side_grime[:, :, None]) + np.array([0.25, 0.22, 0.15]) * side_grime[:, :, None]
    # roughness: mud 0.95, dry paint 0.6-0.8, chips 0.45
    rough = np.clip(0.68 + 0.14 * (n2 - 0.5) + 0.28 * mud + 0.08 * dust - 0.16 * chip, 0.42, 0.97)
    rough_rgb = np.repeat(rough[:, :, None], 3, axis=2)
    # normal map from bump height
    bump = 0.45 * n2 + 0.35 * n3 + 0.20 * fine + 0.45 * mud * n3 + 0.20 * spatter
    gx = (np.roll(bump, -1, axis=1) - np.roll(bump, 1, axis=1)) * 1.6
    gy = (np.roll(bump, -1, axis=0) - np.roll(bump, 1, axis=0)) * 1.6
    nz = np.ones_like(gx)
    norm = np.stack([-gx, -gy, nz], axis=2)
    norm /= np.linalg.norm(norm, axis=2, keepdims=True)
    norm_rgb = norm * 0.5 + 0.5
    return save_img('paint_albedo', albedo), save_img('paint_rough', rough_rgb, True), save_img('paint_normal', norm_rgb, True)

def make_simple_textures(kind):
    H = W = 512
    n1 = fbm(H, W, 8, 3, 601 + len(kind) * 13)
    n2 = fbm(H, W, 48, 2, 701 + len(kind) * 17)
    yy, _ = np.mgrid[0:H, 0:W].astype(np.float32)
    z = height_from_v(yy / W)
    mud_c = np.array([0.48, 0.36, 0.23], dtype=np.float32) * (0.75 + 0.5 * n2[:, :, None])
    if kind == 'rubber':
        base = np.array([0.095, 0.090, 0.082], dtype=np.float32) * (0.8 + 0.4 * n1[:, :, None])
        mud = np.clip((1.18 + 0.35 * (n1 - 0.5) - z) / 0.52, 0, 1) * (0.60 + 0.40 * n2)
        col = base * (1 - mud[:, :, None]) + mud_c * mud[:, :, None]
        rough = np.clip(0.84 + 0.14 * n2 + 0.10 * mud, 0.62, 0.98)
    elif kind == 'steel':
        col = np.array([0.34, 0.32, 0.29], dtype=np.float32) * (0.7 + 0.55 * n1[:, :, None])
        rust = np.clip((n2 - 0.52) * 3.0, 0, 1) * 0.40
        col = col * (1 - rust[:, :, None]) + np.array([0.38, 0.20, 0.11]) * rust[:, :, None]
        mud = np.clip((0.95 - z) / 0.55, 0, 1) * 0.72 * (0.5 + n2)
        col = col * (1 - mud[:, :, None]) + mud_c * mud[:, :, None]
        rough = np.clip(0.40 + 0.25 * n2 + 0.3 * rust + 0.25 * mud, 0.30, 0.95)
    else:  # wheel painted rim
        base = np.array([0.44, 0.44, 0.32], dtype=np.float32) * (0.84 + 0.32 * n1[:, :, None])
        dust = np.clip((1.35 - z) / 0.95, 0, 1) * 0.72 * (0.5 + n2)
        col = base * (1 - dust[:, :, None]) + np.array([0.68, 0.61, 0.44]) * dust[:, :, None]
        mud = np.clip((1.00 + 0.34 * (n1 - 0.5) - z) / 0.48, 0, 1) * (0.74 + 0.26 * n2)
        col = col * (1 - mud[:, :, None]) + mud_c * mud[:, :, None]
        rough = np.clip(0.62 + 0.2 * n2 + 0.25 * mud, 0.45, 0.96)
    return save_img(kind + '_albedo', col), save_img(kind + '_rough', np.repeat(rough[:, :, None], 3, axis=2), True)

PAINT_A, PAINT_R, PAINT_N = make_paint_textures()
RUB_A, RUB_R = make_simple_textures('rubber')
STL_A, STL_R = make_simple_textures('steel')
WHL_A, WHL_R = make_simple_textures('wheel')

def make_material(name, albedo=None, rough=None, normal=None, metal=0.0,
                  base=(1, 1, 1, 1), roughness=0.6, textured=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Base Color'].default_value = base
    bsdf.inputs['Roughness'].default_value = roughness
    if textured:
        ta = nt.nodes.new('ShaderNodeTexImage'); ta.image = albedo
        tr = nt.nodes.new('ShaderNodeTexImage'); tr.image = rough
        nt.links.new(ta.outputs['Color'], bsdf.inputs['Base Color'])
        nt.links.new(tr.outputs['Color'], bsdf.inputs['Roughness'])
    if normal:
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = normal
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.45
        nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return m

M_PAINT = make_material('OlivePaint', PAINT_A, PAINT_R, PAINT_N)
M_RUBBER = make_material('Rubber', RUB_A, RUB_R)
M_STEEL = make_material('BareSteel', STL_A, STL_R, metal=0.72)
M_WHEEL = make_material('WheelPaint', WHL_A, WHL_R, PAINT_N)
M_GLASS = make_material('Glass', base=(0.62, 0.70, 0.72, 1), roughness=0.10, textured=False)
M_AMBER = make_material('OrangeLens', base=(0.95, 0.28, 0.02, 1), roughness=0.20, textured=False)
M_RED = make_material('RedLens', base=(0.55, 0.035, 0.025, 1), roughness=0.25, textured=False)
M_DARK = make_material('DarkMetal', base=(0.16, 0.17, 0.16, 1), roughness=0.45,
                       metal=0.5, textured=False)
M_WORN = make_material('WornMetal', base=(0.48, 0.45, 0.38, 1), roughness=0.35,
                       metal=0.62, textured=False)

MATS = {'paint': M_PAINT, 'rubber': M_RUBBER, 'steel': M_STEEL, 'wheel': M_WHEEL,
        'glass': M_GLASS, 'amber': M_AMBER, 'red': M_RED, 'dark': M_DARK,
        'worn': M_WORN}

# ---- geometry helpers ----
OBJECTS = []
def make_obj(name, verts, faces, mat='paint', bevel=0.006, origin=None, smooth=True, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    if origin is not None:
        org = Vector(origin)
        for v in me.vertices:
            v.co -= org
    for p in me.polygons:
        p.use_smooth = smooth
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    if origin is not None:
        obj.location = org
    obj.data.materials.append(MATS[mat])
    if bevel and bevel > 0:
        b = obj.modifiers.new('Bevel', 'BEVEL')
        b.width = bevel; b.segments = 2
        b.limit_method = 'ANGLE'; b.angle_limit = math.radians(28)
        b.harden_normals = True
        w = obj.modifiers.new('Weighted', 'WEIGHTED_NORMAL')
        w.keep_sharp = True; w.weight = 50
    if parent is not None:
        bpy.context.view_layer.update()
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
    OBJECTS.append(obj)
    return obj

def box(name, center, size, mat='paint', bevel=0.006, rot=None, origin=None, parent=None):
    cx, cy, cz = center; sx, sy, sz = size
    hx, hy, hz = sx/2, sy/2, sz/2
    verts = [(cx+dx*hx, cy+dy*hy, cz+dz*hz)
             for dz in (-1,1) for dy in (-1,1) for dx in (-1,1)]
    faces = [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    o = make_obj(name, verts, faces, mat, bevel, origin, parent=parent)
    if rot is not None:
        o.rotation_euler = rot
    return o

def prism_xz(name, poly, y0, y1, mat='paint', bevel=0.006, origin=None, parent=None):
    n = len(poly)
    verts = [(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly]
    faces = [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j+n, i+n))
    return make_obj(name, verts, faces, mat, bevel, origin, parent=parent)

def prism_yz(name, poly, x0, x1, mat='paint', bevel=0.006, origin=None, parent=None):
    n = len(poly)
    verts = [(x0, y, z) for y, z in poly] + [(x1, y, z) for y, z in poly]
    faces = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, i+n, j+n, j))
    return make_obj(name, verts, faces, mat, bevel, origin, parent=parent)

def cyl(name, center, radius, depth, axis='Y', segs=20, mat='paint', bevel=0.003,
        origin=None, parent=None, radius2=None, normal=None):
    r2 = radius if radius2 is None else radius2
    c = Vector(center)
    if normal is not None:
        w = Vector(normal).normalized()
        u = Vector((0,1,0)) if abs(w.y) < 0.9 else Vector((1,0,0))
        u = (u - w * u.dot(w)).normalized()
        v = w.cross(u).normalized()
    elif axis == 'Y': u, v, w = Vector((1,0,0)), Vector((0,0,1)), Vector((0,1,0))
    elif axis == 'X': u, v, w = Vector((0,1,0)), Vector((0,0,1)), Vector((1,0,0))
    else: u, v, w = Vector((1,0,0)), Vector((0,1,0)), Vector((0,0,1))
    verts = []
    for side, rad in ((-0.5, radius), (0.5, r2)):
        for i in range(segs):
            a = 2 * math.pi * i / segs
            verts.append(tuple(c + w * (side * depth) + (u * math.cos(a) + v * math.sin(a)) * rad))
    faces = [tuple(range(segs-1, -1, -1)), tuple(range(segs, 2*segs))]
    for i in range(segs):
        j = (i + 1) % segs
        faces.append((i, j, j+segs, i+segs))
    return make_obj(name, verts, faces, mat, bevel, origin, parent=parent)

def ring(name, center, r_out, r_in, depth, axis='Y', segs=28, mat='paint', bevel=0.003,
         origin=None, parent=None):
    c = Vector(center)
    if axis == 'Y': u, v, w = Vector((1,0,0)), Vector((0,0,1)), Vector((0,1,0))
    elif axis == 'X': u, v, w = Vector((0,1,0)), Vector((0,0,1)), Vector((1,0,0))
    else: u, v, w = Vector((1,0,0)), Vector((0,1,0)), Vector((0,0,1))
    verts = []
    for side in (-0.5, 0.5):
        for rad in (r_out, r_in):
            for i in range(segs):
                a = 2 * math.pi * i / segs
                verts.append(tuple(c + w * (side * depth) + (u * math.cos(a) + v * math.sin(a)) * rad))
    faces = []
    for i in range(segs):
        j = (i+1) % segs
        # outer, inner, front, back quads
        faces.append((i, j, segs*2+j, segs*2+i))
        faces.append((segs+i, segs*2+i, segs*2+j, segs+j))
        faces.append((segs*2+i, segs*2+j, segs*3+j, segs*3+i))
        faces.append((i, segs+i, segs+j, j))
    return make_obj(name, verts, faces, mat, bevel, origin, parent=parent)

def bolt(name, pos, axis='Y', r=0.012, h=0.010, mat='paint', parent=None):
    return cyl(name, pos, r, h, axis=axis, segs=6, mat=mat, bevel=0.0015, parent=parent)

def handle(name, pos, span=0.22, drop=0.075, axis='Y', side=1, mat='paint', parent=None):
    """D-shaped grab handle on a vertical face normal to axis."""
    c = Vector(pos)
    r = 0.008
    # points along surface across span, dropping outward then back
    if axis == 'Y':
        t = Vector((1, 0, 0)); n = Vector((0, side, 0))
    else:
        t = Vector((0, 1, 0)); n = Vector((side, 0, 0))
    pts = []
    for i in range(9):
        f = i / 8
        x = (f - 0.5) * span
        out = math.sin(math.pi * f) * drop
        z = -0.015 - math.sin(math.pi * f) * 0.025
        pts.append(c + t * x + n * out + Vector((0, 0, z)))
    return tube(name, pts, r, segs=6, mat=mat, parent=parent)

def tube(name, pts, radius, segs=8, mat='paint', parent=None, bevel=0.0):
    """Closed tube along a 3D polyline."""
    pts = [Vector(p) for p in pts]
    m = len(pts)
    rings = []
    for i, p in enumerate(pts):
        tang = (pts[min(i+1, m-1)] - pts[max(i-1, 0)]).normalized()
        ref = Vector((0,0,1)) if abs(tang.z) < 0.9 else Vector((1,0,0))
        u = tang.cross(ref).normalized(); v = tang.cross(u).normalized()
        rings.append([tuple(p + (u * math.cos(a) + v * math.sin(a)) * radius)
                      for a in [2*math.pi*k/segs for k in range(segs)]])
    verts = [p for r in rings for p in r]
    faces = []
    for i in range(m-1):
        for k in range(segs):
            k2 = (k+1) % segs
            faces.append((i*segs+k, i*segs+k2, (i+1)*segs+k2, (i+1)*segs+k))
    faces.append(tuple(range(segs-1, -1, -1)))
    faces.append(tuple(range((m-1)*segs, m*segs)))
    return make_obj(name, verts, faces, mat, bevel, parent=parent)

# ---- oriented box helper ----
def obox(name, origin, u, v, n, su, sv, sw, mat='paint', bevel=0.006, parent=None, obj_origin=None):
    o = Vector(origin); u = Vector(u).normalized(); v = Vector(v).normalized(); n = Vector(n).normalized()
    verts = []
    for dw in (-0.5, 0.5):
        for dv in (-0.5, 0.5):
            for du in (-0.5, 0.5):
                verts.append(tuple(o + u*(du*su) + v*(dv*sv) + n*(dw*sw)))
    faces = [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    return make_obj(name, verts, faces, mat, bevel, origin=obj_origin, parent=parent)

# ================= HULL =================
def build_hull():
    # main core hull
    core = [(3.04,0.62),(3.10,1.08),(1.98,1.96),(-3.08,2.00),(-3.19,1.88),
            (-3.19,0.64),(-2.95,0.45),(2.58,0.45)]
    prism_xz('hull', core, -1.20, 1.20, 'paint', 0.015)
    # lower nose with flat stepped front plates and tight rounded corners
    box('nose_main', (3.06, 0.0, 0.85), (0.38, 2.18, 0.46), 'paint', 0.018)
    box('nose_lower_plate', (3.13, 0.0, 0.72), (0.22, 2.12, 0.26), 'paint', 0.012)
    box('nose_belly', (2.90, 0.0, 0.58), (0.65, 2.05, 0.26), 'paint', 0.024)
    # glacis slope basis
    low = Vector((3.07, 0, 1.08)); high = Vector((1.98, 0, 1.95))
    s = (high - low).normalized(); n = Vector((-s.z, 0, s.x)).normalized()
    if n.x < 0: n = -n
    t = Vector((0, 1, 0))
    slope_len = (high - low).length
    # backing slabs (left and right ERA blocks)
    for side, sgn in (('L', 1), ('R', -1)):
        yc = sgn * 0.76
        obox('glacis_back_' + side, low + s*(slope_len*0.5) + t*yc, s, t, n,
             slope_len + 0.06, 1.34, 0.06, 'paint', 0.012)
        # ERA tiles: 3 rows x 5 cols, larger elongated dusty plates with tight seams
        rows, cols = 3, 5
        for r in range(rows):
            for c in range(cols):
                jx = rng.uniform(-0.004, 0.004); jy = rng.uniform(-0.004, 0.004)
                jz = rng.uniform(-0.003, 0.003)
                pos = low + s*((r+0.5)*slope_len/rows) + t*(yc + (c-(cols-1)/2)*1.30/cols) \
                      + n*(0.050 + jz) + Vector((jx, jy, 0))
                tile = obox('era_%s_%d_%d' % (side, r, c), pos, s, t, n,
                            slope_len/rows - 0.008, 1.30/cols - 0.008, 0.058, 'paint', 0.009)
                # corner bolts plus interior rivets, mounted normal to the glacis
                for du, dv in ((-0.34,-0.30), (0.34,-0.30), (-0.34,0.30), (0.34,0.30)):
                    bp = pos + s*(du*(slope_len/rows)) + t*(dv*(1.30/cols)) + n*0.035
                    cyl('era_bolt_%s_%d_%d_%d%d' % (side,r,c,du>0,dv>0), bp,
                        0.007, 0.009, segs=6, mat='steel', bevel=0.001, normal=n)
                for du, dv in ((0.0,-0.30), (-0.34,0.0), (0.34,0.0), (0.0,0.30)):
                    bp = pos + s*(du*(slope_len/rows)) + t*(dv*(1.30/cols)) + n*0.033
                    cyl('era_rivet_%s_%d_%d_%d%d' % (side,r,c,du>0,dv>0), bp,
                        0.0055, 0.008, segs=5, mat='steel', bevel=0.0005, normal=n)
    # central divider ridge between ERA blocks
    obox('glacis_divider', low + s*(slope_len*0.5) + n*0.035, s, t, n,
         slope_len + 0.10, 0.075, 0.035, 'paint', 0.006)
    # lower horizontal strip below ERA blocks
    box('glacis_lower_strip', (3.04, 0.0, 1.04), (0.22, 2.90, 0.10), 'paint', 0.012)
    # shackle mounts & four U shackles on nose
    for i, y in enumerate((-1.02, -0.34, 0.34, 1.02), 1):
        # round towing eye housing
        cyl('tow_eye_base_%d' % i, (3.20, y, 0.81), 0.125, 0.11, axis='X', segs=16, mat='paint', bevel=0.008)
        ring('tow_eye_%d' % i, (3.19, y, 0.81), 0.105, 0.058, 0.040, axis='Y', segs=18, mat='worn', bevel=0.003)
        # U-shaped shackle hanging down
        pts = [(3.24, y-0.078, 0.80), (3.28, y-0.084, 0.64), (3.28, y-0.050, 0.53),
               (3.28, y, 0.51), (3.28, y+0.050, 0.53), (3.28, y+0.084, 0.64), (3.24, y+0.078, 0.80)]
        tube('shackle_%d' % i, pts, 0.024, segs=7, mat='paint')
        box('shackle_mount_%d' % i, (3.19, y, 0.90), (0.09, 0.15, 0.14), 'paint', 0.008)
        bolt('shackle_pin_%d' % i, (3.25, y, 0.88), axis='X', r=0.022, h=0.16, mat='steel')
    # mudguards over front of tracks
    for side, sgn in (('L', 1), ('R', -1)):
        prof = [(3.18,0.78),(3.22,0.88),(3.20,0.98),(3.10,1.06),(2.94,1.10),
                (2.70,1.11),(2.50,1.09),(2.40,1.01),(2.36,0.88),(2.38,0.78)]
        prism_xz('mudguard_' + side, prof, sgn*1.14 if sgn>0 else -1.73,
                 1.73 if sgn>0 else -1.14, 'paint', 0.012)
        # raised fender crown strip and bolted flange
        prism_xz('mudguard_crown_' + side,
                 [(3.11,1.04),(2.94,1.10),(2.70,1.11),(2.50,1.09),(2.40,1.01),
                  (2.44,0.99),(2.54,1.05),(2.70,1.07),(2.92,1.06),(3.08,1.01)],
                 sgn*1.12 if sgn>0 else -1.75, 1.75 if sgn>0 else -1.12,
                 'paint', 0.006)
        for k, mx in enumerate((2.52, 2.78, 3.02)):
            bolt('mudguard_bolt_%s_%d' % (side,k), (mx, sgn*1.73, 1.04),
                 axis='Y', r=0.009, h=0.010, mat='steel')
        # front mudguard dark rubber flap / mud-caked lip
        box('mudguard_lip_' + side, (3.17, sgn*1.44, 0.73), (0.08, 0.56, 0.10), 'rubber', 0.018)
    # headlight boxes low at front outer corners of glacis, just above mudguards
    for side, sgn in (('L', 1), ('R', -1)):
        yc = sgn * 1.29
        hz = 1.62
        box('headlight_' + side, (2.68, yc, hz), (0.30, 0.22, 0.30), 'dark', 0.010)
        box('headlight_hood_' + side, (2.67, yc, hz+0.16), (0.34, 0.25, 0.035), 'paint', 0.006)
        # recessed black front opening
        box('hl_recess_' + side, (2.835, yc, hz), (0.02, 0.18, 0.26), 'dark', 0.004)
        # orange turn signal upper outboard
        cyl('hl_amber_' + side, (2.84, yc + sgn*0.045, hz+0.07), 0.052, 0.03,
            axis='X', segs=16, mat='amber', bevel=0.003)
        # round white lamp lower inboard
        cyl('hl_white_' + side, (2.84, yc - sgn*0.040, hz-0.06), 0.048, 0.035,
            axis='X', segs=18, mat='glass', bevel=0.003)
        ring('hl_bezel_' + side, (2.85, yc - sgn*0.040, hz-0.06), 0.058, 0.046,
             0.015, axis='X', segs=18, mat='paint', bevel=0.002)
        # cable to lamp
        tube('hl_cable_' + side, [(2.65, yc, hz-0.14), (2.56, yc+sgn*0.08, hz-0.19),
                                  (2.50, yc+sgn*0.12, hz-0.14)], 0.007, 6, 'rubber')
    # upper side armour (tall vertical panels + chamfered front)
    for side, sgn in (('L', 1), ('R', -1)):
        yp = sgn * 1.79
        # main upper side wall panels
        edges = [2.32, 1.10, -0.12, -1.34, -2.42]
        for i in range(len(edges)-1):
            x0, x1 = edges[i], edges[i+1]
            xm = (x0 + x1) / 2
            box('upper_side_%s_%d' % (side, i), (xm, yp, 1.49),
                (x0 - x1 - 0.012, 0.055, 0.74), 'paint', 0.010)
            # bolt rows top, middle and bottom with slight seeded variation
            for bx in np.linspace(x1+0.08, x0-0.08, 5):
                bjx = bx + rng.uniform(-0.004, 0.004)
                for tag, bz in (('t', 1.81), ('m', 1.49), ('b', 1.16)):
                    bolt('us_bolt_%s_%d_%s_%d' % (side,i,tag,int(bx*100)),
                         (bjx, yp + sgn*0.030, bz + rng.uniform(-0.003, 0.003)),
                         axis='Y', r=0.011, h=0.008)
        # two rows of small tie-down cleats standing proud of the upper side plate
        for row, cz in enumerate((1.72, 1.31)):
            for k in range(6):
                cx = 2.05 - k * 0.80 + rng.uniform(-0.012, 0.012)
                handle('side_cleat_%s_%d_%d' % (side, row, k),
                       (cx, yp + sgn*0.030, cz + rng.uniform(-0.006, 0.006)),
                       span=0.085, drop=0.030, axis='Y', side=sgn)
        # chamfered front corner side plate (overlaps upper side panel with no gap)
        prism_xz('upper_front_chamfer_' + side,
                 [(2.32,1.86),(2.90,1.12),(2.30,1.12),(2.05,1.86)],
                 yp - sgn*0.028 if sgn>0 else yp, yp if sgn>0 else yp + 0.028,
                 'paint', 0.010)
        # small rectangular slot in the chamfered plate
        box('front_slot_' + side, (2.62, yp + sgn*0.01, 1.45), (0.10, 0.07, 0.13), 'dark', 0.004)
        # solid backing filling the corner between upper chamfer and lower skirt
        prism_xz('front_gusset_' + side,
                 [(2.90,1.12),(2.58,1.12),(2.44,0.65),(2.36,0.65),
                  (2.36,0.80),(2.62,0.80),(2.90,0.86)],
                 sgn*1.55 if sgn>0 else -1.775,
                 1.775 if sgn>0 else -1.55, 'paint', 0.008)
        # solid continuous upper rear side plate running to the vertical rear edge
        yr0, yr1 = (yp-0.105, yp-0.055) if sgn>0 else (yp+0.055, yp+0.105)
        prism_xz('upper_rear_slope_' + side,
                 [(-2.42,1.86),(-3.16,1.62),(-3.16,1.12),(-2.42,1.12)],
                 yr0, yr1, 'paint', 0.010)
        yo0, yo1 = (1.755, 1.825) if sgn>0 else (-1.825, -1.755)
        prism_xz('rear_outer_cover_' + side,
                 [(-2.42,1.86),(-3.16,1.62),(-3.16,1.12),(-2.42,1.12)],
                 yo0, yo1, 'paint', 0.012)
        prism_xz('rear_stow_lid_' + side,
                 [(-2.44,1.885),(-3.16,1.645),(-3.16,1.60),(-2.44,1.84)],
                 yo0 - sgn*0.008 if sgn>0 else yo0 - 0.008,
                 yo1 + sgn*0.008 if sgn>0 else yo1 + 0.008,
                 'paint', 0.006)
        for bx, bz in ((-3.06,1.24), (-2.86,1.24), (-2.64,1.24),
                       (-3.06,1.48), (-2.86,1.48), (-2.64,1.48),
                       (-2.56,1.74), (-2.84,1.66), (-3.08,1.58)):
            bolt('rear_stow_bolt_%s_%d_%d' % (side, int(abs(bx)*100), int(bz*100)),
                 (bx, sgn*1.832, bz), axis='Y', r=0.009, h=0.007)
        # lower side skirt panels (6)
        sk_edges = [2.44, 1.45, 0.45, -0.55, -1.55, -2.15]
        for i in range(len(sk_edges)-1):
            x0, x1 = sk_edges[i], sk_edges[i+1]
            xm = (x0 + x1) / 2
            poly = [(x0,1.11),(x1,1.11),(x1,0.65),(x0,0.65)]
            if i == 0:
                poly = [(x0,1.11),(x1,1.11),(x1,0.65),(x0-0.08,0.65)]
            prism_xz('skirt_%s_%d' % (side, i), poly,
                     sgn*1.73 if sgn>0 else -1.775, 1.775 if sgn>0 else -1.73,
                     'paint', 0.008)
            handle('skirt_handle_%s_%d' % (side, i), (xm, sgn*1.775, 0.94),
                   span=0.22, drop=0.045, axis='Y', side=sgn)
            for bx in (x1+0.10, x0-0.10):
                for bz in (0.72, 1.04):
                    bolt('sk_bolt_%s_%d_%d_%d' % (side,i,int(bx*100),int(bz*100)),
                         (bx, sgn*1.78, bz), axis='Y', r=0.010, h=0.008)
        # front D-ring hanging below skirt
        ring('skirt_dring_' + side, (2.40, sgn*1.77, 0.63), 0.055, 0.040,
             0.015, axis='Y', segs=14, mat='steel', bevel=0.002)
    # side engine air intake grilles with real horizontal slats (visible in side photo)
    gx0, gx1, gz0, gz1 = -1.15, -0.35, 1.18, 1.82
    for side, sgn in (('R', -1),):
        box('side_grille_recess_' + side, ((gx0+gx1)/2, sgn*1.808, (gz0+gz1)/2),
            (gx1-gx0, 0.010, gz1-gz0), 'dark', 0.003)
        for i in range(9):
            sz = gz0 + 0.050 + i * (gz1-gz0-0.10) / 8
            box('side_grille_slat_%s_%d' % (side, i), ((gx0+gx1)/2, sgn*1.820, sz),
                (gx1-gx0-0.05, 0.018, 0.030), 'paint', 0.003)
        for tag, cx, cz, sx, sz in (
            ('top', (gx0+gx1)/2, gz1+0.018, gx1-gx0+0.06, 0.042),
            ('bot', (gx0+gx1)/2, gz0-0.018, gx1-gx0+0.06, 0.042),
            ('front', gx1+0.022, (gz0+gz1)/2, 0.042, gz1-gz0+0.06),
            ('rear', gx0-0.022, (gz0+gz1)/2, 0.042, gz1-gz0+0.06)):
            box('side_grille_frame_%s_%s' % (side, tag), (cx, sgn*1.818, cz),
                (sx, 0.022, sz), 'paint', 0.004)
        for bx in np.linspace(gx0+0.06, gx1-0.06, 4):
            for bz in (gz0-0.018, gz1+0.018):
                bolt('side_grille_bolt_%s_%d_%d' % (side, int(bx*100), int(bz*100)),
                     (bx, sgn*1.832, bz), axis='Y', r=0.009, h=0.006)
    # hull roof details: driver hatch (front left) and engine grilles (front right)
    box('driver_hatch_base', (1.62, 0.72, 2.02), (0.72, 0.62, 0.06), 'paint', 0.010)
    box('driver_hatch', (1.62, 0.72, 2.07), (0.68, 0.58, 0.055), 'paint', 0.014)
    for j, dy in enumerate((-0.18, 0.0, 0.18)):
        box('driver_periscope_%d' % j, (1.92, 0.72+dy, 2.04), (0.06, 0.13, 0.06), 'glass', 0.004)
    box('driver_hatch_hinge', (1.30, 0.72, 2.08), (0.05, 0.50, 0.04), 'paint', 0.004)
    handle('driver_hatch_handle', (1.62, 0.72, 2.10), span=0.18, drop=0.03, axis='X', side=1)
    # engine deck grille on front right
    box('engine_grille_frame', (1.55, -0.66, 2.03), (1.30, 0.92, 0.06), 'paint', 0.010)
    for i in range(9):
        box('engine_grille_slat_%d' % i, (1.55, -0.66 - 0.38 + i*0.095, 2.07),
            (1.20, 0.052, 0.025), 'dark', 0.003)
    # rear ramp + oval door + rear boxes + tail lights
    box('ramp', (-3.18, 0.0, 1.28), (0.10, 2.22, 1.28), 'paint', 0.014)
    # oval ramp door
    cyl('ramp_door', (-3.24, 0.0, 1.28), 0.46, 0.045, axis='X', segs=28, mat='paint', bevel=0.012)
    # scale oval vertically
    bpy.data.objects['ramp_door'].scale = (1.0, 0.80, 1.08)
    ring('ramp_door_seal', (-3.262, 0.0, 1.28), 0.47, 0.43, 0.02, axis='X', segs=28, mat='dark', bevel=0.002)
    bpy.data.objects['ramp_door_seal'].scale = (1.0, 0.80, 1.08)
    for j, dz in enumerate((-0.32, 0.32)):
        box('ramp_door_hinge_%d' % j, (-3.265, -0.45, 1.28+dz), (0.05, 0.12, 0.09), 'paint', 0.005)
        box('ramp_door_hinge_r_%d' % j, (-3.265, 0.45, 1.28+dz), (0.05, 0.12, 0.09), 'paint', 0.005)
    handle('ramp_door_handle', (-3.27, 0.18, 1.28), span=0.18, drop=0.04, axis='X', side=-1)
    handle('ramp_door_handle_low', (-3.27, -0.12, 0.96), span=0.16, drop=0.035, axis='X', side=-1)
    # ramp perimeter bolts and stiffening ribs
    for by in np.linspace(-1.00, 1.00, 8):
        for bz in (0.72, 1.84):
            bolt('ramp_bolt_%d_%d' % (int(by*100), int(bz*100)),
                 (-3.24, by + rng.uniform(-0.004, 0.004), bz + rng.uniform(-0.003, 0.003)),
                 axis='X', r=0.012, h=0.010)
    for by in (-0.88, 0.88):
        box('ramp_rib_%d' % int(by*100), (-3.24, by, 1.28), (0.045, 0.065, 1.12), 'paint', 0.008)
    for bz in (0.86, 1.70):
        for by in (-0.62, 0.62):
            box('ramp_weld_%d_%d' % (int(by*100), int(bz*100)),
                (-3.24, by, bz), (0.032, 0.50, 0.028), 'paint', 0.004)
    for by in (-0.96, -0.52, 0.52, 0.96):
        box('ramp_latch_%d' % int(by*100), (-3.25, by, 1.86),
            (0.045, 0.085, 0.065), 'steel', 0.005)
        bolt('ramp_latch_bolt_%d' % int(by*100), (-3.28, by, 1.86),
             axis='X', r=0.009, h=0.008, mat='steel')
    box('ramp_lower_bar', (-3.24, 0.0, 0.70), (0.05, 2.08, 0.09), 'paint', 0.008)
    for a in np.linspace(0, 2*math.pi, 10, endpoint=False):
        cy = 0.80 * 0.405 * math.cos(a)
        cz = 1.28 + 0.80 * 0.505 * math.sin(a)
        bolt('ramp_door_bolt_%d' % int(a*100), (-3.29, cy, cz), axis='X', r=0.009, h=0.008)
    for side, sgn in (('L', 1), ('R', -1)):
        yb = sgn * 1.28
        box('rear_box_' + side, (-3.04, yb, 1.18), (0.38, 0.32, 0.72), 'paint', 0.018)
        box('rear_box_lid_' + side, (-3.04, yb, 1.56), (0.40, 0.34, 0.045), 'paint', 0.008)
        for bz in (0.92, 1.42):
            bolt('rear_box_bolt_%s_%d' % (side, int(bz*100)),
                 (-3.24, yb - sgn*0.11, bz), axis='X', r=0.010, h=0.008)
        handle('rear_box_handle_' + side, (-3.24, yb, 1.28), span=0.16, drop=0.04, axis='X', side=-1)
        box('tail_light_housing_' + side, (-3.09, yb, 1.72), (0.20, 0.26, 0.20), 'paint', 0.008)
        cyl('tail_light_' + side, (-3.20, yb - sgn*0.055, 1.72), 0.055, 0.025,
            axis='X', segs=14, mat='red', bevel=0.003)
        cyl('tail_light_amber_' + side, (-3.20, yb + sgn*0.055, 1.72), 0.045, 0.025,
            axis='X', segs=14, mat='amber', bevel=0.003)
        # rear towing eyes
        ring('rear_tow_eye_' + side, (-3.20, sgn*0.72, 0.70), 0.065, 0.038,
             0.03, axis='Y', segs=14, mat='steel', bevel=0.002)
    # rear upper deck plate and small stowage rails
    box('rear_deck', (-2.82, 0.0, 2.02), (0.66, 2.30, 0.06), 'paint', 0.010)
    for side, sgn in (('L', 1), ('R', -1)):
        box('rear_deck_rail_' + side, (-2.84, sgn*1.04, 2.08), (0.60, 0.045, 0.055), 'paint', 0.006)

# ================= RUNNING GEAR =================
def bezier2(p0, p1, p2, p3, steps):
    out = []
    for i in range(steps):
        t = i / steps; k = 1 - t
        out.append((k**3*p0[0] + 3*k*k*t*p1[0] + 3*k*t*t*p2[0] + t**3*p3[0],
                    k**3*p0[1] + 3*k*k*t*p1[1] + 3*k*t*t*p2[1] + t**3*p3[1]))
    return out

def track_path():
    """Smooth closed XZ loop: flat only under road wheels, smooth rise to sprocket/idler."""
    pts = []
    # bottom flat run from wheel 6 to wheel 1
    for i in range(46):
        x = -1.70 + (2.05 + 1.70) * i / 46
        pts.append((x, 0.006))
    # wrap smoothly up around front road wheel, then rise to front sprocket
    for i in range(1, 9):
        a = math.radians(-90 + 60*i/8)
        pts.append((2.05 + 0.325*math.cos(a), 0.33 + 0.325*math.sin(a)))
    p_end = pts[-1]
    pts += bezier2(p_end, (2.52, 0.23), (2.88, 0.30), (3.04, 0.45), 12)
    # arc around front sprocket (0 -> 95 deg)
    for i in range(10):
        a = math.radians(0 + 95*i/10)
        pts.append((SPROCKET[0] + 0.30*math.cos(a), SPROCKET[1] + 0.30*math.sin(a)))
    # upper run back to rear idler
    for i in range(42):
        x = SPROCKET[0] - 0.03 + (IDLER[0] - SPROCKET[0] + 0.06) * i / 42
        z = 0.74 - 0.015 * math.sin(math.pi*i/42)
        pts.append((x, z))
    # arc around rear idler (90 -> 180 deg)
    for i in range(10):
        a = math.radians(90 + 90*i/10)
        pts.append((IDLER[0] + 0.30*math.cos(a), IDLER[1] + 0.30*math.sin(a)))
    # smooth descent from idler to wheel 6, wrapping the rear wheel
    pts += bezier2((IDLER[0]-0.30, IDLER[1]), (-2.72, 0.13), (-2.24, 0.13),
                   (-1.70 - 0.325*math.cos(math.radians(30)),
                    0.33 - 0.325*math.sin(math.radians(30))), 14)
    for i in range(1, 9):
        a = math.radians(-150 + 60*i/8)
        pts.append((-1.70 + 0.325*math.cos(a), 0.33 + 0.325*math.sin(a)))
    return pts

def resample_closed(pts, step):
    n = len(pts)
    seg = []
    total = 0.0
    for i in range(n):
        a = Vector(pts[i]); b = Vector(pts[(i+1)%n])
        L = (b-a).length
        seg.append((total, L, a, b)); total += L
    out = []
    d = 0.0
    while d < total:
        for s, L, a, b in seg:
            if s <= d < s + L:
                out.append(tuple(a + (b-a)*((d-s)/L)))
                break
        d += step
    return out, total

def append_box_mesh(verts, faces, center, u, v, w, su, sv, sw):
    c = Vector(center); u = Vector(u); v = Vector(v); w = Vector(w)
    b = len(verts)
    for dw in (-0.5, 0.5):
        for dv in (-0.5, 0.5):
            for du in (-0.5, 0.5):
                verts.append(tuple(c + u*(du*su) + v*(dv*sv) + w*(dw*sw)))
    faces += [(b+0,b+2,b+3,b+1),(b+4,b+5,b+7,b+6),(b+0,b+1,b+5,b+4),
              (b+2,b+6,b+7,b+3),(b+0,b+4,b+6,b+2),(b+1,b+3,b+7,b+5)]

def build_wheels_and_tracks():
    for side, sgn in (('L', 1), ('R', -1)):
        yc = sgn * TRACK_Y
        # six double road wheels
        for i, wx in enumerate(WHEEL_X, 1):
            org = (wx, yc, WHEEL_Z)
            for half, dy in ((0, -0.132), (1, 0.132)):
                yy = yc + dy
                ring('wheel_%s%d_tire_%d' % (side,i,half), (wx, yy, WHEEL_Z),
                     0.305, 0.238, 0.172, 'Y', 28, 'rubber', 0.006, origin=org)
                cyl('wheel_%s%d_disc_%d' % (side,i,half), (wx, yy, WHEEL_Z),
                    0.242, 0.155, 'Y', 28, 'wheel', 0.005, origin=org)
                ring('wheel_%s%d_rim_%d' % (side,i,half),
                     (wx, yy + sgn*0.080, WHEEL_Z),
                     0.242, 0.194, 0.030, 'Y', 28, 'wheel', 0.005, origin=org)
            # outer dusty rim ring with small rim bolts
            ring('wheel_%s%d_outer_rim' % (side,i),
                 (wx, yc + sgn*0.236, WHEEL_Z),
                 0.250, 0.215, 0.018, 'Y', 28, 'wheel', 0.004, origin=org)
            for k in range(6):
                a = 2*math.pi*k/6 + rng.uniform(-0.02, 0.02)
                bolt('wheel_%s%d_rimbolt_%d' % (side,i,k),
                     (wx + 0.228*math.cos(a), yc + sgn*0.248,
                      WHEEL_Z + 0.228*math.sin(a)),
                     axis='Y', r=0.007, h=0.008, mat='steel')
            cyl('wheel_%s%d_hub' % (side,i), org, 0.088, 0.48, 'Y', 18,
                'wheel', 0.005, origin=org)
            ring('wheel_%s%d_hubflange' % (side,i),
                 (wx, yc + sgn*0.236, WHEEL_Z),
                 0.105, 0.072, 0.020, 'Y', 18, 'wheel', 0.004, origin=org)
            cyl('wheel_%s%d_hubcap' % (side,i), (wx, yc + sgn*0.245, WHEEL_Z),
                0.062, 0.028, 'Y', 16, 'paint', 0.006, origin=org)
            for k in range(8):
                a = 2*math.pi*k/8
                bolt('wheel_%s%d_lug_%d' % (side,i,k),
                     (wx + 0.050*math.cos(a), yc + sgn*0.258, WHEEL_Z + 0.050*math.sin(a)),
                     axis='Y', r=0.010, h=0.012, mat='steel')
            # object carrying the required name, origin on axle
            cyl('wheel_%s%d' % (side,i), org, 0.015, 0.10, 'Y', 8,
                'steel', 0.0, origin=org)
        # front drive sprocket with teeth
        org = (SPROCKET[0], yc, SPROCKET[1])
        cyl('sprocket_%s_hub' % side, org, 0.10, 0.44, 'Y', 18, 'paint', 0.004, origin=org)
        for half, dy in ((0, -0.132), (1, 0.132)):
            yy = yc + dy
            ring('sprocket_%s_rim_%d' % (side,half), (SPROCKET[0], yy, SPROCKET[1]),
                 0.255, 0.195, 0.07, 'Y', 24, 'steel', 0.004, origin=org)
            for k in range(11):
                a = 2*math.pi*k/11
                px = SPROCKET[0] + 0.278*math.cos(a)
                pz = SPROCKET[1] + 0.278*math.sin(a)
                obox('sprocket_%s_tooth_%d_%d' % (side,half,k), (px, yy, pz),
                     (math.cos(a),0,math.sin(a)), (0,1,0), (-math.sin(a),0,math.cos(a)),
                     0.060, 0.068, 0.042, 'steel', 0.003, obj_origin=org)
        cyl('sprocket_%s' % side, org, 0.015, 0.10, 'Y', 8, 'steel', 0.0, origin=org)
        # rear idler with lightening holes
        org = (IDLER[0], yc, IDLER[1])
        cyl('idler_%s_hub' % side, org, 0.10, 0.44, 'Y', 18, 'paint', 0.004, origin=org)
        for half, dy in ((0, -0.132), (1, 0.132)):
            yy = yc + dy
            ring('idler_%s_rim_%d' % (side,half), (IDLER[0], yy, IDLER[1]),
                 0.290, 0.235, 0.10, 'Y', 28, 'wheel', 0.005, origin=org)
            for k in range(6):
                a = 2*math.pi*k/6
                px = IDLER[0] + 0.17*math.cos(a); pz = IDLER[1] + 0.17*math.sin(a)
                cyl('idler_%s_spoke_%d_%d' % (side,half,k), (px, yy, pz),
                    0.032, 0.105, 'Y', 10, 'wheel', 0.003, origin=org)
        cyl('idler_%s' % side, org, 0.015, 0.10, 'Y', 8, 'steel', 0.0, origin=org)
        # track links (steel shoes + connectors + rubber ground pads)
        pts, length = resample_closed(track_path(), 0.145)
        tv, tf, pv, pf = [], [], [], []
        for j, p in enumerate(pts):
            prev = Vector(pts[(j-1) % len(pts)]); nxt = Vector(pts[(j+1) % len(pts)])
            t2 = (nxt - prev); t = Vector((t2.x, 0, t2.y)).normalized()
            n = Vector((t.z, 0, -t.x)).normalized()  # outward normal (down on ground run)
            y_axis = Vector((0, 1, 0))
            o = Vector((p[0], yc, p[1]))
            jitter = rng.uniform(-0.002, 0.002)
            v0 = len(tv); p0 = len(pv)
            # steel shoe
            append_box_mesh(tv, tf, o + n*(0.018+jitter), t, y_axis, n, 0.132, TRACK_W, 0.036)
            # rubber ground pad bolted to outer face
            append_box_mesh(pv, pf, o + n*(0.041+jitter), t, y_axis, n, 0.112, TRACK_W*0.86, 0.014)
            # two side end connectors / raised pins
            for ey in (-0.258, 0.258):
                append_box_mesh(tv, tf, o + y_axis*ey + n*0.022, t, y_axis, n,
                                0.090, 0.032, 0.048)
            # guide tooth on inner face
            append_box_mesh(tv, tf, o - n*0.026, t, y_axis, n, 0.060, 0.055, 0.055)
            minz = min(v[2] for v in tv[v0:] + pv[p0:])
            if minz < 0.002:
                lift = 0.002 - minz
                for k in range(v0, len(tv)):
                    x_, y_, z_ = tv[k]; tv[k] = (x_, y_, z_ + lift)
                for k in range(p0, len(pv)):
                    x_, y_, z_ = pv[k]; pv[k] = (x_, y_, z_ + lift)
        make_obj('track_' + side, tv, tf, 'steel', 0.003)
        make_obj('track_' + side + '_pads', pv, pf, 'rubber', 0.002)

# ================= TURRET =================
def build_turret():
    t_org = Vector(TURRET_ORIGIN)
    turret = prism_xz('turret',
                      [(0.86,2.18),(0.50,2.58),(-0.72,2.60),(-0.96,2.46),
                       (-0.96,2.12),(0.58,2.12)],
                      -0.84, 0.54, 'paint', 0.014, origin=t_org)
    # angled cheek plates left/right of turret front (raised off side wall, no coplanar faces)
    for side, sgn in (('L', 1), ('R', -1)):
        yp = 0.54 if sgn > 0 else -0.84
        y0, y1 = (yp, yp + 0.032) if sgn > 0 else (yp - 0.032, yp)
        prism_xz('turret_cheek_' + side,
                 [(0.86,2.18),(0.50,2.58),(-0.20,2.58),(0.14,2.18)],
                 y0, y1, 'paint', 0.008, origin=t_org, parent=turret)
        # steeper outer cheek facet angled toward the front
        obox('turret_cheek_facet_' + side, (0.70, yp + sgn*0.055, 2.38),
             (0.774, 0, -0.633), (0, sgn, 0), (0.633, 0, 0.774),
             0.30, 0.12, 0.065, 'paint', 0.008,
             parent=turret, obj_origin=t_org)
        # side bolt row
        for bx in np.linspace(-0.85, 0.35, 7):
            bolt('turret_bolt_%s_%d' % (side, int(bx*100)),
                 (bx, yp + sgn*0.040, 2.50), axis='Y', r=0.010, h=0.008,
                 parent=turret)
    # turret ring base
    cyl('turret_ring', (-0.16, -0.15, 2.08), 0.94, 0.09, 'Z', 32,
        'paint', 0.006, origin=t_org, parent=turret)
    # mantlet + heavy shrouded gun collar
    box('mantlet', (0.76, -0.18, 2.36), (0.26, 0.46, 0.34), 'paint',
        0.012, origin=t_org, parent=turret)
    box('gun_shroud', (1.00, -0.18, 2.36), (0.36, 0.18, 0.18), 'paint',
        0.010, origin=t_org, parent=turret)
    cyl('gun_collar', (0.94, -0.18, 2.36), 0.095, 0.18, 'X', 18,
        'paint', 0.005, origin=t_org, parent=turret)
    # 25 mm gun barrel, origin at trunnion
    gun = cyl('gun_barrel', (GUN_TRUNNION[0]+0.77, GUN_TRUNNION[1], GUN_TRUNNION[2]),
              0.034, 1.54, 'X', 16, 'steel', 0.003,
              origin=GUN_TRUNNION, parent=turret)
    # muzzle brake
    cyl('muzzle_brake', (GUN_TRUNNION[0]+1.58, GUN_TRUNNION[1], GUN_TRUNNION[2]),
        0.044, 0.18, 'X', 16, 'steel', 0.004, origin=GUN_TRUNNION, parent=gun)
    for k in range(4):
        a = k * math.pi / 2
        box('muzzle_port_%d' % k,
            (GUN_TRUNNION[0]+1.58, GUN_TRUNNION[1]+0.042*math.cos(a),
             GUN_TRUNNION[2]+0.042*math.sin(a)),
            (0.09, 0.014, 0.014), 'dark', 0.002, origin=GUN_TRUNNION, parent=gun)
    # smoke grenade launchers (2 banks of 4)
    for side, sgn, y0 in (('L', 1, 0.44), ('R', -1, -0.74)):
        for i in range(4):
            a = math.radians(22 + i*13)
            p0 = Vector((0.54, y0, 2.26 + i*0.055))
            d = Vector((math.cos(a)*0.65, sgn*0.42, math.sin(a))).normalized()
            mid = p0 + d * 0.10
            u = d.cross(Vector((0,0,1))).normalized()
            v = d.cross(u).normalized()
            obox('smoke_%s_%d' % (side, i), mid, u, v, d,
                 0.058, 0.058, 0.19, 'paint', 0.004,
                 parent=turret, obj_origin=p0)
            cyl('smoke_cap_%s_%d' % (side, i), p0 + d*0.20, 0.031, 0.012,
                'X', 10, 'dark', 0.002, origin=t_org, parent=turret)
    # TOW missile launcher folded against left (+Y) turret side
    box('launcher', (-0.46, 0.77, 2.50), (0.90, 0.42, 0.70), 'paint',
        0.022, origin=t_org, parent=turret)
    # rounded-front end cap (vertical D-profile, not a drum)
    prism_xz('launcher_front_round',
             [(-0.10,2.15),(0.02,2.16),(0.07,2.26),(0.07,2.74),(0.02,2.84),(-0.10,2.85)],
             0.56, 0.98, 'paint', 0.020, origin=t_org, parent=turret)
    box('launcher_seam_strip', (-0.10, 0.99, 2.50), (0.025, 0.016, 0.60),
        'paint', 0.004, origin=t_org, parent=turret)
    # broad recessed side panel with raised border and vertical ribs
    box('launcher_panel', (-0.47, 0.99, 2.50), (0.68, 0.022, 0.50),
        'paint', 0.014, origin=t_org, parent=turret)
    for k, lx in enumerate((-0.78, -0.55, -0.26)):
        box('launcher_rib_%d' % k, (lx, 1.01, 2.50), (0.022, 0.016, 0.54),
            'paint', 0.004, origin=t_org, parent=turret)
    for k, lx in enumerate((-0.78, -0.14)):
        box('launcher_latch_%d' % k, (lx, 1.02, 2.50), (0.048, 0.028, 0.14),
            'steel', 0.003, origin=t_org, parent=turret)
    for k, lx in enumerate((-0.70, -0.22)):
        box('launcher_hinge_%d' % k, (lx, 0.99, 2.18), (0.085, 0.055, 0.055),
            'paint', 0.005, origin=t_org, parent=turret)
    # ribbed rear end plate
    box('launcher_rear_plate', (-0.91, 0.77, 2.50), (0.035, 0.44, 0.64),
        'paint', 0.006, origin=t_org, parent=turret)
    for k in range(7):
        box('launcher_rear_rib_%d' % k, (-0.935, 0.77, 2.23 + k*0.09),
            (0.018, 0.40, 0.028), 'paint', 0.003, origin=t_org, parent=turret)
    # commander's CITV sight box (tall stepped, rear right of turret)
    cyl('citv_pedestal', (-0.30, -0.62, 2.60), 0.16, 0.10, 'Z', 20,
        'paint', 0.006, origin=t_org, parent=turret)
    box('citv_base', (-0.30, -0.62, 2.70), (0.32, 0.32, 0.22), 'paint',
        0.010, origin=t_org, parent=turret)
    box('citv_head', (-0.22, -0.62, 2.82), (0.38, 0.34, 0.20), 'paint',
        0.012, origin=t_org, parent=turret)
    box('citv_window_frame', (-0.020, -0.62, 2.82), (0.025, 0.24, 0.16),
        'paint', 0.005, origin=t_org, parent=turret)
    box('citv_window', (-0.005, -0.62, 2.82), (0.016, 0.19, 0.12), 'glass',
        0.003, origin=t_org, parent=turret)
    cyl('citv_side_optics', (-0.28, -0.80, 2.82), 0.072, 0.035, 'Y', 16,
        'dark', 0.003, origin=t_org, parent=turret)
    # tall curved protective hood over the CITV sight (YZ hoop)
    hood = []
    for k in range(15):
        a = math.pi * k / 14
        hood.append((-0.44 + 0.34*math.cos(a), 2.58 + 0.36*math.sin(a)))
    for k in range(14, -1, -1):
        a = math.pi * k / 14
        hood.append((-0.44 + 0.27*math.cos(a), 2.58 + 0.29*math.sin(a)))
    prism_yz('citv_arch_hood', hood, -0.52, -0.36, 'paint', 0.007,
             origin=t_org, parent=turret)
    # tall semicircular armoured shield around commander's closed hatch (YZ hoop)
    ax, ay = 0.32, -0.14
    hoops = []
    for k in range(17):
        a = math.pi * k / 16
        hoops.append((ay + 0.53*math.cos(a), 2.58 + 0.37*math.sin(a)))
    for k in range(16, -1, -1):
        a = math.pi * k / 16
        hoops.append((ay + 0.42*math.cos(a), 2.58 + 0.27*math.sin(a)))
    prism_yz('cupola_arch', hoops, ax - 0.085, ax + 0.085, 'paint', 0.008,
             origin=t_org, parent=turret)
    for k in range(11):
        a = math.radians(10 + k * 16.0)
        bolt('cupola_arch_bolt_%d' % k,
             (ax + 0.092, ay + 0.475*math.cos(a), 2.58 + 0.32*math.sin(a)),
             axis='X', r=0.011, h=0.008, parent=turret)
    for tag, ly in (('L', ay + 0.48), ('R', ay - 0.48)):
        box('cupola_arch_leg_' + tag, (ax, ly, 2.52), (0.18, 0.11, 0.16),
            'paint', 0.006, origin=t_org, parent=turret)
    # lean the shield slightly forward, as in the photo
    for o in OBJECTS:
        if o.name == 'cupola_arch':
            for v in o.data.vertices:
                v.co.x += (v.co.z - 0.54) * 0.16
        elif o.name.startswith('cupola_arch_bolt_'):
            for v in o.data.vertices:
                v.co.x += (v.co.z - 2.58) * 0.16
    # closed hatches: gunner front-left, commander rear-right
    cx, cy = -0.02, -0.42
    cyl('cupola_armor_ring', (cx, cy, 2.63), 0.38, 0.06, 'Z', 26,
        'paint', 0.008, origin=t_org, parent=turret)
    cyl('gunner_hatch_ring', (0.18, 0.12, 2.60), 0.30, 0.05, 'Z', 24,
        'paint', 0.005, origin=t_org, parent=turret)
    cyl('gunner_hatch', (0.18, 0.12, 2.64), 0.28, 0.045, 'Z', 24,
        'paint', 0.010, origin=t_org, parent=turret)
    handle('gunner_hatch_handle', (0.18, 0.12, 2.67), span=0.16, drop=0.025,
           axis='X', side=1, parent=turret)
    cyl('commander_cupola', (cx, cy, 2.62), 0.33, 0.09, 'Z', 26,
        'paint', 0.008, origin=t_org, parent=turret)
    cyl('commander_hatch', (cx, cy, 2.68), 0.30, 0.05, 'Z', 26,
        'paint', 0.012, origin=t_org, parent=turret)
    for i in range(5):
        a = math.radians(-20 + i*28)
        box('cupola_periscope_%d' % i,
            (cx + 0.30*math.cos(a), cy + 0.30*math.sin(a), 2.64),
            (0.05, 0.09, 0.07), 'glass', 0.003, origin=t_org, parent=turret)
    # turret rear stowage basket
    box('turret_stowage_floor', (-1.06, -0.15, 2.22), (0.26, 1.24, 0.04),
        'paint', 0.004, origin=t_org, parent=turret)
    for i in range(4):
        box('stowage_rail_%d' % i, (-1.18, -0.15, 2.28 + i*0.10),
            (0.025, 1.24, 0.022), 'paint', 0.003, origin=t_org, parent=turret)
    for sy in (-0.76, 0.46):
        box('stowage_post_%.2f' % sy, (-1.18, sy, 2.42),
            (0.03, 0.03, 0.42), 'paint', 0.003, origin=t_org, parent=turret)
    # antenna at turret rear right
    tube('antenna', [(-0.62, -0.72, 2.62), (-0.64, -0.72, 3.40),
                     (-0.66, -0.72, 4.25), (-0.67, -0.72, 4.65)],
         0.008, 6, 'dark', parent=turret)
    cyl('antenna_base', (-0.62, -0.72, 2.64), 0.045, 0.07, 'Z', 12,
        'paint', 0.004, origin=t_org, parent=turret)
    # turret vision blocks and small handles
    for i, vx in enumerate((0.42, 0.24)):
        box('turret_vision_%d' % i, (vx, 0.55, 2.48), (0.12, 0.02, 0.07),
            'glass', 0.003, origin=t_org, parent=turret)
    handle('turret_handle_L', (-0.30, 0.55, 2.36), span=0.18, drop=0.035,
           axis='Y', side=1, parent=turret)
    return turret

# ================= FINALIZE =================
def merge_group(final_name, objs, origin=None):
    if not objs:
        return None
    bpy.context.view_layer.update()
    verts, faces, mats, midx = [], [], [], []
    for o in objs:
        mw = o.matrix_world
        base = len(verts)
        verts.extend([tuple(mw @ v.co) for v in o.data.vertices])
        for p in o.data.polygons:
            faces.append(tuple(base + i for i in p.vertices))
            m = o.data.materials[p.material_index] if o.data.materials else None
            if m not in mats:
                mats.append(m)
            midx.append(mats.index(m))
    children = [o for o in OBJECTS if o.parent is not None and o.parent.name == final_name and o not in objs]
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    OBJECTS[:] = [o for o in OBJECTS if o not in objs]
    me = bpy.data.meshes.new(final_name)
    me.from_pydata(verts, [], faces)
    me.update()
    for m in mats:
        me.materials.append(m)
    for p, idx in zip(me.polygons, midx):
        p.material_index = idx
        p.use_smooth = True
    obj = bpy.data.objects.new(final_name, me)
    scene.collection.objects.link(obj)
    if origin is not None:
        org = Vector(origin)
        for v in me.vertices:
            v.co -= org
        obj.location = org
    OBJECTS.append(obj)
    bpy.context.view_layer.update()
    for ch in children:
        mw = ch.matrix_world.copy()
        ch.parent = obj
        ch.matrix_parent_inverse = obj.matrix_world.inverted()
        ch.matrix_world = mw
    return obj

def apply_vertex_ao(strength=0.32, cell=0.10):
    """Per-vertex ambient occlusion from a coarse occupancy grid, stored as vertex colour."""
    bpy.context.view_layer.update()
    all_pts, all_nrm, slices, occ_pts = [], [], [], []
    for o in OBJECTS:
        if o.type != 'MESH':
            continue
        mw = o.matrix_world
        n = len(o.data.vertices)
        M = np.array(mw, dtype=np.float32)
        co = np.empty((n, 3), dtype=np.float32)
        o.data.vertices.foreach_get('co', co.ravel())
        pts = co @ M[:3, :3].T + M[:3, 3]
        vn = np.empty((n, 3), dtype=np.float32)
        o.data.vertices.foreach_get('normal', vn.ravel())
        nrm = vn @ M[:3, :3].T
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-6)
        slices.append((o, len(all_pts), len(all_pts) + n))
        all_pts.append(pts); all_nrm.append(nrm)
        occ_pts.append(pts)
        # polygon centres give occupancy inside large flat faces
        if len(o.data.polygons) > 0:
            c = np.empty((len(o.data.polygons), 3), dtype=np.float32)
            o.data.polygons.foreach_get('center', c.ravel())
            occ_pts.append(c @ M[:3, :3].T + M[:3, 3])
    P = np.concatenate(all_pts); N = np.concatenate(all_nrm)
    Q = np.concatenate(occ_pts)
    lo = np.minimum(P.min(0), Q.min(0)) - 0.5
    gi = np.floor((Q - lo) / cell).astype(np.int32)
    keys = gi[:, 0].astype(np.int64) * 1000000 + gi[:, 1].astype(np.int64) * 1000 + gi[:, 2].astype(np.int64)
    occ = np.unique(keys)
    up = np.array([0, 0, 1], dtype=np.float32)
    t1 = np.cross(N, up)
    bad = np.linalg.norm(t1, axis=1) < 0.1
    t1[bad] = np.cross(N[bad], np.array([1, 0, 0], dtype=np.float32))
    t1 /= np.maximum(np.linalg.norm(t1, axis=1, keepdims=True), 1e-6)
    t2 = np.cross(N, t1)
    hit_count = np.zeros(len(P), dtype=np.float32)
    ndirs = 0
    for elev in (0.30, 0.72):
        for k in range(4):
            a = k * math.pi / 2 + elev * 0.7
            d = math.cos(elev) * N + math.sin(elev) * (math.cos(a) * t1 + math.sin(a) * t2)
            d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
            any_hit = np.zeros(len(P), dtype=bool)
            for dist in (0.09, 0.18, 0.32):
                qg = np.floor((P + d * dist - lo) / cell).astype(np.int32)
                qk = qg[:, 0].astype(np.int64) * 1000000 + qg[:, 1].astype(np.int64) * 1000 + qg[:, 2].astype(np.int64)
                any_hit |= np.isin(qk, occ)
            hit_count += any_hit
            ndirs += 1
    ao = np.clip(1.0 - strength * hit_count / ndirs, 0.55, 1.0)
    for o, a, b in slices:
        v_idx = np.empty(len(o.data.loops), dtype=np.int32)
        o.data.loops.foreach_get('vertex_index', v_idx)
        v_ao = ao[a + v_idx]
        col = np.empty((len(o.data.loops), 4), dtype=np.float32)
        col[:, 0] = v_ao; col[:, 1] = v_ao; col[:, 2] = v_ao; col[:, 3] = 1.0
        attr = o.data.color_attributes.new(name='Color', type='BYTE_COLOR', domain='CORNER')
        attr.data.foreach_set('color', col.ravel())
        o.data.color_attributes.active_color = attr
        o.data.color_attributes.active_color_index = 0

def finalize():
    bpy.context.view_layer.update()
    # apply modifiers before merging so bevels stay intact
    for obj in OBJECTS:
        bpy.context.view_layer.objects.active = obj
        for mod in list(obj.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception:
                pass
    bpy.context.view_layer.update()
    for side, sgn in (('L', 1), ('R', -1)):
        for i, wx in enumerate(WHEEL_X, 1):
            nm = 'wheel_%s%d' % (side, i)
            objs = [o for o in OBJECTS if o.name == nm or o.name.startswith(nm + '_')]
            merge_group(nm, objs, (wx, sgn*TRACK_Y, WHEEL_Z))
        for nm, org in (('sprocket_'+side, (SPROCKET[0], sgn*TRACK_Y, SPROCKET[1])),
                        ('idler_'+side, (IDLER[0], sgn*TRACK_Y, IDLER[1]))):
            objs = [o for o in OBJECTS if o.name == nm or o.name.startswith(nm + '_')]
            merge_group(nm, objs, org)
        objs = [o for o in OBJECTS if o.name == 'track_' + side or
                o.name == 'track_' + side + '_pads']
        merge_group('track_' + side, objs)
        objs = [o for o in OBJECTS if o.name.startswith('skirt_%s_' % side)]
        merge_group('skirt_' + side, objs)
        objs = [o for o in OBJECTS
                if o.name == 'headlight_' + side or
                (o.name.startswith('hl_') and o.name.endswith('_' + side))]
        merge_group('headlight_' + side, objs)
        objs = [o for o in OBJECTS
                if o.name == 'rear_box_' + side or o.name.startswith('rear_box_' + side + '_') or
                o.name.startswith('tail_light_housing_' + side) or
                o.name.startswith('tail_light_' + side)]
        merge_group('rear_box_' + side, objs)
    for final, pref, org in (('driver_hatch', 'driver_periscope_', None),
                             ('turret', 'citv_window', TURRET_ORIGIN),
                             ('ramp_door', 'ramp_door_seal', None),
                             ('hull', 'front_slot_', None)):
        objs = [o for o in OBJECTS if o.name == final or o.name.startswith(pref)]
        merge_group(final, objs, org)
    bpy.context.view_layer.update()
    for obj in OBJECTS:
        if (obj.name.startswith('era_') or obj.name.startswith('glacis_')):
            assign_side_uv(obj)
        else:
            assign_world_uv(obj)
    apply_vertex_ao()
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.join(os.getcwd(), 'vehicle.glb'),
                              export_format='GLB', use_selection=False,
                              export_apply=True, export_materials='EXPORT',
                              export_vertex_color='ACTIVE',
                              export_yup=True)
    tris = sum(len(o.data.polygons)*2 for o in OBJECTS if o.type == 'MESH')
    print('BUILD DONE objects=%d triangles~%d' % (len(OBJECTS), tris))

build_hull()
build_wheels_and_tracks()
build_turret()
finalize()

```