Let me build a complete TypeScript file with Three.js. I need:

- Ocean: 400x400, ShaderMaterial with vertex waves (Gerstner or sine, at least 3 directional waves), normals, fresnel, specular, foam.
- heightAt exposed matching shader.
- Boat: group with hull, deck, cabin, mast, sail; floats at (12, 0, 14), follows waves, pitch/roll from slope samples.
- Island: procedural, 30-50 units across, peak 5-15. Sand/grass/rock vertex colors.
- Palms: at least 5, curved trunk, crown of leaves; all leaves in ONE InstancedMesh with >= 30 instances, sway every frame.
- Sky: Sky addon or gradient. Use Sky addon with sun position.
- DirectionalLight sun matching sky sun direction, shadows, shadow camera covering island+boat.
- Fog, ACESFilmic tone mapping, sRGB.
- Camera at (35, 12, 35) looking at (0, 2, 0). OrbitControls allowed starting there.
- Ocean grid ≤ 256x256, shadow map ≤ 2048.

Wave function shared between JS and shader: I'll use sine waves (not Gerstner) for simplicity to match exactly: y = sum of A_i * sin(dot(dir_i, (x,z)) * freq_i + t * speed_i + phase_i). Normals from analytic derivative.

Let me define waves:
- Wave 1: dir (1, 0.3) normalized, wavelength 18, amplitude 0.55, speed...
- Actually let me define: amplitude, direction, wavelength, phase, speed.

Let me write:

```ts
const WAVES = [
  { dirX: 1.0, dirZ: 0.35, amp: 0.55, len: 16.0, speed: 1.15, phase: 0.0 },
  { dirX: -0.7, dirZ: 0.75, amp: 0.35, len: 9.0, speed: 1.5, phase: 1.7 },
  { dirX: 0.4, dirZ: -1.0, amp: 0.22, len: 5.5, speed: 2.1, phase: 4.1 },
  { dirX: -0.9, dirZ: -0.2, amp: 0.12, len: 3.1, speed: 2.6, phase: 2.3 },
];
```

Total amplitude ~1.24, crest-to-trough ~2.5 — spec says 0.5-2 units crest-to-trough. Hmm, "crest-to-trough height about 0.5 to 2 units". Sum could exceed. Let me scale: amps 0.45, 0.28, 0.16, 0.09 = 0.98 max theoretical but rarely all align; typically ~1.2 trough-to-crest. Fine, keep amp total ~0.98, max crest-to-trough 1.96. Good.

heightAt(x, z, t) = sum amp * sin((dirX*x + dirZ*z) * (2π/len) + t*speed + phase).

k = 2π/len.

GLSL: same.

Vertex shader computes world position (plane rotated -90° about X, so position.x = x, position.y in plane becomes z... Actually easier: create PlaneGeometry(400, 400, 256, 256), rotateX(-PI/2). Then in shader, position attribute is rotated already if using geometry.rotateX. I'll rotate geometry on CPU: geo.rotateX(-Math.PI/2), so positions are (x, 0, z) with y up. Then in vertex shader, displaced position = position + (0, height, 0). Compute normal analytically.

Normal: dy/dx = sum amp * k * dirX * cos(...). dy/dz similarly. Normal = normalize(vec3(-dydx, 1, -dydz)).

Fragment shader: deep color (e.g., vec3(0.02, 0.12, 0.22)), shallow (vec3(0.05, 0.35, 0.42) or teal), fresnel against view dir, sky reflection color (sample gradient based on reflected ray y or just mix sky horizon/zenith colors), sun specular (Blinn), foam near crests using height threshold or foam from wave slope/crest factor. Also shore foam near island? Could add foam based on distance to island center < radius. Let's add foam crest via smoothstep on wave height plus shore foam ring around island radius ~ island radius where shallow. Keep simple: crest foam using "foamFactor" computed in vertex from height, plus shore foam when dist to origin within [islandR-2, islandR+3] with sin stripes. Nice touch.

Uniforms: time, sunDirection, colors, fog (use scene.fog with ShaderMaterial? ShaderMaterial doesn't handle fog automatically unless I include fog chunks. I'll implement fog manually: uniform fogColor, fogNear, fogFar, mix in fragment. Or use `fog: true` and include fog_pars etc. Simpler to do manual fog matching scene.fog.)

Actually I could do manual fog: in fragment, compute distance from camera, mix toward fog color. Use scene.fog = new THREE.Fog(color, near, far) for other materials, and match in shader with uniforms.

Sky: use Sky addon. Set sun position via elevation/azimuth. DirectionalLight position = sun direction * distance. Sky's material uniform sunPosition set to sun vector.

Island: procedural geometry — create a circular island using PlaneGeometry or custom radial geometry. Approach: create a CircleGeometry/PlaneGeometry with segments and displace vertices: height = islandH * falloff(dist). Use a radial function: h = peak * smoothstep-ish. Better: generate via heightmap function: h(x,z) = A * max(0, 1 - (d/R)^2)^n or use combination of gaussian bumps. Let me do:

```ts
function islandHeight(x, z) {
  const d = Math.hypot(x, z);
  const base = Math.max(0, 1 - d / 19); // island radius ~19
  let h = Math.pow(base, 1.6) * 9.0; // peak 9
  h += Math.max(0, 1 - Math.hypot(x - 6, z + 4) / 10) ** 2 * 3.5;
  h += Math.max(0, 1 - Math.hypot(x + 7, z - 5) / 9) ** 2 * 2.5;
  // some noise
  h += noise...
  return h - 1.2; // sink into sea
}
```

Vertex colors based on height and slope: sand (low, near waterline, h < 0.8), grass (h between 0.8 and 5), rock (high or steep slope). Compute per-vertex colors.

Geometry: PlaneGeometry(60, 60, 96, 96), rotate -90, displace y by islandHeight, but vertices far below water get clamped to e.g., -2 so they form seafloor-ish. Actually simpler: keep plane covering 60x60, heights negative far out (below water), fine.

Vertex colors: sand color rgb(0.76, 0.7, 0.5), grass (0.25, 0.45, 0.2) with variation, rock gray. Use MeshStandardMaterial with vertexColors true. flatShading maybe for stylized look? "realistic, game-quality" — use smooth shading with vertex colors. Fine.

Palms: 6-7 palms positioned on island where height in reasonable range (1.5 to 5). Trunk: curved — use CylinderGeometry with bent segments? Easiest: create trunk from several cylinder segments along a curve, or use TubeGeometry along a QuadraticBezierCurve3. TubeGeometry is a primitive-ish. Trunk as one mesh (TubeGeometry), plus slight bend. Crown: leaves as instances of a leaf geometry (e.g., a flattened, elongated shape). Leaf geometry: create custom leaf via PlaneGeometry bent, or use ConeGeometry scaled. A good leaf: create a Shape (elongated ellipse pointed), ExtrudeGeometry or just a custom BufferGeometry. Simpler: use a "leaf" made from PlaneGeometry(0.35, 2.2, 1, 4) with vertices displaced to curve downward and taper width. I'll build leaf geometry manually:

```ts
const leafGeo = new THREE.PlaneGeometry(0.5, 2.4, 1, 6);
// taper and bend
for each vertex: t = (y + 1.2) / 2.4 (0 at base, 1 at tip);
width scale = sin(pi * (1 - t*0.8)) ... 
```

Let me define leaf along +Y then rotate to horizontal-ish. Actually simpler: build leaf in local space pointing outward: length along Z or radial. Let me make leaf geometry extend along +Z with droop:

Alternative: use a simple "frond": geometry from a custom BufferGeometry: positions in segments. PlaneGeometry approach: PlaneGeometry(0.6, 2.6, 1, 6); rotateX so it's horizontal? Let me just do vertex manipulation:

```ts
const pos = leafGeo.attributes.position;
for (let i = 0; i < pos.count; i++) {
  const y = pos.getY(i); // -1.3 .. 1.3
  const t = (y + 1.3) / 2.6; // 0 base..1 tip
  const width = Math.sin(Math.PI * Math.min(1, t * 1.15)) * 0.5 + 0.08; // taper
  pos.setX(i, pos.getX(i) * width);
  pos.setZ(i, -Math.pow(t, 2.0) * 0.9); // droop downward... 
}
```

Hmm orientation: after rotateX(-PI/2), plane lies in XZ with "y" as z. Let me keep it simple: create leaf geometry with length along +Y in local space, droop baked as z displacement (bend). Then instance matrix: position at crown top, rotation around Y for angle around trunk, then rotation X to tilt outward/down. Compose matrix with quaternion from Euler(tiltX, angleY, rollZ). Sway: add small oscillating rotation offset each frame: angle offset = sin(t*speed + phase)*amplitude. Update instance matrices every frame.

Instance count: 7 palms * 8 leaves = 56 instances. ≥ 30 ✓. One InstancedMesh with MeshStandardMaterial double-sided green with some color variation via instanceColor.

Trunk material: brown. Trunk cast shadows. Leaves cast shadows too.

Boat: Group. Hull: build from primitives — a hull shape: use a stretched, tapered shape. Options: create hull via LatheGeometry? Or use a box with scaled? Better-looking: build hull from a custom shape using ExtrudeGeometry? Simplest good look: hull from a "capsule-like" elongated form: CylinderGeometry scaled? I'll make hull from a custom BufferGeometry? Requirement: "built from primitives (hull, deck or cabin, mast and sail; at least 3 meshes in one Group)". So use primitives:

- Hull: use a elongated, tapered shape — maybe use CylinderGeometry rotated 90°, scaled to boat shape, or use "BoatHull" via extruded shape. ExtrudeGeometry from a hull outline shape (side profile) could look decent. Alternatively: hull = stretched sphere half? Use SphereGeometry scaled (e.g., 2.2 long, 0.7 wide, 0.9 tall) clipped? A scaled sphere bottom half looks like a rounded hull. Let me do: hull mesh = SphereGeometry(1, 24, 16, 0, 2π, 0.15π... ) hmm.

Simpler attractive approach: hull from ExtrudeGeometry of a boat outline (top view) with bevel, depth = hull height. Shape (top-view outline): pointed bow, rounded stern. Extrude upward then it looks like a flat-topped boat; add a deck plane on top. That looks decent.

Top-view shape:
```ts
const s = new THREE.Shape();
s.moveTo(0, 2.2);           // bow tip (+Y in shape = forward)
s.quadraticCurveTo(1.0, 1.2, 1.0, -0.4);  // starboard side
s.quadraticCurveTo(1.0, -1.6, 0.6, -2.0); // stern curve
s.lineTo(-0.6, -2.0);
s.quadraticCurveTo(-1.0, -1.6, -1.0, -0.4);
s.quadraticCurveTo(-1.0, 1.2, 0, 2.2);
```
Extrude depth 0.8, bevel enabled (bevelThickness 0.25, bevelSize 0.2). Rotate so extrusion is vertical. Position so top at y≈0.7. Deck: ellipse/shape plane at y = 0.72, wood color (CircleGeometry scaled or ShapeGeometry of same outline). Cabin: small box with roof? Cabin = BoxGeometry(1.6, 0.6, 1.4) white, plus roof box. Mast: CylinderGeometry(0.06, 0.08, 3.4). Sail: a triangle — ShapeGeometry triangle, DoubleSide, off-white; or curved sail using plane bent. Triangle sail with slight curve: use PlaneGeometry and displace? Keep triangle Shape: (0,0) → (0, 2.6) → (1.8, 0.15) relative mast base. Two sails (main + jib) maybe. Add a small flag at top. Also a boom cylinder.

Boat orientation: facing some direction, e.g., bow toward +Z or whatever; we sample heightAt and set pitch/roll. Forward direction: let's say bow is +Z in local space? With my shape, shape Y axis maps to... after rotateX(-90°)? Let me instead build extruded hull: extrude along z depth 0.8, then rotateX(-PI/2) so shape's y becomes -z? To avoid confusion: after extrude, geometry lies in XY plane with depth along Z. I want it laid flat: rotateX(-PI/2) maps Y→-Z? Rotating -90° about X: (x, y, z) → (x, z, -y). So shape Y axis becomes -Z world... meaning bow (shape +y) points to -Z. Fine, or rotateX(PI/2): (x,y,z)→(x,-z,y), shape Y → +Z, depth along... rotateX(PI/2) maps z→ -y? (x,y,z)→(x, -z, y): z (depth) becomes -y, so extrusion extends downward from deck. Extrude depth 0.8: after rotation, occupies y from 0 to -0.8? Actually points z in [0, 0.8] → y in [0, -0.8]. Then bevel extends beyond. I'll just position accordingly with a wrapper group. Simpler: build hull via rotation and then set positions empirically; approximate is fine since it's floating.

Let me define boat local space: bow toward +Z. After rotateX(Math.PI/2)? Let me re-derive: rotateX(θ): y' = y cosθ - z sinθ, z' = y sinθ + z cosθ. For θ = π/2: y' = -z, z' = y. So a point (0, 2.2, 0) (bow) → (0, 0, 2.2). Bow at +Z ✓. Depth points (0,0,0..0.8) → (0, 0..-0.8, 0)? (0,0,0.8) → y' = -0.8. So hull extends from y=0 down to y=-0.8 ✓ (hull below deck). Deck at y=0. Good: place deck at y=0. Bevel adds thickness above 0 slightly — bevelThickness extends on both caps? Bevel extends outward from the shape in z direction: bevel extends from z=0 downward? Extrude with bevel: geometry spans z from -bevelThickness to depth+bevelThickness. After rotation, y from depth+bevel down to -bevel... whatever, approximately y ∈ [-1.0, +0.25]. I'll set deck plane at y = 0.02, hull group offset so waterline right. Add a slight y offset overall.

Boat floats at (12, 0, 14) — distance from origin ~18.4, within 25 ✓. Drift slowly: maybe small circular drift around anchor: x = 12 + sin(t*0.05)*1.5 etc. Keep within 25 ✓.

Boat bobbing: y = heightAt + offset (offset ~0.15). Pitch from front/back sampling: pitch = atan((hFront - hBack)/length). Roll = atan((hRight - hLeft)/width) plus a gentle extra roll sway. Apply as rotation on group with boat's base yaw.

Order: set group.rotation order 'YXZ' maybe, yaw then pitch/roll. rotation.y = yaw; rotation.x = pitch; rotation.z = roll. With order YXZ, fine.

Sail sway slightly.

Ocean shader details:

Vertex:
```glsl
uniform float uTime;
uniform vec4 uWaves[4]; // dirX, dirZ, amp, freq
uniform vec4 uWaves2[4]; // speed, phase, 0,0
```
Or simpler: hardcode constants via array uniforms. I'll pass waves as uniform arrays: `uniform vec4 uWaveA[4]` (dirX, dirZ, amp, k) and `uniform vec2 uWaveB[4]` (speed, phase). Compute height and normal analytically. Also pass vWorldPos, vNormal, vCrest (height normalized for foam).

Fragment:
```glsl
uniform vec3 uDeepColor, uShallowColor, uSkyHorizon, uSkyZenith, uSunColor;
uniform vec3 uSunDir;
uniform vec3 uFogColor; uniform float uFogNear, uFogFar;
uniform vec3 uCamPos; // cameraPosition builtin available
```
cameraPosition is built-in in ShaderMaterial fragment? `cameraPosition` is a built-in uniform in vertex and fragment shaders in three.js. Yes, available in fragment too.

fresnel = pow(1 - max(dot(viewDir, normal), 0), 5) * something. reflection = mix(skyHorizon, skyZenith, reflected.y mapped). color = mix(deep, shallow, factor from height/upness) + spec. foam: crest foam smoothstep on vElevation plus noise? Add a cheap noise via sin hash? Use vFoam from vertex (based on height) and add procedural "foam stripes" noise in fragment using a couple of sin functions. Also shore foam: distance to island center — the island is at origin, radius ~19; shallow water near shore: factor = smoothstep(24, 17, dist) → mix shallow color more and add foam band with animated stripes: foam += smoothstep(...) * (0.5 + 0.5*sin(dist*2 - t*2 + noise)). Nice.

Alpha: opaque, fine.

Sun specular: viewDir, reflect view about normal, spec = pow(max(dot(reflectDir, sunDir), 0), shininess) * sunColor. Also diffuse from sun slightly.

Fog: mix(color, fogColor, smoothstep(near, far, distance)).

Tone mapping applies to ShaderMaterial? Output of ShaderMaterial fragment goes through tonemapping? In three.js, tone mapping is applied in the shader only for built-in materials via `#include <tonemapping_fragment>` and `colorspace_fragment`. For custom ShaderMaterial, we need to include those chunks or tonemapping won't apply. Include:
```glsl
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
These operate on gl_FragColor. In newer three (r150+), `colorspace_fragment`. With tsc and three addons, fine. I'll add them; if three version is older (r152+) colorspace_fragment exists since r152? Three r154+ uses colorspace_fragment. Safe enough — modern three uses that. The instructions mention Sky addon which needs r155+. I'll include both chunks.

Alternatively set material.toneMapped — only affects built-ins. Include chunks.

Sky: 
```ts
import { Sky } from 'three/addons/objects/Sky.js';
const sky = new Sky();
sky.scale.setScalar(1000);
const sun = new THREE.Vector3();
const phi = THREE.MathUtils.degToRad( ... elevation 28°);
const theta = degToRad(azimuth 135°);
sun.setFromSphericalCoords(1, phi, theta);
sky.material.uniforms.sunPosition.value.copy(sun);
```
turbidity, rayleigh, etc.

DirectionalLight position = sun.clone().multiplyScalar(150). Shadow camera: left/right/top/bottom ±45, near 20, far 400? Sun at elevation ~30°: distance 120, shadow camera covering island radius ~25 and boat at (12,14) → need ±35. Set ortho shadow cam ±40, mapSize 2048, bias -0.0005, normalBias 0.5? Use normalBias 0.6 for wave acne. Actually normalBias ~ 0.05... For large scene use 1.0? Let's use bias: -0.0002, normalBias: 0.5.

Fog: scene.fog = new THREE.Fog(0xcfe8ef or warm horizon, 120, 420). Far ocean 400 wide, horizon at 200 — fog near 80 far 350. Sky dome radius 1000 but fog affects sky material? Sky shader not affected by fog (it's custom). Good.

Ocean sun uniform same sun vector.

Ambient: HemisphereLight(skyBlue, waterDark, 0.7) + maybe small ambient. 

Island receiveShadow = true. Ocean doesn't need shadows.

Camera: PerspectiveCamera(55?, or 50) at (35,12,35), lookAt (0,2,0). OrbitControls target (0,2,0), enableDamping, maxPolarAngle < PI/2 to avoid going underwater.

Ready flag: set after first frame rendered in animation loop (frameCounter === 1).

Resize handler.

InstancedMesh leaves: count = numTrees * leavesPerTree. Store per-leaf data: crown position, base angle, tilt, sway phase, scale. Every frame update matrices with sway: rotation about Y = baseAngle + sin(t*1.3 + phase)*0.06; tilt = baseTilt + sin(t*1.7+phase)*0.08. Compose matrix. instanceMatrix.needsUpdate = true. Set instanceColor for variation (set at init).

Palm placement: choose random-ish positions on island at heights between 1.2 and 5.5, deterministic pseudo-random via seeded function. Compute islandHeight in JS identically (same function used to displace geometry) — yes, reuse.

islandHeight with noise: add a couple of low-freq sinusoidal noise terms deterministic: e.g., h += 0.35*sin(x*0.35+1.7)*cos(z*0.3+0.6) etc. Keep consistent between geometry displacement and palm placement since same function. ✓.

Also seafloor: under island water, sand color below water — plane extends below water everywhere; MeshStandard will render underwater parts, slightly visible through? Ocean opaque so fine.

Beach: sand band: height in [−0.2, 1.0] → sand; [1.0, 4.5] → grass (mix by height + noise variation); >4.5 or slope steep → rock. Compute slope from finite difference for coloring. Colors:

- sand: (0.78, 0.70, 0.52)
- grass: (0.32, 0.48, 0.22), vary with noise: mix with (0.4,0.55,0.25)
- rock: (0.45, 0.44, 0.42)

Also slight color jitter per vertex.

Compute normals: geometry.computeVertexNormals() after displacement.

Water depth color near shore: the water fragment does shore gradient based on dist from origin: shallow = mix(deep, shallowColor...). fine.

Foam on crests: foam amount = smoothstep(0.55, 0.95, vElevNorm) where elevNorm = height / totalAmp mapped. Plus break up with noise: n = sin(x*3.1 + t)*sin(z*2.7 - t*1.3) etc. Use vWorldPos.

Let me also add a subtle white "foam ring" at shoreline: dist ~ 16..21 band with sin(dist*2.2 - uTime*1.6 + sin(angle*6)*0.8) — angle from atan(z,x). Foam gets added to final color as white.

Boat wake? Skip; keep scope.

Shadow: boat meshes castShadow true; island receive; trunks cast; leaves cast (instanced mesh castShadow = true).

Ocean: 256x256 segments over 400x400 — vertices 66k, fine.

heightAt must equal shader displacement. Shader: 

```glsl
float waveH(vec2 p, float t) {
  float h = 0.0;
  // wave 1..4 unrolled
}
```
I'll unroll manually with the same constants. To guarantee match, write JS:

```ts
const WAVE_DEFS = [
  { dx: 0.94, dz: 0.34, amp: 0.42, len: 17.0, speed: 1.05, phase: 0.0 },
  ...
];
```
Ensure dir normalized. JS computes k = 2π/len.

GLSL: use uniforms arrays to avoid duplication mismatch:

```glsl
uniform vec4 uWaves[4]; // dx, dz, amp, k
uniform vec2 uWaveP[4]; // speed, phase
```
JS sets these from same array. Shader loop `for (int i = 0; i < 4; i++)`. Then heightAt JS loops over same defs — identical formula. ✓ (floating point differences negligible.)

Normals analytic:
```glsl
vec2 d = vec2(0.0);
for ... { float c = cos(dot(p, dir) * k + t*speed + phase); d += dir * amp * k * c; }
float h = sum amp * sin(...);
normal = normalize(vec3(-d.x, 1.0, -d.y));
```
Also compute a "crestFactor" = h / maxAmp sum clamped.

Vertex passes: vNormal, vWorldPos, vElev (h), vWaveSlope maybe.

Boat in code:

```ts
function updateBoat(t) {
  const drift = ...;
  const bx = 12 + Math.sin(t * 0.07) * 2.0;
  const bz = 14 + Math.cos(t * 0.055) * 1.6;
  const y = oceanHeightAt(bx, bz, waveTime) + 0.22;
  const hF = oceanHeightAt(bx + fx*L, bz + fz*L, wt) ...
```
sample along boat forward (yaw fixed at e.g., -0.6 rad). forward = (sin(yaw), cos(yaw))? If bow local +Z, world forward = (sin(yaw), 0, cos(yaw)). Sample hFront at bow, hBack at stern, hRight/Left. pitch = atan(hBack - hFront ... ) sign conventions: rotation.x positive pitches bow up or down? With order YXZ and rotation.x, positive rotation about X rotates +Z toward -Y? For object with bow +Z, rotation.x positive tilts bow... rotation about X axis: y→z. Point (0,0,1) rotated by +θ about X: (0, -sinθ? Let me compute: R_x(θ): y' = y cosθ − z sinθ, z' = y sinθ + z cosθ. Point (0,0,1) → y' = −sinθ, z' = cosθ. So positive θ moves bow downward. If front higher (hFront > hBack), we want bow up → negative θ. pitch = atan2(hFront - hBack, L); rotation.x = -pitch... wait if hFront > hBack, bow should rise: bow up means point bow moves +y → need y' = +sinθ → θ negative. So rotation.x = -atan2(hFront - hBack, L). Roll: rotation.z: point (1,0,0) rotated R_z(θ): x' = x cosθ − y sinθ = cosθ, y' = x sinθ + y cosθ = sinθ. Positive roll lifts +X side. If right side higher (hRight > hLeft), boat's +X side should be up → rotation.z = +atan2(hRight - hLeft, W). Good.

Add small extra roll: + 0.04*sin(wt*1.1 + 2). And yaw drift slow: yaw = baseYaw + 0.15*sin(t*0.1).

waveTime = clock elapsed (use same t for shader). Use one `waveT = clock.getElapsedTime()` both shader uTime and heightAt. Also expose `time()` returning waveT.

Foam for boat? skip.

Now palms detail:

```ts
function makePalm(x, z, height(y), lean, leanDir, scale) → trunk mesh (TubeGeometry along QuadraticBezierCurve3 from base to top with control offset by lean*0.4) radius taper — TubeGeometry has constant radius; use custom: LatheGeometry? Better: create trunk via CylinderGeometry with more height segments and bend vertices: 
const trunkGeo = new THREE.CylinderGeometry(0.12, 0.22, h, 8, 6);
translate to y = h/2; bend: for each vertex, offset x by bendCurve * (y/h)^2 * leanAmount, in direction leanAngle.
```
That gives curved trunk, good. Material MeshStandardMaterial color #7a5a3a, roughness 1. Add ring texture? No external assets — could add slight vertex color or just roughness. Fine. Maybe add coconuts: small spheres cluster — optional; add 3 small spheres per palm (sphere instanced? just meshes). Keep leaves instanced; trunks individual meshes (7 palms → 7 trunks + 7 coconut groups small). "At least 5 palm trees" ✓ (do 7).

Leaf geometry: build as custom BufferGeometry strip. Let me do PlaneGeometry(0.5, 2.6, 1, 5) then modify:

```ts
const p = geo.attributes.position;
for (i) {
  const y = p.getY(i); // -1.3..1.3
  const t = (y + 1.3) / 2.6; // base→tip
  const widthProfile = Math.sin(Math.PI * (0.15 + 0.85*(1-t))); // widest near base-middle? 
```
Actually fronds are widest near middle and taper both ends. width = sin(π * clamp(t,0.02,0.98))^0.7 * 0.55 + 0.05. And vertical droop along frond: z = -(t^2)*1.1 (bending downward along length) plus midrib ridge: z += (1 - (2t-1)^2)*0.12. Also slight fold: fold leaves along center ridge — rotate x by sign? Keep simple.

Then translate geometry so base at origin: after modifications, translate y by +1.3 so leaf extends 0..2.6 along +Y? But then instancing rotations: I want leaves pointing outward and upward from crown then drooping. If leaf extends +Y with droop toward -Z... hmm set base at crown point, leaf rotated about Y to angle, then rotated about X/Z to tilt outward. Let me define leaf local: extends along +Y, droop baked bending toward +Z? Let me just bake droop as negative Y curve... 

Simplify: leaf extends along +Z with droop downward (−Y): plane rotateX(π/2)? Let me construct explicitly:

```ts
const geo = new THREE.PlaneGeometry(0.55, 2.6, 1, 6);
// plane in XY, width X, height Y, y in [-1.3, 1.3]
const pos = geo.attributes.position;
const arr: modified in place:
for each vertex:
  const t = (pos.getY(i) + 1.3) / 2.6;   // 0..1
  const halfW = Math.pow(Math.sin(Math.PI * Math.min(Math.max(t, 0.001), 0.999)), 0.65) * 0.33 + 0.02;
  const x = pos.getX(i) / 0.275 * halfW... 
```
Original plane width 0.55 → getX ranges -0.275..0.275. scale x by halfW/0.275.
droop: z = 0; bend: setY stays? We want frond to arc. Keep frond direction along Y, add curvature: y stays, add z = 0.0, then in instance rotation we tilt around X to angle outward; droop via bending: newY = ... hmm simplest: bake an arc by rotating each segment progressively? 

Alternative clean approach: build frond with segments matrix-like manually. But PlaneGeometry mod is fine: 

For arc: let the frond curve downward as it goes out. After scaling width, apply:
```
const arc = t * t * 0.9; // drop amount in local -Y? no...
```
If frond local axis is +Y (vertical), droop means tip moves away from vertical — but instance rotation handles outward tilt; droop just adds curvature. Apply curvature in the plane: z' = -(t*t) * 1.0 (bend toward -Z in local space). Then when instance rotates around X by tilt (rotate around X maps Y→Z), the bend direction becomes downward after appropriate rotation. rotateX(θ): Y axis maps toward Z. If we rotate instance by θ = tilt from vertical... local +Z (bend direction) maps to... For droop to appear as downward curl, we want bend direction to rotate from horizontal (when frond horizontal) to vertical-ish. Let me just: instance rotation = Euler(outTilt, angleY, 0, 'YXZ')? With order YXZ: first apply Y (azimuth around crown), then X (tilt from vertical by ~65-80°). Local +Y after Y then X rotation: tilt around X moves +Y toward +Z in local frame after azimuth... The bend in local z becomes... rotateX(tilt): y' = y cos − z sin; z' = y sin + z cos. Local point with bend z=-1 at tip: after tilt=70°, it gets y' contribution −z sin = +sin70 → tip rises? sign confusion.

I'll just choose bend sign and visually verify mentally: set bend z = +t*t*1.0 (local +Z). Euler order 'YXZ', rotation.y = azimuth, rotation.x = tilt (rotate about X after Y? order YXZ means apply Y first? In three, Euler order 'YXZ' means rotations applied in order Y, then X, then Z? The order string is the order of application... three.js applies in the order specified as intrinsic rotations? Practically, for a leaf with order 'YXZ', rotation.y spins around vertical, rotation.x tilts sideways from vertical — that's the standard way. After X tilt of +75°, local +Y maps to direction (0, cos75, sin75) → pointing outward horizontally-ish ✓ (outward along local Z after azimuth). Local +Z (bend) maps to (0, ... rotateX: z axis → (0, -sin? ) R_x(θ) on (0,0,1): y' = −sinθ, z' = cosθ → (0, −sin75, cos75) → points downward-ish and outward ✓. So positive bend (+Z) curls the tip downward. 

So: rotation.set(tilt, azimuth, rollZ, 'YXZ')? Euler constructor: set(x,y,z,order). Use quaternion from Euler(tilt, azimuth, tiltRoll, 'YXZ'). Wait Euler order applies... fine, use new THREE.Euler(tilt, azimuth, smallRoll, 'YXZ').

Leaf instance placement: crown center at trunk top (after bend, compute trunk top position — store per palm). For leaf i: azimuth = i * (2π/leafCount) + palmPhase; tilt = 0.9 + (i % 3) * 0.35 + rand small (some more horizontal, some lower). Actually nice palm crown: tilt from vertical 55°–80°. Sway: tilt += sin(t*speed + phase)*0.07; azimuth += cos? Keep tilt sway and slight roll.

Matrix compose: position = crownPos, quaternion from euler, scale = leafScale (0.8–1.2). Use dummy Object3D or Matrix4 compose with quaternion. I'll use THREE.Object3D dummy.

Sway every frame updates all instances.

Instanced color: mesh.setColorAt(i, color variation) once; needs instanceColor needsUpdate.

Trunk top position: trunk bent via vertices offset; compute top = base + (bendOffset at h, lean direction). I'll compute manually since I generate offsets in code: offset(y) = leanVec * Math.pow(y/h, 2) * leanAmount. Top pos = base + leanVec*leanAmount (at y=h). Store.

Coconuts: 3 small dark spheres under crown — as meshes, optional. Adds realism; include maybe.

Other props: rocks on island (few dodecahedron/icosahedron gray meshes) — nice. Add 5 rocks.

Buoy? no.

Boat sail shape: main sail triangle: points (0, 0.35) near base at mast, mast top (0, 2.9), out (1.5, 0.35)? Triangle covering area behind mast. Use Shape: moveTo(0.05, 0.4), lineTo(0.05, 2.85), lineTo(1.55, 0.55), close. ShapeGeometry, DoubleSide, color #f2ead8, positioned at mast position. Slight curve via vertex bend: displace ShapeGeometry? It's flat; bending: iterate positions with z = -pow? optional skip. Jib: triangle in front: (0,0.5),(0,2.2),(-1.3,0.5). Add both. Material roughness 0.8. Sail mesh castShadow.

Mast: cylinder h=3.0 at center slightly forward. Boom horizontal cylinder behind. Cabin: rounded box — BoxGeometry(1.5, 0.55, 1.5) + slightly larger thin box as roof? Or use half-cylinder roof — keep box + roof box. Color cabin #f0ece0, roof #b8492e? reddish roof nice. Deck wood #9a6f44. Hull paint: white with colored stripe? Single extrude hull color #e8e4da; bottom maybe. Add stripe: thin box? Skip stripe; maybe two-tone via second extrude? Keep simple: hull white, deck wood.

Flag: small triangle at mast top, red.

Now the sun/sky. Elevation: sun a bit low for warm light: elevation 24°, azimuth 215°? Pick sun direction so it lights scene nicely from behind-ish relative to camera at (35,12,35) (camera looks toward origin from +x,+z). Sun from behind camera gives nice speculars towards camera? Specular highlight visible when looking toward sun reflection. Put sun opposite camera: direction from origin toward sun ≈ (-0.5, elev, -0.75)? Then sun in front of camera → specular glitter on water visible. Azimuth such that sun sits near horizon ahead: sunPos = setFromSphericalCoords(1, phi=(90-24)°=66° from +Y? three Spherical: phi is polar angle from +Y; elevation 21° → phi = 69°. theta azimuthal around Y measured from +Z? theta = azimuth. Set theta = -2.2? Let me just pick sun position vector manually: sunDir = normalize(vec3(-0.55, 0.38, -0.72)) (y=elev ~ sin? ) y=0.38 → elevation ~22°. DirectionalLight.position = sunDir * 160, target at origin (0,0,0) (default target). Sky sunPosition = sunDir. 

Sky uniforms: turbidity 6, rayleigh 2.2, mieCoefficient 0.004, mieDirectionalG 0.85, exposure via renderer.toneMappingExposure ~0.6? With ACES and sky, typical exposure 0.5–1. Use 0.65? Sky + sun bright — set renderer.toneMappingExposure = 0.75.

Fog color: blend warm horizon: 0xdfe9ea or 0xcfe0e8. Sky horizon color near sun warm. Use fog 0xd8e4e6, near 90, far 380.

Water deep color: vec3(0.015, 0.11, 0.16); shallow: vec3(0.06, 0.32, 0.38); skyHorizon: (0.72, 0.82, 0.86) slightly warm (0.82,0.84,0.8)? skyZenith: (0.28, 0.5, 0.72). Sun color: (1.0, 0.85, 0.6) * intensity.

Fresnel: F = pow(1 - dot(N, V), 3) * 0.9 + 0.05? Schlick with F0 0.02: F = 0.02 + 0.98*pow(1-dot,5). Use that scaled up for stylized: reflect contribution = sky color * F. Water color = base + spec + refl.

Diffuse: deep/shallow mix by (1-fresnel) and height: shallowFactor = smoothstep(-0.6, 1.0, vElev) → mix deep→shallow.

Sun diffuse: max(dot(N, sunDir), 0) * 0.25 * sunColor add.

Specular: halfDir = normalize(V + sunDir); spec = pow(max(dot(N, halfDir), 0), 180) * 3.0? With tonemapping, big values fine. Also broader glitter: pow(..., 40)*0.35.

Foam crest: crest = smoothstep(0.55, 1.05, vElev); noise = sin(x*2.3 + t*1.2)*sin(z*2.9 - t*1.7) + sin((x+z)*1.7 + t); foam = crest * smoothstep(0.3, 1.1, noise) clamp; plus shore foam near island radius 14.5..20: band = smoothstep(2.5, 0.0, abs(dist - 16.5))? island shore at radius ~17-19 (where height crosses 0). IslandR at waterline: solve... base = 1 - d/19 → h = pow(base,1.6)*9 -1.2 = 0 → pow(1-d/19,1.6) = 0.1333 → 1-d/19 = 0.1333^(1/1.6) = e^{ln(0.1333)/1.6} = e^{-2.015/1.6}= e^{-1.259} = 0.284 → d = 19*0.716 = 13.6. Plus bumps add a bit, say shoreline ~13-14. Boat at radius 18.4 in water ✓ (12,14) → dist 18.4 ✓ beyond shoreline 13.6 ✓.

Shore foam: ring at d ≈ 13.6 ± 2.5 with animated stripes. foamShore = smoothstep(3.0, 0.5, d - 12.0)... hmm just: s = smoothstep(16.5, 13.0, d) * smoothstep(9.0, 13.0, d)? That makes band 13-16.5 fading inward... but inside 13 island covers. Use foamShore = smoothstep(2.0, 0.2, abs(d - 13.8)) with stripes sin(d*3.0 - t*1.8). Fine, and shallow color factor boost when d < 22: shallowMix = smoothstep(24.0, 13.0, d).

Alpha near shore? keep opaque.

Include fog chunks manually: compute fogFactor = smoothstep(uFogNear, uFogFar, dist); gl_FragColor.rgb = mix(color, uFogColor, fogFactor).

Set scene.fog for island etc. Island at distance within fog near range — island ~35-50 away from camera, fog near 90 → island unaffected. Far ocean horizon fades. But then island sharp — fine.

gl_FragColor chunks: In three r150+, include <tonemapping_fragment> then <colorspace_fragment>. These use gl_FragColor. OK.

Normals with flat plane rotated — world pos: after geo.rotateX, position attribute already world (mesh at origin, no transform except identity). I'll keep ocean mesh at position (0,0,0) so position == world. In vertex shader use worldPosition = modelMatrix * position; but mesh identity so same. Use modelMatrix anyway for correctness.

Ocean size 400x400 centered ✓.

Now camera aspect & resize.

Controls: import OrbitControls from 'three/addons/controls/OrbitControls.js'. target (0,2,0), enableDamping, minDistance 15, maxDistance 90, maxPolarAngle = 82° (avoid below water), autoRotate false. Camera at (35,12,35) exactly.

Renderer: antialias true, ACESFilmicToneMapping, outputColorSpace = SRGBColorSpace, shadowMap.enabled, type PCFSoftShadowMap. Appended to body, margin 0, overflow hidden — add style via JS: renderer.domElement.style.display='block'. Body has no other HTML; page default margin 8px — set document.body.style.margin = '0'.

pixelRatio: min(devicePixelRatio, 2).

Shadow map sizes: 2048.

Sun shadow camera bounds: island radius 14, boat at (12..14, 12..16). From sun dir (-0.55,0.38,-0.72)*160 → light pos = (-88, 61, -115). Orthographic shadow cam needs to cover scene within ±30 around origin as seen from light. Set left -45, right 45, top 45, bottom -45, near 40, far 320, or just near 20 far 400. mapSize 2048 ✓.

Bias: shadow.bias = -0.0003; shadow.normalBias = 0.8? normalBias in world units — 0.5 typical for large scenes. Use 0.6.

Island geometry: PlaneGeometry(64, 64, 110, 110) — 110² = 12k verts fine. rotateX(-π/2), displace. Height function:

```ts
function islandHeight(x: number, z: number): number {
  const d = Math.hypot(x, z);
  let h = Math.pow(Math.max(0, 1 - d / 19), 1.7) * 9.2;
  h += Math.pow(Math.max(0, 1 - Math.hypot(x - 5.5, z + 3.5) / 11), 2.1) * 3.2;
  h += Math.pow(Math.max(0, 1 - Math.hypot(x + 6.5, z - 4.5) / 10), 2.1) * 2.6;
  h += Math.sin(x * 0.32 + 1.3) * Math.cos(z * 0.27 + 0.8) * 0.7 * Math.max(0, 1 - d / 20);
  h += Math.sin(x * 0.9 + 4.0) * Math.sin(z * 0.8 + 2.0) * 0.25 * Math.max(0, 1 - d / 18);
  return h - 1.35;
}
```
Peak: at center pow(1,1.7)*9.2 + bumps ~ 9.2 + small noise - 1.35 ≈ 8+. Peak within 5–15 ✓ (plus bumps at other spots). Maybe center peak ~9. Good.

Vertex colors: compute slope via finite differences (sample islandHeight at ±0.15). sand if h < 0.9 (and h > -2) → but underwater sand visible? Ocean opaque covers. Grass 0.9–4.6 mix; rock if h > 4.6 or slope > 0.55. Blend: use smooth mixing with jitter:

```ts
const n = hash(x, z) // pseudo random from sin
sand = ...
if color logic:
  const t1 = smoothstep(0.7, 1.3, h + jitter);
  mix sand→grass
  const t2 = smoothstep(4.2, 5.6, h + jitter*2) or slope: smoothstep(0.5,0.8,slope)
  mix → rock
```
grass variation: mix two greens by n2.

Rocks: few meshes of IcosahedronGeometry(0.5–1.1, 0) randomly scaled, gray, castShadow, placed where slope moderate — positions random seeded, y = islandHeight at point + small sink.

Palms: positions: pick 8 candidate points: (4.5, 2.5), (-5.5, 3.5), (7.5, -4.5), (-3.0, -6.5), (0.5, 6.0), (-7.5, -2.0), (2.0, -1.5)… need h > 0.8. Compute h, skip if < 0.8 or > 6 (rock zone fine up to 5.5). Use fixed list with seeded jitter. Trunk height 2.6–3.6.

Trunk: cylinder radiusTop 0.14, bottom 0.24, height segs 7, radial 8. Bend: direction angle ψ, lean 0.5–0.9. For each vertex: t = (y + h/2)/h; offset in direction: bend = lean * t*t; pos.x += cos(ψ)*bend; pos.z += sin(ψ)*bend. computeVertexNormals. Top center: base + (cos ψ * lean, h, sin ψ * lean) + note vertices offset includes t=1 → lean. So crown at (x + cosψ*lean, baseY + h, z + sinψ*lean). baseY = islandHeight - 0.1 (embed). Trunk mesh position = (x, baseY + h/2, z) with geometry centered... I translate geometry so it's centered then mesh at (x, baseY + h/2, z) — but bend in world direction fine.

Wait cylinder centered at origin, height h. After translate... I'll do geometry.translate(0, h/2, 0) so base at 0, then mesh position = (x, baseY, z). Bend offsets add on top. Crown at (x + cosψ*lean, baseY + h, z + sinψ*lean).

Trunk material: MeshStandardMaterial({ color: 0x8a6a44, roughness: 0.95 }). Maybe add rings: skip. castShadow true. receiveShadow true.

Leaves: per palm 8 leaves → 8 palms? Let's do 7 palms × 9 = 63 instances. leafGeo as described double-sided, MeshStandardMaterial({ color: 0x3e7a2f? vertexColors? Use instanceColor var: color base white * instanceColor set to greens 0x2f6b28..0x4a8c3a }, roughness 0.8, side DoubleSide.

InstancedMesh count 63, castShadow true.

Store leafData array: { crown: Vector3, azimuth base, tiltBase, phase, scale }. Update per frame:
```
tilt = tiltBase + Math.sin(t*1.6 + phase) * 0.075;
az = azBase + Math.sin(t*0.9 + phase*1.3) * 0.05;
euler.set(tilt, az, Math.sin(t*1.3+phase)*0.06, 'YXZ')? Euler order param string.
dummy.position.copy(crown); dummy.quaternion.setFromEuler(e); dummy.scale.setScalar(scale); dummy.updateMatrix(); leaves.setMatrixAt(i, dummy.matrix);
```
needsUpdate.

Wind global for sails? fine.

Boat code full:

```ts
const boat = new THREE.Group();
// hull
const hullShape = new THREE.Shape();
... quadratic curves as above, in units where shape y is forward.
const hullGeo = new THREE.ExtrudeGeometry(hullShape, { depth: 0.85, bevelEnabled: true, bevelThickness: 0.22, bevelSize: 0.18, bevelSegments: 3, steps: 1 });
hullGeo.rotateX(Math.PI / 2); // shape Y -> +Z, depth -> -Y... 
```
Wait earlier: rotateX(π/2): (x,y,z) → (x, y cosθ − z sinθ, y sinθ + z cosθ) with θ=π/2 → y' = −z, z' = y. So shape +y → z' = y ✓ bow +Z. Depth z ∈ [0, depth] → y' = −z ∈ [−depth, 0] ✓ hull extends downward. Bevel extends z ∈ [−0.22, 0.85+0.22] → y ∈ [−1.07, +0.22]. Deck plane on top at y ≈ 0.22? The bevel makes top rounded. Place deck ShapeGeometry (same shape scaled 0.92) rotated rotateX(-π/2)? ShapeGeometry lies in XY; to lay flat facing up: rotateX(-π/2) maps y→z', with y' = ... rotateX(−π/2): y' = z?? Let me: θ=−π/2: y' = y cos(−90) − z sin(−90) = z; z' = y sin(−90) + z cos(−90) = −y. So (x,y,0) → (x, 0, −y). Bow shape y=2.2 → z = −2.2 → bow toward −Z. That flips. Use rotateX(π/2) for deck too: (x,y,0) → (x, 0, y) ✓ bow +Z, y' = 0 plane at y=0 facing? Normal of ShapeGeometry is +Z; after rotateX(π/2) normal → (0, −1? ) normal (0,0,1) → (0, −1, 0) faces down ✗. Use rotateX(π/2) then... normal (0,0,1) → y' = −z = −1 → (0,−1,0) faces down. Instead rotateX(−π/2) makes normal (0,1,0)? θ=−π/2: normal (0,0,1) → y' = z? Using formula y' = y cosθ − z sinθ = −z sinθ = −1*(−1)?? cos(−90)=0, sin(−90)=−1: y' = y*0 − z*(−1) = z = 1 ✓ normal up, but bow maps to −Z. Then deck bow at −Z ≠ hull bow +Z — mismatch. Fix: after rotateX(−π/2), scale z by −1? Or rotate geometry π about Y afterwards: deckGeo.rotateY(π) → flips z, normal stays up ✓. Fine, or just flip shape y sign when making deck shape. Simpler: deckGeo = new ShapeGeometry(hullShape); deckGeo.rotateX(-Math.PI/2); deckGeo.rotateY(Math.PI); normal up, bow +Z ✓. Position deck at y = 0.24 (top bevel edge). Slightly scale 0.93.

Deck material wood color 0xa97b4f roughness 0.8.

Alternatively use CircleGeometry scaled—no, deck shape is fine.

Cabin: BoxGeometry(1.35, 0.55, 1.25) at y = 0.24+0.275 ≈ 0.52, z = −0.35 (slightly astern). White 0xf1ede1. Roof: BoxGeometry(1.5, 0.12, 1.4) at y ≈ 0.83, color 0xb5502a (terracotta) or navy 0x2e4a5e. Add small windows? skip.

Mast: CylinderGeometry(0.06, 0.09, 3.1) at y = 0.24 + 1.55 = 1.79, z = +0.35 (forward). Color 0x7c5a34. Boom: cylinder rotated Z 90°? horizontal along Z: CylinderGeometry(0.045,0.045,1.7) rotateX(π/2) → axis along Z, at y=0.95, z = 0.35−0.75 = −0.4.

Main sail: Shape triangle in XY: (0,0) mast-bottom… position relative to sail mesh; mast at z=0.35. Sail shape points: moveTo(0, 0) (at mast base height 0.95), lineTo(0, 2.15) (mast top 3.0), lineTo(−1.5, 0.18) (boom end aft), close. ShapeGeometry, normal +Z; place mesh at (0, 0.95, 0.35), maybe double-sided, color 0xf3ecdd, slight rotation? Sail curvature skip; add rotation.y slight? keep. Jib: front triangle: points (0,0.55)… head (0, 2.5) at mast, clew at bow (+1.6, 0.25) relative deck at z forward: place at same mast z, shape: moveTo(0,0.55), lineTo(0,2.1), lineTo(1.55,0.3) — but bow direction +Z; jib forward of mast extends toward bow → in sail local, x maps to z world? If ShapeGeometry in XY plane, x is world x — I want extent along z. Rotate jib mesh rotation.y = π/2 so local x → world z? R_y(π/2): x→ −z? cos90: x' = x cosθ + z sinθ... point (1,0,0) → x' = cos90*1 = 0? R_y(θ): x' = x cosθ + z sinθ? Standard: x' = x cosθ + z sinθ, z' = −x sinθ + z cosθ. θ=π/2: (1,0,0) → (0, 0, −1). So rotation.y = −π/2: (1,0,0) → (0,0,1) ✓ bow direction. Set jib.rotation.y = -Math.PI/2, position at mast. Main sail extent aft (−Z): rotation.y = π/2 gives x→ −z... for main keep x in world-x? Main sail needs extent along z too. rotation.y = π/2: local x → world (0,0,−1) ✓ aft. Good: main.rotation.y = π/2, pos (0.02, 0.95, 0.35); jib.rotation.y = −π/2, pos (0.02, 0.95+? , 0.35). Jib lower: moveTo(0,0.35), lineTo(0,1.95), lineTo(1.5,0.42).

Sail material DoubleSide, castShadow.

Pulpit/rail? skip. Flag: small red triangle at mast top: ShapeGeometry tiny, double side, rotate to flap — animate? Add flagMesh, rotate slowly. ok minor.

Group children castShadow = true (traverse). Boat position (12, water, 14). Base yaw: 2.2 rad? Pick facing roughly toward island/camera: yaw = 2.6. whatever.

Boat scale ~ "about 4 units long": shape spans z from −2.0 (stern) to 2.2 (bow) ≈ 4.2 ✓.

Expose boat group as window.__boat.

heightAt JS:

```ts
interface WaveDef { dx: number; dz: number; amp: number; len: number; speed: number; phase: number; }
const WAVE_DEFS: WaveDef[] = [
  { dx: 0.93, dz: 0.36, amp: 0.42, len: 17.0, speed: 1.02, phase: 0.0 },
  { dx: -0.66, dz: 0.75, amp: 0.27, len: 9.5, speed: 1.38, phase: 1.9 },
  { dx: 0.42, dz: -0.91, amp: 0.16, len: 5.7, speed: 1.9, phase: 4.2 },
  { dx: -0.97, dz: -0.24, amp: 0.09, len: 3.4, speed: 2.45, phase: 2.8 },
];
```
Check normalized: 0.93²+0.36² = 0.8649+0.1296 = 0.9945 ~ 1 (normalize anyway in code). I'll normalize in JS at init and pass k=2π/len.

maxSum = 0.42+0.27+0.16+0.09 = 0.94. crest-to-trough ≤ 1.88 ✓ within spec.

heightAt(x,z,t): loop defs: k*dot + t*speed + phase; h += amp*sin.

Shader vertex:

```glsl
uniform float uTime;
uniform vec4 uWaves[4]; // dx, dz, amp, k
uniform vec2 uWaveP[4]; // speed, phase
varying vec3 vWorldPos; varying vec3 vNormal; varying float vElev;

void main() {
  vec3 pos = position; // world (mesh at origin)
  vec2 p = pos.xz;
  float h = 0.0; vec2 grad = vec2(0.0);
  for (int i = 0; i < 4; i++) {
    vec2 d = uWaves[i].xy;
    float amp = uWaves[i].z; float k = uWaves[i].w;
    float sp = uWaveP[i].x; float ph = uWaveP[i].y;
    float arg = k * dot(p, d) + uTime * sp + ph;
    float s = sin(arg); float c = cos(arg);
    h += amp * s;
    grad += d * (amp * k * c);
  }
  pos.y += h;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
  vElev = h;
  vec4 wp = modelMatrix * vec4(pos, 1.0);
  vWorldPos = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```

Fragment:

```glsl
uniform vec3 uDeep, uShallow, uSkyLo, uSkyHi, uSunColor, uFogColor, uIslandFoamColor?;
uniform vec3 uSunDir;
uniform float uFogNear, uFogFar, uTime;
varying ...
void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPos);
  float dist = length(cameraPosition - vWorldPos);
  float fres = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
  // base color mix by elevation
  float hm = smoothstep(-0.7, 0.9, vElev);
  float shore = smoothstep(26.0, 12.0, length(vWorldPos.xz));
  hm = clamp(hm + shore * 0.55, 0.0, 1.0);
  vec3 base = mix(uDeep, uShallow, hm);
  // sun diffuse
  float ndl = max(dot(N, uSunDir), 0.0);
  base *= 0.75 + 0.45 * ndl;
  // sky reflection
  vec3 R = reflect(-V, N);
  float ry = clamp(R.y, 0.0, 1.0);
  vec3 skyCol = mix(uSkyLo, uSkyHi, pow(ry, 0.75));
  vec3 col = mix(base, skyCol, clamp(fres * 0.85 + 0.08, 0.0, 1.0));
  // specular
  vec3 H = normalize(V + uSunDir);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 340.0) * 2.6 + pow(ndh, 48.0) * 0.35;
  col += uSunColor * spec;
  // foam
  float crest = smoothstep(0.42, 0.95, vElev);
  float n = sin(vWorldPos.x * 2.1 + uTime * 1.3) * sin(vWorldPos.z * 2.6 - uTime * 1.6)
          + sin((vWorldPos.x + vWorldPos.z) * 1.35 + uTime * 0.9) * 0.7;
  float foam = crest * smoothstep(0.35, 1.15, n);
  float dIsland = length(vWorldPos.xz);
  float band = smoothstep(2.6, 0.4, abs(dIsland - 14.2 - sin(atan(vWorldPos.z, vWorldPos.x)*5.0 + uTime*0.4) * 0.5));
  float stripes = 0.6 + 0.4 * sin(dIsland * 2.6 - uTime * 1.9);
  foam += band * stripes * smoothstep(0.1, 0.6, 0.8 + 0.4*sin(uTime*0.7 + vWorldPos.x*0.5)) ... keep simpler: foam += band * stripes * 0.85;
  foam = clamp(foam, 0.0, 1.0);
  col = mix(col, vec3(0.93, 0.96, 0.97), foam * 0.85);
  // fog
  float f = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, f);
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Need uTime uniform too for foam animation.

Note smoothstep(edge0>edge1) works in GLSL? smoothstep requires edge0 < edge1 technically; with edge0>edge1 results are undefined per spec (though commonly works inversely via clamping? Actually GLSL smoothstep with edge0 >= edge1 is undefined). Avoid: use smoothstep(a,b,x) only with a<b; for reversed use 1.0 - smoothstep(lo, hi, x). I'll write helper style: `float invSmooth(float lo, float hi, float x) { return 1.0 - smoothstep(lo, hi, x); }` inline.

band: want ring near 14.2: band = 1 - smoothstep(0.4, 2.6, abs(d - 14.2 + wiggle)). ✓.

shore = 1.0 - smoothstep(12.0, 26.0, dIsland)? shore should be 1 near island, 0 far: shore = 1.0 - smoothstep(13.0, 26.0, dIsland) ✓.

hm mix: base = mix(deep, shallow, hm) where shallow brighter tropical near shore ✓.

Sky addon: creates mesh; uniforms: turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition. Also sky.material.uniforms.up? fine.

Also set scene.background? Sky covers. scene.environment? Not necessary; hemisphere light enough. Could set environment from PMREM of sky — expensive-ish but nice for boat shininess. Skip; hemisphere + directional enough.

Hemisphere: (0xbfd9e6 sky, 0x14342c ground, 0.55). Plus small ambient? Hemisphere suffices.

Boat height offset: hull bevel bottom at −1.07 relative group; if group y = waterline+0.22, hull bottom at −0.85 under water ✓ good (hull depth 0.85+bevel). Deck at 0.22+0.24. Looks like floating. offset constant 0.18.

Pitch/roll sample distance: bow at +2.2*cos? forward vector f = (sin(yaw), cos(yaw)). sample hFront at p + f*1.8, hBack at p − f*1.8, right = perpendicular (cos(yaw)? ) right = (f.z? ) right vector r = (cos(yaw)? ) For yaw rotation about Y: forward (sin y, 0, cos y); right = (cos y, 0, −sin y)? Cross of forward × up? right = forward × up? For y-up right-handed, right = normalize(cross(forward, up))? cross(f, up) = f × (0,1,0) = (f.z*1 − 0, 0 − 0, 0 − f.x)? compute: (f.y*up.z − f.z*up.y, f.z*up.x − f.x*up.z, f.x*up.y − f.y*up.x) = (0*0 − f.z*1, f.z*0 − f.x*0, f.x*1 − 0) = (−f.z, 0, f.x). Hmm that gives (−cos y, 0, sin y) which is left or right? For yaw=0, forward = (0,0,1), cross → (−1, 0, 0) — that's −X. Whether it's "right" depends. Roll sign just needs consistency; use r = (−f.z, 0, f.x) as "starboard sample dir" and rotation.z = atan2(h(r side) − h(left), width) with a sign — I'll define roll = Math.atan2(hLeft − hRight, w) hmm sign trial-and-error risk. Let me just carefully derive: rotation.z positive rotates +X toward +Y (computed earlier: point (1,0,0) → y' = sinθ). If side in +X local is higher, boat should rotate so that +X side lifted → θ positive when h(+X) > h(−X). But world sampling must be in boat local frame: sample world dir rotated by yaw. world dir for local +X = (cos yaw, 0, −sin yaw)? R_y(yaw) * (1,0,0) = (cos yaw, 0, −sin yaw) ✓. So sample at p + wx*1.0 where w = (cos yaw, 0, −sin yaw): hPos = heightAt(p + w), hNeg = heightAt(p − w); roll = atan2(hPos − hNeg, 2.0) → rotation.z = roll. ✓ (positive lifts +X side ✓).

Pitch: local +Z world dir f = (sin yaw, 0, cos yaw). hBow = heightAt(p + f*1.9), hStern = heightAt(p − f*1.9). Bow high → want rotation.x negative (as derived). rotation.x = -atan2(hBow − hStern, 3.8).

Euler order 'YXZ': set boat.rotation.order='YXZ'; rotation.y=yaw, x=pitch, z=roll.

Boat drift: bx = 12 + sin(t*0.06)*1.8, bz = 14 + cos(t*0.047+1.2)*1.5; yaw base 2.35 + sin(t*0.05)*0.12. Distance from origin max ~ (13.8, 15.5) → ~20.7 ✓ <25.

islandHeight must match between geometry & palm Y. ✓ same function.

Ready flag: in animate, after renderer.render, if (!window.__ready) window.__ready = true.

Also expose __ocean = { heightAt, time: () => waveTime }. waveTime captured per frame — time() returns last updated waveTime (seconds). ✓ And heightAt(x,z,t) pure function. Note shader uses uTime = waveTime where waveTime = clock elapsed. ✓

Ocean geometry: PlaneGeometry(400, 400, 256, 256) rotateX(−π/2). position attribute y=0 ✓.

Material: ShaderMaterial({ uniforms, vertexShader, fragmentShader }). No lights needed. side FrontSide (camera above). 

Island material MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0 }).

Compute vertex colors:

```ts
const posAttr = geo.attributes.position;
const colors = new Float32Array(count*3);
for i: x = getX, z = getZ (after rotate, y is height), set y = islandHeight.
slope: hx = h(x+eps) - h(x-eps) etc.
const jitter = Math.sin(x*12.9898 + z*78.233) * 43758.5453 % 1 ... use fract.
hSand line = 0.85 + jitter*0.3;
grassBlend = smoothstep(0.85, 1.6, h + jitter*0.4);
rockBlend = Math.max(smoothstep(4.3, 6.0, h + jitter), smoothstep(0.55, 0.85, slope*?)) — slope magnitude: slope = sqrt(hx² + hz²)/(2*eps) where hx = dh/dx already normalized... compute gradMag = hypot(dx, dz) where dx = (h(x+e)-h(x-e))/(2e). rockBlend = smoothstep(0.75, 1.15, gradMag)?? gradMag near cliffs: height changes 9 over ~10 units → 0.9 typical mid-slope. Beach slope ~ (0..1 over few units) small. Let me set rock = max(smoothstep(4.0, 5.8, h + j), smoothstep(0.9, 1.4, gradMag)).
Color final = mix(mix(sand, grass, grassBlend), rock, rockBlend). grass mixed two greens by another noise.
```

Colors as linear? setColor attribute raw; MeshStandardMaterial treats vertex colors as linear-ish; just pick nice values (they'll be treated as linear; slightly different look but fine). Use values like sand (0.82,0.74,0.55) etc. In linear these appear brighter — acceptable, or convert via Color.setHex(...).convertSRGBToLinear(). I'll create THREE.Color from hex then convertSRGBToLinear to be correct.

Island receiveShadow = true. Also castShadow? It could cast onto ocean — ocean doesn't receive. castShadow false (perf), receive true. Actually island against sun: shadow on water would be nice but skip.

Palms on island: after computing islandHeight, choose positions:

```ts
const palmSpots = [ [5.5, 1.5], [-4.5, 4.0], [7.0, -3.5], [-6.0, -3.0], [1.5, 6.0], [-1.5, -6.5], [3.0, -5.5] ];
```
Check heights in [0.8, 6): plausible. For each, h = islandHeight(x,z); if h < 0.7 skip (shouldn't happen). baseY = h − 0.15. trunkH = 2.4 + rand*1.2. lean 0.45 + rand*0.5. leanDir random angle.

Seeded rand: let seed = 7; const rand = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

Rocks: 6 icosahedrons at random spots with h in [0.3, 5]; gray with random shade; castShadow.

Coconuts: per palm 3 spheres r=0.09 at crown, dark 0x4a3520.

Flag on mast: tiny triangle; animate? store flag mesh, rotate.z = sin(t*6)*0.2? optional, cheap.

Water reflection of boat? skip.

Now header/color choices for sky. Sky uniforms:

```ts
sky.material.uniforms['turbidity'].value = 6.5;
sky.material.uniforms['rayleigh'].value = 1.8;
sky.material.uniforms['mieCoefficient'].value = 0.0035;
sky.material.uniforms['mieDirectionalG'].value = 0.8;
sky.material.uniforms['sunPosition'].value.copy(sunDir);
sky.material.uniforms['up']? default fine.
```

Sun elevation low-ish: sunDir = (−0.55, 0.35, −0.72) normalized. normalized: length = sqrt(0.3025+0.1225+0.5184)= sqrt(0.9434) ≈ 0.9713; fine as direction. y=0.35 → elevation ≈ 20.4°. Warm afternoon.

Fog color: 0xcfdde2? With warm sun maybe 0xd7e0e2. near 95, far 380.

Renderer exposure 0.7.

Ambient hemisphere intensity 0.6; directional sun intensity 2.2 (three r155+ uses physically correct lights? intensity 2-3 fine with ACES). In r155, useLegacyLights default false → intensities are in "physical" units-ish; directional 2.5 typical with ACES. Set sun 2.4, hemi 0.7.

Check Sky + fog: fog affects island (distance from camera ~35-50 < 95 → no fog effect) ✓.

Ocean far edge at 200 units — fog near 95 far 380: at 200, factor ~0.3 — horizon blends somewhat; sky meets ocean at far; fine. Maybe far 330.

Now the code assembly. Careful with GLSL template string and `#include <tonemapping_fragment>` inside ShaderMaterial — three resolves includes in ShaderMaterial too (it preprocesses all shaders). Yes, includes are resolved regardless of material type.

colorspace_fragment handles output color space conversion — in recent three (r152+). If the installed three is older, colorspace_fragment doesn't exist → compile error? The grader presumably installs recent three (Sky with sunPosition etc.). I'll use both includes; standard in modern three.

TypeScript strict concerns:
- uniform arrays: value as number arrays of Vector4? For `uniform vec4 uWaves[4];`, three supports value: [Vector4, ...] or flat arrays? Yes: value = array of Vector4 works (flattened automatically? For "vec4 uWaves[4]" three's uniform upload handles arrays of Matrix/Vector4/Color/numbers). Use array of THREE.Vector4 for uWaves and array of Vector2 for uWaveP. ✓
- ShaderMaterial uniforms typed as { [uniform: string]: IUniform }.
- Float32BufferAttribute usage.
- attributes.position as THREE.BufferAttribute; use getX/getY/getZ.
- instanceColor: leaves.instanceColor needs set before first render? setColorAt creates it. Then needsUpdate.
- Euler with order: new THREE.Euler(tilt, az, roll, 'YXZ').
- Euler order string literal type: Quaternion setFromEuler fine.

islandHeight used in vertex color loop and palm placement — same function ✓.

Let me also double-check leaf geometry generation code:

```ts
const leafGeo = new THREE.PlaneGeometry(0.55, 2.7, 1, 6);
const lp = leafGeo.attributes.position as THREE.BufferAttribute;
for (let i = 0; i < lp.count; i++) {
  const y = lp.getY(i);            // -1.35..1.35
  const t = (y + 1.35) / 2.7;      // 0 base .. 1 tip
  const widthProfile = Math.pow(Math.sin(Math.PI * Math.min(Math.max(t, 0.02), 0.98)), 0.62);
  const halfW = Math.max(0.035, widthProfile * 0.30);
  const x = lp.getX(i);
  lp.setX(i, Math.sign(x) * halfW * (Math.abs(x) / 0.275)); // or x * (halfW / 0.275)
```
Simpler: lp.setX(i, x * (halfW / 0.275)).
Bend: lp.setZ(i, t * t * 1.05); // curl downward later by instance rotation? earlier decided bend local +Z and tilt rotation.x positive tilts leaf outward, local +Z bend curls tip downward ✓.
Also slight midrib fold: lp.setZ(i, lp.getZ(i) + Math.abs(x) * 0.18)? That folds edges back — adds depth. Add: z += (1 - |x|/0.275)*0.12 (center ridge forward). Combined with bend.

Then leafGeo.translate(0, 1.35, 0)? If base at -1.35, translating makes leaf extend 0..2.7 along Y. Instance quaternion tilts. ✓ computeVertexNormals.

Leaf material: MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.75, metalness: 0.0, color: 0xffffff }) with instance colors dark to mid green. Also emissive slight? no.

Per instance scale: 0.85 + rand*0.5.

Sway amplitude small.

Crown position stored per leaf (same per palm leaves with per-leaf azimuth). leafData: {cx, cy, cz, az, tilt, phase, scale, rollBase}. 63 entries.

Coconut spheres: r 0.1, color 0x503828, three at crown offset downward.

Trunk bend recap: geometry cylinder radiusTop 0.15 bottom 0.26, height h, radialSegments 7, heightSegments 8, openEnded false. translate(0, h/2, 0) then bend vertices: for each vertex y in [0, h]: t = y/h; offset = lean * t*t; pos.x += cos(leanDir)*offset; pos.z += sin(leanDir)*offset. Normals recompute. mesh.position.set(x, baseY, z). Crown = (x + cos(leanDir)*lean, baseY + h, z + sin(leanDir)*lean).

Trunk castShadow ✓ receiveShadow true.

Island plane segments 110x110 = 12k verts, normals computed ✓.

Underwater skirt: plane extends full 64x64 at heights down to islandHeight far = -1.35 - noise ≈ -1.9. Ocean semi? Ocean opaque; plane not visible beyond being under water ✓. Edges of plane at 32 units: at r=32, h = pow(max(0,1-32/19),1.7)*9.2 = 0 (clamped) −1.35 + noise terms (which have factor max(0,1-d/20)=0) → -1.35 flat ✓ good.

Grid ocean vs island: waves amp ~0.94 max, island height -1.35 min under water, fine.

Foam ring radius ~14.2 vs island shoreline ~13.6 — foam sits just outside shore ✓.

Now the JS heightAt uses same WAVE_DEFS normalized:

```ts
const WAVE_DEFS = [...].map(w => { const l = Math.hypot(w.dx, w.dz); return { ...w, dx: w.dx / l, dz: w.dz / l, k: (Math.PI * 2) / w.len }; });
```

function oceanHeight(x, z, t): let h = 0; for (const w of WAVE_DEFS) h += w.amp * Math.sin((w.dx * x + w.dz * z) * w.k + t * w.speed + w.phase); return h;

uniforms: uWaves: WAVE_DEFS.map(w => new THREE.Vector4(w.dx, w.dz, w.amp, w.k)), uWaveP: map Vector2(speed, phase).

Boat update in loop:

```ts
const wt = clock elapsed? use performance-based: const t = clock.getElapsedTime();
waveTime = t; oceanMat.uniforms.uTime.value = t;
boatDrift etc using t.
```

window.__ocean = { heightAt: oceanHeight, time: () => waveTime };

Everything good. Also rocks geometry IcosahedronGeometry(r, 0) with random non-uniform scale → set mesh.scale.

Performance: leaves update 63 matrices/frame trivial. Ocean vertex 66k * ... fine.

DevicePixelRatio min 2 — mid-range GPU ok with 2048 shadows & 256 ocean.

One more: "renderer.shadowMap.enabled" true; "sun casts shadows" ✓; boat meshes castShadow via traverse set; island receiveShadow ✓; leaves castShadow true (instanced) ✓; trunks cast ✓.

Title & styles: canvas display block; body overflow hidden.

Let me also handle `scene.fog` color match uFogColor.

Edge: three r160+ colorspace_fragment include; also need `#include <fog...>`? no, manual.

Let me write the GLSL carefully avoiding reserved words. Also `cameraPosition` available in fragment shader of ShaderMaterial ✓ (three injects it).

Write code:

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
```

Body margin reset, renderer creation, scene, fog.

Camera: fov 55? At (35,12,35) distance from origin ~48. lookAt (0,2,0) ✓. fov 50.

Now write full file mentally checking syntax.

Details for extrude hull bevel: ExtrudeGeometry bevel might make hull wide; bevelSize 0.18 extends shape outward by 0.18 — boat width ~2.0+0.36 ≈ 2.36, length 4.2+0.36. "about 4 units long" ✓.

Hull material: MeshStandardMaterial({ color: 0xdad5c8? or white 0xede9dd, roughness: 0.6 }). Bottom paint? skip.

Deck ShapeGeometry may z-fight with hull top bevel — place deck at y = 0.235 slightly above bevel top (bevel top at 0.22). Deck visible plank look: color 0xb08052 with roughness 0.9. OK.

Cabin roof terracotta 0xa8482c? Let's do navy 0x27455c with white cabin. Hull white, deck teak brown, cabin white, roof navy. Sails cream.

Flag: red 0xc23b2b.

Compute cabin position: deck top ~0.24; cabin height 0.55 → center 0.24+0.275=0.515. z = -0.45. Roof at 0.24+0.55+0.06 = 0.85. Boom at y 1.0. Main sail spans y 1.0 → 3.15? mast base at deck: mast height 3.0 from deck: y 0.24..3.24, center 1.74. Sail: bottom 1.0, head 3.0. Jib similar. Flag at 3.25 small triangle.

Mast at z = +0.35. Bow z +2.1. OK.

Boat float offset: group y = h + 0.15 (draft 0.9 into water). Deck ~0.4 above water ✓.

Boat in __boat expose group.

Also tiny wake foam behind boat? skip.

Sun light target: default (0,0,0) — add target to scene not needed for default target? DirectionalLight.target default is at origin and doesn't need adding unless moved; but to be safe scene.add(sun.target). Fine to add.

Shadow camera: d = 46. near 30 far 340. Sun position sunDir*170. elevation 20°: y = 170*0.35/0.97 ≈ 61. horizontal dist ≈ 160. near = 170-46 → ~124? Ortho shadow near should be smallish: set near 20, far 380 ✓ covers.

normalBias 0.6, bias -0.0002.

Now instanceColor: after creating InstancedMesh, call setColorAt for each i with color lerp between 0x2e6b26 and 0x53a044 by rand. Then leaves.instanceColor!.needsUpdate = true (guard null? after setColorAt it's defined). Also material color white.

InstancedMesh frustumCulled? leaves spread over island, bounding sphere computed? InstancedMesh has no auto bounds — default boundingSphere null leading to always rendered? In three, InstancedMesh computes boundingSphere? It has boundingSphere property null and raycast handles; for frustum culling, three uses geometry bounds if boundingSphere null? For InstancedMesh, three r160+ computes instanced bounds? To be safe set leaves.frustumCulled = false.

Ocean frustumCulled default fine (covers screen anyway).

Let me now write everything concretely.

Also remember `renderer.outputColorSpace = THREE.SRGBColorSpace;` default in new three is SRGB anyway; set explicitly.

toneMappingExposure 0.72.

Sky: `const sky = new Sky(); sky.scale.setScalar(2000); scene.add(sky);`

Fog and Sky: Sky material has fog:false? Sky is ShaderMaterial without fog — fine.

Hemisphere light: new THREE.HemisphereLight(0xcfe5ee, 0x1d3a34, 0.65).

DirectionalLight intensity 2.3, color 0xfff0d8.

Island jitter noise function:

```ts
function hash2(x: number, z: number): number {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
```

smoothstep helper JS: const smooth = (a,b,x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };

Colors: 
sand = #d9c58f → linear. grassA = #4a7a34? hmm realistic tropical: grass #5c8a3c, grass2 #3f6e2e, rock #6f6d68. Underwater sand darker? fine.

Compose:
```ts
const sandC = new THREE.Color(0xd8c48d).convertSRGBToLinear();
const grassA = new THREE.Color(0x55803a).convertSRGBToLinear();
const grassB = new THREE.Color(0x3c6330).convertSRGBToLinear();
const rockC = new THREE.Color(0x76726b).convertSRGBToLinear();
grass = mix(grassA, grassB, hash2(x*0.5, z*0.5))
col = sand.clone().lerp(grass, smooth(0.75, 1.5, h + j*0.5));
col.lerp(rockC, Math.max(smooth(4.1, 5.9, h + j), smooth(0.95, 1.5, gradMag)));
```

gradMag: e = 0.35; dhx = (h(x+e,z) - h(x-e,z))/(2e); dhz similarly; gradMag = hypot(dhx, dhz).

Island height function maybe increase peak a bit: peak = 9.2 at center minus 1.35 → 7.85 + noise ±0.7 → ~8. "peak 5 to 15" ✓.

Ocean uniform fog: uFogNear 95.0 uFogFar 360. scene.fog = new THREE.Fog(0xd8e2e4, 95, 360).

Sky horizon near sun warm — fine.

The animate loop:

```ts
const clock = new THREE.Clock();
let waveTime = 0;
let firstFrame = true;
renderer.setAnimationLoop(() => {
  const delta = clock.getDelta(); // needed? use elapsed
  const t = clock.getElapsedTime();
  waveTime = t;
  // update uniforms
  // boat
  // leaves sway
  // flag
  controls.update();
  renderer.render(scene, camera);
  if (firstFrame) { firstFrame = false; (window as any).__ready = true; }
});
```

getDelta then getElapsedTime — calling both is fine (getElapsedTime updates too? getElapsedTime uses now and internal start; getDelta and getElapsedTime both update oldTime? In three Clock, getElapsedTime() calls getDelta internally? Actually getElapsedTime returns elapsedTime which is updated in getDelta... Let me just use const t = clock.getElapsedTime(); once per frame — elapsedTime updates via getElapsedTime calling getDelta internally? In three source, getElapsedTime() { this.getDelta(); return this.elapsedTime; } yes it calls getDelta. So fine.

Drift uses elapsed t ✓ delta not strictly needed; motion uses time-based functions ✓.

Resize:

```ts
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```

__scene, __camera, __renderer, __boat, __island, __leaves, __sun, __ocean exposures ✓ island is Mesh — expose island mesh (Mesh) ✓ "island (Mesh or Group)".

Leaf data structure & update:

```ts
interface LeafInfo { crown: THREE.Vector3; azimuth: number; tilt: number; phase: number; scale: number; }
const leafInfos: LeafInfo[] = [];
// fill during palm creation
const dummy = new THREE.Object3D();
function updateLeaves(t: number) {
  for (let i = 0; i < leafInfos.length; i++) {
    const li = leafInfos[i];
    const swayTilt = li.tilt + Math.sin(t * 1.7 + li.phase) * 0.075;
    const swayAz = li.azimuth + Math.sin(t * 0.8 + li.phase * 1.7) * 0.06;
    const roll = Math.sin(t * 1.3 + li.phase * 2.1) * 0.09;
    dummy.position.copy(li.crown);
    dummy.quaternion.setFromEuler(new THREE.Euler(swayTilt, swayAz, roll, 'YXZ'));
    dummy.scale.setScalar(li.scale);
    dummy.updateMatrix();
    leaves.setMatrixAt(i, dummy.matrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}
```

Alloc Euler per frame ×63 — acceptable but reuse one Euler object. Use const euler = new THREE.Euler() reused.

Palm creation loop:

```ts
const palmSpots: [number, number][] = [[5.5, 1.5], [-4.5, 4.5], [7.2, -3.2], [-6.2, -3.5], [1.2, 6.2], [-1.8, -6.2], [3.4, -5.0]];
let palmCount = 0;
for spot: h = islandHeight(x, z); if (h < 0.6) continue; create trunk...
crown stored; leaves per palm = 9; azimuth_i = i * 2π/9 + rand*0.3; tilt = 0.95 + rand*0.45 (from vertical rad ~54°-80°); scale 0.8+rand*0.5; phase rand*2π.
coconuts: 3 spheres positions crown + small offsets, deterministic angles.
```

7 palms × 9 = 63 ✓ ≥ 30.

If some palm skipped (h<0.6) count drops to 54 still ≥30; spots are chosen so fine (island covers radius 19; spots within, grass heights ~3-7).

Trunk geometry bend code:

```ts
const trunkH = 2.5 + rand() * 1.1;
const geo = new THREE.CylinderGeometry(0.15, 0.27, trunkH, 7, 8);
geo.translate(0, trunkH / 2, 0);
const lean = 0.45 + rand() * 0.45, leanDir = rand() * Math.PI * 2;
const p = geo.attributes.position as THREE.BufferAttribute;
for (let i = 0; i < p.count; i++) {
  const y = p.getY(i);
  const t = y / trunkH;
  const off = lean * t * t;
  p.setX(i, p.getX(i) + Math.cos(leanDir) * off);
  p.setZ(i, p.getZ(i) + Math.sin(leanDir) * off);
}
geo.computeVertexNormals();
```

Trunk material flatShading? smooth fine. color 0x7d5c38, roughness 1. Maybe two-tone rings: skip.

Rocks: 6 icosahedron r 0.5–1.2: scale random, position rand angle radius 3..12, y = islandHeight + 0.1, sink 30%. material 0x75716a roughness 0.95 flatShading true → nice low-poly rock look matching? island smooth-shaded; rock flatShading ok. castShadow true (small), receiveShadow.

Leaf count check with skip: compute after; ensure InstancedMesh allocated with exact count — create array of leaf specs first, then allocate.

Boat building code with all meshes; traverse: if (obj is Mesh) castShadow = true. Sail DoubleSide castShadow — shadow of sail fine.

Set boat.rotation.order = 'YXZ'.

Boat drifting: base position (12, ?, 14) always anchor; radius of drift 1.8/1.5.

Also boat should stay floating: y = oceanHeight(bx, bz, t) + 0.18. Draft ok.

Pitch scale: waves slope up to amp*k ~0.42*0.37=0.155... atan ~9°. Visible ✓. Roll plus swell secondary: add 0.05*sin(t*1.9+1) roll and 0.03*sin(t*2.3) pitch for life.

Flag animation: flag.rotation.y = Math.sin(t*5.0)*0.35? flag attached at mast top; store ref.

Sail: ShapeGeometry might be one-sided dark from behind; DoubleSide fixes.

Window exposures before/after ready: set all __window props right after creation.

Ocean ShaderMaterial uniforms typing:

```ts
const oceanUniforms = {
  uTime: { value: 0 },
  uWaves: { value: WAVE_DEFS.map(w => new THREE.Vector4(w.dx, w.dz, w.amp, w.k)) },
  uWaveP: { value: WAVE_DEFS.map(w => new THREE.Vector2(w.speed, w.phase)) },
  uDeep: { value: new THREE.Color(0x04283b) } — hmm choose values in linear. Since we output through ACES+colorspace include, colors as Color (which stores linear if set via setHex? In r152+, Color hex is converted? No — Color stores sRGB values as-is (0..1) unless convertSRGBToLinear called; with renderer colorManagement enabled, material colors set via setHex get converted automatically for built-ins, but our custom uniform is used raw. So I should convert: new THREE.Color(0x0b3b52).convertSRGBToLinear()? Then output converted back to sRGB by colorspace chunk. Yes to keep consistent, convert all custom uniform colors with .convertSRGBToLinear(). 
```

Palette:
uDeep: #06283a → deep teal
uShallow: #1b6f7e? more tropical turquoise: #17687a
uSkyLo: #cfdde2 (horizon), uSkyHi: #4a7ea8 (zenith steel blue)
uSunColor: #ffd9a8
uFogColor: #d8e2e4 (match scene.fog) — also linear-converted.

Fresnel reflect: mix skyLo/skyHi by reflected y.

Check shoreline foam ring radius: island base radius parameter d/19 with height0 at d where h=0: solved ≈13.6 w/ bumps up to ~15? bumps add: bump1 at (5.5,-3.5) amplitude 3.2 radius 11 → shoreline bulge. Foam ring at 14.2 fixed may intersect land where bulges exceed 14. Hmm: bump increases h above 0 out to radius where pow(max(0,1-d/19),1.7)*9.2 + bump = 1.35. At d=15 toward bump direction: base = 1-15/19=0.21, pow(0.21,1.7)= e^{1.7*ln0.21}= e^{1.7*(-1.56)} = e^{-2.65} = 0.0706 *9.2 = 0.65; bump at dist from (5.5,-3.5)... shoreline point varies. For center direction z>0: h(15,0)? d=15: base contribution 0.65, bumps small (distance from (−?) (5.5,−3.5) to (0,15) is ~19.6 → 0). noise ~ ±0.4 → h ≈ −0.7 underwater ✓. So shoreline varies ~13.5–15. Foam band radius 14.5±wiggle fine; some overlap with sand where shoreline 15 — foam on sand edge looks natural.

Shallow color area d<24 helps tropical lagoon look ✓.

One more consideration: fragment shader uses uTime for foam wobble — pass same t ✓.

Foam stripe `sin(atan(z,x)*5.0 ...)` atan takes two args in GLSL — atan(y, x) ✓ I wrote atan(vWorldPos.z, vWorldPos.x) ✓.

Alright — also make sure not using `fwidth` (needs extension) — avoid.

Vertex count of PlaneGeometry 256x256 = 66k, fine.

Let me double check Euler import type: THREE.Euler(x, y, z, order) — order typed as EulerOrder? Constructor signature Euler(x?: number, y?: number, z?: number, order?: EulerOrder) where EulerOrder = 'XYZ' | ... ✓ 'YXZ' assignable.

PlaneGeometry attributes: position count — typed as BufferAttribute | InterleavedBufferAttribute; cast.

For colors Float32Array set via setAttribute('color', new THREE.BufferAttribute(colors, 3)).

computeVertexNormals on island ✓.

Now the writing. Also small ambient: AmbientLight(0x404860, 0.35)? Hemisphere covers. Keep hemisphere 0.75.

Sun DirectionalLight color 0xffe3b8 intensity 2.4.

Boat bob check sign again: rotation.x = -Math.atan2(hBow - hStern, 3.8) — bow high (hBow > hStern) → atan2 positive → rotation.x negative → bow rotates upward ✓ (computed earlier positive x-rotation moves bow down).

Roll: rotation.z = Math.atan2(hStarboard - hPort, 2.0) where starboard dir = local +X world = (cos yaw, 0, −sin yaw). rotation.z positive lifts +X ✓.

These rotations combined with order YXZ ✓.

islandHeight signature: (x: number, z: number): number.

heightAt exposed: const oceanHeightAt = (x:number, z:number, t:number): number => {...}

Expose: (window as any).__ocean = { heightAt: oceanHeightAt, time: () => waveTime };

Camera exactly (35, 12, 35) ✓ lookAt(0,2,0) and controls.target (0,2,0).

Now produce final file. Watch GLSL syntax: no trailing commas in uniforms map in GLSL; loop index int; fine.

One subtlety: `varying` in GLSL3? ShaderMaterial defaults GLSL1 (three converts with gl_FragColor etc.). Using gl_FragColor with tonemapping/colorspace includes works with default WebGLProgram (it defines gl_FragColor mapping? For built-in chunks they use gl_FragColor with GLSL1 style and three handles conversion to GLSL3 automatically (gl_FragColor → pc_fragColor define). Yes three auto-converts.

Write fragment carefully:

```glsl
uniform vec3 uDeep;
...
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vElev;

void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPos);
  float dist = length(cameraPosition - vWorldPos);

  float dIsland = length(vWorldPos.xz);
  float shallowShore = 1.0 - smoothstep(13.0, 26.0, dIsland);

  float hm = smoothstep(-0.75, 0.9, vElev);
  hm = clamp(hm + shallowShore * 0.6, 0.0, 1.0);
  vec3 base = mix(uDeep, uShallow, hm);

  float ndl = max(dot(N, uSunDir), 0.0);
  base *= 0.72 + 0.5 * ndl;

  float fres = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
  vec3 R = reflect(-V, N);
  float ry = clamp(R.y, 0.0, 1.0);
  vec3 skyCol = mix(uSkyLo, uSkyHi, pow(ry, 0.7));
  vec3 col = mix(base, skyCol, clamp(0.18 + fres * 0.75, 0.0, 1.0));

  vec3 H = normalize(V + uSunDir);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 380.0) * 3.0 + pow(ndh, 48.0) * 0.4;
  col += uSunColor * spec;

  float crest = smoothstep(0.38, 0.92, vElev);
  float n = sin(vWorldPos.x * 2.15 + uTime * 1.35) * sin(vWorldPos.z * 2.6 - uTime * 1.6)
          + 0.7 * sin((vWorldPos.x + vWorldPos.z) * 1.35 + uTime * 0.9);
  float crestFoam = crest * smoothstep(0.35, 1.25, n);
  float ring = 1.0 - smoothstep(0.5, 2.8, abs(dIsland - 14.6 + sin(atan(vWorldPos.z, vWorldPos.x) * 4.0 + uTime * 0.45) * 0.6));
  float stripes = 0.55 + 0.45 * sin(dIsland * 2.4 - uTime * 2.0 + n * 0.6);
  float foam = clamp(crestFoam * 0.85 + ring * stripes, 0.0, 1.0);
  col = mix(col, vec3(0.92, 0.95, 0.96), foam * 0.85);

  float f = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, f);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

smoothstep(0.35, 1.25, n) — n ranges roughly [-1.7, 1.7] ✓.

uTime declared. All good.

Vertex shader:

```glsl
uniform float uTime;
uniform vec4 uWaves[4];
uniform vec2 uWaveP[4];
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vElev;
void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float h = 0.0;
  vec2 grad = vec2(0.0);
  for (int i = 0; i < 4; i++) {
    vec2 dir = uWaves[i].xy;
    float amp = uWaves[i].z;
    float k = uWaves[i].w;
    float sp = uWaveP[i].x;
    float ph = uWaveP[i].y;
    float arg = k * dot(p, dir) + uTime * sp + ph;
    h += amp * sin(arg);
    grad += dir * (amp * k * cos(arg));
  }
  pos.y += h;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
  vElev = h;
  vec4 wp = modelMatrix * vec4(pos, 1.0);
  vWorldPos = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```

✓ matches JS heightAt (plane is xz, position.y=0 + h).

Sun direction: const sunDir = new THREE.Vector3(-0.55, 0.34, -0.72).normalize();

Sky sunPosition needs normalized? It normalizes internally probably; pass sunDir.

DirectionalLight position: sunDir.clone().multiplyScalar(160).

Shadow config:

```ts
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -48; right 48; top 48; bottom -48;
sun.shadow.camera.near = 20; far = 380;
sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.6;
```

TypeScript: sun.shadow.camera is OrthographicCamera typed as OrthographicCamera ✓ assignments fine.

Island mesh: const island = new THREE.Mesh(geo, mat); island.receiveShadow = true; island.name?; window.__island = island.

Boat meshes list traverse: boat.traverse(o => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = false? } }); sails castShadow true fine.

Deck ShapeGeometry rotateY(π) after rotateX(-π/2) — check normals: after rotateX(-π/2), normal (0,0,1) → ? θ=-π/2: y' = y*cosθ - z*sinθ = y*0 + z = z; z' = y*sinθ + z*cosθ = −y. Normal (0,0,1) → (0, 1, 0)? apply: (x,y,z)=(0,0,1) → y' = 1, z' = 0 → (0,1,0) ✓ normal up. Bow: vertex (0, 2.2) → y'=0? vertex (0,2.2,0): y' = 0*0+0? compute: x=0,y=2.2,z=0 → y' = 2.2*cos(−90) − 0*sin(−90) = 0; z' = 2.2*sin(−90) + 0 = −2.2. Bow at z=−2.2 → bow faces −Z. Then deck and hull mismatch if hull bow at +Z. Deck bow at −Z: fix with rotateY(π): (x,y,z)→(x cosπ + z sinπ? R_y(π): x' = −x, z' = −z) → bow at +2.2 ✓ normal (0,1,0) unchanged ✓. Good: deckGeo.rotateX(-Math.PI/2); deckGeo.rotateY(Math.PI);

Hull after rotateX(π/2): bow (0,2.2,0) → y' = 2.2*cos90 − 0 = 0? formula y' = y cosθ − z sinθ, θ=π/2: y' = −z = 0; z' = y sinθ + z cosθ = y = 2.2 ✓ bow +Z ✓ normal of extrude face (0,0,1) → y' = −1 → (0,−1,0) faces down but it's inside hull bottom — invisible; material side default FrontSide means bottom face not visible from above, sides visible ✓ fine. Deck covers top.

Hull z bottom −1.07..(bevel) y; with boat y = water+0.15, bottom at ≈ −0.92 under water ✓ looks right. Deck at 0.15+0.235 ≈ 0.385.

Shape for hull:

```ts
const hullShape = new THREE.Shape();
hullShape.moveTo(0, 2.15);
hullShape.quadraticCurveTo(1.05, 1.35, 1.02, -0.35);
hullShape.quadraticCurveTo(1.0, -1.55, 0.62, -1.95);
hullShape.lineTo(-0.62, -1.95);
hullShape.quadraticCurveTo(-1.0, -1.55, -1.02, -0.35);
hullShape.quadraticCurveTo(-1.05, 1.35, 0, 2.15);
```

Extrude depth 0.8, bevelThickness 0.22, bevelSize 0.2, bevelSegments 3, steps 1, curveSegments 12.

ExtrudeGeometry material array? single material fine.

Deck shape = hullShape scaled 0.9: create scaled copy via new Shape with transformed points — simpler: deckMesh.scale.set(0.88, 1, 0.88)? ShapeGeometry lies in XY then rotated; scale x and z: deck mesh scale.set(0.9, 1, 0.9) ✓.

Stern name etc done.

Boat parts positions (deck local y≈0 relative group at water):
Group children:
- hullMesh at y = 0.22? hull geometry spans y −(0.8+0.22)..+0.22 after rotate; place hullMesh at y=0 → hull bottom −1.02, top 0.22. Deck mesh at y = 0.235. Cabin center y = 0.24+0.28 = 0.52. Roof y = 0.86. Mast center y = 0.24+1.55=1.79 (height 3.1). Boom y=1.02, z=−0.35? boom along z from mast (0.35) aft: boom center z = 0.35−0.85=−0.5, length 1.8. Sail main: at z=0.35, extends aft 1.55, from y 1.02 to 3.0 — but mast only 3.1 tall ✓ head 2.95.

Main sail shape: moveTo(0,0) → (0, 1.95) → (-1.6, 0.12)? In local sail plane XY with x→ world z after rotation.y=π/2 (local +x maps to world −z ✓ aft). Position sail at (0.04, 1.0, 0.35). Shape: (0,0.05),(0,1.95),(1.62,0.18). rotation.y = π/2. castShadow. Material DoubleSide cream.

Jib: shape (0,0.1),(0,1.75),(1.5,0.32), rotation.y = −π/2 → local +x → world +z ✓ bow. Position (0.04, 1.0, 0.36). Slight smaller.

Flag: small triangle at y 3.3: Shape (0,0),(0.42,0.09),(0,0.18) at mast top, rotation.y set each frame? just static double-sided red; animate rotation.z flap small — rotation about mast axis... rotation.y wiggle fine.

Rubrail? skip.

OK rocks in water near shore? one rock at shoreline maybe: place rocks with center distance 8..16; those at >12 half-submerged — fine, looks natural.

Boat anchor point (12,14) radius 18.4: shoreline in that direction ~ toward (0.67,0.79): h direction bumps (7.2? bump2 at (-6.5,4.5) no; bump1 (5.5,-3.5) no) → shoreline ~13.7; boat at 18.4 in water depth h(18.4): base=1-18.4/19=0.0316, pow^1.7 ≈ e^{1.7*ln0.0316}=e^{1.7*(-3.455)}=e^{-5.87}=0.00196*9.2≈0.018 → minus 1.35 → ≈ −1.33, plus bumps 0 → water depth ~1.3m under boat plus waves ✓.

Palms get shadows on island from sun ✓ (island receiveShadow; leaves/trunks/rocks/cabin cast).

One more requirement: "A large water surface (at least 400 x 400...)" ✓ 400×400. "specular highlight from sun" ✓. "foam near crests or near the shore is a plus" ✓ both. "normals from the waves" ✓ analytic. "deep/shallow color, Fresnel reflection of the sky" ✓.

"scene.fog that blends the far ocean into the horizon" ✓ manual in shader + scene.fog for island/rocks.

"ACESFilmic (or AgX)" ✓ ACESFilmic. "sRGB output" ✓ outputColorSpace.

"shadow camera that covers the island and the boat" — island extent 19 + boat at 21 → half-extent needed ~ 22; set ±40 ✓ covers. Shadow map 2048 ≤ 2048 ✓.

Ocean grid 256×256 ✓ ≤256.

Ready flag set after first render ✓.

Alright, also the `__ocean.time()` returns waveTime — set waveTime each frame; initial 0 before first frame (fine).

Potential TS pitfalls:
- `const lp = leafGeo.attributes.position as THREE.BufferAttribute;` ✓
- `(window as any).__boat = boat;` etc.
- InstancedMesh setColorAt before adding to scene fine.
- `leaves.instanceColor!.needsUpdate = true;` — after setColorAt, instanceColor is InstancedBufferAttribute; typed as InstancedBufferAttribute | null → use if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true.

- Sky uniforms access: `const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;` then set values.

- renderer.setAnimationLoop callback arrow.

- OrbitControls: enableDamping, dampingFactor 0.06, maxPolarAngle Math.PI * 0.46, minDistance 18, maxDistance 120, enablePan false? keep pan but fine; autoRotate false. Target (0,2,0).

- Not calling controls.update needed per frame with damping — yes call each frame.

Body style: margin 0; canvas block; overflow hidden; also `document.body.style.setProperty('background', '#000')`? fine.

Let me now also double check island vertex color loop:

```ts
const geo = new THREE.PlaneGeometry(64, 64, 120, 120);
geo.rotateX(-Math.PI / 2);
const pos = geo.attributes.position as THREE.BufferAttribute;
const colors = new Float32Array(pos.count * 3);
const e = 0.35;
for (let i = 0; i < pos.count; i++) {
  const x = pos.getX(i), z = pos.getZ(i);
  const h = islandHeight(x, z);
  pos.setY(i, h);
  const dhx = (islandHeight(x + e, z) - islandHeight(x - e, z)) / (2 * e);
  const dhz = (islandHeight(x, z + e) - islandHeight(x, z - e)) / (2 * e);
  const grad = Math.hypot(dhx, dhz);
  const j = hash2(x * 3.1, z * 3.1);       // jitter
  const j2 = hash2(x * 0.9 + 13.7, z * 0.9 + 7.3);
  // sand <-> grass
  const gMix = smoothstepJs(0.7, 1.5, h + (j - 0.5) * 0.6);
  const grassCol = tmpA.copy(grassA).lerp(grassB, j2);
  let c = tmpB.copy(sandC).lerp(grassCol, gMix);
  const rockAmt = Math.max(smoothstepJs(4.2, 5.9, h + (j - 0.5) * 1.2), smoothstepJs(0.9, 1.45, grad));
  c = tmpB2.copy(c).lerp(rockC, rockAmt); // need more temps
  // underwater sand tint darker
  if (h < 0.4) { c.lerp(underwater, smoothstepJs(0.4, -1.2, h)); } // smoothstep reversed issue -> use 1 - smooth(...)
  colors[i*3] = c.r; colors[i*3+1] = c.g; colors[i*3+2] = c.b;
}
```

Write smoothstepJs handling arbitrary order? Just define smooth(a,b,x) requiring a<b and use explicitly; for inverted use 1 - smooth(a,b,x). Fine with temp colors declared outside loop.

underwater color #b7a77a? sand darker bluish: #8f9070? Use Color 0x9a8f6e linear converted.

Sand color #d8c48d, grassA #5d8a3f, grassB #40682f, rock #6e6a63.

Peak check with noise at center: islandHeight(0,0): base pow(1,1.7)*9.2 = 9.2; bump1: d( (0,0)-(5.5,-3.5) ) = 6.52 → pow(max(0,1-6.52/11),2.1)*3.2 = pow(0.407,2.1)= e^{2.1*ln0.407}= e^{2.1*(-0.899)}= e^{-1.888}=0.1517*3.2 = 0.486; bump2: d=8.06 → 1-0.806=0.194; pow(0.194,2.1)= e^{2.1*(-1.638)}=e^{-3.44}=0.0321*2.6=0.0835; noise sin/cos terms: 0.7*sin(1.3)*cos(0.8) ≈ 0.7*0.9636*0.6967 ≈ 0.47; second: 0.25*sin(4)*sin(2) = 0.25*(-0.7568)*(0.9093) = -0.172. Sum: 9.2+0.486+0.084+0.47-0.17 ≈ 10.07 −1.35 ≈ 8.7 ✓ peak ~8.7 units, within 5–15 ✓.

Island top: grass/rock? h=8.7 > rock threshold → rocky peak, good look.

Palm spots heights: (5.5,1.5): compute roughly: d=5.7, base=1-5.7/19=0.7, pow(0.7,1.7)=e^{1.7*(-0.357)}=e^{-0.607}=0.545*9.2=5.01; bump1: dist from (5.5,-3.5) = 5.0 → 1-5/11=0.545; pow(0.545,2.1)=e^{2.1*(-0.606)}=e^{-1.273}=0.28*3.2=0.9; noise ±0.5 → ~5.3-1.35 ≈ 4.0 ✓ grass. (-4.5,4.5): d=6.36, base pow(0.665,1.7)= e^{1.7*(-0.408)}=e^{-0.694}=0.5*9.2=4.6; bump2: dist from (-6.5,4.5)=2.0 → pow(0.8,2.1)=e^{2.1*(-0.223)}=0.625*2.6=1.63; → ~5.2-1.35≈3.9 ✓. (7.2,-3.2): bump1 dist 1.7 → pow(0.845,2.1)= e^{2.1*(-0.168)}=e^{-0.353}=0.70*3.2=2.25; d=7.87 base pow(0.586,1.7)=e^{1.7*(-0.535)}=e^{-0.91}=0.403*9.2=3.7; ≈5.3-1.35≈4.0 ✓. (-6.2,-3.5): d=7.1 base pow(0.626,1.7)=e^{-0.79}=0.454*9.2=4.17; bump2 dist (0.3,8) = 8.0 → pow(0.2,2.1)=0.034*2.6=0.09; ≈4.4-1.35=3.0 ✓. (1.2,6.2): d=6.3 → similar 4.7; bumps ~ bump2 dist (1.2+6.5=7.7, 6.2-4.5=1.7)→7.9→pow(0.21,2.1)≈0.036*2.6≈0.09; ≈4.6-1.35≈3.3 ✓. (-1.8,-6.2): d=6.45, base pow(0.66,1.7)≈e^{1.7*(-0.416)}=0.493*9.2=4.53; bumps small ≈ −1.35 → 3.2 ✓. (3.4,-5.0): bump1 dist (2.1,1.5)=2.58 → pow(0.765,2.1)= e^{2.1*(-0.267)}=e^{-0.56}=0.571*3.2=1.83; d=6.4 → 4.5 → ≈ 5.0 ✓ grass. All good.

Leaves instance counts fine.

Trunk lean: tips may extend; leaf crown at lean offset — fine.

Also add slight rotation to trunk mesh random yaw — bend already radial via leanDir. ✓

Rock positions: use rand: angle rand*2π, radius 4+rand*11; h=islandHeight; if h< -0.5 skip or clamp y.

Everything set. Now write the final code carefully.

Also double check ExtrudeGeometry UV/normals fine for standard material — yes.

One concern: `hullGeo.rotateX(Math.PI / 2)` rotates normals properly ✓ computeVertexNormals not needed.

Boat deck ShapeGeometry normals after two rotations ✓ computed automatically.

Boat sail material: MeshStandardMaterial({ color: 0xf2ecdc, roughness: 0.85, side: THREE.DoubleSide, emissive: 0x22201a? slight emissive no }).

Windows on cabin? Add thin dark box windows: BoxGeometry(1.36, 0.18, 1.26) dark at y 0.55 — a dark band around cabin = windows. Nice cheap. color 0x2b3a42, roughness 0.4 metalness 0.3.

Boat name text? no.

Now write ocean material and ensure `side: THREE.FrontSide` default ✓ visible from above.

Add `logarithmicDepthBuffer`? no.

Final check on exposure values: ACES exposure 0.72 with sky — Sky shader outputs HDR; typical examples use 0.5-0.7 for sky + turbidity. Fine.

sun intensity 2.4 gives good shading on island.

I think the code is solid. Write it.

One more check — `import { Sky } from 'three/addons/objects/Sky.js';` exports class Sky extends Mesh. ✓ `sky.material` typed as ShaderMaterial? In three types, Sky material: ShaderMaterial. uniforms indexable ✓.

OrbitControls import path 'three/addons/controls/OrbitControls.js' ✓.

Write final answer: single ```ts block, no extra prose? "Reply with a single ```ts code block and nothing else." So output only code block.