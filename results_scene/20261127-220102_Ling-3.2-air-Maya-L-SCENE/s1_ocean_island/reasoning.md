The user wants a complete TypeScript + Three.js scene: ocean with Gerstner waves in vertex shader, boat with physics following waves, island with palms (instanced leaves), sky, sun, fog, tone mapping, camera at (35,12,35) looking at (0,2,0).

Key requirements:
- Ocean 400x400 units, vertex shader animated, ≥3 directional waves, crest-to-trough 0.5–2 units.
- Expose `__ocean = { heightAt(x,z,t), time() }` matching the shader.
- Boat: primitives, ≥3 meshes in Group, at ~(12,0,14), stays within 25 units of origin, height follows water, pitch/roll from wave slope. Cast shadows. Expose `__boat`.
- Island: 30–50 across, peak 5–15, vertex colors, receive shadows, expose `__island`.
- Palms: ≥5, curved trunk, crown of leaves, ALL leaves in ONE InstancedMesh with ≥30 instances, sway via matrix updates every frame, expose `__leaves`.
- Sky: gradient dome or Sky addon, visible sun, DirectionalLight matching, shadows, expose `__sun`, hemisphere/ambient fill.
- scene.fog, ACESFilmic tone mapping, sRGB.
- Camera exactly (35,12,35) looking at (0,2,0). OrbitControls allowed.
- Ocean grid ≤256x256 segments, shadow ≤2048.

Let me plan the wave function. Use Gerstner waves:

```
heightAt(x, z, t) = sum over waves of (A * sin(dot(D, (x,z)) * k + t * s))
```

Maybe use Gerstner with horizontal displacement ignored for height (as stated: "for Gerstner waves ignore the small horizontal shift"). So height = sum A_i * sin(k_i * dot(dir_i, p) + t * w_i). That's simple and matches easily.

Waves: 4 waves with directions, wavelengths, speeds, amplitudes. Crest-to-trough about 0.5–2 units total height — sum of amplitudes maybe ~1.2 total.

Let's define:
- w1: dir (1, 0.3), wavelength 30, amplitude 0.55, speed 1.1
- w2: dir (-0.7, 1), wavelength 18, amplitude 0.35, speed 1.4
- w3: dir (0.2, -1), wavelength 9, amplitude 0.2, speed 2.0
- w4: dir (-1, -0.4), wavelength 5, amplitude 0.1, speed 2.6

Sum amplitudes = 1.2, crest-to-trough ~2.4 max when aligned; typical ~1.2. That's fine — "crest-to-trough height about 0.5 to 2 units" — typical visible amplitude should be in that range. Maybe reduce: amplitudes 0.5, 0.3, 0.18, 0.08.

Shader: implement the same sum in GLSL. Normal via analytic derivative.

For the shader, I need a uniform for time. And the JS side must compute identical heights.

Also foam near shore: compute distance to island center; foam factor based on depth approx = -height... Actually simpler: foam based on wave height crest (height/amplitude near max) plus shore proximity (distance from island center < some radius and water height near 0). I can pass world position and compute foam = smoothstep on crest + shore mask.

Water color: deep color, shallow color, fresnel with sky color, sun specular.

Sky: I could use the Sky addon but it requires sun uniform setup; simpler to make a gradient sky dome shader with a sun disc. The requirement says "a gradient sky dome or the Sky addon". I'll do a custom gradient sky dome with sun disc glow — fewer moving parts, and matches sun direction. Actually the Sky addon is nice and realistic. But custom gradient dome is easier to guarantee no errors and matching sun. I'll do custom: sphere with BackSide, gradient from horizon to zenith, sun disc + glow based on dot with sun dir.

Lighting: DirectionalLight with position = sunDir * distance, castShadow, shadow camera orthographic covering ~±40 units. Hemisphere light.

Fog: scene.fog = new THREE.Fog(horizonColor, 100, 350). Ocean shader must handle fog manually since ShaderMaterial doesn't apply fog automatically — either include fog chunks or set fog: false and blend in shader. I'll include fog manually: compute fogFactor in fragment and mix with fog color. Need fogColor uniform updated from scene.fog, or just hardcode matching values.

Renderer: ACESFilmicToneMapping, outputColorSpace = SRGBColorSpace.

Ocean geometry: PlaneGeometry(400, 400, 256, 256) rotated -PI/2, or better keep as plane and displace in shader. I'll use PlaneGeometry and rotate mesh; in shader use position.x and position.y (plane local) as x,z? Easier: rotate geometry so vertices are in XZ plane: geometry.rotateX(-Math.PI/2). Then position attribute has x, z. In vertex shader use world position... Use modelMatrix to get world pos. Ocean at origin, no transform besides geometry rotation, so position == world.

I'll write vertex shader:

```
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vCrest;

// wave params as consts in GLSL
```

Better: pass waves as uniform arrays or hardcode in both GLSL and JS from one shared definition. I'll hardcode in a shared JS array and generate GLSL string via template. That keeps them in sync.

Define waves array in JS:

```ts
const WAVES = [
  { dir: new THREE.Vector2(1, 0.35).normalize(), amp: 0.55, len: 34, speed: 1.15 },
  ...
];
```

GLSL generation:

```glsl
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  h += A0 * sin(dot(D0, p) * K0 + t * W0);
  ...
  return h;
}
vec3 waveNormal(vec2 p, float t) { ... derivative ... }
```

JS heightAt uses same constants.

K = 2π/len, W = speed (angular frequency), phase speed: ω = sqrt(g*k) for realism? Just pick speeds.

Foam near shore: in fragment, compute dist = length(vWorldPos.xz); shore foam when dist < islandRadius+something and near waterline. But island height varies; approximate: foam when dist < 38 and wave height near 0? Simpler: foamBand = smoothstep(46.0, 30.0, dist) * something plus crest foam: foamCrest = smoothstep(0.55, 0.9, vCrest) where vCrest = h / maxAmp. Combine.

Actually a nicer shore foam: use shallow factor = smoothstep over distance, and multiply by noise to make it streaky. Add a simple hash noise in shader.

Boat: build a nice stylized boat:
- Hull: use a shaped geometry. Options: LatheGeometry, or extruded shape, or custom BufferGeometry. Simplest good-looking: a hull from a scaled/modified box or a "capsule-ish" shape. I could build hull via a few boxes: main hull box with beveled look using a CylinderGeometry rotated? Let me think.

A nice approach: hull from `THREE.CapsuleGeometry` scaled (flattened) — a capsule lying horizontal, scaled y down, gives a rounded hull. Then a deck: a slightly smaller flattened box or another capsule. Add rim/gunwale: torus scaled? Or a "cockpit" box, mast: cylinder, sail: custom triangle BufferGeometry or a plane shaped as triangle. Add a small cabin box.

Let me design:
- Hull: CapsuleGeometry(radius 0.9, length 2.6, ...) rotated to lie along Z (or X), scaled (1, 0.55, 1) so it's a rounded boat hull. Length ~4 units: capsule radius 0.85, cylinder length 2.3 → total length 2.3+1.7 = 4.0. Good.
- Deck: flattened box on top: BoxGeometry(1.5, 0.15, 3.4), slightly above hull top, or a scaled capsule. Maybe use another capsule scaled flatter, wooden color.
- Gunwale trim: TorusGeometry? Could skip.
- Cabin: BoxGeometry(1.1, 0.7, 1.2) with slightly lighter wood.
- Mast: CylinderGeometry(0.06, 0.09, 3.2) at z ~ 0.4.
- Boom: thin cylinder.
- Sail: triangle via BufferGeometry with BufferGeometry positions, double side, off-white. Main sail triangle behind mast, maybe a jib triangle in front.
- Maybe a small flag.

Position boat at (12, 0, 14). Group `boat`, add all meshes, castShadow true for each.

Boat motion per frame:
```
const t = ocean.time();
const x = boat.position.x, z = boat.position.z;
const h = heightAt(x, z, t);
const hF = heightAt(x, z + 1.2, t); // forward (boat faces +z? depends orientation)
const hB = heightAt(x, z - 1.2, t);
const hR = heightAt(x + 1.2, z, t);
const hL = heightAt(x - 1.2, z, t);
boat.position.y = h + offset;
boat.rotation.z? pitch = atan2(hF - hB, 2.2); roll = atan2(hR - hL, 2.2);
```
Need boat orientation: if boat forward is +z (after rotating group maybe), pitch around x-axis = atan2(hF - hB, dist). Roll around z. Add slight bobbing offset and smoothing (lerp) to avoid jitter. Also slow drift: give boat a gentle circular drift or slow wander, keep within 25 units of origin. Boat starts at (12,14): distance ~18.4. Keep drift small, e.g., drift velocity that reverses near radius 22. Or just a slow sinusoidal drift around its anchor: pos = anchor + small circular motion (radius 1.5, period ~40s). That keeps it well within bounds. Good.

Also boat yaw slowly? Keep heading fixed, maybe slight yaw sway.

Island: procedural. Use a radial-based heightfield geometry: CircleGeometry or a custom grid disc. Better: use PlaneGeometry(60,60, 96, 96) displaced by island height function, then maybe discard? A disc shape is nicer: use a polar grid custom BufferGeometry, or simply use a PlaneGeometry and clamp/fade heights to 0 and use alpha? Simplest robust: radial geometry.

Alternative: use a high-segment CircleGeometry(radius 30, 128 segments, ...)? CircleGeometry is a fan — only radial segments, not enough ring resolution. Better to generate a custom polar grid: rings × sectors, e.g., 48 rings, 96 sectors → ~4600 verts, fine. Compute height h(r, θ) with noise, vertex colors by height: sand near water level, grass mid, rock high, plus underwater sand color below 0.

Island height function: 
```
h = peak * falloff(r) * (1 + noise variation)
falloff = smoothstep... 
```
Use simple value noise implemented in JS (deterministic with seeded hash). Implement small noise: hash from integer coords, smooth interpolation, fbm with 3-4 octaves.

Height: base cone: `h = maxH * (1 - (r/R)^2)^1.5` plus noise * mask. Ensure peak 5–15: maxH ~ 9–12. R ~ 22 (diameter 44 across? "about 30 to 50 units across" — radius 20-25 → diameter 40-50). Use R = 22, peak ~10. Slope into sea: extend underwater skirt: for r slightly beyond R, h goes negative to -3 to avoid a cliff edge — the plane edge... With polar grid ending at r = R, the edge is a vertical cut. To hide, extend radius to 34 and for r > 24 let h fall to -4 smoothly. The water plane is opaque-ish; underwater part visible through? Water is opaque (no transparency needed, maybe slight). Make water opaque, so underwater skirt hidden below surface mostly. But at shoreline the intersection will be visible — fine, island slopes into the sea.

Vertex colors: 
- h < 0.3: sand (0.85, 0.78, 0.58) — beach.
- 0.3–0.6: blend sand→grass.
- grass: (0.35, 0.55, 0.25) vary with noise.
- high > 7: rock (0.45, 0.44, 0.42).
Add slight noise variation.

Material: MeshStandardMaterial with vertexColors, roughness 0.9. Receives shadows.

Palm trees: ≥5 palms. Each palm: curved trunk (series of segments — can be a single geometry bent, or TubeGeometry along a curve) and crown of leaves. Leaves: ONE InstancedMesh with ≥30 instances total (e.g., 5 palms × 7 leaves = 35 instances, plus maybe coconuts? no, leaves only). Each leaf: a plane (or elongated diamond shape) geometry — make a custom leaf shape: use PlaneGeometry(0.35, 2.2, 1, 6) bent along its length and tapered by scaling vertices, or build a simple leaflet: two triangles forming a drooping blade. Better visual: a "palm frond" shape — elongated plane with slight V fold (center ridge), curved downward. Build via PlaneGeometry(0.5, 2.4, 1, 8), displace: fold along center (x offset by |x|?), curve downward along length, taper width toward tip.

For instancing with per-instance sway: each frame update instance matrices: compose matrix from palm position, leaf angle (azimuth + sway), tilt, and droop. Also trunk sway? Leaves sway is the requirement; trunk static fine.

Leaf geometry: make frond pointing along +Z or +Y? Let's make frond extend along +Y in local space then orient. Easier: frond along +Z (pointing outward), with base at origin. Build geometry: PlaneGeometry(width=0.5, height=2.4, widthSegs=1, heightSegs=8) then rotateX so it lies along +Z... PlaneGeometry lies in XY facing +Z. I'll construct manually: for i in 0..N along length, z = i*seg, y = droop curve: y = -0.35*(z/2.4)^2 * 2.4? Let's param t in [0,1]: z = t*L; y = L*(0.35*t - 0.75*t*t)? gives rise then droop. Actually palm fronds arc upward then droop. y = L*(0.45*t - 0.9*t*t) → at t=1, y = -0.45L. Good. Width taper: w(t) = W * (1 - t*0.8) * (smoothstep at base 0? small at t=0: multiply by smoothstep(0,0.15,t)). Fold: x offset for two halves? For a V-fold, shift z? A fold means the two sides of the leaf go back/forward in z relative to center: zOffset = |x| * fold. So vertex z += |x| * foldAmount. That creates a ridge. 

Colors: single material green; per-instance color variation via setColorAt for variety. InstancedMesh with MeshStandardMaterial, vertexColors off, instanceColor used. Also DoubleSide.

Leaf shadows: castShadow true on instanced mesh (supported).

Palm placement: on island where height > 1.2 and slope low; pick 5-7 positions with fixed angles/radii. Compute island height function in JS to place trunk base at h. Trunk: curved — use CatmullRomCurve3 with 4 points bending, TubeGeometry(radius 0.12, radialSeg 6, tubularSeg 12). Slight lean. Trunk material brown.

Leaves per palm: 7-8 fronds at top, each rotated around Y at various angles, tilted. Also 2-3 newer upright fronds.

Update per frame: for each leaf instance, recompute matrix with sway angle = sin(t*1.3 + phase) * 0.06 etc. Precompute per-leaf base data (palm pos, top point, azimuth, tilt, scale, phase, speed).

Also need palm tops to match trunk tops.

Sun/sky: sun direction: choose elevation ~35°, azimuth so it lights scene nicely and is visible from camera at (35,12,35) looking toward origin — camera looks toward -x,-z direction; sun roughly opposite so it's in view? If sun is behind the island from camera, we get backlit scene with specular glitter — pretty. Let sun be at azimuth ~ from (-0.5, 0.5, -0.7) direction... The specular on water: camera looks across water; sun in front gives glitter path. Place sun direction normalize(vec3(-0.55, 0.42, -0.72))? Elevation asin(0.42)≈25°. Let me pick sunDir = new THREE.Vector3(-0.45, 0.5, -0.62).normalize() roughly.

Sky dome: SphereGeometry(600) BackSide ShaderMaterial: gradient: zenith color, horizon color, plus sun disc: pow(max(dot(dir, sunDir),0), 800) * sunColor + glow pow(...,8)*0.3. Also fog shouldn't affect sky (fog: false).

Fog: color should match horizon color, e.g., 0xcfe5ee or a warm haze. Fog near 120, far 420 (ocean is 400 wide, half-diagonal ~283; far edge at 200 + camera... fog far 400+). Camera at (35,12,35) distance to far ocean edge ~ up to ~250. Set fog 150 → 420.

Ocean fragment shader: 
- normal from vertex (vNormal), plus maybe detail normal perturbation from a second noise for sparkle — optional; keep analytic normals which are decent.
- view dir, fresnel = pow(1 - max(dot(n, v),0), 5) *0.8 + 0.04? standard F0 0.02.
- reflection color: sky gradient function replicated in shader (compute sky color for reflected dir) — cheap: reflect view about normal, sky gradient.
- water body color: mix shallow/deep by fresnel? Usually: base water color by depth; here shallow color when foam/shore. Combine: col = mix(deepColor, shallowColor, shallowFactor); col = mix(col, skyRef, fresnel); add specular: spec = pow(max(dot(reflect(-sunDir... actually Blinn: half vector), 0), shininess) * sunColor * big.
- foam: crest foam + shore foam, white-ish color, added where foamFactor.
- Apply fog manually: fogFactor = smoothstep(near, far, dist(cameraPos, worldPos)); mix(col, fogColor, f).

Also water should receive shadows? A ShaderMaterial receiving shadows requires including shadowmap chunks — doable: include `#include <shadowmap_pars_fragment>` etc. That complicates. Skip shadows on water (fine; island shadow on water would be nice but optional). Keep water unshadowed, it's fine.

Shadows: DirectionalLight castShadow, shadow.mapSize 2048, camera left/right/top/bottom ±45, near 1 far 200, bias -0.0005. Island receives, boat casts, palms cast.

Renderer: antialias true, setPixelRatio min(devicePixelRatio, 2).

Camera: PerspectiveCamera(55, aspect, 0.1, 1200), position (35,12,35), lookAt(0,2,0). OrbitControls: enabled, target (0,2,0), but "do not move by themselves" — set controls.target and enableDamping maybe; but requirement says keep view; OrbitControls allowed if start there. I'll include OrbitControls with damping, autoRotate false. Also update controls in loop. But careful: with damping, user interaction only. Fine. Actually, do I need OrbitControls import? It's allowed. I'll add it for interactivity but ensure initial position exact. Hmm — risk: OrbitControls modifies camera on update? No, only when user interacts (or damping inertia). Safe. But to be safe regarding "keep this view", I'll include controls but not autoRotate. Good.

Water time uniform vs wave time: expose time() returning the wave time in seconds that the shader uses. I'll maintain `waveTime += dt` (elapsed), set uniform uTime = waveTime, and JS heightAt uses same t. Keep time starting at 0.

heightAt must match shader: implement JS function using same constants.

GLSL generation: build the wave sum string from WAVES array:

```
const waveGLSL = WAVES.map((w,i)=>`h += ${w.amp.toFixed(5)} * sin(dot(vec2(${dx}, ${dz}), p) * ${k} + t * ${wSpeed});`).join('\n')
```

Normal: compute derivative analytically:
dh/dx = sum A*k*dx*cos(phase), dh/dz similarly. Normal = normalize(vec3(-dhdx, 1, -dhdz)).

Vertex shader computes h and normal, passes world pos, normal, crest factor (h / totalAmp normalized), maybe shallow factor computed in fragment.

Also Gerstner horizontal shift ignored — pure sine waves. Good, simpler and matches.

Ocean geometry segments: 256x256 on 400x400 → vertex spacing 1.5625. Smallest wavelength 5–6 → ~3.5 vertices per wavelength — too coarse for proper rendering of small waves. Make smallest wavelength ~14–20 with segments 256: spacing 1.56, wavelength 16 → ~10 verts per wave, fine. So waves: λ = 40, 23, 13, 7? With 256 segments spacing=1.5625; λ=7 gives 4.5 verts/wave — aliasing. Instead keep smallest λ ≥ 12. Use 4 waves: λ 46 (amp .5), 27 (.35), 15 (.22), 9 (.07)? The 9 is too small. The requirement: at least 3 directional waves, clearly visible crest-to-trough 0.5–2 units. Total amplitude sum: 0.5+0.32+0.18+0.1 = 1.1 → crest-to-trough up to 2.2, typical ~1.1. Good.

Actually I can also add small normal detail in fragment (procedural noise normal perturb) for close-up richness without geometry. Nice: perturb normal with a moving noise derivative. Optional; adds polish. I'll add a cheap analytic-ish detail using sin-based ripples: two moving sine perturbation directions for normal only. Cheap and pretty.

Ocean grid: use PlaneGeometry(400,400,220,220)? Must be ≤256. Use 200x200 segments (40k verts, 80k tris — fine). Hmm "keep the ocean grid at or below 256 x 256 segments" — 220 is fine. I'll use 256? 256x256 = 65k verts fine on mid GPU. Use 220 to be safe. Actually more segments = smoother waves; 256 max allowed. I'll use 256.

Boat within 25 units of origin: anchor (12,14) dist 18.4; drift radius ≤ 3 → max 21.4. Good.

Boat orientation: make forward along +Z? Boat heading from anchor to... whatever; let's face the island-ish or random heading 30°. Pitch/roll computed in local axes: I'll compute slope along boat's local forward and right using its yaw. Simpler: compute gradient of height at boat pos: g = (dh/dx, dh/dz) via finite differences (sample at x±d, z±d). Then pitch = atan(g·forward), roll = atan(g·right)... Let me do: forward vector f = (sin(yaw), 0, cos(yaw)) (local +Z mapped). right = (cos(yaw), 0, -sin(yaw)). pitch angle = atan2(dot(g, f), 1), roll = atan2(dot(g, r), 1). Set boat.rotation order 'YXZ', rotation.y = yaw + sway, rotation.x = pitch (if forward is +Z, pitching forward = rotation.x positive when bow down? For +Z forward, rotating around +X by positive angle pitches +Z downward? Rotation about X: +Z goes toward -Y for positive angle? Let's check: R_x(θ): y' = y cosθ - z sinθ, z' = y sinθ + z cosθ. Point (0,0,1) → (0, -sinθ, cosθ). So positive θ pitches nose down. If nose at +Z and water higher in front (hF>hB), nose should go up: rotation.x = atan2(hB-hF? ... g·f = dh/d along forward. If forward slope positive (water higher ahead), nose up → rotation.x negative. So rotation.x = -atan(dot(g,f)). Similarly right r = (cos yaw, 0, -sin yaw)? For yaw rotation about Y: local +X maps to (cos yaw, 0, -sin yaw). Yes. If right slope positive (higher to the right), boat rolls left (negative roll about Z): rotation.z = +atan(dot(g,r))? Rotation about Z: +X → (cosθ, sinθ,0): positive θ raises right side. If water higher on right, boat's right should be higher: rotation.z = atan(dot(g, r)). Yes.

Boat offset: constant 0.05 or so.

Also dampen: lerp current pitch/roll toward target with smoothing factor for stability.

Island geometry: polar grid custom. Write function buildIslandGeometry(): rings R=... Let me write:

```ts
const radialSegs = 96, ringSegs = 40;
positions, colors, indices.
for i in 0..ringSegs: r = (i/ringSegs)^1.15 * islandRadius (34)  // more density near center? Actually more near shore. Use r = maxR * pow(i/ringSegs, 1.3)
 for j in 0..radialSegs: θ = j/radialSegs*2π
   h = islandHeight(r, θ)
   color by h + noise
```
Center vertex duplicated across j=0 and j=radialSegs — fine (seam at θ=0, hidden? it would create a seam line of duplicated verts but same positions — no visible gap since triangles connect consistently if I treat j wrap carefully: use j in 0..radialSegs inclusive and indices wrap j+1 % radialSegs... With duplicated seam vertices, triangles between j=radialSegs-1 and radialSegs exist; fine.)

islandHeight(r, θ):
```
const R = 24; // main island radius
let base = 12 * Math.pow(Math.max(0, 1 - (r/R)**2), 1.6); // cone-ish
base += noise2(r*0.08, θ stuff)*... 
```
Add angular noise to vary radius: effectiveR = r + (fbm(cosθ*..) ... simpler: n = fbm(θ*3, r*0.05)*3; h = base*(0.8+0.4*noise) - ... Also ensure h→ below 0 for r>26: for r>26, subtract: h -= smoothstep(26, 34, r)*5. So edge at -5 underwater. Also add a tiny underwater shelf: base underwater = -2.5 - smoothstep stuff. Actually base formula already gives 0 at r=R=24; beyond, we need negative: h = base - smoothstep(23, 30, r) * 4.5 → at r=30, -4.5, continues to r=34 edge at -4.5. Water opaque so edge invisible mostly. Good.

Peak: 12 * (0.8..1.2) ≈ 9.6–14.4 → within 5–15. 

Noise: implement value noise with hash:

```ts
function hash2(x: number, y: number) { const s = Math.sin(x*127.1 + y*311.7)*43758.5453; return s - Math.floor(s); }
function vnoise(x,y){ bilinear smoothstep interpolation of hash at integer corners }
function fbm(x,y){ 4 octaves }
```

For θ continuity, sample noise on circle: use (cosθ*scale + seed, sinθ*scale + r*scale2)? To be continuous in θ, sample noise at (Math.cos(θ)*1.5+5, Math.sin(θ)*1.5+5) mixed with r. e.g., n = fbm(cosθ*2 + 10, sinθ*2 + r*0.08). That's continuous around θ. Good.

Vertex color function(h, x, z):
```
sand = (0.87, 0.80, 0.62); grass = (0.32, 0.52, 0.24); rock = (0.5,0.48,0.45); deepSand = (0.6,0.58,0.45)
t = noise variation
if h < 0.25: mix(deepSand, sand, clamp(h/0.25... for underwater h<0 use deepSand lighter)
...
```
Simplest: 
```
c = sand
if h > 0.5: mix toward grass by smoothstep(0.5, 1.5, h)
if h > 6.5: mix toward rock by smoothstep(6.5, 9.5, h)
underwater h<0.2: mix toward wetSand/deeper.
multiply by (0.92+0.16*noise)
```

Palm positions: choose angles [10°, 75°, 150°, 210°, 285°, 330°] with r 8–16; compute h; keep if h>1.5 else adjust. Compute programmatically: iterate candidates, pick 6 spots. Ensure on camera side too — all around fine.

Leaves InstancedMesh: count = palms * leavesPerPalm. leavesPerPalm = 8 → 48 instances ≥30. 

Leaf update: for each leaf i: 
```
az = baseAz + sin(t*swaySpeed + phase)*swayAmp
tilt = baseTilt + sin(t*swaySpeed*0.9+phase*1.7)*swayAmp2
compose: position = palmTop (plus small offset along leaf dir?), quaternion from Euler(tilt, az, roll?, order 'YXZ'?) 
```
Frond geometry extends along +Z from origin, arcing down. Set orientation: rotate around Y by az, then tilt around X? If frond along +Z, tilting upward = rotate about X negative... Let me define leaf local: length along +Z, droop in -Y via curve. Orientation: start identity (frond pointing +Z horizontal with droop). Apply rotateY(azimuth) then rotateX(-elevation). Use Euler(elevation? ...) I'll compose matrix via makeRotationY(az).multiply(makeRotationX(-elev)) then setPosition(top). Plus scale variation. Sway modifies az slightly and elev slightly.

Per-instance color: greens varying.

Trunk: TubeGeometry along curve from base (x, h-0.2, z) to top with lean. Coconut: small spheres? Optional — 3 brown spheres per palm at top, as regular meshes (few, fine) — adds charm. But more meshes = fine.

Sail: build BufferGeometry triangle: main sail vertices: (0, 0, 0) mast base? Let me place mast at z=+0.2 relative boat center. Mast top at y=3.0. Main sail: triangle from (0.05, 0.7, 0.25) to (0.05, 2.9, 0.25) to (-0.15? ...) hmm sail behind mast: boom extends toward -Z. Sail triangle: top at mast top (0, 2.9, 0.15), bottom-front at mast base (0, 0.65, 0.15), clew at (-0.95? ...) Actually boom horizontal along -Z at y 0.75: clew at (0, 0.75, -1.6). Triangle: mastTop(0,2.95,0.15), mastBase(0,0.7,0.15), clew(0,0.75,-1.55). Slight belly: add mid vertex with z offset... keep flat triangle, double side, slight rotation for style. Jib in front: triangle (0,2.5,0.35), (0,0.75,0.35), (0,0.8,1.7). Add slight camber by adding middle vertices offset in x by 0.12. Two triangles each sail? Use geometry with 2 triangles (quad-ish) for camber: sail as 3-vertex with camber via 2 triangles: vertices A(top), B(bottom-front), C(clew), mid M on leech offset +x 0.18. Triangles A-B-M? Let me just do: front face vertices: A(top mast), B(lower mast), C(clew outer end), M1 mid of leech (between A and C) offset +x*0.2, M2 mid of foot (between B and C) offset +x*0.12. Build triangles: A-B-M2, A-M2-M1, M2-C-M1. That's a cambered sail. Nice.

Compute normals with computeVertexNormals, DoubleSide.

Boat materials: hull: MeshStandardMaterial color 0x8a4b2a? A wooden boat: hull dark wood 0x7a4a26, deck 0xb08a5a, cabin 0x9c6b3f with white trim, mast dark 0x5a3a22, sail off-white 0xf3ead8. 

Also a rudder? skip.

Ocean shore foam needs island shore distance: in fragment, compute r = length(worldPos.xz), foam band near shoreline radius where island height ≈ 0. Island shore radius varies with θ due to noise. Approximate: shoreRadius ≈ 23.5 (where base cone hits ~0.25... base = 12*(1-(r/24)^2)^1.6 = 0.25 → (r/24)^2 = 1 - (0.25/12)^(1/1.6) ≈ 1 - 0.085 ≈ 0.915 → r ≈ 22.9). But noise varies. Approximate shore at r≈23.5 with noise-based wobble in shader: foamBand = smoothstep(26.5, 22.5, r + wobble) * 0.6, where wobble = noise-based via sin functions of θ — cheap: sin(θ*7 + ...)*1.5. Also only where water... it's water plane everywhere; beyond island edge (r>34) the water would show foam ring floating on nothing — but water is at y=0 and island edge is at -4.5 underwater; a foam ring at r 22–27 around island is over the shallow shelf — looks like breaking waves. Fine. Multiply by wave phase animation: foam stripes moving: foam *= 0.5+0.5*sin(r*2.2 - t*1.5 + wobble) → animated surf rings. 

Also crest foam: foamCrest = smoothstep(0.55, 0.95, crest) * 0.5 * noise streaks. crest = h/totalAmp in [-1,1].

Combine foam = clamp(shoreFoam + crestFoam, 0, 1); mix color toward foamColor (0.95,0.97,0.98) and maybe reduce specular where foam.

Now the sky shader: 

```glsl
varying vec3 vDir;
uniform vec3 uSunDir;
uniform vec3 uZenith; uniform vec3 uHorizon; uniform vec3 uSunColor;
frag: vec3 d = normalize(vDir);
float h = clamp(d.y, -0.1, 1.0);
vec3 col = mix(uHorizon, uZenith, pow(max(h,0.0), 0.6));
float s = max(dot(d, uSunDir), 0.0);
col += uSunColor * (pow(s, 1500.0)*4.0 + pow(s, 24.0)*0.25); // disc + halo
below horizon: darken slightly
```

Tone mapping applies to ShaderMaterial output too (since renderer.toneMapping affects materials with `toneMapped` true — ShaderMaterial? For raw ShaderMaterial, tone mapping chunks are NOT auto-included; custom shaders don't include tonemapping_fragment unless we add it. With WebGLRenderer, `#include <tonemapping_fragment>` only works in built-in? Actually ShaderMaterial can include chunks — the chunk uses `toneMapping` functions defined when renderer compiles with tone mapping enabled... For ShaderMaterial, tonemapping code is injected only if you include the chunk. The functions are defined via `#include <tonemapping_pars_fragment>` which is always included? No — for ShaderMaterial the prologue includes tonemapping_pars? Hmm. In three.js, the fragment shader prologue for all materials includes common, and tone mapping functions are included via `#include <tonemapping_pars_fragment>` which the renderer prepends? Let me recall: WebGLProgram builds prefixFragment which includes `#include <tonemapping_pars_fragment>`? I believe prefixFragment includes toneMapping definitions when material.toneMapped and renderer.toneMapping !== NoToneMapping: yes! In WebGLProgram, parameters.toneMapping is set for material.toneMapped !== false, and the prefix includes `toneMappingFunction` — actually it includes `getToneMappingFunction` in prefix for all materials. And `tonemapping_fragment` chunk: built-in materials include it in their shader. For ShaderMaterial, you must include `#include <tonemapping_fragment>` yourself; the pars is in the auto-generated prefix? Checking memory: prefixFragment contains `parameters.toneMapping ? ShaderChunk['tonemapping_pars_fragment'] : ''`... Hmm, I recall: 

```
parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
parameters.toneMapping !== NoToneMapping ? getToneMappingFunction('toneMapping', parameters.toneMapping) : '',
```
Yes — this is in the auto prefix for fragment shaders of all materials including ShaderMaterial. So including `#include <tonemapping_fragment>` at end of my custom frag works, mapping gl_FragColor. Similarly `#include <colorspace_fragment>` for output conversion (in newer three, `encodings_fragment` renamed `colorspace_fragment`; r150+ uses colorspace_fragment). Since we're pinning three 0.160.0, use `#include <colorspace_fragment>`.

So my custom fragment shaders end with:
```
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
with `gl_FragColor` set before. In WebGL2 GLSL3? ShaderMaterial default GLSL1 with gl_FragColor — three handles.

Ocean color choices: deep 0x0b3d5c? Let's do deep #0a3a52, shallow #2e8f9e / tropical #3fb3a5. Sky: zenith #2f6db3? Tropical: zenith #3a7bd5, horizon #cfe8ef, sun warm #fff2d8. Fog color match horizon #cfe8ef.

Actually with ACES tone mapping colors shift; pick slightly saturated values.

Sun direction: let me set sunDir = normalize(vec3(-0.35, 0.38, -0.85))? Camera at (35,12,35) looks toward origin: view dir (-0.7,-0.14,-0.7)-ish. Sun roughly opposite direction: sun coming from (-x,-z) quadrant means sun is behind island → backlight, glitter path toward camera. Sun elevation 25°: dir = normalize((-0.45, 0.42, -0.79))? |v| = sqrt(0.2025+0.1764+0.6241)=sqrt(1.003)≈1. Good: sunDir = (-0.45, 0.42, -0.79).

DirectionalLight position = sunDir * 120, target origin.

Hemisphere light: sky color 0xbfd9e8, ground 0x3d5a4a, intensity 0.6. Ambient maybe not needed with hemi.

Also add slight directional intensity 2.2 (with ACES).

Renderer settings: shadowMap.type = PCFSoftShadowMap; toneMapping = ACESFilmicToneMapping; toneMappingExposure = 1.0–1.15.

Now the wave GLSL/JS parity. Define:

```ts
const OCEAN_WAVES = [
  { dx: 0.86, dz: 0.51, amp: 0.50, len: 46.0, speed: 0.9 },
  { dx: -0.57, dz: 0.82, amp: 0.32, len: 27.0, speed: 1.25 },
  { dx: 0.31, dz: -0.95, amp: 0.18, len: 15.0, speed: 1.7 },
  { dx: -0.93, dz: -0.37, amp: 0.10, len: 9.5, speed: 2.2 },
];
```
Wait λ=9.5 with spacing 1.5625 (256 segs over 400) → 6.1 verts/wave. Borderline but ok-ish since amplitude small (0.1). Alternatively drop the 4th or bump to 12. I'll keep 4 waves but make λ4 = 12, amp 0.09. 6.9 verts/wave, fine.

GLSL string generation with template literals using toFixed(6).

JS heightAt:
```ts
function heightAt(x, z, t) {
  let h = 0;
  for (w of OCEAN_WAVES) {
    const k = (Math.PI*2)/w.len;
    h += w.amp * Math.sin((w.dx*x + w.dz*z)*k + t*w.speed);
  }
  return h;
}
```
Match exactly the shader.

time(): returns waveTime.

Boat sampling: use finite differences of heightAt directly (4 samples), plus the boat's own y = heightAt + 0.06.

Also boat should tilt yaw slowly and drift: 
```
drift angle θ = t*0.02; radius oscillation: pos = anchor + vec(sin(t*0.05)*2, cos(t*0.037)*1.6)
```
Keep simple: boat.position.x = 12 + sin(t*0.05)*2.0; z = 14 + cos(t*0.037)*1.6. Distance from origin max ~ sqrt(14^2+15.6^2) ≈ 20.9 <25. Good.

Wave time vs real time: waveTime += delta.

Now structure the code per the required block order:

1. Imports.
2. State object + helpers (noise, waves defs, heightAt).
3. Renderer/scene/camera/controls.
4. Lights + sky + fog.
5. Materials & geometries (centralized).
6. Build ocean, island, palms, boat; scene.add.
7. Expose __scene, __camera, __renderer, __sun, __boat, __island, __leaves, __ocean.
8. Resize handler.
9. Animation loop function; start with setAnimationLoop; after first frame set __ready.

Careful with TDZ: define everything before use. Since it's a module executed top to bottom, and functions hoisted, I'll organize with function declarations and a state object, calling init at the bottom? The instructions say: "keep only empty-shell placeholders at the top, and defer real initialization and the first call to the very bottom of the file". So I'll write functions and call `init()` at bottom, or just write top-down code carefully. I'll do: state object at top, helper functions, then an `init()` function containing the main construction, called at bottom, then animate loop defined and started at bottom. But exposing globals must happen inside init or after. Let me structure:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- state ----------
const S = { renderer: null, scene: null, camera: null, controls: null, ocean: null, boat: null, island: null, leaves: null, sun: null, waveTime: 0, leafData: [], clock stuff };

// ---------- helpers ----------
waves, heightAt, noise...

// ---------- builders ----------
function createRenderer()...
function createSky()...
function createOcean()...
function createIsland()...
function createPalms()...
function createBoat()...
function onResize()...
function animate()...

// ---------- init ----------
function init() { ...calls everything, sets globals, starts loop... }
init();
```

But requirement block order: "a single state object and helper functions → Renderer/Scene/Camera/Controls → lighting and all materials/geometries → generation and scene.add assembly → animation → requestAnimationFrame". I'll follow that ordering inside init and in file layout. It's fine to have builder functions defined top-down in that order and init calling them in order.

Materials/geometries centralized: create them in a dedicated block (inside init or module-level consts). Since materials need colors only, can be module-level after helpers. But geometries for leaves etc. — I'll create a `G` (geometries) and `M` (materials) object built in an initMaterials function called before generation. Good enough.

Now write the ocean shaders carefully.

Vertex shader:

```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

float waveK = ... // can't declare non-const like that; use const float or just inline.

void main() {
  vec3 pos = position; // plane already rotated to XZ
  vec2 p = pos.xz;
  float t = uTime;
  float h = 0.0;
  float dx1 = 0.0, dz1 = 0.0; // derivatives
  // per wave unrolled:
  ...
}
```

Generate unrolled code per wave in both h and derivative:

For wave i: phase = (dx*p.x + dz*p.y)*K + t*W; h += AMP*sin(phase); der = AMP*K*cos(phase); dhdx += der*dx; dhdz += der*dz.

Normal = normalize(vec3(-dhdx, 1.0, -dhdz)).

vCrest = h / TOT_AMP (TOT_AMP = sum amps).

gl_Position = projectionMatrix * modelViewMatrix * vec4(pos with y=h, 1.0).

Fragment:

```glsl
uniform vec3 uDeepColor, uShallowColor, uSkyColor, uSunDir, uSunColor, uFoamColor, uFogColor;
uniform float uTime, uFogNear, uFogFar;
varying ...

// hash/noise for foam streaks
float hash(vec2 p){...}
float noise(vec2 p){...}

void main(){
  vec3 N = normalize(vNormalW);
  // detail normal perturbation
  vec3 V = normalize(cameraPosition - vWorldPos);
  // ripples
  float rp = sin(vWorldPos.x*1.7 + uTime*1.6) * sin(vWorldPos.z*1.9 - uTime*1.3);
  ... perturb N.xz += ...
  
  float fresnel = 0.03 + 0.97*pow(1.0 - max(dot(N, V), 0.0), 5.0);
  vec3 R = reflect(-V, N);
  R.y = abs(R.y);
  vec3 skyRef = mix(uHorizonColor, uZenithColor, pow(clamp(R.y,0.,1.), 0.6));
  
  float shallowF = ... // based on distance to shore + crest
  vec3 waterCol = mix(uDeepColor, uShallowColor, shallowF);
  vec3 col = mix(waterCol, skyRef, fresnel);
  
  // sun specular (Blinn)
  vec3 H = normalize(V + uSunDir);
  float spec = pow(max(dot(N, H), 0.0), 420.0) * 1.6;
  col += uSunColor * spec;
  
  // foam
  float crestFoam = smoothstep(0.62, 0.95, vCrest) * (0.5 + 0.5*noise(vWorldPos.xz*1.4 + uTime*0.35));
  float r = length(vWorldPos.xz);
  float ang = atan(vWorldPos.z, vWorldPos.x);
  float wob = sin(ang*7.0 + 1.7)*1.2 + sin(ang*3.0 - 0.6)*1.0;
  float shoreD = r + wob;
  float shoreFoam = smoothstep(27.5, 22.8, shoreD) * smoothstep(20.5, 22.5, shoreD); // band
  float rings = 0.5 + 0.5*sin(shoreD*1.9 - uTime*1.4);
  shoreFoam *= 0.35 + 0.65*rings;
  float foam = clamp(crestFoam*0.85 + shoreFoam*0.8, 0.0, 1.0);
  col = mix(col, uFoamColor, foam);
  
  // fog
  float dist = length(cameraPosition - vWorldPos);
  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fogF);
  
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Wait: shallow factor — how to compute shallow near shore in shader? shallowF = smoothstep(30, 22, r) gives water lighter near island — nice turquoise ring. Combine with crest maybe. Good.

Note: `atan(z, x)` two-arg atan exists in GLSL. Good.

Ocean mesh: geometry PlaneGeometry(400,400,256,256); rotateX(-π/2). Mesh frustumCulled = false (since vertices displaced in shader, bounding sphere stale) — set mesh.frustumCulled = false. Same for island? Island geometry is computed in JS so bounds fine.

Sky: SphereGeometry(700, 32, 16), BackSide, fog:false, depthWrite false, renderOrder -1? Fine.

Camera far 1500.

Fog: new THREE.Fog(0xd7ecef, 150, 520). Hmm ocean 400 wide: far corners at ~283 from origin; camera at 49.5 from origin; max dist to ocean vertex ≈ 330. Fog far 520 leaves horizon line visible slightly; better far ~420 so ocean edges fully fogged. Set near 160, far 430. The sky dome handles beyond.

Sun disc in sky plus directional light; also add lensflare? no.

Now island geometry function:

```ts
function islandHeight(r: number, theta: number): number {
  const R = 24;
  const nx = Math.cos(theta), nz = Math.sin(theta);
  const n = fbm(nx*1.8 + 7.3, nz*1.8 + r*0.06);
  let cone = 11.5 * Math.pow(Math.max(0, 1 - (r/R)*(r/R)), 1.55);
  let h = cone * (0.78 + 0.5*n);
  // ridge noise
  h += (fbm(nx*4.0 + 2.0, nz*4.0 + r*0.12) - 0.5) * 2.2 * Math.min(1, cone/3);
  // underwater falloff
  h -= smoothstep(22.0, 30.0, r) * 5.0;
  // ensure deep at edge
  return h;
}
```
Peak: 11.5*(0.78+0.5*~0.5)=11.5*~1.03≈11.8 max; min when n small: 11.5*0.78≈9. Good within 5–15.

fbm returns 0..1.

smoothstep JS helper.

Grid: rings 44, sectors 100. Positions Float32Array. For center ring r=0, all sectors at same point — degenerate triangles at center; acceptable (or start ring 0 with single vertex; simpler to keep and accept degenerate tris — they render as zero-area, harmless). Actually zero-area triangles can cause NaN normals? computeVertexNormals handles: face normal from cross product = 0 → contributes 0 normal; vertices get normals from other faces. Fine.

Colors: as planned. Add underwater color darker: for h<0: mix sand→(0.45,0.5,0.42)? Underwater seen through opaque water — barely visible. Keep.

computeVertexNormals after.

Palms: positions: choose manually-ish with validation:

```ts
const palmSpots = [ {a: 0.5, r: 13}, {a: 1.5, r: 10}, {a: 2.6, r: 15}, {a: 3.6, r: 9}, {a: 4.6, r: 14}, {a: 5.6, r: 11} ];
```
compute x = r cos a, z = r sin a, h = islandHeight(r, a). If h < 1.8, increase... just trust formulas: at r=10–15, cone = 11.5*(1-(r/24)^2)^1.55: r=10 → (1-0.174)=0.826^1.55≈0.743→8.5*(0.78..1.28)≈6.6–10.9 minus small. Definitely >1.8. Good. But palms on a peak look odd; vary radius 9–16.

Trunk: curve points: base (x, h-0.3, z), mid1 (x+lean*0.3, h+1.2, z+lean2*0.3), mid2 (x+lean*0.7, h+2.2, ...), top (x+lean, h+3.0, z+leanz). lean vector random per palm (seeded). Use CatmullRomCurve3, TubeGeometry(curve, 12, 0.14, 7). Trunk castShadow.

Leaf top position = curve.getPoint(1).

Leaves: for each palm, 8 fronds: azimuth j*2π/8 + jitter, elevation: outer 5 droopy (elev ~0.15–0.35 rad), inner 2-3 upright (elev 0.7–1.0). Scale 0.9–1.25. Store leafData {palmIdx, az, elev, scale, phase, speed, topOffset}.

InstancedMesh(leafGeo, leafMat, count). setColorAt per instance (color variation). castShadow = true. instanceMatrix.setUsage(DynamicDrawUsage).

Leaf geometry: build BufferGeometry manually:

```ts
function createLeafGeometry(): THREE.BufferGeometry {
  const L = 2.6, W = 0.55, segs = 9;
  const positions: number[] = []; const normals... just computeVertexNormals; const uvs=[]; const indices=[];
  for (let i=0;i<=segs;i++){
    const t=i/segs;
    const z = t*L;
    const y = L*(0.42*t - 0.85*t*t); // rise then droop
    const w = W * Math.sin(Math.PI*Math.min(1, t*1.15)) ... 
```
Width profile: narrow at base, widest ~35%, taper to point: w = W * (smoothstep(0,0.12,t)) * (1 - smoothstep(0.55,1,t)*0.95). Simpler: w = W * Math.sin(Math.PI * Math.pow(t, 0.75)) → 0 at t=0, max at t~0.6? sin(π t^0.75): at t=1 → sin(π)=0. Max at t^0.75=0.5 → t=0.397. Good profile.

Two verts per station: (x=-w/2, y, z) and (x=+w/2, y, z). Fold: push z back by |x|*0.35 → z_i = z - |x|*0.35? That folds the sides backward creating V ridge pointing forward. Add slight center crease y+? Keep simple: apply z -= |x| * 0.4.

Indices: quads between stations. UVs whatever. computeVertexNormals. Material DoubleSide, color white (per-instance colors multiply). roughness 0.6.

Leaf count: 6 palms × 9 = 54.

Update leaves per frame:

```ts
const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), sc = new THREE.Vector3();
for each leaf i:
  const d = leafData[i];
  const sway = Math.sin(t*d.speed + d.phase) * 0.08 + Math.sin(t*0.5+d.phase*2)*0.03;
  const az = d.az + sway;
  const elev = d.elev + Math.cos(t*d.speed*0.8 + d.phase)*0.05;
  e.set(-elev? ...);
```
Orientation: frond along +Z. Want to point outward at azimuth az and tilt up by elev: rotation = Y(az) * X(-elev)? Rotating +Z by X(-elev): R_x(θ) on (0,0,1) = (0,-sinθ, cosθ). θ=-elev → (0, sin(elev), cos elev): points up. Good. Then Y(az) rotates around. Euler order 'YXZ': e.set(-elev, az, 0) with order YXZ applies... Euler order 'YXZ' means R = Y * X * Z? THREE Euler order string is the order of application... In three, Euler order 'YXZ' means rotation matrix = R_Y * R_X * R_Z? Actually the order specifies the sequence: 'XYZ' means rotate about X first? Three.js: quaternion.setFromEuler applies in the order such that for 'XYZ', the matrix is R = Rz? Hmm. Let me recall: In three.js, for order 'XYZ', the rotations are applied about X, then Y, then Z in *local* terms? The Matrix4.makeRotationFromEuler for 'XYZ' computes te = ... it composes as R = Rx * Ry * Rz? Ugh.

Safest: use quaternion multiplication explicitly:
q = qY(az) * qX(-elev): `q.setFromEuler(new Euler(0, az, 0)); q.multiply(q2.setFromEuler(new Euler(-elev,0,0)))`. Then matrix.compose(pos, q, scale). Clean.

Also add slight roll: skip.

Also sway the whole palm top? Leaves anchored at fixed top; fine.

Boat build details:

```ts
function createBoat(): THREE.Group {
  const g = new THREE.Group();
  // hull
  const hullGeo = new THREE.CapsuleGeometry(0.85, 2.3, 6, 16);
  hullGeo.rotateX(Math.PI/2)? 
```
CapsuleGeometry axis is Y. rotateX(π/2) → axis along Z. Then scale y (vertical) 0.6: hullGeo.scale(1, 0.62, 1)? After rotation, vertical is Y. Scale (1, 0.62, 1) flattens. Hull length = 2.3 + 2*0.85 = 4.0. 

Hull position y = 0.15 (so it sits in water). Add a deck: box or capsule: use another capsule scaled flatter: CapsuleGeometry(0.8, 2.2).rotateX(π/2), scale(0.92, 0.35, 1) at y=0.55, wood color. Gunwale: torus? Use a slightly larger flattened capsule ring? Skip; add trim via a thin box? Keep deck.

Cabin: BoxGeometry(1.0, 0.62, 1.3) at (0, 0.95, -0.5), color white-ish trim with wood; plus roof BoxGeometry(1.1, 0.08, 1.4) at y 1.3.

Mast: CylinderGeometry(0.05, 0.08, 3.4, 8) at (0, 2.1, 0.55).
Boom: CylinderGeometry(0.035,0.035,1.7) rotated X π/2 at (0, 0.85, -0.3).
Sail: custom geometry as described, positioned at mast.
Jib: smaller triangle front.
Rudder? small box at back below waterline — invisible mostly. skip.
Flag: small triangle at mast top — cute. Add small red flag via PlaneGeometry... use tiny custom triangle; adds charm. Optional — add.

All meshes castShadow = true. Boat group position set in animate. Also boat.rotation.order = 'YXZ'.

Waterline: hull bottom at 0.15-0.85*0.62≈ -0.38 → sits in water nicely with waves ±1.

Also boat slight constant yaw: heading toward island? Boat at (12,14), island at origin: heading = atan2(-12,-14)? yaw = Math.atan2(dx, dz) where d = normalize(origin - pos) = (-0.65,-0.76): yaw = atan2(-0.65, -0.76) ≈ -2.43 rad. Fine, boat faces island, sail visible from camera. Camera at (35,35) sees boat from... boat at (12,14) facing origin → we see its stern-quarter. OK.

Now the "boat stays within 25 units" — with anchor (12,14) and drift ±2, max dist ≈ 18.4+2 = 20.4. 

Ocean __ocean exposure:

```ts
(window as any).__ocean = { heightAt, time: () => S.waveTime };
```

heightAt closure uses OCEAN_WAVES.

Ensure shader uses uTime = S.waveTime each frame.

Edge case: `time()` must return the wave time the shader uses "right now" — set uniform each frame before render; time() returns S.waveTime which equals what was set. Good.

Shadow: sun.shadow.camera left/right/top/bottom = ±45; near 20 far 260; mapSize 2048; bias -0.0004; normalBias 0.02? Use normalBias 0.5 for foliage? typical 0.02–0.05. I'll set bias -0.0003, normalBias 0.03.

DirectionalLight target: add light.target to scene.

Now colors & fog with tone mapping: ACES darkens; exposure 1.1.

Write the sky shader:

```glsl
// vertex
varying vec3 vDir;
void main(){ vDir = position; vec4 mv = modelViewMatrix*vec4(position,1.0); gl_Position = projectionMatrix*mv; gl_Position.z = gl_Position.w; } 
```
Setting z=w pushes to far plane — nice trick; but with fog? Sky material fog false. Keep it, and sphere radius 700 < far 1500 anyway. I'll include the z trick for safety? If z=w and depthWrite false, renders behind. But renderOrder and transparent... keep simple: normal sphere at 700, depthWrite false, side BackSide, renderOrder -1, frustumCulled false.

Fragment sky:

```glsl
uniform vec3 uSunDir; varying vec3 vDir;
void main(){
  vec3 d = normalize(vDir);
  float t = pow(clamp(d.y, 0.0, 1.0), 0.55);
  vec3 col = mix(uHorizon, uZenith, t);
  float s = max(dot(d, uSunDir), 0.0);
  col += uSunColor * pow(s, 3500.0) * 6.0;   // disc
  col += uSunColor * pow(s, 20.0) * 0.18;    // halo
  if (d.y < 0.0) col = mix(col, uHorizon*0.92, clamp(-d.y*4.0,0.0,1.0));
  gl_FragColor = vec4(col,1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Sun disc with pow 3500 might alias; fine.

Colors as uniforms from THREE.Color. Note: colors in shader are linear or sRGB? With renderer outputColorSpace sRGB and tone mapping, built-in materials convert material colors (specified in sRGB via Color.setHex which by default... in r152+, Color.setHex assumes sRGB and converts to linear-srgb working space when color management enabled (default)). For my custom shaders, raw values go through tonemapping+colorspace chunks, so I should pass linear values: use `new THREE.Color(0x...)` which under ColorManagement converts hex (assumed sRGB) to linear — good, pass `.convertSRGBToLinear()`? Color(hex) already stores linear when color management on? In r160: `Color.setHex(hex, colorSpace = SRGBColorSpace)` converts to working color space (linear). Yes, with ColorManagement.enabled default true, new Color(0xff0000) stores linear values. So pass color.r/g/b as uniforms — they'll be linear, and the colorspace_fragment converts to sRGB output. 

Fog color: scene.fog = new THREE.Fog(fogColorHex) — fog color also converted to linear internally for built-in materials; my ocean shader gets uniform uFogColor = fog.color (linear). Consistent.

Now water deep/shallow colors: deep #073b5c? Let's pick: deep 0x0a4258 (dark teal), shallow 0x2fa39a (turquoise), sky reflect horizon 0xcfe9f2, zenith 0x3f7fc4, sun color 0xfff1d6, foam 0xeef7f6.

Hemisphere: (0xbfdcec sky, 0x46604f ground, 0.75). Directional intensity 2.4, color 0xfff2dc.

Exposure 1.05.

Check: boat sails white might blow out — fine.

Now code size: manageable. Let me also handle resize.

OrbitControls: import from 'three/addons/controls/OrbitControls.js'. enableDamping true, dampingFactor 0.06, maxPolarAngle 1.52 (don't go below water much), minDistance 10, maxDistance 160, target (0,2,0). Controls do not move by themselves. 

One concern: OrbitControls captures pointer events on canvas; fine.

Set `controls.update()` in loop.

Now, water spec: "waves must be clearly visible (crest-to-trough height about 0.5 to 2 units)" — total amplitude 1.1 → crest-to-trough 2.2 max, RMS ~0.8. OK.

Also expose __sun = directional light.

Let me now also double check the island receiveShadow with MeshStandardMaterial vertexColors — yes.

Palms leaves receiveShadow? Not necessary; castShadow true. Also trunk castShadow.

Boat "staying within 25 units of the origin (it may drift slowly)" — yes.

Ocean at origin 400x400 centered — yes.

Now write final code. Watch TypeScript strictness: no unused vars? tsc --strict doesn't flag unused unless noUnusedLocals. Keep clean anyway.

Details for leaf geometry normals with DoubleSide: fine.

InstancedMesh count exact = leafData.length.

setColorAt then instanceColor.needsUpdate = true.

Per-frame matrix update: instanceMatrix.needsUpdate = true (required by spec).

Now the sail geometry builder:

```ts
function createSailGeometry(): THREE.BufferGeometry {
  // cambered triangle in local space: mast edge along Y at z=0, leech to clew at z=-L
  const L = 1.9, H = 2.35;
  const A = new THREE.Vector3(0, H, 0);       // top of mast
  const B = new THREE.Vector3(0, 0.05, 0);    // bottom of mast
  const C = new THREE.Vector3(0, 0.12, -L);   // clew
  const M1 = mid(A,C) offset x +0.22
  const M2 = mid(B,C) offset x +0.14
  positions: A,B,M2, A,M2,M1, M2,C,M1
}
```
Wait triangle winding for normals — DoubleSide so whatever.

Sail positioned at mast location in boat group: sail mesh position (0.06, 0.8, 0.62)? Mast at z=0.55. Let me set mast at z=0.6, sail local coords as above placed at (0, 0.8, 0.6): so mast top local y=0.8+2.35=3.15; mast cylinder height 3.4 centered at y=0.8+1.7=2.5 → spans 0.8..4.2? Too tall. Adjust: mast height 3.2, center y = 0.75+1.6 = 2.35, spans 0.75..3.95. Boat hull top ~0.6. Sail H=2.3 from y0.8 → top 3.1. OK mast top above sail: 3.95 > 3.1 good (masthead with flag).

Boom at y=0.88, from z=0.6 to z=0.6-1.95: cylinder length 1.95 centered z=0.6-0.975, rotateX(π/2).

Jib: triangle in front: A2(0, 2.6, 0.75), B2(0, 0.85, 0.75), C2(0, 0.95, 2.1). With camber mid vertices offset x -0.15? Windward side. fine.

Flag: small triangle at mast top: vertices (0,3.95,0.6), (0,3.8,0.6), (0,3.88,0.95)? A pennant pointing back: (0,3.98,0.6),(0,3.9,0.6),(0,3.94,1.0). Red.

Deck: capsule scaled. Also add cockpit coaming? Enough.

Also add subtle boat bobbing extra: y += sin(t*0.9)*0.03 — already wave-driven; skip.

Smoothing: keep current pitch/roll in state, lerp: cur += (target-cur)*min(1, dt*3).

Now write ocean vertex shader string with generated wave code:

```ts
function buildWaveChunk(): string {
  let h = '', d = '';
  for (const w of OCEAN_WAVES) {
    const k = (2*Math.PI/w.len);
    const amp = w.amp.toFixed(6), kk = k.toFixed(6), sp = w.speed.toFixed(6);
    const dx = w.dx.toFixed(6), dz = w.dz.toFixed(6);
    h += `h += ${amp} * sin((${dx}*p.x + ${dz}*p.y) * ${kk} + t * ${sp});\n`;
    d += `{ float c = ${amp} * ${kk} * cos((${dx}*p.x + ${dz}*p.y) * ${kk} + t * ${sp}); ddx += c * ${dx}; ddz += c * ${dz}; }\n`;
  }
  return {h, d};
}
```

JS heightAt must use identical float ops — sin of same expression; JS Math.sin vs GLSL sin may differ in last ulp — acceptable ("must match the picture" — visually identical).

Total amp const = sum.

Now assemble everything. Also `renderer.setAnimationLoop(loop)`; loop uses clock delta: `const dt = Math.min(clock.getDelta(), 0.05); S.waveTime += dt;`

After first render: `S.renderer.render(...); if (!S.ready) { S.ready=true; (window as any).__ready = true; }` — set after first frame rendered.

Order in loop: update time, boat, leaves, controls, render.

Also update sky uniform sun dir static.

Check uniform naming and that ShaderMaterial for ocean: side: FrontSide (plane normal up after rotateX(-π/2)? PlaneGeometry faces +Z; rotateX(-π/2) → normal +Y. Good.)

One more: ocean needs `extensions`? no.

Island material: MeshStandardMaterial({vertexColors: true, roughness: 0.95, metalness: 0}). Maybe flatShading false.

Add some rocks on island? Optional; skip for scope, maybe add 3-4 low-poly rocks (dodecahedron) for detail — cheap and pretty. Add: DodecahedronGeometry(1, 0) scaled random, gray, at shore. Nice touch. They can castShadow.

Also grass tufts? skip.

Water: maybe slight transparency? Opaque fine.

Let me now also compute boat sampling offsets: forward/back along boat heading: use gradient method (4 taps) — simpler and orientation-independent:

```ts
const e = 1.0;
const hx = heightAt(x+e,z,t) - heightAt(x-e,z,t);
const hz = heightAt(x,z+e,t) - heightAt(x,z-e,t);
gx = hx/(2e); gz = hz/(2e);
pitch = -Math.atan2(gz*forward.z + gx*forward.x, 1)?? 
```
forward = (sin yaw, 0, cos yaw). slopeForward = gx*sin(yaw)+gz*cos(yaw). rotation.x = -atan(slopeForward) (as derived: rotation.x negative when nose-up... derived earlier: nose up when forward slope positive → rotation.x = -atan(slopeF)). roll: right = (cos yaw, 0, -sin yaw); slopeRight = gx*cos(yaw) - gz*sin(yaw); rotation.z = atan(slopeRight).

Check roll sign: right slope positive (water higher on right) → boat right side up → rotation about Z positive raises +X side: rotation.z = +atan(slopeRight). ✓.

Yaw: boat.rotation.y = yaw + Math.sin(t*0.13)*0.04.

Now island height at palm positions must match the mesh (same function). ✓.

Leaf geometry orientation: frond along +Z, droop -Y. When instanced with elevation rotation, base at palm top. Position leaf origin slightly above top: pos = top + (0, 0.05, 0).

Also scale per leaf 0.85–1.3.

Coconuts: 3 small spheres per palm at top — 18 meshes total; or one InstancedMesh? Simple: add small SphereGeometry meshes, brown. They add charm; cheap. I'll add as merged? Just add meshes; 18 draw calls extra is fine but let's use one InstancedMesh for coconuts too — simpler to just meshes; fine either way. I'll use meshes (static).

Actually keep code lean: skip coconuts? "graphics quality matters" — coconuts + trunk ring texture? Keep coconuts, tiny code.

Trunk material: color 0x7a5a38, roughness 1. Add slight ring bump? skip.

Rocks: 4 dodecahedrons near shore: positions at r≈21 various angles, scale 0.5–1.2, gray 0x8d8d88, flatShading.

Now, write the whole file carefully with correct ordering. Also ensure `three` import map? The task says import from 'three' and 'three/addons/...' — assume environment has importmap. Just write imports.

TypeScript strict: type the state, avoid implicit any. Use `(window as any)` for globals.

Potential TDZ: module-level consts used inside functions called later — fine.

Let me write it.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ============================== STATE ============================== */
const S = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  controls: null as OrbitControls | null,
  sun: null as THREE.DirectionalLight | null,
  oceanMesh: null as THREE.Mesh | null,
  oceanUniforms: null as Record<string, THREE.IUniform> | null,
  boat: null as THREE.Group | null,
  island: null as THREE.Object3D | null,
  leaves: null as THREE.InstancedMesh | null,
  leafData: [] as LeafDatum[],
  waveTime: 0,
  ready: false,
  pitch: 0, roll: 0,
};

interface WaveDef { dx: number; dz: number; amp: number; len: number; speed: number; }
interface LeafDatum { az: number; elev: number; scale: number; phase: number; speed: number; top: THREE.Vector3; }
```

Waves const, heightAt, noise helpers, smoothstep.

Then builders... then init at bottom.

Let me be careful: OCEAN_WAVES with len 46,27,15,12 and amps .5,.32,.18,.1 → total 1.1.

Speeds: w1 0.85, w2 1.2, w3 1.6, w4 2.1.

Check visual: λ46 amp .5: gentle long swells; good.

Now GLSL fragment noise:

```glsl
float hash21(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float vnoise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
 float a=hash21(i), b=hash21(i+vec2(1,0)), c=hash21(i+vec2(0,1)), d=hash21(i+vec2(1,1));
 return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }
```

Detail normal: 
```glsl
vec2 rip1 = vec2(sin(vWorldPos.x*2.1+uTime*1.4), sin(vWorldPos.z*1.7-uTime*1.1));
```
Better compute gradient of sum of sines analytically:
```glsl
float d1 = cos(vWorldPos.x*2.3 + uTime*1.8) * 0.06;
float d2 = cos(vWorldPos.z*2.9 - uTime*1.5) * 0.05;
N = normalize(vec3(N.x + d1, 1.0, N.z + d2));
```
Subtle sparkle. ok.

Sun spec pow 500 * 2.0, plus small secondary glitter: noise-based sparkle: spec2 = pow(max(dot(N,H),0), 90) * 0.08.

Shallow factor: `float shallowF = smoothstep(34.0, 23.0, r);` plus crest darken? col = mix(deep, shallow, shallowF). Then fresnel mix sky. Then foam.

Also add slight subsurface on crests facing sun? skip.

Now the island geometry code:

```ts
function buildIsland(): THREE.Mesh {
  const radial = 110, rings = 46, maxR = 34;
  const pos: number[] = [], col: number[] = [], idx: number[] = [];
  for (let i=0;i<=rings;i++){
    const rr = maxR * Math.pow(i/rings, 1.25);
    for (let j=0;j<=radial;j++){
      const th = j/radial*Math.PI*2;
      const x = Math.cos(th)*rr, z = Math.sin(th)*rr;
      const h = islandHeight(rr, th);
      pos.push(x,h,z);
      const c = islandColor(h, x, z);
      col.push(c.r,c.g,c.b);
    }
  }
  for (let i=0;i<rings;i++) for (let j=0;j<radial;j++){
    const a=i*(radial+1)+j, b=a+radial+1;
    idx.push(a,b,a+1, b,b+1,a+1);
  }
  ...
}
```

islandColor(h, x, z):
```ts
const n = fbm(x*0.35+11, z*0.35+5);
sand(0.86,0.79,0.60), wetSand(0.72,0.66,0.50), grass(0.30,0.50,0.22), grass2(0.42,0.58,0.26), rock(0.52,0.50,0.47), deep(0.35,0.42,0.38)
let c: [n,n,n];
if (h < 0.1) c = mix(deep, sand, clamp(h/0.1+... 
```
Let me define piecewise with mixes:

```ts
let c = mixc(sand, grass, smoothstep(0.45, 1.6, h));
c = mixc(c, rock, smoothstep(6.0, 9.0, h));
c = mixc(c, deepSand, smoothstep(0.15, -0.8, h)); // darker underwater
const v = 0.9 + 0.2*n; c*=v
```
mixc helper returning [r,g,b].

smoothstep JS: `const sstep=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t);}` — note a>b case: (x-a)/(b-a) negative denominator works: for smoothstep(0.15,-0.8,h): at h=0.15 →0, h=-0.8→1. ✓.

fbm: 4 octaves value noise.

Value noise with hash2: deterministic.

Palm placement: also ensure palms not too close to each other; fixed angles fine.

Trunk lean: per palm pseudo-random from index: lean = 0.6 + (i*0.37)%0.5; direction angle = i*2.4.

Curve: base at (x, h-0.25, z); p1 = base + dir*0.25 + up*1.1; p2 = base + dir*0.65 + up*2.1; top = base + dir*1.0 + up*2.9. TubeGeometry(curve, 10, 0.13, 7, false). Radius taper? TubeGeometry constant radius; acceptable. Could scale... fine.

Palm top = top point.

Leaves per palm: 9: for k in 0..8: az = k/9*2π + palmOffset; elev: k<3 ? 0.85+... upright; else droop 0.1..0.35. scale 0.9+0.35*hash.

leafData push {top, az, elev, scale, phase: hash*2π, speed: 1.1+hash*0.7}.

Coconuts: 2-3 spheres radius 0.12 at top + small offsets.

Now boat creation code with all meshes; group; castShadow each mesh.

Also set boat.rotation.order='YXZ'.

Ocean creation:

```ts
const geo = new THREE.PlaneGeometry(400,400,256,256);
geo.rotateX(-Math.PI/2);
const mat = new THREE.ShaderMaterial({ uniforms: {...}, vertexShader, fragmentShader });
mesh.frustumCulled = false;
```

Uniforms: uTime, uSunDir (Vector3), uSunColor, uDeepColor, uShallowColor, uHorizonColor, uZenithColor, uFoamColor, uFogColor, uFogNear, uFogFar.

Wave chunk injection via template.

Sky creation similar.

Lights:

```ts
const sun = new THREE.DirectionalLight(0xfff1d8, 2.6);
sun.position.copy(SUN_DIR).multiplyScalar(140);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-48; right=48; top=48; bottom=-48; near=40; far=280;
sun.shadow.bias=-0.0004; sun.shadow.normalBias=0.03;
scene.add(sun); scene.add(sun.target);
const hemi = new THREE.HemisphereLight(0xbfdcec, 0x3f5a4a, 0.8);
```

SUN_DIR = new THREE.Vector3(-0.45, 0.40, -0.79).normalize().

Check shadow camera: light at sunDir*140 ≈ (-63,56,-110); target (0,0,0); distance ~140; near 40 far 280 covers. Ortho ±48 covers island (r34) and boat (dist 21) and palms. ✓

Fog: new THREE.Fog(0xd8edf2, 160, 460).

Tone mapping ACES, exposure 1.1.

Camera: fov 55? At (35,12,35) looking at (0,2,0): distance ~49.5. fov 50. near 0.1 far 2000.

Renderer: antialias, setSize, pixelRatio min(dpr,2), shadowMap enabled PCFSoft, toneMapping ACES, outputColorSpace = SRGBColorSpace (default in r160 anyway).

Append canvas to document.body. Body margin 0? The page has no other HTML; add style to prevent scrollbars: document.body.style.overflow='hidden'. And canvas display block.

Resize handler updates camera + renderer.

Now write animate:

```ts
const clock = new THREE.Clock();
function animate(){
  const dt = Math.min(clock.getDelta(), 0.05);
  S.waveTime += dt;
  const t = S.waveTime;
  if (S.oceanUniforms) S.oceanUniforms.uTime.value = t;
  updateBoat(t, dt);
  updateLeaves(t);
  if (S.controls) S.controls.update();
  S.renderer!.render(S.scene!, S.camera!);
  if (!S.ready){ S.ready = true; (window as any).__ready = true; }
}
```

updateBoat:

```ts
function updateBoat(t:number, dt:number){
  const g = S.boat!; if(!g) return;
  const x = 12 + Math.sin(t*0.045)*2.0;
  const z = 14 + Math.cos(t*0.033)*1.6;
  const e = 1.1;
  const h = heightAt(x,z,t);
  const gx = (heightAt(x+e,z,t)-heightAt(x-e,z,t))/(2*e);
  const gz = (heightAt(x,z+e,t)-heightAt(x,z-e,t))/(2*e);
  const yaw = -2.35 + Math.sin(t*0.11)*0.05;
  const fx = Math.sin(yaw), fz = Math.cos(yaw);
  const sF = gx*fx + gz*fz;
  const rx = Math.cos(yaw), rz = -Math.sin(yaw);
  const sR = gx*rx + gz*rz;
  const tPitch = -Math.atan(sF);
  const tRoll = Math.atan(sR);
  const k = Math.min(1, dt*2.5);
  S.pitch += (tPitch - S.pitch)*k;
  S.roll += (tRoll - S.roll)*k;
  g.position.set(x, h + 0.08, z);
  g.rotation.set(S.pitch, yaw, S.roll);
}
```

rotation.set with order YXZ — rotation is Euler with order property preserved. ✓

updateLeaves:

```ts
const _m = new THREE.Matrix4(); ... module-level temp objects to avoid GC.
function updateLeaves(t:number){
  const im = S.leaves; if(!im) return;
  for (let i=0;i<S.leafData.length;i++){
    const d = S.leafData[i];
    const sway = Math.sin(t*d.speed + d.phase)*0.09 + Math.sin(t*0.45 + d.phase*1.7)*0.04;
    const az = d.az + sway;
    const elev = d.elev + Math.cos(t*d.speed*0.85 + d.phase)*0.05;
    _q1.setFromEuler(_e1.set(0, az, 0));
    _q2.setFromEuler(_e2.set(-elev, 0, 0));
    _q1.multiply(_q2);
    _m.compose(d.top, _q1, _v1.set(d.scale, d.scale, d.scale));
    im.setMatrixAt(i, _m);
  }
  im.instanceMatrix.needsUpdate = true;
}
```

Note: euler order default XYZ fine for single-axis.

Module-level temps: `const _m = new THREE.Matrix4();` etc. — but "centralize" fine.

Expose globals in init:

```ts
(window as any).__scene = scene; ... __ocean = { heightAt, time: () => S.waveTime };
```

heightAt as standalone function using OCEAN_WAVES — expose directly.

Now double-check GLSL: `atan(y, x)` two-arg — GLSL atan(y,x). I use atan(vWorldPos.z, vWorldPos.x) → angle from +X axis. ✓

Also in fragment, `cameraPosition` is a built-in uniform in ShaderMaterial? Yes, three provides cameraPosition uniform in vertex & fragment prologue for all materials. ✓

Check tonemapping include in ShaderMaterial: as discussed, prefix includes tone mapping pars when renderer.toneMapping set and material.toneMapped (default true). The chunk `tonemapping_fragment` does `gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );` guarded by #if defined( TONE_MAPPING ). Should work.

colorspace_fragment: `gl_FragColor = linearToOutputTexel( gl_FragColor );` — linearToOutputTexel defined in prefix based on outputColorSpace. ✓ (r160 names: colorspace_fragment ✓).

Sky shader same includes.

One risk: For ShaderMaterial, `#include <tonemapping_fragment>` — the chunk name resolution works for ShaderMaterial (includes are resolved for all shaders). ✓

Now island color function returns THREE.Color? Use plain arrays then push.

Let me also add slight ambient occlusion-ish darkening in crevices: multiply color by 0.85+0.3*slope? skip.

Grass texture? no.

Write islandColor:

```ts
function islandColor(h:number, x:number, z:number): [number,number,number]{
  const n = fbm(x*0.33+13.7, z*0.33+3.1);
  let r=0.86,g=0.79,b=0.60; // sand
  // grass blend
  const g1 = sstep(0.45, 1.7, h);
  r = r+(0.30-0.86)*g1; g = g+(0.52-0.79)*g1; b = b+(0.24-0.60)*g1;
  // rock
  const r1 = sstep(6.0, 9.5, h);
  r+=(0.52-r)*r1; g+=(0.50-g)*r1; b+=(0.47-b)*r1;
  // underwater darken
  const u = sstep(0.15, -0.9, h);
  r+=(0.36-r)*u; g+=(0.44-g)*u; b+=(0.40-b)*u;
  const v = 0.88 + 0.24*n;
  return [r*v, g*v, b*v];
}
```

Peak height check: islandHeight max ~ 11.5*(0.78+0.5*1)*1 ≈ 14.7 + noise 2.2*... could exceed 15? cone*(0.78+0.5n) max = 11.5*1.28 = 14.7, plus ridge ±1.1*(cone/3→1) → up to ~15.8 slightly over. Reduce base to 10.5: max 10.5*1.28=13.4+1.1=14.5 ✓ min 10.5*0.78=8.2 ✓. Peak 8–14.5 within 5–15. 

But also ensure beach exists: cone at r where h≈0.3: fine.

Palm heights at r=9..16: cone(9)=10.5*(1-0.1406)^1.55=10.5*0.784=8.2*(0.78..1.28)=6.4–10.5. Palms at 6–10m up — island 40+ across, palms 3m — proportionally ok (palm on 8m hill). Maybe place palms at r 12–18 for lower elevation: cone(15)=10.5*(1-0.39)^1.55=10.5*0.477=5.0*(0.78..1.28)=3.9–6.4. Better: r between 11 and 17.

Choose spots: angles [0.4, 1.3, 2.2, 3.3, 4.3, 5.3], radii [13, 15.5, 12, 16.5, 14, 11.5]. Heights ~4–7. Good.

Rocks at r 19–22, h small.

Now, is the island "sloping into the sea"? Yes with falloff to -5 at r=30.

One more requirement: "Draw ALL leaves of all palms as ONE InstancedMesh with at least 30 instances" — 6 palms × 9 = 54 ✓. "sway them in the wind by updating the instance matrices every frame (instanceMatrix.needsUpdate = true)" ✓.

Also boat meshes cast shadows ✓; island receives ✓.

Ocean grid 256 ≤ 256 ✓. Shadow 2048 ✓.

Now write the final HTML-ish TS file. Also add `document.title`? not needed.

Potential issue: OrbitControls import path 'three/addons/controls/OrbitControls.js' ✓.

Let me write out the wave GLSL generation inside createOcean:

```ts
const waveVert = buildWaveGLSL();
const vertexShader = `
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;
void main(){
  vec3 pos = position;
  vec2 p = pos.xz;
  float t = uTime;
  float h = 0.0;
  float ddx = 0.0;
  float ddz = 0.0;
  ${waveVert.body}
  pos.y += h;
  vCrest = h / ${TOT_AMP.toFixed(6)};
  vNormalW = normalize(vec3(-ddx, 1.0, -ddz));
  vec4 wp = modelMatrix * vec4(pos, 1.0);
  vWorldPos = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;
```

Fragment as designed.

Let me now also think about the waterline of the boat vs waves: boat y = h + 0.08; hull half-height 0.53 → bottom at -0.45 below mean water; waves move it. Good.

Also the boat drift: "may drift slowly" ✓.

Now, code the leaf geometry:

```ts
function createLeafGeometry(): THREE.BufferGeometry {
  const L = 2.7, W = 0.5, SEG = 10;
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  for (let i=0;i<=SEG;i++){
    const t = i/SEG;
    const z = t*L;
    const y = L*(0.38*t - 0.85*t*t);
    const w = W*Math.sin(Math.PI*Math.pow(t,0.8));
    // fold: sides back
    positions.push(-w/2, y, z - (w/2)*0.45,  w/2, y, z - (w/2)*0.45);
    uvs.push(0,t, 1,t);
  }
  for (let i=0;i<SEG;i++){
    const a=i*2, b=a+1, c=a+2, d=a+3;
    indices.push(a,b,c, b,d,c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs,2));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}
```

Winding: stations along +Z, verts left(-x) then right(+x). Triangle (a,b,c): a=(-x,zi), b=(+x,zi), c=(-x,zi+1). Normal = (b-a)×(c-a) = (+x)×(+z) = ... (1,0,0)×(0,0,1) = (0*1-0*0, 0*0-1*1, 0) = (0,-1,0)?? cross((1,0,0),(0,0,1)) = (0*1-0*0, 0*0-1*1, 1*0-0*0) = (0,-1,0). Downward normal; with DoubleSide lighting uses face normal flipped for backface? Three DoubleSide lights both sides using gl_FrontFacing flip. Fine.

Leaf material: MeshStandardMaterial({color: 0xffffff, roughness:0.65, metalness:0, side:DoubleSide}) with instance colors greens: base hsl around 0.29–0.36 hue, sat 0.5, light 0.32–0.42. Use color.setHSL.

Trunk: also add slight per-palm scale.

Now boat sail material: MeshStandardMaterial({color:0xf5eedd, side:DoubleSide, roughness:0.85}).

OK — also need `__boat` Group exposed; meshes inside castShadow.

Also I should ensure the boat group's children positions are relative; group at (x, h, z).

Write everything now. Also remember: "No external assets" ✓ all procedural.

Also handle context: `renderer.outputColorSpace = THREE.SRGBColorSpace;` explicit.

Edge: `THREE.ColorManagement` default enabled r160 ✓.

Let me write the fragment shader fully:

```glsl
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uHorizonColor;
uniform vec3 uZenithColor;
uniform vec3 uSunColor;
uniform vec3 uSunDir;
uniform vec3 uFoamColor;
uniform vec3 uFogColor;
uniform float uTime;
uniform float uFogNear;
uniform float uFogFar;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

float hash21(vec2 p){
  p = fract(p*vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x*p.y);
}
float vnoise(vec2 p){
  vec2 i = floor(p); vec2 f = fract(p);
  f = f*f*(3.0-2.0*f);
  float a = hash21(i);
  float b = hash21(i+vec2(1.0,0.0));
  float c = hash21(i+vec2(0.0,1.0));
  float d = hash21(i+vec2(1.0,1.0));
  return mix(mix(a,b,f.x), mix(c,d,f.x), f.y);
}

void main(){
  vec3 N = normalize(vNormalW);
  // micro ripple detail
  float rx = cos(vWorldPos.x*2.2 + uTime*1.7)*0.055 + cos(vWorldPos.x*4.7 - uTime*2.3)*0.02;
  float rz = cos(vWorldPos.z*2.6 - uTime*1.4)*0.055 + cos(vWorldPos.z*5.3 + uTime*1.9)*0.02;
  N = normalize(vec3(N.x + rx, 1.0, N.z + rz));

  vec3 V = normalize(cameraPosition - vWorldPos);
  float fres = 0.028 + 0.972*pow(1.0 - max(dot(N,V),0.0), 5.0);
  vec3 R = reflect(-V, N);
  R.y = abs(R.y) + 0.02;
  float skyT = pow(clamp(R.y, 0.0, 1.0), 0.55);
  vec3 skyRef = mix(uHorizonColor, uZenithColor, skyT);

  float r = length(vWorldPos.xz);
  float shallowF = smoothstep(36.0, 22.0, r);
  vec3 water = mix(uDeepColor, uShallowColor, shallowF*0.85);
  // upwelling light on wave faces
  water += uShallowColor * 0.15 * max(vCrest, 0.0);

  vec3 col = mix(water, skyRef, clamp(fres,0.0,1.0));

  vec3 H = normalize(V + uSunDir);
  float ndh = max(dot(N,H),0.0);
  float spec = pow(ndh, 480.0)*1.5 + pow(ndh, 60.0)*0.06;
  col += uSunColor * spec;

  // foam
  float n1 = vnoise(vWorldPos.xz*1.35 + vec2(uTime*0.30, -uTime*0.22));
  float crestFoam = smoothstep(0.60, 0.95, vCrest + n1*0.25 - 0.12) * (0.35 + 0.65*n1);
  float ang = atan(vWorldPos.z, vWorldPos.x);
  float wob = sin(ang*7.0 + 1.7)*1.3 + sin(ang*3.0 - 0.6)*1.1 + (n1-0.5)*2.0;
  float sd = r + wob;
  float band = smoothstep(28.0, 23.5, sd) * smoothstep(20.0, 22.0, sd);
  float rings = 0.5 + 0.5*sin(sd*1.8 - uTime*1.5 + n1*3.0);
  float shoreFoam = band * (0.30 + 0.70*rings) * (0.6+0.4*n1);
  float foam = clamp(crestFoam + shoreFoam, 0.0, 1.0);
  col = mix(col, uFoamColor, foam*0.9);

  float dist = length(cameraPosition - vWorldPos);
  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fogF);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Wait — shore foam band: smoothstep(28,23.5,sd) decreasing edge... smoothstep with edge0>edge1: GLSL smoothstep undefined for edge0>=edge1? Actually GLSL spec: results undefined if edge0 ≥ edge1. Many impls still compute genType formula clamped — it works in practice on most GPUs but spec-undefined. Safer: use `1.0 - smoothstep(23.5, 28.0, sd)`. And smoothstep(20,22,sd) normal. I'll write `float band = (1.0 - smoothstep(23.5, 28.0, sd)) * smoothstep(20.0, 22.0, sd);`

Similarly in JS sstep with a>b — my JS formula handles it (division by negative). But to be safe in GLSL only.

Also crestFoam: vCrest in [-1,1]; threshold 0.6 → foam only near peaks ✓.

Now sky shader:

```glsl
// vertex
varying vec3 vDir;
void main(){
  vDir = position;
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
}
// fragment
uniform vec3 uSunDir; uniform vec3 uZenith; uniform vec3 uHorizon; uniform vec3 uSunColor;
varying vec3 vDir;
void main(){
  vec3 d = normalize(vDir);
  float t = pow(clamp(d.y, 0.0, 1.0), 0.55);
  vec3 col = mix(uHorizon, uZenith, t);
  float s = max(dot(d, uSunDir), 0.0);
  col += uSunColor * pow(s, 3000.0) * 5.0;
  col += uSunColor * pow(s, 16.0) * 0.16;
  col = mix(col, uHorizon * 0.9, clamp(-d.y * 5.0, 0.0, 1.0));
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Sky sphere radius 800, camera far 2000 ✓. frustumCulled false.

Hmm: with tone mapping, pow(s,3000)*5 sun disc will bloom-ish white ✓.

Now init order in init():

```ts
function init(){
  // renderer/scene/camera/controls
  // lights + sky + fog
  // materials/geometries created inside builders (centralized constants at module level where possible)
  // generation & assembly
  // expose globals
  // resize listener
  // renderer.setAnimationLoop(animate)
}
init();
```

The spec wants fixed block order in the file: state+helpers → renderer/scene/camera/controls → lighting+materials/geometries → generation+scene.add → animation → rAF. I'll structure the file exactly with comment dividers, using function declarations, and a single init() call at bottom. To satisfy "fixed block order", I'll write top-level statements in that order inside init, and define builder functions above. Actually simpler: write top-down executable code in that order directly (not wrapped in init), since module executes top-to-bottom and everything is defined before use. The instruction also says "keep only empty-shell placeholders at the top, and defer real initialization and the first call to the very bottom". Slight tension; I'll do: helpers & builders as function declarations; an `init()` function that does renderer→lights→materials→generation→globals→events→loop, called at the very bottom. That satisfies both reasonably.

Materials centralized: I'll create a `MATS` and `GEOS` object inside a `createMaterials()` function called at the start of the generation phase, stored in S. Builders use S.mats. Good.

Let me now write the complete file mentally, checking TS types.

Also: `(window as any).__leaves = S.leaves` — the InstancedMesh.

Check: "Expose it as (window as any).__island" — Mesh.

Time to write. I'll be careful about every identifier.

One more consideration: OrbitControls with damping requires update each frame ✓.

Also controls.maxPolarAngle = Math.PI*0.495 to keep above water? Camera start y=12 fine. minPolarAngle 0.15.

Also `controls.enablePan = true` fine.

Boat anchor yaw: -2.35 rad ≈ facing mostly -x,-z (toward island) ✓.

Now write island geometry with colors; also `geo.computeVertexNormals()`.

For palm trunk curve points, use THREE.CatmullRomCurve3 with Vector3s.

Palm creation loop:

```ts
function createPalms(scene: THREE.Scene){
  const trunkMat = S.mats.trunk; const leafMat = S.mats.leaf;
  const spots = [ {a:0.45,r:13.0}, {a:1.35,r:15.5}, {a:2.25,r:12.0}, {a:3.35,r:16.5}, {a:4.35,r:14.0}, {a:5.35,r:11.5} ];
  const leafGeo = S.geos.leaf;
  const total = spots.length * 9;
  const inst = new THREE.InstancedMesh(leafGeo, leafMat, total);
  inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  inst.castShadow = true;
  const col = new THREE.Color();
  let li = 0;
  spots.forEach((sp, pi)=>{
    const x = Math.cos(sp.a)*sp.r, z = Math.sin(sp.a)*sp.r;
    const h = islandHeight(sp.r, sp.a);
    const leanA = pi*2.39996 + 0.7;
    const lean = 0.7 + (pi*0.53)%0.6;
    const base = new THREE.Vector3(x, h-0.25, z);
    const dir = new THREE.Vector3(Math.cos(leanA),0,Math.sin(leanA));
    const p1 = base.clone().addScaledVector(dir,0.25).add(new THREE.Vector3(0,1.15,0));
    const p2 = base.clone().addScaledVector(dir,0.62).add(new THREE.Vector3(0,2.15,0));
    const top = base.clone().addScaledVector(dir,1.05).add(new THREE.Vector3(0,3.0,0));
    const curve = new THREE.CatmullRomCurve3([base,p1,p2,top]);
    const trunk = new THREE.Mesh(S.geos.trunk, trunkMat); // trunk geo built per curve!
```
Problem: TubeGeometry depends on curve → per-palm geometry. "Centralize assets: instantiate all materials/geometries once" — trunks differ per palm; I can create one unit trunk geometry (straight, along Y, height ~3) and bend via... simpler: allow per-palm tube geometry (6 geometries) — acceptable? The rule says avoid ad-hoc `new` inside functions to avoid forward references; but per-palm curves need it. I could create trunk geometry inside createPalms (a generation function) — that's fine, it's still "generated" assets. The spirit: don't recreate materials per frame. I'll create tube geometries in the generation block and store; fine.

Alternatively make one curved trunk geometry shared and reuse for all palms with different rotations/scalings — lean direction differs though; rotating a fixed-curve trunk around Y gives variety! Build one trunk geometry with lean along +X, then per palm rotate around Y by leanA and scale. 

Trunk geo: curve points (0,-0.25,0),(0.25,1.15,0),(0.62,2.15,0),(1.05,3.0,0) → tube. Then mesh.position = base; mesh.rotation.y = -leanA? Rotating +X lean by yaw θ maps +X to (cosθ, 0, -sinθ). We want lean dir (cos leanA, 0, sin leanA) → need θ = -leanA. Set rotation.y = -leanA. ✓ top world pos = base + R_y(-leanA)*(1.05,3.0,0) = base + (1.05cos(leanA), 3.0, -1.05 sin(leanA))? R_y(θ) applied to (1,0,0) = (cosθ, 0, -sinθ). With θ=-leanA: (cos(leanA), 0, sin(leanA)) ✓ matches dir.

So top = base + dir*1.05 + (0,3,0). ✓ And scale trunk s = 0.9+0.25*hash.

Coconuts: spheres at top + dir*small offsets.

Leaves per palm at top.

Great — one trunk geometry, one leaf geometry, shared.

Rocks: one DodecahedronGeometry(1,0) shared, scaled per mesh.

Boat geometries: all in createBoat (generation block) — fine.

Now write materials:

```ts
S.mats = {
  hull: new THREE.MeshStandardMaterial({ color: 0x8a5a33, roughness: 0.7, metalness: 0.05 }),
  deck: new THREE.MeshStandardMaterial({ color: 0xc9a06b, roughness: 0.8 }),
  trim: new THREE.MeshStandardMaterial({ color: 0xf2ead8, roughness: 0.6 }),
  mast: new THREE.MeshStandardMaterial({ color: 0x5d4028, roughness: 0.75 }),
  sail: new THREE.MeshStandardMaterial({ color: 0xf6efdd, roughness: 0.9, side: THREE.DoubleSide }),
  flag: new THREE.MeshStandardMaterial({ color: 0xd23c2e, roughness: 0.7, side: THREE.DoubleSide }),
  trunk: new THREE.MeshStandardMaterial({ color: 0x7c5a36, roughness: 1.0 }),
  leaf: new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.65, side: THREE.DoubleSide }),
  rock: new THREE.MeshStandardMaterial({ color: 0x8f8d84, roughness: 0.95, flatShading: true }),
  island: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0 }),
  coconut: new THREE.MeshStandardMaterial({ color: 0x5e4526, roughness: 0.9 }),
};
```

Geometries:

```ts
S.geos = {
  leaf: createLeafGeometry(),
  trunk: createTrunkGeometry(),
  rock: new THREE.DodecahedronGeometry(1, 0),
  coconut: new THREE.SphereGeometry(0.13, 8, 6),
};
```

Boat geometries inside createBoat.

Alright — also add a subtle "waterline" darkening on hull? skip.

Let me also double check boat capsule: CapsuleGeometry(0.85, 2.3, 4, 12) — params (radius, length, capSegments, radialSegments). rotateX(PI/2) → axis along Z ✓. scale(1, 0.62, 1) — after rotateX, geometry y is... rotateX(π/2): (x,y,z)→(x, -z, y)? Rotation about X by +90°: y→z, z→-y. Original capsule axis Y → becomes Z? Point (0,1,0) → (0, 0, 1)? R_x(90°): y' = y cosθ - z sinθ = -z... for (0,1,0): y'=cos90=0? y'=1*cos90 - 0*sin90 = 0; z' = y sinθ + z cosθ = 1. So (0,1,0)→(0,0,1) ✓ axis along Z. Vertical dimension is now original z (radius) → scale y by 0.62 flattens vertically ✓.

Deck: capsule(0.78, 2.1, 4, 12).rotateX(π/2).scale(0.95, 0.30, 1.02) at y=0.52.

Hull at y=0.12.

Gunwale rim: torus? Add a flattened torus around deck edge: TorusGeometry(0.95, 0.07, 8, 24) scaled (1, 1, 2.2)? Torus in XY plane; rotateX(π/2) → XZ ring; scale z 1.9, x 0.8 → elliptical rim at y=0.62. Might look odd; skip — instead add "rub rail": scaled torus could look decent. I'll skip to avoid weirdness; add bowsprit? skip.

Cabin with door? just box + roof + slightly emissive windows? Add tiny window boxes: 2 small dark planes on cabin sides — skip, keep clean.

Add stern bench? skip.

OK writing final code. Also remember `renderer.setPixelRatio`.

Also `window.addEventListener('resize', onResize)`.

Also ensure `S.camera.lookAt(0,2,0)` initially and controls.target set.

Let me also verify the island doesn't intersect boat area: boat at (12,14) r=18.4; island height at r=18.4: cone=10.5*(1-0.588)^1.55=10.5*0.268=2.8*(0.78..1.28)=2.2–3.6 plus ridge... that could be above water at boat location! r=18.4 → (r/R)^2 = (18.4/24)^2=0.587; 1-0.587=0.413; ^1.55 = e^{1.55 ln0.413}= e^{1.55*(-0.884)}=e^{-1.37}=0.254; *10.5=2.67; *(0.78+0.5n). Even min 0.78 → 2.08m above water at boat position — boat would be on the beach! Problem.

Fix: shrink island radius or move boat. Boat must be at (12,0,14) per spec ("floating at about (12, 0, 14)"). So island must be smaller: need h(18.4) < 0. Choose R=17: (18.4/17)^2 >1 → cone 0 → h = -smoothstep... h(18.4) = 0 - sstep(15,22,18.4)*5 ≈ -(0.5ish)*5 <0 ✓. Island across: 2*17=34 plus underwater to 30 — "about 30 to 50 units across" ✓ (34 above-water-ish; waterline radius ~15.5 → 31 across). Peak: 10.5*1.28=13.4 ✓.

But then island is a bit small vs water 400 — fine, tropical islet.

Recompute: R=17, cone = 10.5*pow(max(0,1-(r/17)^2),1.5). At r=13: (0.578)^2=0.334; 1-=0.666; ^1.5=0.545; *10.5=5.7*(0.78..1.28)=4.5–7.3. Palms at r 9–13.5 → heights: r=9: (0.28)^2=0.0784→0.9216^1.5=0.884*10.5=9.3*... wait (9/17)^2=0.280; 1-0.28=0.72; ^1.5=0.611; *10.5=6.4; *(0.78..1.28)=5.0–8.2. Palms on 5–8m hill — ok but maybe high; place palms r 10–14: r=10: (0.346)^2=0.1198→0.88^1.5=0.825*10.5=8.66*... hmm 10/17=0.588, squared 0.346, 1-0.346=0.654, ^1.5=0.529, *10.5=5.56, *(0.78..1.28)=4.3–7.1. r=13 → 4.5–7.3? recompute: 13/17=0.765, sq=0.585, 1-=0.415, ^1.5=0.267, *10.5=2.8*(0.78..1.28)=2.2–3.6. So palms r∈[10,14] → 2.2–7m. Good spread.

Waterline: cone=0.3 → (r/17)^2 = 1-(0.3/10.5)^(1/1.5)... (0.0286)^(0.667)= e^{0.667*ln0.0286}=e^{0.667*(-3.555)}=e^{-2.37}=0.0934 → r=17*0.952=16.2. So shore ~r16 minus noise. Boat at 18.4 — 2.4 units from shoreline, in shallow. Foam band shader: shore at ~16+ wob; my foam band numbers (20–28) were tuned for R=24 — update: band = (1-smoothstep(15.5,19.5,sd)) * smoothstep(13.5,15.0,sd)? Let me set: foam band where sd in [14.5, 19]: band = smoothstep(14.0, 15.5, sd) * (1.0 - smoothstep(16.5, 20.0, sd)). rings animate. shallowF = smoothstep(26, 15, r) → turquoise near island. Update accordingly.

Underwater falloff: h -= sstep(15, 21, r)*5 → at r=21+: -5. Edge maxR 26? Set island maxR=26, edge h=-5. Island visual diameter ~32–40 with reef foam. "30 to 50 units across" ✓.

Peak: 10.5*1.28 + ridge(±1.1 * min(1,cone/3)) ≈ 13.4+1.1=14.5 ✓ under 15. Min peak 8.2.

Also boat at 18.4 with island shore ~16: boat in 1–2m deep water — visually fine (shallow turquoise!).

Camera sees island behind boat ✓.

Palm spots with R=17: angles [0.45,1.35,2.25,3.35,4.35,5.35], radii [11.5, 13.0, 10.0, 13.8, 12.0, 10.8]. Heights ~2.5–6.5.

Rocks at r 14.5–16, a few angles.

Now update foam/shallow constants in shader.

Also fog: horizon blend ✓.

Now write everything. Also double-check `islandHeight` used for both geometry and palms ✓.

Value noise implementation:

```ts
function hash2(ix: number, iy: number): number {
  let n = Math.sin(ix*127.1 + iy*311.7) * 43758.5453123;
  return n - Math.floor(n);
}
function vnoise(x: number, y: number): number {
  const ix = Math.floor(x), iy = Math.floor(y);
  const fx = x-ix, fy = y-iy;
  const ux = fx*fx*(3-2*fx), uy = fy*fy*(3-2*fy);
  const a = hash2(ix,iy), b = hash2(ix+1,iy), c = hash2(ix,iy+1), d = hash2(ix+1,iy+1);
  return a + (b-a)*ux + (c-a)*uy + (a-b-c+d)*ux*uy;
}
function fbm(x: number, y: number): number {
  let v=0, amp=0.5, f=1;
  for(let i=0;i<4;i++){ v += amp*vnoise(x*f, y*f); f*=2.03; amp*=0.5; }
  return v; // ~0..1
}
```
fbm range: 0.5+0.25+0.125+0.0625=0.9375 max. So (0.78+0.5*n) with n up to 0.94 → 1.25; fine. Normalize: n = fbm/0.9375? Use n = fbm(...)*1.08 to normalize ~. I'll just use as is; peak still ≤ ~14.

islandHeight:

```ts
function islandHeight(r: number, theta: number): number {
  const R = 17;
  const cx = Math.cos(theta), sz = Math.sin(theta);
  const n = fbm(cx*1.9 + 7.3, sz*1.9 + r*0.09);
  const cone = 10.5 * Math.pow(Math.max(0, 1 - (r/R)*(r/R)), 1.5);
  let h = cone * (0.72 + 0.56*n);
  h += (fbm(cx*4.2 + 2.0, sz*4.2 + r*0.16) - 0.47) * 2.4 * Math.min(1, cone/4);
  h -= sstep(15, 21, r) * 5.0;
  return h;
}
```

Peak max: 10.5*(0.72+0.56*0.94)=10.5*1.246=13.1 + ridge (0.47)*2.4≈1.13 → 14.2 ✓.

Now write the file. Also include `__ocean.heightAt` — expose the function.

Also note: boat "about 4 units long" ✓ hull length 4.0.

Let me write the final answer code. I'll be meticulous about syntax.

Additional check — InstancedMesh setColorAt before first render; instanceColor needsUpdate.

Also leaves material with instance colors: works with MeshStandardMaterial ✓.

For the trunk geometry:

```ts
function createTrunkGeometry(): THREE.BufferGeometry {
  const pts = [
    new THREE.Vector3(0, -0.3, 0),
    new THREE.Vector3(0.16, 0.9, 0),
    new THREE.Vector3(0.5, 1.95, 0),
    new THREE.Vector3(0.95, 2.9, 0),
  ];
  const curve = new THREE.CatmullRomCurve3(pts);
  return new THREE.TubeGeometry(curve, 12, 0.13, 7, false);
}
```

Top at (0.95, 2.9, 0) — matches earlier top offset (1.05,3.0)? Update leaf top accordingly: top = base + (dir*0.95 + up*2.9) * scale. I'll apply same scale to trunk mesh and compute top = base + dir*(0.95*s) + (0,2.9*s,0).

Coconuts around top: positions top + offsets.

Now boat sail geometry function:

```ts
function createSailGeometry(): THREE.BufferGeometry {
  const A = new THREE.Vector3(0, 2.32, 0);
  const B = new THREE.Vector3(0, 0.02, 0);
  const C = new THREE.Vector3(0, 0.10, -1.85);
  const M1 = new THREE.Vector3().addVectors(A, C).multiplyScalar(0.5); M1.x = 0.20;
  const M2 = new THREE.Vector3().addVectors(B, C).multiplyScalar(0.5); M2.x = 0.13;
  const positions = [A,B,M2, A,M2,M1, M2,C,M1];
  ...flat
}
```

Sail mesh position (0.07, 0.85, 0.62). Mast at z=0.62? Set mast z=0.62, x=0. Sail slightly off mast x=+0.07 (leech side) — actually sail should be aft of mast: main sail behind mast (toward -Z) with mast at front edge x=0. Fine.

Boom: cylinder radius 0.035 length 1.9, rotateX(π/2), position (0, 0.92, 0.62-0.95).

Mast: CylinderGeometry(0.045, 0.075, 3.3, 8), position (0, 0.75+1.65, 0.62) = (0, 2.4, 0.62). Spans 0.75..4.05.

Flag at top: triangle (0,4.05,0.62),(0,3.92,0.62),(0,3.98,0.98) — in boat local; flag wave? static ok, or make it part of sail group. Static.

Jib: A2(0,2.55,0.78), B2(0,0.85,0.78), C2(0,0.95,2.15), camber M1x=-0.12? windward: x=-0.14. position at origin (coords absolute in boat space) — build geometry with those coords directly, mesh at (0,0,0).

Sail material white; jib slightly different tint 0xeef0e2.

Boat group children: hull, deck, cabin, cabinRoof, mast, boom, sail, jib, flag, rudder(small box (0,0.1,-2.05) size (0.08,0.5,0.35)) — adds stern detail; cheap, include.

Cabin: box(1.05,0.6,1.25) at (0,0.85,-0.55); roof box(1.15,0.09,1.4) at (0,1.2,-0.55); trim color for roof, cabin white.

Also add hull stripe? skip.

All castShadow=true.

Now finalize numbers for camera: fov 50.

Also add `renderer.toneMappingExposure = 1.1`.

I think we're ready to write. Length ~600 lines. Ensure no TS errors: type everything; careful with `S.mats` possibly null — I'll structure so mats/geos assigned in init before builders use them, using non-null assertions or proper ordering. To keep strict-safe without annoyance, define `const MATS = {...}` and `const GEOS = {...}` at module level (created once at module evaluation — but they call createLeafGeometry which is a function declaration hoisted ✓; THREE imported ✓). Module-level material creation is fine and satisfies "centralize assets". 

But wait: module-level `new THREE.MeshStandardMaterial` executes at import time — fine.

So:

```ts
const MATS: Record<string, THREE.Material> = { ... };
const GEOS: Record<string, THREE.BufferGeometry> = { ... };
```

And S holds references.

Ocean uniforms created in createOcean.

Write the code now. Also the wave GLSL build must be deterministic string.

One more check on requirement: "(window as any).__ocean = { heightAt(x, z, t): number, time(): number }" ✓.

Also "time() returns the wave time in seconds that the shader uses right now" ✓.

Final check on shadow camera covering island and boat: ±48 ✓.

Also `sun.shadow.camera.updateProjectionMatrix()` after setting — three handles on first use? When light added and shadow camera modified before first render, the shadow map system updates matrices each frame; but the ortho camera's projectionMatrix needs update after changing left/right/etc. DirectionalLightShadow.updateMatrices calls camera.updateProjectionMatrix? It calls `shadowCamera.updateProjectionMatrix()`? In three, DirectionalLightShadow.updateMatrices does update the camera matrices via `camera.updateMatrixWorld()` and projection is updated in `LightShadow.updateMatrices`? Hmm — safest: call `sun.shadow.camera.updateProjectionMatrix()` manually. ✓

Also `sun.target.position.set(0,0,0)` default.

Now write it all.

Also: island mesh receiveShadow = true; castShadow = true (island casts onto itself/water? water doesn't receive; island casts onto itself — nice for peak shadows). Set both true.

Palms trunk castShadow true; leaves castShadow true; receiveShadow false.

Boat all cast; also receive? minor.

Ocean: receiveShadow false.

Let me write the code.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ============================================================
   1. STATE + HELPERS
============================================================ */
const S = { ... };

const OCEAN_WAVES: WaveDef[] = [...];
