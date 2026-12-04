The user wants a complete TypeScript/Three.js scene with:

1. Ocean: large water surface (400x400), animated vertex shader, sum of 3+ directional waves, good shading (normals, deep/shallow color, Fresnel, sun specular, foam), expose `__ocean = { heightAt, time }`.
2. Boat: primitives (hull, deck/cabin, mast, sail), ~4 units long, floating at (12, 0, 14), follows wave height and slope, expose `__boat`, meshes cast shadows.
3. Island: procedural, 30-50 units across, peak 5-15 units, sand/grass/rock vertex colors, 5+ palm trees with curved trunk and leaf crown; ALL leaves as ONE InstancedMesh with 30+ instances, sway via instance matrix updates every frame, expose `__leaves` and `__island`, island receives shadows.
4. Light/atmosphere: Sky addon with sun, DirectionalLight matching sun direction, shadows, hemisphere/ambient fill, fog, ACES tone mapping, sRGB.
5. Camera: exactly (35, 12, 35) looking at (0,2,0), OrbitControls allowed but start there.
6. Performance: ocean grid ≤256 segments, shadow maps ≤2048.

Constraints:
- Import Three.js as `import * as THREE from 'three'`, addons from 'three/addons/...'.
- One complete TypeScript file.
- Compile with tsc --strict, zero errors.
- Expose `__scene`, `__camera`, `__renderer`, `__ready`.
- No external assets.
- Use `renderer.setAnimationLoop`.
- Delta time based motion.

Let me carefully design this.

**Ocean shader:**

I'll use ShaderMaterial with custom vertex and fragment shaders.

Waves: at least 3 Gerstner or sine waves with different directions, wavelengths, speeds. I'll use Gerstner waves for nicer look but the requirement says "heightAt returns the vertical displacement your shader applies at the undisplaced position (x, z) at wave time t (for Gerstner waves ignore the small horizontal shift)". So I can implement Gerstner in the shader and in JS matching the y component only.

Actually, to keep the match simpler and robust, I could use pure sine waves (vertical only) — but Gerstner gives sharper crests and looks better. Gerstner y component: y = sum A_i * sin(dot(D_i, xz) * w_i + t * s_i ... ). Actually Gerstner: 
- x += Q*A*D.x*cos(f)
- z += Q*A*D.y*cos(f)
- y = A*sin(f)
where f = w * dot(D, p) + phi * speed * t.

The y displacement only depends on the original position, so heightAt(x,z,t) computing sum A sin(f) matches the shader exactly at the undisplaced position. 

Normals for Gerstner: computed via partial derivatives. I'll compute normals analytically in the vertex shader.

Let me define 4 waves:

```
const WAVES = [
  { dir: [1.0, 0.3], amp: 0.55, len: 60.0, speed: 1.1, steep: 0.12 },
  { dir: [-0.7, 0.8], amp: 0.35, len: 31.0, speed: 1.4, steep: 0.10 },
  { dir: [0.2, -1.0], amp: 0.25, len: 18.0, speed: 1.9, steep: 0.08 },
  { dir: [-0.4, -0.6], amp: 0.16, len: 9.0, speed: 2.6, steep: 0.06 },
];
```

Wavelength ~ 60 → crest-to-trough = 2*0.55 = 1.1 units. Good within 0.5–2.

I'll build GLSL strings with the wave constants injected, and mirror the same constants in JS for `heightAt`. To guarantee match, I'll generate the JS constants from the same array and build the GLSL string from that array.

Water size: 400x400 plane, 256x256 segments.

Wave time: `waveTime = elapsed` seconds, maybe scaled. Expose `time()` returning current shader time, and `heightAt(x,z,t)`.

Fragment shader:
- normal from vertex (interpolated).
- deep color (e.g., #0a3d62 / teal), shallow color (turquoise #2ec4b6-ish).
- depth-based? Without depth texture, use distance to island? Simpler: use wave height to lighten crests (shallow-ish color on crests), plus fresnel to sky color.
- Fresnel: pow(1 - max(dot(viewDir, normal),0), 5) mix sky color.
- Sun specular: Blinn specular with sun dir, high exponent, multiplied by sun color.
- Foam: based on wave height (crest) plus shoreline distance? Shore foam: I can compute distance from island center vs island "radius at water level" — approximate. The island is procedural with known radius function. I can pass the island radius function to the shader? Simpler: foam = smoothstep on crest height (y near max) plus noise. Also add shore foam via distance: island radius at waterline ~ R0 = 20 (varies). Foam band where distance to origin between R0-3 and R0+2. But island radius varies by angle. I could pass a small noise... To keep it simple, I can compute shore distance using the same island generation in JS and bake a "water depth" texture? That's external. Alternative: compute shore foam analytically in shader using a radial falloff approximating the island's average radius with a sinusoidal angular modulation. Hmm.

Simpler approach: island uses a radial function `r(theta)` for its radius at a given height. The waterline radius is a function of theta. I can bake the island's waterline radius as a 1D texture (DataTexture, e.g., 256 samples around the circle) and pass to the water shader; then shore foam = smoothstep based on (distance - waterlineRadius). That's elegant and matches the island exactly. The island generation: for angle θ, find radius where height = 0. I can compute that in JS when generating the island mesh: for each of N angles, sample the height function h(r, θ) and find root near waterline. Store in a Float32Array DataTexture (or a simple float array texture via DataTexture with RedFormat). Then in water fragment shader, sample and compute shore distance.

Alternatively, simpler: keep island height function analytic and analytic-ish: h = peak * smoothstep-ish of (1 - (d/R)^2) times angular noise. Waterline radius where h=0 → d = R(θ) * noise factor... The angular noise breaks analytic inversion. Baking a DataTexture is clean. Let's do that: `waterlineRadius` texture, sampled by angle atan(z,x). Actually I need the radius as function of angle only: r_w(θ). In shader: θ = atan(z, x); r = length(xz); d = r - r_w(θ). Foam = smoothstep(2.5, 0.0, abs(d + something))? Foam strongest right at shoreline and slightly inside... Actually water inside the island doesn't exist (the island mesh covers it), but the water plane extends under the island; the island occludes it. Foam band: where d in [-2, +1.5] roughly. Also multiply by wave crest factor and a time-varying noise for moving foam.

Also add a generic foam texture from a procedural noise in shader (hash-based value noise).

Normals: compute analytic normal of Gerstner waves:

For wave i with direction D (normalized), amplitude A, wavelength L, w = 2π/L, speed s, phase φ = w * dot(D, p) + t * s * (2π/λ?)... Let me define f = w * (dx*x + dz*z) + t * speed. To match heightAt exactly, define speed as angular frequency ω directly. So f_i = w_i * dot(D_i, p) + ω_i * t. y_i = A_i * sin(f_i).

Normal: 
- dydx = sum A_i * cos(f_i) * w_i * D_i.x
- dydz = sum A_i * cos(f_i) * w_i * D_i.y
- normal = normalize(vec3(-dydx, 1, -dydz)) for sine waves.

For Gerstner, horizontal displacement affects normal; but we can just use the sine-based normal (approximation). That's fine — heightAt matches y exactly, and the picture uses the same normal function. The requirement says "The two must match the picture" — meaning heightAt must return the actual vertical displacement the shader applies. Using sine-normalals for shading is independent; that's fine.

I'll use Gerstner for xz displacement (makes crests sharper) and sine for y. Then normals from analytic Gerstner derivatives:

Gerstner: 
- P.x = x + Q * A * D.x * cos(f)
- P.z = z + Q * A * D.y * cos(f)
- P.y = A * sin(f)

Partial derivatives w.r.t. x and z give tangent/binormal; normal = cross. The standard formula:

For each wave:
- wa = w * A
- fx = D.x, etc.
- S (slope) contributions:
  - dP/dx: 
    - dx/dx = 1 - Q*wa*D.x² * sin(f)
    - dz/dx = -Q*wa*D.x*D.y * sin(f)... 

This is getting complicated. Standard GPU Gems Gerstner normal:

```
// tangent and binormal
T = (1 - sum Q_i*wa_i*D_i.x²*sin(f_i), sum wa_i*D_i.x*cos(f_i), -sum Q_i*wa_i*D_i.x*D_i.y*sin(f_i))
B = (-sum Q_i*wa_i*D_i.x*D_i.y*sin(f_i), sum wa_i*D_i.y*cos(f_i), 1 - sum Q_i*wa_i*D_i.y²*sin(f_i))
N = cross(B, T) → then normalize, ensuring y positive.
```

Hmm wait cross(B,T) = B × T. Let me just compute:

T = ( Tx, Ty, Tz ), B = ( Bx, By, Bz ).
N = B × T = (By*Tz - Bz*Ty, Bz*Tx - Bx*Tz, Bx*Ty - By*Tx).

That's the correct outward/up normal. I'll implement that in GLSL and in JS (JS only needs y displacement though). Actually JS heightAt only needs y, easy.

But honestly, using sine normal approximation is visually fine and simpler. But Gerstner normals look better (sharper). Let me implement the full Gerstner normal in GLSL; it's not that much code. JS heightAt: sum A*sin(f) where f uses original (x,z). 

One nuance: the boat samples heightAt at world x,z; the shader displaces vertices. Since the vertex shader starts from the original plane vertex positions, y at undisplaced (x,z) equals exactly sum A sin(f). Good — matches.

I'll write the wave computation as a GLSL function string generated from the wave params, and a JS function with the same params. To avoid mismatch, define params once in a TS array and template both.

```ts
interface WaveDef { dirX: number; dirZ: number; amp: number; wavelength: number; omega: number; q: number; }
```

GLSL generation:

```
const waveGLSL = WAVES.map(w => {
  const k = (2*Math.PI/w.wavelength);
  return `
  {
    vec2 D = vec2(${f(w.dirX)}, ${f(w.dirZ)});
    float A = ${f(w.amp)};
    float W = ${f(k)};
    float O = ${f(w.omega)};
    float Q = ${f(w.q)};
    float f = W * dot(D, p.xz) + O * t;
    float s = sin(f); float c = cos(f);
    y += A * s;
    px += Q * A * D.x * c;
    pz += Q * A * D.y * c;
    // normal accumulators
    ...
  }`
}).join('\n');
```

Careful: D must be normalized. I'll normalize dir in the definition.

For the normal, easier formulation: compute normal via analytic derivatives of the *height* including Gerstner horizontal shift correction... The GPU Gems approach for Gerstner normal:

N.x = sum? Actually let me derive:

P(x,z) = (x + Σ Q_i A_i D_i.x c_i, Σ A_i s_i, z + Σ Q_i A_i D_i.y c_i), where s_i = sin(f_i), c_i = cos(f_i), f_i = W_i (D_i·(x,z)) + O_i t.

∂P/∂x:
- dx: 1 + Σ Q_i A_i D_i.x * (-W_i D_i.x s_i) = 1 - Σ Q_i A_i W_i D_i.x² s_i
- dy: Σ A_i W_i D_i.x c_i
- dz: Σ Q_i A_i D_i.y * (-W_i D_i.x s_i) = -Σ Q_i A_i W_i D_i.x D_i.y s_i

∂P/∂z:
- dx: -Σ Q_i A_i W_i D_i.x D_i.y s_i
- dy: Σ A_i W_i D_i.y c_i
- dz: 1 - Σ Q_i A_i W_i D_i.y² s_i

T = ∂P/∂x, B = ∂P/∂z. Normal = B × T? We want up-facing: cross(∂P/∂x, ∂P/∂z) points... Let's compute with flat case: T=(1,0,0), B=(0,0,1) → T×B = (0*1-0*0, 0*0-1*1, 0) = (0,-1,0). B×T = (0*0-1*0, 1*1-0*0, 0-0)= (0,1,0). So N = B × T = (By*Tz - Bz*Ty, Bz*Tx - Bx*Tz, Bx*Ty - By*Tx).

Good.

In JS heightAt, I only need y, so I don't need the normal in JS.

For the boat pitch/roll, the spec says "its pitch and roll follow the wave slope (sample heightAt in front of, behind and beside the hull)". So use finite differences on heightAt in JS — good, independent of shader normal.

**Sky:** Use Sky addon from 'three/addons/objects/Sky.js'. Set sun position from elevation/azimuth, compute sun direction, pass to directional light. Sky setup:

```ts
const sky = new Sky();
sky.scale.setScalar(2000);
const uniforms = sky.material.uniforms;
uniforms.turbidity.value = 6;
uniforms.rayleigh.value = 1.5;
uniforms.mieCoefficient.value = 0.005;
uniforms.mieDirectionalG.value = 0.8;
const sun = new THREE.Vector3();
const phi = THREE.MathUtils.degToRad(90 - elevation);
const theta = THREE.MathUtils.degToRad(azimuth);
sun.setFromSphericalCoords(1, phi, theta);
uniforms.sunPosition.value.copy(sun);
```

Then DirectionalLight positioned at sun * some distance, castShadow, shadow camera ortho covering ~[-40, 40] etc.

Fog: `scene.fog = new THREE.Fog(fogColor, 100, 900)` — blends ocean into horizon. Fog color should roughly match horizon color (light blue). Sky dome at scale 2000 — fog might affect sky? Sky material has `fog: false` by default (ShaderMaterial ignores fog unless defined). Fine.

Tone mapping: `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.6;` outputColorSpace = SRGBColorSpace (default in r152+? default is SRGB already). Set explicitly.

**Island:**

Procedural: create a radial heightfield disc mesh. Use PlaneGeometry or a custom polar grid. Simplest good-looking: use `THREE.PlaneGeometry(size, size, seg, seg)` rotated flat, displace y by h(x,z), color by height, compute normals. Size ~ 90x90 with 128 segments — island 30-50 across. h(x,z):

Let d = length(x,z). Base island radius R = 22 (so diameter 44 at waterline, within 30-50 across? "about 30 to 50 units across" — the island's full width; waterline diameter 44 is fine, maybe R=18 → 36 across. Let's aim ~40: R=20.)

h(d, θ):
- angular noise: n(θ) = 1 + 0.18*sin(3θ+1.7) + 0.12*sin(7θ+0.4) + small hash noise. Use a smooth function so waterline texture matches: r_w(θ) = R * n(θ) roughly (where h crosses 0).
- peak: H = 9 units at center-ish with offset center for natural look. Let's put peak near center with slight offset.
- h = H * profile(t) where t = clamp(1 - d/(R*n(θ)), 0..1)? To get sloping beach then steeper middle: use profile = pow(smoothstep-ish). Something like: h = H * (1 - t^1.6)^? Let me think.

Common: h = H * max(0, 1 - (d / R_eff)^p) with p ~ 1.8 gives cone; to get beach flat near water then rise: use h = H * (1 - smoothstep(0,1,u))^... Let me define u = clamp(d / R_eff, 0, 1). Height above water: h = H * pow(1 - u, 1.5) * (1 + 0.3*(1-u)*noise)? Plus a bump for a hill peak: add a gaussian bump: H2 * exp(-((d-8)^2)/30) etc. Simpler approach:

h(x,z) = ridge-like: 
```
const u = d / rEff; // rEff = R * n(θ)
if (u >= 1) h = -2 * (d - rEff) * 0.15 → continue slope below water (seabed) 
h = H * Math.pow(Math.max(0, 1 - u), 1.6) + peakBump
```

Add a secondary hill: `+ 4 * Math.exp(-((dx*dx+dz*dz))/ (2*6*6))` maybe. Keep peak within 5-15 above water: H=7 plus bump 3 → 10 at center. Good.

Seabed: below waterline extend downward so no clipping at the edges where plane ends: make plane big enough (e.g., 120x120) and h goes to like -4 at edge, fine. But then island mesh under water is visible through transparent water? Water will be opaque-ish (we can make it opaque; transparency complicates). I'll make water opaque (no transparency) — simpler, still looks great with fresnel etc. Actually slight transparency near shore looks nicer but depth sorting issues; keep opaque with shallow color near shore instead. The island mesh below waterline will be hidden by opaque water. But the seabed slope below the water plane near shoreline could z-fight? No, water is a plane at y≈0 (displaced by waves), seabed goes below; fine.

Vertex colors:
- sand: #E8D8A8-ish (0xe6d3a3), slightly darker wet sand near waterline.
- grass: #58a05c / #69a85f with variation.
- rock: #8d8578 on steep slopes and near peak maybe.

Color logic by height h and slope:
- h < 0.6: sand (also wet band 0.2-0.6 darker)
- 0.6 < h < 2.2: blend sand→grass
- grass up to h ~ 6 with noise patches (mix in darker green/rock via noise)
- slope > threshold → rock
- h > 7 → rock near top (mountain rock).

Compute slope from normal y.

Compute normals via computeVertexNormals after displacement.

Island geometry: PlaneGeometry(140, 140, 160, 160)? That's 25k verts, fine. But a plane wastes verts under deep ocean; better polar grid. A plane is simplest; the underwater part is invisible anyway. Use 160x160 segments on 140 units → 0.875 unit resolution, decent.

Hmm, but for smooth shore foam matching, I need the waterline radius texture: sample h along ray for each θ to find h=0 crossing. Since h is monotonically decreasing in d (mostly), scan d from 0 to rEff*1.6 in steps and find first sign change from + to -. Store in DataTexture 512x1 (RedFormat, FloatType). In shader sample by angle: u = (atan(z,x)+π)/(2π). Wait atan in GLSL: atan(z, x) gives angle from +x axis in (-π, π]. Map to [0,1): u = (a + π)/(2π). Sample texture with clamp/wrap. Then shoreDist = length(xz) - texel. Foam where shoreDist in [-1.5, 2.5] etc.

Also the water plane must be large: 400x400. Under the island the water plane is beneath the island mesh — island mesh is opaque, drawn over. Water displaced by waves near shore will intersect the beach — nice effect with foam.

Edge case: the island mesh must be at y=0 base... The beach slopes through y=0, water waves ±1.1 units — the intersection looks natural.

**Palm trees:**

At least 5 palms. Each palm: curved trunk (series of stacked cylinder segments or a TubeGeometry along a curve), crown of leaves (each leaf a plane/bent plane geometry). ALL leaves across ALL palms in ONE InstancedMesh with ≥30 instances. So e.g., 6 palms × 7 leaves = 42 instances.

Leaves sway: update instance matrices every frame with a wind rotation, set `instanceMatrix.needsUpdate = true`.

To animate: store per-instance base matrix data (position, quaternion from leaf orientation, scale, phase). Each frame compute rotation around leaf base axis by angle = sin(t*1.5 + phase) * 0.12 plus maybe global wind direction sway. Recompose matrix: `matrix.compose(pos, quat, scale)` where quat = baseQuat * swayQuat.

Leaf geometry: create a leaf shape — use a plane bent downward, tapered. I can build a custom BufferGeometry: a leaf as a strip of segments along length, width tapering, drooping curve. Or use `THREE.PlaneGeometry(0.5, 2.4, 1, 6)` then bend: rotate vertices so it arcs. Simpler: create leaf via manual vertex data: for i in 0..N along length, width w(t) = sin-ish taper, y droop = -t²*1.2, slight V fold across width. That's prettier. Build BufferGeometry with positions, normals up-ish, and colors? Use MeshStandardMaterial with vertexColors? For instanced mesh, single material; color variation via instance color (setColorAt). 

Trunk: curved — stack of short cylinders along a quadratic bezier curve, or use TubeGeometry with CatmullRomCurve3, plus slight radius taper — TubeGeometry has fixed radius; acceptable, or build custom with rings. I'll build a custom curved trunk: for i in 0..segs, ring of vertices at curve point with radius tapering; generate positions/normals manually — or simpler: use several merged cylinders? Without BufferGeometryUtils merging is manual. TubeGeometry from 'three' is available in core: `THREE.TubeGeometry(path, tubularSegments, radius, radialSegments, closed)`. Radius fixed 0.18 — fine for stylized palm. Add ring bumps? Skip.

But trunk needs to be a mesh (not instanced requirement only for leaves). 6 trunks = 6 meshes, each castShadow. Good.

Coconuts: small spheres cluster — nice touch, optional. Add 2-3 small spheres per palm as part of a group (cheap).

Palm placement: choose 6 positions on island where h is between 0.8 and 4 (beach/grass), compute y via same height function. Slight random rotation and lean.

Leaf orientation: leaves radiate from trunk top, pointing outward and downward, rotated around trunk axis, with per-leaf tilt variation. Base quaternion: first rotate leaf geometry (built pointing +Y length? or +Z?) Let me build leaf along +Z? Easier: build leaf along +Y (length axis), then orient with quaternion: rotate to direction. For each leaf: azimuth φ around trunk, pitch θ from horizontal down ~ 20-45°. Compose base quaternion from Euler( pitch, azimuth, roll, 'YXZ' )? Let me define: leaf geometry extends along +Y with droop. Then set quaternion = Q_azimuth(φ) * Q_tilt(tilt) where Q_tilt rotates +Y toward... Q_tilt = rotation about X by (90°-tilt)? Hmm.

Simpler: leaf along +Y. Apply quaternion q = qYaw(φ) * qPitch(α) where qPitch rotates around X axis by α so +Y tilts toward +Z... then yaw rotates around Y. If leaf built along +Y, pitch by α=70° makes it nearly horizontal pointing +Z after yaw. Let me define: qPitch(α) rotates around the X axis by angle α (right-hand rule: +Y rotates toward +Z for positive α? Rotation about X: Y→Z for +90°). Yes: rotating +Y about X by +90° gives +Z. So with α ≈ 65-80° from vertical, leaf points mostly outward+down? No wait — droop is built into geometry along its length; the leaf tip curves down in local -Y? If leaf geometry curves in local XZ... ugh.

Cleaner: build leaf geometry along +Z (length axis), drooping in -Y (curve downward), width in X. Then orientation: qYaw(φ) * qPitch(downAngle) where qPitch rotates about X: +Z rotating about X by -angle? Rotation about X by angle β: +Z → toward +Y for positive? Right-hand rule about +X: Y→Z, Z→−Y. So rotating +Z about X by -30°: +Z tilts upward toward +Y? Let's compute: R_x(β): y' = y cosβ - z sinβ; z' = y sinβ + z cosβ. Vector (0,0,1) → (0, -sinβ, cosβ). For β = -30°: (0, sin30=0.5? wait -sin(-30°)=+0.5, cos=0.866) → (0, 0.5, 0.866): tilts up. For β=+30°: (0,-0.5,0.866) tilts down. So qPitch = rotation about X by +tiltDown gives downward-angled leaf. Then yaw about Y by φ. Base quat = Qy(φ) ⊗ Qx(β). Order: apply pitch first then yaw: quaternion.multiply order — q = qYaw.multiply(qPitch) applies qPitch first? In three.js, a.quaternion.multiply(b) → a = a*b, and v' = a*b*v applies b first. So q = new Qy(φ).multiply(qx(β)) applies pitch then yaw. 

Leaf geometry along +Z with droop -Y, fold along center (V cross-section). Build manually:

```
segments L=8, width profile w(t)= W * sin(π * min(t*1.15,1))^0.8? 
```
Simpler: w(t) = W * (1-t)^0.7 * smoothstep(0,0.15,t) — taper at tip and at base.
Center line: y(t) = -droop * t², z(t) = L * t.
Cross-section: for s in [-1, 0, 1] (3 verts across): x = s*w/2, y += fold * |s| * w * 0.5 (V shape raising edges), z same.
Normals: approximate up: compute per-vertex normal roughly (0,1,0) rotated? Just compute normals via computeVertexNormals on indexed geometry. Fine.

Use MeshStandardMaterial, side: DoubleSide, color base green with vertex color gradient? Use instanceColor for hue variation (InstancedMesh.setColorAt). Leaves material vertexColors false; instance color multiplies material color? In three r150+, instanceColor works with standard material automatically when setColorAt used. Set material color white and per-instance green shades.

Sway: each frame, for each instance i: basePos (trunk top), baseQuat, phase, scale. sway angle a = sin(t*1.6 + phase) * 0.10 + sin(t*0.7 + phase*1.7)*0.05; also a small twist. q = Qy(globalWind?) — apply sway as additional rotation about X (local pitch): qFinal = baseQuat * qx(a)? That rotates leaf up/down locally — good flutter. Compose matrix: compose(basePos, qFinal, scaleVec). setMatrixAt. needsUpdate = true.

Performance trivial (42 matrices).

Trunk top position: trunk curve from base (0,0,0) to top with lean; top = curve.getPoint(1). Place crown group there; leaf positions relative to crown. For instance matrices in world space? InstancedMesh added to scene root — matrices must be world. Compute world pos: palmPos + rotated local offsets. Simpler: add InstancedMesh to the scene, compute world matrices manually: for palm at position P with rotation ψ and lean... To reduce complexity: build palm crown in local space (trunk top at local origin after trunk curve?), compute world matrix = palmMatrix * localMatrix. I'll compute per-leaf local matrix then multiply by palm's world matrix (Object3D.updateMatrixWorld? I can just compose: M_palm = T(P) * R_y(ψ) * R_lean). Fine — I'll keep palms static: build palm trunk meshes as actual meshes with geometry positioned in world coordinates directly (bake transforms), and leaves instanced with world matrices computed from same params. Then no parent transforms needed.

Actually simpler: create a THREE.Group per palm, positioned/rotated; trunk as child mesh with local geometry; leaves instanced globally with world matrices computed as palmGroup.localToWorld(localLeafMatrix). But updating every frame needs palmMatrixWorld — static so compute once after first updateMatrixWorld. OK.

Even simpler: compute everything manually. Palm params: pos (px, py, pz), yaw, lean angle & direction. Trunk curve points: base at (0,0,0), control (lean*0.4, h*0.5, ...), top (lean, h, 0) in local. Build TubeGeometry from CatmullRomCurve3 of those points, radius 0.16. Trunk mesh at palm group. Top local point = curve end. Then leaf local pos = top, leaf quats as above. World leaf pos = yaw-rotate(top) + pos (py + top.y). World quat = qYaw(yaw) ⊗ qLean(lean about axis) ⊗ qPitch ⊗ qYaw(φ)... I can just create an Object3D per palm? Overkill.

Cleanest: create palm Group at (px, py, pz) with rotation.y = yaw. Add trunk mesh (local). Then compute palm.updateMatrixWorld(true), and for each leaf: local Matrix4 = compose(topLocal + offsetRotated?, quat, scale); world = palm.matrixWorld * local. But leaves are instanced globally; store per-leaf palm reference + local matrix; per frame world = palm.matrixWorld * (compose(top, swayQuat, scale)). We need topLocal constant — store it. Good: 6 Object3D palm groups created but only trunk/coconut meshes added; groups are invisible containers. That's fine and clean.

Hmm wait, instanced mesh matrices are in the instanced mesh's local space. If InstancedMesh is child of scene, world = local. Good.

Trunk top world = palm.matrixWorld * Vector4(topLocal,1). Compute once after scene.updateMatrixWorld.

Wind sway: swayQuat about local X (leaf's pitch axis) plus maybe twist about Z: qSway = qx(a1) * qz(a2)? Apply as world? Apply in leaf local space: qFinal = baseQuat * qSwayLocal. Where baseQuat = qPitch(β)⊗qYaw(φ) (local), qSwayLocal = qx(a1)*qz(a2)?? Rotation order in local space: qFinal = baseQuat.multiply(qSway) applies sway in the leaf's rotated frame — flapping around local X which is perpendicular to leaf length — that flaps tip up/down. 

**Boat:**

Group at (12, 0, 14). ~4 units long. Build from primitives:

Hull: use a stretched shape — options: LatheGeometry (half), or a box scaled, or ExtrudeGeometry of a boat outline. Nice approach: create hull via `THREE.CylinderGeometry` squashed? Let me do a classic low-poly stylized hull:

- Hull: create via ExtrudeGeometry from a pointed-oval shape (top view) with bevel — gives a boat outline with rounded bottom? Extrude is flat-sided; bevel adds rounding. Alternative: build hull from a custom geometry: a series of cross-sections (ribs) lofted — that's the nicest but more code.

Simpler stylized: use `THREE.SphereGeometry` scaled (x: 1, y: 0.55, z: 2.2) and cut bottom? Can't easily cut. Use full ellipsoid sunk into water — the top half visible as hull sides? An ellipsoid looks like a dinghy hull from above? Not really; it looks like a blob.

Better: build hull from cross-sections manually — loft. Cross-section at parameter t along length (t from 0 stern to 1 bow): width w(t) = W * sin(π * (0.15 + 0.85*t))^0.7? Actually boat: widest near middle-aft, pointed bow, flat stern. Let me define length L=4, width B=1.6, depth D=0.7.

Loft: for i in 0..N (lengthwise), for j in 0..M (around section): section is a U shape: point = ( (j/M*2-1) * w(t), -depth(t) * cos(θ)?...). Parameterize section by angle a from -π/2..π/2? A half-circle section: x = cos(a)*w? Let me param: for a in [0, π]: x = cos(a) * w(t) (a=0 → x=w, a=π → x=-w), y = -sin(a) * d(t) (a=0 → y=0, a=π/2 → y=-d, a=π → y=0). So the section goes from gunwale right, down under, to gunwale left. Bow/stern: w(t)→small at ends, so it pinches to a point at t=1 (bow) and flat transom at t=0 (stern): w(0)=0.45W, w(1)=0.03.

Then cap the top with a deck: a flat shape at y=0 (deck plane) matching outline, slightly below gunwale. Use the same outline to make a Shape and ShapeGeometry for deck at y = -0.05. Also gunwale rim maybe.

Also add: inner floor? Not visible. Add gunwale strip: a torus-like tube along the rim? Could use TubeGeometry along the rim curve (the ellipse-ish outline at y=0). Rim curve: points around outline: right side a from 0..π, left back. Might skip rim; instead add a slightly larger deck lip: deck at y=-0.02 with outline scaled 1.03, and hull top at y=0 → the hull sides visible above deck? The hull top edge at y=0 is the rim; deck plane at y=0 would coincide. Set deck at y = -0.06 with outline slightly inset; then rim edge visible as hull cross-section top — looks fine (like a real hull edge). Add a thin rim tube for polish: TubeGeometry along closed curve of rim — the rim curve: (cos(a)*w(t)... no, rim varies along length. Rim point at parameter t: right gunwale (w(t), 0, z(t)), left (-w(t),0,z(t)). Curve through points around: for t 0→1 right side, t 1→0 left side. CatmullRom closed. TubeGeometry radius 0.05. Nice detail, cheap.

Cabin: a rounded box (BoxGeometry with small scale) or a cylinder-ish; use BoxGeometry(0.8, 0.5, 1.2) with a slightly smaller top box as roof? Add: cabin box + roof slab + maybe a tiny window band (darker box). Also a small helm? Keep: cabin + roof.

Mast: CylinderGeometry(0.035, 0.05, 2.6) at center-ish (z maybe 0.2), plus boom? Sail: triangle — use Shape triangle + ShapeGeometry, DoubleSide, positioned in front of mast. Add a jib triangle behind mast too maybe. Sails white-ish with slight warm color; add slight billow by using a curved plane: create PlaneGeometry(1.4, 1.8, 6, 6) and bend into triangle-ish? Simple triangle ShapeGeometry flat is fine with DoubleSide. To make prettier: custom triangle with mid vertices pushed out (belly). Build BufferGeometry manually: vertices for main sail: tack (bottom front), head (top), clew (bottom back); plus one mid vertex pushed outboard; triangulate with 3 triangles. 

Keep count: hull, deck, rim, cabin, roof, mast, boom?, mainsail, jib → ≥3 meshes easily.

Boat group orientation: heading along +Z? Boat length along Z in local (my loft: z from -L/2..L/2 with t mapping). Boat at (12,0,14), yaw maybe ~ -0.6 rad to face nicely.

Floating: each frame:
```
const t = ocean.time();
const h = ocean.heightAt(x, z, t);
group.position.y = h + offsetY (0.15?)
```
Pitch/roll from slope: sample h at (x, z±d) and (x±d, z) in world (accounting boat yaw? sample in world axes is fine for small d, or better sample in boat's local forward direction). Compute:
```
const hF = heightAt(x + sin(yaw)*f, z + cos(yaw)*f...) 
```
Simpler: sample in world x/z with offsets along boat heading:
forward = (sin(yaw), cos(yaw))? If boat local +Z is forward and yaw rotation about Y: forward_world = (sin(yaw), 0, cos(yaw))? Rotation Y by yaw maps (0,0,1) → (sin yaw, 0, cos yaw). Yes.

pitch = atan2(hF - hB, 2*fDist) → rotation.x = -pitch? Sign conventions: rotation.x positive tilts +Z down? For a group, rotation.x = θ rotates +Z toward -Y? R_x(θ): z-axis → (0, sinθ? ... R_x(θ) maps (0,0,1) → (0, -sin? Let me compute: y' = y cosθ − z sinθ; z' = y sinθ + z cosθ. Vector (0,0,1) → (0, −sinθ, cosθ). So positive rotation.x pitches the bow down. If front is higher (hF > hB), bow should pitch up → rotation.x = -atan((hF-hB)/(2d)). Similarly roll: right = (cos yaw? ...) R_y(ψ) maps (1,0,0) → (cosψ, 0, −sinψ). So right vector = (cosψ, 0, −sinψ). If right higher, roll left: rotation.z positive rotates... R_z(θ): (1,0,0)→(cosθ, sinθ,0): right side rises with positive θ. So rotation.z = atan((hR - hL)/(2d)).

Apply rotations in order: set group.rotation.order = 'YXZ' maybe; with small angles fine.

Boat drifts slowly: add slow sinusoidal drift: pos.x = baseX + sin(t*0.05)*1.2 etc. Keep within 25 of origin — (12,14) plus drift ±1.5 fine.

Shadows: boat meshes castShadow; island receives; water? Water receiving shadows with ShaderMaterial — need shadows in custom shader; skip (water doesn't receive, fine).

Shadow camera: DirectionalLight at sun dir * 60, target origin, ortho bounds ±35, near 10 far 150, mapSize 2048.

**Fog & horizon:** fog color: light hazy blue #cfe8f3? Sky horizon is whitish-blue. Use fog = new THREE.Fog(0xcfe4ee, 120, 850). Ocean plane 400 wide — far edge at 200 → within fog, blends. Sky dome radius ~ 2000 unaffected by fog (ShaderMaterial without fog). Also water far away gets fogged → blends to fog color → sky horizon similar. Good.

Note: water ShaderMaterial — include fog manually or set material.fog = true with fog uniforms? For ShaderMaterial, fog requires including fog chunks. I can include `#include <fog_pars_fragment>` etc. and set material.fog = true — with ShaderMaterial you must add the chunks and merge UniformsLib.fog. I'll do: uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, {...}]) — careful with merge cloning; and in fragment shader `#include <fog_fragment>` at end, plus vertex `#include <fog_vertex>` requires mvPosition variable named `mvPosition`. I'll write the vertex shader to define `vec4 mvPosition = modelViewMatrix * vec4(transformed,1.0);` then include fog chunks. That gives real distance fog on water. 

Alternatively simpler: implement my own distance fade to fog color in the water shader using cameraPosition (built-in in ShaderMaterial? cameraPosition is available in vertex and fragment as uniform in three's ShaderMaterial — yes, `cameraPosition` is a built-in uniform in both stages? In fragment it's available if... three injects `uniform vec3 cameraPosition;` into fragment shader for ShaderMaterial? Yes, three includes cameraPosition in the fragment prefix. Confirmed: WebGLProgram adds cameraPosition to fragment shader prefix always. And vertex too.

I'll hand-roll: `float fogFactor = smoothstep(fogNear, fogFar, dist); color = mix(color, fogColor, fogFactor);` with my own uniforms — simpler and robust. But spec says scene.fog blends ocean into horizon — I can still use scene.fog for other materials and pass matching values to the water shader. Or use the standard fog chunks — more "correct". Let me use the built-in chunks properly:

Vertex:
```
#include <fog_pars_vertex>? 
```
fog chunks: fog_pars_vertex defines varying vFogDepth (only if USE_FOG). The defines USE_FOG get set when material.fog === true and scene.fog exists — for ShaderMaterial, does three set USE_FOG? Yes: parameters.fog = !!fog, fogExp2... useFog = material.fog — for ShaderMaterial too (material.fog default true). Program defines USE_FOG when scene.fog && material.fog. And UniformsLib.fog must be in the material's uniforms. So:

```
const waterUniforms = THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uTime: {value:0}, ... }]);
```
Note: UniformsUtils.merge clones — my Vector2/Color values get cloned fine.

ShaderMaterial({ uniforms, vertexShader, fragmentShader, fog: true, side: ... }).

Vertex shader:
```
#include <fog_pars_vertex>
void main(){
  ... compute transformed ...
  vec4 mvPosition = modelViewMatrix * vec4(pos, 1.0);
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
```
fog_vertex uses `mvPosition` — yes it references mvPosition: `vFogDepth = -mvPosition.z;`. Good, must name it exactly mvPosition.

Fragment:
```
#include <fog_pars_fragment>
... gl_FragColor = vec4(col, 1.0); #include <fog_fragment>
```
fog_fragment: `gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, fogFactor);` with fogColor uniform — comes from UniformsLib.fog (fogColor, fogNear, fogFar) auto-updated by three? For built-in materials three updates fog uniforms per material; for ShaderMaterial, the renderer updates fog uniforms only if material.fog == true? In WebGLRenderer, `refreshFogUniforms` is called for materials with fog==true? Let me recall: `if (material.fog && material.isShaderMaterial?)`... In three's WebGLRenderer.setProgram → materials.refreshFogUniforms(m_uniforms, fog) happens when `material.fog === true`? The code: 

```
if ( material.fog ) { ... refreshFogUniforms( m_uniforms, fog ); }
```
Hmm, actually it's in WebGLMaterials? For ShaderMaterial the uniforms need to contain fogColor etc. The renderer does update `m_uniforms.fogColor.value` etc. when material.fog is true and scene.fog present. I recall that ShaderMaterial with fog:true and UniformsLib.fog merged does receive fog updates. Yes — common pattern from three docs ("ShaderMaterial with fog: include fog uniforms and chunks"). Good.

Also tone mapping applies to ShaderMaterial output? Tone mapping is applied via `#include <tonemapping_fragment>` chunk and colorspace via `<colorspace_fragment>` (r152+: colorspace_fragment; older: encodings_fragment). For ShaderMaterial, three does NOT auto-append tone mapping/colorspace — wait, actually the renderer appends? No: for ShaderMaterial, the user's fragment shader must include those chunks; three only appends them for built-in materials. Hmm, but there is a prefix: for fragment shader, three adds `#define toneMapping` etc.? The prefix includes tone mapping function definitions if material.toneMapped && renderer.toneMapping != NoToneMapping? For ShaderMaterial, `material.toneMapped` default true, and the program adds `ToneMapping` function? Let me recall WebGLProgram: it adds `parameters.toneMapping ? '#define TONE_MAPPING' : ''` and includes ShaderChunk.tonemapping_pars_fragment in the prefix ONLY for `material.isShaderMaterial === false`? 

From three source (WebGLProgram.js): 
```
parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
...
```
and this is gated: `( material.isMeshStandardMaterial || ... )`? Hmm. I recall the tonemapping function and colorspace function ARE included in the fragment prefix for all materials including ShaderMaterial when defined — but the chunks `tonemapping_fragment` and `colorspace_fragment` are NOT auto-appended for ShaderMaterial; you must include them. Wait, but then without those includes the shader just doesn't apply tone mapping — no error.

Let me check: in WebGLProgram fragment prefix:

```
( parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '' ),
( parameters.toneMapping !== NoToneMapping ? ShaderChunk[ 'tonemapping_pars_fragment' ] : '' ),
( parameters.toneMapping !== NoToneMapping ? getToneMappingFunction( 'toneMapping', parameters.toneMapping ) : '' ),
...
```
I believe these are included regardless of material type (there's a section "toneMapping" unconditionally based on parameters). And colorspace: `getTexelEncodingFunction( 'linearToOutputTexel', parameters.outputColorSpace )` similarly in prefix. So for ShaderMaterial I can write `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` at the end of main and it works. Yes — this is a well-known pattern; three docs example for custom water includes those chunks (the old webgl_shaders_ocean example includes `#include <tonemapping_fragment>` `#include <colorspace_fragment>`? The three.js ocean demo (webgl_shaders_ocean) fragment ends with:

```
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
#include <premultiplied_alpha_fragment>
#include <dithering_fragment>
```

Yes! The official ocean example does exactly that. Great — I'll mirror it.

Order: tonemapping then colorspace then fog? In the example: fog after colorspace? The example's order (r150+): 

Looking at three.js examples/webgl_shaders_ocean.html fragmentShader end:
```
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
#include <premultiplied_alpha_fragment>
#include <dithering_fragment>
```
Hmm but fog in linear vs sRGB — the example includes fog after colorspace, fine, matches. I'll use same order. Note fog uniforms: since I set material.fog=true, three updates uniforms. 

**Sun spec + lighting in water shader:**

Sun direction uniform (vec3), sun color, sky color (for fresnel), deep color, shallow color, water absorption. Compute:

```
vec3 n = normalize(vNormal);
vec3 v = normalize(cameraPosition - vWorldPos);
float fresnel = pow(1.0 - max(dot(n, v), 0.0), 5.0); // schlick-ish with F0 0.02
fresnel = mix(0.04, 1.0, fresnel)?? 
```
Standard: F = F0 + (1-F0)*(1-cosθ)^5 with F0=0.02. Then reflection color = skyColor (or gradient by reflect dir y). refract color = mix(shallow, deep, depthFactor) where depthFactor from wave height & distance from shore.

Specular: 
```
vec3 h = normalize(v + sunDir);
float spec = pow(max(dot(n,h),0.0), 600.0) * sunColor * 1.5? 
```
Plus a broader sheen: pow(..., 60)*0.3.

Foam: crest foam: `foamCrest = smoothstep(0.55, 0.95, vHeight / maxAmp)` with noise breakup; shore foam from waterline texture + wave phase. Combine, add white.

Normal detail: add procedural small normal perturbation from noise for sparkle: sample a hash-based noise derivative — can add two moving noise-based normal perturbations. Keep cheap: use sin-based ripple normal perturbation:

```
vec3 ripple = vec3( sin(p.x*2.1+t*2.0)*..., ... )
```
Or procedural value noise gradient. I'll add a small procedural normal wobble using a few sines — cheap and looks okay.

Water vertex count: 256x256 segments = 65k verts, fine.

Also make water DoubleSide? Not needed; FrontSide fine.

**Sky addon details:**

```ts
import { Sky } from 'three/addons/objects/Sky.js';
const sky = new Sky();
sky.scale.setScalar(450000); // or 2000
```
Sky needs `renderer` nothing special. Uniforms as above. Also `scene.environment`? Could use Sky for environment via PMREMGenerator for nicer standard material reflections — nice touch but optional; PMREM from Sky: 

```
const pmrem = new THREE.PMREMGenerator(renderer);
const sceneEnv = new THREE.Scene(); sceneEnv.add(sky); 
```
But sky added to scene directly is common. Environment adds nice ambient IBL to boat/island — big aesthetic win, low cost. But careful: sky scale 2000 inside PMREM scene fine. However after generating env, sky stays in main scene. This is a known pattern from three example webgl_shaders_sky? The env generation pattern: 

```
const rt = pmremGenerator.fromScene(sky as any as Scene?) 
```
Hmm fromScene needs a Scene. Common: create separate scene with a clone sky. I can do:

```
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new THREE.Scene();
const skyEnv = new Sky(); skyEnv.scale.setScalar(1000); copy uniform values; envScene.add(skyEnv);
scene.environment = pmrem.fromScene(envScene).texture;
```
But scene.environment affects MeshStandardMaterial lighting — combined with directional + hemisphere might overbright; adjust intensities. It gives lovely ambient. I'll include with modest intensities. Risk: PMREM + custom sky — sky material is a ShaderMaterial with depthWrite false, side BackSide; fromScene renders it fine (the three docs example for sky environment uses `scene.add(sky)` then pmrem.fromScene(scene)? The official example webgl_shaders_sky doesn't. There's a known pattern using `scene.environment = pmremGenerator.fromScene(sky as unknown as Scene)`? Some examples do `pmrem.fromScene(sky as any)`. Actually three r150+ examples: webgl_materials_envmaps_exr... The common snippet from three docs (Sky example):

```
const sceneEnv = new THREE.Scene();
sceneEnv.add(sky);
renderTarget = pmremGenerator.fromScene(sceneEnv);
scene.environment = renderTarget.texture;
```
Hmm but then sky removed from sceneEnv after. I'll do exactly that: temporarily add sky to a fresh scene? A single Object3D can only have one parent — add sky to envScene, fromScene, then move to main scene: `scene.add(sky)` re-parents automatically. Order: create sky; create envScene; envScene.add(sky); pmrem.fromScene(envScene); scene.add(sky). That works (three does this in examples: they do `scene.add(sky)` then later `sceneEnv.add(sky)`? In the official example: they add sky to scene; for env they create sceneEnv and add sky... can't have two parents — fromScene would reparent? No — example code:

From three.js example webgl_shaders_sky (envmap variant) — I recall:

```
// sky
sky = new Sky();
sky.scale.setScalar( 450000 );
scene.add( sky );
...
const sceneEnv = new THREE.Scene();
sceneEnv.add( sky );
const renderTarget = pmremGenerator.fromScene( sceneEnv );
scene.environment = renderTarget.texture;
scene.add( sky );
```
Yes! That's exactly the pattern from three.js example (I'm fairly confident; it re-adds sky to main scene after). fromScene renders given scene; sky reparented to envScene then back. 

Environment intensity: r155+ has scene.environmentIntensity? That's newer; in r160 there's scene.environmentIntensity? It was added around r163? Not sure. Safer: tune material envMapIntensity per material (default 1). Set leaves/wood envMapIntensity ~0.5, boat ~0.6. Also hemisphere light adds fill.

Version: I should pick a recent three version, e.g., 0.160.0. Import map: 

```
<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
}}
</script>
```

I'll write the file as a module TS. The instructions: single TS file; include import map in the HTML? "The page has no other HTML" — we create renderer and append. The reply should be a ts code block. The import map must be somewhere — presumably part of the setup the user handles; but the instruction says reply with only the ts code block. I'll write the TS with imports; maybe include the import map as a comment? They said import from 'three/addons/...' — I'll just write the TS. Perhaps include a note comment with the import map at top. I'll add a short comment block showing required import map (comments are fine? "Reply with a single ```ts code block and nothing else" — a comment inside the code block is fine).

**OrbitControls:** allowed; start at camera (35,12,35) target (0,2,0). Must not move by themselves. Add damping. Enable pan? keep default true fine. Limit polar to avoid going under water maybe. I'll include OrbitControls.

Camera lookAt: after creating controls with target (0,2,0), camera at (35,12,35). 

**Waterline texture:** Compute after island height function defined. For 256 angles: scan d from rEffMax... For each θ: find d where h(d,θ) crosses 0: sample d from 0 to R*2.2 step 0.25; find first h<=0 → refine. If none (shouldn't happen), fallback R*1.05. Store radius. DataTexture(data, 256, 1, RedFormat, FloatType); needsUpdate; minFilter Linear; wrapS ClampToEdge; also set wrapS = RepeatWrapping maybe. In shader: angle = atan(wp.z, wp.x); u = angle/6.2831853 + 0.5. 

Edge: atan returns [-π, π]; u in [0,1). Good.

Foam shore: 
```
float rw = texture2D(uShore, vec2(angUV, 0.5)).r;
float shore = length(xz) - rw; // >0 outside island
float foamBand = smoothstep(3.0, 0.2, abs(shore - 0.4)); 
```
Hmm want foam strongest at shore (shore≈0..1) extending slightly outward and inward. Use: `float foam = smoothstep(2.2, 0.0, abs(shore + 0.3));` plus animated noise multiply: `foam *= 0.6 + 0.4*sin(t*1.3 + shore*4.0 + noise*3.0)`. Add breaking-wave feel: bands moving outward: `sin(shore*2.5 - t*2.0)`.

Also crest foam: `smoothstep(0.5, 0.9, normalizedWaveHeight) * noiseBreakup`.

Combine: foam = clamp(crestFoam + shoreFoam, 0., 1.); color = mix(color, vec3(0.95), foam*0.85).

Noise in GLSL: small hash-based value noise 2D:

```
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x), f.y);}
```

Use for foam breakup and normal perturbation and island colors (JS side has its own noise for colors — implement small value-noise in JS too).

**Island height function (shared JS):**

```
function islandHeight(x: number, z: number): number {
  const d = Math.hypot(x, z);
  const ang = Math.atan2(z, x);
  const n = 1 + 0.16*Math.sin(3*ang+1.3) + 0.10*Math.sin(7*ang+4.1) + 0.06*Math.sin(11*ang+2.2);
  const Reff = ISLAND_R * n;
  const u = d / Reff;
  let h: number;
  if (u >= 1) {
    // underwater slope continuing down
    h = -0.35 - (d - Reff) * 0.18;
  } else {
    const t = 1 - u; // 0 at waterline → 1 center
    // profile: gentle beach, steeper top
    h = PEAK * Math.pow(t, 1.35);
    // hill bump offset from center
    ...
  }
}
```

Hmm want peak 5-15 above water with a nice profile: base cone plus secondary bump:

```
h = PEAK*Math.pow(t,1.5) + BUMP*Math.exp(-(d2)/(2*R2*R2)) * (u<1?1:0)?
```
Simplify: h = H1*pow(t,1.45) + H2*exp(-(d/7)^2) where H2 ~3.5. At center: H1 + H2. With H1=6.5, H2=3.5 → 10. At beach slope nice.

Also add small noise to h for non-circular contour: h += (noise2(x*0.15,z*0.15)-0.5)*1.2 * t? Keep modest to preserve beach ring smooth. Add `+ (vnoise(x*0.25, z*0.25)-0.5) * 1.6 * smoothstep(0,0.35,t)`.

Underwater: continue to -6 at plane edge to avoid seeing plane border under water... water is opaque so underwater island invisible; but near shore through... opaque → invisible. Keep anyway (also ground shadow? island receives, water doesn't receive). Underwater part irrelevant but keep slope.

Colors by vertex:

```
sand: 0xdcc48f → wet: 0xc9b183 (below 0.5)
grass light 0x7fb069, dark 0x4e8f4f
rock 0x8f8a80
```

Blend with slope: compute normal via finite difference (or after computeVertexNormals, use normal attribute). Easiest: displace, computeVertexNormals, then loop vertices using position + normal to assign colors.

Color logic:
```
h, ny (normal y)
sandMask = smoothstep(1.6, 0.4, h)  // sand near water
grassBase = mix(lightGrass, darkGrass, noise(x*0.4))
rockMask = smoothstep(0.75, 0.55, ny) (steep) or h>6.5 blend
color = mix(sand, grass, smoothstep(0.5, 1.4, h + (noise-0.5)*0.8))
then mix(color, rock, max(rockSteep, smoothstep(6.5, 9, h)))
wet sand: if h < 0.35: darken 0.85
```

**Palm positions:** pick 6 angles, radii between 0.35R and 0.8R, compute h; accept if 0.7 < h < 5. I'll handpick via loop with fixed seeds to guarantee (deterministic): try angles k*1.05+0.4, radius = R*(0.45+0.18*((k*37)%10)/10) etc. Ensure h in range; if not adjust. Deterministic pseudo-random via mulberry32.

Trunk lean: random direction, lean 0.15-0.5 over height 4.5-6.5.

Trunk geometry: CatmullRomCurve3 through:
p0=(0,0,0), p1=(lean*0.3*cosL, h*0.45, lean*0.3*sinL), p2=(lean*0.75*cosL, h*0.8, lean*0.75*sinL), p3=(lean*cosL, h, lean*sinL). TubeGeometry(curve, 12, 0.16, 7). Radius constant; fine. Also add slight per-vertex radius? skip.

Coconuts: 3 spheres r=0.14 clustered at top, brown.

Trunk material: MeshStandardMaterial color 0x8a6b4f, roughness 0.9. Add ring texture? skip; vertex colors rings: could color by y bands for ring effect — nice: use vertex colors darker rings. I'll add subtle vertex color bands to trunk (cheap detail): color = base * (0.85 + 0.15*sin(y*18)). 

Leaves per palm: 8 (≥ 30 total with 5+ palms: 6 palms × 8 = 48 instances). Leaf length ~2.6, width 0.55.

Leaf local top position: top point p3. Also fronds droop: base quat pitch β_i = 55°..80° from vertical (i.e., tilt from horizontal ~ 10-35°). Add upward young leaf: one leaf with β small (near vertical, lighter color).

Sway: a_i(t) = 0.10*sin(1.7*t + phase_i) + 0.04*sin(2.9*t + phase_i*1.3). qSway = rotation about local X? leaf local X after base quat is the width axis — rotating about it twists; rotating about local X? Our leaf geometry: length +Z, width X, so local X is width axis, local Y is... normal-ish up before pitch. Flapping (tip up/down) = rotation about local X. Twist = about local Z (length). I'll do qSway = qx(a1) * qz(a2*0.4). Compose: qFinal = baseQuat.clone().multiply(qSway).

Matrix compose with position = topWorld, scale = leafScale (per-palm size variation 0.9-1.15).

Update every frame; set instanceMatrix.needsUpdate = true.

InstancedMesh: `new THREE.InstancedMesh(leafGeo, leafMat, count)`, castShadow = true (nice shadows on island), frustumCulled = false (matrices change; or compute bounding sphere large). Set `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage)`.

instanceColor: setColorAt with greens varying.

**Sun/sky params:** elevation ~ 35°, azimuth ~ 140°? Let's choose sun from the south-east so scene lit nicely from camera start. Camera at (35,12,35) looking to origin — sun roughly behind-left of camera gives good light. Sun dir from spherical: elevation 32°, azimuth 35°? Let's set elevation 30, azimuth 120. Whatever; spec: light matches sky sun. I'll compute sunVec and set light.position = sunVec*80, target (0,0,0)... target should cover island+boat: target (6,0,7)? Target origin fine; shadow camera bounds ±40 covers boat at (12,14) (dist 18.4 + boat size) → ±30 enough; use ±35.

shadow settings: light.shadow.camera.left/right/top/bottom = ∓35, near 20, far 200, mapSize 2048, bias -0.0005, normalBias 0.02? Use normalBias 0.5 for waterless? normalBias 0.05. radius (PCF soft) 2 with PCFSoftShadowMap.

**Hemisphere light:** sky color 0xbfd9e8, ground 0x5d7264, intensity 0.5. Plus small ambient? Hemisphere enough.

Directional intensity ~ 2.2 with ACES exposure 0.55-0.7.

**Boat detail materials:** hull white with colored stripe? Keep: hull 0xf2f0ea (white), deck 0xd8cfc0, cabin 0xf6f3ec, roof 0x3f5e78 (blue), mast wood 0x7a5a3e, sails 0xf7f4e8 with slight DoubleSide. Add stripe: thin box along hull? skip; rim tube colored teal 0x2f6f7e.

Sail shape custom geometry:

Main sail triangle: mast at z=+0.35? Boat forward +Z. Mast at z = 0.5, height from deck y=0 to 2.5 (local). Sail in plane x≈0 (vertical), from mast top (0, 2.45, 0.5) back to clew (0, 0.25, -1.2), tack (0,0.25,0.55)? Actually mainsail behind mast: vertices: head (0,2.35,0.52), tack (0,0.3,0.6), clew (0,0.35,-1.15). Belly: add mid vertices offset +x? Sail plane vertical along z; belly out to +x and -x (both sides same mesh since DoubleSide — belly must be in one direction for shading but DoubleSide shows both). Make belly +x: mid edge vertices: headMid (0.12, 1.4, 0.55), clewMid (0.18, 0.35, -0.3), tackMid (0.10, 0.32, 0.55). Triangles: (tack, head, headMid?) Let's construct simple: build with BufferGeometry positions array of triangles:
- t1: tack(0,0.3,0.62), head(0,2.4,0.55), headMid(0.10,1.5,0.62)
- t2: tack, headMid, clewMid(0.16,0.9,-0.2)? Hmm getting messy. 

Alternative simpler: use PlaneGeometry(1.7, 2.1, 4, 4) shaped into triangle by collapsing: set x' = x * (1 - (y+... )) — i.e., scale width by (1 - v) so top edge width 0 → triangle. Plane local: width along x from -0.85..0.85, height y -1.05..1.05. After shaping: for each vertex, width factor = (1 - (y+1.05)/2.1) → triangle pointing up; then rotate plane to be vertical (rotateY? plane is in XY already) — plane XY facing +Z; we want sail in YZ plane (facing ±X): rotateY(π/2). Then translate. Belly: z += belly*(1-v)*sin curve. Do this with position manipulation — fine.

Even simpler and reliably good-looking: use Shape triangle + ShapeGeometry and accept flat, plus add slight curve by moving the middle... I'll do the PlaneGeometry shaping; it's deterministic and safe.

Actually cleanest: generate sail via parametric grid myself: for iu in 0..NU, iv in 0..NV: u along chord (front mast edge to back leech), v height fraction. Position: z = lerp(mastZ, clewZ, u)... but triangle: at height v, the sail spans z from tackZ(v) to leechZ(v). Define mast at z=0.55: luff from (y=0.3→2.4, z=0.55); leech from clew (y=0.32, z=-1.25) to head (y=2.4, z=0.58). At height fraction v (0 bottom,1 top): luff z = 0.55, leech z = lerp(-1.25, 0.58, v). Chord c(v) = leech - luff. Point: z = 0.55 + c(v)*u, y = 0.3 + v*2.1, x = belly * sin(π u) * sin(π v *0.9+0.1) * 0.28. That gives a nice curved triangle. UVs simple. Indices grid. Normals computeVertexNormals. DoubleSide. 

Jib: smaller triangle in front of mast: from bowsprit tip (0, 0.35, 1.85) to mast (0, 2.1, 0.5): luff on mast front z=0.48? Jib: vertices: head (0, 2.0, 0.5), tack (0, 0.32, 1.75), clew (0, 0.35, 0.55)? Jib is triangle with gap between tack and clew... Standard jib: apex at mast top area, foot from bow to near mast. I'll make: apex (0,2.05,0.52), tack (0,0.3,1.8), clew (0,0.32,0.62), belly -x? same belly formula. Reuse same parametric generator with params (zTop, yTop, zTack, yTack, zClew, yClew, bellySign). Good — write makeSail(params) used twice.

Boat hull loft code:

```
const L = 4.2, W = 1.7, D = 0.72, sections N=14, M=8 (around half circle).
z(t) = (t - 0.5) * L  // t 0..1 → stern -L/2? bow +L/2? Let bow at +Z (front).
width(t): stern 0.55 → mid 1 → bow 0.02:
  w(t) = W/2 * (0.55 + 0.45*sin(π*min(t*1.15,1))^0.8) * (1 - smoothstep(0.72,1.0,t)^1.5*0.98)
```
Hmm let me craft: 
```
function widthAt(t){ 
  const bowPin = 1 - Math.pow(smoothstep(0.68, 1.0, t), 1.6)*0.995;
  const stern = 0.62 + 0.38*Math.sin(Math.PI*Math.min(t*1.35,1))*0? ...
```
Simpler: w(t) = W*0.5 * (0.35 + 0.65*Math.sin(Math.PI*Math.pow(t,0.8))) with bow taper? Let's do: base = sin(π * (0.12 + 0.88t))? At t=1 → sin(π) = 0. At t=0 → sin(0.12π)=0.368. Multiply (1 - smoothstep(0.7,1,t)) for extra bow taper... but that double-tapers; fine, ensure min 0.02.

depth(t) = D * (0.55 + 0.45*sin(π*clamp(t*1.2,0,1)))? Keep depth roughly constant 0.7 with bow rising: depth(t) = D*(1 - smoothstep(0.75,1,t)*0.7) — bow rises out of water (rake). Also sheer (gunwale height) rises at bow/stern: sheerY(t) = 0.02 + 0.22*pow(Math.abs(t-0.5)*2, 2.2). So section points: y = sheerY(t) - sin(a)*depth(t), x = cos(a)*w(t), z = z(t). With a in [0, π] from starboard gunwale (y=sheer) down around to port gunwale.

Vertices grid (N+1)×(M+1), indices quads. Then computeVertexNormals. Material DoubleSide? Interior visible from above — inside of hull would show with normal flip; set hull material side: DoubleSide, color same. Or add inner floor plane. DoubleSide simplest. Deck plane at y = 0.02 covering outline? Deck should be slightly below gunwale: y = -0.05, outline from widthAt scaled 0.98. Build deck as triangle fan from center using outline points (both sides): build a polygon outline array (right side a 0→π, then left side π→0 reversed? Actually outline = right gunwale points t:0→1, then left gunwale t:1→0 (x negated). Fan from centroid (0,0,0) — but outline isn't convex at bow? roughly convex; fan fine.

Also add interior: to avoid seeing through between hull inner wall and deck edges — deck at y=-0.05 spans nearly full outline; hull wall above deck 0.05 high — looks like real gunwale lip. 

Rim: tube along outline at y = sheerY(t): closed CatmullRom through outline points (right then left) — 30 points, closed=true. TubeGeometry(curve, 60, 0.045, 6, true). 

Transom: stern flat — the loft ends at t=0 with width 0.37W — open? The loft grid starts at a=0..π section; at t=0 the section is a U but the stern is open between the two gunwale ends? No — the section curve from a=0 (starboard gunwale) to a=π (port gunwale) is the U; at t=0 the hull cross-section is only that U curve; the surface between t=0 sections... the surface is continuous from t=0→1; the back end (t=0) is open (no cap). Add transom: a flat fan at t=0 using section points at t=0 plus a center — build fan from section outline at t=0 (U shape) + close top with straight line between gunwales: polygon: right gunwale (w, sheerY) ... down ... port gunwale, then straight across top. Fan from average point. Fine.

Actually simpler: make deck extend and hull DoubleSide; transom minor. I'll add transom fan — few lines.

Cabin: on deck mid: BoxGeometry(0.9, 0.55, 1.4) at y 0.27, z -0.3; roof Box(1.0,0.08,1.5) at y 0.58; windows: darker thin box around cabin: Box(0.92, 0.16, 1.42) color 0x274156 at y 0.38. Mast at z=0.45: cylinder r 0.045 h 2.6, base y 0 → center y 1.3. Boom: cylinder rotated to point back: r0.03 len 1.5 at y 0.35 from z 0.45 to -1.05: rotate X by 90°, position z = (0.45-1.05)/2 = -0.3. Sail as computed. Jib in front.

Also anchor? skip. Rudder? skip.

Boat group children: hull, deck, rim, transom? (fold into hull geometry? separate mesh fine), cabin, cabinRoof, windows, mast, boom, mainsail, jib → 11 meshes. All castShadow = true.

Boat offset: group origin at waterline center. hull bottom at -D = -0.72; waterline at 0 → draft 0.72 means bottom fully under; typical boat draft ~0.4: add group y offset = -0.05 + wave h. Since boat y set to h + offsetY where offsetY ~ 0.05 → hull bottom at -0.67 below water. Good.

**Ocean uniform for sun/sky colors:**

uSunDir (vec3), uSunColor (vec3(1.0,0.95,0.85)*2.2?), uSkyColor (horizon), uDeepColor (0x073b5c?), uShallowColor (0x2a9d8f-ish turquoise), uFoamColor white.

Palette (tropical): deep #06415e → mid #0e6f8e, shallow #3aaFA9? Use:
- deep: (0.015, 0.19, 0.30) linear-ish
- shallow: (0.12, 0.52, 0.55)
- sky reflect: (0.55, 0.75, 0.9)
- sun: (1.0, 0.92, 0.78)

Since ACES tonemapping + sRGB, pick colors in linear via new THREE.Color(hex).convertSRGBToLinear? Colors in shader: I'll pass as uniforms with values converted: use `new THREE.Color(0x07405e)` — Color stores components as-is (assumed linear in shader). To be safe, call `.convertSRGBToLinear()` on the color then pass .r,.g,.b. Then shader output goes through tonemapping+colorspace chunks which expect linear input. 

Wave direction choice: big swell from open sea toward island? Waves shouldn't break on island weirdly — foam handles shore.

**JS noise for island colors:** implement value noise 2D with hash — deterministic.

**Animation loop:**

```
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const dt = clock.getDelta();
  const t = clock.elapsedTime;
  waterUniforms.uTime.value = t (shader time = t exactly; time() returns t)
  update boat, leaves, controls.update();
  renderer.render(scene, camera);
  if (!ready) { ready = true; window.__ready = true; }
});
```

Wait: time() must return "the wave time in seconds that the shader uses right now". If shader uses uTime = t, time() returns t. heightAt(x,z,t) uses t param. Boat calls heightAt(x, z, ocean.time()). Consistent.

Maybe scale time slightly for drama: shaderTime = t * 1.0. Keep 1.

**Resize:** standard.

**Testing hooks:** __scene, __camera, __renderer, __boat, __island, __leaves, __sun, __ocean.

Also maybe expose __controls? not required.

**Strict TS issues to watch:**
- No unused vars (noUnusedLocals likely on with strict? tsc --strict doesn't enable noUnusedLocals by default — strict = --strictNullChecks etc., not noUnusedLocals. Fine but keep clean anyway.)
- OrbitControls import type.
- DataTexture: `new THREE.DataTexture(data, w, h, THREE.RedFormat, THREE.FloatType)` — data Float32Array. needsUpdate = true.
- InstancedMesh.setColorAt requires instanceColor init — call setColorAt in loop then instanceColor.needsUpdate.
- `THREE.MathUtils.smoothstep(x, min, max)` — signature smoothstep(x, min, max) returns 0..1. Careful with argument order.

Sky uniform types: `sky.material.uniforms` typed as any-ish; fine.

PMREMGenerator: `const pmrem = new THREE.PMREMGenerator(renderer); pmrem.compileCubemapShader?` not needed. `const rt = pmrem.fromScene(envScene, 0.02)`? fromScene(scene, sigma, near, far). Use default. Then `scene.environment = rt.texture;` dispose pmrem after.

Careful: Sky material has `depthWrite: false`, side BackSide — fromScene renders scene with its own camera at origin — sky scale 2000 within far plane (fromScene uses CubeCamera near 0.1 far... default fromScene(scene, sigma, near=0.1, far=100)? fromScene signature: fromScene(scene, sigma = 0, near = 0.1, far = 100). Sky at scale 2000 → beyond far=100 → clipped! In the official example they create envScene with sky scale... Hmm official example (webgl_shaders_sky) doesn't do env. But many examples: `sceneEnv.add(sky); const rt = pmrem.fromScene(sceneEnv);` with sky scale 450000 — would be beyond far 100?? Let me recall three example webgl_materials_envmaps_ground? The Sky docs example "Sky" has section about environment:

From three.js Sky docs:

```
// Sky is a big box... 
const sceneEnv = new THREE.Scene();
sceneEnv.add( sky );
const renderTarget = pmremGenerator.fromScene( sceneEnv );
scene.environment = renderTarget.texture;
scene.add( sky );
```

and it works — because fromScene's CubeCamera... let me check three source PMREMGenerator.fromScene: 

```
fromScene( scene, sigma = 0, near = 0.1, far = 100 ) {
  ...
  _cameraNear = near; _cameraFar = far; ...
```
It uses a CubeCamera(near, far, renderTarget) and renders scene. Sky scale 450000 → beyond far 100 → not rendered → black env? But the docs example claims it works... Maybe they set sky scale lower in that example, or CubeCamera far... Actually looking at three.js example webgl_shaders_sky.html: 

```
const camera = new THREE.PerspectiveCamera(...);
...
scene.add( sky );
...
const sceneEnv = new THREE.Scene();
sceneEnv.add( sky );
const renderTarget = pmremGenerator.fromScene( sceneEnv );
scene.environment = renderTarget.texture;
scene.add( sky );
```

and sky.scale.setScalar( 450000 ). Hmm, if that didn't work the docs would be broken... Let me check CubeCamera in PMREM: `_fromScene` creates `const cubeUVRenderTarget = ...` and `_setSize`... I recall PMREMGenerator.fromScene:

```
const cubeCamera = new THREE.CubeCamera( near, far, cubeUVRenderTarget );
```
with near/far passed (0.1, 100 defaults). Sky box at 450000 would be culled... unless frustumCulled false? Sky mesh frustumCulled default true but bounding sphere huge (2000 radius from scale?) Box geometry 1×1×1 scaled 450000 → bounding sphere radius ~866000*... it would still be beyond far plane → clipped by projection.

Hmm, but actually maybe the Sky example sets `sky.scale.setScalar( 450000 )` and then for env:

Real code from three.js example webgl_shaders_sky.html (I'm quite sure this exists in the current example):

```
const pmremGenerator = new THREE.PMREMGenerator( renderer );
...
function onWindowResize() ...
```
and environment part:

```
// Environment
const sceneEnv = new THREE.Scene();
sceneEnv.add( sky );
const renderTarget = pmremGenerator.fromScene( sceneEnv );
scene.environment = renderTarget.texture;
scene.add( sky );
```

I genuinely recall this snippet from the Sky addon docs page. And it works — maybe because CubeCamera far is... or because Sky's box geometry is scaled and three's frustum culling uses boundingSphere scaled — still beyond far. Unless PMREM's internal camera near/far overridden: In fromScene: 

```
// Render the environs of the scene.
const cubeCamera = new THREE.CubeCamera( _cubemapPose.near? ...
```
Hmm. Let me just avoid the question: set sky.scale to something within far range for the env pass: temporarily scale sky to 500 before fromScene, then set back to 450000 after. Actually simplest: keep main sky scale 2000 (beyond camera far? set camera far 3000 — sky at 2000 visible). For env: scale sky to 10 (inside near/far), fromScene, then scale back to 2000. BoxGeometry scaled 10 → half-extent 5 — camera near 0.1 → visible. Do:

```
sky.scale.setScalar(10);
envScene.add(sky);
const rt = pmrem.fromScene(envScene);
sky.scale.setScalar(2000);
scene.add(sky);
```

Safe regardless. Good.

Also envScene needs nothing else; background null.

envMapIntensity: set on materials: boat 0.5, island 0.35, leaves 0.3, trunk 0.35, sails 0.4. Or scene.environmentIntensity if available — guard: `(scene as any).environmentIntensity = 0.5;` optional. I'll set per-material to be safe.

**Water and shadows:** water won't receive shadows — boat shadow on water absent; acceptable. Could add fake blob shadow under boat? A dark ellipse plane under boat at y ~ -0.5 following boat x/z, opacity by wave height? Nice cheap touch. Add circular gradient texture? No external assets — generate via CanvasTexture (allowed: generated at runtime, not external). The rules say no external assets; canvas-generated is fine. But maybe skip to reduce complexity... A soft blob shadow under the boat adds a lot of realism ("game" feel). I'll create a radial-gradient CanvasTexture, plane 6x4 under boat, y = -0.6 (below wave troughs? waves go to -1.1... blob under water plane invisible if water opaque). Since water is opaque, a plane below water is hidden. So blob shadow must be above water? No. Skip it. Water is opaque → no shadow on water. Fine.

Hmm — should water be transparent to see island beneath? Opaque is fine and safer.

**Check: boat within 25 of origin:** base (12,14) |v|=18.4, drift ±1.5 → fine.

**Island receives shadows:** island material standard with vertexColors; receiveShadow = true. Trunks cast, leaves cast (instanced castShadow works), boat casts.

Water plane 400x400 centered origin; camera far 3000; fog 120→850: ocean edge at 200 → distance from camera (~50) to far edge ~250 → fully fogged at 850? No: fogFactor = smoothstep(120, 850, 250) ≈ 0.19 — edge not fully blended to horizon. Extend fog far to ~600: edge at 250 → 0.34. Hmm still visible edge against sky. Make water bigger? Spec: at least 400x400. I can make 600x600 (still ≤ perf constraints? segments 256 → spacing 2.3 — waves wavelength 9 units need finer... smallest wavelength 9 → need ≤ ~2.25 spacing ideally 1.5. 400/256=1.56 good. 600/256=2.34 too coarse for the 9-unit wave.)

Options: keep 400x400 grid for wave detail but fog far 400? Then island view fog too strong? Fog starts 120: island at ~50 from camera — mostly unfogged. Ocean from 120 to 400 fades; edge at 200+200=... camera at (35,12,35), farthest water point ~ (200√2 + ...) ≈ 283. fog(283) with far 400 → 0.73 — mostly fog color; horizon sky pale → acceptable blend. Alternatively add a second distant "halo" ring mesh with gradient? Simpler: fog far 420, near 130, and make the ocean shader fade to fog color slightly before edge via distance-based extra fade (already have fog). Also sky horizon color should match fog color. Set fog color to pale horizon #d7e9f2 and tune sky (turbidity high → whitish horizon). Good enough; standard trick.

Actually also I can make water extend visually by lowering spec at distance... fine.

**Water shader wave GLSL generation:**

Define in TS:

```
const WAVES: WaveDef[] = [
  { dirX: 0.96, dirZ: 0.28, amp: 0.62, wavelength: 62, omega: 0.9, q: 0.14 },
  { dirX: -0.57, dirZ: 0.82, amp: 0.38, wavelength: 33, omega: 1.35, q: 0.12 },
  { dirX: 0.31, dirZ: -0.95, amp: 0.24, wavelength: 18.5, omega: 1.9, q: 0.10 },
  { dirX: -0.62, dirZ: -0.78, amp: 0.14, wavelength: 9.5, omega: 2.7, q: 0.08 },
];
```

Normalize dirs at definition (precomputed by hand: check 0.96²+0.28²=0.9216+0.0784=1.0 ✓. -0.57,0.82: 0.3249+0.6724=0.9973 ≈ ok, normalize in code to be safe — I'll normalize in JS and bake into constants when generating GLSL: since GLSL string is generated from the JS array, just normalize the array first.)

omega: angular frequency rad/s. Phase speed = omega/k. For λ=62, k=0.1014, omega 0.9 → speed 8.9 u/s — fast? Wave crest speed ~ sqrt(g/k)? Deep water dispersion ω=sqrt(g k): ω=sqrt(9.8*0.1014)=0.997 ≈ 1.0. So use dispersion-corrected: omega = sqrt(9.81 * k). That looks physical:
- λ62: k=0.1014, ω=0.997
- λ33: k=0.1904, ω=1.366
- λ18.5: k=0.3396, ω=1.824
- λ9.5: k=0.6606, ω=2.550

Great, use ω = sqrt(g k). Amplitudes: ratio A*k should be < 1 for Gerstner stability: 0.62*0.1014=0.063 fine.

GLSL chunk:

```
vec3 gerstner(vec2 p, float t) — compute displacement+normal? 
```
I'll write a GLSL function `void addWave(...)` accumulating via inout? GLSL functions can take inout params. Simpler: inline loop over const array? WebGL2/GLSL3? ShaderMaterial defaults GLSL1 (ES 1.0) — no arrays of const structs easily... Actually WebGL2 with three r160: GLSL ES 3.0 only if material.glslVersion set. Default compiles as ES 1.0 with auto-conversion? three converts to `#version 300 es` when... no — three uses GLSL1 syntax with gl_FragColor; it does compile as ES 1.00 unless glslVersion set. So write ES 1.0 style.

I'll generate the code string with unrolled waves (4 waves) — fine.

Vertex shader sketch:

```
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vCrest;
#include <fog_pars_vertex>

void main() {
  vec3 pos = position; // plane rotated -PI/2 so position is (x, 0, z)? 
```
PlaneGeometry lies in XY; rotateX(-π/2) baked into geometry via geometry.rotateX(-Math.PI/2) → positions (x, 0, z) with y=0. Good: position.xz are world xz (plane at origin, no transforms on mesh). 

```
  vec2 p = pos.xz;
  float t = uTime;
  float y = 0.0; float px = 0.0; float pz = 0.0;
  float dydx = 0.0; float dydz = 0.0;
  // per wave unrolled:
  // f = W*dot(D,p)+O*t
  // y += A*sin(f); px += Q*A*D.x*cos(f); pz += Q*A*D.y*cos(f);
  // dydx += A*W*D.x*cos(f); dydz += A*W*D.y*cos(f);
  vec3 displaced = vec3(pos.x + px, y, pos.z + pz);
```

For normals I'll use Gerstner tangent/binormal formula:

```
  // accumulators for T and B
  float Tx=1.0, Ty=0.0, Tz=0.0;
  float Bx=0.0, By=0.0, Bz=1.0;
  per wave:
    float s = sin(f), c = cos(f);
    float wa = W * A;
    Tx -= Q*wa*D.x*D.x*s;  Ty += wa*D.x*c;  Tz -= Q*wa*D.x*D.y*s;
    Bx -= Q*wa*D.x*D.y*s;  By += wa*D.y*c;  Bz -= Q*wa*D.y*D.y*s;
  vec3 n = normalize(cross(vec3(Bx,By,Bz), vec3(Tx,Ty,Tz)));
```
Wait earlier: N = B × T where B = ∂P/∂z, T = ∂P/∂x. Let me re-verify: N = B × T computed earlier gave (0,1,0) for flat. B×T = (By*Tz − Bz*Ty, Bz*Tx − Bx*Tz, Bx*Ty − By*Tx). Flat: B=(0,0,1), T=(1,0,0): (0*0−1*0, 1*1−0*0, 0*0−0*0) = (0,1,0) ✓.

But careful with sign of Ty: ∂P/∂x y-component = Σ A W D.x cos(f) → Ty = Σ wa*D.x*c ✓ (with wa = W*A).

vNormal = n (world; plane not transformed so fine). vCrest = y / maxAmp (maxAmp = ΣA). Pass world pos = displaced (mesh at origin).

Fragment:

```
uniform vec3 uDeepColor, uShallowColor, uSkyColor, uSunColor, uSunDir, uFogColor... (fog handled by chunk)
uniform sampler2D uShoreTex;
uniform float uTime;
varying...

float hash, noise...

void main(){
  vec3 N = normalize(vNormal);
  // detail normal perturbation
  float n1 = noise(vWorldPos.xz*0.6 + uTime*0.35);
  float n2 = noise(vWorldPos.xz*1.7 - uTime*0.5);
  N = normalize(N + vec3(n1-0.5, 0.0, n2-0.5)*0.18);
  vec3 V = normalize(cameraPosition - vWorldPos);
  float fres = 0.02 + 0.98*pow(1.0 - max(dot(N,V),0.0), 5.0);
  // base color by "depth": use crest height + distance to shore
  float shore = length(vWorldPos.xz) - texture2D(uShoreTex, vec2(atan(vWorldPos.z, vWorldPos.x)/(2π)+0.5, 0.5)).r;
  float depthFactor = smoothstep(-1.0, 6.0, -shore); // deeper far from shore? shore<0 means inside island (hidden)
```
Hmm: shore = dist - rw. On the beach side outside: shore>0 small. Water near shore (shore in 0..3) → shallow color; far → deep. depthFactor = smoothstep(0.0, 8.0, shore) → 0 near shore → shallow, 1 deep. But also wave crest shallower. Combine: base = mix(uShallow, uDeep, clamp(depthFactor + waveHeightFactor*0.3, 0, 1))? Let's:

```
  float hNorm = vCrest*0.5+0.5;
  vec3 waterCol = mix(uShallowColor, uDeepColor, clamp(depthFactor*0.9 + hNorm*0.25, 0.0, 1.0));
  vec3 R = reflect(-V, N);
  vec3 skyRef = mix(uHorizonColor, uZenithColor, pow(clamp(R.y,0.,1.), 0.6));
  vec3 col = mix(waterCol, skyRef, clamp(fres,0.,1.));
  // sun spec
  vec3 H = normalize(V + uSunDir);
  float spec = pow(max(dot(N,H),0.0), 700.0);
  float sheen = pow(max(dot(N,H),0.0), 48.0);
  col += uSunColor * (spec*1.6 + sheen*0.12);
  // foam
  float crestFoam = smoothstep(0.62, 0.86, hNorm + (noise(vWorldPos.xz*0.8+uTime*0.25)-0.5)*0.35);
  float shoreFoam = smoothstep(2.6, 0.3, abs(shore - 0.2)) * (0.55 + 0.45*noise(...));
  float foam = clamp(crestFoam*0.7 + shoreFoam, 0.0, 1.0);
  col = mix(col, uFoamColor, foam*0.85);
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}
```

Wait ordering with fog after colorspace — fog color uniform then is in sRGB? THREE fog uniform fogColor is set from scene.fog.color — which is a Color in... Color values are stored as-is; when you write new THREE.Color(0xd8ecf5) with color management enabled (default r152+), the hex is interpreted as sRGB and converted to linear-srgb working space automatically! ColorManagement enabled by default: `new Color(0xff0000)` converts hex from sRGB to linear. So fog.color is linear. And in shader after colorspace_fragment, adding fog in linear space then output raw — slight mismatch but the official ocean example does tonemapping→colorspace→fog and looks right... hmm actually in the official example, does it? Let me recall the actual example code (webgl_shaders_ocean fragment end):

```
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
#include <premultiplied_alpha_fragment>
#include <dithering_fragment>
```

I'm fairly confident that's the order in the current example. OK whatever — visually fine either way. I'll match the example.

Fog uniforms: need material.fog = true and UniformsLib.fog merged; three updates fogColor/fogNear/fogFar per frame automatically for materials with fog=true? In WebGLRenderer, p_uniforms.fogColor etc. refreshed in `refreshFogUniforms` when `material.fog` true? The condition in setProgram: 

```
if ( material.fog && material.fog.is... 
```
I recall: `if ( material.fog ) { materials.refreshFogUniforms( m_uniforms, fog ); }` — hmm it's guarded by material.fog === true? There is code: 

```
// common camera uniforms
...
if ( material.fog && fog ) { ... }
```
Hmm risk: For ShaderMaterial the renderer's `refreshUniformsCommon`? Let me recall actual three source (r160) WebGLRenderer.js around setProgram:

```
if ( material.isMeshPhongMaterial || ... ) { materials.refresh... }
...
if ( material.fog === true && fog ) { materials.refreshFogUniforms( m_uniforms, fog ); }
```

I believe there is exactly: `if ( material.fog && fog )` — hmm. In r160 WebGLRenderer.js:

```
p_uniforms.setValue( _gl, 'fogColor', ... )? 
```
Let me think of known fact: Many people use ShaderMaterial with fog and must include fog uniforms and set fog: true — and it works because renderer updates them. The three.js manual page "ShaderMaterial and fog" says: set `fog: true` in ShaderMaterial parameters and include fog uniforms via UniformsLib.fog; three will update fogColor, fogNear, fogFar automatically. Yes — I'm confident this works (docs mention it). 

One more catch: fog chunks also require `vFogDepth` varying set in vertex via `#include <fog_vertex>` which uses `mvPosition`. And `fog_pars_*`. If scene.fog is null it breaks, but we have fog. 

**Sky + fog interplay:** Sky shader doesn't apply fog → horizon shows sky color; water fades to fog color; choose fog color close to sky horizon (pale blue #cfe3ef). Sky turbidity 8, rayleigh 1.2, mie 0.004, g 0.85, exposure via toneMappingExposure 0.65.

**Leaves sway update loop:** every frame update 48 matrices — trivial.

**Deterministic random:** mulberry32 seeded.

**Height function for palms placement:** reuse islandHeight.

**Now write the code carefully.**

Structure:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

/* import map note comment */

// ---------- config ----------
const WAVES: ...
// helpers: mulberry32, hash, valueNoise (JS), smoothstep

// ---------- renderer/scene/camera ----------
// ---------- sky/env/lights/fog ----------
// ---------- ocean (shader) ----------
// ---------- island ----------
// ---------- palms (trunks + instanced leaves) ----------
// ---------- boat ----------
// ---------- controls ----------
// ---------- resize ----------
// ---------- animation loop ----------
// ---------- hooks ----------
```

Careful ordering: define functions before use or use function declarations (hoisted). The spec asks: "top-down, define before referencing" with fixed block order and function declarations. I'll follow.

Let me write the water vertex/fragment shaders fully.

Vertex:

```glsl
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

#include <fog_pars_vertex>

void main() {
  vec2 p = position.xz;
  float t = uTime;

  float y = 0.0;
  float px = 0.0;
  float pz = 0.0;

  float Tx = 1.0; float Ty = 0.0; float Tz = 0.0;
  float Bx = 0.0; float By = 0.0; float Bz = 1.0;

  // wave 1..4 unrolled:
  {
    vec2 D = vec2(0.9599, 0.2800);
    float A = 0.62; float W = 0.10139; float O = 0.99734; float Q = 0.14;
    float f = W * dot(D, p) + O * t;
    float s = sin(f); float c = cos(f);
    float wa = W * A;
    y += A * s;
    px += Q * A * D.x * c;
    pz += Q * A * D.y * c;
    Tx -= Q * wa * D.x * D.x * s;
    Ty += wa * D.x * c;
    Tz -= Q * wa * D.x * D.y * s;
    Bx -= Q * wa * D.x * D.y * s;
    By += wa * D.y * c;
    Bz -= Q * wa * D.y * D.y * s;
  }
  ... (4x)

  vec3 nrm = normalize(cross(vec3(Bx, By, Bz), vec3(Tx, Ty, Tz)));
  if (nrm.y < 0.0) nrm = -nrm;

  vec3 displaced = vec3(position.x + px, y, position.z + pz);
  vWorldPos = displaced;
  vNormalW = nrm;
  vCrest = y / 1.39; // sum amp = 0.62+0.38+0.24+0.14 = 1.38
  vec4 mvPosition = modelViewMatrix * vec4(displaced, 1.0);
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
```

Sum amp: 1.38. Crest-to-trough = 2.76? Wait spec: "crest-to-trough height about 0.5 to 2 units" — crest-to-trough = peak-to-trough = 2*amplitude total max = 2*ΣA when aligned... realistically ΣA max rarely aligns; individual wave crest-to-trough = 2*A. With A1=0.62 → 1.24. Combined max 2.76 but that's rare; typical ~1.5. Hmm "crest-to-trough height about 0.5 to 2 units" — maybe they mean wave amplitude such that visible height in that range. My max combined ~2.8 might exceed. Reduce amps: 0.5, 0.32, 0.2, 0.12 → Σ=1.14, typical crest-trough ~1.2-1.6. Max 2.28 rare. I'll take A = [0.55, 0.34, 0.21, 0.12] Σ=1.22, max crest-trough 2.44 at freak alignment, typical ~1.3. Acceptable — "about 0.5 to 2".

Fragment:

```glsl
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyHorizon;
uniform vec3 uSkyZenith;
uniform vec3 uSunColor;
uniform vec3 uSunDir;
uniform float uTime;
uniform sampler2D uShoreRadius;

varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

#include <fog_pars_fragment>

float hash21(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float vnoise(vec2 p){
  vec2 i = floor(p); vec2 f = fract(p);
  vec2 u = f*f*(3.0-2.0*f);
  float a = hash21(i); float b = hash21(i+vec2(1.,0.)); float c = hash21(i+vec2(0.,1.)); float d = hash21(i+vec2(1.,1.));
  return mix(mix(a,b,u.x), mix(c,d,u.x), u.y);
}

void main(){
  vec3 N = normalize(vNormalW);
  // micro ripple normals
  float e = 0.35;
  float r1 = vnoise(vWorldPos.xz*0.9 + vec2(uTime*0.45, uTime*0.12));
  float r2 = vnoise(vWorldPos.xz*2.3 - vec2(uTime*0.30, uTime*0.55));
  N = normalize(N + vec3((r1-0.5)*0.35, 0.0, (r2-0.5)*0.35));

  vec3 V = normalize(cameraPosition - vWorldPos);
  float ndv = max(dot(N, V), 0.0);
  float fres = 0.02 + 0.98*pow(1.0 - ndv, 5.0);

  float ang = atan(vWorldPos.z, vWorldPos.x) * 0.15915494 + 0.5; // /2π + 0.5
  float rw = texture2D(uShoreRadius, vec2(ang, 0.5)).r;
  float shore = length(vWorldPos.xz) - rw;

  float depthT = smoothstep(0.0, 9.0, shore);
  float hN = clamp(vCrest*0.5 + 0.5, 0.0, 1.0);
  vec3 waterCol = mix(uShallowColor, uDeepColor, clamp(depthT*0.85 + hN*0.35, 0.0, 1.0));

  vec3 R = reflect(-V, N);
  R.y = abs(R.y);
  vec3 skyRef = mix(uSkyHorizon, uSkyZenith, pow(clamp(R.y, 0.0, 1.0), 0.55));
  vec3 col = mix(waterCol, skyRef, clamp(fres, 0.0, 1.0));

  vec3 H = normalize(V + uSunDir);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 720.0);
  float sheen = pow(ndh, 40.0);
  col += uSunColor * (spec * 2.0 + sheen * 0.10);

  // foam
  float foamN = vnoise(vWorldPos.xz*0.7 + uTime*0.22) * 0.6 + vnoise(vWorldPos.xz*2.1 - uTime*0.35)*0.4;
  float crestFoam = smoothstep(0.72, 0.95, hN + (foamN-0.5)*0.45);
  float waveBand = sin(shore*2.2 - uTime*1.6 + foamN*3.0)*0.5+0.5;
  float shoreFoam = smoothstep(3.2, 0.2, abs(shore + 0.4)) * (0.45 + 0.55*waveBand);
  float foam = clamp(crestFoam*0.8 + shoreFoam, 0.0, 1.0);
  col = mix(col, vec3(0.93, 0.97, 0.98), foam*0.8);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}
```

Hmm: `#include <fog_fragment>` after colorspace uses fogColor (linear) — slight double conversion; the official example order... I checked memory: three.js example webgl_shaders_ocean ends:

```
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    #include <fog_fragment>
    #include <premultiplied_alpha_fragment>
    #include <dithering_fragment>
```

I'll keep that.

Note: `texture2D` in GLSL1 — fine.

JS heightAt:

```ts
function heightAt(x: number, z: number, t: number): number {
  let y = 0;
  for (const w of WAVES) {
    const f = w.k * (w.dirX*x + w.dirZ*z) + w.omega * t;
    y += w.amp * Math.sin(f);
  }
  return y;
}
```

Matches shader (ignoring horizontal shift) ✓.

time(): `waveTime` variable updated each frame: `(window as any).__ocean = { heightAt, time: () => waveTime }`.

**Island generation:**

```ts
const ISLAND_R = 20;
function islandHeight(x, z) { ... }
```

Geometry: PlaneGeometry(150,150, 180,180) → 32k verts ok. rotateX(-π/2). Displace: y = islandHeight(x,z). computeVertexNormals. Colors per vertex using normal.

Waterline texture: 256 samples.

Island mesh receiveShadow = true; castShadow = true (self-shadow on peak — with normalBias ok). 

**Palms:** 

```ts
const palmCount = 6;
const leavesPerPalm = 8;
interface LeafData { palm: THREE.Group; local: THREE.Matrix4; phase: number; }
```
Actually store: baseQuat (Quaternion), topLocal (Vector3), scale (number), phase (number), palm (Group). Per frame: q = baseQuat * qSway(a); m.compose(topWorld, q, scaleVec). topWorld = palm.localToWorld(topLocal.clone()) — compute once after scene built: store topWorld per leaf.

Palm group: position (px, py, pz) where py = islandHeight(px,pz) - 0.1 (sink slightly). rotation.y = yaw.

Trunk geometry per palm (unique since lean varies) — fine, 6 TubeGeometries.

Trunk vertex colors for ring texture: after creating TubeGeometry, add color attribute: for each vertex, y local → band factor. TubeGeometry positions attr; compute color per vertex: base 0x8a6b4f multiplied by (0.82 + 0.18*cos(y*14))? Use material.vertexColors = true with white material color.

Coconuts: SphereGeometry(0.13, 8, 6) ×3 at top offsets, color 0x5d4326.

Also add a few rocks on island? Optional; skip (enough).

Leaf geometry (custom BufferGeometry):

```ts
function makeLeafGeometry(len: number, wid: number): THREE.BufferGeometry {
  const L = 8, W = 3; // segments along, across (3 verts across: -1,0,1)
  positions, normals computed later, uvs, indices.
  for i in 0..L: t = i/L;
    const zc = len * t;
    const yc = -droop * t*t * len * 0.5? 
```
Let me define droop amount = len*0.42 at tip. width profile: w(t) = wid * Math.sin(Math.PI * Math.min(1, 0.12 + t*1.05))? At t=0 width small (petiole), max ~t 0.35, taper to 0 at t=1. Use w(t) = wid * (1-t)^0.75 * smoothstep(0, 0.18, t). Hmm at t=1 → 0 ✓.

Across: s in [-1, 0, 1]: x = s * w(t) * 0.5; y = yc + fold * |s| * w(t) * 0.35 (edges up → V); z = zc.

Indices: grid (L+1)×3.

computeVertexNormals; material side DoubleSide.

Leaf instance color: greens 0x3f7d3a → 0x6da24c variation; maybe slight yellow tips — single color per instance fine.

**Sway implementation details:**

```ts
const m = new THREE.Matrix4(); const q = new THREE.Quaternion(); const qs = new THREE.Quaternion(); const sc = new THREE.Vector3();
function updateLeaves(t: number) {
  for (let i = 0; i < leaves.length; i++) {
    const L = leaves[i];
    const a = Math.sin(t*1.6 + L.phase) * 0.10 + Math.sin(t*2.7 + L.phase*1.7) * 0.045;
    const b = Math.cos(t*1.3 + L.phase*2.1) * 0.05;
    qs.setFromAxisAngle(X_AXIS, a);
    const qz = _q2.setFromAxisAngle(Z_AXIS, b);
    qs.multiply(qz);
    q.copy(L.baseQuat).multiply(qs);
    sc.setScalar(L.scale);
    m.compose(L.topWorld, q, sc);
    leavesMesh.setMatrixAt(i, m);
  }
  leavesMesh.instanceMatrix.needsUpdate = true;
}
```

X_AXIS = new THREE.Vector3(1,0,0) etc.

**Boat build code:** as planned.

Loft geometry:

```ts
function buildHull(): THREE.BufferGeometry {
  const L = 4.2, W = 1.7, D = 0.72;
  const N = 16, M = 8;
  positions: (N+1)*(M+1)
  for i in 0..N: t = i/N;
    z = (t-0.5)*L;
    const w = halfWidth(t);
    const sy = sheer(t);
    const dp = depth(t);
    for j in 0..M: a = j/M * π;
      x = Math.cos(a)*w;
      y = sy - Math.sin(a)*dp;
  indices...
}
halfWidth(t): 
  const bow = 1 - Math.pow(smoothstep(0.62, 1.0, t), 1.7);
  const stern = 0.55 + 0.45*Math.sin(Math.PI*Math.min(t*1.4, 1.0)); // at t=0 → 0.55, rises to 1 at t~0.36
  return (W*0.5) * Math.max(0.02, stern * bow);
```
Hmm at t=0: stern=0.55, bow=1 → 0.47W*? = 0.47? W*0.5*0.55 = 0.47 → stern half-width 0.47, mid 0.85, bow→0.02. Good.

sheer(t) = 0.03 + 0.20*pow(Math.abs(t-0.5)*2, 2.4) → ends 0.23, mid 0.03.
depth(t) = D*(0.55 + 0.45*Math.sin(Math.PI*Math.min(t*1.15,1))) * (1 - smoothstep(0.7,1,t)*0.55) — bow shallower.

Wait sheer at ends 0.23 means gunwale at stern/bow is 0.23 above origin; hull bottom mid = 0.03-0.72 = -0.69. Waterline 0 → draft mid 0.69 fine.

Transom fan at t=0: points j=0..M (U shape) plus closing edge between first and last (gunwale straight line) — fan from centroid of those points. Build separate small geometry, merge as separate mesh (transomMesh) — or just include as extra "section" — simplest: separate mesh with its own geometry: positions = section points at t=0 + center point; triangles fan. Material same as hull.

Deck: outline points: right gunwale t 0→1: (w(t), sheer(t)-0.06, z(t)); then left t 1→0: (-w(t), sheer(t)-0.06, z(t)). Fan from center (0, sheer-0.06, 0)? Fan with center vertex — but deck outline ~oval; fan from center (0, y, 0.1?) fine. Slight inset: multiply x by 0.96.

Rim curve: points along gunwale: right side t0→1 at y=sheer(t), then left t1→0. CatmullRomCurve3 closed, TubeGeometry(curve, 72, 0.05, 6, true), material teal.

Cabin etc as boxes.

Mast: CylinderGeometry(0.045, 0.06, 2.7, 8), position (0, 1.35+0.03?, 0.5). Deck top at ~0.03 mid... mast base y=0.0 → place center 1.35. Slight rake: rotation.x = -0.06.

Boom: CylinderGeometry(0.03,0.03,1.5) rotateX(π/2) → along z, position (0, 0.42, -0.28).

Mainsail via makeSail({ mastX:0, top: new V3(0, 2.62, 0.47), tack: (0,0.34,0.62), clew: (0,0.45,-1.25), belly: 0.30, uvTiling }). Jib: top (0, 2.15, 0.44), tack (0, 0.34, 1.78), clew (0, 0.4, 0.6), belly 0.22.

Wait jib clew near mast at 0.6 and tack at bow 1.78 — jib foot between them, head near mast top. OK.

makeSail: grid NU=8 (chord), NV=8 (height). For v in 0..NV: vv=v/NV; y = lerp(tack.y, top.y, vv); zTop edge = lerp? Define luff point L(v) = (0, y, luffZ(v)) where luffZ = lerp(tack.z, top.z, vv); leech point R(v) = (0, y, lerp(clew.z, top.z, vv)) — at vv=1 both = top.z → chord 0 at head ✓. For u in 0..NU: z = lerp(luff.z, leech.z, u); x = belly * sin(π u) * (0.35+0.65*sin(π*vv))^? scale belly by vv (no belly at head/tack line? belly max mid): x = belly * sin(π*u) * sin(π*vv*0.85+0.15)^0.8. Also y slight: y -= 0.05*sin(π u)*sin(π vv) (sag). positions; indices; computeVertexNormals.

Sail material: MeshStandardMaterial({color 0xf6f1de, side: DoubleSide, roughness 0.85}). Maybe slight sheen.

Boat heading: local +Z forward. Place group rotation.y = 0.5 (rad) so it angles nicely. Base position (12, 0, 14).

Per-frame boat update:

```ts
function updateBoat(t: number) {
  const g = boatGroup;
  const yaw = BASE_YAW + Math.sin(t*0.05)*0.05; // slow drift heading? keep yaw constant, drift pos
  const dx = Math.sin(yaw), dz = Math.cos(yaw); // forward
  const rx = Math.cos(yaw), rz = -Math.sin(yaw); // right
  const px = BASE_X + Math.sin(t*0.045)*1.4 + ...;
  const pz = BASE_Z + Math.cos(t*0.038)*1.4;
  const hC = oceanHeightAt(px, pz, t);
  const hF = oceanHeightAt(px+dx*1.2, pz+dz*1.2, t);
  const hB = oceanHeightAt(px-dx*1.2, pz-dz*1.2, t);
  const hR = oceanHeightAt(px+rx*0.85, pz+rz*0.85, t);
  const hL = oceanHeightAt(px-rx*0.85, pz-rz*0.85, t);
  g.position.set(px, hC + 0.06, pz);
  g.rotation.order = 'YXZ';
  g.rotation.y = yaw;
  g.rotation.x = -Math.atan2(hF - hB, 2.4);
  g.rotation.z = Math.atan2(hR - hL, 1.7);
}
```

Check pitch sign: front higher (hF>hB) → bow up → rotation.x should be negative (since positive rotation.x pitches bow down as computed earlier: R_x(θ) maps +Z → (0,−sinθ, cosθ): θ>0 → bow dips down). hF>hB → want bow up → θ<0 → rotation.x = -atan2(hF-hB, ...) ✓.

Roll: right higher (hR>hL) → right side up → rotation.z: R_z(θ) maps +X → (cosθ, sinθ, 0): θ>0 → right side rises ✓ → rotation.z = +atan2(hR-hL, ...) ✓.

Order YXZ: yaw applied... rotation order 'YXZ' means R = Y * X * Z? In three, Euler order 'YXZ' applies... the rotation matrix = R_Y * R_X * R_Z? Three's Euler 'YXZ' means intrinsic rotations in order Y then X then Z — matrix computed as m = RotY * RotX * RotZ. So roll (z) applied first in local, then pitch, then yaw — fine for small angles.

**Sun/sky numbers:**

elevation 34°, azimuth 135°. sunVec via spherical: 
```
const phi = THREE.MathUtils.degToRad(90 - elevation);
const theta = THREE.MathUtils.degToRad(azimuth);
sun.setFromSphericalCoords(1, phi, theta);
```
DirectionalLight position = sun*90; target (0,0,0) default; add target to scene.

Shadow camera: left -38 right 38 top 38 bottom -38, near 30, far 160, mapSize 2048, bias -0.0003, normalBias 0.03, radius 4 (PCFSoft).

Hmm shadow camera near: light at sun*90; distance to origin 90; near 30 far 160 covers ±? distance from light to island plane along dir: 90 → near 90-60=30, far 90+60=150 ✓.

**Hemisphere + env:** hemi intensity 0.45. Directional 2.4. Exposure 0.62.

Check overall brightness — can't run; choose sensible.

**OrbitControls:** enableDamping, dampingFactor 0.06, maxPolarAngle = Math.PI*0.495 (just above horizon to avoid going underwater), minDistance 8, maxDistance 160, target (0,2,0). enablePan true but limit? fine.

**Resize:** update camera aspect, renderer size.

**Ready flag:** after first render in loop.

**TS strict details:**

- `const canvas = renderer.domElement; document.body.appendChild(canvas);`
- Unused imports none.
- DataTexture type: `new THREE.DataTexture(data, size, 1, THREE.RedFormat, THREE.FloatType)`; set `magFilter = THREE.LinearFilter; minFilter = THREE.LinearFilter;` — RedFormat+FloatType filterable? Float linear filtering requires OES_texture_float_linear — widely supported in WebGL2; fallback NearestFilter to be safe? Use HalfFloatType? Half float linear filtering is core in WebGL2. Use HalfFloatType with Uint16Array? Converting float→half manually is annoying. RedFormat FloatType with LinearFilter — on most mid-range GPUs OK (WebGL2 float-linear is an extension but commonly available). Safer: use NearestFilter? Shore radius smooth variation matters; nearest would band. Alternative: store radius normalized in a LuminanceFormat? deprecated. Or use unsigned byte texture: radius in [0,64] → byte = (r/64*255). LinearFilter on unsigned byte is universally filterable. Precision 64/255=0.25 units — banding in foam maybe; foam smoothstep width ~3 units → 0.25 steps visible? Slightly. Use byte with range 0..255 mapping r*4 (so 1 unit = 1 byte): radius ~20 → 80 → byte precision 1 unit?? worse. Map r in [12, 28] → (r-12)*16 → byte: precision 1/16 unit ✓ range up to 27.75. In shader: rw = tex.r*16.0/255.0... wait encode: byte = round((r - 12) * 16); decode r = b/255/16 + 12. Do that. Or simpler: FloatType + LinearFilter and accept. Mid-range GPU WebGL2: OES_texture_float_linear is ~universally available on WebGL2 (it's widely supported; WebGL2 itself requires... no, float-linear is optional extension but available on virtually all desktop/mobile GPUs). I'll use FloatType LinearFilter — and if unsupported it still samples (nearest-ish fallback? Actually if extension missing, filtering float texture generates error... could break). To be safe use the byte encoding. Fine, byte encode.

Actually simplest robust: use float texture with NearestFilter? Banding in shore foam — foam band width 3 units; steps of ~ (R*Δang...) radius varies smoothly with angle; nearest step = R*(2π/256) ≈ 20*0.0245 = 0.49 units. Hmm banding visible in foam edge maybe acceptable... I'll do byte encoding, precision 1/16 unit — smooth. 

Wait — but I could also just pass the waterline radius as an analytic function? The island's angular noise is composed of sines — I could define r_w(θ) directly with the same formula used for Reff! If island height uses h = f(d/Reff(θ)) with Reff = R*n(θ), then waterline radius ≈ where h=0 → u=1 → d = Reff(θ) exactly (since h(Reff)=0 by construction, and underwater part continues negative). So waterline radius IS R*n(θ) analytically! Then in GLSL: rw = R * (1 + 0.16 sin(3θ+1.3) + 0.10 sin(7θ+4.1) + 0.06 sin(11θ+2.2)) — pass same constants to shader! No texture needed. But my islandHeight also has the bump term H2*exp(...) which is positive everywhere — it shifts the zero crossing slightly (h=0 where cone part + bump = 0 → d slightly beyond Reff). The bump at the waterline (d≈Reff≈20) is exp(-(20/7)²)≈ e^-8.2 ≈ 0.0003 — negligible! So waterline ≈ Reff within centimeters. 

But wait: I planned islandHeight to continue below water with slope: h = -0.35 - (d-Reff)*0.18 for u≥1 — at d=Reff h = -0.35?? discontinuity! Fix: h(u≥1) = -(d - Reff)*0.18 - small. Let me define smoothly: for u≥1: h = -(d - Reff) * 0.22. At u=1 → 0 ✓ continuous. Underwater slope 0.22 — at plane edge d=75: h = -12 — fine (hidden).

But then the beach profile for u<1: h = H1*pow(1-u, 1.45) + H2*exp(-(d/7)^2). At u→1: h→0 + tiny ✓. Slope at waterline: dh/dd = -H1*1.45*(1-u)^0.45/Reff → 0 at waterline → flat beach — good with waves.

Hmm, but with zero slope at waterline the beach is quite flat — good for tropical sand.

Also add angular noise to h itself for beach lumps: h += (noise(x*0.3,z*0.3)-0.5)*0.5*sin(π*clamp(1-u,0,1))? Adds waviness to waterline? No — that term is 0 at u=1? sin(π*(1-u)) is 0 at u=1 ✓ (since 1-u=0) and max mid-island. So waterline stays exactly Reff(θ) → GLSL matches exactly. 

So no DataTexture needed — GLSL computes rw from same constants. I'll still keep the angular noise coefficients in both. This guarantees shore foam matches island. 

But careful: my JS islandHeight must be THE function used for mesh + palms + this GLSL. Write constants:

```
const ISLAND = {
  R: 20,
  h1: 6.2, p1: 1.5,
  h2: 3.6, r2: 7.5,
  n1: 0.16, f1: 3, p1_: 1.3,
  n2: 0.10, f2: 7, p2_: 4.1,
  n3: 0.06, f3: 11, p3_: 2.2,
};
```

GLSL string built from these constants via template.

islandHeight(x,z):
```
const d = Math.hypot(x, z);
const ang = Math.atan2(z, x);
const n = 1 + ISLAND.n1*Math.sin(ISLAND.f1*ang + 1.3) + ISLAND.n2*Math.sin(ISLAND.f2*ang + 4.1) + ISLAND.n3*Math.sin(ISLAND.f3*ang + 2.2);
const Reff = ISLAND.R * n;
let h;
if (d >= Reff) h = -(d - Reff) * 0.22;
else {
  const u = d / Reff;
  const t = 1 - u;
  h = ISLAND.h1 * Math.pow(t, ISLAND.p1) + ISLAND.h2 * Math.exp(-(d*d)/(2*ISLAND.r2*ISLAND.r2));
  h += (valueNoise(x*0.28+7.3, z*0.28+2.9) - 0.5) * 1.4 * Math.sin(Math.PI * Math.min(Math.max(t,0),1));
}
return h;
```

Wait valueNoise JS deterministic — fine (not needed in GLSL).

Peak at center: 6.2 + 3.6 = 9.8 ✓ (5-15).