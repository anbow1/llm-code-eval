We need to write a single TypeScript file that includes a Three.js scene: a sea with Gerstner waves in a shader material, a boat that bobs up and down on the waves, an island with palm trees, leaf instances, sky, sun, fog, tone mapping, camera at (35,12,35), exposure for testing.

Main requirements:
- Import THREE from 'three', addons from 'three/addons/...'.
- Must compile with tsc --strict, zero errors.
- Renderer sized from window, handle resize.
- setAnimationLoop, delta/elapsed.
- Expose __scene, __camera, __renderer, set __ready after first frame.
- Sea: at least 400x400, vertex shader animation, 3+ directional waves, crest-to-trough 0.5–2 units.
- Water shading: normals from waves, deep/shallow colors, Fresnel reflection of sky, specular highlight from sun, foam near crests and shore optional.
- Expose __ocean = { heightAt(x, z, t), time() }, must match.
- Boat: primitives, 4 units long, about 3+ meshes in a group, at (12,0,14), within 25 units from origin, drifts slowly allowed. Height follows water, pitch/roll from slope sampling. Expose __boat, meshes cast shadows.
- Island: procedural, centered at origin, width 30–50, peak 5–15 above water, slopes down to sea, sand near waterline, grass/rock at higher elevations (vertex colors). At least 5 palm trees: curved trunks, crown of leaves. Draw all leaves of all palms as a single InstancedMesh with 30+ instances, sway in wind by updating instance matrices each frame, instanceMatrix.needsUpdate = true. Expose __leaves. Expose __island; receive shadows.
- Sky: gradient sky dome or Sky addon. DirectionalLight as sun, aligned with sky's sun position, cast shadows (shadow camera covers island and boat). Expose __sun. Hemisphere/ambient fill light.
- scene.fog that blends into the horizon, ACESFilmic tone mapping, sRGB output.
- PerspectiveCamera at exactly (35,12,35), looking at (0,2,0).
- Ocean grid ≤256x256 segments, shadow map ≤2048.

Design decisions:

Use Sky addon from 'three/addons/objects/Sky.js'. TypeScript: are there types? three addon types — since three r150+, TypeScript types are bundled with the package (three provides its own types since r126? Actually three has always provided its own .d.ts). Addons have types in three/examples/jsm — three ships with its own types (via three/examples/jsm in package's "types"? Hmm. Does the three npm package include TypeScript definitions in `three/examples/jsm/...`? No — three ships its own types in `src/*.d.ts`? Historically @types/three was needed. Since three r150+? No. The `three` package includes TypeScript declarations: "types" field points to... Actually the npm package `three` includes `build/three.module.js`, and types come from DefinitelyTyped `@types/three`. But do recent three versions (r161+?) bundle their own types? Let me think.

As of 2024-2025, does the `three` package bundle TypeScript types? No — the `three` package does not officially bundle types; you need `@types/three`. Hmm, but in many challenges of this kind, @types/three is assumed to be installed. Instructions say "must compile with `tsc --strict` with zero errors" — assume @types/three is available. With @types/three, 'three/addons/...' — do the addons path mappings exist in @types/three? The `three` package.json has an exports mapping: "./addons/*": "./examples/jsm/*". @types/three provides module declarations for 'three' and relative paths 'three/examples/jsm/...' and also 'three/addons/...'? Does @types/three include "three/addons" declaration? I believe recent @types/three versions declare modules for both `three/examples/jsm/*` and `three/addons/*`? Hmm.

Actually, in three-r167+ @types/three was renamed... @types/three package definitely supports 'three/addons/*' imports. Since mid-2023 DefinitelyTyped added it (three added the "exports" field with addons alias in r148). @types/three has a folder structure mimicking examples/jsm; the 'three/addons/*' mapping works via tsconfig paths? Not automatically. Hmm.

To be safe, could avoid addon imports entirely — but the requirement is "sky: gradient sky dome or Sky addon" — gradient sky dome is allowed! Can make custom gradient sky dome with shader, completely avoiding addon imports. That reduces TS risk. But the sun position must be "visible". Can render sun disc in sky shader based on sun direction uniform.

But the requirement explicitly allows gradient sky dome. However, using Sky addon looks better. Risk: typing for 'three/addons/objects/Sky.js'. The environment likely has @types/three installed with addons support... Not sure. The instructions say "addons from 'three/addons/...'", implying addons imports are expected to work. So the environment supports them. Still, to minimize risk I could go with custom sky dome — gives full control over horizon blending with fog and sun disc. Honestly a well-crafted sky gradient with sun disc and atmospheric scattering approximation looks quite good and matches the fog color.

Given "graphics quality matters", Sky addon (Preetham) looks nice but tends to blow out with tone mapping; a custom gradient is more predictable. But the sun disc needs to be visible. Can draw sun disc in sky shader with smoothstep on dot(dir, sunDir) with glow.

Let me write a custom sky dome:

- Large sphere (radius ~800) with ShaderMaterial, side: BackSide, depthWrite false, fog: false.
- Vertex: pass world direction.
- Fragment: gradient from horizon color to zenith color; sun disc + glow using sunDirection uniform; maybe add subtle haze near horizon.

Colors: zenith deep blue (#3a7bd5-ish?), horizon warm pale (#cfe8f5). Match fog color to horizon color so distant sea blends.

Sun elevation: choose direction like normalize(vec3(0.55, 0.42, -0.35))? Want sun positioned so camera at (35,12,35) looking at origin sees it nicely. Camera looks from (35,12,35) toward origin: view direction (-1,0,-1)/√2 ish. If sun is opposite side of island (i.e., negative x negative z region), sun is in view — backlight. Backlit water with specular sparkle looks beautiful but might silhouette the island. Alternatively sun more from the side/behind camera. Let's put sun at direction like normalize(-0.4, 0.35, -0.6)? Hmm, then sun is in view direction (camera looking toward -x,-z). Actually if sunDir (from origin toward sun) is (-0.5, 0.4, -0.6) normalized, camera at (35,12,35) looks toward (0,2,0) i.e., direction (-35,-10,-35) normalized ≈ (-0.69,-0.2,-0.69). Sun would be upper-left of view center. This gives nice specular path on water toward camera — sun glitter. Backlit boat and island could look dramatic. But shadows cast toward camera (dark side facing camera). Might look moody.

Better: put sun to the side and slightly behind camera so scene is lit with long shadows across frame. E.g., sunDir = normalize((0.6, 0.45, -0.3)): sun is +x (right behind camera at (35,12,35)?) Camera is +x +z corner. Direction from camera to sun... For sun to be behind camera, sunDir should be roughly the same as camera position direction (35,?,35) i.e., +x,+z. Let sunDir = normalize((0.5, 0.35, 0.75)): sun is above and toward +z side. Then light comes from behind-right of camera; island is well-lit, shadows fall toward -x,-z (away from camera, partially hidden). Hmm, shadows away from camera less visible.

Compromise: sunDir = normalize((0.55, 0.4, -0.45))? Then sun is in view, slightly right of island (camera looking -x,-z; screen right is... camera forward (-0.69,-0.2,-0.69), up ~y; right vector = forward × up? right = normalize(cross(forward, worldUp))? cross((-0.69,-0.2,-0.69),(0,1,0)) = ( (-0.2*0 - (-0.69*1)), ... let's compute: cross(f, up) = (f.y*up.z - f.z*up.y, f.z*up.x - f.x*up.z, f.x*up.y - f.y*up.x) = (-0.2*0 - (-0.69)*1, (-0.69)*0 - (-0.69)*0, (-0.69)*1 - (-0.2)*0) = (0.69, 0, -0.69). So screen right is (+x,-z) direction. sunDir (0.55,0.4,-0.45) normalized ≈ (0.69,0.5,-0.56)... dot with right (0.707,0,-0.707): 0.55*0.707 + (-0.45)(-0.707) = 0.707 → quite right. And forward dot: (-0.69)(0.55)+(-0.69)(-0.45) = -0.38+0.31 = -0.07... wait forward is (-0.69,-0.2,-0.69); sunDir is toward camera? Let me normalize sunDir (0.55,0.4,-0.45): length = sqrt(0.3025+0.16+0.2025)=sqrt(0.665)=0.815 → (0.675,0.49,-0.552). Dot with forward (-0.69,-0.2,-0.69): -0.466 -0.098 +0.381 = -0.183. So sun is somewhat behind camera (dot with forward negative means sun is behind camera? Forward dot with direction-to-sun positive means sun in front). Negative → sun behind camera plane... but camera looks at island so "behind" means sun is behind the camera's shoulder. Hmm, dot -0.183 means sun is slightly behind camera. So mostly side-lit from right. Good lighting: island lit from right, shadows fall leftward, visible. Water specular not directly toward camera but Fresnel + sun glitter still there.

Let's pick sunDir = normalize((0.6, 0.45, 0.2))? Dot with forward: (-0.69)(0.6)+(-0.2)(0.45)+(-0.69)(0.2) = -0.414-0.09-0.138 <0. Also behind. Side-lit from +x. Meh.

Honestly, side lighting at ~30–40° elevation looks good. Let's use sunDir = normalize((0.7, 0.5, -0.3)) → normalize: length sqrt(0.49+0.25+0.09)=sqrt(0.83)=0.911 → (0.768,0.549,-0.329). Elevation ~33°. DirectionalLight positioned at sunDir * 80, targeting origin. Shadow camera ortho covering ~ -60..60.

Sky shader sun disc: intensity based on dot(viewDir, sunDir): disc via smoothstep(cos(0.03), cos(0.02)?) Sun angular radius ~0.5° typical but bigger looks better: use cos(0.02 rad)? Let's do: d = dot(dir, sunDir); disc = smoothstep(0.99993, 0.99997, d)? That's ~0.6°. For prettier glow: glow = pow(max(d,0), 600)*... plus broad haze pow(d,8)*0.15 near horizon? Add sun tint.

Also to avoid horizon seam with fog: sky dome material fog:false, and horizon color = fog color.

Fog: scene.fog = new THREE.Fog(horizonColor, 120, 700)? Ocean is 400x400 so half-extent 200; corners at ~283 from origin. From camera, sea horizon edge is... With fog 120–700, sea edges at ~200-280 distance from camera would be moderately fogged, sky horizon at same color — visible seam? Better: fog from 100 to 450, so ocean corners (~250) are almost fully fogged, and sky horizon matches. Or make ocean 600 wide? Requirement is at least 400x400. Can do 500x500 with 256 segments (grid spacing ~1.95 units — waves with wavelength ~8-20 fine). Let's do 520 x 520 with 256x256 segments? Vertex spacing 2.03. Waves need enough resolution: smallest wavelength ~6 units → 3 samples per wavelength, marginal but OK given smooth shading; maybe make min wavelength ~8.

Actually better: 480 size, 255 segments? Grid segments must be ≤256. 480/256 = 1.875 units spacing. Wave wavelengths: 42, 23, 13, 8? Sum of 4 Gerstner-like or sine. Height: crest-to-trough total ~1.2-1.6.

Let's define waves as Gerstner for realism. But heightAt must match shader displacement. Gerstner moves points horizontally; requirement is ignore horizontal displacement: heightAt returns only vertical displacement at original (x,z). But actual shader with Gerstner: for a given (x,z) the surface's height is not just sum because horizontal displacement maps different material points... The requirement says "heightAt returns the vertical displacement applied by the shader at original position (x,z) at wave time t (ignore the small horizontal shift for Gerstner waves)". So as long as we compute y = Σ A_i sin(d_i · (x,z) * k_i + ω_i t + φ), that's what we implement — matches the vertical component of shader at the original position. Boat follows heightAt and visually it aligns.

Alternatively use sum of sines (no horizontal displacement) + slight horizontal via derivative? Simpler: vertical sines but compute normal analytically from derivative in shader — looks like real waves especially with sharpness. But Gerstner has pointy crests, flatter troughs, looks much better. Let's do Gerstner in shader (displace x,z,y), and in JS heightAt just sums y components at original position, which is exactly what shader applies to the vertex at (x,z) (vertex moves horizontally too but the displacement applied to the vertex at original position (x,z) has that y). So requirement satisfied: "vertical displacement applied by shader at original position (x,z)".

Implementation: 4 Gerstner waves:

wave params (dirX, dirZ normalized, amplitude A, wavelength L, speed via ω):
- w1: dir (1, 0.35), A 0.42, L 42, ω = sqrt(9.8 * k)? For deep water dispersion ω = sqrt(g k), k = 2π/L. g=9.8. k1 = 0.1496, ω1 = sqrt(9.8*0.1496)=sqrt(1.466)=1.211.
- w2: dir (0.8,-0.6), A 0.25, L 23 → k=0.2732, ω=1.637.
- w3: dir (-0.45,0.89) normalized, A 0.14, L 12 → k=0.5236, ω=2.266.
- w4: dir (0.2,1), A 0.07, L 7.5 → k=0.8378, ω=2.866.

Sum of A: 0.88 → crest-to-trough max ~1.76. Good (0.5-2).

Gerstner Q factor: Q_i = steepness; typical Q ≤ A*k*... to avoid loop, Q_i * A_i * k_i ≤ 1 (steepness S_i = Q_i * k_i * A_i ≤ ~0.8 for single wave). Let's pick steepness S per wave 0.55, 0.5, 0.45, 0.4; Q_i = S_i/(k_i*A_i).

Gerstner formula (Crest = A, direction D=(dx,dz), w = ω, k = 2π/L, phase φ0=0, t):
f = w*t + k*(D.x*x + D.z*z)? Wait sign: standard: theta = k * dot(D, pos.xz) - w*t (wave moving in D direction with time). Or plus. Either way, JS must match shader exactly.

Define in shader:

for each wave i:
  float theta = k * dot(D, p.xz) - w * t;   // p = original position (x,z)
  float c = cos(theta), s = sin(theta);
  pos.x += Q * A * D.x * c;
  pos.z += Q * A * D.z * c;
  pos.y += A * s;

Tangent/binormal accumulation for normal (standard GPU Gems):
Tangent T = (1 - Q*A*k*D.x*D.x * s? ...). Standard:

T = vec3(1 - Σ Q A k D.x² s, -Σ Q A k D.x D.z s, -Σ Q A k D.x c)
B = vec3(-Σ Q A k D.x D.z s, 1 - Σ Q A k D.z² s, -Σ Q A k D.z c)
N = normalize(cross(B, T))

Let me recall GPU Gems Chapter 1 formula:

P.x = x + Σ Q A D.x cos θ
P.y = Σ A sin θ
P.z = z + Σ Q A D.z cos θ

T = (1 - Σ Q A D.x² cos... hmm with θ = k D·x - ωt? Let me derive: displacement:
dx = Q A D.x cosθ, dy = A sinθ, dz = Q A D.z cosθ, θ = k(D.x x + D.z z) - ωt.

∂/∂x: dx/∂x = -Q A D.x² k s; dy/∂x = A k D.x c; dz/∂x = -Q A D.z D.x k s.
Tangent T = (1 - Q A D.x² k s, A? wait, dy/dx = A k D.x c... hmm sign: derivative of sinθ w.r.t. x is k D.x cosθ. Yes.

T = (1 - Σ Q A k D.x² s, Σ A k D.x c, -Σ Q A k D.x D.z s)
B = ( -Σ Q A k D.x D.z s, Σ A k D.z c, 1 - Σ Q A k D.z² s )
N = normalize(cross(B, T)).

Let me implement in shader and in JS the same sum (JS only needs heightAt — just y = Σ A sin(k(D·p) - ωt); time() returns current t).

Wait — note: heightAt must return "the vertical displacement applied by the shader at original position (x,z)". In Gerstner, shader adds A sinθ to y. So heightAt = Σ A_i sin(k_i (D_i·(x,z)) - ω_i t). Good.

In JS implement exactly the same constants, sharing an array of wave definitions. To ensure match, let's define waves in a TS array and use it both for shader code generation (string building) and for JS heightAt.

Boat placement: boat at (12,0,14), within 25 of origin. Drift: slow drift around anchor — small circular drift of radius ~1.5 around (12,14), keeping within 25 of origin. Height: y = heightAt(x,z,t) + offset (draft ~0.25). Pitch/roll: sample heightAt at bow/stern (±2 along boat heading) and port/starboard (±1.4 lateral), compute pitch = atan2(height difference / distance), roll similar, plus smooth with lerp. Boat group rotation order: rotation.set(pitch? around local x...). Boat's forward direction: let's orient boat along +x? Let's define boat length along local Z? Make hull along X-axis (length 4 in X). Then bow is +x. Heading angle: slowly rotate heading to face waves? Keep heading fixed at, say, -30° facing island? Boat is at (12,14), island radius ~20, so boat is near shore. Face toward island? Doesn't matter much. Let heading be slowly varying? Simpler: fixed heading yaw = -0.6 rad maybe.

Orientation computation: worldForward = (cos yaw, 0, sin yaw)? Define forward = (Math.cos(yaw), 0, Math.sin(yaw)), right = ... If boat model has length along +X as bow, then yaw rotates around Y so local +X maps to world (cos yaw, 0, -sin yaw)? With standard rotation Y: local X (1,0,0) → (cos yaw, 0, -sin yaw). Good.

Pitch about local Z? If forward is local +X, then pitching (bow up/down) is rotation around local Z-axis... Rotation around Z moves X into Y. Roll is around local X (forward). Simpler: build boat with bow along +Z? Hmm.

Approach: set boat.rotation.order = 'YXZ'? Or manually build quaternion: boat.rotation.set(roll?, pitch?, yaw) with proper axis. Let me define model along local +Z: bow at +Z (z=+2, stern z=-2, length 4). Then:
- Yaw: rotation.y = heading (rotate +Z forward to world: local Z → (sin yaw, 0, cos yaw)).
- Pitch: rotation.x — rotation around X tilts +Z toward -Y for positive? Rotation matrix Rx(θ): z axis (0,0,1) → (0, -sinθ? ) Rx: y' = y cosθ - z sinθ; z' = y sinθ + z cosθ. So local +Z maps to (0, sinθ, cosθ). So positive rotation.x raises bow. Pitch θ = atan2(hBow - hStern, length)? if bow (forward sample) is higher, bow should rise → rotation.x = +atan((hFront - hBack)/L)? Wait positive rotation.x raises bow — we want bow rise when front is higher: θ = atan2(hFront - hBack, L), L=4? Actually pitch angle = atan(Δh/Δx). OK.
- Roll: rotation.z: rotation about Z maps +X to (cosθ, sinθ,0): positive rotation.z raises local +X (starboard? if bow is +Z then local +X is... facing +Z with Y up, +X is left? In right-handed coord system facing +Z, +X is... cross(up, forward) = (0,1,0)×(0,0,1) = (1,0,0). So right = +X? Facing +Z, right hand: right vector = forward × up = (0,0,1)×(0,1,0) = (0*0-1*1, 1*0-0*0, 0*1-0*0) = (-1,0,0). So right = -X, left = +X. Whatever.) Roll θ = atan2(hLeft - hRight? ...). Use samples: right = (cos? ) let me compute world right: local +X after yaw: (cos yaw, 0, -sin yaw). Roll is positive rotation.z tilting +X upward: z-axis unchanged. If sample at +X side is higher, we want +X side to rise → rotation.z = +atan((hPlusX - hMinusX)/beam)? Positive rotation.z raises +X. So roll = atan2(hPX - hMX, beam), PX = position + right*beam/2 where right = (cos yaw, 0, -sin yaw)? Hmm wait, local +X after rotation.y = yaw is (cos yaw, 0, -sin yaw). Yes.

But order of rotations: THREE default order 'XYZ' applied as R = Rx Ry Rz? In three.js, Euler order 'XYZ' means rotation matrix = Rz? Hmm: three.js applies intrinsic rotations in the order specified: order 'XYZ' → matrix = RX * RY * RZ? Actually Matrix4.makeRotationFromEuler for 'XYZ' is... The resulting rotation: for order 'XYZ', object rotates around local X, then local Y, then local Z? The matrix computed for 'XYZ' equals Rx·Ry·Rz (extrinsic z first?...). Let me think: three.js's Quaternion.setFromEuler for 'XYZ':

q = qx * qy * qz? The code for 'XYZ':
quaternion.set(x..., ...) formula: for 'XYZ':
q = ... c1=cos(x/2) etc.:
qx = (s1,0,0,c1), qy=(0,s2,c2,0)? Let me recall known result: Euler order 'XYZ' in three.js means the rotation matrix is R = R_x(x) R_y(y) R_z(z)? Hmm actually I recall for order 'XYZ', three's makeRotationFromEuler builds a matrix that's equivalent to applying Z, then Y, then X in world? Let me recall the actual matrix code:

te[0] = c2*c3 (from three source, for 'XYZ'): matrix = 
[ c2c3, -c2s3, s2 ]
[ c1s3 + s1s2c3, c1c3 - s1s2s3, -s1c2 ]
[ s1s3 - c1s2c3, s1c3 + c1s2s3, c1c2 ]

This is R = Rx? Let's check: pure y (c2=1,s2=0? no c2=cos y...). If x=z=0: c1=c3=1, s1=s3=0: matrix = [c2, 0, s2; 0,1,0; -s2, 0, c2] = standard Ry. OK.

If small angles, order doesn't matter much. For robustness, let me set boat.rotation.order = 'YXZ', and apply yaw = rotation.y, pitch = rotation.x, roll = rotation.z. For 'YXZ': R = Ry * Rx * Rz (yaw applied last, outermost). This is exactly what we want: first roll about local Z (forward axis? boat bow is +Z; roll should be about forward axis = local Z), then pitch about local X (side axis), then yaw. For order 'YXZ', matrix = Ry·Rx·Rz. Local +Z forward: first Rz affects X,Y (roll — but roll around Z, which is forward, yes, rotation about the forward axis, correct). Then Rx pitches about new X. Then Ry yaws.

So: rotation.order='YXZ'; rotation.y = yaw; rotation.x = pitch; rotation.z = roll.

Wait, but with bow along +Z and roll about Z — rolling about forward axis. Yes, Z is forward. Pitch about X. Yaw about Y. YXZ order gives Ry Rx Rz.

Smooth: use exponential smoothing with damping on pitch/roll/y: current += (target - current) * (1 - exp(-dt*3)).

Boat construction from primitives:
- Hull: use several primitives — elongated hull from a "capsule-like" shape: can use LatheGeometry? Simplest and attractive: build hull from multiple boxes/cylinders? Better: extrude shape for hull? "Boat built from primitives" — at least 3 meshes. Let's do:
  - Hull: custom BufferGeometry? Primitives suggested. We can use CylinderGeometry scaled for hull: e.g., a box hull with tapered bow using rotated box. Or combine: hull base = flattened CylinderGeometry?

  Nice approach: hull from LatheGeometry (a primitive class!) — lathe is core geometry. But lathe gives round symmetric hull — like a canoe bowl. Can scale to 4 x 1.4 x 1.2? Lathe profile: points from (0, -0.5?) hull cross-section... Lathe rotates around Y; bowl shape: profile from center bottom outward. Scale x/z non-uniformly for elongated hull — acceptable.

  Alternative simpler and better looking: build hull as box hull with pointed bow using "ExtrudeGeometry"? also not primitive.

  Let's compose the hull from:
  - Main hull body: BoxGeometry(1.3, 0.7, 3.2) at y 0.35, wood material.
  - Bow: ConeGeometry (4-sided? or use a cylinder with radiusTop small?). ConeGeometry(0.65, 1.2, 4, 1) rotated to point +Z, scale y to 0.7 — creates a pointed prow. Rotate cone: ConeGeometry points +Y; rotate x by +90°? Rotate around X by π/2: +Y → +Z? Rx(π/2): y→z. Yes, rotateX(Math.PI/2) makes cone point +Z. Then scale (1, 0.55, 1)? scaling y is... after rotation, geometry baked with rotateX; then mesh.scale = (1, 0.75, 1). Cone radius 0.65 matches half-width of hull 0.65. 4 radial segments makes pyramid — diamond cross section: might look weird; use radialSegments 12 and scale y to flatten: bow cross-section rounded, looks like a rounded prow. OK.

  Actually nicer hull: use "hull" from scaled cylinder: CylinderGeometry along Z: cylinder radius 0.7, height 3.4, rotate X 90°, scale y 0.6 → rounded pontoon hull, then deck box on top, plus transom. Rounded hull looks like a dinghy. Add keel line? Keep simple but pretty:

  Boat group "sailboat-ish dinghy":
  1. Hull: CylinderGeometry(0.75, 0.75, 3.6, 16, 1, false) rotated to Z axis, scale (1, 0.55, 1) → elongated rounded hull, wood red? Color: deep red or white hull.
  2. Deck: BoxGeometry(1.3, 0.12, 3.3)? Rounded? Just a box slightly narrower than hull top. Or elliptical deck: CylinderGeometry(0.72,0.72,3.4,16) scaled y 0.1, placed at top.
  3. Cabin: BoxGeometry(0.8, 0.45, 1.1), toward stern, white.
  4. Mast: CylinderGeometry(0.045, 0.06, 3.4, 8) at x0, z 0.2, y ~2.
  5. Boom: small horizontal cylinder? Optional.
  6. Sail: triangular — use custom BufferGeometry or Shape? "Primitives" — plane? Sail can be a curved PlaneGeometry (modify vertices) or simply: create BufferGeometry from 3 vertices with double side. That's fine (primitives loosely). Let's make a slightly curved triangular sail from PlaneGeometry(1.6, 2.6) with vertices curved? Simpler: create a custom BufferGeometry triangle with a slight bulge from subdivisions? To keep code compact: use PlaneGeometry(1.5, 2.4, 8, 8), curve x by (1 - (y/h)²)? and place as mainsail behind mast, rotated. Whitish, DoubleSide.
  7. Optional jib sail on bow side.

  All cast shadows.

Island:
- Procedural: PlaneGeometry(60, 60, 96, 96)? Island 30–50 across; plane 60x60 with radius falloff, underwater part sinks below. Height function: radial-based: r = sqrt(x²+z²); base = islandHeight(x,z) = peak * smoothstep falloff + noise. Use JS value noise (hash-based) to displace. Ensure peak 5–15 above water: max ~9. Slopes down to below water: at r=26 (edge), y = -3 or so. Sand color near waterline (y < 0.9), grass above, rock at steep slopes/high. Vertex colors.

  Noise: implement a small 2D value noise with smooth interpolation, plus fbm 3 octaves. Deterministic.

  Island mesh: PlaneGeometry(64, 64, 128, 128) rotated -π/2 about X; set y per vertex; compute normals; vertex colors:
   - y > waterline+? Sand: y between -1.2 and 1.4 → sand color (0.87, 0.82, 0.62).
   - Grass: y 1.4..? Green (0.18, 0.42, 0.16), varied with noise.
   - Rock: steep slope (normal.y < 0.62) or high y>6 → gray.
  Blend with smoothstep to avoid harsh boundaries.

  Material: MeshStandardMaterial with vertexColors: true, roughness 1. receiveShadow = true, castShadow = true (island should receive shadows; casting from island to water isn't very important; but island's self shadowing at low sun is nice: enable castShadow too? Shadow map covers island; self-shadowing from island OK. Enable both.)

  Underwater part: island plane extends past beach; below water surface seen through semi-transparent water? Water is opaque shader (no transmission). Water shader is opaque, so underwater island part is hidden — fine. But near shore, water surface is above the submerged island slope — shallow water color near shore would need depth... Foam near shore is plus — could compute foam from island proximity: distance from island center in shader? We know island is at origin, so foam ring where water depth ~0: island height function known only in JS... Simpler: pass island radius approx: foam where distance from origin is between R1 and R2 with noise? Foam ring at r ∈ [16, 24]? Actual shoreline where island height=0 — can compute islandHeightAt(x,z) in JS and pass as small data texture? Overkill. Alternative: compute foam ring procedurally with noise-perturbed radius: foam = smoothstep of |r - (20 + noise(angle)*2)|? But actual shoreline radius varies with noise displacement. If I design island height function to be primarily radial with small noise amplitude, shoreline is roughly circular at r≈18-20 with noise. Can compute same island height function in GLSL? Duplicating noise in GLSL is possible but tedious.

  Better: bake island height to a small DataTexture (e.g., 128x128 covering [-32,32]²), sample in water shader for shallow color + shore foam. Clean and cheap! Create THREE.DataTexture with FloatType RGBA? RGBA float texture needs OES_texture_float in WebGL1 — but three r150+ defaults to WebGL2 so fine. Use RedFormat FloatType with LinearFilter. In shader: sample with uv = (xz + 32)/64. Water depth = -islandY (if islandY >0 is land). Shallow tint: mix deep → shallow by depth; foam: band where depth ∈ (−0.1, 0.5) i.e. shoreline, animated with waves: foam = smoothstep(0.6, 0.1, depth) * (0.5+0.5*sin(time*2 + noise)) etc. Also foam near crests: crestFactor from wave steepness — use y displacement / maxA, plus Jacobian approximation? Simple: foam based on smoothed wave height: crest = smoothstep(0.45, 0.8, h/maxH). Good enough.

  Also use island height texture for boat? No.

- Palm trees: at least 5. Trunk: curved — build with TubeGeometry along a CatmullRomCurve3 (core geometry, fine) or stacked cylinder segments. TubeGeometry with radius taper? TubeGeometry has constant radius; taper requires custom. Simplest attractive: trunk = TubeGeometry(curve, 12, 0.18, 6) plus a few torus rings? Or build trunk from 8 stacked short cylinders along the curve, each oriented along tangent — looks segmented like a palm. Let's do tube with slight radius (0.16) and bend; acceptable. Actually let me taper: create TubeGeometry then modify positions to taper radius: for each vertex... TubeGeometry parameter order: (tubularSegments+1) rings each radialSegments+1 vertices. Can scale ring vertices toward curve point. Doable: for i in 0..tubularSegments: ringCenter = curve.getPoint(i/tubularSegments); taper = 1 - 0.45*t; scale each vertex offset by (v - center) * taper. Fine.

  Palm placement: pick 6-8 positions on island at radius 6–14 with height from islandHeight function > 1.6 (above beach) — compute y, place trunk base slightly buried. Trunk height ~4-5.5, random lean direction. Crown: at top, ~7-9 leaves per palm → 7 palms * 7 leaves = 49 instances ≥30.

  Leaves: single geometry — curved leaf blade: create with PlaneGeometry(0.45, 2.4, 1, 8) bent downward with droop and slight fold? Instanced with Matrix per leaf: position at crown, orientation: outward direction with droop pitch. Sway: update instance matrices each frame with wind: rotate leaves about base by small angle sin(time*1.3 + phase) * amp. Efficient enough for ~50 instances.

  Leaf geometry: plane with vertices shifted to curve: for each vertex with y in [0, L] (translate so base at 0, tip at y=L, then rotate? Easier: build plane, rotate so along +Y? Let me do: PlaneGeometry(width, length, 2, 8); this is in XY plane, centered. Translate by +length/2 in y → base at y=0, extends up to y=length. Then droop: y decreases as we go outward? Actual palm leaf droops from base: starts going up/out and arcs down. In instance local space: bend along y: z? Let me define leaf along +Y with bend toward -Z? Then per instance orient with a matrix: base at crown, rotate so leaf points outward+down: quaternion from direction.

  Simpler construction: leaf geometry along +Y (base 0, tip L). Bend: for each vertex, z += droop * (y/L)² (curves toward +Z), and taper width toward tip: x *= (1 - 0.8*(y/L))? Also a midrib fold: z -= fold * |x|? Keep: slight V fold: z += fold*|x| makes cross-section V upward... well, minor. Also compute normals.

  Instance matrix: T(basePos) * R(yaw about Y) * R(pitch about X, droop from vertical) * S(scale). Compose with THREE.Object3D dummy or Matrix4 compose. For sway: pitch_eff = pitch + sin(t*ω + φ)*0.05, also yaw wobble. Update each frame, instanceMatrix.needsUpdate = true. Store leaf data array {base: Vector3, yaw, pitch, phase, scale}.

  Leaf material: MeshStandardMaterial green (0.2,0.5,0.15), DoubleSide, maybe slight color variation per instance with instanceColor. InstancedMesh supports setColorAt — do it once (not every frame). Fine.

- Also some rocks on beach (dodecahedrons) for quality — cheap and nice. Maybe some grass patches? Keep rocks only.

Sky dome: SphereGeometry(900, 32, 16), BackSide. Fog on dome: ShaderMaterial default fog false — good. Camera far must exceed 900: set far 2000.

Sun in sky shader: uniform sunDir. Fragment:
vec3 dir = normalize(vWorldPosition);
float h = clamp(dir.y, -1, 1);
Sky gradient: mix(horizonColor, zenithColor, pow(max(h,0), 0.55)); plus below-horizon blend to sea-ish haze color.
Sun: float sd = dot(dir, sunDir); disc = smoothstep(0.99990, 0.99996, sd) * bigIntensity? with tone mapping ACES, sun disc should be bright: multiply by 20? Use additive glow: glow = pow(max(sd,0.), 350.)*0.35 + pow(max(sd,0.),32.)*0.12; sun tint warm.
Also horizon haze: warm tint near sun on horizon.

Sun position in scene: sunLight.position = sunDir * 120 (target origin). Shadow: DirectionalLightShadow, mapSize 2048, ortho camera left/right/top/bottom ±45? Covers island (~r 26) + boat within 25: use ±55 for safety, near 20 far 300, bias -0.0005, normalBias 0.5? For a large scene 2048 with ±55 → texel ~5.4cm? 110/2048 = 0.054 m/texel, good.

Wait: shadow camera needs to cover island and boat, both within ~30 of origin: ±55 is fine.

Water shader details:

Uniforms: uTime, uSunDir, uDeepColor, uShallowColor, uFoamColor?, uSkyHorizon, uSkyZenith (for fresnel reflection color approximation), uSunColor, uIslandTex, uIslandExtent (32), uCameraPos? (cameraPosition is a built-in in ShaderMaterial? cameraPosition is a built-in uniform available in ShaderMaterial — yes, three injects cameraPosition). fog: use manual fog in shader to match scene.fog: use fogColor/near/far uniforms manually, or set fog: true with #include <fog_pars_fragment> etc. in ShaderMaterial. Easier to do manual: compute fogFactor from distance, mix to fog color. Scene fog affects island/boat with standard materials — FogExp2 or Fog? Use THREE.Fog(color, 90, 520)? Let me think about distances: camera at (35,12,35); distance to origin ~51. Ocean extends ±200 (or ±240). Far corner from camera is ~(−200..): distance up to ~400. Fog far ~380? If water edge is at distance < fog far, we see the water edge silhouette against sky dome — ugly seam unless fully fogged. So water size 480 (half 240). Far corner from camera: (−240,−240): distance = sqrt(275² + 275²) ≈ 389 + height 12 → ~390. With fog far 360, that corner is fully fogged. Water near edges from camera: nearest edge points: from camera (35,35) to edge x=240: point (240, 35): distance 205. Fully fogged at 360? No — 205 < 360, partially fogged. Then beyond water edge (240+, 35) is sky dome horizon. Seam: water edge at distance ~205, fog factor (205-90)/(360-90)=0.43 → 43% fogged water meets unfogged sky horizon — visible line.

Options: (a) water much bigger (1000x1000, but segments limited → spacing 3.9 too coarse for waves near camera). (b) radial trick: displace outer vertices in shader? Keep grid uniform. (c) fog far small, e.g. 300: nearest water edge distance 205 → fog (205-90)/(300-90) = 0.55, still visible seam. (d) blend water to horizon fog color at edges in water shader: mix water color to fog color based on radial distance from origin? Not distance-based but... seam occurs at water edge where fog is insufficient. Boost water fog: use custom fog curve in water shader with smaller far (say 240) so water edge is fully fogged while island (r≤26) and boat unaffected (distance from camera to island ≤ 80). Water near camera (distance 5-150) still has some fog — fine, looks like haze. But island uses scene.fog with far 520 — different fog params on water vs other objects, but water's extra fog just looks like atmosphere over distance; island doesn't get fogged much anyway (dist ≤ 90, with fog near 90). Consistent enough: water fully fogged by ~250; sky horizon color = fog color; island barely fogged.

So: scene.fog = new THREE.Fog(horizon, 120, 600) for standard materials; water shader does its own: fogF = smoothstep(nearW=60, farW=260, dist)? Actually smoothstep gives a smooth blend; at edge dist 205: (205-60)/(260-60)=0.725 → smoothstep(0.725)≈0.84 — 84% fogged, slight seam? Make farW 220: (205-60)/160 = 0.9 → smoothstep 0.972 ≈ almost full. Corners 389 → full. Set water fog far 230, near 70. But hmm, water between island (r 26, dist from camera ~60-80) and edge gets progressively fogged; island is at distance ~50-80 from camera, water behind island is heavily fogged — creates nice depth. But shallow color and foam near shore at ~40-70 distance from camera: fog near 70 → light fog there. OK.

Or even simpler: water size 700x700 with segments 256 → spacing 2.7. Waves with min wavelength 8-13: ~3-5 samples/wave — with smooth normal interpolation it's actually OK? Gerstner crest sharpness needs resolution. Hmm, prefer detail near camera. Let's stick with 480 with custom water fog. Actually let's do size 520 with spacing 2.03, water fog far 250. Nearest edge from camera: edge is at x=260: point (260,35): dist 225 → smoothstep((225-70)/180=0.86)≈0.94 — slight seam but sky near horizon is also hazy and similar color... Risky. Let me make it robust: also fade to fog color by radial distance in water shader: fog based on max(distFromCamera, ...) no — let me just compute edge fog: use smoothstep with far 240 for water, size 480: nearest edge (240,35)→205, factor smoothstep((205-70)/170=0.79)≈0.90. Corner (−240,−240)→~389 full. Visible seam at 10%: horizon band of water is 10% water color 90% fog color — probably looks fine as haze. Plus horizon is nearly all sky anyway. Also add a slight vertical gradient to sky near horizon = fog color, so seam is minimal.

Even better: make water plane a circle? PlaneGeometry rotated; circle radius 300 with segments? CircleGeometry(300, 256) has 256 segments around perimeter but concentric rings — need to displace rings radially? CircleGeometry has limited interior vertices (single center + ring). Nope. PlaneGeometry is fine.

Hmm, alternatively fog far 200 with water size 420: nearest edge (210,35): dist 175 → smoothstep((175-60)/140=0.82)=0.92. Same. Let's keep 480.

Wait, actually the fog could also depend on distance from camera projected... overcomplicating. This is fine.

Also: requirement "scene.fog that blends distant sea with horizon" — scene.fog is set; water uses matching manual fog. To be safe, also include standard fog uniforms in water shader? Manual is fine; requirement says scene.fog is set — done.

Water surface normals: from Gerstner accumulation. Also add small normal perturbation detail (cheap noise-based ripple?) — optional; skip for perf/simplicity, but add a small high-freq wave (wave 4 handles it).

Water fragment:
- N (from varying), V = normalize(cameraPosition - worldPos),
- Fresnel = pow(1 - max(dot(N,V),0), 5) with F0 0.02 → F = 0.02 + 0.98*pow(...).
- Reflection color: approximate sky: mix(horizon, zenith, pow(max(reflectDir.y, 0), 0.6)) + sun glow in reflection direction: pow(max(dot(reflectDir, sunDir),0), 400)*sunIntensity? Simpler: sample same sky function — inline sky gradient function in water shader (copy of sky fragment). Yes! Define skyColor(dir) function used by both sky dome and water reflection.
- Refraction/body color: mix(deep, shallow, shallowFactor), shallowFactor from island texture depth + maybe wave height.
- Specular: Blinn-Phong: H = normalize(V + sunDir); spec = pow(max(dot(N,H),0), 240) * sunColor * shadow-ish; sun intensity high for glint (e.g., 30 * fresnel-ish?). Sun glitter also from small normal detail — add small procedural normal perturbation: two sin waves for high frequency? Add tiny derivative noise from same waves (wave 4 does it).
- Foam: shore foam: sample island texture: depth = -islandH (positive = underwater). shoreFoam = smoothstep(0.9, 0.15, depth) * ... times animated edge: edge = depth - 0.35 - 0.25*sin(uTime*1.4 + x*0.8 + z*0.6)? Let's do: band = smoothstep(0.0,0.25,depth) * smoothstep(1.1,0.5,depth) → ring where depth in (0.25..0.5); times (0.6 + 0.4*sin(time*2 + sin(angle...)))? Add noise-like variation via sin combos.
  Crest foam: crestF = smoothstep(0.55, 0.95, h/maxSumA) where h is wave height varying (normalized), times small.
  foam = clamp(shoreFoam*waveAnim + crestFoam*0.5, 0, 1); mix color to foamColor (0.92,0.96,0.97).

- Alpha: opaque (transparent false) — but near shore, water above island: opaque fine. Actually semi-transparent water near beach showing sand through would be nice... adds sorting complexity with foam. Let's keep opaque, use shallow color to fake.

Island height function (shared JS + baked texture):

function islandHeight(x, z):
 r = sqrt(x²+z²)
 base falloff: h = peak * smoothstep-like: use h0 = 9.5 * pow(max(0, 1 - (r/24)²), 1.4)? At r=0: 9.5; r=20: (1-0.694)=0.306^1.4 → 9.5*0.19=1.8; r=24→0. Then extend seabed: for r>24, sink: h = -2.5 * smoothstep(24, 34, r)? Combine: h = 9.5*shape - seabed... Let's define:
 land = 9.0 * Math.pow(Math.max(0, 1 - (r/23)*(r/23)), 1.35);
 sea = -4.0 * smoothstep(20, 40, r); // down to -4 at r≥40
 noise: fbm2(x*0.09, z*0.09)*1.4 * landMask? Multiply noise by clamp(land/2,0,1) so noise mostly shapes land not seabed; plus small seabed noise 0.4*smoothstep? Simple: h = land + sea + n1*1.6*smoothstep(0.5, 3.0, land+?) hmm.

Simpler: h = land + sea + noiseAmp * (fbm-0.5), noiseAmp = 1.2 * smoothstep(-0.5, 2.0, land + sea)?? I want noise to also vary shoreline: noise near shore (land small but > -1). Let me do: h = land + sea + (fbm(x*0.11+7.3, z*0.11+2.1) - 0.5) * 2.0 * smoothstep(-2.5, 1.5, land) ... at r=23 land=0 → smoothstep(-2.5,1.5, 0)=0.625 → noise ±1.0 varying shoreline. At r=26: land 0 (max(0,..)=0) → same. Beyond r 40: land 0, sea -4: smoothstep(-2.5,1.5,-4)=0 → no noise → flat seabed -4, hmm, but underwater flat is hidden under opaque water anyway. But water shader samples island texture for shallow color/foam — foam ring where depth in (0,1): shoreline is around r where land ≈ -sea... near r 22-26. Good.

Add central peak: 9 + extra? Max height ~9 + noise 1 = 10 → within 5-15. Peak ~10.

Island plane 64x64 covers r ≤ 32; sea at r 32 is -4 (smoothstep(20,40,32)=0.896 → -3.58). Underwater plane edges at -3.5 hidden under opaque water. But water shader's shallow color uses texture sampled within ±32 — beyond that, texture clamps to edge value. Fine.

But wait — island plane corner (r up to 45) — PlaneGeometry(64,64) corners at r=45.3: sea = -4*smoothstep→ -4, land 0 → -4. OK, hidden.

Island extent for texture: use 70 (half) to include corners? Water samples island height across water surface; texture domain [-36,36] is enough (anything beyond → depth ≤ ~-3.5 → deep). Use half-extent 36, texture 128x128 → texel 0.5625 — foam band 0.25-1.1 depth fine with linear filter.

islandHeight implementation details: deterministic pseudo-random hash noise:

function hash(ix, iz) { let n = ix*374761393 + iz*668265263; n = (n ^ (n >> 13)) * 1274126177; n = n ^ (n>>16); return (n>>>0)/4294967295; }
valueNoise(x, z): bilinear smoothstep interp of hashes at integer corners.
fbm: 3 octaves.

Use Math.imul for strict TS overflow safety? Regular multiplication may exceed 2^53? ix up to say 4096*374761393 ≈ 1.5e12 fine; n ^ ... requires int32 — JS bitwise auto-coerces to int32, deterministic. (n>>>0)/4294967296 fine. Values could be large but within double precision. OK.

smoothstep(a,b,x) helper.

Now for water shader — write carefully.

Wave definitions shared:

const WAVES = [
 { dx: 1.0, dz: 0.35, amp: 0.42, len: 42, steep: 0.55 },
 { dx: 0.83, dz: -0.56, amp: 0.26, len: 23, steep: 0.5 },
 { dx: -0.42, dz: 0.91, amp: 0.15, len: 12, steep: 0.5 },
 { dx: 0.24, dz: 0.97, amp: 0.08, len: 7.6, steep: 0.45 },
];
Normalize dirs in code. k = 2π/len, ω = sqrt(9.81*k), Q = steep/(k*amp).

heightAt JS: sum amp*sin(k*(dx*x+dz*z) - w*t). Crest-to-trough: 2*Σamp=1.82 — in range 0.5-2.

Shader code generation: build GLSL loop with uniform arrays? Simpler: hardcode 4 waves with #define-like constants generated into the string from JS. Generate string via JS template with constants inserted with .toFixed(6). Same constants used in JS heightAt computed in double precision. Small mismatch between float32 GLSL and double JS — imperceptible; requirement "must match" — close enough (test probably samples boat y vs __ocean.heightAt). Boat y computed in JS and matches heightAt exactly; shader visual match within float precision.

Actually safer: compute in JS the wave params, inject with float precision? Float32 rounding of coefficients introduces tiny differences (~1e-5) — fine.

Gerstner in shader:

vec3 gerstner(vec2 p, out vec3 nrm, out float crest) { ... }

Let me write shader:

vertex:
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveH; // normalized height 0..1
varying vec2 vUW;

Wave constants injected:
#define NW 4 — or loop with array uniforms: use uniform vec4 uWaves[4]; where xy=dir, z=amp*k? Let's inject constants — simpler and faster.

float waveH(vec2 p) => sum amp_i * sin(k_i * dot(D_i, p) - w_i * uTime);

Vertex main:
vec3 pos = position; // plane rotated? PlaneGeometry rotated in geometry so position is already xz? Let me rotate the geometry itself: geo.rotateX(-PI/2) then position.xz is horizontal, y up.
vec2 p = position.xz;
vec3 disp = vec3(0.0);
vec3 T = vec3(1,0,0); vec3 B = vec3(0,0,1);
for each wave:
 float th = k*dot(D,p) - w*uTime;
 float c = cos(th), s = sin(th);
 disp.x += Q*A*D.x*c; disp.z += Q*A*D.z*c; disp.y += A*s;
 float QA_k = Q*A*k;
 T.x += -QA_k*D.x*D.x*s; T.y += A*k*D.x*c; T.z += -QA_k*D.x*D.z*s;
 B.x += -QA_k*D.x*D.z*s; B.y += A*k*D.z*c; B.z += -QA_k*D.z*D.z*s;
normal = normalize(cross(B, T)); — verify orientation: flat wave → T=(1,0,0), B=(0,0,1); cross(B,T) = (0,0,1)×(1,0,0) = (0*0-1*0, 1*1-0*0, 0*0-0*1) = (0,1,0). Good, up.

vWaveH = disp.y / totalAmp *0.5+0.5.
worldPos = modelMatrix * vec4(position + disp, 1). Plane at origin no transform — still use modelMatrix for correctness.

fragment:
precision from renderer default (highp).
uniforms: uTime, uSunDir, uDeep (Color), uShallow, uSkyZenith, uSkyHorizon? Actually inline sky function:

vec3 skyColor(vec3 d, vec3 sunDir) {
 float h = clamp(d.y, 0.0, 1.0);
 vec3 col = mix(uHorizon, uZenith, pow(h, 0.5));
 // sun glow
 float sd = clamp(dot(d, sunDir), 0.0, 1.0);
 col += uSunTint * (pow(sd, 8.0)*0.10 + pow(sd, 64.0)*0.18);
 return col;
}

For water reflection, d = reflect(-V, N): reflect view dir about normal; if N perturbed, reflection varies → shimmer.

Body color:
Depth from island texture: float ih = texture2D(uIsland, (wpos.xz + uIslandHalf)/ (2*uIslandHalf)).r; — texture stored as R float. In WebGL2 with LinearFilter on float texture: R32F with linear filter requires OES_texture_float_linear... WebGL2: linear filtering on 32F is not guaranteed (needs OES_texture_float_linear extension). Use HalfFloatType instead (linear filtering on 16F is nearly core? in WebGL2 linear filtering on 16F is supported via OES_texture_half_float_linear? hmm — in WebGL2, float textures (both 16F and 32F) filterable only with OES_texture_float_linear (for 32F) / OES_texture_half_float_linear (for 16F)? Actually WebGL2: RGBA16F is color-renderable and filterable? Let me recall: WebGL2 core supports linear filtering on half-float textures (16F)? I believe OES_texture_float_linear is needed for 32F; 16F linear filtering is core in WebGL2. Yes: "In WebGL2, texture filtering for half float (16F) formats is supported natively; full float (32F) requires OES_texture_float_linear."

To be safest: store height in 8-bit? Quantization of 1/255 for [-4, 12] range: 0.063 step — foam band 0.85 wide — banding in foam edge might be visible, but foam is noisy anyway; shallow gradient fine with dithering? Better: encode height in 16F with LinearFilter — widely supported. Or encode in RGBA8 as two channels? Overkill. Use HalfFloatType with THREE.HalfFloatType, format RedFormat. Hmm RedFormat + 16F: R16F is filterable? color-renderable R16F requires EXT_color_buffer_half_float; filtering of R16F should be fine. Alternatively use RGFormat? Let's use RGBAFormat + HalfFloatType with height in .r = safest for compatibility. 128*128*8 bytes = 128KB, fine.

Alternative: use NearestFilter with 256 texture — foam edge would stair-step. Go with linear.

THREE.DataTexture(data, 128, 128, THREE.RGBAFormat, THREE.HalfFloatType). Data: Uint16Array? DataTexture with HalfFloatType expects data as...? Does THREE accept Float32Array with HalfFloatType? I think DataTexture with HalfFloatType needs Uint16Array of half floats (three won't convert). Actually three supports Float32Array data with HalfFloatType? DataTexture upload: glFormat rgba, glType = half float; texImage2D with Float32Array and HALF_FLOAT type would error. So need Uint16Array with IEEE half encoding. Manual float→half conversion is possible but annoying. Alternative: use FloatType with 32F + NearestFilter, do bilinear manually in shader? Extra code.

Simpler alternative: skip texture — compute foam/shallow analytically!

Reconsider: shallow/foam only need distance to shoreline. If island height field is dominated by radial shape + mild noise, we can approximate in GLSL: land approx = 9.0 * pow(max(0,1 - (r/23)²), 1.35) - 4*smoothstep(20,40,r) (ignoring noise). Then water depth ≈ -landApprox. Noise (±1) shifts shoreline by ~1-2 units — foam ring won't hug actual sand edge exactly; visible mismatch? Foam ring slightly offset from actual waterline could look weird on beach... but actually real shore foam doesn't hug perfectly (waves wash). Mismatch up to ~1.5 units — noticeable? Foam band is 0.25..1.1 depth ≈ radial width: d(depth)/dr near shore ~ (9*1.35*(2r/23²)... let's compute slope at r=21: land = 9*(1-(21/23)²)^1.35 = 9*(1-0.833)^1.35=9*0.167^1.35 = 9*0.0893=0.80; slope ≈ derivative: d/dr [9*(1-(r/23)^2)^1.35] = 9*1.35*(1-u)^0.35 * (-2r/529), u=(r/23)²: at r=21: = -9*1.35*0.545*0.0794 ≈ -0.527 /unit. Noise amplitude ±1 → shoreline shifts ~±1.9 units radially, while depth band 0..1 spans ~1.9 units radially. So noise-driven foam-only approximation band could overlap actual beach or water by up to ~2 units. Hmm.

Middle ground: implement value noise in GLSL too — small hash-based noise is easy in GLSL (fract(sin(dot))-style hash can be inaccurate; use fract(sin()) hash — visually fine for foam, but then GLSL shoreline differs slightly from JS island mesh (different hash functions → completely different noise!). The island mesh geometry uses JS noise; GLSL foam uses its own noise → mismatch again.

Best correctness: bake island height into texture. Handle half-float encoding properly: write a tiny float→half converter (standard bit manipulation), or use FloatType + NearestFilter with manual bilinear in shader (4 taps). Manual bilinear is ~10 lines and fully compatible:

float sampleIsland(vec2 wxz) {
  vec2 uv = (wxz + uHalf) / (2.0*uHalf) * uTexSize; // in texel units
  vec2 f = floor(uv); vec2 fr = uv - f;
  // clamp
  vec2 uv0 = (f + 0.5) / uTexSize; vec2 duv = 1.0/uTexSize;
  float h00 = texture2D(uIsland, uv0).r;
  float h10 = texture2D(uIsland, uv0 + vec2(duv.x,0)).r;
  float h01 = texture2D(uIsland, uv0 + vec2(0,duv.y)).r;
  float h11 = texture2D(uIsland, uv0 + duv).r;
  return mix(mix(h00,h10,fr.x), mix(h01,h11,fr.x), fr.y);
}

Use FloatType + NearestFilter (WebGL2 core, no filter ext needed for sampling; texelFetch-like via nearest — but texture2D with nearest works anywhere). FloatType DataTexture with Float32Array — supported (WebGL2 core R32F; RGBA32F color-renderable? we don't render to it, just sample — fine in WebGL2). Good, let's do that: RGBAFormat + FloatType, NearestFilter, manual bilinear. Also handle out-of-range: clamp uv to [0.5, size-0.5]/size.

Alternatively simpler: single channel RedFormat FloatType. texture(...).r works. Let's use RedFormat? some drivers grumpy; RGBA safest. 128² *16B = 256KB fine. Actually just RGBA Float32: 128*128*4 floats = 65536 floats = 256KB. Fine.

Boat orientation sampling uses __ocean.heightAt directly in JS — exact.

Now the Sky: write a dome with a similar skyColor function + sun disc:
disc = smoothstep(0.99993, 0.99997, sd) — angular size: cos θ ≈ 0.99995 → θ ≈ 0.57°. Real sun 0.53° — nice. But sun disc through ACES tonemapping with intensity ~1 blows to white nicely. Multiply disc by e.g., 8 * sunColor? Keep modest: add vec3(1.2)*disc? ACES will compress. Let's do col += uSunTint * disc * 3.0.

Sun elevation ~33° — from camera at (35,12,35) looking at (0,2,0) with sunDir (0.768, 0.549, -0.329): sun is in view? forward·sunDir = -0.18 (computed earlier with slightly different normalization). So sun is outside frustum (behind camera side). Hmm — requirement: "with visible sun position" — sun should be visible in scene? "sky: gradient sky dome or Sky addon, with visible sun position" — I interpret: sun position should be clear/visible in sky (sun disc visible). If sun disc not in initial camera frustum, testers might not see it. Camera FOV 55? fov 50, aspect wide. Half horizontal FOV ~ atan(tan(25°)*1.78)? With 16:9: hfov/2 = atan(0.466*1.78)=39.7°. forward·sunDir = -0.18 → angle between forward and sunDir = 100° — sun not visible. To make sun visible in initial view, sunDir should have positive dot with forward (looking at -x,-z): choose sunDir = normalize((-0.55, 0.38, -0.75))? Then sun is toward island in the back-left — backlit scene. Lighting: island lit from back-left; camera sees shaded side — moody but potentially dark. Compromise: sunDir = normalize((-0.62, 0.34, -0.5))? Normalize: len sqrt(0.3844+0.1156+0.25)=sqrt(0.75)=0.866 → (-0.716, 0.393, -0.577). Elevation 23°. forward (−0.69,−0.2,−0.69)·sunDir = 0.494-0.0786+0.398=0.81 → 36° off axis; half diagonal FOV ~ maybe within? Horizontal half FOV 39.7°, but sun is 23° up; vertical half FOV 25° — borderline: sun near top of frame? angle up: sunDir elevation 23°, camera forward pitch = asin(-0.2/1)= -11.5°. Vertical angle diff = 23 - (-11.5) = 34.5° > 25° → sun above top of frame. Hmm.

Lower sun elevation to ~12-15° (golden hour!) — beautiful lighting, long shadows, sun disc near horizon visible in frame. sunDir = normalize((-0.60, 0.26, -0.76)): len sqrt(0.36+0.0676+0.5776)=sqrt(1.005)=1.0025 → ≈ (-0.60, 0.26, -0.758). Elevation 15°. forward·sunDir = 0.414 - 0.052 + 0.523 = 0.885 → 27.7° from forward. Vertical: elevation 15 vs camera pitch -11.5 → 26.5° above view center; vertical half fov 25 — still just outside. Camera pitch: from (35,12,35) to (0,2,0): Δ=(-35,-10,-35); pitch = atan(-10/49.5) = -11.4°. Vertical half FOV 25 → top of frame is +13.6° elevation. Sun at elevation 15° is just above. Lower sun to elevation ~10°: sunDir = normalize((-0.72, 0.176, -0.67)): elevation asin(0.176)=10.1°. forward·sunDir: 0.497-0.035+0.462=0.924 → within horizontal? horizontal offset: compute azimuth: sun azimuth = atan2(-0.72, -0.67) ≈ 227°; camera forward azimuth = atan2(-0.69,-0.69)=225°. Sun almost straight ahead horizontally! Great: sun disc slightly above island, visible in upper frame (elevation 10° vs frame top 13.6°) — yes visible!

Low golden hour sun: long shadows, warm light, glitter path on water toward camera (sun ahead → specular reflection toward camera — gorgeous). Island backlit: camera-facing side shaded — need decent fill: hemisphere light intensity ~0.6 with sky blue / sea green ground; also ambient. DirectionalLight intensity ~2.5 warm (1.0, 0.75, 0.5)? Low sun through atmosphere is warm: color 0xffd9a0-ish, intensity 3 (physicallyCorrect-ish). Backlit palm trees rim-lit — beautiful. Island front side: fill from hemisphere + slight cool "bounce". Should look good and dramatic.

But shadows: sun from (-0.72, 0.176, -0.67)*distance → light position at e.g. (-150, 37, -140). Shadow camera near/far: 1..400. Shadow stretches toward camera (+x,+z) — palm shadows fall on beach toward camera — visible and pretty.

Low sun + shadow camera: with elevation 10°, trees of height ~5 cast shadows ~28 units long. Ortho box ±55 fine; light near 50? Light at distance 200 from origin: position sunDir*200 = (-144, 35, -134). Shadow camera near 50 far 400, box ±60. Bias tuning: normalBias 0.6, bias -0.0003.

Tone mapping ACESFilmic, exposure ~0.75? With sun disc *3 etc. Let's set exposure 0.7.

Sky colors for golden hour: zenith rgb(0.22, 0.38, 0.62)? warm horizon (0.98, 0.78, 0.58)? Hmm horizon near sun warmer, opposite side cooler — add asymmetry: horizonColor mixed toward warm by sun-alignment. Simple: base horizon (0.86, 0.87, 0.90)? Let's craft: zenith #2e4a7a-ish (0.18,0.29,0.48 sRGB → shader in linear; colors in shader are treated linear then tone mapped). Use THREE.Color with convertSRGBToLinear? In ShaderMaterial, uniform Color values are passed as is; renderer outputColorSpace sRGB + tone mapping: shader should output linear. Let me define colors in linear directly (choose numbers by eye).

Sky:
zenith: vec3(0.10, 0.22, 0.45) (deep blue)
horizon: vec3(0.55, 0.62, 0.70)? warm-ish near sun. Plus sun glow term (pow(sd, 6)*0.35 + pow(sd, 40)*0.6) * vec3(1.0, 0.6, 0.3).
Fog/horizon blend color used for water fog and scene.fog: choose vec3(0.62, 0.66, 0.72)? scene.fog color should roughly match sky horizon: (0.60, 0.65, 0.72) — in sRGB for scene.fog Color? scene.fog color goes through material shaders, converted to linear? THREE.Color set from hex is sRGB → with renderer.outputColorSpace sRGB and color management enabled, three auto converts material/fog colors to linear (Color.setHex applies SRGBToLinear when ColorManagement is enabled — yes since r152 ColorManagement is on by default). For ShaderMaterial uniforms, no auto conversion — provide linear values manually. Fine.

Water colors (linear): deep vec3(0.02, 0.09, 0.14); shallow vec3(0.08, 0.35, 0.38); tropical teal. Foam vec3(0.9).

Now water surface at golden hour: strong Fresnel to bright horizon sky; specular sun glint path.

Now boat details: white sail catches light. OK.

Now code structure:

Imports:
import * as THREE from 'three';
(No addons — custom sky. This avoids dependency risk. The requirement allows gradient dome.)

Wait — "no external assets" fine. Also requirement mentions addons only if used. OK.

Renderer:
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(w,h); renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.72;
renderer.outputColorSpace = THREE.SRGBColorSpace; (default anyway)
document.body.appendChild(renderer.domElement);
Style: canvas display block; body margin 0 via CSS? "page has no other HTML" — set document.body.style.margin='0'; overflow hidden.

Scene: fog = new THREE.Fog(0x9aa8b8?, 120, 600). Let me compute matching fog color with sky horizon in linear ~ (0.60,0.65,0.72) linear → sRGB approx (0.80,0.83,0.87) → hex ~ #cdd4de? THREE.Color(0.60,0.65,0.72) via setRGB with ColorManagement: setRGB assumes linear-srgb working space by default? In r152+, Color.setRGB(r,g,b, colorSpace = ColorManagement.workingColorSpace) — so new THREE.Color().setRGB(0.60,0.65,0.72) sets linear working values directly (no conversion). Fog color is used linearly in shader, output converted — consistent. Good: fogColor linear (0.60,0.65,0.72)? Maybe warmer to match sun-side horizon: sky horizon has warm glow only near sun; average horizon color is cooler. Pick (0.58, 0.63, 0.70).

Camera: PerspectiveCamera(50, aspect, 0.1, 2000); position.set(35,12,35); lookAt(0,2,0).

Lights:
sunDir = new THREE.Vector3(-0.72, 0.19, -0.67).normalize(); — elevation asin(0.19)≈11°.
DirectionalLight color 0xffcf9f? intensity 3.2. position = sunDir*220. castShadow. shadow.mapSize 2048. camera left -60 right 60 top 60 bottom -60 near 60? distance 220, scene radius ~50: near 220-80=140? Let's set near 80, far 400. Hmm shadow camera is placed at light position looking at target (0,0,0): distance from light to origin = 220; scene extent along light direction ±~60 → near 160, far 300 safe. Let me use near 100 far 380.
shadow.bias = -0.0004; normalBias = 0.8? normalBias units are world: 0.5-1 good for large scene. Use bias -0.0002, normalBias 0.6.
target position (0,0,0), add target to scene.

Hemisphere: (skyColor 0x87a5c8? warm ground?) HemisphereLight(sky 0x7d9cc0, ground 0x3d4a3a?, intensity 0.55). Plus small AmbientLight? Hemisphere is enough; maybe add AmbientLight 0x223344 0.2? Let's add subtle AmbientLight(0x30405a, 0.35)? Hemisphere covers. Keep both small.

Also maybe a fill DirectionalLight from opposite (cool, no shadow) intensity 0.5 to lift backlit sides: DirectionalLight(0x6f87b8, 0.7) from (60, 40, 80)? Helps visibility of island front. Yes — "ambient or hemisphere fill" requirement — hemisphere satisfies; extra fill is bonus.

Sky dome:
geometry SphereGeometry(1200, 48, 24)? camera far 2000 OK. ShaderMaterial side BackSide, depthWrite false, fog false. Render first? Just a regular mesh with large radius; material.depthWrite=false and mesh.renderOrder = -1? Fine.

Sky fragment:
varying vec3 vDir (world position - camera? for dome centered at origin, direction ≈ normalize(worldPos), if camera near origin — camera at 51 from origin, dome 1200 — direction error small, ignore or use worldPos - cameraPosition for accuracy. Let's use normalize(vWorldPosition - cameraPosition).)

Shared GLSL string SKY_GLSL with uniforms uZenith, uHorizon, uSunDir, uSunTint functions skyBase(vec3 d) and sun terms.

Sun disc: float sd = dot(d, uSunDir); col += uSunTint * (pow(max(sd,0.),6.)*0.25 + pow(max(sd,0.),48.)*0.5); disc: col += vec3(1.0,0.95,0.85) * smoothstep(0.99990, 0.99997, sd) * 6.0;

Tone mapping applied to sky dome? ShaderMaterial: tone mapping applied only if material.toneMapped is true — ShaderMaterial ignores tonemapping unless we include the fragment chunk; output is raw → dome's color is not tone mapped, while scene is → inconsistency (sky too bright/saturated relative). Hmm. renderer.toneMapping applies only to built-in materials with toneMapped true; ShaderMaterial needs to include the tonemapping_fragment chunk. Can add #include <tonemapping_fragment> and #include <colorspace_fragment> in ShaderMaterial's fragment — works in three (chunks resolve in ShaderMaterial too; they reference gl_FragColor). In r154+, the colorspace chunk is named colorspace_fragment. And water shader: also want tonemapping+sRGB conversion for consistency. Add both includes to both custom shaders. These chunks use `gl_FragColor`. Still valid in newer three (WebGLRenderer still supports gl_FragColor in ShaderMaterial unless using glsl3). OK.

So in sky and water fragment: at end:
gl_FragColor = vec4(col, 1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>

tonemapping_fragment: applies toneMapping function if defined — in ShaderMaterial, does the `toneMapping` function get defined? The chunk tonemapping_fragment is `gl_FragColor.rgb = toneMapping(gl_FragColor.rgb);` and the toneMapping() function is defined by the renderer's program based on renderer.toneMapping, and... it's included via tonemapping_pars_fragment, which is automatically prepended? I believe WebGLProgram prepends tonemapping pars + functions for all materials including ShaderMaterial when toneMapping is set and material.toneMapped — I believe WebGLProgram adds "#define TONE_MAPPING" and ShaderChunk.tonemapping_pars_fragment for all materials? Let me recall WebGLProgram.js: prefixFragment includes toneMapping definitions when parameters.toneMapping !== NoToneMapping, for all materials? It includes:

parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
parameters.toneMapping !== NoToneMapping ? getToneMappingFunction('toneMapping', parameters.toneMapping) : '',

And parameters.toneMapping = material.toneMapped ? renderer.toneMapping : NoToneMapping — applies to all materials (including ShaderMaterial). Same for colorspace: encodings pars + getTexelEncodingFunction... in newer versions `colorspace_pars_fragment` + function 'linearToOutputTexel'. So if I include the two chunks at the end of my shader, it works — standard practice.

Water material: ShaderMaterial with uniforms; fog:false (manual fog). transparent: false.

Ocean geometry: PlaneGeometry(480, 480, 255, 255).rotateX(-π/2). 256x256 segments requirement "≤256": 255 OK, but let's use 254? spacing 480/254=1.89. Actually let's use exactly 256 segments → 257² vertices = 66k, fine. spacing 1.875.

Ocean mesh position y=0. Frustum culled? Bounding sphere from flat geometry radius ~340; displacement small. Fine.

uTime updated each frame; waveTime accumulates with delta (maybe *1.0). time() returns waveTime.

__ocean.heightAt(x,z,t): sum A sin(k*(Dx x + Dz z) - w t). Note: boat uses heightAt(boatX, boatZ, time()).

Boat update:
Drift: base (12, 14); pos.x = 12 + sin(t*0.05)*1.2; pos.z = 14 + cos(t*0.043)*1.2? within 25 of origin: |(13.2, 15.2)| = 20.2 OK.
Heading yaw: fixed, e.g., -0.9? Boat near island shore; face tangential. Boat at (12,14): angle from origin atan2(14,12) ≈ 0.86 rad. Tangent heading = 0.86 + π/2 ≈ 2.43 rad. yaw = 2.43? Set heading = 2.35.

Sampling: forward = (sin? ) — model bow is local +Z; after yaw, world forward = (sin yaw, 0, cos yaw)? With rotation.y = yaw, local +Z (0,0,1) → (sin yaw, 0, cos yaw). Yes.
right = local +X → (cos yaw, 0, -sin yaw).

hF = heightAt(px + fwd.x*1.8, pz + fwd.z*1.8, t); hB at -1.8; hR at px+right.x*0.9 etc.
pitchTarget = atan2(hF - hB, 3.6); rollTarget = atan2(hR - hL, 1.8)?? verify signs: positive rotation.x raises bow (+Z goes up: local +Z→(0,sinθ,cosθ) yes bow rises). We want bow higher when hF>hB: pitch = atan2(hF-hB, 3.6). ✓.
Roll: positive rotation.z raises local +X (right? +X is left side per earlier). With yaw fixed and order YXZ, roll applied first about local Z: raises local +X side. Local +X world = (cos yaw, 0, -sin yaw) = call it left side L. If hL > hR we want left side up: rotation.z = +atan2(hL - hR, beam)? positive rotation.z raises +X (left). So roll = atan2(hL - hR, 1.8), where hL is sample in direction (cos yaw, -sin yaw). Define L = (cos yaw, 0, -sin yaw); roll = atan2(hL - hR, 1.8) where hR sampled in -L direction. ✓.

Smoothing: boat.rotation.x += (pitch - x) * k etc, k = 1 - exp(-4*dt).
y = heightAt(center) + 0.32 (offset). Slight extra bobbing too? Fine.

Boat construction (bow +Z, length ~4):

Materials:
- hullMat: MeshStandardMaterial color 0x8a2f23? rich red-brown, roughness 0.6. Or tropical: white hull with wood trim. Let's do deep red hull (0x9c2b1d), roughness 0.55, metalness 0.
- deckMat: wood 0xb98a5a roughness 0.8.
- cabinMat: white 0xf2ede2.
- mastMat: wood darker 0x8a6a48.
- sailMat: MeshStandardMaterial 0xf5f1e6, side DoubleSide, roughness 0.9. Slight emissive? No.

Meshes:
1. hull: CylinderGeometry(0.72, 0.6, 3.6, 20, 1)? radiusTop... cylinder along Y; we want along Z: geo.rotateX(Math.PI/2) → axis along Z; radiusTop is now at -Z? Rotate +90 about X: +Y → +Z? Rx(π/2): (0,1,0)→(0,0,1)? Rx: y' = y cos - z sin; z' = y sin + z cos. Point (0,1,0) → (0, 0, 1). Yes top (+Y) → +Z (bow). So radiusTop is bow radius. Taper: radiusTop 0.45 (narrow bow), radiusBottom 0.72 (wide stern)? And scale y (vertical) 0.62 → mesh.scale.set(1, 0.62, 1)? Scaling mesh y scales world y — hull half-height 0.72*0.62=0.45. Position hull center at y=0.30 → bottom at -0.15 (below waterline OK, water covers), top at 0.75.

Hmm rounded cylinder hull looks like a pill; add deck cap: CylinderGeometry(0.68, 0.68, 3.3, 20) scaled y 0.18, y 0.62, wood color — reads as deck. Plus a bow cone for pointy bow: ConeGeometry(0.55, 1.0, 16) rotated to point +Z, z 2.0? Hull length 3.6 → z ±1.8; bow cone at z 1.8..2.8 total length 4.8 — requirement "approximately 4 units long" — make hull 3.2 (z ±1.6), cone length 0.9 → total 4.0.

Bow cone radius should match hull cross-section at bow: hull radiusTop 0.45, vertical scale 0.62 → cross-section ellipse 0.45 wide, 0.28 tall. Cone radius 0.45, scale y 0.62, rotateX(π/2) to point +Z, place at z = 1.6+0.45=2.05, y = 0.30. Total length: stern -1.6 to bow 2.5 → 4.1 ≈ 4 ✓.

2. Deck: as above, or BoxGeometry(1.1, 0.1, 2.6) at y 0.68? Rounded deck from cylinder better. Use CylinderGeometry(0.6, 0.6, 2.9, 20).rotateX(π/2), scale (1, 0.5, 1)? Deck slab: make a thin slab: radius 0.62, height 0.16. Position y 0.60.

3. Cabin: BoxGeometry(0.75, 0.5, 1.0) at (0, 0.92, -0.55), white. Plus a small roof? Enough.

4. Mast: CylinderGeometry(0.035, 0.055, 3.6, 10), position (0, 0.6+1.8=2.4, 0.55).

5. Boom: CylinderGeometry(0.03,0.03,1.9,8).rotateX(π/2)? Boom horizontal along Z at mast base rear: (0, 1.15, -0.45), length 1.9 along Z, rotate X 90.

6. Mainsail: curved triangle. Build with PlaneGeometry(1.7, 2.9, 10, 10), then modify: original plane is XY plane (x∈[-0.85,0.85], y∈[-1.45,1.45]). Want sail in ZY? sail plane contains mast (vertical) and boom (along Z): sail spreads along Z (from mast z 0.55 rearward to z -1.35) and along Y. Take plane, rotate Y 90° to put it in ZY plane: after rotateY(π/2), x→ -z? Points (x,y,0) → (0*? ) Ry(π/2): x' = x cos + z sin = z*1? Ry: x' = x cosθ + z sinθ; z' = -x sinθ + z cosθ. θ=π/2: x' = z = 0; z' = -x. So plane is now in ZY plane, with x mapping to -z. Then shape: taper: sail is triangular — narrow at top (near masthead), wide at bottom (along boom): scale x by factor depending on y: f = 0.25 + 0.75*(1 - (y+1.45)/2.9)? so at bottom (y=-1.45) f=1, at top f=0.25. Then curve (billow): z += bulge * sin(π * u) * sin(π * v)? bulge 0.22 toward -x (leeward). After rotation, billow in x direction: x += bulge... let me just do in code: after rotateY, iterate positions:
 for each vertex: y ∈ [-1.45,1.45]; w = (y + 1.45)/2.9 (0 bottom, 1 top); zc = -x (since z' = -x, so sail extends along z). Taper: newX = x * (0.3 + 0.7*(1-w))? and billow: newX -= bulge * sin(π*(1-w)?) hmm.

Honestly simpler: skip the plane trick, manually build sail geometry: BufferGeometry with explicit triangles via subdivision? Compact approach: use PlaneGeometry(1, 1, 8, 8) and map vertices: for grid (u,v) u∈[0,1] (along boom, from mast aft), v∈[0,1] (up mast):
 chord = 1.7 * (1 - 0.82*v)  (luff along mast full height? actually mast height 3.6; sail covers ~2.6 of it)
 x = 0? sail plane is ZY: position z = mastZ - u*chord, y = baseY + v*sailH (sailH=2.7), x = billow: 0.28 * sin(π*u*0.9)? billow max mid-chord: x = bulge * sin(π*u) * (1 - 0.3*v)? wind from... whatever, pick sign to look good. Then set positions on PlaneGeometry-derived BufferGeometry: create PlaneGeometry(1,1,8,8), read uv from geometry.attributes.uv, compute new positions. uv available.

Set positions: for i: u = uv.x, v = uv.y; pos.setXYZ(i, bulge*sin(pi*u)*(0.4+0.6*(1-v)), 0.75 + v*2.75, 0.45 - u*1.75*(1-0.8*v)); wait chord shrinks with v (height): at v=1 (top) chord small → sail is triangular. z = 0.45 - u * chord(v), chord = 1.8*(1-0.85*v). At v=1: chord 0.27. y from 0.75 (boom) to 3.5 (near mast top 2.4+1.8=4.2? mast top y = 2.4+1.8=4.2; sail top 3.5 OK). computeVertexNormals. Material DoubleSide.

7. Jib: smaller triangle at front: similar map: z from 0.4 forward? Jib between mast and bow: vertices near bow (0, 0.8, 1.9), top near mast top (0, 3.3, 0.6): map: z = 1.9 - u*1.3*(1-0.8v)? Let's do: z = 1.95 - u*(1.35)*(1 - 0.75*v), y = 0.7 + v*2.6, x = -0.12*sin(pi*u)*(0.5+0.5*(1-v)) (billow forward). Similar approach.

8. Flag at masthead? small plane — skip.

9. Small point light on boat? No.

All meshes castShadow = true (traverse the group). receiveShadow maybe on deck.

Boat group added to scene; expose __boat.

Also anchor/rope? Skip.

Island:

Compute islandHeight(x,z) as designed. Build PlaneGeometry(72, 72, 128, 128)? 72 wide covers r 50 corners; segments 128 → spacing 0.5625. Vertex count 16k, fine. Actually requirement island 30-50 across: our island is land from r<~23 → ~46 across ✓ (plus underwater slope beyond). Peak 9-10 ✓.

For each vertex (x, z plane rotated): y = islandHeight. Then computeVertexNormals. Vertex colors:

For each vertex: y, slope from normal after normal compute (compute normals first, then colors).
 sandTop = 1.1, grassBottom...
 base: sandCol (0.76, 0.70, 0.52) linear-ish; grassCol (0.13, 0.34, 0.12) varied with noise ±; rockCol (0.35, 0.32, 0.30).
 wSand = 1 - smoothstep(0.8, 1.8, y) (sand below 1.8, fully below 0.8); also underwater y<0 slightly darker sand.
 wGrass = smoothstep(1.6, 3.2, y) * (1 - smoothstep(6.5, 8.5, y + slopeFactor?)) — blend to rock on steep slopes: rockW = max(smoothstep(0.72, 0.55, normal.y)? steep = 1 - smoothstep(0.55, 0.75, n.y); rockW = max(steep, smoothstep(7.5, 9.5, y)).
 col = mix(sand, grass, wGrass); col = mix(col, rock, rockW*0.85). Add noise mottle: col *= 0.9+0.2*noise.
Underwater (y<0): color to wet sand / dark: mix toward (0.45,0.42,0.35) *? Underwater part mostly hidden; make wet sand darker.

Set geometry attribute 'color', material MeshStandardMaterial({ vertexColors: true, roughness: 0.95 }). receiveShadow = true; castShadow = true.

Add slight roughness variation? Skip.

Bake island texture: 128x128 Float32 RGBA covering [-36,36]: value = islandHeight.

Palms:

Positions: choose 7 palms: angles distributed, radii 8..15 where islandHeight > 1.4. Compute candidate: for i in 0..6: ang = i*0.9 + 0.4; r = 8 + (i%3)*3 + hash? deterministic loop: try until height>1.5: sample islandHeight(x,z); if < 1.6, adjust r. Pre-compute an array of fixed (x,z) found in code loop.

Simpler: hardcode relative angles/radii and compute y = islandHeight(x,z); if y < 1.3 place at scaled-down radius toward origin (recompute). Implement a small search: r from desired downward until h>1.3.

Trunk: curve: CatmullRomCurve3 points: base (x, y-0.3, z), then lean: dirLean = normalize(cos(la), 0, sin(la)); points at heights 0..H, offset by lean * (h/H)² * leanAmount (H≈4.5, leanAmount 0.8-1.5). TubeGeometry(curve, 10, radius?) — build tube radius 0.16 and taper ring by ring manually as designed:

const tubularSegs = 12, radialSegs = 7? TubeGeometry(curve, tubularSegs, 0.17, 7, false). Position count = (tubularSegs+1)*(radialSegs+1). Ring i center = curve.getPointAt(i/tubularSegs) — use getPoint (not getPointAt to avoid arc-length recompute? getPoint is fine). taper = 1 - 0.5*(i/tubularSegs) + small bump? Also add ring bump: r *= 1 + 0.08*sin(i*2.1)? gives palm ring texture. For each vertex j in ring: v = center + (v - center)*taper*bump. Then computeVertexNormals. Merge all trunks into single geometry? 7 separate meshes each with own material OK (draw calls fine) — or merge with BufferGeometryUtils addon (avoid addon). Use 7 trunk meshes with shared material. OK.

Crown leaves: leavesPerPalm = 8 → 56 instances ✓ (≥30, ≥5 palms ✓).

Leaf geometry: PlaneGeometry(0.5, 2.6, 1, 10)? width 0.5... palm leaves longer: length 2.6, width 0.55, segments (2, 10) for folding? Let me build: PlaneGeometry(0.55, 2.6, 2, 10); translate(0, 1.3, 0) so base at origin, along +Y. Then bend: for each vertex: t = y/2.6; z += -1.1*t*t (droop 1.1 forward? choose +z or -z, whatever) plus fold: x' = x * (1 - 0.75*t) (taper); z += 0.18 * (1 - Math.abs(x)/0.275)? midrib ridge: add +0.12*(1-|x|/halfW) so cross-section is ridge. computeVertexNormals. Material DoubleSide.

Instance placement: for each palm top point P (curve end), for each leaf k: yaw = k/8*2π + palmRot; pitch from vertical: leaves start going up-out: base elevation ~55°..20° varies: use matrix: M = T(P) * R_y(yaw) * R_x(π/2 - elev)? Let me define leaf local +Y as leaf direction. We want direction d = (sin? ) direction: outward horizontal h = (cos yaw, 0, sin yaw), elevation e (angle above horizontal, ~10°..50° drooping): d = (cos yaw * cos e, sin e, sin yaw * cos e). Rotation from +Y to d: use quaternion setFromUnitVectors(up, d). Then compose matrix: position P, quaternion q, scale s (0.8-1.2). But sway animation: rotate leaf about base by small oscillating angle: qSway = quaternion about axis = horizontal perpendicular to h: axis a = (-sin yaw, 0, cos yaw) rotating by swayAngle = sin(t*speed + phase)*0.06 + gust. q_total = qSway * q. Compose matrix each frame for 56 leaves — cheap.

Leaf instance colors: green variation via setColorAt.

Store leafRecords: { pos: Vector3, yaw, elev, scale, phase, swaySpeed }.

Per frame:
for each i: sway = sin(t*speed + phase) * 0.05 + sin(t*2.3+phase*1.7)*0.02;
 dir computed from (yaw, elev + sway*0.6?) — simpler: rotate about horizontal axis a by sway: qTmp.setFromAxisAngle(a, sway); q2 = qTmp.multiply(q) — order: apply sway in world-ish axis: qFinal = qSway * qBase. Use two quaternions and multiplyQuaternions.
 dummy? use Matrix4.compose(pos, qFinal, scaleVec). setMatrixAt(i, m). instanceMatrix.needsUpdate = true.

Also instanceColor needsUpdate only once at setup.

Shadows: leaves castShadow = true (InstancedMesh shadows OK). Trunks cast too.

Rocks: 8 DodecahedronGeometry(rand) meshes scattered near beach, gray, random scale/rotation. castShadow.

Grass tufts? skip.

Sea floor? Not visible (opaque water). Skip.

Birds? skip.

Performance: fine.

__ready: set after first render frame — in animation loop, if (!ready) { ready = true; (window as any).__ready = true; }. Set after first renderer render completes. Use clock.getDelta / getElapsedTime. waveTime += dt (maybe waveTime = elapsed * 1.0). Use waveTime for uTime and heightAt — but note __ocean.time() must equal shader time: store waveTime variable, uTime.value = waveTime.

Resize: camera.aspect, updateProjectionMatrix, renderer.setSize.

Strict TS pitfalls:
- (window as any) cast.
- No unused vars.
- Types for geometry attribute access: position attribute is THREE.BufferAttribute | THREE.InterleavedBufferAttribute | GLBufferAttribute? geometry.getAttribute returns BufferAttribute | InterleavedBufferAttribute | GLBufferAttribute. Need to cast: const pos = geo.getAttribute('position') as THREE.BufferAttribute.
- setAnimationLoop((time?) => ...) is fine.
- DataTexture constructor typing: new THREE.DataTexture(data, w, h, format, type) — data type is Float32Array etc, generic: DataTexture<TOption>? In recent @types/three: DataTexture(data: BufferSource | null, width, height, format, type, ...). Float32Array is BufferSource ✓.

- THREE.Fog constructor OK.

- InstancedMesh: new THREE.InstancedMesh(geo, mat, count). setColorAt needs material with vertexColors? no — instanceColor works automatically in standard material when set.

Wait: for setColorAt, we need to call before first render, instanceColor is created. Fine.

Now water fragment shader details — write:

uniforms:
uTime: float (shared value object with JS waveTime? just update each frame)
uSunDir: Vector3 (linear direction to sun, normalized)
uSunColor: Color linear warm (1.0, 0.72, 0.45) * intensity?
uDeep: Color(0.012, 0.07, 0.11)
uShallow: Color(0.05, 0.30, 0.32)
uFoamColor: Color(0.92, 0.94, 0.96)
uZenith: Color(0.10, 0.22, 0.45)? brighter for golden hour (0.12,0.24,0.46)
uHorizon: Color(0.55, 0.60, 0.68)? warmer (0.62,0.60,0.58)? Let me tune: horizon slightly warm gray-blue: (0.58, 0.62, 0.68).
uIsland: sampler2D
uIslandHalf: 36.0
uTexSize: 128.0
uFogColor: Color(0.58,0.63,0.70) (match scene.fog)
uFogNear 70, uFogFar 240.

Vertex shader (generated with wave constants):

uniform float uTime;
varying vec3 vWorld;
varying vec3 vNrm;
varying float vH; // normalized -1..1

void main() {
  vec2 p = position.xz;
  vec3 disp = vec3(0.0);
  vec3 T = vec3(1.0, 0.0, 0.0);
  vec3 B = vec3(0.0, 0.0, 1.0);
  // wave 1
  {
    const vec2 D = vec2(dx, dz);
    const float k = ..., A = ..., w = ..., QA = ...;
    float th = k * dot(D, p) - w * uTime;
    float c = cos(th), s = sin(th);
    disp.x += QA * D.x * c;
    disp.z += QA * D.z * c;
    disp.y += A * s;
    float qAk = QA * k;
    T.x += -qAk * D.x * D.x * s;
    T.y += A * k * D.x * c;
    T.z += -qAk * D.x * D.z * s;
    B.x += -qAk * D.x * D.z * s;
    B.y += A * k * D.z * c;
    B.z += -qAk * D.z * D.z * s;
  }
  ... repeat
  vec3 displaced = position + disp;
  vWorld = (modelMatrix * vec4(displaced, 1.0)).xyz;
  vNrm = normalize(cross(B, T));
  vH = disp.y / 0.91; // sum amp
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
}

Hmm `const vec2 D = vec2(...)` with literal numbers OK. But `dot(D, p)` with p varying — fine. Note: const inside block is OK.

Careful with signs in B.x etc: B.x = -Σ qAk D.x D.z s (same as T.z) ✓.

JS heightAt: sum A * sin(k*(D.x*x + D.z*z) - w*t). ✓ matches disp.y.

Fragment:

precision handled.
varying...
uniforms...

float islandH(vec2 wxz) { manual bilinear }

vec3 skyColor(vec3 d) {
  float h = clamp(d.y, 0.0, 1.0);
  vec3 col = mix(uHorizon, uZenith, pow(h, 0.55));
  float sd = max(dot(d, uSunDir), 0.0);
  col += uSunTint * (pow(sd, 6.0) * 0.18 + pow(sd, 48.0) * 0.35);
  return col;
}

Wait, need uSunTint uniform, or reuse uSunColor. Use uSunColor.

main:
 vec3 N = normalize(vNrm);
 vec3 V = normalize(cameraPosition - vWorld);
 float fres = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
 vec3 R = reflect(-V, N);
 R.y = abs(R.y)? ensure reflection dir points up: R.y = max(R.y, 0.02)? if R.y negative (looking down at steep wave face), reflect below horizon — clamp: vec3 Rd = vec3(R.x, max(R.y, 0.015), R.z); normalize.
 vec3 refl = skyColor(normalize(Rd));
 // body
 float ih = islandH(vWorld.xz);
 float depth = max(-ih, 0.0)? for land ih>0 → depth 0. shallowW = 1.0 - smoothstep(0.0, 3.5, -ih + ? ) hmm: want shallow color where ih close to 0 from below: sw = 1.0 - smoothstep(0.4, 4.5, -ih); (−ih negative over land → sw=1 there but water above land anyway).
 vec3 body = mix(uDeep, uShallow, sw);
 // add subsurface-ish on wave faces: sss = pow(max(dot(V, -?)...) skip or cheap: float sss = smoothstep(0.3, 1.0, vH) * 0.15; body += uShallow * sss *? optional; include subtly.
 // sun specular (Blinn)
 vec3 Hv = normalize(V + uSunDir);
 float spec = pow(max(dot(N, Hv), 0.0), 350.0) * 4.0 + pow(max(dot(N, Hv), 0.0), 60.0) * 0.35;
 vec3 col = mix(body, refl, fres);
 col += uSunColor * spec * (0.35 + 0.65 * fres);? spec scaled by sun color.
 // foam
 float crest = smoothstep(0.55, 0.95, vH);
 float shore = ...;
 float foamPat = 0.55 + 0.45 * sin(vWorld.x * 1.7 + vWorld.z * 2.3 + uTime * 2.0) * sin(vWorld.z * 1.3 - uTime * 1.4);
 float shoreFoam = (1.0 - smoothstep(0.1, 1.2, abs(ih - 0.18 - 0.22 * sin(uTime * 1.5 + ih * 6.0 + vWorld.x*0.7 + vWorld.z*0.5)))); hmm complex. Simpler: edge oscillates: e = ih - (0.25 + 0.35*sin(uTime*1.6 + sin(vWorld.x*0.35+vWorld.z*0.5)*1.5)); shoreFoam = exp(-e*e*8.0)? gives band where ih≈0.25±0.35. Plus secondary inner foam: smoothstep(0.0,0.3,?)...
 Let me define:
 float wob = sin(uTime * 1.7 + vWorld.x * 0.8 + vWorld.z * 0.6) * 0.25 + sin(uTime*0.9 - vWorld.z*1.1)*0.15;
 float e = (ih - 0.35 - wob);
 float shoreFoam = exp(-e * e * 14.0);
 also wet band: darker shallows handled by color.
 float foam = clamp(shoreFoam * (0.5 + 0.5*foamPat) * 1.2 + crest * crest * 0.35 * foamPat? ...
 col = mix(col, uFoamColor, clamp(foam, 0.0, 1.0));
 // fog
 float dist = length(cameraPosition - vWorld);
 float fogF = smoothstep(uFogNear, uFogFar, dist);
 col = mix(col, uFogColor, fogF);
 gl_FragColor = vec4(col, 1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>

Note: crest vH max ~1.0 sum; single wave crest higher (interference): vH can exceed 1; smoothstep handles.

foamPat uses product of sins → [0..1]*? 0.55+0.45*sin*sin ∈ [0.1, 1.0] ✓.

Sun glint spec on water: N from waves has slopes; good.

Also add subtle normal-detail sparkle? Skip.

Sky dome shader: same skyColor function + disc. Also below horizon (dome lower part is below water plane, rarely seen beyond water edge? camera is above water; dome below horizon visible only beyond water edge in fog area — fogged to same color. Fine, keep gradient continuing down: for d.y<0: col = mix(horizon, fog-ish darker, ...). Simple: h = clamp(d.y, -1, 1); above uses pow(h,0.55); below: mix(horizon, horizon*0.9, clamp(-h*4,0,1)).

Sun disc: sd = dot(d, uSunDir); col += uSunColor * smoothstep(0.99992, 0.99996, sd) * 8.0; plus glow terms in skyColor.

Now Sky dome and water share skyColor code: define const SKY_CHUNK string, use for both.

Sun color (linear): (1.0, 0.65, 0.38)? For golden hour. DirectionalLight color 0xffc080? use Color(1.0, 0.72, 0.45), intensity 3.0.

Hemisphere: sky 0x8fa8c8? intensity 0.5; ground 0x53503e.

Fill directional: color 0x7d92b8 intensity 0.55, position (80, 60, 90)? from opposite side of sun (sun at (-x,-z)): fill from (+x, +z, higher). no shadow.

Exposure 0.75.

Water size: 480; camera far 2000; dome radius 1500? within far 2000 ✓. Fog far for scene.fog: island max distance ~80 → minimal fog; sky dome not affected by fog (fog:false, ShaderMaterial default). scene.fog affects standard materials: island, boat, palms, rocks. Distances from camera: island far side r=23 opposite: point (-16,-16): distance from (35,12,35) ≈ sqrt(51²+51²+12²)≈73. Fog near 120 → no effect on land. Fine: fog mainly for consistency. Water uses manual fog.

Hmm wait — requirement: "scene.fog that blends distant sea with horizon". Distant sea is custom-fogged in shader; scene.fog is set. Tester might check scene.fog != null. ✓.

Now boat shadow on water: water is ShaderMaterial — doesn't receive shadows (no shadowmap chunk). Boat shadow on water won't show. Acceptable? Requirement: boat meshes cast shadows; island receives. Water doesn't need to receive. OK.

But island receives boat shadow? Boat is far from island. OK.

Palm shadows on island sand ✓.

Also add subtle ambient occlusion? Skip.

Additional visual polish:
- A few distant cloud sprites? Procedural clouds via noise in sky shader: add fbm-based clouds in sky dome — big quality boost. Implement value noise 2D in GLSL with fract(sin(dot))-hash (only for sky visuals, no correctness constraint). Clouds: project direction onto plane at height: d.xz / (d.y + 0.08) * scale + wind*time; fbm 4 octaves; cloud = smoothstep(0.45, 0.75, n) * horizonFade; color mix white-warm, shading toward sun. Keep subtle. Only add if d.y > 0.02. This adds realism. Also faint clouds reflected in water? Skip.

Let me write GLSL noise:

float hash21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p){ vec2 i = floor(p); vec2 f = fract(p); f = f*f*(3.-2.*f);
 float a = hash21(i), b = hash21(i+vec2(1,0)), c = hash21(i+vec2(0,1)), d = hash21(i+vec2(1,1));
 return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }
float fbm(vec2 p){ float v=0., a=0.5; for(int i=0;i<4;i++){ v += a*vnoise(p); p = p*2.13 + 17.0; a *= 0.5; } return v; }

Clouds in skyColor? Only for dome, not water reflection (to keep reflection cheap and stable). Put clouds only in dome fragment.

Cloud code:
vec3 d normalized; if (d.y > 0.015) {
 vec2 cp = d.xz / (d.y + 0.12) * 0.9 + vec2(uTime * 0.008, uTime*0.003) * 40.0? wind drift: + uTime * vec2(0.01, 0.004) * 60.
 hmm scale: d.xz/(d.y+0.12) range big near horizon; multiply by 0.15 for cloud size: cp = d.xz/(d.y+0.12) * 0.22 + uTime*vec2(0.006,0.0025)*? choose cp = d.xz / (d.y + 0.15); then n = fbm(cp * 0.35 + wind). Tune: cloud cell size: fbm frequency 0.35 → features ~3 units in cp space; cp near horizon huge → high freq aliasing near horizon: fade clouds near horizon: cf = smoothstep(0.02, 0.12, d.y).
 float n = fbm(cp);
 float cov = smoothstep(0.52, 0.78, n) * cf;
 vec3 cloudCol = mix(vec3(1.05,0.98,0.92), vec3(0.9,0.9,0.95)? shading: mix by n... keep: cloudCol = vec3(1.0, 0.97, 0.93) * (0.8 + 0.4*pow(sd? sun proximity...))
 col = mix(col, cloudCol, cov * 0.75);
}

Fine — subtle.

Also stars? no (daytime).

Water reflection of clouds — skip.

Now let's assemble the code. Also handle WebGL context: standard.

Type strictness: write carefully.

Also "Expose __scene, __camera, __renderer", "after first frame __ready = true".

Also expose __ocean.heightAt & time, __boat, __leaves, __island, __sun.

Island group vs mesh: expose island mesh as __island (Mesh is fine).

Let me now write island height noise in JS:

function hash2(ix: number, iz: number): number {
  let n = Math.imul(ix, 374761393) + Math.imul(iz, 668265263);
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  n ^= n >>> 16;
  return (n >>> 0) / 4294967296;
}
function vnoise2(x: number, z: number): number {
  const ix = Math.floor(x), iz = Math.floor(z);
  const fx = x - ix, fz = z - iz;
  const ux = fx*fx*(3-2*fx), uz = fz*fz*(3-2*fz);
  const a = hash2(ix, iz), b = hash2(ix+1, iz), c = hash2(ix, iz+1), d = hash2(ix+1, iz+1);
  return a + (b-a)*ux + (c-a)*uz + (a - b - c + d)*ux*uz;
}
function fbm2(x: number, z: number): number {
  let v = 0, amp = 0.5, fx = x, fz = z;
  for (let i = 0; i < 4; i++) { v += amp * vnoise2(fx, fz); fx = fx*2.13 + 19.7; fz = fz*2.13 + 7.3; amp *= 0.5; }
  return v; // ~[0, 0.9375]
}

smoothstep helper:
function sstep(a: number, b: number, x: number): number { const t = Math.min(1, Math.max(0, (x-a)/(b-a))); return t*t*(3-2*t); }

islandHeight:
function islandHeight(x: number, z: number): number {
  const r = Math.sqrt(x*x + z*z);
  const u = Math.min(1, (r/23));  // hmm using (r/23)²
  let land = 9.2 * Math.pow(Math.max(0, 1 - u*u), 1.35);
  const sea = -4.5 * sstep(19, 40, r);
  const n = (fbm2(x*0.085 + 13.7, z*0.085 + 5.1) - 0.47) * 2.6 * sstep(-2.0, 1.0, land + sea + 2.0);
  ...

Wait design: noise should shape land and shoreline. Let me do:
 const lm = sstep(-1.5, 1.5, land); // 1 deep inland, 0 at/after shoreline
 const n = (fbm2(x*0.09 + 13.7, z*0.09 + 5.1) - 0.5) * 3.0 * (lm*0.8 + 0.35*sstep(-3.5,0.5,land+sea)); hmm getting complex.

Simpler: h = land + sea + (fbm-0.5)*2.4 * (0.25 + 0.75*smoothstep(-3, 2, land + sea + 3))? Just: noiseAmp = 2.4 * sstep(-6, 0.5, land + sea)? at land+sea < -6 (deep sea) amp→0? smoothstep(-6,0.5,-4.5): t=( -4.5+6)/6.5=0.23 → smooth ≈0.13 amp 0.3; at shoreline land+sea=0: t=0.92→0.98 amp 2.35; at peak: 1. OK:

 const nAmp = 2.4 * sstep(-6.0, 0.5, land + sea);
 return land + sea + (fbm2(...) - 0.5) * 2.0 * nAmp;

fbm range [0,0.94], minus 0.5 → [-0.5,0.44]; *2 → [-1,0.88]; *nAmp. Peak ~9.2+0.88 ≈ 10.1 ✓ (5-15). Shoreline position: land decreases from 9.2 at r=0 to 0 at r=23; with noise ±~1, shoreline (h=0) wiggles roughly r 21–25. Island across ~42-50 ✓.

Underwater slope: at r=26: land 0, sea -4.5*sstep(19,40,26)= -4.5*sstep → t=(7/21)=0.333→ smooth 0.259 → -1.17; noise amp sstep(-6,0.5,-1.17): t=0.743→0.865→amp ~1.7*... h≈-1.17±0.9 → sometimes >0! random islets poking out of water — actually charming (small rocks?), but palm placement etc unaffected. Fine, occasional small sandbars — but they appear as bumps above water surface, might look random. Acceptable / natural.

At r=36 (texture edge): sea=-4.5*sstep(19,40,36)= t=0.81→0.94→-4.23; small noise. OK.

Water depth for shallow color: depth = -ih.

Beach: where ih crosses 0, slope ~0.5/unit → beach width for sand band 0..1.5 height is ~3 units. OK.

Peak coloring: rocky at top where steep or h>7.5.

Now palm placement: find spots: for k=0..6: ang = k * 2.39996 (golden angle) + 0.7; try radii [14, 12.5, 16, 11, 17, 13, 15]: r where islandHeight > 1.5. compute: at r=14: u=0.609, u²=0.371, land = 9.2*0.629^1.35 = 9.2*0.531=4.88; sea = -4.5*sstep(19,40,14)=0; noise ±0.9 → h ~4-5.8 ✓ >1.5. So r 8..15 all land. Choose radii [13.5, 10.5, 15.5, 9, 12, 16, 11] and angles spread. Ensure y ≥ 1.5, else reduce r? compute and assert with fallback search. Implement fallback loop: for (let rr = r; rr > 4; rr -= 0.5) if (islandHeight(x,z) > 1.4) accept.

Trunk curve: base at (x, y - 0.25, z). Height H = 3.8 + hash*1.6. Lean direction random angle; lean amount 0.9 + rnd*0.8. Points: for i=0..4: tt = i/4; offset = leanDir * (lean * tt*tt); y = base.y + H*tt. CatmullRomCurve3(points). Tube radius 0.17, taper to 0.55 at top plus ring bumps.

Crown center = curve end point + slight down? Top P = last point.

Leaves: perPalm = 8; for each: yaw = k*(2π/8) + rnd*0.5; elev = 0.15 + rnd*0.75 rad? elevation from horizontal: young leaves upright, older droop: elev ∈ [0.05, 0.9]? direction d = (cos yaw*cos e, sin e, sin yaw*cos e). Droop handled by geometry bend. scale = 0.85 + rnd*0.5.

Store leaf records; update matrices each frame.

Leaf geometry droop: tip curves down: after translate, for each vertex t=y/L: z += 1.0*t*t*L*0.45? Let me parameterize: bend = 0.42*L * t*t along +z? Then leaf local axis: base tangent +Y, tip tangent tilts toward +Z (drooping). When we orient +Y to direction d with elevation e, droop bends further downward ✓.

Also width taper: x *= 1 - 0.7*t. Midrib: z += 0.10*(1 - min(1,abs(x)/hw)) *? after taper x is scaled; compute fold before taper: fold = 0.12*(1-|x|/hw).

PlaneGeometry(0.55, 2.5, 2, 10): width segments 2 for fold (vertices at x=-w/2,0,+w/2). ✓

Leaves castShadow ✓ (instanced shadow OK with standard material).

Also trunk tops? small coconuts: skip? add 3 small spheres per palm — more meshes; skip for simplicity. Actually coconuts cheap: InstancedMesh spheres? skip.

Rocks: 9 rocks: positions around beach at radius 18-24 random angles, y = islandHeight(x,z) - 0.2, scale 0.4-1.4, DodecahedronGeometry(1, 0), gray-brown material, random rotation. castShadow, receiveShadow.

Now sun shadow camera coverage: island r 26 + palms + rocks 24 + boat 21: box ±55 covers. Set left=-55 etc.

Light position: sunDir * 250 = (-172, 46, -160)? sunDir (-0.716, 0.186, -0.674) normalized (length sqrt(0.513+0.0346+0.454)=sqrt(1.0016)=1.0008 ≈ 1 already). Use 250x: (-179, 46.5, -168.5). Shadow near: distance 250 - extent... scene points range ±55 in box: along light view depth: near 250-100=150? Let's set near 120, far 420. Box ±55, near/far along axis: light looking from its position at origin; depth of scene points ranges roughly 250±(55*sinElev+55*cos...), just use near 100 far 450. Safe.

Shadow map texel: 110/2048 = 0.054 ✓.

renderer.shadowMap.type PCFSoftShadowMap.

Camera FOV: 50. Check island framing: island r 26 at distance 51 → angular ~55° width... hfov ~ 2*atan(tan(25°)*aspect). aspect 16/9: tan25=0.466*1.78=0.83 → 39.7° half → 79° hfov. Island ~2*atan(26/51)? not exact but fits. Boat at (12,14) close to island shore ✓.

Now sun visibility check with FOV 50 vertical: top of frame elevation = -11.4° + 25° = 13.6°. Sun elevation: sunDir y component 0.186 → 10.7°. Horizontal: azimuth of sun vs forward: sun az = atan2(x=-0.716, z=-0.674) → angle in xz: forward is (-0.69,-0.69): angle between: dot = (0.716*0.69 + 0.674*0.69)/ (0.982*0.976)= (0.494+0.465)/0.958=1.0? magnitude of xz of sunDir = sqrt(0.513+0.454)=0.983; dot_xz = 0.494+0.465=0.959; /0.983=0.9755 → 12.7° horizontal off. Sun offset from view center: horizontal 12.7° (within half 39.7 ✓), vertical: elevation diff 10.7+11.4=22.1° vs half vfov 25° ✓ inside — near top of frame, visible! Sun disc will appear just above island peak (island peak elevation from camera: peak (0,10,0)? direction from camera to peak: (-35,-2,-35): elevation atan(-2/49.5) = -2.3°). Sun at 10.7° well above island. ✓.

But wait — sun in frame + ACES + bloom? No bloom. Sun disc via smoothstep is fine.

Also directional light with such low elevation: island camera-facing side is shadow; hemisphere fill 0.55 + ambient? Let me bump hemisphere to 0.7 and add fill directional 0.6 from (60,50,80). Also scene is backlit — glitter path on water toward camera is stunning.

Also water fog near/far: near 70 far 250.

Hmm one more: water plane is 480 wide centered origin; camera looks past island to far side water and horizon — covered.

Boat position (12,14): distance from camera (35,35): sqrt(23²+21²)=31 — nicely in frame foreground near island beach. Island edge near boat: r=18.4, shoreline ~r 21-23 → boat is ~3-5 units from shore. Perfect composition.

Boat scale length 4.1 at distance 31 with FOV 50 — appears decent size (~4/31 rad ≈ 7.4°). ✓

Now let me carefully write the water shader string with wave constant injection:

interface Wave { dx: number; dz: number; amp: number; len: number; steep: number; k: number; w: number; q: number; }
const WAVES: Wave[] = raw.map(w => { normalize dir; k = 2π/len; w = Math.sqrt(9.81*k); q = steep/(k*amp); });

Raw waves:
1: dir (1, 0.35), amp 0.40, len 42, steep 0.60 → q = 0.6/(k*a): k=0.1496, q=0.6/0.0598=10.0; QA = 4.0? Q*A = 10*0.4=4.0; horizontal displacement amplitude QA=4?? too big? Gerstner horizontal amplitude Q*A = steep/k = 0.6/0.1496 = 4.0 — displacement 4 units?? that's huge. wait steepness S = Q*A*k; horizontal displacement amplitude = Q*A = S/k = 4.0. Hmm, for a wave with wavelength 42, amplitude 0.4, k=0.15, steep 0.6 means sharp wave with 4-unit horizontal shift?? let me reconsider: typical Stokes wave steepness = A*k: here A*k = 0.4*0.15=0.06 — very flat. Gerstner steepness limit for single wave: Q ≤ 1/(k*A*Σ?) → S = Q*k*A ≤ 1. S=0.6 with A*k=0.06 means Q = 10. Horizontal amplitude Q*A = 10*0.4 = 4.0?? no wait: S = Q·A·k → Q = S/(A·k) = 0.6/(0.4*0.1496)=10.03. Q*A = 4.01. Yeah, horizontal displacement ±4 units — that's a super sharp crested wave (nearly vertical faces, like breaking waves). Too much for open ocean look; the wave field would look like a series of sharp ridges, and the horizontal displacement makes heightAt mismatch visually large (requirement says ignore "small horizontal shift" — 4 units is not small!).

Let me choose steepness values that give modest horizontal shift: want QA ≈ 0.5-1.0 for main wave → S = QA*k = 0.15 for wave 1 (k 0.15): S1=0.15 → Q = S/(A k)= 0.15/0.0598=2.5, QA=1.0. Hmm but low steepness → sinusoidal round waves (no sharpness). Compromise: QA main ~1.5 (S=0.22): Q=3.75.

Actually the sharpness appearance comes from ratio of steepness to amplitude: A*k small → flat waves. To make Gerstner look nicely peaked we want A*k ~ 0.15-0.3 and S ~ 0.6-0.9: A = S/(k)... For wave 1: choose k such that A*k = 0.22: with A=0.40 → k=0.55 → L=11.4?? but we want long swell 40+. Long swell is naturally flat — fine, open ocean look: big smooth swell + shorter steeper chop. Sharpness comes from shorter waves (wave 3: L=12, k=0.524, A=0.15: A*k=0.0786; S=0.5 → QA = 0.5/0.524=0.95). Hmm.

To get good choppy detail, maybe shorten wavelengths: L3 = 9 (k=0.70, A 0.16, A*k=0.112, S=0.55 → QA=0.79), L4 = 5.5 (k=1.14, A=0.09, A*k=0.103, S=0.5 → QA=0.44). Max total A = 0.40+0.26+0.16+0.09 = 0.91 → crest-to-trough 1.82 ✓.

Min wavelength 5.5 vs grid spacing 1.875: 3 vertices per wave — marginal, but wave 4 is small amplitude; aliasing minor. Maybe raise grid to 256 segments on 400 size → spacing 1.56. Let me use ocean size 440, segments 256 → spacing 1.72. Hmm requirement is at least 400x400. 440 OK. Nearest edge from camera: (220,35): distance 185; with water fog far 240 near 70: smoothstep((185-70)/170=0.676)=0.79 → 21% seam visible? corners (−220,−220): 359 → 1.0. Hmm, edges at 0.79 not fully fogged... but edge line where water ends: above it, sky dome horizon. To hide: make water fog stronger: far 210: (185-70)/140=0.82→smoothstep 0.918. Still 8%. far 190: 0.92→0.982. But fog far 190 vs island distance up to ~75 from camera... island at 60-80: fog factor smoothstep((75-70)/120)≈0.03 — negligible ✓. Water near shore (distance 30-60): no fog ✓. So waterFog near 60 far 200. At far corner edge 185 → smoothstep(0.89) = 0.97 ✓. And sky horizon = fog color. Good.

But hmm, sea between fog far (200) and water edge — all fogged — appears as a fog band up to horizon: sky horizon also same color, so seamless ✓.

Also: island is ~75 away and only 3% fogged but distant water at 200 is 100% fogged — strong depth cue ✓.

Now camera far 2000, dome 1500.

Wave final:
1: dir (1.0, 0.35)→normalized, A 0.40, L 42, S 0.28 → QA = S/k = 0.28/0.1496=1.87.
2: dir (0.85, -0.53), A 0.26, L 23, S 0.34 → k=0.2732, QA=1.24.
3: dir (-0.42, 0.91), A 0.16, L 11, S 0.55 → k=0.571, QA=0.96.
4: dir (0.23, 0.97), A 0.09, L 6.5, S 0.60 → k=0.967, QA=0.62.
ω: sqrt(9.81k): w1=1.211, w2=1.637, w3=2.369, w4=3.080.

ΣA=0.91 → peak-to-trough 1.82 ✓ (0.5–2 ✓). Q_i = S/(A k): q1=0.28/(0.4*0.1496)=4.68; fine.

Gerstner loop: QA = Q*A = S/k. Use QA and A.

Speeds: w ~1.2-3.1 rad/s → periods 2-5 sec ✓ waves visible motion.

Boat pitch/roll sampling uses heightAt ✓.

Now — "expose same wave function": __ocean.heightAt(x,z,t) = Σ A sin(k(Dx+Dz·p) - w t). In shader, disp.y is exactly that. ✓ (boat y uses heightAt; shader's y at boat's position matches within float precision, but note shader also displaces boat's position horizontally by Σ QA D cos — boat doesn't follow that, fine.)

Write shader generator:

const waveGLSL = WAVES.map(w => `
  {
    vec2 D = vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)});
    float k = ${w.k.toFixed(6)};
    float A = ${w.amp.toFixed(6)};
    float om = ${w.w.toFixed(6)};
    float QA = ${w.qa.toFixed(6)};
    float th = k * dot(D, p) - om * uTime;
    float cs = cos(th), sn = sin(th);
    disp.x += QA * D.x * cs;
    disp.z += QA * D.z * cs;
    disp.y += A * sn;
    float qAk = QA * k;
    T.x -= qAk * D.x * D.x * sn;
    T.y += A * k * D.x * cs;
    T.z -= qAk * D.x * D.z * sn;
    B.x -= qAk * D.x * D.z * sn;
    B.y += A * k * D.z * cs;
    B.z -= qAk * D.z * D.z * sn;
  }`).join('\n');

Also JS height:
function heightAt(x: number, z: number, t: number): number {
  let y = 0;
  for (const w of WAVES) y += w.amp * Math.sin(w.k * (w.dx * x + w.dz * z) - w.w * t);
  return y;
}

Now island texture sampling in water fragment with manual bilinear:

float sampleIsland(vec2 xz) {
  vec2 uv = (xz + uIslandHalf) / (2.0 * uIslandHalf); // 0..1
  uv = clamp(uv, vec2(0.0), vec2(1.0));
  vec2 st = uv * (uTexSize - 1.0);
  vec2 f0 = floor(st);
  vec2 fr = st - f0;
  vec2 ts = vec2(1.0) / uTexSize;
  vec2 b = (f0 + 0.5) * ts;
  float h00 = texture2D(uIsland, b).r;
  float h10 = texture2D(uIsland, b + vec2(ts.x, 0.0)).r;
  float h01 = texture2D(uIsland, b + vec2(0.0, ts.y)).r;
  float h11 = texture2D(uIsland, b + ts).r;
  return mix(mix(h00, h10, fr.x), mix(h01, h11, fr.x), fr.y);
}

Clamp at edges: b+ts might exceed [0,1] at corner: uv clamped → st ≤ size-1 → f0 ≤ size-2? floor(size-1)=size-1, fr=0, b+ts exceeds by half texel — with ClampToEdge sampling → clamps ✓.

Texture: DataTexture(Float32Array(128*128*4), 128, 128, RGBAFormat, FloatType); magFilter/minFilter Nearest; needsUpdate.

In WebGL2 float texture sampling with nearest OK ✓.

Now DataTexture color space: NoColorSpace default ✓.

Now boat code and palm code. Also don't forget renderer.info? no.

Also requirement: "motion should use delta/elapsed time" — clock.

Wave time: waveTime += dt * 1.0.

Also update uTime uniform = waveTime; sky uTime for clouds.

Resize handler.

Strict null: renderer defined; fine.

Potential TS issue: `geometry.getAttribute('position') as THREE.BufferAttribute` ✓. `geo.attributes.color`? use setAttribute.

InstancedMesh count fixed; loop over records.

Also confirm three's color management: renderer.outputColorSpace = THREE.SRGBColorSpace (default). Materials colors: set via hex — converted sRGB→linear automatically ✓. For ShaderMaterial uniforms, pass THREE.Color values chosen manually in linear.

scene.fog color: new THREE.Color().setRGB(0.55, 0.60, 0.68)? setRGB with ColorManagement: default color space param = working (linear) → treated as linear ✓ matching water uFogColor (0.55,0.60,0.68). Set sky horizon to same (0.55,0.60,0.68)? horizon slightly brighter: (0.62, 0.66, 0.72)? Let me make uHorizon = (0.58, 0.63, 0.70) and fog = same. Water fog blends to that, sky near horizon approaches that → consistent.

Actually in skyColor: col = mix(uHorizon, uZenith, pow(h, 0.55)) — at h=0 → uHorizon = fog color ✓.

Zenith: (0.13, 0.25, 0.47).

Sun tint uSunColor: (1.0, 0.62, 0.35).

Water: uDeep (0.010, 0.055, 0.095), uShallow (0.045, 0.30, 0.31), uFoam (0.90, 0.93, 0.95).

Sun spec: add uSunColor * spec.

Also sun disc in sky: intensity *8 → after ACES ~white.

Tone mapping exposure 0.75.

Hemisphere light: new THREE.HemisphereLight(0xbdd4f0? hmm linear conversion: hex sRGB. Use (0x9db8d9, 0x5c5340, 0.75). Fill dir: 0x8fa3c7, 0.5, position (70, 45, 85).

Ambient: new THREE.AmbientLight(0x404860, 0.35)? maybe unnecessary with hemi; keep small 0.25.

DirectionalLight sun: color 0xffc389? with low sun maybe deeper orange 0xffb163. Intensity 3.0.

Island material roughness 0.95; palms trunk roughness 0.9.

Sail material: color 0xf7f3e8, roughness 0.85, side: THREE.DoubleSide. Maybe slight transmission? no.

Check: boat at (12, y, 14) with yaw 2.35: forward = (sin 2.35, 0, cos 2.35) = (0.711, 0, -0.703) — pointing away from island toward +x,-z... boat tangent? At (12,14), tangent direction perpendicular to radius (12,14): tangent = (14,-12)/norm = (0.759,-0.651) — matches forward ✓ boat is sailing along beach.

Drift: boatX = 12 + Math.sin(t*0.07)*1.1; boatZ = 14 + Math.cos(t*0.055)*1.1. Heading wobble: yaw = 2.35 + sin(t*0.11)*0.06.

Now palm leaf sway: gust = sin(t*0.9 + phase) etc. amplitude modest.

Leaf matrix update loop with Matrix4, Quaternion, Vector3 temporaries.

Leaf direction: h=(cos yaw, 0, sin yaw); d = (h.x*cos e, sin e, h.z*cos e). Base quaternion q0 = setFromUnitVectors((0,1,0), d). Sway axis a = (h.z? perpendicular horizontal = (-sin yaw, 0, cos yaw)) — rotate about a tilts leaf around... rotation about horizontal axis perpendicular to leaf direction moves leaf tip up/down/side — like wind gust ✓. sway = 0.05*sin(t*sp + ph) + 0.03*sin(t*sp*2.7 + ph*2). q = qSway.setFromAxisAngle(a, sway); qFinal = qSway * q0 → multiplyQuaternions(qSway, q0).

Scale vec s.

m.compose(pos, qFinal, scaleV); leaves.setMatrixAt(i, m).

After loop: leaves.instanceMatrix.needsUpdate = true.

Initial setup same code once (or just let first frame do it — but expose after setup; call update function once with t=0).

Leaf geometry:
const leafGeo = new THREE.PlaneGeometry(0.55, 2.5, 2, 10);
leafGeo.translate(0, 1.25, 0);
pos attribute loop:
 t = y/2.5;
 hw = 0.275;
 fold = 0.10 * (1 - Math.min(1, Math.abs(x)/hw));
 x *= (1 - 0.72*t);
 z = -0.9*t*t*? choose droop toward +z: z = fold + 0.85*t*t*2.5*0.35? let's do: z += fold + 0.9 * t * t; (tip drops 0.9 in local z over length 2.5 — droop). Hmm when instance rotates +Y→d with elevation e, local +Z maps where? setFromUnitVectors gives some rotation; local z direction not well controlled. Droop direction might be arbitrary in world — but leaves radiate with varying yaw so droop bends "downward" only if local +Z maps to world down-ish. setFromUnitVectors(up, d) is a rotation about axis up×d — the rotation takes Y to d; local Z maps to... for d with elevation e in direction h: rotation axis a = up×d normalized = (up × d) = ( -d.z? ) let me compute: up=(0,1,0), d=(hx ce, se, hz ce). up×d = (1*d.z - 0*d.y, 0*d.x - 0*d.z, 0*d.y - 1*d.x) = (d.z, 0, -d.x) = ce*(hz, 0, -hx) — horizontal! Rotation about horizontal axis: Y→d is in the vertical plane containing d ✓. Then local Z (0,0,1) maps to: rotation about axis n=(hz,0,-hx) by angle... rotation about horizontal axis n by angle α (cos of angle between up and d, sin = |up×d|): local Z →? Z is perpendicular to plane of rotation (plane spanned by up and d contains d and up; rotation axis n is horizontal ⊥ to both? n·up=0 ✓ n·d = hz*hx*ce - hx*hz*ce=0 ✓). So local Z maps to ±n (horizontal, perpendicular to leaf plane). So droop (local +z) bends leaf sideways, not downward! Not ideal: droop should be in vertical plane along d.

Fix: put droop in local -X? Local X also maps in vertical plane? Local X (1,0,0): rotation about n by α: X component along n: X·n = hx; rest rotates in plane of up,d. So X maps to a vector in plane of (up,d) — yes! So droop along local X: geometry bend x-offset? But width is along x. Alternative: rotate geometry so length is along +Y and bend adds to x? then leaf curves sideways in width plane... hmm.

Cleaner: don't use setFromUnitVectors; construct leaf orientation via explicit Euler: leaf local: length +Y, droop bends toward +Z... we want droop to bend "downward" in the world after yaw. If we set leaf matrix = T * Ry(yaw) * Rx(tilt) * (geometry with droop toward +Z? ), let me think: geometry along +Y with bend toward -Z? Let's define: after Ry(yaw), local frame: +Z points horizontally in direction h = (sin yaw? ...). Let's set: matrix = T(P) * Ry(yaw) * Rx(-tilt)? and geometry droops toward local -Z? Let me define concretely:

Geometry: length along +Y (base at origin), bend toward local -Z? Let's choose droop toward local +Z: vertex z += bend(t), tip curves toward +Z... then:
- Rx(θ) rotates Y toward Z: Rx(θ): y→(0,cosθ,sinθ). So Rx(θ) tilts leaf's +Y toward +Z by θ. For leaf pointing outward with elevation e: want direction = h*cos e + up*sin e where h is local +Z after yaw: Ry(yaw) maps +Z to (sin yaw, 0, cos yaw). So with q = Ry(yaw) * Rx(θ), leaf direction = Ry*(Rx(+Y)) = Ry*(0,cosθ,sinθ) = (sinθ sin yaw, cosθ, sinθ cos yaw) → elevation = 90°-θ. So θ = 90° - e. And droop bend (toward +Z local, then rotated) — tip bend curves further downward? Bend adds +Z offset in local; after Rx(θ) with θ<90° (e>0), local +Z maps to (cosθ? Rx(θ): z→(0,-sinθ,cosθ)) → world (via Ry): downward component -sinθ → bend curves downward ✓.

So per leaf: matrix = T(P) · Ry(yaw) · Rx(π/2 − e + swayPitch) where swayPitch = small oscillation (pitching leaf up/down in wind) — and sway yaw? Ry(yaw + swayYaw) too. Compose: q = Ry * Rx via multiplyQuaternions.

Geometry droop: z += 0.9*t*t? but that's tip displacement 0.9 in +Z — with e ~ 30-70°, final tip drops by 0.9*sin? plus base elevation... looks right. Add slight S-curve too? Fine.

Width taper along x ✓ (unaffected). Fold: z += fold ✓ (fold along local z, curves with droop — OK, slight ridge).

Also make leaf a bit serrated? skip; double-sided green with slight translucency? MeshStandardMaterial with emissive 0x0a2a08 * small? keep plain, or use MeshLambert? Standard fine. Add color variation via instanceColor: base white color * green variation.

Elevation e per leaf: 0.15..1.1 rad, distribute: e = 0.25 + rnd*0.85, older lower leaves droop more... anyway random OK.

Also palm top: add small crown sphere (dark brown) to hide leaf bases: instanced? just small IcosahedronGeometry sphere meshes per palm (7 extra meshes) — fine, or skip. Let me add small "crown ball" per palm to hide leaf bases: sphere r 0.28 brown. 7 meshes.

Now trunk taper function: TubeGeometry(curve, 14, 0.17, 7). For i ring: t = i/14; center = curve.getPoint(t); s = (1 - 0.45*t) * (1 + 0.10*Math.sin(i*2.4)); scale vertices: v = center + (v-center)*s. Then computeVertexNormals. Note TubeGeometry vertex count (14+1)*(7+1)=120. ✓

Trunk material: 0x8a6f52 roughness 0.9.

Now rock material: 0x7a7268, roughness 1.

Deck/hull colors set.

Shadows: sun.shadow.camera setup; sun.target add to scene.

Also renderer.setAnimationLoop(tick).

Tick:
const dt = Math.min(clock.getDelta(), 0.05);
waveTime += dt;
uniform updates; boat update; leaf update; renderer.render(scene, camera); if (!readyFlag) { readyFlag = true; (window as any).__ready = true; }

Expose everything after construction.

Edge: TypeScript strict — define interfaces, no implicit any. Use `const` everywhere possible.

Let me now write the whole file mentally, watching for syntax.

Also double-check Euler order 'YXZ' for boat: set boat.rotation.order = 'YXZ' once.

Boat smoothing state: let pitch=0, roll=0, yawCur=2.35.

Boat update:
const bx = 12 + Math.sin(waveTime*0.07)*1.1;
const bz = 14 + Math.cos(waveTime*0.055)*1.1;
const yawT = 2.35 + Math.sin(waveTime*0.11)*0.08;
const fx = Math.sin(yawCur), fz = Math.cos(yawCur); // forward from current yaw
const rx = Math.cos(yawCur), rz = -Math.sin(yawCur); // left side (+X local)
const hC = heightAt(bx, bz, waveTime);
const hF = heightAt(bx + fx*1.7, bz + fz*1.7, waveTime);
const hB = heightAt(bx - fx*1.7, bz - fz*1.7, waveTime);
const hL = heightAt(bx + rx*0.85, bz + rz*0.85, waveTime);
const hR = heightAt(bx - rx*0.85, bz - rz*0.85, waveTime);
const pitchT = Math.atan2(hF - hB, 3.4);
const rollT = Math.atan2(hL - hR, 1.7);
const s = 1 - Math.exp(-dt*3.5);
pitch += (pitchT - pitch)*s; roll += (rollT - roll)*s; yawCur += (yawT - yawCur)*s;
boat.position.set(bx, hC + 0.30, bz);
boat.rotation.set(pitch, yawCur, roll);

Wait rotation.set(x, y, z) = (pitch, yaw, roll) ✓ with order YXZ: R = Ry Rx Rz ✓.

Hmm verify pitch sign: with rotation.x = pitch positive, bow (+Z) rises ✓ pitchT>0 when front higher ✓.

Roll: rotation.z positive raises local +X (which after yaw maps to world (cos yaw, 0, −sin yaw) = "L" direction used ✓): rollT>0 when hL>hR ✓.

But order YXZ: R = Ry·Rx·Rz — Rz applied first in local frame (before yaw): roll about local Z (forward) ✓ then pitch about intermediate X ✓ then yaw ✓.

Boat y offset: hull bottom is at y −0.15+0.30? Hull center y 0.30, hull vertical half ~0.45*0.62? Earlier: cylinder radius max 0.72, mesh.scale.y 0.62 → half-height 0.446; center 0.30 → bottom −0.146, top 0.746. With group y = hC + 0.30: bottom at hC + 0.154 — hmm hull bottom always 0.15 above water? That floats high. Let me set offset 0.12: bottom at hC − 0.03 slightly submerged ✓ deck visible. Actually wave height varies ±0.9; boat follows center height — fine. Offset 0.15.

Wait, hull geometry: cylinder height 3.2 along Z after rotateX; radius profile top 0.45 bottom 0.72 — after rotateX(π/2), which end is +Z? +Y→+Z so radiusTop (was +Y end) now at +Z ✓ bow narrow 0.45 ✓ stern 0.72.

Scale: mesh.scale.set(1, 0.62, 1) — scales world y ✓ (boat group not rotated about x/z? group has pitch/roll — boat meshes scale in local — fine).

Bow cone: ConeGeometry(0.45, 0.9, 14) — rotateX(π/2) to point +Z; position (0, 0.30, 1.6+0.45=2.05); scale (1, 0.62, 1). Bow tip at z 2.5. Total length: -1.6..2.5 = 4.1 ✓.

Cone base radius 0.45 matches hull bow radius ✓ but cone cross-section circular vs hull elliptical (scaled 0.62) — scale cone y also 0.62 ✓ matching.

Deck: CylinderGeometry(0.5, 0.5, 2.6, 14).rotateX(π/2), scale (1, 0.25, 1), position (0, 0.62, -0.1). Deck slab half-height 0.125: y 0.495..0.745 top ~0.745 ≈ hull top 0.746 ✓. Width 0.5*2=1.0 < hull width at that z (~0.55-0.6?) hull radius varies 0.45..0.72 along length; at z −0.1 r ≈ 0.45+(0.72−0.45)*( (2.05−(−0.1))/... hull tapers linearly from bow (z 1.6? no — hull cylinder z ±1.6; bow at z=1.6 r 0.45, stern z −1.6 r 0.72). At z=−0.1: r = 0.45 + 0.27*((1.6−(−0.1))/3.2)=0.45+0.27*0.531=0.593. Deck half-width 0.5 < 0.593 ✓ inside.

Cabin: Box(0.72, 0.42, 1.0) at (0, 0.95, −0.6). On deck top 0.745 → cabin center 0.745+0.21=0.955 ✓.

Mast: Cylinder(0.035, 0.05, 3.3, 8) position (0, 0.7+1.65=2.35, 0.5). Top at 4.0.

Boom: Cylinder(0.028, 0.028, 1.7, 6).rotateX(π/2) position (0, 1.05, −0.45).

Mainsail: PlaneGeometry(1,1,8,10) with uv mapping:
for each i: u = uv.x (0..1), v = uv.y (0..1).
 chord = 1.75 * (1.0 − 0.86*v);
 y = 1.02 + v * 2.85;  (boom 1.02 up to 3.87 near mast top 4.0 ✓)
 z = 0.42 − u * chord; (from mast z 0.42 aft to negative z)
 x = 0.30 * Math.sin(Math.PI * Math.min(1, u*1.15)) * (0.35 + 0.65*(1−v)) — billow toward +x? wind from stern... choose +x; visually either fine. Actually mainsail should billow to one side; +x fine.
 hmm u*1.15 min 1 → sin(π)=0 at leech ✓.
set positions; computeVertexNormals.

But PlaneGeometry(1,1,8,10) has vertices (9×11); uv attribute exists ✓.

Jib:
 chord... jib between mast and bow: vertex near bow (0, 0.85, 2.2), near top (0, 3.6, 0.62): parameterize: z = 2.15 − u*1.55*(1 − 0.72*v); y = 0.85 + v*2.75; x = −0.16*sin(π*min(1,u*1.1))*(0.4+0.6*(1−v)) (billow forward −x). computeVertexNormals.

Both sails: DoubleSide, flatShading? smooth fine.

Flag: skip.

Group children: hull, bow, deck, cabin, mast, boom, mainsail, jib, crownnut? 8 meshes ✓ ≥3.

castShadow on all; receiveShadow true on deck/hull.

Sail shadow: DoubleSide shadow OK (shadowSide default). Fine.

Now island vertex colors code:

After building plane and setting heights, computeVertexNormals; get normal attribute; color loop:

const cSand = new THREE.Color(0.72, 0.65, 0.47); // linear
const cWet = new THREE.Color(0.42, 0.38, 0.30);
const cGrass = new THREE.Color(0.11, 0.30, 0.10);
const cGrassDry = new THREE.Color(0.28, 0.34, 0.12);
const cRock = new THREE.Color(0.30, 0.27, 0.25);

For each vertex (x, y, z):
 const n = normal attribute y.
 let col = cSand clone? avoid allocation: use temp Color.
 // underwater → wet sand
 const wetW = 1 − sstep(−0.4, 0.55, y); // 1 underwater
 base = mix(sand, wet, wetW*0.8);
 grassW = sstep(1.0, 2.6, y) * (1 − sstep(7.0, 9.0, y));
 grassCol = mix(cGrass, cGrassDry, noise) — use fbm2(x*0.5, z*0.5).
 col = mix(base, grassCol, grassW);
 rockW = max(1 − sstep(0.55, 0.78, ny), sstep(7.6, 9.6, y));
 col = mix(col, cRock, rockW*0.8);
 mottle: m = 0.85 + 0.3*fbm2(x*0.9+31, z*0.9+17); col *= m;
 set color attribute.

Use THREE.Color tmp and lerp methods: tmpColor.copy(cSand).lerp(cWet, wetW*0.8).lerp(grassTmp, grassW)... then multiplyScalar(m). Set attribute.

Island geometry: PlaneGeometry(72, 72, 150, 150)? 151²=22.8k vertices fine. Spacing 0.48.

Rotate: geo.rotateX(−π/2) then positions: for each vertex: x = pos.x, z = pos.z, y = islandHeight(x, z).

island mesh receiveShadow = true; castShadow = true.

Also water renderOrder default; opaque.

Sky dome: renderOrder −1? material.depthWrite false, depthTest true; sphere radius 1500 within far 2000 ✓. Dome center origin; camera inside ✓.

Also subtle vignette? skip.

Cloud function in sky shader.

Let me write sky fragment:

varying vec3 vDir; // world position
main:
 vec3 d = normalize(vDir − cameraPosition)? dome radius 1500 vs camera offset 51 → normalize(vWorldPos − cameraPosition) accurate. Pass vWorld = (modelMatrix*vec4(position,1)).xyz; d = normalize(vWorld − cameraPosition).

 col = skyColor(d);
 // clouds
 if (d.y > 0.02) {
   vec2 cp = d.xz / (d.y + 0.18);
   float n = fbm(cp * 0.16 + vec2(uTime*0.010, uTime*0.004));
   float n2 = fbm(cp * 0.045 − vec2(uTime*0.006, 0.0));
   float cov = smoothstep(0.52, 0.80, n*0.65 + n2*0.5);
   float fade = smoothstep(0.02, 0.16, d.y);
   vec3 cc = mix(vec3(0.75, 0.77, 0.82), vec3(1.05, 0.99, 0.92), smoothstep(0.5, 0.9, n));
   // silver lining near sun
   float sd = max(dot(d, uSunDir), 0.0);
   cc += uSunColor * pow(sd, 10.0) * 0.35;
   col = mix(col, cc, cov * fade * 0.8);
 }
 // sun disc
 float sd = dot(d, uSunDir);
 col += uSunColor * smoothstep(0.99988, 0.99996, sd) * 10.0;
 gl_FragColor...tonemapping...colorspace.

fbm loops 4 octaves — fine.

skyColor shared string includes uniforms uZenith uHorizon uSunDir uSunColor; water uses subset.

Water fragment uses skyColor(normalize(reflect...)) — no clouds (cheap) — maybe add a hint? skip.

Now verify tonemapping/colorspace chunks availability: include names in r152+: 'tonemapping_fragment', 'colorspace_fragment' ✓ (older: encodings_fragment). Assume modern three. Risk: if environment three version older (<r154) colorspace_fragment doesn't exist → shader compile error. colorspace_fragment introduced in r154 (renamed from encodings_fragment). Environment likely has recent three. Accept.

Alternatively could skip includes and output raw linear — would look washed/dark? Without tone mapping and sRGB conversion, sky/water would be very different from rest. Keep includes.

Hmm, one more consideration: `#include <tonemapping_fragment>` in ShaderMaterial — the toneMapping function `toneMapping()` is only defined if the renderer defines it... As analyzed, WebGLProgram prepends tonemapping pars + function for any material with toneMapped≠false when renderer.toneMapping ≠ NoToneMapping. Actually let me double check: in WebGLPrograms.getParameters: toneMapping: material.toneMapped ? renderer.toneMapping : NoToneMapping... hmm there was a change: tone mapping parameter considers... I'm fairly confident the chunks resolve. This pattern (adding these includes in a custom ShaderMaterial) is widely used and works. ✓

Similarly colorspace_fragment uses linearToOutputTexel — defined by program ✓.

Now water vertex: need `viewMatrix`, `projectionMatrix`, `modelMatrix`, `cameraPosition` — all auto-provided in ShaderMaterial ✓.

Boat drift within 25 of origin: max |(13.1,15.1)| = 20.0 ✓.

__ocean.time() returns waveTime.

Potential mismatch: boat uses waveTime after increment; uTime set to same waveTime before render ✓ consistent within frame.

Now leaf records ~ 7 palms × 8 = 56 ✓.

Let me also add beach "foam ring" — handled in water shader ✓.

Let me now write code. Careful with template literal GLSL containing ${}. Also GLSL has no `^`. No backticks inside.

Let me define a shared uniform object to avoid duplication:

const skyUniforms = {
  uZenith: { value: new THREE.Color(0.13, 0.25, 0.47) },
  uHorizon: { value: new THREE.Color(0.58, 0.63, 0.70) },
  uSunDir: { value: SUN_DIR.clone() },
  uSunColor: { value: new THREE.Color(1.0, 0.62, 0.35) },
  uTime: { value: 0 },
};

Water uniforms separate but reference same Color/Vector3 instances? Can reuse same uniform objects { value } — sharing uniform objects between materials is fine. Let me build water uniforms referencing same THREE.Color instances.

Note: new THREE.Color(0.13, 0.25, 0.47) — setRGB(r,g,b) with ColorManagement working space → stored as linear ✓.

Sun elevation 0.186 → SUN_DIR = new THREE.Vector3(-0.72, 0.19, -0.67).normalize().

Directional light: color 0xffb877? use 0xffc08a, intensity 3.2? ACES + exposure 0.75; standard material lit with intensity 3 → bright. Hemisphere 0.75, fill 0.5, ambient 0.2. Adjust conservatively.

Water spec multiplier: sun color * spec where spec up to ~4 → 4*1 = 4 in linear → ACES maps ~0.8 bright ✓ glitter.

Fog on boat/island: scene.fog = new THREE.Fog(color, 130, 620).

Wait — but scene.fog color space: THREE.Fog(color) with Color — fine.

Also renderer clearColor not needed (dome covers).

Now — let me write heightAt to export, plus maybe waveInfo? Not required.

Type definitions:

interface WaveDef { dx: number; dz: number; amp: number; len: number; steep: number; k: number; w: number; qa: number; }

const RAW: [number, number, number, number, number][] = [
 [1.0, 0.35, 0.40, 42, 0.28],
 [0.85, -0.53, 0.26, 23, 0.34],
 [-0.42, 0.91, 0.16, 11, 0.55],
 [0.23, 0.97, 0.09, 6.5, 0.60],
];
const WAVES: WaveDef[] = RAW.map(([dx, dz, amp, len, steep]) => {
  const il = 1 / Math.hypot(dx, dz);
  const k = (Math.PI * 2) / len;
  return { dx: dx*il, dz: dz*il, amp, len, steep, k, w: Math.sqrt(9.81*k), qa: steep/k };
});

Note: `steep` and `len` unused in WaveDef? They're fields; no unused error for object fields. ✓

Leaf record interface.

Palm data build:

interface LeafRec { px,py,pz, yaw, tilt, scale, phase, speed } where tilt = π/2 − elev.

Build palms:

const palmSpots: { x:number; z:number }[] = [];
const angles = [0.4, 1.5, 2.6, 3.7, 4.7, 5.6, 2.1];
const radii = [13.5, 10.5, 15.0, 9.0, 12.0, 16.5, 7.5];
for i: let r = radii[i]; x = cos(ang)*r; z = sin(ang)*r; let y = islandHeight(x,z); while (y < 1.5 && r > 3) { r -= 0.5; x = ...; y = ...; } push.

Check r values: islandHeight(13.5, ...) ≈ 4.9±1 ✓ >1.5. 16.5: u=0.717,u²=0.514, land=9.2*0.486^1.35=9.2*0.375=3.45 ✓. 7.5: land=9.2*(1−0.1065)^1.35=9.2*0.86=7.9 ✓.

Trunk build per palm with pseudo-random from index: use hash2(i*17+3, i*29+7) etc.

Deterministic rnd function: rnd(i) = hash2(i*131+7, i*57+3).

Trunk curve:
 const H = 3.6 + rnd1*1.7;
 const leanA = rnd2 * Math.PI * 2;
 const lean = 0.7 + rnd3 * 0.9;
 points: for j 0..4: tt=j/4; offset = lean*tt*tt; pts.push(new THREE.Vector3(x + Math.cos(leanA)*offset, baseY + H*tt, z + Math.sin(leanA)*offset));
 baseY = y − 0.25.

Tube: new THREE.TubeGeometry(curve, 12, 0.17, 7, false); taper as described; curve.getPoint(t) — CatmullRomCurve3.getPoint ✓.

Crown center P = pts[4] (last control point) — curve passes through control points (CatmullRom passes through them) ✓.

Leaf elevation: e = 0.2 + rnd*0.9; tilt = π/2 − e.

Per palm leaf yaw base = rnd*2π; per leaf yaw = base + k*2π/8 + (rnd−0.5)*0.3.

scale = 0.8 + rnd*0.45.

speed = 0.9 + rnd*0.7; phase = rnd*2π.

Update:

const _q = new THREE.Quaternion(); _qs, _qy, _qx, _m = new THREE.Matrix4(), _s = new THREE.Vector3();

for i, rec:
 const swayP = Math.sin(t*rec.speed + rec.phase)*0.06 + Math.sin(t*rec.speed*2.63 + rec.phase*1.7)*0.025;
 const swayY = Math.sin(t*rec.speed*0.8 + rec.phase*2.3)*0.05;
 _qy.setFromAxisAngle(UP, rec.yaw + swayY);
 _qx.setFromAxisAngle(RIGHT? need local X axis (1,0,0), rec.tilt + swayP);
 wait order: q = Ry(yaw) * Rx(tilt): multiplyQuaternions(_qy, _qx).
 _m.compose(pos, _q, _s.setScalar(rec.scale)); leaves.setMatrixAt(i, _m);

Axis UP = (0,1,0); X axis = (1,0,0).

setColorAt once with color varying: c = new THREE.Color().setHSL(0.29 + rnd*0.06, 0.55, 0.32 + rnd*0.1)? HSL→linear? setHSL default sRGB → convert; instanceColor used as-is in shader (linear expected?) — instanceColor multiplied with material color; three treats it as... vertex color assumed linear? For simplicity: use Color().setHSL with SRGBColorSpace? THREE.Color.setHSL(h,s,l, colorSpace = ColorManagement.workingColorSpace)? actually Color.setHSL(h, s, l, colorSpace = ColorManagement.workingColorSpace) — default is working (linear) so setHSL writes linear values directly. Either way fine visually.

leaves.instanceColor!.needsUpdate? after setColorAt loop, set needsUpdate true once.

Also frustum culling on InstancedMesh: bounding sphere computed from geometry only (small) — instances spread over island → could be erroneously culled when geometry's bounding sphere is off-screen! InstancedMesh has computeBoundingSphere that accounts for instances (three does it in raycast; culling uses boundingSphere of instanced mesh — InstancedMesh.computeBoundingSphere exists and is called... hmm, InstancedMesh frustum culling uses geometry.boundingSphere? in three, InstancedMesh has its own boundingSphere computation? I recall InstancedMesh.computeBoundingSphere() exists (added r?) and WebGLRenderer frustum-culls using mesh.boundingSphere? Object3D doesn't have boundingSphere; Frustum.intersectsObject uses geometry.boundingSphere via object.matrixWorld — for InstancedMesh does three r158+? there's special handling: if object.boundingSphere !== undefined then... InstancedMesh got computeBoundingSphere and Frustum.intersectsObject checks object.boundingSphere? Let me recall: Frustum.intersectsObject:

intersectsObject(object) {
 if (object.boundingSphere !== undefined) {
   if (object.boundingSphere === null) object.computeBoundingSphere();
   _sphere.copy(object.boundingSphere).applyMatrix4(object.matrixWorld);
 } else {
   const geometry = object.geometry;
   ...
 }

Yes! Recent three: InstancedMesh defines boundingSphere property (null initially) → computeBoundingSphere accounts for instance matrices ✓. But our instances move (sway) slightly — bounding sphere from initial matrices fine (sway tiny). But if computed before matrices are set... let me call leaves.computeBoundingSphere() after initial matrix update? Or set leaves.frustumCulled = false — simplest and safe. Small object, do that.

Same for trunks (regular meshes, fine).

Also ocean mesh: frustumCulled default fine (large bounding sphere always intersects).

Boat: fine.

Now DataTexture creation:

const texSize = 128;
const islandTexData = new Float32Array(texSize * texSize * 4);
for iy, ix: x = (ix/(texSize-1) * 2 - 1) * 36; z = (iy/(texSize-1)*2−1)*36; h = islandHeight(x,z); set r=g=b=h, a=1.
const islandTex = new THREE.DataTexture(islandTexData, texSize, texSize, THREE.RGBAFormat, THREE.FloatType);
islandTex.magFilter = THREE.NearestFilter; minFilter = NearestFilter; wrapS/T ClampToEdgeWrapping; needsUpdate = true.

Note orientation: water shader maps xz → uv: u along x, v along z. In DataTexture, first index row = iy (v) ✓ consistent with our mapping z = f(iy) ✓. (If mismatched, foam ring would be wrong — verify: uv = (xz + 36)/72; u from x, v from z; texture lookup (u*size...). DataTexture row iy corresponds to v = (iy+0.5)/size; our z = ((iy/(size−1))*2−1)*36 — slight mismatch at edges (half texel): v=0 ↔ x=−36 but texel center at (0+0.5)/128 → z = ((0.5/128)*2−1)*36 = −35.72. Half texel offset — negligible for foam (or align: use (ix+0.5)/size mapping when generating: x = ((ix+0.5)/size*2−1)*36 ✓ do that).

Water fragment island sampling uses (f0+0.5)*ts mapping — consistent texel center sampling ✓ with generating mapping x = ((ix+0.5)/size*2−1)*36 ✓.

Now water material:

const waterUniforms: Record<string, THREE.IUniform> — typed via any-ish: use { [k: string]: THREE.IUniform }? ShaderMaterial uniforms accepts { [uniform: string]: THREE.IUniform }. Build object literal; TS infers fine.

values: uTime: { value: 0 }, uSunDir: { value: SUN_DIR }, uSunColor: { value: SUN_COLOR }, uZenith, uHorizon, uDeep, uShallow, uFoam, uIsland: { value: islandTex }, uIslandHalf: { value: 36 }, uTexSize: { value: 128 }, uFogColor: { value: FOG_COLOR }, uFogNear: { value: 60 }, uFogFar: { value: 200 }.

Shared color instances between sky and water uniforms ✓ (same THREE.Color objects; if modified, both update — we don't).

Water material fog: false (default ShaderMaterial fog false ✓).

Water vertex shader — need `#define`? none.

GLSL version: default (GLSL1 with three's auto conversion) ✓.

One more check — `texture2D` in GLSL1 fine.

Now sky dome material: ShaderMaterial({ uniforms: skyUniforms (subset + uTime), vertexShader, fragmentShader, side: THREE.BackSide, depthWrite: false, fog: false }).

Sky vertex:
varying vec3 vWorld;
void main(){ vec4 wp = modelMatrix * vec4(position, 1.0); vWorld = wp.xyz; gl_Position = projectionMatrix * viewMatrix * wp; }

Sun mesh too? Disc in shader ✓.

Now let me write everything. Also boat material list; ensure castShadow: boat.traverse(o => { if (o instanceof THREE.Mesh) { o.castShadow = true; } }).

Island: also add underwater skirt? Plane covers.

Extra polish: slight opacity for water near shore? keep opaque.

Also "boat... drifts slowly" ✓.

Recheck requirement "island centered at origin: about 30-50 units across" — land diameter ~ 2*23 = 46 ✓.

"peak 5-15 above water": peak ~9-10 ✓.

"5+ palms" ✓ 7.

"one InstancedMesh with 30+ instances" ✓ 56.

"ocean grid ≤256x256 segments" — PlaneGeometry(440,440,256,256) → 256 segments ✓ (requirement "at or below 256").

"shadow map ≤2048" ✓.

Camera exactly (35,12,35) ✓ lookAt(0,2,0) ✓.

Now potential runtime pitfalls:
- TubeGeometry with CatmullRomCurve3 ✓.
- Taper loop: position attribute of tube; ring size = radialSegments+1 = 8; rings = tubularSegments+1 = 13; vertex count = 13*8=104 ✓ (TubeGeometry not indexed? TubeGeometry indexed? Is TubeGeometry indexed? TubeGeometry builds indices; position count = (tubularSegments+1)*(radialSegments+1). Iterate by rings.

- For color attribute: Float32BufferAttribute(count*3).

Now boat sails PlaneGeometry modified: get uv: geo.getAttribute('uv') as THREE.BufferAttribute; set position; also need to mark forAttribute update? set before first render — fine.

Sail billow direction: mainsail billow +x; jib −x? Both should billow same side (wind from one side) — let both +x? jib is forward of mast; wind from aft-starboard... just make both billow +x for visual consistency? Actually jib typically billows opposite? no — same wind: both billow same side ✓ both +x.

Main chord: u∈[0,1]: z = 0.42 − u*chord → sail extends from mast (z 0.42) to aft z 0.42−1.75 = −1.33 ✓ within hull (stern −1.6) ✓.

Jib: z from 2.15 (near bow tip 2.5) to 2.15−1.55=0.6 near mast ✓.

Now sky fbm loops: `for (int i = 0; i < 4; i++)` fine.

hash21:
float hash21(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}
(Dave Hoskins hash — good.)

vnoise + fbm standard.

Now let me write water fragment fully:

uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uZenith;
uniform vec3 uHorizon;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uFoam;
uniform sampler2D uIsland;
uniform float uIslandHalf;
uniform float uTexSize;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;

varying vec3 vWorld;
varying vec3 vNrm;
varying float vH;

SKY_FN (skyColor + noise? water doesn't need noise)

float sampleIsland(vec2 xz) {...}

void main() {
  vec3 N = normalize(vNrm);
  vec3 toCam = cameraPosition - vWorld;
  float dist = length(toCam);
  vec3 V = toCam / dist;
  vec3 R = reflect(-V, N);
  R.y = abs(R.y) * 0.6 + 0.04? hmm want upward reflect: R.y = max(R.y, 0.03); R = normalize(R);
  vec3 refl = skyColor(R);
  float ndv = max(dot(N, V), 0.0);
  float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);
  float ih = sampleIsland(vWorld.xz);
  float depth = -ih; // >0 underwater
  float shallowW = 1.0 - smoothstep(0.3, 4.0, depth);
  vec3 body = mix(uDeep, uShallow, shallowW * 0.85);
  // subsurface glow on lit crests
  float crest = clamp(vH, -1.0, 1.0);
  body += uShallow * max(crest, 0.0) * 0.22 * (0.4 + 0.6 * fres);? hmm subtle. include.
  vec3 H = normalize(V + uSunDir);
  float nh = max(dot(N, H), 0.0);
  float spec = pow(nh, 420.0) * 6.0 + pow(nh, 48.0) * 0.5;
  vec3 col = mix(body, refl, fres);
  col += uSunColor * spec * (0.3 + 0.7 * fres);
  // foam
  float wob = sin(uTime * 1.6 + vWorld.x * 0.7 + vWorld.z * 0.5) * 0.22
            + sin(uTime * 0.9 - vWorld.z * 1.2 + vWorld.x * 0.4) * 0.14;
  float e = ih - 0.30 - wob;
  float shore = exp(-e * e * 16.0);
  float pat = 0.55 + 0.45 * sin(vWorld.x * 2.1 + uTime * 2.2) * sin(vWorld.z * 1.7 - uTime * 1.6);
  float crestFoam = smoothstep(0.62, 0.95, crest);
  float foam = clamp(shore * (0.45 + 0.55 * pat) * 1.25 + crestFoam * crestFoam * 0.30 * pat, 0.0, 1.0);
  col = mix(col, uFoam * (0.75 + 0.25 * skyColor(N? ))? just uFoam, foam);
  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fogF);
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}

skyColor:
vec3 skyColor(vec3 d) {
  float h = clamp(d.y, 0.0, 1.0);
  vec3 col = mix(uHorizon, uZenith, pow(h, 0.55));
  float s = max(dot(d, uSunDir), 0.0);
  col += uSunColor * (pow(s, 6.0) * 0.16 + pow(s, 42.0) * 0.30);
  return col;
}

Sky dome fragment uses same skyColor + clouds + disc + below-horizon handling:
 d.y<0: col = mix(uHorizon, uHorizon * 0.85, clamp(-d.y * 3.0, 0.0, 1.0)); — implement in sky main: if (d.y < 0.0) col = uHorizon * mix(1.0, 0.82, clamp(-d.y*4.0, 0.0, 1.0)); else skyColor... simpler: vec3 col = d.y >= 0.0 ? skyColor(d) : uHorizon * 0.9;

Fine.

Check vH range: sum A = 0.91; vH = disp.y/0.91 ∈ ~[-1,1] (interference may exceed slightly ✓ clamp where used).

Crest foam at vH 0.62-0.95: occasionally ✓.

Water lighting consistency: water is unlit (custom) — matches scene look via shared sky function + sun color ✓.

Boat's shadow won't fall on water — accepted.

Hmm — one concern: with backlit sun, camera-facing side of water reflects sky (Fresnel) — good; specular glint path visible ✓.

Island backlit: front in shadow; hemisphere 0.75 + fill light 0.55 + ambient — island should still read. Maybe bump fill to 0.7, color slightly warm blue.

Let me also give island material a slight envMapIntensity? no envmap.

Renderer alpha default false; setClearColor(0x0a0e14)? Dome covers everything anyway.

Also `renderer.useLegacyLights`? not using.

Three version concern: light intensity semantics (r155+ default physically correct: useLegacyLights removed in r165; intensity 3 for dir light fine).

Now let me write the final file. Also don't forget `document.body.style.margin = '0'; document.body.style.overflow = 'hidden';` canvas display block.

Clock: const clock = new THREE.Clock();

let waveTime = 0;

let ready = false;

function tick(): void {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  waterUniforms.uTime.value = waveTime;
  skyUniforms.uTime.value = waveTime;
  updateBoat(dt);
  updateLeaves();
  renderer.render(scene, camera);
  if (!ready) { ready = true; (window as any).__ready = true; }
}

updateLeaves uses waveTime.

Exposure: (window as any).__scene = scene; etc.

Also expose __ocean = { heightAt, time: () => waveTime }.

Also re-check PlaneGeometry uv for sail — PlaneGeometry(1,1,8,10): uv y from 0 (bottom?) to 1. PlaneGeometry uvs: v = 1 at top? uv (0,1) at top-left? v goes 0 at bottom to 1 at top? In PlaneGeometry, uvs generated with y from +height/2 (v=1) to −height/2 (v=0)? Doesn't matter much — sail symmetric in mapping? v used for chord taper — direction matters (wide at bottom). If flipped, sail inverted (wide at top) — wrong. Verify: PlaneGeometry code: for iy 0..gridY: y = iy*segH − height/2? uv v = 1 − iy/gridY. Position y = height/2 − iy*segH? Actually three PlaneGeometry:
for ( iy = 0; iy < gridY1; iy ++ ) { const y = iy * segment_height - height_half; ... vertices.push(x, -y, 0); ... uvs.push(u, 1 - v) } with v = iy/gridY. So first row iy=0: position y = +height/2 (since -(-h/2)), uv v = 1. So v=1 ↔ top ✓. So v=1 at top ✓ as assumed.

Mainsail: chord = 1.75*(1 − 0.86*v) → narrow at v=1 top ✓. y = 1.02 + v*2.85 ✓.

Jib similarly.

Sail position: after setting positions, geometry.computeVertexNormals() ✓.

Sails need DoubleSide.

Mast: position z 0.5? Mainsail attached along z 0.42... mast at (0, ?, 0.45). Boom along z from 0.45 to −1.25: boom length 1.7 center z = 0.45−0.85 = −0.4 ✓ y 1.02.

Mast height: cylinder 3.3, center y = 0.7+1.65 = 2.35, top 4.0 ✓ sail top 3.87 ✓.

Now verify boat hull vertical: hull cylinder radius 0.72 scaled y 0.62 → half-height 0.446, center y 0.30 → top 0.746; deck top ~0.745 ✓; hull bottom −0.146. Boat group at hC+0.15 → waterline cuts hull at ~0.15 depth... hull draft: bottom at hC+0.004 — just skims. Set offset 0.05: bottom at hC−0.096 submerged, deck at 0.795+hC. OK offset 0.08.

Hmm waves displace boat horizontally too, but we ignore — fine.

Boat yaw 2.35 — verify boat appears in frame: boat at (12,14): from camera (35,12,35): vector (−23, ~−12? boat y ~0.4: dy = −11.6, −21). forward (−0.69,−0.2,−0.69)... within view ✓ (in front, below center, near island beach).

Island peak (0, ~9.5, 0) in frame ✓.

Sun disc in upper frame slightly left/center ✓.

Now shadow camera: sun position SUN_DIR*250 = (−180, 47.5, −167.5). Shadow camera: left −55, right 55, top 55, bottom −55, near 100, far 460. mapSize 2048. bias −0.0003, normalBias 0.7. radius (PCFSoft ignores radius? PCFSoftShadowMap ignores shadow.radius). fine.

Water receives no shadow — island shadow won't appear on water ✓ fine.

Palm trunk/leaves cast shadows on sand ✓ nice.

Also rocks castShadow.

One more visual: foam ring only near shore where island texture depth ~0.3 — texture covers r≤36*√2 corners; ring at r~21-25 ✓.

Also add slight blue-green absorption to deep water color by depth? Deep color constant ✓.

Verify GLSL float literals: ensure all constants have decimal points (e.g., 0.0). Generated waves use toFixed(6) ✓.

In wave loop, `vec2 D = vec2(1.000000, 0.336341);` ✓.

vH varying: disp.y / 0.91 — use sumAmp constant injected.

Now JS: `const waterMat = new THREE.ShaderMaterial({ uniforms: waterUniforms, vertexShader, fragmentShader });`

waterUniforms type: define `const waterUniforms = { uTime: { value: 0 }, ... } as { [key: string]: THREE.IUniform };`? Object literal already conforms to ShaderMaterial's uniforms type `{ [uniform: string]: IUniform }` — inference works without cast.

Now leaf geometry fold: hw = 0.275.

Leaf build:
const leafGeo = new THREE.PlaneGeometry(0.55, 2.5, 2, 10);
leafGeo.translate(0, 1.25, 0);
const lp = leafGeo.getAttribute('position') as THREE.BufferAttribute;
for i: x = lp.getX(i), y = lp.getY(i);
 const t = y / 2.5;
 const fold = 0.10 * (1 - Math.min(1, Math.abs(x) / 0.275));
 lp.setX(i, x * (1 - 0.7 * t));
 lp.setZ(i, fold + 0.85 * t * t);
lp.needsUpdate = true; leafGeo.computeVertexNormals();

Wait droop toward +Z: with orientation q = Ry(yaw)*Rx(tilt), tilt = π/2 − e... earlier derived: direction = Ry*(Rx(+Y)), Rx(θ): (0,cosθ,sinθ). We want world direction (sin? ): with Ry(yaw): +Z → (sin yaw, 0, cos yaw). Direction = Ry*(0, cosθ, sinθ) = sinθ*(sin yaw, 0, cos yaw) + cosθ*(0,1,0) → elevation = atan2(cosθ, sinθ) = π/2 − θ. So θ = π/2 − e ✓ = tilt. Droop bend toward local +Z → after Rx(θ): +Z → (0, −sinθ, cosθ) → world: −sinθ*up + cosθ*h → downward component ✓ (θ>0).

But note: Rx with θ = π/2 − e; e up to 1.1 → θ ≥ 0.47 ✓ positive.

Sway pitch added to tilt: tilt + swayP; positive sway lowers? dθ>0 lowers elevation? elevation = π/2−θ so θ+ → leaves flap up/down ✓.

Sway yaw: Ry(yaw + swayY) ✓.

Compose: _qy.setFromAxisAngle(UP, yaw); _qx.setFromAxisAngle(XAXIS, tilt+swayP); _q.multiplyQuaternions(_qy, _qx); ✓.

Leaf base position P = crown center — all leaves share same base point (crown top). Set P slightly below top: P = top − (0, 0.15, 0).

Crown ball mesh at P + (0,0.05,0), radius 0.26, dark brown — 7 meshes added; name them; also castShadow.

Palm total meshes: 7 trunks + 7 crowns + 1 InstancedMesh leaves = fine.

Now trunk taper: TubeGeometry indexed; positions array; ring index: vertIndex = ring*(radialSegments+1)+j? TubeGeometry generates per tubular segment i (0..tubularSegments), per radial j (0..radialSegments): vertex (i*(radialSegments+1)+j). Yes sequential.

for (let i = 0; i <= 12; i++) { const t = i/12; const c = curve.getPoint(t); const s = (1 − 0.45*t) * (1 + 0.09*Math.sin(i*2.2)); for (let j = 0; j <= 7; j++) { const idx = i*8 + j; vx = pos.getX(idx) − c.x ... set to c + (v−c)*s } } then computeVertexNormals.

Wait radialSegments 7 → 8 verts per ring ✓ (radialSegments+1).

Curve: CatmullRomCurve3 with 5 points, 'catmullrom' default, tension 0.5.

Trunk material shared.

Palm trunk base slightly below terrain ✓.

Now island plane: PlaneGeometry(72, 72, 150, 150) — vertices 151² = 22801 ✓.

After heights set: geo.computeVertexNormals(); colors loop using normals.

Also island mesh: receiveShadow = true; castShadow = true.

Material: MeshStandardMaterial({ vertexColors: true, roughness: 0.96, metalness: 0 }).

Now scene.fog: new THREE.Fog(new THREE.Color? fog accepts color representation: new THREE.Fog(0xc2ccd6?, 130, 620). Want fog linear (0.58,0.63,0.70): const fogColor = new THREE.Color().setRGB(0.58, 0.63, 0.70); scene.fog = new THREE.Fog(fogColor, 130, 620). Hmm Fog(color: ColorRepresentation) accepts Color ✓.

Water uFogColor same instance? sharing Color object between fog and uniform is fine.

Wait — does Fog color convert? Color set via setRGB is already working space; fog uniform passes through as-is ✓ consistent with water manual fog ✓ and sky horizon (same values) ✓.

Sky dome radius: 1500; camera.far 2000 ✓.

Clouds uTime drift ✓.

Now let me write sky material and dome mesh; mesh.frustumCulled = false? dome always contains camera; bounding sphere radius 1500 centered origin intersects frustum ✓ keep default.

Water mesh: position y 0; frustumCulled default.

Now let me re-verify that `#include <tonemapping_fragment>` works in WebGL2/GLSL1 with ShaderMaterial — yes, three prepends defines/functions regardless of material type (checked WebGLProgram: for fragment prefix, `parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : ''`, then ShaderChunk.tonemapping_pars_fragment, then getToneMappingFunction — these are in prefixFragment for all materials? prefixFragment for RawShaderMaterial is different (minimal); for ShaderMaterial full prefix ✓. Our material is ShaderMaterial ✓.

colorspace: prefixFragment includes ShaderChunk.colorspace_pars_fragment? and getTexelEncodingFunction('linearToOutputTexel', parameters.outputColorSpace)? I believe yes for all ShaderMaterials. ✓ standard pattern used in many examples.

Now — also `uniform vec3 cameraPosition;` is auto-declared in vertex+fragment for ShaderMaterial? cameraPosition is declared in both? in three, `uniform vec3 cameraPosition;` is prepended in both vertex and fragment prefix ✓.

modelMatrix, viewMatrix, projectionMatrix, normalMatrix, cameraPosition ✓.

Now water vertex shader needs uniforms uTime declared; fragment declares its own.

Write generator function for the vertex shader:

const vertexShader = /* glsl */ `
uniform float uTime;
varying vec3 vWorld;
varying vec3 vNrm;
varying float vH;
void main() {
  vec2 p = position.xz;
  vec3 disp = vec3(0.0);
  vec3 T = vec3(1.0, 0.0, 0.0);
  vec3 B = vec3(0.0, 0.0, 1.0);
  ${waveGLSL}
  vec3 displaced = position + disp;
  vWorld = (modelMatrix * vec4(displaced, 1.0)).xyz;
  vNrm = normalize(cross(B, T));
  vH = disp.y / ${sumAmp.toFixed(4)};
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
}
`;

waveGLSL built from WAVES.

sumAmp = WAVES.reduce((s,w)=>s+w.amp,0) = 0.91.

Now assemble fragment with SKY_GLSL string.

const GLSL_COMMON = `
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uZenith;
uniform vec3 uHorizon;
vec3 skyColor(vec3 d) {
  float h = clamp(d.y, 0.0, 1.0);
  vec3 col = mix(uHorizon, uZenith, pow(h, 0.55));
  float s = max(dot(d, uSunDir), 0.0);
  col += uSunColor * (pow(s, 6.0) * 0.16 + pow(s, 42.0) * 0.30);
  return col;
}
`;

Sky fragment:

const skyFrag = `
${GLSL_COMMON}
uniform float uTime;
varying vec3 vWorld;
float hash21(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}
float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
float fbm(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  for (int i = 0; i < 4; i++) {
    v += a * vnoise(p);
    p = p * 2.13 + 17.3;
    a *= 0.5;
  }
  return v;
}
void main() {
  vec3 d = normalize(vWorld - cameraPosition);
  vec3 col;
  if (d.y >= 0.0) {
    col = skyColor(d);
    if (d.y > 0.015) {
      vec2 cp = d.xz / (d.y + 0.18);
      float n = fbm(cp * 0.16 + vec2(uTime * 0.010, uTime * 0.004));
      float n2 = fbm(cp * 0.05 - vec2(uTime * 0.006, 0.0));
      float cov = smoothstep(0.55, 0.85, n * 0.62 + n2 * 0.55);
      float fade = smoothstep(0.015, 0.14, d.y);
      vec3 cc = mix(vec3(0.72, 0.75, 0.81), vec3(1.05, 0.99, 0.92), smoothstep(0.45, 0.9, n));
      float s = max(dot(d, uSunDir), 0.0);
      cc += uSunColor * pow(s, 10.0) * 0.4;
      col = mix(col, cc, cov * fade * 0.8);
    }
  } else {
    col = uHorizon * mix(1.0, 0.8, clamp(-d.y * 4.0, 0.0, 1.0));
  }
  float sd = dot(d, uSunDir);
  col += uSunColor * smoothstep(0.99988, 0.99996, sd) * 9.0;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

Water fragment with sampleIsland etc.

Check `if (d.y > 0.015)` inside — fine.

Now sky vertex:

const skyVert = `
varying vec3 vWorld;
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;

Now — one risk: `#include <tonemapping_fragment>` chunk is `gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );` guarded by `#if defined( TONE_MAPPING )`. ✓ and colorspace_fragment: `gl_FragColor = linearToOutputTexel( gl_FragColor );` ✓.

All set. Also confirm that renderer.toneMapping affects standard materials too ✓.

Potential concern: sun disc visible through clouds? Disc added after clouds ✓ fine.

Boat: sailMat with flatShading? no.

Now let me write it all out. Also include `const UP = new THREE.Vector3(0,1,0); const XA = new THREE.Vector3(1,0,0);`.

updateLeaves():

function updateLeaves(): void {
  const t = waveTime;
  for (let i = 0; i < leafRecs.length; i++) {
    const r = leafRecs[i];
    const swayP = Math.sin(t * r.speed + r.phase) * 0.06 + Math.sin(t * r.speed * 2.63 + r.phase * 1.7) * 0.025;
    const swayY = Math.sin(t * r.speed * 0.8 + r.phase * 2.3) * 0.05;
    _qy.setFromAxisAngle(UP, r.yaw + swayY);
    _qx.setFromAxisAngle(XA, r.tilt + swayP);
    _q.multiplyQuaternions(_qy, _qx);
    _v.set(r.px, r.py, r.pz);
    _s.setScalar(r.scale);
    _m.compose(_v, _q, _s);
    leaves.setMatrixAt(i, _m);
  }
  leaves.instanceMatrix.needsUpdate = true;
}

Call updateLeaves() once after creation (before first render) ✓ or let first frame do it; call anyway.

setColorAt loop after creation:

const lc = new THREE.Color();
for i: const rr = hash2(i*3+11, i*17+5); lc.setHSL(0.26 + rr*0.07, 0.5, 0.30 + hash2(i*7+2, i*5+9)*0.12); leaves.setColorAt(i, lc);
if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;

Material color white so instanceColor shows ✓.

Now island color loop details:

const posAttr = geo.getAttribute('position') as THREE.BufferAttribute;
const nrmAttr = geo.getAttribute('normal') as THREE.BufferAttribute;
const colors = new Float32Array(posAttr.count * 3);
const cSand = new THREE.Color(0.62, 0.55, 0.38);
const cWet = new THREE.Color(0.35, 0.32, 0.26);
const cGrass = new THREE.Color(0.10, 0.28, 0.09);
const cDry = new THREE.Color(0.30, 0.33, 0.10);
const cRock = new THREE.Color(0.28, 0.26, 0.24);
const tmp = new THREE.Color();
const tmp2 = new THREE.Color();
for (let i = 0; i < posAttr.count; i++) {
  const x = posAttr.getX(i), y = posAttr.getY(i), z = posAttr.getZ(i);
  const ny = nrmAttr.getY(i);
  tmp.copy(cSand);
  tmp.lerp(cWet, (1 - sstep(-0.6, 0.5, y)) * 0.85);
  const gw = sstep(0.9, 2.4, y) * (1 - sstep(6.8, 8.8, y));
  tmp2.copy(cGrass).lerp(cDry, fbm2(x * 0.35 + 40.0, z * 0.35 + 9.0));
  tmp.lerp(tmp2, gw);
  const steep = 1 - sstep(0.55, 0.8, ny);
  const rockW = Math.max(steep, sstep(7.4, 9.4, y)) * 0.85;
  tmp.lerp(cRock, rockW);
  const m = 0.82 + 0.36 * fbm2(x * 0.8 + 31.7, z * 0.8 + 17.3);
  colors[i*3] = tmp.r * m; colors[i*3+1] = tmp.g * m; colors[i*3+2] = tmp.b * m;
}
geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));

Note: cGrass etc are linear-ish values — Color constructor with 3 args sets RGB directly (working space) ✓.

Wait: `new THREE.Color(0.62, 0.55, 0.38)` — constructor(r,g,b) calls setRGB with ColorManagement.workingColorSpace ✓ linear.

But Color.lerp fine.

Hmm one issue: island plane 72 wide, but underwater part at corners y=−4.5 or so visible beyond water fog? Water covers everywhere (opaque, 440 wide) ✓ island underwater hidden ✓.

But island plane edges at r 36 (edge midpoints) y ≈ −4.2 with noise — hidden ✓.

Now water shader sampleIsland beyond ±36: clamps to edge value (≈ −4.2 deep → deep color ✓).

Also verify boat isn't placed on a random sandbar where islandHeight>0 poking through water — at (12,14): r=18.4: land = 9.2*(1−0.64)^1.35? u=r/23=0.8 → u²=0.64 → land = 9.2*0.36^1.35 = 9.2*0.253=2.33; sea 0 (r<19); noise ±0.9 → island height at boat position could be up to ~2.9 > 0! Wait — that means the terrain is above water surface at the boat location?! Land extends to r=23 (land→0 at 23). Boat at r 18.4 → land ~2.3 — boat would be on top of island slope, not in water!!

Recompute: shoreline where land+noise = 0 → r ≈ 22-24 typically. So boat at r=18.4 is inland! Requirement: boat floats at about (12, 0, 14) in ocean beside island. Hmm requirement says island 30-50 across centered at origin; point (12,14) is r=18.4 — inside a 40+ diameter island! Contradiction: island 30-50 across → radius 15-25; boat at r 18.4 would be inside unless island is smaller side. Island 30 across → radius 15: boat r 18.4 is outside ✓ but "30-50 across" — 30 is allowed ("about 30 to 50 units across"). To be safe make island radius ~15-16 (across ~30-32), shoreline at r ~15-17 with noise. Then boat at r 18.4 in water, ~2-3 units from shore ✓ nice composition.

Rescale: land = 9.2 * pow(max(0, 1 − (r/15.5)²), 1.3)? Across 31 ✓. At r=18.4: land 0; sea = −4.5*sstep(12, 30, 18.4)= −4.5*sstep: t=(6.4/18)=0.356→smooth 0.318→ −1.43; noise amp: nAmp = 2.4*sstep(−6, 0.5, −1.43)= t=0.70→0.784→ 1.88*? noise (fbm−0.5)*2*1.88 ∈ [−1.88, +1.66]. At boat: h = −1.43 + max +1.66 → could be +0.2?! Sandbar under boat again. Hmm noise too strong relative to sea slope. Reduce noise near shore: scale nAmp by sstep(−6, 0.5, land)? Let me define noise amplitude only over land region and gentle near shore:

nAmp = 2.2 * sstep(-3.0, 1.5, land) — noise only where land > −3? land is ≥0 always (we clamped with max(0,..))! so sstep(-3,1.5, land) with land ≥0: land=0 → t=0.667→0.74; land 2.3→1. So noise nearly uniform ±... doesn't taper at shoreline — same problem: noise added at r where land=0 shifts shoreline by ±(2.2*0.74/2)=±0.8 — shoreline wiggle r ±(0.8/slope). Slope at r=15: d/dr[9.2(1−(r/15.5)²)^1.3]: at r=15: (1−0.937)=0.063^1.3=0.026; derivative = 9.2*1.3*(0.063)^0.3*(−2*15/240.25)= 11.96*0.42*(−0.1249)= −0.627/unit. So ±0.8 noise → shoreline ±1.3 units. Boat at r 18.4: land 0, noise ±0.8, sea −1.43 → h ∈ [−2.2, −0.6] < 0 ✓ always underwater!

But wait — earlier I included sea in noise window; simplify: nAmp = 2.2 * sstep(−3.0, 1.5, land); land is ≥0 so sstep ∈ [0.74, 1]... noise ~1.6 amplitude everywhere on island and slightly beyond. Also add seabed noise? Keep small: total noise = (fbm−0.5)*2.2*sstep(−3,1.5,land)? Since land≥0, effectively 1.63-2.2 amplitude. Also apply to sea floor making dunes — fine, and boat location h = −1.43 ± 1.1 → max −0.33 <0 ✓.

Hmm but noise amplitude 1.6-2.2 gives terrain variation; peak 9.2 + 0.88? fbm−0.5 ∈ [−0.5, 0.44]; *2.2 → ±~1. Peak ~10.1 ✓.

Also island across: shoreline where 9.2(1−(r/15.5)²)^1.3 + noise = 0. With sea −4.5*sstep(12,30,r): at r=15.5 land=0, sea=−4.5*sstep(12,30,15.5)=t=0.194→smooth 0.10→ −0.45; noise ±1.1 → h ∈ [−1.55, +0.65] — possible small islets poking above water at r~15.5-17 where noise high? h>0 where noise >0.45+... (fbm−0.5)*2.2*nAmp: need fbm−0.5 > ~0.2 → fbm > 0.7: probability lowish (fbm mean 0.47). Occasional small rocks/islets near shore — actually attractive. Fine.

Boat at r 18.4: sea −1.43, noise max +1.1 → −0.33 ✓ safe.

Shallow water color: depth = −h ~0-2 near shore ✓.

Foam ring at ih ≈ 0.3±wob ✓ hugs shoreline ✓.

Beach: sand band y ∈ [−0.6, ~1.5]; slope 0.6/unit → beach width ~3.5 ✓.

Palm spots at r ≤ 16.5: check r=16.5: land 0, sea −4.5*sstep(12,30,16.5) = t=0.25→0.156→ −0.70; noise ±1.1 → h ∈ [−1.8, 0.4] — might be below 1.5 → fallback loop reduces r until h>1.4: r=15.5: land 0 + noise... hmm at r 15.5 land=0! Palm needs h>1.4: land must be ≥ ~1.5: land = 9.2(1−(r/15.5)²)^1.3 ≥ 1.5 → (1−u²)^1.3 ≥ 0.163 → 1−u² ≥ 0.247 → u² ≤ 0.753 → r ≤ 13.4. So palms at r ≤ ~13.4 (+noise). My radii [13.5, 10.5, 15.0, 9.0, 12.0, 16.5, 7.5] → fallback reduces: 13.5→13.0 land=9.2*(1−0.705)^1.3=9.2*0.227=2.09 + noise ≥1.4 mostly ✓ (if not, loop continues). Fine — loop handles.

But boat at (12,14) r=18.4 vs shoreline ~r 14-16: distance from boat to shore ~3-4 ✓

Island across ~30-34 ✓ within "about 30-50".

Peak ~9-10 ✓ (5-15 ✓).

Shadow box ±55 covers island + rocks (r 20) + boat (21) ✓.

Update island texture half-extent: 36 fine (covers island + near shore).

Water fog near 60: distance from camera to shore ~ 40-60 → slight fog ✓ fine.

Also recheck islandHeight sea smoothstep(12, 30, r): at r=36: −4.5 ✓.

Palm crown at H 3.6-5.3 above terrain; terrain at r~10: land ~5 → palm tops ~10 — comparable to peak, fine.

Rocks: place at radius 13-17: h may be underwater — rocks partially submerged near shoreline ✓ choose y = max(islandHeight, −0.3) − 0.1? place at h−0.15 with random sink. fine.

Now boat: at r 18.4 with wave height ±0.9 and island h ~ −1.4: boat draft small ✓ no ground contact ✓.

Wave heightAt at boat location includes all waves ✓.

Now — one more requirement check: "water surface ... at least 400 x 400 units, centered at origin" ✓ 440.

"crest-to-trough height approximately 0.5 to 2" ✓ 1.82 max (usually less in practice).

"normals from waves" ✓ analytic Gerstner normals.

"deep/shallow colors" ✓ via island depth. "Fresnel reflection of sky" ✓. "specular highlight from sun" ✓. "foam near crest or shore" ✓ both.

OK also check requirement "boat ... floats at about (12, 0, 14) and stays within 25 units of origin" ✓.

"island ... receives shadows" ✓.

"sun ... matching sky's sun direction" ✓ same SUN_DIR.

"camera ... exactly (35, 12, 35)" ✓.

Now let me write final code. Watch TS strict issues:

- `leaves.instanceColor` type InstancedBufferAttribute | null → guard.
- Curve getPoint returns Vector3 ✓.
- No unused imports.

Also `(window as any).__sun = sun;` etc.

Also double-check that `new THREE.Fog(color: Color, near, far)` typing accepts Color ✓.

Hemisphere light: new THREE.HemisphereLight(0x9db8d9, 0x5c5340, 0.75).

Add subtle AmbientLight(0x39435c, 0.5)? might wash out; use 0.25.

Also directional light target: sun.target.position.set(0,0,0); scene.add(sun.target).

Water is at y=0; island plane may Z-fight with water where intersection at shoreline? They intersect transversally (slope vs flat) — no z-fighting except exactly at waterline line where surfaces cross — intersection line fine (no coplanar). ✓

Sail geometry: PlaneGeometry(1,1,8,10) — positions will be overwritten entirely; compute bounding sphere after — needed for culling/shadow ✓ computeVertexNormals + geo.computeBoundingSphere() (renderer does lazily).

Shadows from DoubleSide sail: shadowSide default = BackSide? Material.shadowSide null → for DoubleSide material, shadow uses... fine.

Let me write sail builder:

function makeSail(fn: (u: number, v: number) => THREE.Vector3): THREE.BufferGeometry — maybe overengineered; just write two explicit loops.

Mainsail:
const mainGeo = new THREE.PlaneGeometry(1, 1, 8, 10);
{
 const uvA = mainGeo.getAttribute('uv') as THREE.BufferAttribute;
 const pA = mainGeo.getAttribute('position') as THREE.BufferAttribute;
 for (let i = 0; i < pA.count; i++) {
   const u = uvA.getX(i), v = uvA.getY(i);
   const chord = 1.75 * (1.0 - 0.86 * v);
   const y = 1.02 + v * 2.85;
   const z = 0.42 - u * chord;
   const x = 0.30 * Math.sin(Math.PI * Math.min(1, u * 1.12)) * (0.35 + 0.65 * (1 - v));
   pA.setXYZ(i, x, y, z);
 }
 pA.needsUpdate = true;
 mainGeo.computeVertexNormals();
}

Jib:
 similar: chord approach:
 z = 2.15 - u * 1.55 * (1 - 0.72 * v);
 y = 0.85 + v * 2.75;
 x = 0.16 * sin(π min(1, u*1.12)) * (0.4 + 0.6*(1−v));

Wait jib should billow forward (+z?) or same side (+x) as main: use +x ✓ (wind from right stern to left bow... consistent).

Hmm mainsail at z 0.42−u*chord: at v=0 chord 1.75 → z ∈ [0.42, −1.33]; jib z ∈ [2.15, 0.6] ✓ no overlap.

Boat group also add small tiller/seat? enough.

Also hull segments: CylinderGeometry(0.45, 0.72, 3.2, 18, 1, false) — open? closed with caps ✓ caps hidden inside anyway.

Rotate: hullGeo.rotateX(Math.PI / 2); — +Y→+Z: top radius 0.45 to +Z? rotateX(+π/2) maps +Y to +Z? Rx(π/2): (0,1,0) → (0, cos90*1 − sin90*0, sin90*1 + cos90*0) = (0, 0, 1) ✓ top→+Z ✓.

mesh.scale.set(1, 0.62, 1); position y 0.30.

Bow cone: ConeGeometry(0.45, 0.9, 18); coneGeo.rotateX(Math.PI/2) → tip at +Z? Cone tip at +Y → to +Z ✓. Base at −Y→−Z: base at z 2.05−0.45=1.6 ✓ matches hull bow end 1.6 ✓.

Cone base is open? ConeGeometry openEnded default false → base cap included ✓ fine (cap faces stern into hull).

Now hull color: deep red 0x99331f? or classic: hull white 0xe8e2d5 with red bottom? single material: choose warm teak? Let's do rich crimson 0xa03a28 roughness 0.5.

Deck wood 0xc19a6b; cabin 0xefe9dc; mast/boom 0x9a7a52.

Sail slightly emissive? add small emissive 0x1a1a14? no.

Rocks: 0x6f675c.

Trunks 0x8a6b4d.

Crown balls 0x6b4f33.

Leaf material: MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, side: THREE.DoubleSide }) with instance colors.

Now water — also add slight "sun glitter" via higher-frequency normal perturbation? skip.

I think design is complete. Let me write the code.

Also: `renderer.setAnimationLoop(tick);` — tick signature (time: number) — use clock instead; param unused → declare tick(): void and pass — setAnimationLoop accepts (time: number) => void; passing ()=>void fine.

Also handle visibility? no.

Another check — DataTexture with FloatType and RGBAFormat and NearestFilter: WebGL2 internal format RGBA32F ✓ sampling with nearest ✓ no extension needed for sampling (only for linear filtering / color rendering). ✓

Also set islandTex.generateMipmaps = false; (not needed for nearest).

Also `islandTex.wrapS = THREE.ClampToEdgeWrapping; islandTex.wrapT = THREE.ClampToEdgeWrapping;` default Clamp anyway ✓.

Also re-check the water shader `vNrm` — cross(B,T): with Gerstner, T,B as accumulated; verify sign convention produces upward normal on flat: T=(1,0,0), B=(0,0,1): cross(B,T) = B×T = (0,0,1)×(1,0,0) = (0*0−1*0, 1*1−0*0, 0*0−0*1) = (0,1,0) ✓.

Slope check: wave moving... fine.

Also boat pitch formula uses atan2(hF−hB, 3.4) — but pitch should also match visual normal; fine.

Also add small engine wake? skip.

Edge cases: `hash2` with negative inputs (Math.floor of negatives) — Math.imul handles negatives fine; XOR shifts OK. ✓

fbm2 uses vnoise2 with negatives ✓.

Now write final. Also ensure `const` order: WAVES before shaders.

Also expose heightAt with signature (x: number, z: number, t: number) => number.

Count lines — will be long (~700). Acceptable.

One more: requirement says ocean grid "at or below 256 x 256 segments" — PlaneGeometry(440, 440, 256, 256) ✓.

Vertex count 257² = 66049 — shader with 4 Gerstner waves fine.

Also `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))`.

Resize:
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

Now let me write the code in the final answer. Careful with GLSL strings: no backticks inside; `${}` only intentional.

Water fragment full:

const waterFrag = `
uniform float uTime;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uFoam;
uniform sampler2D uIsland;
uniform float uIslandHalf;
uniform float uTexSize;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying vec3 vWorld;
varying vec3 vNrm;
varying float vH;
${GLSL_COMMON}
float sampleIsland(vec2 xz) {
  vec2 uv = clamp((xz + uIslandHalf) / (2.0 * uIslandHalf), vec2(0.0), vec2(1.0));
  vec2 st = uv * (uTexSize - 1.0);
  vec2 f0 = floor(st);
  vec2 fr = st - f0;
  vec2 ts = vec2(1.0) / uTexSize;
  vec2 b = (f0 + 0.5) * ts;
  float h00 = texture2D(uIsland, b).r;
  float h10 = texture2D(uIsland, b + vec2(ts.x, 0.0)).r;
  float h01 = texture2D(uIsland, b + vec2(0.0, ts.y)).r;
  float h11 = texture2D(uIsland, b + ts).r;
  return mix(mix(h00, h10, fr.x), mix(h01, h11, fr.x), fr.y);
}
void main() {
  vec3 N = normalize(vNrm);
  vec3 toCam = cameraPosition - vWorld;
  float dist = length(toCam);
  vec3 V = toCam / dist;
  vec3 R = reflect(-V, N);
  R.y = max(R.y, 0.03);
  R = normalize(R);
  vec3 refl = skyColor(R);
  float ndv = max(dot(N, V), 0.0);
  float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);
  float ih = sampleIsland(vWorld.xz);
  float depth = -ih;
  float shallowW = 1.0 - smoothstep(0.25, 3.8, depth);
  vec3 body = mix(uDeep, uShallow, shallowW * 0.9);
  float crest = clamp(vH, -1.0, 1.0);
  body += uShallow * max(crest, 0.0) * 0.18;
  vec3 Hv = normalize(V + uSunDir);
  float nh = max(dot(N, Hv), 0.0);
  float spec = pow(nh, 420.0) * 6.0 + pow(nh, 48.0) * 0.5;
  vec3 col = mix(body, refl, fres);
  col += uSunColor * spec * (0.3 + 0.7 * fres);
  float wob = sin(uTime * 1.6 + vWorld.x * 0.7 + vWorld.z * 0.5) * 0.22
            + sin(uTime * 0.9 - vWorld.z * 1.2 + vWorld.x * 0.4) * 0.14;
  float e = ih - 0.30 - wob;
  float shore = exp(-e * e * 16.0);
  float pat = 0.55 + 0.45 * sin(vWorld.x * 2.1 + uTime * 2.2) * sin(vWorld.z * 1.7 - uTime * 1.6);
  float crestFoam = smoothstep(0.62, 0.95, crest);
  float foam = clamp(shore * (0.45 + 0.55 * pat) * 1.25 + crestFoam * crestFoam * 0.30 * pat, 0.0, 1.0);
  col = mix(col, uFoam, foam);
  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fogF);
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

GLSL_COMMON declares uSunDir uSunColor uZenith uHorizon — water uniforms must include these names ✓ shared uniform objects.

skyColor for R with R.y≥0.03 ✓.

Now sky material shares same uniform values for uSunDir etc (use same THREE objects) ✓.

skyUniforms = { uZenith: {value: zenith}, uHorizon: {value: horizon}, uSunDir: {value: SUN_DIR}, uSunColor: {value: SUN_COL}, uTime: {value: 0} };
waterUniforms = { uTime: {value: 0}, uSunDir: {value: SUN_DIR}, uSunColor: {value: SUN_COL}, uZenith: {value: zenith}, uHorizon: {value: horizon}, ... } — sharing same {value} objects? Can literally reuse same uniform objects: uSunDir: sunDirUniform, where sunDirUniform = { value: SUN_DIR }. Then update once. Let me make shared uniform objects: const uTimeU = { value: 0 }; etc. Then in tick update uTimeU.value.

Define:
const uTimeU: { value: number } = { value: 0 };
const uSunDirU = { value: SUN_DIR };
const uSunColorU = { value: new THREE.Color(1.0, 0.62, 0.35) };
const uZenithU = { value: new THREE.Color(0.13, 0.25, 0.47) };
const uHorizonU = { value: new THREE.Color(0.58, 0.63, 0.70) };

waterUniforms: { ..., uTime: uTimeU, uSunDir: uSunDirU, ... } — type: three's ShaderMaterial uniforms: { [uniform: string]: THREE.IUniform } — our objects conform.

Tick: uTimeU.value = waveTime; ✓ both materials share ✓.

Fog color for scene: new THREE.Color(0.58, 0.63, 0.70) — separate instance or reuse uHorizonU.value? scene.fog color instance separate is fine; or share uHorizonU.value instance — Fog uses color as uniform copy per frame? Fog uniform refreshed from fog.color per render — sharing OK. Let me create fogColor = uHorizonU.value? If someone mutates... fine. Create separate same-values.

Now — water specular: sun low ahead → glitter path ✓.

Also water needs `flatShading:false` default ✓.

Now boat update — expose boat: (window as any).__boat = boat.

Also requirement "meshes cast shadows" — traverse set castShadow true on all boat meshes ✓ (sails too).

I think ready to write. Also add `scene.add(camera)`? not needed.

Potential TS error: `new THREE.Fog(fogColor, 130, 620)` fogColor is Color ✓.

`renderer.outputColorSpace = THREE.SRGBColorSpace;` ✓ exists.

`THREE.PCFSoftShadowMap` ✓.

`new THREE.DataTexture(data, w, h, format, type)` — TS signature: constructor(data: BufferSource | null, width: number, height: number, format?: TextureFormat, type?: TextureDataType, ...). Float32Array ✓.

`geo.getAttribute('uv')` returns BufferAttribute | InterleavedBufferAttribute | GLBufferAttribute — cast to BufferAttribute ✓.

PlaneGeometry positions: setXYZ exists on BufferAttribute ✓.

Now palm trunk: TubeGeometry signature (path: Curve<...>, tubularSegments, radius, radialSegments, closed) ✓ CatmullRomCurve3 is Curve<Vector3> ✓.

InstancedMesh: new THREE.InstancedMesh(leafGeo, leafMat, leafRecs.length) ✓.

Now compute palm leaf elevations: e = 0.18 + rnd*0.95 → tilt = π/2 − e ∈ [0.44, 1.39]? π/2=1.571; e min 0.18 → tilt max 1.39 (leaf nearly horizontal); e max 1.13 → tilt 0.44 (upright) ✓.

Leaf scale variation.

Also make leaves longer near top? uniform.

Crown ball position: P + up*0.05.

Palm count 7 → leaves 56.

Now rocks: 9; positions: ang = i*2.4+0.9; rad = 13.5 + hash*4; y = islandHeight − 0.1; scale 0.35+hash*0.9; geometry shared DodecahedronGeometry(1,0); mesh per rock (shared geometry) with random rotation/scale; castShadow.

Also 2-3 rocks in shallow water further out? fine.

Now island texture loop and geometry loop — 150x150 island height calls + 128² texture + noise — fine.

Also add slight color to water deep based on view? no.

Final check on tonemapping exposure: 0.75; hemisphere 0.75; sun 3.2; island albedo mid → looks OK. Can't test; pick reasonable.

Actually with ACES + exposure 0.75, dir light intensity 3.2 warm — sand lit: albedo 0.6 * 3.2 * cos(incidence ~ sin11°≈0.19 vertical? low sun: N·L for flat sand = sin(11°)=0.19 → 0.6*3.2*0.19=0.36 *exposure... dim! Backlit low sun gives weak illumination on horizontal surfaces. Hmm — golden hour realism but scene might be dark. Increase sun intensity to 4.5 and hemisphere to 0.9? Horizontal sand: 0.6*4.5*0.19=0.51; plus hemi ~0.9*0.5=0.45 → ~0.9 linear pre-tonemap → ACES → ~0.75 bright ✓. Steep slopes facing sun brighter. OK: sun intensity 4.5, hemi 0.9, ambient 0.3, fill dir 0.6.

Water unaffected (custom) — glitter strong ✓.

Sails: backlit → shadow side toward camera; sail is thin DoubleSide — shadow side darker; fill light helps. Maybe give sails a slight emissive to fake translucency: emissive 0x co? MeshStandardMaterial emissive 0x332211 *? add emissive: new THREE.Color(0.25, 0.22, 0.18)? That lights uniformly — subtle fake subsurface ✓ use emissive 0x30281e intensity 1? Set emissive color (0.18,0.16,0.13). Nice.

OK write now. Also don't forget `(window as any).__island = island;` where island is the Mesh.

Also islandGroup maybe include palms/rocks? Expose island mesh; fine.

Another consideration: `boat.rotation.order = 'YXZ'` then rotation.set each frame ✓.

Also boat initial position set before first frame ✓.

Let me write out the leaf color: setHSL(0.26 + rr*0.07, 0.5, 0.30 + ...) — setHSL with default colorSpace... THREE.Color.setHSL(h, s, l, colorSpace = ColorManagement.workingColorSpace): default working → treated as linear values. HSL in linear space gives darker greens? HSL conversion computes sRGB-ish then... setHSL applies HSL→RGB conversion producing values in given colorSpace. If we say linear, result is a linear color that "looks" like that HSL in linear — slightly different perceptually but fine.

Alright — also potential warning: `THREE.WebGLRenderer: Texture marked for update but no image data found` — not our case.

Time to write the final answer code. Keep it organized with section comments.

Also — `const clock = new THREE.Clock();` getDelta first call large? First getDelta returns time since construction — small ✓.

Let me make sure no unused variables: check RAW mapping uses all; `steep`, `len` stored but unused in code — fine (object properties).

`WAVES.map` with typed params: (r: [number, number, number, number, number]) — destructure.

Writing now.

One subtle: in waveGLSL, variable name `om` for omega.

Also in water vertex: `position` attribute — plane rotated so position.xz horizontal ✓ y=0.

vH = disp.y / sumAmp ✓.

OK also note: PlaneGeometry(440,440,256,256).rotateX(−π/2): after rotation, position.y = 0 ✓ xz spans ±220 ✓.

Water mesh: `const ocean = new THREE.Mesh(oceanGeo, waterMat); ocean.frustumCulled = false;`? bounding sphere radius ~311 centered origin — frustum test cheap ✓ keep default true; but displaced vertices extend slightly beyond — sphere 311 covers (plane corner 311 + wave 1) fine ✓.

Also `scene.background = null` default black — dome covers ✓ but set scene.background = horizon color as fallback? set scene.background = fogColor for safety in case dome fails? Dome always covers. Set anyway: scene.background = new THREE.Color(0.58,0.63,0.70)? If dome is present, background invisible. Safe: set.

Hmm — scene.background Color renders clear color without tone mapping? Background color goes through... rendered with background pass that applies tone mapping? I believe background color is tone mapped in newer three. Irrelevant since dome covers.

Alright, also add subtle secondary sun "glitter boost": fine.

Final: write code.

function buildIslandTexture(): THREE.DataTexture { ... }

Also don't forget `(window as any).__leaves = leaves;`.

Boat shadow: sun shadow camera ±55 covers boat ✓.

Let me write boat materials and geometry concretely:

const hullMat = new THREE.MeshStandardMaterial({ color: 0xa63b25, roughness: 0.5, metalness: 0.05 });
const woodMat = new THREE.MeshStandardMaterial({ color: 0xc49a6c, roughness: 0.85 });
const whiteMat = new THREE.MeshStandardMaterial({ color: 0xefe8da, roughness: 0.7 });
const mastMat = new THREE.MeshStandardMaterial({ color: 0x8f6f4c, roughness: 0.8 });
const sailMat = new THREE.MeshStandardMaterial({ color: 0xf6f1e4, roughness: 0.9, side: THREE.DoubleSide, emissive: new THREE.Color(0.16, 0.145, 0.12) });

emissive param accepts Color ✓ (0.16,...) linear OK.

Meshes... then boat.traverse to set shadows.

Now write it all out. Also make sure `leafGeo` normal recompute after modification.

Also trunk: after taper, computeVertexNormals ✓.

Potential pitfall: TubeGeometry getPoint(t) — CatmullRomCurve3.getPoint(t, target) ✓.

Also curve type: new THREE.CatmullRomCurve3(pts) — pts is Vector3[] ✓.

Let me finalize numeric colors for island:
cSand (0.60, 0.53, 0.36) linear — sRGB-ish (0.80,0.76,0.63) bright sand ✓.
cWet (0.34, 0.31, 0.25).
cGrass (0.10, 0.27, 0.08).
cDry (0.29, 0.32, 0.10).
cRock (0.27, 0.25, 0.23).

OK write.

Also add `island.receiveShadow = true; island.castShadow = true;`.

Also palms: trunk meshes castShadow true receive true.

Rocks cast/receive.

Crown balls cast.

Water: no shadow.

Sails cast — with low sun, sail shadows on deck ✓ pretty.

Now — boat's initial yaw etc, defined before first updateBoat call in tick ✓.

Also expose after all built.

Also `__ocean.heightAt` — note: returns displacement at undisplaced (x,z) ✓.

Writing the final code block now. Careful with apostrophes in comments? fine inside template? Comments are outside template — plain JS comments fine.

Also re-check sky dome geometry segments: SphereGeometry(1500, 48, 24) ✓ within far 2000 (1500 + camera offset 51 < 2000 ✓; near 0.1).

Also confirm the boat is visible against water — red hull pops ✓.

Sun shadow with normalBias 0.7 might cause slight peter-panning on thin sails; OK.

Also `sun.shadow.camera.updateProjectionMatrix`? Auto-set via light? Set left/right etc then `sun.shadow.camera.updateProjectionMatrix()` needed? When setting shadow camera params before first render, three updates on shadow's first render? WebGLShadowMap calls shadow.updateMatrices(light) each frame which uses camera's projectionMatrix — is it recomputed? DirectionalLightShadow.updateMatrices calls camera.updateProjectionMatrix? Hmm: LightShadow.updateMatrices computes _projScreenMatrix etc but doesn't call updateProjectionMatrix on ortho camera after params change... actually in three, DirectionalLightShadow's camera is OrthographicCamera with defaults; when you change left/right you must call updateProjectionMatrix. But LightShadow.updateMatrices: `shadowCamera.updateProjectionMatrix()`? Let me recall... in WebGLShadowMap.render → shadow.updateMatrices(light): for DirectionalLightShadow, updateMatrices sets camera position/lookAt and calls... I think OrthographicCamera's projectionMatrix is updated in updateMatrices? Looking at three source LightShadow.updateMatrices: 

updateMatrices( light ) {
  const shadowCamera = this.camera; ...
  shadowCamera.updateMatrixWorld();
  _projScreenMatrix.multiplyMatrices( shadowCamera.projectionMatrix, shadowCamera.matrixWorldInverse );
  ...
}

Doesn't call updateProjectionMatrix. But DirectionalLightShadow? no override... hmm but many examples set shadow.camera.left etc without calling updateProjectionMatrix and it works — because OrthographicCamera constructor called updateProjectionMatrix once with initial params, and... changing left after wouldn't update. Wait actually I recall examples doing:

light.shadow.camera.left = -x; ... light.shadow.camera.updateProjectionMatrix? Some examples don't call... Actually WebGLShadowMap? hmm. To be safe, call sun.shadow.camera.updateProjectionMatrix() explicitly after setting params. Harmless.

OK. Also `sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.7;`.

Final code writing. Length OK.

One more idea for quality: add gentle vertex displacement noise ripple to water normals in fragment? skip — waves suffice.

Also horizon: water edge is fogged; sky horizon is fog color — seam minimal ✓.

Also `scene.fog` far 620 — irrelevant for dome (fog:false). ✓

Let me now write the answer.

Actually wait: sky dome material `fog: false` — ShaderMaterial default fog:false ✓ but scene.fog exists — ShaderMaterial ignores fog unless fog:true and chunks included ✓.

Standard materials (island etc) get fog ✓.

Also tone mapping chunk in sky dome: material.toneMapped default true ✓.

Also re-check `uTexSize` used as float: uniform value 128 → declared float; three sets 1f ✓.

Writing now. Also `const XAXIS = new THREE.Vector3(1, 0, 0);`

Also verify leafRecs pos: crown P from pts[pts.length−1] — Vector3; store px py pz (py = P.y − 0.12).

Also sway update loop is ~56 iterations * small trig — trivial.

Done thinking; write the code.

Also note: `interface LeafRec { px: number; py: number; pz: number; yaw: number; tilt: number; scale: number; phase: number; speed: number; }`

hash2 returns [0,1).

Palm generation:

const palmSpots: { x: number; z: number; y: number }[] = [];
const PR = [13.5, 10.5, 15.0, 9.0, 12.5, 16.0, 7.5];
const PA = [0.4, 1.55, 2.6, 3.7, 4.75, 5.65, 2.15];
for (let i = 0; i < PR.length; i++) {
  let r = PR[i];
  let x = Math.cos(PA[i]) * r, z = Math.sin(PA[i]) * r;
  let y = islandHeight(x, z);
  while (y < 1.4 && r > 3.0) { r -= 0.5; x = Math.cos(PA[i]) * r; z = Math.sin(PA[i]) * r; y = islandHeight(x, z); }
  palmSpots.push({ x, z, y });
}

7 palms ✓ (assume all find spots; worst case y might be <1.4 at r=3? land at r=3: 9.2*(1−0.0376)^1.3=8.8 ✓).

Trunks per palm:
const rndA = hash2(i * 17 + 3, i * 29 + 7);
const rndB = hash2(i * 41 + 11, i * 13 + 5);
const rndC = hash2(i * 7 + 23, i * 3 + 19);
const H = 3.6 + rndA * 1.8;
const leanA = rndB * Math.PI * 2;
const lean = 0.7 + rndC * 0.9;
const pts: THREE.Vector3[] = [];
for (let j = 0; j <= 4; j++) { const tt = j / 4; const off = lean * tt * tt; pts.push(new THREE.Vector3(s.x + Math.cos(leanA) * off, s.y - 0.25 + H * tt, s.z + Math.sin(leanA) * off)); }
const curve = new THREE.CatmullRomCurve3(pts);
const tubeGeo = new THREE.TubeGeometry(curve, 12, 0.17, 7, false);
Taper loop (12 tubular, 7 radial → ring 8):
const tp = tubeGeo.getAttribute('position') as THREE.BufferAttribute;
for (let ri = 0; ri <= 12; ri++) {
  const t = ri / 12;
  const c = curve.getPoint(t);
  const scl = (1 - 0.45 * t) * (1 + 0.09 * Math.sin(ri * 2.2));
  for (let j = 0; j <= 7; j++) {
    const idx = ri * 8 + j;
    const vx = tp.getX(idx) - c.x, vy = tp.getY(idx) - c.y, vz = tp.getZ(idx) - c.z;
    tp.setXYZ(idx, c.x + vx * scl, c.y + vy * scl, c.z + vz * scl);
  }
}
tp.needsUpdate = true; tubeGeo.computeVertexNormals();
const trunk = new THREE.Mesh(tubeGeo, trunkMat); shadows; scene.add.

Crown: const top = pts[4]; crown ball sphere at top+(0,0.02,0)? place at curve end: const crown = curve.getPoint(1) ≈ pts[4]. Add mesh.

Leaves: for k 0..7: yaw = rndA*6.28 + k*(Math.PI*2/8) + (hash2(i*31+k, k*7+i) − 0.5)*0.35; e = 0.18 + hash2(i*11+k*3, k*17+5)*0.95; tilt = Math.PI/2 − e; scale = 0.8 + hash2(i*5+k, k*23+7)*0.5; phase, speed from hash.
push rec { px: top.x, py: top.y − 0.1, pz: top.z, ... }.

56 recs ✓.

OK writing final answer now. Also add scene.add for everything.

Boat: verify boat is in water not on sandbar: islandHeight(12,14): r=18.44: land = 0 (r>15.5); sea = −4.5*sstep(12,30,18.44): t=(6.44/18)=0.358→ smooth 0.316 → −1.42; noise amp 2.2*sstep(−3,1.5, land=0): t=3/4.5=0.667→smooth 0.741→1.63; noise=(fbm−0.5)*2*1.63 ∈ [−1.63, 1.43] → h ∈ [−3.05, 0.01]. Ouch — upper bound +0.01: possible sandbar exactly at boat! fbm−0.5 = 0.25 needs fbm 0.75 — possible at specific point. Risk small but let me verify boat location island height... can't compute fbm mentally. Mitigate: add local depression? Alternative: reduce noise influence beyond r 15: multiply noise by sstep(−3,1.5,land) which uses land (0 beyond 15.5) → 0.74 factor still. Let me multiply noise by sstep(−1.0, 2.0, land + 1.2)? at land=0: sstep(−1,2,1.2)=0.407→ noise ≤ 2.2*0.407=0.9 → h ≤ −1.42+0.9=−0.52 ✓ safe. On land land≥2: full. Shoreline transition still wiggles a bit (land 0..2 zone gets 0.4..1 factor). Shoreline wiggle reduced: noise ±0.9 near shore → shoreline shift ±1.4 units ✓ still organic.

Final noise: nAmp = 2.3 * sstep(-1.0, 2.0, land + 1.2); wait at land=2: sstep(−1,2,3.2)=1 ✓; land=0 → 0.407*2.3=0.94 ✓.

h_boat ≤ −1.42 + 0.94*? (fbm−0.5)*2*nAmp: max (0.44)*2*0.94=0.83 → −0.59 ✓ underwater.

Also rocks at radius 13.5-17.5: fine.

Also foam ring uses actual island height ✓.

Also beach: with reduced noise amplitude, beach smoother ✓.

Peak: land at r0 = 9.2 + 0.44*2*2.3 ≈ 11.2 max; typical ~9.2+0 ≈ 9.2 ✓ within 5-15.

Great. Also island texture and island mesh use same function ✓.

Also check palm min height threshold 1.4 still reachable: land at r 13: 9.2*(1−0.705)^1.3: (0.295)^1.3 = e^{1.3 ln0.295}= e^{1.3*(−1.221)}=e^{−1.587}=0.204 → 1.88 + noise (land 1.88: nAmp=2.3*sstep(−1,2,3.08)=2.3 → ±1.0) → y ≥ 0.9?? at r13 y could be 0.9 <1.4 → loop decreases r ✓.

Alright. Also make sure fallback loop terminates and finds spot — worst case r→3 where land 8.8 ✓ always.

Now boat: also check drift range ±1.1: (13.1,15.1) r=20 → island height: sea −4.5*sstep(12,30,20)=t=0.444→0.463*? smooth(0.444)=0.444²(3−0.888)=0.197*2.112=0.416 → −1.87 + noise ≤0.83 → ≤ −1.04 ✓.

All good. Writing.

Also one more: `const sumAmp` used in shader string injection.

And verify boat heading yaw 2.35 rad: forward (sin 2.35, cos 2.35) = (0.711, −0.703) → pointing +x,−z — tangential ✓.

Also verify boat appears in front of island from camera (camera at (35,35) looking at origin): boat (12,14) is between camera and island ✓ foreground.

Writing final code.

Also minor: add `renderer.domElement.style.display = 'block';`.

Also expose `__sun`.

Also requirement: "DirectionalLight ... casting shadows (renderer.shadowMap.enabled, shadow camera covering island and boat)" ✓.

OK let me structure the file:

1. Imports
2. Renderer/scene/camera/fog
3. Sun/light constants
4. Noise and island height
5. Sky dome
6. Island texture
7. Water
8. Island mesh
9. Rocks
10. Palms and leaves
11. Boat
12. Exposes
13. Resize + loop

Careful: islandHeight used by island mesh, texture, palms, rocks.

Also let me re-verify skyColor horizon == fog color: uHorizon (0.58,0.63,0.70); water uFogColor same instance values ✓; scene.fog color same values ✓.

Water fog far 200 — hmm water between island (distance ~50-75) and 200 gets progressively fogged to horizon color: mid-distance water (100-150) noticeably hazed — looks like tropical haze ✓ acceptable, maybe too strong? smoothstep(60,200,120)=0.19; at 160: 0.63. Visible haze gradient — fine, adds depth.

OK write it now, final.

Also: `#include <tonemapping_fragment>` must come after gl_FragColor assignment ✓.

Also sky dome: `const skyMat = new THREE.ShaderMaterial({ uniforms: skyUniforms, vertexShader: skyVert, fragmentShader: skyFrag, side: THREE.BackSide, depthWrite: false });`

SkyUniforms needs uTime ✓ included.

Done — writing.

One last: also `new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' })`.

And pixel ratio min(dpr, 2).

Also water: `const oceanGeo = new THREE.PlaneGeometry(440, 440, 256, 256); oceanGeo.rotateX(-Math.PI / 2);`

Boat initial: boat.position.set(12, 0.1, 14); boat.rotation.order = 'YXZ';

Also expose __boat etc after construction.

Ready.

Wait, also need `leaves.computeBoundingSphere`? Set frustumCulled=false ✓.

Also instanceMatrix.setUsage(THREE.DynamicDrawUsage) ✓.

Now write the final code block.

Also strict mode: noUnusedLocals might be on? "tsc --strict" does not include noUnusedLocals (that's separate flag) — strict does not include noUnusedLocals/noUnusedParameters. So unused vars won't error. Still keep clean.

Double-check GLSL: in wave block using `p`, `disp`, `T`, `B`, `uTime` ✓ declared.

`vec2 D = vec2(...)` — 'D' fine in GLSL.

Fragment: variable name `e` for foam — fine (not reserved).

skyFrag `sd` declared twice? once inside cloud block (float s) and later `float sd = dot(...)` — different scopes/names ✓ (s and sd).

In water frag: `float e` fine.

sampleIsland uses uIslandHalf 36, uTexSize 128 ✓.

OK writing.

Also — potential division by zero: V = toCam/dist — dist>0 ✓.

Final answer below.