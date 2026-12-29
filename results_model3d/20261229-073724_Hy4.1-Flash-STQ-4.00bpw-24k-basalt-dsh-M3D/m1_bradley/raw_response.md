```python
"""M2A2 Bradley IFV - procedural game asset for Blender 5.3."""
import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, Euler

random.seed(20240517)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ---------------------------------------------------------------------------
# Materials (plain Principled BSDF values survive glTF export)
# ---------------------------------------------------------------------------
def make_mat(name, color, metallic=0.0, roughness=0.75, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1.0)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = roughness
    p.inputs["Alpha"].default_value = alpha
    return m

M = {
    'paint':      make_mat('Olive_Drab_Paint', (0.56, 0.53, 0.34), 0.03, 0.82),
    'paint_lt':   make_mat('Worn_Edge_Paint',  (0.64, 0.60, 0.40), 0.03, 0.78),
    'paint_dk':   make_mat('Shadow_Olive',     (0.42, 0.40, 0.26), 0.03, 0.85),
    'dust':       make_mat('Dried_Dust',       (0.68, 0.60, 0.43), 0.0, 0.94),
    'mud':        make_mat('Dried_Mud',        (0.48, 0.38, 0.25), 0.0, 0.96),
    'rubber':     make_mat('Track_Rubber',     (0.22, 0.20, 0.16), 0.0, 0.93),
    'steel':      make_mat('Bare_Steel',       (0.38, 0.36, 0.32), 0.72, 0.46),
    'dark_metal': make_mat('Dark_Steel',       (0.13, 0.13, 0.12), 0.55, 0.58),
    'glass':      make_mat('Sight_Glass',      (0.045, 0.075, 0.070), 0.10, 0.08),
    'orange':     make_mat('Orange_Lens',      (0.85, 0.24, 0.015), 0.0, 0.16),
    'red':        make_mat('Red_Lens',         (0.48, 0.025, 0.012), 0.0, 0.18),
    'clear':      make_mat('Clear_Lens',       (0.70, 0.72, 0.64), 0.0, 0.12),
}

# ---------------------------------------------------------------------------
# Geometry helpers: all dimensions in metres, world coords by default
# ---------------------------------------------------------------------------
def _finish(name, bm, mat_key='paint', origin=(0, 0, 0), parent=None):
    origin = Vector(origin)
    bmesh.ops.translate(bm, verts=bm.verts, vec=-origin)
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M[mat_key] if isinstance(mat_key, str) else mat_key)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = origin
    if parent is not None:
        ob.parent = parent
        ob.location -= world_origin(parent)
    return ob

def world_origin(ob):
    """Sum of location offsets up the parent chain (no parent rotations used)."""
    p = Vector((0, 0, 0))
    while ob is not None:
        p += ob.location
        ob = ob.parent
    return p

def box(name, size, center, mat='paint', bevel=0.0, origin=None, parent=None,
        rot=None):
    bm = bmesh.new()
    sx, sy, sz = size
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2,
                        affect='EDGES', clamp_overlap=True)
    if rot is not None:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                         matrix=Euler(rot, 'XYZ').to_matrix())
    for v in bm.verts:
        v.co += Vector(center)
    return _finish(name, bm, mat, origin if origin is not None else center,
                   parent)

def cyl(name, radius, depth, center, mat='paint', axis='Y', seg=24,
        bevel=0.0, origin=None, parent=None, radius2=None):
    bm = bmesh.new()
    r2 = radius if radius2 is None else radius2
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=radius, radius2=r2, depth=depth)
    if axis == 'Y':
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                         matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    elif axis == 'X':
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                         matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2,
                        affect='EDGES', clamp_overlap=True)
    for v in bm.verts:
        v.co += Vector(center)
    return _finish(name, bm, mat, origin if origin is not None else center,
                   parent)

def extrude_xz(name, profile, y0, y1, mat='paint', bevel=0.0,
               origin=None, parent=None):
    """Extrude a closed XZ polygon along Y from y0 to y1."""
    bm = bmesh.new()
    n = len(profile)
    vs = [bm.verts.new((x, y0, z)) for x, z in profile]
    vs2 = [bm.verts.new((x, y1, z)) for x, z in profile]
    bm.faces.new(vs)
    bm.faces.new(list(reversed(vs2)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([vs[i], vs[j], vs2[j], vs2[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2,
                        affect='EDGES', clamp_overlap=True)
    if origin is None:
        origin = (sum(p[0] for p in profile) / n, (y0 + y1) / 2,
                  sum(p[1] for p in profile) / n)
    return _finish(name, bm, mat, origin, parent)

def extrude_xy(name, profile, z0, z1, mat='paint', bevel=0.0,
               origin=None, parent=None):
    bm = bmesh.new()
    n = len(profile)
    vs = [bm.verts.new((x, y, z0)) for x, y in profile]
    vs2 = [bm.verts.new((x, y, z1)) for x, y in profile]
    bm.faces.new(list(reversed(vs)))
    bm.faces.new(vs2)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([vs[i], vs[j], vs2[j], vs2[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2,
                        affect='EDGES', clamp_overlap=True)
    if origin is None:
        origin = (sum(p[0] for p in profile) / n,
                  sum(p[1] for p in profile) / n, (z0 + z1) / 2)
    return _finish(name, bm, mat, origin, parent)

def merge(name, objs, origin=None, parent=None):
    """Combine mesh objects into one named mesh object with shared materials."""
    bm = bmesh.new()
    mats = []
    for ob in objs:
        me = ob.data
        idx = []
        for m in me.materials:
            if m not in mats:
                mats.append(m)
            idx.append(mats.index(m))
        # transform mesh into world coordinates
        wm = (Matrix.Translation(ob.location)
              @ ob.rotation_euler.to_matrix().to_4x4()
              @ Matrix.Diagonal((*ob.scale, 1.0)))
        tmp = bmesh.new()
        tmp.from_mesh(me)
        bmesh.ops.transform(tmp, matrix=wm, verts=tmp.verts)
        for f in tmp.faces:
            f.material_index = idx[f.material_index]
        # copy into bm
        vmap = {}
        for v in tmp.verts:
            vmap[v] = bm.verts.new(v.co)
        for f in tmp.faces:
            nf = bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = f.material_index
            nf.smooth = f.smooth
        tmp.free()
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me)
    if origin is None:
        origin = (0, 0, 0)
    out = _finish(name, bm, mats[0] if mats else 'paint', origin, parent)
    for m in mats[1:]:
        out.data.materials.append(m)
    return out

def mirror_y(ob, new_name=None, parent=None):
    """Mirror an object across Y=0 with outward normals."""
    new_name = new_name or (ob.name.rstrip('LR') + ('R' if ob.location.y > 0 else 'L'))
    me = ob.data.copy()
    me.name = new_name
    bm = bmesh.new()
    bm.from_mesh(me)
    for v in bm.verts:
        v.co.y = -v.co.y
    for f in bm.faces:
        f.normal_flip()
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob2 = bpy.data.objects.new(new_name, me)
    bpy.context.collection.objects.link(ob2)
    p = ob.parent
    loc = ob.location.copy()
    loc.y = -loc.y
    if parent is not None:
        p = parent
        loc -= world_origin(p)
    ob2.parent = p
    ob2.location = loc
    ob2.rotation_euler = ob.rotation_euler.copy()
    return ob2

def add_parts(objs, parent):
    """Parent world-placed detail objects to a parent keeping world position."""
    wo = world_origin(parent)
    for ob in objs:
        ob.parent = parent
        ob.location -= wo

# ---------------------------------------------------------------------------
# Key layout dimensions
# ---------------------------------------------------------------------------
TURRET_ORIGIN = Vector((-0.05, -0.12, 2.05))
WHEEL_X = [1.74, 1.05, 0.36, -0.33, -1.02, -1.71]
WHEEL_R = 0.305
WHEEL_Z = 0.365
SPROCKET_X, SPROCKET_Z = 2.43, 0.55
IDLER_X, IDLER_Z = -2.40, 0.55
TRACK_Y = 1.365
TRACK_W = 0.53
HULL_Y = 1.15
SKIRT_Y = 1.765

# ---------------------------------------------------------------------------
# Small detail helpers
# ---------------------------------------------------------------------------
def bolt(pos, normal=(0, 1, 0), r=0.014, h=0.012, mat='steel', parent=None):
    n = Vector(normal).normalized()
    q = Vector((0, 0, 1)).rotation_difference(n)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6,
                          radius1=r, radius2=r * 0.92, depth=h)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                     matrix=q.to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(pos))
    ob = _finish('bolt', bm, mat, pos, parent)
    return ob

def u_handle(pos, width=0.24, height=0.11, axis='X', mat='steel',
             parent=None, sign=1, out=0.045):
    """Rounded U-shaped grab handle standing proud of an armour panel."""
    r = 0.016
    if axis == 'X':
        px, py, pz = pos
        yo = py + sign * out
        parts = [
            cyl('leg', r, height, (px - width / 2, yo, pz), mat,
                axis='Z', seg=8),
            cyl('leg', r, height, (px + width / 2, yo, pz), mat,
                axis='Z', seg=8),
            cyl('bar', r, width + 2 * r, (px, yo, pz + height / 2), mat,
                axis='X', seg=8),
            cyl('post', r * 0.9, out,
                (px - width / 2, py + sign * out / 2, pz - height / 2),
                mat, axis='Y', seg=8),
            cyl('post', r * 0.9, out,
                (px + width / 2, py + sign * out / 2, pz - height / 2),
                mat, axis='Y', seg=8),
            cyl('foot', 0.028, 0.012,
                (px - width / 2, py + sign * 0.006, pz - height / 2),
                'paint_dk', axis='Y', seg=8),
            cyl('foot', 0.028, 0.012,
                (px + width / 2, py + sign * 0.006, pz - height / 2),
                'paint_dk', axis='Y', seg=8),
        ]
    else:
        r = 0.013
        parts = [
            box('h1', (r, width, r), (pos[0] - out, pos[1] - width / 2,
                                     pos[2]), mat),
            box('h2', (r, r, height), (pos[0] - out, pos[1] - width / 2,
                                      pos[2] + height / 2), mat),
            box('h3', (r, r, height), (pos[0] - out, pos[1] + width / 2,
                                      pos[2] + height / 2), mat),
            box('h4', (r, width + r, r),
                (pos[0] - out, pos[1], pos[2] + height), mat),
        ]
    return merge('handle', parts, origin=pos, parent=parent)

def torus(name, R, r, center, axis='Y', mat='steel', seg_u=16, seg_v=8,
          parent=None):
    bm = bmesh.new()
    grid = []
    for i in range(seg_u):
        u = 2 * math.pi * i / seg_u
        row = []
        for j in range(seg_v):
            v = 2 * math.pi * j / seg_v
            x = (R + r * math.cos(v)) * math.cos(u)
            y = (R + r * math.cos(v)) * math.sin(u)
            z = r * math.sin(v)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(seg_u):
        for j in range(seg_v):
            bm.faces.new([grid[i][j], grid[(i + 1) % seg_u][j],
                          grid[(i + 1) % seg_u][(j + 1) % seg_v],
                          grid[i][(j + 1) % seg_v]])
    if axis == 'Y':
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                         matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    elif axis == 'X':
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                         matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(center))
    return _finish(name, bm, mat, center, parent)

# ---------------------------------------------------------------------------
# Hull: lower tub, rounded bow, sloped glacis, deck and fenders
# ---------------------------------------------------------------------------
GLACIS_A = math.atan2(2.05 - 1.38, 3.16 - 1.92)  # ~28.5 deg
GN = Vector((math.sin(GLACIS_A), 0, math.cos(GLACIS_A)))

hull_parts = []
# main lower tub with belly and sloped front/rear
hull_parts.append(extrude_xz('tub', [
    (-3.05, 0.45), (2.55, 0.45), (3.10, 0.66), (3.22, 1.10),
    (2.85, 1.32), (-3.05, 1.32)], -1.10, 1.10, bevel=0.02))
# upper hull with the long sloping glacis
hull_parts.append(extrude_xz('upper', [
    (3.22, 1.10), (3.16, 1.38), (1.92, 2.05), (-2.98, 2.05),
    (-3.10, 1.55), (-3.05, 1.20)], -HULL_Y, HULL_Y, bevel=0.02))
# rounded bow / lower nose protruding forward
hull_parts.append(extrude_xz('nose', [
    (2.60, 0.46), (2.98, 0.54), (3.08, 0.78), (3.12, 1.04),
    (3.11, 1.28), (3.04, 1.40), (2.80, 1.33), (2.60, 1.15)],
    -1.06, 1.06, bevel=0.035))

def fender(sign):
    """Rounded mudguard arching over the front of each track."""
    p = extrude_xz('fender', [
        (2.08, 1.08), (2.35, 1.34), (2.72, 1.47), (3.04, 1.46),
        (3.16, 1.34), (3.22, 1.15), (3.12, 1.02), (2.75, 1.01),
        (2.08, 1.01)], 1.07 * sign, 1.80 * sign, bevel=0.045)
    return p

for s in (1, -1):
    hull_parts.append(fender(s))
    # horizontal roof shoulder closing the gap above the track
    hull_parts.append(box('roof_shoulder', (4.50, 0.66, 0.055),
                          (-0.75, 1.45 * s, 2.035), 'paint', bevel=0.01))
    # upper vertical side armour (solid shoulder, spaced outer panel)
    hull_parts.append(extrude_xz('side_armour', [
        (2.24, 1.42), (1.50, 2.055), (-3.08, 2.055), (-3.08, 1.42)],
        1.09 * s, 1.80 * s, bevel=0.012))
    # solid angled front shoulder joining glacis to upper side armour
    hull_parts.append(extrude_xz('corner_splice', [
        (2.24, 1.42), (1.50, 2.055), (1.24, 2.055), (1.24, 1.42)],
        1.08 * s, 1.79 * s, bevel=0.010))

hull = merge('hull', hull_parts, origin=(0, 0, 1.25))

# Two bolted glacis armour blocks with rectangular tiles (ERA pattern)
glacis_tiles = []
GLACIS_MID = Vector((2.54, 0, 1.715)) + GN * 0.035
for s in (1, -1):
    cy = 0.60 * s
    slab = box('glacis_block', (1.40, 1.04, 0.035),
               GLACIS_MID + Vector((0, cy, 0)), 'paint', bevel=0.012,
               rot=(0, GLACIS_A, 0))
    glacis_tiles.append(slab)
    # 5 columns along the slope x 4 rows across the block
    for iu in range(5):
        u = (iu - 2) * 0.265
        for iv in range(4):
            v = (iv - 1.5) * 0.235
            c = (GLACIS_MID + Vector((0, cy + v, 0))
                 + Vector((math.cos(GLACIS_A), 0, -math.sin(GLACIS_A))) * u
                 + GN * 0.030)
            tile = box('era_tile', (0.258, 0.228, 0.010), c, 'paint',
                       bevel=0.003, rot=(0, GLACIS_A, 0))
            glacis_tiles.append(tile)
            for du in (-0.085, 0.085):
                for dv in (-0.072, 0.072):
                    bp = (c + Vector((math.cos(GLACIS_A), 0,
                                      -math.sin(GLACIS_A))) * du
                          + Vector((0, dv, 0)) + GN * 0.012)
                    bolt(bp, GN, r=0.009, h=0.006, mat='paint_dk',
                         parent=hull)
add_parts(glacis_tiles, hull)

# Engine deck grilles on the right (-Y), driver's hatch on the left (+Y)
deck_parts = []
for i in range(3):
    x = 1.75 - i * 0.52
    deck_parts.append(box('grille_frame', (0.46, 0.86, 0.035),
                          (x, -0.56, 2.065), 'paint_dk', bevel=0.006))
    for j in range(7):
        deck_parts.append(box('grille_slat', (0.032, 0.78, 0.018),
                              (x - 0.18 + j * 0.06, -0.56, 2.088),
                              'dark_metal'))
add_parts(deck_parts, hull)

# Driver's hatch at front left
driver_hatch = box('driver_hatch', (0.78, 0.70, 0.10),
                   (1.52, 0.68, 2.10), 'paint', bevel=0.018,
                   origin=(1.52, 0.68, 2.05))
dh_parts = [
    box('hatch_rim', (0.86, 0.78, 0.06), (1.52, 0.68, 2.06),
        'paint_dk', bevel=0.01),
    box('hatch_lid', (0.72, 0.62, 0.06), (1.54, 0.68, 2.17),
        'paint', bevel=0.015),
    box('periscope_housing', (0.16, 0.62, 0.10), (1.89, 0.68, 2.10),
        'paint_dk', bevel=0.008),
]
for k in range(3):
    dh_parts.append(box('periscope', (0.02, 0.15, 0.06),
                        (1.98, 0.44 + k * 0.24, 2.11), 'glass'))
add_parts(dh_parts, driver_hatch)
for p in ((1.20, 0.34), (1.20, 1.02), (1.84, 0.34), (1.84, 1.02)):
    bolt((p[0], p[1], 2.205), (0, 0, 1), r=0.012, parent=driver_hatch)

# ---------------------------------------------------------------------------
# Side skirts, upper armour bolts, rear ramp, towing gear, headlights
# ---------------------------------------------------------------------------
def side_details(s):
    """Upper armour panel bolts, seams and lower skirt handles for one side."""
    y = 1.808 * s
    for i in range(18):
        x = -2.90 + i * 0.25
        for z in (1.50, 1.98):
            bolt((x, y, z), (0, s, 0), r=0.011, h=0.010,
                 mat='dark_metal', parent=hull)
    for x in (-2.55, -1.45, -0.35, 0.75):
        box('panel_seam', (0.018, 0.012, 0.60), (x, y, 1.74),
            'paint_dk', parent=hull)
    # lower skirt panels and their U handles
    for i, wx in enumerate(WHEEL_X):
        u_handle((wx, 1.805 * s, 1.00), width=0.24, height=0.095,
                 mat='paint_lt', sign=s, out=0.032,
                 parent=skirt_L if s > 0 else skirt_R)
        for dx in (-0.28, 0.28):
            bolt((wx + dx, 1.808 * s, 1.35), (0, s, 0), r=0.011,
                 parent=skirt_L if s > 0 else skirt_R)
    for x in (-2.10, -0.69, 0.72):
        box('skirt_seam', (0.020, 0.014, 0.68), (x, 1.808 * s, 1.07),
            'paint_dk', parent=skirt_L if s > 0 else skirt_R)
        for z in (1.36, 0.84):
            bolt((x, 1.812 * s, z), (0, s, 0), r=0.012,
                 parent=skirt_L if s > 0 else skirt_R)
    # horizontal bottom stiffener and top hinge brackets
    box('skirt_rail', (4.95, 0.035, 0.055), (-0.46, 1.815 * s, 0.76),
        'paint_dk', parent=skirt_L if s > 0 else skirt_R)
    for x in (-2.70, -1.72, -0.72, 0.28, 1.28):
        box('skirt_hinge', (0.10, 0.07, 0.06), (x, 1.79 * s, 1.42),
            'dark_metal', parent=skirt_L if s > 0 else skirt_R)
    # angled front mud flap closing the gap between skirt and fender
    box('mud_flap', (0.15, 0.09, 0.40), (2.12, 1.76 * s, 0.98),
        'paint', rot=(0, -0.20, 0), parent=skirt_L if s > 0 else skirt_R)

skirt_L = extrude_xz('skirt_L', [
    (2.08, 0.74), (2.25, 1.42), (-3.02, 1.42), (-3.02, 0.74)],
    1.715, 1.805, bevel=0.008, origin=(-0.38, 1.76, 1.08))
skirt_R = mirror_y(skirt_L, 'skirt_R')
side_details(1)
side_details(-1)

# Rear troop ramp with inset door, hinges and reinforcement ribs
ramp_parts = [
    box('ramp_plate', (0.13, 1.96, 1.42), (-3.21, 0, 1.23),
        'paint', bevel=0.018),
    box('door_recess', (0.02, 0.86, 1.12), (-3.275, 0, 1.21),
        'dark_metal'),
    box('ramp_door', (0.045, 0.78, 1.04), (-3.275, 0, 1.21),
        'paint_lt', bevel=0.012),
    box('ramp_lintel', (0.16, 2.02, 0.12), (-3.21, 0, 1.96),
        'paint_dk', bevel=0.01),
]
for y in (-0.86, 0.86):
    ramp_parts.append(box('ramp_rib', (0.05, 0.10, 1.36),
                          (-3.235, y, 1.22), 'paint_lt', bevel=0.006))
for z in (0.85, 1.55):
    ramp_parts.append(cyl('door_hinge', 0.028, 0.16,
                          (-3.25, -0.42, z), 'dark_metal', axis='Z', seg=10))
    ramp_parts.append(box('door_strap', (0.03, 0.20, 0.07),
                          (-3.27, -0.35, z), 'steel'))
ramp_parts.append(u_handle((-3.28, 0.28, 1.20), width=0.20, height=0.09,
                           axis='Z', mat='steel'))
ramp = merge('ramp', ramp_parts, origin=(-3.21, 0, 0.55))
for y in (-0.82, 0.82):
    for z in (0.62, 1.82):
        bolt((-3.25, y, z), (-1, 0, 0), r=0.014, parent=ramp)

# Rear stowage boxes and tail lights on the hull corners
rear_parts = []
for s in (1, -1):
    rear_parts.append(box('rear_box', (0.42, 0.62, 0.52),
                          (-2.78, 1.42 * s, 1.75), 'paint', bevel=0.012))
    rear_parts.append(box('rear_box_lid', (0.44, 0.64, 0.04),
                          (-2.78, 1.42 * s, 2.02), 'paint_dk', bevel=0.006))
    rear_parts.append(box('tail_light', (0.05, 0.14, 0.10),
                          (-3.11, 1.36 * s, 0.86), 'red', bevel=0.005))
    rear_parts.append(box('tail_guard', (0.03, 0.18, 0.15),
                          (-3.07, 1.36 * s, 0.86), 'dark_metal'))
    rear_parts.append(torus('tie_down', 0.055, 0.012,
                            (-2.92, 1.05 * s, 2.10), axis='X',
                            mat='steel', seg_u=10, seg_v=6))
    for k in range(3):
        bolt((-2.56, (1.18 + k * 0.22) * s, 2.02), (0, 0, 1),
             r=0.010, parent=hull)
# rear access ladder on the ramp
for y in (-0.66, -0.50):
    rear_parts.append(box('ladder_rail', (0.04, 0.03, 0.95),
                          (-3.28, y, 1.22), 'dark_metal'))
for z in (0.86, 1.08, 1.30, 1.52):
    rear_parts.append(box('ladder_rung', (0.035, 0.19, 0.025),
                          (-3.29, -0.58, z), 'steel'))
add_parts(rear_parts, hull)

# Towing shackles / D-rings on the rounded nose
tow_parts = []
for s in (1, -1):
    tow_parts.append(box('tow_mount', (0.14, 0.34, 0.26),
                         (3.10, 0.74 * s, 1.05), 'paint_dk', bevel=0.015))
    tow_parts.append(cyl('tow_pin', 0.026, 0.30, (3.14, 0.74 * s, 0.96),
                         'dark_metal', axis='Y', seg=10))
    tow_parts.append(torus('tow_ring', 0.120, 0.028,
                           (3.15, 0.74 * s, 0.85), axis='Y', mat='steel'))
    tow_parts.append(box('tow_eye', (0.10, 0.22, 0.18),
                         (3.04, 1.40 * s, 0.72), 'mud',
                         bevel=0.01))
    for k in range(4):
        bolt((2.45 + k * 0.22, 1.76 * s, 1.44), (0, 0, 1),
             r=0.010, parent=hull)
add_parts(tow_parts, hull)

# Headlight clusters in open protective boxes at the front corners
def make_headlight(s):
    cx, cy, cz = 2.48, 1.26 * s, 1.75
    parts = [
        box('hl_bottom', (0.34, 0.34, 0.025), (cx, cy, cz - 0.19),
            'paint', bevel=0.004),
        box('hl_top', (0.34, 0.34, 0.025), (cx, cy, cz + 0.23),
            'paint', bevel=0.004),
        box('hl_back', (0.025, 0.34, 0.44), (cx - 0.16, cy, cz + 0.02),
            'paint'),
        box('hl_outer', (0.34, 0.025, 0.44), (cx, cy + 0.16 * s, cz + 0.02),
            'paint'),
        box('hl_inner', (0.34, 0.020, 0.44), (cx, cy - 0.16 * s, cz + 0.02),
            'paint'),
        cyl('hl_lamp_body', 0.082, 0.07, (cx + 0.08, cy, cz - 0.06),
            'dark_metal', axis='X', seg=16),
        cyl('hl_lens', 0.072, 0.02, (cx + 0.125, cy, cz - 0.06),
            'clear', axis='X', seg=16),
        cyl('hl_signal_body', 0.070, 0.06, (cx + 0.08, cy, cz + 0.14),
            'dark_metal', axis='X', seg=16),
        cyl('hl_signal', 0.062, 0.025, (cx + 0.12, cy, cz + 0.14),
            'orange', axis='X', seg=16),
    ]
    return merge('headlight_L', parts, origin=(cx, cy, cz - 0.19))

headlight_L = make_headlight(1)
headlight_R = mirror_y(headlight_L, 'headlight_R')

# ---------------------------------------------------------------------------
# Turret, gun, TOW launcher and roof equipment
# ---------------------------------------------------------------------------
def angled_cyl(name, r, depth, center, direction, mat='dark_metal', seg=10,
               parent=None):
    d = Vector(direction).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg,
                          radius1=r, radius2=r, depth=depth)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                     matrix=q.to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(center))
    return _finish(name, bm, mat, center, parent)

turret_parts = [
    extrude_xz('turret_body', [
        (0.94, 2.08), (1.06, 2.38), (0.52, 2.68), (-0.76, 2.68),
        (-1.02, 2.40), (-0.94, 2.08)], -1.00, 0.74, bevel=0.025),
    box('mantlet', (0.32, 0.46, 0.36), (0.98, -0.12, 2.44),
        'paint_dk', bevel=0.02),
    box('mantlet_collar', (0.16, 0.20, 0.20), (1.16, -0.12, 2.45),
        'dark_metal', bevel=0.012),
    box('roof_plate', (1.48, 1.64, 0.05), (-0.16, -0.13, 2.69),
        'paint', bevel=0.012),
    box('cheek_R', (0.24, 0.34, 0.50), (0.80, -0.76, 2.38),
        'paint', bevel=0.015, rot=(0, -0.28, 0.10)),
    box('cheek_L', (0.24, 0.34, 0.50), (0.80, 0.50, 2.38),
        'paint', bevel=0.015, rot=(0, -0.28, -0.10)),
]
turret = merge('turret', turret_parts, origin=TURRET_ORIGIN)

# turret roof hatches, commander's sight, gunner's sight
roof_parts = []
for (cx, cy, rad, top) in ((-0.38, 0.26, 0.30, 2.84),
                           (-0.42, -0.52, 0.27, 2.81)):
    roof_parts.append(cyl('cupola_ring', rad, 0.13,
                          (cx, cy, 2.72), 'paint_dk', axis='Z', seg=20))
    roof_parts.append(cyl('hatch_lid', rad * 0.96, 0.05,
                          (cx, cy, top - 0.025), 'paint', axis='Z',
                          seg=20, bevel=0.01))
    for k in range(8):
        a = k * math.pi / 4
        bolt((cx + (rad - 0.035) * math.cos(a),
              cy + (rad - 0.035) * math.sin(a), top + 0.005),
             (0, 0, 1), r=0.009, h=0.007, parent=turret)
roof_parts.append(box('commander_sight', (0.28, 0.34, 0.26),
                      (0.04, -0.48, 2.79), 'paint', bevel=0.015))
roof_parts.append(box('commander_sight_glass', (0.025, 0.24, 0.14),
                      (0.185, -0.48, 2.82), 'glass'))
roof_parts.append(box('arch_interior', (0.04, 0.44, 0.34),
                      (-0.16, 0.22, 2.78), 'paint_dk', bevel=0.008))
roof_parts.append(box('gunner_sight', (0.34, 0.30, 0.26),
                      (0.44, -0.62, 2.78), 'paint_dk', bevel=0.012))
roof_parts.append(box('gunner_sight_glass', (0.025, 0.22, 0.14),
                      (0.615, -0.62, 2.80), 'glass'))
# rear bustle stowage rack
for y in (-0.85, -0.30, 0.25, 0.65):
    roof_parts.append(box('rack_post', (0.035, 0.035, 0.42),
                          (-1.22, y, 2.30), 'paint_dk'))
for z in (2.12, 2.50):
    roof_parts.append(box('rack_rail', (0.55, 1.56, 0.035),
                          (-1.22, -0.10, z), 'paint_dk'))
roof_parts.append(box('stow_box', (0.46, 0.52, 0.30),
                      (-1.24, -0.56, 2.28), 'paint', bevel=0.01))
roof_parts.append(box('stow_box2', (0.40, 0.46, 0.24),
                      (-1.22, 0.32, 2.25), 'paint_lt', bevel=0.01))
# arched hatch guards (distinctive rounded turret silhouette)
def arch_ring(name, R, r, center, plane='YZ', a0=-0.05, a1=math.pi + 0.05,
              mat='paint_lt', parent=None):
    bm = bmesh.new()
    nu, nv = 18, 8
    grid = []
    for i in range(nu + 1):
        u = a0 + (a1 - a0) * i / nu
        row = []
        for j in range(nv):
            v = 2 * math.pi * j / nv
            rr = R + r * math.cos(v)
            if plane == 'YZ':
                x = r * math.sin(v)
                y = rr * math.cos(u)
                z = rr * math.sin(u)
            else:
                x = rr * math.cos(u)
                y = r * math.sin(v)
                z = rr * math.sin(u)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new([grid[i][j], grid[i + 1][j],
                          grid[i + 1][(j + 1) % nv],
                          grid[i][(j + 1) % nv]])
    bm.faces.new(list(reversed(grid[0])))
    bm.faces.new(grid[nu])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(center))
    return _finish(name, bm, mat, center, parent)

roof_parts.append(arch_ring('commander_arch', 0.300, 0.032,
                            (-0.06, 0.22, 2.635), 'YZ',
                            mat='paint_lt'))
roof_parts.append(arch_ring('commander_arch_rear', 0.285, 0.024,
                            (-0.34, 0.26, 2.655), 'YZ',
                            mat='paint'))
roof_parts.append(arch_ring('gunner_arch', 0.250, 0.026,
                            (-0.40, -0.52, 2.685), 'YZ',
                            mat='paint_lt'))
for s in (1, -1):
    roof_parts.append(box('arch_brace', (0.26, 0.035, 0.035),
                          (-0.22, (0.26 if s > 0 else -0.52)
                           + 0.25 * s, 2.88), 'paint_lt'))
# smoke grenade launchers: two 2x2 clusters on front cheek brackets
for s in (1, -1):
    base = Vector((0.88, -0.12 + 0.60 * s, 2.34))
    roof_parts.append(box('smoke_bracket', (0.12, 0.22, 0.18), base,
                          'paint_dk', bevel=0.008))
    for row in range(2):
        for col in range(2):
            p = base + Vector((0.07 + 0.045 * row,
                               (col - 0.5) * 0.095,
                               0.02 + 0.085 * row))
            roof_parts.append(angled_cyl('smoke_tube', 0.032, 0.23, p,
                                         (0.68, 0.16 * s, 0.72),
                                         'dark_metal', seg=10))
# turret face seam strips, side stowage bin and vision blocks
roof_parts.append(box('turret_front_seam', (0.03, 1.56, 0.025),
                      (0.96, -0.13, 2.37), 'paint_dk'))
roof_parts.append(box('turret_side_bin', (0.62, 0.16, 0.30),
                      (-0.28, -1.08, 2.36), 'paint', bevel=0.010))
roof_parts.append(box('turret_bin_lid', (0.64, 0.18, 0.035),
                      (-0.28, -1.08, 2.52), 'paint_dk', bevel=0.006))
for k in range(4):
    roof_parts.append(box('vision_block', (0.02, 0.10, 0.055),
                          (0.19, 0.02 + k * 0.12, 2.77), 'glass'))
for i in range(6):
    y = -0.88 + i * 0.30
    bolt((0.99 - 0.16 * (i % 2), y, 2.45), (0.9, 0, 0.4), r=0.010,
         h=0.008, mat='dark_metal', parent=turret)
# turret side handles and bolts
for x in (-0.65, -0.15, 0.35):
    roof_parts.append(u_handle((x, 0.76, 2.24), width=0.16,
                               height=0.07, mat='paint_dk'))
for i in range(7):
    x = -0.85 + i * 0.27
    for z in (2.14, 2.62):
        bolt((x, 0.755, z), (0, 1, 0), r=0.010, h=0.008,
             mat='dark_metal', parent=turret)
        bolt((x, -1.015, z), (0, -1, 0), r=0.010, h=0.008,
             mat='dark_metal', parent=turret)
add_parts(roof_parts, turret)

# 25 mm gun with muzzle brake; origin at trunnion, child of turret
gun_parts = [
    cyl('barrel', 0.031, 1.96, (1.53, -0.12, 2.45), 'dark_metal',
        axis='X', seg=16),
    cyl('recoil_sleeve', 0.056, 0.62, (0.86, -0.12, 2.45), 'paint_dk',
        axis='X', seg=16),
    cyl('muzzle_brake', 0.050, 0.18, (2.56, -0.12, 2.45), 'dark_metal',
        axis='X', seg=14),
    cyl('bore', 0.018, 0.02, (2.655, -0.12, 2.45), 'rubber',
        axis='X', seg=12),
]
for s in (-1, 1):
    gun_parts.append(box('brake_slot', (0.10, 0.02, 0.06),
                         (2.56, -0.12 + 0.048 * s, 2.45), 'rubber'))
gun_barrel = merge('gun_barrel', gun_parts,
                   origin=(0.55, -0.12, 2.45), parent=turret)

# TOW twin missile launcher folded against the turret's left side
LAUNCH_ORIGIN = Vector((0.22, 0.66, 2.38))
launcher_parts = [
    box('tow_body', (1.44, 0.48, 0.46), (-0.24, 0.92, 2.54),
        'paint', bevel=0.018, rot=(0, -0.06, 0)),
    box('tow_front_door', (0.07, 0.50, 0.48), (0.48, 0.92, 2.50),
        'paint_dk', bevel=0.010, rot=(0, -0.06, 0)),
    box('tow_rear_cap', (0.06, 0.48, 0.46), (-0.96, 0.92, 2.58),
        'paint_dk', bevel=0.008, rot=(0, -0.06, 0)),
    box('tow_divider', (1.38, 0.035, 0.06), (-0.24, 0.92, 2.78),
        'paint_lt', rot=(0, -0.06, 0)),
    box('tow_hinge_arm', (0.18, 0.28, 0.14), (0.22, 0.70, 2.40),
        'dark_metal', bevel=0.008),
]
for x in (-0.72, -0.24, 0.24):
    launcher_parts.append(u_handle((x, 1.17, 2.52), width=0.16,
                                   height=0.06, mat='paint_dk'))
launcher = merge('launcher', launcher_parts, origin=LAUNCH_ORIGIN,
                 parent=turret)
for x in (-0.85, -0.40, 0.05, 0.40):
    for z in (2.38, 2.70):
        bolt((x, 1.17, z), (0, 1, 0), r=0.010, h=0.008,
             mat='dark_metal', parent=launcher)

antenna = cyl('antenna', 0.011, 1.55, (-0.78, -0.78, 3.45),
              'dark_metal', axis='Z', seg=8,
              origin=(-0.78, -0.78, 2.68), parent=turret)
cyl('antenna_base', 0.045, 0.12, (-0.78, -0.78, 2.72), 'dark_metal',
    axis='Z', seg=10, parent=turret)

# ---------------------------------------------------------------------------
# Running gear: double road wheels, toothed sprocket, idler
# ---------------------------------------------------------------------------
def make_wheel(name, x, z, radius, y=TRACK_Y, holes=6):
    """Double road wheel with rubber tyres, dished rims and hubs."""
    parts = []
    for dy in (-0.135, 0.135):
        parts.append(cyl('tyre', radius, 0.205, (x, y + dy, z),
                         'rubber', seg=28, bevel=0.016))
        parts.append(cyl('rim', radius * 0.77, 0.214, (x, y + dy, z),
                         'paint', seg=24, bevel=0.008))
        parts.append(cyl('dish', radius * 0.66, 0.220, (x, y + dy, z),
                         'paint_dk', seg=20))
        parts.append(cyl('hub', 0.088, 0.235, (x, y + dy, z),
                         'dark_metal', seg=14))
        parts.append(cyl('hub_cap', 0.055, 0.242, (x, y + dy, z),
                         'paint_lt', seg=12))
        outer = y + dy + (0.109 if dy > 0 else -0.109)
        sgn = 1 if dy > 0 else -1
        for k in range(holes):
            a = 2 * math.pi * k / holes + 0.25
            parts.append(cyl('hole', 0.036, 0.014,
                             (x + radius * 0.53 * math.cos(a), outer,
                              z + radius * 0.53 * math.sin(a)),
                             'dark_metal', axis='Y', seg=10))
            bolt((x + 0.068 * math.cos(a), outer + sgn * 0.008,
                  z + 0.068 * math.sin(a)), (0, sgn, 0),
                 r=0.008, h=0.008, mat='steel')
    parts.append(cyl('axle', 0.075, 0.52, (x, y, z),
                     'dark_metal', axis='Y', seg=12))
    return merge(name, parts, origin=(x, y, z))

wheels_L = []
for i, x in enumerate(WHEEL_X, 1):
    wheels_L.append(make_wheel('wheel_L%d' % i, x, WHEEL_Z, WHEEL_R))
wheels_R = [mirror_y(w, 'wheel_R%d' % i) for i, w in enumerate(wheels_L, 1)]

def gear_profile(cx, cz, r_root, r_tip, teeth):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        r = r_tip if (i % 4 in (1, 2)) else r_root
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts

sprocket_parts = []
for dy in (-0.135, 0.135):
    sprocket_parts.append(extrude_xz(
        'gear_row', gear_profile(SPROCKET_X, SPROCKET_Z, 0.275, 0.325, 12),
        TRACK_Y + dy - 0.095, TRACK_Y + dy + 0.095, 'paint_dk', bevel=0.006))
    sprocket_parts.append(cyl('sprocket_hub', 0.145, 0.205,
                              (SPROCKET_X, TRACK_Y + dy, SPROCKET_Z),
                              'paint_dk', seg=18))
sprocket_parts.append(cyl('sprocket_axle', 0.085, 0.52,
                          (SPROCKET_X, TRACK_Y, SPROCKET_Z),
                          'dark_metal', axis='Y', seg=12))
sprocket_L = merge('sprocket_L', sprocket_parts,
                   origin=(SPROCKET_X, TRACK_Y, SPROCKET_Z))
idler_L = make_wheel('idler_L', IDLER_X, IDLER_Z, 0.31, holes=8)
sprocket_R = mirror_y(sprocket_L, 'sprocket_R')
idler_R = mirror_y(idler_L, 'idler_R')

# ---------------------------------------------------------------------------
# Linked track loops (separate steel links, rubber pads, pins, guide horns)
# ---------------------------------------------------------------------------
def add_box_bm(bm, size, center, rot3, mat_idx):
    sx, sy, sz = (v * 0.5 for v in size)
    c = [Vector((-sx, -sy, -sz)), Vector((sx, -sy, -sz)),
         Vector((-sx, sy, -sz)), Vector((sx, sy, -sz)),
         Vector((-sx, -sy, sz)), Vector((sx, -sy, sz)),
         Vector((-sx, sy, sz)), Vector((sx, sy, sz))]
    vs = [bm.verts.new(rot3 @ v + Vector(center)) for v in c]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4),
              (0, 4, 6, 2), (2, 6, 7, 3), (1, 3, 7, 5)):
        bm.faces.new([vs[i] for i in f]).material_index = mat_idx

def track_path():
    pts = []
    def line(a, b, n):
        for i in range(n):
            t = i / n
            pts.append((a[0] + (b[0] - a[0]) * t,
                        a[1] + (b[1] - a[1]) * t))
    def arc(c, r, a0, a1, n):
        for i in range(n):
            a = a0 + (a1 - a0) * i / n
            pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    sc, ic, rs, ri = (SPROCKET_X, SPROCKET_Z), (IDLER_X, IDLER_Z), 0.345, 0.335
    pb, pf = (-1.71, 0.032), (1.74, 0.032)
    def tang(P, C, r, sgn):
        d = math.hypot(P[0] - C[0], P[1] - C[1])
        return math.atan2(P[1] - C[1], P[0] - C[0]) + sgn * math.acos(r / d)
    a_s = tang(pf, sc, rs, 1)
    a_i = tang(pb, ic, ri, -1)
    line(pb, pf, 26)
    line(pf, (sc[0] + rs * math.cos(a_s), sc[1] + rs * math.sin(a_s)), 7)
    arc(sc, rs, a_s, math.pi / 2, 14)
    line((sc[0], sc[1] + rs), (ic[0], ic[1] + ri), 36)
    arc(ic, ri, math.pi / 2, a_i + 2 * math.pi, 14)
    line((ic[0] + ri * math.cos(a_i), ic[1] + ri * math.sin(a_i)),
         pb, 7)
    return pts

def build_track(sign):
    pts = track_path()
    # walk the closed loop at uniform link spacing
    n = len(pts)
    seglen = [math.hypot(pts[(i + 1) % n][0] - pts[i][0],
                         pts[(i + 1) % n][1] - pts[i][1]) for i in range(n)]
    total = sum(seglen)
    step = 0.135
    count = int(total / step)
    real_step = total / count
    bm = bmesh.new()
    mats = [M['paint_dk'], M['rubber'], M['dark_metal']]
    y = TRACK_Y * sign
    for k in range(count):
        s = k * real_step
        i = 0
        while s > seglen[i]:
            s -= seglen[i]
            i += 1
        a, b = pts[i], pts[(i + 1) % n]
        t = s / seglen[i]
        px = a[0] + (b[0] - a[0]) * t
        pz = a[1] + (b[1] - a[1]) * t
        phi = math.atan2(b[1] - a[1], b[0] - a[0])
        cp, sp = math.cos(phi), math.sin(phi)
        rot3 = Matrix(((cp, 0, -sp), (0, 1, 0), (sp, 0, cp)))
        out = Vector((sp, 0, -cp))
        inn = -out
        tang = Vector((cp, 0, sp))
        c = Vector((px, y, pz))
        add_box_bm(bm, (0.126, TRACK_W, 0.034), c, rot3, 0)
        for dy in (-0.135, 0.135):
            add_box_bm(bm, (0.108, 0.225, 0.022),
                       c + out * 0.027 + Vector((0, dy, 0)), rot3, 1)
        for dt in (-0.064, 0.064):
            add_box_bm(bm, (0.028, TRACK_W + 0.055, 0.030),
                       c + tang * dt, rot3, 2)
        add_box_bm(bm, (0.058, 0.10, 0.055),
                   c + inn * 0.040 + Vector((0, -0.08 * sign, 0)), rot3, 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _finish('track_L', bm, mats[0], (0.02, y, 0.45))
    ob.data.materials.append(mats[1])
    ob.data.materials.append(mats[2])
    return ob

track_L = build_track(1)
track_R = mirror_y(track_L, 'track_R')

# ---------------------------------------------------------------------------
# Materials: deterministic packed noise textures + height-based weathering
# ---------------------------------------------------------------------------
import numpy as np

def srgb_to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def value_noise(size, grid, rng):
    g = rng.random((grid, grid)).astype(np.float32)
    c = np.arange(size, dtype=np.float32) * grid / size
    i0 = np.floor(c).astype(int) % grid
    i1 = (i0 + 1) % grid
    f = c - np.floor(c)
    f = f * f * (3 - 2 * f)
    a = g[i0[:, None], i0[None, :]]
    b = g[i1[:, None], i0[None, :]]
    cc = g[i0[:, None], i1[None, :]]
    d = g[i1[:, None], i1[None, :]]
    return ((a * (1 - f[:, None]) + b * f[:, None]) * (1 - f[None, :])
            + (cc * (1 - f[:, None]) + d * f[None, :]) * f[None, :])

def paint_image(name, seed, base, variant, size=512, dusty=False):
    rng = np.random.default_rng(seed)
    n = np.zeros((size, size), dtype=np.float32)
    for grid, w in ((4, 0.40), (8, 0.26), (16, 0.16), (32, 0.10), (64, 0.08)):
        n += value_noise(size, grid, rng) * w
    grain = rng.random((size, size)).astype(np.float32)
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    for k in range(3):
        rgb[:, :, k] = (base[k] * (1 - n) + variant[k] * n
                        + (grain - 0.5) * 0.035)
    if dusty:
        blotch = np.clip((n - 0.40) * 2.4, 0, 1)
        mud = np.array((0.62, 0.52, 0.36), dtype=np.float32)
        rgb = rgb * (1 - blotch[:, :, None] * 0.65) + mud * blotch[:, :, None] * 0.65
        fleck = (grain > 0.975).astype(np.float32) * 0.25
        rgb += fleck[:, :, None] * np.array((0.18, 0.14, 0.09), dtype=np.float32)
    else:
        # dusty field patina over the olive paint
        blotch = np.clip((n - 0.46) * 2.0, 0, 1) * 0.35
        tan = np.array((0.68, 0.60, 0.43), dtype=np.float32)
        rgb = rgb * (1 - blotch[:, :, None]) + tan * blotch[:, :, None]
        wear = (grain > 0.988).astype(np.float32)
        rgb += wear[:, :, None] * np.array((0.10, 0.10, 0.07), dtype=np.float32)
        scratch = np.clip((n - 0.68) * 1.4, 0, 1) * 0.045
        rgb += scratch[:, :, None]
    rgb = np.clip(rgb, 0.0, 1.0)
    img = bpy.data.images.new(name, width=size, height=size, alpha=False)
    rgba = np.ones((size, size, 4), dtype=np.float32)
    rgba[:, :, :3] = srgb_to_linear(rgb)
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img

def apply_image(mat, img):
    nt = mat.node_tree
    p = nt.nodes.get('Principled BSDF')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    nt.links.new(tex.outputs['Color'], p.inputs['Base Color'])

apply_image(M['paint'], paint_image('olive_wear', 11,
           (0.56, 0.53, 0.34), (0.68, 0.64, 0.43)))
apply_image(M['paint_lt'], paint_image('olive_worn', 22,
           (0.64, 0.60, 0.40), (0.74, 0.69, 0.49)))
apply_image(M['paint_dk'], paint_image('olive_shadow', 33,
           (0.42, 0.40, 0.26), (0.52, 0.49, 0.33)))
apply_image(M['dust'], paint_image('dried_dust', 44,
           (0.61, 0.56, 0.40), (0.69, 0.63, 0.46), dusty=True))
apply_image(M['mud'], paint_image('dried_mud', 55,
           (0.50, 0.42, 0.29), (0.58, 0.49, 0.35), dusty=True))
apply_image(M['rubber'], paint_image('dusty_rubber', 66,
           (0.28, 0.25, 0.20), (0.44, 0.38, 0.29), dusty=True))

def assign_uvs():
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        me = ob.data
        uv = me.uv_layers.active or me.uv_layers.new(name='UVMap')
        wo = world_origin(ob)
        for poly in me.polygons:
            n = poly.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co + wo
                if az >= ax and az >= ay:
                    u, w = v.x, v.y
                elif ay >= ax:
                    u, w = v.x, v.z
                else:
                    u, w = v.y, v.z
                uv.data[li].uv = (u * 0.85, w * 0.85)

def weather_faces():
    rng = random.Random(2024)
    paint_mats = {M['paint'], M['paint_lt'], M['paint_dk']}
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        me = ob.data
        mats = list(me.materials)
        if not any(m in paint_mats for m in mats):
            continue
        for key in ('dust', 'mud'):
            if M[key] not in mats:
                mats.append(M[key])
        dust_idx, mud_idx = mats.index(M['dust']), mats.index(M['mud'])
        wo = world_origin(ob)
        for poly in me.polygons:
            if mats[poly.material_index] not in paint_mats:
                continue
            z = poly.center.z + wo.z
            if poly.area > 0.85:
                continue
            if z < 1.30:
                p = min(1.0, (1.30 - z) / 0.70)
                r = rng.random()
                if z < 0.60 and r < 0.35:
                    poly.material_index = mud_idx
                elif r < p * 0.55:
                    poly.material_index = dust_idx
            elif rng.random() < 0.05:
                poly.material_index = dust_idx
        for m in mats[len(me.materials):]:
            me.materials.append(m)

assign_uvs()
weather_faces()

bpy.ops.export_scene.gltf(filepath='vehicle.glb', export_format='GLB',
                          export_apply=True)
print('objects:', len(bpy.data.objects))

```