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

# ---------------- procedural texture generation ----------------
def h2(ix, iy, seed):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 +
         seed * 1442695041) & 0x7fffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
    return ((n ^ (n >> 16)) & 65535).astype(np.float32) / 65535.0

def vnoise(X, Y, freq, seed):
    x, y = X * freq, Y * freq
    xi = np.floor(x).astype(np.int32); yi = np.floor(y).astype(np.int32)
    xf = x - xi; yf = y - yi
    xf = xf * xf * (3.0 - 2.0 * xf); yf = yf * yf * (3.0 - 2.0 * yf)
    a = h2(xi, yi, seed); b = h2(xi + 1, yi, seed)
    c = h2(xi, yi + 1, seed); d = h2(xi + 1, yi + 1, seed)
    return (a + (b - a) * xf) * (1.0 - yf) + (c + (d - c) * xf) * yf

def fbm(X, Y, seed, freqs, weights):
    s = np.zeros(X.shape, dtype=np.float32)
    ws = 0.0
    for i, (f, w) in enumerate(zip(freqs, weights)):
        s += w * vnoise(X, Y, f, seed + i * 31)
        ws += w
    return s / ws

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def pack_img(name, arr, srgb=True):
    h, w, _ = arr.shape
    im = bpy.data.images.new(name, width=w, height=h, alpha=False, float_buffer=False)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(arr, 0.0, 1.0)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    im.pack()
    return im

def bump_normal(height, strength=2.5):
    gy, gx = np.gradient(height)
    nx, ny = -gx * strength, -gy * strength
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + 1.0)
    return np.stack((nx * inv * 0.5 + 0.5, ny * inv * 0.5 + 0.5,
                     inv * 0.5 + 0.5), axis=-1)

# Paint atlas: lower band = vertical walls (front/rear/side), upper band = horizontal decks.
PW = PH = 2048
pu = (np.arange(PW, dtype=np.float32) + 0.5) / PW
pv = (np.arange(PH, dtype=np.float32) + 0.5) / PH
U, V = np.meshgrid(pu, pv)
wall = V < 0.45
horiz = V >= 0.50
front_m = wall & (U < 0.25)
rear_m  = wall & (U >= 0.25) & (U < 0.50)
side_m  = wall & (U >= 0.50)
sw = np.where(side_m, (U - 0.50) / 0.50 * 6.6 - 3.3,
              ((U % 0.25) / 0.25) * 3.6 - 1.8)
zw = np.clip(V / 0.45 * 3.0, 0.0, 3.0)
zone = np.where(side_m, 23.7, np.where(rear_m, 11.3, 0.0))
xh = U * 6.6 - 3.3
yh = (V - 0.50) / 0.50 * 3.6 - 1.8
zh = np.where(xh > 1.55, np.clip(2.02 - (xh - 1.55) * 1.10 / 1.53, 0.45, 2.05), 2.02)
NX = np.where(wall, sw + zone, xh)
NY = np.where(wall, zw, yh)
ZA = np.where(wall, zw, zh)

n_big  = fbm(NX, NY, 101, (0.35, 0.75, 1.5, 3.0), (0.40, 0.30, 0.20, 0.10))
n_med  = fbm(NX, NY, 211, (2.0, 4.5, 9.0), (0.45, 0.35, 0.20))
n_fin  = fbm(NX, NY, 307, (14.0, 28.0, 56.0), (0.45, 0.35, 0.20))
n_spec = h2((NX * 62).astype(np.int32), (NY * 62).astype(np.int32), 337)
n_pat  = fbm(NX, NY, 419, (5.0, 11.0, 22.0), (0.45, 0.33, 0.22))
n_fade = fbm(NX + 7.3, NY - 4.1, 577, (0.8, 1.8, 4.0), (0.45, 0.32, 0.23))
n_str  = fbm(NX * 3.0 + 5.0, NY * 1.10, 521, (2.0, 5.0), (0.6, 0.4))

# slightly different olive tone per side armour panel
pidx = np.clip(np.floor((sw + 2.95) / 0.86).astype(np.int32), 0, 6)
ptone = np.where(side_m, (h2(pidx, np.zeros_like(pidx), 881) - 0.5) * 0.055, 0.0)

col = np.full((PH, PW, 3), [0.370, 0.390, 0.235], dtype=np.float32)
var = (ss(0.28, 0.72, n_big) - 0.5) * 0.11 + (ss(0.25, 0.75, n_med) - 0.5) * 0.09 + ptone
col += var[..., None] * np.array([0.98, 1.00, 0.74], dtype=np.float32)
mottle = (n_fin - 0.5) * 0.045 + (n_spec - 0.5) * 0.030
col += mottle[..., None] * np.array([0.95, 0.95, 0.72], dtype=np.float32)

# faded upper surfaces and broken olive mottling (no broad smooth smudges)
fpatch = ss(0.42, 0.66, n_fade * 0.55 + n_med * 0.45) * (0.35 + 0.65 * n_fin)
famt = np.where(horiz, 0.20, 0.10 * ss(0.90, 2.10, ZA)) * fpatch
col = col * (1.0 - famt[..., None]) + np.array([0.455, 0.480, 0.325], np.float32) * famt[..., None]
gpatch = ss(0.45, 0.68, (1.0 - n_fade) * 0.45 + (1.0 - n_med) * 0.55) * (0.025 + 0.055 * n_fin)
col = col * (1.0 - gpatch[..., None]) + np.array([0.215, 0.220, 0.140], np.float32) * gpatch[..., None]

# fine speckled dust that grows towards the ground
dust = np.where(wall, ss(1.25, 0.05, zw) ** 1.25 * 0.36, 0.18) * \
       (0.25 + 0.60 * n_med + 0.35 * n_fin + 0.20 * n_spec)
dust = np.clip(dust, 0.0, 0.54)
col = col * (1.0 - dust[..., None]) + np.array([0.470, 0.495, 0.330], np.float32) * dust[..., None]

# low-contrast dark olive grime in panel recesses and tile gaps
grime = np.zeros((PH, PW), dtype=np.float32)
zwj = zw + (n_pat - 0.5) * 0.08
wpatch = ss(0.42, 0.72, n_fade * 0.4 + n_med * 0.6)
for zl in (1.255, 2.00):
    grime += np.where(side_m, np.exp(-((zwj - zl) / 0.065) ** 2) * (0.10 + 0.55 * wpatch), 0.0)
grime += np.where(front_m | rear_m,
                  np.exp(-((zwj - 0.92) / 0.075) ** 2) * (0.10 + 0.55 * wpatch) * 0.65, 0.0)
grime += np.where(wall, ss(0.58, 0.80, 1.0 - n_med) *
                  ss(1.35, 1.10, zw) * ss(1.15, 1.30, zw) * 0.30, 0.0)
st_tile = (xh - 1.55) * 1.231 + (n_med - 0.5) * 0.045
ptile = np.abs(((st_tile - 0.25) / 0.200 + 0.5) % 1.0 - 0.5) * 0.200
pytile = np.abs(((np.abs(yh) + (n_med - 0.5) * 0.030 - 0.125) / 0.212 + 0.5) % 1.0 - 0.5) * 0.212
tiled = horiz & (xh > 1.55) & (xh < 3.05) & (np.abs(yh) < 1.02)
grime += np.where(tiled, (np.exp(-(ptile / 0.025) ** 2) + np.exp(-(pytile / 0.025) ** 2)) *
                  (0.010 + 0.050 * wpatch) * (0.20 + 1.10 * n_fin) * (0.55 + 0.90 * n_pat), 0.0)
grime = np.clip(grime * (0.30 + 0.85 * n_med) * (0.55 + 0.65 * n_fin), 0.0, 0.42)
col = col * (1.0 - grime[..., None]) + np.array([0.235, 0.240, 0.155], np.float32) * grime[..., None]

# short broken dirt runs, never tall uniform vertical bands
swj = sw + (n_pat - 0.5) * 0.09
streak = np.zeros((PH, PW), dtype=np.float32)
wander = (fbm(NX * 0.9, NY * 1.5, 659, (1.0, 2.5), (0.6, 0.4)) - 0.5) * 1.0
rain = ss(0.56, 0.80, fbm(NX * 6.0 + wander, NY * 2.6, 641,
                          (1.0, 2.2, 4.5), (0.5, 0.3, 0.2)))
rbreak = ss(0.48, 0.74, fbm(NX * 1.4, NY * 3.2, 691, (1.0, 2.5), (0.6, 0.4)))
rain_amt = np.where(rear_m, 0.22, 0.52)
streak += np.where(wall, rain * rbreak * ss(2.60, 1.95, zw) * ss(0.95, 1.25, zw) *
                   (0.20 + 0.80 * wpatch) * rain_amt, 0.0)
for sy in (-0.64, -0.46, 0.46, 0.64):
    streak += np.where(front_m & (zw < 0.84),
                       np.exp(-((swj - sy) / (0.035 + (n_med - 0.5) * 0.015)) ** 2) *
                       np.exp(-(0.84 - zw) / 0.32) * (0.20 + 0.75 * n_str) * 0.75 *
                       (0.4 + 0.8 * n_fin), 0.0)
for sy in (-1.47, 1.47):
    streak += np.where(front_m & (zw < 1.64),
                       np.exp(-((swj - sy) / 0.075) ** 2) * np.exp(-(1.64 - zw) / 0.55) *
                       (0.15 + 0.70 * n_str) * 0.42 * (0.4 + 0.8 * n_fin), 0.0)
grun = ss(0.62, 0.82, fbm(NX * 1.0, NY * 14.0, 643, (1.5, 3.0), (0.6, 0.4))) * \
       ss(0.45, 0.75, n_med)
streak += np.where(tiled, grun * 0.24, 0.0)
streak = np.clip(streak * (0.45 + 0.95 * n_str), 0.0, 0.62)
col = col * (1.0 - streak[..., None]) + np.array([0.225, 0.225, 0.145], np.float32) * streak[..., None]

# thin irregular brown dust/mud along bottom edges, shackles and recesses
shack = np.zeros((PH, PW), dtype=np.float32)
for sy in (-0.64, -0.46, 0.46, 0.64):
    shack = np.maximum(shack, np.exp(-((sw - sy) / 0.22) ** 2 - ((zw - 0.76) / 0.24) ** 2))
corner = ss(0.65, 1.60, np.abs(sw))
mud_zone = np.where(front_m, 0.28 + 0.30 * corner + 0.34 * shack,
           np.where(side_m, 0.74 + 0.06 * ss(1.2, 2.9, sw), 0.62))
mud_h = np.where(wall, mud_zone, 0.0)
ragged = (n_pat - 0.5) * 0.55 + (n_med - 0.5) * 0.20 + (n_fin - 0.5) * 0.35 + (n_spec - 0.5) * 0.14
mud_base = ss(-0.035, 0.055, mud_h - ZA + ragged) * (0.35 + 0.65 * n_fin)
crust = ss(0.50, 0.80, n_pat * 0.25 + n_fin * 0.45 + n_spec * 0.30) * \
        ss(0.55, 0.02, ZA) * (0.20 + 0.35 * mud_zone)
mud = np.clip(np.maximum(mud_base, crust * 0.65), 0.0, 1.0)
clump = ss(0.58, 0.78, n_fin * 0.5 + n_spec * 0.5)
scuff = ss(0.58, 0.78, fbm(NX + 3.1, NY - 1.7, 613, (6.0, 14.0, 28.0), (0.45, 0.35, 0.20))) * \
        ss(0.80, 0.10, ZA) * np.where(front_m | side_m, 0.35, 0.18)
mud_col = (np.array([0.330, 0.255, 0.170], np.float32) +
           (n_fin - 0.5)[..., None] * [0.09, 0.07, 0.05] -
           clump[..., None] * [0.06, 0.045, 0.03])
col = col * (1.0 - scuff[..., None] * 0.28) + np.array([0.48, 0.43, 0.31], np.float32) * (scuff[..., None] * 0.28)
mud = mud * (1.0 - scuff * 0.15)
col = col * (1.0 - mud[..., None] * 0.70) + mud_col * (mud[..., None] * 0.70)

# small chips, dust speckling and fine scratches
scratch = ss(0.66, 0.80, fbm(NX * 0.8, NY * 7.0, 677, (4.0, 10.0), (0.6, 0.4))) * 0.28
speck_dust = ss(0.62, 0.82, n_spec * 0.60 + n_fin * 0.40) * (0.09 + 0.14 * ss(1.6, 0.2, ZA))
chip = ss(0.60, 0.78, n_fin * 0.45 + n_spec * 0.55) * np.clip(grime * 1.5 + 0.10 + scratch, 0.0, 1.0)
col = col * (1.0 - chip[..., None] * 0.45) + np.array([0.52, 0.52, 0.38], np.float32) * (chip[..., None] * 0.45)
col = col * (1.0 - speck_dust[..., None] * 0.55) + np.array([0.470, 0.490, 0.335], np.float32) * (speck_dust[..., None] * 0.55)
vscratch = ss(0.72, 0.86, fbm(NX * 22.0, NY * 4.0, 727, (1.0, 2.0), (0.65, 0.35))) * \
           ss(0.55, 0.80, n_med) * np.where(side_m & (zw > 1.30), 0.30, 0.0)
col = col * (1.0 - vscratch[..., None]) + np.array([0.535, 0.560, 0.395], np.float32) * vscratch[..., None]
# fine irregular dust speckling and scattered chips across the tiled glacis
gl_drift = np.where(tiled, ss(0.40, 0.72, fbm(NX * 3.2, NY * 3.2, 797, (1.0, 2.4, 5.0), (0.5, 0.3, 0.2))) *
                    (0.25 + 0.75 * n_fin) * 0.20, 0.0)
gl_dust = np.where(tiled, ss(0.54, 0.78, n_spec * 0.65 + n_fin * 0.35) *
                   (0.25 + 0.75 * n_med) * 0.42, 0.0)
gl_chip = np.where(tiled, ss(0.64, 0.84, n_spec * 0.55 +
                   h2((NX * 97).astype(np.int32), (NY * 97).astype(np.int32), 787) * 0.45) * 0.36, 0.0)
col = col * (1.0 - gl_drift[..., None]) + np.array([0.455, 0.470, 0.320], np.float32) * gl_drift[..., None]
col = col * (1.0 - gl_dust[..., None]) + np.array([0.225, 0.235, 0.155], np.float32) * gl_dust[..., None]
col = col * (1.0 - gl_chip[..., None]) + np.array([0.515, 0.540, 0.380], np.float32) * gl_chip[..., None]
col += (n_spec - 0.5)[..., None] * np.array([0.030, 0.028, 0.022], np.float32)
# feather the atlas band edges so they never read as ruled lines
seamw = np.maximum(np.exp(-((V - 0.45) / 0.013) ** 2) + np.exp(-((V - 0.50) / 0.013) ** 2),
                   (np.exp(-((U - 0.25) / 0.011) ** 2) + np.exp(-((U - 0.50) / 0.011) ** 2)) * wall)
seamw = np.clip(seamw * 0.55, 0.0, 0.65)
for _ in range(5):
    blur = 0.25 * (np.roll(col, 1, 0) + np.roll(col, -1, 0) + np.roll(col, 1, 1) + np.roll(col, -1, 1))
    col = col * (1.0 - seamw[..., None]) + blur * seamw[..., None]

paint_rough = np.clip(0.68 + (n_med - 0.5) * 0.16 + dust * 0.12 + mud * 0.26 - chip * 0.16 +
                      (n_spec - 0.5) * 0.10, 0.42, 0.96)
paint_height = 0.09 * n_fin + 0.06 * n_med + 0.35 * mud + 0.09 * chip + 0.08 * grime

# Wheel / rubber atlas: 4x2 tiles of 512x512, each with unique dust and mud patches.
WW = WH = 2048
wu = (np.arange(WW, dtype=np.float32) + 0.5) / WW
wv = (np.arange(WH, dtype=np.float32) + 0.5) / WH
WU, WV = np.meshgrid(wu, wv)
tx = np.minimum((WU * 4).astype(np.int32), 3)
ty = np.minimum((WV * 2).astype(np.int32), 1)
lx = ((WU * 4) % 1.0) * 2.0 - 1.0
lz = ((WV * 2) % 1.0) * 2.0 - 1.0
seed_off = (tx + ty * 4).astype(np.float32) * 9.37
WX = lx * 0.35 + seed_off
WY = lz * 0.35 + seed_off * 0.53
wn_big = fbm(WX, WY, 701, (0.9, 2.0), (0.6, 0.4))
wn_med = fbm(WX, WY, 733, (4.5, 9.0, 18.0), (0.5, 0.3, 0.2))
wn_fin = fbm(WX, WY, 761, (25.0, 50.0), (0.6, 0.4))
rad = np.sqrt(lx * lx + lz * lz)
wcol = np.full((WH, WW, 3), [0.335, 0.275, 0.185], np.float32)
wcol += (wn_big - 0.5)[..., None] * [0.15, 0.13, 0.10]
# darker hub centre, paler dusty tyre rim
hub = 1.0 - ss(0.42, 0.62, rad)
wcol = wcol * (1.0 - hub[..., None] * 0.55) + np.array([0.16, 0.145, 0.10], np.float32) * (hub[..., None] * 0.55)
wdust = ss(0.60, -0.90, lz) * (0.45 + 0.70 * wn_med)
wcol = wcol * (1.0 - wdust[..., None] * 0.62) + np.array([0.51, 0.43, 0.30], np.float32) * (wdust[..., None] * 0.62)
wpatch = ss(0.50, 0.59, wn_med * 0.74 + wn_fin * 0.26) * ss(0.40, -0.80, lz)
wpatch = np.clip(wpatch + ss(0.61, 0.68, wn_med) * 0.70, 0.0, 1.0)
wcol = wcol * (1.0 - wpatch[..., None] * 0.90) + np.array([0.33, 0.225, 0.145], np.float32) * (wpatch[..., None] * 0.90)
wheel_rough = np.clip(0.80 + wdust * 0.10 + wpatch * 0.14 + (wn_fin - 0.5) * 0.10, 0.55, 0.98)
wheel_height = 0.30 * wn_fin + 0.65 * wpatch + 0.20 * wn_med

# Track / steel textures
TW = TH = 1024
tu = (np.arange(TW, dtype=np.float32) + 0.5) / TW
tv = (np.arange(TH, dtype=np.float32) + 0.5) / TH
TU, TV = np.meshgrid(tu, tv)
SX, SY = TU * 6.6 - 3.3, TV * 1.3
tn_b = fbm(SX, SY, 811, (0.8, 2.0, 5.0), (0.45, 0.35, 0.20))
tn_m = fbm(SX, SY, 853, (8.0, 16.0, 32.0), (0.50, 0.30, 0.20))
tdust = ss(1.05, 0.05, SY) * (0.50 + 0.85 * tn_b)
tmud = ss(0.55, 0.65, tn_b * 0.65 + tn_m * 0.35) * ss(0.95, 0.05, SY)
tcol = np.full((TH, TW, 3), [0.215, 0.200, 0.165], np.float32)
tcol += (tn_m - 0.5)[..., None] * 0.09
tcol = tcol * (1.0 - tdust[..., None] * 0.86) + np.array([0.59, 0.500, 0.360], np.float32) * (tdust[..., None] * 0.86)
tcol = tcol * (1.0 - tmud[..., None] * 0.78) + np.array([0.39, 0.270, 0.175], np.float32) * (tmud[..., None] * 0.78)
track_rough = np.clip(0.55 + tdust * 0.30 + tmud * 0.35 + (tn_m - 0.5) * 0.12, 0.38, 0.97)

sn_b = fbm(TU * 3.0, TV * 3.0, 907, (1.5, 4.0, 12.0), (0.5, 0.3, 0.2))
sn_f = fbm(TU * 3.0, TV * 3.0, 941, (25.0, 60.0), (0.6, 0.4))
scol = np.full((TH, TW, 3), [0.21, 0.205, 0.185], np.float32) + (sn_b - 0.5)[..., None] * 0.10
srust = ss(0.62, 0.80, sn_b * 0.7 + sn_f * 0.3)
scol = scol * (1.0 - srust[..., None] * 0.45) + np.array([0.34, 0.23, 0.15], np.float32) * (srust[..., None] * 0.45)
steel_rough = np.clip(0.46 + srust * 0.35 + (sn_f - 0.5) * 0.12, 0.30, 0.90)

IMG_PAINT   = pack_img("paint_col", col, True)
IMG_PROUGH  = pack_img("paint_rough", np.repeat(paint_rough[..., None], 3, axis=2), False)
IMG_PNORM   = pack_img("paint_norm", bump_normal(paint_height, 1.6), False)
IMG_WHEEL   = pack_img("wheel_col", wcol, True)
IMG_WROUGH  = pack_img("wheel_rough", np.repeat(wheel_rough[..., None], 3, axis=2), False)
IMG_WNORM   = pack_img("wheel_norm", bump_normal(wheel_height, 1.4), False)
IMG_TRACK   = pack_img("track_col", tcol, True)
IMG_TROUGH  = pack_img("track_rough", np.repeat(track_rough[..., None], 3, axis=2), False)
IMG_STEEL   = pack_img("steel_col", scol, True)
IMG_SROUGH  = pack_img("steel_rough", np.repeat(steel_rough[..., None], 3, axis=2), False)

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

def tex_mat(name, img_c, img_r, img_n=None, tint=(1.0, 1.0, 1.0),
            metallic=0.0, rough=0.7, bump=0.35):
    m = make_mat(name, (0.4, 0.4, 0.4), metallic, rough)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new('ShaderNodeTexImage'); tc.image = img_c
    col = tc.outputs['Color']
    if tint != (1.0, 1.0, 1.0):
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 1.0
        mx.inputs[2].default_value = (*tint, 1.0)
        nt.links.new(col, mx.inputs[1]); col = mx.outputs[0]
    nt.links.new(col, bsdf.inputs['Base Color'])
    if img_r is not None:
        tr = nt.nodes.new('ShaderNodeTexImage'); tr.image = img_r
        nt.links.new(tr.outputs['Color'], bsdf.inputs['Roughness'])
    if img_n is not None:
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img_n
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
        nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return m

M_PAINT   = tex_mat("paint_olive", IMG_PAINT, IMG_PROUGH, IMG_PNORM, bump=0.38)
M_PAINT_D = tex_mat("paint_dark",  IMG_PAINT, IMG_PROUGH, IMG_PNORM, (0.72, 0.70, 0.66), bump=0.38)
M_PAINT_W = tex_mat("paint_worn",  IMG_PAINT, IMG_PROUGH, IMG_PNORM, (1.13, 1.10, 1.05), bump=0.38)
M_RUBBER  = tex_mat("rubber",      IMG_WHEEL, IMG_WROUGH, IMG_WNORM)
M_STEEL   = tex_mat("bare_steel",  IMG_STEEL, IMG_SROUGH, None, (1.45, 1.42, 1.35), 0.85)
M_STEEL_D = tex_mat("steel_dark",  IMG_STEEL, IMG_SROUGH, None, (0.85, 0.83, 0.80), 0.75)
M_TRACK   = tex_mat("track_dusty", IMG_TRACK, IMG_TROUGH, None, (1.0, 1.0, 1.0), 0.65)
M_GLASS   = make_mat("glass",          (0.55, 0.68, 0.72),    0.0, 0.06, trans=0.6)
M_ORANGE  = make_mat("lens_orange",    (1.0, 0.22, 0.02),     0.0, 0.18, emit=(0.25, 0.04, 0.0))
M_WHITE   = make_mat("lens_white",     (0.92, 0.92, 0.85),    0.0, 0.10)
M_MUD     = tex_mat("mud",            IMG_PAINT, None, IMG_PNORM, (0.74, 0.58, 0.48), 0.0, 0.95)
M_CANVAS  = tex_mat("stowage",        IMG_PAINT, IMG_PROUGH, IMG_PNORM, (0.82, 0.82, 0.78))
M_MARK    = tex_mat("marking",        IMG_PAINT, IMG_PROUGH, IMG_PNORM, (1.25, 1.22, 1.15))
M_BOLT    = tex_mat("bolt_paint",     IMG_PAINT, IMG_PROUGH, IMG_PNORM, (0.66, 0.67, 0.56), bump=0.35)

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
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=2, profile=0.5, affect='EDGES')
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
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=2, profile=0.5, affect='EDGES')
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
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=2, profile=0.5, affect='EDGES')
    return vf + vb

def add_yz_oval_bm(bm, yc, zc, ry, rz, x0, x1, segs=32, exponent=2.3, bevel=0.0, mat_index=0):
    """Oval plate in the YZ plane, extruded from x0 to x1."""
    prof = []
    p = 2.0 / exponent
    for k in range(segs):
        a = k * 2 * PI / segs
        ca, sa = math.cos(a), math.sin(a)
        prof.append((yc + ry * math.copysign(abs(ca) ** p, ca),
                     zc + rz * math.copysign(abs(sa) ** p, sa)))
    fa = [bm.verts.new((x0, y, z)) for y, z in prof]
    fb = [bm.verts.new((x1, y, z)) for y, z in prof]
    faces = [bm.faces.new(fa[::-1]), bm.faces.new(fb)]
    for k in range(segs):
        j = (k + 1) % segs
        faces.append(bm.faces.new((fa[k], fa[j], fb[j], fb[k])))
    for f in faces:
        f.material_index = mat_index
    if bevel > 0:
        vs = set(fa + fb)
        es = [e for e in bm.edges if e.verts[0] in vs and e.verts[1] in vs]
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=2, profile=0.5, affect='EDGES')
    return fa + fb

def add_ring_bm(bm, ro, ri, d, center=(0, 0, 0), segs=28, mat_index=0):
    """Hollow annular wheel with its axis along Y."""
    cx, cy, cz = center
    fo, bo, fi, bi = [], [], [], []
    for k in range(segs):
        a = k * 2 * PI / segs
        ca, sa = math.cos(a), math.sin(a)
        fo.append(bm.verts.new((cx + ro * ca, cy - d / 2, cz + ro * sa)))
        bo.append(bm.verts.new((cx + ro * ca, cy + d / 2, cz + ro * sa)))
        fi.append(bm.verts.new((cx + ri * ca, cy - d / 2, cz + ri * sa)))
        bi.append(bm.verts.new((cx + ri * ca, cy + d / 2, cz + ri * sa)))
    faces = []
    for k in range(segs):
        j = (k + 1) % segs
        faces.append(bm.faces.new((fo[k], fo[j], bo[j], bo[k])))
        faces.append(bm.faces.new((fi[j], fi[k], bi[k], bi[j])))
        faces.append(bm.faces.new((fo[k], fi[k], fi[j], fo[j])))
        faces.append(bm.faces.new((bo[j], bi[j], bi[k], bo[k])))
    for f in faces:
        f.material_index = mat_index
    return fo + bo + fi + bi

def add_tube_bm(bm, pts, r, segs=8, mat_index=0, closed=False):
    """Round tube along a polyline of 3D points."""
    n = len(pts)
    rings = []
    for i, p in enumerate(pts):
        pp = Vector(pts[(i - 1) % n]) if (closed or i > 0) else Vector(pts[0])
        pn = Vector(pts[(i + 1) % n]) if (closed or i < n - 1) else Vector(pts[-1])
        t = (pn - pp).normalized()
        ref = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
        u = t.cross(ref).normalized()
        v = t.cross(u).normalized()
        rings.append([bm.verts.new(Vector(p) + r * (u * math.cos(k * 2 * PI / segs) +
                                                     v * math.sin(k * 2 * PI / segs)))
                      for k in range(segs)])
    count = n if closed else n - 1
    for i in range(count):
        j = (i + 1) % n
        for k in range(segs):
            l = (k + 1) % segs
            f = bm.faces.new((rings[i][k], rings[i][l], rings[j][l], rings[j][k]))
            f.material_index = mat_index
    if not closed:
        bm.faces.new(rings[0][::-1]).material_index = mat_index
        bm.faces.new(rings[-1]).material_index = mat_index

ROT_X = Matrix.Rotation(PI / 2, 4, 'X')
ROT_Y = Matrix.Rotation(PI / 2, 4, 'Y')

def rot_y(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'Y')

# ---------------- main dimensions ----------------
HALF_TUB = 1.00
TRACK_Y = 1.28
TRACK_W = 0.53
WHEEL_R = 0.340
WHEEL_Z = 0.440
IDL_X, IDL_Z = 2.60, 0.64       # smooth idler at the front
SPR_X, SPR_Z = -2.60, 0.74      # open toothed drive sprocket at the rear
IDL_R, SPR_R = 0.275, 0.345     # disc / tooth-tip radii

# ---------------- hull ----------------
hull_prof = [(-3.22, 0.45), (2.40, 0.45), (2.85, 0.50), (3.05, 0.62),
             (3.12, 0.78), (3.08, 0.92), (1.55, 2.02), (-3.22, 2.02)]
bm = bmesh.new()
add_prism_bm(bm, hull_prof, 2 * HALF_TUB, 0.0, bevel=0.03)
# upper sponsons above the tracks, filling the forward side all the way to the slope
spon_prof = [(-3.20, 1.18), (2.62, 1.18), (1.53, 2.00), (-3.20, 2.00)]
for s in (-1, 1):
    add_prism_bm(bm, spon_prof, 0.72, s * 1.36, bevel=0.02)
hull = add_obj("hull", bm, M_PAINT, (0, 0, 0))

# upper side armour panels (part of hull), front edge follows the sloped front plate
armor_prof = [(-3.10, 1.24), (2.53, 1.24), (1.50, 2.00), (-3.10, 2.00)]
bm = bmesh.new()
for s in (-1, 1):
    add_prism_bm(bm, armor_prof, 0.10, s * 1.73, bevel=0.018)
hull_armor = add_obj("hull_side_armor", bm, M_PAINT, (0, 0, 0), parent=hull)

# bolts and panel seams on the upper side armour
bm_b = bmesh.new()
bm_s = bmesh.new()
for s in (-1, 1):
    for i in range(13):
        bx = -2.95 + i * 0.43
        add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * 1.79, 1.35), rot=ROT_X, segs=8)
    for i in range(11):
        bx = -2.95 + i * 0.43
        add_cyl_bm(bm_b, 0.015, 0.03, center=(bx, s * 1.79, 1.88), rot=ROT_X, segs=8)
    for i in range(1, 6):
        sx = -2.95 + i * 0.86
        add_box_bm(bm_s, (0.025, 0.012, 0.62), (sx, s * 1.782, 1.62), bevel=0.004, mat_index=0)
add_obj("side_armour_bolts", bm_b, M_STEEL_D, (0, 0, 0), parent=hull_armor)
add_obj("side_armour_seams", bm_s, M_PAINT_D, (0, 0, 0), parent=hull_armor)

# front sloped plate armour tiles (two blocks) + bolts
SLOPE_X0, SLOPE_Z0 = 1.55, 2.02
slope_dx, slope_dz = 3.08 - 1.55, 0.92 - 2.02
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
    add_prism_bm(bm_w, wing_prof, 0.74, sgn * 1.35, bevel=0.02)
add_obj("front_slope_wings", bm_w, M_PAINT, (0, 0, 0), parent=hull)

bm_tiles = bmesh.new()
bm_bolts = bmesh.new()
tile_w, tile_l, tile_t = 0.192, 0.180, 0.024
for r in range(8):
    for c in range(6):
        for sgn in (-1, 1):
            s = 0.25 + r * 0.200 + random.uniform(-0.002, 0.002)
            y = sgn * (0.125 + c * 0.212) + random.uniform(-0.002, 0.002)
            px, pz = slope_point(s, tile_t / 2 + 0.002)
            rot = rot_y(slope_ang + random.uniform(-0.5, 0.5))
            add_box_bm(bm_tiles, (tile_l, tile_w, tile_t), (px, y, pz),
                       rot=rot, bevel=0.005)
            for os in (-0.062, 0.062):
                for oy in (-0.070, 0.070):
                    bx, bz = slope_point(s + os, tile_t + 0.008)
                    add_cyl_bm(bm_bolts, 0.008, 0.012,
                               center=(bx, y + oy, bz), rot=rot, segs=8)
hull_tiles = add_obj("front_armour_tiles", bm_tiles, M_PAINT, (0, 0, 0), parent=hull)
hull_tile_bolts = add_obj("front_tile_bolts", bm_bolts, M_BOLT, (0, 0, 0), parent=hull)

# lower side skirts with handles and a muddy lower edge
skirt_prof = [(-2.20, 0.66), (2.53, 0.66), (2.08, 1.26), (-2.46, 1.26)]
for sgn, nm in ((1, "skirt_L"), (-1, "skirt_R")):
    bm = bmesh.new()
    add_prism_bm(bm, skirt_prof, 0.07, sgn * 1.745, bevel=0.018)
    add_box_bm(bm, (4.55, 0.066, 0.09), (0.08, sgn * 1.746, 0.71), bevel=0.008, mat_index=1)
    sk = add_obj(nm, bm, [M_PAINT, M_MUD], (0, 0, 0), parent=hull)
    # handles
    bm_h = bmesh.new()
    for i in range(6):
        hx = 2.02 - i * 0.76
        # staple handle: horizontal bar + two legs
        add_box_bm(bm_h, (0.30, 0.035, 0.035), (hx, sgn * 1.7825, 0.91), bevel=0.008)
        add_box_bm(bm_h, (0.035, 0.035, 0.10), (hx - 0.13, sgn * 1.7825, 0.96), bevel=0.006)
        add_box_bm(bm_h, (0.035, 0.035, 0.10), (hx + 0.13, sgn * 1.7825, 0.96), bevel=0.006)
    add_obj(nm + "_handles", bm_h, M_PAINT_W, (0, 0, 0), parent=sk)

# broad rounded-front fender housings integral with the lower nose
fender_prof = [(2.45, 1.08), (2.70, 1.06), (2.88, 0.99), (3.04, 0.90),
               (3.16, 0.82), (3.20, 0.72), (3.15, 0.60), (3.06, 0.55),
               (3.02, 0.55), (3.02, 0.72), (2.92, 0.91), (2.70, 1.02),
               (2.45, 1.01)]
for sgn, nm in ((1, "mudguard_L"), (-1, "mudguard_R")):
    bm = bmesh.new()
    add_prism_bm(bm, fender_prof, 0.72, sgn * 1.36, bevel=0.025)
    add_obj(nm, bm, M_PAINT, (0, 0, 0), parent=hull)
    # muddy recessed front opening below the rounded brow
    bm = bmesh.new()
    add_box_bm(bm, (0.035, 0.54, 0.17), (3.185, sgn * 1.36, 0.66), bevel=0.008, mat_index=0)
    for oy in (-0.14, 0.14):
        add_box_bm(bm, (0.025, 0.22, 0.13), (3.205, sgn * 1.36 + oy, 0.66),
                   bevel=0.006, mat_index=1)
    add_obj(nm + "_front", bm, [M_MUD, M_STEEL_D], (0, 0, 0), parent=hull)

# driver hatch (front left roof)
bm = bmesh.new()
add_cyl_bm(bm, 0.275, 0.13, center=(0, 0, 0.045), segs=24, bevel=0.012)
add_box_bm(bm, (0.30, 0.36, 0.055), (0.0, 0.0, 0.125), bevel=0.012)
driver_hatch = add_obj("driver_hatch", bm, M_PAINT, (1.12, 0.60, 2.02), parent=hull)

# engine deck grilles on the right front roof
bm = bmesh.new()
for gy in (-0.38, -0.78):
    add_box_bm(bm, (0.52, 0.30, 0.045), (1.20, gy, 2.03), bevel=0.01)
    for j in range(5):
        add_box_bm(bm, (0.025, 0.27, 0.025), (1.00 + j * 0.10, gy, 2.065), bevel=0.004)
engine_grilles = add_obj("engine_grilles", bm, M_STEEL_D, (0, 0, 0), parent=hull)

# rear troop-compartment roof vent grille
bm = bmesh.new()
add_box_bm(bm, (1.10, 0.90, 0.05), (-2.40, 0.0, 2.04), bevel=0.012)
for j in range(7):
    add_box_bm(bm, (0.98, 0.035, 0.030), (-2.40, -0.33 + j * 0.11, 2.075), bevel=0.006)
for sgn in (-1, 1):
    add_box_bm(bm, (0.22, 0.05, 0.06), (-2.40, sgn * 0.50, 2.05), bevel=0.012)
add_obj("rear_deck_grille", bm, M_STEEL_D, (0, 0, 0), parent=hull)

# rear ramp with door
ramp_prof = [(-3.30, 0.55), (-3.16, 0.55), (-3.14, 1.84), (-3.27, 1.87)]
bm = bmesh.new()
add_prism_bm(bm, ramp_prof, 1.82, 0.0, bevel=0.02)
ramp = add_obj("ramp", bm, M_PAINT, (0, 0, 0), parent=hull)
# two side-by-side circular hatches on the rear ramp, with seams, hinges and latches
DOOR_Z = 1.22
for sgn, tag in ((-1, "ramp_door"), (1, "ramp_hatch_L")):
    dy = sgn * 0.44
    bm = bmesh.new()
    add_yz_oval_bm(bm, dy, DOOR_Z, 0.415, 0.455, -3.312, -3.352, segs=36,
                   exponent=2.15, bevel=0.008, mat_index=0)
    add_yz_oval_bm(bm, dy, DOOR_Z, 0.435, 0.475, -3.307, -3.335, segs=36,
                   exponent=2.15, bevel=0.006, mat_index=1)
    for k in range(12):
        a = k * 2 * PI / 12
        add_cyl_bm(bm, 0.011, 0.016,
                   center=(-3.357, dy + 0.385 * math.cos(a), DOOR_Z + 0.425 * math.sin(a)),
                   rot=ROT_Y, segs=8, mat_index=2)
    for hz in (DOOR_Z - 0.28, DOOR_Z, DOOR_Z + 0.28):
        hy = dy - sgn * 0.415
        add_cyl_bm(bm, 0.024, 0.10, center=(-3.362, hy, hz), segs=10, mat_index=2)
        add_box_bm(bm, (0.030, 0.085, 0.048), (-3.360, hy + sgn * 0.04, hz),
                   bevel=0.005, mat_index=2)
    for hz in (DOOR_Z - 0.22, DOOR_Z + 0.22):
        add_box_bm(bm, (0.038, 0.14, 0.032), (-3.362, dy + sgn * 0.30, hz),
                   bevel=0.006, mat_index=2)
    add_obj(tag, bm, [M_PAINT, M_PAINT_W, M_STEEL_D], (0, 0, 0), parent=ramp)

# looped cable around the right-hand hatch
bm = bmesh.new()
cable_pts = []
for k in range(33):
    a = -0.35 * PI + k * (1.70 * PI / 32)
    cable_pts.append((-3.372, -0.44 + 0.47 * math.cos(a), DOOR_Z + 0.50 * math.sin(a)))
add_tube_bm(bm, cable_pts, 0.017, segs=10, mat_index=0)
add_box_bm(bm, (0.035, 0.07, 0.045), (-3.370, -0.44, DOOR_Z - 0.48),
           bevel=0.006, mat_index=1)
add_obj("ramp_cable", bm, [M_RUBBER, M_STEEL_D], (0, 0, 0), parent=ramp)
# ramp hardware: hinges, latch bar, mud band
bm = bmesh.new()
for z in (0.78, 1.64):
    for y in (-0.74, 0.74):
        add_cyl_bm(bm, 0.030, 0.16, center=(-3.32, y, z), rot=ROT_X, segs=10)
add_box_bm(bm, (0.04, 0.34, 0.035), (-3.33, 0.0, 1.06), bevel=0.008)
add_box_bm(bm, (0.05, 1.50, 0.16), (-3.31, 0.0, 0.63), bevel=0.01, mat_index=1)
add_obj("ramp_hardware", bm, [M_STEEL_D, M_MUD], (0, 0, 0), parent=ramp)

# box stowage flanking the ramp, protruding behind the hull with lights above
box_prof = [(-3.11, 0.88), (-3.33, 0.93), (-3.35, 1.64), (-3.30, 1.80), (-3.11, 1.80)]
for sgn, nm in ((1, "rear_box_L"), (-1, "rear_box_R")):
    bm = bmesh.new()
    add_prism_bm(bm, box_prof, 0.74, sgn * 1.34, bevel=0.020)
    # lower mud apron and inner hinge plates
    add_box_bm(bm, (0.24, 0.70, 0.20), (-3.22, sgn * 1.34, 0.80),
               bevel=0.012, mat_index=1)
    for hz in (1.06, 1.58):
        add_cyl_bm(bm, 0.026, 0.10, center=(-3.32, sgn * 1.00, hz), segs=10, mat_index=2)
    add_box_bm(bm, (0.035, 0.16, 0.030), (-3.35, sgn * 1.56, 1.24),
               bevel=0.006, mat_index=2)
    add_obj(nm, bm, [M_PAINT, M_MUD, M_STEEL_D], (0, 0, 0), parent=hull)
    # round tail light on top of each rear box
    bm = bmesh.new()
    add_cyl_bm(bm, 0.088, 0.11, center=(0, 0, 0), rot=ROT_Y, segs=20, bevel=0.012)
    rl = add_obj("rear_light_" + ("L" if sgn > 0 else "R"), bm,
                 M_STEEL_D, (-3.26, sgn * 1.34, 1.93), parent=hull)
    bm = bmesh.new()
    add_cyl_bm(bm, 0.062, 0.035, center=(-0.065, 0, 0), rot=ROT_Y, segs=18)
    add_obj("rear_light_" + ("L" if sgn > 0 else "R") + "_lens", bm,
            M_ORANGE, (-3.26, sgn * 1.34, 1.93), parent=rl)

# enclosed armoured headlight boxes with a hood and two diagonal round lamps
HL_POS = (2.34, 1.47, 1.64)
for sgn, nm in ((1, "headlight_L"), (-1, "headlight_R")):
    bm = bmesh.new()
    # dark recessed back plate and floor of the lamp well
    add_box_bm(bm, (0.035, 0.32, 0.27), (-0.125, 0, 0), bevel=0.008, mat_index=1)
    add_box_bm(bm, (0.24, 0.32, 0.032), (-0.005, 0, -0.125), bevel=0.008, mat_index=0)
    # heavy top hood with a forward visor that shades the lamps
    add_box_bm(bm, (0.29, 0.34, 0.044), (0.015, 0, 0.138), bevel=0.016, mat_index=0)
    add_box_bm(bm, (0.045, 0.34, 0.040), (0.138, 0, 0.118), bevel=0.010, mat_index=0)
    # tall outer shroud, rounded at the top, with a small mounting tab
    add_box_bm(bm, (0.29, 0.048, 0.32), (0.015, sgn * 0.168, 0.005), bevel=0.020, mat_index=0)
    add_box_bm(bm, (0.11, 0.065, 0.038), (-0.05, sgn * 0.168, 0.168), bevel=0.008, mat_index=0)
    # short inner side wall at the back only, leaving the inboard face open
    add_box_bm(bm, (0.12, 0.030, 0.27), (-0.07, -sgn * 0.158, 0.0), bevel=0.008, mat_index=0)
    hl = add_obj(nm, bm, [M_PAINT, M_STEEL_D], (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hull)
    # lower inboard white headlamp (~0.165 m across) with bezel, set inside the hood
    bm = bmesh.new()
    add_cyl_bm(bm, 0.088, 0.055, center=(0.032, -sgn * 0.050, -0.038),
               rot=ROT_Y, segs=24, bevel=0.008, mat_index=0)
    add_cyl_bm(bm, 0.073, 0.040, center=(0.055, -sgn * 0.050, -0.038),
               rot=ROT_Y, segs=24, mat_index=1)
    add_obj(nm + "_lens", bm, [M_PAINT_W, M_WHITE],
            (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hl)
    # upper outboard orange turn signal, slightly smaller
    bm = bmesh.new()
    add_cyl_bm(bm, 0.075, 0.052, center=(0.040, sgn * 0.055, 0.062),
               rot=ROT_Y, segs=22, bevel=0.008, mat_index=0)
    add_cyl_bm(bm, 0.062, 0.038, center=(0.062, sgn * 0.055, 0.062),
               rot=ROT_Y, segs=22, mat_index=1)
    add_obj(nm + "_orange", bm, [M_PAINT_W, M_ORANGE],
            (HL_POS[0], sgn * HL_POS[1], HL_POS[2]), parent=hl)

# four small towing eyes with hanging U-shaped shackles in two pairs on the nose
for idx, sy in ((1, -0.46), (2, -0.64), (3, 0.46), (4, 0.64)):
    bm = bmesh.new()
    add_box_bm(bm, (0.045, 0.055, 0.095), (-0.035, 0.0, 0.030), bevel=0.006, mat_index=0)
    add_ring_bm(bm, 0.040, 0.021, 0.030, center=(0.0, 0.0, 0.0), segs=16, mat_index=1)
    add_cyl_bm(bm, 0.012, 0.085, center=(0.012, 0.0, 0.0), rot=ROT_X, segs=10, mat_index=1)
    u_pts = [(0.018, 0.038, 0.0)]
    for k in range(13):
        a = PI * k / 12
        u_pts.append((0.018, 0.038 * math.cos(a), -0.075 - 0.038 * math.sin(a)))
    u_pts.append((0.018, -0.038, 0.0))
    add_tube_bm(bm, u_pts, 0.013, segs=10, mat_index=1)
    add_obj("shackle_%d" % idx, bm, [M_PAINT_D, M_STEEL_D],
            (3.14, sy, 0.80), parent=hull)

# ---------------- turret ----------------
TUR_X, TUR_Y, TUR_Z = -0.22, -0.12, 2.00
# turret geometry is built in local coordinates around its rotation axis
tur_prof = [(-1.70, 0.00), (0.75, 0.00), (0.98, 0.30), (0.78, 0.86),
            (-1.50, 0.86), (-1.70, 0.50)]
bm = bmesh.new()
add_prism_bm(bm, tur_prof, 1.68, 0.0, bevel=0.025)
# turret side cheeks / additional angular slabs
add_box_bm(bm, (1.80, 0.10, 0.54), (-0.32, 0.83, 0.48), bevel=0.02)
add_box_bm(bm, (1.80, 0.10, 0.54), (-0.32, -0.83, 0.48), bevel=0.02)
turret = add_obj("turret", bm, M_PAINT, (TUR_X, TUR_Y, TUR_Z), parent=hull)

# mantlet (part of turret)
bm = bmesh.new()
add_box_bm(bm, (0.42, 0.52, 0.34), (0, 0, 0), bevel=0.025)
add_obj("mantlet", bm, M_PAINT_D, (0.50, -0.12, 2.55), parent=turret)

# gun barrel, origin at trunnion
TRUNNION = (0.50, -0.12, 2.55)
bm = bmesh.new()
add_cyl_bm(bm, 0.036, 1.86, center=(1.03, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.055, 0.55, center=(0.30, 0, 0), rot=ROT_Y, segs=16, mat_index=1)
add_cyl_bm(bm, 0.062, 0.20, center=(2.06, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.068, 0.05, center=(1.98, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
add_cyl_bm(bm, 0.068, 0.05, center=(2.15, 0, 0), rot=ROT_Y, segs=16, mat_index=0)
gun_barrel = add_obj("gun_barrel", bm, [M_STEEL_D, M_PAINT_D], TRUNNION, parent=turret)

# raised boxy twin-TOW launcher folded against the left (+Y) turret side
LAUNCH_LOC = (-0.35, 0.99, 2.56)
bm = bmesh.new()
lprof = [(-0.46, -0.225), (0.36, -0.225), (0.45, -0.16),
         (0.47, 0.15), (0.39, 0.225), (-0.46, 0.225)]
add_prism_bm(bm, lprof, 0.44, 0.0, bevel=0.030)
# angled rear end plate with dark vertical ribs
add_box_bm(bm, (0.065, 0.46, 0.48), (-0.47, 0, 0), rot=rot_y(-10), bevel=0.014, mat_index=1)
for oy in (-0.14, -0.05, 0.05, 0.14):
    add_box_bm(bm, (0.025, 0.018, 0.43), (-0.505, oy, 0), rot=rot_y(-10), bevel=0.004, mat_index=1)
# raised hinge rib on the outer face and support arm down to the turret
add_box_bm(bm, (0.055, 0.045, 0.42), (0.22, 0.235, 0.0), bevel=0.014)
add_box_bm(bm, (0.68, 0.30, 0.09), (-0.02, -0.25, -0.22), bevel=0.015)
launcher = add_obj("launcher", bm, [M_PAINT, M_PAINT_D], LAUNCH_LOC, parent=turret)
# twin missile tube mouths in the angled rear plate
bm = bmesh.new()
for oy in (-0.095, 0.095):
    add_cyl_bm(bm, 0.075, 0.07, center=(-0.505, oy, 0), rot=ROT_Y, segs=18, mat_index=0)
    add_cyl_bm(bm, 0.053, 0.075, center=(-0.512, oy, 0), rot=ROT_Y, segs=16, mat_index=1)
add_obj("launcher_tubes", bm, [M_STEEL_D, M_RUBBER], LAUNCH_LOC, parent=launcher)
# separate upright rectangular TOW sight box with round optic at the forward upper corner
bm = bmesh.new()
add_box_bm(bm, (0.26, 0.32, 0.30), (0.45, 0.03, 0.20), bevel=0.018, mat_index=0)
add_box_bm(bm, (0.22, 0.28, 0.10), (0.45, 0.03, 0.06), bevel=0.012, mat_index=0)
add_cyl_bm(bm, 0.105, 0.05, center=(0.595, 0.03, 0.23), rot=ROT_Y, segs=22, mat_index=1)
add_cyl_bm(bm, 0.082, 0.055, center=(0.600, 0.03, 0.23), rot=ROT_Y, segs=22, mat_index=2)
add_obj("launcher_sight", bm, [M_PAINT, M_STEEL_D, M_RUBBER], LAUNCH_LOC, parent=launcher)

# taller rounded cylindrical rear commander's cupola (top at 2.97)
bm = bmesh.new()
add_cyl_bm(bm, 0.33, 0.14, center=(0, 0, 0.07), segs=28, bevel=0.014)
add_cyl_bm(bm, 0.29, 0.05, center=(0, 0, 0.165), segs=28, bevel=0.010)
add_cyl_bm(bm, 0.24, 0.025, center=(0, 0, 0.197), segs=24, bevel=0.006)
add_box_bm(bm, (0.07, 0.22, 0.10), (0.29, 0, 0.09), bevel=0.01, mat_index=1)
add_obj("commander_cupola", bm, [M_PAINT, M_GLASS], (-1.16, 0.14, 2.76), parent=turret)

# commander sight (top at 2.97)
bm = bmesh.new()
add_box_bm(bm, (0.36, 0.36, 0.13), (0, 0, 0.065), bevel=0.018)
add_cyl_bm(bm, 0.16, 0.08, center=(0, 0, 0.16), segs=20, bevel=0.01)
add_box_bm(bm, (0.06, 0.22, 0.10), (0.18, 0, 0.12), bevel=0.008, mat_index=1)
add_obj("commander_sight", bm, [M_PAINT, M_GLASS], (-0.52, 0.14, 2.75), parent=turret)

# commander / gunner hatches
bm = bmesh.new()
add_cyl_bm(bm, 0.25, 0.10, center=(0, 0, 0.04), segs=20, bevel=0.012)
add_obj("turret_hatch_1", bm, M_PAINT, (-1.16, -0.48, 2.86), parent=turret)
bm = bmesh.new()
add_cyl_bm(bm, 0.23, 0.10, center=(0, 0, 0.04), segs=20, bevel=0.012)
add_obj("turret_hatch_2", bm, M_PAINT, (-0.40, 0.46, 2.86), parent=turret)

# smoke grenade launchers at turret front (local to turret origin)
bm = bmesh.new()
for sgn in (-1, 1):
    for j in range(3):
        rot = Matrix.Rotation(math.radians(30), 4, 'Y') @ Matrix.Rotation(math.radians(sgn * 10), 4, 'Z')
        add_cyl_bm(bm, 0.043, 0.26,
                   center=(0.88 - TUR_X, sgn * (0.50 + j * 0.085), 2.64 - TUR_Z + 0.015 * j),
                   rot=rot, segs=12, mat_index=0)
    add_box_bm(bm, (0.14, 0.28, 0.16),
               (0.81 - TUR_X, sgn * 0.585, 2.58 - TUR_Z), bevel=0.012, mat_index=0)
add_obj("smoke_launchers", bm, M_STEEL_D, (TUR_X, TUR_Y, TUR_Z), parent=turret)

# rear stowage basket (local)
bm = bmesh.new()
add_box_bm(bm, (0.34, 1.20, 0.44), (-1.82, 0, 0.34), bevel=0.02)
for j in range(3):
    add_box_bm(bm, (0.36, 0.03, 0.46), (-1.82, -0.56 + j * 0.44, 0.34), bevel=0.005, mat_index=1)
add_obj("turret_stowage", bm, [M_CANVAS, M_PAINT_D], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# gunner sight box
bm = bmesh.new()
add_box_bm(bm, (0.28, 0.26, 0.22), (0, 0, 0.11), bevel=0.015)
add_box_bm(bm, (0.04, 0.18, 0.12), (0.13, 0, 0.12), bevel=0.006, mat_index=1)
add_obj("gunner_sight", bm, [M_PAINT, M_GLASS], (0.18, -0.48, 2.75), parent=turret)

# turret bolts, lifting eyes and side plates (local to turret)
bm_b = bmesh.new()
bm_p = bmesh.new()
for sgn in (-1, 1):
    sy = sgn * 0.855
    add_box_bm(bm_p, (1.55, 0.035, 0.50), (-0.32, sy, 0.48), bevel=0.012, mat_index=0)
    add_box_bm(bm_p, (0.16, 0.012, 0.10), (-0.75, sy + sgn * 0.022, 0.50), bevel=0.004, mat_index=1)
    for i in range(7):
        for zz in (0.32, 0.62):
            add_cyl_bm(bm_b, 0.016, 0.028, center=(-1.00 + i * 0.22, sy + sgn * 0.018, zz),
                       rot=ROT_X, segs=8)
    # lifting eyes on roof edge
    add_box_bm(bm_b, (0.05, 0.04, 0.14), (-1.42, sgn * 0.74, 0.90), bevel=0.01)
add_obj("turret_bolts", bm_b, M_STEEL_D, (TUR_X, TUR_Y, TUR_Z), parent=turret)
add_obj("turret_side_plates", bm_p, [M_PAINT, M_MARK], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# driver periscopes in front of the hatch
bm = bmesh.new()
for oy in (-0.16, 0.0, 0.16):
    add_box_bm(bm, (0.10, 0.11, 0.09), (0, oy, 0), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.025, 0.085, 0.06), (0.05, oy, 0.005), bevel=0.004, mat_index=1)
add_obj("driver_periscopes", bm, [M_PAINT, M_GLASS], (1.40, 0.62, 2.06), parent=hull)

# turret roof periscopes
bm = bmesh.new()
for (px, py, pz) in ((-0.18, -0.55, 0.88), (-1.20, -0.56, 0.88), (-0.10, 0.42, 0.88)):
    add_box_bm(bm, (0.12, 0.14, 0.09), (px, py, pz), bevel=0.012, mat_index=0)
    add_box_bm(bm, (0.025, 0.10, 0.055), (px + 0.06, py, pz + 0.005), bevel=0.004, mat_index=1)
add_obj("turret_periscopes", bm, [M_PAINT, M_GLASS], (TUR_X, TUR_Y, TUR_Z), parent=turret)

# antenna
ANT_POS = (-1.40, -0.62, 2.86)
bm = bmesh.new()
add_cyl_bm(bm, 0.035, 0.14, center=(0, 0, 0.07), segs=10)
add_cyl_bm(bm, 0.010, 1.45, center=(0, 0, 0.80), segs=8)
antenna = add_obj("antenna", bm, M_STEEL_D, ANT_POS, parent=turret)

# ---------------- running gear ----------------
WHEEL_X = [1.95, 1.17, 0.39, -0.39, -1.17, -1.95]

def build_wheel(name, x, y, is_left):
    bm = bmesh.new()
    # two rubber tyres
    for oy in (-0.145, 0.145):
        add_cyl_bm(bm, WHEEL_R, 0.135, center=(0, oy, 0), rot=ROT_X, segs=28, mat_index=0, bevel=0.022)
    # hub
    add_cyl_bm(bm, 0.19, 0.36, center=(0, 0, 0), rot=ROT_X, segs=22, mat_index=1, bevel=0.012)
    add_cyl_bm(bm, 0.10, 0.40, center=(0, 0, 0), rot=ROT_X, segs=18, mat_index=1, bevel=0.008)
    w = add_obj(name, bm, [M_RUBBER, M_PAINT_W], (x, y * TRACK_Y, WHEEL_Z), parent=hull)
    # hub bolts on the outer face
    bm = bmesh.new()
    yoff = 0.205 if is_left else -0.205
    for k in range(8):
        a = k * PI / 4
        add_cyl_bm(bm, 0.020, 0.03, center=(0.145 * math.cos(a), yoff, 0.145 * math.sin(a)),
                   rot=ROT_X, segs=8)
    add_obj(name + "_bolts", bm, M_STEEL_D, (x, y * TRACK_Y, WHEEL_Z), parent=w)
    return w

for i, wx in enumerate(WHEEL_X):
    build_wheel("wheel_L%d" % (i + 1), wx, 1, True)
    build_wheel("wheel_R%d" % (i + 1), wx, -1, False)

def build_sprocket(name, x, y, is_left):
    bm = bmesh.new()
    # open sprocket: toothed outer ring, hub and eight radial spokes
    add_ring_bm(bm, 0.315, 0.255, 0.36, segs=30, mat_index=0)
    add_cyl_bm(bm, 0.125, 0.42, center=(0, 0, 0), rot=ROT_X, segs=20, mat_index=0, bevel=0.010)
    add_cyl_bm(bm, 0.065, 0.48, center=(0, 0, 0), rot=ROT_X, segs=16, mat_index=0, bevel=0.006)
    for k in range(8):
        a = k * 2 * PI / 8 + PI / 8
        rot = Matrix.Rotation(a, 4, 'Y')
        add_box_bm(bm, (0.17, 0.07, 0.055),
                   (0.19 * math.cos(a), 0, 0.19 * math.sin(a)), rot=rot, bevel=0.008, mat_index=0)
    for k in range(14):
        a = k * 2 * PI / 14
        rot = Matrix.Rotation(a, 4, 'Y')
        add_box_bm(bm, (0.065, 0.38, 0.055),
                   (0.315 * math.cos(a), 0, 0.315 * math.sin(a)), rot=rot, bevel=0.006, mat_index=0)
    return add_obj(name, bm, M_STEEL_D, (x, y * TRACK_Y, SPR_Z), parent=hull)

def build_idler(name, x, y, is_left):
    bm = bmesh.new()
    add_cyl_bm(bm, IDL_R, 0.36, center=(0, 0, 0), rot=ROT_X, segs=28, mat_index=0, bevel=0.018)
    add_cyl_bm(bm, 0.16, 0.42, center=(0, 0, 0), rot=ROT_X, segs=20, mat_index=0, bevel=0.010)
    add_cyl_bm(bm, 0.075, 0.46, center=(0, 0, 0), rot=ROT_X, segs=14, mat_index=0, bevel=0.006)
    return add_obj(name, bm, M_STEEL_D, (x, y * TRACK_Y, IDL_Z), parent=hull)

build_sprocket("sprocket_L", SPR_X, 1, True)
build_sprocket("sprocket_R", SPR_X, -1, False)
build_idler("idler_L", IDL_X, 1, True)
build_idler("idler_R", IDL_X, -1, False)

# smooth tangent track loop around the road wheels, front idler and rear sprocket
R1 = WHEEL_R + 0.035          # track centreline radius on the road wheels
R_F = IDL_R + 0.030           # on the front idler
R_B = SPR_R - 0.010           # on the rear sprocket

def arc_pts(cx, cz, r, a0, a1, step=15.0):
    n = max(2, int(abs(a1 - a0) / abs(step)) + 1)
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def line_pts(p0, p1, n=3):
    return [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n)
            for i in range(1, n)]

def ext_tangents(c1, r1, c2, r2):
    """Return (upper, lower) outward-normal angles of the external tangents."""
    dx, dz = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dz)
    base = math.degrees(math.atan2(dz, dx))
    off = math.degrees(math.acos((r1 - r2) / d))
    a, b = base + off, base - off
    return (a, b) if math.sin(math.radians(a)) > 0 else (b, a)

def tp(c, r, a):
    return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))

W1, W6 = (WHEEL_X[0], WHEEL_Z), (WHEEL_X[-1], WHEEL_Z)
F, B = (IDL_X, IDL_Z), (SPR_X, SPR_Z)
aF_up, aF_lo = ext_tangents(W1, R1, F, R_F)
aB_up, aB_lo = ext_tangents(W6, R1, B, R_B)
aB_lo_w = aB_lo - 360.0 if aB_lo > 180.0 else aB_lo

track_loop = []
track_loop += arc_pts(W1[0], W1[1], R1, aF_lo, -90.0, step=-12.0)
track_loop += [(W6[0], W6[1] - R1)]
track_loop += arc_pts(W6[0], W6[1], R1, -90.0, aB_lo_w, step=-12.0)
track_loop += line_pts(tp(W6, R1, aB_lo), tp(B, R_B, aB_lo))
track_loop += arc_pts(B[0], B[1], R_B, aB_lo, aB_up, step=-12.0)
track_loop += line_pts(tp(B, R_B, aB_up), tp(W6, R1, aB_up))
track_loop += arc_pts(W6[0], W6[1], R1, aB_up, 90.0, step=12.0)
track_loop += [(W1[0], W1[1] + R1)]
track_loop += arc_pts(W1[0], W1[1], R1, 90.0, aF_up, step=12.0)
track_loop += line_pts(tp(W1, R1, aF_up), tp(F, R_F, aF_up))
track_loop += arc_pts(F[0], F[1], R_F, aF_up, aF_lo, step=-12.0)
track_loop += line_pts(tp(F, R_F, aF_lo), tp(W1, R1, aF_lo))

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
    return add_obj(name, bm, [M_TRACK, M_MUD], (0, 0, 0), parent=hull)

track_L = build_track("track_L", 1, True)
track_R = build_track("track_R", -1, False)

# ---------------- image UV mapping ----------------
PAINT_MATS = {M_PAINT.name, M_PAINT_D.name, M_PAINT_W.name, M_MUD.name,
              M_CANVAS.name, M_MARK.name, M_BOLT.name}

def assign_uvs():
    bpy.context.view_layer.update()
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        me = ob.data
        names = {m.name for m in me.materials if m}
        if not (names & (PAINT_MATS | {"rubber", "track_dusty", "steel_dark", "bare_steel"})):
            continue
        uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
        mw = ob.matrix_world
        wco = [mw @ v.co for v in me.vertices]
        tile = 0
        if names & {"rubber"} and "_" in ob.name and ob.name[-1].isdigit():
            tile = (int(ob.name[-1]) - 1 + (0 if "_L" in ob.name else 4)) % 8
        tx, ty = tile % 4, tile // 4
        for poly in me.polygons:
            p0, p1, p2 = wco[poly.vertices[0]], wco[poly.vertices[1]], wco[poly.vertices[2]]
            n = (p1 - p0).cross(p2 - p0)
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            cx = sum(wco[i].x for i in poly.vertices) / len(poly.vertices)
            cy = sum(wco[i].y for i in poly.vertices) / len(poly.vertices)
            cz = sum(wco[i].z for i in poly.vertices) / len(poly.vertices)
            for li in poly.loop_indices:
                v = wco[me.loops[li].vertex_index]
                if "rubber" in names:
                    lx = (v.x - ob.location.x) / (2.0 * WHEEL_R)
                    lz = (v.z - ob.location.z) / (2.0 * WHEEL_R)
                    u = (tx + 0.04 + 0.92 * (lx + 0.5)) / 4.0
                    vv = (ty + 0.04 + 0.92 * (lz + 0.5)) / 2.0
                elif "track_dusty" in names:
                    u = (v.x + 3.3) / 6.6
                    vv = v.z / 1.3
                elif names & {"steel_dark", "bare_steel"}:
                    if az >= max(ax, ay):
                        u, vv = v.x * 1.1 % 1.0, v.y * 1.1 % 1.0
                    elif ax >= ay:
                        u, vv = v.y * 1.1 % 1.0, v.z * 1.1 % 1.0
                    else:
                        u, vv = v.x * 1.1 % 1.0, v.z * 1.1 % 1.0
                else:
                    if az >= max(ax, ay):
                        u = (v.x + 3.3) / 6.6
                        vv = 0.5 + (v.y + 1.8) / 3.6 * 0.5
                    elif ax >= ay:
                        u = ((v.y + 1.8) / 3.6) * 0.25
                        if cx < 0.0:
                            u += 0.25
                        vv = (v.z / 3.0) * 0.45
                    else:
                        u = 0.5 + (v.x + 3.3) / 6.6 * 0.5
                        vv = (v.z / 3.0) * 0.45
                uv.data[li].uv = (min(max(u, 0.0005), 0.9995),
                                  min(max(vv, 0.0005), 0.9995))

assign_uvs()

# ---------------- export ----------------
bpy.ops.export_scene.gltf(filepath="vehicle.glb", export_format='GLB', export_apply=True)
print("BUILD DONE objects:", len(bpy.data.objects))

```