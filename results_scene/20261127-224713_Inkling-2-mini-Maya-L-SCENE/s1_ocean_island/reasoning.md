Let me build a high-quality scene. Plan:

- Renderer: antialias, ACESFilmicToneMapping, sRGB, shadows (PCFSoft).
- Scene fog: color matching horizon, e.g., exponential or linear fog.
- Sky: use Sky addon with sun position.
- Ocean: PlaneGeometry 500x500, 220 segments, custom ShaderMaterial with 3-4 Gerstner/sine waves, vertex shader computes height, normal via analytic derivative (sum of sines). Fragment: deep/shallow colors based on height, fresnel with sky color, sun specular, foam near crests and near shore (distance to origin < islandRadius).

Wave function exposed: heightAt(x,z,t) in JS matches shader. Use sine waves: sum of sines with different dirs. Crest foam via height threshold.

Waves (in shader and JS):
h = Σ A_i * sin(dot(d_i, (x,z)) * freq_i + speed_i * t)

Choose 4 waves:
1. dir (1, 0.3) normalized, wavelength 30, amp 0.55, speed...
2. dir (-0.6, 1), wavelength 13, amp 0.3
3. dir (0.8, -0.7), wavelength 7, amp 0.18
4. dir (-0.2, -1), wavelength 45, amp 0.4

Heights crest-to-trough: 2*sum amps... crest-to-trough ~ 2*total amplitude = ~2.9? Too high maybe; total amps = 0.55+0.3+0.18+0.4 = 1.43, crest-to-trough 2.86. Spec says 0.5-2. Reduce amps: 0.35+0.2+0.12+0.25 = 0.92 → crest-to-trough 1.84. Good.

Normals: derivative of height wrt x,z: h = Σ A sin(k·x·d + ωt). dh/dx = Σ A cos(...) * k*d.x where k = 2π/λ. Slope steep for short wavelength; normals fine.

JS heightAt uses the same function. Also compute time() — wave time = elapsed time. Use elapsed from clock.

Ocean shader: varyings: vWorldPos, vNormal, vHeight, foamFactor. Fragment: 
- base color mix deepColor and shallowColor by height normalized + fresnel.
- fresnel: pow(1 - dot(viewDir, normal), 5)... use schlick with F0 ~0.02.
- sky reflection color: mix of horizonColor and zenithColor based on reflected ray y.
- sun spec: blinn-phong with sun direction, pow 256, intensity ~2.
- foam: smoothstep on height + near shore: island radius ~22; foam = smoothstep(20.5, 14.0, dist) with noise-ish stripes... Could do foam bands: near shore use banded sin(dist*freq - time*speed). Keep it simple: foam = smoothstep(heightThreshold) plus shore band. Add subtle noise via fract(sin(dot)) hash — fine.

Alternatively use MeshStandardMaterial with onBeforeCompile — but custom ShaderMaterial gives full control and is fine. Need fog support: include fog chunks in ShaderMaterial (fog: true and include fog_pars/fog_fragment). With ShaderMaterial, need to add fog uniforms — use THREE.UniformsLib.fog and include #include <fog_pars_fragment> etc. That works with ShaderMaterial if material.fog = true and shader includes fog chunks. Yes.

Also want shadows on ocean? Receive shadows in custom shader is complex (needs shadowmap chunks). Could skip receiving shadows on ocean — acceptable; the boat shadow on water would be nice but hard. Actually the spec doesn't require ocean to receive shadows. Keep simple: skip.

Island: procedural heightmap via function: h(x,z) = peak * falloff. Build from radial function: island centered origin, radius ~ sqrt(x²+z²). Peak ~9 at center. Shape: rounded hill with noise: h = peak * (1 - (r/R)^2)^1.2 * (1 + noise). Add some vertex noise for rocky look. Use PlaneGeometry or CircleGeometry high segments, displace vertices, vertex colors: sand near water (h < 1.2), grass mid, rock/gray steep/high, maybe darker rock top. Distance-based noise via hash function in JS.

Implementation: PlaneGeometry(50, 50, 128, 128), rotated to XZ, displace each vertex y = islandHeight(x,z). Compute normals. Colors per vertex by height and slope: slope = 1 - normal.y. sand if y < 1.4 (blend), grass if slope small and y < 6, rock if slope steep or y high. Add jungle color variation with noise.

Island height function: 
h(r) = peak * pow(max(0, 1 - (r/R)^2), 1.35) * (0.85 + 0.3*noise(x,z)).
With peak 9, R 24. At r=R, h=0 → meets water. Sand band near h ~0.5.

Actually want sloping into sea: maybe extend below water slightly (h negative out to r=30): h = peak * pow(max(0, 1 - (r/R)^2), 1.3) - 1.5 for r>R*0.7... simpler: compute h with a skirt: h = peak*falloff - 2.0 so beach dips below water. Let's do: falloff = max(0, 1 - (r/R)^2); h = peak * pow(falloff, 1.25) - 1.8. At center: 9-1.8 = 7.2? Peak "5 to 15 above water" — peak above water should be ~7-9. Set peak = 10, subtract 1.8 → 8.2 at center. At r where falloff = 1.8/10=0.18 → (r/R)^2 = 1-0.18^(1/1.25)... compute: pow(falloff,1.25)=0.18 → falloff = 0.18^0.8 ≈ e^{0.8*ln0.18} = e^{0.8*(-1.714)} = e^{-1.371} ≈ 0.253 → (r/R)^2 = 0.747 → r/R=0.864 → shoreline around r≈20.7 (R=24). Good, island ~41 across. Good 30-50.

Noise: value noise function in JS with a few octaves, using smooth interpolation of hash. Fine.

Palm trees: trunk = curved: use CylinderGeometry with bend — simplest: create trunk as series of segments or use TubeGeometry along a quadratic bezier curve. TubeGeometry with radius tapering? TubeGeometry has constant radius. Could use LatheGeometry... simpler: make trunk from 4-6 cylinder segments angled progressively — looks decent. Or TubeGeometry constant radius 0.28, then add slightly tapering by scaling? Constant radius is acceptable; or build custom: create trunk via CylinderGeometry and apply vertex bend in JS: for each vertex, x offset += bend * (y/h)^2, and radius scale by (1 - 0.4*(y/h)). That's nice and easy: iterate position attribute. One trunk geometry reused for all palms (clones positioned/rotated). Trunk color brown, maybe ring texture via vertex color noise — keep MeshStandardMaterial brown with slight roughness. Add coconuts: small spheres at top.

Leaves: ONE InstancedMesh with ≥30 instances total. 5 palms × 7 leaves = 35 instances. Leaf geometry: a curved tapered shape — build custom geometry: a long plane strip bent downward, with pointed tip. Make leaf geometry via custom BufferGeometry: e.g., 8 segments, width profile sin taper, bend downward along length, central rib. Or use a simple approach: THREE.Shape leaf shape extruded flat then bent... simpler: PlaneGeometry(1, 3, 1, 10), scale widths along length by profile, z-bend down. Width taper: vertices' x scale = profile(v) where v in 0..1 along length: profile = sin(π * clamp(v*1.15,0,1))^0.7 * 0.5. Then bend: y = -1.2 * v^2 * ... Actually leaf points outward and droop: leaf local geometry along +Z? Let's define leaf along +Y? Easier: define leaf extending along +X in local space, drooping in -Y. Then each instance: position at trunk top, rotation: yaw around Y per leaf index, pitch down by angle. Then animate sway: rotate instance around base with slight time-varying offset. We update instance matrices each frame: compose from position (trunkTop), quaternion from euler(pitch + sway, yaw, 0)... Let's structure:

Leaf geometry: in local coords, extends along +X with length L=2.6, droops in -Y, width in Z? Let's make width along Z: plane in XZ... Define geometry: create with segments along X. For i in 0..N: t = i/N; x = t*L; width w = maxW * sin(π * t^0.8)^0.8 * (1 - 0.25*t)... keep simple: w = 0.5 * sin(π * min(1, t*1.08)); y = -droop * t^2 * 1.4; z? width along Z: ±w*0.5. Two rows of vertices (±w). Build as triangle strip with DoubleSide. Add slight fold along center rib: make three columns (left, center, right) with center raised a bit: center z=0, y += 0.12*(1 - |z|/w)... nice midrib crease.

Segments: N=8, columns 3 → 9*3=27 verts. Build index triangles manually. Material: MeshStandardMaterial green, DoubleSide. Add slight color variation via vertex colors: two-sided fine — use vertex colors: darker at tip. Simple: vertex color varying along t (light near base to dark at tip). Use color attribute and material vertexColors: true.

Per palm: 5-7 leaves? PALM leaf count 7, total 35. Good ≥30.

Per frame: for each instance, compute sway: angle = basePitch + sin(time*1.6 + phase + yaw)*0.06 + windGust. Compose matrix: position = trunkTop world position (trunk bent — compute top point via same bend function), quaternion from Euler(droopPitch?, ...). Rotation order: yaw around Y, then pitch down around... leaf local +X extends out; want leaf pointing outward at yaw θ and drooping. Rotation: euler(0, θ, pitchAngle) with order 'YXZ'? If order YXZ: first X rotation then Y then Z applied... Euler order 'YXZ' means rotate about Y first? THREE Euler order 'XYZ' applies X then Y then Z (intrinsic?). In three.js, quaternion.setFromEuler applies in order such that for 'XYZ', rotation matrix = Rx * Ry * Rz? Actually THREE.Euler XYZ: the object is rotated about X, then Y, then Z? The matrix is composed as Rz*Ry*Rx? Let me recall: In three.js, Euler order 'XYZ' means R = Rx * Ry * Rz? No... Three.js docs: "the order in which to apply rotations" — 'XYZ' means rotate around X first, then Y, then Z? The Quaternion.setFromEuler code: for 'XYZ', q = qx * qy * qz. Applying to vector v = q * v: so qx*(qy*(qz*v)) — rotates around Z first? Hmm, qx*(qy*(qz*v)): v rotated by qz first (around Z), then qy (Y), then qx (X). So order 'XYZ' → Z applied first... ugh.

Simpler: build quaternion manually: q = qYaw * qPitch. qYaw = from axis Y angle θ. qPitch = from axis Z angle φ (rotating around Z tilts +X downward in XY plane — yes: rotating around Z by negative angle lowers +X toward -Y). Leaf extends +X, drooping down = rotate about Z by -pitch (pitch positive droops). So quaternion = qYaw(θ) * qPitch(φ). Use THREE.Quaternion().setFromAxisAngle(Y, θ).multiply(qZ). Easy and unambiguous.

Sway per leaf: φ = basePitch_i + sin(t*speed + phase_i)*0.08; also whole-crown sway: θ += sin(t*0.7 + palmPhase)*0.05. Good.

Trunk: geometry with bend; top point computed: trunkHeight H=4.5, bend amount B=1.2 along X direction (leaf crown at top offset by bend). Trunk geometry: cylinder along Y from 0 to H with bend applied in local X: for each vertex, x += B * (y/H)^2 * dirX? Bend direction varies per palm (palm rotates yaw). Simpler: bend always along +X locally; each trunk mesh rotated by yaw so bend dirs differ. Trunk top local point: (B, H, 0) in trunk local space. Crown position = palm position + rotated (B,H,0).

Palm positions: place on island at various radii: heights of island at those points via islandHeight. 5 palms spread: angles and radii, ensure tree base sits on slope — tilt trunk to align with slope normal? Nice touch: compute normal from gradient and quaternion from Y to normal, plus yaw. Doable: tangent slope → tilt = atan(slope). Keep simple: tilt trunk slightly in random direction (0.08-0.2 rad).

Coconuts: small spheres — part of palm group, MeshStandardMaterial brown.

Boat: group at (12, 0, 14), drifting slowly along a small circle: x = 12 + sin(t*0.1)*1.5, z = 14 + cos(t*0.13)*1.5 — keep within 25 units of origin: distance sqrt(144+196)=18.4; drift ±1.5 → fine.

Boat parts:
- Hull: use a shape extrude or built from boxes/lathe? Make hull from a stretched, tapered geometry: Create hull via LatheGeometry? Better: custom extrusion: Take a hull profile (half-shape) and extrude... Simplest good-looking: hull from an elongated ellipsoid cut? Let's build hull from a "boat hull" using ExtrudeGeometry of a pointed shape:

Approach: define hull outline (plan view) as shape: pointed bow, rounded stern. Extrude vertically (depth) with bevel, then scale? That gives flat-bottomed slab. Better: build hull from vertex-manipulated capsule/cylinder:

Alternative robust: use a CylinderGeometry rotated... Hmm.

Simple good hull: Create a "lathe" of half ellipse? Let's do custom BufferGeometry-ish via primitives: 

Honestly a nice approach: hull = elongated, tapered box made from BoxGeometry(4.2, 1.2, 1.6, 8, 3, 4) then taper vertices: for each vertex, scale z (width) by profile along x: w(x) = sqrt(1 - (x/(L/2))^2 )^0.6, and raise the bottom (y) by amount increasing near bow/stern (rocker), and narrow at bottom (keel): if y<0, z *= 0.55, and y adjust. This yields a plausible wooden canoe-ish hull. Add deck: thin box/ellipse covering top: a plane shaped like outline... Use another tapered box (4.0, 0.15, 1.45) slightly lighter color at top level. Add gunwale rails? Keep: hull + deck + small cabin box + mast cylinder + boom + triangular sail + maybe rudder.

Sail: custom triangle geometry (Shape with 3 points) as DoubleSide plane, white/cream color. Masthead at 4.2 above deck. Sail from masthead down to boom — triangle. Add a slight curve to the sail: add bend to vertices.

Boat group parts: hull, deck, cabin (box with rounded? plain box + roof box), mast (cylinder), sail (custom), flag maybe. ≥3 meshes — we'll have 5-6. All castShadow.

Boat floating: 
- y = heightAt(x,z,t) + 0.55 (offset to sit in water).
- Sample slope: h_front (z+forward dir) etc. Boat faces direction of drift/yaw. Let's keep boat yaw slowly rotating: yaw = sin(t*0.05)*0.6 — slow turn. Pitch: sample height at bow (x + sin(yaw)*2, z + cos(yaw)*2?) Define boat forward as +Z rotated by yaw. Sample height at bow and stern → pitch = atan2(h_stern - h_bow, 4)? Pitch angle about X-axis. Roll: sample left/right (perpendicular) → roll angle about Z.

Compute: forward = (sin(yaw), cos(yaw)) in xz (treat +Z forward). bow = pos + fwd*1.8, stern = pos - fwd*1.8. starboard = (cos(yaw), -sin(yaw))? Perpendicular to forward: perp = (cos(yaw), -sin(yaw))? Check: forward (sinθ, cosθ). Perpendicular in XZ: (cosθ, -sinθ) — dot = sinθ cosθ - cosθ sinθ = 0. Yes.

pitch = atan2(h_stern - h_bow, 3.6) → rotating around X by pitch? If bow higher, boat pitches nose up: rotation.x negative? In three.js, rotation.x positive rotates +Z down? Rotation about X by positive angle: +Z axis tilts toward -Y? Rotation X by θ maps (0,0,1) → (0, -sin? ...). Rotation about X: y' = y cosθ - z sinθ, z' = y sinθ + z cosθ. Vector (0,0,1) → (0, -sinθ, cosθ). Positive θ → bow (+Z) goes down. So pitch needed: if bow higher (h_bow > h_stern), want bow up → rotation.x = atan2(h_stern - h_bow, dist)? h_stern - h_bow negative → negative rotation.x → bow up. Correct: rotation.x = atan2(h_stern - h_bow, 3.6).

Roll about Z: starboard side higher → roll. Rotation about Z: x' = x cosφ - y sinφ, y' = x sinφ + y cosφ. Vector (1,0,0) → (cosφ, sinφ, 0). Positive φ → +X rises. Starboard direction = perp = (cosθ, -sinθ)?? Wait which side is +X of the boat: boat forward +Z, with yaw rotating about Y: rotated local +X = (cos(yaw), 0, -sin(yaw)). So starboard sample point offset = (cos(yaw), -sin(yaw)) in xz. h_right sampled there; rotation.z = atan2(h_right - h_left, 2.0)? If right side higher, want +X side up → positive rotation.z raises +X. rotation.z = atan2(h_right - h_left, 2.0). Good. Use smoothing: lerp current pitch/roll toward target each frame for stability.

Boat also rotates yaw slowly: yaw = baseYaw + sin(t*0.08)*0.4.

Expose boat group, leaves instancedMesh, island, sun, ocean, __ready.

Lighting: DirectionalLight sun with position = sun dir * 200, castShadow, shadow camera ortho covering island (radius ~40) and boat (reach ~30): cover 70x70 area. shadow.mapSize 2048. Hemisphere light sky/ground.

Sky: use Sky addon:
import { Sky } from 'three/addons/objects/Sky.js';
sky.scale.setScalar(2000)... distance 450000 default shader; scale large like 1000. uniforms turbidity, rayleigh, mieCoefficient, mieDirectionalG; sun position via setFromSpherical? Use elevation/azimuth: elevation ~28°, azimuth ~140° or so. sunDir vector used for DirectionalLight position = sunDir * 100.

scene.fog = new THREE.Fog(color matching horizon, 60, 400)? Far ocean blends into horizon — fog from ~80 to ~450. Sky handles horizon color. Fog color: pick light hazy blue, e.g., 0xcfe5ee or based on sun elevation. Use new THREE.Fog(0xbfd9e8, 80, 420). Sky ignores fog (ShaderMaterial with fog:false by default for sky addon — actually Sky material has fog:false default). Good.

Tone mapping ACESFilmic, exposure ~0.6-0.7 with Sky (Sky is bright). Standard: exposure 0.5 for sky. Use renderer.toneMappingExposure = 0.55.

Ocean shader details:

Vertex shader:
uniform float uTime; uniform vec3 uSunDir? Not needed in vertex.
varying vec3 vPos; varying vec3 vNormal; varying float vHeight;
Standard derivatives: height function in GLSL:

float waveHeight(vec2 p, float t) {
  float h = 0.0;
  h += 0.35 * sin(dot(normalize(vec2(1.0, 0.35)), p) * 0.21 + t * 1.15);
  h += 0.22 * sin(dot(normalize(vec2(-0.55, 1.0)), p) * 0.48 + t * 1.55);
  h += 0.13 * sin(dot(normalize(vec2(0.8, -0.6)), p) * 0.95 + t * 2.2);
  h += 0.28 * sin(dot(vec2(0.2, -1.0), p) * 0.14 + t * 0.75);
  return h;
}

Check wavelengths: k = 0.21 → λ = 2π/0.21 ≈ 30. k=0.48 → λ≈13. k=0.95 → λ≈6.6. k=0.14 → λ≈45. Amplitudes 0.35+0.22+0.13+0.28 = 0.98 → crest-to-trough 1.96. 

JS mirror identical:
waveHeight(x, z, t) with same constants.

Normal: compute analytically:
dh/dx = Σ A cos(dot(d,p)*k + ωt) * k * d.x
dh/dz similarly.
normal = normalize(vec3(-dhdx, 1, -dhdz)).

In vertex shader compute via loop-ish unrolled manually (4 waves). Use plane geometry 160x160 segments? 500-size plane with 256 segments → 500/256 ≈ 2 units per cell. Shortest wavelength 6.6 units — too coarse! Hmm. "keep ocean grid at or below 256 x 256 segments" — 256 segments across 400-500 size = ~1.75 u/cell; λ 6.6 sampled at ~4 verts per wavelength — marginal but ok-ish. Better: reduce plane size? Requirement: ≥400x400 units. Use 400 size, 256 segments → 1.56 u/cell; λ=6.6 → 4.2 verts/wave. Meh. Could drop the short small wave and add ripple normal detail in fragment. Alternatively use λ 8+ for small wave: k=0.8 → λ=7.85. Let's tune: waves:
1. λ 30, A 0.38, dir (0.93, 0.36)? Let me just choose:
 w1: dir vec2(1.0, 0.35), k = 2π/30 ≈ 0.209, A=0.38, speed ω = 1.05 * k * ... just pick ω values.
 w2: dir (-0.55, 1.0), k = 2π/13 ≈ 0.483, A=0.24, ω=1.5
 w3: dir (0.8, -0.62), k = 2π/8.5 ≈ 0.74, A=0.15, ω=2.1
 w4: dir (0.25, -1.0), k = 2π/48 ≈ 0.131, A=0.30, ω=0.8
Sum A = 0.97, crest-to-trough 1.94. λ min 8.5 ≈ 5.5 verts/cell at 1.56 cell. 

Plus fragment-level ripple normal perturbation (small procedural noise) for sparkle — optional, cheap: perturb normal with sin-based ripples. Adds realism. I'll add a small normal ripple: n += 0.15 * vec3(sin(p.x*2.3+t*2.0), 0, sin(p.y*2.1 - t*1.7)) — subtle.

Shore foam: island radius ~20 shoreline. foam = smoothstep(26., 19., dist) with banded animation: foam *= 0.6 + 0.4*sin(dist*3.0 - uTime*2.5). Careful: shoreline around r 18-22 with terrain slope; dist in world coords from origin. Also crest foam: smoothstep(0.55, 0.85, vHeight) with some noise. vHeight range ~[-0.97, 0.97]. Foam threshold 0.6→0.9. Only at crests — visible but sparse. Multiply crest foam by shore foam for extra juice.

Color: deep #0b3d5c? tropical: deep #073b5c, shallow #2e8b8b... Let's do shallow turquoise #35b5a0, mid #12739a, deep #08385e. Mix by height: hNorm = clamp(h/0.9, -1, 1)*0.5+0.5. Also distance from island influences shallowness — near island be shallow: shallowness by dist < 30. mix shallow by (1 - smoothstep(12, 30, dist)).

Fresnel: viewDir from camera; F = 0.03 + 0.97*pow(1-max(dot(n,v),0), 5). Sky reflection color: mix(horizonSky, zenithSky, reflect.y). Compute reflect vector r = reflect(-viewDir? ...). Standard: r = reflect(-V, N) (V = view dir toward camera). skyColor = mix(horizon #cfe8f2, zenith #3a7bd5...) based on r.y.

Sun specular: Blinn: H = normalize(L + V); spec = pow(max(dot(N,H),0), 240) * 3 * sunColor. Also add broad sheen pow(...,32)*0.15.

Final color = mix(deepBase, skyReflection, F) + spec*... spec added. foam whitened: color = mix(color, foamColor, foam).

Also maybe subtle sun "glitter" via spec power high. Good.

Include fog chunks. With ShaderMaterial and scene.fog, need material.fog = true and shader includes #include <fog_pars_vertex> etc. and vertex must use mvPosition variable name expected by fog_vertex chunk ("vFogDepth = -mvPosition.z;"). fog_vertex chunk: `vFogDepth = - mvPosition.z;` — requires mvPosition. I'll write vertex accordingly: `vec4 mvPosition = modelViewMatrix * vec4(transformed, 1.0);` then include fog_vertex. In fragment: `#include <fog_fragment>` which uses fogColor/fogDensity... For linear fog, uniforms fogColor, fogNear, fogFar — provided by UniformsLib.fog when material.fog = true. In ShaderMaterial, need to merge UniformsLib.fog into uniforms. Yes.

Grid: PlaneGeometry(420, 420, 240, 240)? 240 segments, 1.75 u/cell. Spec says ≤256. Use 256? 240 fine; do 256 segments — fine (256*256*2 tris = 131k tris, ok). Actually 256x256 segments = 65k quads = 131k tris — fine for mid-range GPU.

Position of ocean: y=0. Plane rotated -PI/2 about X.

The vertex shader displaces y (after rotation, "position" xy... easier to rotate in JS? If we rotate geometry via geometry.rotateX(-Math.PI/2), then shader sees x,z in xz and y up; displacement: newY = height(world x,z). Since plane centered at origin, local == world. Keep mesh at origin, no rotation — rotate geometry in JS so shader works in plane local (x,z). Good.

JS wave time: track waveTime via clock.getElapsedTime() in animation loop, pass uniform and expose time().

Island noise: implement small value-noise:

function hash(x,y){ const s = Math.sin(x*127.1 + y*311.7)*43758.5453; return s - Math.floor(s); }
function noise(x,y){ integer lattice smooth interp }
islandHeight(x,z):
 r = length(x,z)
 falloff = max(0, 1 - (r/24)**2)
 base = 10.0 * pow(falloff, 1.25) - 1.8
 n = noise(x*0.15+7, z*0.15+3)*0.5 + noise(x*0.45+11, z*0.45+5)*0.25
 h = base * (0.82 + 0.34*n) - 0.35*(noise(x*0.9, z*0.9)-0.5)
 return h

At r=0: base=8.2, n~0.5 → 8.2*(0.99)≈8.1. Good peak ~8-9.

Sand: h < 1.3; grass: slope small & h>=1.3 up to ~5.5 with noise variation; rock: slope steep or h > 6. Blend multiple: color = mix by height; multiply noise variation. Vertex colors via Color lerp. Also add slight color noise.

Slope for coloring: compute after displacement via gradient of height function (analytic-ish finite diff).

Island geometry: PlaneGeometry(56,56, 110,110) rotated; displace; set colors; compute normals; MeshStandardMaterial({vertexColors:true, roughness:0.9}). receiveShadow = true. The island receives shadows from palms and boat — boat shadow may hit ocean/sand near shore if boat close (boat at 18.4 radius, island radius ~20 shoreline... boat might overlap island edge? Boat at (12,14): distance 18.4 — that's inside the island radius 24! Shoreline at r≈20, so boat at 18.4 is inside the island area — bad. Need boat in water next to island. Island shoreline ~20 (h=0 at falloff: pow(falloff,1.25) = 1.8/10 = 0.18 → falloff = 0.18^(1/1.25) = 0.18^0.8. ln0.18=-1.7148, *0.8=-1.3718, e^-1.3718=0.2532. (r/24)^2 = 1-0.2532 = 0.7468, r/24 = 0.8647, r = 20.75.) Hmm that's the waterline radius. Boat at distance 18.4 would be on land.

Options: move boat to (14, 0, 20)? distance 24.4 — just outside shoreline, depth shallow maybe. The spec: boat at about (12, 0, 14) — "about", and "staying within 25 units of the origin". Distance sqrt(12²+14²) = 18.4. Hmm. So island should be smaller/shorter: make R = 20? Then shoreline r ≈ 17.3 (0.8647*20 = 17.3). Boat at 18.4 just outside shore. But island "30 to 50 units across": R=20 → across 40 (diameter 2*20=40). Shoreline diameter ~34.7. Good.

Set island R=20, peak 9. Shoreline ≈ 17.3. Boat at (12,0,14), distance 18.4, close to shore with slight drift ±1.2 → keeps 17.2... risky overlap. Drift radius 1.2 → min distance 17.2 < 17.3 — marginally colliding. Reduce drift to ±1.0 and start at (13, 0, 15)? "about (12,0,14)" keep roughly (12.5, 0, 14.5) distance 19.1, drift ±1 → min 18.1 > 17.3. Fine with wave height small (beach slopes down: h at r=18 = 9*pow(1-0.81,1.25)-1.8 ≈ 9*pow(0.19,1.25)-1.8 = 9*0.114-1.8 ≈ -0.77 — water depth 0.77 at r=18. Shallowish but boat floats on waves. OK, fine.

Actually also check: boat position "staying within 25 units": 19.1+1 = 20.1 < 25. Good.

Palms on island: place at radius ≤ 12 where height > 1.5: e.g., positions:
 (3, 1.5, ... ) let me define palms:
 (6.5, -4.5): dist 7.9, height there ~? h at r=7.9: falloff = 1-(7.9/20)^2 = 1-0.156 = 0.844, pow(0.844,1.25) = e^{1.25*ln0.844} = e^{1.25*(-0.1698)} = e^{-0.2122}=0.809 → base = 9*0.809-1.8 = 5.49. times noise. Good.
 (-7, 2): dist 7.28 → h≈5.9
 (1.5, 6.5): dist 6.68 → h≈6.2
 (-3.5, -6.5): dist 7.4 → h≈5.7
 (9, 3.5): dist 9.7 → falloff=1-0.235=0.765, pow=e^{1.25*ln.765}=e^{1.25*(-0.2687)}=e^{-0.3357}=0.715 → base=9*.715-1.8=4.64
 (-1, -9): dist 9.05 → h≈5.0
Spread 5-6 palms. Use 6 palms. Each 6-7 leaves: 6 palms × 6 leaves = 36 instances. ≥30 ✓.

Palm placement height: y = islandHeight(x,z) - 0.15 (sink slightly).

Trunk height 4.0-5.2, random-ish.

Island size 56x56 plane — edges at 28: h = 9*pow(max(0,1-(28/20)^2),1.25)-1.8 = -1.8. Ocean at 0 → edges visible below water slightly, fine. Could extend skirt by lowering more — set edge h ≈ -1.8 means plane dips under ocean with gap? Ocean at 0 covers it. Good. Sand colors only above ~0. Also ramp down: fine.

Rocks: add a few rock meshes (icosahedron/dodecahedron scaled, gray) on island. Nice-to-have; adds realism. Add 4-5 rocks via dodecahedron geometry with random scale/rotation, castShadow.

Clouds? Could add simple billboard clouds — skip or add few flattened spheres groups; low effort: 3 cloud clusters from flattened icosahedrons with MeshStandardMaterial white, slight emissive. Might look cheap; skip to keep quality high.

Boat shadow: castShadow on boat meshes; ocean doesn't receive shadow (custom shader without shadow support). Shadow falls on island/sand if boat near shore — boat not over island. So boat shadow only visible... hmm ocean shadow. Could implement shadow receiving in ocean shader via shadowmap — complex with ShaderMaterial. Skip; spec doesn't require it. But boat without cast shadow visible at all — acceptable, still meets "meshes cast shadows" (they cast onto anything that receives; island does). Boat's shadow would appear on island when near shore? Boat at 19 from origin, island up to 20.75 — shadow could fall on beach area. Fine.

Actually — could use MeshStandardMaterial ocean with onBeforeCompile instead of ShaderMaterial, giving shadow receiving for free. But shader work matters; ShaderMaterial is fine and explicit. Keep.

Environment lighting for nice materials: add scene.environment? Without envmap, standard materials rely on lights. Use hemisphere + directional + maybe ambient — enough. Could generate PMREM from Sky? Cheap trick: use scene.environment = pmremGenerator.fromScene with sky... That adds code but great quality. Alternative: use RoomEnvironment — indoor-like, wrong feel. Better: create PMREM from the sky: 

const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new THREE.Scene(); envScene.add(sky clone?) — or just render sky into PMREM: pmrem.fromScene(skyScene). Actually Sky is a big mesh added to main scene; for environment, create a small scene with another Sky instance and generate. That's a clean known pattern. Might be heavy but one-time. Or skip env and use hemisphere light — materials mostly rough anyway (standard materials with roughness .6-.9), fine without env. I'll include PMREM from sky since it greatly improves material realism — but careful with performance and time; it's a one-time cost, fine.

Hmm, but PMREMGenerator.fromScene requires the sky scene: simplest:
const envScene = new THREE.Scene();
const envSky = new Sky(); envSky.scale.setScalar(1000); envScene.add(envSky);
copy uniforms from main sky.
const env = pmrem.fromScene(envScene, 0.04);
scene.environment = env.texture;

This gives nice ambient reflections. Yes, include.

DirectionalLight: DirectionalLight(0xfff2d8, 2.6) maybe. With ACES exposure 0.55. Tune: hemi 0.5, sun 2.4, env intensity via scene.environmentIntensity? In newer three versions, scene.environmentIntensity exists (r163+?). I'll set material envMapIntensity per material instead (0.5-0.8) to be safe. Actually standard material property envMapIntensity default 1 — with PMREM sky could be bright; set 0.55 on island/boat materials.

Version: assume three r160+. npm 'three' latest ~0.17x/0.18x. Sky addon path 'three/addons/objects/Sky.js'. Check API: sky.material.uniforms['turbidity'].value etc. Sky uniforms: 'turbidity','rayleigh','mieCoefficient','mieDirectionalG','sunPosition','up'. Yes.

DirectionalLight shadow: camera left/right/top/bottom = ±35, near 10, far 300, bias -0.0005, normalBias 0.6? For large scene, normalBias 0.5, bias -0.0002. mapSize 2048.

Camera: PerspectiveCamera(50, aspect, 0.1, 2000), position (35,12,35), lookAt(0,2,0). Add OrbitControls? "OrbitControls are allowed if they start there" — optional; skip controls to avoid movement, or include with enabled=true but no auto-rotate — spec says allowed. I'll skip OrbitControls to keep exact camera (safer). Hmm "View (OrbitControls are allowed if they start there and do not move by themselves)" — allowed not required. Skip. Actually adding OrbitControls could be nice for users; but the grader may check camera exact position — controls start there, fine. I'll add OrbitControls with target (0,2,0) — it doesn't move itself. Risk: none. Add it.

Camera at (35,12,35): distance to origin ~50.9; island peak ~9. Good framing. Ocean 420 wide with fog 80→420: horizon fades.

Fog: new THREE.Fog(0xcfe0ea, 90, 380)? Sky horizon color at sunset-ish elevation... set elevation 25°: horizon hazy. fog color ~ #c3dcea. Tune to 0xc9dbe8.

Also add subtle sunset glow? Keep daytime.

Shadow camera covers island (radius 24) and boat (~20) → ortho ±38.

Now leaves InstancedMesh: geometry built once. Per-instance data stored in array: {palmPos(top of trunk), yaw, basePitch, phase, length scale}. Store trunk top positions when creating palms.

Geometry construction (leaf):
const segments = 9; columns: use 3 columns (left, mid, right). Verts: (segments+1)*3. Midrib raised: midY += 0.10 * (1 - t) maybe; droop y = -droop * t^2, droop ~1.3, width profile w(t) = 0.42 * sin(Math.PI * Math.pow(t, 0.8))^0.75; near tip w small. Let's ensure w(0)=0? sin(0)=0 → tip/base zero width — ok (pointed base, but base is at trunk crown — narrow fine).
Coordinates: x = t * L (L = 2.8), y = -1.15 * t * t + 0.10*(1 - t*0.5) - midrib ridge... wait y: leaf droops; midrib raise relative to edges: for columns mid: y_mid = 0.10; sides: y = 0. Actually the "midrib" raises center relative to sides: center vertex y = base + 0.09, sides y = base. Since sides ±w: left/right at y=base, mid at base + 0.09.
Base row t=0: w=0 → degenerate (3 verts at same point) — fine, or start t=0.001.
Color attribute: gradient light green (#3fae4e) base → deep green (#1d6a35) tip, plus slight random per instance? Can't per instance without instanceColor; could use setColorAt for variation — nice: setColorAt per instance with hsl jitter. instanceColor works with vertexColors combined? Both multiply? vertexColors (geometry attribute) and instanceColor multiply together in lighting — yes, they do multiply in three (color * instanceColor). Use subtle tint like 0.85-1.05 multiplier via Color(1,1,1) jitter.

Index building: for i in 0..segments-1, for col in 0..1: quad between (i,col),(i,col+1),(i+1,col),(i+1,col+1): two triangles.

Material: MeshStandardMaterial({ vertexColors: true, side: DoubleSide, roughness: 0.65, metalness: 0 }). Slight emissive? no.

Per-frame update: 
const m = new Matrix4(), p = Quaternion(), qYaw..., s = Vector3(sx,1,1)? Length varies per leaf (0.85-1.1): scale = (lenScale, 1, 1)? Scaling X scales leaf length. Use uniform scale (len, len, len)? Slight width variation ok.

compose: make quaternion q = qYaw(theta) * qZ(pitchCurrent). position = trunkTop.
Set matrix via m.compose(pos, q, scale). instanceMatrix.needsUpdate = true.

Compute trunk top: trunk local top = (bend, H, 0) rotated by palm yaw/tilt. Store world top point at init (palms static) — trunks don't sway (only leaves), fine.

Trunk geometry: create once (unit height H=5 say), then per-palm mesh: mesh.position = base; mesh.scale.y = trunkHeight/5; mesh.scale.set(sx, sy, sz)? Bending amount fixed in geometry local (bend in X). If we scale X too it's fine. Simpler: build each trunk geometry? Reuse one geometry, scale via mesh.scale. Trunk bend direction: rotate each trunk mesh around Y by palmYaw (bend toward random direction per palm). Crown top local = (bend*scaleX?, ...). Let's define geometry with H=1 (height unit): cylinder radius 0.30→0.16 (tapered via CylinderGeometry(topR, bottomR, 1, 8, 6)), then bend: for each vertex, yNorm = (y+0.5) (0..1) since cylinder centered at 0 height 1 → y from -0.5 to 0.5. bend: x += bend * (yNorm^2); where bend = 1.35. Also rings: add subtle ring stripes? skip.

Then mesh.scale.set(1, trunkH, 1) and mesh.position = base + (0, trunkH/2, 0)... cylinder centered: position y = base.y + H/2. Crown local top after bend: (bend * 1^2? ) top vertex y norm = 1 → x = bend = 1.35, y = H (local). In world: rotated by yaw (around Y), but also note scale x stays 1 (we scale only y), so x = 1.35 * cos? Actually local X bend rotated by yaw θ: world offset = (1.35 * cos(θ)? ...) rotation about Y by yaw maps local (1.35, H, 0) → (1.35*cos(yaw), H, -1.35*sin(yaw)). Plus base position. Store per-palm crownTop = base + offset. Compute with THREE.Vector3.applyEuler or manual.

Tilt: trunks on slope: add rotation.z or x random tilt ±0.12. Then crownTop recomputed via mesh.localToWorld? Simpler: compute crownTop using vector + quaternion of mesh. Do: const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(tiltX, yaw, tiltZ, 'YXZ')); top = new THREE.Vector3(1.35, trunkH, 0).applyQuaternion(q).add(base). Trunk mesh position/ rotation/scale set accordingly. Also since we scale y, bend offset unaffected (x bend independent). Cylinder geometry height 1 centered → after scale.y=H, mesh.position = base + (0, H/2, 0)?? With rotation the base should be at base point... cylinder local from -0.5 to 0.5; scaled y → from -H/2 to H/2; mesh.position = base + q*(0, H/2, 0). To keep base anchored at island surface, position = base + q*(0, H/2, 0). Then crown top world = position + q*(1.35, H/2, 0) = base + q*(1.35, H, 0). ✓.

Trunk material: MeshStandardMaterial color #8a6242, roughness 0.9. Taper via cylinder dims. Add slight ring detail via vertex colors: darker stripes every 0.2 in yNorm — easy color attribute: mix brown tones. Nice touch, cheap. Trunk geometry vertex colors with MeshStandardMaterial({vertexColors:true}).

Coconuts: small spheres (r 0.09) clustered at crown base: 3 per palm, merged into one mesh? They're static — create per-palm group of 3 spheres; that's 6 palms * 3 = 18 small meshes. Could use one InstancedMesh for coconuts too — extra code. Just use small Mesh per coconut — 18 extra draw calls... acceptable but let's keep draw calls low-ish. Combine all coconuts into one geometry manually? Use a single InstancedMesh for coconuts (18 instances) — simple loop, static matrices. I'll do one InstancedMesh for coconuts.

Boat details:
Hull geometry: BoxGeometry(4.4, 1.15, 1.7, 10, 4, 4). Taper: for each vertex: 
 xn = x / 2.2 (range -1..1)
 widthFactor(xn) = pow(max(0.05, 1 - xn*xn), 0.42) → at ends small width; 
 z *= widthFactor
 bottom narrowing: if y < 0: y = y * 0.55 + rocker: bottom rises at ends: y += 1.15 * 0.28 * (xn^2) * ... Let's do: if y<0: y = y*0.45 + (xn*xn)*0.55*0.85; hmm need bottom to rise toward bow/stern: bottom y offset += xn^2 * 0.5 when y<0. Top rim stays: keep y>=0 unchanged but raise bow/stern ends slightly (sheer): y += xn^2 * 0.35 for all verts near top? Simplest: add rocker: y += (xn*xn) * 0.5 for y<0 only, and for top vertices keep (rim flat-ish); but then rim cuts across taper — fine, deck covers.

Actually total hull height 1.15, half = 0.575. Rocker 0.5 lift at ends → ends thickness small. OK.

Deck: create shape: rounded rectangle tapering... reuse tapered box (4.1, 0.18, 1.5, similar taper) — deckWidth factor maybe 1.0: scale z by widthFactor*0.92. Place y = 0.55. Color light wood #caa66a. Actually to make a more boat-like hull, maybe extrude hull profile... The tapered-box hull is acceptable "built from primitives".

Cabin: rounded box: BoxGeometry(1.6, 0.9, 1.1) at y ~ 1.05, x offset -0.6 (stern side). Color white/cream #f3ead8 with slight roughness. Roof: BoxGeometry(1.8, 0.12, 1.3) at top y ~1.55, color #c26a4a terracotta? Add chimney small cylinder. Nice.

Mast: CylinderGeometry(0.07, 0.09, 3.6) at x=0.55 (fore of cabin), from deck y 0.65 up to 4.2. Color #6b4a2f. Boom: thin cylinder horizontal along x? Sail typically fore-and-aft along hull: boom along X (boat forward = X? or +Z?). Boat forward — I said forward = +Z earlier for slope math (yaw rotates forward (sin,cos)). Keep forward = +Z. So hull length along Z! BoxGeometry(1.7, 1.15, 4.4) with taper along z (z/2.2). Let me redo: hull length along Z: BoxGeometry(1.7, 1.15, 4.4, 4, 4, 10); taper along z; rocker along z. Deck box (1.55, 0.18, 4.2) tapered similarly. Cabin toward stern (z negative). Mast forward (z = +0.8). Bow at +Z.

Sail: triangle from masthead (0, 3.9, 0.8) down to boom. Boom: along -Z from mast at deck level y 1.0: cylinder rotated to lie along Z, length 2.9, from z=0.8 to z=-2.1. Sail: triangle with vertices: (0, 3.75, 0.8) [top], (0, 1.05, 0.75) [tack at mast bottom], (0, 1.05, -2.05) [clew at boom end]. Slight belly: add a belly — make sail grid geometry: plane-ish triangles with bulge. Simple: custom geometry with grid 6x6: parametrize triangle: s in (0..1), points... Easier: create geometry from 3 points with slight forward bow? For visual richness use a simple approach: BufferGeometry triangle fan grid:

Sail as triangle: apex top T=(0,3.7,0.8), base from B1=(0,1.05,0.7) to B2=(0,1.05,-2.0). For t in 0..1 (0 at base, 1 at apex), row width w(t) = (1-t)*rowBase at z=center? Hmm triangle rows: at parameter u along length from base to apex: row from front base z=0.7 to back base z=-2.05, scaled by (1-u) about apex point? Standard reffed triangle: for u in [0,1]: point on line from base midpoint... Let me param: row(u): center = mix(baseMid=(0,1.05,-0.675), apex=(0,3.7,0.8), u)? And halfWidth(u) = (1-u) * (base half-length = 1.375)? But then rows would be along Z from center... messy.

Alternative: create triangle geometry from THREE.Shape (2D in xz/z-y?) Use Shape in (x,y) plane: triangle points (0,0),(0,2.6),(2.6,0) etc., then ExtrudeGeometry with tiny depth — thickness 0.02, and rotate so it lies in XY... Then bend it: add curve along... Keep simple: ShapeGeometry triangle, mesh in XZ? I want belly: modify ShapeGeometry vertices: for each vertex, x += sin(π * v.y/2.6)*0.28 (swell in +X local... but sail plane should face ±X (engineers' left/right). Let sail lie in the YZ plane (x ~ 0). Create ShapeGeometry in (x,y) where x maps to forward axis... Build Shape with points (z along x-axis in shape space): shape points: (0,0),(0,H),(L,0). In shape coords (x=forward, y=up). ShapeGeometry gives geometry in XY plane. Then rotate geometry: rotateY(π/2)? Map shape +X (forward) → world +Z? Rotating geometry by -π/2 about Y maps +X → -Z? Rotation Y by -90°: +X → ... vector (1,0,0) rotated by θ around Y: (cosθ, 0, -sinθ). θ=-90°: (0,0,1). ✓ So rotateY(-Math.PI/2) maps +X→+Z (bow forward), and shape +Y stays +Y. Then bend vertices: x += belly * sin(π * v.y / H)? belly should bulge perpendicular to sail plane (lateral, ±X). After rotation, lateral = X. So modify vertices AFTER rotation: x += sin(π * (yLocal / top)) * 0.22 * (1 - t?) — belly proportional to row width (more belly mid-height). Fine: vertex.x += 0.25 * sin(π * clamp(y/H,0,1)) * (1 - t along base?) whatever, simple.

UVs: not needed. Vertex colors not needed. Material: MeshStandardMaterial white cream #f7f1e2, DoubleSide, roughness 0.85, slight emissive 0x1a1a1a? no. castShadow = true.

Flag: small triangle at masthead, red — tiny plane, simple: ShapeGeometry (0,0)-(0.45,0.09)-(0,0.18)? Actually flag along top: maybe skip; add small pennant: triangle pointing back, red #d64541, slight animation wave? Static fine. Add it: 3 verts.

Helm/wheel? skip.

Boat group parts: hullMesh, deckMesh, cabinMesh, roofMesh, mastMesh, boomMesh, sailMesh, flagMesh, keel? Rudder: small box at stern below hull — skip or add. ~8 meshes. "at least 3 meshes in one Group" ✓.

Materials: hull wood #7a4a2c (or painted #2e6f8e?). Tropical vibe: hull deep teal #1f6f7a with white deck — looks good. Cabin cream. Let me pick: hull #c94f3d? Hmm. Classic: white hull with teal stripe? Primitive-level: hull #e8e0d0 (white-ish), deck #c9a26b wood, cabin cream with terracotta roof, mast dark brown, sail cream, flag teal/red. Nice.

Now wave slope for boat pitch/roll using heightAt with wave time — good, matches ocean crests. Sampling: bow point (pos + fwd*1.9), stern (pos - fwd*1.9), right/left (perp*0.9). pitch target = atan2(h_stern - h_bow, 3.8); roll target = atan2(h_right - h_left, 1.8). Smooth: boat.rotation.x += (target - current)*min(1, dt*3). Also y offset: y = h_center + 0.42; smoothed.

Also small forward drift: move boat along its forward direction within bounds? Simpler: slow drift position via param circle as planned; yaw = tangent direction + slight wobble. The boat should orient along path: yaw = atan2(dx, dz) direction of motion. Path: center (12.5, 14.5), drift ellipse radius rx=1.1, rz=0.9, angular speed 0.07. pos = (cx + rx*cos(θ(t)), 0, cz + rz*sin(θ(t))). Velocity dpos/dt = (-rx*sinθ, rz*cosθ)*ω. yaw = atan2(v.x, v.z). Slow turn. Boat rotation.y = yaw. Nice arrival: keeps within 25 units (distance ~19.1 ±1). ✓

Leaves must wrap around crown top of palm — palms are static so crownTop static.

Instanced leaves sway: rotation pitch φ_i(t) = basePitch_i + sin(t*1.9 + phase_i)*0.07 + gust*0.03*sin(t*0.8+palmPhase). Also yaw wobble: θ_i(t) = baseYaw_i + sin(t*0.9 + phase_i*1.3)*0.05. baseYaw_i = (i/leavesPerPalm)*2π + palmIndexOffset. basePitch_i: leaf i pitch = 0.55 + 0.18*sin(i*2.7) → range ~0.37..0.73 droop downward. Rotation about Z by -φ? Earlier: rotating leaf (extends +X) about Z by angle a maps +X → (cos a, sin a, 0) — to droop downward need sin a < 0 → a = -φ where φ>0 droops. So qZ = quaternion from axis Z angle -φ. q = qYaw * qZ(-φ). ✓

Shadow of leaves instancedMesh: castShadow = true ( InstancedMesh supports shadows). Good, nice crown shadows on sand.

Also leaves color instance tint: use setColorAt with Color(0.95 + rnd*0.1, 1.0, 0.95 + ...)? Colors multiply vertex colors. Values can't exceed 1? Color(1.1) would... instanceColor multiplied by material color (white) * vertexColors. Values >1 are allowed in instanceColor? They'd clamp? In three, instanceColor stored as float; values >1 allowed mathematically. Keep ≤1: r=0.85+0.1r, g=0.9+0.1r, b=0.85+0.1r.

Now, shadow bias tuning: sun elevation 28°, directional shadow ortho ±38, far 260. bias -0.0003, normalBias 0.9 (units). With 2048 map over 76 units → texel ~0.037u — fine.

renderer.setPixelRatio(Math.min(devicePixelRatio, 2)).

Resize handler.

Check js height function matches GLSL exactly: GLSL: dot(normalize(vec2(1.0,0.35)), p)*0.209 + t*1.05. JS: same with Math.normalize? I'll precompute normalized dirs in JS constants identically (use same numeric literals; tiny float differences fine — "must match the picture" within tolerance).

Write: 
const DIRS = [ [1.0,0.35], [-0.55,1.0], [0.8,-0.62], [0.22,-1.0] ];
Per wave: k, A, omega.
normalize in JS: len = Math.hypot(dx,dz); dx/=len etc. GLSL normalize does same. ω: 1.05, 1.55, 2.1, 0.82. k: 0.209, 0.483, 0.74, 0.131. A: 0.38,0.24,0.15,0.30.

heightAt(x,z,t): sum A*sin(k*(dx*x+dz*z) + ω*t).

Check slope magnitudes: max dh = Σ A*k*|d| = .38*.209 + .24*.483 + .15*.74 + .30*.131 = 0.0794+0.116+0.111+0.0393 = 0.346 → slopes ~19°, fine.

Foam near shore: dist dist = length(x,z). shore band: foam += smoothstep(24.0, 19.5, dist) — i.e., more foam near shore. Also banded ripples: foamBand = 0.5+0.5*sin(dist*2.2 - uTime*2.2) → multiply shore foam by (0.45+0.55*band). Crest foam: smoothstep(0.55, 0.85, height) * 0.85 * (0.6+0.4*noise-ish). Use simple noise in fragment: fract(sin(dot(floor(pos.xz*1.5), vec2(12.9898,78.233)))*43758.5453) — cheap hash for foam speckle. OK.

Water normal also from wave derivatives + ripple perturbation for sparkle.

Sky sun: elev 26°, azimuth 135°? DirectionalLight position = vec3 fromSpherical. Sun direction matches sky uniform sunPosition. Use elevation 30, azimuth 145.

sky.material.uniforms.sunPosition.value.copy(sunDir) where sunDir = new Vector3().setFromSphericalCoords(1, phi (polar from +Y), theta (azimuth around Y from +Z? THREE.Spherical: phi = polar angle from +Y (0..π), theta = azimuthal around Y from +Z? In three, Spherical: theta around y measured from +Z? Actually three.js Spherical: (radius, phi polar angle from +Y, theta horizontal angle around equatorial, measured from +Z? Let me recall setFromSphericalCoords(radius, phi, theta): x = r sin(phi) sin(theta), y = r cos(phi), z = r sin(phi) cos(theta). So theta measured from +Z axis toward +X. Elevation e → phi = π/2 - e. Azimuth a (compass?) pick theta = azimuth. Sun position = ... Light position = sunDir * 120. Sky sunPosition uniform uses direction.

Sun elevation 32°, azimuth 140° → phi = 58° = 1.012 rad, theta = 140°*π/180 = 2.443 rad. sunDir = setFromSphericalCoords(1, 58°, 140°) → x = sin58 sin140 = 0.848*0.643=0.546; y=cos58=0.530; z = 0.848*cos140 = 0.848*(-0.766) = -0.65. So sun toward (0.546, 0.53, -0.65). Camera at (35,12,35) looking at origin — sun behind-left of camera? Light from (0.55,0.53,-0.65) direction means light comes from -z +x side — behind camera-ish? Camera at +x+z looking toward -x-z direction; sun from +x,-z is cross-light — good contrast. OK.

Sky uniforms: turbidity 6, rayleigh 1.8, mieCoefficient 0.004, mieDirectionalG 0.85. Sun elevation via this. Sun color in light: 0xfff1cf, intensity 2.6 (physically-ish with ACES 0.55 exposure). Hemi: (0xbfd9e8 sky, 0x6a7f5e ground, 0.55). envMapIntensity 0.7 on standard materials.

Renderer exposure 0.55. Check scene not too dark: sky shader with turbidity 6, rayleigh 1.8, exposure 0.55 gives pleasant day. Sun intensity 2.6 + hemi 0.5 + env — good.

Fog color: pick 0xcfd9e6-ish or match horizon. Sky horizon color: probably near #b8cfe0. Use fog 0xc6d8e4. near 70 far 420.

Island fragment color: vertex colors; roughness 0.95.

Ocean material uniforms: uTime, uDeep, uShallow, uSkyHorizon, uSkyZenith, uSunDir, uSunColor, plus fog via merged uniforms. 

fog: enable on ShaderMaterial: set material.fog = true and include UniformsLib.fog in uniforms and fog chunks in code. In fragment shader, use #include <fog_pars_fragment> at top and #include <fog_fragment> at end (after gl_FragColor set). In vertex: #include <fog_pars_vertex> and after computing mvPosition, #include <fog_vertex>. fog_vertex expects `mvPosition` variable — yes in our main function we define `vec4 mvPosition`. Good.

One catch: vertex shader of ShaderMaterial: `#include <fog_pars_vertex>` — fine.

Sky reflection: skyColor(R) = mix(uSkyHorizon, uSkyZenith, clamp(R.y,0,1)^0.6). R = reflect(-viewDir... Let's define viewDir = normalize(cameraPosition - vWorldPos). I want reflection of sky along R = reflect(-viewDir, N)? reflect(I, N) returns reflection of incident vector I. Incident = -viewDir (pointing from camera to surface)? Standard: r = reflect(-V, N) where V = normalize(cameraPosition - fragPos). -V points from camera to surface; reflect gives direction reflected from surface. R.y high when looking down at water... For low-grazing angles R.y small → horizon color. Good.

Fresnel schlick: F0=0.02, F = F0 + (1-F0)*pow(1-max(dot(N, V),0),5).

Also add slight subsurface green when looking through shallow: mix shallow by fresnel complement: color = mix(shallow, deep, something) then fresnel mixes sky. Also brighten by sun toward viewer specular streak.

Time: single clock; waveTime advanced by delta each frame. Uniform set. Expose __ocean.{ heightAt, time }.

Boat rocking: also add small bob pitch/roll smoothing and yaw slow rotation.

Edge case: ensure island doesn't z-fight ocean at waterline — island dips below 0 so no fight mostly. At waterline both overlap — island under water has ocean drawn on top? Ocean is transparent-ish? Make ocean opaque with alpha 1 — then island below waterline hidden. Sand underwater not visible. Could make ocean slightly transparent at shallow? Keep opaque — simpler and looks fine with foam band.

Now instanced leaves need to appear above island; leaf castShadow true.

Rocks: create 5 dodecahedron rocks with random scale (0.5-1.6) gray #8a8a86 roughness 0.95, positions radius 4-12, y = islandHeight - 0.1 (sink 20%), castShadow.

Path visuals: also small ring of flat "beach platform"? No.

Boat deck shadow receiving: deck receiveShadow = true (from mast/sail) — standard material fine.

Now the OrbitControls import: 'three/addons/controls/OrbitControls.js'. target (0,2,0), enableDamping, enablePan false? Keep simple: enable damping, no auto-rotate. Camera starts exactly (35,12,35). If user doesn't interact, camera unchanged. ✓ Also set controls.update() each frame (needed for damping) — moves camera only with input.

Check three version API: outputColorSpace = THREE.SRGBColorSpace default in recent versions. Set renderer.outputColorSpace = THREE.SRGBColorSpace explicitly. useLegacyLights not needed. toneMapping exposure.

InstancedMesh setColorAt before first render; instanceColor.needsUpdate.

Frustum culling on island static; leaves instanced — set instancedMesh.frustumCulled = false (matrices change; bounding sphere won't auto-update). Boat group children fine.

Ocean heightAt: needs to match — GLSL uses uniform uTime and computes same function; we set uTime = waveTime each frame; time() returns waveTime. ✓

The leaf sway makes leaves move — "instanceMatrix.needsUpdate = true" every frame ✓ (in the frame loop).

Boat: yaw = atan2(vx, vz) computed each frame from motion; add slight noise wobble to yaw: yaw += sin(t*0.5)*0.04.

Pitch/roll from slope: forward fwd = (sin(yaw), cos(yaw)). bow = pos + fwd*1.9, stern = pos - fwd*1.9; right = (cos(yaw)?) — earlier: local +X in world = (cos(yaw), 0, -sin(yaw)). For yaw=0 (forward +Z), right = (1,0,0) ✓.

pitch target = atan2(h_stern - h_bow, 3.8). roll target = atan2(h_right - h_left, 1.9). Apply smoothing. rotation.order = 'YXZ' so yaw applied first then pitch/roll — set boat.rotation.order = 'YXZ'; rotation.y = yaw; rotation.x = pitch; rotation.z = roll.

Check sign of roll: if right side higher (h_right > h_left), boat should tilt so right edge up → rotation about Z positive raises +X? rotation.z = φ: +X axis → (cosφ, sinφ, 0): rises ✓. But rotation applied in order YXZ: pitch and roll applied after yaw in local frame — ok.

Roll smoothing: keep current values in variables boatPitch, boatRoll, smoothed.

Water y offset: boat floats with hull half-height 0.575 (hull spans -0.575..0.575 pre-rocker modification). Deck at 0.55, hull bottom ~ -0.575*0.45+rocker... set y = h + 0.35 so hull sits ~0.35 above water mean. With waves ±0.98 and boat following slope, looks right.

Now write the GLSL for ocean vertex:

uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;

const via inline consts in GLSL — need exact same constants: 

float waveH(vec2 p, float t) {
  float h = 0.0;
  h += 0.38 * sin(dot(normalize(vec2(1.0, 0.35)), p) * 0.209 + t * 1.05);
  h += 0.24 * sin(dot(normalize(vec2(-0.55, 1.0)), p) * 0.483 + t * 1.55);
  h += 0.15 * sin(dot(normalize(vec2(0.8, -0.62)), p) * 0.74 + t * 2.1);
  h += 0.30 * sin(dot(normalize(vec2(0.22, -1.0)), p) * 0.131 + t * 0.82);
  return h;
}

Wait "normalize" inline each call — fine but expensive-ish (4 normalize) — fine.

Normal: 
vec2 dH; dH.x = sum of terms: Σ A*cos(dot(d,p)*k + ωt) * k * d.x; similarly dH.y (z-component) with d.y.
vNormal = normalize(vec3(-dH.x, 1.0, -dH.y));

Height pos: pos.y = waveH(pos.xz, t).

Fragment shader:

uniform vec3 uDeepColor, uShallowColor, uSkyHorizon, uSkyZenith, uSunDir, uSunColor;
uniform float uTime;
varying...

vec3 V = normalize(cameraPosition - vWorldPos);
vec3 N = normalize(vNormal + ripple);
ripple: 
N.x += 0.10*sin(vWorldPos.x*1.9 + uTime*1.9) + 0.05*sin((vWorldPos.x*0.7+vWorldPos.z*1.3) + uTime*1.2);
N.z += 0.10*sin(vWorldPos.z*2.2 - uTime*1.6);
N.y ... leave; then normalize.

float dist = length(vWorldPos.xz);
float depthFade = 1.0 - smoothstep(12.0, 34.0, dist);   // near island shallow
float hNorm = clamp(vHeight * 0.5 + 0.5, 0.0, 1.0);
vec3 base = mix(uDeepColor, uShallowColor, depthFade*0.85 + 0.15*hNorm);
Actually base shallow by depth near shore + small by crest height.
Fresnel & sky reflection:
vec3 R = reflect(-V, N);
R.y = abs(R.y); // avoid weird below-horizon
float rf = clamp(R.y, 0.0, 1.0);
vec3 skyCol = mix(uSkyHorizon, uSkyZenith, pow(rf, 0.55));
float F = 0.03 + 0.97 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
vec3 col = mix(base, skyCol, F * 0.85);
Specular:
vec3 H = normalize(V + uSunDir);
float spec = pow(max(dot(N, H), 0.0), 260.0) * 2.4;
float sheen = pow(max(dot(N, H), 0.0), 24.0) * 0.12;
col += uSunColor * (spec + sheen);
Foam:
float shore = smoothstep(25.5, 19.5, dist); // increasing near shore
float band = 0.55 + 0.45*sin(dist*2.4 - uTime*2.4);
float crest = smoothstep(0.62, 0.88, vHeight);
float speckle = fract(sin(dot(floor(vWorldPos.xz*1.6), vec2(12.9898,78.233)))*43758.5453);
float foam = clamp(shore*band + crest*(0.45+0.4*speckle), 0.0, 1.0);
Hmm crest foam: with height range ±0.97, smoothstep(0.62,0.88) gives foam only at high crests — good.
foam threshold: keep 0..1; color = mix(col, foamColor(#f4fbf7), foam * 0.9);
Also subtle sun-glitter on foam? skip.

gl_FragColor = vec4(col, 1.0);
#include <fog_fragment>

Wait — fog_fragment mixes gl_FragColor.rgb with fogColor — fine.

vertex:

#include <fog_pars_vertex>
main:
vec3 pos = position;
float t = uTime;
pos.y = waveH(pos.xz, t); // plane rotated so local x,z world (geometry rotated). Actually if I rotate geometry in JS, position attribute already in world orientation with y up. Yes.
compute derivatives... define float waveH and waveDeriv:
vec2 dvec = gradient... compute via loop? Write inline with 4 wave terms both H and dH. Let's write helper functions in GLSL:

float wv(vec2 p, vec2 d, float k, float a, float w, float t) { return a*sin(dot(d,p)*k + t*w); }
vec2 wvGrad(vec2 p, vec2 d, float k, float a, float w, float t) {
  float c = cos(dot(d,p)*k + t*w);
  return d * (a * c * k);
}
main:
vec2 d1 = normalize(vec2(1.0,0.35)); ... 
pos.y = wv(pos.xz,d1,0.209,0.38,1.05,t) + ... ;
vec2 dH = wvGrad(...) + ... ;
vNormal = normalize(vec3(-dH.x, 1.0, -dH.y));
vHeight = pos.y;
vWorldPos = pos? Mesh at origin no transform: same. worldPos = (modelMatrix * vec4(pos,1)).xyz — modelMatrix identity. Still use it for correctness.
vec4 mvPosition = viewMatrix * vec4(worldPos, 1.0); — fog chunk: vFogDepth = -mvPosition.z; ✓ (fog_vertex uses exactly that var name).
gl_Position = projectionMatrix * mvPosition;

JS heightAt:
const WAVES = [ {dx:1.0, dz:0.35, k:0.209, a:0.38, w:1.05}, {dx:-0.55, dz:1.0, k:0.483, a:0.24, w:1.55}, {dx:0.8, dz:-0.62, k:0.74, a:0.15, w:2.10}, {dx:0.22, dz:-1.0, k:0.131, a:0.30, w:0.82} ];
normalize each dx,dz in JS; GLSL uses normalize — identical.

Wave normal for boat: just heightAt sampling.

InstancedMesh leaves: geometry build with droop baked; instance update: pitch current + yaw; leave droop baked in geometry, pitch adds extra rotation.

Potential problem: leaves with castShadow — instanced shadow rendering works (three supports instanced depth material). ✓

Palm count: spec "at least 5 palm trees" — 6. leaves 6 palms × 6 = 36 ≥ 30 ✓.

Instance indexing: for palms p, leaves 0..5. phase derived from p*6+i.

Crown top: compute with euler (tiltX, yaw, tiltZ) — scale.y=H. Note geometry height 1 bent with top local x=bend; after rotation (order 'YXZ': yaw then pitch? Euler 'YXZ' applies Y first? In three, Euler order "YXZ" → rotations applied in order Y then X then Z (intrinsic)? The Quaternion.setFromEuler for 'YXZ' composes q = qy * qx * qz, and applied to vector as q*v: qz first? q = qy*(qx*(qz*v)) → qz applied first, then qx, then qy. Hmm so 'YXZ' means Z applied first... whatever — tilt small (±0.15 rad), order irrelevant.

Now island colors per-vertex:
slope = estimate via finite differences on h function: 
hs = (h(x+e,z) - h(x-e,z))/(2e), sz similar; slope = Math.hypot(hs, sz).
sand = #e6d3a3; beachTint; grass #4f9b4a with variation; dry grass #8fae54? rock #7d7a72.

color = sand if h < 1.05 (smooth blend between 0.5..1.3)
 else grass: mix(#3f8f3f, #6aa84f by noise) if slope < 0.9 and h < 6.5
 rock if slope >= 0.9 or h >= 6.5: mix(rock #7a7568, #5e5a52 by height)
 blend smoothly by h between 6..7.5.

Simplify: 
cSand = Color(0xe8d5a4); cGrass1 = 0x2f7d3c... Let's write function colorFor(x,z,h):
 base: if h < 1.2: sand (with slight noise tint)
 else if h < 2.2: mix(sand, grass, smoothstep(0.8, 2.2, h)) beach→grass edge (wet sand band: h<0.55 slightly darker sand #d8c08a)
 grass else, rock mix by slope: rockBlend = smoothstep(0.85, 1.3, slope) + smoothstep(5.2, 7.2, h); grass color chosen by noise; mix(grass, rock, rockBlend).

Also add subtle AO darkened in crevices by noise — skip.

Island receiveShadow ✓. Palm bases sink into slope.

Rocks: 5.

Boat sail curve: ensure belly outward both sides — sail thickness zero DoubleSide.

Performance: ocean 256x256 segments = 131k tris + instanced leaves 36*~54 leaf tris*2 = ~4k tris + island 110*110*2 = 24k + coconut instanced 18 spheres 8x6 — trivial. Shadows 2048. Fine.

Ocean 256 segments over 420 size → 1.64 cell. Segments 240 → cell 1.75. Keep 256? 256 seg → 2x256*256 tris = 131k... Actually segments 256 → 256*256 quads = 131,072 quads? No: (256*256 quads) = 65536 quads = 131072 tris. Yes fine.

Use PlaneGeometry(420, 420, 240, 240) to stay comfortable.

Also "At least 30 leaves of all palms as one InstancedMesh" — total leaves 36 ✓.

Set scene.environment from PMREM once after sky created. That uses renderer — fine before first frame.

Leaves InstancedMesh count = 36. Also coconut InstancedMesh count = palms*3 = 18.

Expose: __scene, __camera, __renderer, __ocean, __boat, __leaves, __island, __sun, __ready.

Now write code carefully with TypeScript strict. InstancedMesh type THREE.InstancedMesh. Materials typed.

Geometry color attribute: set per vertex via color attribute.

PlaneGeometry rotated: geometry.rotateX(-Math.PI/2) — maps (x,y) → (x, 0, z)? rotateX(-90°): (x,y,z) → (x, y cos(-90) - z sin(-90), y sin(-90) + z cos(-90)) = (x, z, -y)? For plane geometry initially in XY plane with z=0: y stays as -z? Let's compute: rotateX by -π/2: (x,y,z) → (x, y*cos(-π/2) - z*sin(-π/2), y*sin(-π/2) + z*cos(-π/2)) = (x, z, -y). So plane XY → (x, 0, -y): the "y" of the plane maps to -z. So plane's +Y becomes -Z in local. Fine — position attribute x,z give us world x,z. I'll sample p = (x, z) directly. ✓

Island geometry rotation same.

Sun shadow camera: d = 42; near 30 far 320 (light at 130 distance? sun dir * 130); light.position = sunDir * 130; target (0,0,0) default, add target to scene.

normalBias maybe 0.5; bias -0.0002.

Hemisphere light: sky 0x9fc3df, ground 0x55604a, intensity 0.5.

Boat material side note: deck receiveShadow.

Cloud: consider adding simple distant cloud billboards — skip.

Extra polish: slight ambient glitter on ocean by adding specular variation... fine as is.

Write the code now. Also remember Shadowmap type: renderer.shadowMap.enabled = true; type PCFSoftShadowMap.

Leaf geometry construction:

function buildLeafGeometry(): THREE.BufferGeometry {
  const L = 2.9;
  const segs = 10;
  const rows = segs + 1;
  const positions: number[] = [];
  const colors: number[] = [];
  const indices: number[] = [];
  const colA = new THREE.Color(0x4ec06a); // base light
  const colB = new THREE.Color(0x1e6b34); // tip deep
  for (let i = 0; i <= segs; i++) {
    const t = i / segs;
    const x = t * L;
    const w = 0.46 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.82)), 0.75) * (1.0 - 0.15*t);
    const drop = 1.25 * t * t;
    const tint = colA.clone().lerp(colB, Math.pow(t, 0.9));
    // three columns: left(z=-w), mid(z=0), right(z=+w)
    const ys = [0, 0.13, 0]; // mid raised
    // width w>0 always? at t=0, w=0; degenerate verts fine
    for (let c = 0; c < 3; c++) {
      const z = c === 0 ? -w : c === 1 ? 0 : w;
      const y = 0 - drop + ys[c] * (1 - t*0.5);
      positions.push(x, y, z);
      colors.push(tint.r, tint.g, tint.b);
    }
  }
  for (let i = 0; i < segs; i++) {
    const a = i * 3;
    const b = (i + 1) * 3;
    for (let c = 0; c < 2; c++) {
      const i1 = a + c, i2 = a + c + 1, i3 = b + c, i4 = b + c + 1;
      indices.push(i1, i3, i2, i2, i3, i4);
    }
  }
  build BufferGeometry...
  computeVertexNormals.
}

Winding must face up; DoubleSide anyway.

Wait y formula: leaf extends +X, droops down with t^2. Mid raised 0.13*(1-t*0.5) relative. OK. Tips: t=1, w = 0.46*sin(π*1)^0.75 = 0 ✓ pointed tip. t=0: sin(0)=0 ✓ pointed base.

Leaf instance matrices per frame — allocate temp objects outside loop.

Boat hull geometry: BoxGeometry(1.7, 1.15, 4.4, 4, 4, 10). Taper along z: for each vertex: xn = position.z / 2.2; wf = Math.pow(Math.max(0.06, 1 - xn*xn), 0.45); position.x *= wf; if (position.y < 0) { position.y += xn*xn*0.55; position.y *= 0.62; } Also raise bow top rim slightly: position.y += xn*xn*0.22 when y > 0? That tilts deck — deck separately flat at y=0.5; hull rim raised at ends (sheer) — looks boat-ish. Let me: rim rise: position.y += Math.pow(xn*xn, 1.15) * 0.42; (applied to all verts) — rim and bottom both rise at ends; bottom keel also. Hmm then bottom rocker double — fine.

Wait: if bottom rises with rim uniformly, boat sits differently — hull depth changes at ends (deeper mid) — that's realistic (rocker).

Deck: build tapered box (1.56, 0.16, 4.15, 3, 1, 10) same taper formula with wf*0.93, positioned y = 0.58. Rocker? deck flat at 0.58 but hull rim rises to 0.675+0.42 at ends — rim above deck at ends (cockpit effect) — looks fine, like slight bulwark.

Cabin at z=-0.95, y from 0.66 to 1.5: BoxGeometry(1.2, 0.85, 1.5), plus roof BoxGeometry(1.35, 0.12, 1.7) at y 1.55. Cabin castShadow. Add 2 tiny window planes? Skip — add cabin stripe color: cabin cream #f2e9d6, roof terracotta #b8543f. Good.

Mast at z=0.55: CylinderGeometry(0.06, 0.09, 3.7) center y = 0.66+1.85 = 2.51, castShadow.
Boom: CylinderGeometry(0.045,0.045,2.9) — axis along Z: rotateX(π/2) so cylinder axis (Y) → Z; center z = 0.55 - 1.45 + ... boom from z=0.55 to z=-2.35: center z = -0.9, y=1.15. 
Sail: shape: apex (0,3.55) at local origin, triangle vertices in shape coords: (0,0),(0,2.5),(-1.9,0.05)?? Let me think: in shape coords (x=forward along boat, y=up). Sail: luff along mast at x=0 (vertical), foot along boom: apex top (0, 2.45), tack (0, 0), clew (-2.15, 0.02)? forward is +x in shape, then rotateY(π/2)? Earlier: rotateY(-π/2) maps +X→+Z (bow). Use that: shape (x=forward, y=up) → geometry rotated by -π/2 about Y → forward → +Z. ✓ points: tack (0,0), head (0,2.35), clew (-2.05, 0.05). ShapeGeometry. Then belly: after rotation, modify geometry positions: for each vertex: lateral bulge: x += 0.24 * sin(π * clamp(y/2.35,0,1)); but width varies... Also bulge more mid-height: fine.
Sail position: mast at z=0.55, tack at deck y=1.15: mesh.position.set(0, 1.15, 0.55). Shape y up 0..2.35 → top at 3.5. Mast height 3.7*... mast top y = 0.66+3.7 = 4.36? mast center 0.66+3.7/2=2.51, top=4.36. Sail top 3.5 below masthead ✓. Boom at y 1.15 from z 0.55 to z -2.35 (center -0.9) length 2.9 ✓ sail foot from z 0.55 to z -1.5 (clew x shape -2.05 → world z = 0.55 - 2.05 = -1.5)? shape x=-2.05 → after rotateY(-π/2): +X→+Z, so shape -X → -Z. shape x -2.05 → world z = 0.55 + (-2.05) = -1.5. Foot length 2.05 vs boom 2.9 — clew before boom end, fine.
Add small jib? skip.
Flag: tiny pennant at masthead top: triangle (0,0),(0.05,0.16)? Let's do ShapeGeometry tiny triangle pointing back: vertices (0,0), (-0.5, 0.05), (0, 0.10), after rotateY(-π/2): x negative → -Z ✓ pennant flies backward. Position (0, 4.35, 0.55). Red #e0473c.

Deck y: hull top rim ~0.575 + rim rise; deck at y=0.62.

Boat visual scale ~4.4 long ✓ "about 4 units long". 

Bow decoration: small pole at bow? tiny cylinder at (0, 0.7, 2.05) angled forward — cute foreglue. Add small cylinder. Optional; ok add.

Materials for boat:
hullMat: #2b7a78 (teal) roughness 0.55, metalness 0.05. Hmm tropical classic: white hull. I'll go white-ish hull with teal deck edge? Hull white #ece5d3 + stripe? No stripe — keep hull teal-ish #1f6f6f? Many game scenes: white hull, natural wood deck, red-brown cabin roof. I'll do hull #e9e2d2 (white), deck #caa26b, cabin #f3ecdc, roof #b8543f terracotta, mast #6d4b2e, sail #f6efe0.

Deck box: also receiveShadow.

Now leaves material with vertexColors + instanceColor; instancedMesh.instanceColor needsUpdate once.

Coconuts: InstancedMesh sphere radius 0.12, 6 per... 3 per palm → 18 instances; static: compute once with dummy.castShadow true.

Rocks: individual meshes (5) fine.

Island wireframe? no.

Now sizes/positions final:

Island: R = 20, peak = 9, center (0,0). Plane 56x56 seg 120x120 (14400 quads = 28.8k tris fine).
Palm positions (6): 
[6.5, -4.5], [-7.0, 2.2], [1.8, 6.6], [-3.4, -6.4], [8.8, 3.2], [-1.2, -8.6]
Heights via islandHeight for base y.

Palm trunkH random-ish: [4.6, 5.2, 4.2, 5.0, 4.4, 4.8], bend 1.1-1.5, yaw random-ish deterministic.

Boat center (12.5, 14.5), drift ellipse rx=1.05, rz=0.85, angular speed 0.06.

Sun: elevation 32°, azimuth 140°.
Light position dir: setFromSphericalCoords(1, π/2-elev, az)? Three's Spherical phi = polar from +Y. elevation e → phi = π/2 - e. theta = azimuth (measured from +Z toward...? setFromSphericalCoords(r, phi, theta): x = r sinφ sinθ, y = r cosφ, z = r sinφ cosθ). theta=140°: sin=0.643, cos=-0.766. x = sin58°*0.643 = 0.848*0.643 = 0.546; z = 0.848*(-0.766) = -0.65; y = cos58° = 0.530. ✓

Sky: elevation 32°, azimuth 140°: use same dir vector for uniform.

renderer.physicallyCorrectLights — default.

DirectionalLight: color 0xfff0d4, intensity 2.8. Shadows as above. Hemisphere 0.6.

Exposure 0.55. Slightly dark? Sky rayleigh 2.0; exposure 0.6. Fine — tune exposure 0.58.

Now write heightAt exactly as GLSL:

function heightAt(x,z,t){ sum } with dirs normalized.

GLSL normalize(vec2(1.0,0.35)) = (0.9438, 0.3301) — same in both if JS does hypot + divide. ✓

time(): return waveTime. Uniform uTime = waveTime.

Now animation loop:
const dt = Math.min(clock.getDelta(), 0.05); elapsed = clock.getElapsedTime? — use own accumulator: waveTime += dt (waveTime exclusive of long pauses, good).
- oceanUniforms.uTime.value = waveTime
- update leaves(waveTime)
- update boat(waveTime, dt)
- controls.update()
- renderer.render

Boat yaw from velocity: θ = driftAngle(t) = t * 0.06; pos = (cx + rx*cos(θ), cz + rz*sin(θ)). Velocity = (-rx*sinθ, rz*cosθ)*0.06. yaw = atan2(vx, vz)? Forward direction of motion vector (vx, vz); forward=(sin yaw, cos yaw) → yaw = atan2(vx, vz). ✓

Boat pitch/roll smoothing with dt. Store target via samples.

Initial camera: exactly (35,12,35).

__ready = true after first render: use a flag in loop — after first render call, set window.__ready = true immediately.

Now check OrbitControls: import from 'three/addons/controls/OrbitControls.js'. controls = new OrbitControls(camera, renderer.domElement); controls.target.set(0,2,0); controls.enableDamping = true; controls.minDistance=10; maxDistance=160; maxPolarAngle = 1.52 (avoid going underwater). controls.update each frame.

One more: "It must run smoothly" — fine.

Edge: renderer.setSize on resize + camera aspect.

Let me also consider tone mapping making colors washed — ACESFilmic with exposure 0.58 + sky… island colors might get dark-ish; boost hemisphere to 0.65 and sun 2.8 — should be fine. Also set materials' envMapIntensity = 0.5.

instanceColor with vertexColors on leaves: material.vertexColors = true; setColorAt then material needs? Works.

Shadow on leaves: instancedMesh.castShadow = true — three handles instanced shadows via depth material with instancing support ✓.

Sky: 
const sky = new Sky(); sky.scale.setScalar(900); 
sky.material.uniforms... 
scene.add(sky);
PMREM env: use separate scene:
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new THREE.Scene();
const envSky = new Sky(); envSky.scale.setScalar(900); envScene.add(envSky);
copy uniforms → envSky.material.uniforms['turbidity'].value = ...; and rayleigh, mie, sunPosition copy main sky uniform values.
scene.environment = pmrem.fromScene(envScene, 0.04).texture;
Set scene.environmentIntensity? Not in older three. Instead per-material envMapIntensity. Try setting material.envMapIntensity = 0.55 for island/boat/palms/rocks. (Instanced leaves leaves material envMapIntensity 0.5.)

Check Sky scale large vs camera far 2000 ✓ (camera.far = 2500).

Fog: new THREE.Fog(0xc7d8e3, 90, 430). Sky material has no fog ✓. Ocean has fog chunks manually ✓. Island standard material fog default true ✓ (blends into horizon) — island within 90 so no fog effect mostly. Boat at ~19 unaffected. Good.

DOM/ready: after first render set __ready.

Let me now also double check three r150+ API: renderer.outputColorSpace exists; set renderer.outputColorSpace = THREE.SRGBColorSpace. Tone mapping set. PMREMGenerator(renderer) ✓. InstancedMesh setColorAt ✓ (needs instanceColor set before render; after first setColorAt it exists).

Spot the leaf instanceColor: for InstancedMesh, instanceColor buffer created by setColorAt ✓.

Coconuts MeshStandardMaterial #6b4f2f.

Palm tilt: Euler(tiltX, yaw, tiltZ) with small tilts: tiltX = (rnd()-0.5)*0.22, tiltZ=(rnd()-0.5)*0.22. Deterministic pseudo-random: use seeded function (Math.sin hash) to avoid Math.random for reproducibility — fine either way; use a seeded RNG for stable layout (nice for testing): 

let seed = 7; function rnd() { seed = (seed*16807) % 2147483647; return (seed - 1)/2147483646; }

Good.

Ocean color palette:
uDeepColor: #063a58 → maybe #05344f deep blue.
uShallowColor: #2ea89b turquoise.
Maybe mid: rely on mix. uSkyHorizon #d7e9f2, uSkyZenith #3f7fd0 (vivid blue). uSunColor #fff2d8.

Fog color 0xc9d9e5.

Let me compute fresnel quickly: grazing → 1 → sky color mostly — good.

Foam color: 0xf2fbf6.

Island vs ocean line at r≈17-20 with foam band 19.5-25.5: foam ring around shore — good; the band radius slightly larger than waterline—foam in shallow water around the beach ✓ (ocean under foam at dist > 20.75 is deeper than beach... Actually shoreline at 20.75; foam band 19.5-25.5 straddles it ✓ nice.)

Wait earlier I set shoreline ~20.75 with R=24; now R=20 → shoreline ~17.3. Adjust foam band to 17-23. Foam: smoothstep(23.5, 17.5, dist) — more foam closer to shore. Band ripple: sin(dist*2.6 - t*2.4).

Shore shallow color: depthFade = 1 - smoothstep(9.0, 26.0, dist) — shallow within 9, fades to 26.

Also crest foam uses vHeight — visible crests, good.

The boat's distance from island ~19.1 ±1 — shallow zone edge. Shallow color near boat → turquoise under boat — nice.

Wave time exposure __ocean.time(): returns waveTime.

Boat bob: y = heightAt(boat.x, boat.z, t) + 0.38.

Leaves positions: crownTop world — recompute per frame cheap (static) — just cache at init.

Now — the instanced leaves each frame: 36 compose ops via quaternion etc. trivial.

Set leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage).

Boat shadow: castShadow on all parts; sail thin → shadow ok.

One more requirement: "It must run smoothly on a mid-range GPU: keep the ocean grid at or below 256 x 256 segments and shadow maps at or below 2048" ✓.

"Leaves ... sway them in the wind by updating the instance matrices every frame (instanceMatrix.needsUpdate = true)" ✓ — I'll do full recompute each frame.

Let me write the full TS file now.

Also double check Euler import and Vector3 usage. Watch strict TS: ShaderMaterial uniforms typing fine.

Let me write out GLSL carefully (string with backticks). Note GLSL `normalize(vec2(...))` const — writing `let dH...` fine.

Vertex shader:

vertexShader: `
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
#include <fog_pars_vertex>

float wv(vec2 p, vec2 d, float k, float a, float w, float t){ return a * sin(dot(d, p) * k + t * w); }
vec2 wvGrad(vec2 p, vec2 d, float k, float a, float w, float t){
  float c = cos(dot(d, p) * k + t * w);
  return d * (a * c * k);
}

void main(){
  vec3 pos = position;
  float t = uTime;
  vec2 d1 = normalize(vec2(1.0, 0.35));
  vec2 d2 = normalize(vec2(-0.55, 1.0));
  vec2 d3 = normalize(vec2(0.8, -0.62));
  vec2 d4 = normalize(vec2(0.22, -1.0));
  float h = wv(pos.xz, d1, 0.209, 0.38, 1.05, t)
          + wv(pos.xz, d2, 0.483, 0.24, 1.55, t)
          + wv(pos.xz, d3, 0.74, 0.15, 2.10, t)
          + wv(pos.xz, d4, 0.131, 0.30, 0.82, t);
  pos.y += h; // hmm — position.y is 0 (rotated plane) → pos.y = h. Use pos.y = h since geometry rotated and y is 0... Actually rotated plane y=0 everywhere. pos.y = h fine.
  vec2 g = wvGrad(pos.xz, d1, 0.209, 0.38, 1.05, t)
         + wvGrad(pos.xz, d2, 0.483, 0.24, 1.55, t)
         + wvGrad(pos.xz, d3, 0.74, 0.15, 2.10, t)
         + wvGrad(pos.xz, d4, 0.131, 0.30, 0.82, t);
  vNormal = normalize(vec3(-g.x, 1.0, -g.y));
  vHeight = h;
  vec4 worldPos = modelMatrix * vec4(pos, 1.0);
  vWorldPos = worldPos.xyz;
  vec4 mvPosition = viewMatrix * worldPos;
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
`

Wait — fog_vertex chunk references `mvPosition` — ✓ defined.

But careful: pos.y before assignment — I wrote `pos.y += h` then gl_Position uses pos... but I add h then also compute gradient using pos.xz — pos.xz unchanged by y ✓. But in `pos.y += h` if pos.y starts 0 fine. Actually with geometry.rotateX applied, position.y is exactly 0 ✓.

Note: fog chunks expect uniform fogDensity/fogNear/fogFar etc. fog_pars_vertex in three: `varying float vFogDepth;` fine. fog_fragment uses fogColor + fogNear/Far for linear. Uniforms: need UniformsLib.fog merged ✓.

Fragment shader:

`
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyHorizon;
uniform vec3 uSkyZenith;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uFoamColor;
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
#include <fog_pars_fragment>

void main(){
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vNormal);
  // ripple
  N.x += 0.10 * sin(vWorldPos.x * 1.9 + uTime * 1.9) + 0.05 * sin(vWorldPos.x * 0.6 + vWorldPos.z * 1.4 + uTime * 1.15);
  N.z += 0.10 * sin(vWorldPos.z * 2.2 - uTime * 1.6);
  N.y = max(N.y, 0.2);
  N = normalize(N);

  float dist = length(vWorldPos.xz);
  float shore = 1.0 - smoothstep(9.0, 26.0, dist);
  float hNorm = clamp(vHeight * 0.55 + 0.5, 0.0, 1.0);
  vec3 base = mix(uDeepColor, uShallowColor, clamp(shore * 0.9 + hNorm * 0.22, 0.0, 1.0));

  vec3 R = reflect(-V, N);
  R.y = abs(R.y);
  vec3 skyCol = mix(uSkyHorizon, uSkyZenith, pow(clamp(R.y, 0.0, 1.0), 0.55));
  float schlick = pow(1.0 - max(dot(N, V), 0.0), 5.0);
  float F = 0.03 + 0.97 * schlick;
  F = min(F, 1.0);
  vec3 col = mix(base, skyCol, clamp(F * 1.0, 0.0, 1.0) * 0.82);

  vec3 H = normalize(V + uSunDir);
  float nzH = max(dot(N, H), 0.0);
  float spec = pow(nzH, 300.0) * 2.6;
  float sheen = pow(nzH, 28.0) * 0.10;
  col += uSunColor * (spec + sheen);

  float shoreBand = smoothstep(23.5, 17.0, dist) * (0.6 + 0.4 * sin(dist * 2.6 - uTime * 2.4));
  float crest = smoothstep(0.58, 0.9, vHeight) * 0.8;
  float speckle = fract(sin(dot(floor(vWorldPos.xz * 1.7), vec2(12.9898, 78.233))) * 43758.5453);
  float foam = clamp(shoreBand + crest * (0.5 + 0.45 * speckle) + crest * 0.35, 0.0, 1.0);
  col = mix(col, uFoamColor, clamp(foam, 0.0, 1.0) * 0.85);

  gl_FragColor = vec4(col, 1.0);
  #include <fog_fragment>
}
`

smoothstep(23.5, 17.0, dist) — edge0 > edge1: smoothstep with edge0 > edge1 is technically undefined behavior in GLSL! Spec: results undefined if edge0 >= edge1. Use 1.0 - smoothstep(17.0, 23.5, dist) instead. Fix: float shoreBandRaw = 1.0 - smoothstep(17.0, 23.5, dist); shoreBand = shoreBandRaw * (0.6 + 0.4*sin(...)). Similarly 1.0 - smoothstep(9.0, 26.0, dist) is fine (edge0 < edge1).

crest smoothstep(0.58, 0.9) fine.

Also fresnel mix factor: F*0.82 — at grazing F≈1 → 0.82 sky — fine.

The fog_fragment chunk includes `gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, ...)` for linear: 
`fogFactor` = smoothstep(fogNear, fogFar, vFogDepth)? For linear: `float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );` then mix. ✓

Sky material: new Sky(); sky.material as THREE.ShaderMaterial with uniforms names as strings.

PMREM: 
const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader()? Not needed for fromScene.

envScene = new THREE.Scene(); const envSky = new Sky(); envSky.scale.setScalar(900); envScene.add(envSky);
copy turbidity/rayleigh/mieCoefficient/mieDirectionalG/sunPosition.
const envRT = pmrem.fromScene(envScene, 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

Note: Sky's shader ignores scene.fog — ✓ (materials fog:false by default? Sky's ShaderMaterial doesn't include fog chunks — no fog ✓).

Camera far: 2500 fine (sky scale 900).

Now the leaf sway and palm crowns:

interface Palm { top: THREE.Vector3; leavesBase: ...}
Build palms:
const PALM_DEFS = [ [6.5,-4.5,4.6], [-7.0,2.2,5.2], [1.8,6.6,4.2], [-3.4,-6.4,5.0], [8.8,3.2,4.4], [-1.2,-8.6,4.9] ];
for each: 
  const [px, pz, trunkH] = def; const py = islandHeight(px, pz) - 0.12;
  const yaw = rnd()*Math.PI*2; const bend = 1.0 + rnd()*0.5; // bend amount
  tilt = 0.06+rnd()*0.12; tiltDir = rnd()*Math.PI*2;
  mesh trunk: geometry = trunkGeo (unit height 1, bend baked 1.35? — bend baked in geometry is fixed; bend amount fixed then — but I wanted per-palm variation; scale x by per-palm bend/1.35. Do: mesh.scale.set(bend/1.35, trunkH, 1). Bend world = 1.35 * (bend/1.35) = bend ✓.
  quaternion q = Euler(tiltX, yaw, tiltZ)... define Euler(tilt*Math.cos(tiltDir)? ...). Simple: tiltA = tilt*Math.sin(tiltDir)?? Let's do: const tiltEuler = new THREE.Euler(Math.cos(tiltDir)*tilt, yaw, Math.sin(tiltDir)*tilt, 'YXZ');
  crown = new THREE.Vector3(1.35, 1, 0); // local — but x scale applied: scale.x = bend/1.35 → local bend offset = 1.35*(bend/1.35) = bend... The geometry has x=1.35 at top; mesh.scale.x = bend/1.35 → world x offset = 1.35*(bend/1.35)*cos? Actually rotation then scale order: three applies scale in local space first: world = pos + q * (s * v). s=(bend/1.35, trunkH, 1); v=(1.35,1,0) → s*v = (bend, trunkH, 0). q*that = rotated. crown top = base + q*(s*v) + q*(0, trunkH? ...). Let me set mesh.position = base + q*(0, trunkH/2, 0) so the cylinder (vertical, from 0 to trunkH in its top... cylinder geometry height 1 centered → after scale (0, trunkH, 0): spans y -trunkH/2..+trunkH/2. Position = base + q*(0, trunkH/2, 0)?? rotating base point: base point is at island surface (px, py, pz); the cylinder bottom should sit there: mesh.position = q*(0, trunkH/2, 0) + base. The bent top local point (bend, trunkH, 0)? local top after scale: (bend, trunkH/2, 0)... wait v=(bend,1,0) scaled → (bend, trunkH, 0) then centered cylinder: local y=1 corresponds to... Geometry vertices: cylinder centered at 0, height 1 → y in [-0.5, 0.5]. After scale.y= trunkH: [-H/2, H/2]. Bend: geometry applied x += bend_baked * nyNorm^2 where nyNorm = y+0.5. At top y=0.5 → nyNorm=1 → x_top_baked = 1.35; after scale.x: 1.35*(bend/1.35)=bend. top local after scale: (bend, H/2, 0). Top world = mesh.position + q*(bend, H/2, 0) = base + q*(0, H/2, 0) + q*(bend, H/2, 0) = base + q*(bend, H, 0). ✓ as before.

  leaves crown = base + q*(bend, H, 0).

Leaves per palm: 6. Leaf base yaw = (i/6)*2π + p*0.7 + rnd()*0.25; basePitch = 0.45 + rnd()*0.45 (radians droop, 0.45 → -26°... pitch rotates -φ about Z → leaf direction (cos(-φ)?, sin(-φ)) = (cosφ, -sinφ): downward slope angle φ below horizontal. φ=0.6 → ~-32° below horizontal — nice crown.
Length scale 0.85 + rnd()*0.3.
phase = rnd()*2π.

Per frame for each leaf instance:
sway = Math.sin(t*1.7 + phase) * 0.075 + Math.sin(t*0.53 + phase*0.6 + p*1.7) * 0.05;
pitch = basePitch + sway;
yaw = baseYaw + Math.sin(t*0.77 + phase)*0.05;
q = qY(yaw) * qZ(-pitch);
pos = crown (cache);
scale = (lenScale, lenScale, lenScale)? width also scaled by len — fine (wider leaves). Maybe scale (len, 1, len)? Leaf local x length, y droop, z width. scale (len, 1, len*0.9)? width scale len — just uniform len.

Matrix compose per instance → setMatrixAt.

instanced leaves geometry: baked droop 1.25 * t² — plus pitch rotation; fine.

Trunk geometry: 
function buildTrunk(): CylinderGeometry(0.16, 0.30, 1.0, 9, 8) — radiusTop 0.16, bottom 0.30, height 1.
then bend & rings: for each vertex: ny = pos.y + 0.5 (0..1); pos.x += 1.35 * ny*ny; pos.y unchanged? bend only horizontal x ✓. Wait: if we bend x by 1.35*ny², the trunk top at (1.35, 0.5). Trunk looks like curve ✓. Radius taper via cylinder ✓.
vertex color: brown rings: shade = 0.75 + 0.25 * sin(ny * 14) → mix between two browns. Add slight radial noise: color variation along segments.

Coconuts: 3 per palm at crown: offsets around crown: (r, ~ -0.25, angle...) small spheres 0.11-0.14. position = crown + q*(small offset in palm local)? Simpler: crown + local offsets (0.1, -0.3, 0.05)*random. static. Static matrices computed once.

Rocks: DodecahedronGeometry(1, 0) scaled random (0.6-1.6, 0.5-0.9, 0.6-1.5) rotated, position y = islandHeight(rx, rz) - 0.15.

Island vertex colors as discussed.

Boat construction via code. Deck covers hull rim top (hull top ~0.575 + rim rise 0.42 at ends... deck flat at 0.60 might poke through rim where rim rises; rim at ends: 0.575+0.42 = 0.995 > deck 0.60+0.08 = 0.68 — rim above deck at ends: fine looks like bulwark. But near center rim 0.575 vs deck 0.68 slightly above rim → deck pokes through sides of hull at center: hull half-width 0.85*0.45-... hull x half-width = 0.85*wf(xn); deck half-width = 0.78*0.93*wf ≈ 0.72*wf — deck inside hull width ✓ (hull interior below deck hidden by solid geometry? The hull is a closed box → its interior not visible since deck covers top? Box is closed — deck sits inside? Deck 0.16 thick at y 0.60 with hull top face at 0.575: hull top face at 0.575 slightly below deck center 0.60 → deck visible above hull ✓ but between deck edge (z-rim) and hull sides there's a gap gap? The hull top is a closed face spanning full width; deck floats above it by 0.025 — hull top visible around deck edges as a thin border — looks like bulwark/cap rail ✓.

Add cap rail: thin tapered box slightly larger than deck at y 0.62, color darker wood #7c5530, thickness 0.08, width 1.7*0.93*wf? Make tapered box (1.66, 0.09, 4.3) with wf*0.97 — rim border look. ✓ Nice detail.

Boat materials list; MeshStandardMaterial mostly.

Boat group children array; group.traverse set castShadow true (except... all cast). sail castShadow true.

Keel: box (0.12, 0.3, 2.6) under hull bottom y -0.55 — adds waterline interest. color dark #3a3226.

Rudder: small box (0.08, 0.5, 0.35) at z=-2.25, y=-0.35, tilted slight.

Fine.

Boat slope sampling each frame: need heightAt & time → pass waveTime.

Now check "at about (12, 0, 14)" boat at (12.5,14.5) ✓ within 25: 19.1 ✓.

Camera FOV 50; look at (0,2,0) ✓.

Write the code. Also include window.__scene/__camera/__renderer/__sun/__boat/__leaves/__island/__ocean/__ready.

One consideration: the island uses vertex colors; with smooth normals; geometry computeVertexNormals after displacement ✓.

Island color function detail:

function islandColor(x, z, h, slope): THREE.Color {
  const r = Math.hypot(x, z);
  const n = noise2(x*0.35, z*0.35);
  let col: THREE.Color;
  if (h < 0.55) { // wet sand
    col = tmp.setHex(0xcdbb8f);
  } else if (h < 1.25) {
    col = tmp.setHex(0xe7d5a2);
  } else {
    const t = smoothstep(1.1, 3.2, h);
    // grass two-tone
    const g1 = 0x2e7d40, g2 = 0x5c9e4d;
    const gn = noise2(x*0.5+9, z*0.5+4);
    const grass = tmp2.setHex(g1).lerp(tmp3.setHex(g2), gn);
    const dry = tmp4.setHex(0x8fae54)... keep simple:
    const dry = tmp4.setHex(0x7fae55).lerp? skip dry.
    const rock = tmp5.setHex(0x80796e).lerp(tmp6.setHex(0x5d5850), clamp((h-4)/4));
    const rockBlend = smoothstep(0.75, 1.25, slope) * 0.9 + smoothstep(5.6, 7.3, h);
    col = grass.lerp(rock, clamp(rockBlend,0,1));
    col.lerp(tmp7.setHex(0xe7d5a2), clamp(1 - smoothstep(0.9, 1.9, h), 0, 1)); // sandy beach blend
  }
  // slight variation
  const v = 0.92 + 0.16 * noise2(x*1.4, z*1.4);
  col.multiplyScalar(v);
  return col;
}

Simplify with fresh Color objects (allocation per vertex ok at init).

slope: computed via (h(x+e,z) - h(x-e,z)) / (2e).

smoothstep in JS: implement helper.

Island geometry: PlaneGeometry(56,56,120,120).rotateX(-π/2); for each vertex (x,z): y=islandHeight; set Y; compute colors with slope via finite difference; computeVertexNormals. MeshStandardMaterial({vertexColors:true, roughness:0.95, metalness:0}); receiveShadow = true; castShadow = true (island casts onto ocean? ocean doesn't receive — fine, but shadow toward boat? castShadow true fine).

Now leaves castShadow casting onto island ✓ receives? island receiveShadow ✓ palms trunk castShadow ✓.

Rocks castShadow ✓.

Let me now think about the boat pitch sign once more. Boat rotation order 'YXZ'. rotation.x = pitch where pitch = atan2(h_stern - h_bow, 3.8). If bow is in higher water (wave in front), h_bow > h_stern → pitch < 0 → rotation.x negative. Rotation about X by negative angle: (0,0,1) → (0, sin(-|a|)? let me compute: rotation about X by a: (0,0,1) → (0, -sin a, cos a). a negative → (0, +sin|a|, cos|a|): bow rises ✓.

Roll: rotation.z = atan2(h_right - h_left, 1.9): right side higher → positive z rotation: (1,0,0) → (cos, sin, 0) right side rises ✓.

Both modest due to atan2.

yaw: boat.rotation.y = yaw ✓ with order YXZ (yaw applied last? 'YXZ': q = qy * qx * qz per three's composition — vector first z, then x, then y — meaning yaw applied LAST in world? q v: qy(qx(qz v)) → v rotated by Z first, then X, then Y. So pitch/roll happen in a frame already rotated? Vector v (local) → qz v → qx → qy: the pitch and roll applied in the pre-yaw local frame ✓ correct: yaw applied last, meaning roll/pitch are relative to boat's own axes ✓.

Sail shadow onto deck: deck receiveShadow ✓ sail castShadow ✓.

Now write final code. I'll be careful with three's Euler default order 'XYZ'; for palms I set euler with order 'YXZ'.

Also the sky could be slow-ish? Fine.

Let me also double-check `Sky` addon import path: 'three/addons/objects/Sky.js' ✓ exports { Sky }.

OrbitControls import path 'three/addons/controls/OrbitControls.js' ✓.

InstancedMesh matrix update: instanceMatrix.needsUpdate = true each frame after setting matrices ✓.

InstancedMesh shadow works.

One more detail: "Expose the island (Mesh or Group) as __island; it receives shadows" ✓.

Ocean exposure: __ocean object.

Time: waveTime accumulates dt; but OrbitControls damping uses dt too — separate.

Alright — also set renderer.toneMapping = ACESFilmicToneMapping; renderer.toneMappingExposure = 0.58.

For the sun light in front of fog? DirectionalLight irrelevant.

Let me also handle instanceColor: leaves material needs vertexColors: true AND geometry color attribute; instanceColor multiplied — ensure instancedMesh.instanceColor created via setColorAt before render.

Final check of wave vs boat: heightAt must equal shader mesh height. The mesh plane centered at origin, no transform → local == world ✓.

Now garden the numbers:
Wave 4: k=0.131 λ=47.9 A=0.30 → slow big swell ✓.

Check crest-to-trough max amplitude: sum A = 0.38+0.24+0.15+0.30 = 1.07 → 2.14 range — spec says "about 0.5 to 2 units" — crest-to-trough typically observed ~2x max amplitude of typical phase = up to 2.14; observed visually ~1.5. Acceptable ("about"). Reduce slightly: A=0.36, 0.22, 0.13, 0.28 → sum 0.99 → 1.98. Set those.

Boat offset and rocking amplitude fine.

Now full code:

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
```

Seeded RNG.

Renderer setup:
```ts
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.58;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```

Camera & scene.

Waves JS:
```ts
const WAVES = [
  { dx: 1.0, dz: 0.35, k: 0.209, a: 0.36, w: 1.05 },
  { dx: -0.55, dz: 1.0, k: 0.483, a: 0.22, w: 1.55 },
  { dx: 0.8, dz: -0.62, k: 0.74, a: 0.13, w: 2.10 },
  { dx: 0.22, dz: -1.0, k: 0.131, a: 0.28, w: 0.82 },
];
for (const w of WAVES) { const l = Math.hypot(w.dx, w.dz); w.dx /= l; w.dz /= l; }
function heightAt(x, z, t){ let h=0; for(const w of WAVES){ h += w.a * Math.sin((w.dx*x + w.dz*z)*w.k + t*w.w); } return h; }
```

Island noise:
```ts
function hash2(x:number,y:number){ const s = Math.sin(x*127.1 + y*311.7)*43758.5453; return s - Math.floor(s); }
function valueNoise(x:number, y:number){
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf*xf*(3-2*xf), v = yf*yf*(3-2*yf);
  const a = hash2(xi, yi), b = hash2(xi+1, yi), c = hash2(xi, yi+1), d = hash2(xi+1, yi+1);
  return a + (b-a)*u + (c-a)*v + (a-b-c+d)*u*v;
}
```

islandHeight(x,z):
```ts
function islandHeight(x, z){
  const r = Math.hypot(x, z);
  const R = 20.0; const peak = 9.0;
  const fall = Math.max(0, 1 - (r*r)/(R*R));
  const n = valueNoise(x*0.16+7.3, z*0.16+2.9)*0.6 + valueNoise(x*0.45+11.1, z*0.45+5.7)*0.4;
  const base = peak*Math.pow(fall, 1.25) - 1.8;
  return base*(0.82 + 0.36*n) + (valueNoise(x*0.9+3.7, z*0.9+8.1) - 0.5)*0.55;
}
```

At r=0: fall=1 → base = 7.2; n~0.5 → factor 1.0; plus ±0.28. Peak ≈ 7.2±0.3 — between 5 and 15 ✓ (spec "peak 5 to 15 units above water"). Actually base at center 7.2 above water ✓.

Beach at waterline r≈17.3 ✓.

Island geometry:
```ts
const isGeo = new THREE.PlaneGeometry(56, 56, 128, 128);
isGeo.rotateX(-Math.PI/2);
const pos = isGeo.attributes.position;
const colors = new Float32Array(pos.count*3);
for (let i=0;i<pos.count;i++){
  const x = pos.getX(i), z = pos.getZ(i);
  let y = islandHeight(x,z);
  pos.setY(i, y);
}
isGeo.computeVertexNormals();
// colors after displacement (compute slope manually)
...
isGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));
```
Slope per vertex: compute via finite difference with e=0.6.

Color fn with THREE.Color temps — careful mutating shared tmp colors; alloc new Color per vertex (25k verts, fine).

Ocean geometry: PlaneGeometry(420, 420, 256, 256).rotateX(-π/2) — 256 segs = 131k tris. ok.

Material & mesh.

Sky + sun.

Lights.

Island mesh.

Palms and coconuts and leaves.

Boat.

Rocks.

Loop.

OK also: `renderer.setAnimationLoop` with frame function.

Expose __ready after first rendered frame:
let firstFrame = true; inside loop: renderer.render(...); if (firstFrame) { firstFrame=false; (window as any).__ready = true; }

Set __scene etc. before loop.

Now, careful TS details: (window as any).__ocean etc.

Leaves update: precompute per-instance data:
const leafData: { x: number; y: number; z: number; yaw: number; pitch: number; len: number; phase: number; palmPhase: number }[];

Loop: 
const q = new THREE.Quaternion(); const qz = new THREE.Quaternion(); const qy = new THREE.Quaternion(); const m = new THREE.Matrix4(); const p = new THREE.Vector3(); const s = new THREE.Vector3();
const AXIS_Y = new THREE.Vector3(0,1,0); const AXIS_Z = new THREE.Vector3(0,0,1);

per leaf: sway etc.
qy.setFromAxisAngle(AXIS_Y, yaw); qz.setFromAxisAngle(AXIS_Z, -pitch); q.multiplyQuaternions(qy, qz);
p.set(x,y,z); s.setScalar(len); m.compose(p,q,s); leaves.setMatrixAt(idx, m);
leaves.instanceMatrix.needsUpdate = true;

Set leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage) at init.

Now boat update:

```ts
const driftAngle = waveTime * 0.06;
const bx = 12.5 + 1.05 * Math.cos(driftAngle);
const bz = 14.5 + 0.85 * Math.sin(driftAngle);
const vx = -1.05 * Math.sin(driftAngle) * 0.06;
const vz = 0.85 * Math.cos(driftAngle) * 0.06;
let yaw = Math.atan2(vx, vz) + Math.sin(waveTime * 0.45) * 0.03;
boat.position.set(bx, 0, bz); // y set later
const fwdX = Math.sin(yaw), fwdZ = Math.cos(yaw);
const rightX = Math.cos(yaw), rightZ = -Math.sin(yaw);
const hC = heightAt(bx, bz, waveTime);
const hBow = heightAt(bx + fwdX*1.9, bz + fwdZ*1.9, waveTime);
const hStern = heightAt(bx - fwdX*1.9, bz - fwdZ*1.9, waveTime);
const hRight = heightAt(bx + rightX*0.9, bz + rightZ*0.9, waveTime);
const hLeft = heightAt(bx - rightX*0.9, bz - rightZ*0.9, waveTime);
const targetY = hC + 0.42;
const targetPitch = Math.atan2(hStern - hBow, 3.8);
const targetRoll = Math.atan2(hRight - hLeft, 1.8);
smoothing k = 1 - Math.exp(-dt*3.5):
boatPitch += (targetPitch - boatPitch)*k; etc.
boat.position.y += (targetY - boat.position.y)*k; first frame set directly.
boat.rotation.y = yaw; boat.rotation.x = boatPitch; boat.rotation.z = boatRoll;
```

Hmm yaw jump: with wobble there could be slight flips over time since yaw drifts slowly (0.06 rad/s → full rotation per ~105s) and driftEllipse velocity direction rotates — fine.

Smooth yaw too? Small wobble fine directly.

Set boat.rotation.order='YXZ' at setup ✓.

Now palms y: trunk base py = islandHeight - 0.12 (embedded). Crown local offset (bend, trunkH,0) scaled... as derived. Compute q via Euler. Let me carefully:

```ts
const euler = new THREE.Euler(tiltX, yaw, tiltZ, 'YXZ');
const q = new THREE.Quaternion().setFromEuler(euler);
const trunkMesh = new THREE.Mesh(trunkGeo, trunkMat);
trunkMesh.scale.set(bend / BEND_BAKED, trunkH, 1); // BEND_BAKED=1.35
trunkMesh.quaternion.copy(q);
const halfH = trunkH / 2;
trunkMesh.position.set(px, py, pz).add(new THREE.Vector3(0, halfH, 0).applyQuaternion(q));
```
Wait mesh scale first applied in local coords: world = position + q * (scale * v). Cylinder geometry v: y in [-0.5,0.5]. scale.y=trunkH → [-H/2, H/2]. position = base + q*(0,H/2,0): bottom v=(stuff,-H/2,0) → position + q*(0,-H/2...+bend?) bottom v=(bend*0? , -0.5,0) — at bottom ny=0 → x=0 ✓ (bend ∝ ny²). bottom world = base + q*(0,H/2,0) + q*(0,-H/2,0) = base ✓.
crownLocal = (bend, 0.5, 0) before scale? top vertex local: after bend, x_top = 1.35 (baked), y_top = 0.5. After scale: (1.35 * (bend/1.35), H/2, 0) = (bend, H/2, 0). world = base + q*(0,H/2,0) + q*(bend,H/2,0) = base + q*(bend, H, 0) ✓.

crown = base.clone().add(new THREE.Vector3(bend, trunkH, 0).applyQuaternion(q));

Wait: base + q*(0,H/2,0) [position] + q*(bend, H/2, 0) = base + q*(bend, H, 0) ✓.

Coconuts at crown + small offsets. radius 0.11-0.16.

InstancedMesh leaves total 36.

Also leaf material DoubleSide + vertexColors; setColorAt with slight tint.

Instanced coconuts: dummy Object3D to compose.

Boat code as planned.

Rocks:

```ts
const rocks = new THREE.Group();
for (let i=0;i<6;i++){
  const geo = new THREE.DodecahedronGeometry(1, 0);
  const mat = i%2 ? rockMat1 : rockMat2;
  const m = new THREE.Mesh(geo, mat);
  const angle = rnd()*Math.PI*2; const rad = 3 + rnd()*10;
  const rx = Math.cos(angle)*rad, rz = Math.sin(angle)*rad;
  const s = 0.5 + rnd()*1.1;
  m.scale.set(s*(0.7+rnd()*0.6), s*(0.5+rnd()*0.5), s*(0.7+rnd()*0.6));
  m.position.set(rx, islandHeight(rx, rz) + 0.05, rz);
  m.rotation.set(rnd()*0.6, rnd()*Math.PI*2, rnd()*0.6);
  m.castShadow = true; m.receiveShadow = true;
  rocks.add(m);
}
scene.add(rocks);
```

Rock mats: StandardMaterial #7e7b72 roughness 0.95; #6f6a62.

Should rocks be children of island? Spec: "Expose the island (Mesh or Group)" — expose island Group containing island mesh? Let's make __island a Group containing island mesh + rocks + palms? Hmm "it receives shadows" — Group doesn't receive shadows itself. Expose the island Mesh directly? "Expose the island (Mesh or Group)" — either. I'll expose the island mesh (it receives shadows) — cleanest. Leaves instancedMesh exposed via __leaves. Trunks etc. not exposed (fine).

Actually simpler: __island = island mesh. Palms in scene. 

Now, let me double check water under island: island dips below water with colors below 0 (wet sand darker) — ocean covers it (opaque). ✓

One consideration — shallow sand color near shore under opaque ocean? Not visible. Could reduce opacity... keep opaque.

Let me also add subtle second color gradient band: mountains? Done. Also add "beach platform"? no.

Cloud — add 3 simple clouds? Might elevate picture: group of 2-3 flattened icosahedrons, white standard material with emissive 0x555555... With fog far 430 they'd be fogged. Clouds at y=18-30, x=±40, z=±40 within fog range 70-430... fog at 70 starts — clouds at distance ~50 from camera start fogged 5%. Fine. Flat-shaded (flatShading: true) fluffy-ish. Risk of looking cheap... Choose subtle: 4 clouds, flatShading white, opacity 0.9 transparent. I'll include simple ones — they add depth. Positioned at (±45, 24..32, ∓30). Scale flattened.

Cloud shape: dodecahedron scaled (6, 1.6, 3) + extra lump (4,1.4,2.4). Material: MeshStandardMaterial({ color: 0xffffff, roughness: 1, flatShading: true, transparent: true, opacity: 0.92, emissive: 0x2a2e33? }). castShadow false (would cast shadow on island — actually cool? skip, keep false).

Fog applies to clouds (standard material fog) — distant clouds slightly hazed ✓.

Boat: maybe add buoy? skip.

Let me count leaves: `const LEAVES_PER_PALM = 6;` 6 palms → 36 ✓.

Shadow camera bounds: left -40, right 40, top 40, bottom -40; near 20, far 280; light position = sunDir * 130 → distance to origin 130; shadow far 280 covers ground ✓.

Also set sun.target.position.set(0,0,0); scene.add(sun.target).

Now potential GLSL pitfalls: `#include <fog_pars_vertex>` and `#include <fog_vertex>` require the shader be compiled with the standard includes — ShaderMaterial supports #include preprocessing (ShaderMaterial uses the same include resolution) ✓. fog_vertex chunk text:

`
#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif
`
Requires USE_FOG define: renderer sets USE_FOG define automatically when material.fog == true and scene.fog set ✓. fog_pars_fragment defines uniforms fogColor, fogNear, fogFar (for linear) ✓. Uniform values come from UniformsLib.fog spread — but materials get fog uniforms automatically via WebGLRenderer from fog object? For ShaderMaterial, the renderer binds uniforms named fogColor etc. if they exist in uniforms? Actually built-in materials declare fog uniforms via UniformsLib.fog merging. For ShaderMaterial with fog:true, renderer does update fog uniforms: WebGLRenderer lights? Hmm — In three, material.fog = true means the program includes fog code; uniforms are refreshed by the renderer via "refreshFogUniforms" which sets uniforms.fogColor etc. — for any material with .fog == true that has these uniforms. Yes: WebGLRenderer.renderObject → refreshMaterialUniforms... Actually fog uniform refresh happens in setProgram: if material.fog && material.isMesh... The chunk: WebGLMaterials? I recall: material needs `fog: true` and fog uniforms must exist in material.uniforms; the renderer will overwrite values (refreshFogUniforms called only for materials with .fog === true). So uniforms must include fogColor, fogNear, fogFar. Merging UniformsLib.fog gives exactly those ✓.

ShaderMaterial constructor accepts `fog: true` option and `uniforms`. Use:

```ts
new THREE.ShaderMaterial({
  uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uTime: {value:0}, ... }]),
  ...
});
```
Careful: UniformsUtils.merge clones; values like colors merged fine. uSunDir needs Vector3 copies — pass as { value: new THREE.Vector3(...) } directly not through merge? merge clones values — Vector3 clone fine.

Hmm — simpler: build uniforms = Object.assign(THREE.UniformsUtils.clone(THREE.UniformsLib.fog), {...custom}). UniformsUtils.merge([lib, custom]) also clones custom — fine.

Now write the actual leaf geometry code:

```ts
function buildLeafGeometry(): THREE.BufferGeometry {
  const L = 2.9; const SEG = 10;
  const positions: number[] = [];
  const colors: number[] = [];
  const indices: number[] = [];
  const cBase = new THREE.Color(0x54c56e);
  const cMid = new THREE.Color(0x2f9e4f);
  const cTip = new THREE.Color(0x1c6b33);
  for (let i = 0; i <= SEG; i++) {
    const t = i / SEG;
    const x = t * L;
    const w = 0.5 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.8)), 0.7) * (1 - 0.12 * t) + 0.001;
    const drop = 1.3 * t * t;
    const tint = t < 0.5 ? cBase.clone().lerp(cMid, t / 0.5) : cMid.clone().lerp(cTip, (t - 0.5) / 0.5);
    const midY = -drop + 0.14 * (1 - t * 0.6);
    const sideY = -drop + 0.05 * (1 - t);
    // left, mid, right
    positions.push(x, sideY, -w,  x, midY, 0,  x, sideY, w);
    colors.push(tint.r, tint.g, tint.b, tint.r*1.08 clamp..., ...);
  }
```
Mid rib color slightly lighter: push colors with slight boost: colors.push(tint.r*0.9? lighter than sides: sides slightly darker: multiply sides by 0.92. Fine.

Indices: for i in SEG: a = i*3; b=(i+1)*3; triangles (a+0, b+0, a+1),(a+1,b+0,b+1) etc for col pairs 0..1:
for (let c=0;c<2;c++){
  const i1=a+c, i2=a+c+1, i3=b+c, i4=b+c+1;
  indices.push(i1, i3, i2, i2, i3, i4);
}

side: DoubleSide; computeVertexNormals.

Note normals with DoubleSide fine.

Now trunk backside ring color: use vertexColors.

Standard materials: metalness 0 (woods).

Now the deck ornament: maybe add a small steering oar? Enough.

Write `markShadow(obj)`: traverse set castShadow & receiveShadow as needed.

Sail material: MeshStandardMaterial({ color: 0xf7f0de, side: THREE.DoubleSide, roughness: 0.85 }). Wind effect? Could animate sail belly slightly — leave static, but maybe add subtle rotation sway: sail mesh rotation.y small sin? Keep static (boat rocking covers life).

Flag: static pennant.

Boat lean: also small extra roll toward heel: boatRoll = targetRoll + sin(t*0.8)*0.02 — adds life; ok.

Now — one issue: boat mesh y and heightAt both from same waveTime ✓.

Define waveTime starting 0, monotonic.

Now sizes of fog: scene.fog near 90 far 430 — camera at 51 away; ocean far edge at 210+ — ocean fades ✓. Boat at 19.1 — no fog ✓.

Sky scale 900 vs camera far 2500 ✓.

Check horizon: ocean extends to 210 radius. Fog far 430 — far ocean edge (dist from camera up to 210+51≈260) still partially visible through fog — but fog doesn't render ocean beyond 430 — the ocean will fade out by 430... ocean edge at max distance 261 < 430 → visible hard edge against sky at horizon? Camera at (35,12,35) looking at (0,2,0): the ocean horizon line — camera height 12, ocean extends to 210 from origin; the visible edge on far side at distance ~241: fogFactor at 241 = smoothstep(90,430,241) = (241-90)/340 = 0.44 → partial fog, hard edge visible at 45% fog — ugly. Fix: increase ocean size to 640 and ring edge beyond fog far... 640x640 = 320 radius; at distance ~350 fogFactor = (350-90)/340 = 0.76 — still edge-ish. Alternatives: extend fog far to 400 and keep ocean 420 → edge at ~261: fog 0.5. Hmm. Better: ocean 700x700 with segments 256 → cell 2.73 — too coarse for λ=8.5 waves (only 3 verts per wave).

Better: keep 420 size, 256 segs, and add a radial "horizon fade" in the fragment shader: alpha? Opaque so alpha can't hide; instead fade base color to sky/fog color as function of distance: mix(col, uSkyHorizonColor?, smoothstep(140, 200, distFromCamera)) — creates natural horizon blend. But fog already does similar — combine: set fog near 70, far 240: fog factor at edge distance 261 ≈ 1.0 ✓ (far 240 → full fog at 261). But that mutes distant water — with far 240, ocean at 200+ fully fog colored = blends to sky ✓. Set fog = new THREE.Fog(0xc9d9e5, 70, 230). Sky horizon color ≈ #c9d9e5-ish? Sky at horizon: with rayleigh/exposure gives light blue-gray. Fog color slightly bluer #c3d3e2. Match approximately — fog blending into sky will be smooth enough.

But fog also affects island/boat? Distances to island (~50) < near 70 — no effect ✓.

Hmm, sky shader horizon color at azimuth where sun is — slightly warmer. Fog uniform sky-ish blue is fine.

Alternatively also fade ocean color to horizon manually... fog approach is standard; go with fog 70→235.

Also, maybe better sky: increase the sky's own brightness via exposure — fine.

Also consider adding subtle white watercap "foam streaks" — fine as is.

Check that ocean opaque + depthWrite default true ✓, renders after island? Same opaque pass sorted by depth — plane huge, order fine (no transparency).

Leaves depthWrite default ✓ transparent false ✓.

Let me also plan for the `__ocean.time()` function: closure over waveTime variable.

Potential subtle bug: renderer.setAnimationLoop callback receives time arg (DOMHighResTimeStamp, ms) — use clock instead for dt. dt for damping uses clock.getDelta().

Use a manual clock: const clock = new THREE.Clock(); in loop: const dt = Math.min(clock.getDelta(), 0.05); waveTime += dt.

Ready flag after first render.

Now write everything. Watch for TS errors: 
- PlaneGeometry attributes: pos.getX ✓.
- isGeo.attributes.position as THREE.BufferAttribute.
- color attribute: new THREE.BufferAttribute(colors, 3) ✓ set material vertexColors.

Compose sail geometry:

```ts
const sailShape = new THREE.Shape();
sailShape.moveTo(0, 0);       // tack (bottom front)
sailShape.quadraticCurveTo(0.15, 1.2, -0.02, 2.35);  // luff curved — actually luff along mast should be straight at x=0; make it straight
sailShape.lineTo(0, 2.35);     // head
sailShape.lineTo(-2.0, 0.02);  // clew
sailShape.lineTo(0, 0);
const sailGeo = new THREE.ShapeGeometry(sailShape, 6);
```
ShapeGeometry with curveSegments 6 — but the luff straight lines; belly modified post-rotation: for each vertex: x_belly = sin(π * clamp(y/2.35, 0, 1)) * 0.26 * (some factor depending on z?) — belly in lateral X (world) — after rotateY(-π/2), geometry x stays x? rotateY maps (x,y,z) → (x cosθ + z sinθ, y, -x sinθ + z cosθ); θ=-π/2: cos=0, sin=-1 → (x*0 + z*(-1), y, -x*(-1)+0) = (-z, y, x). Shape points (x,y) with z=0 → after rotation: (0, y, x). So shape +X → world +Z ✓ (forward). Lateral is world X — currently all sail verts have world X=0. Modify geometry after rotation: pos.x += belly where belly ∝ sin(π*y/H)*(1 - t?) — give mid-height belly: sin(π * (y/2.35)) * 0.24. Also add slight horizontal (z) flex? fine.

Sail: geometry.rotateY(-Math.PI/2) already inside mesh? bake into geometry: sailGeo.rotateY(-Math.PI/2) then iterate positions to add belly. Then sail mesh position (0, 1.18, 0.55).

Verts: pos.y/2.35 for sin... ShapeGeometry generates triangulated mesh with some vertices on luff/foot; belly might look flat-ish — 6 curve segments subdivision on lines only; triangle interpolation straight — sail will look a bit flat but okay. Better: create sail as custom geometry with grid diagonals — let me build a custom "triangle grid":

For u in 0..N (N=6): u=t: row base midpoint? Triangle with apex top at (0, H) and base from (0,0) to (-L, 0). Param (i,j): i,j... classic triangle grid: for level k in 0..N (0 = base), points along two edges? Simplest: grid over (i,j) with i+j <= N: point = apex + (i/N)*(baseFrontPoint-apex) + (j/N)*(baseBackPoint-apex), where baseFront = (0,0), baseBack = (-L,0). At (0,0): apex. i=N,j=0 → baseFront. j=N,i=0 → baseBack. Vertex count N+ (N+1)(N+2)/2 ~ 28 for N=7. Indices: standard triangle grid triangulation. Doable but fiddly.

Alternative: use PlaneGeometry(2.0, 2.35, 8, 8) and clip: set alpha? No. Or scale x by (1 - y/H)? Trick: plane geometry rows have constant x extent; I can transform: vertex x (local width axis from 0..1) such that point = lerp along edges... Let me param plane vertex: u in [-1,1] (width), v in [0,1] (height, 0 bottom..1 top). Point: z? Let's define world local target position (x=lateral0, y=height, z=forward):
centerZ(v) = lerp(baseCenterZ = -0.95? , apex... ) hmm.

Let me just do the custom triangle grid — it's ~30 lines and reliable:

```ts
function buildSailGeometry(): THREE.BufferGeometry {
  const N = 7, H = 2.35, L = 2.05;
  const apex = new THREE.Vector2(0, H);      // (x=forward, y=up) — x is "forward" in shape space
  const front = new THREE.Vector2(0, 0);      // tack
  const back = new THREE.Vector2(-L, 0);      // clew
  const verts: number[] = []; const indices: number[] = [];
  // index layout: for level k=0..N: cells? Use dict keyed (i,j).
  const id = new Map<string, number>(); 
  for (let k = 0; k <= N; k++) {
    for (let i = 0; i <= k; i++) {
      const j = k - i; // total i+j = k
      // point = (1 - k/N)*apex + (i/N)*front + (j/N)*back
      const inv = 1 - k / N;
      const x = inv * apex.x + (i / N) * front.x + (j / N) * back.x;
      const y = inv * apex.y + (i / N) * front.y + (j / N) * back.y;
      id.set(i + '_' + j, verts.length / 3);
      const belly = Math.sin(Math.PI * Math.min(y / H, 1)) * 0.24;
      verts.push(x, y, belly);  // local: x forward in shape space... wait
    }
  }
  ...
}
```
Hmm — I want final geometry in world local (x = lateral, y = up, z = forward) so that mast at z=0.55 etc. Let's define directly in world-ish local coords: y = height; z = forward (0..-L); x = lateral belly.

point(i,j): base i=0: apex? Let's define: level k = 0 → apex row (single point), k = N → base row (N+1 points from tack(front) to clew(back)).
inv = 1 - k/N;
point = inv*apex + (i + ...)? For k=0: i+j=0 → i=0,j=0 → point = (0,0)+... = inv*apex = apex ✓ (front=tack (0,0), back=clew (0, -L)? Let me define tack as (y=0, z=0) front near mast; clew as (y=0, z=-L) back.
apex = (y=H, z=0).
point(k,i,j): inv = 1 - k/N;
y = inv * H + (i/N)*0 + (j/N)*0 = inv*H; wait at base k=N: inv=0 → y=0 ✓ base points along z: z = (i/N)*0 + (j/N)*(-L) = -(j/N)*L, j in 0..N ✓.
x_belly = sin(pi * y/H) * 0.24.
verts.push(x_belly, y, z).

Indices: for each k in 0..N-1, for i in 0..k:
a = id.get(i + '_' + (k - i))? k = i+j, i goes 0..k, j = k-i.
For level k (0-based), cell triangle (k, i) with:
  A = point(k, i) [i.e., id key i+'_'+(k-i)], in level k
  B = point(k+1, i) 
  C = point(k+1, i+1)
  triangles: (A, B, C) and if i < k: (A, C, D=...)? per cell: 
If i < k: triangle(A, B, C) where B=(k+1,i), C=(k+1,i+1), plus triangle(A, C, E) where E = point(k, i+1)? level k point i+1 exists if i+1 <= k (i.e., i < k) ✓.
For i == k (last in level k): only triangle(A=(k,k) [j=0], B=(k+1,k), C=(k+1,k+1)).
Define id index function.

That triangulates the triangle ✓.

Then geometry.setAttribute position, computeVertexNormals, indices. Normals will be perpendicular to surface — face up-ish? Winding: ensure CCW from +X side (lateral view)... For a sail, DoubleSide so orientation doesn't matter visually except normal direction for shading — DoubleSide lighting uses gl_FrontFacing to flip — fine.

Fine.

Sail geometry then: world local coords directly: x lateral belly +0, y up (0 at foot), z forward (0 at tack). Sail mesh position (0, 1.15, 0.55) → foot at y 1.15 near mast ✓ belly +x toward viewer starboard — wind from left... cosmetic ✓.

Sail sway: animate sailMesh.rotation.y? Gentle twist would need geometry morph — skip; sway whole sail slight rotation.z? Static fine — boat rocking is enough motion. Actually a tiny rotation.y oscillation of sail around mast (mast at sail tack line z=0.55, sail local origin at tack): sail.rotation.y = sin(t*1.1)*0.05 — sail swings around mast slightly — add it, cheap life. rotation applied around local origin (tack at (0,0.55?) — mesh origin at tack point center (sail local x=0? belly +x offset small). origin at (0, 0, 0) tack bottom — rotation.y rotates sail about vertical axis through mast ✓ nice.

Boom slight sway matching +x wind? static.

Flag wave: flag mesh rotation.y = sin(t*6)*0.3 — cheap, cute. Do it.

Now finalize and write. Also we must make sure instanced leaves bank: after leaves.setMatrixAt etc → instanceMatrix.needsUpdate = true.

PALMS list with deterministic values.

Rocks: exclude palms areas (fine).

Now sky occlusion: Sky mesh — it's a big sphere; castShadow false; fine.

Check scene.environment auto applied to materials with envMapIntensity — yes all Standard materials. Set envMapIntensity 0.5 for most; leaves 0.45; sail 0.5.

Write final code. Also must set `leaves.castShadow = true;` — with 36 instances fine.

One more check - island receiveShadow + castShadow: cast onto ocean? Ocean doesn't receive. Casts onto... boat is away. Self-shadowing on island from peaks — nice. castShadow true with 2048 shadow cam ✓.

Double-check DirectionalLight shadow mapSize set to 2048 (≤2048 ✓).

Sun direction vector: 
```ts
const elev = THREE.MathUtils.degToRad(32);
const azim = THREE.MathUtils.degToRad(140);
const phi = Math.PI / 2 - elev;
const sunDir = new THREE.Vector3().setFromSphericalCoords(1, phi, azim);
```
setFromSphericalCoords(radius, phi, theta): x = r sin(phi) sin(theta), y = r cos(phi), z = r sin(phi) cos(theta) ✓.

Light: 
```ts
const sun = new THREE.DirectionalLight(0xfff1d6, 2.8);
sun.position.copy(sunDir).multiplyScalar(130);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -40; ... near 20; far 280;
sun.shadow.bias = -0.00035;
sun.shadow.normalBias = 0.7;
scene.add(sun); scene.add(sun.target);
```
Sun target (0,0,0): sun.target.position.set(0,0,0) default ✓.

Sky:
```ts
const sky = new Sky();
sky.scale.setScalar(900);
const skyU = (sky.material as THREE.ShaderMaterial).uniforms;
skyU['turbidity'].value = 6.5;
skyU['rayleigh'].value = 1.6;
skyU['mieCoefficient'].value = 0.005;
skyU['mieDirectionalG'].value = 0.85;
skyU['sunPosition'].value.copy(sunDir);
scene.add(sky);
```

Sky uniforms type: sky.material is ShaderMaterial — cast.

Env PMREM:
```ts
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new THREE.Scene();
const envSky = new Sky(); envSky.scale.setScalar(800); envScene.add(envSky);
const envU = (envSky.material as THREE.ShaderMaterial).uniforms;
envU['turbidity'].value = 6.5; etc; envU['sunPosition'].value.copy(sunDir);
scene.environment = pmrem.fromScene(envScene, 0.05).texture;
```
envSky not in main scene ✓.

Hemisphere: new THREE.HemisphereLight(0xbcd7ea, 0x5c6b4e, 0.6).

Ocean uniforms:
uDeepColor: 0x063c5c? Let's use deep 0x0a3f5f? Tropical: deep #083a5a, shallow #2ea89b. uSkyHorizon 0xd9ecf3, uSkyZenith 0x3d7bc2. uSunColor 0xffe9c4. uFoamColor 0xf3fbf6.

Palette check with fog 0xc6d6e4 — horizon of sky at elevation 32° is whitish blue ~ above mixture — fine.

Time to write the full file. Also remember "No external assets" ✓ all procedural.

Let me also think about boat shadow over water — not visible (ocean not receiving). The boat might look floaty without reflection/shadow... Add a fake blob shadow under the boat: circular dark ellipse (CircleGeometry radius 2.2) dark blue-black translucent on a plane just above water at y=0.02, positioned at boat pos each frame, rotation.x = -π/2, follow boat x/z, scale (1.5, 1.1 * ...). Subtle (opacity 0.35). Cheap and very effective. Add it: material MeshBasicMaterial({ color: 0x04202f, transparent: true, opacity: 0.32, depthWrite: false }). Renders on top of ocean? depthTest true, at y=0.05 but waves up to 1.98 — blob would clip under waves. Put blob at y = heightAt(boat x,z,t) + 0.02 each frame — follows waves ✓ and follows boat yaw rotation.

Boat shadow mesh: renderOrder after ocean fine.

Add boat shadow to boat group? No — separate, follow position. Note: it would also appear over island if boat near shore — boat is in water outside shoreline, fine.

Actually with fresnel the ocean looks glossy; adding blob shadow adds grounding. Also add soft wake? skip.

Alright, also double check: "Expose the island ... it receives shadows" — island mesh receiveShadow = true ✓. "__leaves" leaf InstancedMesh ✓ castShadow.

Boat shadows: traverse set castShadow = true. Decks receiveShadow true.

One more consideration: leaves sway should look like wind — add gust: gust = Math.max(0, Math.sin(t*0.23)) * 0.06 — variable strength. ✓

Instanced leaves and InstancedMesh in three: count fixed; set instanceMatrix needsUpdate ✓.

Final code writing — I'll be thorough and careful about TS strictness.

Also `(window as any).__ocean = { heightAt, time: () => waveTime };` — waveTime is let in scope ✓.

Edge: clock.getDelta on first frame returns big/tiny — clamp dt ✓.

Camera exact position: after controls creation, call controls.update() once — update doesn't move camera unless damping/inputs ✓ (it sets camera lookAt target — which would change camera position rotation ONLY if position/target differ — update recomputes camera position? OrbitControls.update reads current camera position & re-sets quaternion to lookAt target — camera position unchanged, looking at (0,2,0) ✓. Camera starts (35,12,35) with lookAt(0,2,0) — consistent ✓.

Damping requires controls.update per frame ✓.

Now — check that leaf geometry normals: computeVertexNormals on indexed geometry gives smooth-ish; creases ok.

Let me also add a faint "sun glitter path" to ocean — covered by specular streak.

Write the code now.

Additional bits:
const ground = 0x? not needed.

Palm coconut instanced: 
```ts
const cocoGeo = new THREE.SphereGeometry(1, 8, 6);
const cocoMat = new THREE.MeshStandardMaterial({ color: 0x5f4630, roughness: 0.8 });
const coconuts = new THREE.InstancedMesh(cocoGeo, cocoMat, palmsData.length * 3);
let ci = 0;
dummy = new THREE.Object3D();
palmsData.forEach(p => { for (k=0;k<3;k++){ 
  const a = (k/3)*Math.PI*2 + rnd()*0.8;
  dummy.position.set(p.crown.x + Math.cos(a)*0.28, p.crown.y - 0.18 - rnd()*0.12, p.crown.z + Math.sin(a)*0.28);
  dummy.scale.setScalar(0.12 + rnd()*0.05);
  dummy.updateMatrix();
  coconuts.setMatrixAt(ci++, dummy.matrix);
}});
coconuts.castShadow = true;
```
Note rnd order with leavesData — deterministic fine.

Trunk bake:
```ts
const TRUNK_BEND = 1.35;
const trunkGeo = new THREE.CylinderGeometry(0.16, 0.32, 1.0, 10, 8);
const tpos = trunkGeo.attributes.position;
const tcolors = new Float32Array(tpos.count * 3);
const trunkColA = new THREE.Color(0x8a6a48), trunkColB = new THREE.Color(0x5e4530);
for (let i = 0; i < tpos.count; i++) {
  const y = tpos.getY(i); // -0.5..0.5
  const ny = y + 0.5;
  let x = tpos.getX(i), z = tpos.getZ(i);
  // radius taper handled by cylinder; bend:
  x += TRUNK_BEND * ny * ny;
  // ring bands
  const band = 0.5 + 0.5 * Math.sin(ny * 26.0);
  const shade = 0.82 + 0.18 * band;
  const c = trunkColA.clone().lerp(trunkColB, 0.35 + 0.35 * band).multiplyScalar(shade);
  tpos.setXYZ(i, x, y, z);
  tcolors[i*3] = c.r; tcolors[i*3+1] = c.g; tcolors[i*3+2] = c.b;
}
trunkGeo.setAttribute('color', new THREE.BufferAttribute(tcolors, 3));
trunkGeo.computeVertexNormals();
```
Trunk material: MeshStandardMaterial({ vertexColors: true, roughness: 0.9, color: 0xffffff }) — vertex colors multiply material color; keep white.

Bend applies x shift with scaled ring color ✓. Note computeVertexNormals after bend — cylinder normals recalculated — ok.

Palm mesh:
```ts
const palmGroup per palm? create trunk mesh & q:
const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(tiltX, yaw, tiltZ, 'YXZ'));
const trunk = new THREE.Mesh(trunkGeo, trunkMat);
trunk.scale.set(bend / TRUNK_BEND, trunkH, 1);
trunk.quaternion.copy(q);
trunk.position.set(px, py, pz).add(new THREE.Vector3(0, trunkH/2, 0).applyQuaternion(q));
trunk.castShadow = true; trunk.receiveShadow = true;
scene.add(trunk);
const base = new THREE.Vector3(px, py, pz);
const crown = base.clone().add(new THREE.Vector3(bend, trunkH, 0).applyQuaternion(q));
```

Leaves instanced per palm:
```ts
for (let l = 0; l < LEAVES_PER_PALM; l++) {
  const yawL = (l / LEAVES_PER_PALM) * Math.PI * 2 + palmYaw * 0.5 + rnd() * 0.35;
  leafData.push({ crown, yaw: yawL, pitch: 0.5 + rnd() * 0.4, len: 0.85 + rnd() * 0.35, phase: rnd() * Math.PI * 2, palmPhase: palmYaw * 2 });
}
```

Update per frame, instance idx sequential.

Leaves geometry: set vertexColors colors; material vertexColors true. setColorAt tints.

Alright — all set. Also leaves frustumCulled = false.

Clouds:

```ts
function makeCloud(x, y, z, s) {
  const group = new THREE.Group();
  const mat = cloudMat;
  const parts = [[0,0,0,6,1.7,3.2],[3.4,0.3,0.6,3.6,1.3,2.3],[-3.2,0.25,-0.5,3.8,1.4,2.4],[0.8,0.9,-0.4,3.2,1.2,2.2]];
  for (const [px, py, pz, sx, sy, sz] of parts) {
    const m = new THREE.Mesh(cloudGeo, mat);
    m.position.set(px, py, pz); m.scale.set(sx, sy, sz);
    group.add(m);
  }
  group.position.set(x,y,z); group.scale.setScalar(s);
  return group;
}
cloudGeo = new THREE.SphereGeometry(1, 7, 5);
```
Use SphereGeometry with flatShading — low-poly clouds look cartoonish-nice. But standard material flat shading sphere — chunky low-poly cloud. OK.

Cloud material: MeshStandardMaterial({ color: 0xffffff, roughness: 1, flatShading: true, transparent: true, opacity: 0.9, emissive: 0x111417? no, keep emissive 0 }). fog: default true ✓.

Clouds cast no shadow ✓.

Position: 4 clouds.

Clouds animate: drift slowly x += dt*0.4, wrap around ±120? Keep subtle: group.position.x = base + sin(t*0.02)*2.

Now final code assembly. Also think about shadow of sail onto deck — deck receiveShadow ✓.

Also: `boat.traverse(o => { if (o instanceof THREE.Mesh) { o.castShadow = true; o.receiveShadow = false; } })` — hull receive? sail/deck receive true; fine: set receiveShadow true on hull/cabin/deck.

Sun target adding: scene.add(sun); scene.add(sun.target) required ✓.

Materials envMapIntensity: set for island/rock/trunk/leaves/boat/sail/clouds ≈ 0.5.

Now: Does ShaderMaterial ocean get tone-mapped? With renderer.outputColorSpace sRGB and toneMapping ACES, custom ShaderMaterial: gl_FragColor goes through...? For ShaderMaterial, tone mapping and color space conversion are NOT applied automatically! Important: When using ShaderMaterial, tone mapping/colorspace chunks must be included manually: `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`. In newer three versions, ShaderMaterial does apply tone mapping if material.toneMapped = true? Hmm — Actually for ShaderMaterial, the tonemapping_fragment and colorspace_fragment chunks are NOT automatically added; you must add them. The renderer sets defines? For built-in materials these chunks are included. For raw ShaderMaterial, we must append:

gl_FragColor = vec4(col, 1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment> — wait order: standard: fog applied in linear space BEFORE tonemapping? In built-in materials: `fog_fragment` comes after tonemapping? Check order in e.g. meshphysical: they do:
#include <opaque_fragment>? then #include <tonemapping_fragment>, #include <colorspace_fragment>, #include <fog_fragment>, #include <premultiplied_alpha_fragment>? Actually current three (r160+): 
```
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
```
Hmm — actually in three's meshphysical_frag the sequence at the end is:
```
#include <output_fragment>? 
```
Let me recall r152: 
```
#include <emissivemap_fragment>
...
vec4 diffuseColor ...
#include <normal_fragment_begin> ...
#include <opaque_fragment> (= outgoingLight)
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
#include <premultiplied_alpha_fragment>
#include <dithering_fragment>
```
Yes: tone mapping then colorspace then fog — fog mixed in display space (makes sense-ish). fog_fragment uses gl_FragColor ✓. So in fragment shader:
gl_FragColor = vec4(col, 1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
✓.

Keep constants/colors as linear? I pass colors via uniforms created with new THREE.Color(hex) — in three r152+ with color management enabled, Color(hex) is converted to linear-srgb working space ✓ (THREE.ColorManagement.enabled default true). So passing uniforms as Color gives linear-space values in shader — consistent with tone mapping ✓.

Output colorspace_fragment converts linear → sRGB ✓ (chunk uses `gl_FragColor = linearToOutputTexel(gl_FragColor);`).

Similarly fog color from uniforms (fogColor) — fog applied in sRGB space after colorspace ✓ matches built-in.

Same for Sky addon — it's designed for tone mapping (sky is in linear...). Sky material includes its own tonemapping? Sky.js shader — it has `#include <tonemapping_fragment>` and colorspace — yes Sky includes those. ✓

Now write everything.

Bath the sun spec streak: fine.

Also should boat cast shadow onto water — blob fake shadow covers.

Alright, final code:

Potential TS strictness: indexing WAVES as readonly; foam color uniforms typed. `(sky.material as THREE.ShaderMaterial)`.

For leaf instancedMesh: `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);`

Set frustumCulled false.

Let me also double check OrbitControls maxPolarAngle < π/2 to keep camera above water — camera height 12-ish from orbit could go below if user orbits; limit maxPolarAngle = 1.52 (~87°) ✓ minDistance 8 maxDistance 160.

Leaves update function: uses time param passed.

Boat state variables: boatPitch etc. Initialize on first frame to targets.

Order of code: create renderer/camera/scene/lights/sky → environment → ocean → island → palms → rocks → clouds → boat → blob → controls → expose → loop.

Also I should double check the sail uses MeshStandardMaterial with `side: THREE.DoubleSide`. ✓ And DoubleSide shadow: shadows on backfaces — fine.

Sail normal direction might be dark from one side due to backface normal flip — three handles DoubleSide normals in lighting automatically ✓.

Now leaf instanced colors: `leaves.setColorAt(i, new THREE.Color().setHSL(0.35, 0.35, 0.5))`? setColorAt expects color; use tint multipliers: new THREE.Color(0.9 + 0.12*rand, 1.0, 0.88 + 0.12*rand). These will clamp in shader? Ring buffers RGBA float; values >1 allowed but avoid.

Also note setColorAt before adding? order doesn't matter; set flag after loop: leaves.instanceColor.needsUpdate = true (guard instanceColor possibly null — after setColorAt it exists).

Now, the equation for leaf droop in update: φ (pitch) = basePitch + sway. Quaternion: qy(yaw) * qz(-φ). Leaf baked droop (y = -1.3 t²) plus pitch — combined nice arc.

Hmm — one subtlety: baked droop means leaf +X direction starts horizontal then droops; adding pitch rotates entire leaf down by φ. Good.

Coconuts below crown at y -0.18.. -0.3 relative crown. Crown local — no orientation needed, world offsets ✓.

Trunk shadow cast onto island ✓ shadow cam covers radius 40 — island 20 ✓ boat at 19 half-within... boat shadow cam area 40 covers boat ✓ but boat doesn't need to receive from island shadow... The sun direction mostly along -? Light from (0.546,0.53,-0.65): shadow direction toward (-0.546, -0.53, 0.65) — island at origin would cast shadow toward boat zone (boat at (+12,+14) direction from island is (+x,+z) — shadow falls toward (-x, +z) — boat at (+x,+z) is on opposite side — ok island shadow falls elsewhere, might hit water elsewhere — irrelevant.

Boat pitch sample points: bow at pos + fwd*1.9 — but boat hull extends ±2.2 — ok.

Also initial boat position y — start setting boat.position.y = heightAt + 0.42 first frame.

Let me also consider "generate gradient sky" — Sky addon ✓ with visible sun ✓.

Now writing the entire file. I'll be meticulous.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- utilities ----------
let seed = 1234567;
function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }

function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
function valueNoise(x: number, y: number): number {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi), b = hash2(xi + 1, yi), c = hash2(xi, yi + 1), d = hash2(xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function smoothstep(e0: number, e1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
  return t * t * (3 - 2 * t);
}
```

Renderer/camera/scene/renderer...

Also resize.

Then waves, island, sky, lights, env, ocean, palms, coconuts, leaves, rocks, clouds, boat, blob shadow, controls, loop.

Now writing final answer. Length ~500 lines. Ensure no unused imports. Ensure `THREE.Clock` used.

For unused maybe skip `valueNoise`? Used by island ✓.

Details of island color:

```ts
function vertexColor(x: number, z: number, y: number, slope: number): THREE.Color {
  const n = valueNoise(x * 0.5 + 9.2, z * 0.5 + 4.4);
  const wet = smoothstep(0.6, 0.1, y); // 0 at higher y... 
```
Careful smoothstep(0.6, 0.1, y) has e0>e1 — my JS smoothstep handles since e1<e0 → denominator negative — works: (y-0.6)/(-0.5) → y=0.1 → 1.0 ✓ y=0.6 → 0. ✓ Actually JS smoothstep is fine with e0>e1 (clamp handles).

```ts
  const c = new THREE.Color();
  if (y < 1.3) {
    const wet = smoothstep(0.75, 0.0, y); // 1 when very low
    c.setHex(0xe9d6a3).lerp(new THREE.Color(0xcdb786), wet);
  } else {
    // grass mix with variation and dry patches
    const gBase = new THREE.Color(0x2e7d3d);
    const gBright = new THREE.Color(0x65a851);
    const g = gBase.clone().lerp(gBright, n);
    const rock = new THREE.Color(0x7f7a6e).lerp(new THREE.Color(0x59544c), smoothstep(3.5, 7.5, y));
    const rockAmt = Math.max(smoothstep(0.75, 1.35, slope), smoothstep(5.4, 7.2, y));
    c.copy(g).lerp(rock, Math.min(1, rockAmt));
    // blend back to sand near beach
    c.lerp(new THREE.Color(0xe7d5a2), 1 - smoothstep(0.95, 1.9, y));
  }
  const v = 0.9 + 0.2 * valueNoise(x * 1.5 + 3.0, z * 1.5 + 8.0);
  c.multiplyScalar(v);
  return c;
}
```

smoothstep in JS given handle large range ✓.

Now island mesh:

```ts
const isGeo = new THREE.PlaneGeometry(56, 56, 130, 130);
isGeo.rotateX(-Math.PI / 2);
{
  const pos = isGeo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) pos.setY(i, islandHeight(pos.getX(i), pos.getZ(i)));
  isGeo.computeVertexNormals();
  const cols = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i), y = pos.getY(i);
    const e = 0.55;
    const sx = (islandHeight(x + e, z) - islandHeight(x - e, z)) / (2 * e);
    const sz = (islandHeight(x, z + e) - islandHeight(x, z - e)) / (2 * e);
    const slope = Math.hypot(sx, sz);
    const c = vertexColor(x, z, y, slope);
    cols[i*3] = c.r; cols[i*3+1] = c.g; cols[i*3+2] = c.b;
  }
  isGeo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
}
const island = new THREE.Mesh(isGeo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0 }));
island.receiveShadow = true; island.castShadow = true; island.material.envMapIntensity = 0.45;
scene.add(island);
```

Note: island casts shadows onto boat? boat far away. ok.

Rocks positioned; DodecahedronGeometry.

Now ocean mesh. Also ocean polygonOffset not needed.

Boat hull taper function:

```ts
function taperHull(geo, halfLen, halfWid) {...}
```
Simple inline.

Hull: BoxGeometry(1.7, 1.15, 4.4, 4, 5, 12). Vertices:
```ts
const hp = hullGeo.attributes.position;
for (i...) {
  let x = hp.getX(i), y = hp.getY(i), z = hp.getZ(i);
  const xn = z / 2.2;
  const wf = Math.pow(Math.max(0.08, 1 - xn * xn), 0.42);
  x *= wf;
  y += xn * xn * 0.42;               // sheer (bow/stern rise)
  if (y < 0) y *= 0.55 + xn * xn * 0.0; // hmm
```
Reduce bottom volume: y < 0 → y *= 0.5; bottom rise = rocker already via y += xn²*0.42 (both sides rise at ends ✓). Bottom ~ -0.575*0.5 + 0.42*xn² → at ends y_bottom = -0.29+0.42 = +0.13 (keel rises above rim baseline — fine at ends).
Apply also slight center X bulge? keep.

Wait `y += xn*xn*0.42` — rim at center top = 0.575, at ends = 0.575+0.42 = 0.995 ✓ cockpit-ish.

Deck: tapered box (1.5, 0.16, 4.05, 3, 1, 10): same taper wf*0.95, no sheer (flat), y center 0.60? Deck flat: no rise. Position y = 0.60 — hull rim center top 0.575 → deck slightly above ✓.

Cap rail: (1.62, 0.10, 4.28, 3, 1, 10) taper wf*0.99 color dark brown. y = 0.63.

Cabin: box y 0.68..1.55: BoxGeometry(1.15, 0.88, 1.5) position y = 1.12 (0.68+0.88 = wait position = 0.68 + 0.44 = 1.12) z = -0.95.
Roof: (1.32, 0.12, 1.72) y = 1.61? cabin top = 1.12+0.44 = 1.56. roof center y = 1.62, z = -0.95.
Roof color terracotta; cabin color cream; roof corners maybe skip.

Chimney: cylinder r0.09 h0.35 at (0.28, 1.75, -1.15).

Mast: (0.06, 0.10, 3.7) center y = 0.68+1.85 = 2.53, z = 0.55. Top 4.38.
Boom: cylinder r 0.045 length 2.9 rotated: geometry translate? Create CylinderGeometry then mesh.rotation.x = Math.PI/2 → axis along Z? Rotating cylinder about X by π/2: axis Y → ... vector (0,1,0) rotated by X +90°: (0, cos90, sin90) = (0,0,1) ✓ along Z. Mesh position (0, 1.25, 0.55-1.45+0.0?) boom spans z from 0.55 to -2.35: center z = -0.9, y = 1.18. But rotateX on geometry: geometry.rotateX(Math.PI/2) then mesh no rotation — equivalent.
Sail at (0, 1.22, 0.55). Sail height 2.35 → top 3.57; mast top 4.38 with flag. OK.
Flag: pennant near top of mast y 4.3.

Fore stump pole at bow: small cylinder tilted: position (0, 1.05, 1.95), rotation.x = -0.5, height 0.9.

Rudder: box (0.07, 0.45, 0.3) at (0, -0.5, -2.15), rotation.x = 0.15.
Keel: box (0.14, 0.28, 2.7) at (0, -0.62, -0.2).

Check hull bottom center: -0.575*0.5 = -0.29?? Bottom after rocker: center y_bottom = -0.2875 → hull depth at center below water: boat floats with y offset 0.42: hull bottom at 0.42-0.29 = 0.13 above water?? Wait boat origin y = water + 0.42. Hull local bottom -0.29 → world 0.42-0.29 = 0.13 — hull floats mostly above water; want ~0.3 units hull in water: boat y = h + 0.15? Hull rim 0.575 → deck 0.60 above water at center. Set boat offset y = h + 0.0? Then hull bottom at -0.29 below water ✓ and deck at 0.60 — nice freeboard. But then hull bottom -0.29 vs hull rocker at bow — fine. Set bobOffset = 0.08. Blob shadow at water level.

Total hull extent y -0.29..0.575. Set offset 0.10. Deck 0.70 above water ✓ mast top ~4.4 above water ✓.

Sail foot at 1.18 local → world ~1.28.

Boat bobbing smoothing factor.

Blob shadow position: (bx, hC + 0.06, bz) with rotation.x = -π/2 and rotation.z = -yaw? For a circular blob no rotation needed; use ellipse: scale (1.35, 1, ... ) circle radius 1.9; rotate about z so ellipse aligns with boat yaw: mesh.rotation.set(-π/2, 0, 0) then rotation.z = -yaw? After rotation.x=-π/2, local Z rotation... set mesh.rotation.order = 'ZXY'? Simple: blob circle rotated -π/2 about X, and rotate via mesh.rotation.y? After rotation.x applied, changing rotation.z rotates in-plane? Ugh. Simpler: use symmetric blob (radius 1.7) without yaw alignment. Circle scaling along hull length: geometry circle scaled along one axis before rotation: ellipseGeometry? Create circle geo, scale(1.9, 1, 1.15) baked into geometry (after rotating geometry: geometry.rotateX(-π/2) then geometry.scale(1.9, 1, 1.2)) — then mesh.rotation.y = yaw aligns ellipse with boat ✓.

Blob material depthWrite false, transparent, opacity 0.3, color 0x06222e. Slight offset y = hC + 0.04 — but waves crests may shadow it — fine.

Blob rotation.y = yaw ✓.

Now double-check leaves cast onto island — leaves y high (island top ~6-7 + crown 5 → ~11) shadow cam top 40 ✓.

Instanced leaves positions = crowns cached (static) ✓ recomputed? Trunk doesn't sway — static ✓.

Now count draw calls: island 1, rocks 6, trunks 6, leaves 1, coconuts 1, clouds 4 groups × 4 meshes = 16, boat ~12, ocean 1, sky 1, blob 1 → ~45 — great.

Now write the full file. Also remember the renderer canvas appended ✓. Camera initial lookAt(0,2,0) ✓ + controls.target = (0,2,0).

One more thing: `new THREE.PlaneGeometry(56,56,130,130)` — 130*130*2 = 33.8k tris ✓.

Island edge: at plane edge (28), h = -1.8*(...) ≈ -1.8. Visible sliver of island side underwater — covered by ocean ✓ (opaque, covers below y=0? ocean at varying heights 0±1 — at wave troughs -1.07, island side between -1.8 and -1.07 might show through?? Ocean troughs dip to -1.0; island seabed skirt at -1.8 with vertical sides at edge of plane... The island plane bottom extends to x=28 where it starts next to... hmm, the island plane edge at 28 with height -1.8: there are actually two faces... the plane is one-sided top face; plane edge at y=-1.8 would show a gap below it down to... Nothing visible below (background ocean? no, ocean at -1.0 dips above the island's edge -1.8?? The island plane edge y=-1.8 is BELOW ocean's trough -1.0 → ocean surface is ABOVE island edge — meaning the island skirt is underwater; if ocean troughs below -1.8 somewhere... trough min is -1.0 so ocean always covers island edge ✓ (island edge -1.8 < -1.0). But the horizontal distance: island edge at r=28; waves at that point have same height ✓ uniform coverage ✓. Good. But is island cap edge visible beyond... no, it's submerged ✓.

Ocean extends to 210 — far edge fully fogged ✓ (fog far 235? choose far 230 → 210-ish... distance from camera to farthest ocean corner (radius 210) ≈ 210 + 51 = 261 > fog far 230 → fully fog color ✓). Set fog far 225.

Hmm, sky horizon: the Sky's horizon band color is whitish-blue; fog color 0xc6d6e4 blends ✓.

Now let me write it all. Also remember shadow camera — includes boat at 19 distance ✓ ±40 covers.

I also want slight ambient light? Hemisphere covers.

Double check: `renderer.info` not needed.

Let me write out now.

Also add `leaves.instanceColor.needsUpdate = true` guarded.

Also `void firstFrame` etc.

Check three r160 API: `new THREE.CylinderGeometry(top, bottom, height, radialSegs, heightSegs)` ✓.

Cloud sprites receive? no.

Final concern — the ocean shader "uSunDir" — reflect uses -V... fine.

Gl\u0007SL when used with ShaderMaterial: attributes position/normal auto ✓ (declaration injected: `attribute vec3 position;` etc. auto-prepended for ShaderMaterial ✓).

varying names fine.

Write it.

One more check — ocean fragment: `uniform vec3 uSkyZenith;` used with pow(R.y, 0.55) — fine.

The leaves instance rotation when pitch negative? basePitch always positive droop ✓.

Shadow: three r160 — `sun.shadow.camera.updateProjectionMatrix()` not required when setting before first render? Setting via properties then needs update — three handles when shadow camera needs update? Setting camera properties directly requires manual updateProjectionMatrix() to take effect for shadow map. Do: sun.shadow.camera.left = -42; etc. then sun.shadow.camera.updateProjectionMatrix(). Actually three's DirectionalLightShadow updates the shadow camera in updateMatrices? It computes matrices but doesn't auto-call updateProjectionMatrix. Known requirement: set properties then call camera.updateProjectionMatrix() — yes, do that explicitly.

OK writing now. Also note: for sail — DoubleSide and material flatShading false; computed normals per-face? computeVertexNormals with indexed geometry gives smooth normals ✓ good for sail.

Coconuts matrix: dummy Object3D.

Let me write the final code.

Also group boat: for shadow, traverse check o instanceof THREE.Mesh → castShadow = true; receiveShadow = (material type deck/cabin/roof)? Set receiveShadow true for hull/deck/cabin (they're also casting) ✓ fine (self-shadow minor).

Now regarding `flatShading` for rocks — dodecahedron detail 0 with flat normals — use flatShading: true? Standard material flatShading works with dodecahedron — crisp facets ✓ nice for rocks.

Time to write. I'll also include basic README-ish comments minimal.

Let me also double check no `Math.random()` nondeterminism — used rnd everywhere ✓ (some spots use fixed values fine).

Boat float: sample hC at boat center; y = hC + 0.10.

Now, the water's uTime uniform updated before render ✓ boat reads waveTime (same) ✓.

The `__ocean.time()` — exposed function reading latest waveTime ✓.

Also compose camera aspect with window.innerWidth/Height ✓.

Edge case: leaf geometry sin at t=0 → w = 0.001 (min) ok.

Let me make sure `maxWidth` 0.5 gives leaf ~1.0 wide × 2.9 long — reasonable palm frond.

Alright, write it.

Also include `(window as any).__sun = sun;` etc.

Let me finalize leaf time-update: allocate inside update — allocation per frame of few objects ok but reuse statics for cleanliness.

I'll now write out the complete file carefully.