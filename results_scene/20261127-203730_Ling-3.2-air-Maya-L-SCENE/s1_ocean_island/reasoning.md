The user wants a complete TypeScript/Three.js scene with:

1. Ocean: 400x400 water surface, vertex shader waves (sum of >=3 directional waves), good shading (normals, deep/shallow colors, Fresnel, specular, foam), expose `__ocean = { heightAt, time }`.
2. Boat: primitives (hull, cabin, mast, sail), ~4 units long, floating at (12,0,14), bobbing via heightAt and slope sampling, expose `__boat`, cast shadows.
3. Island: procedural, 30-50 units across, peak 5-15 high, vertex colors (sand/grass/rock), expose `__island`, receives shadows.
4. Palm trees: >=5 palms, curved trunk + leaves; ALL leaves as ONE InstancedMesh with >=30 instances, sway via instance matrix updates each frame; expose `__leaves`.
5. Lighting: Sky addon with sun, DirectionalLight matching sun direction, shadows (<=2048), hemisphere/ambient fill, fog, ACES tone mapping, sRGB.
6. Camera: exactly (35,12,35) looking at (0,2,0), OrbitControls allowed but start there.
7. Performance: ocean grid <=256x256, smooth.

Code structure: fixed block order with comment dividers, single state object, function declarations, no TDZ issues, all materials/geometries created in a dedicated block before generation.

Let me plan the wave function. Use sum of Gerstner-like waves but heightAt should be vertical displacement at undisplaced position. Simpler: use sine waves (with optional horizontal displacement for the shader but heightAt ignoring horizontal shift — the spec says "for Gerstner waves ignore the small horizontal shift"). I'll implement sum of directional sine/Gerstner waves in GLSL, and mirror in JS.

Waves: at least 3, different directions, wavelengths, speeds. Amplitudes such that crest-to-trough ~0.5-2 units. So total amplitude maybe 0.6-0.9.

Let me define waves array:
```
const WAVES = [
  { dir: [1, 0.3], amp: 0.55, wavelength: 22, speed: 1.1, steep: 0.6 },
  { dir: [-0.6, 1], amp: 0.35, wavelength: 11, speed: 1.6, steep: 0.5 },
  { dir: [0.4, -1], amp: 0.25, wavelength: 6, speed: 2.2, steep: 0.4 },
  { dir: [-1, -0.4], amp: 0.12, wavelength: 3, speed: 3.0, steep: 0.3 },
];
```
Normalize directions. Gerstner: x' = x + Q*A*D.x*cos(w*dot(D,p)+ph*t), z' similarly, y = A*sin(...). For heightAt, ignore horizontal shift: height = sum A*sin(...). For normals in shader, compute via analytic derivatives of Gerstner (full formula) or just finite differences in shader. Easier: compute normal via finite differences in vertex shader using the height function (2 extra taps). That's clean and matches heightAt. But Gerstner horizontal displacement makes finite-difference normal slightly off — fine.

Actually, to keep JS/GLSL in sync, I'll write the GLSL wave function and a JS function with identical math. I'll generate the GLSL string from the wave parameters to avoid duplication errors. That's elegant: build the wave GLSL snippet from the WAVES array.

GLSL snippet:

```glsl
uniform float uTime;
uniform vec4 uWaves[8]; // dirX, dirZ, amplitude, wavelength
uniform vec4 uWaveParams[8]; // speed, steep, phase, unused
```

Or hardcode via generated string. I'll generate a function:

```glsl
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  h += A1 * sin(dot(D1, p) * k1 + t * s1 + ph1);
  ...
}
```

And in vertex: pos.xz += Gerstner horizontal shift; pos.y += h. Normal: finite difference with epsilon using waveHeight on displaced... hmm, the normal should be computed at the undisplaced position for simplicity; finite difference of waveHeight at (x,z) gives slope of the height field which matches heightAt. Good — "normals from the waves" satisfied.

Foam near crests: use wave height factor (h / maxAmp) to mix foam color, plus foam near shore: distance to island center < shoreRadius and low height -> foam. I can compute shore proximity in shader: foam *= smoothstep(30.0, 12.0, length(pos.xz)) — island radius ~ up to 25. Actually island is 30-50 across, so radius up to 25. Foam ring from r=26 to r=14.

Also fragment: deep color vs shallow color — shallow based on... no depth texture; fake shallow near island using distance to origin. Fresnel: dot(viewDir, normal) -> mix sky color. Specular: Blinn-Phong with sun direction.

Sky: use Sky addon, sun position from spherical angles. DirectionalLight direction matches.

Island: procedural geometry. Create a radial grid: use a high-res PlaneGeometry or a custom radial geometry. Better: CircleGeometry with many segments? I'll build custom: use a PlaneGeometry 60x60 with 128 segments, displace y by island height function h(x,z) = peak * falloff(r) + noise, and flatten below water to seabed (negative). Vertex colors by height: sand (below ~1.2), grass (1.2-7), rock (steep slope or high). Add noise for detail.

Island height function: 
```
function islandHeight(x, z) {
  const r = Math.hypot(x, z);
  const base = 8 * Math.exp(-(r*r)/(2*14*14)); // gaussian peak ~8
  const n = noise...
}
```
Use a simple pseudo-noise: sum of sin/cos with irrational frequencies, or implement a small value-noise. I'll implement a tiny deterministic value noise with smoothing for detail.

Peak should be 5-15. Gaussian peak 9 plus noise.

Island mesh: PlaneGeometry rotated -PI/2, with 160x160 segments maybe; but vertex colors need computeVertexNormals. Position y = islandHeight - small sink so shoreline is underwater. Also color by slope: compute normal after displacement, steep -> rock.

Actually simpler: use a radial geometry (custom BufferGeometry) — but plane is fine and easy. Size 70x70 to extend seabed beyond shoreline (so underwater slopes visible through water? water is opaque-ish; still fine).

Palm trees: 5-7 palms at positions on island where height > sand level and slope moderate. Trunk: curved — use a series of cylinder segments or a TubeGeometry along a quadratic bezier, slightly tilted. Trunk can be individual meshes (only leaves must be one InstancedMesh). Leaves: one InstancedMesh with >= 30 instances: 5 palms * 7 fronds = 35 instances. Each frond: a plane geometry (elongated, tapered) bent downward, green. Sway: rotate each frond slightly around its attachment by wind; update instance matrices each frame.

Frond geometry: create a custom shape — a plane with segments, curved down, tapered. Use PlaneGeometry(2.2, 0.5, 8, 1), then modify vertices: bend along length, taper width. DoubleSide material, vertex colors maybe gradient.

For each palm: trunk base position, height ~5-7, tilt direction. Fronds attach at trunk top. Instance matrix = translation to top * rotation around Y (frond angle) * tilt down * sway rotation. Sway: small rotation oscillation around the attachment axis (perpendicular to frond direction) using time + phase per instance.

To update matrices each frame, precompute per-instance base data: palm index, frond angle, phase. Compose matrix each frame: 

```
m.compose(position, quaternion, scale)
```
Build quaternion from Euler: first yaw around Y by frondAngle, then pitch down ~ -0.5 rad, then sway rotate around... The sway should rock the frond up/down: apply additional pitch with sin. So quaternion = qYaw * qPitch(down + sway). Plus slight twist maybe.

InstancedMesh castShadow = true.

Boat: build with primitives:
- Hull: use a shaped geometry. Options: LatheGeometry half, or a stretched box with tapered bow via custom geometry. Simple approach: create hull from a "capsule-ish" shape: use a CylinderGeometry scaled? Better: build hull from an extruded shape? Let me do a stylized hull: 

Approach: Hull as a modified box: BoxGeometry(1.6, 0.8, 4.2, 4, 2, 8), then taper: for each vertex, scale x by factor depending on z (narrower at bow), and raise floor. Or use two shapes: hull sides via ExtrudeGeometry from a side profile? ExtrudeGeometry of a boat side profile (a curve) extruded across width, then scale x by (1 - (z/len)^2)... hmm.

Simplest good-looking: hull = a "boat" made from a scaled/edited sphere? Let me do the classic: 

```
const hullGeo = new THREE.CylinderGeometry(0.5, 0.9, 4.4, 12, 4, false);
```
rotated to lie along z, then squash x by 0.8, and cut top? Not great.

Better: custom hull via parametric: I'll write a function that builds hull vertices: cross-sections along z from stern to bow. Each cross-section is a U-shape (half-ellipse) with width w(z) and depth d(z), w tapering to 0 at bow. Build with BufferGeometry manually: rings of vertices, indices. That gives a nice boat hull. ~4 units long, beam ~1.6.

Then deck: a slightly inset plane following the deck line, or just a flat box. Cabin: box with smaller box on top, maybe windows via material color. Mast: cylinder. Sail: triangle — use a custom BufferGeometry triangle (or Shape + ShapeGeometry) with slight curve, white material, DoubleSide. Boom: thin cylinder.

Boat group at (12, 0, 14). Bobbing: y = heightAt + offset (offset ~0.35 so hull sits in water). Pitch/roll from slope: sample h ahead/behind (along boat heading) and beside. Boat heading: face roughly toward island or random; keep fixed yaw, e.g., pointing toward -x/+z... Let's set boat yaw so it faces roughly toward the island (from (12,14) toward origin: direction (-12,-14) normalized). Yaw = atan2(dx, dz) for rotation.y convention where forward is +z? In three, an object's forward is typically -z for cameras but for meshes we define our own. I'll build boat along z axis (bow at +z). rotation.y = atan2(dirX, dirZ) gives +z pointing along dir.

Slope: 
```
const hF = heightAt(x + sin(yaw)*2, z + cos(yaw)*2, t)
const hB = heightAt(x - sin(yaw)*2, z - cos(yaw)*2, t)
pitch = atan2(hF - hB, 4) -> rotation.x? 
```
Rotation order: use group.rotation with order 'YXZ': yaw Y, pitch X (rotation.x = atan2(hB - hF, dist)? sign check: if front higher, bow should pitch up => rotation.x negative (since +x rotation pitches +z down). rotation.x = atan2(hB - hF, dist)? If hF > hB, bow up, rotation.x should be negative => atan2(hB-hF) negative. Yes: rotation.x = atan2(hB - hF, dist)... wait atan2(hB-hF, dist) with hF>hB gives negative. Good.

Roll: rotation.z = atan2(hR - hL, beam) with appropriate sign; test mentally later; sign flips acceptable visually but let's get right: rotation about z: +z rotation moves +x up? Rotation.z positive rotates x toward y, so +x side goes up. If right side (local +x) higher, roll should raise right side => positive rotation.z. hR > hL => rotation.z = atan2(hR - hL, beam). Good.

Add slight extra bob sway: small sin offsets for life. Keep deterministic using time.

Drift: boat slowly drifts; keep within 25 of origin: drift around base position with small Lissajous: x = 12 + 1.5*sin(t*0.05), z = 14 + 1.2*cos(t*0.04). Amplitude small, stays within 25.

Shadows: renderer.shadowMap.enabled = true, type PCFSoft. DirectionalLight with shadow camera bounds ~ +-35, mapsize 2048. Island receiveShadow, boat cast+receive, palms cast, trunk cast.

Fog: scene.fog = new THREE.Fog(horizonColor, 80, 380) to blend ocean into horizon. Ocean size 400x400 — far edge at 200 from center; camera at ~49 distance; fog end ~380 covers.

Tone mapping: ACESFilmic, exposure ~0.6-0.8 with Sky (Sky is bright). Common: exposure 0.5. renderer.outputColorSpace = SRGBColorSpace (default in 160).

Sky addon: 
```
import { Sky } from 'three/addons/objects/Sky.js';
sky.scale.setScalar(2000); // but fog... sky material ignores fog by default? Sky shader has no fog. fine.
const sun = new THREE.Vector3();
const phi = THREE.MathUtils.degToRad(90 - elevation);
const theta = THREE.MathUtils.degToRad(azimuth);
sun.setFromSphericalCoords(1, phi, theta);
sky.material.uniforms.sunPosition.value.copy(sun);
```
DirectionalLight position = sun * 200, target origin.

Ocean shader details:

Vertex:
```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vCrest;

// wave functions generated

void main() {
  vec3 p = position; // plane rotated -PI/2, so position.xy is plane coords... 
}
```
Careful: PlaneGeometry lies in XY; I'll rotate geometry itself (geometry.rotateX(-PI/2)) so vertices are in XZ with y=0. Then position.xz is world xz (mesh at origin). Good.

Gerstner vertex:
```glsl
vec3 gerstner(vec2 p, float t, out vec3 nrm) { ... }
```
Compute displaced position and analytic normal via tangent/bitangent accumulation:

For each wave i: 
- wa = k_i * A_i (k = 2π/λ)
- f = dot(D, p) * k + t * s + ph
- S = sin(f), C = cos(f)
- horizontal: Q*A*D*C
- y += A*S
- tangent accumulation (for normal): standard GPU Gems formula:

```
B.x += D.x*wa*C... 
```
Let me just use the finite-difference normal from height function — simpler and consistent with heightAt. But Gerstner horizontal shift means the surface point is displaced; finite diff of height at undisplaced p still gives the height-field normal which is what we want visually ("normals from the waves"). I'll compute normal via finite differences of waveHeight with eps 0.35:

```
float hC = waveHeight(p, t);
float hX = waveHeight(p + vec2(eps,0), t);
float hZ = waveHeight(p + vec2(0,eps), t);
vec3 nrm = normalize(vec3(-(hX-hC)/eps, 1.0, -(hZ-hC)/eps));
```
That's 3 evaluations of ~4-wave sum — cheap.

vCrest = clamp((hC / maxH) * 0.5 + 0.5, 0, 1) where maxH = sum of amplitudes.

Fragment:
```glsl
uniform vec3 uSunDir;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uFoamColor;
uniform float uTime;
varying ...

void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPos);
  // add small detail normal perturbation? optional: two moving sine ripples
  float fresnel = pow(1.0 - max(dot(N, V), 0.0), 3.0);
  fresnel = mix(0.04, 1.0, fresnel);
  vec3 col = mix(uDeepColor, uShallowColor, shallowFactor);
  shallowFactor: based on distance to island: shallow = smoothstep(38.0, 20.0, r) — but only near island; also crest foam.
  vec3 skyRef = uSkyColor (or gradient by reflect dir y);
  col = mix(col, skyRef, fresnel * 0.9);
  // sun specular
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N, H), 0.0), 220.0) * 1.5; // tight
  float glint = pow(max(dot(N,H),0.0), 40.0)*0.25;
  col += sunColor * (spec + glint);
  // foam
  float foam = smoothstep(0.75, 0.95, vCrest + noise...) 
  // shore foam: ring
  float shore = smoothstep(30.0, 22.0, r) * (0.5 + 0.5*sin(...)) — animated bands moving in/out: use sin(r*1.5 - t*2)
  foam = clamp(crestFoam + shoreFoam, 0, 1);
  col = mix(col, uFoamColor, foam*0.85);
  gl_FragColor = vec4(col, 1.0);
}
```
Maybe make water slightly transparent? Opaque is fine and simpler; but a touch of transparency (0.95) looks nice over island seabed... keep opaque for reliability.

Add procedural noise in shader for foam breakup: cheap hash-based value noise 2D.

Also detail normal ripple: perturb N with moving high-freq waves for sparkle:
```
vec2 rp = vWorldPos.xz;
float d1 = sin(dot(rp, vec2(1.0, 0.3)) * 3.0 + uTime * 2.0);
...
```
Could fold into normal: N.xz += small. I'll add two moving sine ripples to normal in fragment for sparkle.

Uniforms shared: uTime used by both vertex and fragment — set from state.waveTime which increments by delta. heightAt uses same time. time() returns current wave time.

JS waveHeight must match GLSL exactly: same order of operations, same phases. I'll generate both from WAVES: GLSL string with constants, and JS loop. Phase: include a phase offset per wave (random but fixed).

Gerstner horizontal shift in shader: Q (steepness) * A * D * cos(f). With sum Q*A <= 1 to avoid loops. Keep Q small (0.3-0.5) so horizontal shift is small; heightAt ignores it per spec.

Now the code structure per requirements:

```
// ===== STATE & CONFIG =====
const STATE = { ... };  // single state object
// helpers: noise, rand, etc.

// ===== RENDERER / SCENE / CAMERA / CONTROLS =====
function createRenderer()... but they want top-down define-before-reference with function declarations and init at bottom. "keep only empty-shell placeholders at the top, and defer real initialization and the first call to the very bottom"

So structure:
- const STATE = {...}
- helper function declarations
- block: function initRendererSceneCamera() {...}
- block: function createMaterialsAndGeometries() {...} (all materials/geometries once)
- block: function buildOcean()/buildIsland()/buildPalms()/buildBoat()/buildLights() etc.
- animation functions
- interaction (resize)
- init() at bottom calling everything, then renderer.setAnimationLoop.

Materials/geometries centralized: create them in one function `createAssets()` storing into STATE.assets, called before generation. Since functions are hoisted and called in order at bottom, no TDZ issues as long as I don't reference consts before definition at module top-level. Using function declarations everywhere and calling init() at the very bottom avoids TDZ.

But careful: materials created inside functions and stored in STATE — fine.

Let me now write the code.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

// ============================================================
// STATE & HELPERS
// ============================================================
const STATE = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  controls: null as OrbitControls | null,
  sun: null as THREE.DirectionalLight | null,
  sky: null as Sky | null,
  ocean: null as THREE.Mesh | null,
  oceanUniforms: null as Record<string, THREE.IUniform> | null,
  island: null as THREE.Object3D | null,
  boat: null as THREE.Group | null,
  leaves: null as THREE.InstancedMesh | null,
  palms: [] as PalmData[],
  leafData: [] as LeafData[],
  waveTime: 0,
  clock: null as THREE.Clock | null,
  boatYaw: 0,
};

interface WaveDef { dx: number; dz: number; amp: number; wavelength: number; speed: number; steep: number; phase: number; }

const WAVES: WaveDef[] = [ ... ];
```

Wait — module-level const WAVES is fine (defined before init call at bottom). TDZ only matters if something runs before definition; init runs at bottom. OK.

Wave normalization: normalize (dx,dz). k = 2π/λ.

JS heightAt:

```ts
function waveHeightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) {
    const k = (Math.PI * 2) / w.wavelength;
    const f = (w.dx * x + w.dz * z) * k + t * w.speed + w.phase;
    h += w.amp * Math.sin(f);
  }
  return h;
}
```

GLSL generation:

```ts
function buildWaveGLSL(): string {
  let s = 'float waveHeight(vec2 p, float t) {\n  float h = 0.0;\n';
  for (const w of WAVES) {
    const k = (2*Math.PI/w.wavelength).toFixed(6);
    s += `  h += ${f(w.amp)} * sin(dot(vec2(${f(w.dx)}, ${f(w.dz)}), p) * ${k} + t * ${f(w.speed)} + ${f(w.phase)});\n`;
  }
  s += '  return h;\n}\n';
  return s;
}
```

Also need max amplitude for crest: sum amps.

Vertex shader:

```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

${waveGLSL}

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float t = uTime;
  float h = waveHeight(p, t);
  // Gerstner horizontal shift (visual only)
  vec2 shift = vec2(0.0);
  ... per wave: shift += steep*amp*dir*cos(f)
  pos.x += shift.x; pos.z += shift.y; pos.y += h;
  float e = 0.35;
  float hx = waveHeight(p + vec2(e, 0.0), t);
  float hz = waveHeight(p + vec2(0.0, e), t);
  vec3 nrm = normalize(vec3(-(hx - h)/e, 1.0, -(hz - h)/e));
  vWorldPos = (modelMatrix * vec4(pos,1.0)).xyz;
  vNormalW = nrm; // mesh at origin, no rotation
  vCrest = clamp(h / MAXAMP * 0.5 + 0.5, 0.0, 1.0);
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorldPos, 1.0);
}
```

Hmm, using modelMatrix since mesh at identity anyway.

Fragment shader with noise:

```glsl
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uFoamColor;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){
  vec2 i = floor(p), f = fract(p);
  vec2 u = f*f*(3.0-2.0*f);
  return mix(mix(hash(i), hash(i+vec2(1,0)), u.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), u.x), u.y);
}

void main(){
  vec3 N = normalize(vNormalW);
  // detail ripple normal
  vec2 rp = vWorldPos.xz;
  float r1 = sin(dot(rp, vec2(0.8,0.6))*2.4 + uTime*1.8);
  float r2 = sin(dot(rp, vec2(-0.5,1.0))*3.1 - uTime*2.3);
  N.xz += vec2(r1, r2)*0.06;
  N = normalize(N);
  vec3 V = normalize(cameraPosition - vWorldPos);
  float r = length(vWorldPos.xz);
  float fres = pow(1.0 - max(dot(N,V),0.0), 3.0);
  fres = mix(0.03, 1.0, fres);
  float shallow = smoothstep(46.0, 22.0, r);
  vec3 col = mix(uDeepColor, uShallowColor, shallow*0.85);
  // sky reflection
  vec3 R = reflect(-V, N);
  vec3 skyRef = mix(uSkyColor, uSkyColor*1.2, clamp(R.y,0.0,1.0));
  col = mix(col, skyRef, clamp(fres,0.0,1.0)*0.85);
  // sun specular
  vec3 H = normalize(uSunDir + V);
  float ndh = max(dot(N,H),0.0);
  float spec = pow(ndh, 350.0)*2.0 + pow(ndh, 60.0)*0.25;
  col += uSunColor * spec;
  // foam: crest + shore
  float n = noise(rp*1.4 + uTime*0.35);
  float crestFoam = smoothstep(0.72, 0.92, vCrest*0.75 + n*0.35);
  float shoreBand = smoothstep(30.0, 24.0, r) * smoothstep(10.0, 16.0, r);
  float pulse = 0.5 + 0.5*sin(r*1.4 - uTime*1.6);
  float shoreFoam = shoreBand * smoothstep(0.45, 0.85, pulse + n*0.4);
  float foam = clamp(crestFoam + shoreFoam, 0.0, 1.0);
  col = mix(col, uFoamColor, foam*0.9);
  gl_FragColor = vec4(col, 1.0);
}
```

Shallow factor: island radius ~ up to 25; shallow ring from 46 to 22 covers underwater slope. Good.

Note: spec with ACES tonemapping will look fine.

Sky: 

```ts
const sky = new Sky();
sky.scale.setScalar(4500);
const uniforms = sky.material.uniforms;
uniforms.turbidity.value = 6;
uniforms.rayleigh.value = 1.8;
uniforms.mieCoefficient.value = 0.004;
uniforms.mieDirectionalG.value = 0.85;
const elevation = 28, azimuth = 135;
const phi = THREE.MathUtils.degToRad(90 - elevation);
const theta = THREE.MathUtils.degToRad(azimuth);
sunDir.setFromSphericalCoords(1, phi, theta);
uniforms.sunPosition.value.copy(sunDir);
```

Sun light: position sunDir*300, castShadow, shadow.camera left/right/top/bottom ±40, near 1 far 600, mapSize 2048, bias -0.0005, normalBias 0.02? Use normalBias 0.5 for large scene... typical: bias -0.0002, normalBias 0.02–0.05. I'll set normalBias 0.05, bias -0.0003.

Hemisphere light: sky color / ground color, intensity 0.6. Plus small ambient maybe not needed.

Exposure: 0.55 with Sky is typical (Sky examples use 0.5). I'll use 0.6.

Fog: color matching horizon ~ light blue: 0xbfd9e8? With Sky, horizon is pale. Use fog color 0xcfe4ee, near 120, far 900? Ocean extends to 200 radius; camera distance ~49; farthest water ~250 from camera. Fog from 150 to 700? "blends the far ocean into the horizon" — fog near 100, far 600. But fog affects island slightly — island at ~49 distance, negligible. Use Fog(0xcfe4ee, 120, 650). Hmm Sky dome radius 4500 — Sky material doesn't apply fog. Good.

Ocean geometry: PlaneGeometry(400, 400, 220, 220) rotated. 220 segments = 48k vertices, fine. Spec says <=256. Use 256? 256x256 = 65k verts, fine on mid-range. I'll use 240 to be safe... 256 is allowed; use 256 for smoothness? Vertex shader cost trivial. Use 256.

Island geometry: PlaneGeometry(80, 80, 180, 180) rotated, displace. 32k verts fine. Vertex colors:

```ts
function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const peak = 9.5;
  const sigma = 13;
  let h = peak * Math.exp(-(r*r)/(2*sigma*sigma));
  // ridges noise
  h += 1.6 * noise2(x*0.15, z*0.15) * Math.exp(-(r*r)/(2*16*16));
  // seabed fall
  h -= smoothstep-ish...
  if r > 20: h = -2 - (r-20)*0.15 ... 
}
```

Let me design: base gaussian peak 9.5 at sigma 13 → at r=13, h = 9.5*e^-0.5 ≈ 5.8; at r=20, ≈ 9.5*e^{-1.18}≈2.9; at r=26, 9.5*e^{-1.97}≈1.35; r=30: 9.5*e^{-2.66}=0.67. Hmm shoreline (h=0) around r≈33. Island "30 to 50 units across" — diameter at waterline ~66 too big. Reduce sigma to 10: r=20: 9.5*e^{-2}=1.28; r=24: 9.5*e^{-2.88}=0.46; r=26: 0.21. Waterline ~25.5 → diameter ~51. Slightly big; sigma 9: r=22: 9.5*e^{-1.51}=2.1; r=26: 9.5*e^{-4.23}=0.15. Waterline ~25.8? compute: h=0 when exp=0 → never; h crosses 0 when noise subtracted... Let me add explicit seabed: h = peak*exp(...) + noiseTerm - seabedDip where seabedDip = smoothstep(18, 40, r)*6. Then waterline where gaussian ~ dip. At r=22: gaussian 2.1 + noise - smoothstep(18,40,22)= (4/22=0.18→ smooth 0.093)*6=0.56 → ~1.5 above. r=26: gaussian 0.15, smoothstep(18,40,26)= (8/22=0.36→0.28)*6=1.7 → -1.5. Waterline ~24. Diameter ~48. OK within 30-50. Peak ~9.5+noise ≤ 11. Good (5-15).

Value noise implementation (JS):

```ts
function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
function vnoise(x: number, y: number): number {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf*xf*(3-2*xf), v = yf*yf*(3-2*yf);
  const a = hash2(xi,yi), b = hash2(xi+1,yi), c = hash2(xi,yi+1), d = hash2(xi+1,yi+1);
  return a + (b-a)*u + (c-a)*v + (a-b-c+d)*u*v;
}
function fbm(x:number,y:number){ return vnoise(x,y)*0.6 + vnoise(x*2.1+5.2,y*2.1+1.3)*0.3 + vnoise(x*4.3+9.1,y*4.3+7.7)*0.1; }
```

Colors:
- sand: 0xd9c08a-ish (0.85,0.75,0.55)
- grass: 0x4d7a3a
- rock: 0x8a8578
- deep sand/sea floor: 0x9a8f6a darkened

Color by height & slope:
```
if h < 0.4: sand
else if h < 1.6: sand blend to grass
grass up to 6, rock by slope > 0.55 or h > 7.5
underwater: darker sand -> deep
```
Compute slope from normal after computeVertexNormals: do displacement first, computeVertexNormals, then color per vertex using position y and normal.y.

Beach smoothing: also flatten slightly near waterline? Not needed.

Island receiveShadow = true. Material: MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0 }). Flat shading? Smooth looks better with fbm. Keep smooth.

Palms: choose positions: sample random angles/radii, accept if 2.5 < h < 6 and slope ok. 6 palms. Trunk: curved — build via TubeGeometry along CatmullRom curve leaning outward, or stacked cylinder segments. TubeGeometry with radius taper not supported (constant radius). Use custom: create trunk as series of 6 cylinder segments each offset along curve with decreasing radius — merge? They can be separate meshes (only leaves constrained to one InstancedMesh). 6 palms × 6 segments = 36 meshes, fine. Or use LatheGeometry? Simpler: one trunk per palm as a TubeGeometry along a curve with radius constant 0.14 — acceptable, plus a slightly wider base? I'll do stacked segments with taper for nicer look. Actually simplest robust: create trunk geometry once (a curved tapered trunk via custom BufferGeometry or TubeGeometry with fixed radius) and reuse with different scales/rotations. Taper: I can modify a TubeGeometry: after creation, scale vertices radially by (1 - t*0.35) based on uv.y? TubeGeometry uv.x runs along path? TubeGeometry uv: u along tubular segments (length), v around. So scale vertex offset from curve point by factor based on uv.x — but need curve points to compute offset... Simpler: stacked cylinder segments approach with shared geometries: create 5 cylinder geometries (or one cylinder scaled per segment). I'll create one CylinderGeometry(0.85, 1, 1, 7) unit and scale per segment: radius top/bottom via scale? Cylinder scaled uniformly can't taper per segment... Each segment: radius r_i, scale (r_i, len_i, r_i). Segment i radius = lerp(0.22, 0.13, i/5). Fine — one shared unit cylinder geometry, per-mesh scale. Trunk material shared brown.

Curve: trunk leans in direction `leanDir` with total lean angle ~0.25-0.45 rad over height H. Position segments along quadratic curve. Top position computed; fronds attach there.

Fronds (leaves): one InstancedMesh, count = palms × frondsPerPalm (7) = 42 ≥ 30. Geometry: custom frond: PlaneGeometry(2.4, 0.55, 10, 1); modify: for each vertex, x along length 0..2.4 (translate so base at 0), width taper: y *= (1 - x/2.4*0.85) plus droop: z = -curve... Let me define frond in local space: length along +X, width along Z? PlaneGeometry is XY plane; I'll rotate to make length X: plane (width=2.4 along X after rotateY?) Let me just build BufferGeometry manually? Easier: PlaneGeometry(2.4, 0.55, 10, 1) → rotateX(-PI/2)? Hmm.

Plan: geometry = new THREE.PlaneGeometry(2.4, 0.6, 10, 2); then for each vertex: 
- u = (x + 1.2)/2.4 (0 at base... plane x from -1.2..1.2; shift: x += 1.2 so 0..2.4)
- droop: z += -(u*u)*1.1 (bend downward in z? we want droop in Y). Set y -= u*u*1.0 (droop along -y), taper width: y (which is the width axis before rotation?) 

PlaneGeometry(2.4, 0.6): x along length, y along width (0.6). Taper: scale y by (1-u*0.8). Droop: z -= u*u*0.9. Then the frond lies mostly in XZ plane drooping — but leaves should be vertical-ish planes? Palm fronds are like ribbons arcing: they extend outward and droop. If geometry is in XY plane (vertical), length X, width Y, droop Z — then when placed with rotation, frond is vertical ribbon arcing down. Real fronds: ribbon that arcs downward, so local: length X, width Y (ribbon width), and curve in the XY plane? The arc is in the plane containing length and vertical. So keep geometry in XY plane: length X, width Y, droop = y -= u*u*1.0 plus taper width. Then instance rotation: yaw around Y to fan out, and initial pitch: rotate around Z (local) to give each frond a downward angle? If frond lies in XY plane and we rotate around Z by -angle, the length tilts downward. Then yaw around Y to distribute. Sway: additional small rotation around Z (local) or around the axis perpendicular... For sway, rotate around local Z by sin(t)*0.06 plus around X small. Compose quaternion: q = qYaw(angle_i) * qTilt(pitch_i + sway). Using Euler order 'YZX'? Let me construct: 

```
const e = new THREE.Euler(0, yaw, 0); // then multiply tilt around Z? 
```
Order: first tilt in local frame then yaw: q = qYaw * qTilt where qTilt = Euler(0,0,tilt). Quaternion multiply: qYaw.multiply(qTilt). tilt ≈ -0.55 + variation + sway. This gives fronds radiating horizontally-ish and drooping? Wait tilt around Z rotates +X toward +Y (positive) — we want downward: negative tilt (rotate +X below horizon): tilt = -0.9 rad? Then frond points down-out. Hmm but the geometry already droops via y -= u²·1.0. If we tilt -0.9, base goes steeply down. Choose tilt ≈ -0.25 to -0.6 varying per frond, plus droop built in. Top of trunk fronds usually arc up then out. Fine — aesthetics by tuning: tilt0 = -0.35 + rand*0.25, droop 1.1.

Also add a "crown" of coconuts? skip.

InstancedMesh with MeshStandardMaterial({ color: green, side: DoubleSide, roughness: 0.8 }). Vertex colors for gradient? Could add color attribute: base darker, tip yellow-green. InstancedMesh supports vertex colors per geometry — yes, geometry attribute color works with material vertexColors: true. Add gradient: color lerp dark green → light yellow-green by u. Nice touch.

Sway update per frame:

```
for i in leaves:
  d = leafData[i]
  sway = Math.sin(t*1.3 + d.phase) * 0.08 + Math.sin(t*2.1 + d.phase*1.7)*0.03
  q.setFromEuler(euler.set(0, d.yaw, d.tilt + sway))
  // also small twist around X: euler x = sin(t+phase)*0.05
  m.compose(d.top, q, one)
  leaves.setMatrixAt(i, m)
leaves.instanceMatrix.needsUpdate = true
```

Wait Euler order default 'XYZ': applies... q = Rx*Ry*Rz? THREE Euler XYZ: rotation matrix = Rz? Actually in three.js, Euler order 'XYZ' means R = Rx * Ry * Rz? Let me recall: Quaternion.setFromEuler for 'XYZ' composes q = qx * qy * qz. So applying to vector: v' = qx(qy(qz v)). So Z applied first, then Y, then X. I want: tilt around Z first (in frond local), then yaw around Y: v' = qYaw(qTilt v) → with order 'YXZ'? For 'YXZ': q = qy * qx * qz → v' = qy(qx(qz v)). So set euler order 'YXZ' with y=yaw, z=tilt, x=swayTwist. 

Trunk top position d.top: Vector3 world (island at origin, so world = local). Fronds instanced mesh added to scene (world space) — or to island group. Island group at origin identity; add leaves to scene directly, positions in world. Fine.

Palm positions: choose 6 fixed-ish spots via seeded rand, ensure h in [2, 6.5], slope moderate. Compute slope via finite difference of islandHeight.

Boat details:

Hull geometry: custom BufferGeometry. Parameters: length L=4.2, beam B=1.7, depth D=0.85. Stations along z from -L/2 (stern) to +L/2 (bow). half-width profile: w(z) = B/2 * shape; shape: at stern 0.85, midship 1.0, bow → 0. Use w(t) = B/2 * sqrt(1 - (2t-1)^2 * something)? Let me param t in [0,1] from stern to bow:
- For t<0.5 (stern half): width factor = 0.85 + 0.15*(t/0.5)*2? Let me simpler: w(t) = B/2 * sin( π * (0.15 + 0.85*t) )^0.7? Hmm.

Classic: w(t) = B/2 * (1 - (2t-1)^2)^0.6 gives 0 at both ends (bow pointy, stern pointy too). Stern should be somewhat flat: use w(t) = B/2 * (1-(2t-1)^2)^0.6 with min clamp: max(w, 0.06*B/2) and for t near 0 make it flat: blend. Simpler: w(t) = B/2 * Math.pow(Math.sin(Math.PI * (0.12 + 0.88 * t)), 0.65). At t=0: sin(0.12π)=0.368^0.65≈0.52 → stern width 0.52*B/2*... hmm that gives stern half width 0.44 vs max 0.85. OK-ish. Actually let me just do: w(t) = B/2 * (0.55 + 0.45*sin(π*t)^0.5) * (1 - smoothstep(0.75,1,t)^1.5)... I'm overcomplicating.

Use: w(t) = B/2 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.8) * 0.5 + ... no.

Practical approach used often: w(t) = B/2 * sqrt(1 - (2t-1)^2) for t in [0.15, 1] and stern flat from 0..0.15. Let me define:

```
function hullHalfWidth(t: number, B: number): number {
  const x = 2*t - 1; // -1..1
  const base = Math.sqrt(Math.max(0, 1 - x*x));
  const shaped = Math.pow(base, 0.65);
  // flatten stern: for t<0.18, blend toward 0.92
  const stern = 0.92 - 0.08*THREE.MathUtils.smoothstep(t, 0.0, 0.35);
  ...
}
```

Hmm smoothstep signature: THREE.MathUtils.smoothstep(x, min, max). 

Honestly, a cleaner hull: build from cross-sections where each section is a half-ellipse from gunwale to keel:

Section at t: width w(t), depth d(t) (deeper midship). Vertices around section: for angle a in [0..π] (from port gunwale down around keel to starboard): point = (w*cos(a)... let me param: for j in 0..N: a = π * j/N (0..π): x = w(t)*cos(a) (from +w to -w), y = -d(t)*sin(a) (from 0 down to -d). So section is a half-ellipse, open at top (gunwale y=0). Then deck covers top. Bow/stern close: at t=1, w→~0.02 (near point); at t=0 (stern) w = 0.8*B/2 and cap with transom (flat panel). 

d(t) = D * (0.55 + 0.45*sin(π*t))^? deeper midship: d(t) = D*(0.45 + 0.55*Math.sin(Math.PI*Math.min(1, t*1.15)))? At bow t=1: sin(π*1)=0 → d=0.45D... bow should rise: also raise keel line toward bow: y offset of section center: yc(t) = rise * (t^2) for bow (bow rises), stern slight. Let me: yc(t) = D*0.35*Math.pow(Math.max(0,(t-0.55)/0.45),2) — bow lift. And sheer (gunwale line rises at bow and stern): gunwale y = sheer(t) = 0.25*Math.pow(Math.abs(2t-1), 1.8) + 0.1.

So vertex: y = sheer(t) - d(t)*sin(a)... wait section: gunwale at y=sheer, keel at y = sheer - d. Point: y = sheer(t) - d(t)*sin(a). x = w(t)*cos(a). z = (t-0.5)*L.

Faces: grid over (t segments M=14) × (a segments N=10). Plus transom cap at t=0 (fan across the half-ellipse), bow closes automatically since w→0.02. Deck: separate plane-ish mesh: a shape covering top: use Shape (top view outline) extruded thin, or a flat fan grid at y = sheer + small. Deck: build grid over t and across width: for t, across s in [-1,1]: x = s*w(t)*0.96, y = sheer(t)+0.02, z=... That's a simple grid geometry. Material wood color.

Gunwale rim: skip or add torus-ish? skip.

Cabin: BoxGeometry(1.1, 0.55, 1.6) rounded? plus roof box slightly bigger thin. Place at z=-0.3, y=sheer+... deck at midship sheer ≈ 0.1+... midship sheer(t=0.5)=0.1. Cabin base y=0.12, center y=0.12+0.275. 

Mast: CylinderGeometry(0.05,0.07,3.2) at z=0.35, base y=0.1 → center y=0.1+1.6. Boom: cylinder radius 0.04 length 1.9 rotated to horizontal along z at y=0.9. Sail: triangle from mast top (y≈3.1, z=0.35) to boom end (z=2.1, y=0.95) to mast at boom (y=0.95,z=0.35): main triangle in YZ plane. Build custom geometry with slight belly: subdivide and offset x by curve. Simple: BufferGeometry with vertices forming 2 triangles strip? Use a Shape: moveTo(0,0) lineTo(0, 2.1) lineTo(1.75, 0) — in local XY, then ShapeGeometry, then rotate so it lies in YZ plane (rotateY(π/2)?). ShapeGeometry lies in XY; rotate Y by 90° → lies in ZY plane. Then position at mast. Add slight camber by displacing x (after rotation, x is out-of-plane) proportional to product of barycentric... keep flat but DoubleSide white; add a second smaller jib sail at front: triangle from bow (z=1.9,y=0.35) to mast top. Nice.

Also a small flag at mast top? cute: tiny triangle red. Optional — add, cheap.

Rudder? skip.

Boat materials: hull painted white with colored stripe? Use two materials: hull white (0xf2f4f6), trim teal (0x2a9d8f), deck wood (0xb08954), cabin white, roof teal, sail off-white (0xfdfbf3), mast brown.

Hull mesh castShadow, receiveShadow.

Boat group: position set each frame; children defined in local space. rotation.order = 'YXZ'.

Bobbing update:

```
function updateBoat(t: number) {
  const g = STATE.boat!;
  const bx = 12 + Math.sin(t*0.05)*1.6;
  const bz = 14 + Math.cos(t*0.043)*1.3;
  const h = waveHeightAt(bx, bz, t);
  g.position.set(bx, h + 0.42, bz);
  const yaw = STATE.boatYaw;
  const fx = Math.sin(yaw), fz = Math.cos(yaw);
  const dist = 2.0;
  const hF = waveHeightAt(bx + fx*dist, bz + fz*dist, t);
  const hB = waveHeightAt(bx - fx*dist, bz - fz*dist, t);
  const rx = Math.cos(yaw), rz = -Math.sin(yaw); // local +x in world (for yaw about Y: x' = x cos + z sin? )
```

Local +X in world after rotation.y = yaw: world dir = (cos(yaw), 0, -sin(yaw)). Check: rotation.y=0 → +X=(1,0,0) ✓. rotation.y=π/2 → +X should be... rotating +X by +90° about Y gives (cos90, 0, -sin90)=(0,0,-1) ✓ (right-hand: +Y rotation moves +X toward -Z). Good: rx=cos(yaw), rz=-sin(yaw).

```
  const hR = waveHeightAt(bx+rx*0.8, bz+rz*0.8, t);
  const hL = waveHeightAt(bx-rx*0.8, bz-rz*0.8, t);
  const pitch = Math.atan2(hB - hF, 2*dist); // bow up when hF>hB → negative rotation.x ✓
  const roll = Math.atan2(hR - hL, 1.6);
  g.rotation.y = yaw;
  g.rotation.x = pitch + Math.sin(t*0.9)*0.02;
  g.rotation.z = roll + Math.sin(t*0.7+1.3)*0.02;
}
```

Wait pitch sign: rotation.x positive rotates +Z downward (bow down). If hF > hB (front higher), bow should rise → rotation.x negative. atan2(hB-hF) < 0 ✓.

Roll: rotation.z positive moves +X up? Rotation about +Z: +X rotates toward +Y → +X (starboard) rises. If hR > hL → starboard higher → rotation.z positive = atan2(hR-hL) ✓.

Boat yaw: face bow toward island: direction from boat to origin = (-12,-14). yaw = atan2(dirX, dirZ) with forward = +Z local (bow at +z). yaw = atan2(-12, -14) ≈ atan2(-0.65, -0.76) ≈ -2.43 rad. Fine.

Offset 0.42: hull depth 0.85, gunwale at sheer~0.1-0.35; waterline should be mid-hull: position y = h + 0.42 puts keel (y=-0.85+0.42=-0.43 below water) and gunwale at ~0.5 above water. Good.

Expose:

```
(window as any).__ocean = { heightAt: waveHeightAt, time: () => STATE.waveTime };
(window as any).__boat = STATE.boat;
(window as any).__island = STATE.island;
(window as any).__leaves = STATE.leaves;
(window as any).__sun = STATE.sun;
(window as any).__scene/__camera/__renderer
```

Note: `time()` returns wave time shader uses — since uTime = STATE.waveTime and waveTime increments by dt each frame, and heightAt(x,z,t) uses passed t. ✓.

Animation loop:

```
function animate() {
  const dt = Math.min(STATE.clock!.getDelta(), 0.05);
  STATE.waveTime += dt;
  updateBoat(STATE.waveTime);
  updateLeaves(STATE.waveTime);
  STATE.controls!.update();
  STATE.renderer!.render(STATE.scene, STATE.camera);
}
renderer.setAnimationLoop(animate);
```

waveTime increments with real dt — matches "time in seconds that the shader uses right now". 

Resize handler.

Camera: PerspectiveCamera(55, aspect, 0.1, 5000), position (35,12,35), controls.target (0,2,0), enableDamping, maxPolarAngle < π/2 - 0.05 to avoid going under water, minDistance 10 maxDistance 150. controls.update() once.

OrbitControls import from 'three/addons/controls/OrbitControls.js'.

Lights: 
- sun DirectionalLight color 0xfff2dd intensity ~2.2? With physically correct lighting in r160 (default useLegacyLights=false), intensities: DirectionalLight 2-3 with ACES. Sky example uses directional? The sky example sets sun via sky only and directional? I'll set sun intensity 2.5, hemisphere 0.5. Tune: exposure 0.6.

Shadow camera: d=45; left -45 right 45 top 45 bottom -45; near 50 far 600 (light positioned at sunDir*300). mapSize 2048.

Also add subtle ambient? Hemisphere covers it.

Renderer: antialias true, setPixelRatio(min(devicePixelRatio, 2)), shadowMap enabled, PCFSoftShadowMap, toneMapping ACESFilmic, exposure 0.6, outputColorSpace default sRGB in r160 (explicitly set anyway).

Now island geometry code:

```ts
function buildIsland(): void {
  const size = 90, seg = 190;
  const geo = new THREE.PlaneGeometry(size, size, seg, seg);
  geo.rotateX(-Math.PI/2);
  const pos = geo.attributes.position;
  for (let i=0;i<pos.count;i++){
    const x = pos.getX(i), z = pos.getZ(i);
    pos.setY(i, islandHeight(x,z));
  }
  geo.computeVertexNormals();
  // colors
  const colors = new Float32Array(pos.count*3);
  const nrm = geo.attributes.normal;
  const c = new THREE.Color();
  for (let i=0;i<pos.count;i++){
    const y = pos.getY(i);
    const slope = 1 - nrm.getY(i); // 0 flat
    colorForIsland(x?, z?, y, slope, c) — need x,z again: pos.getX
    colors.set...
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors,3));
  const mesh = new THREE.Mesh(geo, STATE.assets.islandMat);
  mesh.receiveShadow = true;
  STATE.scene.add(mesh);
  STATE.island = mesh;
}
```

islandHeight:

```ts
function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const peak = 10.0;
  const sigma = 9.5;
  let h = peak * Math.exp(-(r*r)/(2*sigma*sigma));
  const mask = Math.exp(-(r*r)/(2*15*15));
  h += (fbm(x*0.12+3.7, z*0.12+9.1)-0.5) * 6.0 * mask; // ±3
  h += (fbm(x*0.45+1.3, z*0.45+4.2)-0.5) * 1.6 * mask;
  // seabed
  const dip = smoothstep(16, 42, r) * 7.0;
  h -= dip;
  // ensure deep floor
  if (r > 42) h = -7 + (fbm(x*0.3,z*0.3)-0.5)*0.5;
  return h;
}
```

Peak: 10 + up to 3 = 13 max, typical ~10. Within 5-15 ✓. Waterline: h=0 → gaussian 10*exp(-r²/180.5) = dip(r). At r=20: gauss=10*exp(-2.215)=1.09; dip=smoothstep(16,42,20): (4/26=0.1538)→s=0.066*7=0.46; noise ±3*mask(exp(-400/450)=0.41→±1.2). Could be above or below. Waterline maybe r≈21-24. Diameter 42-48 ✓.

Color function:

```ts
function islandColor(y: number, slope: number, out: THREE.Color) {
  const sand = new THREE.Color(0xdcc48f); // avoid alloc: predefine consts
  ...
  if (y < 0.25) out.copy(deepSand)... 
}
```

Predefine color consts at module level: SAND, GRASS, ROCK, etc. Allocation-free in loop.

Rules:
- y < 0.1: mix deepSand(0x8f8461)→sand by y from -3..0.1
- 0.1..1.4: sand (slightly lighter wet band near 0.3)
- 1.4..2.2: sand→grass mix
- above: grass; slope>0.35 or y>8: rock; blend rock by smoothstep.
- noise variation: multiply 0.92..1.08 via fbm.

Beach should ring the waterline nicely.

Palm placement: 

```ts
const palmSpots: {x,z}[] = [];
let tries = 0;
while (palmSpots.length < 6 && tries < 400) {
  tries++;
  const a = rand()*2π, r = 6 + rand()*14;
  const x = cos(a)*r, z = sin(a)*r;
  const h = islandHeight(x,z);
  if (h < 2.2 || h > 7.5) continue;
  const s = Math.abs(islandHeight(x+0.6,z)-h)+Math.abs(islandHeight(x,z+0.6)-h);
  if (s > 1.2) continue;
  // min distance between palms
  if (palmSpots.some(p=>Math.hypot(p.x-x,p.z-z)<4)) continue;
  palmSpots.push({x,z,h});
}
```

Use seeded RNG for determinism: mulberry32.

Trunk build per palm:

```ts
function buildPalm(px, pz, baseH, rng): { top: Vector3 } {
  const group = new THREE.Group();
  const H = 5 + rng()*2;
  const leanA = rng()*Math.PI*2;
  const lean = 0.18 + rng()*0.25;
  const segs = 6;
  let pos = new THREE.Vector3(px, baseH-0.1, pz);
  const dir = new THREE.Vector3(Math.cos(leanA), 0, Math.sin(leanA));
  let p = pos.clone();
  for (let i=0;i<segs;i++){
    const t0 = i/segs, t1=(i+1)/segs;
    const segLen = H/segs;
    // point on curve
    const curvePoint = (t:number) => new THREE.Vector3(
      px + dir.x * lean * H * t*t,
      baseH - 0.1 + H * t,
      pz + dir.z * lean * H * t*t
    );
    const a = curvePoint(t0), b = curvePoint(t1);
    const mid = a.clone().add(b).multiplyScalar(0.5);
    const seg = new THREE.Mesh(STATE.assets.trunkGeo, STATE.assets.trunkMat);
    seg.position.copy(mid);
    seg.scale.set(0.20*(1-0.45*t0), segLen*1.06, 0.20*(1-0.45*t0));
    seg.lookAt? orient along b-a:
    seg.quaternion.setFromUnitVectors(up, b-a normalized);
    seg.castShadow = true;
    group.add(seg);
  }
  const top = curvePoint(1);
  STATE.scene.add(group)? or island group. add to scene.
  return top;
}
```

CylinderGeometry(1,1,1,7) unit: radius 1 → scale x/z by radius, y by length. Cylinder axis along Y ✓. setFromUnitVectors(up, dir) ✓.

Fronds per palm: 7. Total 42.

Leaf geometry creation:

```ts
function createFrondGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(2.6, 0.5, 12, 1);
  geo.translate(1.3, 0, 0); // base at origin, extends +X
  const pos = geo.attributes.position;
  const colors = new Float32Array(pos.count*3);
  const cBase = new THREE.Color(0x2f6b2f), cTip = new THREE.Color(0x8fbf4f);
  for (i...) {
    const x = pos.getX(i);
    const u = x/2.6;
    const taper = 1 - u*0.85;
    pos.setY(i, pos.getY(i)*taper);
    pos.setZ(i, -(u*u)*1.15); // droop... 
```

Wait plane is XY; droop should bend out of plane? If frond is a vertical ribbon (XY plane), drooping means the tip curves down in Y: pos.setY(i, y*taper - u*u*1.0). That keeps ribbon in XY plane curving down. Then instance tilt around Z angles it outward. Hmm, but then ribbon width is vertical-ish after tilt — real fronds: ribbon plane roughly horizontal-ish with V-fold. Add slight V-fold: fold along center: z += |y|*0.35 (fold up in z). With DoubleSide material it's fine.

Actually simpler visual: frond in XZ-horizontal-ish plane: rotate plane to horizontal: geo.rotateX(-π/2) → plane in XZ, width along Z, then droop: y -= u²*1.1, taper width z *= (1-u*0.85), fold: y += |z|*0.25. Then frond extends +X horizontally drooping down. Then tilt around Z slight (-0.15) and yaw around Y. This looks more like palm fronds from distance. I'll do this.

Colors: gradient along u: dark green base → yellow-green tip.

Leaf data per instance: { top: Vector3, yaw: number, tilt: number, phase: number }.

Update:

```ts
const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(1,1,1), p = new THREE.Vector3();
function updateLeaves(t: number) {
  const leaves = STATE.leaves!;
  for (let i=0;i<STATE.leafData.length;i++){
    const d = STATE.leafData[i];
    const sway = Math.sin(t*1.4 + d.phase)*0.07 + Math.sin(t*2.3 + d.phase*1.7)*0.03;
    e.set(Math.sin(t*1.1+d.phase)*0.04, d.yaw, d.tilt + sway, 'YXZ');
    q.setFromEuler(e);
    m.compose(d.top, q, ONE);
    leaves.setMatrixAt(i, m);
  }
  leaves.instanceMatrix.needsUpdate = true;
}
```

Euler order param: new THREE.Euler(x,y,z,order) — e.set(x,y,z,order) ✓.

Ocean mesh: castShadow false, receiveShadow false.

Also maybe add a few rocks on island? Optional; adds quality. Small: 5 dodecahedron rocks scattered, gray, castShadow. Cheap. I'll add.

Also maybe gentle clouds? Sky handles look. Skip.

Seagulls? skip.

Now, uniforms for ocean material:

```ts
STATE.oceanUniforms = {
  uTime: { value: 0 },
  uSunDir: { value: sunDir.clone() },
  uSunColor: { value: new THREE.Color(0xfff1d6) },
  uDeepColor: { value: new THREE.Color(0x06334e) },
  uShallowColor: { value: new THREE.Color(0x1b7f8c) },
  uSkyColor: { value: new THREE.Color(0x9fc8e8) },
  uFoamColor: { value: new THREE.Color(0xf4fbfa) },
};
```

ShaderMaterial:

```ts
new THREE.ShaderMaterial({
  uniforms: STATE.oceanUniforms,
  vertexShader: OCEAN_VERT,
  fragmentShader: OCEAN_FRAG,
});
```

GLSL strings as module-level consts built by function — but module-level const initialized by calling function at definition time: fine (function declared, hoisted; WAVES defined above it). Order: WAVES const first, then buildGLSL functions, then const OCEAN_VERT = `...${buildWaveGLSL()}...`. Template literal at module top-level executes in order — ensure WAVES defined before. ✓.

Deep color: with ACES and exposure, deep 0x06334e might be dark; fine.

Sun direction: choose azimuth/elevation so boat and island lit nicely from camera at (35,12,35). Camera looks toward origin from +x+z. Sun from opposite-ish side for front lighting? If sun behind camera, scene flat-lit; nicer with sun from side/back creating specular glitter on water toward camera? Specular visible when sun reflection aligns with view — sun roughly opposite camera across scene. Put sun azimuth such that sun is at (-x, +z)?? Let's place sun at azimuth 225° (southwest... whatever) elevation 30°: sunDir = setFromSphericalCoords(1, φ=60°, θ=225°) → x = sinφ sinθ? THREE Spherical: x = r sinφ sinθ, y = r cosφ, z = r sinφ cosθ. θ=225°: sinθ=-0.707, cosθ=-0.707 → sun at (-0.61, 0.5, -0.61). Sun behind island from camera view → island backlit, boat rim... hmm backlight makes scene dark on camera side. Better sun from the right-front: azimuth ~ 40°: sun at (0.55,0.5,0.67)?? that's toward camera (camera at +x+z). Sun near camera direction → water specular toward camera = glitter ✓, front-lit scene ✓. Slight offset: azimuth 25°, elevation 26°: sunDir ≈ (sin26°*sin25°, cos26°, sin26°*cos25°) = (0.438*0.423, 0.899, 0.438*0.906) = (0.185, 0.899, 0.397). Elevation high → shadows short. Elevation 24°: y=0.914? cos24=0.914, sin24=0.407. sunDir=(0.172,0.914,0.369). Pretty high. Lower elevation 18°: y=0.951? cos18=0.951, sin18=0.309: (0.131,0.951,0.280). Hmm elevation is angle from horizon: y=cos(φ) where φ=90-elev. elev 18 → y=0.309! Let me recompute: φ = 90-18 = 72°, cos72 = 0.309, sin72=0.951. sunDir=(0.951*sin25, 0.309, 0.951*cos25)=(0.401,0.309,0.863). Good low sun, warm light, long shadows, glitter on water toward camera ✓.

Shadow camera far: light at sunDir*250, distance to origin 250; far 250+80=330? set near 100, far 500. Bounds ±45.

Sky settings: turbidity 8, rayleigh 2, mie 0.005, g 0.8. Exposure 0.65.

Fog color: pick horizon-ish 0xcfe0ea... With Sky, horizon near sun is warm; fog uniform color fine: 0xc8dce8.

Water colors vs sky reflection color: uSkyColor should match sky horizon ~ pale blue 0xa8cbe0.

Now check "waves clearly visible crest-to-trough 0.5–2": sum amps = 0.55+0.35+0.25+0.12 = 1.27 → crest-to-trough up to 2.5 max, typical ~1.3. Slightly high; reduce: 0.5+0.32+0.22+0.1 = 1.14 → c2t ~2.3 max, ~1.1 typical. OK within range.

Wavelengths: 26, 13, 6.5, 3.2. Directions varied. Speeds: 0.9, 1.4, 2.0, 2.8 (rad/s scale). Phases: random fixed.

Steepness Q for Gerstner: 0.35, 0.3, 0.25, 0.2 — horizontal shift = Q*A ≤ 0.18 max, small ✓.

GLSL waveHeight with dot(dir, p)*k + t*speed + phase. JS same. Float precision: use enough decimals; JS Math.sin vs GLSL sin minor differences acceptable ("must match the picture" — visually identical).

Now write OCEAN vertex shader fully:

```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

${waveGLSL}

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float t = uTime;
  float h = waveHeight(p, t);
  vec2 shift = vec2(0.0);
  // gerstner shifts (same waves)
  shift += ${...}
```

I'll generate the shift code in the same generator to guarantee sync: generate both waveHeight and a gerstnerShift function:

```glsl
vec2 gerstnerShift(vec2 p, float t) {
  vec2 s = vec2(0.0);
  s += steep1*amp1*vec2(dx1,dz1)*cos(dot(vec2(dx1,dz1),p)*k1 + t*sp1 + ph1);
  ...
  return s;
}
```

Then vertex uses it. 

MAXAMP as const injected.

Fragment: as sketched. Also alpha? opaque.

One more consideration: `cameraPosition` is available in fragment shader of ShaderMaterial? `cameraPosition` is a built-in uniform in vertex shader; in fragment it's also declared by three (uniform vec3 cameraPosition is added to fragment prefix? Yes — three.js includes `uniform vec3 cameraPosition;` in the fragment shader prefix for ShaderMaterial? Let me recall: WebGLProgram prefixFragment includes cameraPosition? Checking memory: prefixVertex includes cameraPosition, viewMatrix, etc. prefixFragment includes... I believe fragment prefix includes `uniform vec3 cameraPosition;` — yes, in three.js fragment shader prefix there is cameraPosition (used by many built-in materials in fragment, e.g., for fog? fog uses vFogDepth). Hmm. Actually I recall fragment prefix contains: precision, defines, uniforms like map, cameraPosition? Let me think: built-in material fragment shaders use `cameraPosition`? e.g., normal_fragment_begin uses `vec3 viewPosition = -mvPosition.xyz`... In lights_fragment... `getDirectionalLightInfo`... I'm fairly certain `uniform vec3 cameraPosition;` IS in the fragment prefix (it's in WebGLProgram.js prefixFragment: "uniform mat4 viewMatrix; uniform vec3 cameraPosition; uniform bool isOrthographic;" — yes! I remember that). ✓ Safe.

Island material: MeshStandardMaterial vertexColors. With fog enabled default ✓.

Rocks: DodecahedronGeometry(1, 0) shared, scaled randomly, gray standard material, castShadow/receiveShadow.

Now boat sail shape:

```ts
function createSailGeometry(): THREE.BufferGeometry {
  // triangle in XY: (0,0),(0,2.0),(1.7,0.05) with slight belly
  const geo = new THREE.BufferGeometry();
  const verts = ... build with grid? 
}
```

Simple: ShapeGeometry of triangle, then displace z (out of plane) by sin-based bulge: for each vertex, z += sin(π*u)*sin(π*v)*0.18 where u,v barycentric-ish (use x/1.7 and y/2). Then rotateY(π/2)? ShapeGeometry in XY facing +Z. We want sail in the YZ plane (boat along Z). rotateY(Math.PI/2) maps +X→-Z? Rotation Y by +90°: x→(cos, 0, -sin)*x: +X→(0,0,-1). So triangle extends toward -Z (stern). Mast at z=0.35; sail should extend aft (toward -z) ✓ if main sail. Place sail position at (0, 0.95, 0.32) with shape y up 0..2 → top at 2.95. Mast height 3.2 top at 3.3. OK.

Jib: triangle from (0, 3.0, 0.3) to bow (0, 0.45, 1.95) to (0,0.45,0.35)? Build another small triangle geometry similarly, facing forward. Or reuse with scale -1 z. I'll create second shape: (0,0),(0,2.1),(−1.55,0) rotated opposite. Simpler: create jib geometry from shape (0,0),(0,2.0),(1.5,0) then rotateY(-π/2) so extends +Z, position at mast top area (0, 0.95, 0.35) with y up to 2.95... jib front point at bow height ~0.5: shape (0,0),(0,2.0),(1.5,-0.45)? Eh, just place and eyeball numbers; can't eyeball — must be careful but plausible numbers fine.

Sail material: MeshStandardMaterial({color:0xf7f3e8, side:DoubleSide, roughness:0.9}). Slight emissive? no.

Flag: small triangle at mast top, red, animated? skip animation.

Also add hull stripe: thin box along gunwale? Add a rub rail: TorusGeometry? skip — add a thin box strip along deck edge? Keep simple: paint hull two-tone via two materials? Single material fine; add a teal stripe: thin BoxGeometry(0.02?) hmm. Skip stripe; add teak deck color and white hull, teal cabin roof — looks good.

Boat group hierarchy: group → hull, deck, transom? (hull includes), cabin, roof, mast, boom, mainsail, jib, flag. ≥3 meshes ✓.

Now check exposure of `__leaves` — InstancedMesh ✓ with instanceMatrix updates.

Shadow: leaves castShadow true — InstancedMesh shadows work.

Perf: 42 instances × frond (12×1 segs) trivial.

Ocean 256×256 = 257² verts ≈ 66k, vertex shader ~6 sin calls — fine.

Island 190×190 = 36k verts fine.

Now write final code carefully with ordering:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

/* ============================================================
   1. STATE, CONFIG & HELPERS
   ============================================================ */
const STATE = {...};

interface WaveDef {...}
const WAVES: WaveDef[] = [...];

const SUN_AZIMUTH = 25, SUN_ELEVATION = 18;

function mulberry32(seed: number) {...}
const rng = mulberry32(1337);

function hash2..., vnoise..., fbm...
function smoothstep(a,b,x) {...} (or use THREE.MathUtils.smoothstep)
function waveHeightAt(x,z,t) {...}
function buildWaveGLSL(): {height: string; shift: string; maxAmp: number} {...}
function islandHeight(x,z) {...}

/* ============================================================
   2. RENDERER / SCENE / CAMERA / CONTROLS
   ============================================================ */
function initRenderer() {...}
function initScene() {...}
function initCameraAndControls() {...}

/* ============================================================
   3. LIGHTS & SKY
   ============================================================ */
function initLightsAndSky() {...}

/* ============================================================
   4. SHARED ASSETS (materials & geometries)
   ============================================================ */
const ASSETS: Record<string, any> = {}; // hmm "single state object" — put into STATE.assets
function createAssets() {...}

/* ============================================================
   5. OCEAN
   ============================================================ */
const OCEAN_VERT = `...`;
const OCEAN_FRAG = `...`;
function buildOcean() {...}

/* ============================================================
   6. ISLAND
   ============================================================ */
function buildIsland() {...}

/* ============================================================
   7. PALM TREES
   ============================================================ */
function buildPalms() {...}
function updateLeaves(t) {...}

/* ============================================================
   8. BOAT
   ============================================================ */
function buildBoat() {...}
function updateBoat(t) {...}

/* ============================================================
   9. ANIMATION LOOP
   ============================================================ */
function animate() {...}

/* ============================================================
   10. INTERACTION (resize)
   ============================================================ */
function onResize() {...}

/* ============================================================
   11. INIT
   ============================================================ */
function init() {...}
init();
```

Shader strings reference buildWaveGLSL — defined in section 1, consts in section 5 after — fine.

GLSL generation details:

```ts
function fnum(n: number): string {
  return n.toFixed(5);
}
function buildWaveGLSL() {
  const h: string[] = [];
  const s: string[] = [];
  let maxAmp = 0;
  for (const w of WAVES) {
    const k = (Math.PI * 2) / w.wavelength;
    const kS = fnum(k), dx = fnum(w.dx), dz = fnum(w.dz), amp = fnum(w.amp), sp = fnum(w.speed), ph = fnum(w.phase), st = fnum(w.steep);
    h.push(`  h += ${amp} * sin(dot(vec2(${dx}, ${dz}), p) * ${kS} + t * ${sp} + ${ph});`);
    s.push(`  s += ${st} * ${amp} * vec2(${dx}, ${dz}) * cos(dot(vec2(${dx}, ${dz}), p) * ${kS} + t * ${sp} + ${ph});`);
    maxAmp += w.amp;
  }
  return {
    height: `float waveHeight(vec2 p, float t) {\n  float h = 0.0;\n${h.join('\n')}\n  return h;\n}`,
    shift: `vec2 gerstnerShift(vec2 p, float t) {\n  vec2 s = vec2(0.0);\n${s.join('\n')}\n  return s;\n}`,
    maxAmp,
  };
}
```

WAVES dirs must be normalized in JS too (for heightAt it doesn't matter mathematically since amp absorbs? No — dot(dir,p)*k with non-unit dir changes effective wavelength along that dir; as long as GLSL and JS use same numbers, they match. But "different directions" fine either way. I'll normalize anyway for cleanliness.)

Vertex shader:

```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

<<<height>>>
<<<shift>>>

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float t = uTime;
  float h = waveHeight(p, t);
  pos.xz += gerstnerShift(p, t);
  pos.y += h;
  float e = 0.35;
  float hx = waveHeight(p + vec2(e, 0.0), t);
  float hz = waveHeight(p + vec2(0.0, e), t);
  vec3 nrm = normalize(vec3(h - hx, e, h - hz));
  vWorldPos = (modelMatrix * vec4(pos, 1.0)).xyz;
  vNormalW = nrm;
  vCrest = clamp(h / <<<maxAmp>>> * 0.5 + 0.5, 0.0, 1.0);
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorldPos, 1.0);
}
```

Normal: n = (-dh/dx, 1, -dh/dz) normalized = ((h-hx)/e, 1, (h-hz)/e) → multiply by e: (h-hx, e, h-hz) ✓.

Fragment as sketched. Add foam texture noise.

Also add subtle "sparkle" via specular normal perturbation already.

Check: ocean mesh at origin no rotation of mesh (geometry pre-rotated) → modelMatrix identity ✓.

Boat hull geometry function:

```ts
function createHullGeometry(): THREE.BufferGeometry {
  const L = 4.2, B = 1.7, D = 0.85;
  const MT = 16, MA = 12; // segments along length, around section
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  const halfW = (t: number) => {
    const x = 2 * t - 1;
    let w = Math.pow(Math.max(0.0001, 1 - x * x), 0.6);
    // flatten transom: for t < 0.12 keep width near max
    const sternBlend = THREE.MathUtils.smoothstep(t, 0.0, 0.2); // 0 at t=0 → 1
    w = THREE.MathUtils.lerp(0.86, w, sternBlend);
    return (B / 2) * w;
  };
  ...
}
```

Hmm at t=0: w = 0.86*B/2 = 0.73; at t=1: (1-x²)=0 → max(0.0001)^0.6 ≈ 0.004 → nearly closed ✓. But stern at t=0 has width 0.73 while section is half-ellipse — transom cap needed: add center vertex at (0, sheer(0)-d(0)/2?, z=-L/2) and fan. Simpler: add a vertex at center of transom: (0, sheer(0) - d(0)*0.4, -L/2) and triangle fan to the section ring (j=0..MA). The ring at t=0 is open half-ellipse; fan closes it ✓.

Section point:

```
const sheer = (t:number) => 0.12 + 0.30*Math.pow(Math.abs(2*t-1), 2.2);
const depth = (t:number) => D * (0.55 + 0.45*Math.sin(Math.PI*Math.min(1, t*1.12)));
const keelRise = (t:number) => 0.45*Math.pow(Math.max(0,(t-0.6)/0.4),2) + 0.1*Math.pow(Math.max(0,(0.25-t)/0.25),2);
```

Hmm keel rise at bow lifts bottom; combine: point y = sheer(t) - depth(t)*sin(a) ... plus keelRise? If I add keelRise to y, section shifts up at bow — combined with sheer rise fine. Let me: y = sheer(t) + keelRise(t) - depth(t)*sin(a). At bow t=1: sheer=0.42, depth=0.55*D≈0.47, a=π/2 → y=0.42+0.45-0.47=0.4 — keel above water? boat sits with position offset 0.42; waterline relative to local: water at -0.42 local. Keel at +0.4 local = above water → dry hull, no float look. Reduce: keelRise bow 0.25: y=0.42+0.25-0.47=0.2 still above -0.42 waterline... wait waterline local y = -0.42 (since group at h+0.42, water surface at h → local -0.42). Keel at 0.2 is 0.62 above water — bow sitting high, only stern in water? No wait — the whole boat is at y = h+0.42, so local y=-0.42 is water. Midship keel: sheer(0.5)=0.12, depth=0.85, y=0.12-0.85=-0.73 → 0.31 below water ✓. Bow keel at 0.2 → 0.62 above water: bow completely out of water — wrong; bow should pierce water. Reduce bow sheer and depth effect: make depth at bow smaller and rise smaller: depth(1)=D*0.45=0.38, rise 0.15: y=0.42+0.15-0.38=0.19 → still 0.6 above water. Hmm the issue: bow section nearly a point (w→0) and its keel line rises above waterline — actually real boats: bow stem goes down to waterline. The stem should reach near water. Let me cap: y_keel = min(y_keel, 0.05)? Just clamp keel point: for a near π/2 at bow, y = max(sheer + rise - depth, -0.35). So keel never above -0.35 (i.e., at/below waterline -0.42+... -0.35 is 0.07 above water, close enough, slight browse fine). I'll clamp: y = Math.min(sheer + rise - depth*sin(a), -0.30). At midship: 0.12-0.85=-0.73 no clamp ✓. Bow: clamp to -0.30 ✓. Stern t=0: sheer=0.42, depth(0)=0.55*0.85=0.47, keel y=0.42-0.47=-0.05 → above water? Stern out of water slightly — transom slightly above waterline is actually normal (stern often rides higher). -0.05 vs water -0.42: transom bottom 0.37 above water — too high? It's fine-ish; reduce stern sheer: sheer = 0.12 + 0.25*pow(|2t-1|,2.2) → stern 0.37, keel 0.37-0.47=-0.10. Eh. Add slight stern sink: offset whole boat -0.05. Fine, visual tuning numbers are guesses anyway; choose robust: boat offset 0.38, draft moderate.

Actually simpler robust approach for good looks: don't overthink; clamp keel to ≤ -0.25 and set offset 0.45. Hull will look boat-like.

Deck geometry: grid over t (0..1) and s (-1..1): x = s*halfW(t)*0.92, y = sheer(t)+0.03 - depth(t)*0.0? deck follows gunwale: y = sheer(t)+0.02. But then deck is V-shaped? No—flat across at sheer height, but hull sides curve down from gunwale, so deck at sheer level spans full width — the deck edge meets gunwale ✓. Build MT×2 grid, indices. Deck color wood.

Also add gunwale cap: thin tube along the rim? skip.

Cabin at z from -1.3 to 0.1: box(1.05, 0.5, 1.5) at (0, sheerMid+0.02+0.25, -0.5). sheer at z=-0.5 → t=(z+L/2)/L = ( -0.5+2.1)/4.2=0.38 → sheer≈0.12+0.25*|2*0.38-1|^2.2=0.12+0.25*0.24^2.2≈0.12+0.25*0.043=0.13. Cabin base y=0.15, center 0.40. Roof: box(1.2,0.08,1.65) at y=0.68, teal.

Mast at z=0.55 (t=0.63), base y=0.15, height 3.1 → center 1.7. Cylinder(0.045,0.065,3.1,8).

Mainsail: shape triangle: base along boom from mast (0,0) to (0,-1.55 in z?) — build shape in (z,y) plane directly: Shape points (0,0),(0,2.05),(-1.55,0.12) where x=−z? ShapeGeometry XY; I want plane containing Y and Z: rotateY(π/2): shape x → world -z? rotateY(π/2): (x,y,z)→(z, y, -x)? Let me compute: R_y(θ): x' = x cosθ + z sinθ; z' = -x sinθ + z cosθ. θ=π/2: x'=z, z'=-x. So shape point (sx, sy, 0) → (0, sy, -sx). So shape +x maps to -z (aft) ✓. Shape: (0,0) mast base of sail, (0,2.0) top, (1.55, 0.1) clew aft. After rotation: (0,0,0),(0,2,0),(0,0.1,-1.55) ✓ mainsail in YZ plane extending aft. Position at (0, 1.0, 0.5). Top at y=3.0, mast top 3.25 ✓. Boom: cylinder along z at y=1.02, from z=0.5 to z=-1.1: length 1.6, center z=-0.3, rotateX(π/2). radius 0.035.

Jib: from forestay: mast top area (0,3.0,0.5) to bow (0,0.35,1.95): triangle: shape (0,0),(0,2.0),(1.35,-0.55)?? shape y down negative ok. rotateY(-π/2): x'=−z? θ=-π/2: x'=-z, z'=x. shape (sx,sy,0)→(0,sy,sx): +x→+z (forward) ✓. Points: (0,0) at mast base-ish, (0,2.1) top, (1.35,-0.55) → forward-down. Position (0,0.95,0.45): top at 3.05, front bottom at z=0.45+1.35=1.8, y=0.4 ✓ near bow (bow z=2.1). 

Flag: triangle at mast top: shape (0,0),(0.35,0.06),(0,0.14) rotateY(π/2) at (0,3.25,0.55). Red.

Sail bulge: displace along normal (x after rotation = world x): for mainsail geometry before rotation: z += sin(π * (x/1.55)) * sin(π * clamp((y)/2)) * 0.12? For each vertex: u = sx/1.55 (0..1 along chord), v = sy/2.05: z += Math.sin(Math.PI*u)*Math.sin(Math.PI*Math.min(1,v))*0.15. ✓ then rotateY.

All boat meshes castShadow = true; receiveShadow true for hull/deck.

Boat group: rotation.order = 'YXZ'.

Now island colors detail:

```ts
const C_SAND = new THREE.Color(0xdec astro...);
```

Define:
- SAND 0xe0c98f
- SAND_WET 0xc9b183 (darker near waterline)
- GRASS 0x55803c
- GRASS_DRY 0x7a8f45
- ROCK 0x8d8a80
- SEA_FLOOR 0x6f7f66? underwater sand darker: 0x9c8f68 → tint by depth.

Logic:

```ts
function paintIslandVertex(y: number, ny: number, x: number, z: number, out: THREE.Color) {
  const n = fbm(x * 0.35 + 11.7, z * 0.35 + 3.1); // 0..1
  if (y < 0.0) {
    out.copy(SEA_FLOOR).lerp(SAND, THREE.MathUtils.clamp((y + 3.0) / 3.0, 0, 1));
  } else if (y < 1.5) {
    out.copy(SAND).lerp(SAND_WET, THREE.MathUtils.clamp(1 - y / 0.5, 0, 1) * 0.6);
  } else if (y < 2.4) {
    out.copy(SAND).lerp(GRASS, (y - 1.5) / 0.9);
  } else {
    out.copy(GRASS).lerp(GRASS_DRY, n);
  }
  // rock on steep slopes or high
  const rocky = THREE.MathUtils.smoothstep(1 - ny, 0.25, 0.55) + THREE.MathUtils.smoothstep(y, 7.5, 10) * 0.5;
  if (rocky > 0) out.lerp(ROCK, THREE.MathUtils.clamp(rocky, 0, 1) * (0.5 + n * 0.5));
  // brightness variation
  const v = 0.92 + n * 0.16;
  out.r *= v; out.g *= v; out.b *= v;
}
```

Note THREE.MathUtils.smoothstep(x, min, max) ✓.

Palms also add coconuts? skip.

Rocks on island: 6 dodecahedrons at random spots with h in [0.5, 8], scale 0.4-1.2, random rotation, gray. castShadow.

Also maybe a small wooden dock? skip — scope is big already.

Sky + fog + tone mapping in initScene/lights.

Controls: enableDamping true, dampingFactor 0.06, target (0,2,0), maxPolarAngle = Math.PI * 0.495, minDistance 8, maxDistance 200, enablePan true? keep default. autoRotate false.

Check "keep this view (OrbitControls allowed if they start there and do not move by themselves)" ✓.

Expose __ready after first frame: in animate, after render, if (!STATE.ready) { STATE.ready = true; (window as any).__ready = true; }.

Now — TypeScript strict: careful with types. Use `THREE.InstancedMesh` etc. Avoid implicit any. `STATE.assets` typed as Record<string, THREE.Material | THREE.BufferGeometry | THREE.Texture>? Simpler: define interface Assets { islandMat: THREE.MeshStandardMaterial; trunkGeo: ...; ... } and STATE.assets: Assets | null. Or just use `any`-ish via definite assignment. Strict mode: noImplicitAny — explicit types needed. I'll type Assets interface fully.

Let me also double check OrbitControls import path: 'three/addons/controls/OrbitControls.js' ✓. Sky: 'three/addons/objects/Sky.js' ✓.

tsconfig presumably has moduleResolution bundler and types. Fine.

Edge: `renderer.outputColorSpace = THREE.SRGBColorSpace;` ✓ r160.

Shadow acne on water? water doesn't receive shadows (ShaderMaterial without shadow support) — fine, island/boat do.

Boat shadow on water? Not received — acceptable.

Let me also add slight boat motor? no.

Write the final HTML? Only ts file. The instructions say create renderer and append canvas to document.body — page has no other HTML.

Now, one concern: `THREE.MathUtils.smoothstep(t, 0.0, 0.2)` signature is (x, min, max) ✓.

InstancedMesh count: palms(6) × 7 = 42 ≥ 30 ✓. If palm detection fails and finds fewer... ensure at least 5: tries high, fallback positions on island manually. I'll add fallback: if fewer than 5 found, place at preset ring positions with clamped heights. Simpler: choose palms deterministically: ring of 6 around center at radius 9-16, angle offsets, check h; if h out of range adjust y to h (plant on slope ok if h in [1.5, 8]). With seed chosen to work. I'll implement loop with generous tries and fallback lowering constraints progressively.

Leaf geometry colors: add 'color' attribute; material vertexColors true.

InstancedMesh material: MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.85, metalness: 0 }).

Frond geometry: PlaneGeometry(2.6, 0.55, 12, 1) → rotateX(-π/2) → now in XZ plane: original y becomes z? rotateX(-90°): (x,y,z)→(x, z*?, ...). R_x(-90): y' = y cos - z sin = z? Let me: R_x(θ): y' = y cosθ - z sinθ; z' = y sinθ + z cosθ. θ=-π/2: cos=0,sin=-1: y' = z*1? y' = y*0 - z*(-1) = z; z' = y*(-1)+0 = -y. So (x, y, 0) → (x, 0, -y). Plane width along y → now along -z ✓ horizontal.

Then modify: u = x/2.6 (after translate(1.3,0,0)); z *= (1-u*0.85) taper; y = -u*u*1.05 droop; fold: y += Math.abs(z)*0.3. Colors gradient.

Then frond local: extends +X, droops -Y, width Z ✓.

Instance transform: yaw around Y distributes; tilt around Z: positive tilt lifts tip up (rotates +X toward +Y). We want slight up then droop handles down: tilt ≈ +0.15..0.45? With droop 1.05 over 2.6 length, tip drops ~1.05 — nice arc. Set tilt = 0.25 + rng*0.35 + ring variation (upper fronds more upright). Add per-palm crown height variation: also some fronds tilted negative (hanging). tilt = -0.15 + rng*0.6.

Sway amplitude 0.07 rad ok.

Also trunk top should have a small "crown base" — skip.

Now compute palm count: 6 palms × 7 = 42 instances.

LeafData: { top: THREE.Vector3; yaw: number; tilt: number; phase: number; }.

updateLeaves uses temp objects module-level (created once in assets or as consts in section 7 — module-level const temp objects are fine).

Wait — "no ad-hoc new inside functions" for materials/geometries; temp math objects (Matrix4) ideally created once. I'll create module-level temps in section 1? They must be defined before use at runtime (functions called in init at bottom) — module-level const after imports is fine.

Now the island mesh: also castShadow? Island casting onto itself — yes castShadow true (cliffs shadow beach) — with 36k verts fine.

Ocean: does fog apply to ShaderMaterial? Only if material.fog true and shader includes fog chunks — custom shader won't. Far ocean won't fade via fog! Need manual fog in shader or accept hard edge at 200. Better: include fog manually: compute in fragment: fogFactor = smoothstep(fogNear, fogFar, dist) mix with uFogColor. I'll add uniforms uFogColor, uFogNear, uFogFar and blend in fragment using distance from camera: `float fogDist = length(cameraPosition - vWorldPos); float f = smoothstep(uFogNear, uFogFar, fogDist); col = mix(col, uFogColor, f);` ✓ matches scene fog visually. Scene.fog also set for standard materials.

Set fog near 120 far 620; ocean shader same values.

Also the ocean edge: 400×400 centered → edge at 200; camera max distance 200... at maxDistance 200 + looking across, far edge 200+200=400 > fogFar 620? fogFactor at 400: smoothstep(120,620,400)=~0.5 — edge still visible-ish. Extend ocean to 600×600? Spec: at least 400×400 — larger ok. Use 700×700 with 256 segments (segments density lower but waves short wavelength 3.2 need density! 700/256 = 2.7 units per vertex — wavelength 3.2 wave badly aliased). Hmm. Compromise: keep 400×400 with 256 segments (1.56 units/vertex) and fade ocean into fog by 400: set fogFar 380, fogNear 90. Island at ~50 distance unaffected ✓. Boat fine. Water beyond 380 fully fog-colored, edge at ~283 (corner 283 from center; camera at 49 → far corner ~330 distance) — fully fogged ✓. But fog color must match sky horizon to blend: 0xd7e6ee pale. With scene.fog same values, consistent ✓.

Actually careful: scene.fog affects island/boat materials — at 50 distance with near 90 → no fog on them ✓.

Set fog: new THREE.Fog(0xd3e4ee, 90, 380).

Sky dome radius: scale 4500 but camera far 5000 ✓. Sky has fog? Sky material ignores fog by default (ShaderMaterial fog:false) ✓.

Sun light intensity with r160 default (physically correct): DirectionalLight intensity 2.5, hemisphere 0.55. exposure 0.6. Should look bright tropical.

Let me also add renderer.toneMappingExposure = 0.6.

Water deep color 0x0a3a54, shallow 0x2a8a94, sky reflection 0xbfe0f0? Sky reflection color uniform: use 0xa9d2e8. Foam 0xf2fbf8.

Sun color 0xffeecf.

Now write everything. Also handle `window.__ocean.heightAt` — bind: heightAt: (x,z,t)=>waveHeightAt(x,z,t) or direct reference waveHeightAt ✓. time: () => STATE.waveTime.

Double-check boat within 25 of origin: base (12,14) → r=18.4; drift ±1.6 → max ~20 ✓.

Also boat must stay floating: heightAt used with same waveTime as shader ✓.

One more: "waves must be clearly visible" — amplitude total ~1.1, camera at 12 height — visible ✓.

OrbitControls damping requires controls.update() in loop ✓.

Potential TDZ pitfalls: OCEAN_VERT const uses buildWaveGLSL() and WAVES — defined above ✓. ASSETS interface + STATE.assets typed.

Let me write the code now, being careful with strict TS.

Also note: `geo.attributes.position` typed as BufferAttribute | InterleavedBufferAttribute — use `pos.getX(i)` etc. with type THREE.BufferAttribute via cast: `const pos = geo.attributes.position as THREE.BufferAttribute;` getX exists on both ✓ but setY too. Fine without cast? attributes.position type is BufferAttribute | InterleavedBufferAttribute; getX/getY/setY exist on both? InterleavedBufferAttribute has getX/getY/setY ✓. So no cast needed.

InstancedMesh: `new THREE.InstancedMesh(geo, mat, count)`; set matrix initial via updateLeaves(0) before first render — call updateLeaves in buildPalms.

Frustum culling on instanced mesh: default bounding sphere of geometry (small) might cull incorrectly when instances spread — set leaves.frustumCulled = false. Same for boat? boat is a group of meshes, fine. Ocean large, fine.

Sky: `sky.material.uniforms` typed — Sky type has material: ShaderMaterial ✓.

Write fragment shader with all uniforms declared.

Also add `#define` count? Not needed.

Let me now also handle high-DPI and resize.

Final check on requirements list:

- Ocean ≥400×400 ✓ (400), vertex shader ✓, ≥3 waves ✓ (4), crest-trough 0.5–2 ✓, normals ✓, deep/shallow ✓, Fresnel ✓, specular ✓, foam crest+shore ✓.
- __ocean {heightAt, time} ✓.
- Boat primitives ≥3 meshes in Group ✓ (~12), ~4 units long ✓ (4.2), at (12,0,14) ✓ stays within 25 ✓, y=heightAt+offset ✓, pitch/roll from slope sampling ✓, __boat ✓, castShadow ✓.
- Island 30–50 across ✓ (~44), peak 5–15 ✓ (~10), sand/grass/rock vertex colors ✓, __island receives shadows ✓, ≥5 palms ✓ (6), curved trunk ✓ (segmented curve), leaves ONE InstancedMesh ≥30 ✓ (42), sway via instanceMatrix update ✓, __leaves ✓.
- Sky dome + visible sun (Sky addon shows sun disk) ✓, DirectionalLight matching sun dir, shadows, shadow cam covers island+boat (±45 covers boat at 18 and island) ✓, __sun ✓, hemisphere fill ✓, fog ✓, ACES ✓, sRGB ✓.
- Camera exactly (35,12,35) looking at (0,2,0) ✓, controls start there ✓.
- Ocean ≤256 ✓ (256), shadow ≤2048 ✓.

Boat "floating at about (12, 0, 14)" — group base position there ✓.

Now write it. I'll be careful about GLSL string interpolation with ${} — fine in TS template literals.

One subtlety: in fragment shader I use `cameraPosition` — available ✓.

Another: ShaderMaterial with `fog: false` default ✓.

Let me write out the whole file mentally-checked:

Also add `renderer.setClearColor` not needed (sky covers).

Potential issue: Sky + fog: Sky mesh scale 4500, camera far 5000 ✓.

Shadow camera setup:

```ts
const sun = new THREE.DirectionalLight(0xfff1d8, 2.6);
sun.position.copy(sunDir).multiplyScalar(260);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 120;
sun.shadow.camera.far = 480;
sun.shadow.camera.left = -45; right 45; top 45; bottom -45;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
scene.add(sun); scene.add(sun.target);
```

Light distance 260, island extent 25 → near 260-45=215? near 120 fine.

Hemisphere: (0xbfd9ff sky, 0x3d5a45 ground, 0.5).

Ambient extra 0.1? skip.

Now code:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

/* ============================================================
   1. STATE, CONFIG & HELPERS
   ============================================================ */

interface WaveDef {
  dx: number;
  dz: number;
  amp: number;
  wavelength: number;
  speed: number;
  steep: number;
  phase: number;
}

const WAVES: WaveDef[] = [
  { dx: 1.0, dz: 0.35, amp: 0.5, wavelength: 26.0, speed: 0.9, steep: 0.35, phase: 0.0 },
  { dx: -0.62, dz: 1.0, amp: 0.32, wavelength: 13.0, speed: 1.35, steep: 0.3, phase: 1.7 },
  { dx: 0.42, dz: -1.0, amp: 0.22, wavelength: 6.5, speed: 1.9, steep: 0.25, phase: 3.4 },
  { dx: -1.0, dz: -0.45, amp: 0.1, wavelength: 3.2, speed: 2.6, steep: 0.2, phase: 5.1 },
];
// normalize dirs
for (const w of WAVES) { const l = Math.hypot(w.dx, w.dz); w.dx /= l; w.dz /= l; }
```

Wait — module-level statement mutating WAVES after definition: fine.

But hold on: module-level code runs in order; WAVES normalized at definition site ✓ before init().

STATE:

```ts
const STATE = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  controls: null as OrbitControls | null,
  sun: null as THREE.DirectionalLight | null,
  ocean: null as THREE.Mesh | null,
  oceanUniforms: null as { [k: string]: THREE.IUniform } | null,
  island: null as THREE.Object3D | null,
  boat: null as THREE.Group | null,
  leaves: null as THREE.InstancedMesh | null,
  leafData: [] as LeafData[],
  waveTime: 0,
  clock: null as THREE.Clock | null,
  boatYaw: 0,
  ready: false,
};

interface LeafData { top: THREE.Vector3; yaw: number; tilt: number; phase: number; }
```

Helpers: mulberry32, hash2, vnoise, fbm, waveHeightAt, buildWaveGLSL, islandHeight, islandColor.

Assets interface:

```ts
interface Assets {
  islandMat: THREE.MeshStandardMaterial;
  rockMat: THREE.MeshStandardMaterial;
  rockGeo: THREE.DodecahedronGeometry;
  trunkMat: THREE.MeshStandardMaterial;
  trunkGeo: THREE.CylinderGeometry;
  leafMat: THREE.MeshStandardMaterial;
  leafGeo: THREE.BufferGeometry;
  hullMat: THREE.MeshStandardMaterial;
  deckMat: THREE.MeshStandardMaterial;
  trimMat: THREE.MeshStandardMaterial;
  cabinMat: THREE.MeshStandardMaterial;
  sailMat: THREE.MeshStandardMaterial;
  mastMat: THREE.MeshStandardMaterial;
  flagMat: THREE.MeshStandardMaterial;
}
```

createAssets fills them.

Sections as planned. Let me write final code fully now, watching TS strictness (e.g., no unused vars? tsc doesn't check unused by default — noUnusedLocals might be on in strict? `tsc --strict` does NOT include noUnusedLocals. Safe.)

Write OCEAN_VERT/FRAG:

```ts
const WAVE_GLSL = buildWaveGLSL();

const OCEAN_VERT = /* glsl */`
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

${WAVE_GLSL.height}
${WAVE_GLSL.shift}

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float t = uTime;
  float h = waveHeight(p, t);
  pos.xz += gerstnerShift(p, t);
  pos.y += h;
  float e = 0.35;
  float hx = waveHeight(p + vec2(e, 0.0), t);
  float hz = waveHeight(p + vec2(0.0, e), t);
  vec3 nrm = normalize(vec3(h - hx, e, h - hz));
  vWorldPos = (modelMatrix * vec4(pos, 1.0)).xyz;
  vNormalW = nrm;
  vCrest = clamp(h / ${WAVE_GLSL.maxAmp.toFixed(4)} * 0.5 + 0.5, 0.0, 1.0);
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorldPos, 1.0);
}
`;
```

Fragment:

```glsl
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uFoamColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}
float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

void main() {
  vec3 N = normalize(vNormalW);
  vec2 rp = vWorldPos.xz;
  float rip1 = sin(dot(rp, vec2(0.83, 0.55)) * 2.6 + uTime * 1.9);
  float rip2 = sin(dot(rp, vec2(-0.47, 0.88)) * 3.4 - uTime * 2.4);
  N.xz += vec2(rip1, rip2) * 0.055;
  N = normalize(N);

  vec3 V = normalize(cameraPosition - vWorldPos);
  float dist = length(vWorldPos.xz);
  float shallow = smoothstep(52.0, 24.0, dist);
  vec3 col = mix(uDeepColor, uShallowColor, shallow * 0.8);

  float fres = pow(1.0 - max(dot(N, V), 0.0), 3.0);
  fres = mix(0.04, 1.0, fres);
  vec3 R = reflect(-V, N);
  vec3 skyRef = mix(uSkyColor, uSkyColor * 1.25, clamp(R.y * 1.6, 0.0, 1.0));
  col = mix(col, skyRef, clamp(fres, 0.0, 1.0) * 0.85);

  vec3 H = normalize(uSunDir + V);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 320.0) * 2.4 + pow(ndh, 48.0) * 0.22;
  col += uSunColor * spec;

  float n = vnoise(rp * 1.35 + vec2(uTime * 0.32, -uTime * 0.21));
  float crestFoam = smoothstep(0.74, 0.93, vCrest * 0.72 + n * 0.38);
  float shoreBand = smoothstep(34.0, 26.0, dist) * smoothstep(9.0, 15.0, dist);
  float pulse = 0.5 + 0.5 * sin(dist * 1.35 - uTime * 1.7);
  float shoreFoam = shoreBand * smoothstep(0.42, 0.8, pulse * 0.7 + n * 0.45);
  float foam = clamp(crestFoam + shoreFoam, 0.0, 1.0);
  col = mix(col, uFoamColor, foam * 0.9);

  float fogDist = length(cameraPosition - vWorldPos);
  float f = smoothstep(uFogNear, uFogFar, fogDist);
  col = mix(col, uFogColor, f);

  gl_FragColor = vec4(col, 1.0);
}
```

buildOcean:

```ts
function buildOcean(): void {
  const geo = new THREE.PlaneGeometry(400, 400, 256, 256);
  geo.rotateX(-Math.PI / 2);
  const mat = new THREE.ShaderMaterial({
    uniforms: STATE.oceanUniforms,
    vertexShader: OCEAN_VERT,
    fragmentShader: OCEAN_FRAG,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.frustumCulled = false;
  STATE.scene!.add(mesh);
  STATE.ocean = mesh;
}
```

oceanUniforms created in createAssets (needs sunDir — compute sunDir in initLights before createAssets; order in init: initRenderer, initScene, initCamera, initLights (sets STATE.sunDir?), createAssets (uniforms use sun dir), buildOcean, buildIsland, buildPalms, buildBoat, expose, animate).

Store sunDir in STATE as Vector3.

initLights:

```ts
function initLightsAndSky(): void {
  const scene = STATE.scene!;
  const elevation = THREE.MathUtils.degToRad(SUN_ELEVATION);
  const azimuth = THREE.MathUtils.degToRad(SUN_AZIMUTH);
  const sunDir = new THREE.Vector3().setFromSphericalCoords(1, Math.PI / 2 - elevation, azimuth);
  STATE.sunDir = sunDir;

  const sky = new Sky();
  sky.scale.setScalar(4500);
  const u = sky.material.uniforms;
  u['turbidity'].value = 7;
  u['rayleigh'].value = 2.2;
  u['mieCoefficient'].value = 0.0045;
  u['mieDirectionalG'].value = 0.85;
  u['sunPosition'].value.copy(sunDir);
  scene.add(sky);

  const sun = new THREE.DirectionalLight(0xfff0d6, 2.6);
  sun.position.copy(sunDir).multiplyScalar(260);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  const c = sun.shadow.camera;
  c.near = 120; c.far = 500; c.left = -45; c.right = 45; c.top = 45; c.bottom = -45;
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.03;
  scene.add(sun);
  scene.add(sun.target);
  STATE.sun = sun;

  const hemi = new THREE.HemisphereLight(0xbfd8f2, 0x4a5d43, 0.55);
  scene.add(hemi);

  scene.fog = new THREE.Fog(FOG_COLOR, 90, 380);
}
```

Sky uniforms typing: `sky.material.uniforms` is `{ [uniform: string]: IUniform }` ✓.

createAssets: ocean uniforms with sunDir clone etc.

Island build as planned.

Palms:

```ts
function buildPalms(): void {
  const spots = findPalmSpots();
  const frondsPerPalm = 7;
  const count = spots.length * frondsPerPalm;
  const mesh = new THREE.InstancedMesh(STATE.assets.leafGeo, STATE.assets.leafMat, count);
  mesh.castShadow = true;
  mesh.frustumCulled = false;
  let idx = 0;
  for (const s of spots) {
    const top = buildPalm(s.x, s.z, s.h);
    for (let f = 0; f < frondsPerPalm; f++) {
      const yaw = (f / frondsPerPalm) * Math.PI * 2 + s.angle * 0.3;
      const tilt = -0.1 + ((f * 2.399) % 1) * 0.75; // golden-angle-ish variation
      STATE.leafData.push({ top, yaw, tilt, phase: idx * 1.37 });
      idx++;
    }
  }
  STATE.leaves = mesh;
  STATE.scene.add(mesh);
  updateLeaves(0);
}
```

top is Vector3 — share reference? Each leaf of same palm shares top reference — fine (read-only).

buildPalm returns top Vector3 and adds trunk meshes to scene.

findPalmSpots with rng seeded.

Boat build as planned.

updateBoat, updateLeaves, animate, onResize, init.

Expose all in init after builds.

Also `STATE.clock = new THREE.Clock();` in init; animate uses it.

Edge: `renderer.setAnimationLoop(animate)`.

Check TS: `u['turbidity'].value` — uniforms typed as `{[uniform: string]: IUniform}` ✓.

InstancedMesh initial matrices: identity until updateLeaves(0) called ✓ called in buildPalms.

One more requirement: "Its meshes cast shadows" for boat ✓.

Also island "receives shadows" ✓ and palms trunks cast.

Let me also make sure the boat doesn't clip into island: boat at (12,14), island waterline r≈24 — wait, boat at r=18.4 is INSIDE the island waterline?? Island diameter ~44-48 → radius ~22-24. Boat at 18.4 from origin would be on land! Problem!

Recheck island size: "about 30 to 50 units across". Boat at (12,14) → distance 18.4. If island radius ~22, boat is inland. Need island smaller or boat outside. Options: shrink island: peak sigma 7, dip starting 12: waterline ~ r 16-17? Then diameter 32-34 ✓ within 30-50, and boat at 18.4 just offshore ✓. But then island peak 10 with sigma 7 → steeper, fine. Also boat drift ±1.6 → min r = 18.4-1.6=16.8 vs waterline 16.5 — too close. Reduce drift to ±1.0 and shift boat base slightly outward: (13, 15) → r=19.8, min 18.8 vs waterline ~16.5 ✓. Or move boat to (14,16)? Spec says "about (12, 0, 14)" — keep (12,14) and shrink island: waterline r≈15.5.

Let me recompute islandHeight with sigma 7, peak 10, dip smoothstep(11, 34, r)*7:

- r=10: gauss=10*exp(-100/98)=10*0.36=3.6; dip=0 → 3.6+noise.
- r=13: gauss=10*exp(-169/98)=10*0.178=1.78; dip=smoothstep(11,34,13): t=(2/23)=0.087→s≈0.022*7=0.16 → ~1.6.
- r=15: gauss=10*exp(-225/98)=10*0.099=0.99; dip: t=4/23=0.174→s=0.086*7=0.6 → 0.39+noise(±3*mask, mask=exp(-225/245)=0.396→±1.2) → could be -0.8..1.6. Waterline noisy around 15.
- r=17: gauss=0.31; dip: t=6/23=0.26→s=0.18*7=1.26 → -0.95+noise.

Waterline ≈ 15.5 ± noise. Boat min radius 18.8-19.8 ✓ clearance ~3. Shore foam ring at 26→15 in shader: adjust shoreBand to (19, 13)*smoothstep(8,13,dist)? Shore foam should hug waterline r≈15: band = smoothstep(19.0, 16.0, dist) * smoothstep(10.0, 13.0, dist). And shallow smoothstep(30, 18, dist)? Shallow water ring around island: smoothstep(34.0, 20.0, dist) hmm island base extends to r where gauss negligible ~ r=20. Underwater slope from 15 to 25. shallow = smoothstep(30, 18, dist)*0.8.

Peak 10 with sigma 7: slope steep; rock appears via slope ✓. Island "30 to 50 across": waterline diameter ~31 ✓.

Palm spots: radius 3..11, h in [1.8, 7].

Rocks scattered r 4..13.

Camera target (0,2,0) ✓.

Sun shadow camera ±45 covers island (r~20) and boat (19.8) ✓.

Fog near 90: island at ~49-50 from camera — no fog ✓.

Now boat sail etc all good.

Also double-check boat yaw: facing island: dir = normalize(0-12, 0-14)=(-0.65,-0.76); yaw=atan2(-0.65,-0.76) = -(π - atan2(0.65,0.76))≈ -(π-0.708)= -2.43. ✓

Sail boom/mast positions local: bow +z. With yaw -2.43, bow faces island ✓ sails trail behind — nice composition with camera at (35,12,35) looking at island: boat between camera and island? Boat at (12,14) is on the camera side (camera at 35,35 direction) — boat in front-right of island from camera ✓ good composition.

Sun azimuth 25° elevation 18°: sunDir=(sin72°*sin25°, cos72°, sin72°*cos25°) = (0.951*0.423, 0.309, 0.951*0.906) = (0.402, 0.309, 0.861). Sun toward +x+z (camera side) → front-lit, specular glitter on water between camera and boat ✓. Shadows cast away from camera — less visible but fine. Maybe azimuth -35 (sun from +x, -z side) gives side lighting and visible shadows on island. Camera at +x+z; sun at azimuth -35°: dir=(0.951*sin(-35), 0.309, 0.951*cos(-35)) = (-0.545, 0.309, 0.779) → from -x+z: left-front. Shadows fall to +x-z, visible from camera ✓. Specular: reflection of sun on water visible when view dir ≈ reflect... sun at left-front, camera front-right — glitter patch off to the left, still visible on water. I'll pick azimuth = -30, elevation = 20.

sunDir = (0.940*sin(-30°), cos(70°)... wait elevation 20 → φ=70°, sinφ=0.940, cosφ=0.342. dir=(0.940*(-0.5), 0.342, 0.940*0.866)=(-0.47, 0.342, 0.814). Good.

Sky sun position matches ✓.

Now finalize numbers for boat hull functions:

```ts
function createHullGeometry(): THREE.BufferGeometry {
  const L = 4.2, B = 1.7, D = 0.85;
  const MT = 18, MA = 12;
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  const sheer = (t: number) => 0.14 + 0.26 * Math.pow(Math.abs(2 * t - 1), 2.4);
  const depth = (t: number) => D * (0.6 + 0.4 * Math.sin(Math.PI * Math.min(1, 0.15 + t * 0.95)));
  const rise = (t: number) => 0.28 * Math.pow(Math.max(0, (t - 0.62) / 0.38), 2.0);
  const halfW = (t: number) => {
    const x = 2 * t - 1;
    const w = Math.pow(Math.max(1e-4, 1 - x * x), 0.62);
    return (B / 2) * THREE.MathUtils.lerp(0.9, w, THREE.MathUtils.smoothstep(t, 0.0, 0.22));
  };
  const zOf = (t: number) => (t - 0.5) * L;
  // ring vertices
  for (let i = 0; i <= MT; i++) {
    const t = i / MT;
    for (let j = 0; j <= MA; j++) {
