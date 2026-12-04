Let me write a single TypeScript file with Three.js scene: ocean shader, boat, island, palms, instanced leaves, sky, sun, fog, tone mapping, controls, exports.

Key: ocean heightAt in JS must match shader. Use sum of Gerstner-ish waves with sine vertical displacement. Let's define waves in a shared constant that we duplicate in GLSL and TS.

Wave definition: for i waves: amplitude A, direction (dx,dz), wavelength L -> k = 2π/L, speed s -> phase speed c = s? Let's define vertical displacement:

h(x,z,t) = Σ A_i * sin(k_i * (d_i · (x,z)) - ω_i * t + φ_i)

Where ω_i = k_i * speed... simply define ω_i as constant. Use waveTime = elapsed * 0.5 maybe. Expose time() returning same.

Gerstner horizontal displacement ignored in heightAt — fine, but the shader displaces horizontally too; the picture slightly mismatched but acceptable per spec ("ignore the small horizontal shift").

I'll implement ocean as ShaderMaterial with custom vertex/fragment. Need lighting: compute normals analytically from wave derivatives plus small ripple noise. Fresnel with sky color, specular sun highlight, foam.

Simpler: use ShaderMaterial with uniforms: time, sunDir, sunColor, deepColor, shallowColor, skyColor (top/bottom), cameraPos implicit.

Vertex shader: compute position with waves + normal from analytic derivatives (tangent/binormal via partial derivatives). Also compute foam factor from crest height.

Fragment: fresnel = pow(1 - dot(N, V), 3)... mix deep/shallow color by depth-ish (use height or distance), add sky reflection color mix, specular Blinn-Phong with sun, foam white blended.

Let me write analytic derivative:

For h = A sin(k (d·p) - ω t + φ):
∂h/∂x = A k d.x cos(...)
∂h/∂z = A k d.z cos(...)

Normal = normalize(-∂h/∂x, 1, -∂h/∂z). Actually for surface y = h(x,z), normal = (-hx, 1, -hz) normalized.

Add a finer detail wave for normal only? Could include small ripples in normal calc in vertex shader with high frequency; but heightAt in JS wouldn't match — that's fine as long as it's a normal-only detail, small amplitude. Hmm, spec says "heightAt returns the vertical displacement your shader applies". Keep ripples purely for normal, negligible amplitude. I'd rather keep it simple: use the same waves, mesh resolution 256x256 over 400 units => ~1.56 units per vertex; longest wavelengths should be like 30-60 so visible. Short waves at wavelength ~8 would be undersampled. Use wavelengths: 60, 33, 17, 9 with amplitudes 0.55, 0.4, 0.25, 0.12 → total up to 1.32 crest-to-trough ~2.6. Hmm requirement 0.5 to 2 crest-to-trough. Crest-to-trough = 2*sum(A) = 2*1.32 = 2.64 slightly high. Reduce: A: 0.35,0.28,0.18,0.09 → sum 0.9 → crest-to-trough 1.8. Good.

Actually adding a normal-only ripple with small amplitude in shader normals is nice for detail. I'll add a subtle high-frequency component to normal only using two extra waves with amplitude affecting normal scale factor. Hmm, could cause mismatch of "picture" but tiny. I'll skip extra to be safe? Actually spec says heightAt must match the picture; normal detail doesn't change vertical displacement. I'll add detail waves in normal computation with amplitude scaled but not displacement — visually richer. Keep it, small effect.

Let me just include detail in the normal only via analytic cos terms with amplitude 0.06, wavelength 3.5 — that's more like chop. Fine.

Ocean geometry: PlaneGeometry(400,400, 256, 256) rotated -PI/2. 256x256 = 66k vertices, fine.

Better: use a large plane 800? Spec says at least 400x400 centered origin. Use 600x600 for horizon coverage, segments 256. Fog will blend into horizon. Let's do 600 x 600 to fill view; with camera at (35,12,35) looking at origin with fog distance ~ 250. Actually plane 400 extends to ±200; camera far horizon... With fog density tuned, horizon at 200 is fine. Let's use 700 to be safe with fog. Segments 256 → 2.7 units/vertex, wave wavelength 9 undersampled. Keep shortest wave ~14. Let's do plane 500, segments 256 → ~2 units.

Compute a good fog: FogExp2 with density 0.0075? At distance 250, exp(-(0.0075*250)^2)= exp(-3.5)=0.03 — nearly fully fogged. Good.

Sky: use Sky addon. Sky with sun position matching directional light. Sky shader is huge sphere; fog doesn't apply to it (sky material fog false). Use Sky with turbidity, rayleigh etc. Sun direction from spherical coords.

Sky addon import: 'three/addons/objects/Sky.js'. It exists. Set sky.scale.setScalar(450000). Then sun direction: from elevation and azimuth. Use the standard example code:

const phi = THREE.MathUtils.degToRad(90 - elevation);
const theta = THREE.MathUtils.degToRad(azimuth);
sun.setFromSphericalCoords(1, phi, theta);

Then directional light position = sunDir * 100.

Also to blend ocean fog color with horizon sky... set fog color to a horizon-ish color like 0xa8c4d8 or use sky's horizon. Use scene.fog = new THREE.FogExp2(0x9fc4dd, 0.0055).

Hmm ocean fragment colors need to blend with fog: ShaderMaterial by default doesn't apply fog automatically unless fog: true and you include fog chunks. I'll add fog manually to the shader fragment with a uniform fogColor and fogDensity matching scene.fog. That's cleanest.

Island: procedural. Create a terrain via PlaneGeometry with height function using radial falloff + noise-ish sinusoids. Use vertex colors: sand near water/at low height, grass mid, rock high. Compute in TS when building geometry. MeshStandardMaterial with vertexColors true, flatShading false, roughness.

Island size 40 across: plane size 46, segments 96. Height function:

function islandHeight(x,z): radial r = sqrt(x*x+z*z)/R where R=22.
base = falloff: h = peak * smoothstep-ish (1 - r)^? but need slope into sea: negative near edge.

Let h = (5.5 + 4*noise) * cos(r * PI/2)^2 ... Let's design:
let r = Math.hypot(x,z) / 20; if r>1 return below water.
shape = Math.pow(Math.cos(r * Math.PI/2), 1.6)? at r=0 →1, r=1 →0.
Ridges: add hill offsets using sin(x*0.3)*cos(z*0.35) etc. peak about 9.
Then h = shape * (7 + 2*sin(x*0.25+1.3)*cos(z*0.3)) - 1.5*(1-shape)? Actually we want edge to be below water so shore is where h=0.

Let's do: base = shape * 9 (peak 9 at center) then subtract 1.2 to push edges under water: h = shape*9 - 1.2*(1 - shape)? At r=1 shape=0 → h = -1.2. At r=0 → 9. At shape=0.13 → h≈1.17-1.04 = ~0.13, so shoreline where shape*9 = 1.2(1-shape)... The waterline is where the island crosses y=0; roughly shape ≈ 0.12 → r ≈ ? shape = cos(r π/2)^1.6 = 0.12 → cos = 0.12^(1/1.6)=0.12^0.625 = e^{0.625*ln0.12}= e^{-1.327}=0.265 → r π/2 = 1.303 → r = 0.83 → radius 16.6 from center. So island diameter ~33. Good, within 30-50.

Add noise for detail: h += 0.6*sin(x*0.55+z*0.3)*shape + 0.35*sin(x*1.1-z*0.8)*shape.

Vertex colors: sand color where height < 0.9, grass 0.9-5, rock above 5.5 with blending. Use smooth mixing.

Also add a beach ring: fine.

Island mesh: PlaneGeometry(size, size, seg, seg) rotated -PI/2 then set y per vertex. Easier: create geometry, iterate positions; after rotateX(-PI/2), positions are (x, 0, z). Then set y. Compute normals via computeVertexNormals.

Also add rocks? optional. Keep it.

Island receives shadows: castShadow true too maybe.

Palm trees: 6-7 on island at chosen spots on land. Trunk: curved — use a TubeGeometry along a CatmullRomCurve3, or a series of cylinder segments. Simpler: TubeGeometry with curve bending. Trunk material brown MeshStandardMaterial. Leaves: InstancedMesh of a leaf geometry (e.g., a flattened tapered shape). Create leaf geometry: PlaneGeometry(0.5, 2.6)? Better: a custom shape: use a plane with a slight taper via geometry manipulation or use a cone? Use a "leaf" as a thin elongated triangular shape via BufferGeometry.

Simplest: PlaneGeometry(0.55, 2.4, 1, 4) with vertex positions tapering: scale x by (1 - v) etc. Actually a palm frond: long, drooping. Let's build a custom geometry: a strip along local +Y? Hmm, instanced leaves need per-instance matrix positioning/rotating each leaf around the crown, with curvature baked.

Plan: leaf geometry in local space: length along +X from 0 to L (2.6), width along Z, drooping along -Y as it goes outward. Build a grid: for u in 0..1 (segments 8) along length, x = L*u, y = -droop*u^2 (droop 0.9), halfwidth w = 0.28 * sin(pi*min(u*1.2,1))... width taper. Then two vertices per u at z = ±w. Triangles. Double-sided material.

Instancing: for each palm, crown at top of trunk; place ~6-8 leaves per palm rotating around Y with random tilt. Total leaves: 7 palms * 7 = 49 instances ≥ 30. Sway by updating matrices each frame: rotate each instance around the crown by small angle depending on time and phase. Need to recompute matrix per instance: base transform per leaf = crown position + rotation (yaw around Y, pitch tilt) + leaf's own droop already in geometry. Sway adds a time-varying rotation around the crown's local axis (e.g., rotation about the horizontal axis perpendicular to leaf direction) — approximate by adding a rotation about Y and a small pitch.

I'll precompute per-instance: crownPos (Vector3), yaw, pitch, scale, phase. Then each frame compose matrix: M = translation(crown) * rotY(yaw + swayY) * rotZ(pitch + swayPitch) * scale. Use Matrix4 compose with quaternion from Euler.

Note Euler order: default XYZ. Use quaternion.setFromEuler(new THREE.Euler(pitch, yaw, 0, 'YXZ'))... hmm we want rotY then rotZ applied? For leaf extending along +X, rotZ tilts it up/down, rotY spins around. Order 'YXZ' applies Y first? Euler order 'YXZ' means rotation = Ry * Rx * Rz applied... In Three.js Euler order 'YXZ' gives matrix R = Ry * Rx * Rz. So with yaw=Y and pitch=Z, we get Ry*Rz — yaw first then pitch about local Z. Good: leaf points along +X, pitch rotation about Z tilts up/down, and yaw around Y spins the whole thing. 

Now the boat: Group with hull, deck/cabin, mast, sail. Hull: use a LatheGeometry? Or a scaled sphere/box combos. Let's make hull from a shape extruded? Simplest good-looking: hull from a BoxGeometry with tapered vertices? Or use ExtrudeGeometry of a boat profile? Let's construct hull via LatheGeometry? Not boat-shaped.

Alternative: hull = custom geometry using a parametric approach... too long. Use combination: a box (0.9 x 1 x 3.6) rounded? Hmm.

Let's use THREE.CapsuleGeometry? Hmm.

A decent approach: use a CylinderGeometry with radial segments and taper? Actually a hull can be made from a "half-cylinder-ish" via ExtrudeGeometry with bevel: define a 2D outline of deck plan (pointed bow) and extrude downward with bevel — gives a hull with pointed bow and rounded bottom. Yes:

Shape: points forming hull outline in XZ plane: (-0.7,-1.9) stern left... Let's define shape in 2D (x = width, y = length):
- bow at (0, 2.0) point
- (0.65, 0.9)
- (0.7, -1.0)
- (0.55, -1.9)
- (-0.55, -1.9)
- (-0.7, -1.0)
- (-0.65, 0.9)
Use bezier or straight lines with smooth curves.

Extrude with depth 1.0, bevelEnabled true, bevelSize 0.25, bevelThickness 0.3, bevelSegments 4. Then rotate so extrusion along Y (extrude is along Z), so rotateX(-PI/2), and position so hull bottom rounded.

Actually bevel makes both top and bottom rounded; fine.

Hull color white with a colored stripe? Use MeshStandardMaterial white, roughness 0.35, metalness 0.1. Add a deck: box slightly inset dark wood. Cabin: small box with a roof. Mast: cylinder tapered up 3.4 units. Sail: a triangle-ish plane using ShapeGeometry or BufferGeometry triangles, double-sided, slightly curved? Use PlaneGeometry with a taper via custom vertices. Simple: use a Shape triangle for the main sail and a small jib. Use MeshStandardMaterial side: DoubleSide, color white, roughness 0.9.

Boat is about 4 units long. Good.

Boat floats at (12, 0, 14): distance from origin = sqrt(144+196)=18.4 <25. Drift slowly: x = 12 + 2*sin(t*0.1), z = 14 + 2*cos(t*0.08)? keeps within ~ sqrt(14^2+16^2)=21. Fine.

Boat y = heightAt(x,z,waveTime) + offset (e.g., 0.15). Pitch from sampling forward/back: hF = heightAt(x + forward*2.2 ...). Compute along boat forward vector. Roll similarly. Use the boat's current heading? Keep the boat fixed heading with slow yaw drift maybe. Simpler: keep heading constant, pitch about the boat's forward axis... Let's compute using world axes and then set rotation as Euler with pitch (rotation about X axis relative to boat's forward direction) — need proper approach.

Boat forward direction: define yaw angle θ, forward = (sin θ, 0, cos θ) i.e. local +Z? Let's define boat's forward as local +Z? I'll build hull with length along Z (since extrusion gives length along shape's y which after rotateX(-PI/2) becomes... let's be careful).

Let's construct hull shape in XY plane where shape coordinates: x = width across, y = length fore-aft, with bow at +y. Extrude along Z (depth). Then rotate mesh by -PI/2 about X: (x,y,z) → (x, -z, y)? Rotation about X by -90°: y' = y cos(-90) - z sin(-90) = z... let's compute: Rx(θ): y' = y cosθ - z sinθ, z' = y sinθ + z cosθ. θ = -π/2: cos=0, sin=-1. y' = 0*y - (-1)z = z. z' = (-1)y + 0 = -y. So (x,y,z) → (x, z, -y). Shape's +y (bow) maps to -z. So bow points to -Z. Fine — I'll just define forward as -Z, or rotate by +π/2. Use θ=+π/2: cos=0,sin=1: y' = -z, z' = y. So shape y (bow) → +z, and extrusion depth z → -y (downward). Good: bow at +Z, hull extends downward. 

So after rotateX(π/2), hull occupies y in [-depth, 0] roughly. Set position y so waterline reasonable.

Boat forward = +Z local. Then with group rotation.y = yaw, forward world = (sin yaw, 0, cos yaw).

Pitch: sample heights along forward at ±d: hFront (forward), hBack. pitch angle = atan2(hFront - hBack, 2d)? Rotation about X axis positive tilts +Z downward or upward? For a mesh rotated about X by angle a, local +Z maps toward... Rx(a): z→ (0, -sin a, cos a)? Let's compute: point (0,0,1) → y' = -sin a * 1? y' = y cos a - z sin a = -sin a; z' = y sin a + z cos a = cos a. So +Z goes up when a negative (y'=+sin?) with a negative, -sin(-a)=+sin a → up. So bow up requires negative rotation.x. So rotation.x = -atan2(hFront - hBack, 2d)? If hFront > hBack, bow should be higher → rotation.x negative. Yes: rotation.x = -atan((hFront-hBack)/(2d)).

Roll: rotation about Z axis: point (1,0,0) → Rx? For Rz(a): x' = x cos a - y sin a, y' = x sin a + y cos a. So local +X goes up for positive a. Sample side heights: right side (local +X direction). rotation.z = atan((hRight - hLeft)/(2d))-ish. Hmm sign: if hRight higher, boat should roll so right side up → rotation.z positive. So rotation.z = atan2(hRight - hLeft, 2d)? Wait roll of boat: right side up means positive rotation about Z. Yes rotation.z = atan((hRight-hLeft)/(2d)).

But rotations combine; using Euler order default XYZ applied as R = Rx*Ry*Rz... order matters slightly. Set boat.rotation.order = 'YXZ' so yaw first then pitch then roll. Euler 'YXZ' → R = Ry * Rx * Rz. Good.

Hmm, but heightAt requires the world position; use boat position.

Also "constant offset" e.g. 0.35 so hull sits with waterline.

Boat should cast shadows: set castShadow on all meshes and receiveShadow.

Also ocean receives shadow? ShaderMaterial won't receive shadows easily. Skip; island receives.

Sun light: DirectionalLight with shadow camera covering island and boat: orthographic -60..60, shadowMap 2048.

Also need the shadow camera near/far.

Camera exactly (35,12,35) looking at (0,2,0). OrbitControls target (0,2,0), enabled true; controls.update() each frame. Ensure it doesn't move by itself (no autoRotate).

Careful: camera.position must be exactly (35,12,35) at start; OrbitControls doesn't change it unless damping/auto-rotate. Keep enableDamping false to be safe. Actually controls.update() with no damping won't move camera.

Now the ocean shader. Let me write.

Uniforms:
- uTime (wave time)
- uSunDir (normalized vec3)
- uSunColor
- uDeepColor, uShallowColor, uSkyColor (horizon color?) 
- uCameraPos
- uFogColor, uFogDensity
- uWave params in a const array in GLSL: I'll hardcode 4 waves as macros/consts matching TS.

Wave params (TS):
const WAVES = [
  { dir: [1, 0.35] normalized, amp: 0.36, len: 62, speed: 1.0, phase: 0 },
  ...
]

Define k = 2π/len, ω = speed * k? Gerstner deep-water dispersion ω = sqrt(g k). Let's just choose ω values so motion looks good: ω = k * c where c is phase speed. For len 62, k=0.1013, c=6 → ω=0.61 rad/s → period ~10s. Hmm slow. Ocean waves period ~8s is fine.

Let's define each wave with explicit k and omega:
1. dir (1,0.4) normalized → (0.928, 0.371), amp 0.34, len 55 → k=0.1142, omega=0.55
2. dir (-0.6,1) normalized → (-0.514,0.857), amp 0.26, len 31 → k=0.2027, omega=0.85
3. dir (0.75,-0.9) → (0.640,-0.768), amp 0.16, len 18 → k=0.349, omega=1.15
4. dir (-0.9,-0.45) → (-0.894,-0.447), amp 0.09, len 11 → k=0.571, omega=1.55

Sum amplitudes = 0.85 → crest-to-trough 1.7. Good.

Height function: Σ A sin(k (d·p) - ω t + φ).

Shader vertex: compute displacement and normal analytically, add detail waves for normals.

I'll write GLSL with arrays:

```glsl
const int NW = 4;
vec2 dirs[4]; float amp[4]; float k[4]; float om[4]; float ph[4];
```
GLSL ES 1.0 (three uses GLSL1 for WebGL2 with compatibility?). Three.js shaders use GLSL ES 1.00 by default unless glslVersion set. Constant arrays with `const vec2 dirs[4] = vec2[4](...)` is supported in GLSL ES 3.0 only. In GLSL 1.0, array initializers aren't allowed. Safer: unroll manually with #define or write explicit code.

I'll just unroll: write a function that computes height contributions via separate variables. Simplest: write the wave sum manually with 4 terms in both vertex shader and normal computation.

Let me define in GLSL:

```glsl
float waveHeight(vec2 p, float t){
  float h = 0.0;
  h += 0.34 * sin(dot(vec2(0.928,0.371), p) * 0.1142 - 0.55*t + 0.0);
  ...
}
```
Hmm actually the phase convention: sin(k*dot - omega*t). Fine.

For normals, accumulate derivatives:

```glsl
vec3 waveNormal(vec2 p, float t){
  float dhdx = 0.0, dhdz = 0.0;
  float c;
  c = cos(dot(d1,p)*k1 - om1*t); dhdx += a1*k1*d1.x*c; dhdz += a1*k1*d1.y*c;
  ...
  // detail
  ...
  return normalize(vec3(-dhdx, 1.0, -dhdz));
}
```

Note the derivative magnitude: A*k = 0.34*0.1142=0.039 for wave1 — pretty flat. Hmm, wave steepness: slope amplitude = A*k. For wave 4: 0.09*0.571=0.051. Total max slope ~0.17 → normal tilt ~10°. That's a fairly calm sea but visible. Increase amplitudes: crest-to-trough constraint 0.5-2 units means sum A between 0.25 and 1. Use sum A ~0.9 with steeper slopes by shorter wavelengths: 

- wave1: A 0.30, len 48 (k=0.1309), slope 0.039
- wave2: A 0.26, len 26 (k=0.2417), slope 0.063
- wave3: A 0.18, len 15 (k=0.4189), slope 0.075
- wave4: A 0.12, len 9 (k=0.698), slope 0.084

Sum A=0.86 → crest-to-trough 1.72. Total slope up to 0.26 → 15°, decent. Grid 500/256 ≈ 1.95 per vertex; wavelength 9 has 4.6 verts per wave — undersampled, causes jaggies. Use plane 400 with 256 segments → 1.56/vertex, wavelength 9 → 5.8 verts. Still marginal but okay visually with smooth shading. Maybe reduce wave4 len to 13. Let's use lens 52, 27, 16, 11 and plane 420x420 with 256 segs (1.64/vertex). Wave4 11 → 6.7 samples per wavelength. Acceptable.

Actually for the far field, the plane 420 ends at ±210; horizon at distance ~250 from camera at (35,12,35) looking at origin — the far edge of plane at ~250 units away. Fog density 0.006 → at 250: (1.5)^2=2.25, exp(-2.25)=0.10 → mostly fogged. Good. Hmm but the near edge of the plane behind camera etc. Fine.

Actually with fog exp2 density 0.006, at 100 units: (0.6)^2=0.36, exp(-0.36)=0.70 → 30% fog. Might be too foggy at moderate distances. Use 0.0035: at 250 → (0.875)^2=0.766→ exp=0.465, only half fogged; far edge visible. Hmm. Use 0.005: at 250 → 1.25²=1.56 → 0.21. OK.

Also fog color should be close to the sky horizon color so it blends. Sky at sun elevation ~ 12-20° gives warm horizon. I'll set fog color to a light blue-grey 0xbcd3e2 and sky params tuned to give similar horizon.

Sky addon: turbidity 6, rayleigh 1.6, mieCoefficient 0.005, mieDirectionalG 0.8, sun elevation ~14°, azimuth 130. The Sky output is HDR-ish with high values; with ACES tone mapping and exposure ~0.5 it looks right. Standard example uses renderer.toneMappingExposure = 0.5.

But the ocean shader computes sky reflection color manually — use a uniform sky color like vec3(0.45,0.62,0.85) and horizon color for fresnel.

Let's write the ocean fragment:

```glsl
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vCrest; // normalized crest factor for foam
varying float vHeight;

uniform vec3 uSunDir, uSunColor, uDeepColor, uShallowColor, uSkyColor, uHorizonColor;
uniform vec3 uCameraPos;
uniform vec3 uFogColor; uniform float uFogDensity;

void main(){
  vec3 N = normalize(vNormal);
  vec3 V = normalize(uCameraPos - vWorldPos);
  // backface / double sided
  if(!gl_FrontFacing){ ... } // maybe not needed
  float fres = pow(1.0 - max(dot(N,V),0.0), 4.0);
  fres = mix(0.03, 1.0, fres);
  // shallow/deep
  float depthMix = smoothstep(-1.0, 1.2, vHeight); // higher = lighter? 
  vec3 baseCol = mix(uDeepColor, uShallowColor, depthMix*0.6);
  vec3 R = reflect(-V, N);
  float skyMix = clamp(R.y*0.5+0.5,0,1) ... 
  vec3 skyRefl = mix(uHorizonColor, uSkyColor, clamp(R.y,0.0,1.0));
  vec3 color = mix(baseCol, skyRefl, fres);
  // sun specular
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N,H),0.0), 220.0) * 2.5;
  color += uSunColor * spec;
  // scattered sun light on water
  float sunWrap = pow(max(dot(N, uSunDir)*0.5+0.5, 0.0), 3.0);
  // foam
  float foam = smoothstep(0.75, 1.0, vCrest) * 0.6; ...
  color = mix(color, vec3(0.9,0.95,0.98)*0.9, foam);
  // fog
  float d = length(uCameraPos - vWorldPos);
  float fogF = 1.0 - exp(-uFogDensity*uFogDensity*d*d);
  color = mix(color, uFogColor, fogF);
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Include tonemapping & colorspace chunks requires the material to be constructed with proper defines? In ShaderMaterial, `#include <tonemapping_fragment>` works if the renderer injects tone mapping defines... Actually the chunks use `toneMapping` function defined in `tonemapping_pars_fragment`, which is included only when material.toneMapped... Hmm. For ShaderMaterial, three prepends a bunch of defines/prefix but the tonemapping functions come from `<tonemapping_pars_fragment>` include which we must add ourselves in the fragment shader. Also the renderer defines TONE_MAPPING etc. based on material.toneMapped? The WebGLProgram adds `#define TONE_MAPPING` and the function based on renderer.toneMapping when material.toneMapped is true. Yes: in WebGLProgram, prefixFragment includes getToneMappingFunction when parameters.toneMapping !== NoToneMapping, which comes from material.toneMapped && renderer.toneMapping. So ShaderMaterial with toneMapped=true (default) gets tone mapping functions defined, plus colorspace helpers (getTexelEncodingFunction / colorspace_fragment chunk uses linearToOutputTexel). And `#include <tonemapping_fragment>` just does `gl_FragColor.rgb = toneMapping(gl_FragColor.rgb)`. That should work. And `<colorspace_fragment>` uses `linearToOutputTexel`. This is available in prefix for all shaders in recent three versions? In r15x+, prefixFragment includes `getTexelEncodingFunction( 'linearToOutputTexel', parameters.outputColorSpace )`. Yes for ShaderMaterial too (it's in the common prefix). I believe it works. To be safer, I can just do manual ACES-like tonemapping in the shader... but then double tonemapping. Simplest safe approach: set ShaderMaterial's `toneMapped: true` and include the chunks. Many examples do exactly this. I'll do it.

Hmm, risk: if `linearToOutputTexel` isn't defined, compile error. It is defined in prefixFragment for all materials since r152 (the chunk colorspace_fragment is used in all built-in shaders and the function generated in WebGLProgram for every material). Let me double check: In WebGLProgram.js, prefixFragment contains:

```
parameters.toneMapping !== NoToneMapping ? getToneMappingFunction(...) : '',
getTexelEncodingFunction( 'linearToOutputTexel', parameters.outputColorSpace ),
```
And these are in the fragment prefix for non-raw shaders. Yes, in recent versions (r155+). Fine.

But also note: `#include <tonemapping_fragment>` requires `gl_FragColor` — ok.

Foam: compute crest factor: foam where height is near max and steep. Use vHeight relative to sum of amplitudes: foamFactor = smoothstep(0.55, 0.85, vHeight / totalAmp)? Height normalized. Let's pass vCrest = height / sumAmp (range -1..1). Foam = smoothstep(0.4, 0.85, vCrest) * 0.5, plus shoreline foam is hard without knowing island; skip shoreline but maybe do it based on distance to origin? Actually foam near shore would need island geometry distance. Could approximate: island radius ~17; foam where length(xz) < 20 and height near 0... eh. Add a simple ring: foam near the island's shoreline where radial distance r in [14,20]. Rough but nice: compute in shader `float shoreFoam = smoothstep(20.0, 15.0, length(vWorldPos.xz)) * something`. Hmm, but island isn't circular exactly (it is roughly circular-ish given the radial shape). I'll add mild shoreline foam with noise-free band: intensity = smoothstep(0.9,0.0, abs(r-17)) ... plus time modulation. Might look odd. I'll include a subtle version.

Actually let's keep foam only at crests to avoid weirdness, plus a subtle shore band. I'll include a mild shore foam using a band around r≈16 with sine modulation.

Hmm, island shoreline radius varies with the noise. Keep it simple: skip shore foam, or use it very subtly. I'll include a slight one.

Let's now write heightAt in TS matching shader exactly.

```ts
type Wave = { dx:number; dz:number; amp:number; k:number; om:number; ph:number };
const WAVES: Wave[] = [...];

function waveHeightAt(x:number, z:number, t:number): number {
  let h = 0;
  for (const w of WAVES) h += w.amp * Math.sin((w.dx*x + w.dz*z) * w.k - w.om * t + w.ph);
  return h;
}
```

Note the dot with normalized direction then multiplied by k. In shader: `dot(vec2(0.928,0.371), p) * 0.1309`. Same.

Wave time: I'll use a waveTime accumulator = elapsed * 0.6? No — "time() returns the wave time in seconds that the shader uses right now". I'll just use elapsed seconds directly, and choose omegas accordingly (periods ~5-12s). Let's set omegas: 
wave1 len 52 → k=0.1208, om 0.42 (period 15s) too slow maybe. Let's have om: 0.55, 0.75, 1.0, 1.35 for a nice mix.

The shader uniform uTime = waveTime = elapsed seconds. Since I set animationLoop with clock, that's fine. But note the boat uses heightAt(x,z,time()).

Also `__ocean.time()` returns waveTime.

Now vertex shader for ocean: PlaneGeometry(420,420,256,256) rotated -PI/2 via geometry.rotateX(-Math.PI/2) so positions (x,0,z). In the vertex shader we modify `transformed` position y? For ShaderMaterial we write our own vertex shader from scratch, using `position` attribute, modelMatrix, etc. Actually simpler to write a custom vertex shader:

```glsl
uniform float uTime;
varying vec3 vWorldPos; varying vec3 vNormal; varying float vCrest;

void main(){
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vec2 p = wp.xz;
  float h = waveHeight(p, uTime);
  wp.y += h;
  vWorldPos = wp.xyz;
  vNormal = waveNormal(p, uTime);   // world space since plane not rotated (model matrix identity-ish)
  vCrest = h / TOTAL_AMP;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```

Since the ocean mesh is at origin with no rotation (geometry rotated), modelMatrix is identity. Good, normal in world space.

Wait: with `viewMatrix` and `projectionMatrix` available in ShaderMaterial - yes, they're built-in uniforms.

Detail: the wave normal must also account for the detail waves. Add two small high-frequency waves to normal only.

Also, add "chop" directional. Fine.

Fragment: also compute view dir using cameraPosition built-in uniform (available in ShaderMaterial as `cameraPosition`). Yes! `cameraPosition` is a built-in uniform in three shaders. Use it directly, saves a uniform.

Specular sun: uSunDir.

Also add a subtle sparkle by adding high-frequency normal perturbation? Keep.

Also we need ocean to have the horizon blend: fog handles.

Now let's ensure fragment uses `gl_FrontFacing`? Not needed since plane faces up and camera above.

Add `side: THREE.FrontSide`.

Now the island geometry colors. Use BufferGeometry with color attribute.

Height function in TS:

```ts
function islandHeight(x:number, z:number): number {
  const r = Math.hypot(x, z) / 20.0;
  if (r >= 1.0) return -1.5;  // below water -- but we need smoothness
  const shape = Math.pow(Math.cos(Math.min(r,1) * Math.PI * 0.5), 1.6);
  let h = shape * 9.5 - 1.4 * (1 - shape);
  h += shape * (0.75 * Math.sin(x*0.45 + 1.1) * Math.cos(z*0.38 - 0.6));
  h += shape * 0.45 * Math.sin(x*0.95 - z*0.85 + 2.0);
  return h;
}
```
At r=0: shape=1 → h = 9.5 + noise up to ±1.2 → peak ~10. Good (5-15).
At r near 1: shape→0 → h → -1.4. Good.

But wait, plane size 44x44, so corners at r = 22*sqrt2/20 = 1.55 > 1 — those get -1.5 flat. Underwater, hidden by ocean. Good. But if r>=1 returns -1.5 constant that's fine (underwater).

Actually the shape has a discontinuity in derivative at r=1 but underwater so invisible.

Sand color: where h between -1 and 1.2 → sand (0.85,0.78,0.55). Grass where h>1.2 → (0.25, 0.5, 0.18) mixed with rock (0.5,0.48,0.45) for h>6. Blend with smoothstep.

Also darken based on slope? skip.

Compute colors per vertex with THREE.Color lerp.

Island mesh: castShadow false? receives shadows true, castShadow true (so trees shadows... no, trees cast). Set castShadow true so the island casts onto itself/water? Water doesn't receive. Set castShadow true anyway.

Palm placement: choose positions where islandHeight > 1.5 and r < 0.8. Generate deterministically: predefined list of positions, or loop with a seeded pseudo-random and rejection. I'll do a small deterministic loop:

```ts
const palms: {x,z,h}[] = [];
const candidates = [[6,4],[-7,5],[3,-8],[-5,-6],[9,-2],[-9,1],[1,9],[-2,-9]];
```
Check heights; keep those with h>1.2. Trunk base at (x, h-0.2, z).

Trunk: curved. Build with TubeGeometry from CatmullRomCurve3 points: from base going up with a lateral lean:

```ts
const lean = new THREE.Vector3(Math.cos(a)*0.35, 0, Math.sin(a)*0.35) // direction of lean
points: p0 = base, p1 = base + up*1.2 + lean*0.15, p2 = base + up*2.4 + lean*0.5, p3 = base + up*3.4 + lean*1.1
```
Height ~3.4 units. Radius taper: TubeGeometry has constant radius. Could use a custom cylinder chain. Constant radius tube radius 0.13 is fine, but tapering looks better. Alternative: build the trunk as a lathe or a custom geometry along the curve. Simpler: use a TubeGeometry with radius 0.14, and add a slight scale? Acceptable. Or build trunk from 3 CylinderGeometry segments positioned along the curve. I'll do a custom tube: generate my own tapered tube geometry from the curve — that's more code. Use TubeGeometry with radialSegments 8, tubularSegments 12, radius 0.13. Fine.

Crown center = curve.getPoint(1) plus a bit.

Leaves: leaf geometry as described; instanced mesh count = palms*8.

Also add coconuts? skip.

Now let's think about the leaf geometry construction:

```ts
function makeLeafGeometry(len: number, droop: number): THREE.BufferGeometry {
  const segs = 10;
  const positions: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    const x = u * len;
    const y = -droop * u * u;
    const w = 0.30 * Math.sin(Math.PI * Math.min(u * 1.15, 1)) * (1 - 0.35*u) + 0.02;
    // two verts
    positions.push(x, y, -w, x, y, w);
  }
  for (let i = 0; i < segs; i++) {
    const a = i*2, b = i*2+1, c = i*2+2, d = i*2+3;
    indices.push(a, c, b, b, c, d);
  }
  ...
}
```
Hmm the leaf should be a bit rounded. Good enough, and material side DoubleSide.

Also add a center ridge? Not needed.

Winding: with -w at z and +w at z, for a plane in the XZ-ish... the leaf lies along X, width along Z. Double sided so winding doesn't matter much but normals matter for lighting. computeVertexNormals. With DoubleSide and flat normals, ok.

Actually the leaf lies mostly horizontal along X. In local space the leaf surface normal is ±Y. Good.

Sway: per frame, for each instance i: 
- swayY = 0.08*Math.sin(t*1.5 + phase)
- swayPitch (about Z) = 0.1*Math.sin(t*2.1 + phase*1.7)

Compute matrix: 
```ts
const q = new THREE.Quaternion();
const e = new THREE.Euler(pitch + swayPitch, yaw + swayY, 0, 'YXZ');
```
Wait Euler order 'YXZ' means R = Ry(y) * Rx(x) * Rz(z) — with x=0 gives Ry*Rz. Good.

Hmm, but the leaf pitch: base orientation so leaves fan out from crown pointing slightly upward then droop via geometry. pitch from -0.2 to +0.6 maybe. Actually positive Z rotation tilts +X upward (since x'=cos a *x, y' = sin a * x → positive a tilts up). Good.

Then matrix.compose(crownPos, q, scale). Set instanceMatrix.

Also there's the leaf base at x=0 which is at the crown. Good — the leaf geometry starts at origin.

Count: 8 palms * 8 leaves = 64 instances. Good.

Performance: updating 64 matrices per frame is nothing.

Now the boat.

Hull: shape extrude.

```ts
const hullShape = new THREE.Shape();
hullShape.moveTo(0, 2.1); // bow
hullShape.bezierCurveTo(0.55, 1.6, 0.75, 0.4, 0.7, -1.2);
hullShape.lineTo(0.6, -1.9);
hullShape.lineTo(-0.6, -1.9);
hullShape.lineTo(-0.7, -1.2);
hullShape.bezierCurveTo(-0.75, 0.4, -0.55, 1.6, 0, 2.1);
```
Hmm the y range -1.9..2.1 → length 4. Good, width 1.5.

Extrude settings: depth 1.1, bevelEnabled true, bevelThickness 0.28, bevelSize 0.22, bevelSegments 3, curveSegments 12.

Then geometry.center()? Let's not center; rotateX(π/2) maps shape y→ world z (bow at +z 2.1, stern at -1.9) and extrude depth (0..1.1) → y from 0 to -1.1 plus bevel. So hull top (deck plane) is at y≈0.28 (bevelThickness extends beyond) and bottom around -1.38. Then position hull group y offset so the waterline ~ -0.35 of hull. We'll set the boat group y = waterHeight + 0.30 maybe, and hull positioned so it sits right.

Let's compute: after rotateX(π/2), bevel extends the extrusion in ±? ExtrudeGeometry with bevel: the shape is extruded from z=0 to z=depth, and bevel adds thickness on both ends... Actually bevelThickness extends outward at both ends: geometry spans z from -bevelThickness to depth+bevelThickness. After mapping z→ -y: y from -(depth+bt) to +bt. So y ∈ [-1.38, +0.28]. The deck top is at y=+0.28. Bottom at -1.38.

Waterline: put boat group origin at water level + offset. If we want the hull to be ~0.45 submerged at the bottom... The hull's widest part at deck. Set the boat group position.y = waterHeight + 0.05, so hull bottom at -1.33 below water — quite deep. Hmm the hull is 1.5 units tall (with bevel) and boat is 4 long. Realistic. But then the visible above-water part is only 0.33 — too submerged. Let's raise: offset 1.0 → water at y=-1.0 relative to group; hull bottom at -1.38 is 0.38 below water. Deck at 0.28 above water. Good. Hmm but "y = heightAt + constant offset" — offset 1.0. But the wave height can be ±0.86, and boat pitch. Fine, offset 0.9.

Hmm, actually with offset 0.9, waterline is at hull local y = -0.9, and hull bottom at -1.38 → 0.48 submerged, deck 0.28 above water. Looks good.

Deck: a box at y=0.25 covering the hull interior: BoxGeometry(1.1, 0.08, 3.0) at z=-0.1, color wood dark.

Cabin: BoxGeometry(0.9,0.55,1.1) at y≈0.55, z=-0.55, white with a roof box slightly bigger. Add small windows? skip.

Mast: CylinderGeometry(0.05, 0.07, 3.6) at y = 0.25+1.8 = 2.05, z = 0.35. Mast from deck up.

Sail: main sail as a tapered triangle between mast and boom. Use BufferGeometry with 4 vertices? Make a shape:

```ts
const sailShape = new THREE.Shape();
sailShape.moveTo(0, 0);      // tack at deck level near mast
sailShape.lineTo(0, 3.0);    // head
sailShape.lineTo(-1.5, 0.2); // clew
sailShape.lineTo(0, 0);
```
Then map to the boat's X-Y plane (sail in the plane spanned by z and y? Since mast at z=0.35, sail extends backward in -z). Let's build the sail geometry directly in the XY plane and rotate it so it lies in the YZ plane (rotate about Y by π/2). Then sail spans z and y.

I'll build a custom BufferGeometry directly with vertices in boat local coords:
- tack (0, 0.3, 0.42) near mast base
- head (0, 3.3, 0.35) mast top
- clew (0, 0.5, -1.5) aft
Triangle with slight curve? Add midpoint bulge in x: x = 0.15 at middle. Let's create a small grid: 3x3 lattice. Simpler: use a triangle subdivided, then push x outward.

Let's do a parametric sail surface: u along luff (0→1 up the mast), v along chord from luff to leech (0→1 backward). For each (u,v): point = lerp along luff line and to the clew.

Define:
luffBottom = (0, 0.3, 0.42), luffTop = (0, 3.3, 0.35), clewPoint = (0, 0.45, -1.5).
P(u,v) = luff(u)*(1-v) + clewPoint*v, plus bulge in x: 0.25*sin(π*v)*sin(π*u*0.6)? Let's use bulge = 0.22 * Math.sin(Math.PI*v) * (0.4+0.6*u)? Something that looks like a belly. Since the boat heading is +Z, sail bulges sideways in X.

Grid 6x6 quads → fine. Material white DoubleSide.

Also a jib (front sail): triangle from bow to mast: vertices (0,0.5,1.9), (0,3.0,0.4), (0,0.5,0.4). Keep flat.

Since the sail is a plane at x=0 with the bulge in x, and doubled sided, ok.

Let's build sail geometry programmatically with a helper.

Actually simpler: use THREE.PlaneGeometry(1,1,6,6) and transform vertices? Eh. I'll write a small function building the main sail grid manually with indices. Fine, ~20 lines.

Let me simplify: use a THREE.BufferGeometry with positions from the parametric surface and compute normals.

Cabin roof maybe.

Also add a small flag at the mast top? Skip.

Boat group children: hull, deck, cabin, mast, sail, jib. ≥3 meshes. Good.

Now the boat's rotation and position update:

```ts
const boatTime = ocean.time();
const bx = 12 + 2.0*Math.sin(t*0.11);
const bz = 14 + 2.0*Math.cos(t*0.09);
const yaw = 0.35 + 0.15*Math.sin(t*0.07);
```
Hmm we want the boat heading to be stable-ish. Let yaw be fixed at 0.6 rad. But with pitch computed from world sampling along forward direction: forward = (sin yaw, 0, cos yaw). Sample hFront = heightAt(bx + f.x*d, bz + f.z*d, t) where d = 2.0. right = (cos yaw, 0, -sin yaw)? For yaw rotation about Y: local +Z → (sin yaw, 0, cos yaw), local +X → (cos yaw, 0, -sin yaw). Yes.

Then rotation.y = yaw; rotation.x = -atan2(hFront - hBack, 2d); rotation.z = atan2(hRight - hLeft, 2d).

Wait careful: with Euler order 'YXZ', rotation.x is applied in the boat's local frame after yaw, so pitch about the boat's local X axis — which is the "right" axis. Pitch should rotate around the local right axis (X). Since local +Z is forward and local +X is right, rotation about X tilts bow up/down. Good. And rotation.z about local Z (forward axis) is roll. Good.

Height: y = heightAt(bx,bz,t) + 0.9. But better: average of the four samples? Use center height.

Let's also damp: no, direct is fine (spec says every frame follows).

Now sun & sky.

```ts
const sun = new THREE.DirectionalLight(0xfff2e0, 3.0);
```
With ACES tone mapping and exposure 0.5, intensity 3 is fine. Actually sky addon output is bright; the standard example uses directional light intensity ~3 with exposure 0.5.

Hemisphere light: HemisphereLight(0x9fd0ff, 0x4a5a3a, 0.6).

Set sun position = sunDir * 120. Shadow camera ortho -70..70 (covers island ±20 and boat at ~20). Use left/right/top/bottom = ±45, near 1, far 300, position = sunDir*100 with target at origin. Shadow map 2048. bias -0.0005, normalBias 0.05.

Actually shadow camera positioned at sun position looking at origin, ortho ±45 → covers 90 units around origin. Good.

Now the Sky addon. Import:

```ts
import { Sky } from 'three/addons/objects/Sky.js';
```
TypeScript types for three/addons — the @types/three package includes types for addons? In modern three (r150+) with @types/three, addons are typed under 'three/addons/...' via the types package. The Sky class has properties turbidity, rayleigh, mieCoefficient, mieDirectionalG, and material uniforms. TS strict compile: `sky.material.uniforms['sunPosition'].value.copy(sunDir)` — the material is typed as ShaderMaterial, and uniforms is `{ [uniform: string]: IUniform }`, so `uniforms['sunPosition']!.value.copy(...)` — with `noUncheckedIndexedAccess` off (default), it's fine. But strict mode doesn't enable noUncheckedIndexedAccess. Good. Use `sky.material.uniforms.sunPosition.value.copy(sunDir)` — TS allows property access on index signature. Yes, `uniforms.sunPosition` is allowed since IUniform index signature. Hmm, `uniforms: { [uniform: string]: IUniform }` — accessing `.sunPosition` via dot notation works with index signatures. Good.

Alternatively avoid types issues by using non-null assertions. I'll write carefully.

Do I need `sky.scale.setScalar(...)`? The Sky geometry is a big box; scale 450000 in the example, but that's beyond camera far. Actually in the example, camera far is big. Since we set camera far to maybe 2000, and sky scaled 10000 might be clipped. Sky mesh is a BoxGeometry(1,1,1) scaled 450000 — the box surfaces are at ±225000 which is way beyond far plane, so it's clipped and nothing renders? In the official example camera far = 2000000. Hmm.

For our scene, camera far ~ 1500. Set sky.scale.setScalar(1000) — box from -500 to 500 units, all within far plane (1500). But the camera at (35,12,35) is inside the box; the material has side: BackSide and depthWrite false, so it renders as a background. With scale 1000, the box corners at distance up to ~870 from center, fine with far 2000.

But fog: sky material doesn't have fog (Sky's ShaderMaterial fog=false by default). Good.

Set camera far = 3000 to be safe, near 0.5.

Hmm, with far 3000 and near 0.5, depth precision is poor, but fine for this scene.

Actually the ocean plane is 420 units, extending to ±210 → distance up to ~300 from camera. Fog covers. With sky behind, ocean edge visible as a line? Fog density 0.005 at 300 → (1.5)² = 2.25 → exp(-2.25)=0.105, so 89% fog. The edge might faintly show. Let's make the ocean plane 800x800 with 256 segments (3.1 units/vertex) — waves undersampled. Hmm.

Alternative: keep the plane at 420 with fog density 0.008 → at 300: 2.4²=5.76 → exp = 0.003 → fully fogged. At 100: 0.8² = 0.64 → exp = 0.53 — half fogged at 100 units. That's pretty foggy but ocean haze looks fine (like a misty tropical horizon). Maybe 0.006: at 300 → 1.8²=3.24 → 0.039 (96% fog). At 100 → 0.36 → 0.70. Ok let's use 0.0065.

Actually since the camera is at (35,12,35) looking toward origin, the far side of the plane is ~250 away. Fog 0.0065 → 1.63²=2.64 → 0.07 → 93% fogged. Good enough, the edge will be nearly invisible. And I'll set the fog color equal to the sky horizon color roughly.

Also the ocean color near the far edge equals fog color, matching sky horizon. Good.

Let's choose fog color 0xa9c6dd... The Sky addon with turbidity 6 and elevation 12° yields a horizon that's whitish blue. I'll pick 0xb7cfe0.

Let me also add renderer.toneMappingExposure = 0.55.

Now, the ocean shader colors under ACES tonemapping will darken; use bright-ish base colors:
uDeepColor = new THREE.Color(0x03304a) → in shader as vec3 (linear? Colors from THREE.Color are in sRGB by default; when passed as uniform vec3, three doesn't convert. To have proper linear values, use color.convertSRGBToLinear() or use `new THREE.Color().setHex(0x..., THREE.SRGBColorSpace)` which converts. Simply call .convertSRGBToLinear() on the colors before passing.

I'll do: 
```ts
const deep = new THREE.Color(0x06364e).convertSRGBToLinear();
```

Now write the shader. Let me carefully write GLSL.

Wave constants — I'll define them in GLSL with #define lines to match TS:

WAVES:
1. dir (0.9285, 0.3714) [normalized (1,0.4)/|..|], amp 0.30, k 0.1208 (len 52), om 0.55, ph 0.0
2. dir (-0.5145, 0.8575) [(-0.6,1)], amp 0.26, k 0.2327 (len 27), om 0.78, ph 1.7
3. dir (0.6402, -0.7682) [(0.75,-0.9)], amp 0.18, k 0.3927 (len 16), om 1.05, ph 4.1
4. dir (-0.8944, -0.4472) [(-0.9,-0.45)], amp 0.12, k 0.5712 (len 11), om 1.32, ph 2.6

sum amp = 0.86.

Slopes: 0.0362, 0.0605, 0.0707, 0.0685 → total 0.236.

Now write GLSL functions with explicit terms:

```glsl
float waveH(vec2 p, float t) {
  float h = 0.0;
  h += 0.30 * sin(dot(vec2(0.9285, 0.3714), p) * 0.1208 - 0.55 * t + 0.0);
  h += 0.26 * sin(dot(vec2(-0.5145, 0.8575), p) * 0.2327 - 0.78 * t + 1.7);
  h += 0.18 * sin(dot(vec2(0.6402, -0.7682), p) * 0.3927 - 1.05 * t + 4.1);
  h += 0.12 * sin(dot(vec2(-0.8944, -0.4472), p) * 0.5712 - 1.32 * t + 2.6);
  return h;
}
```

And normal:

```glsl
vec3 waveN(vec2 p, float t) {
  float dhx = 0.0, dhz = 0.0;
  float c;
  c = cos(dot(vec2(0.9285,0.3714), p) * 0.1208 - 0.55*t + 0.0);
  dhx += 0.30*0.1208*0.9285*c; dhz += 0.30*0.1208*0.3714*c;
  ... etc
  // detail ripples (normal only)
  c = cos(dot(vec2(0.2, 0.98), p) * 2.1 - 2.4*t); dhx += 0.035*2.1*0.2*c; dhz += 0.035*2.1*0.98*c;
  c = cos(dot(vec2(-0.85, 0.53), p) * 3.3 - 3.1*t); ...
  return normalize(vec3(-dhx, 1.0, -dhz));
}
```
Careful: detail waves with 2.1/3.3 k → wavelength 3 and 1.9 — way undersampled by the grid, causing per-vertex aliasing artifacts (normal varies wildly between vertices). That would create noise. Skip detail waves, or use much lower frequency: k 1.0 (len 6.3) with amplitude 0.02 → slope 0.02. Slight extra. Honestly, skip; the 4 waves give a nice look. Instead, I can add higher-frequency waves with small amplitude but they must be sampled adequately... skip.

Now let's write the vertex shader:

```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vCrest;

void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  float h = waveH(wp.xz, uTime);
  wp.y += h;
  vWorldPos = wp.xyz;
  vNormal = waveN(wp.xz, uTime);
  vCrest = h / 0.86;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```

Note wp.xz uses displaced? "heightAt returns vertical displacement at undisplaced position (x,z)". Since we ignore horizontal shift, wp.xz == position.xz (model matrix identity). Fine.

Fragment:

```glsl
uniform vec3 uSunDir, uSunColor, uDeep, uShallow, uSkyCol, uHorizCol, uFogColor;
uniform float uFogDensity;
varying ...
void main() {
  vec3 N = normalize(vNormal);
  vec3 toCam = cameraPosition - vWorldPos;
  float dist = length(toCam);
  vec3 V = toCam / dist;
  float ndv = max(dot(N, V), 0.0);
  float fres = pow(1.0 - ndv, 4.0);
  fres = clamp(0.02 + 0.98*fres, 0.0, 1.0);
  vec3 base = mix(uDeep, uShallow, smoothstep(-0.8, 1.0, vCrest)); // crest lighter
  vec3 R = reflect(-V, N);
  vec3 sky = mix(uHorizCol, uSkyCol, smoothstep(-0.05, 0.55, R.y));
  vec3 col = mix(base, sky, fres);
  // sun specular
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N, H), 0.0), 180.0);
  col += uSunColor * spec * 3.0;
  // sky scattering / ambient
  col += base * 0.15;
  // foam at crests
  float foam = smoothstep(0.55, 0.95, vCrest);
  foam *= 0.65;
  col = mix(col, vec3(0.92,0.96,0.98), foam);
  // fog
  float f = 1.0 - exp(-uFogDensity * uFogDensity * dist * dist);
  col = mix(col, uFogColor, clamp(f, 0.0, 1.0));
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Careful with vCrest: h ranges ±0.86 → vCrest ±1. Foam threshold 0.55..0.95 means only near max. Good.

Wait: fres uses pow(1-ndv, 4) — with ndv near 0 at grazing angles, fres → 1. Good.

Specular with power 180 → sharp sun glint. Might be too small with 256x256 grid normals; but it will produce some glints. Add a second broader specular: pow(...,24)*0.25 for a general sheen. Fine.

Also multiply base by sky ambient.

Now the "deep/shallow color" mix based on crest height; better: shallow color near crests? Actually deep water is dark, and where the wave is high the light scatters more? Typically use fresnel + depth. I'll mix by vCrest which gives a nice variation.

OK.

Now shadows: the ocean is a ShaderMaterial without shadow support; that's fine — but the ocean should receive shadow to look good? Spec only requires island receives. Fine.

Now write everything with TypeScript strict. Need to be careful with types: e.g., `renderer.setAnimationLoop((time: number) => {...})` — three types: `setAnimationLoop(callback: XRFrameRequestCallback | null)`. XRFrameRequestCallback signature is `(time: number, frame: XRFrame) => void`. So a callback with one param is fine.

I'll use `const clock = new THREE.Clock();` and `clock.getDelta()`/`getElapsedTime()`.

Note: setAnimationLoop's time param is ms; but Clock is fine.

Now careful with `window as any` assignments.

Let me write the code.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

// ---- Wave definition (shared with the shader) ----
interface Wave { dx: number; dz: number; amp: number; k: number; om: number; ph: number; }

const WAVES: Wave[] = [
  { dx: 0.9285, dz: 0.3714, amp: 0.30, k: 0.1208, om: 0.55, ph: 0.0 },
  ...
];
const WAVE_AMP_SUM = 0.86;

function waveHeightAt(x: number, z: number, t: number): number { ... }
```

Renderer:
```ts
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.55;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```

Note: `renderer.setPixelRatio` before setSize.

Scene: 
```ts
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xb8ccdd, 0.0065);
```

Camera:
```ts
const camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.5, 4000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);
```
Wait spec says camera at exactly (35,12,35) looking at (0,2,0). With OrbitControls, controls.target = (0,2,0), and controls.update() will re-orient the camera. Since camera.lookAt already points there, fine.

Sky sun direction:
```ts
const elevation = THREE.MathUtils.degToRad(14);
const azimuth = THREE.MathUtils.degToRad(135);
const sunDir = new THREE.Vector3().setFromSphericalCoords(1, Math.PI/2 - elevation, azimuth);
```
setFromSphericalCoords(radius, phi, theta): phi is polar angle from +Y, theta is azimuth. So phi = π/2 - elevation gives elevation above horizon. Yes.

sunDir points from origin toward the sun. DirectionalLight position = sunDir * 150.

Sky:
```ts
const sky = new Sky();
sky.scale.setScalar(4500);
scene.add(sky);
const u = sky.material.uniforms;
u.turbidity.value = 6;
u.rayleigh.value = 1.6;
u.mieCoefficient.value = 0.005;
u.mieDirectionalG.value = 0.8;
u.sunPosition.value.copy(sunDir);
```
With scale 4500, the box half-size is 2250, camera far 4000 — corners at 3900 within far. OK, but the sky box faces are at distance ~2250 (face centers) up to 3900 (corners). Camera far 4000 covers it. Let's set camera far = 6000 and sky scale 3000 to be safer. Camera far 6000 with near 0.5 might cause z-fighting on the island... The scene depth range across the island is small (~50 units) relative to 6000 near/far — logarithmic? Depth precision with 24-bit depth buffer: near 0.5, far 6000 → ratio 12000, still ok-ish for a 50-unit scene? Precision at distance d ≈ d²/(near*2^24)... at d=50: 2500/(0.5*16.7e6)=0.0003 units. Fine.

Set camera near 0.5, far 6000, sky scale 3000 (half 1500, corners 2598 < 6000). Good.

Hmm, camera.lookAt then OrbitControls... fine.

Sky material has depthWrite false; the sky renders first? It's a transparent? No, it's opaque with depthWrite false and side BackSide. It's drawn in the opaque list sorted by z... it'll be drawn maybe after the ocean; depthTest true means it will be occluded where the ocean is. Since ocean is drawn... order among opaque objects is front-to-back by distance; the sky's bounding sphere center is origin and radius huge → probably drawn first (sorted by distance from camera to object center? For opaque, three sorts by material/program then by z). Hmm, with Mesh.renderOrder default. Actually the Sky geometry has depthWrite: false, depthTest default true. Since the sky box surrounds everything, its front faces (BackSide means we see the inside) are far away — depth test passes only where nothing nearer has been drawn. If the sky is drawn first, then the ocean draws over it. Fine either way.

Now island creation.

```ts
const islandSize = 44;
const islandSegs = 128;
const islandGeo = new THREE.PlaneGeometry(islandSize, islandSize, islandSegs, islandSegs);
islandGeo.rotateX(-Math.PI/2);
const pos = islandGeo.attributes.position as THREE.BufferAttribute;
const colors = new Float32Array(pos.count * 3);
const sand = new THREE.Color(0.82, 0.75, 0.55);
...
for (let i=0;i<pos.count;i++){
  const x = pos.getX(i), z = pos.getZ(i);
  const h = islandHeight(x,z);
  pos.setY(i, h);
  // color
  ...
}
islandGeo.computeVertexNormals();
islandGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));
```

Note: geometry.attributes.position is typed as `BufferAttribute | InterleavedBufferAttribute`. TypeScript strict: `islandGeo.attributes.position` has type `BufferAttribute | InterleavedBufferAttribute`, and setY exists on both? InterleavedBufferAttribute has setY. getX too. Cast to THREE.BufferAttribute for safety.

Colors: use THREE.Color and toArray into colors array. Colors should be in linear space for vertexColors? Three's vertex colors are used as-is (assumed linear-srgb) in the shader. To get proper look, convert sRGB → linear.

```ts
const sandC = new THREE.Color(0xd8c48a).convertSRGBToLinear();
const grassC = new THREE.Color(0x4a7a34).convertSRGBToLinear();
const rockC = new THREE.Color(0x8a8377).convertSRGBToLinear();
```

Mix: t1 = smoothstep(0.6, 2.0, h) sand→grass; t2 = smoothstep(4.5, 8.0, h) grass→rock. Also add sandy at low.

Also add a slight noise variation. Fine.

Island material: MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 }).

Island mesh castShadow = true, receiveShadow = true.

Island group `__island` = the mesh (spec allows Mesh or Group). I'll add mesh into a Group? Just expose the mesh — but spec: "Expose the island (Mesh or Group)". Mesh is fine.

Hmm, also for shadow receiving on the island: the island is a big plane; shadow camera ±45 covers. Good.

Now palms.

```ts
interface PalmSpec { x: number; z: number; yaw: number; lean: number; }
```
Base positions computed from islandHeight.

Let me choose positions with radius ~ 6..14 from the center:
```
const palmSpots = [
  [7.5, 4.5], [-8.0, 6.0], [4.0, -8.5], [-6.5, -7.0], [10.5, -2.5], [-10.0, 1.0], [1.5, 10.0], [-2.0, -11.0]
];
```
Check heights: at r = hypot/20. For (7.5,4.5): r = 8.75/20 = 0.437 → shape = cos(0.687)^1.6 = 0.774^1.6 = e^{1.6*ln0.774}=e^{-0.41}=0.664 → h = 0.664*9.5 - 1.4*0.336 = 6.31 - 0.47 = 5.84 plus noise. Good, that's up on the hill. All these have h>1.5 presumably. Let me check (-10,1): r=10.05/20=0.5025 → cos(0.789)=0.704 → ^1.6 = e^{1.6*(-0.351)}=0.57 → h=5.42-0.6=4.8. Fine.

(1.5, 10): r=10.1/20=0.505 → similar ~4.8.
(-2,-11): r=11.18/20=0.559 → cos(0.878)=0.638→^1.6=0.489 → h=4.65-0.715=3.9.

Good, all above 1.5. Add noise which may vary ±1.2*shape. Still > 2.

The palms at lower heights (near shore) would be nicer for tropical look, but ok. Maybe add a couple closer to shore: (13, 3): r=13.34/20=0.667 → cos(1.047)=0.5 →^1.6=0.33 → h=3.13-0.94=2.19. Nice, near the beach. And (-12.5,-4): r=13.12/20=0.656 → h≈2.3.

Let's use 8 palms:
[7.5,4.5], [-8.0,6.0], [4.0,-8.5], [-6.0,-7.0], [12.5,3.0], [-12.0,-4.0], [1.5,10.5], [-2.0,-11.0]

All good.

Trunk curve per palm: base = (x, h(x,z)-0.3, z). Lean direction from yaw.

```ts
const leanDir = new THREE.Vector3(Math.cos(yaw), 0, Math.sin(yaw));
const p0 = base.clone();
const p1 = base.clone().add(new THREE.Vector3(0, 1.3, 0)).add(leanDir.clone().multiplyScalar(0.12));
const p2 = base.clone().add(new THREE.Vector3(0, 2.5, 0)).add(leanDir.clone().multiplyScalar(0.45));
const p3 = base.clone().add(new THREE.Vector3(0, 3.4, 0)).add(leanDir.clone().multiplyScalar(1.0));
```
Total height 3.4 units. Trunk radius 0.16 → tube.

Crown position = p3 + up 0.1.

Leaf instances: 8 per palm.

Trunk material: MeshStandardMaterial color 0x6b4a2f, roughness 0.9.

Now leaves InstancedMesh:

```ts
const leafGeo = makeLeafGeometry(2.8, 1.1);
const leafMat = new THREE.MeshStandardMaterial({ color: 0x3f8a2f, side: THREE.DoubleSide, roughness: 0.85, metalness: 0.0 });
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, palms.length * 8);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false; // since we move instances
```
Actually frustumCulled false is safer since instanced bounding sphere computed from geometry only; the instances move. Set false.

Per instance data stored:

```ts
interface LeafData { crown: THREE.Vector3; yaw: number; pitch: number; scale: number; phase: number; }
```

Update function per frame:

```ts
const m = new THREE.Matrix4();
const q = new THREE.Quaternion();
const e = new THREE.Euler();
const s = new THREE.Vector3();
for (let i = 0; i < leafData.length; i++) {
  const d = leafData[i];
  const sway = 0.12 * Math.sin(t * 1.6 + d.phase);
  const flap = 0.09 * Math.sin(t * 2.3 + d.phase * 1.7);
  e.set(flap, d.yaw + sway, d.pitch + 0.06*Math.sin(t*1.9 + d.phase*0.8), 'YXZ');
  ...
}
```
Wait Euler order 'YXZ' with x=flap, y=yaw+sway, z=pitch... e.set(x, y, z, order). I want x = flap (rotation about X, which after yaw is the local... hmm). Since R = Ry*Rx*Rz, the Z rotation happens first in local space (tilting the leaf up/down in the XY plane), then X rotation (roll around local X?), then Y yaw. That's fine — small angles.

Actually I want the pitch to be the primary tilt: leaf extends along +X; rotating about Z tilts it up/down in the XY plane; then yaw rotates around Y to distribute. The X rotation adds a little roll. So e.set(flap, yaw+sway, pitch, 'YXZ'). Good.

Then `m.compose(d.crown, q.setFromEuler(e), s.set(d.scale, d.scale, d.scale))`.

But `q.setFromEuler(e)` needs e to have updated. Use `q.setFromEuler(e)`.

Then leaves.setMatrixAt(i, m). And `leaves.instanceMatrix.needsUpdate = true` after the loop.

Note: instanceMatrix is InstancedBufferAttribute; needsUpdate works.

Now, does animating instance matrices per frame break shadows? Shadow map uses the instance matrix - yes it works since shadow render also uses instanceMatrix.

Now the boat sails and mast.

Let me write the boat creation:

```ts
const boat = new THREE.Group();

const hullShape = new THREE.Shape();
hullShape.moveTo(0, 2.05);
hullShape.bezierCurveTo(0.45, 1.7, 0.72, 1.0, 0.75, 0.1);
hullShape.bezierCurveTo(0.77, -0.9, 0.62, -1.75, 0.5, -1.95);
hullShape.lineTo(-0.5, -1.95);
hullShape.bezierCurveTo(-0.62, -1.75, -0.77, -0.9, -0.75, 0.1);
hullShape.bezierCurveTo(-0.72, 1.0, -0.45, 1.7, 0, 2.05);
```

Hmm the shape must be closed properly. moveTo(0,2.05) then curves around; ends back at (0,2.05)? The last bezier ends at (0,2.05). Good.

ExtrudeGeometry with depth 1.0, bevelThickness 0.25, bevelSize 0.2, bevelSegments 3, steps 1, curveSegments 16.

Then hullGeo.rotateX(Math.PI/2). Check: earlier I computed rotateX(+π/2): (x,y,z) → (x, -z, y). So shape y (bow at +2.05) → world z = +2.05 (bow at +Z ✓). Extrude depth z ∈ [-0.25, 1.25] → world y ∈ [-1.25, 0.25]. Good, deck at y=0.25, bottom at -1.25. Hmm, the bevel also expands in the XY plane by bevelSize, making the hull wider: width 1.5+0.4 = 1.9. That's fine for a 4-long boat (a bit wide). Reduce bevelSize to 0.15.

Hull material: white-ish with slight blue: 0xf2f0ea, roughness 0.4, metalness 0.05.

Deck: BoxGeometry(1.15, 0.1, 3.2) positioned (0, 0.18, -0.05). Color 0x9b7a4e (wood).

Cabin: BoxGeometry(0.85, 0.5, 1.2) at (0, 0.48, -0.5). Color 0xe8e4da. Roof: BoxGeometry(1.0,0.08,1.35) at (0,0.76,-0.5) color 0x7a4c34.

Mast: CylinderGeometry(0.045, 0.07, 3.6, 8) at (0, 0.25 + 1.8 = 2.05, 0.4)? Mast base at deck y 0.25, height 3.6 → center at y 2.05, top at 3.85. Hmm that's tall relative to 4-unit boat. Fine (a small sailboat). Let's make it 3.4: center y = 0.25+1.7 = 1.95, top at 3.65.

Boom: CylinderGeometry(0.04,0.04,1.9) rotated to lie along Z at y=0.9, z = 0.4-0.95 = -0.55? Boom from mast aft. Rotate X π/2 to align along Z. Position (0, 0.95, -0.5).

Sail: main sail between mast (z=0.4) and boom going aft to z=-1.5.

Build with parametric grid:
luffBottom = (0, 0.9, 0.42) (just above boom)
luffTop = (0, 3.6, 0.4)
clew = (0, 1.0, -1.45)
P(u,v) = luff(u)*(1-v) + clew*v + bulge where bulge x = 0.28*sin(π*v)*(0.3+0.7*u).

Actually as the sail bellies, the whole surface should bulge toward +X (leeward). Use x = 0.25*Math.sin(Math.PI*v) * (0.35 + 0.65*u).

Grid: 8 x 8.

Jib: triangle from bow (0, 0.5, 1.85) to mast top-ish (0, 3.2, 0.45) to tack near bow (0, 0.25, 0.6)? Let's define: jib from (0, 0.3, 0.55) up to (0, 2.9, 0.45) and forward to (0.0, 0.4, 1.8). Simple triangle with slight bulge.

Hmm, since the main sail bulges +X, the jib should probably also bulge. Keep simple with a flat triangle and DoubleSide.

Actually, let's just make the jib with the same parametric function but different points.

I'll write a helper:

```ts
function makeSailGeometry(
  a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3,
  bulges: number, su: number, sv: number
): THREE.BufferGeometry
```
where the surface is: P(u,v) = a*(1-u) + b*u blended... hmm, let me do with the luff line from a (bottom) to b (top) and clew c.

P(u,v) = lerp(lerp(a,b,u), c, v) + bulgeDir * bulge * sin(π v) * (0.3+0.7u).

For the jib, the "clew" is the forward point (bow) and the luff is mast→deck. OK: a = (0, 0.3, 0.5) tack near mast base, b = (0, 2.9, 0.45) head near mast top, c = (0, 0.45, 1.85) tack at bow. Yes.

bulgeDir = (1,0,0).

Geometry with indices grid.

Let's write it:

```ts
function makeSailGeometry(a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, bulge: number): THREE.BufferGeometry {
  const su = 8, sv = 8;
  const pos: number[] = [];
  const idx: number[] = [];
  for (let j = 0; j <= sv; j++) {
    const v = j / sv;
    for (let i = 0; i <= su; i++) {
      const u = i / su;
      const luff = a.clone().lerp(b, u);
      const p = luff.lerp(c, v);
      p.x += bulge * Math.sin(Math.PI * v) * (0.3 + 0.7 * u);
      pos.push(p.x, p.y, p.z);
    }
  }
  for (let j=0;j<sv;j++) for (let i=0;i<su;i++){
    const a0 = j*(su+1)+i, b0 = a0+1, c0 = a0+su+1, d0 = c0+1;
    idx.push(a0,b0,c0, b0,d0,c0);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
```

Careful: `luff.lerp(c, v)` mutates luff (clone so fine).

Sail material: MeshStandardMaterial(0xf6f4ef, DoubleSide, roughness 0.9).

Now the boat group children must castShadow: iterate over children and set castShadow/receiveShadow.

Now the animation loop:

```ts
const clock = new THREE.Clock();
let waveTime = 0, elapsed = 0;
let ready = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  elapsed += dt;
  waveTime = elapsed;
  oceanMat.uniforms.uTime.value = waveTime;
  updateBoat(elapsed, waveTime);
  updateLeaves(elapsed);
  controls.update();
  renderer.render(scene, camera);
  if (!ready) { ready = true; (window as any).__ready = true; }
});
```

Hmm but `__ready` should be set after the first frame rendered — set after render. Fine.

Actually careful: using clock.getDelta() and accumulating; also could use the animation loop time param. Both fine.

Boat update:

```ts
function updateBoat(t: number, wt: number) {
  const bx = 12 + 2.2*Math.sin(t*0.11);
  const bz = 14 + 2.2*Math.cos(t*0.09);
  const yaw = 0.5 + 0.12*Math.sin(t*0.06);
  const fx = Math.sin(yaw), fz = Math.cos(yaw);
  const rx = Math.cos(yaw), rz = -Math.sin(yaw);
  const d = 2.0;
  const hC = waveHeightAt(bx, bz, wt);
  const hF = waveHeightAt(bx + fx*d, bz + fz*d, wt);
  const hB = waveHeightAt(bx - fx*d, bz - fz*d, wt);
  const hR = waveHeightAt(bx + rx*d*0.6, bz + rz*d*0.6, wt);
  const hL = waveHeightAt(bx - rx*d*0.6, bz - rz*d*0.6, wt);
  boat.position.set(bx, hC + 0.9, bz);
  boat.rotation.order = 'YXZ';
  boat.rotation.set(-Math.atan2(hF-hB, 2*d), yaw, Math.atan2(hR-hL, 1.2*d));
}
```

Hmm rotation.set(x,y,z) — Euler.set(x,y,z,order?) — I'll set once at creation: boat.rotation.order = 'YXZ' and then use boat.rotation.set(x, y, z).

Wait for roll: right side up when hR > hL → positive z rotation. Right vector is local +X which for the boat's orientation... The boat's local +X in world = (cos yaw, 0, -sin yaw). Yes as computed.

Now the ocean mesh:

```ts
const oceanGeo = new THREE.PlaneGeometry(420, 420, 256, 256);
oceanGeo.rotateX(-Math.PI/2);
```

Note: after rotateX(-π/2), the plane in XY becomes XZ. Positions (x, 0, z). Good.

But 256x256 = 66049 vertices; total triangles 131k. Fine.

Ocean material ShaderMaterial with uniforms.

Let's set `ocean.frustumCulled = false`? The bounding sphere is fine (computed from geometry, and the displacement is small). Keep true but it's big; the culling uses the geometry bounding sphere which covers ±210 — fine.

Also `renderer.info`... no.

Also we should make water not receive shadows — fine.

Now double-check the shader's `#include <tonemapping_fragment>` — it operates on gl_FragColor. In Three r160+, the chunk is:

```glsl
#if defined( TONE_MAPPING )
  gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif
```
Good.

colorspace_fragment:
```glsl
gl_FragColor = linearToOutputTexel( gl_FragColor );
```
Good.

But is `linearToOutputTexel` defined for ShaderMaterial? In WebGLProgram's prefixFragment, yes, `getTexelEncodingFunction('linearToOutputTexel', parameters.outputColorSpace)` is included for all non-RawShader materials. I'm fairly confident.

Alright.

One more: with ShaderMaterial, three injects default attributes? For ShaderMaterial, the vertex shader prefix includes `attribute vec3 position; attribute vec3 normal; attribute vec2 uv;` etc. (in WebGL1). In WebGL2, three uses GLSL3 conversion? No — three still uses GLSL1 shaders unless glslVersion is set; in WebGL2 context it... Actually with WebGL2, Three converts GLSL1 to GLSL3? It compiles GLSL ES 1.00 shaders in WebGL2? WebGL2 supports GLSL ES 1.00 shaders too (WebGL2 accepts both #version 100 and #version 300 es). Three uses `#version` only when glslVersion is set. Fine.

Now, `varying` in the fragment: fine for GLSL1.

Let me now also ensure the ocean fragment uses `cameraPosition` — a built-in uniform available in ShaderMaterial? Three adds `uniform vec3 cameraPosition;` in the vertex prefix and fragment prefix? Let's check: in WebGLProgram, prefixVertex includes 'uniform vec3 cameraPosition;'... Actually cameraPosition is defined in the fragment shader prefix as well? Hmm. In three's WebGLProgram:

```
prefixVertex = [
  ...
  'uniform mat4 modelMatrix;',
  'uniform mat4 modelViewMatrix;',
  'uniform mat4 projectionMatrix;',
  'uniform mat4 viewMatrix;',
  'uniform mat3 normalMatrix;',
  'uniform vec3 cameraPosition;',
  'uniform bool isOrthographic;',
  ...
]
```
And prefixFragment:
```
'uniform mat4 viewMatrix;',
'uniform vec3 cameraPosition;',
'uniform bool isOrthographic;',
```
Yes, cameraPosition is available in fragment shaders. Good.

Now let me write everything out.

Also add `renderer.domElement` style to remove scrollbars: `document.body.style.margin = '0'` and `overflow hidden`. The page has no other HTML, but body margin default 8px would cause scrollbars; we can set style. Allowed? It's not creating HTML elements, just CSS. Fine, but the renderer size is window.innerWidth anyway. I'll set body margin 0 and overflow hidden for cleanliness.

Now details on the shadow of the sun:

```ts
const sun = new THREE.DirectionalLight(0xfff3e2, 3.2);
sun.position.copy(sunDir).multiplyScalar(120);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45; ... right 45, top 45, bottom -45, near 1, far 400;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.06;
sun.target.position.set(0, 0, 0);
scene.add(sun.target);
scene.add(sun);
```

Note: shadow camera's coverage is centered on the light target = origin. ±45 covers the island (±22) and boat (up to x=14.2, z=16.2). Good.

Hemisphere light: new THREE.HemisphereLight(0xbfe3ff, 0x46512f, 0.9)? With ACES exposure 0.55, we might need more. The sky dome itself doesn't light the scene. Let's use hemi intensity 1.2 and ambient 0.15.

Actually let's compute: With ACES tone mapping and exposure 0.55, a directional light of intensity 3 gives ~3*albedo... For a white material albedo 0.8 → radiance ~2.4*cos → tone mapped with exposure 0.55 → 1.32 → ACES maps ~0.85. Good, bright. Sky addon output also tonemapped with the same exposure; the standard Sky example uses exposure 0.5 and the sky looks good. OK.

Ocean colors likewise need brightness. deep 0x06364e linear ≈ (0.002,0.04,0.075)... quite dark after tonemapping. Fine, deep ocean is dark. Add the sky reflection mix which brightens.

Let's just pick reasonably bright values and trust.

Sun color for specular: uSunColor = new THREE.Color(0xffe6b8).convertSRGBToLinear() * 2? For the specular multiplier I use 3.0.

Let me now write the whole file.

Also handle window resize:

```ts
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```

Now the `__ocean` object:

```ts
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number) => waveHeightAt(x, z, t),
  time: () => waveTime
};
```

Now double-check waveHeightAt matches shader exactly. The GLSL uses `dot(vec2(0.9285,0.3714), p) * 0.1208`. In TS I compute `(w.dx*x + w.dz*z) * w.k`. Same.

Let me define TS waves with the same numbers and generate the GLSL from the same constant? Since strings must be literal in GLSL, I'll write both and keep them consistent manually.

To reduce risk, I could generate the GLSL functions from the WAVES array via template strings. That guarantees consistency!

```ts
const waveGlsl = WAVES.map(w => `h += ${w.amp.toFixed(5)} * sin(dot(vec2(${w.dx.toFixed(5)}, ${w.dz.toFixed(5)}), p) * ${w.k.toFixed(5)} - ${w.om.toFixed(5)} * t + ${w.ph.toFixed(5)});`).join('\n');
```

Nice. And for derivatives similarly. Let me do that — cleaner and guarantees matching.

For the derivative: dh/dx += A*k*d.x*cos(...) → I can write `${(w.amp*w.k*w.dx).toFixed(6)} * c${i}` where c${i} precomputed as cos term. Let's generate:

```ts
const derivGlsl = WAVES.map((w,i) => `
  c = cos(dot(vec2(${dx}, ${dz}), p) * ${k} - ${om} * t + ${ph});
  dhx += ${(w.amp*w.k*w.dx).toFixed(6)} * c;
  dhz += ${(w.amp*w.k*w.dz).toFixed(6)} * c;`).join('\n');
```

Good.

Now the total amp sum for vCrest = WAVE_AMP_SUM computed as sum of amps.

Now write GLSL strings with template literal `${}`.

Careful with `toFixed` producing e.g. "-0.51450". Fine.

Let me write the final code.

```ts
const vertexShader = /* glsl */`
  uniform float uTime;
  varying vec3 vWorldPos;
  varying vec3 vNormal;
  varying float vCrest;

  float waveH(vec2 p, float t) {
    float h = 0.0;
    ${heightTerms}
    return h;
  }

  vec3 waveN(vec2 p, float t) {
    float dhx = 0.0;
    float dhz = 0.0;
    float c = 0.0;
    ${normalTerms}
    return normalize(vec3(-dhx, 1.0, -dhz));
  }

  void main() {
    vec4 wp = modelMatrix * vec4(position, 1.0);
    vec2 p = wp.xz;
    float h = waveH(p, uTime);
    wp.y += h;
    vWorldPos = wp.xyz;
    vNormal = waveN(p, uTime);
    vCrest = h / ${ampSum};
    gl_Position = projectionMatrix * viewMatrix * wp;
  }
`;
```

Note: `normalize` of a vec3 — ok.

Fragment shader as designed.

One issue: `vCrest = h / 0.86` — float literal formatted. Use toFixed(5).

Now potential issue with the ocean's specular: `uSunDir` must be normalized (it is).

Let's think about the visual: the camera at (35,12,35) looking at (0,2,0) — the sun at elevation 14°, azimuth 135° → direction (cos? ) let's compute: theta=135° → x = sin(phi)*cos(theta)?? setFromSphericalCoords(r, phi, theta): x = r*sin(phi)*sin(theta)? Three's implementation:

```js
setFromSphericalCoords(radius, phi, theta) {
  const sinPhiRadius = Math.sin(phi) * radius;
  this.x = sinPhiRadius * Math.sin(theta);
  this.y = Math.cos(phi) * radius;
  this.z = sinPhiRadius * Math.cos(theta);
}
```
So with phi = π/2 - elev → sinPhi = cos(elev), y = sin(elev) ✓. x = cos(elev)*sin(theta), z = cos(elev)*cos(theta).

theta = 135°: sin = 0.707, cos = -0.707 → sunDir ≈ (0.686, 0.242, -0.686). Sun is behind-ish to the left? The camera looks from (35,12,35) toward origin, i.e., view direction ≈ (-0.7, -0.2, -0.7). The sun direction is (0.686,0.242,-0.686) — hmm, sun at x positive, z negative. The camera is at +x,+z looking toward -x,-z. The sun would be off to the left/behind-right. Its specular glint on water depends. It's fine; we get a nice sun visible in the sky maybe partially. Let's pick azimuth so the sun is roughly in front of the camera but off to one side, for a nice glitter path across the water toward the camera. The camera looks toward -X,-Z. For specular reflection toward the camera, the sun should be roughly opposite: sun near +X,+Z direction (behind the camera), and the glint appears... Actually the reflection of the sun on the water appears at the point where reflect(-V,N) points toward the sun; on a flat sea, that's along the direction of the sun as seen from the camera's position, i.e., the sun must be visible in the view frustum for the glint to be visible. So put the sun in front of the camera: direction toward -X,-Z with a positive y. theta such that (sin theta, cos theta) ≈ (-0.7,-0.7) → theta = 225° (or -135°). elev 15°.

So azimuth = -135° yields sunDir ≈ (-0.683, 0.259, -0.683) with elev 15°: cos15 = 0.966 → x = 0.966*sin(-135°) = -0.683, z = 0.966*cos(-135°) = -0.683. Good — sun is in front, slightly to the left of view center, low over the ocean → beautiful glitter path. But a low sun creates long shadows and warm light. Elevation 18° maybe. Let's use elev = 16, azimuth = -125 → x = 0.961*sin(-125°)= 0.961*(-0.819) = -0.787, z = 0.961*cos(-125°) = 0.961*(-0.574) = -0.551. Sun toward (-0.79, 0.28, -0.55) — to the left of the view direction (-0.7,-0.2,-0.7)? Roughly aligned, good.

Sky's sun position also affects the sky gradient; with the sun in front of the camera the sky will be bright there. Good.

Fog color should match the horizon near the sun — warm-ish. Let's use 0xc8d8e4 (light blue-grey) — fine, maybe slightly warm: 0xd6dfe6? I'll go with 0xc3d6e2.

Hmm. The Sky addon at turbidity 6, rayleigh 1.6, elevation 16 gives a bright whitish horizon. Fine.

Let's also consider: does the sky's horizon color visually match the fog? Roughly. Slight mismatch is acceptable.

Now writing the final code. Let me carefully produce it.

Also `renderer.outputColorSpace = THREE.SRGBColorSpace;` is default in r152+; set explicitly.

Potential TS strict issues:
- `const pos = islandGeo.attributes.position as THREE.BufferAttribute;` fine.
- `new THREE.Float32BufferAttribute(pos, 3)` fine.
- Index array: `g.setIndex(idx)` accepts number[]. Fine.
- `sky.material.uniforms.sunPosition.value.copy(sunDir)` — value is `any`, .copy ok.
- InstancedMesh setMatrixAt fine.

- `THREE.MathUtils.degToRad` fine.

Let me be careful with `boat.rotation.order = 'YXZ'` typed as EulerOrder string; 'YXZ' is valid literal for the type `EulerOrder = 'XYZ' | 'YZX' | 'ZXY' | 'XZY' | 'YXZ' | 'ZYX'`. Assignment of the literal 'YXZ' to `boat.rotation.order` works.

Also for Euler set with order param: `e.set(x, y, z, 'YXZ')` — the signature is `set(x, y, z, order?: EulerOrder)`. Fine; string literal OK.

Now let me write out the file.

Additional detail: add a small dock or rocks? Not needed.

Let me make the island look better by adding a few dark rock boulders (icosahedron spheres) near the shore. Optional, cheap. I'll skip to keep code manageable... Actually a couple of rocks add polish. I'll add 5 rocks as IcosahedronGeometry scaled, positioned near shore. They cast shadows. Fine — small code.

Let me finalize the island height function and color.

```ts
function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z) / 21.0;
  if (r >= 1.0) return -2.0;
  const s = Math.pow(Math.cos(r * Math.PI * 0.5), 1.6);
  let h = s * 9.0 - 1.6 * (1.0 - s);
  h += s * 0.9 * Math.sin(x * 0.42 + 1.1) * Math.cos(z * 0.37 - 0.6);
  h += s * 0.5 * Math.sin(x * 0.9 - z * 0.8 + 2.0);
  return h;
}
```
Island plane size must be ≥ 2*21 = 42. Use 46. The corners are at r = 1.55 → -2.0 flat underwater. Good.

Peak: at center, s=1 → h = 9 + 0.9*sin(1.1)*cos(-0.6) + 0.5*sin(2.0) = 9 + 0.9*0.891*0.825 + 0.5*0.909 = 9 + 0.662 + 0.455 = 10.1. Good (5-15).

Shoreline: where h=0.

Vertex colors:
```ts
const t1 = smoothstep(0.4, 2.2, h);  // sand->grass
const t2 = smoothstep(4.0, 8.0, h);  // grass->rock
c.copy(sand).lerp(grass, t1).lerp(rock, t2);
```
Hmm lerp mutates c; fine.

Also add underwater sand darker.

Add slight variation with noise: multiply by 0.9..1.1 based on sin. Fine.

Now the palms. `h = islandHeight(x,z)`; trunk base at y = h - 0.15.

Palms look better if placed lower on the island (they're near the beach). Our spots give heights 2-6 — fine.

Rocks: place at (14, 5) etc.? Their height would be ~1.5-2. Let me skip rocks to save complexity. Actually, let's include 4 small rocks for polish — cheap.

Hmm, I'll skip. Focus on correctness.

One more consideration: the boat and island may intersect with the ocean plane visually — that's fine, the island's base is below water and the ocean plane covers it. Since the ocean is a solid surface at y≈0±1.7, the island parts below water will be hidden only if the water is drawn opaque and in front — yes, opaque water at those screen positions is closer to the camera than the underwater terrain? Not always (the far side of the island... ). Depth test handles it: the water surface near the island is at y≈0, island terrain below y=0 is behind the water surface from the camera's viewpoint looking down slightly. Fine.

But the ocean plane is 420x420 and the island is within ±23, so the ocean covers the island region — the island will poke through the water where h>0. Good. But the water plane will intersect the island mesh exactly at h=0 crossing. Fine, looks like a shoreline.

Actually, careful: the water surface is displaced by waves (up to ±0.86). The shoreline will wobble. Fine, looks natural.

Now writing everything.

For the leaf geometry function:

```ts
function makeLeafGeometry(length: number, droop: number): THREE.BufferGeometry {
  const segs = 10;
  const positions: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    const x = u * length;
    const y = -droop * u * u;
    const w = 0.26 * Math.sin(Math.PI * Math.min(u * 1.06, 1)) + 0.015;
    positions.push(x, y, -w, x, y, w);
  }
  for (let i = 0; i < segs; i++) {
    const a = i * 2;
    indices.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}
```

Width: max at u≈0.47 → w = 0.26. Length 2.8. Good.

Hmm, the leaf width max 0.52 total — decent.

Now the instanced leaves and their crown positions.

Let me write palm creation:

```ts
interface PalmInfo { base: THREE.Vector3; crown: THREE.Vector3; }
const palmSpots: [number, number][] = [...];
const crownPositions: THREE.Vector3[] = [];

const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6a4a2e, roughness: 0.95 });
for (let p = 0; p < palmSpots.length; p++) {
  const [px, pz] = palmSpots[p];
  const groundY = islandHeight(px, pz);
  const base = new THREE.Vector3(px, groundY - 0.1, pz);
  const ang = p * 1.31 + 0.4;
  const lean = new THREE.Vector3(Math.cos(ang), 0, Math.sin(ang));
  const pts = [
    base.clone(),
    base.clone().addScaledVector(lean, 0.10).add(new THREE.Vector3(0,1.2,0)),
    base.clone().addScaledVector(lean, 0.42).add(new THREE.Vector3(0,2.4,0)),
    base.clone().addScaledVector(lean, 1.05).add(new THREE.Vector3(0,3.3,0)),
  ];
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.TubeGeometry(curve, 14, 0.14, 7, false);
  const trunk = new THREE.Mesh(tube, trunkMat);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  scene.add(trunk);
  crownPositions.push(pts[3].clone());
}
```
Hmm `TRHREE.CatmullRomCurve3` with 4 points → fine.

TubeGeometry with radius constant 0.14 — a bit thin, ok. But adding a taper: I could scale the geometry... skip.

Then leaf instancing:

```ts
const leavesPerPalm = 9;
const leafCount = crownPositions.length * leavesPerPalm;
```
8 palms * 9 = 72 instances ≥ 30. 

Per instance:
```ts
for (let p = 0; p < crownPositions.length; p++) {
  for (let k = 0; k < leavesPerPalm; k++) {
    const idx = p*leavesPerPalm + k;
    const yaw = (k / leavesPerPalm) * Math.PI * 2 + p * 0.7;
    const pitch = 0.55 - 0.25 * ((k % 3) / 2);  // vary tilt
    leafData.push({ crown: crownPositions[p], yaw, pitch, scale: 0.85 + 0.3*Math.sin(p*2.3+k), phase: p*1.7 + k*0.9 });
  }
}
```
Pitch positive tilts leaf up by ~0.3-0.55 rad, then droop from geometry curves it down. Good.

Scale ~0.85-1.15 of leaf geometry (length 2.8) → fronds ~2.4-3.2 long. Crown diameter ~6. Reasonable for a palm with a 3.4 tall trunk. Maybe make leaves length 2.4 and scale ~1.0. OK.

Update per frame:

```ts
const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _e = new THREE.Euler(0,0,0,'YXZ');
const _s = new THREE.Vector3();

function updateLeaves(t: number) {
  for (let i = 0; i < leafData.length; i++) {
    const d = leafData[i];
    const sway = 0.10 * Math.sin(t * 1.4 + d.phase) + 0.05 * Math.sin(t * 2.7 + d.phase * 1.6);
    const flap = 0.08 * Math.sin(t * 2.1 + d.phase * 1.3);
    _e.set(flap, d.yaw + sway, d.pitch + sway * 0.6, 'YXZ');
    _q.setFromEuler(_e);
    _s.setScalar(d.scale);
    _m.compose(d.crown, _q, _s);
    leaves.setMatrixAt(i, _m);
  }
  leaves.instanceMatrix.needsUpdate = true;
}
```

Good.

Note: the leaves are at the crown and rotate about the crown point. Since leaf geometry starts at origin, the base of each leaf is at the crown → correct.

Also add a small "coconut cluster" sphere at each crown? skip.

Now let's assemble. Also need `scene.add(leaves)`.

Now the `__` exports.

Let me write the final code.

One thing about the Sky: `sky.material.uniforms` — typed as `{ [key: string]: IUniform }`. Access `.turbidity` via index signature is ok in TS.

Another: `new Sky()` returns Sky with properties turbidity: number etc. Yes.

Let me double check the Sky addon's default material has uniforms sunPosition, turbidity, rayleigh, mieCoefficient, mieDirectionalG, up. Yes.

Write the code now.

Also for the ocean: since we use ShaderMaterial, we must ensure uniforms are updated: `oceanMat.uniforms.uTime.value = waveTime`.

I also want the ocean to have a slight `uTime` offset for detail? No.

Final check on `heightAt` semantics: "returns the vertical displacement your shader applies at the undisplaced position (x, z) at wave time t". ✓.

Let me write out the complete file.

Also add `renderer.domElement.style.display = 'block'`.

Let me write.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

// ---------- waves ----------
interface Wave { dx: number; dz: number; amp: number; k: number; om: number; ph: number; }

const WAVES: Wave[] = [
  { dx: 0.9285, dz: 0.3714, amp: 0.30, k: 0.1208, om: 0.55, ph: 0.0 },
  { dx: -0.5145, dz: 0.8575, amp: 0.26, k: 0.2327, om: 0.78, ph: 1.7 },
  { dx: 0.6402, dz: -0.7682, amp: 0.18, k: 0.3927, om: 1.05, ph: 4.1 },
  { dx: -0.8944, dz: -0.4472, amp: 0.12, k: 0.5712, om: 1.32, ph: 2.6 },
];
const AMP_SUM = WAVES.reduce((a, w) => a + w.amp, 0);
```

Then generate GLSL.

Everything else as planned.

One more: the boat's `__boat` group; must stay within 25 units of origin. x ∈ [9.8,14.2], z ∈ [11.8,16.2] → max radius sqrt(14.2²+16.2²)= 21.6 < 25 ✓.

Now write the file for real.

Also: make sure the ocean plane size covers: 420.

Camera far 6000 and sky scale 3000: ok.

Hmm, sky scale 3000 → box half extent 1500; camera at (35,12,35), distance to the far corner ~ 1500*sqrt(3)=2598 < 6000 ✓.

Also the sky material depthWrite false, and the sky box is huge, positioned at origin; the camera is inside. Fine.

Let me write it.

For the `smoothstep` helper in TS:

```ts
function smoothstep(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}
```

Now write.

Also need to add the island to the scene, plus maybe a `Group` for it. I'll expose the mesh.

Final code writing time. I'll be careful about ordering of declarations (no use before define issues in TS with const arrow functions... plain functions hoisted).

Let me write the file.

Regarding tone mapping on the ocean: the colors I compute are already "linear"; ACES applied. Good.

Sun specular color: uSunColor = 0xffe3b0 converted to linear ≈ (1.0, 0.76, 0.42)? Roughly. times 3 → bright white-ish glint. Good.

Write.

Detail: In the fragment, `mix(uDeep, uShallow, smoothstep(-0.8, 1.0, vCrest))` — shallow near crest. Good.

Let's finalize the fragment:

```glsl
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uHorizonColor;
uniform vec3 uFogColor;
uniform float uFogDensity;

varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vCrest;

void main() {
  vec3 N = normalize(vNormal);
  vec3 toCam = cameraPosition - vWorldPos;
  float dist = length(toCam);
  vec3 V = toCam / dist;

  float ndv = clamp(dot(N, V), 0.0, 1.0);
  float fres = 0.02 + 0.98 * pow(1.0 - ndv, 4.0);

  vec3 base = mix(uDeepColor, uShallowColor, smoothstep(-0.8, 1.0, vCrest));

  vec3 R = reflect(-V, N);
  vec3 skyRefl = mix(uHorizonColor, uSkyColor, smoothstep(-0.02, 0.6, R.y));

  vec3 col = mix(base, skyRefl, clamp(fres, 0.0, 1.0));

  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N, H), 0.0), 200.0);
  float sheen = pow(max(dot(N, H), 0.0), 26.0);
  col += uSunColor * (spec * 3.0 + sheen * 0.18);

  float foam = smoothstep(0.58, 0.95, vCrest) * 0.7;
  col = mix(col, vec3(0.88, 0.93, 0.96), foam);

  float f = 1.0 - exp(-uFogDensity * uFogDensity * dist * dist);
  col = mix(col, uFogColor, clamp(f, 0.0, 1.0));

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Good.

Now everything assembled. Write out.

One more consideration about `vCrest` near the shore: fine.

Now writing the final code.