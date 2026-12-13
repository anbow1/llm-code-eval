Let me plan carefully.

We need a single TS file, strict compilation, no external assets.

Key features:
- Renderer, scene, camera at (35,12,35) looking at (0,2,0).
- Ocean: PlaneGeometry 400x400 with <=256x256 segments, ShaderMaterial with Gerstner waves, JS heightAt matching.
- Boat group at ~(12,0,14), 4 units long, follows waves with pitch/roll.
- Island procedural, 30-50 units across, peak 5-15 units, vertex colors, receives shadows.
- 5+ palm trees, trunk curved, crown of leaves all in ONE InstancedMesh with >=30 instances, swayed by updating matrices each frame.
- Sky: use Sky addon or gradient dome. Sky addon from three/addons/objects/Sky.js. That's fine (no external assets — it's code). Should be okay.
- DirectionalLight sun matching sky sun direction, shadows, expose __sun.
- Hemisphere/ambient fill.
- Fog, ACESFilmic tone mapping, sRGB output.
- Expose __scene, __camera, __renderer, __ready, __ocean, __boat, __island, __leaves, __sun.

Let me write the ocean shader carefully.

Wave function: sum of Gerstner-ish sine waves. To keep it simple and match JS exactly, use sine waves only (no horizontal displacement) or Gerstner with horizontal shift ignored. Simpler: sine waves with directional displacement.

Define waves array:

```
const WAVES = [
  { dir: [1.0, 0.3], wavelength: 24, amplitude: 0.55, speed: 1.2 },
  { dir: [-0.6, 1.0], wavelength: 16, amplitude: 0.4, speed: 1.6 },
  { dir: [0.4, -0.9], wavelength: 9, amplitude: 0.25, speed: 2.2 },
  { dir: [0.9, 0.8], wavelength: 5.5, amplitude: 0.16, speed: 3.0 },
]
```

Crest-to-trough: total amplitude sum = 0.55+0.4+0.25+0.16 = 1.36, so crest-to-trough ~2.7. Hmm, spec says crest-to-trough height about 0.5 to 2 units. So amplitude sum ~0.5-1.0 gives crest-to-trough 1-2. Let's use total amplitude ~0.9 → crest-to-trough 1.8. Good: amplitudes 0.45, 0.28, 0.15, 0.08 = 0.96 → 1.92 crest-to-trough. But waves don't all peak simultaneously; typically smaller. Fine, it's within range.

Actually to be clearly visible, ~1.5 across. Let's do amplitudes 0.4, 0.25, 0.14, 0.08 → sum 0.87.

Wave formula: height = Σ A_i * sin(k_i · (dir_i · p) * ... - ω t + φ). With wave number k = 2π/λ, ω = k * speed factor. Let's define phase = dot(p, dirNormalized) * k - ω*t + phase0.

Let's use:

```
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  for each wave:
    float k = 6.2831853 / wavelength;
    float dirDot = dot(p, normalizedDir);
    h += amplitude * sin(dirDot * k - speed * k * t + phase);
}
```
Hmm ω = speed*k where speed is wave celerity-ish. Let's simply define ω = speed (rad/s) directly for control. Actually for realistic deep-water dispersion, ω = sqrt(g k). With k=2π/24=0.2618, ω=sqrt(9.8*0.2618)=1.6. Fine. Let's just use precomputed angular speeds.

I'll define JS constants and mirror them in GLSL string with a define block generated from a template literal — best to generate the GLSL wave function from the JS array so they match exactly. That guarantees heightAt matches shader.

Let me build:

```ts
type Wave = { dirX: number; dirZ: number; wavelength: number; amplitude: number; speed: number; phase: number };
const WAVES: Wave[] = [...];
```
Then generate GLSL:

```ts
const waveGLSL = WAVES.map(w => {
  const k = (2*Math.PI)/w.wavelength;
  const omega = w.speed * k; // or sqrt(g*k)
  return `h += ${w.amplitude.toFixed(6)} * sin((${w.dirX.toFixed(6)} * p.x + ${w.dirZ.toFixed(6)} * p.y) * ${k.toFixed(6)} - ${omega.toFixed(6)} * t + ${w.phase.toFixed(6)});`;
}).join('\n');
```
Careful with float precision; use toFixed(8). Since GLSL float is 32-bit, that's fine.

But also need to compute normals in shader. Analytic derivative: dh/dx = Σ A * cos(...) * k * dirX. Similarly dz. Then normal = normalize(vec3(-dhdx, 1, -dhdz)). Actually the gradient of the height field.

But careful: the shader computes normals in the vertex shader from the derivative of the wave sum, using the displaced position... We can compute analytically in the vertex shader and pass to fragment. That's cleaner and matches heightAt.

Actually with only a 256x256 grid over 400 units, the grid spacing is 1.5625 units. Small waves (wavelength 5.5) would alias. Maybe use better: reduce high-frequency amplitude since displacement in vertex is limited by grid resolution. Alternatively use fragment-level detail: compute normal in vertex + add small-scale normal perturbation in fragment with a procedural noise. That's nice for quality.

Let's do: vertex shader displaces using wave sum, computes analytic normal from the same sum. Fragment shader computes base normal from vertex normals plus a small fine-scale normal perturbation from procedural sine noise? But if we use vertex normals interpolated, small waves would be smoothed. Better also compute a fragment-level derivative of higher-frequency waves using the world position. Hmm but then that would mismatch the actual geometry. It's common though.

Simpler approach: compute normal in the fragment shader analytically from world position (full wave derivative including all waves) which gives crisp per-pixel normals even if the geometry displacement is coarse. Since heightAt uses the full sum, the fragment normal matches the analytic wave field. The vertical displacement in the vertex shader includes all waves; the coarse grid may alias but fine. Actually the highest-frequency waves with amplitude 0.08 and wavelength 5.5 aliasing over 1.56 unit grid — the wave period 5.5 units is ~3.5 grid cells, that's OK-ish.

Let's do fragment-shader analytic normal, and add small "chop" detail noise. Keep it deterministic — use sin functions, no textures.

Ocean fragment shading:
- Fresnel with sky color: use view direction and normal. Compute fresnel = pow(1 - dot(N, V), 5) with a base like 0.02.
- reflection color: approximate sky gradient based on reflect direction's y.
- deep water color dark teal, shallow brighter.
- specular: Blinn-Phong with sun direction, ~pow(dot(N, H), 200) * sunColor * intensity.
- foam near crests: where height > threshold, mix white; also near shore (distance-based using island height?) — can add foam where the water surface is near the island slope: compute using distance from origin. Let's pass a function: foam where radius < some value and wave crest high. Simpler: foam factor = smoothstep on normalized height above 0.7*maxAmp, plus shore foam ring around island radius.

To make it look good, add sun glitter, subsurface scattering-ish by mixing in the direction of light.

Fog: apply fog in the shader manually: mix with fog color based on distance. Since material is ShaderMaterial with fog: true? ShaderMaterial supports fog if we include fog chunks. Simpler: manually compute fog in fragment using vWorldPos distance. Use scene.fog color and camera position. Let's include fog uniforms ourselves.

Actually easier: use `material.fog = true` and include the three fog chunks (#include <fog_pars_vertex> etc.) — but then need to write vFogDepth. Manual is fine and simpler: uniform vec3 fogColor; uniform float fogNear/fogFar. But scene.fog is a Fog object; let's create THREE.Fog(color, 60, 400) and pass uniforms.

Hmm, fog blending far ocean into horizon: fog color should match horizon sky color.

Sky: use Sky addon. It's a big sphere shader. Sun position: set sun elevation/azimuth. Then DirectionalLight positioned along the same direction. Compute sun direction vector from elevation & azimuth matching Sky's convention.

Sky addon's sun position: In three's Sky example, they do:
```
const phi = MathUtils.degToRad(90 - elevation);
const theta = MathUtils.degToRad(azimuth);
sun.setFromSphericalCoords(1, phi, theta);
sky.material.uniforms['sunPosition'].value.copy(sun);
```
So sun direction vector = from spherical coords (radius 1, phi = polar from +Y, theta = azimuth). DirectionalLight position = sunDir * distance, target at origin.

Sky addon renders a mesh with a huge scale (e.g., 450). It's inside the scene, and its material is a ShaderMaterial with side BackSide. Fine. Note that Sky addon uses tone mapping? The Sky shader outputs linear-ish values; with ACESFilmic tone mapping it should look fine. The Sky's material has `toneMapped`? In the example they set renderer.toneMapping = ACESFilmicToneMapping and exposure. Sky shader includes tonemapping_fragment? Let me recall: three/addons/objects/Sky.js fragment shader includes `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` in newer versions. Yes, I believe recent Sky.js includes tone mapping and colorspace chunks. Good.

But careful with fog: Sky material doesn't have fog, so it's fine.

Alternatively, I write my own gradient sky dome shader — more control and avoids uncertainty about the addon's exact contents. But the task says gradient sky dome or Sky addon. Using Sky addon is allowed and simpler visually. Risk: the addon exists in three's examples. Yes 'three/addons/objects/Sky.js' exists.

Hmm, but the version matters: the import map. The task says addons from 'three/addons/...'. So presumably importmap configured. I'll use Sky addon.

However, if Sky's material doesn't include tone mapping chunk in some version, the sky may be too bright with ACES... Actually ACES tone mapping on raw sky values is standard in the three.js example (webgl_shaders_sky uses renderer.toneMapping = ACESFilmicToneMapping and exposure 0.5). So fine.

Let's choose sun elevation ~ 18 degrees for a warm late-afternoon look? Elevation 25°, azimuth 135°. Warm light. Let's do elevation 22, azimuth 140. Hmm, need the sun visible in the camera view? Camera at (35,12,35) looking at origin — view direction is (-35,-10,-35) normalized, so looking toward -x,-z. Sun with azimuth 140°... Let's compute: theta = azimuth deg in radians, spherical: x = sin(phi)*sin(theta), y = cos(phi), z = sin(phi)*cos(theta). phi = 90 - elevation. With elevation 20: phi = 70°, sin(phi)=0.94. azimuth theta: for sun in front of camera (toward -x, -z from camera), sunDir should be... The sun is at direction sunDir from origin; camera looks from +x+z toward origin, so it sees the (-x,-z) hemisphere. For sun to be visible, sunDir should have negative x and negative z components. theta such that sin(theta) < 0 and cos(theta) < 0 → theta between 180 and 270. Let's use azimuth 225 → sin(225°) = -0.707, cos = -0.707. So sunDir = (-0.66, 0.94*... wait y = cos(phi) = cos70 = 0.342). sunDir = (0.94*(-0.707), 0.342, 0.94*(-0.707)) = (-0.665, 0.342, -0.665). Good, sun visible in front-left of camera view. Nice.

Sun elevation 20° gives warm golden light. Maybe elevation 25 for brighter. Let's use 22.

DirectionalLight position = sunDir * 100 → (-66.5, 34.2, -66.5). Shadow camera covering island (radius 25) and boat (at 12,14). Shadow camera ortho with left/right ±60, near 1, far 300? Light at distance 100 from origin; shadow camera positioned there looking at origin. Ortho size ±60 covers island and boat. mapSize 2048.

Shadow bias to avoid acne: -0.0005, normalBias 0.02.

Island: procedural mesh. Let's create a mesh from a grid or from a radial displacement on a plane? Better: use PlaneGeometry(60,60, 96,96) rotated -PI/2, and displace y based on radial function: height = peak * exp(-(r/R)^2) style, plus noise. Then vertex colors by height: sand near 0, grass above, rock at top. Also below water — the island slopes into the sea; parts below y=0 will be under the water surface (visible through the water since water is transparent? Our ocean is opaque-ish. Could keep water opaque and island parts below water hidden. But the shore foam etc.)

Hmm, the ocean is opaque; island edges below 0 will be hidden. Fine. Actually if ocean is opaque, sand at the waterline reads as beach. Let's make ocean slightly transparent? Transparency with a ShaderMaterial requires proper sorting; simpler to keep opaque and have shore foam ring in the ocean shader.

Island shape: radius ~22, peak 9. Height function:

```
h(r) = peak * pow(1 - r/R, 2)?? 
```
Better: h = peak * (1 - smoothstep(0, R, r)) with a plateau? Let's do:

```
const t = clamp(r / R, 0, 1);
h = peak * (1 - t*t) * ... 
```
Hmm we want it to slope into the sea and reach below 0 near the edge. Let's do:

```
h = peak * cos(t * PI/2)^2? 
```
At t=0 → peak; at t=1 → 0. To go below water, subtract: h = peak * (1 - t^2) - 1.5 * smoothstep(0.7,1,t)? Simpler: h = peak * exp(-(r/σ)^2) - 1.2 * t? Let's craft:

```
let h = peak * Math.pow(Math.max(0, 1 - t*t), 1.5) - 1.6 * t*t*t;  // gives negative at edge
```
At t=1: -1.6. At t=0: peak. Good. Then add noise for detail, using deterministic pseudo-noise (sin-based hash). Must not use random each run? Random is fine but determinism doesn't matter. Use a seeded value noise function.

Let me write a simple value noise with hash based on sin: 

```ts
function hash(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
```
And smooth interpolation for fbm.

Island geometry: use a PlaneGeometry(70,70,128,128) rotated flat, then displace vertices with height function of (x,z) and set vertex colors. Also compute normals via computeVertexNormals.

But a plane covering 70x70 with radius edge — at corners r up to 49, height -1.6. Those below water are hidden. Good.

Actually the island should be 30-50 units across. Diameter ~44 → R=22. Peak ~9.

Vertex color assignment based on height and slope:
- h < 0.6: sand (light tan)
- 0.6 < h < 3: mix sand→grass
- higher: grass→rock dark
Also add noise variance.

Use MeshStandardMaterial with vertexColors: true, roughness 0.9. Receive shadow: castShadow and receiveShadow true. Island receiving shadows — yes.

But wait: palms should be on the island at appropriate heights. Place palms at radius between 6 and 16 with height from island function. Good.

Palm trees: trunk curved — use TubeGeometry along a CatmullRomCurve3, or a cylinder bent... Simplest: build a curve and TubeGeometry. Each palm is a Group with trunk mesh and leaves? The leaves must all be in ONE InstancedMesh. Trunks can be separate meshes (or also instanced, but requirement only leaves). Let's make trunks as individual meshes in the island group (or a palm group). 6 palms, each trunk a TubeGeometry. Fine.

Leaves: each palm has e.g. 8 leaves → 6 palms * 8 = 48 instances ≥ 30. Each leaf instance is a single leaf shape geometry (a flattened elongated shape) placed at the palm crown with rotation around the trunk top, drooping downward.

Leaf geometry: create a shape — use a custom BufferGeometry: a tapered blade. Could use a simple PlaneGeometry(0.28, 2.2, 1, 4)? Then bend it. Or build a custom geometry with vertices forming a leaf outline in the XY plane, extending along +X maybe. Let's define leaf pointing along +X with length L=2.2, width varying, drooping in -Y as it extends. Build as a strip of quads along X, with y = -droop * (x/L)^2, and width tapering.

Let me build:

```
function makeLeafGeometry(): THREE.BufferGeometry
```
Segments n=8 along length. For i in 0..n: x = (i/n)*L; y = -0.9*(x/L)^2 * L? Let's set droop = 0.55 * (t^2) * L maybe. And width w = 0.35 * Math.sin(Math.PI * t)^0.7? Tapered: widest in the middle. Actually palm leaf is widest near the base-middle. Use w = 0.32 * Math.sin(Math.PI * t^0.8) with a bit of narrowing at tip.

Vertices: for each segment i, two vertices at y offsets ±w/2? But the leaf should be a flat blade with width across z. Let's orient: leaf extends along +X, bends downward in Y, width along Z. So vertices: (x, y, z=±w). Also we want slight V shape? Keep it simple.

Triangles between consecutive segments. Also add a midrib? Skip.

Also add slight curl: z offset? No.

Add uv for possible color variation? Not needed; use MeshStandardMaterial with vertexColors or just a green color, doubleSide.

For the instanced leaves, we need to set matrices each frame with sway. Each instance has a base transform: position at crown of its palm, rotation around Y by angle, plus tilt down, plus scale. Sway: rotate around... simplest — add a small oscillation to the rotation about the local axis? Easy approach: compose matrix = T(position) * R_y(angle + swayAngle) * R_x(tilt) * S(scale) with swayAngle varying per instance with time and phase offset. That makes leaves flutter around the crown. Good enough and cheap.

But rotating around the palm crown: the leaf geometry starts at origin and extends +X, so rotating about Y at the pivot (leaf base) rotates the whole leaf — correct since geometry starts at origin.

Also a vertical wobble: tilt angle oscillates.

So per instance we compute matrix with Euler: make quaternion from Euler (order 'YXZ'), then matrix.compose(pos, quat, scale). Use a dummy Object3D.

Number of instances: 6 palms × 9 leaves = 54. Allocate InstancedMesh count = palms*leaves.

Wait — the requirement: "Draw ALL leaves of all palms as ONE InstancedMesh with at least 30 instances". Yes.

Also palm crowns need to be at heights from islandHeight function plus trunk height.

Trunk: curved — use TubeGeometry with CatmullRomCurve3 from base to top with slight lean. Radius tapering: TubeGeometry has constant radius. Could use a lathe or custom geometry with tapering. Simpler: build custom trunk geometry by sweeping rings along the curve with decreasing radius. Let's write a function makeTrunkGeometry(curvePoints) creating a tube with tapered radius manually. That's some code but fine.

Actually simpler: use TubeGeometry with radius 0.18, and additional segments. The taper is nice but not required. Let's do custom tapered tube — not too hard.

Implementation:

```ts
function makeTaperedTube(points: THREE.Vector3[], radii: number[], radialSegments = 8): THREE.BufferGeometry {
  // sample a CatmullRom curve
}
```
Use curve.getPoints(N). For each sample point compute tangent via curve.getTangentAt(u). Build a frame: use Frenet frames from curve.computeFrenetFrames(N, false). That gives normals & binormals. Then ring vertices: p + radius*(cos*n + sin*b). Build indices. Compute normals via computeVertexNormals.

Good.

For the boat: group with hull, deck/cabin, mast, sail. Use primitives: hull as a box scaled? Let's make hull a shape: use a BoxGeometry tapered? Simpler: hull = a BoxGeometry(1.4, 0.6, 4) with an additional bow? Or use ExtrudeGeometry of a boat-shaped 2D profile. Hmm.

Simplest good-looking: hull from a "boat" shape: use a scaled sphere? Let's do:
- Hull: BoxGeometry(1.3, 0.55, 3.6) rotated nothing, positioned y=0.1, with a slight taper achieved by using a CustomGeometry? A box hull reads fine at this scale. Maybe better: use a lathe/extrude. Let's use `ExtrudeGeometry` with a boat deck shape (2D outline) extruded downward. Eh.

Alternative: hull = a CylinderGeometry with 4 radial segments? no.

Let's make hull out of a rounded shape: use `new THREE.BoxGeometry(1.2, 0.5, 3.6, 1,1,1)` and then manually modify vertices to taper the bow? Too fiddly.

I'll use ExtrudeGeometry: define a shape in the XZ plane representing the deck outline (a pointed bow), extrude along Y? ExtrudeGeometry extrudes along Z. So define shape in XY plane as the hull's side profile? Hmm.

Approach: create hull as a Shape in top view (x = across, y = along length), extrude depth 0.55 (which becomes Z), then rotate so extrude axis becomes vertical. Actually if we define shape in XY where x is width and y is length, extruding gives depth in Z = height. Then rotate the geometry -90° about X so that length y→z, depth z→y. Hmm rotation maps. Let's do: geometry.rotateX(-Math.PI/2) maps (x,y,z) → (x, z, -y)? rotateX(-90°): y' = y cos(-90) - z sin(-90) = z... Let me compute: rotation about X by angle a: y' = y cos a - z sin a, z' = y sin a + z cos a. a = -π/2: cos=0, sin=-1. y' = z, z' = -y. So (x,y,z) → (x, z, -y). So the shape's y (length) becomes -z; the extrusion depth z becomes height y. That works: hull lies in XZ plane with height from 0 to depth.

Shape: top-view outline of a boat: width ±0.6, length from -1.8 (stern) to 2.0 (bow point). Use a polygon:
points: (-0.55, -1.8), (0.55, -1.8), (0.62, 0.4), (0.0, 2.0) ... need closed path with curves. Let's use Shape with moveTo/lineTo/quadraticCurveTo for a nice hull outline.

That gives a hull with vertical sides though. Fine. Add a bevel? ExtrudeGeometry with bevelEnabled false. To make it look like a hull, we can also add a separate keel/waterline? Keep it simple.

Actually, better idea: hull shape from a lathe? Nah.

Let's do:
```ts
const hullShape = new THREE.Shape();
hullShape.moveTo(-0.55, -1.9);
hullShape.lineTo(0.55, -1.9);
hullShape.quadraticCurveTo(0.75, -1.9, 0.68, -0.6);
hullShape.quadraticCurveTo(0.62, 0.9, 0.0, 2.0);
hullShape.quadraticCurveTo(-0.62, 0.9, -0.68, -0.6);
hullShape.quadraticCurveTo(-0.75, -1.9, -0.55, -1.9);
```
Hmm quadraticCurveTo(cpX, cpY, x, y). Fine.

Extrude with depth 0.5, bevelEnabled true with bevelThickness 0.12, bevelSize 0.1, bevelSegments 2 — gives a rounded hull, nicer. But bevel expands outward; ok.

Then rotateX(-PI/2) and translate so that the hull's bottom is at y≈-0.25 relative to group. Water line: boat sits with hull partially submerged. The group origin should be at the water surface; hull bottom below. Let's set group offset +0.4 when placing (constant offset). Requirement: y = heightAt + constant offset.

Let's have the boat group's local origin at waterline-ish: hull spans y from -0.3 to +0.3 (after extrude depth 0.5 + bevel). Deck on top at y=0.35, cabin, mast up to 2.8, sail.

Boat length ~4 units: from -1.9 to 2.0 → 3.9. 

Meshes: hull (extrude), deck (box or plane), cabin (box), mast (cylinder), sail (plane / shape). That's ≥3 meshes. All castShadow.

Sail: use a Shape with a curved luff and extrude? Or PlaneGeometry(1.0, 2.2) with slight curvature — use PlaneGeometry with segments and bend. Let's use a triangle-ish shape: Shape path forming a sail (like a triangle with curved edge), extruded thin (0.02). Or simpler: PlaneGeometry(1.2, 2.4, 4, 8) positioned between mast and boom, and bent by modifying vertices: z += sin curvature. Nice.

Position the boat group at (12, 0, 14) roughly, drifting slowly within 25 units of origin. Let's do slow drift: x = 12 + 3*sin(t*0.05), z = 14 + 3*cos(t*0.07). Both stay under 25. Good.

Boat pitch/roll: sample heights:
- front at (x, z + 1.9) local along heading? Simplify: sample at world (x, z+2), (x, z-2), (x+2, z), (x-2, z).
- pitch = atan2(hFront - hBack, 4) → rotation about X axis. With the boat's forward direction along +z. Rotating about X: positive rotation about X tilts +z downward? Rotation about X by angle a: point (0,0,z) → (0, -z sin a? ) y' = y cos a - z sin a → with y=0, y' = -z sin a. So positive a makes +z go down. So if front (z+) is higher than back, we want front up → negative rotation. pitch = -(hFront - hBack)/4 roughly (use atan2). Let's set rotation.x = Math.atan2(hBack - hFront, 4)? Let's derive: we want the boat's +z end to be at height hFront relative to center. rotation.x = a gives y at z=+2 equal to -2 sin a. So hFront - hCenter ≈ -2 sin a → sin a = -(hFront-hCenter)/2 → a = asin(-(hFront-hCenter)/2). Fine; use atan2 for stability: a = Math.atan2(hCenter - hFront, 2)? With small angles ok.

Similarly roll about Z: rotation about Z by angle b: point (x,0,0) → (x cos b, x sin b, 0). So starboard (+x) goes up with positive b. So b = atan2(hRight - hLeft, 2)? Where hRight is height at x+2. Then +x end raised by... y at x=+2 is 2 sin b, so sin b = (hRight - hCenter)/2. Good.

We'll apply rotation order: group.rotation.set(pitch, yaw, roll, 'YXZ') where yaw is fixed heading maybe slowly rotating. Use Euler order 'YXZ' so yaw applied first. Fine.

Also the boat's y = heightAt(x,z,t) + 0.35 (constant offset) - some submerge. Actually the hull center should be near waterline. If group origin at waterline and hull bottom at -0.3, that's slightly submerged. Good. Set y = h + 0.0? Requirement says plus a constant offset. Use +0.2 maybe. Let's do y = h + 0.25.

Hmm, but sampling heights at ±2 which is beyond the hull length slightly; fine.

Ocean wave time: shader uses uniform uTime = elapsed. `__ocean.time()` returns that same value. So keep a variable `waveTime` updated each frame as elapsed seconds (accumulate delta). Then shader uniform = waveTime. And time() returns waveTime. 

heightAt(x, z, t): computes sum of sine waves exactly as GLSL. Note the shader displaces using the *undisplaced* position p = position.xz in local plane coordinates. The plane geometry is 400x400 centered at origin, and we don't rotate? PlaneGeometry lies in XY plane by default; we rotate -PI/2 to lie in XZ. Then position attribute x,y become world x and -z? Hmm. Better to handle in the vertex shader: we can pass the original position and compute world coordinates.

Simpler: create PlaneGeometry(400,400,N,N) and rotate it by rotateX(-Math.PI/2) on the geometry itself (geometry.rotateX(-Math.PI/2)). Then position attribute holds world-space x and z (with z = -original y). Then in the vertex shader, p = position.xz gives world coordinates directly. 

Then in the shader: `vec2 p = position.xz;` compute h, set `transformed.y += h`. And pass world position to fragment.

Note that the ocean mesh is at origin with no rotation, so the local coordinates equal world coords. Good.

Fog: compute in fragment using vWorldPos and cameraPosition (three provides uniform `cameraPosition` in shaders automatically? For ShaderMaterial, `cameraPosition` is a built-in uniform provided by three (yes, cameraPosition is defined in the default uniforms). Actually three injects `cameraPosition` into all shaders via the built-in uniforms list? Yes: `cameraPosition` is included in WebGLRenderer's common uniforms ("cameraPosition"). It's available in ShaderMaterial too. Hmm, I recall that "cameraPosition" is part of the default vertex shader chunk uniform declarations... Let me recall: In three.js, `cameraPosition` uniform is set in refreshUniformsCommon? No. Let's check: ShaderMaterial built-in uniforms include: `modelMatrix`, `modelViewMatrix`, `projectionMatrix`, `viewMatrix`, `normalMatrix`, `cameraPosition`, `isOrthographic`. Yes, cameraPosition is among the default uniforms (`uniform vec3 cameraPosition;` is declared in the prefix for vertex shader and fragment shader? The prefix for fragment shaders declares `uniform vec3 cameraPosition;` — I believe yes). In WebGLProgram, prefixFragment includes `uniform vec3 cameraPosition;`. Hmm, actually I recall the fragment prefix includes:
```
uniform mat4 viewMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
```
Yes that's in the fragment shader prefix for all materials. Good, so I can use cameraPosition freely.

To be safe I could pass my own uniform for camera position, but cameraPosition is reliable. I'll rely on it. Actually let me just compute fog with distance from camera using cameraPosition — fine.

Sun direction uniform vec3 uSunDir (normalized).

Sky colors for reflection: define a function of direction y.

Let me write the shader.

Vertex shader:

```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying float vHeight;

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float h = waveHeight(p, uTime);
  pos.y += h;
  vec4 wp = modelMatrix * vec4(pos, 1.0);
  vWorldPos = wp.xyz;
  vHeight = h;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```
Note modelMatrix is identity-ish. Use `modelMatrix`.

Fragment: compute gradient analytically with same function.

```glsl
uniform vec3 uSunDir; uniform vec3 uSunColor; uniform vec3 uDeepColor; uniform vec3 uShallowColor; uniform vec3 uSkyColor... 
uniform vec3 uFogColor; uniform float uFogNear, uFogFar;
uniform float uTime;
uniform vec3 uLightDir; // normalized
```

Compute:
```
vec2 p = vWorldPos.xz;
// derivative
float dhdx = 0.0, dhdz = 0.0;  // generated
vec3 N = normalize(vec3(-dhdx, 1.0, -dhdz));
```
Add fine detail: another set of small waves at high frequency computed per-pixel with same derivative function including all waves. Since our waves include short wavelengths (5.5), the per-pixel derivative captures the detail. Good. Maybe add a tiny extra "ripple" term for sparkle:

```
float r = sin(p.x*7.0 + uTime*2.0) * cos(p.y*6.3 - uTime*1.7) * 0.02;
```
and add to gradient. But that would break the exact match with heightAt (only for normal, not for height). It's a visual detail; the heightAt must match the shader's vertical displacement. Adding ripple normals only affects shading not displacement. That's acceptable? Might be considered a mismatch but it's just shading detail. I'll keep the gradient from actual waves only, maybe add tiny ripple to normal but very small. I'll skip extra ripple to be safe and use only the wave derivatives — with 5.5-unit wavelength the detail is okay but with a 400-unit plane viewed from distance, per-pixel derivative of a 5.5-unit wave is fine, it will look shimmery. Good. Actually may look too uniform/noisy. Add a 5th tiny wave? It's fine.

Hmm, one concern: per-pixel normal from analytic derivative of waves whose wavelength is 5.5 units — at grazing angles far away, high-frequency normals can alias badly (shimmering). This is typical though; could damp high-frequency detail with distance. Let's add a distance-based damping: attenuate the derivative contributions of high-frequency waves by a factor based on distance to camera. Complexity. Alternatively compute normals per-vertex from the analytic gradient (smooth) and add per-pixel detail with damping. Simpler: compute gradient in fragment but smooth by distance:

```
float atten = 1.0 / (1.0 + dot(camDist...));
```
Meh. Let's just compute in fragment; with a 256-grid displacement the geometry is coarse but normals crisp. The shimmer might be visible but acceptable. To reduce, I can clamp gradient magnitude.

Let's keep it: normal from analytic derivative + small high-frequency noise damped by distance:

```
float dist = length(vWorldPos - cameraPosition);
float detailFade = 1.0 - smoothstep(40.0, 250.0, dist);
```
and multiply an extra ripple gradient by detailFade. Good idea, gives glints near the camera and smooth far water. Let's do that.

Shading:
```
vec3 V = normalize(cameraPosition - vWorldPos);
vec3 N = normalize(...);
float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 5.0);
fres = mix(0.02, 1.0, fres);

vec3 R = reflect(-V, N);
float skyUp = clamp(R.y, 0.0, 1.0);
vec3 skyRefl = mix(uHorizonColor, uZenithColor, pow(skyUp, 0.5));
// add sun glow near horizon in reflection direction if aligned with sun
float sunGlow = pow(max(dot(R, uSunDir), 0.0), 8.0);
skyRefl += uSunColor * sunGlow * 0.6;

vec3 waterCol = mix(uDeepColor, uShallowColor, shallowFactor);
vec3 col = mix(waterCol, skyRefl, fres);
// specular
vec3 H = normalize(uSunDir + V);
float spec = pow(max(dot(N, H), 0.0), 400.0) * 6.0;  // sharp sun glitter
col += uSunColor * spec;
```
Wait specular with normalize(uSunDir + V) — for the sun's reflection, that's Blinn-Phong. Fine. Also add broad specular pow(...,40) * 0.3.

Foam:
```
float crest = smoothstep(0.55, 0.95, vHeight / uMaxAmp) ... 
```
Actually vHeight varies; foam where h > threshold. Use foamMask = smoothstep(0.5*uAmpSum... Let's compute normalized: `float hn = vHeight / uAmpSum;` range -1..1. foam where hn > 0.6. Use `smoothstep(0.55, 0.85, hn) * ...` and modulate with noise so it isn't uniform.

Shore foam: distance from origin r = length(vWorldPos.xz). Island radius ~22. Foam ring where r between ~18 and 26 modulated by wave phase. Let's do:

```
float shore = smoothstep(30.0, 22.0, r) * smoothstep(14.0, 20.0, r); // ring between 14 and 30
```
Hmm, I want foam near the shore (r ~ 20-24). Let's:
```
float shoreFoam = smoothstep(26.0, 21.0, r) * smoothstep(17.0, 21.0, r);
```
This gives 0 at r>26, rises to 1 at r<21, then falls to 0 at r<17. That's a ring ~17-26. But the island's waterline is around r where island height crosses 0. Let's determine: island height function h(t) with t=r/R, R=22. h = peak*(1-t²)^1.5 - 1.6 t³. At t=1, -1.6. Zero crossing around t≈0.9 → r≈20. So foam ring ~17-24. Good, use smoothstep(25, 20, r)*smoothstep(15, 20, r).

Also foam should be more likely at wave crests; multiply shore foam by (0.5 + 0.5*something) and crest.

Foam color: vec3(0.9, 0.95, 1.0) tinted by sun. Also add foam to specular... fine.

Fog:
```
float fogFactor = smoothstep(uFogNear, uFogFar, length(vWorldPos - cameraPosition));
col = mix(col, uFogColor, fogFactor);
```

Then output: ShaderMaterial — does three apply tone mapping and colorspace automatically? For ShaderMaterial, three includes tonemapping and colorspace chunks only if you include them. The renderer sets `material.toneMapped` default true, but ShaderMaterial's fragment shader must include `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` to apply. Actually three appends these chunks? No — for ShaderMaterial, the shader is used as-is with the prefix. The prefixFragment includes tone mapping defines? Hmm. Let me recall WebGLProgram: prefixFragment includes a bunch of defines and `getToneMappingFunction`? In recent three, the prefix for fragment includes:

```
const prefixFragment = [
  ...
  getToneMappingFunction( 'toneMapping', parameters.toneMapping ) // ??? 
]
```

Hmm. I recall the fragment prefix includes `#define TONE_MAPPING` and the tonemapping_pars_fragment chunk... Actually WebGLProgram's prefixFragment does include:

```js
parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk[ 'tonemapping_pars_fragment' ] : '',
parameters.toneMapping !== NoToneMapping ? getToneMappingFunction( 'toneMapping', parameters.toneMapping ) : '',
```
and 
```js
ShaderChunk['colorspace_pars_fragment'],
getTexelEncodingFunction('linearToOutputTexel', parameters.outputColorSpace),
```
Yes, in modern three the fragment prefix includes those pars and functions. And `tonemapping_fragment` chunk is `gl_FragColor.rgb = toneMapping(gl_FragColor.rgb);` — must be included in your shader manually. Similarly `colorspace_fragment` does `gl_FragColor = linearToOutputTexel(gl_FragColor);`.

So I'll include those two includes at the end of my fragment shader:
```
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
These chunks operate on `gl_FragColor`. With WebGL1/2? three uses gl_FragColor for these chunks in the standard setup. In newer three (r150+), the tonemapping_fragment chunk is:
```
gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
```
Yes.

So I write `gl_FragColor = vec4(col, 1.0); #include <tonemapping_fragment> #include <colorspace_fragment>`.

That should work. It's a common pattern for custom shaders. Good.

Also I need fog color and near/far uniforms. Fine.

Now the Sky addon: it renders the sky. But the ocean reflects sky colors that I set manually via uniforms — they should roughly match. Use horizon color warm-ish.

Now for performance: ocean 256x256 segments = 65536 quads, 131k triangles. That's fine but on mid-range GPU ok. Maybe 200x200. Requirement ≤256. Use 192? Let's use 200 for balance. Hmm, quality: the vertex displacement needs resolution. 200x200 over 400 units → 2 units per cell. Waves with wavelength 5.5 → 2.75 cells per wave, marginal. But we also do per-pixel normals so shading is fine. Geometry displacement only affects silhouette near camera and the crest shading (vHeight foam). Use 256x256: cell size 1.5625. 131k triangles is fine. I'll go 256.

Actually with 400x400 and 256 segments, that's 65k vertices — fine.

Ocean needs to receive/cast shadows? Water doesn't receive shadows typically. Keep receiveShadow false for ocean (it's a shader material). Fine.

Now the island shading — vertex colors MeshStandardMaterial.

Let's write island height function:

```ts
const ISLAND_RADIUS = 22;
const ISLAND_PEAK = 9;

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const t = Math.min(r / ISLAND_RADIUS, 1.2);
  // base dome
  const dome = ISLAND_PEAK * Math.pow(Math.max(0, 1 - t*t), 1.4);
  const submerge = -1.8 * Math.pow(t, 3);
  // ridges
  const n = fbm(x*0.12, z*0.12) - 0.5;
  const ridge = n * 2.2 * Math.max(0, 1 - t) ;
  return dome + submerge + ridge;
}
```
Hmm need smoothness. Let's test mentally: at r=0: dome = 9, submerge 0, ridge = n*2.2 (n in -0.5..0.5 → ±1.1). Peak ~10. Good (5-15).

At t=0.5 (r=11): dome = 9*(0.75)^1.4 = 9*0.665=5.99; submerge = -1.8*0.125=-0.225; ridge = n*2.2*0.5 = ±0.55. h ≈ 5.8.

At t=0.9 (r=19.8): dome = 9*(1-0.81)^1.4 = 9*(0.19)^1.4 = 9*0.0975=0.88; submerge = -1.8*0.729=-1.31 → h ≈ -0.43 + ridge ±0.2. So waterline near r≈19. Good.

At t=1 (r=22): dome 0, submerge -1.8 → -1.8.

Outside r>22, t clamped to 1.2: dome max(0, 1-1.44)=0 → 0; submerge = -1.8*1.728 = -3.1. Good, far away below water.

But at t between 1 and 1.2 the math uses t clamped at 1.2. Fine. Let's just use not clamped: for r>22 use submerge deeper. Use `const t = r / ISLAND_RADIUS;` unclamped, dome = max(0, ...) which is 0 beyond. submerge = -1.8 * t^3 grows, so at r=35 (t=1.59) → -7.2. Fine, but the plane is 70x70 so corners r=49 → -20. That's fine but wasted vertices under water. Fine.

Actually maybe use a plane of size 64 with 128x128 segments → 16k verts, cell 0.5 units, smooth enough.

Noise: fbm with 2-3 octaves value noise.

Vertex colors: 
- sand: (0.85, 0.78, 0.58) — actually sand color like (0.82, 0.72, 0.5)
- grass: (0.28, 0.45, 0.18)
- rock: (0.42, 0.38, 0.34)

Blend by height:
```
const h = vertexHeight;
const sandT = smoothstep(0.0, 1.2, h); // 0 near water → sand
```
Let's define:
- if h < 0.8 → sand
- 0.8..2.5 → sand→grass
- 2.5..6 → grass
- >6 → grass→rock

Also add noise to the colors for variation.

Vertex color function:
```
const g1 = smoothstep(0.5, 2.0, h);   // sand → grass
const g2 = smoothstep(5.0, 8.0, h);   // grass → rock
col = mix(sandColor, grassColor, g1); col = mix(col, rockColor, g2);
// darken by slope? optional
// add per-vertex tint noise
```
And use smoothstep helper in TS.

Also darken underwater verts (h<0) to darker sand/rock so if seen through shore foam... they're hidden anyway.

Now palms: 6 palms at positions: choose angles and radii. Base position on island: radius between 5 and 14. Compute h = islandHeight(x,z). Trunk base at h - 0.1.

Trunk curve: from base point, going up 4.5 with lean. Points: p0 = base, p1 = base + (0.3 lean, 1.6), p2 = base + (0.8 lean, 3.2), p3 = base + (1.3 lean, 4.6). Lean direction random per palm.

Crown at the end point.

Leaves: 9 per palm, angles spread around, tilt down ~ -25° to -45° with variation.

Leaf geometry: length 2.4, droop.

Wind sway: angle offsets: `const sway = 0.12 * Math.sin(t * 1.8 + phase) + 0.06 * Math.sin(t * 3.1 + phase*1.7)`. Apply to the rotation about Y? Rotating the leaf around Y changes its azimuth — that looks like twisting. Better sway: tilt angle varies (leaf flaps up/down) and azimuth slightly. Let's do both: tilt = baseTilt + 0.10*sin(...), azimuth = baseAz + 0.08*sin(...).

Compose with quaternion from Euler(tiltX, azY, 0, 'YXZ')? Order matters: we want leaf rotated about Y by azimuth first, then tilted about the local X? Using 'YXZ' means rotation applied as Y then X then Z in the matrix = R = Ry * Rx * Rz. So local tilt about X after the azimuth rotation — that tilts the leaf up/down in its own plane. Yes, 'YXZ' is correct.

Leaf geometry extends along +X and droops in -Y automatically. The tilt about X rotates the +X direction up/down? Rotation about X leaves x-axis fixed! Hmm. Rotation about X axis doesn't change the +X direction. So tilting about X would rotate the leaf's width plane (its Y/Z), not its pointing direction. To tilt a leaf that points along +X up/down, we need rotation about Z (which moves +X toward +Y). So use rotation about Z for tilt, and Y for azimuth. Euler order 'YZX'? Let's think: we want R = Ry(azimuth) * Rz(tilt). Then leaf direction = Ry*Rz*(1,0,0) = Ry*(cos tilt, sin tilt, 0). Good — tilt up/down. Use `dummy.rotation.set(0, azimuth, tilt, 'YZX')`? Euler order 'YZX' means R = Ry * Rz * Rx? Three's Euler order 'YZX' — hmm, three's Euler with order 'XYZ' gives R = Rx * Ry * Rz? Let's recall: three's `Euler` with order XYZ produces a matrix equal to R = Rx·Ry·Rz? MakeRotationFromEuler for 'XYZ' computes the matrix as ... In three, for order 'XYZ': the resulting rotation matrix is Rx * Ry * Rz? Let me recall the code:

```js
if (euler.order === 'XYZ') {
  const ae = a * e, af = a * f, be = b * e, bf = b * f; // a=cos x, b=sin x, c=cos y, d=sin y, e=cos z, f=sin z
  te[0] = c * e;
  te[4] = -c * f;
  te[8] = d;
  ...
}
```
That corresponds to R = Rx(x) * Ry(y) * Rz(z)? Actually the standard three result for XYZ: m = Rx * Ry * Rz? Let's verify with the first column: te[0] = c*e = cos y cos z. If R = Rz? Hmm known: three's Euler XYZ order means rotations applied in order X, then Y, then Z as intrinsic rotations, giving matrix R = Rx·Ry·Rz. Column 0 of Rx·Ry·Rz: Rx·Ry·Rz * e_x. Rz*e_x = (cos z, sin z, 0). Ry*(cos z, sin z, 0) = (cos y cos z, sin z, -sin y cos z). Rx of that = (cos y cos z, cos x sin z - sin x*(-sin y cos z)... ) hmm this doesn't match te[0]=c*e. So it's R = ... whatever.

Safer approach: build the quaternion via explicit composition using THREE.Quaternion:

```ts
const qYaw = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0), azimuth);
const qTilt = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,0,1), tilt);
const q = qYaw.multiply(qTilt);
```
Wait multiply: q = qYaw * qTilt means apply tilt first in local then yaw? Quaternion multiplication q = a*b represents rotation a applied after b (i.e., R = Ra·Rb). So R = Ry·Rz, and applying to +X gives Ry(Rz(x)) = Ry(cos t, sin t, 0). Yes, correct.

So use explicit quaternion composition. Good.

Tilt: we want leaf drooping downward: tilt negative (rotating +X toward -Y): Rz(tilt) applied to (1,0,0) gives (cos t, sin t, 0); negative t → y negative → droops down. Since geometry already droops, base tilt about -0.2 to -0.5 rad. Good.

Wait, but geometry droops further along its length in local -Y. Combined with a negative tilt, leaves droop nicely.

Scale: 0.9-1.2.

Leaf material: MeshStandardMaterial({ color: 0x2f7a2a, roughness: 0.75, side: DoubleSide, ... }). InstancedMesh castShadow true, receiveShadow true.

Wait — leaves cast shadows but shadows from leaves might be heavy; ok, 54 instances, fine.

Palm trunks: castShadow true.

Each palm's trunk is a mesh added to the island group. But `__island` exposed as Mesh or Group that receives shadows. Let's make island a Group containing islandMesh + trunks. Set islandMesh.receiveShadow = true. The group is `__island`.

Now boat: needs at least 3 meshes in one Group: hull, deck, cabin, mast, sail — 5 meshes.

Boat colors: hull white-ish wood; deck wood brown; cabin white; mast dark wood; sail off-white.

Let's build the boat:

```
const boat = new THREE.Group();
const hullGeom = ... extrude ...
```
Extrude settings: depth 0.55, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.12, bevelSegments: 3, steps: 1. Then rotateX(-PI/2) → geometry spans y from -0.12 (bevel) to 0.55+0.12? Actually extrude along z from 0 to depth, bevel extends beyond both ends. After rotateX(-π/2), y = z (the extrusion) so y in [-bevelThickness, depth+bevelThickness] = [-0.12, 0.67]. And the shape's y (length along boat) maps to z' = -y. So the bow at shape y=2.0 maps to z=-2.0. That flips orientation. So the bow would point toward -z and stern +z. Not a problem, just define our sampling accordingly, or rotate the geometry 90° differently. Let's instead rotateX(+Math.PI/2): cos=0, sin=1 → y' = -z, z' = y. So y from -0.67 to 0.12 and shape y (length) → z directly. Then hull is upside down (extrusion goes down). Translate y by +0.67 to bring it up? We can just apply geometry.translate(0, 0.6, 0) and then it spans y in [-0.07, 0.72]. Hmm.

Simpler: rotateX(-Math.PI/2) then geometry.scale(1,1,-1)? That flips z.

Let's do: after rotateX(-π/2), y in [-0.12, 0.67], z = -shapeY. Then set geometry.translate(0, -0.35, 0) so hull spans y ∈ [-0.47, 0.32]. And to flip bow direction, we can just accept bow at z=-2 (i.e., bow toward -z). Then define pitch sampling with front at z=-2. Or rotate the geometry about Y by π: geometry.rotateY(Math.PI) flips both x and z. Then shapeY → z positive again. Let's do rotateX(-π/2) then rotateY(π): z' = +shapeY? rotateY(π): x'=-x, z'=-z. So z' = -(-shapeY) = shapeY. Good. And x flips sym sym anyway (shape symmetric). Then translate y.

So hull: y ∈ [-0.47, 0.32] after translate(-0.35). Bow at z = +2.0, stern at z = -1.9. Group origin at waterline: hull bottom -0.47, top +0.32. Reasonable: hull sits ~0.47 below waterline? That's a lot for 4-unit boat but looks fine as a small boat floating. Actually then the deck at 0.32, cabin above. Let's shift: translate y by -0.1 → hull from -0.22 to 0.57. Hmm.

I want the visible hull above water: hull top 0.5, bottom -0.3 (submerged). So after rotateX(-π/2), y spans [-0.12, 0.67]. translate(0, -0.1, 0) → [-0.22, 0.57]. But wait, the geometry's local y range is 0..0.67 with bevel; translating -0.22 gives [-0.34, 0.45]. Let's compute: [-0.12, 0.67] - 0.22 = [-0.34, 0.45]. Good: bottom -0.34 (submerged), top 0.45.

Fine.

Deck: BoxGeometry(1.1, 0.08, 3.3) at y=0.5, z=0. Actually maybe a deck plane on top of the hull. Since hull top is at 0.45, place deck at 0.47.

Cabin: BoxGeometry(0.9, 0.5, 1.2) at y=0.72, z=-0.6 (aft). Plus a roof? Add a slightly bigger box roof.

Mast: CylinderGeometry(0.05, 0.07, 3.0) at y=0.45+1.5=1.95, z=0.3.

Sail: PlaneGeometry(1.3, 2.2, 4, 8) hanging from mast, bent. Position at (0, 2.0, 0.3+0.65?) Let's orient sail plane in YZ plane: the sail should be a vertical plane aligned with the boat's length, so it lies in the YZ plane (normal along X). PlaneGeometry lies in XY with normal +Z. Rotate Y by 90° → lies in ZY plane with normal +X. Then bend along z.

Sail vertices: PlaneGeometry(1.4, 2.2, 4, 8): x in [-0.7,0.7], y in [-1.1,1.1]. Rotate Y 90°: x→ -z? rotateY(π/2): x'= z... wait (x,y,z) → (z*? ) rotation about Y by π/2: x' = x cos + z sin = z (with z=0) → x'=0; z' = -x sin + z cos = -x. So plane becomes in the plane x=0, z' = -x ∈ [-0.7,0.7], y ∈ [-1.1,1.1]. Good, it's a vertical plane spanning z and y. Then bend: add x offset proportional to curvature: x = -0.25 * (1 - (z/0.7)^2)? Actually billowing: push the middle of the sail out in +x. Modify position attribute: for each vertex, p.x = 0.28 * (1 - (p.z/0.7)^2) * (1 - (p.y/1.1)^2)? Simplify: bend = 0.25*(1 - (z/0.7)^2). Set x = bend. Since sail is symmetric in z around 0.

Fine. Then position sail mesh at (0, 2.1, 0.3) hmm but sail height 2.2 centered → spans y from 1.0 to 3.2 relative to boat. Mast top at 0.45+3.0 = 3.45. OK, sail from 1.0 to 3.2. Good. Sail plane spans z ±0.7 centered at 0.3 → z from -0.4 to 1.0. Boom maybe not needed.

Actually with the boat heading along +z, sail spans along z. Good.

Add a small flag/burgee? Not needed.

Also add a rudder/tiller? No.

All meshes castShadow = true. Boat group gets receiveShadow? Set hull receiveShadow true too.

Now, the boat also should rotate to follow waves; also a slow yaw drift maybe fixed heading 0. Let's keep yaw = 0 with slight sway: yaw = 0.05*sin(t*0.3)? Fine, small. Requirement: boat stays within 25 units of origin. Our drift keeps within ~sqrt(15²+17²) ≈ 22.7? x = 12+3 sin → up to 15, z = 14+3cos → up to 17. Distance sqrt(225+289)=22.7 < 25. Good.

Wait, when the boat is at (15,17) — that's within the island? The island radius is 22, so the boat at radius 22.7 is just outside. But at (12,14) → r=18.4, that's inside the island radius 22! The island height at r=18.4: t=0.836, dome=9*(1-0.699)^1.4=9*(0.301)^1.4=9*0.19=1.7, submerge=-1.8*0.584=-1.05 → h≈0.65 + ridge. So the boat would be on land. Bad!

Hmm. The boat must be at about (12, 0, 14) which is radius 18.4. So the island must be smaller: island 30-50 units across means diameter 30-50 → radius 15-25. If radius 15, then at r=18.4 we're outside. But then the island's waterline should be ~13.

But wait, "at about (12,0,14)" — the boat position is inside a radius-15 island? r=18.4 > 15. OK. So island radius R = 15 gives the waterline at ~13.5. Then the island diameter 30. Good, within spec.

But the boat at r=18.4, with drift up to r=22.7, stays outside the island. Good. Let's use R = 15, peak 9.

Hmm, but "about 30 to 50 units across" — diameter 30 is at the low end. Use R=16, diameter 32, waterline at r≈14.4. Boat at 18.4 is just offshore. Good. Let's use R=16, peak 9.

Recompute island: t = r/16.
- r=0: 9.
- r=8 (t=0.5): dome=9*(0.75)^1.4=5.99, sub=-0.225 → 5.77.
- r=14.4 (t=0.9): 0.88-1.31 = -0.43 → waterline ~13.9.
- r=16: -1.8.

Good. Island diameter across waterline ≈ 28, outer extent 32. Slightly under 30? "about 30 to 50 units across" — waterline 28 is about 30. Fine. Maybe use R=18: waterline at ~15.6, diameter 31; outer 36. Boat at 18.4 would then be near the waterline — dangerously close to shore. Keep R=16.

Hmm, but visually the island with R=16 and peak 9 looks like a decent hill. Good.

Palm positions: radius 3–10 to be on land. With R=16, at r=10, t=0.625: dome=9*(1-0.39)^1.4 = 9*(0.61)^1.4 = 9*0.5=4.5; sub=-0.44 → 4.06. So palms at heights ~4-8.

Now, ocean heightAt must be used for boat. Note the island's beach/waterline: the ocean plane intersects the island geometry. Since ocean is opaque and drawn as a plane at y≈0 with displacement, the island below water is hidden where the ocean covers. But the ocean plane is single-sided (front side up) — from camera above, visible. Good. The island's below-water portion is hidden. But when waves displace down, gaps might appear showing the underwater island — acceptable, even realistic-ish (wet sand). Fine.

Z-fighting between ocean and island near the waterline? Not really, different geometry.

Now camera: PerspectiveCamera(50, aspect, 0.1, 1000) at (35,12,35), lookAt(0,2,0). Good. Maybe fov 50.

OrbitControls allowed if they start there and don't move. Just skip.

Now shadows: directional light shadow camera ortho ±60. Island radius 16 plus boat at ~18, all within 60. Near 1, far 300. Light position at sunDir*120. distance 120; ortho camera near/far must cover. Set near 40, far 260 maybe. With light at distance 120 from origin and target origin, scene extends ±40 around origin → near ≈ 120-80 = 40, far ≈ 120+80=200. Use near 30, far 250.

Shadow map 2048.

Shadow bias: -0.0006 and normalBias 0.05.

Now sky: Sky addon. Set turbidity ~4, rayleigh ~1.5, mieCoefficient 0.005, mieDirectionalG 0.8, elevation 22, azimuth 225.

But we need directional light matching. sunDir computed as above.

Let me compute:
```
const phi = THREE.MathUtils.degToRad(90 - elevation); // 68°
const theta = THREE.MathUtils.degToRad(azimuth); // 225°
sunDir.setFromSphericalCoords(1, phi, theta);
```
setFromSphericalCoords(radius, phi, theta): x = radius*sin(phi)*sin(theta), y = radius*cos(phi), z = radius*sin(phi)*cos(theta).

With phi=68°, sin=0.927, cos=0.375. theta=225°: sin=-0.7071, cos=-0.7071.
sunDir = (-0.6557, 0.375, -0.6557). Sun above horizon at 22°. Good.

The sky's sun position uniform = sunDir * some scale? In the three example they set `sky.material.uniforms['sunPosition'].value.copy(sun)` where sun is unit vector. Sky shader uses sunPosition as a direction. Good.

Directional light: position = sunDir * 120, target at (0,0,0) default. Light direction from position toward target = -sunDir. Light shines from the sun. Good.

DirectionalLight intensity with ACES tone mapping and physically correct lights (three r155+ uses physical units by default? WebGLRenderer.useLegacyLights default changed to false in r155). DirectionalLight intensity ~2-3 is fine. HemisphereLight intensity ~0.6.

Renderer toneMappingExposure ~0.5-1.0. With Sky, the example uses 0.5. But our scene with tone mapping exposure affects both. Let's use 0.9 and tune sun intensity. Hmm, hard to be sure without running. Let's use exposure 1.0, sun intensity 2.5, hemi 0.8, ambient? Hemisphere is enough.

Sky addon brightness: The sky shader outputs values that with ACES + exposure ~0.5 look nice. With exposure 1.0 they may be brighter (near-white). Use exposure 0.6? Then the island gets dark unless sun intensity bumped. Let's set exposure 0.75, sun intensity 3.0, hemi 0.9. Since it's a shader, no way to test. I'll pick reasonable values: exposure 0.8, directional 2.8, hemisphere 0.7 with sky color 0xbfd8ff ground 0x596b7a? Hemisphere colors: sky 0x9ec8ff, ground 0x8a6b4a intensity 0.6.

Ok.

Sky mesh: `const sky = new Sky(); sky.scale.setScalar(1000);` and add. But fog: sky material doesn't have fog. Good. Also sky should not cast/receive shadows.

Note: Sky's geometry is a huge box (BoxGeometry 1x1x1 scaled). With camera far=1000 it's fine.

Also should the sky render behind the ocean? Since it's a box of size 1000 centered at origin, camera at (35,12,35) is inside the box. Its material side is BackSide, depthWrite false? In the example they use the default. Sky's material: `side: THREE.BackSide, depthWrite: false`? Let me recall Sky.js:

```js
this.material = new ShaderMaterial({
  name: 'SkyShader',
  uniforms: { turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition, up },
  vertexShader: SkyShader.vertexShader,
  fragmentShader: SkyShader.fragmentShader,
  side: THREE.BackSide,
  depthWrite: false
});
```
Yes I believe depthWrite false. Good.

Now ocean fog blending to horizon: fog color should approximate the horizon sky color. With the Sky shader at sun elevation 22°, horizon is warm/hazy. Let's set fog color like 0xa8bcd0? Or warm-ish 0xbcd0dd. Hmm. With sky gradient the horizon might be pale blue/white. Let's use fog color 0x9fb6c8 and Fog(color, 60, 320). But note: fog in our custom shader uses our own uniforms matching Fog's near/far and color.

Actually, we could just use THREE.FogExp2 for the scene (affects other materials) and our shader approximates. Let's use linear Fog with near 50, far 260 so distant ocean fades.

But distance from camera: camera at (35,12,35), so the far ocean edge at (-200,0,-200) is ~300 away. Fog far 260 makes it fully fogged. Good.

For MeshStandard materials (island, boat), fog applies automatically with scene.fog. Good.

Now, tonemapping: "ACESFilmic (or AgX) tone mapping, sRGB output". renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace (default anyway).

Now let's write heightAt exactly matching GLSL.

GLSL wave function generated from JS:

```ts
const waveGLSL = WAVES.map(w => {
  const k = (2 * Math.PI) / w.wavelength;
  const omega = w.speed * k;
  const dx = w.dirX, dz = w.dirZ; // already normalized
  return `  h += ${f(w.amplitude)} * sin((${f(dx)} * p.x + ${f(dz)} * p.y) * ${f(k)} - ${f(omega)} * t + ${f(w.phase)});`;
}).join('\n');
```
Where p is vec2 (p.x = world x, p.y = world z). And f = toFixed(7).

JS heightAt:
```ts
function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) {
    const k = (2*Math.PI)/w.wavelength;
    const omega = w.speed * k;
    h += w.amplitude * Math.sin((w.dirX * x + w.dirZ * z) * k - omega * t + w.phase);
  }
  return h;
}
```
Note GLSL: sin((dx*p.x + dz*p.y) * k - omega*t + phase). Matches.

Actually, better to precompute k and omega per wave in a struct to avoid recomputation. Fine either way.

Let's set WAVES:

```ts
const WAVES = [
  { dirX: 0.86, dirZ: 0.51, wavelength: 26, amplitude: 0.42, speed: 1.0, phase: 0.0 },
  { dirX: -0.64, dirZ: 0.77, wavelength: 17, amplitude: 0.26, speed: 1.15, phase: 1.7 },
  { dirX: 0.35, dirZ: -0.94, wavelength: 11, amplitude: 0.16, speed: 1.3, phase: 3.1 },
  { dirX: 0.98, dirZ: 0.2, wavelength: 6.5, amplitude: 0.09, speed: 1.5, phase: 5.0 },
];
```
Sum amplitudes = 0.93 → crest-to-trough ~1.86 max. Typical visible ~1. Good.

Check dir normalization: (0.86,0.51) magnitude = 1.0 (0.7396+0.2601=0.9997). Good. (-0.64,0.77): 0.4096+0.5929=1.0025 → mag 1.00125. Close enough; normalize in code to be exact. I'll normalize in both JS and GLSL by using normalized dir values computed in TS at generation time. Better: compute dirX/dirZ normalized once and use those numbers in both. I'll pre-normalize in the array by defining them normalized-ish, or compute at module init:

```ts
const WAVES = RAW_WAVES.map(w => { const m = Math.hypot(w.dirX,w.dirZ); return {...w, dirX: w.dirX/m, dirZ: w.dirZ/m}; });
```
Good.

Omega = speed * k. With wavelength 26, k=0.2417, omega = 0.2417 rad/s → period 26s. Slow, fine. For wavelength 6.5, k=0.966, omega=1.45 rad/s → period 4.3s. Good.

Now, the ocean shader fragment needs the gradient. Generate:

```glsl
float dhx = 0.0; float dhz = 0.0;
dhx += A * cos(...) * K * DX;
dhz += A * cos(...) * K * DZ;
```
where ... is same phase expression. So generate a helper function in GLSL that returns vec2 gradient and float height. Better: write two GLSL functions:

```glsl
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  ... h += ...
  return h;
}
vec2 waveGradient(vec2 p, float t) {
  vec2 g = vec2(0.0);
  ... g += A*cos(phase)*K*vec2(DX,DZ)
  return g;
}
```
I'll generate both from the array, or generate gradient by differentiating with the same phase expression. Let's generate both from the same array entries via a helper function generating the phase string.

```ts
function phaseExpr(w, pExpr='p', tExpr='t') {
  return `(${f(w.dirX)} * ${pExpr}.x + ${f(w.dirZ)} * ${pExpr}.y) * ${f(w.k)} - ${f(w.omega)} * ${tExpr} + ${f(w.phase)}`;
}
```

Then:

```ts
const glslWaves = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
${WAVES.map(w=>`  h += ${f(w.amplitude)} * sin(${phaseExpr(w)});`).join('\n')}
  return h;
}
vec2 waveGradient(vec2 p, float t) {
  vec2 g = vec2(0.0);
${WAVES.map(w=>`  g += ${f(w.amplitude*w.k)} * cos(${phaseExpr(w)}) * vec2(${f(w.dirX)}, ${f(w.dirZ)});`).join('\n')}
  return g;
}
`;
```

Good.

Also compute uMaxHeight = sum of amplitudes for foam normalization.

Now the fragment shader:

Precision: use highp.

```glsl
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uZenithColor;
uniform vec3 uHorizonColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
uniform float uAmpSum;
varying vec3 vWorldPos;
varying float vHeight;
```

Fragment main:

```glsl
vec2 p = vWorldPos.xz;
vec2 g = waveGradient(p, uTime);

// fine detail (shading only), fades with distance
float dist = length(vWorldPos - cameraPosition);
float detail = 1.0 - smoothstep(30.0, 220.0, dist);
float t2 = uTime;
g.x += detail * 0.06 * cos(p.x*2.1 + p.y*1.3 - t2*2.3) * 2.1;
g.y += detail * 0.06 * cos(p.y*1.9 - p.x*0.7 - t2*2.0) * 1.9;
```
Hmm this adds a gradient of amplitude 0.06*2.1 ≈ 0.126 which is fine.

Wait, adding a big ripple frequency 2.1 rad/unit → wavelength ~3 units; gradient amplitude 0.126 adds some sparkle. Fine.

```
vec3 N = normalize(vec3(-g.x, 1.0, -g.y));
vec3 V = normalize(cameraPosition - vWorldPos);
float NdV = clamp(dot(N, V), 0.0, 1.0);
float fres = 0.02 + 0.98 * pow(1.0 - NdV, 5.0);
vec3 R = reflect(-V, N);
float ry = clamp(R.y, 0.0, 1.0);
vec3 skyCol = mix(uHorizonColor, uZenithColor, pow(ry, 0.45));
float sunInRefl = pow(clamp(dot(R, uSunDir), 0.0, 1.0), 6.0);
skyCol += uSunColor * sunInRefl * 1.2;
```
Hmm sun color add might blow out. Multiply by 0.5.

Water base color:
```
float depthMix = smoothstep(-0.6, 0.6, vHeight/uAmpSum); // crest brighter? 
vec3 water = mix(uDeepColor, uShallowColor, 0.35 + 0.25*depthMix);
```
Actually shallow color near shore. Let's compute shore factor from radius:
```
vec2 w = vWorldPos.xz;
float r = length(w);
float shore = smoothstep(30.0, 12.0, r); // 1 near island
vec3 water = mix(uDeepColor, uShallowColor, shore*0.8 + 0.15);
```
Hmm island waterline at r≈14; so shore factor high for r<20. Use smoothstep(28.0, 14.0, r).

Let's combine:
```
float shore = smoothstep(30.0, 14.0, r);
vec3 waterCol = mix(uDeepColor, uShallowColor, clamp(shore, 0.0, 1.0));
```

Coloring:
```
vec3 col = mix(waterCol, skyCol, fres);
```
Specular:
```
vec3 H = normalize(uSunDir + V);
float spec = pow(clamp(dot(N, H), 0.0, 1.0), 300.0);
float spec2 = pow(clamp(dot(N, H), 0.0, 1.0), 40.0);
col += uSunColor * (spec * 8.0 + spec2 * 0.15) * fres?? 
```
Multiply specular by something that doesn't vanish: for water, specular should be strong at grazing angles. Blinn-Phong gives high value only where normals align. Multiply by 1.0.

Actually let's add: `col += uSunColor * spec * 6.0;` and a broad sheen `col += uSunColor * spec2 * 0.25 * (0.2 + fres)`.

Foam:
```
float hn = vHeight / uAmpSum; // -1..1
float crestFoam = smoothstep(0.55, 0.95, hn);
float shoreFoam = smoothstep(27.0, 18.0, r) * smoothstep(12.0, 17.0, r);
float foamNoise = 0.6 + 0.4 * sin(p.x*3.7 + p.y*2.9 + uTime*1.5);
float foam = clamp(crestFoam * foamNoise * 0.9 + shoreFoam * foamNoise * 0.8, 0.0, 1.0);
col = mix(col, vec3(0.92, 0.95, 0.98) * (0.6 + 0.4*max(dot(N,uSunDir),0.0)), foam);
```
Hmm foam should be affected by light. Simplify: foamColor = vec3(0.9) * (0.7 + 0.3*...) + sun tint.

Wait, shore foam ring: smoothstep(27,18,r) is 1 when r<18, 0 when r>27. smoothstep(12,17,r) is 0 when r<12, 1 when r>17. Product peaks between 17 and 18..27. Actually product ≈ 1 for r in [17,18], decreasing outward from 27 to 18 and inward from 17 to 12. So ring around r=17. But the island waterline is at r≈14, so foam at 17 is offshore, not on shore. Let's shift: ring centered at r≈15-16? Since at r=14 the island is at water level. Foam should appear right at the shoreline, r ≈ 13-17. So use smoothstep(20.0, 14.0, r) * smoothstep(8.0, 13.0, r). Hmm, product: for r between 13 and 14 → 1. For r>20 → 0. For r<8 → 0. So band 8..20 with peak 13-14. But that would cover the area where the island sits (r<14) which is hidden by island geometry anyway (above water) — no, for r<14 the island is above water so ocean is hidden behind/under it? The ocean plane is a flat plane at y≈0; the island geometry rises above it, so the ocean is hidden there (island is drawn over it). So foam under the island isn't visible. Fine. So the visible foam band is from r=14 to ~20. Good.

Let's use:
```
float shoreFoam = smoothstep(21.0, 14.0, r) * smoothstep(9.0, 14.0, r);
```
At r=17: smoothstep(21,14,17)= (21-17)/(21-14)=0.571 → smoothstep gives ~0.57²(3-2*0.57)... whatever. Fine.

Also modulate shoreFoam with wave crest to make it look like breaking waves:
```
shoreFoam *= 0.55 + 0.45 * sin(uTime*1.6 + r*0.9 - 1.0);
```
Hmm can go to 0.1..1. Good.

Also foam should be stronger where the wave height is high.

Fog:
```
float fog = smoothstep(uFogNear, uFogFar, dist);
col = mix(col, uFogColor, fog);
```
Note: fog should be based on distance. Good.

Then output.

One issue: for a ShaderMaterial, the vertex shader must compute gl_Position. Use `projectionMatrix * viewMatrix * wp`. Since modelMatrix applied. Good.

Also `vWorldPos` needs modelMatrix multiplication.

Now, shadows: ocean won't receive shadows. Fine.

Let's write the code.

Also need to update ocean uniform uTime each frame with waveTime. waveTime accumulates delta.

Now the leaves InstancedMesh update: per frame compute matrices for 54 instances. That's cheap.

Let's write palm data:

```ts
type Palm = { base: THREE.Vector3; crown: THREE.Vector3; leafCount: number; phase: number; lean: THREE.Vector3 };
```

Build palms in a loop with deterministic angles.

```ts
const PALM_COUNT = 6;
const LEAVES_PER_PALM = 9;
```
6*9 = 54 ≥ 30. Good.

Palm placement: angle = i * (2π/6) + 0.4; radius = 5 + 2.5 * ((i*0.37) % 1) ... let's use a deterministic pseudo-random via a seeded function.

Let me just hardcode positions for good composition (they should be visible from camera at (35,12,35) looking at origin — so the camera sees the island from the +x+z side; the sun is on the -x-z side (backlight) — the island would be in silhouette-ish but with hemisphere light fine. Hmm, sun in front-left (opposite side from camera) means backlit. Maybe better to have sun more to the side so the island is lit from the front-right? Camera looks toward (-x,-z). If the sun is behind the camera (+x,+z direction), the scene is front-lit, which looks good. sunDir = (+0.65, 0.375, +0.65) → sun azimuth 45°: sin(45)=0.707, cos(45)=0.707 → sunDir = (0.927*0.707, 0.375, 0.927*0.707) = (0.655, 0.375, 0.655). Then the sun is behind the camera up-right, so the sky's sun wouldn't be visible in the camera view. But the requirement says "with a visible sun position" — meaning the sky shows a sun, not necessarily in the camera's view. Hmm, "with a visible sun position" might mean the sun disc is visible. To be safe, have the sun in view but at an angle so the scene is still partly lit... 

Compromise: azimuth 260 (or 250) with elevation 20, sunDir ≈ (-0.9, 0.34, -0.3)? Let's compute theta=250°: sin=-0.9397, cos=-0.342. φ=70°, sinφ=0.9397. sunDir=(-0.883, 0.342, -0.321). Camera looks toward (-0.7,-0.2,-0.7). The sun dir has x negative, z negative, so it's roughly in the camera's view direction (front-left), visible in the sky. The sun would be backlighting the island. With strong hemisphere light and warm backlight, it can look great (sun glitter on the water reflecting toward camera!). Actually with the sun in front of the camera, the water specular reflection toward the camera is strong when the sun is in view — this creates the classic sun glitter path. That's beautiful. But the island would be silhouetted/dark.

Hmm, the island backlit: the camera sees the island from the far side relative to the sun. The island's front face is in shadow → dark. Not great.

Compromise: sun azimuth such that sun is to the side: e.g. theta = 200°: sin=-0.342, cos=-0.940 → sunDir=(-0.321, 0.342, -0.883). Camera view direction (-0.7,-0.2,-0.7). The dot with sunDir = 0.225+0.094+0.618 ≈ 0.94 → the sun is nearly in view direction. Still backlit.

Let's think: the camera is at (+35,+35) in xz looking at origin. Sun visible in view means sunDir points roughly in (-x,-z). That means sun is on the opposite side of the island from the camera → backlit island.

Alternative: sun to the side, e.g., theta = 135°: sin=0.707, cos=-0.707, sunDir=(0.655, 0.375, -0.655). Camera looks toward (-0.7,-0.2,-0.7). Direction of the sun from the camera position: the sun is at infinity in direction sunDir, so to see it, the camera's forward must have a positive dot with sunDir: dot = -0.459 - 0.07 + 0.459 ≈ -0.07. Essentially perpendicular — sun at the edge of view (to the right side). Since the camera fov is 50°, the sun would be just outside the view. Hmm.

Let's use theta=120°: sin=0.866, cos=-0.5 → sunDir=(0.813, 0.375, -0.469). Dot with camera forward (-0.7008, -0.2002, -0.7008): -0.57 -0.075 + 0.329 = -0.316. Sun is behind-ish.

Let me compute camera forward properly: from (35,12,35) to (0,2,0): delta = (-35,-10,-35), normalized ≈ (-0.665, -0.19, -0.665) (magnitude 0.665²*2+0.19² = 0.442+0.442+0.036=0.92 → /√0.92=0.9595 → (-0.6957,-0.1988,-0.6957)). ok.

dot(forward, sunDir) > 0 means sun in front (visible, within 50° half-angle? no, within fov/2 = 25° for the sun to be on screen, roughly cos>0.9).

For the sun to be visible on screen: need sunDir ≈ forward, i.e., sunDir ≈ (-0.7, -, -0.7). Backlit.

Alternatively, the sun can be partly visible: dot ≈ 0.9 → sun near the edge. Let's choose azimuth 205°: sin=-0.4226, cos=-0.9063 → sunDir = (0.927*-0.4226, 0.375, 0.927*-0.9063) = (-0.392, 0.375, -0.840). dot with forward = 0.273 + (-0.0746) + 0.584 = 0.783 → angle ~38°, outside the 25° half-fov vertically... The camera fov is vertical 50°, horizontal wider (aspect 1.78 → horizontal fov ~ 2*atan(tan(25°)*1.78) ≈ 2*atan(0.83)=79.7°, half 40°). So the sun at 38° off-axis horizontally might be just visible at the edge. 

Hmm, complexity. Let's not obsess. "with a visible sun position" likely means the Sky shows a bright sun. Most solutions have the sun anywhere. I'll pick azimuth 200°, elevation 24°, and let the sun be near the right edge of view. Even if not on screen, the sky gradient shows the bright region. Actually the sun disc in the Sky shader is very small; visible only when nearly aligned. 

Alternatively place the sun behind the camera, so the scene is nicely lit and the sun is not visible. I'd rather have good lighting. But requirement explicitly: "A sky: a gradient sky dome or the Sky addon, with a visible sun position." I'll interpret as the sky has a sun position set (uniform), which shows a sun. I'll aim for a compromise: azimuth 215°, elevation 20°.

theta=215°: sin=-0.5736, cos=-0.8192. φ=70°, sinφ=0.9397. sunDir = (-0.539, 0.342, -0.770). dot with forward(-0.6957,-0.1988,-0.6957) = 0.375 + (-0.068) + 0.536 = 0.843 → 32.5°. Slightly outside the vertical half-fov (25°) but within horizontal (40°). The direction is more "-z" than "-x", so relative to the camera's frame... let's compute the angle in the horizontal plane: forward horizontal ≈ (-0.707, -0.707) after normalizing (-0.6957,-0.6957). SunDir horizontal = (-0.539,-0.770) → normalized (-0.573,-0.819) (already unit-ish). The angle between them: dot = 0.405+0.579 = 0.984 → 10°. Vertical angle: sunDir.y=0.342 while forward.y=-0.199 → the sun is 32° above the view axis vertically. The camera's vertical half-fov is 25°, so the sun would be above the top edge. Hmm, the camera looks slightly down (toward y=2 from y=12). The horizon is above the view center. Actually the camera tilts down by ~11°, so the horizon is at +11° above center; the sun at 20° elevation is at 20-11 = 9°... wait.

Let's compute more carefully: camera at (35,12,35), looking at (0,2,0). The view axis declines by angle atan(10/49.5)=11.4°. The horizon (y=0 direction) is 11.4° above the view axis. The sun at elevation 20° means its direction is 20° above horizontal, so relative to the view axis it's 20-(-11.4)?? Let me define: the view axis is 11.4° below horizontal. A direction at 20° above the horizontal is 31.4° above the view axis. Vertical half-fov 25°. So the sun is above the top of the frame. Not visible.

To make the sun visible, we need elevation ≤ ~13° (then it's 24.4° above the axis... no). Elevation e above horizontal → angle above view axis = e + 11.4. Need ≤ 25 → e ≤ 13.6°. So use elevation 12°? That's a low sun, golden hour, nice. Then the sun is near the top edge of the frame, visible. With the sky addon, a low sun produces warm colors. Elevation 10-12 is nice sunset-ish.

Let's use elevation 13°, azimuth 215°. Then vertical offset = 13+11.4 = 24.4° < 25° → just inside the top of the frame. Combined with the horizontal 10° offset, the total angle is more than 25 but the frame is rectangular; the sun direction's projection onto the screen: horizontal offset 10° (within 40), vertical 24.4° (within 25). So it's in the corner near the top. Visible. 

With elevation 13°, the sun's y component = sin(13°)=0.225. sunDir = (sinφ sinθ, cosφ, sinφ cosθ) with φ = 77°, sinφ=0.9744, cosφ=0.225.
sunDir = (0.9744*(-0.5736), 0.225, 0.9744*(-0.8192)) = (-0.559, 0.225, -0.798). Good.

Lighting: low sun, warm. Directional light intensity ~3, color 0xffd9a8? The Sky's sun is whitish-yellow; use warm light color 0xfff0d0. Hemisphere fill blue-ish.

But a low sun means the island's front (camera-facing) side is backlit again... The sun is on the far side; the island is backlit and looks dark against a bright sky. Hmm. Actually with sunDir pointing to -x,-z, light travels toward +x,+z, so it illuminates surfaces facing -x,-z — those are the far sides from the camera. The camera sees the near sides (+x,+z facing), which are in shadow. So the island appears dark. Not ideal but with strong hemisphere it's still readable.

Alternatively, accept the sun not being visible and prioritize lighting. But requirement mentions the visible sun.

Compromise: choose azimuth 240° maybe, no.

Let's reconsider: the camera looks toward origin from (+35,12,+35). The visible sun must be in the -x,-z half-space relative to the camera's view. Yes, backlit. Any visible sun is backlit. So the classic sunset/ocean look with backlight is exactly what we get: bright glitter path on the water toward the sun, dark island silhouette. That's actually beautiful and "game-like". With rim lighting, it looks nice. Let's embrace it but add enough fill light so the island isn't a black blob. Hemisphere 1.0, ambient? Let's use HemisphereLight(0x9fc4ff, 0x4a3b2a, 1.0) plus a weak fill DirectionalLight? No, keep hemisphere strong (1.2). And the sun intensity 2.5 with warm color.

Also the water specular path toward the sun will be gorgeous.

Let's set exposure 0.85.

Hmm the sky with a low sun (13°) is bright near the horizon and warm. Good.

Fog color: warm-ish pale: 0xc9d3dc or warm 0xd8d2c4. Let's use 0xbfcdd8 with a hint... For the sunset look, a horizon glow. Use fog color 0xc2ccd4. Hmm. I'll pick `0xb9c8d6`.

Let's proceed.

One more: Sky's mieCoefficient etc. Set turbidity 6, rayleigh 2, mieCoefficient 0.02, mieDirectionalG 0.8. Actually the example uses turbidity 10, rayleigh 3, mieCoefficient 0.005, mieDirectionalG 0.7 for a sunset. Let's use turbidity 8, rayleigh 2.5, mieCoefficient 0.006, mieDirectionalG 0.85.

Now write code with strict TS.

Concerns for strict TS:
- No implicit any.
- `(window as any)` casts.
- InstancedMesh instanceMatrix updates.
- Types of uniforms: use `THREE.ShaderMaterial` and set uniforms via `{ value: ... }`.

Let me write it.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

// ---------- helpers ----------
const f7 = (v: number): string => v.toFixed(7);
function smoothstep(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}
function clamp(x: number, a: number, b: number): number { return Math.min(b, Math.max(a, x)); }
```

Waves.

```ts
interface Wave { dirX: number; dirZ: number; wavelength: number; amplitude: number; speed: number; phase: number; k: number; omega: number; }
const RAW: Omit<Wave,'k'|'omega'>[] = [...]
const WAVES: Wave[] = RAW.map(w => { const m = Math.hypot(w.dirX, w.dirZ); const dirX = w.dirX/m, dirZ = w.dirZ/m; const k = 2*Math.PI/w.wavelength; return { ...w, dirX, dirZ, k, omega: w.speed*k }; });
```
Hmm, `Omit<Wave,'k'|'omega'>` — with spread, TS ok. Let me define a separate type for raw.

Actually to keep it simple:

```ts
type WaveDef = { dirX: number; dirZ: number; wavelength: number; amplitude: number; speed: number; phase: number };
type Wave = WaveDef & { k: number; omega: number };
```

Then:
```ts
const WAVES: Wave[] = WAVE_DEFS.map((w): Wave => {
  const m = Math.hypot(w.dirX, w.dirZ);
  const k = (2 * Math.PI) / w.wavelength;
  return { ...w, dirX: w.dirX / m, dirZ: w.dirZ / m, k, omega: w.speed * k };
});
```

heightAt:

```ts
function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) {
    h += w.amplitude * Math.sin((w.dirX * x + w.dirZ * z) * w.k - w.omega * t + w.phase);
  }
  return h;
}
```

GLSL generation:

```ts
const phase = (w: Wave, p: string, t: string): string =>
  `(${f7(w.dirX)} * ${p}.x + ${f7(w.dirZ)} * ${p}.y) * ${f7(w.k)} - ${f7(w.omega)} * ${t} + ${f7(w.phase)}`;

const WAVE_GLSL = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
${WAVES.map((w) => `  h += ${f7(w.amplitude)} * sin(${phase(w, 'p', 't')});`).join('\n')}
  return h;
}
vec2 waveGradient(vec2 p, float t) {
  vec2 g = vec2(0.0);
${WAVES.map((w) => `  g += ${f7(w.amplitude * w.k)} * cos(${phase(w, 'p', 't')}) * vec2(${f7(w.dirX)}, ${f7(w.dirZ)});`).join('\n')}
  return g;
}
`;
```

Note: `f7(w.amplitude * w.k)` — fine.

Now scene setup.

Renderer:
```ts
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.85;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```
Also style body margin 0? "The page has no other HTML." I can set document.body.style.margin = '0' and overflow hidden. That's not HTML, it's fine. Let's do it (helps avoid scrollbars).

Camera:
```ts
const camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.1, 1200);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);
```

Scene, fog:
```ts
const scene = new THREE.Scene();
const FOG_COLOR = new THREE.Color(0xb8c6d4);
scene.fog = new THREE.Fog(FOG_COLOR.getHex(), 55, 280);
```
Hmm, `new THREE.Fog(color, near, far)` accepts number or Color. Use hex.

Note: fog near/far for our ocean shader we pass the same values.

Sky:
```ts
const sky = new Sky();
sky.scale.setScalar(1000);
scene.add(sky);
const skyU = sky.material.uniforms;
skyU.turbidity.value = 8; ...
```
TypeScript: `sky.material` is typed as ShaderMaterial? In the addon's .d.ts, Sky class: `material: ShaderMaterial` maybe. The uniforms are `{ [uniform: string]: IUniform }`. Access via `sky.material.uniforms['turbidity'].value = 8;`. With strict TS and index access, that's fine if uniforms is typed as `{ [key: string]: THREE.IUniform }` (ShaderMaterial.uniforms is `{ [uniform: string]: IUniform }` — indexing by string gives IUniform, no error; noUncheckedIndexedAccess could complain but that's not in --strict).

Safer: `const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;` then `skyUniforms['turbidity'].value = 8;`.

Sky may not have a .d.ts with material typed; the addon is JS with types in `three/addons/objects/Sky.d.ts`? Three ships types for examples? In recent three, examples/jsm has .d.ts files? The npm package `three` includes `examples/jsm` JS files and types in `types/three/examples/jsm`? Hmm. The types are provided by @types/three which includes examples types. Anyway, `Sky` typing: class Sky extends Mesh with material: ShaderMaterial. I'll cast to be safe.

Let me store `const skyMat = sky.material as THREE.ShaderMaterial;`.

Sun:

```ts
const SUN_ELEVATION = 13;
const SUN_AZIMUTH = 215;
const sunDir = new THREE.Vector3();
const phi = THREE.MathUtils.degToRad(90 - SUN_ELEVATION);
const theta = THREE.MathUtils.degToRad(SUN_AZIMUTH);
sunDir.setFromSphericalCoords(1, phi, theta);
skyUniforms['sunPosition'].value.copy(sunDir);
```

Directional light:

```ts
const sun = new THREE.DirectionalLight(0xffe9c4, 3.0);
sun.position.copy(sunDir).multiplyScalar(120);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
const sc = sun.shadow.camera;
sc.near = 40; sc.far = 260;
sc.left = -60; sc.right = 60; sc.top = 60; sc.bottom = -60;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.06;
scene.add(sun);
scene.add(sun.target);
```
Default target at origin, already added? DirectionalLight.target is an Object3D at (0,0,0) that must be added to the scene for updates — actually since target.position is (0,0,0) and it's not moved, it works even without adding? The light's direction uses target.matrixWorld; if the target is not in the scene, its matrixWorld is identity (position 0,0,0) → fine. But if the target has no parent, matrixWorld updates lazily... matrixWorld is initialized to identity, so direction = position - 0. Works. I'll add it anyway for safety.

Shadow camera up vector: fine.

Hemisphere:
```ts
const hemi = new THREE.HemisphereLight(0xa8c8f0, 0x3a2e22, 1.1);
scene.add(hemi);
```

Also ambient small: `scene.add(new THREE.AmbientLight(0x8899aa, 0.25));` maybe skip.

Ocean geometry & material.

```ts
const OCEAN_SIZE = 400;
const OCEAN_SEGS = 256;
const oceanGeom = new THREE.PlaneGeometry(OCEAN_SIZE, OCEAN_SIZE, OCEAN_SEGS, OCEAN_SEGS);
oceanGeom.rotateX(-Math.PI / 2);
```
After rotateX(-π/2), position attribute y values become the original z (0) and z becomes -original y. So the plane spans x∈[-200,200], z∈[-200,200]. Good.

Shader uniforms:

```ts
const ampSum = WAVES.reduce((a,w)=>a+w.amplitude,0);

const oceanUniforms = {
  uTime: { value: 0 },
  uSunDir: { value: sunDir.clone() },
  uSunColor: { value: new THREE.Color(0xffe6b8) },
  uDeepColor: { value: new THREE.Color(0x0a2540) },
  uShallowColor: { value: new THREE.Color(0x12707f) },
  uZenithColor: { value: new THREE.Color(0x2f6bb0) },  // linear? Colors passed to shader are converted? 
  ...
};
```
Careful: THREE.Color values in uniforms — three converts colors to working color space? For ShaderMaterial custom uniforms, `THREE.Color` uniform values are uploaded as-is (r,g,b) — no conversion. Since the renderer's output is sRGB and materials work in linear space... For built-in materials, `material.color` is converted to linear working space by `ColorManagement`. For custom uniforms, the Color object's r/g/b are stored in whatever space you set them (Color.setHex converts to working color space if ColorManagement enabled? `setHex(hex, colorSpace = SRGBColorSpace)` converts from sRGB to the working color space (linear-srgb). Yes! In modern three, Color.setStyle/setHex converts sRGB → linear working space by default. So `new THREE.Color(0x0a2540)` holds linear values. Since our shader works in linear then the tonemapping/colorspace chunks apply, that's correct.

Good: use hex colors, they'll be linear in the uniform. 

Fog color: THREE.Fog color also converted to linear. Our shader mixes in linear space. Good.

Uniform declarations in GLSL: `uniform vec3 uDeepColor;` etc.

Let me write the whole shader.

Vertex shader:

```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying float vHeight;

${WAVE_GLSL}

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float h = waveHeight(p, uTime);
  pos.y += h;
  vec4 wp = modelMatrix * vec4(pos, 1.0);
  vWorldPos = wp.xyz;
  vHeight = h;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```

Note: interpolation of vHeight fine.

Fragment shader:

```glsl
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uZenithColor;
uniform vec3 uHorizonColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
uniform float uAmpSum;

varying vec3 vWorldPos;
varying float vHeight;

${WAVE_GLSL}

void main() {
  vec2 p = vWorldPos.xz;
  vec2 g = waveGradient(p, uTime);

  float dist = length(vWorldPos - cameraPosition);
  float detail = 1.0 - smoothstep(25.0, 180.0, dist);
  g.x += detail * 0.09 * cos(p.x * 2.3 + p.y * 1.7 - uTime * 2.6);
  g.y += detail * 0.09 * cos(p.y * 2.1 - p.x * 1.1 - uTime * 2.1);

  vec3 N = normalize(vec3(-g.x, 1.0, -g.y));
  vec3 V = normalize(cameraPosition - vWorldPos);
  float NdV = clamp(dot(N, V), 0.0, 1.0);
  float fresnel = 0.02 + 0.98 * pow(1.0 - NdV, 5.0);

  vec3 R = reflect(-V, N);
  float up = clamp(R.y, 0.0, 1.0);
  vec3 skyCol = mix(uHorizonColor, uZenithColor, pow(up, 0.5));
  float sunGlow = pow(clamp(dot(R, uSunDir), 0.0, 1.0), 8.0);
  skyCol += uSunColor * sunGlow * 0.9;

  float r = length(p);
  float shore = smoothstep(30.0, 13.0, r);
  vec3 waterCol = mix(uDeepColor, uShallowColor, shore * 0.9);
  // slight crest brightening (light through thin crests)
  waterCol += uShallowColor * 0.25 * smoothstep(0.2, 1.0, vHeight / uAmpSum);

  vec3 col = mix(waterCol, skyCol, fresnel);

  vec3 Hv = normalize(uSunDir + V);
  float ndh = clamp(dot(N, Hv), 0.0, 1.0);
  float spec = pow(ndh, 350.0) * 9.0 + pow(ndh, 30.0) * 0.35;
  col += uSunColor * spec;

  // foam
  float crest = smoothstep(0.45, 0.9, vHeight / uAmpSum);
  float shoreFoam = smoothstep(21.0, 14.0, r) * smoothstep(9.0, 14.0, r);
  float wob = 0.55 + 0.45 * sin(p.x * 1.7 + p.y * 1.3 + uTime * 1.4);
  float foam = clamp(crest * wob * 1.1 + shoreFoam * wob * 0.9, 0.0, 1.0);
  vec3 foamCol = vec3(0.92, 0.96, 1.0) * (0.55 + 0.45 * clamp(dot(N, uSunDir), 0.0, 1.0));
  foamCol += uSunColor * 0.15;
  col = mix(col, foamCol, foam);

  float fog = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fog);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Note the `#include` chunks must be at the end — they reference gl_FragColor. Fine.

Hmm: `smoothstep` with edge0 > edge1 (e.g. smoothstep(30.0, 13.0, r)) — GLSL undefined behavior if edge0 >= edge1. Actually the GLSL spec says results are undefined if edge0 >= edge1. Most implementations compute t = clamp((x-e0)/(e1-e0)) which works fine for reversed edges on most GPUs, but it's risky. Better to use `1.0 - smoothstep(13.0, 30.0, r)`. I'll do that everywhere for safety.

shore = 1.0 - smoothstep(13.0, 30.0, r).
shoreFoam = (1.0 - smoothstep(14.0, 21.0, r)) * smoothstep(9.0, 14.0, r).

Hmm, at r<9, smoothstep(9,14,r)=0 → no foam. Good.

crest: smoothstep(0.45, 0.9, vHeight/uAmpSum).

Detail ripple: adding 0.09*cos terms to the gradient. Max additional gradient magnitude ~0.13; fine.

Now the water color: uDeepColor 0x08243c, uShallowColor 0x1a7f8f? For a tropical sea: deep teal-blue 0x0b3a55, shallow turquoise 0x1e8c96. Let's use deep 0x07243a, shallow 0x1b8a94.

Zenith color for reflection: 0x2b6fb8? But the actual sky uses the Sky shader with a low sun; the sky near zenith is deep blue. Horizon color warm pale 0xd2c4a8? Let's set uZenithColor 0x2f6db5 (linear), uHorizonColor 0xcfd8dd with a warm tint: 0xe8d3b0? With a low sun the horizon is bright and warm. Use 0xdccfbd.

Fog color should match that: 0xc8ccd0? Let's use 0xc6cdd4 cooler. Hmm, the Sky at the horizon in the view direction (away from the sun) would be pale blue. I'll use 0xc3cdd6.

Now fog near/far: 60, 300. The far corner of the ocean is ~300 away → fully fogged. Good.

Now: does the ocean's fragment shader get cameraPosition? Yes as discussed.

Let's double check the fresnel with V pointing from surface to camera. reflect(-V, N) gives the reflected view direction. Good.

Now the boat.

```ts
function buildBoat(): THREE.Group {
  const boat = new THREE.Group();
  const hullMat = new THREE.MeshStandardMaterial({ color: 0xe8e2d6, roughness: 0.55, metalness: 0.05 });
  const woodMat = new THREE.MeshStandardMaterial({ color: 0x8a5a34, roughness: 0.85 });
  const sailMat = new THREE.MeshStandardMaterial({ color: 0xf5f0e2, roughness: 0.9, side: THREE.DoubleSide });
  ...
}
```

Hull shape:

```ts
const shape = new THREE.Shape();
shape.moveTo(-0.5, -1.9);
shape.lineTo(0.5, -1.9);
shape.quadraticCurveTo(0.72, -1.9, 0.7, -0.9);
shape.quadraticCurveTo(0.66, 0.6, 0.05, 1.95);
shape.quadraticCurveTo(-0.66, 0.6, -0.7, -0.9);
shape.quadraticCurveTo(-0.72, -1.9, -0.5, -1.9);
```
Hmm quadraticCurveTo(cx, cy, x, y). Path continuity fine.

Extrude:
```ts
const hullGeo = new THREE.ExtrudeGeometry(shape, { depth: 0.55, bevelEnabled: true, bevelThickness: 0.1, bevelSize: 0.08, bevelSegments: 3, steps: 1 });
hullGeo.rotateX(-Math.PI / 2);
hullGeo.rotateY(Math.PI);
hullGeo.translate(0, -0.18, 0);
hullGeo.computeVertexNormals();
```
After rotateX(-π/2): y in [-0.1, 0.65], z = -shapeY. After rotateY(π): x→-x, z→-z → z = shapeY. Good, bow at +z=1.95. translate y -0.18 → y ∈ [-0.28, 0.47].

Wait, bevelThickness extends in ±z of the extrusion. Yes.

Hull length: shape y from -1.9 to 1.95 → 3.85 ≈ 4 units. 

Deck: BoxGeometry(1.0, 0.06, 3.2) at y=0.46, z=-0.1. But the hull's top is rounded from the bevel; ok.

Actually a deck box of width 1.0 is wider than the hull at the bow (taper) so it'd stick out. Use 0.85 wide and 2.6 long, positioned z=-0.2. Fine.

Cabin: BoxGeometry(0.8, 0.55, 1.1) at y = 0.46+0.275 = 0.735, z = -0.5. Roof: BoxGeometry(0.9, 0.07, 1.2) at y=1.03, z=-0.5.

Mast: CylinderGeometry(0.045, 0.06, 3.2, 8) at y = 0.46 + 1.6 = 2.06, z = 0.25.

Sail: plane as described, positioned at (0, 2.1, 0.35). Sail height 2.2 → from 1.0 to 3.2; mast top at 3.66. Hmm mast is 3.2 tall starting at 0.46 → top at 3.66. Sail from 1.0 to 3.2 fits.

Sail geometry: PlaneGeometry(1.5, 2.2, 6, 10); rotateY(Math.PI/2) → in plane x=0, z=-origX, y=origY. Then bend: iterate position attribute, set x = 0.3*(1 - (z/0.75)^2)*(1 - (y/1.1)^2 * 0.3)? Let's just bend based on z: x = 0.32 * (1 - (z/0.75)^2). And maybe also taper? Keep simple.

Wait after rotateY(π/2): z = -x_orig where x_orig ∈ [-0.75, 0.75] → z ∈ [-0.75, 0.75]. Good.

Set:
```ts
const pos = sailGeo.attributes.position as THREE.BufferAttribute;
for (let i = 0; i < pos.count; i++) {
  const z = pos.getZ(i);
  const bulge = 0.3 * (1 - (z / 0.75) ** 2);
  pos.setX(i, bulge);
}
pos.needsUpdate = true;
sailGeo.computeVertexNormals();
```
Hmm computeVertexNormals after setting positions - fine.

Then sail mesh position (0, 2.1, 0.35) so the sail's z spans -0.4..1.1. Good.

Also a boom? skip.

Boat group: add hull, deck, cabin, roof, mast, sail. All castShadow. Also hull.receiveShadow = true.

Set boat.position.set(12, 0, 14).

Then per-frame update.

Now, the boat's pitch/roll sampling: use the boat's heading. Since yaw is basically 0 (bow along +z), sample:
- front: (x, z + 2.0)
- back: (x, z - 2.0)
- right: (x + 1.2, z)
- left: (x - 1.2, z)

Then:
```ts
const hF = heightAt(x, z + 2, t);
const hB = heightAt(x, z - 2, t);
const hR = heightAt(x + 1.2, z, t);
const hL = heightAt(x - 1.2, z, t);
const pitch = Math.atan2(hB - hF, 4); // hmm sign
```
Let's derive sign properly. Group rotation.x = a. A point at local (0, 0, 2) (front) goes to y = -2 sin a (since rotation about X: y' = y cos a - z sin a, with y=0 → y' = -2 sin a). We want y'_front = hF - hCenter. So -2 sin a = hF - hC → sin a = (hC - hF)/2 → a = asin((hC-hF)/2) ≈ atan2(hC-hF, 2). With hF > hC (front higher), a negative. Good: a = Math.atan2(hCenter - hFront, 2).

Similarly roll about Z: rotation.z = b. Point at local (1.2,0,0): x' = x cos b, y' = x sin b. So y'_right = 1.2 sin b. Want = hR - hC → sin b = (hR-hC)/1.2 → b = Math.atan2(hR - hC, 1.2).

Hmm, hC = heightAt(x, z, t) which we also use for group y. Use the average of the four samples as the center height maybe? Use y = hCenter + offset. Requirement: y = heightAt(x,z,t) + constant. Use that.

So:
```ts
boat.position.set(x, hC + 0.25, z);
boat.rotation.set(pitch, yaw, roll, 'YXZ')? 
```
With Euler order 'YXZ' the composition is Ry*Rx*Rz? Actually order 'YXZ' in three gives R = Ry * Rx * Rz? Per three's docs, Euler order 'YXZ' means rotations applied in that order... The resulting matrix for 'YXZ' is Ry·Rx·Rz? Let's check three's code for YXZ:

```js
} else if ( euler.order === 'YXZ' ) {
  const ce = c * e, cf = c * f, de = d * e, df = d * f;
  te[0] = ce + df * b;
  te[4] = de * b - cf;
  te[8] = a * d;
  ...
}
```
Not going to verify. Small angles, doesn't matter much. Use default 'XYZ' anyway; with small angles, order effects are negligible. But yaw isn't tiny if drifting rotation... keep yaw 0.

Use boat.rotation.set(pitch, 0, roll).

Wait rotation.x = pitch and rotation.z = roll with order XYZ: R = Rx*Ry*Rz. With y=0, R = Rx*Rz. Applying to (0,0,2): Rz first (z unchanged), then Rx: y = -2 sin a. Matches our derivation. Good.

Also add a slight vertical bob beyond the wave? Requirement says heightAt + offset. Keep exact.

Boat yaw: keep 0 or slowly oscillate ±0.06. Let's set yaw = 0.05 * Math.sin(t * 0.25) — tiny. But then pitch/roll derivation assumes bow along +z; small yaw fine.

Boat drift:
```ts
const bx = 12 + 2.6 * Math.sin(t * 0.055);
const bz = 14 + 2.6 * Math.cos(t * 0.043);
```
Max radius sqrt(14.6²+16.6²)=22.1 <25. Good.

Actually at t large these oscillate. Fine.

Also check the boat not intersecting the island: min radius? x from 9.4 to 14.6, z from 11.4 to 16.6 → radius ranges from sqrt(9.4²+11.4²)=14.8 to 22.1. Uh oh, at min it's 14.8, and the island waterline is at ~14. The boat could touch the shore. Hmm. Let's set drift smaller: 12 ± 2.0 sin, 14 ± 2.0 cos → radius 15.6..19.8. Still could be near shore but ok. Actually island waterline at r≈14. Boat at 15.6 is just offshore. Acceptable but might look like the boat is on the beach. Let's reduce island radius slightly? Or keep the boat nearer to (12,14) with small drift: ±1.2 → radius from sqrt(10.8²+12.8²)=16.7 to sqrt(13.2²+15.2²)=20.1. Good, keep ±1.2 and slower.

Alternatively move the island peak more to the -x,-z side? No, the island is centered at origin per spec.

Let's have drift amplitude 1.2.

Now island geometry.

```ts
const ISLAND_RADIUS = 16;
const ISLAND_PEAK = 9;
const ISLAND_SIZE = 64;
const ISLAND_SEGS = 128;
```

Height function with noise.

```ts
function hash2(x: number, z: number): number {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
function valueNoise(x: number, z: number): number {
  const xi = Math.floor(x), zi = Math.floor(z);
  const xf = x - xi, zf = z - zi;
  const u = xf * xf * (3 - 2 * xf);
  const v = zf * zf * (3 - 2 * zf);
  const a = hash2(xi, zi), b = hash2(xi + 1, zi), c = hash2(xi, zi + 1), d = hash2(xi + 1, zi + 1);
  return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}
function fbm(x: number, z: number): number {
  let f = 0, amp = 0.5, freq = 1;
  for (let i = 0; i < 4; i++) {
    f += amp * valueNoise(x * freq, z * freq);
    freq *= 2.03;
    amp *= 0.5;
  }
  return f; // ~0..1
}
```

Island height:

```ts
function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const t = r / ISLAND_RADIUS;
  const dome = ISLAND_PEAK * Math.pow(Math.max(0, 1 - t * t), 1.35);
  const sink = -1.9 * Math.pow(t, 3);
  const ridge = (fbm(x * 0.11 + 3.7, z * 0.11 - 1.3) - 0.5) * 2.6 * Math.max(0, 1 - t * 0.9) * smoothstep(0, 0.18, 1 - t)?? 
```
Hmm, careful: the noise should not dominate near the peak. Use factor (1 - t) * something. Let's do `ridge = (fbm(...) - 0.5) * 2.2 * Math.max(0, 1 - t * t)` — at t=0 gives ±1.1 peaks; at t=0.8 → factor 0.36 → ±0.4.

Total peak ≈ 9 + 1.1 = 10. Good within 5-15.

Also add fine detail: `detail = (fbm(x*0.55, z*0.55) - 0.5) * 0.6 * Math.max(0, 1 - t)`. Adds bumps.

Return dome + sink + ridge + detail.

Mesh: PlaneGeometry(ISLAND_SIZE, ISLAND_SIZE, ISLAND_SEGS, ISLAND_SEGS), rotateX(-π/2), then displace each vertex y. Then vertex colors. computeVertexNormals.

Vertex colors: need `color` attribute.

```ts
const positions = geom.attributes.position as THREE.BufferAttribute;
const colors = new Float32Array(positions.count * 3);
const sand = new THREE.Color(0xd9c48c); // linear
const grass = new THREE.Color(0x3f7a2a);
const rock = new THREE.Color(0x6b6157);
const wet = new THREE.Color(0x9e8b64);
for (let i = 0; i < positions.count; i++) {
  const x = positions.getX(i), z = positions.getZ(i);
  let h = islandHeight(x, z);
  positions.setY(i, h);
  ...
}
```
Wait: after rotateX(-π/2), position.y is 0 for all, and x,z are the grid coords. Set y = height. Good.

Colors computed after h known.

```
const r = Math.hypot(x, z);
const t = r / ISLAND_RADIUS;
// slope factor for rock on steep areas: approximate by radial derivative
const g1 = smoothstep(0.6, 2.2, h);      // sand → grass
const g2 = smoothstep(5.5, 8.5, h);      // grass → rock
const n = fbm(x*0.7+11.0, z*0.7-4.0);
let c = sand.clone().lerp(grass, g1);
c.lerp(rock, g2 * 0.9);
// mottling
c.multiplyScalar(0.9 + 0.2 * n);
// wet sand near waterline
const w = 1 - smoothstep(0.0, 1.2, h);  // high below water
c.lerp(wet, w * 0.5)?? 
```
Hmm, for h<0 below water, darken: multiply 0.6. Since hidden mostly, whatever.

Also for h<0.3, sand → wet dark sand. Fine.

Use `c.toArray(colors, i*3)` — Color.toArray exists and takes (array, offset). Good.

Set `geom.setAttribute('color', new THREE.BufferAttribute(colors, 3))`.

Island material: MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0, flatShading: false }). receiveShadow = true, castShadow = true.

Island mesh added to a group `islandGroup`; `__island = islandGroup`. Also the trunks go into the group.

Wait — "Expose the island (Mesh or Group) as __island; it receives shadows." Expose a group; set islandMesh.receiveShadow = true. Good.

Now palms.

For each palm i:
- angle a = i * (Math.PI / 3) + 0.35
- radius rr = 4.5 + 3.0 * hash-ish per i
- base x = cos(a)*rr, z = sin(a)*rr, y = islandHeight(x,z)
- lean direction: outward-ish: (cos(a), sin(a)) with lean magnitude ~1.0.

Hmm, palms at radius 4.5-7.5 → heights: t=0.28-0.47 → dome=9*(1-0.078)^1.35≈8.4 down to 9*(0.78)^1.35≈6.4. So palms high up on the hill. That's fine visually — palm crowns at ~10-12. But maybe some palms nearer the beach look better. Mix radii: 4.5, 7, 9, 6, 11, 5.5 → heights 6-8ish. Let's include one at radius 11 → h≈4.8. Fine.

Trunk construction:

```ts
function makePalmTrunk(base: THREE.Vector3, top: THREE.Vector3): THREE.BufferGeometry {
  const curve = new THREE.CatmullRomCurve3([
    base.clone(),
    base.clone().lerp(top, 0.33).add(new THREE.Vector3(0.15*leanX, 0, 0.15*leanZ)),
    ...
  ]);
}
```
Simplify: create points along the way with a lateral offset proportional to t^2.

```ts
const pts: THREE.Vector3[] = [];
const N = 5;
for (let i = 0; i <= N; i++) {
  const u = i / N;
  const p = base.clone().lerp(top, u);
  p.x += leanX * 0.55 * u * u;
  p.z += leanZ * 0.55 * u * u;
  pts.push(p);
}
const curve = new THREE.CatmullRomCurve3(pts);
const tube = new THREE.TubeGeometry(curve, 16, 0.16, 8, false);
```
TubeGeometry with constant radius 0.16 and radial segments 8 → 16*8 = ~144 verts. Fine. To taper, we could scale radius via modifying... Let's skip taper or implement a simple taper by post-processing the geometry: TubeGeometry vertices are generated ring by ring; hard to identify. Skip taper.

Actually a tapered palm trunk looks much better. Let me write a custom tapered tube.

```ts
function taperedTube(points: THREE.Vector3[] /* curve points */, baseRadius: number, tipRadius: number, radialSegs: number): THREE.BufferGeometry {
  const curve = new THREE.CatmullRomCurve3(points);
  const segs = 20;
  const frames = curve.computeFrenetFrames(segs, false);
  const positions: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    const p = curve.getPointAt(u);
    const radius = baseRadius + (tipRadius - baseRadius) * u;
    const n = frames.normals[i];
    const b = frames.binormals[i];
    for (let j = 0; j < radialSegs; j++) {
      const ang = (j / radialSegs) * Math.PI * 2;
      const sin = Math.sin(ang), cos = -Math.cos(ang);
      positions.push(
        p.x + radius * (cos * n.x + sin * b.x),
        p.y + radius * (cos * n.y + sin * b.y),
        p.z + radius * (cos * n.z + sin * b.z)
      );
    }
  }
  for (let i = 0; i < segs; i++) {
    for (let j = 0; j < radialSegs; j++) {
      const a = i * radialSegs + j;
      const bIdx = i * radialSegs + (j + 1) % radialSegs;
      const c = (i + 1) * radialSegs + j;
      const d = (i + 1) * radialSegs + (j + 1) % radialSegs;
      indices.push(a, bIdx, d, a, d, c);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}
```
Wait, frames.normals has length segs+1? computeFrenetFrames(segments, closed) returns normals length segments+1. Yes.

Also need u from getPointAt vs getPoint — using getPointAt(u) requires arc-length parameterization which works for curves; fine.

Careful with `frames.normals[i]` typing: Vector3[]. Fine.

Also ring at i=segs uses radius tipRadius — good, and we get a cone-ish top. Fine.

Trunk material: MeshStandardMaterial({ color: 0x9a7a4a, roughness: 0.9 }).

Crown: at the top point (base + lean offset + up). The leaves InstancedMesh handles visual crown; maybe add a small sphere as coconut cluster? Not needed.

Leaf instancing:

```ts
const LEAVES_PER_PALM = 9;
const leafGeom = makeLeafGeometry();
const leafMat = new THREE.MeshStandardMaterial({ color: 0x2f7a3a, roughness: 0.7, metalness: 0.0, side: THREE.DoubleSide });
const leaves = new THREE.InstancedMesh(leafGeom, leafMat, PALMS.length * LEAVES_PER_PALM);
leaves.castShadow = true; leaves.receiveShadow = true;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(leaves);  // or island group
```
Add to the island group so it's part of the island. But `__leaves` exposed separately. Add to scene is fine; but position matrices use world coordinates (since island is at origin, same). Add to scene root to keep world coords simple. Actually the island group is at origin with no transform, so either works. Add to scene.

Instance data: for each palm, for each leaf j:
- azimuth = j * (2π/9) + palmAngleOffset
- tilt base = -0.35 + 0.15*... variation (droop)
- scale = 1.0
- phase = per-instance phase.

Store base data in arrays; each frame compute:

```ts
const dummy = new THREE.Object3D(); // or use matrix composition
const qYaw = new THREE.Quaternion();
const qTilt = new THREE.Quaternion();
const axisY = new THREE.Vector3(0, 1, 0);
const axisZ = new THREE.Vector3(0, 0, 1);
const q = new THREE.Quaternion();
const pos = new THREE.Vector3();
const scaleVec = new THREE.Vector3();
const mat = new THREE.Matrix4();
```
Per instance per frame:
```ts
const sway = Math.sin(t * 1.7 + phase) * 0.13 + Math.sin(t * 2.9 + phase * 1.7) * 0.06;
const az = baseAz + sway * 0.6;
const tilt = baseTilt + sway;
qYaw.setFromAxisAngle(axisY, az);
qTilt.setFromAxisAngle(axisZ, tilt);
q.copy(qYaw).multiply(qTilt);
mat.compose(crownPos, q, scaleVec);
leaves.setMatrixAt(idx, mat);
```
Then `leaves.instanceMatrix.needsUpdate = true;` each frame.

Set the initial matrices too (before first frame) so it looks right on frame 1.

Leaf geometry function:

```ts
function makeLeafGeometry(): THREE.BufferGeometry {
  const L = 2.6;
  const segs = 10;
  const positions: number[] = [];
  const indices: number[] = [];
  const up = new THREE.Vector3(0, 1, 0);
  // build along +X, drooping in -Y, width in Z
  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    const x = u * L;
    const y = -0.85 * u * u * L * 0.5; // droop
    const w = 0.30 * Math.sin(Math.PI * Math.pow(u, 0.75)) + 0.02;  // width half
    // two verts, plus a slight V fold
    positions.push(x, y - 0.05, w);
    positions.push(x, y - 0.05, -w);
    // center rib vertex? skip
  }
  for (let i = 0; i < segs; i++) {
    const a = i * 2, b = i * 2 + 1, c = (i + 1) * 2, d = (i + 1) * 2 + 1;
    indices.push(a, b, c, b, d, c);
  }
}
```
Hmm winding/normals: with DoubleSide it doesn't matter much. computeVertexNormals will produce something.

Width: at u=0, sin(0)=0 → w = 0.02 (narrow tip at base — palm leaflets attach at the base, so narrow base is right). At u=0.5, sin(π*0.5^0.75)= sin(π*0.594)=sin(107°)=0.956 → w=0.30. At u=1 → sin(π)=0 → 0.02. Good, tapered both ends.