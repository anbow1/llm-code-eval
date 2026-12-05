We need to produce a single TypeScript file that compiles with tsc --strict. Requirements are long. Let's design carefully.

Key parts:

1. Ocean: PlaneGeometry 400x400, segments ≤256 (use 220). ShaderMaterial with Gerstner waves (at least 3 directional waves), vertex shader displaces position, computes normals analytically (Gerstner provides normals). Fragment: deep/shallow color, Fresnel reflection of sky color (use approximate sky gradient or sample uniform sky colors), sun specular, foam near crests (steepness/jacobian) and near shore (distance from island radius). Expose __ocean.heightAt via the same JS implementation of the waves as in the shader (sum of vertical displacements; Gerstner: y = sum amplitude * sin(dot(dir, pos)*freq + time*speed), ignoring horizontal displacement).

Wave parameters must be identical in GLSL and JS. Define a const array of waves: {dirX, dirZ, amplitude, wavelength, speed}. Write shader code that injects constants via string generation from the same array. Good.

heightAt(x, z, t): sum of a_i * sin(k_i * dot(d_i, (x,z)) + ... ). For Gerstner with sharpness, the vertical is a*sin(theta). Standard Gerstner: P.x += Q*a* D.x*cos(theta); y = a*sin(theta); theta = w*dot(D, xz) + ... Actually the direction: theta = k * dot(D, p.xz) - speed * t? Let me define: wave number k = 2π/λ, angular freq ω = sqrt(g*k) (deep water) or just a constant speed. Simpler: theta = k*dot(D,p) + ω*t (phase). Use ω chosen per wave. Use phase velocity: theta = k*(dot(D,p) - c*t). So height = a*sin(theta). JS matches.

Compute normals in vertex shader: for Gerstner, there are known formulas. Simpler approach: compute normals analytically from derivative of sum-of-sines approximation ignoring horizontal displacement? That will give slightly different look but fine. Actually for lighting we want normals from the actual displaced surface. Let's do it properly with Gerstner normal formula:

For Gerstner waves, tangent/binormal accumulation:
For each wave: 
B = (1 - Q? ) Standard:
```
vec3 tangent = vec3(1,0,0); vec3 binormal = vec3(0,0,1);
// accumulate
float k = 2π/λ; float c = sqrt(1/k * g)? 
```
Known GPU Gems formula:
wave: 
 WA = amplitude, WL wavelength, T period, d0 direction, Q steepness.
 w = 2π/T, k=2π/WL? Actually w^2 = g k.
 f = w * dot(d0, p0) - w * t? Phase: f = k*dot(d0,x) - w*t? Common: f = 2π*( dot(d0, x)/WL - t/T ).
 c = sqrt(g/k) phase speed? For simplicity use w directly.

Then displacement:
s = sin(f), cs=cos(f)
pos.x += Q*WA*d0.x*cs
pos.z += Q*WA*d0.y*cs
pos.y += WA*s

Accumulate:
WA over waves:
normal.x -= d0.x * (Q*w*WA*cs)? Let me recall GPU Gems Chapter 1:

```
tangent.x += -Q*WA*Q? 
```
The formulas from the article "Real-Time Ocean Water Using Perlin Noise"? The standard "interactive water" by Tile? Let me derive quickly.

Surface param: P(u,v) = (u,0,v) + Σ Q*a*d_i*cos(f_i) for horizontal, y = Σ a*sin(f_i), where f_i = k(d_i·(u,v)) - ω t.

Tangent T = ∂P/∂u = (1,0,0) + Σ Q*a*(d_i.x,0,d_i.z)*(-sin(f_i))*k*(d_i.x) plus y derivative: Σ a*cos(f_i)*k*d_i.x in y.
So T = (1 - Σ Q a k d_i.x^2 sin f, Σ a k d_i.x cos f, - Σ Q a k d_i.x d_i.z sin f).
B = ∂P/∂v similarly: T' = (-Σ Q a k d_i.x d_i.z sin f, Σ a k d_i.z cos f, 1 - Σ Q a k d_i.z^2 sin f).
N = normalize(cross(B, T))? Cross of (∂P/∂u × ∂P/∂v) gives upward? Let's compute: T × B should give +y if flat. T=(1,0,0), B=(0,0,1): T×B = (0*1-0*0, 0*0-1*1, 0) = (0,-1,0). So B×T = (0,1,0). N = normalize(cross(B, T)).

Great, we can implement this in the vertex shader with a loop over e.g. 4-5 waves with uniform arrays. Use arrays of vec4: dir(xy), amplitude w steepness?, wavelength... Simpler: pass arrays: uWaveDir[N] vec2, uWaveParams[N] vec4 = (amplitude, waveNumber k, omega w, steepness Q). Loop with #define WAVES 5 or use constant int loop with uniform arrays; GLSL ES 3.0 supports dynamic loops; three uses GLSL 3.00 es for WebGL2. Loops with constant bounds are safe. Let's use const int NUM_WAVES = 5 and uniform arrays with fixed size, loop i<NUM_WAVES.

Compute f_i = dot(d, xz)*k - w*t? Using time uniform uTime.

JS heightAt: sum a*sin(k*dot(d,(x,z)) - w*t). time(): maintain waveTime that increments with delta * timeScale, and pass same to uniform. Must match: shader uTime = waveTime.

2. Foam near shore: island radius ~ 20 (30-40 across). Foam where distance from origin < shoreRadius + something and near waterline. Actually shore foam: a band around the island where water depth ~ 0. Island height function: we can define island height h(x,z) in JS and also compute approximate "shore proximity" in fragment shader by passing world position and computing a radial falloff. Simpler: foam factor = smoothstep based on distance from center: islandRadius ≈ 18; foam when dist < 22 and dist > 14? The shoreline where island height = 0. Define island height profile: h(r) = peak * (1 - (r/R)^2)? Let's design island: radius R=19, height 9. Height function: for r<R: h = peak * (cos(r/R * π)*0.5+0.5)^1.2 maybe with noise. Water at y=0. So shoreline at r where h=0. If h = peak * smooth bump, h=0 at r=R. Shore foam ring near r≈R: foam = smoothstep(R+3, R, dist) etc. Plus wave crest foam: use Jacobian approximation or height near max: foam where displacement high & steep. Compute in fragment via vFoam varying from vertex: crest factor = smoothstep(0.6,1.2, disp) plus curvature. Also add noise? No textures but can use procedural hash noise in fragment. Keep moderate.

Fresnel: reflect sky: use a sky gradient function shared between sky dome shader and water fragment: compute skyColor from view direction y: horizon color to zenith color. Uniforms uSkyHorizon, uSkyZenith, uSunDir, uSunColor. Specular: Blinn-Phong with sun direction, high shininess, scaled.

Water fragment also mix deep/shallow by depth ~ distance from island? Shallow color near island (shallows) - nice: shallow water color for dist < R+8. Blend.

Also fog: ShaderMaterial must support fog: set fog:true and include fog pars chunks. Easier: use #include <fog_pars_vertex> etc in ShaderMaterial with material.fog = true and merge THREE.UniformsLib.fog into uniforms. In strict TS, that's fine.

Simpler: implement fog manually in shader: compute distance from camera, mix to fog color. We can use scene.fog color uniform manually. That avoids chunk complexities. But requirement: scene.fog blends far ocean into horizon — if water doesn't respect fog, far ocean will show hard line. Implement manual fog in water shader using uFogColor and uFogNear/Far matched to scene.fog (FogExp2 or linear Fog). Use linear Fog(color, near, far) e.g. (0xbfd8e8? matching horizon, 120, 380). Use sky horizon color for fog to blend.

Actually we can just include fog chunks properly; ShaderMaterial with fog:true and merging UniformsLib.fog, then #include <fog_pars_vertex> <fog_vertex> <fog_pars_fragment> <fog_fragment>. That is standard and works. But need vFogDepth? The chunks handle. Let's just do manual to keep control, passing uFogColor/uFogNear/uFogFar. Hmm but "scene.fog that blends the far ocean into the horizon" — scene.fog exists; water manually matching is fine. Use manual.

3. Boat: Group with hull (use a lathe or scaled boxes/cylinder?). Built from primitives: hull from extruded shape? Keep primitives: hull = box with tapered? Use CylinderGeometry? Nice boat: hull made from a "LatheGeometry"? Primitives allowed: Box, Cylinder, Sphere, Cone, Lathe? "built from primitives" — I'd interpret primitives as any built-in geometry. Use:

- Hull: use a shape via LatheGeometry? Simpler good-looking: create hull from a scaled/tapered box via custom BufferGeometry? Might be heavy. Alternative: use CylinderGeometry with radial segments and modify? Keep simpler: hull = group of: main hull box (4 x 1 x 1.8) with a bow cone (rotated cone) and stern. Deck box, cabin box, mast cylinder, sail as triangle from BufferGeometry (or ConeGeometry flattened). Add small details: railing? Keep ~6 meshes.

Better hull: use ExtrudeGeometry of a boat outline shape with bevel — looks good. ExtrudeGeometry is a primitive-ish. Let's do: Shape of hull top-view (pointed bow), extrude depth 0.9, then taper bottom? Extrude can't taper. Could use two extrusions. Alternatively use a custom BufferGeometry for hull with hand-placed vertices — more control but code heavy. 

Approach: hull from a lofted shape: define cross-sections along length, build BufferGeometry manually with a small helper. That's maybe 60 lines. It'll look like a real boat. Let's do a simpler decent approach:

Hull: use THREE.Shape for the side? Hmm.

Let's do manual hull: length 4 (x from -2 to 2), width 1.6, height 1.0. Stations along x with half-width and bottom y:
Stations: x=-2 (stern): w=0.55, bottom=-0.35; x=-1.2: w=0.75, bottom=-0.5; x=0: w=0.8, bottom=-0.55; x=1.2: w=0.55, bottom=-0.4; x=2 (bow): w=0.06, bottom=0.1 (raised bow). Deck line top y=0.25 for all, bow rises to 0.5.

Build: for each station, cross-section is a U shape: points from deck left edge down to bottom center up to deck right edge: e.g. 7 points: (-w, top), (-w*0.95, mid), (-w*0.5, bottom), (0, bottom*1.0?), (w*0.5, bottom), (w*0.95, mid), (w, top). Then connect stations with quads. Compute normals via computeVertexNormals. Add deck: a flat shape at y=0.22 filling the top (triangle strip across stations using width). Add gunwale? Keep.

That's fine. Alternatively use simpler but still nice: capsule-based. I'll write the lofted hull — it's fine, ~70 lines, deterministic.

Boat parts: hull (lofted), deck (flat lofted top or box), cabin (box with slight), mast (cylinder), boom? sail: main sail triangle (custom BufferGeometry, DoubleSide, slight curve?), jib sail. Flag? Keep 6+ meshes. castShadow on all meshes.

Boat motion: position base (12, 0, 14) with slow drift: base position slowly moves? "may drift slowly" — keep fixed base to be safe, maybe tiny circular drift radius 0.5. Keep within 25 units: (12,14) has radius ~18.4, drift 0.5 → 18.9 OK.

Each frame: x,z from base + drift; y = heightAt + offset (offset ~ 0.35 so hull sits in water: hull bottom at -0.55, deck 0.25; submerge: y = h + 0.15? Boat should sit with waterline around mid-hull: y offset maybe 0.1). Pitch/roll from sampling heightAt at bow/stern (x ± 2 along boat heading), port/starboard (z ± 0.8 perpendicular). Compute heading angle; boat faces e.g. toward island or along. Set boat.rotation via quaternion: roll = atan(slopeSide), pitch = -atan(slopeFront)... Use group.rotation.order 'YXZ': rotation.y = heading; rotation.x = pitch; rotation.z = roll.

Pitch: if front higher than back, boat pitches up: rotation.x? With boat local +x forward, rotation.z? Let's set boat forward along local +x. Then pitching (bow up/down) is rotation about z axis: rotation.z = -atan(dY/dX_forward)? For local +x forward, rotation about local z by angle θ moves +x toward +y for positive θ? Rotation about z: x' = x cosθ - y sinθ... point (1,0,0) → (cosθ, sinθ,0). So positive rotation.z lifts bow. So pitch = atan((hFront - hBack)/(2*halfLen))... but sign: bow up when front higher: rotation.z = atan2(hF - hB, frontDist+backDist)? Fine.

Roll about x axis: point (0,0,1) → rotation about x: (0, cosθ*0 - sinθ*1? ) Rotation about x: y' = y cosθ - z sinθ; z' = y sinθ + z cosθ. Point (0,0,1) → (0, -sinθ, cosθ). So positive rotation.x lowers starboard (+z). We want side where water is higher to be lifted: roll = -atan((hRight - hLeft)/width)? With forward +x, right side is -z? Let's just compute: sample beside at local +z and -z; roll = atan2(hPlusZ - hMinusZ, beam) * something, then set rotation.x = -roll? Let's derive: we want point at +z side to rise when hPlusZ > hMinusZ: need (0,0,1)→ y positive: y' = -sinθ >0 → θ<0. So rotation.x = -atan2(hP - hM, beamDist) * damp. Hmm sign check with quaternion approach might be cleaner but Euler fine. I'll verify: rotation.x = -Math.atan2(hP - hM, beam) gives positive y for +z point when hP>hM. Good. But wait local axes: group rotation YXZ: yaw first? THREE applies in order given by rotation.order; with 'YXZ', R = Ry * Rx * Rz. Local axes rotate accordingly; fine for small angles.

Also add slight bob smoothing? Not required. Use direct.

4. Island: PlaneGeometry (say 96x96 segments over 60x60? but ocean is 400; island plane 80x80 with 128 segments) displaced by height function with noise (value noise via hash in JS). Height: base radial falloff * (1 + noise). Ensure underwater parts go below (they'll be hidden by water; but plane extends to 40? Island ~ 30-50 across: use size 60, radial R=19 with falloff to zero at 19... beyond that height negative (seabed) down to -3. Vertex colors: sand below y<0.6, grass higher, rock on steep slopes. Compute per-vertex color by height & slope. Material MeshStandardMaterial with vertexColors:true, roughness. receiveShadow = true, castShadow = true maybe.

Height function must be shared with palm placement and shore foam. Define islandHeight(x,z) in JS:

```
function islandHeight(x,z){
  const r = Math.hypot(x,z);
  const R = 20;
  if (r > 26) return -4 ... 
```
Let's define: base = 9 * smooth bump: t = clamp(1 - r/22, 0, 1); bump = t^1.5? Actually want peak 5-15: peak ~8-10 with noise. Add noise: n = fbm(x*0.08, z*0.08) in [-1,1]; h = bump*(8 + 3*n) - (1-t)*... hmm need seabed: h = bump*(7+3n) - 3*(1 - t)? At r=0: t=1, h=7+3n (7..10). At r=22: t=0 → h=-3 (seabed). At r>22 stays -3? Maybe gradually: for r>22, h = -3 - (r-22)*0.05 clamp -8. Fine. Shoreline where h=0 → around r≈? bump*avg7.5 = 3 → t^1.5*7.5=3 → t^1.5=0.4 → t=0.54 → r≈10? Hmm that shrinks island. Let's use bump = smooth: t = clamp(1 - r/R,0,1), bump = t*t*(3-2t) (smoothstep). h = bump*(8+3n) + (bump-1)*3? Let's just: h = bump*(8+3n) - 3*(1-bump). At bump=0: -3; bump=1: 8+3n. h=0 when bump*(8+3n) = 3(1-bump) → bump ≈ 3/(11+.. ) ≈ 0.29 → smoothstep(t)=0.29 → t≈0.36 → r = 22*(1-0.36)=14. Island waterline radius ~14, diameter ~28 — need 30-50 across. Increase R to 30: shoreline r≈19 → diameter 38. Good. R=30, seabed -3 beyond r=30 gradually to -10 at r=60 (plane size 120? plane 120x120 with 200 segments? segments ≤? Ocean limit is 256; island unspecified but keep ≤ 180 segments, 120 size → 1 unit resolution ok). Hmm plane 120 with 180 segments fine.

Actually simpler: island plane 100x100, segments 160. R=28.

Palm trees: 6-8 palms placed at radius 8-16 where height > 1.2, get height from islandHeight. Trunk: curved — build with TubeGeometry along a CatmullRomCurve3 (primitives? TubeGeometry is fine) or stack of cylinders. Use TubeGeometry with radius taper? TubeGeometry has constant radius; acceptable, or build custom tapered tube. Use CatmullRomCurve3 + TubeGeometry(curve, 12, 0.18, 6) plus separate? Constant radius fine-ish; better taper: create custom via LatheGeometry bent? Keep TubeGeometry, radius 0.16, plus a few ring meshes? Keep simple: trunk mesh from TubeGeometry, material brown.

Leaves: ONE InstancedMesh with ≥30 instances, all palms combined. Leaf geometry: a curved frond — build from a PlaneGeometry bent? Use a simple custom geometry: a frond shape (elongated diamond) bent downward, or use a PlaneGeometry(0.5, 2.4, 1, 6) bent along length (curve down) and tapered width by scaling vertices. Then instance per leaf with matrix = palm crown position * rotation (yaw around trunk, pitch droop) * scale. Sway: each frame recompute matrices with wind: rotation offset = sin(time*freq + phase) * small angles. Store per-leaf base data (position, base quaternion params, phase). 30+ instances: 7 palms * 7 leaves = 49. 

Implement: leafBase geometry: create plane, then modify positions: for each vertex, y from 0..1 along length? Let's define geometry in local space: extends along +x from 0 to L=2.6, width along z w(x) = 0.35*sin(π * x/L)? plus droop: y = -droop * (x/L)^2 * 1.2? Actually droop applied via instance rotation, but baking curve looks better. Let's bake: y = -0.9*(x/L)^2, width taper w = 0.32 * (sin(π*min(x/L,1)*0.9+0.1))... keep simple: w = 0.3 * (1 - (x/L)) * something + root. Add central fold: y += |z| * 0.25 (V shape). Good enough.

InstancedMesh count 49, material MeshStandardMaterial green, side DoubleSide, castShadow true.

Per frame update: for each leaf: compute quaternion from yaw (around Y) + pitch (droop anim) + sway; compose matrix from crownPos + trunk offset... Leaves attach at top of trunk (crown). Precompute crown positions & per-leaf local transform (yaw angle, base pitch, phase, scale). Each frame: pitchAnim = basePitch + sin(t*1.2+phase)*0.06 + wind gust factor; matrix.compose(pos, quat, scale). setMatrixAt, instanceMatrix.needsUpdate = true.

5. Sky: Use Sky addon from 'three/addons/objects/Sky.js'. Configure turbidity, rayleigh, sun position matching directional light. Sky is a big box with shader; works with fog? Sky material has no fog; fine. Also need scene.fog color matching horizon. Sky with sun elevation ~ 18°, azimuth. Also set background? Sky addon mesh scale 450000 — with camera far maybe 2000. Scale 10000, far 20000. Sky addon works.

Alternatively custom gradient dome to guarantee fog blend. The requirement allows either. Sky addon gives nice look; but its horizon color vs fog color: pick fog color approximated from sky (sample? just pick a color). Use Sky + fog color matched manually (e.g. 0xcfe8f5 light blue) — might mismatch at horizon but acceptable. Hmm "blends far ocean into horizon" — water fog fades to fogColor; if fogColor differs from sky horizon there'll be visible band. We can compute sky horizon color by rendering? Simpler: use custom sky dome with our own gradient and use same uniforms for water — perfect match, and requirement satisfied ("gradient sky dome"). But Sky addon looks more "game". Could use Sky addon and also tune fog color by evaluating? Let's use Sky addon, and set fog color to a manually tuned value near horizon for that sun elevation. With rayleigh 2, turbidity 6, elevation ~20°, horizon is pale blue-white (0xc8dce8-ish). Good enough. Actually to be safe and cohesive, maybe custom gradient dome is better for matching. The prompt explicitly says "a gradient sky dome or the Sky addon". I'll use Sky addon for quality plus fog color tuned. Also add sun disc? Sky addon shows sun disc.

Hmm, one concern: Sky addon with tone mapping ACES will look decent. Set sky.scale.setScalar(20000)? Camera far must cover: far = 50000? Shadow camera separate. far 60000 fine with logarithmic? Not needed; depth precision for near=0.1 far=60000 might be okay-ish but z-fighting on island? Use near 0.5, far 20000, sky scale 8000. Fine.

Water reflection of sky: approximate with gradient function using horizon/zenith colors + sun glow. Provide uniforms uHorizonColor, uZenithColor, uSunColor, uSunDir. Compute skyColor(reflectDir) = mix(horizon, zenith, pow(max(r.y,0),0.5)) + sun glow pow(max(dot(r,sunDir),0),  ... ) * sunColor. Use in Fresnel mix and also specular.

6. Lighting: DirectionalLight sun color warm white, intensity ~3 (with physicallyCorrect? renderer.useLegacyLights default false in newer three; intensity for directional ~2-3 fine). Position = sunDir * 100. shadow.mapSize 2048. Shadow camera ortho covering island + boat: bounds ~ -30..30 x, -30..30? Boat at (12,14) within 30. But sun shadow camera oriented along light dir; set d=35. shadow.camera.left=-35 etc, near 1 far 200, bias -0.0005, normalBias 0.02? Use normalBias 0.5? For 400-unit ocean? Ocean receives shadows? Water ShaderMaterial doesn't receive shadows (fine). Island + boat within radius ~20, d=30 covers. Boat at radius 19 → include: d=32. mapSize 2048.

Hemisphere light: sky color / ground greenish, intensity 0.5. Maybe also ambient.

7. Renderer: antialias true, toneMapping ACESFilmic, toneMappingExposure ~0.75? Sky addon expects exposure ~0.5. Set exposure 0.6? We'll tune: exposure 0.7. outputColorSpace = SRGBColorSpace (default in recent three). shadowMap.enabled, type PCFSoftShadowMap.

8. Camera: PerspectiveCamera(55, aspect, 0.5, 20000), position (35,12,35), lookAt(0,2,0). No OrbitControls (simplest; allowed but optional). Keep static.

9. Resize handler.

10. __ready after first frame: in animation loop, after render, if !ready set true.

11. __ocean.heightAt & time.

Wave design (JS + GLSL identical):

```
type Wave = { dx:number; dz:number; amp:number; len:number; speed:number; steep:number };
const WAVES: Wave[] = [
  { dx: 1.0, dz: 0.3, amp: 0.32, len: 21, speed: ... },
  ...
];
```
Gerstner steepness Q such that Q*amp*k ≤ 1 to avoid loops. k=2π/len. Q_i = steepness param.

Define per wave: amplitude a, wavelength L, direction normalized (dx,dz), steepness q, phase speed c: ω = sqrt(g*k) with g=9.8: ω = sqrt(9.8 * 2π/L). For L=20: k=0.314, ω=sqrt(3.08)=1.755 rad/s. Good visible motion.

Choose 5 waves:
1: dir (1, 0.35) norm, a=0.35, L=23, q=0.55
2: dir (-0.7, 1) norm, a=0.22, L=13, q=0.5
3: dir (0.4, -1) norm, a=0.14, L=8, q=0.45
4: dir (1, -0.6)? a=0.09, L=5, q=0.4
5: dir (-1,-0.4) a=0.06, L=3.2, q=0.35

Crest-to-trough: sum amps up to ~0.86 → height range ~1.7 peak-to-peak with Gerstner sharpening. Within 0.5–2. Good.

Check Q sum constraint: For Gerstner no loops require Q_i * k_i * A_i? Condition: Q_i * A_i * k_i ≤ 1? Actually horizontal displacement derivative: Σ Q A k d_x^2 cos f ≤1. Q A k: wave1: 0.55*0.35*0.273=0.0526; w2: k=0.483, 0.5*0.22*0.483=0.053; w3: k=0.785,0.45*0.14*0.785=0.049; w4: k=1.257, 0.4*0.09*1.257=0.045; w5: k=1.963, 0.35*0.06*1.963=0.041. Sum ≈0.24 fine.

heightAt: 
```
function heightAt(x,z,t){
  let y=0;
  for (w of WAVES){ const k=2π/w.len; const om = Math.sqrt(9.8*k); y += w.amp*Math.sin(k*(w.dx*x+w.dz*z) - om*t); }
  return y;
}
```
GLSL identical with uniform arrays. Directions normalized in JS before sending.

Shader vertex:

```
uniform float uTime;
uniform vec2 uDir[NUM];
uniform vec4 uWave[NUM]; // amp, k, omega, q
varying vec3 vWorldPos; varying vec3 vNormal; varying float vCrest; varying float vFoam? 
void main(){
  vec3 p = position; // plane rotated? We'll rotate geometry -PI/2 X so position.xz? 
```
Careful: PlaneGeometry is XY plane. If we rotate mesh -Math.PI/2 about X, then in shader `position` is still local (x, y, 0). Better to bake rotation into geometry: geometry.rotateX(-PI/2) so local coords are x,z with y=0. Then displace p.y. Good.

```
  vec3 disp = vec3(0.0);
  vec3 tangent = vec3(1,0,0);
  vec3 binormal = vec3(0,0,1);
  for (int i=0;i<NUM;i++){
    vec4 wp = uWave[i];
    float k = wp.y; float a = wp.x; float q = wp.w; float om = wp.z;
    vec2 d = uDir[i];
    float f = k*dot(d, p.xz) - om*uTime;
    float s = sin(f), c = cos(f);
    disp.x += q*a*d.x*c;
    disp.z += q*a*d.y*c;
    disp.y += a*s;
    // derivative accumulation
    tangent.x += -q*a*k*d.x*d.x*s; tangent.y += a*k*d.x*c; tangent.z += -q*a*k*d.x*d.y*s;
    binormal.x += -q*a*k*d.y*d.x*s; binormal.y += a*k*d.y*c; binormal.z += -q*a*k*d.y*d.y*s;
  }
  vec3 n = normalize(cross(binormal, tangent));
```
Wait tangent starts (1,0,0) and we add deltas; binormal (0,0,1) plus deltas; cross(binormal, tangent) = N. Check flat: cross((0,0,1),(1,0,0)) = (0*0-1*0, 1*1-0*0, 0*0-0*1) = (0,1,0). Good.

vWorldPos = (modelMatrix * vec4(p+disp,1)).xyz; world model is identity except mesh position 0; fine.

vCrest = disp.y (or normalized) for foam: pass vDisp = disp.y.

Fragment:
```
uniform vec3 uDeepColor; uShallowColor; uSunDir; uSunColor; uHorizon; uZenith; uFogColor; uFogNear, uFogFar; uTime;
varying...
void main(){
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPos);
  float fresnel = pow(1.0 - max(dot(N,V),0.0), 5.0); fresnel = mix(0.02, 1.0, fresnel);
  vec3 r = reflect(-V, N);
  r.y = abs(r.y); // avoid below horizon
  vec3 sky = skyColor(r);
  // base water color by depth
  float distC = length(vWorldPos.xz);
  float shallow = smoothstep(30.0, 12.0, distC); // near island
  vec3 water = mix(uDeepColor, uShallowColor, shallow*0.85);
  // subsurface-ish: light through crest
  water += uDeepColor? 
  vec3 col = mix(water, sky, fresnel);
  // sun specular
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N,H),0.0), 350.0) * 3.0; plus broader glow pow(...,60)*0.3
  col += uSunColor * spec;
  // foam
  float crestFoam = smoothstep(0.55, 0.95, vDisp) * ... 
  float shoreFoam = ... based on distC and wave: band near shoreline r≈shoreR
  float foam = clamp(crestFoam + shoreFoam, 0.,1.);
  foam *= noise? 
  col = mix(col, vec3(0.9,0.95,0.97)* (0.8+0.2*sky?), foam);
  // fog
  float fogFactor = smoothstep(uFogNear, uFogFar, length(cameraPosition - vWorldPos));
  col = mix(col, uFogColor, fogFactor);
  gl_FragColor = vec4(col, 1.0);
```
Note: with ShaderMaterial, gl_FragColor works in WebGL2 GLSL1? Three ShaderMaterial defaults to GLSL1 syntax and transpiles? Three r150+: ShaderMaterial with gl_FragColor works (it prepends and defines gl_FragColor as out variable? Actually three uses `#version 300 es` only when material.glslVersion = GLSL3; default remains GLSL1 style compiled as ES 1.00? In WebGL2 context three compiles shaders as GLSL ES 1.00 unless glslVersion GLSL3? Three always prefixes with version 300 es when using WebGL2? Let me recall: WebGLProgram adds `#version 300 es` only if `material.glslVersion === THREE.GLSL3` OR ... Actually in recent three (r163+), for WebGL2 they always use GLSL3 and define compatibility: they prefix `#define gl_FragColor pc_fragColor` etc.? Hmm. Three's WebGLProgram has `versionString = parameters.glslVersion ? '#version 300 es\n' : ''`? I recall that three converts built-in shaders to GLSL3 via replaces when WebGL2 (since r118?) — `isWebGL2` and glslVersion handling: `let versionString = glslVersion ? '#version 300 es\n' : '';` and for RawShaderMaterial no prefix. For ShaderMaterial, three prepends prefix with defines and if WebGL2 adds compatibility defines: In WebGLProgram.js: 

```
if ( parameters.isWebGL2 ... )? 
```
Actually modern three (r150+) dropped WebGL1; WebGLProgram always uses GLSL3? Let me think: three r163 removed WebGL1 support. In WebGLProgram, `const versionString = '#version 300 es\n';`? Hmm, I believe for non-raw ShaderMaterial three still allows gl_FragColor because it inserts:
```
'#define gl_FragColor pc_fragColor',
...
'layout(location = 0) out highp vec4 pc_fragColor;'
```
Yes — three defines these compatibility macros when GLSL3. So using gl_FragColor and varying/attribute? It also defines `#define varying in` etc for vertex? For fragment `#define varying in`, `#define texture2D texture`. I think three handles this. Many examples still use gl_FragColor in ShaderMaterial with recent three and they work. Yes, three keeps backward compat via those defines. Safe to use gl_FragColor, varying, attribute. Also `cameraPosition` is available uniform in fragment? cameraPosition is defined in both vertex and fragment prefix? Three prefixFragment includes `uniform vec3 cameraPosition;`? Let me recall prefixFragment for ShaderMaterial includes: 'uniform mat4 viewMatrix;', 'uniform vec3 cameraPosition;', 'uniform bool isOrthographic;'. Yes it does. Good.

Also tone mapping: ShaderMaterial fragment output is not tone mapped automatically unless we include tonemapping fragment. For consistency with rest of scene (ACES), include `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`? For ShaderMaterial, three doesn't auto-append; but we can add includes: `#include <tonemapping_fragment>` operates on gl_FragColor. And `#include <colorspace_fragment>` converts to sRGB. If renderer outputColorSpace is SRGB and we render to canvas directly, three appends? For ShaderMaterial, the encoding conversion is included only if we add the include. Built-in materials do it automatically via shader chunks. So for our water ShaderMaterial we should add:

```
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
after setting gl_FragColor. These chunks exist and use gl_FragColor. Yes: tonemapping_fragment: `gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );` guarded by TONE_MAPPING define — the define is set only if material.toneMapped? For ShaderMaterial, `toneMapped` property default true, and WebGLProgram sets TONE_MAPPING define when renderer.toneMapping !== NoToneMapping and material.toneMapped. Also colorspace_fragment uses `linearToOutputTexel`. Should work.

Simpler alternative: avoid includes; manually apply ACES? No—use includes, standard practice.

But careful: fog. We do manual fog.

Sky addon material handles its own tone mapping? Sky.js ShaderMaterial — includes tonemapping? Sky shader outputs with `#include <tonemapping_fragment>` and `<colorspace_fragment>`? I believe Sky.js includes those lines at the end (yes, Sky.js has `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` in recent versions). Fine.

Now island vertex colors with MeshStandardMaterial vertexColors true — colors are in sRGB? Vertex colors are treated as linear; setting via Color.setHex with SRGBColorSpace conversion: use color.setHex(hex) then convertSRGBToLinear? In recent three, Color.setHex(hex, SRGBColorSpace) default converts to working (linear) space when ColorManagement enabled. Default ColorManagement.enabled = true, and setHex default SRGBColorSpace → converts. So set color values as sRGB hex and they'll be linearized. Good.

Palm trunk: TubeGeometry along curve. Material MeshStandardMaterial brown roughness 0.9. Coconuts? skip.

Leaves InstancedMesh: geometry frond; but a single InstancedMesh with one geometry: all leaves same geometry, different transforms — fine.

Leaf geometry creation:
```
const leafGeo = new THREE.PlaneGeometry(1,1,1,8); // then map to frond
```
Let's build custom: segments along length: use PlaneGeometry(2.6, 0.7, 10, 3) then transform vertices: for each vertex, u = (x/2.6)+0.5 (0..1 along length), v = y/0.7 (-0.5..0.5). New position: X = u*2.6; Z = v * width(u) where width = 0.35*(1-u*0.75)*sin? Let's width(u) = 0.38 * Math.sin(Math.PI * Math.min(u*1.15,1)) + 0.05? At u=0 width ~ 0.38*sin(0)=0 → too narrow at base; use width = 0.06 + 0.34*Math.sin(Math.PI*Math.pow(u,0.7))? Let's do width(u) = 0.36 * Math.sin(Math.PI * (0.15 + 0.85*u))? At u=0: sin(0.15π)=0.454 → 0.16; u=0.65: sin(π*0.7)=0.809→0.29; u=1: sin(π)=0 →0 tip. Good.
Y = -1.1*u*u (droop) + Math.abs(Z)*0.35 (V fold) + slight upward base? Also add tip curl. Fine. computeVertexNormals. Material DoubleSide, color green (0x3f7d2c?), roughness 0.8. Add slight color variation per instance via instanceColor? Could set colors. Use setColorAt for variation — nice. instanceColor needsUpdate once.

Palm placement: choose positions deterministically with a seeded RNG, radius 6..15, check islandHeight > 1.5 and < 6, also avoid too close to each other. Place 7 palms. Trunk height 3.5-5, curve lean.

Trunk curve: points from base (x, h, z) upward with lean direction: p_i = base + dirXZ * (lean * (i/n)^2) + (0, height * i/n, 0). TubeGeometry(curve, 10, 0.16, 6, false). Add slight taper? TubeGeometry constant radius; to taper, we can post-process? Skip; or scale trick: create tube then modify radius per ring by scaling vertices around curve? Complex. Use two tubes? Just constant radius 0.15 looks okay-ish for palms. Alternatively build trunk as stacked cylinders with decreasing radius — 6 segments each slightly rotated: looks like segmented palm, acceptable and tapered. I'll do custom tapered tube: build manually: sample curve, at each t compute frame (use curve.computeFrenetFrames), radius = lerp(0.22, 0.12, t), ring of 6 vertices, build indices. ~40 lines. Might be worth it for looks. Hmm code budget is fine. Let's implement a helper `makeTrunkGeometry(curve)`.

Actually simpler: use TubeGeometry then scale rings: TubeGeometry vertices are ordered (tubularSegments+1) rings × (radialSegments+1). We can scale each ring's vertices toward the ring center (curve point at that t). That's easy: for i in 0..tubularSegments: center = curve.getPoint(i/tubularSegments); scale = lerp(1.5, 0.8, i/tubularSegments)? But base radius param 0.14 → scale 1.6 at base = 0.22, 0.85 at top. Then computeVertexNormals. Nice trick, few lines.

Crown: leaves attach at top of trunk; also add a few coconuts (small spheres) optional — skip or add 3 per palm as part of? They'd need separate meshes (not leaves). Could add small sphere InstancedMesh — extra; skip to keep leaves requirement clean. Maybe add coconuts as InstancedMesh too? Not required; skip.

Wind sway for leaves: per-leaf phase; update each frame: 
```
const wind = Math.sin(t*1.3 + phase) * 0.08 + Math.sin(t*2.7+phase*1.7)*0.04;
quat from Euler(pitchBase + wind*0.6, yaw, rollBase + wind*0.4)? 
```
Use dummy Object3D: dummy.position.copy(crownPos); dummy.rotation.set(...); dummy.scale.setScalar(s); dummy.updateMatrix(); leaves.setMatrixAt(i, dummy.matrix).

Boat sail: main sail triangle geometry: BufferGeometry with vertices (0,0.2,0)... Actually sail as a slightly curved surface: use PlaneGeometry(1.6, 2.4, 6, 6) and bend? Simpler: triangle via ShapeGeometry? Let's make sail from ParametricGeometry? Not imported. Use custom BufferGeometry grid: sail surface with billow: for u along mast (0..1 height), v along foot: point = lerp. Let's create: mast at x=0.2? Boat local: forward +x. Mast at x=0.3, height 3.4 from deck y=0.25. Boom along x from mast backward. Main sail: triangle with tack at (0.35, 0.5), head at (0.35, 3.4), clew at (-1.5, 0.7). Build grid mesh with billow in z? Sail plane should be along boat centerline (z=0) with billow in ±z... Wind from side pushes sail out. Let's put sail in x-y plane at z=0 with billow displacement in z = -0.25*sin(π u)*sin(π v)? Fine.

Jib: triangle from bow (1.9, 0.4) to mast head (0.35, 3.3) to (1.7? ) hmm jib flies forward of mast: vertices bow-ish (1.8,0.45), head (0.4,3.2), tack? Let's do: head at mast top (0.35,3.3), clew at (2.0, 0.5)? That overlaps hull. Keep just mainsail + maybe small jib. Requirement: mast and sail (at least 3 meshes total in group). We'll have hull, deck, cabin, mast, boom, mainsail, jib, rudder? ~8.

Sail material: white-ish MeshStandardMaterial, DoubleSide, roughness 0.9. Maybe slight emissive? No.

Hull color: white/teal trim. Deck: tan wood color.

Shadows: hull castShadow etc. Island receiveShadow. Water: ShaderMaterial can't easily receive; skip (sun shadow on water not needed).

Ocean segments: 256x256 over 400 → 1.56 units per quad; waves wavelength 3.2 min → under-resolved. Use size 400 with 256 segments; small waves alias. Maybe make plane 400x400 but with more detail? Requirement: at least 400x400 and ≤256 segments. Use 256. To reduce aliasing, keep smallest wavelength ~6. Adjust waves: min len 7. Let's set lengths: 26, 15, 9.5, 7, 5? 5 units with 1.56 grid = 3 samples per wave — too coarse. Use min 8. Fine: waves: (a=0.34,L=27), (0.24,16), (0.15,11), (0.09,8.5), (0.05,7). Total amp 0.87.

Hmm but visually small ripples help. Add high-frequency normal detail in fragment shader? Could add procedural ripple normals in fragment (sin-based) — cheap and improves look, but then lighting normals differ from geometry — fine, and heightAt unaffected (it's displacement). But requirement "normals from the waves" satisfied by vertex normals. Adding fragment ripple detail is a bonus; keep subtle to avoid mismatch complaints? It doesn't affect heightAt. I'll add subtle detail ripples for sparkle, scaled down with distance. Optional — I'll include mild.

Actually keep it simpler: skip fragment ripples to ensure "match the picture"? The mismatch is only in normals, not height. It's fine either way; I'll include gentle detail normals that fade with distance, it improves realism a lot.

Hmm, risk: reviewer checks that visible waves match heightAt — they will for the main displacement. OK include.

Fog: scene.fog = new THREE.Fog(0xcfe0ea, 120, 420)? Water manual fog uses same near/far and color uniform. Also island/palms use standard materials which respect fog automatically.

Sky addon: sun position from elevation 16°, azimuth 200°? Let's choose sun direction so island/boat lit nicely from camera at (35,12,35) looking at origin: camera looks toward -x,-z. Sun from behind-left of camera gives nice lighting on island faces toward camera. Sun azimuth such that sun is roughly from (30, ?, 10)? Let's put sun dir (normalized) = normalize(0.55, 0.35, -0.75)? Then sun is on -z side → island lit from back-left, camera sees partly shadowed side. Better: sun from (+x, +z) quadrant toward camera → front lighting, flat. Side lighting nicer: sunDir = normalize(-0.6, 0.32, 0.75)? That's from -x +z: light comes from left-back? Let's think: light direction vector pointing FROM sun TO scene is -sunDir. Surfaces facing sunDir are lit. Camera at (35,12,35) sees faces with normal pointing toward camera (+x,+z). If sunDir = normalize(0.7, 0.35, 0.2) (sun low in +x sky), then faces with normal +x lit → camera sees lit faces, plus shadows cast toward -x (away from camera) — shadows hidden. If sunDir = normalize(0.2,0.35,0.9)? similar. For visible shadows, sun somewhat behind subject: sunDir = normalize(-0.35, 0.3, 0.55)? Then lit faces point -x,+z; camera at +x+z sees partly lit (+z faces lit, +x faces shadowed) → nice contrast and shadows cast toward +x/-z... shadow of island falls toward -sunDir horizontally = (0.35,0,-0.55) direction → toward +x,-z: partially visible. Good. Sun elevation: asin(0.3/|v|) ≈ 17°. Nice golden-ish.

Compute: v = (-0.35, 0.3, 0.55), |v| = sqrt(0.1225+0.09+0.3025)= sqrt(0.515)=0.7176 → normalized (-0.488, 0.418, 0.766). Elevation = asin(0.418)=24.7°. Fine. Use elevation 22°, azimuth: define sunDir from spherical: elevation φ, azimuth θ measured from +z? Let's just hardcode normalized vector and use for both Sky (sunPosition = dir*100?) Sky addon uses `sunPosition` uniform direction (it normalizes? Sky shader uses sunPosition normalized internally: `vSunDirection = normalize(sunPosition)`? It computes `luminance`... The Sky shader: uniform vec3 sunPosition; and uses `sunDirection = normalize(sunPosition)`? In Sky.js: `vSunDirection = normalize( sunPosition );`? I think yes there's normalization. Set sun.position = dir * 4000 and sky.material.uniforms.sunPosition.value.copy(same).

Sky params: turbidity 4, rayleigh 1.6, mieCoefficient 0.005, mieDirectionalG 0.8. exposure 0.6? The Sky shader outputs HDR values; with ACES exposure 0.5 typical. We'll set renderer.toneMappingExposure = 0.55. Then water colors need to be in similar range; water colors linear-ish values ~0.02-0.3 deep. Fine, tune.

Hmm water is ShaderMaterial with tonemapping include → same exposure applied. Good.

Fog color: with exposure 0.55, fog applied BEFORE tone mapping in our shader (we mix then tone map) — fog color should be linear-space color of horizon. Sky horizon after tonemap is bright. To match, set fog color to a linear color ~ (0.55,0.7,0.85)? and standard materials fog same. Choose fogColor = new THREE.Color(0.45, 0.62, 0.78) in linear? THREE.Color with setRGB default in working color space (linear). Use new THREE.Color().setRGB(0.42,0.58,0.75, THREE.LinearSRGBColorSpace)? setRGB(r,g,b, colorSpace) — default colorSpace is CTSWorkingSpace? In r152+, `setRGB(r,g,b,colorSpace = ColorManagement.workingColorSpace)`. So new THREE.Color(0.42,0.58,0.75) treats as linear working values? The Color constructor with 3 numbers calls setRGB with default working space → treated as linear-srgb values directly. Good: use those as linear.

But Sky's horizon may be brighter/whiter. Acceptable.

Alternatively skip Sky addon and make gradient dome sharing uniforms with water → perfect blend. Given "graphics quality matters" and risk of mismatch, I could do a nicer custom sky: gradient + sun disc + glow + subtle horizon haze, sharing colors with water. That guarantees cohesion. But Sky addon is proven pretty. Hmm.

I'll use Sky addon (nice atmospheric scattering) and set fog/water sky-approx colors tuned to it. Also add a large "sea horizon" fade.

Let me now also consider: Sky addon mesh is a BoxGeometry scaled; with fog enabled in scene, does Sky material have fog? Sky.js ShaderMaterial fog default false. Good.

Water reflection: approximate sky with our own gradient; slight mismatch with actual sky but fine.

Now code structure:

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

const renderer = new THREE.WebGLRenderer({antialias:true});
...
```

TS strict: careful with possibly-null (e.g., InstancedMesh fine). `(window as any)` fine.

Let's write island height with noise:

```
function hash2(x:number, y:number): number {
  const s = Math.sin(x*127.1 + y*311.7) * 43758.5453123;
  return s - Math.floor(s);
}
function vnoise(x:number,y:number):number{
  const xi=Math.floor(x), yi=Math.floor(y);
  const xf=x-xi, yf=y-yi;
  const u=xf*xf*(3-2*xf), v=yf*yf*(3-2*yf);
  const a=hash2(xi,yi), b=hash2(xi+1,yi), c=hash2(xi,yi+1), d=hash2(xi+1,yi+1);
  return (a*(1-u)+b*u)*(1-v) + (c*(1-u)+d*u)*v; // 0..1
}
function fbm(x,y){ let f=0, amp=0.5, fr=1; for(let i=0;i<4;i++){ f += amp*vnoise(x*fr,y*fr); fr*=2; amp*=0.5;} return f; } // 0..~0.94
```

islandHeight(x,z):
```
const r = Math.hypot(x,z);
const R = 30;
let t = Math.max(0, 1 - r / R);
let bump = t*t*(3-2*t);
const n = fbm(x*0.06+10, z*0.06+10); // 0..1
const h = bump * (5.5 + 5.5*n) - 3.2*(1-bump);
// seabed beyond
return h;
```
At r=0: bump=1 → h = 5.5+5.5n (5.5..11). Peak above water 5-15 ✓. Island width: h=0 where bump*(5.5+5.5n)=3.2(1-bump). With n~0.5: bump*8.25=3.2-3.2bump → bump=0.279 → smoothstep t: t²(3-2t)=0.279 → t≈0.35 → r = 30*0.65 = 19.5 → diameter 39 ✓ (30-50).

Also add small ridge noise for terrain: h += (n-0.5)*1.2*bump? Already via n. Add finer detail: + 0.35*bump*(fbm(x*0.25,z*0.25)-0.5)*2. Fine.

Island mesh: PlaneGeometry(120,120,180,180).rotateX(-PI/2); for each vertex set y = islandHeight; compute vertex colors by height & slope:
- if y < 0.35: sand (0xE8D7A8) — but underwater part color: wet sand / darker; use underwater sand color (0xC9B98A) blended.
- 0.35..1.2: sand→grass blend
- slope: compute normal.y after computeVertexNormals; if normal.y < 0.72 → rock (0x6E6A63).
- grass (0x4E7C33) with variation via noise.

Compute normals first (geometry.computeVertexNormals()), then loop colors using normal attribute.

Beach: sand ring near waterline; also underwater portion visible through water? Water is opaque; fine.

Palms: place via seeded loop:
```
const rng = mulberry32(1337);
const palms: {x:number,z:number,y:number}[] = [];
let attempts=0;
while (palms.length < 7 && attempts < 500){
  attempts++;
  const ang = rng()*Math.PI*2;
  const rad = 6 + rng()*11;
  const x = Math.cos(ang)*rad, z = Math.sin(ang)*rad;
  const y = islandHeight(x,z);
  if (y < 1.4 || y > 6.5) continue;
  if (palms.some(p=>Math.hypot(p.x-x,p.z-z)<4)) continue;
  palms.push({x,z,y});
}
```
Ensure at least 5 — with R=30 and these constraints, 7 likely found. Risk: if fewer found, requirement fails. Loosen: y between 1.0 and 7, radius 5..16, min dist 3.5. Should find 7+. Also fallback: if palms.length<5, force add at computed spots. I'll add a fallback loop expanding radius range.

Trunk: curve points:
```
const height = 3.6 + rng()*1.6;
const leanAng = rng()*Math.PI*2;
const lean = 0.6 + rng()*0.9;
const pts: THREE.Vector3[] = [];
const N=6;
for(let i=0;i<=N;i++){
  const s=i/N;
  pts.push(new THREE.Vector3(
    x + Math.cos(leanAng)*lean*s*s,
    y - 0.2 + height*s,
    z + Math.sin(leanAng)*lean*s*s
  ));
}
const curve = new THREE.CatmullRomCurve3(pts);
const trunkGeo = new THREE.TubeGeometry(curve, 16, 0.17, 7, false);
```
Then taper by scaling rings:
```
const pos = trunkGeo.attributes.position as THREE.BufferAttribute;
const rings = 17, radial = 8; // (tubularSegments+1)*(radialSegments+1)
for (let i=0;i<rings;i++){
  const s=i/(rings-1);
  const center = curve.getPoint(s);
  const sc = 1.45 - 0.6*s;
  for (let j=0;j<radial;j++){
    const idx = i*radial + j;
    ... pos.setXYZ(idx, center.x + (px-center.x)*sc, ...)
  }
}
trunkGeo.computeVertexNormals();
```
TubeGeometry vertex ordering: for (i=0; i<=tubularSegments; i++) for (j=0; j<=radialSegments; j++) → index = i*(radialSegments+1)+j. Yes, with duplicated seam vertex. radialSegments=7 → 8 per ring. Good.

Trunk mesh per palm (7 meshes) — or merge? Could use InstancedMesh for trunks too but curves differ; simpler: separate meshes added to island group. Fine (7 draw calls).

Crown position = curve.getPoint(1).

Leaves: per palm, 7 leaves:
```
const LEAVES_PER_PALM = 7;
count = palms.length * 7
leafData: {crown: Vector3, yaw, pitchBase, rollBase, phase, scale}
```
Leaf local orientation: geometry extends +x with droop -y. Instance rotation: yaw around Y, then pitch (rotate about Z? to tilt up/down) — we want leaves radiating outward and drooping. Since geometry already droops, base pitch ~ +0.25 rad (lift) then droop curve. Apply rotation order: use Euler with order 'YXZ'? Let's compute quaternion: q = qYaw(yaw around Y) * qPitch(pitch around Z negative to raise?) Let's define: rotation.z positive lifts +x tip up (as computed earlier). Geometry droops downward; to make frond arch, set base rotation.z = +0.5 (lift base) so tip arcs. Then sway modifies rotation.z and rotation.x.

Use dummy.rotation.set(rx, ry, rz, 'YZX')? Simpler: dummy.rotation.order default XYZ; small angles so order barely matters. Set dummy.rotation.set(swayX, yaw, liftZ). Good.

Also random roll for variety.

Scale: 0.85..1.15.

Wind: 
```
const gust = 0.5 + 0.5*Math.sin(t*0.35);
rx = d.rollBase + Math.sin(t*1.7 + d.phase)*0.05*(0.6+gust);
rz = d.liftZ + Math.sin(t*1.25 + d.phase*1.3)*0.07*(0.5+gust) ;
```
Update matrices each frame.

Also sway trunk? Not required; skip (leaves only per requirement).

Boat build details:

Hull loft:
```
function buildHull(): THREE.BufferGeometry {
  const stations = [
    { x: -2.0, w: 0.62, top: 0.34, bottom: -0.30 },
    { x: -1.4, w: 0.78, top: 0.30, bottom: -0.46 },
    { x: -0.4, w: 0.84, top: 0.26, bottom: -0.56 },
    { x: 0.8, w: 0.74, top: 0.26, bottom: -0.50 },
    { x: 1.6, w: 0.46, top: 0.30, bottom: -0.30 },
    { x: 2.1, w: 0.10, top: 0.44, bottom: 0.02 },
  ];
```
Cross-section points (7): 
```
const profile = (w, top, bottom) => [
  [-w, top],
  [-w*0.98, (top+bottom)/2 + (top-bottom)*0.1],  hmm
```
Let's define normalized section with parameters: points (in (z,y)):
p0 = (-w, top)
p1 = (-w*0.95, top - (top-bottom)*0.45)
p2 = (-w*0.62, bottom + (top-bottom)*0.12)
p3 = (0, bottom)
p4 = ( w*0.62, bottom + ...)
p5 = ( w*0.95, top - ...)
p6 = ( w, top)
7 points. Then quads between consecutive stations for each segment j..j+1. Also cap stern (flat transom) with fan? Add stern cap: triangle fan at x=-2 connecting the 7 points to center. And bow: last station tiny, basically closed; add small cap too. Also deck surface: separate geometry: for each station, top edge from -w to w at y=top → strip quads (deck). Build deck as separate mesh with wood color, slightly inset (w*0.92) and y = top-0.06.

Indices: for i in 0..stations-2, j in 0..5: quad (i,j),(i+1,j),(i+1,j+1),(i,j+1) with proper winding for outward normals. We'll just computeVertexNormals and use side: FrontSide with correct winding; risk of inverted. Safer: material side: THREE.DoubleSide for hull? Shadows with DoubleSide okay. But normals may point inward making lighting wrong. Let's ensure winding: Let's define vertices ordered per station from left(-z) to right(+z) going over the bottom? Our profile goes p0(-w, top) → p1 → p2 → p3(bottom center) → p4 → p5 → p6(+w, top): that traverses from left deck edge down around the keel to right deck edge. Hmm that means the cross-section is an open curve (not closed) — the hull is like a U. The surface: for consecutive stations, quads. Outward normal: consider left side (p0-p1 region, z negative, y mid): outward is -z. Tangent along station direction = +x. Tangent along profile direction (going down from p0 to p1) ≈ (0, -1, +0.1) mostly -y. Normal = ? For outward -z on left side: cross(profileTangent, stationTangent)? cross((0,-1,0),(1,0,0)) = (-1*0-0*0, 0*1-0*0, 0*0-(-1*1)) = (0,0,1) → +z, inward. So cross(stationTangent, profileTangent) = (0,0,-1) outward ✓. So triangle winding should produce normal via cross(e1,e2) = cross(stationDir, profileDir). For quad (a=(i,j), b=(i+1,j), c=(i+1,j+1), d=(i,j+1)): triangles (a,b,c) and (a,c,d): e1 = b-a = station dir, e2 = c-a ≈ station+profile dir; cross(e1,e2) ≈ cross(station, profile) ✓ outward. Good: indices a,b,c / a,c,d.

Right side: profile going up from p4 to p6, station dir +x: cross(station, profile) where profile ≈ (0,+1,0): cross((1,0,0),(0,1,0)) = (0,0,1)? = +z outward on right side ✓ (right is +z). 

So consistent. Then computeVertexNormals gives outward. Good.

Stern cap: at i=0 (x=-2), the open U boundary: p0..p6 plus straight line p6→p0 across the top (that's the transom). Fan triangulation: center point at (-2, (top+bottom)/2, 0)? Just fan from p0: triangles (p0, p_{j+1}, p_{j+2}) with winding for normal -x. Normal -x: cross(e1,e2) = (-1,0,0). Using points on the U in order p0(top-left) → ... → p6(top-right). Take triangle (p0, p2, p4)? Let's compute roughly: p0=(-2,0.34,-0.62), p2=(-2, bottom+..≈-0.14, -0.385), p4=(-2,-0.14, 0.385). e1 = p2-p0 = (0,-0.48,0.235); e2 = p4-p0 = (0,-0.48,1.005). cross(e1,e2) = |i j k; 0 -0.48 0.235; 0 -0.48 1.005| = i((-0.48)(1.005) - (0.235)(-0.48)) - j(0*1.005-0.235*0) + k(0) = i(-0.4824+0.1128) = (-0.3696, 0, 0) → -x ✓. So fan (p0, p_j, p_{j+1}) for j=1..5 works? Check (p0,p1,p2): e1=p1-p0=(0,-0.29,0.03), e2=p2-p0=(0,-0.48,0.235): cross x-component = (-0.29*0.235 - 0.03*(-0.48)) = -0.068+0.0144 = -0.054 → -x ✓. Good, fan from p0.

Bow cap at last station (tiny) — skip, or fan from p0 as well reversed. Add reversed fan for closure (normal +x): use (q0, q_{j+1}, q_j). Fine.

Deck: separate geometry strip: for each station, deck points (-w*0.94, top-0.05) and (w*0.94, top-0.05); quads between stations. Winding: normal +y: cross(e1,e2) with e1 station +x, e2 across... define a=(-w), b=(-w next), ... Let's just create deck as quads (a_i_left, a_i_right, a_{i+1}_right, a_{i+1}_left)? Compute: a=(x_i, y, -w), b=(x_i, y, w), c=(x_{i+1}, y, w), d=(x_{i+1}, y, -w). Triangles (a,b,c): e1 = b-a = (0,0,2w), e2 = c-a = (dx,0,2w): cross = (0*2w - 2w*0, 2w*dx - 0*2w, 0 - 0) = (0, 2w*dx, 0) → +y ✓ (dx>0). Good.

Actually simpler: use a Box for deck? Lofted deck nicer. Keep lofted.

Cabin: Box(1.1, 0.55, 0.9) at (-0.5, top+0.25, 0) → y ≈ 0.5. Plus a small roof? Keep box + windows? Skip windows (no textures) — maybe darker box inset. Add a small hatch. Keep: cabin box + mast + boom + sails + a bow staff? Add railing: 4 thin cylinders? Keep moderate: hull, deck, cabin, mast, boom, mainSail, jibSail, rudder? 8 meshes.

Mast: CylinderGeometry(0.045,0.06,3.4) at (0.35, deck+1.7, 0) → y from 0.25 to 3.65. Boom: cylinder along x length 1.9 radius 0.035 at (-0.6, 0.55, 0) rotated Z 90°.

Mainsail: grid geometry: tack (0.32, 0.62), head (0.32, 3.5), clew (-1.5, 0.62)? That's a right triangle. Build parametric grid: for u (0..1 along mast from tack to head), v (0..1 along foot from tack to clew): point = tack + u*(head-tack) + v*(clew-tack) + billow in z: billow = -0.28 * Math.sin(Math.PI*u) * Math.sin(Math.PI*v*0.9)? Sign: sail pushed to -z? Let's push +z? Wind direction arbitrary; push to -z (leeward). Fine: z += 0.3*Math.sin(π u)*(1-v)*? Let's do z = -0.35 * Math.sin(Math.PI*u*0.9) * (1 - v*0.6) * (1-v*0.3)? Simplify: z = -0.3 * Math.sin(Math.PI * u) * (1 - v) * ... Hmm at v=1 (clew) sail should be flat-ish. Use z = -0.32 * Math.sin(Math.PI*u) * Math.pow(1-v, 0.7)? At u=0 (tack) zero ✓. Fine.

Grid resolution 8x8 → 81 verts. Compute normals, DoubleSide.

Jib: triangle from (0.4,3.3) head, (2.05,0.5) clew near bow, and tack? Jib: luff from deck at (1.7,0.5) up to head near mast top (0.45,3.2), foot from (1.7,0.5) to ... A jib is a triangle: head (0.45,3.2), tack (1.9,0.45), clew (0.9,0.7)? Let's do grid similar with u along luff (tack→head), v along foot (tack→clew): tack=(1.85,0.5), head=(0.45,3.25), clew=(0.85,0.75). Billow +z maybe. Fine.

Sail material: MeshStandardMaterial({color:0xf2ede2, side:DoubleSide, roughness:0.85, metalness:0}).

Boat group position: base (12, 0, 14); heading: point bow toward... let's face tangent-ish: heading = atan2? rotation.y such that local +x maps to direction. Let's set heading so boat is angled nicely: direction (-0.5, 0, -0.86)? Facing island-ish. rotation.y = angle where forward = (cos(-ry)?) For rotation about Y by ry: local +x (1,0,0) → (cos ry, 0, -sin ry). Choose ry = 2.4 rad → forward = (-0.74, 0, -0.67) pointing toward island. Fine, boat bows toward island. Hmm might look better broadside to camera. Camera at (35,12,35) direction to boat (12,14): view dir ≈ (-23,?, -21) normalized (-0.74,-0.67). Boat forward perpendicular to view would show profile: forward = (0.67, 0, -0.74)? → ry: cos ry = 0.67, -sin ry = -0.74 → sin ry = 0.74 → ry ≈ 0.835. Let's use ry ≈ 0.9 for a nice 3/4 view. Add slow drift: 
```
const dx = Math.sin(t*0.05)*0.6, dz = Math.cos(t*0.04)*0.5;
```
radius from origin: |(12+0.6, 14+0.5)| ≈ 19.2 <25 ✓.

Boat y offset: hull bottom -0.56, deck top 0.34. Water at 0. For realistic float, put y = h + 0.05 so waterline ~ mid-hull? Boat local y=0 corresponds to... hull spans -0.56..0.44. Setting group y = h - 0.05 puts bottom at h-0.61 (submerged 0.6) and deck at h+0.29. Looks fine. Let's use offset 0.0? Use 0.02. Hmm, the boat group origin at y=0 is roughly the waterline of the hull design (bottom -0.56, gunwale +0.3): so offset 0 means waterline exactly at design waterline. Use offset = 0.0 plus maybe 0.03. I'll use 0.05.

Pitch/roll sampling:
```
const fwd = new THREE.Vector3(Math.cos(ry),0,-Math.sin(ry));
const right = new THREE.Vector3(-Math.sin(ry)?...)
```
right = fwd × up? right = (fwd.z, 0, -fwd.x)? For forward (cos, 0, -sin), right (starboard) = fwd rotated -90 about Y: (fwd.z, 0, -fwd.x) = (-sin, 0, -cos). Whatever; sample both.

```
const L = 1.6, B = 0.7;
const hF = heightAt(px + fwd.x*L, pz + fwd.z*L, t);
const hB = heightAt(px - fwd.x*L, pz - fwd.z*L, t);
const hR = heightAt(px + right.x*B, pz + right.z*B, t);
const hL = heightAt(px - right.x*B, pz - right.z*B, t);
const pitch = Math.atan2(hF - hB, 2*L) * 0.85;
const rollSide = Math.atan2(hR - hL, 2*B) * 0.85;
group.rotation.set(-rollSide? , ry, pitch)
```
Careful: with rotation order 'YXZ' and local +x forward: pitch about local z, roll about local x. But Euler 'YXZ' applies as R = Ry·Rx·Rz — the local z rotation is applied in the frame after yaw and roll; approx fine.

Roll sign: earlier derived rotation.x = -atan2(hP - hM, beam) where P is +z side. Now with "right" vector = starboard; let's just compute using +z-ish side generically: use side vector s = (right). If right = (-sin ry, 0, -cos ry) with ry=0.9: (-0.78, 0, -0.62) — that's the -z-ish side. Ugh. Simpler: define sideA = (Math.cos(ry+π/2)? ). Let's define forward f=(cos ry, 0, -sin ry) and side s = (-sin ry? ...). Let's just compute s = new Vector3(f.z, 0, -f.x) (rotate forward by -90° about Y): check: rotating (fx,0,fz) by -90 about Y: (x,z) → (x cos(-90) + z sin(-90)?) Use formula: rotation about Y by θ: x' = x cosθ + z sinθ; z' = -x sinθ + z cosθ. For θ=-π/2: x' = -z? x' = x*0 + z*(-1) = -z; z' = -x*(-1) + 0 = x. So s = (-f.z, 0, f.x) = (sin ry, 0, cos ry). With ry=0.9: (0.78,0,0.62). Good, that's starboard-ish toward camera.

Then roll about local x: we derived for local +z side: rotation.x = -atan2(h(+z) - h(-z), beam). But our side s is not exactly local +z after yaw... Actually after applying yaw ry, the local +z axis maps to world (sin ry? ) local +z (0,0,1) under Ry: x' = 0*cos + 1*sin = sin ry; z' = -0*sin + 1*cos = cos ry → (sin ry, 0, cos ry) = s ✓. So s is local +z in world. So roll = -atan2(hS - hNS, 2B)*0.8 where hS sampled at +s.

So: hS = heightAt(px + s.x*B, pz + s.z*B), hN = heightAt(px - s.x*B, ...). rotation.x = -Math.atan2(hS - hN, 2*B) * 0.8.

Set group.rotation.order = 'YXZ'; group.rotation.set(rx, ry, rz).

Damp/lerp for smoothness: lerp current toward target with factor 1-exp(-dt*6). Nice.

Now __ocean.time(): return waveTime variable. waveTime += dt * 1.0 (maybe *0.9). Shader uniform uTime = waveTime. Must match — yes.

Ocean geometry: PlaneGeometry(400,400,256,256) → 66k verts, fine.

Ocean mesh position y=0. Also maybe make ocean follow boat? Not needed; 400 wide covers view.

Water fragment sky approximation function:

```
vec3 skyColor(vec3 dir){
  float h = clamp(dir.y, -1.0, 1.0);
  float t = pow(clamp(h,0.0,1.0), 0.45);
  vec3 c = mix(uHorizonColor, uZenithColor, t);
  float sun = pow(max(dot(dir, uSunDir),0.0), 8.0);
  c += uSunColor * sun * 0.35;
  float glow = pow(max(dot(dir,uSunDir),0.0), 200.0);
  c += uSunColor * glow * 2.0;
  return c;
}
```

Deep color: linear (0.02, 0.09, 0.13)? shallow (0.06, 0.32, 0.34). Tune with exposure 0.55 ACES... Under ACES with exposure, linear 0.1 → dark. Let's pick deep = vec3(0.012, 0.055, 0.085), shallow = vec3(0.05, 0.28, 0.30). Should look okay.

Also add ambient scatter: water += shallow * crest? Add `water += uShallowColor * 0.35 * smoothstep(0.0,0.6,vDisp)` for crest translucency.

Foam: 
```
float crest = smoothstep(0.42, 0.8, vDisp); // vDisp = Gerstner vertical displacement (max ~0.87)
```
Hmm crest foam typically on steep crests. Use `float steep = 1.0 - abs(N.y)`? Combine: foam = smoothstep(0.5,0.85, vDisp) * 0.7 + shore.

Shore foam: shoreline radius ~19.5 varies with noise; approximate with radial band: 
```
float d = length(vWorldPos.xz);
float shore = smoothstep(24.0, 19.0, d) * smoothstep(15.0, 18.0, d);
```
plus animated: shore *= 0.6 + 0.4*sin(d*1.5 - uTime*2.0 + noise). Add foam noise pattern using hash noise in fragment (2 octaves) to break it up:
```
float n = noise(vWorldPos.xz*0.6 + vec2(uTime*0.15));
foam *= (0.55 + 0.7*n);
```
Implement small hash noise function.

Foam color: mix with vec3(0.85,0.9,0.92) — should be tone-mapped; use linear ~ (0.75,0.8,0.85)? Use 0.8.

Now the island group: island mesh + trunks + leaves. Expose __island = group (or mesh). Set island.receiveShadow = true; also castShadow = true for island (island shadow on water? water doesn't receive; but island self-shadow fine). Enable castShadow on island mesh — shadow camera covers.

Palm trunks castShadow true, leaves castShadow true.

Shadow camera: directional light at sunDir*80, target origin. Ortho bounds: left/right/top/bottom ±34, near 1, far 200. Since light position at distance 80 with ortho, need far ~ 80+40=120 → far 200 fine. mapSize 2048.

Note: leaves instanced shadow — fine.

Hemisphere light: sky 0x9fc6e8, ground 0x3a5a2a? intensity 0.55. Plus small ambient? Hemisphere suffices. Maybe add faint ambient 0x223344 0.15.

Sky addon setup:
```
const sky = new Sky();
sky.scale.setScalar(4000);
const u = sky.material.uniforms;
u['turbidity'].value = 5;
u['rayleigh'].value = 2.2;
u['mieCoefficient'].value = 0.006;
u['mieDirectionalG'].value = 0.85;
u['sunPosition'].value.copy(sunDir).multiplyScalar(100);
scene.add(sky);
```
Type: sky.material is ShaderMaterial (typed as THREE.ShaderMaterial? In Sky.d.ts material is ShaderMaterial). Access uniforms via `sky.material.uniforms` — typed as `{ [uniform: string]: THREE.IUniform }`. Indexing with string works under strict (no noUncheckedIndexedAccess presumably). Fine. To be safe, cast: `const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;`

Camera far: 4000*? sky box scaled 4000 means half-extent 2000? Sky geometry is BoxGeometry(1,1,1) scaled → extends ±2000. Camera at 35 → far must be > ~2100. Set far 6000, near 0.5. Depth precision ratio 12000 — with 24-bit depth fine.

Fog: THREE.Fog(color, 150, 900)? Ocean extends to 200 radius (400x400 → corners 283). Camera to far ocean edge ~ 250. Fog near 120 far 420 makes distant water fully fogged → horizon blend. But island at 20 units unaffected. Sky not fogged → sky horizon color vs fog color mismatch risk. Choose fog color close to sky horizon. With rayleigh 2.2, turbidity 5, elevation ~25°, horizon appears pale bluish-white. Let's set fog color linear (0.55, 0.68, 0.8)? Hmm sky near horizon is often brighter/whiter: (0.7,0.78,0.85). I'll pick 0.62,0.72,0.82.

Water uses same fog uniforms.

Also the water at the far edge: beyond fog far, fully fog color → matches horizon if colors align.

Let me also add a subtle "sun glitter" — spec covers.

Now, tone mapping exposure: Sky is bright; with exposure 0.5 typical for Sky with default params. Let's set 0.6.

Water colors then appear darker; but sky reflect adds. Let's mentally estimate: deep water linear 0.05 → ACES(0.05*0.6=0.03) → very dark navy. Fresnel adds sky at grazing. Should look okay (ocean is dark). Increase deep to (0.02,0.07,0.11) and shallow (0.07,0.30,0.32).

Now write the code. Also handle `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))`.

TS strict concerns:
- `geometry.attributes.position as THREE.BufferAttribute` fine.
- InstancedMesh generic: `new THREE.InstancedMesh(leafGeo, leafMat, count)`.
- `sky.material.uniforms` typed.
- Avoid unused variables (noUnusedLocals may not be enabled by default in tsc --strict; --strict doesn't include noUnusedLocals). Still keep clean.

Write helper for waves shared:

```ts
interface Wave { dir: [number, number]; amp: number; len: number; steep: number; }
const GRAV = 9.81;
const RAW_WAVES: Wave[] = [...];
const WAVES = RAW_WAVES.map(w => { const l = Math.hypot(w.dir[0], w.dir[1]); return { dx: w.dir[0]/l, dz: w.dir[1]/l, amp: w.amp, len: w.len, steep: w.steep, k: (2*Math.PI)/w.len, om: Math.sqrt(GRAV*(2*Math.PI/w.len)) }; });
```

Shader uniform arrays: `uDir: { value: WAVES.map(w=>new THREE.Vector2(w.dx,w.dz)) }`, `uWave: { value: WAVES.map(w=>new THREE.Vector4(w.amp, w.k, w.om, w.steep)) }`.

GLSL: `uniform vec2 uDir[${WAVES.length}];` etc with `#define NWAVES ${WAVES.length}`.

Vertex shader string built with template literal.

Now foam noise in fragment: 
```
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453123); }
float vnoise(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); vec2 u=f*f*(3.0-2.0*f);
  float a=hash(i), b=hash(i+vec2(1,0)), c=hash(i+vec2(0,1)), d=hash(i+vec2(1,1));
  return mix(mix(a,b,u.x), mix(c,d,u.x), u.y); }
```

Detail normals: 
```
// small ripples
vec2 q = vWorldPos.xz;
float dist = length(cameraPosition - vWorldPos);
float fade = 1.0 - smoothstep(20.0, 120.0, dist);
float e = 0.35;
// use derivative of two sine sets
float t = uTime;
vec2 grad = vec2(0.0);
grad += vec2(0.06, 0.02) * cos(dot(vec2(0.9,0.35), q)*1.7 + t*2.1);
... 
N = normalize(N + vec3(-grad.x, 0.0, -grad.y) * fade);
```
Keep simple: two directional ripples.

Let me write it as: 
```
vec2 rp = vec2(0.0);
rp.x += 0.9*cos(dot(vec2(0.86,0.51), q)*2.1 - t*2.6);
rp.y += 0.51*cos(dot(vec2(0.86,0.51), q)*2.1 - t*2.6);
rp.x += 0.6*cos(dot(vec2(-0.42,0.9), q)*3.3 + t*3.1);
rp.y += 0.9*cos(dot(vec2(-0.42,0.9), q)*3.3 + t*3.1);
N = normalize(N + vec3(-rp.x, 0.0, -rp.y) * 0.06 * fade);
```
Amplitude small.

Now boat sail geometry builder:

```
function makeSail(a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, billow: number, seg = 8): THREE.BufferGeometry
```
where a=tack, b=head (u direction), c=clew (v direction). Grid (seg+1)^2 verts: p = a + (b-a)*u + (c-a)*v + n*billow*sin(π u)*? Actually sin(π u) is zero at both u=0 and u=1; we want billow max mid. Use `billow * Math.sin(Math.PI*u) * (1-v) * ...`. Let's use `billow * Math.sin(Math.PI * Math.min(u*1.0,1.0)) * (1 - v)`? At u=0 →0, u=1 (head) → 0, v=1 → 0. Hmm sail luff (along mast) should have billow too. Use factor = sin(π*u*0.85+0.15)? Keep simple: `billow * Math.sin(Math.PI * u) * Math.sin(Math.PI * (0.2 + 0.8*v))`? Eh. Simplest plausible: `billow * Math.sin(Math.PI*u) * (1.0 - v*v)`. Wait v is along foot; at clew (v=1) sail flat ✓; along luff (v=0) max billow ✓. And u=0 tack zero, u=1 head zero — but mid-luff should billow: sin(π u) gives that ✓. Good.

Normal direction: use cross of edges ~ perpendicular to sail plane; compute normals after via computeVertexNormals — fine, use DoubleSide.

Indices standard grid.

Now let's write the full file.

Also: `(window as any).__leaves = leaves;`

Also island mesh: PlaneGeometry(120,120,180,180) = 32k verts. Fine.

Vertex color computation:
```
const posAttr = geo.attributes.position as THREE.BufferAttribute;
const norAttr = geo.attributes.normal as THREE.BufferAttribute;
const colors = new Float32Array(posAttr.count*3);
const cSand = new THREE.Color(0.86,0.78,0.58) // linear-ish? 
```
Careful with color space: If I use `new THREE.Color(0.86,0.78,0.58)` those are treated as linear working values → will look brighter/washed. Better use hex with sRGB conversion: `new THREE.Color(0xE3D2A2)` (converted to linear automatically). Then set into buffer directly (linear values). Good.

Colors:
- deepWaterSand (underwater): 0xB9A77A? underwater seabed visible? Water opaque so invisible; but near shore maybe. Use sand anyway.
- sand: 0xE8D8A8
- wet sand: 0xCBB98C
- grass: 0x53803A with variation toward 0x3F6B2E and dry 0x86954A
- rock: 0x7A7468

Blend logic:
```
const y = pos.y; const ny = normal.y;
let col = new THREE.Color();
if (y < 0.0) col.copy(sandUnder);
else if (y < 0.9) col.lerpColors(sandUnder? ...)
```
Let's do: 
```
const tSand = smoothstep(0.2, 1.1, y) // 0 at water → sand
col = lerp(sand, grass, smoothstep(0.9, 2.2, y + noise))
then rock: col.lerp(rock, smoothstep(0.82, 0.62, ny))
grass variation: multiply by 0.85+0.3*noise
below water: col.lerp(darkSand, smoothstep(0,-2, y))? just lerp toward 0x9C8E68 as y decreases.
```
Implement smoothstep helper in TS.

Now code writing. Also ensure island geometry after displacement: computeVertexNormals.

One more: island plane 120 wide but island radius waterline 19.5, seabed extends to 60 → plane edge at 60 has y = -3.2 - ... Let's extend seabed: for r>R: h = -3.2 - (r-R)*0.12 clamp to -14. At r=60: -3.2-3.6= -6.8. Underwater, invisible. Fine. But plane edge visible? Water opaque covers. Also fog. Fine.

Actually careful: island plane at y up to -14 at edges? Not reached. OK.

Also the island plane must not poke above water outside island: h max at r>R is negative ✓.

Palm trunk base y: islandHeight - 0.3 to embed.

Let me now write everything concretely.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.62;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const FOG_COLOR = new THREE.Color(0.55, 0.68, 0.78); // linear working space
scene.fog = new THREE.Fog(FOG_COLOR, 130, 430);

const camera = new THREE.PerspectiveCamera(52, window.innerWidth/window.innerHeight, 0.5, 8000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);
```
Wait: camera.lookAt then never changed — fine. But requirement "looking at (0,2,0)". ✓.

Hmm: with camera at (35,12,35) and island radius ~20 waterline, peak ~10, boat at (12,14) — island will occupy much of view. Distance from camera to origin ≈ 50. FOV 52 → island 40 wide fits. Good. Camera y=12 above water looking at (0,2,0) — slight downward. Boat at (12,14) is between camera and island — visible ✓.

Sun:
```
const sunDir = new THREE.Vector3(-0.42, 0.42, 0.8).normalize();
```
Check: elevation asin(0.42/1.0)=~25°. Azimuth: direction toward +x,-z... wait sunDir = (-0.42,0.42,0.8): sun located at -x, +z from origin. Camera at +x,+z. So sun is to the left-front-ish? Camera looks toward -x-z. Sun in +z hemisphere → lights the +z-facing sides which face the camera partially. Shadows cast toward +x,-z → toward camera-right and away. Hmm shadow of island falls to (+0.42,0,-0.8) direction, i.e., toward +x, -z: that region is between island and camera-ish (camera at +x+z). Partially visible. OK.

Maybe better: sunDir = (0.55, 0.38, 0.35)? Then sun roughly behind camera-right → front-lit scene, shadows away. Slightly flat but bright and pretty. I'll go with a side-back sun: sunDir = (-0.5, 0.36, 0.65).normalized. Let's compute elevation: |v| = sqrt(0.25+0.1296+0.4225)= sqrt(0.802)=0.8956 → y=0.402 → 23.7°. Good.

Directional light:
```
const sun = new THREE.DirectionalLight(0xfff2e0, 3.1);
sun.position.copy(sunDir).multiplyScalar(90);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
const sc = sun.shadow.camera; sc.left=-36; sc.right=36; sc.top=36; sc.bottom=-36; sc.near=10; sc.far=220; 
sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.06;
scene.add(sun); scene.add(sun.target); target at (0,0,0)? Boat at (12,14) within 36 ✓.
```
Hmm shadow camera centered at light target (0,0,0) with ortho ±36 in light space — covers island (r=20) and boat (r=19) ✓.

Hemisphere:
```
const hemi = new THREE.HemisphereLight(0xbdd8f0, 0x2f4a2a, 0.55); scene.add(hemi);
```

Sky addon + sun position uniform.

Ocean. Let's write shaders.

Vertex:
```glsl
#define NWAVES ${WAVES.length}
uniform float uTime;
uniform vec2 uDir[NWAVES];
uniform vec4 uWave[NWAVES]; // x=amp, y=k, z=omega, w=steepness
varying vec3 vWorld;
varying vec3 vNormalW;
varying float vHeight;

void main(){
  vec3 p = position;
  vec3 disp = vec3(0.0);
  vec3 tg = vec3(1.0,0.0,0.0);
  vec3 bm = vec3(0.0,0.0,1.0);
  for (int i=0;i<NWAVES;i++){
    vec4 wp = uWave[i];
    vec2 d = uDir[i];
    float f = wp.y * dot(d, p.xz) - wp.z * uTime;
    float s = sin(f);
    float c = cos(f);
    float a = wp.x;
    float q = wp.w;
    disp.x += q*a*d.x*c;
    disp.z += q*a*d.y*c;
    disp.y += a*s;
    tg.x += -q*a*wp.y*d.x*d.x*s;
    tg.y += a*wp.y*d.x*c;
    tg.z += -q*a*wp.y*d.x*d.y*s;
    bm.x += -q*a*wp.y*d.y*d.x*s;
    bm.y += a*wp.y*d.y*c;
    bm.z += -q*a*wp.y*d.y*d.y*s;
  }
  p += disp;
  vec4 wpWorld = modelMatrix * vec4(p, 1.0);
  vWorld = wpWorld.xyz;
  vNormalW = normalize(mat3(modelMatrix) * normalize(cross(bm, tg)));
  vHeight = disp.y;
  gl_Position = projectionMatrix * viewMatrix * wpWorld;
}
```

Fragment as described.

Uniform colors: 
```
uDeep: new THREE.Color(0x06303f)? 
```
Let's use hex sRGB: deep 0x04303F? Hmm as Color with sRGB→linear conversion: 0x0A3A4A → linear ~ (0.0033,0.0423,0.0704). That's quite dark. Fine — deep ocean. shallow 0x2E8C8C? linear ~ (0.028,0.27,0.27). Good. Foam 0xEAF2F5.

uSunColor: 0xfff0d8 → linear ~ (1, 0.87, 0.71).
uHorizon: match fog-ish but a bit brighter: 0xBBD3E6? linear ~ (0.49,0.65,0.79). uZenith: 0x2E63A8 → linear (0.028,0.13,0.4). Hmm zenith after ACES will darken. Let's set zenith 0x3A7BC8.

Now write water fragment fully:

```glsl
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uFoamColor;
uniform vec3 uHorizonColor;
uniform vec3 uZenithColor;
uniform vec3 uSunColor;
uniform vec3 uSunDir;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
uniform float uTime;
varying vec3 vWorld;
varying vec3 vNormalW;
varying float vHeight;

float hash21(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float vnoise(vec2 p){
  vec2 i = floor(p); vec2 f = fract(p);
  vec2 u = f*f*(3.0-2.0*f);
  return mix(mix(hash21(i), hash21(i+vec2(1.0,0.0)), u.x),
             mix(hash21(i+vec2(0.0,1.0)), hash21(i+vec2(1.0,1.0)), u.x), u.y);
}
vec3 skyColor(vec3 dir){
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 c = mix(uHorizonColor, uZenithColor, pow(h, 0.42));
  float cs = max(dot(dir, uSunDir), 0.0);
  c += uSunColor * pow(cs, 6.0) * 0.28;
  c += uSunColor * pow(cs, 220.0) * 3.0;
  return c;
}
void main(){
  vec3 N = normalize(vNormalW);
  vec3 toCam = cameraPosition - vWorld;
  float dist = length(toCam);
  vec3 V = toCam / dist;

  // fine ripple detail (fades with distance)
  float fade = 1.0 - smoothstep(25.0, 140.0, dist);
  vec2 q = vWorld.xz;
  vec2 rip = vec2(0.0);
  rip += vec2(0.86,0.51) * cos(dot(vec2(0.86,0.51), q)*1.9 - uTime*2.4);
  rip += vec2(-0.4,0.92) * cos(dot(vec2(-0.4,0.92), q)*3.1 + uTime*3.0);
  N = normalize(N + vec3(-rip.x, 0.0, -rip.y) * 0.05 * fade);

  float ndv = max(dot(N, V), 0.0);
  float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);

  vec3 R = reflect(-V, N);
  R.y = abs(R.y);
  vec3 sky = skyColor(normalize(R));

  float dCenter = length(vWorld.xz);
  float shallowMix = smoothstep(30.0, 15.0, dCenter);
  vec3 water = mix(uDeep, uShallow, shallowMix * 0.9);
  // translucency on crests
  water += uShallow * 0.5 * smoothstep(0.15, 0.75, vHeight) * (0.35 + 0.65*shallowMix);

  vec3 col = mix(water, sky, clamp(fres, 0.0, 1.0));

  // sun specular
  vec3 H = normalize(uSunDir + V);
  float nh = max(dot(N, H), 0.0);
  col += uSunColor * (pow(nh, 420.0) * 4.0 + pow(nh, 48.0) * 0.35);

  // foam
  float crestFoam = smoothstep(0.45, 0.8, vHeight);
  float ring = smoothstep(26.0, 20.5, dCenter) * smoothstep(14.5, 18.5, dCenter);
  float bands = 0.55 + 0.45 * sin(dCenter * 1.6 - uTime * 1.8);
  float shoreFoam = ring * bands;
  float n1 = vnoise(q * 0.55 + vec2(uTime * 0.12, uTime * 0.07));
  float n2 = vnoise(q * 1.9 - vec2(uTime * 0.2, 0.0));
  float foam = clamp(crestFoam * 0.9 + shoreFoam, 0.0, 1.0) * (0.45 + 0.9 * n1 * (0.6 + 0.6*n2));
  foam = clamp(foam, 0.0, 1.0);
  col = mix(col, uFoamColor * (0.55 + 0.45 * skyColor(vec3(0.0,1.0,0.0))), foam);
```
Hmm foam color: simply mix to uFoamColor (linear). Keep `mix(col, uFoamColor, foam)`.

```
  // fog
  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fogF);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
Note: `#include` inside main after gl_FragColor — the chunks reference gl_FragColor; fine.

Careful: colorspace_fragment uses `linearToOutputTexel(gl_FragColor)`. Works.

Ocean mesh: `new THREE.Mesh(geo, mat)` with `mat.side = THREE.FrontSide`, `frustumCulled = false`? Displacement small; keep default (bounding sphere from flat plane; fine).

Now `heightAt` must match shader vertical displacement at undisplaced (x,z): shader uses `dot(d, p.xz)` where p is the ORIGINAL local position (before displacement) ✓ since we compute f using p before adding disp. Yes — f computed from p.xz at start of loop iteration... wait: inside the loop we use `p.xz` but `p` is only modified after the loop (`p += disp`). Yes, disp accumulates separately. ✓. And JS heightAt uses same formula. ✓ Also modelMatrix is identity (mesh at origin, no rotation) ✓.

Now island code, palms, leaves, boat, then loop.

Animation loop:
```
let waveTime = 0;
const clock = new THREE.Clock();
let ready = false;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  oceanMat.uniforms.uTime.value = waveTime;
  updateBoat(dt);
  updateLeaves(waveTime);
  renderer.render(scene, camera);
  if (!ready) { ready = true; (window as any).__ready = true; }
});
```
Note clock.getDelta first call ~0.

__ocean:
```
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => waveHeightAt(x, z, t),
  time: (): number => waveTime,
};
```

Now leaves update function with dummy Object3D.

Let me write palm/leaf code:

```ts
interface LeafInstance { pos: THREE.Vector3; yaw: number; lift: number; roll: number; phase: number; scale: number; }
```

Leaf geometry:
```
function makeLeafGeometry(): THREE.BufferGeometry {
  const L = 2.6, W = 0.7, SU = 12, SV = 3;
  const geo = new THREE.PlaneGeometry(L, W, SU, SV);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i); // -L/2..L/2
    const y = pos.getY(i); // -W/2..W/2
    const u = (x + L/2) / L; // 0..1
    const width = 0.06 + 0.34 * Math.sin(Math.PI * (0.12 + 0.86 * u));
    const v = y / (W/2); // -1..1
    const nx = u * L;
    const nz = v * width * (u > 0.55 ? 1.0 : 1.0);
    const ny = -1.15 * u * u + Math.abs(nz) * 0.35 + 0.12 * Math.sin(Math.PI*u);
    pos.setXYZ(i, nx, ny, nz);
  }
  geo.computeVertexNormals();
  return geo;
}
```
Wait PlaneGeometry(L, W, SU, SV): width along x = L, height along y = W. Segments SU along x, SV along y. Good. Width taper: at u=1, width = 0.06+0.34*sin(π*0.98)= 0.06+0.34*0.0628=0.081 — narrow tip ✓. At u=0: 0.06+0.34*sin(0.377)=0.06+0.125=0.185 ✓.

Hmm the leaf midrib fold: `+ Math.abs(nz)*0.35` raises edges → V shape ✓.

Leaf color: use instanceColor variation: greens from 0x3E7A2E to 0x6FA03A.

Palm trunk material: 0x8A6A45 with roughness 0.95. Maybe add ring pattern? skip.

Coconuts: skip.

Now assemble palms:

```
const palmGroup = new THREE.Group();
islandGroup.add(palmGroup);
const leafData: LeafInstance[] = [];
const leafCount = palms.length * LEAVES_PER_PALM;
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafCount);
leaves.castShadow = true; leaves.receiveShadow = false;
let li = 0;
for (const p of palms) {
  // trunk
  ...
  const crown = curve.getPoint(1);
  for (let j=0;j<LEAVES_PER_PALM;j++){
    leafData.push({ pos: crown.clone().add(new THREE.Vector3(0, -0.05 - 0.05*Math.random()?, 0)), yaw: (j/LEAVES_PER_PALM)*Math.PI*2 + rng()*0.4, lift: 0.42 + rng()*0.35, roll: (rng()-0.5)*0.5, phase: rng()*Math.PI*2, scale: 0.85 + rng()*0.4 });
  }
}
```
Use seeded rng only (deterministic). Fine.

Set instance colors once, then matrices each frame.

updateLeaves:
```
const dummy = new THREE.Object3D();
function updateLeaves(t: number): void {
  const gust = 0.6 + 0.4 * Math.sin(t * 0.31) + 0.15*Math.sin(t*0.83+1.7);
  for (let i=0;i<leafData.length;i++){
    const d = leafData[i];
    const sway = Math.sin(t*1.6 + d.phase) * 0.09 * gust + Math.sin(t*3.1 + d.phase*1.7)*0.035*gust;
    dummy.position.copy(d.pos);
    dummy.rotation.set(d.roll + sway*0.7, d.yaw, d.lift + sway);
    dummy.scale.setScalar(d.scale);
    dummy.updateMatrix();
    leaves.setMatrixAt(i, dummy.matrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}
```
Note: with default rotation order XYZ, applying roll about X then yaw Y then lift Z... The composed R = Rx*Ry*Rz? THREE Euler XYZ means R = Rx·Ry·Rz? Actually THREE's Euler 'XYZ' order means rotation matrix = Rx * Ry * Rz? In three, `Quaternion.setFromEuler` with order XYZ computes q = qx * qy * qz? Let me not worry — small angles.

But careful: lift about Z with geometry along +x: positive Z rotation lifts tip ✓ (as computed). And yaw about Y rotates the frond direction ✓. Good.

Also we want leaves to point outward from crown — geometry starts at origin extending +x, so crown position is base ✓.

Now boat code. Let's write buildBoat():

```
function buildHullGeometry(): THREE.BufferGeometry { ... }
```

Stations & profile as planned. Let me write:

```
interface Station { x: number; w: number; top: number; bottom: number; }
const STATIONS: Station[] = [
  { x: -2.00, w: 0.60, top: 0.30, bottom: -0.26 },
  { x: -1.45, w: 0.76, top: 0.26, bottom: -0.44 },
  { x: -0.50, w: 0.84, top: 0.23, bottom: -0.55 },
  { x:  0.60, w: 0.76, top: 0.23, bottom: -0.50 },
  { x:  1.50, w: 0.48, top: 0.28, bottom: -0.30 },
  { x:  2.10, w: 0.10, top: 0.42, bottom:  0.02 },
];
const PROF = 7; // points per section
function sectionPoint(s: Station, j: number): THREE.Vector3 {
  const top = s.top, bot = s.bottom, w = s.w;
  const t = (top - bot);
  const ys = [top, top - t*0.42, bot + t*0.14, bot, bot + t*0.14, top - t*0.42, top];
  const zs = [-w, -w*0.95, -w*0.6, 0, w*0.6, w*0.95, w];
  return new THREE.Vector3(s.x, ys[j], zs[j]);
}
```
Then geometry with positions & indices, computeVertexNormals. Add stern cap fan and bow cap fan.

Deck geometry:
```
function buildDeckGeometry(): THREE.BufferGeometry {
  positions: for each station, two points at y = s.top - 0.07, z = ±s.w*0.9;
  quads.
}
```

Boat group assembly:
```
const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
const hullMat = new THREE.MeshStandardMaterial({ color: 0xE8EEF0, roughness: 0.45, metalness: 0.05 });
const hull = new THREE.Mesh(hullGeo, hullMat); hull.castShadow = true; hull.receiveShadow = true; boat.add(hull);
const deckMat = new THREE.MeshStandardMaterial({ color: 0xB98A55, roughness: 0.8 });
const deck = new THREE.Mesh(deckGeo, deckMat); deck.castShadow = true; boat.add(deck);
const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.5, 0.86), cabinMat) at (-0.45, 0.48, 0)
const roof = box(1.25,0.06,0.95) at (-0.45,0.76,0) darker
mast cylinder(0.05,0.07,3.3) at (0.35, 1.9, 0)
boom cylinder(0.04,0.04,1.9) rotated z=PI/2 at (-0.6,0.62,0)
mainsail, jib
rudder? skip. 
```
Wait: cabin at y 0.48 with height 0.5 → spans 0.23..0.73; deck top at ~0.23 ✓.

Also add small bow rail? skip.

Mast base at deck: cylinder height 3.3 centered y = 0.25+1.65 = 1.9 ✓.

Sails: tack (0.3, 0.66), head (0.3, 3.45), clew (-1.5, 0.66). billow 0.3 (direction: normal of sail plane is ±z; compute billow vector as (0,0,-0.3)? Use fixed vector `new THREE.Vector3(0,0,-0.32)`.

Jib: tack (1.85, 0.42), head (0.42, 3.2), clew (0.95, 0.62)? Hmm the clew should be aft of tack for a jib? Jib triangle: luff from tack (foredeck) to head (near mast top); foot from tack to clew (aft). So clew aft: (1.0, 0.6). tack (1.85,0.42). OK.

makeSail(tack, head, clew, billowVec, seg).

Sail material DoubleSide, color 0xF5F0E4.

Also maybe a small red flag at masthead: box? skip.

Boat update:

```
const BOAT_BASE = new THREE.Vector2(12, 14);
const BOAT_YAW = 0.95;
const BOAT_OFFSET = 0.06;
let boatYaw = BOAT_YAW;
function updateBoat(t: number, dt: number): void {
  const px = BOAT_BASE.x + Math.sin(t*0.045)*0.7;
  const pz = BOAT_BASE.y + Math.cos(t*0.037)*0.6;
  boat.position.set(px, waveHeightAt(px,pz,t) + BOAT_OFFSET, pz);
  const fx = Math.cos(boatYaw), fz = -Math.sin(boatYaw);
  const sx = -fz, sz = fx; // local +z in world
```
Wait earlier: local +z maps to (sin ry, 0, cos ry). With forward f = (cos ry, 0, -sin ry): local +z = (sin ry, 0, cos ry) = (-fz, 0, fx) ✓ since fz = -sin ry → -fz = sin ry; fx = cos ry ✓. Good: s = (-fz, fx).

```
  const L = 1.7, B = 0.75;
  const hF = waveHeightAt(px + fx*L, pz + fz*L, t);
  const hB = waveHeightAt(px - fx*L, pz - fz*L, t);
  const hS = waveHeightAt(px + sx*B, pz + sz*B, t);
  const hN = waveHeightAt(px - sx*B, pz - sz*B, t);
  const targetPitch = Math.atan2(hB - hF, 2*L); // rotation.z: positive lifts bow when front lower?
```
Earlier: rotation.z positive lifts bow (point (1,0,0) → (cos, sin)). We want bow up when hF > hB: rotation.z = atan2(hF - hB, 2L). So targetPitch = Math.atan2(hF - hB, 2*L) * 0.8.

```
  const targetRoll = -Math.atan2(hS - hN, 2*B) * 0.8;
```
Then smooth:
```
  const k = 1 - Math.exp(-dt*5);
  boatPitch += (targetPitch - boatPitch)*k;
  boatRoll += (targetRoll - boatRoll)*k;
  boat.rotation.set(boatRoll, boatYaw, boatPitch);
```
Note Euler order YXZ: set(x=roll, y=yaw, z=pitch) ✓.

Also maybe yaw slowly oscillates: boatYaw = BOAT_YAW + sin(t*0.06)*0.15. Then recompute fx etc. Fine.

Now `__boat = boat`.

Island group: `scene.add(islandGroup); (window as any).__island = islandGroup;`

Requirement: "Expose the island (Mesh or Group) as __island; it receives shadows." Set island mesh receiveShadow = true.

Also maybe add some rocks near shore (a few icosahedron meshes) for looks — optional; adds quality. Add 8 rocks using IcosahedronGeometry with random scale, placed near shoreline, dark gray, receiveShadow+castShadow. Cheap and improves look. Also maybe a few birds? Skip.

Let's include rocks — small code.

Now check the requirement "at least 5 palm trees... Draw ALL leaves of all palms as ONE InstancedMesh with at least 30 instances". leafCount = palms.length*7 ≥ 35 if palms ≥5 ✓.

Fallback to guarantee ≥6 palms: I'll write placement loop with relaxation:
```
const palms: {x:number,z:number,y:number,h:number,lean:number,leanDir:number}[] = [];
let seed = 20240607;
const rng = mulberry32(seed);
for (let attempt=0; attempt<4000 && palms.length<7; attempt++){
  const ang = rng()*Math.PI*2;
  const rad = 5 + rng()*13;
  ...
  if (y<1.2 || y>6.0) continue;
  if (palms.some(...dist<4.2)) continue;
  palms.push(...);
}
// fallback: force
while (palms.length < 5) { place at angle palms.length*2.4, radius 10, y = max(islandHeight,1.5) }
```
Fallback must not place in water weirdly; use radius 9 + i*2 with y = islandHeight(x,z) (may be low). It's a fallback only; likely not used.

Now check island height at radius 5..18: at r=5, bump = smoothstep(1-5/30=0.833) = 0.833²(3-1.667)=0.694*1.333=0.926 → h≈0.926*(5.5+5.5n) - 3.2*0.074 ≈ 0.926*8 - 0.24 ≈ 7.2. At r=18: t=0.4, smoothstep=0.16*(3-0.8)=0.352 → h = 0.352*8 - 3.2*0.648 = 2.82-2.07=0.75. So y range 1.2..6 occurs around r=10..16. Good, palms ring the island. 

Peak height ~ 8-11 above water ✓ (5-15).

Now the shore foam ring at d 14.5-26 in water shader: shoreline ~19.5 avg, varies with noise (n varies 0..1 → shoreline radius varies: for n=0: bump*5.5 = 3.2(1-bump) → bump=0.368 → t: smoothstep(t)=0.368 → t≈0.4 → r=18; for n=1: bump*11=3.2-3.2bump → bump=0.225→ t≈0.29 → r=21.3). So shoreline 18-21.3. Foam ring band smoothstep(26,20.5,d)*smoothstep(14.5,18.5,d): peaks around d 18.5-20.5. Good.

But water plane is flat at y=0 while island rises; near shore water covers island below y=0 — fine.

Also the island's underwater skirt at r>19.5 is below water — but water is opaque so we see water color; shallowMix makes it turquoise near island ✓.

Now let's double check water depth-based shallow color uses distance from origin only — fine.

Sky addon import path: 'three/addons/objects/Sky.js'. Types: three/addons has types in the package (three's types include examples/jsm? With `three` package, `three/addons/*` maps via package exports; TypeScript types come from `three/examples/jsm/...` types included in @types? Modern three ships its own .d.ts for examples/jsm. Since r150+, three includes types for addons under `three/examples/jsm/...d.ts` and `three/addons` alias is declared in three's package.json exports with types? Hmm. The instruction says import addons from 'three/addons/...', so presumably the environment supports it (types included). Sky.d.ts exists in three/examples/jsm/objects/Sky.d.ts. For 'three/addons/objects/Sky.js' TS resolution: three's package.json has `"exports": { ".": ..., "./addons/*": "./examples/jsm/*", ... }`? In three r160+, package.json exports includes `"./addons/*": "./examples/jsm/*"`? Let me recall three's package.json:

```
"exports": {
    ".": {
      "import": "./build/three.module.js",
      "require": "./build/three.cjs"
    },
    "./examples/fonts/*": "./examples/fonts/*",
    "./examples/jsm/*": "./examples/jsm/*",
    "./addons": "./examples/jsm/Addons.js",
    "./addons/*": "./examples/jsm/*",
    ...
}
```
Hmm I think recent three added "./addons/*". Also there's a `three/addons` types mapping? With moduleResolution "bundler" or "node16", TS resolves exports and finds .d.ts next to .js. Should be fine. Given the prompt mandates it, proceed.

Sky material uniform typing: `Sky` class extends Mesh<BufferGeometry>? In Sky.d.ts: `class Sky extends Mesh<TypedArray... >`? Let me just do:
```
const sky = new Sky();
const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;
```
Hmm Sky's material type might be `ShaderMaterial` already. Cast is safe either way? If material typed as ShaderMaterial, casting to ShaderMaterial fine.

Actually Sky.d.ts declares `material: ShaderMaterial`? The class is `class Sky extends Mesh<BoxGeometry, ShaderMaterial>`. Either way fine.

Uniform access: `skyUniforms['turbidity'].value = 5;` IUniform.value is any ✓.

Now let's also ensure the Sky is not affected by fog (ShaderMaterial fog false default ✓).

One more consideration: The Sky box scaled 4000 with camera far 8000 ✓. But `scene.fog` doesn't apply.

Also add `sky.renderOrder`? Not needed.

Potential issue: Sky addon's shader in newer three versions uses `#include <common>`? It's fine.

Now, tone mapping exposure 0.62 and Sky's brightness: Sky output can be very bright (HDR); with ACES 0.62 it'll look decent.

Let me now think about the water fresnel/sky approx vs actual Sky: The water reflects using our gradient (horizon 0x9FC0DC-ish, zenith 0x3A7BC8) — approximate. Fine.

Let's set:
- uHorizonColor: new THREE.Color(0xB8D2E8) → linear.
- uZenithColor: new THREE.Color(0x2F6DB5).
- uFogColor: new THREE.Color(0xAFC9DE)? Use same as horizon but slightly desaturated: 0xB4CBDD.

Hmm scene.fog color set from same Color object.

Let's finalize numbers:
FOG = 0xB6CBDC, near 120, far 420.

Water deep: 0x0B3B4E? Let's compute linear of 0x0B3B4E: (11,59,78)/255 = (0.043,0.231,0.306) sRGB → linear ≈ (0.0033, 0.0437, 0.0762). Dark blue-teal ✓.
Shallow: 0x3FA9A5 → linear ≈ (0.0508, 0.396, 0.372)? (63,169,165)/255=(0.247,0.663,0.647) → linear (0.0508,0.398,0.376). Nice turquoise.
Foam: 0xEFF6F8 → linear ~ (0.87,0.93,0.95)? (239,246,248)/255 = (0.937,0.965,0.973) → linear (0.865,0.923,0.943). Bright but ACES will bring down. Foam should probably be a bit less than full white; fine.

Sun color 0xFFE9C4 → linear (1, 0.79, 0.55)? (255,233,196)→(1,0.914,0.769) sRGB → linear (1, 0.816, 0.564). Warm ✓.

Directional light color 0xFFEFD8, intensity 3.0.

Hemisphere: sky 0xBDD8F2, ground 0x40552E, intensity 0.5.

Island grass 0x5C8A3C? Let's use 0x4F7C34 and variation.

Sand 0xE6D6A6, wet sand 0xC9B587, underwater sand 0xA89468? Actually underwater we might see through shallow water? No, opaque. Use sand colors anyway.

Rock 0x77706A.

Now write final code carefully, ensuring TS strict compliance.

Potential TS issues:
- `THREE.PlaneGeometry` attributes typed as `BufferAttribute | InterleavedBufferAttribute | GLBufferAttribute`? In recent three types, `BufferGeometry.attributes` is `{ [name: string]: BufferAttribute | InterleavedBufferAttribute }`. So `geo.attributes.position as THREE.BufferAttribute` works.
- `InstancedMesh.setColorAt` exists ✓.
- `new THREE.Fog(color, near, far)` ✓.
- `sun.shadow.camera` is OrthographicCamera ✓.
- `renderer.setAnimationLoop(cb)` ✓.

Write mulberry32:
```
function mulberry32(a: number): () => number {
  return function (): number {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
```

smoothstep helper:
```
function smoothstep(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}
```

Island vertex colors need noise-based grass variation: use vnoise.

Let me write the island:

```
const ISLAND_SIZE = 120, ISLAND_SEG = 180, ISLAND_R = 30;
function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const t = Math.max(0, 1 - r / ISLAND_R);
  const bump = t * t * (3 - 2 * t);
  const n = fbm(x * 0.055 + 31.7, z * 0.055 + 11.3);
  const detail = (fbm(x * 0.22 + 5.1, z * 0.22 + 9.7) - 0.5) * 1.6;
  let h = bump * (5.2 + 6.0 * n) - 3.4 * (1 - bump) + detail * bump;
  if (r > ISLAND_R) h -= Math.min(10, (r - ISLAND_R) * 0.18);
  return h;
}
```
Peak: at r=0, bump=1, n up to ~0.9 → 5.2+5.4=10.6 + detail*1 (±0.8) → ~11 max ✓ within 5-15.

Shoreline: bump*(5.2+6n) = 3.4(1-bump). n=0.5: bump*8.2=3.4-3.4bump → bump=0.293 → t≈0.34 → r≈19.8. Good.

fbm returns 0..~0.94 with 4 octaves summing 0.5+0.25+0.125+0.0625=0.9375 max, mean ~0.47.

Careful: detail uses fbm-0.5 range ±0.47*1.6 = ±0.75 ✓.

Geometry build:
```
const islandGeo = new THREE.PlaneGeometry(ISLAND_SIZE, ISLAND_SIZE, ISLAND_SEG, ISLAND_SEG);
islandGeo.rotateX(-Math.PI/2);
const ip = islandGeo.attributes.position as THREE.BufferAttribute;
for (let i=0;i<ip.count;i++){ ip.setY(i, islandHeight(ip.getX(i), ip.getZ(i))); }
ip.needsUpdate = true;
islandGeo.computeVertexNormals();
```
Colors:
```
const inrm = islandGeo.attributes.normal as THREE.BufferAttribute;
const colArr = new Float32Array(ip.count*3);
const cSand = new THREE.Color(0xE6D6A6);
const cWet = new THREE.Color(0xC7B183);
const cUnder = new THREE.Color(0x8E7C55);
const cGrass = new THREE.Color(0x4E7C33);
const cGrassDry = new THREE.Color(0x8A9448);
const cRock = new THREE.Color(0x767069);
const tmp = new THREE.Color();
for (...) {
  const x=..., y=..., z=..., ny = inrm.getY(i);
  const vn = fbm(x*0.35+2.2, z*0.35+7.7);
  if (y < 0.15) {
    tmp.copy(cUnder).lerp(cWet, smoothstep(-2.5, 0.15, y));
  } else {
    tmp.copy(cWet).lerp(cSand, smoothstep(0.15, 0.75, y));
    tmp.lerp(vn > 0.55 ? cGrassDry : cGrass, smoothstep(0.9, 2.0, y));
  }
  tmp.lerp(cRock, smoothstep(0.80, 0.55, ny));
  const shade = 0.88 + 0.24*vn;
  colArr[i*3] = tmp.r*shade; ...
}
islandGeo.setAttribute('color', new THREE.BufferAttribute(colArr,3));
```
Hmm `vn > 0.55 ? cGrassDry : cGrass` creates hard patches; better lerp factor: `tmp.lerp(cGrassDry, smoothstep(0.55,0.8,vn)*0.5)`. Fine.

Material: MeshStandardMaterial({vertexColors:true, roughness:0.95, metalness:0}).

Island mesh castShadow = true, receiveShadow = true.

Note: shadow acne on 1-unit resolution terrain with normalBias 0.06 fine.

Now rocks:
```
const rockMat = new THREE.MeshStandardMaterial({ color: 0x6E6862, roughness: 0.9 });
for (let i=0;i<10;i++){
  const a = rng()*Math.PI*2; const rad = 16 + rng()*7;
  const x = Math.cos(a)*rad, z = Math.sin(a)*rad;
  const y = islandHeight(x,z);
  if (y > 2.5) continue; // skip
  const s = 0.5 + rng()*1.3;
  const m = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 1), rockMat);
  m.position.set(x, y + s*0.25, z);
  m.rotation.set(rng()*3, rng()*3, rng()*3);
  m.scale.set(1, 0.7+rng()*0.4, 1);
  m.castShadow = true; m.receiveShadow = true;
  islandGroup.add(m);
}
```
IcosahedronGeometry(s,1) is faceted; flat shading? Set rockMat.flatShading = true for rocky look. Good.

Now boat hull material color: white hull 0xE9EEF2 with teal stripe? Add a stripe via a thin box? Skip; maybe hull two-tone: hull white, deck teak, cabin white with dark trim. Add a "waterline stripe": a slightly larger thin box? skip.

Let's add a rub rail: torus? Not primitive-friendly for hull shape. Skip.

Now write makeSail:

```
function makeSail(tack: THREE.Vector3, head: THREE.Vector3, clew: THREE.Vector3, billow: number, seg = 10): THREE.BufferGeometry {
  const lu = new THREE.Vector3().subVectors(head, tack);
  const lv = new THREE.Vector3().subVectors(clew, tack);
  const nrm = new THREE.Vector3().crossVectors(lu, lv).normalize();
  const positions: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  const p = new THREE.Vector3();
  for (let i=0;i<=seg;i++){
    const u = i/seg;
    for (let j=0;j<=seg;j++){
      const v = j/seg;
      p.copy(tack).addScaledVector(lu, u).addScaledVector(lv, v);
      const b = billow * Math.sin(Math.PI*u) * (1 - v*v);
      p.addScaledVector(nrm, b);
      positions.push(p.x,p.y,p.z);
      uvs.push(u,v);
    }
  }
  for (let i=0;i<seg;i++) for (let j=0;j<seg;j++){
    const a = i*(seg+1)+j, b2=a+1, c=(i+1)*(seg+1)+j+1, d=(i+1)*(seg+1)+j;
    indices.push(a,b2,c, a,c,d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs,2));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}
```
Note: if u=1 and v=1 corners coincide (triangle) — degenerate quad but harmless.

billow sign: nrm = cross(lu, lv). For mainsail: lu = head-tack = (0, 2.79, 0); lv = clew-tack = (-1.8, 0, 0). cross((0,2.79,0),(-1.8,0,0)) = (2.79*0 - 0*0, 0*(-1.8) - 0*0, 0*0 - 2.79*(-1.8)) = (0, 0, 5.02) → +z. billow positive pushes +z. Choose billow = 0.35 → sail bulges toward +z (toward camera-ish). Fine.

Jib: lu = head - tack = (0.42-1.85, 3.2-0.42, 0) = (-1.43, 2.78, 0); lv = clew - tack = (1.0-1.85, 0.6-0.42,0) = (-0.85, 0.18, 0). cross = (2.78*0.18? ) compute: cross(a,b) with a=(-1.43,2.78,0), b=(-0.85,0.18,0): z = a.x*b.y - a.y*b.x = (-1.43*0.18) - (2.78*(-0.85)) = -0.257 + 2.363 = 2.106 → +z. billow 0.25.

OK.

Now let's assemble the file. Also need `boat` added to scene.

Check boat position within 25 units of origin: base (12,14) radius 18.44 + drift 0.9 → ~19.3 ✓.

Now also requirement: boat meshes cast shadows — set castShadow on each mesh via traverse.

Let me also give the boat a slight bobbing yaw.

Finally the render loop and resize:

```
function onResize(): void {
  camera.aspect = window.innerWidth/window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}
window.addEventListener('resize', onResize);
```

Now double-check the water shader's use of `#include <tonemapping_fragment>` — that chunk is:
```
#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif
```
The `toneMapping` function is defined in tonemapping_pars_fragment which is included in the prefix for ShaderMaterial? Three's prefixFragment includes `parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : ''` plus `ShaderChunk['tonemapping_pars_fragment']`. Let me verify: In WebGLProgram, prefixFragment for non-raw materials includes:

```
parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk[ 'tonemapping_pars_fragment' ] : '',
parameters.toneMapping !== NoToneMapping ? getToneMappingFunction( 'toneMapping', parameters.toneMapping ) : '',
parameters.dithering ? '#define DITHERING' : '',
parameters.opaque ? '#define OPAQUE' : '',
ShaderChunk[ 'colorspace_pars_fragment' ],
...
```
Yes, I'm fairly confident these are in the fragment prefix for all non-raw materials. So including `<tonemapping_fragment>` and `<colorspace_fragment>` works. Good. (colorspace_pars_fragment defines linearToOutputTexel.)

Alternatively skip these includes and the water would be output in linear → too dark/washed mismatch. So include them.

Now the Sky addon: does it include tonemapping? In recent Sky.js the fragment ends with:
```
#include <tonemapping_fragment>
#include <colorspace_fragment>
gl_FragColor.a = 1.0;? 
```
Hmm order might be `gl_FragColor = vec4(..., 1.0); #include <tonemapping_fragment> #include <colorspace_fragment>`. I recall Sky.js has those includes. Fine.

Now, potential problem: fog on standard materials with Fog near 120 far 420 — island within 60 units, unaffected ✓.

Let me reconsider ocean size vs fog: ocean 400x400 → max view distance from camera to corner ~ sqrt((200-35)^2+(200-35)^2)=233. With fog far 420, the ocean edge at 233 is only ~50% fogged → we'd see the plane edge against sky! Bad. Need fog to fully hide the edge: fog far should be ≤ ~200 so that at distance 233 water is fully fog color and matches sky horizon. But then island (distance from camera ~30-70) partially fogged: island far side at distance ~70 → fog factor smoothstep(120,420,70)=0 ✓ if near=120. Let's set fog near 90, far 260. Then at 233: factor 1 ✓. At distance 70: 0 ✓. Ocean edge fully fogged ✓. But is the sky horizon color equal to fog color at that point? The sky near horizon in the direction of the ocean edge... The water fully fogged shows uFogColor; sky just above horizon shows sky color. Mismatch would show as a band. To mitigate, choose fog color close to the sky's horizon appearance after tone mapping. Hard to guarantee exactly, but we can pick a reasonable pale blue.

Alternative robust approach: make the water's far fog blend toward the same approximate sky gradient (i.e., use skyColor(vec3(dir.x, 0.02, dir.z)) for fog target). That guarantees a smooth transition into the sky at the horizon since our skyColor approximates the actual sky (though not identical to Sky addon's scattering). Hmm — then fog target varies with view direction; that's actually physically nicer (aerial perspective). Let's do: `vec3 fogTarget = skyColor(normalize(vec3(viewDirHorizontal.x, 0.03, viewDirHorizontal.z)))` where viewDir = (vWorld - cameraPosition) normalized. Then fog mixes to that. And set scene.fog color to a mid value for the island (island barely fogged anyway). This gives a smooth water→sky transition if our skyColor resembles Sky addon output near horizon. Reasonably close if we tune horizon color.

I'll do this: water fog target = skyColor(horizonDir) mixed with a haze color. And set the scene.fog color to a similar pale blue for consistency (island/palms fog negligible).

Also, could reduce the visible-edge problem further by making the ocean bigger? Requirement says at least 400x400; larger is allowed ("at least"). But segments ≤256 limits resolution. Keep 400 + strong fog.

Actually another trick: add a "distant water" ring? Overkill. Fog approach fine.

Let's set fog near 100, far 300 (scene.fog for island/rocks: negligible). Water manual: near 100, far 280.

Hmm, but then the mid-distance water (say 150-250) gets heavily hazed — that's realistic.

Let me now think about whether the ocean plane edge at 200 units from origin, and camera at (35,12,35): the nearest edge... the horizon line where water meets sky: at distance ~233 fully fogged, so visually water extends to fog. Good.

Now let's also consider adding a subtle sun glint path — spec handles.

Let me write the final code now, carefully.

One more detail: `renderer.info`? no.

Also expose `__scene`, `__camera`, `__renderer`.

Let me write out the code.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

/* ------------------------------------------------------------------ *
 *  Helpers
 * ------------------------------------------------------------------ */
function mulberry32(seed: number): () => number { ... }
function clamp(x,a,b) ...
function smoothstep(a,b,x) ...
function hash2(x,y) ...
function vnoise(x,y) ...
function fbm(x,y) ...
```

Waves:

```ts
interface WaveDef { dir: THREE.Vector2; amp: number; len: number; steep: number; k: number; om: number; }
const G = 9.81;
const WAVE_DEFS: WaveDef[] = [
  mkWave(1.0, 0.35, 0.34, 27, 0.55),
  mkWave(-0.72, 1.0, 0.23, 16, 0.5),
  mkWave(0.45, -1.0, 0.14, 11, 0.45),
  mkWave(1.0, -0.55, 0.085, 8.5, 0.4),
  mkWave(-0.9, -0.5, 0.05, 7, 0.35),
];
function mkWave(dx,dz,amp,len,steep): WaveDef {
  const l = Math.hypot(dx,dz);
  const k = (Math.PI*2)/len;
  return { dir: new THREE.Vector2(dx/l, dz/l), amp, len, steep, k, om: Math.sqrt(G*k) };
}
```
Order of function declarations: function declarations hoist, so mkWave used before definition in a const initializer at module top-level is fine (hoisted). Yes, function declarations are hoisted. But TS may complain "Block-scoped variable used before declaration"? Only for let/const. Function declarations fine.

waveHeightAt:
```
function waveHeightAt(x:number, z:number, t:number): number {
  let y = 0;
  for (const w of WAVE_DEFS) y += w.amp * Math.sin(w.k*(w.dir.x*x + w.dir.y*z) - w.om*t);
  return y;
}
```

Ocean material uniforms.

Now full code. Also note: `uDir` uniform array of Vector2 → three supports arrays of Vector2 for `vec2[]` ✓.

Write the shaders as template strings.

Let me write the final file text.

Also: should the water mesh receive fog from scene? Manual ✓.

Potential concern: `vHeight` used for foam — max sum amp = 0.34+0.23+0.14+0.085+0.05 = 0.845. crestFoam smoothstep(0.45,0.8) triggers on high crests ✓ (only biggest waves). Maybe lower to (0.35,0.7) for more foam. Use 0.38→0.72.

Now, boat sail shadows on deck — nice.

Let me also ensure the boat isn't inside the island: boat at (12,14), island waterline ~19.8 radius → boat at radius 18.4 is INSIDE the island shoreline (island height at r=18.4: t=1-18.4/30=0.387, bump=0.387²*(3-0.773)=0.1498*2.227=0.3336 → h = 0.3336*(5.2+6n) - 3.4*0.666. With n≈0.47: 0.3336*8.02=2.675 - 2.265 = 0.41 → above water! The boat at (12,14) would be on land!! Problem.

Requirement says boat floats at about (12, 0, 14). So the island must be smaller or shaped so that (12,14) (radius 18.4) is in water. Options: reduce island radius so waterline radius ~14, but requirement says island 30-50 across → waterline diameter 30-50 → radius 15-25. Radius 18.4 boat is right at the edge. Hmm. Make island asymmetric: shift island center? Requirement: "procedural island centered on the origin: about 30 to 50 units across". So it should be centered. With radius 15 (30 across), the shoreline at r=15 and boat at 18.4 → 3.4 units of water — tight but OK, and boat is 4 long. Let's make island ~32-36 across: waterline radius ~16-18. Boat at 18.44 → just outside shoreline, in shallow water. Hmm risky with noise variation (shoreline could extend to 19).

Alternative: make the island elongated along one axis (still "centered"): e.g., scale radius metric anisotropically: use elliptical radius with major axis along x? Then across dimension 30-50 in the elongated direction, ~32 in the other. Boat at (12,14): angle 49°. If we make the island narrower along the 45° diagonal... Let's define r' = sqrt((x/a)² + (z/b)²) with a=20, b=14 → ellipse 40 x 28 across. Hmm 28 < 30. a=22,b=16 → 44 x 32 ✓ within 30-50 (both dims ≥30). Boat at (12,14): r' = sqrt((12/22)² + (14/16)²) = sqrt(0.2975+0.7656)= sqrt(1.063)=1.031 > 1 → outside the island base radius. 

Let's define island height using r' = sqrt((x/a)^2+(z/b)^2) with a=22, b=16, and R (base) = 30 in that normalized space: t = 1 - r'/1? Let's redo: t = clamp(1 - r'/REFF, 0, 1) with REFF such that shoreline (h=0) occurs around r'≈0.65-0.7 → actual semi-axes 22*0.68≈15 and 16*0.68≈10.9 → island 30 x 22 across. Too small in z.

Better: choose bump falloff so shoreline at r' ≈ 0.85: then semi-axes 18.7 and 13.6 → 37 x 27. Hmm z dimension 27 < 30.

Requirement: "about 30 to 50 units across" — likely means overall size; an ellipse 40x30 might be judged "about 30 across" in the short direction — acceptable ("about"). But safer: keep it circular-ish and just move the boat? No—boat position is specified "about (12,0,14)".

Option: keep circular island with waterline radius ~15 (30 across) and boat at 18.4 → 3.4 units clearance. Boat hull half-length 2.1; if bow points outward, the bow could reach 20.5, stern at 16.3 — stern might touch shore. Point the boat bow outward (away from island) and it's fine visually — boat anchored just offshore. Actually a boat near the beach is nice! Just make sure it's not on land: at (12,14), island height must be < 0 (below water) with margin.

With circular island: waterline radius rw. Need islandHeight(12,14) ≤ -0.5 for safety. Let's tune: with R=30 and formula h = bump*(5.2+6n) - 3.4*(1-bump): shoreline at r'≈19.8 (computed). Too big. Scale: use R=24: t=1-r/24; at r=18.4: t=0.233, bump=0.0543*(3-0.467)=0.1376 → h = 0.1376*8 - 3.4*0.862 = 1.10-2.93 = -1.83 ✓ safely underwater. Island: shoreline where bump*8=3.4(1-bump) → bump=0.298 → smoothstep(t)=0.298 → t≈0.353 → r = 24*0.647 = 15.5 → island 31 across ✓ (30-50). Peak ~8-11 ✓. Good: R=24 gives 31-wide island, boat at 18.4 in water 3 units from shore, depth -1.8. 

But n varies 0..0.94 → shoreline varies: n=0.94: bump*10.84=3.4-3.4bump → bump=0.2387 → t≈0.285 → r=17.2. Still boat at 18.4 has: at r=18.4, t=0.2333, bump=0.1376: h=0.1376*10.84 - 3.4*0.8624 = 1.49-2.93 = -1.44 ✓ underwater. Good, plus detail ±0.75*bump(0.1376)=±0.1 negligible. Safe.

Hmm but 31 across is at the low end. Let's use R=26 → shoreline r ≈ 26*0.647 = 16.8 → 33.6 across; boat at 18.4: t = 1-18.4/26 = 0.292, bump = 0.0853*(3-0.585)=0.206 → h = 0.206*8 - 3.4*0.794 = 1.65-2.70 = -1.05 ✓ underwater (with n high: 0.206*10.84=2.23-2.70 = -0.47, still <0 ✓; plus detail 0.206*±0.75=±0.15 → could reach -0.32. OK, marginally underwater. Risky if the noise is extreme. Let's use R=25: boat t=1-0.736=0.264, bump=0.0697*(3-0.528)=0.1726 → h=0.1726*10.84-3.4*0.827= 1.87-2.81= -0.94; worst case n=0.94 & detail +0.75*0.17=+0.13 → -0.81 ✓ fine. Island across: 25*0.647*2 = 32.4 ✓.

Actually let me reduce the noise influence near the shore, or just accept. Also I could push the island's shape slightly: use a mild anisotropy making it a bit smaller in the boat's direction. Keep circular for simplicity; R=25.

Also palms placement radius 5..18 with y between 1.2 and 6: at r=16, t=0.36, bump=0.1296*2.28=0.2955 → h≈0.2955*8-3.4*0.70=2.36-2.40=-0.04 → so palms must be within r≲15. Our placement radius 5+rng*13 → up to 18; those with y<1.2 rejected ✓. Fine.

Rocks at rad 16..23: heights negative there → rocks in shallow water ✓ nice. But rocks with y>2.5 skipped; ok.

Shore foam ring should now be around r≈16.8: adjust water shader: ring = smoothstep(23, 17.5, d) * smoothstep(12.5, 16.0, d). And shallowMix = smoothstep(26, 13, dCenter).

Now the boat is 3 units from shore; camera at (35,12,35) — the boat at (12,14) is in front of the island ✓.

Let me double check the boat doesn't intersect the island visually: boat occupies radius 16.3..20.5 along its axis. Heading ry=0.95 → forward = (cos0.95, 0, -sin0.95) = (0.58, 0, -0.81) → bow at (12+1.22, 14-1.70) = (13.2, 12.3) radius 18.1; stern at (10.8, 15.7) radius 19.0. Hmm both around 18-19, and the island shoreline is at ~16.8 max ~18 in the noise-high direction. Direction of boat from origin: (12,14)/18.44 = (0.65, 0.76) → angle 49.4°. The island height there... we computed -0.94 average. Fine, ~2-3 units of clearance. Visually boat near the beach ✓.

Maybe rotate boat to be more parallel to shore (tangential): tangent direction at 49° is (−0.76, 0.65) or (0.76,−0.65). Forward = (cos ry, -sin ry) = (0.76,-0.65) → ry = 0.706. Use ry = 0.72 for a nice broadside-to-shore pose. Camera view direction from (35,35) to (12,14) is (-0.74,-0.67); boat forward (0.75,-0.70) — roughly perpendicular? dot = -0.555+0.469 = -0.086 → nearly perpendicular ✓ great, we see the boat's side/profile. 

Now let's finalize and write.

Also the sun direction: sunDir = (-0.5,0.36,0.65) normalized. The sun is in the +z, -x sky. Camera at (+35,+35) looks toward (-,-). So the sun is behind-left of the camera? Camera view dir ≈ (-0.7,-0.24,-0.7). Sun dir (-0.56,0.40,0.73): dot with view dir = 0.39 - 0.096 - 0.51 = -0.22 → sun is behind camera slightly (dot<0 means sun opposite to view direction → behind). Good: front-lit scene with visible specular path? Specular on water requires reflection of sun toward camera: reflect view about normal... sun behind camera means we'd see lit surfaces but the sun glint path would be away. Hmm, sun glitter on water is a big beauty factor. For glitter, sun should be in front (opposite side from camera) so the reflection path leads to the camera. With sun behind camera, water shows mostly sky reflection (still nice, blue) but no glitter path.

Let's put the sun in front-left: sunDir pointing from origin toward the sun located in the -x,-z quadrant but elevated: sunDir = (-0.62, 0.30, -0.45)? normalized: |v|=sqrt(0.384+0.09+0.2025)=sqrt(0.677)=0.823 → (-0.753,0.365,-0.547), elevation 21°. Then the sun is in the direction the camera looks → backlit scene: island faces toward camera in shadow (dark), sails backlit, water glitter path toward camera ✓ beautiful but island may be too dark. Compromise: sun to the side-front: sunDir = (-0.85, 0.32, 0.15)? That's -x mostly: |v| = sqrt(0.7225+0.1024+0.0225)= sqrt(0.847)=0.920 → (-0.923, 0.348, 0.163), elevation 20°. Camera sees island from (+x,+z): lit sides are -x and slightly +z. So we'd see the shadowed side of the island mostly. Hmm.

Let's think about the money shot: camera at (35,12,35). For a well-lit island with visible shadows and some glitter: sun azimuth between camera and perpendicular. If sun is at 90° from camera azimuth (side light), we get half-lit subject with long shadows across the frame and the glitter path off to one side (partially visible). Camera azimuth (direction from origin to camera) = 45°. Side light: sun azimuth = 45° ± 90° → 135° (i.e., direction (-0.7,0,+0.7)) or -45° ((0.7,0,-0.7)). 

Choose sun azimuth 135°: sunDir_horizontal = (-0.707, 0, 0.707). Elevation 22°: sunDir = (-0.655, 0.407, 0.655) (normalize (-0.707*cos22, sin22, 0.707*cos22) = (-0.655, 0.375, 0.655)). Then lit faces point -x,+z: camera at +x,+z sees the +z halves lit, -x halves dark → nice modeling. Shadows cast toward (+0.655, 0, -0.655) direction (i.e., +x,-z) — that's to the right side of the frame, away from camera-ish. Palm shadows will stretch across the island/beach visibly ✓. Water glitter: sun reflection direction — the mirror direction of the camera view about the water normal points toward azimuth 225° (-x,-z) — sun at 135°, so no direct glitter path, but the sun's glow near horizon on the water at azimuth 135 will appear on the left side of frame → visible ✓ (sun is to the left-behind? sun at azimuth 135 means position (-0.655,·,0.655) — that's to the left of the camera's view? Camera looks toward azimuth 225; the sun at 135 is 90° to the right of the view direction... let's see: view dir azimuth 225. Sun azimuth 135. Difference 90° → sun is off to the side, possibly just outside the 52° FOV (half-FOV horizontally ~ 40° given aspect 16:9 → hFOV ~ 78°, half 39°). So the sun itself is out of frame, but its glow on the water/sky at the left edge may show. Fine.

I'll go with sunDir ≈ (-0.655, 0.375, 0.655) normalized (already unit-ish: 0.429+0.1406+0.429=0.9986 ✓).

Elevation 22° gives decent shadows (length ~2.5x height).

Alright. Also the Sky addon sun position uses this direction ✓, and a visible sun disc will be off-frame; that's fine ("with a visible sun position" = light has a position; the sky shows sun where it is).

Hmm "with a visible sun position" probably means the sun position is reflected in the sky. Fine.

Let me reconsider: maybe better to have the sun partially in frame for drama? The island occupies the center; the sun at azimuth 135 elevation 22 would be at frame left edge or outside. Not needed.

Now finalize numbers for shadow camera: light at sunDir*90 = (-59, 34, 59). Shadow ortho ±36 covers island (r≤25) and boat (r≤20) ✓. But the shadow camera's frustum in light space: the island's extent perpendicular to light dir... ortho ±36 around the light target (origin) covers everything within 36 of the origin in light-space x/y. Island radius 25 + height → fine ✓.

near/far: light distance 90; objects within radius ~40 of origin → depth from light 50..130 → near 30, far 170. Set near 20, far 200 ✓.

Now write the code. I'll be careful about the island plane size: 120 with the island radius 25 and seabed falloff; plane edge at 60 → h = -3.4 - (60-25)*0.18 = -3.4-6.3 = -9.7 ✓ below water.

Wait the `if (r > ISLAND_R) h -= ...` uses R=25 → at r=60 subtract 6.3 ✓.

Also plane 120x120 with 180 segments = 0.667 unit resolution ✓ good for beach detail.

One more: the island mesh edges at y=-9.7 are far below water; the water plane is opaque so no visible seam ✓.

Palm count check with R=25: y between 1.2 and 6 at radius: solve bump*(5.2+6n)=... For n=0.5: h(r) = bump*8.2 - 3.4(1-bump). At r=10: t=0.6, bump=0.648 → 5.31-1.197=4.12 ✓. At r=13: t=0.48, bump=0.4423 → 3.63-1.90=1.73 ✓. At r=14: t=0.44,bump=0.379→3.11-2.11=0.99 ✗ (<1.2). So palms in r ∈ [6,14] roughly. Placement radius 5+rng*13 covers ✓. Min distance 4.2 with 7 palms in an annulus area π(14²-6²)=π*160=502 → plenty. Should find 7 within a few hundred attempts. Add fallback.

Trunk height 3.6-5.2 with lean; crown at y+height.

Now the leaf scale: frond length 2.6 * scale(0.85-1.25) → up to 3.2 units; palm 4-5 tall → leaves span ~3 radius. Fine.

Let me write out everything now, final.

Additional nicety: add a few seagulls? Skip.

Also maybe add subtle animation to the Sky? No.

Let me write the code.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

/* ============================== helpers ============================== */

function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return (): number => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function clamp01(x: number): number { return x < 0 ? 0 : x > 1 ? 1 : x; }
function smoothstep(a: number, b: number, x: number): number {
  const t = clamp01((x - a) / (b - a));
  return t * t * (3 - 2 * t);
}
function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}
function vnoise(x: number, y: number): number {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi), b = hash2(xi + 1, yi), c = hash2(xi, yi + 1), d = hash2(xi + 1, yi + 1);
  return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}
function fbm(x: number, y: number): number {
  let sum = 0, amp = 0.5, f = 1;
  for (let i = 0; i < 4; i++) { sum += amp * vnoise(x * f, y * f); f *= 2.03; amp *= 0.5; }
  return sum;
}
```

Then scene setup, waves, ocean, island, palms, boat, loop.

I need to double check `new THREE.Fog(...)` color param accepts Color ✓.

For scene.fog color: use the same as water fog. We'll create `const fogColor = new THREE.Color(0xB4CBDF);` and `scene.fog = new THREE.Fog(fogColor, 100, 300);` and pass `fogColor` to water uniforms (as THREE.Color value → vec3 uniform ✓, note: Color values are converted? For uniforms of type Color, three uploads r,g,b directly (working/linear) ✓ consistent with our shader math in linear space).

Now writing water uniforms:

```
const waterUniforms: { [k: string]: THREE.IUniform } = {
  uTime: { value: 0 },
  uDir: { value: WAVE_DEFS.map(w => w.dir.clone()) },
  uWave: { value: WAVE_DEFS.map(w => new THREE.Vector4(w.amp, w.k, w.om, w.steep)) },
  uDeep: { value: new THREE.Color(0x0b3b4e) },
  uShallow: { value: new THREE.Color(0x3fa9a5) },
  uFoam: { value: new THREE.Color(0xeef5f7) },
  uHorizon: { value: new THREE.Color(0xb9d2e8) },
  uZenith: { value: new THREE.Color(0x2c66ad) },
  uSunColor: { value: new THREE.Color(0xffe9c4) },
  uSunDir: { value: sunDir.clone() },
  uFogColor: { value: fogColor.clone() },
  uFogNear: { value: 90 },
  uFogFar: { value: 280 },
};
```
Type: use `Record<string, THREE.IUniform>`.

ShaderMaterial:
```
const waterMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: WATER_VERT,
  fragmentShader: WATER_FRAG,
  side: THREE.FrontSide,
});
```

Now the fragment shader's fog target: 
```
vec3 viewDirH = normalize(vec3(vWorld.x - cameraPosition.x, 0.0, vWorld.z - cameraPosition.z));
vec3 fogTarget = skyColor(normalize(vec3(viewDirH.x, 0.035, viewDirH.z)));
```
Then `col = mix(col, fogTarget, fogF);`

Hmm but the island/rocks use scene.fog with a flat color; at their distances fog is ~0 so no issue.

Let me now write the boat hull builder code fully.

```ts
interface HullStation { x: number; w: number; top: number; bottom: number; }

const HULL_STATIONS: HullStation[] = [
  { x: -2.00, w: 0.58, top: 0.30, bottom: -0.24 },
  { x: -1.45, w: 0.76, top: 0.26, bottom: -0.44 },
  { x: -0.50, w: 0.85, top: 0.22, bottom: -0.56 },
  { x:  0.60, w: 0.78, top: 0.22, bottom: -0.50 },
  { x:  1.50, w: 0.48, top: 0.27, bottom: -0.30 },
  { x:  2.10, w: 0.10, top: 0.44, bottom:  0.02 },
];
const HULL_PROFILE = 7;

function hullPoint(s: HullStation, j: number): THREE.Vector3 {
  const span = s.top - s.bottom;
  const ys = [s.top, s.top - span * 0.40, s.bottom + span * 0.14, s.bottom,
              s.bottom + span * 0.14, s.top - span * 0.40, s.top];
  const zs = [-s.w, -s.w * 0.95, -s.w * 0.62, 0, s.w * 0.62, s.w * 0.95, s.w];
  return new THREE.Vector3(s.x, ys[j], zs[j]);
}

function buildHullGeometry(): THREE.BufferGeometry {
  const pos: number[] = [];
  const idx: number[] = [];
  const n = HULL_STATIONS.length;
  for (const s of HULL_STATIONS) for (let j = 0; j < HULL_PROFILE; j++) {
    const p = hullPoint(s, j); pos.push(p.x, p.y, p.z);
  }
  for (let i = 0; i < n - 1; i++) {
    for (let j = 0; j < HULL_PROFILE - 1; j++) {
      const a = i * HULL_PROFILE + j;
      const b = (i + 1) * HULL_PROFILE + j;
      const c = (i + 1) * HULL_PROFILE + j + 1;
      const d = i * HULL_PROFILE + j + 1;
      idx.push(a, b, c, a, c, d);
    }
  }
  // transom (stern) cap
  const base = 0;
  for (let j = 1; j < HULL_PROFILE - 1; j++) idx.push(base, base + j, base + j + 1);
  // bow cap
  const bowBase = (n - 1) * HULL_PROFILE;
  for (let j = 1; j < HULL_PROFILE - 1; j++) idx.push(bowBase, bowBase + j + 1, bowBase + j);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
```
Wait: the stern cap fan from p0 (top-left deck edge) — normal -x as computed ✓. But the fan includes the top edge region: p0..p6 spans the U; the "opening" is the straight line p6→p0 across the top, which the fan from p0 covers only if the polygon p0,p1,...,p6,p0 is convex-ish. Our U points: p0(-w,top), p1(-0.95w, top-0.4span), p2(-0.62w, bottom+0.14span), p3(0,bottom), p4(...), p5, p6(w,top). The polygon closing p6→p0 is the deck line. Fan from p0 works if the polygon is star-shaped from p0 — it is (a U shape, roughly convex-ish? The U with flat top is convex? Points go down and around; the region enclosed by U + top line is like a half-disc → convex-ish ✓). Fine.

Deck geometry:
```
function buildDeckGeometry(): THREE.BufferGeometry {
  const pos: number[] = []; const idx: number[] = [];
  const n = HULL_STATIONS.length;
  for (const s of HULL_STATIONS) {
    const y = s.top - 0.06; const w = s.w * 0.9;
    pos.push(s.x, y, -w, s.x, y, w);
  }
  for (let i = 0; i < n - 1; i++) {
    const a = i*2, b = i*2+1, c = (i+1)*2+1, d = (i+1)*2;
    idx.push(a, b, c, a, c, d);
  }
  ...
}
```
Check winding: a=(x_i,y,-w), b=(x_i,y,w), c=(x_{i+1},y,w), d=(x_{i+1},y,-w). Triangle (a,b,c): e1=b-a=(0,0,2w), e2=c-a=(dx,0,2w). cross(e1,e2) = (0*2w - 2w*0, 2w*dx - 0*2w, 0*0-0*dx) = (0, 2w·dx, 0) → +y ✓.

Now assemble the boat.

Also add a small "bow rail"/pulpit? skip.

Let me write the final code in full now. I'll aim for clean organized sections.

For leaf material color variation: 
```
const leafColors = [0x3f7a2c, 0x4f8c33, 0x63993a, 0x356b28];
leaves.setColorAt(i, new THREE.Color(hex));
```
setColorAt requires instanceColor init — three creates it on first call ✓. Then `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;`

Note: with instanceColor set, material color multiplies; set material color to white.

Now, final check on `__leaves` instanced mesh count ≥30 ✓ (7*7=49).

Also `leaves.castShadow = true` — instanced shadows work.

Let me also make sure the leaf InstancedMesh matrices are initialized before the first render (call updateLeaves(0) once after creating).

Time to write it all.

One more consideration on the water vertex shader: `modelMatrix` available ✓, `viewMatrix`, `projectionMatrix` ✓.

Also for shadows: water doesn't need them.

Let me write the fragment shader completely and carefully (GLSL syntax).

```glsl
precision highp float;  // three adds precision; not needed
```
Skip precision (three prepends).

Final water fragment:

```glsl
uniform float uTime;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uFoam;
uniform vec3 uHorizon;
uniform vec3 uZenith;
uniform vec3 uSunColor;
uniform vec3 uSunDir;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vHeight;

float hash21(vec2 p) {
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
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
vec3 skyColor(vec3 dir) {
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 c = mix(uHorizon, uZenith, pow(h, 0.45));
  float cs = max(dot(dir, uSunDir), 0.0);
  c += uSunColor * pow(cs, 5.0) * 0.22;
  c += uSunColor * pow(cs, 250.0) * 2.5;
  return c;
}
void main() {
  vec3 toCam = cameraPosition - vWorld;
  float dist = length(toCam);
  vec3 V = toCam / max(dist, 0.0001);
  vec3 N = normalize(vNormalW);

  float detailFade = 1.0 - smoothstep(20.0, 130.0, dist);
  vec2 q = vWorld.xz;
  vec2 rip = vec2(0.0);
  rip += vec2(0.87, 0.50) * cos(dot(vec2(0.87, 0.50), q) * 1.9 - uTime * 2.3);
  rip += vec2(-0.40, 0.92) * cos(dot(vec2(-0.40, 0.92), q) * 3.2 + uTime * 2.9);
  rip += vec2(0.20, -0.98) * cos(dot(vec2(0.20, -0.98), q) * 5.1 - uTime * 4.1);
  N = normalize(N + vec3(-rip.x, 0.0, -rip.y) * 0.035 * detailFade);

  float ndv = max(dot(N, V), 0.0);
  float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);

  vec3 R = reflect(-V, N);
  R.y = abs(R.y);
  vec3 sky = skyColor(normalize(R));

  float dC = length(vWorld.xz);
  float shallowMix = smoothstep(27.0, 13.0, dC);
  vec3 water = mix(uDeep, uShallow, shallowMix * 0.85);
  water += uShallow * 0.45 * smoothstep(0.1, 0.7, vHeight) * (0.3 + 0.7 * shallowMix);

  vec3 col = mix(water, sky, fres);

  vec3 H = normalize(uSunDir + V);
  float nh = max(dot(N, H), 0.0);
  col += uSunColor * (pow(nh, 500.0) * 5.0 + pow(nh, 40.0) * 0.25);

  float crest = smoothstep(0.36, 0.72, vHeight);
  float ring = smoothstep(23.0, 17.5, dC) * smoothstep(12.0, 16.0, dC);
  float bands = 0.5 + 0.5 * sin(dC * 1.7 - uTime * 1.6);
  float shore = ring * (0.35 + 0.65 * bands);
  float n1 = vnoise(q * 0.5 + vec2(uTime * 0.11, uTime * 0.06));
  float n2 = vnoise(q * 1.7 - vec2(uTime * 0.17, 0.0));
  float foam = clamp(crest * 0.85 + shore, 0.0, 1.0) * (0.35 + 1.0 * n1 * (0.5 + 0.7 * n2));
  foam = clamp(foam, 0.0, 1.0);
  col = mix(col, uFoam, foam * 0.85);

  vec3 vd = normalize(vec3(vWorld.x - cameraPosition.x, 0.0, vWorld.z - cameraPosition.z) + vec3(0.0, 0.0001, 0.0));
  vec3 fogTarget = skyColor(normalize(vec3(vd.x, 0.03, vd.z)));
  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, mix(fogTarget, uFogColor, 0.35), fogF);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Careful: variable named `vd` fine. Also `dist` variable name conflicts? no.

Note `smoothstep(27.0, 13.0, dC)` — GLSL smoothstep with edge0 > edge1 is undefined per spec! ("results are undefined if edge0 >= edge1"). Must avoid. Use `1.0 - smoothstep(13.0, 27.0, dC)`. Similarly `smoothstep(23.0,17.5,dC)` → `1.0 - smoothstep(17.5, 23.0, dC)`. And in JS smoothstep helper handles reversed edges fine (it does: (x-a)/(b-a) with b<a gives inverted ramp; clamp works) — but let me double check JS smoothstep(27,13,dC): t = clamp((dC-27)/(13-27)) = clamp((dC-27)/(-14)) → for dC=13 → 1, dC=27 → 0 ✓ works. Fine in JS. In GLSL, avoid reversed.

Also fragment `smoothstep(0.80, 0.55, ny)` in JS is fine.

Let me fix GLSL reversed smoothsteps:
- shallowMix = 1.0 - smoothstep(13.0, 27.0, dC)
- ring = (1.0 - smoothstep(17.5, 23.0, dC)) * smoothstep(12.0, 16.0, dC)
- detailFade = 1.0 - smoothstep(20.0, 130.0, dist) ✓ (already correct order)
- fogF ✓.

Now write the vertex shader with the loop.

Everything seems fine. Let me now write the final answer file.

Also handle: `const clock = new THREE.Clock();` first getDelta may be large; clamp.

Let me write out the complete code.

```ts
/* ============================ renderer / scene ============================ */
const renderer = new THREE.WebGLRenderer({ antialias: true });
...
```

Also `renderer.domElement.style.display = 'block';` to avoid scrollbars. And set body margin 0? The page has no other HTML; canvas appended. Without margin reset, default body margin 8px causes canvas offset and scrollbars. Set `document.body.style.margin = '0'; document.body.style.overflow = 'hidden';`. Good.

Now write it.

Final code (long). Let me carefully produce it.

Boat materials:
- hullMat: 0xEDEFEA white, roughness 0.4, metalness 0.05
- deckMat: 0xB08048 teak, roughness 0.75
- cabinMat: 0xF2F1EA
- trimMat (roof/boom/mast): mast 0x8a6b45 wood; boom same; roof 0x2E4A55 dark teal.

Add a stripe on hull: a thin box along the side? Could look bad. Skip.

Let me add a small detail: a bow cleat / cabin window strip: a dark thin box on cabin sides: BoxGeometry(0.9, 0.16, 0.9) at cabin center, dark glass color 0x1a2a33, roughness 0.2, metalness 0.6 → looks like windows band. Nice. Place at (-0.45, 0.55, 0) size (0.95, 0.18, 0.9)? The cabin is (1.15, 0.5, 0.86) so a slightly larger box (1.17,0.18,0.88) would z-fight? Make window band (1.0, 0.16, 0.88) — inside cabin in x but flush in z... z-fighting risk on ±z faces if equal. Use z size 0.9 (slightly larger than cabin 0.86) → protrudes 0.02 each side ✓ no z-fight.

Good.

Now the code. Also castShadow for all boat meshes: `boat.traverse(o => { if (o instanceof THREE.Mesh) { o.castShadow = true; o.receiveShadow = true; } })`.

Sails: receiveShadow true is fine; castShadow true (sail shadow on deck ✓).

Let me finalize.

For the island group: `islandGroup.name = 'island'`.

Write final answer.

Double-check TS: `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafCount);` where leafCount computed from palms.length*7 — must be >0 ✓.

`leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` good for perf.

Also `leaves.frustumCulled = false`? Instanced bounding sphere computed from geometry * instances? Three computes instanced bounding sphere via computeBoundingSphere on instanceMatrix — but since we update matrices each frame, the initial bounding sphere might be wrong if computed early. Set frustumCulled = false to be safe.

Same for the trunk meshes (static, fine).

Now writing.

Also expose `(window as any).__waveCount`? Not needed.

Let me produce the code.

Regarding `Sky` import type usage: `const sky = new Sky(); sky.scale.setScalar(4000);` then uniforms:
```
const skyMat = sky.material as THREE.ShaderMaterial;
skyMat.uniforms['turbidity'].value = 4.5;
...
(skyMat.uniforms['sunPosition'].value as THREE.Vector3).copy(sunDir).multiplyScalar(1000);
```
Hmm `uniforms['sunPosition'].value` typed any → copy works but TS: `.value` is `any` so `.copy(...)` ok.

Let's write.

One more: should I add `renderer.toneMappingExposure`? yes 0.6.

Sky with turbidity 4.5, rayleigh 2, mie 0.006, g 0.85, elevation ~21°, at exposure 0.6 — plausible pretty sky.

Alright, writing the final file.

Also note the requirement "Motion must use delta/elapsed time" ✓.

Let me write everything now, then re-read for errors.

Final concern: `WAVE_DEFS.map(...)` for uniform arrays: three uploads `vec2 uDir[NWAVES]` from an array of Vector2 ✓ (uniform array of vectors supported).

NWAVES define: `#define NWAVES ${WAVE_DEFS.length}` — and loop `for (int i = 0; i < NWAVES; i++)`. Dynamic indexing of uniform arrays with loop index is allowed in GLSL ES 1.0 for uniform arrays? In GLSL ES 1.00, indexing uniform arrays with non-constant expressions is allowed only for... Actually GLSL ES 1.00 spec: "uniform arrays can be indexed with constant-index-expressions" for vertex shaders? The restriction: array indexing must be with a constant-index-expression except for uniform arrays in vertex shaders? Let me recall: GLSL ES 1.00 §5.7: "indexing of arrays... uniforms (other than samplers) with constant-index-expressions"? Hmm. In practice, three.js compiles with WebGL2 (GLSL ES 3.00) where dynamic indexing of uniform arrays is fine. Since three r163+ is WebGL2-only, dynamic loops/indexing work. But if the shader is compiled as GLSL ES 1.00 (three still may emit `#version 300 es` always in WebGL2? In WebGL2 context, GLSL ES 1.00 shaders are still supported). Three's WebGLProgram: for WebGL2, if material.glslVersion is not GLSL3, it still uses GLSL ES 1.00? Hmm, actually in WebGL2 three converts? Let me think about known behavior: three.js ShaderMaterial examples with `for (int i=0;i<N;i++) arr[i]` are extremely common (e.g., water shaders) and work on WebGL2. Even in GLSL ES 1.00, uniform array indexing with a loop index (which is a constant-index-expression? loop indices count as constant-index-expressions per the spec's definition: "constant-index-expression" includes loop indices of for-loops with constant bounds!). Yes — GLSL ES 1.00 defines constant-index-expression to include loop indices. So it's fine either way. 

Also our loop bound NWAVES is a literal via #define ✓.

Now write.

Let me draft the whole file text.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

/* ------------------------------------------------------------------ */
/*  Math / noise helpers                                               */
/* ------------------------------------------------------------------ */
... (as above)

/* ------------------------------------------------------------------ */
/*  Renderer, scene, camera                                            */
/* ------------------------------------------------------------------ */
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.62;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const fogColor = new THREE.Color(0xb3cadf);
scene.fog = new THREE.Fog(fogColor, 95, 300);

const camera = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.5, 9000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);
```

Sun:
```
const sunDir = new THREE.Vector3(-0.655, 0.375, 0.655).normalize();
const sun = new THREE.DirectionalLight(0xffeed6, 3.0);
sun.position.copy(sunDir).multiplyScalar(110);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38; ... 
sun.shadow.camera.near = 20; far = 240;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.05;
scene.add(sun);
scene.add(sun.target);
const hemi = new THREE.HemisphereLight(0xbdd9f2, 0x3c5327, 0.5);
scene.add(hemi);
```

Sky:
```
const sky = new Sky();
sky.scale.setScalar(5000);
const skyU = (sky.material as THREE.ShaderMaterial).uniforms;
skyU.turbidity.value = 4.5; ...
```
Careful: `skyU.turbidity` — uniforms typed as `{ [uniform: string]: IUniform }` so property access works? With an index signature, dot access is allowed in TS? Yes, index signature allows dot access? Actually TS allows `obj.prop` if the type has a string index signature? I believe yes for index signatures (property access via dot works when an index signature exists)... Hmm, TS: with `{ [k: string]: number }`, `obj.foo` is allowed? I recall that dot access on index-signature types IS allowed (noImplicitAny doesn't complain). Let me avoid risk and use bracket notation `skyU['turbidity'].value = 4.5;` ✓ definitely fine.

Continue: ocean, island, palms, boat, loop, exposes.

I'll write it all out now in the answer. Let me be thorough and careful with syntax.

For the leaves per palm: 7 leaves. Also add 3 small "dead fronds" drooping? skip.

Palm crown also could have a small cluster of coconuts — add as part of trunk? skip.

Write final.

let me write updateLeaves with gust and also sway the trunk tops? no.

Also I want the palms to sway slightly? Not required; leaves only.

Final code:

I'll now produce it.

Regarding `(window as any).__island = islandGroup;` — also maybe expose the island mesh. Group is fine per spec.

Let me count meshes in boat: hull, deck, cabin, windowBand, roof, mast, boom, mainsail, jib = 9 ✓ ≥3.

Write it.

One more check on the hull: station x from -2 to 2.1 → length 4.1 ✓ "about 4 units long".

Boat y offset 0.06: hull bottom -0.56 → sits 0.5 below waterline; deck at +0.22+0.06=0.28 above water. Looks right.

Now the boat's sail height 3.45 — good relative scale.

Write.

Also: The `boat.rotation.set(boatRoll, boatYaw, boatPitch)` — Euler set signature (x,y,z,order?) ✓.

Final: ensure `waveTime` used by `__ocean.time()` matches uniform ✓.

Writing the answer now.