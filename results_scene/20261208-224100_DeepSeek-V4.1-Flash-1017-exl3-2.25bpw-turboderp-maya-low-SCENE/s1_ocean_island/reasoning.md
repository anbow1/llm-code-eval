We need to write one TypeScript file. Need compile with tsc --strict. Use three imports. Need expose things.

Let's plan carefully.

Ocean: PlaneGeometry(400,400, maybe 200x200 segments) rotated -PI/2. ShaderMaterial with custom vertex shader implementing Gerstner waves sum of 4 waves. Expose same wave function in JS.

Important: heightAt returns vertical displacement at undisplaced position (x,z). For Gerstner waves, vertical displacement = A * sin(dot(dir,xz)*k - omega*t + phase). Horizontal shift ignore. Good.

Wave params:
- wave1: dir (1,0.3) normalized, wavelength 18, amplitude 0.45, speed... use angular frequency omega = sqrt(g*k)? But can set. Use k = 2π/wavelength, omega = speed*k maybe. Let speed in units/sec. Let's define waves with direction vectors, wavelength, amplitude, speed (phase speed). Phase = k*(dot(dir, pos)) - omega*t. omega = speed * k? Actually for travelling wave phase = k*(d·x) - omega*t, phase speed = omega/k. So omega = speed*k.

Crest-to-trough total height: sum amplitudes. Need 0.5-2 crest-to-trough. With amplitudes 0.45, 0.3, 0.18, 0.12 total ~1.05, crest-to-trough ~2.1? Height range ±1.05 => crest to trough 2.1. Fine. Maybe amplitudes 0.4,0.28,0.16,0.1 => ±0.94 => 1.88. Good.

Need normals from waves: compute derivative analytically in vertex shader, and fragment use approximate normals? Simplest: compute normal in vertex shader analytically from sum of sines: dh/dx, dh/dz. normal = normalize(vec3(-dhdx, 1, -dhdz)) before rotation? Plane geometry is rotated via matrix? Better create PlaneGeometry and rotate geometry itself with geometry.rotateX(-PI/2), so vertex positions are in world XZ plane with y=0. Then displace y. Normal computed in object space = world space since mesh no rotation. Good.

ShaderMaterial vertex:
uniforms uTime, wave arrays maybe constants in shader. Hardcode same constants as JS. Need careful match.

We'll define a helper in GLSL:
#define NUM_WAVES 4
const vec2 dirs[NUM_WAVES] = ... can't const arrays of vec2 in GLSL ES 1.00? Three uses GLSL ES 1.00 for WebGL2? Actually ShaderMaterial defaults glslVersion null => GLSL ES 1.00 with WebGL2 compatibility? Three injects. Using const arrays might be problematic. Simpler unroll waves as functions.

Define wave(vec2 p, vec2 dir, float wavelength, float amp, float speed, float phase, float t) returning height and derivatives? For derivative: k = 6.283185/wavelength; arg = k*dot(dir,p) - speed*k*t + phase; h = amp*sin(arg); dh/dp = amp*k*cos(arg)*dir. So derivative vector = amp*k*cos(arg)*dir.

In vertex shader compute:
float h = 0.0; vec2 grad = vec2(0.0);
h += waveH(p, dir1, ...); grad += waveGrad...
Then position.y += h.
normal = normalize(vec3(-grad.x, 1.0, -grad.y)); This is object space, since plane rotated geometry, normals in world.

But when using ShaderMaterial, default vertex shader has project etc. We write complete vertex shader including modelViewMatrix, projectionMatrix, position, normal, uv. Use varying.

Fragment water shading:
- vWorldPos, vNormal.
- Base colors deep and shallow mixed by wave height/fresnel? Use fresnel = pow(1-dot(viewDir, normal), 3). reflect sky color approximate gradient based on direction. Specular sun using Blinn-Phong.
- Sun direction uniform. Sky color gradient.
- Foam: near crests (h > threshold) and near shore (distance from island center? shoreline radius ~? island is around origin radius ~20). Foam near shore where water shallow: distance to origin in [15, 28] and height? Add a bit.
- Need fog matching scene fog. ShaderMaterial doesn't automatically fog unless we implement. Add fog manually using camera distance and fog color? Scene fog is Fog maybe. Use uniform fogColor, fogNear/fogFar? We'll use THREE.Fog and manual linear fog in fragment. But ocean material is ShaderMaterial, fog property? ShaderMaterial can have fog: true? Actually with custom shader you must include fog chunks. Simpler manual fog. Use same values in JS.

Ocean vertex shader: varying vWorldPosition = (modelMatrix * vec4(transformed,1)).xyz; since geometry in world? Mesh at origin, modelMatrix identity likely, but okay.

Fragment:
uniform vec3 uSunDir; uniform vec3 uSunColor; uniform float uTime; uniform vec3 uDeepColor, uShallowColor, uSkyTop, uSkyHorizon; uniform vec3 uFogColor; uniform float uFogNear, uFogFar; uniform vec3 uIslandCenter? Actually island at origin, shore radius. Foam near shore: use radial distance from origin.

Compute:
vec3 N = normalize(vNormal);
vec3 V = normalize(cameraPosition - vWorldPosition); cameraPosition available in shader? In ShaderMaterial, cameraPosition uniform is automatically provided? In three, `cameraPosition` is a built-in uniform for ShaderMaterial? I think yes, three injects `uniform vec3 cameraPosition;` in common uniforms? Actually ShaderMaterial gets uniforms including cameraPosition? Three's WebGLProgram prepends `uniform vec3 cameraPosition;`? It does for standard materials; for ShaderMaterial, I think `cameraPosition` is available as a uniform automatically? Hmm. Three always includes `uniform vec3 cameraPosition;` in the prefix? Let me recall: In WebGLProgram, the fragment shader prefix includes `uniform mat4 viewMatrix; uniform vec3 cameraPosition; uniform bool isOrthographic;`? Yes for ShaderMaterial? Three includes in prefix for all shaders: "uniform mat4 viewMatrix; uniform vec3 cameraPosition; uniform bool isOrthographic;" I believe yes. To be safe, add our own uniform uCameraPos updated each frame. But then duplicate name no. Use custom uniform uCameraPos. Simpler.

View dir = normalize(uCameraPos - vWorldPos).

Fresnel: float fres = pow(1.0 - max(dot(N, V), 0.0), 4.0); maybe clamp. Sky reflection color: mix horizon and top by reflected ray y? R = reflect(-V,N), skyCol = mix(horizon, top, clamp(R.y,0,1)). Add sun reflection. Specular: H = normalize(V + sunDir? Actually light dir from surface to sun = -uSunDir? Define uSunDir as direction from scene toward sun, e.g. vec3(0.4,0.6,0.3). Light direction for lambert is sunDir. Specular: reflect(-sunDir, N)? Use dot(N, normalize(sunDir+V)). spec = pow(max(dot(N, normalize(uSunDir + V)),0), 120)*sunIntensity.
Base water color mix deep/shallow: shallow near crest? mix based on height and near shore: shallowFactor = smoothstep(-0.5, 1.0, vHeight) * 0.5 + shore factor. We'll vary vWaterHeight.

Foam: crest foam = smoothstep(0.55, 0.95, vHeight) * something with noise-ish sin. Shore foam: radial distance d = length(vWorldPos.xz); island shore maybe radius ~18-24. foam near shore: smoothstep(22,16,d)*? Need island radius. Let's design island radius ~20 for water shore, with beach. Island height profile.

Island: procedural geometry. We can generate a disc of radius ~24 with height function. Center origin. Peak 10. Use radial height: h = peak * exp(-(r/ r0)^2) maybe plus noise. At center h=12, at r=20 h~1.5, at r=24 h~0. Use a mesh of e.g. 128x128 segments over 48x48 square? Use PlaneGeometry(48,48,120,120) rotated, with vertex positions y = height(x,z). But plane square corners radius 34 maybe. Better use custom radial disc geometry: CircleGeometry? Need vertex colors. Could use PlaneGeometry 50x50 with 100x100 segments, and height function based on radial; outside radius > 25 set height below water (-3) to hide? But ocean visible, island extends below. It can be a square grid 50x50 with height function that falls to 0 at radius 24 and negative outside. That's fine, but shadow receiving. Vertex colors sandy near water, grass higher, rock peak. Use MeshStandardMaterial with vertexColors true, flatShading? Smooth normals from geometry. Use MeshStandardMaterial roughness 0.9.

But need "procedural island centered on origin: about 30 to 50 units across, peak 5 to 15". Use island radius ~22 => 44 across. height function:

function islandHeight(x,z): number {
 const r = Math.sqrt(x*x+z*z);
 if r > 26 return -2 maybe; 
 const peak = 11;
 const core = peak * Math.exp(-Math.pow(r/11, 2)) - 1.5? At r=0: 11-? want peak ~11. Let h = peak * exp(-(r/12)^2) + 0.5*sin(x*0.5)*... but at r=22 exp(-3.36)=0.034*11=0.37. Need beach around r=20 h~0.3. Good. Add noise: 0.6 * sin(x*0.7)*cos(z*0.6)*exp(-r/20)? Peak could shift. Need sloping into sea. For r>26, set -3 (underwater). Since island mesh is a square 56x56 maybe; under sea areas hidden by ocean (water opaque-ish). But ocean is semi-transparent? We'll make opaque water, so okay. But island edges below water will be hidden by ocean if ocean rendered? Depth: ocean at y displaced; island below y 0 hidden by water? Water is opaque, yes, but if island below water it will be occluded. Good.

However, island is on top of water; at shoreline height near 0. Ocean wave height ±1 means water may cover beach. Fine.

Island vertex color based on height and maybe slope:
if h < 0.4 => sand color (0.85,0.72,0.48)
else if h < 4 => grass (0.18,0.45,0.15) mixed with sand
else rock (0.35,0.32,0.28)
Add some variation.

Need palm trees: at least 5. trunk curved: use CatmullRomCurve3 and TubeGeometry or a custom curve tube. Leaves all in one InstancedMesh with >=30 instances. Need each leaf as a geometry. Could use a PlaneGeometry or custom leaf shape (curved). Leaf instance matrix positioned/oriented at crown of palms, swayed every frame. Need trunk meshes (not instanced leaves). Each palm Group with trunk and maybe coconut? But leaves one InstancedMesh global.

We need expose __leaves as InstancedMesh. Also __island. Palm trunks are separate meshes added to scene or island group. Need 5 palm trees on island. Place at coordinates on island with height from islandHeight. Use radial positions e.g. r=8..14. Build trunk as TubeGeometry along curve. Also maybe palm crown center at top of trunk.

Leaf instancing: create geometry: a long tapered leaf shape. Use custom BufferGeometry of a leaf in local coords: extends along +Z (or +X) length ~2.5, width .4, slight upward curve. Simpler: PlaneGeometry(0.5, 2.4) shifted? For instanced leaves, each leaf as a plane, double-sided material, with leaf color. But looks flat; we can make custom leaf geometry with vertices along length and width taper and a slight curve in y. Let's create custom geometry:

Leaf local: length L=2.4 along +Z from base at z=0; width w(z) = 0.35 * sin(pi * t)? With y curve = 0.3*t^2 maybe downward? Actually palm leaves radiate outward, curving down. Let's define vertices at segments: for i 0..6, t=i/6, z = t*L, y = 0.35*t*t - 0.2*t? Hmm. Let's make leaf droops: y = -0.6 * t*t + 0.25*t (rises then droops). width = 0.35 * sin(pi * t) * (1-t*0.3). Create two vertices per segment at ±width/2 in X, plus a center rib? Could create a triangle strip via BufferGeometry with indices. But instanced planes easier. Let's do custom geometry with 7 segments × 3 vertices (center rib + edges) to form 2 triangles per segment. Or simpler create PlaneGeometry(0.5, 2.4, 1, 6) and modify vertex positions? PlaneGeometry lies in XY, length along Y. We can rotate geometry so leaf extends along +Z, and bend. But if instanced, each instance matrix can orient. Need leaf shape.

Maybe use a custom BufferGeometry function createLeafGeometry(): positions array for a strip: for each segment i, center and left/right edges. Normals? computeVertexNormals. Material MeshStandardMaterial side DoubleSide color green. Instance matrices orient leaf along some direction.

Palms: For each palm, trunk from base (x, islandHeight, z) curving upward and sideways ~4-6 units height. Crown at top. Generate 7 leaves per palm × 7 palms = 49 instances. At least 30. Use 6 palms × 8 leaves = 48. Good.

Instanced leaves: each instance has base position at crown, orientation from azimuth angle around Y plus tilt. Need sway in wind by updating matrices every frame. Compute base matrix per leaf: position = crownPos, rotation = quaternion from Euler(tilt, azimuth, 0?) plus maybe scale. Then apply sway: rotate about base? If we just rotate the whole leaf about its origin, leaves pivot at crown. The leaf geometry starts at origin extends outward. So instance matrix = T(crown) * R(sway) * R(base orientation). Use Object3D dummy to compose. Each frame update with time.

Need leaves cast shadow? "Its meshes cast shadows" boat. Leaves can cast shadow too. InstanceMesh castShadow true, receiveShadow maybe.

Boat: Group at (12,0,14). Build hull from primitives: hull maybe a box or shape. Could use a simple boat shape: hull using CylinderGeometry? Use BoxGeometry scaled? Better build with shapes:
- hull: a stretched box with tapered bow? Use BufferGeometry custom? Requirement primitives, at least 3 meshes. Use BoxGeometry for hull and cabin, Cylinder for mast, Plane for sail. We can make hull from a few boxes and a cone? Boat about 4 units long.
Let's make:
hull: BoxGeometry(1.8, 0.8, 4.2) with maybe tapered? A box looks blocky. Use a custom "boat hull" from ExtrudeGeometry? Not primitive? Primitives okay. Maybe use CapsuleGeometry? Use SphereGeometry scaled? Hmm.

Boat realism matters. We can create hull with a custom BufferGeometry using lathe/extrude but requirement "built from primitives (hull, deck or cabin, mast and sail; at least 3 meshes)". We can use primitives: hull as a box with bevel? Use Shape + ExtrudeGeometry is not primitive but allowed? They say built from primitives; probably okay to use primitives plus geometry. Better use a hull from a CylinderGeometry turned sideways? A boat hull can be a stretched half-cylinder. Use CylinderGeometry(radius, radius, length, 16, 1, false, ...)? Actually create hull using SphereGeometry scaled (1.2,0.6,2.2) and cut? Sphere full would look like an egg. Use BoxGeometry and a bow cone.

Simplest visually decent: hull as BoxGeometry(1.6,0.7,3.8) plus a bow wedge from ConeGeometry? Cone with 4 sides? Add deck as BoxGeometry(1.4,0.1,3.4) on top, cabin as BoxGeometry(0.9,0.6,1.1), mast as CylinderGeometry(0.05,0.06,3.5), sail as PlaneGeometry(1.2,2.5) shaped? Plane is fine. Plus maybe boom. Use a group.

Need "about 4 units long": hull length 4.2. Floating at (12,0,14), within 25 units. Drift slowly: x,z oscillate small amplitude. But exposure boat position. Each frame compute wave height at boat x,z. Constant offset: hull center y offset maybe 0.55 (so hull bottom at y-0.35 floats). We'll set boat.position.y = h + 0.55. Pitch/roll from slopes.

Pitch and roll: sample heightAt front/back and left/right. For boat group: local axes: boat length along Z? We'll align hull length along Z. Forward = +Z. pitch about X using slope along z: front (z+2), back (z-2). pitch = atan2(hFront - hBack, 4) with sign? If front higher, boat pitches nose up: rotation.x = -atan2(dh, 4)? Need orientation. Three.js rotation.x positive rotates +Z toward -Y? Rotation around X: positive angle rotates Y toward Z? Let's derive: RotX(θ): y' = y cosθ - z sinθ; z' = y sinθ + z cosθ. A vector +Z (0,0,1) becomes (0, -sinθ, cosθ). So positive θ tilts +Z downward (nose down). If front height > back, nose should be up, so rotation.x = -atan2(dh, 4). Good.

Roll about Z: side left? Local X. RotZ(θ): +X vector becomes (cosθ, sinθ,0). Positive θ lifts +X side? Actually +X y = sinθ -> up. If right side (x+1.5) higher, boat should tilt right side up: rotation.z = atan2(hRight-hLeft, 3)? Since positive rotation.z lifts +X side. Good.

Apply rotations plus drift. Need group. Boat position x,z drift slowly: x = 12 + sin(t*0.05)*2? z=14 + cos(t*0.04)*2. Keep within 25. Fine.

Need boat maybe bob with heave based on average height. Use average of 5 samples including center. Good.

Sky: Use Sky addon. Need import { Sky } from 'three/addons/objects/Sky.js'; It uses ShaderMaterial and sun. Then set sun position via sky.material.uniforms['sunPosition'].value. Need matching DirectionalLight. We'll choose sun direction. Sky addon typically: sky.material.uniforms['turbidity'] etc. Set sun direction vector normalized maybe (0.4,0.35,0.2)? Need visible sun. Set light position = sunDir * 100. directional light target at origin. But shadow camera cover island and boat. boat at (12,14) radius ~25. island radius 24. Use light target at (0,0,0) maybe shadow camera left/right ±40, top/bottom ±40, near/far 0.5..200. Position light at sunDir * e.g. 100. DirectionalLight casts shadow.

Sky addon is big; fine. Need set Sky.scale maybe 10000. Add to scene.

Fog: scene.fog = new THREE.Fog( horizonColor, 40, 250 ). But ocean radius 400, sky. Fog should blend far ocean into horizon. Ocean is 400x400 centered, corners at 282. Camera at (35,35) sees. Fog near 60, far 280 maybe. But island at origin no fog at distance 50. Fine. Use fog color matching horizon (e.g. 0xcfe8f5). Ocean shader manual fog must use same near/far and color. The ocean's own ShaderMaterial doesn't get scene fog automatically. We'll implement.

Renderer: antialias, shadowMap enabled, type PCFSoftShadowMap. toneMapping = ACESFilmicToneMapping, toneMappingExposure maybe 1.0, outputColorSpace = SRGBColorSpace. Maybe set pixelRatio min(devicePixelRatio,2) to keep performance.

Camera at exactly (35,12,35), lookAt(0,2,0). Need camera aspect on resize. Use OrbitControls? Optional; can skip to keep exact view. Just camera.lookAt. No controls.

Ocean geometry: PlaneGeometry(400,400,200,200) => 200x200 <=256. RotateX(-π/2). ShaderMaterial with vertices. Need position y computed from waves. Need ensure ocean wave heightAt matches shader exactly. JS function implements same sum.

Wave definitions:
const WAVES = [
 {dir: normalize(1,0.25), wavelength: 22, amplitude: 0.45, speed: 6.0, phase: 0.0},
 {dir: normalize(0.3,1.0), wavelength: 13, amplitude: 0.30, speed: 4.5, phase: 1.7},
 {dir: normalize(-0.7,0.6), wavelength: 7.5, amplitude: 0.18, speed: 3.2, phase: 3.2},
 {dir: normalize(0.9,-0.4), wavelength: 4.5, amplitude: 0.10, speed: 2.4, phase: 5.1},
];
Sum amplitudes 1.03. Height range ±1.03. Crest-to-trough 2.06. Good.

heightAt(x,z,t):
sum amp * sin(k * (dir.x*x + dir.z*z) - speed*k*t + phase). Use speed*k angular frequency. Good.

Shader needs same. Hardcode wave params. To avoid mismatch, generate shader string from WAVES array in TS. That's elegant: create vertex shader string with wave constants inserted. Then JS uses WAVES. Need careful GLSL formatting.

Build function:
function buildOceanVertexShader(): string {
 const waveLines = WAVES.map((w,i)=>`    h += ${w.amplitude.toFixed(6)} * sin(${k} * dot(vec2(${dir.x}, ${dir.z}), p) - ${omega} * uTime + ${phase});` etc). But need gradient too. We can compute using helper function maybe.

Simpler generate per wave:
```
vec2 d1 = vec2(...);
float k1 = ...;
float a1 = ...;
float w1 = ...;
float ph1 = ...;
float arg1 = k1 * dot(d1, p) - w1 * uTime + ph1;
h += a1 * sin(arg1);
grad += a1 * k1 * cos(arg1) * d1;
```
For four waves. Generate string.

Note uTime should be wave time in seconds. We'll use elapsed time from clock. Expose time() returns current waveTime. Update uniform each frame.

Vertex shader full:
```
uniform float uTime;
uniform float uWaveScale; // maybe 1
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
varying vec2 vUv;

void main() {
  vec3 pos = position;
  vec2 p = pos.xz; // after geometry rotation, position has x,z and y=0
  float h = 0.0;
  vec2 grad = vec2(0.0);
  ... waves ...
  pos.y += h;
  vec3 n = normalize(vec3(-grad.x, 1.0, -grad.y));
  vec4 world = modelMatrix * vec4(pos, 1.0);
  vWorldPos = world.xyz;
  vNormal = normalize(mat3(modelMatrix) * n);
  vHeight = h;
  vUv = uv;
  gl_Position = projectionMatrix * viewMatrix * world;
}
```
Wait ShaderMaterial automatically has modelViewMatrix? Use projectionMatrix * viewMatrix * world. viewMatrix available. Good. `normal` attribute? not needed.

But geometry rotated: position.xz after rotateX(-π/2): original plane in XY, z=0. Rotating -90 about X maps (x,y,0) -> (x, 0, -y)? Let's check rotation -90: y' = y cos(-90) - z sin(-90)=0; z' = y sin(-90)+z cos= -y. So plane spans x,z. position.y=0. Good.

Fragment shader:
```
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uHorizonColor;
uniform vec3 uFogColor;
uniform float uFogNear, uFogFar;
uniform vec3 uCameraPos;
uniform float uTime;
varying ...
void main() {
 vec3 N = normalize(vNormal);
 vec3 V = normalize(uCameraPos - vWorldPos);
 float fresnel = pow(1.0 - clamp(dot(N,V),0.0,1.0), 4.0);
 vec3 R = reflect(-V,N);
 // sky reflection
 float skyMix = clamp(R.y*1.5+0.3,0.0,1.0);
 vec3 skyRef = mix(uHorizonColor, uSkyColor, skyMix);
 // shallow factor
 float crest = smoothstep(-0.1, 1.0, vHeight);
 float shore = 1.0 - smoothstep(14.0, 26.0, length(vWorldPos.xz));
 // But island radius ~24; shoreline ~22. shore foam maybe 0..1 at r<26. use shoreFactor = smoothstep(26.0, 18.0, d)? smoothstep(edge0,edge1,x) with edge0>edge1 undefined? GLSL smoothstep requires edge0<edge1? It works if reversed? Spec undefined. Use 1.0 - smoothstep(18.0,26.0,d). So shore = 1-smoothstep(18,26,d) maybe high inside island; but water only outside island. Actually at r=24, shore= (26-24)/8=0.25. Fine. But water is overlapped by island at r<24; visible water starts around 22. Use shore foam near d 20-27.
 float shallowMix = clamp(crest*0.6 + shore*0.4, 0.0, 1.0);
 vec3 waterBase = mix(uDeepColor, uShallowColor, shallowMix*0.5);
 // diffuse sun
 float ndl = max(dot(N, uSunDir), 0.0);
 // specular
 vec3 H = normalize(uSunDir + V);
 float spec = pow(max(dot(N,H),0.0), 180.0) * 1.6;
 // foam
 float foamCrest = smoothstep(0.55, 1.2, vHeight) * 0.5;
 float foamShore = smoothstep(0.35,0.8, shore?) * something.
 vec3 col = waterBase * (0.7 + 0.5*ndl) + skyRef * fresnel * 0.7 + uSunColor * spec;
 // foam white
 col = mix(col, vec3(0.9,0.95,1.0), clamp(foam,0,1)*0.5);
 // fog
 float dist = length(uCameraPos - vWorldPos);
 float fogFactor = smoothstep(uFogNear, uFogFar, dist);
 col = mix(col, uFogColor, fogFactor);
 gl_FragColor = vec4(col,1.0);
}
```
Need tone mapping handled by renderer for built-in materials, but for ShaderMaterial, tone mapping chunks not automatically applied? In Three, ShaderMaterial's fragment shader may have tone mapping applied? Actually renderer applies tone mapping in shaders via included tonemapping_fragment chunk for built-in materials. For custom ShaderMaterial, you must include. Could include:
```
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
These chunks work if `toneMapping` enabled. Three injects `#define TONE_MAPPING` etc? For ShaderMaterial, you can include chunks? The prefix includes common uniforms and defines. I think including `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` in fragment shader after gl_FragColor output works (three replaces includes). But do we need set `gl_FragColor` then include. Yes. However these chunks may not be available? They are part of ShaderChunk. Three's include resolver works in ShaderMaterial? Yes, `resolveIncludes` runs for all shaders. It expects `gl_FragColor` etc. Could add:
```
gl_FragColor = vec4(col, 1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
This should tone map and encode. Need ensure no duplicate. Fine. Actually for custom ShaderMaterial, renderer's shader prefix includes tone mapping functions and colorspace functions? The chunks contain calls to `toneMapping(gl_FragColor.rgb)` and `linearToOutputTexel`. These functions are defined in the prefix if toneMapping enabled. I think yes. Use it. Or simply not include and colors look off; better include.

But if tone mapping functions not defined for ShaderMaterial? Three's WebGLProgram always builds prefix with tone mapping functions? Let me recall WebGLProgram prefixFragment includes:
```
uniform mat4 viewMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
#define TONE_MAPPING
...
```
Actually tone mapping function is included via `getToneMappingFunction`. For ShaderMaterial, `parameters.toneMapping` is set to renderer.toneMapping if material.toneMapped (default true). So yes. colorspace function similarly. So include chunks.

Need uniforms setup. For ShaderMaterial, cameraPosition built-in maybe. We'll use uCameraPos uniform to avoid uncertainty. But could conflict? no.

Sun direction: Sun is a directional light from direction vector. Define SUN_DIR = normalize(new THREE.Vector3(0.35, 0.55, 0.25))? Actually sky addon sunPosition is a vector indicating sun position. DirectionalLight position = SUN_DIR * 120. Light shines from that direction toward target. In shader, uSunDir is direction from surface to sun = normalized light position (same SUN_DIR). Good.

Sky addon set: 
```
const sky = new Sky();
sky.scale.setScalar(10000);
const skyUniforms = sky.material.uniforms;
skyUniforms['turbidity'].value = 8;
skyUniforms['rayleigh'].value = 2;
skyUniforms['mieCoefficient'].value = 0.005;
skyUniforms['mieDirectionalG'].value = 0.8;
skyUniforms['sunPosition'].value.copy(SUN_DIR);
scene.add(sky);
```
Need Sky material uniforms typed? `sky.material.uniforms['turbidity']` etc. TS strict: sky.material is ShaderMaterial, uniforms object type { [uniform: string]: IUniform }. Access returns IUniform. `.value` any. Fine.

But Sky addon maybe requires sunPosition and renders sky. It's huge scale 10000, camera far maybe 10000? Camera default far 2000? Need set far > 10000? Sky dome scale 10000 may be clipped if camera far 2000. Better set sky.scale.setScalar(450000)? Sky addon examples scale 10000. Camera far 2000 would clip. Use camera far 50000? Depth precision with far 50000 okay? We can set far 20000 and sky scale 10000. Ocean 400, island. Camera far 20000. Fine.

Fog: scene.fog = new THREE.Fog(0xbfdcf0, 60, 260). But sky is rendered, fog doesn't affect sky because Sky material fog false. Good.

Lighting: DirectionalLight color 0xfff4e0, intensity 2.5? With ACES. Hemisphere light sky 0x9fc8ff ground 0x3a5a40 intensity 0.7. Ambient slight.

Need shadows: sun castShadow true; shadow.mapSize.set(2048,2048); shadow.camera left=-45,right=45,top=45,bottom=-45,near=1,far=250; update. Position = SUN_DIR.clone().multiplyScalar(100). target at (0,0,0). Add target to scene? The directional light.target must be added to scene if moving; default target at origin maybe works but better add. `sun.target.position.set(0,0,0); scene.add(sun.target);` DirectionalLight shadow camera covers. Boat at (12,14) and island radius 24 so ±45 good. Need light matrix update: sun.position.set(...); sun.target.updateMatrixWorld() maybe. DirectionalLight target matrixWorld update can be done automatically in render. Fine.

Boat shadows: all boat meshes castShadow and receiveShadow. Need at least 3 meshes. Group as __boat. Group itself in scene.

Boat construction:
Use meshes:
- hull: BoxGeometry(1.6,0.6,4.0) maybe brown wood. Position y=0.0? Group origin at waterline. The hull bottom should be at y=-0.3 maybe. Let's design group local coordinates relative to waterline y=0 at hull center. Hull center y=0.0, height 0.6 => bottom -0.3 top 0.3. Then deck at y=0.32. Constant offset when placing group: y = height + 0.35? If hull bottom at group y -0.3, then bottom world = groupY -0.3. To float bottom slightly submerged: groupY = waveHeight + 0.15? Then bottom at wave -0.15 (submerged), top at wave+0.45. Good. Use offset 0.25 maybe. Boat group position y = hAvg + 0.25. Hull bottom at hAvg - 0.05. Fine.

But Group y also affected by rotation pivot; rotation around group origin at waterline okay.

Hull geometry maybe a scaled sphere: Use `new THREE.CapsuleGeometry(0.7, 2.6, 4, 8)` rotated? Capsule has rounded ends, length 2.6 + 1.4 = 4.0. It is a capsule along Y by default. Rotate X? CapsuleGeometry axis Y. To make a hull along Z: rotateX(Math.PI/2) makes axis along Z. Radius 0.7 gives width 1.4, height 1.4 too round. Scale y 0.45 => vertical 0.63, width 1.4. That makes elongated ellipsoid boat hull with rounded ends. Better than box. But "primitives" okay. Use CapsuleGeometry(0.75, 2.6, 6, 16) => total length 4.1. RotateX(π/2). Scale(1, 0.55, 1)? After rotation, geometry's local y? Let's create mesh with geometry capsule rotated X π/2, then mesh.scale.set(1,0.55,1) maybe flatten in y. Capsule radius 0.75 => width 1.5, height 1.5 before scale; scale y 0.55 => height 0.825. Hull center at y=0. Maybe top at 0.41. Fine. But capsule is closed full ellipsoid, not open boat. Add deck/cabin on top.

Could add a bowsprit and mast. Use hull color dark brown. Add deck as a flattened box on top at y=0.4, size (1.2,0.12,3.0) with lighter wood. Cabin box (0.8,0.5,1.0) at y=0.7 z=-1.0? mast at z=0.2? Sail plane.

Sail as PlaneGeometry(1.4, 2.2, 8,8) with curved vertices? Plane vertical. Make sail with DoubleSide white material. Position mast at z=0.3? Put mast center at y=1.9? Mast cylinder height 3.2 from deck y=0.4 to 3.6. Group local mast position y=2.1. Sail attached to right of mast, plane in XY? PlaneGeometry lies XY, extends x,y. We want sail along vertical y and x horizontal? A sail plane in X-Y plane facing along z. Place at x=0.1? Actually mast at center x=0, y. Sail extends from mast to leeward, e.g. x from 0 to 1.4? Use plane width 1.4 along x, height 2.3 along y. Position at x=0.7, y=2.2, z=0.05. Rotation slight. But if plane is in XY plane with normal +Z, boat forward +Z, sail perpendicular to boat? Real sail plane aligned with boat length (normal sideways X). Sail should span along z and y, not x. So rotate plane around Y by 90°: geometry plane XY, rotateY(π/2) makes it YZ plane, normal +X. Good. Then position x=0, z maybe 0.5? Width along z? Plane width 1.6 along original x becomes along z after rotateY; height along y. Good. Place sail center at z=0.5? Mast at z=0.0? Sail should be behind mast? Let's set mast at z=0.2, sail centered z=0.5? Hmm. Maybe simpler: sail plane rotated Y 90°, width 1.6, height 2.2, at (0, 2.2, 0.9). Mast at z=0.2. Sail extends from z=0.1 to 1.7. Fine.

Add a small flag? optional.

Boat group with hull, deck, cabin, mast, sail, maybe boom = 5 meshes.

Need boat rotation and position. The boat is at (12,14) but group position includes x,z drift. For slope sampling, use boat's x,z. `heightAt(x, z, waveTime)` for front/back with direction? Since boat rotated, use local +Z world? We can approximate world axes because boat yaw maybe fixed? Could include yaw slowly? The boat may drift slowly; no rotation yaw maybe. Simple. We can compute front/back in world z and left/right in world x. Works.

Need ensure boat within 25 units of origin. x=12+sin*? amplitude 1.5, z=14+cos*1.5 => radius sqrt(13.5^2+15.5^2)=20.6 <25. Good.

Need heightAt JS time uses wave time from clock. Update waveTime = elapsed. But clock elapsed? Use `const t = clock.getElapsedTime()`. In animation loop, delta provided. Requirement motion uses delta/elapsed not frame counts. Use elapsed.

Testing may call `__ocean.time()` and compare. Must return shader's current wave time. We update uniform each frame. `heightAt(x,z,t)` should use passed t. `time()` returns waveTime. Good. Need `__ocean` object with methods. Define:
```
const oceanApi = {
 heightAt: (x,z,t)=>computeWaveHeight(x,z,t),
 time: ()=>waveTime,
};
(window as any).__ocean = oceanApi;
```
But waveTime variable declared. Fine.

Need expose after scene creation. __ready after first frame rendered. Use flag firstFrame and set in animation loop after renderer.render. But setAnimationLoop calls. Add:
```
let ready = false;
renderer.setAnimationLoop(() => {
 const dt = clock.getDelta();
 const t = clock.getElapsedTime(); // but getDelta also updates oldTime; getElapsedTime uses elapsedTime? Calling getDelta then getElapsedTime maybe okay? getDelta updates oldTime and elapsedTime; getElapsedTime returns elapsedTime. Better use `clock.getDelta()` and accumulate waveTime += dt`? Requirement delta/elapsed. Use `const dt = clock.getDelta(); waveTime += dt;` But initial waveTime 0. This matches. Or `const t = clock.getElapsedTime()` each frame; that's elapsed. Use `const elapsed = clock.getElapsedTime()` only. No need delta. Fine.
...
renderer.render(scene,camera);
if (!ready) { (window as any).__ready = true; ready = true; }
});
```
Need waveTime updated before using heightAt and uniforms.

Need maybe animate boat drift. Use waveTime.

Ocean shader uniform uTime.value = waveTime.

Palm leaves sway update every frame. Need store base data. Create instanced mesh. For each instance, base position and rotation. Each frame compose matrix with sway. Use dummy Object3D and `dummy.position.copy(...)`, `dummy.quaternion...`, `dummy.scale.setScalar(...)`. But sway rotation around crown. If we rotate entire leaf matrix about origin? Instance matrix maps leaf local origin to crown; rotation rotates leaf around crown. Good.

We need compute leaf base orientation. For leaf geometry, extends along +Z local. At crown, leaf direction outward with azimuth and tilt. Base orientation = quaternion from Euler? Let's define leaf local +Z points outward and droops naturally via geometry curve. To point outward horizontally in direction azimuth, rotate around Y by azimuth. To tilt upward/downward: rotate around X by tilt? Since leaf extends +Z, RotX(θ) tilts +Z downward for positive θ? Earlier +Z rotated by RotX positive -> y = -sinθ. So positive X angle tilts leaf downward. We want leaves to radiate slightly upward at base then droop by geometry. Use tilt = -0.35 (upward) maybe. So quaternion = qYaw(yaw) * qTiltX(-0.25). Need use Euler with order 'YXZ'? `new THREE.Euler(tilt, yaw, 0, 'YXZ')`. In YXZ, yaw applied around Y then tilt around X. Good. But a leaf can also have roll. Use order 'YXZ'.

Sway: wind time varying. Add sway angle around Y and X: quaternion multiply. Use dummy.rotation.set(baseTilt + swayX, baseYaw + swayY, baseRoll + swayZ). Since rotation order default XYZ, not same. Better compose:
```
const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(baseTilt, baseYaw, baseRoll, 'YXZ'));
const sway = new THREE.Quaternion().setFromEuler(new THREE.Euler(swayX, swayY, swayZ, 'YXZ'));
dummy.quaternion.copy(q).multiply(sway); // sway applied in local? 
```
Multiplication applies sway after base; okay.

Alternatively use dummy.rotation.set? Fine.

Need leaf instances count 48. Geometry custom.

Let's design leaf geometry:
Function createLeafGeometry(): THREE.BufferGeometry.
Local coords: starts at (0,0,0), extends along +Z length ~2.2. Width along X. Droop in y: y(t) = 0.5*t - 1.0*t*t? At t=1, y=-0.5. This creates arc up then down. Use 8 segments. Width: w(t)=0.38*sin(π t)^0.7? At base width 0, tip 0. For better shape, width = 0.4 * Math.sin(Math.PI*t) maybe. Each segment: center vertex at (0, y, z), left at (-w/2, y-0.05, z), right at (+w/2, y-0.05,z). Indices form triangles: for each segment i between i and i+1, triangles center_i,left_i,center_i+1? Might be overkill. Simpler create two triangles per segment plus center rib? Let's create vertices [center,left,right] per segment. Indices:
for i=0..segments-1:
 base = i*3; next=(i+1)*3;
 // left half: center_i, left_i, left_next; center_i, left_next, center_next
 // right half: center_i, center_next, right_next; center_i, right_next, right_i
Need orientation and compute normals. DoubleSide material so okay.
Positions with z from 0 to L* t. y curve. At t=0 width 0, at tip width 0.

Compute normals via geometry.computeVertexNormals(). Fine.

Material leaf: MeshStandardMaterial color 0x2f8a3a, roughness .8, side DoubleSide, maybe emissive? No. Instance leaves cast shadows.

Palms: Need trunk curved. Use CatmullRomCurve3 points. Build TubeGeometry(curve, 20, 0.16, 6, false). Tube radius maybe taper? TubeGeometry constant radius. Could make trunk from multiple cylinders? Requirement not all palms leaves? We can use TubeGeometry. For realism taper maybe use CylinderGeometry segments? But okay. Trunk brown. Add crown? Maybe a small sphere at top (coconut cluster) optional.

Place palms:
Choose positions on island. Need islandHeight at positions. Ensure on land (r<18) and enough height. Use list:
[ {x: -8,z: 2, h?...}, {x: 6,z: -6}, {x: -3,z: 9}, {x: 10,z: 7}, {x: -11,z: -8}, {x: 2,z: -12}, {x: -6,z: -4}? ] 7 palms. Need avoid center peak? Fine. Trunk height 4-6. Base y = islandHeight(x,z). Crown at top curve.

But if island height function includes noise, call islandHeight. Build curve: start at (x, hBase, z), curves upward with a lean. Use points:
p0 = (x, hBase, z)
p1 = (x + leanX*0.2, hBase+2, z + leanZ*0.2)
p2 = (x + leanX*0.5, hBase+4.2, z + leanZ*0.5)
p3 = (x + leanX, hBase+5.6, z + leanZ)
lean per palm random deterministic. Use small lean 0.8. Crown position = p3 maybe plus offset.

Trunk tube geometry along curve. But TubeGeometry points are absolute world coordinates; mesh position at origin. Good. Need trunk mesh castShadow, receiveShadow, add to scene. If trunk mesh geometry already world coords, no transform. Fine.

Leaves instanced: base position at crown (p3). But if trunk tube ends at p3. Leaves need attach at crown slightly below? Use crownPos. For each palm 7-8 leaves, azimuth around 2π. Use 7 palms × 8 = 56. Good.

Need ensure all leaves of all palms as ONE InstancedMesh. Yes.

But leaves with base at crown and extending outward horizontally. Need crown maybe at trunk top. Use per palm crown point.

Need update instance matrices every frame. Use `leaves.instanceMatrix.needsUpdate = true;` and maybe `leaves.computeBoundingSphere()`? InstancedMesh frustum culling might cull if bounding sphere not correct. The instances are spread. InstancedMesh has boundingSphere maybe computed from base positions? For InstancedMesh, raycast? Frustum culling uses geometry bounding sphere? It may use instanceMatrix? Three's InstancedMesh.computeBoundingSphere considers matrices? If we update matrices, may need set `leaves.frustumCulled = false` to avoid culling incorrectly. Simpler set frustumCulled = false. Then always render. Good.

Need perhaps set `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage)`. Good.

Shadow camera: shadowMap size 2048. Directional shadow covers island and boat. Boat at (12,14) radius 25. Use left/right ±50, top/bottom ±50. Shadow near 1 far 300. Light position sunDir*120. Directional light target origin. Should cover. But island maybe 24 radius. Fine.

Need "camera at exactly (35,12,35) looking at (0,2,0)". Use camera.position.set(35,12,35); camera.lookAt(0,2,0). On resize only aspect. Don't modify. Good.

Need renderer canvas append. `document.body.appendChild(renderer.domElement);` Set style margin 0, overflow hidden maybe via body style? We can set document.body.style.margin = '0'; overflow hidden. Fine.

Need import Sky path exactly `'three/addons/objects/Sky.js'`. TypeScript module resolution? In a browser environment tsc strict with module? It might complain cannot find module? The instruction says addons from three/addons. Assume declaration exists or environment. Need code compile. Potential issue: Sky.js types? If no @types, tsc may error "Could not find a declaration file". But prompt expects using. Fine.

Need TypeScript strict. Avoid implicit any. Type annotate. But three types are any? Need check.

Potential strict issues:
- `(window as any).__scene = scene;` okay.
- Functions parameters types.
- `document.body` non-null? In strict, document.body is HTMLElement. fine.
- `renderer.domElement` okay.
- `sky.material.uniforms` maybe ShaderMaterial. `.uniforms` type { [uniform: string]: IUniform<any> }. Access `.value` any. Fine.
- `const uniforms = oceanMaterial.uniforms; uniforms.uTime.value = waveTime;` uniforms type maybe Record<string, IUniform>. Access via dot property might be error? `uniforms.uTime` works if index signature? Type is `{ [uniform: string]: IUniform; }` so dot access allowed? TypeScript allows index signature dot access? Yes if string index signature, property access allowed? I think dot access on index signature not allowed? Actually `obj.foo` is allowed if index signature string? TS: property access via dot on type with string index signature? It may be allowed? It is allowed: type `{ [key: string]: number }`, `obj.foo` is number. Yes.
- `sky.material.uniforms['turbidity'].value = 8` fine.
- `THREE.Vector3` etc.

Need define wave data type. 
```
interface Wave { dirX:number; dirZ:number; wavelength:number; amplitude:number; speed:number; phase:number; }
```
Compute `k = 2*Math.PI / wavelength`, `omega = speed*k`? Wait if speed is phase speed, omega = speed * k. Yes. But shader uses `omega * uTime`. In JS compute same. Need precompute k, omega.

Function `waveHeightAt(x,z,t)` loops.

Need shader string generation. Need include values with decimal. Ensure GLSL numeric floats include decimal. Use `.toFixed(6)`. Generate:
```
function buildVertexShader(): string {
 let waves = '';
 for each w:
  const k=..., omega=...
  waves += `
  {
    vec2 d = vec2(${w.dirX.toFixed(6)}, ${w.dirZ.toFixed(6)});
    float arg = ${k.toFixed(6)} * dot(d, p) - ${omega.toFixed(6)} * uTime + ${w.phase.toFixed(6)};
    float s = sin(arg);
    float c = cos(arg);
    h += ${w.amplitude.toFixed(6)} * s;
    grad += ${w.amplitude.toFixed(6)} * ${k.toFixed(6)} * c * d;
  }
  `;
```
Then full string.
Need if `uTime` uniform. Yes.

Maybe include `uniform float uWaveHeightScale`? no.

Fragment shader constants. Need include fog uniforms and color.

Ocean material uniforms:
```
uTime: { value: 0 },
uSunDir: { value: SUN_DIR.clone() },
uSunColor: { value: new THREE.Color(0xfff2d0) },
uDeepColor: { value: new THREE.Color(0x123f4a) },
uShallowColor: { value: new THREE.Color(0x2b7f7a) },
uSkyColor: { value: new THREE.Color(0x9dc7ff) },
uHorizonColor: { value: new THREE.Color(0xcfe6ef) },
uFogColor: { value: new THREE.Color(0xcfe6ef) },
uFogNear: { value: 70 },
uFogFar: { value: 280 },
uCameraPos: { value: new THREE.Vector3() },
```
Need update camera pos each frame.

Important: The ocean is a huge plane at y displaced. Island at origin with radius ~24; water plane covers whole including under island? Since island mesh is opaque above water, water underneath not visible. But water plane is at y wave, may intersect island sides, causing water visible through beach? Fine.

Could ocean plane cover island? Island height > water at center, ocean plane y≈0; island mesh has vertices above, so ocean below; depth test hides ocean behind island? Ocean drawn at y wave, island extends above; island occludes. At shoreline water waves may overlap beach (beach h near 0.3, waves y up to 1, could cover sand). Realistic enough.

Need island receive shadows. `island.receiveShadow = true;` castShadow maybe true? It should receive. Could also cast shadow. Use castShadow true. But island is big and might cast onto water? Water shader doesn't receive shadows. Fine.

Need palm leaves sway update each frame. Use base data arrays:
```
interface LeafInstance { palmIndex:number; crown: THREE.Vector3; yaw:number; tilt:number; roll:number; scale:number; }
const leafData: LeafInstance[] = [];
```
For each palm and leaf index. Need generate deterministic pseudo-random. Use a seeded random function.

Need ensure wind sway update. Use `dummy.position.copy(data.crown)`, `dummy.rotation.set(data.tilt + sway..., data.yaw + ..., data.roll + ...)`. But rotation order matters. Using Euler default 'XYZ'. We can use quaternion composition:
```
const baseEuler = new THREE.Euler(data.tilt, data.yaw, data.roll, 'YXZ');
const baseQuat = new THREE.Quaternion().setFromEuler(baseEuler);
const swayEuler = new THREE.Euler(swayX, swayY, swayZ, 'YXZ');
const swayQuat = new THREE.Quaternion().setFromEuler(swayEuler);
dummy.quaternion.copy(baseQuat).multiply(swayQuat);
dummy.updateMatrix();
leaves.setMatrixAt(i, dummy.matrix);
```
Need allocate quaternions and Euler once outside loop to avoid GC. But can allocate per frame? 56 leaves; fine but better preallocate. Use `const dummy = new THREE.Object3D(); const baseQuat = new THREE.Quaternion(); ...`.

Sway values:
```
const wind = waveTime;
const swayX = Math.sin(wind*1.7 + data.phase)*0.08 + Math.sin(wind*0.9+data.phase*2)*0.04;
const swayY = Math.cos(wind*1.3 + data.phase)*0.06;
const swayZ = Math.sin(wind*2.1 + data.phase*0.7)*0.05;
```
Need data.phase.

Could scale leaves 0.9-1.2. Use `dummy.scale.setScalar(data.scale)`. But if geometry length 2.2 and scale 1.2, fine.

Need perhaps leaves' origin at crown. Trunk top. Leaves start at crown and radiate. Good.

But if we rotate leaf with tilt -0.4, it points upward initially then geometry droops. Fine.

Need palm trunk geometry: TubeGeometry along CatmullRomCurve3. It uses `curve.getPoints(20)`? TubeGeometry constructor `(path, tubularSegments, radius, radialSegments, closed)`. Fine.

Trunk texture no. Material brown, roughness. Add maybe a crown sphere? Not necessary. But maybe add coconut cluster as small spheres? Could add per palm crown sphere with dark green/brown. Not required.

Need boat construction in detail:

```
const boat = new THREE.Group();
boat.position.set(12, 0, 14);
scene.add(boat);

const hullGeo = new THREE.CapsuleGeometry(0.75, 2.5, 8, 16);
hullGeo.rotateX(Math.PI/2);
const hullMat = new THREE.MeshStandardMaterial({color:0x5a3b22, roughness:0.7, metalness:0.05});
const hull = new THREE.Mesh(hullGeo, hullMat);
hull.scale.set(1,0.55,1);
hull.position.y = 0.0;
hull.castShadow = true; hull.receiveShadow=true;
boat.add(hull);
```
CapsuleGeometry signature: radius, length, capSegments, radialSegments. `new THREE.CapsuleGeometry(0.75, 2.5, 8, 16)`. It creates along Y. Rotating geometry X π/2 makes along Z. Total length 2.5 + 2*0.75=4.0. Scale y 0.55 => hull height 1.5*0.55=0.825. top y 0.412. bottom -0.412. Fine.

Deck: `new THREE.BoxGeometry(1.1,0.12,2.6)` position y=0.45. Color 0x8a6136. But deck may extend over hull top. Hull top at y 0.41. deck at 0.45 good. size width 1.1 vs hull width ~1.5. fine.

Cabin: `BoxGeometry(0.8,0.5,1.0)` at y=0.75 z=-0.8, color cream/dark. Maybe roof. Boat forward +Z, cabin toward aft -Z. Good.

Mast: `CylinderGeometry(0.05,0.07,3.8,8)` position (0,2.4,0.2) maybe base at y=0.5. Cylinder center y=2.4 => top 4.3, bottom 0.5. Good. color dark wood.

Boom: Optional horizontal cylinder length 1.8 along z? Add cylinder rotated X π/2 at y=1.4 z=0.6. Maybe.

Sail: `PlaneGeometry(1.6,2.6,8,8)`, rotateY(Math.PI/2) -> plane in YZ, width along z. Position (0,2.4,0.65). But plane center y=2.4, height 2.6 => bottom 1.1, top 3.7. Mast top 4.3. Sail attached. Need sail width along z from -0.15 to 1.45? center z=0.65, width 1.6 => z -0.15 to 1.45. Mast at z=0.2. Sail extends from mast to forward. Good. Material white, roughness 0.9, side DoubleSide. Maybe add slight curve? Not necessary. castShadow true. It is a mesh. 5 meshes.

Add a small flag maybe? Not needed.

Boat group rotation: We'll set boat.rotation.x/y/z. But yaw maybe. Use `boat.rotation.set(pitch, yaw, roll, 'YXZ')`? Group rotation order default XYZ. If order set 'YXZ', then yaw, pitch, roll. Need yaw? The boat may have fixed yaw maybe 0. For slope, pitch and roll computed in world axes. If we set order 'YXZ', yaw applied first. With yaw=0, pitch and roll order? In YXZ, rotation Y (yaw), then X (pitch), then Z (roll). That is okay. Set `boat.rotation.order = 'YXZ'; boat.rotation.set(pitch, yaw, roll)`. But `rotation.set(x,y,z,order)`? `Euler.set(x,y,z,order?)`. Use `boat.rotation.set(pitch, yaw, roll, 'YXZ')`? Object3D rotation is Euler, method set has 4th order optional? Euler.set(x,y,z,order?) yes. Could do. But simpler set order property:
```
boat.rotation.order = 'YXZ';
boat.rotation.x = pitch;
boat.rotation.y = yaw;
boat.rotation.z = roll;
```
Yaw maybe drift orientation? Use 0. Maybe slight yaw = sin(t*0.05)*0.1. Not necessary.

Pitch/roll sample:
```
const hF = oceanApi.heightAt(x, z + 2.0, waveTime);
const hB = oceanApi.heightAt(x, z - 2.0, waveTime);
const hR = oceanApi.heightAt(x + 1.0, z, waveTime);
const hL = oceanApi.heightAt(x - 1.0, z, waveTime);
const hC = oceanApi.heightAt(x,z,waveTime);
const avg = (hF+hB+hR+hL+hC*2)/6? 
boat.position.y = avg + 0.25;
const pitch = -Math.atan2(hF - hB, 4.0);
const roll = Math.atan2(hR - hL, 2.0);
```
Need hull length along Z so pitch about X. Good. Use smoothing? Since wave time smooth. Maybe average. But boat should follow waves. direct okay.

Boat drift:
```
const driftT = waveTime * 0.05;
const bx = 12 + Math.sin(driftT) * 1.2 + Math.sin(driftT*0.7)*0.5; // max 13.7
const bz = 14 + Math.cos(driftT*1.1) * 1.2; // max 15.2
```
radius sqrt(13.7^2+15.2^2)=20.5. Fine. But if x,z drift, sample uses bx,bz. Boat position set x=bx,z=bz. Good.

Need maybe bob and rotate group. Note setting boat.position.y = avg+0.25. But rotations around origin at waterline, okay.

Need shadow map and boat updates.

Need sun and sky matching. Use SunDir. Let's choose `const sunDir = new THREE.Vector3(0.45, 0.35, 0.25).normalize();` Wait sky sun visible at horizon? y=0.35 normalized ~0.55? Let's compute (0.45,0.55,0.25) normalized => y 0.75? Actually length ~0.77, y=0.71. Sun high. Maybe want warm evening? Use sun direction (0.5, 0.45, 0.3) normalized -> y~0.65. Fine. Sky addon sunPosition expects vector. Use 0.5,0.35,0.25 -> y 0.52. Sun at ~30° elevation. Nice.

Light position = sunDir * 100. DirectionalLight intensity 3? With ACES exposure 1.1. Hemisphere fill 0.5.

Need `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;` Also `renderer.toneMappingExposure = 1.0`.

Need shadows: `renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;`. Note DirectionalLight.shadow.camera left etc.

Need sky addon render order maybe. Scene.fog doesn't affect sky. Sky material might have fog? no.

Potential issue: Sky addon's material uniforms uses `sunPosition` etc. In newer three versions, Sky.js might not exist? It does. Fine.

Need no external assets.

TypeScript strict: Need avoid unused variables? tsc --strict doesn't error on unused unless noUnusedLocals enabled. Not. Fine.

Need maybe `const clock = new THREE.Clock();` use `clock.getElapsedTime()`. No delta needed but requirement says motion use delta/elapsed time; yes.

Potential issue with `window.innerWidth` etc. fine.

Need `document.body.style.margin = '0';` but no HTML. Fine. Add `document.body.style.overflow = 'hidden';` maybe.

Need maybe set renderer size and pixel ratio. `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Resize handler updates.

Need scene background? Sky dome covers. Maybe scene.background = null. Fine.

Need camera far enough for sky. `new THREE.PerspectiveCamera(50, aspect, 0.1, 3000)`; sky scale 10000 might be clipped at 3000. Sky addon examples use scale 10000 and camera far 2000000? Actually examples use camera far 200000? Let's recall Sky example: `const camera = new THREE.PerspectiveCamera(60, ..., 1, 2000000);` They set sky.scale.setScalar(10000). Need far > 10000. Use far 200000? But giant far reduces precision. For scene depth, use logarithmicDepthBuffer? Not necessary. Could scale sky smaller e.g. 1000 but camera far 2000. Sky dome radius 1000, camera at 50, inside dome. Need far 2000. Use sky.scale.setScalar(1000), camera far 2000. Sky addon can render. But fog far 280. Fine. But sky dome at radius 1000 and camera far 2000. Good. Use `sky.scale.setScalar(1000)`. Sun visible. Sky should cover all directions. Camera at (35,12,35), distance from origin ~51; sky dome radius 1000, inside. Good. Camera far 2000. Depth precision fine.

But Sky addon shader computes sky based on direction; scaling might affect? It renders on a box? Sky uses BoxGeometry? Actually SkyGeometry maybe sphere. It uses vertex shader with `vWorldPosition` and `gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_Position.z = gl_Position.w;` so scale doesn't matter for projection? It's a box geometry with scale. But likely fine.

Need maybe set camera far 5000 and sky scale 5000. Use 5000.

Ocean plane 400x400; corners 282 distance from camera. Fog far 280, so far ocean fog. Good.

Need island geometry:
```
const islandSize = 56;
const islandSeg = 110;
const islandGeo = new THREE.PlaneGeometry(islandSize, islandSize, islandSeg, islandSeg);
islandGeo.rotateX(-Math.PI/2);
const pos = islandGeo.attributes.position as THREE.BufferAttribute;
const colors = new Float32Array(pos.count*3);
for each vertex: x = pos.getX(i), z = pos.getZ(i); y = islandHeight(x,z); pos.setY(i,y); color...
islandGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));
islandGeo.computeVertexNormals();
const islandMat = new THREE.MeshStandardMaterial({vertexColors:true, roughness:0.95, metalness:0.0});
const island = new THREE.Mesh(islandGeo, islandMat);
island.castShadow = true; island.receiveShadow = true;
scene.add(island);
(window as any).__island = island;
```
Need island centered origin. Size 56 => 56 across > 30-50? Requirement about 30 to 50 across. 56 slightly over. Use 52. Radius 26. That's 52 across. "about 30 to 50" okay. Use 50? shoreline radius 23. Let's use size 50, radius to edge 25. islandHeight function:
```
function islandHeight(x:number,z:number): number {
 const r = Math.hypot(x,z);
 if (r > 26) return -2.5;
 const peak = 11.0;
 const base = peak * Math.exp(-Math.pow(r/12, 2)); // at r=0 11, r=20 0.36
 const noise = 0.8 * Math.sin(x*0.45 + z*0.2) * Math.cos(z*0.35 - x*0.15) * Math.exp(-Math.pow(r/18,2));
 let h = base + noise - 0.9 * Math.exp(-Math.pow(r/9,2))? Hmm want shoreline 0 around r=20. 
```
Let's design more controlled:
Need peak 5-15. Let h = 12 * exp(-(r/10)^2) - 0.8? At r=0 h=11.2. At r=10 h=12*e^-1=4.4-0.8=3.6. At r=20 h=12*e^-4=0.22-0.8=-0.58. Too low at shore. Maybe no subtract. Peak 11 at center, at r=10 4.4, at r=18 11*e^-3.24=0.43, at r=22 11*e^-4.84=0.086. Good. Add noise small at center could change peak. Use noise * exp(-r/12) maybe. Peak + noise up to 11.5. Good.

But island size 50 radius 25, at r=25 h=11*e^-6.25=0.022. Good shoreline. For r>26 set -2. But within plane corners at r=35 set -2. Fine. However at r=25 height ~0.02, beach. At r=18 h=0.47. Sand near water height <1.5. Grass higher. Good.

Noise: `0.7 * Math.sin(x*0.35)*Math.cos(z*0.3) * Math.exp(-Math.pow(r/16,2))`. At center noise maybe 0.7*sin0*cos0=0. Add offset? Maybe 0.5*sin(x*0.5+1.3)*cos(z*0.4-0.7)*exp(-r/14). Could add small.

Slope into sea. Good.

But at r>26 return -2.5, if island plane corners are below water, but ocean at y wave may cover. Fine.

Color:
```
let color = new THREE.Color();
if (h < 0.8) sand (0.82,0.74,0.55) with variation
else if (h < 4.2) mix sand grass based smoothstep
else rock/grass?
```
Actually island with grass higher. Use:
- h < 0.7: sand
- 0.7..3.5: mix sand to grass
- >3.5: mix grass to dark rock maybe. Peak rock? A tropical island with green. Use grass and some rock at peak. Requirement sand near water and grass/rock higher. Good.

Color set with `color.setRGB(r,g,b)`. But vertex colors in sRGB? Three expects linear? Actually when setting color values manually, renderer treats as linear? Vertex colors are linear. Need maybe convert? If setRGB values, they're linear values. Use `new THREE.Color(0x...)` then `color.toArray`? Color in three is linear? In modern three, Color set from hex is sRGB? Actually THREE.Color stores linear values after `setHex`? Hmm Three.Color.setHex uses `SRGBToLinear`? I think ColorManagement enabled: setHex interprets as sRGB and converts to linear? In recent three, yes color values are linear working. If setting RGB numeric manually, do we need `.convertSRGBToLinear()`? Could use hex colors and lerp. But per vertex color lerp. Simpler pick linear-ish values. Visual okay. Use approximate linear values (sand 0.8,0.7,0.5). It might look bright. Fine.

Need maybe use MeshStandardMaterial vertexColors. `islandMat.vertexColors`? MeshStandardMaterial params include vertexColors: true. Good.

Need island normals computed.

Need maybe add some rocks? Not required. Could add few rock spheres. But scene already.

Need water foam near shore with island radius. `shore = 1 - smoothstep(20,30,d)` maybe. Island shoreline ~23. Water visible starts at r>23. Foam in ring 21-30. Use shore in fragment:
```
float d = length(vWorldPos.xz);
float shore = 1.0 - smoothstep(21.0, 30.0, d);
```
But island covers d<23. At d=23, shore=~0.8? smoothstep(21,30,23)= (2/9)^2*(3-2*2/9)? ~0.13, so shore .87. Too high foam inside island but hidden. At d=25 shore ~0.4. Good. Add foam near shore.

Crest foam: use height > 0.5. Foam = max(crestFoam, shoreFoam*0.4). Add pattern:
```
float foamNoise = sin(vWorldPos.x*1.4 + uTime*2.0) * sin(vWorldPos.z*1.7 - uTime*1.6);
foam = smoothstep(0.5,1.0,vHeight) * (0.4+0.2*foamNoise);
foam += shore * smoothstep(0.0,0.8, vHeight) * 0.35;
```
But `uTime` in fragment available. Good.

Need specular sun highlight. Sun color warm. Use `uSunColor`.

Need color output tone mapping. Include chunks. But after `#include <colorspace_fragment>`, gl_FragColor encoded. Good.

Need sky sun position visible. Good.

Potential issue: Ocean ShaderMaterial with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` might fail because gl_FragColor maybe not defined? It is defined. Fine. Need use `gl_FragColor` in WebGL1. In WebGL2, Three uses GLSL1 by default and converts. Fine.

Need `uniforms` declared. Good.

Need maybe `side: THREE.DoubleSide`? Ocean plane viewed from above, normal +Y. default FrontSide. Good.

Need `depthWrite: true`, `transparent: false`. Good.

Need ocean receiveShadow? ShaderMaterial custom can't receive shadows unless implemented. No.

Need maybe `renderer.info` no.

Need add `scene.add(ocean)`. Expose ocean? Not required except __ocean API. Could expose mesh maybe not. Fine.

Need `window as any` assignments after scene setup. Maybe __ocean should be assigned. Good.

Need first frame ready. Use closure bool.

Let's write code.

Potential TypeScript strict issue with `THREE.CapsuleGeometry` exists in three types? Yes.

Potential issue Sky import type path. Fine.

Potential issue `Math.hypot` okay.

Potential issue `Array` maps.

Let's craft.

Detailed code structure:

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

interface Wave { ... }

const WAVES: Wave[] = [...];

function waveK(w: Wave): number { return (Math.PI*2)/w.wavelength; }
function waveOmega(w: Wave): number { return w.speed * waveK(w); }

function heightAtJS(x:number,z:number,t:number): number {
 let h=0;
 for (const w of WAVES) {
   const k = waveK(w);
   const omega = waveOmega(w);
   const arg = k * (w.dirX*x + w.dirZ*z) - omega * t + w.phase;
   h += w.amplitude * Math.sin(arg);
 }
 return h;
}

let waveTime = 0;
```

Need normal? Not exposed. Just height.

`makeOceanVertexShader`:
```
let shaderWaves = '';
for (const w of WAVES) {
 const k = waveK(w);
 const omega = waveOmega(w);
 shaderWaves += `
  {
    vec2 d = vec2(${w.dirX.toFixed(8)}, ${w.dirZ.toFixed(8)});
    float arg = ${k.toFixed(8)} * dot(d, p) - ${omega.toFixed(8)} * uTime + ${w.phase.toFixed(8)};
    float s = sin(arg);
    float c = cos(arg);
    h += ${w.amplitude.toFixed(8)} * s;
    grad += ${w.amplitude.toFixed(8)} * ${k.toFixed(8)} * c * d;
  }
 `;
}
return `
uniform float uTime;
varying vec3 vWorldPos;
...
void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float h = 0.0;
  vec2 grad = vec2(0.0);
  ${shaderWaves}
  pos.y += h;
  ...
}
`;
```
Need avoid `h` and `grad` names interfering? fine.

Fragment shader string literal. For manual fog, uniforms. Need maybe `uSunDir`. Good.

`const oceanGeo = new THREE.PlaneGeometry(400,400,200,200); oceanGeo.rotateX(-Math.PI/2);` Note PlaneGeometry after rotate has normals changed to +Y? rotateX rotates normals too. Fine.

`const oceanMat = new THREE.ShaderMaterial({ uniforms: {...}, vertexShader, fragmentShader, fog: false });` Actually ShaderMaterial has `fog` property? yes. Set `fog: false`; no scene fog injection. Good.

`const ocean = new THREE.Mesh(oceanGeo, oceanMat); ocean.frustumCulled=false? Large plane. It might frustum cull incorrectly due displaced y? The bounding sphere covers plane. Fine. But camera inside? It's visible. Set receiveShadow false. Add.

Need update camera pos uniform each frame: `(oceanMat.uniforms.uCameraPos.value as THREE.Vector3).copy(camera.position);` uniforms value type any. Could just `oceanMat.uniforms.uCameraPos.value.copy(camera.position);` Type of value is any, compile okay. But `uniforms.uCameraPos` type IUniform<any>. `.value` any. `.copy` allowed? any. Fine.

`uSunDir.value.copy(SUN_DIR)` but initialize with SUN_DIR.clone. `uSunDir: { value: SUN_DIR.clone() }`.

Need `SUN_DIR` defined before ocean.

Sky:
```
const sky = new Sky();
sky.scale.setScalar(5000);
const skyUniforms = sky.material.uniforms;
skyUniforms['turbidity'].value = 10;
...
skyUniforms['sunPosition'].value.copy(SUN_DIR);
scene.add(sky);
```
Need `sky.material` maybe `ShaderMaterial`. `sky.material.uniforms` exists. `sky.material.uniforms['sunPosition'].value.copy(SUN_DIR);` value type any. Fine.

Sun light:
```
const sun = new THREE.DirectionalLight(0xfff1d6, 3.2);
sun.position.copy(SUN_DIR).multiplyScalar(120);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 300;
sun.shadow.camera.left = -50;
...
sun.shadow.bias = -0.0005;
sun.target.position.set(0,0,0);
scene.add(sun);
scene.add(sun.target);
(window as any).__sun = sun;
```
Need direction light maybe target at origin. Light position 120, target 0. Shadow camera direction from sun to target; covers. Good.

Hemisphere:
```
const hemi = new THREE.HemisphereLight(0x9fc9ff, 0x2a4a36, 0.9);
scene.add(hemi);
const ambient = new THREE.AmbientLight(0xffffff, 0.15); maybe not needed.
```
Maybe add ambient 0.12.

Fog color maybe `0xb9d7ea`. Use `const FOG_COLOR = new THREE.Color(0xbfd8ea);` scene.fog = new THREE.Fog(FOG_COLOR.getHex(), 70, 280); Ocean uniforms use FOG_COLOR. Note Fog constructor accepts color number or Color? `new THREE.Fog(color: ColorRepresentation, near, far)`. Use `new THREE.Fog(0xbfd8ea, 70, 280)`. In ocean fragment uniform fog color set to new THREE.Color(0xbfd8ea). Fine.

Need `FOG_NEAR=70`, `FOG_FAR=280`. Good.

Island:
```
function islandHeight(x,z) { ... }
```
Need `THREE.Color` for vertex colors. Could allocate once outside loop, but per vertex set. Better use function `islandColor(height, x,z): [number,number,number]` returns linear values. Use interpolation. Let's write:
```
function islandColorFor(h:number, x:number,z:number): THREE.Color {
  const sand = new THREE.Color(0xd8c08a);
  const grass = new THREE.Color(0x3f7a34);
  const rock = new THREE.Color(0x6f665c);
  let c: THREE.Color;
  if (h < 0.6) c = sand.clone();
  else if (h < 3.8) c = sand.clone().lerp(grass, THREE.MathUtils.smoothstep(h, 0.6, 3.8));
  else c = grass.clone().lerp(rock, THREE.MathUtils.smoothstep(h, 3.8, 8.0));
  // variation
  const v = 0.9 + 0.2*Math.sin(x*0.9)*Math.cos(z*0.7);
  c.multiplyScalar(v);
  return c;
}
```
But creating many Colors per vertex (100x100=10k) * clones each vertex may be heavy but acceptable. Could optimize with cached colors. But maybe fine. 110 segments => 12k vertices. Creating 3 colors per vertex ~36k objects, maybe fine at startup. Use const sand,grass,rock outside and use `const c = new THREE.Color();` then copy/lerp. Still allocate 10k Color but fine. Could compute floats directly for speed. Let's do with numbers to avoid many objects:
```
function islandVertexColor(h,x,z): [number,number,number] {
 const sand = [0.82,0.70,0.45]; grass=[0.18,0.48,0.20]; rock=[0.40,0.38,0.34];
 const t1 = smoothstep(h,0.6,3.8); ...
 const v = 0.9+0.15*Math.sin(x*0.7)*Math.cos(z*0.6);
 ...
}
```
But color values linear. Fine.

Need type `THREE.MathUtils.smoothstep(x, min, max)`? Signature: `smoothstep(x, min, max)`. Yes returns 0-1. Use custom smoothstep to be safe:
```
function smoothstep(a:number,b:number,x:number): number {
 const t = Math.min(1, Math.max(0, (x-a)/(b-a)));
 return t*t*(3-2*t);
}
```
Good.

For island colors use linear values:
sand [0.85,0.72,0.47], grass [0.20,0.45,0.16], rock [0.40,0.38,0.34]. Variation multiplier 0.9+0.2 noise. Good.

Building geometry:
```
const islandGeo = new THREE.PlaneGeometry(50,50,120,120);
islandGeo.rotateX(-Math.PI/2);
const pos = islandGeo.getAttribute('position') as THREE.BufferAttribute;
const colorArray = new Float32Array(pos.count * 3);
for (let i=0; i<pos.count; i++) {
 const x = pos.getX(i);
 const z = pos.getZ(i);
 const h = islandHeight(x,z);
 pos.setY(i,h);
 const [r,g,b] = islandVertexColor(h,x,z);
 colorArray[i*3]=r; ...
}
islandGeo.setAttribute('color', new THREE.BufferAttribute(colorArray,3));
islandGeo.computeVertexNormals();
```
Type casting `as THREE.BufferAttribute`. `getAttribute` returns BufferAttribute | InterleavedBufferAttribute. Cast fine. Use `pos.count` property? BufferAttribute count yes.
Need `pos.setY` exists. Good.

Material:
```
const islandMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, metalness: 0.0 });
const island = new THREE.Mesh(islandGeo, islandMat);
island.receiveShadow=true; island.castShadow=true; scene.add(island);
(window as any).__island = island;
```
Need maybe `island.position.y = 0`. fine.

But at r>26 return -2.5, plane corners below. Good.

Palm trunk:
Need create curve with points. Use absolute world positions. For each palm base:
```
const palmDefs = [
 {x:-8,z:4, leanX:0.8, leanZ:-0.3, height:5.2, leafCount:8},
 ...
];
```
Need base height from islandHeight. Compute `const baseY = islandHeight(x,z);` Ensure positive. At x=-8,z=4 r=8.9 h=11*exp(-0.79)=5.0. Good. At x=10,z=7 r=12.2 h=2.7. Good. Need all on land and not underwater. Good.

Trunk curve points:
```
const p0 = new THREE.Vector3(x, baseY, z);
const p1 = new THREE.Vector3(x + leanX*0.15, baseY + height*0.35, z + leanZ*0.15);
const p2 = new THREE.Vector3(x + leanX*0.45, baseY + height*0.65, z + leanZ*0.45);
const p3 = new THREE.Vector3(x + leanX, baseY + height, z + leanZ);
const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
const trunkGeo = new THREE.TubeGeometry(curve, 20, 0.18, 8, false);
```
But constant radius; maybe taper by using radius 0.18. Fine.
`const trunk = new THREE.Mesh(trunkGeo, trunkMat); trunk.castShadow=true; trunk.receiveShadow=true; scene.add(trunk);`

Need maybe trunk color per palm? use same material. Good.

Leaves:
Create leaf geometry once:
```
const leafGeo = createLeafGeometry();
const leafMat = new THREE.MeshStandardMaterial({color:0x2e8b3a, roughness:0.75, side:THREE.DoubleSide, metalness:0.0});
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, totalLeaves);
leaves.castShadow=true; leaves.receiveShadow=true; leaves.frustumCulled=false;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(leaves);
(window as any).__leaves = leaves;
```
Need totalLeaves >=30. Compute sum. We'll set leafCount 8 each, 7 palms => 56.

Leaf data:
```
const leafData: LeafData[] = [];
const dummy = new THREE.Object3D();
for each palm: for k leafCount:
  const yaw = (k / leafCount) * Math.PI*2 + palmIndex*0.55;
  const tilt = -0.28 - 0.18 * pseudoRandom;
  const roll = 0.0;
  const scale = 0.9 + 0.25*rand;
  crown = p3 clone plus small y offset? Use p3.
  leafData.push({crown: crown.clone(), yaw, tilt, roll, scale, phase: rand*Math.PI*2});
```
Need deterministic random:
```
let seed = 1;
function rand(): number { seed = (seed*1664525+1013904223)>>>0; return seed/4294967296; }
```
Strict: seed number. Good.

But leaves with base at p3, and we rotate around crown. The leaf extends from base outward. Good. Need leaf base maybe at crown + (0, 0.1, 0). Fine.

Initial matrices: compute in updateLeafInstances(waveTime) function. But before loop, need set first frame. We'll call in animation each frame. At t=0. Expose leaves.

Function updateLeafInstances(t:number):
```
const dummy = new THREE.Object3D();
const baseEuler = new THREE.Euler();
const swayEuler = new THREE.Euler();
const baseQ = new THREE.Quaternion();
const swayQ = new THREE.Quaternion();
for (let i=0; i<leafData.length; i++) {
 const d = leafData[i];
 const swayY = Math.sin(t*1.6 + d.phase)*0.08 + Math.sin(t*0.7 + d.phase*2.0)*0.04;
 const swayX = Math.sin(t*1.1 + d.phase*1.5)*0.06;
 const swayZ = Math.cos(t*1.8 + d.phase)*0.05;
 baseEuler.set(d.tilt, d.yaw, d.roll, 'YXZ');
 baseQ.setFromEuler(baseEuler);
 swayEuler.set(swayX, swayY, swayZ, 'YXZ');
 swayQ.setFromEuler(swayEuler);
 dummy.position.copy(d.crown);
 dummy.quaternion.copy(baseQ).multiply(swayQ);
 dummy.scale.setScalar(d.scale);
 dummy.updateMatrix();
 leaves.setMatrixAt(i, dummy.matrix);
}
leaves.instanceMatrix.needsUpdate = true;
```
Need `Euler.set` signature with order? yes. `set(x,y,z,order?)`.

But using dummy.scale after quaternion. Good. `dummy.matrixAutoUpdate` default true; calling updateMatrix uses position/quaternion/scale. Good.

Potential issue: `dummy.updateMatrix()` uses `matrix.compose`. Fine.

Need leaf geometry custom:
```
function createLeafGeometry(): THREE.BufferGeometry {
 const segments = 8;
 const length = 2.4;
 const positions: number[] = [];
 const indices: number[] = [];
 for (let i=0; i<=segments; i++) {
   const t = i/segments;
   const z = t*length;
   const y = 0.45*t - 0.85*t*t; // at tip -0.4
   const w = 0.34 * Math.sin(Math.PI * t) * (0.7 + 0.3*(1-t));
   positions.push(0, y, z); // center
   positions.push(-w*0.5, y-0.04, z);
   positions.push(w*0.5, y-0.04, z);
 }
 for (let i=0; i<segments; i++) {
   const a = i*3;
   const b = (i+1)*3;
   // left side
   indices.push(a, a+1, b+1);
   indices.push(a, b+1, b);
   // right side
   indices.push(a, b, b+2);
   indices.push(a, b+2, a+2);
 }
 const geo = new THREE.BufferGeometry();
 geo.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));
 geo.setIndex(indices);
 geo.computeVertexNormals();
 return geo;
}
```
Need ensure normals not messed. DoubleSide. Fine. At t=0 width=0 -> three vertices coincide. okay. Tip width 0. Good.

But geometry maybe leaf extends along +Z and droops. Good.

Need maybe leaf material `side: THREE.DoubleSide`, `color: 0x2f8a3a`. Shadow maps with DoubleSide? Fine.

Need boat sail maybe slight curve; not necessary. Use PlaneGeometry. Maybe sail is white with color 0xf3efe3. Add mast. Good.

Need boat cast shadows all meshes. Could set function:
```
const boatMeshes = [...]
for (const m of boatMeshes) { m.castShadow=true; m.receiveShadow=true; boat.add(m);}
```
But Group. Add hull, deck, cabin, mast, sail. Use `boat.add(...)`.

Need maybe boat position y updates. Need compute x,z. For sampling front/back, if boat has yaw? If yaw set to a slow oscillation, slope should sample along rotated axes. But simpler no yaw. Requirement pitch/roll follow wave slope. Sample in front/behind and beside. World axes okay. Set yaw=0. Could add slight yaw but then sampling inaccurate. Use yaw 0. Fine.

Need boat Group exposure. `(window as any).__boat = boat;`.

Need update boat:
```
const bx = 12 + Math.sin(waveTime*0.04)*1.5;
const bz = 14 + Math.cos(waveTime*0.05)*1.5;
const hC = heightAtJS(bx,bz,waveTime);
const hF = heightAtJS(bx,bz+2,waveTime);
const hB = heightAtJS(bx,bz-2,waveTime);
const hR = heightAtJS(bx+1,bz,waveTime);
const hL = heightAtJS(bx-1,bz,waveTime);
const avg = (hC*2 + hF + hB + hR + hL)/6;
boat.position.set(bx, avg + 0.25, bz);
boat.rotation.order = 'YXZ';
boat.rotation.x = -Math.atan2(hF - hB, 4.0);
boat.rotation.y = 0;
boat.rotation.z = Math.atan2(hR - hL, 2.0);
```
Need amplitude drift: x=12+1.2 sin; z=14+1.2 cos -> max x13.2,z15.2 r=20.2. Good.

But boat may "stay within 25 units" including group position. yes.

Could use `const hAvg = (hC*3 + hF+hB+hR+hL)/7;`. fine.

Need heightAtJS with waveTime. Good.

Need update ocean uniform uTime. `oceanMat.uniforms.uTime.value = waveTime;`.

Need update cameraPos uniform. `oceanMat.uniforms.uCameraPos.value.copy(camera.position);` But `.value` any; compile okay. If strict maybe any allowed. Good.

Need update leaves. `updateLeaves(waveTime);`.

Need renderer ready flag. Use `let firstFrameDone=false`; inside animation:
```
renderer.render(scene,camera);
if (!firstFrameDone) { (window as any).__ready = true; firstFrameDone = true; }
```
Exposures can be set before loop. __ready initially maybe undefined; after first frame true. Good.

Need resize handler:
```
window.addEventListener('resize', () => {
 camera.aspect = window.innerWidth / window.innerHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(window.innerWidth, window.innerHeight);
 renderer.setPixelRatio(Math.min(window.devicePixelRatio,2)); // maybe only initial? On resize update.
});
```
Need initial renderer setSize. Good.

Need renderer canvas append. Need camera exact. `camera.position.set(35,12,35); camera.lookAt(0,2,0);`. Must not change.

Potential issue: Sky addon's sunPosition uses direction from origin? Yes. Light position = sunDir*120. DirectionalLight direction toward target. For shader uSunDir should be direction from surface to sun = sunDir. Good. For directional light light direction (from light to target) is -sunDir. Lambert N dot lightDir? In shaders, use uSunDir as surface to sun. Good. The DirectionalLight is at sunDir*120, so it shines toward origin. Good.

Need maybe sky sun visible. Use sunPosition value = SUN_DIR. Good.

Need renderer tone mapping maybe applied to Sky addon? Sky material is ShaderMaterial but its shader includes tonemapping? The Sky addon shader likely includes `#include <tonemapping_fragment>`? Let’s recall Sky.js fragment shader includes:
```
gl_FragColor = vec4( retColor, 1.0 );
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
Yes likely. Good.

Need `scene.fog` may not affect standard materials? It does automatically. Island with fog. Boat fog by distance 50 minimal. Good.

Need maybe water shader uses `uFogColor` in linear? `new THREE.Color(0xbfd8ea)` stores linear? Uniform color maybe sRGB converted? Three Color with ColorManagement enabled? For uniforms, Color values are typically linear? When rendering, colors from material are converted to linear by color management on material creation? For custom uniform, if we pass `new THREE.Color(0xbfd8ea)`, it holds linear? In Three r152+, Color.setHex converts sRGB to linear if ColorManagement.enabled. So uniform is linear. In fragment, mixing then tone mapping/colorspace. Good. Scene fog color also linear. Fine.

Potential issue: In fragment shader, `uFogColor` is linear; mixing before tonemapping. Good. `uDeepColor` etc linear. Good.

Need output chunks after manual fog. Good.

Need maybe the water shader includes `cameraPosition` maybe not used.

Need make sure ShaderMaterial uniforms include `uCameraPos`; but `cameraPosition` built-in might still exist. No conflict.

Need maybe add `#include <fog_pars_fragment>`? We don't because manual. Fine.

Need ocean vertex shader with `varying vec3 vWorldPos; varying vec3 vNormal; varying float vHeight; varying vec2 vUv;`. In fragment, use vWorldPos. vUv unused? If unused in fragment, okay but vertex varying includes vUv and fragment declares vUv? If fragment doesn't declare vUv but vertex writes it, linking? Unused varying okay. We can omit vUv entirely. Not needed. Remove. Use only vWorldPos,vNormal,vHeight.

Need maybe normal transform with modelMatrix. Since geometry rotated, normal object. `mat3(modelMatrix)` maybe if modelMatrix has scale? Mesh no scale. Fine. But `mat3(modelMatrix)` is valid GLSL ES? yes.

Need `gl_Position = projectionMatrix * viewMatrix * world;` viewMatrix exists. Good.

Need `uCameraPos` updated. `camera.position` is world. Good.

Need ocean color shading: Use `dot(N,V)`. `V` from surface to camera. Good.

Fresnel: `pow(1.0 - max(dot(N,V),0.0), 4.0)`. Good.

Specular: `vec3 H = normalize(uSunDir + V);` Since uSunDir surface to sun. Good.

Could add diffuse from sun `ndl`. Good.

Need maybe depth under water not. Good.

Need manual fog in water. `float fogFactor = smoothstep(uFogNear, uFogFar, dist);`. Fine. But `uFogNear` and `uFogFar` uniforms floats. Good.

Need crest foam using vHeight. `float crest = smoothstep(0.45, 1.1, vHeight);`. Good. The sum amplitude max 1.03, so crest foam only extreme crests. Fine.

Shore foam: `float d = length(vWorldPos.xz); float shore = 1.0 - smoothstep(21.0, 31.0, d);` This is high for d<21 (island). Since water under island not visible except maybe at d>shoreline. At d=23 shore~0.9? smoothstep(21,31,23)=0.04? (2/10)^2*(3-0.4)=0.04*2.6=0.104, shore .896. At d=25 shore .64. At d=28 shore .216. Good. Add foam. But foam near shore should ring. Fine.

`float foam = crest * (0.55 + 0.25*sin(vWorldPos.x*1.7 + uTime*2.0)*sin(vWorldPos.z*1.3 - uTime*1.4)) + shore * smoothstep(0.0, 0.9, vHeight) * 0.35;` Maybe shore foam too much. Use `shore * 0.25 * smoothstep(-0.1,0.8,vHeight)` plus. Fine. Then `col = mix(col, vec3(0.85,0.93,1.0), clamp(foam,0,0.8));` But foam color linear. Good.

Need add some sparkle. Fine.

Need maybe water base mix shallow based on crest and shore:
```
float shallow = clamp(0.35*crest + 0.65*shore, 0.0, 1.0);
vec3 waterColor = mix(uDeepColor, uShallowColor, shallow*0.65);
```
Need deep/shallow. Good.

Need reflected sky: `float skyMix = clamp(R.y * 1.3 + 0.2, 0.0, 1.0); vec3 skyRef = mix(uHorizonColor, uSkyColor, skyMix);` Good.

Need `col = waterColor * (0.55 + 0.55*ndl) + skyRef * fresnel * 0.9 + uSunColor * specular;`. Good.

Need maybe ambient addition to avoid dark. Fine.

Now potential compile issue with `THREE.CapsuleGeometry` in older three? assume.

Need maybe `renderer.setAnimationLoop((/* time */) => { ... })` callback signature? `setAnimationLoop(callback: XRFrameRequestCallback | null)` in types; function with no args accepted? In TS strict, parameter count? A function with fewer params is assignable. Fine. Use `renderer.setAnimationLoop(() => { ... });`. Good.

Need `renderer.setAnimationLoop` maybe expects `(time: number, frame: XRFrame) => void`; zero arg callback okay.

Need `window.innerWidth` etc.

Need possibly `document.body` not exist in TS? DOM lib includes. fine.

Need no external assets. We use Sky addon internal shader no assets. Fine.

Need exact `__camera`, `__renderer`, `__scene` exposed after creation. Good.

Potential strict error: `const uniforms = oceanMaterial.uniforms; uniforms.uTime.value = waveTime;` If uniforms type is `{ [uniform: string]: IUniform<any> }`, dot access works. But `IUniform<any>` value any. Good.

Potential strict error with `sky.material.uniforms['turbidity'].value = 10;`: `sky.material` maybe typed as `ShaderMaterial`, uniforms object index signature. Good.

Potential strict error with `sky.scale.setScalar(5000)` okay.

Potential strict error with `new THREE.CatmullRomCurve3([p0,p1,p2,p3])` type. fine.

Potential strict error with `const leafData: LeafData[]` defined. Need interface.

Potential strict error with `palmDefs` inference etc.

Potential strict error with `const [r,g,b] = islandVertexColor(h,x,z);` returns tuple type `[number, number, number]`. Good. Need annotate return type.

Potential strict error with `positions.push(...)`.

Potential strict error with `THREE.MathUtils` not. We use custom smoothstep.

Potential strict error with `new THREE.Float32BufferAttribute(positions, 3)` expects number[]? yes.

Need maybe `geometry.setIndex(indices)` accepts number[]? yes.

Potential strict error with `mesh.material` etc. Fine.

Let's think about geometry of island and vertex colors. The plane geometry after rotateX has normals; we compute vertex normals after displacement. Good. But vertex colors attribute is named 'color'; MeshStandardMaterial vertexColors true. Good.

Need maybe set `island.receiveShadow` and also `island.castShadow`. Good. `renderer.shadowMap.enabled`.

Need maybe palm trunks cast shadows, leaves cast shadows. Boat shaders. Good.

Need sun shadow camera covers island and boat. But light position = SUN_DIR*120, target at origin. The shadow camera is orthographic centered on light target direction. It covers ±50 in light's local x/y, which roughly world. Boat at (12,14) within. Island radius 25. Good. Maybe shadow camera near 1 far 300. Light at distance 120, object at origin, depth ~120. Near 1 far 300, includes. Good.

Need maybe shadow camera `sun.shadow.camera.updateProjectionMatrix()` after setting left etc? DirectionalLight shadow camera automatically? If set before render, updateProjectionMatrix maybe required. Do it:
```
sun.shadow.camera.left = -60; ...; sun.shadow.camera.near=1; sun.shadow.camera.far=300; sun.shadow.camera.updateProjectionMatrix();
```
But `sun.shadow.camera` is OrthographicCamera. good.

Need `sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02;` maybe. good.

Need sky sun position. `sunPosition` value is Vector3. We copy SUN_DIR. The sky shader expects sunPosition normalized? likely. Good.

Need `scene.add(sky);` maybe sky renders with depthWrite false? In Sky addon material side BackSide? It uses BoxGeometry? It's fine.

Need `scene.background = null` default.

Need maybe `renderer.setClearColor`? Sky covers. no.

Need maybe `camera.lookAt(0,2,0)` after position. yes.

Need potential issue: The ocean plane is 400x400 but camera far 5000; fog near 70 far 280. Fine. Edge corners at radius 282, fog ~1. Good. At horizon no gap? Sky behind, fog blends.

Need maybe ocean plane extends 400, but camera at (35,12,35) looking at origin; far ocean edge in view. Good.

Need maybe island at origin blocks boat? Boat at (12,14) near island shore? Island radius 25; boat at r=20.6 inside island land? Wait island at origin radius ~25, boat at (12,14) distance 18.4, that's on island land! This is a problem. Boat must be next to island, not on land. Requirement boat floating at about (12,0,14) staying within 25. Island radius 30-50 units across means radius 15-25. Boat at distance sqrt(144+196)=18.4 from origin, likely on island! That's bad. Need island smaller? Requirement island about 30-50 across; boat at 18.4 from origin. If island radius 15 (30 across), boat at 18.4 is just offshore. Good. So design island diameter ~32 (radius 16). That satisfies "about 30 to 50 units across" (32). Peak 5-15. Need island centered origin. Boat at (12,14) distance 18.4, water. Good. Island radius ~16. Need palms within radius 14. Use island size 36 maybe across 36, radius 18. Boat at 18.4 just at shore. Could be okay but maybe too close. Use island radius 15, size 34. Boat at 18.4 offshore 3 units. Great. Requirement says about 30 to 50 across; 34 is okay. So adjust island size and height function.

Island height function with radius ~15:
`h = 10 * exp(-(r/8)^2)`? At r=0 10. At r=8 3.68. At r=14 10*e^-3.06=0.47. At r=15 10*e^-3.52=0.30. At r=16 0.18. Need shoreline near r=15. Maybe peak 9.5. Use `peak = 10.0 * exp(-Math.pow(r/8.5,2))` at r=14 e^-2.71=0.066*10=0.66. Good. At r=15 e^-3.11=0.044*10=0.44. At r=18 e^-4.48=0.011*10=0.11. Island plane size 38 (radius 19) but edges near shoreline. 38 across. Good. Maybe use size 38, radius 19. At r=19 height 0.07. Good. Boat at 18.4 would be near shoreline but water? Island height at 18.4 ~0.08, beach barely at water level. Boat could be on beach. Need boat offshore. Maybe use island radius 14? Size 32? Let's set island size 34 (radius 17), height peak 10, width 7? At r=14 h=?? Let's design shoreline at r=14. Boat at 18.4 offshore 4 units. Good.

Island size 36 (radius 18), height function `10.5 * exp(-(r/7.5)^2)`; at r=0 10.5, r=7.5 3.86, r=12 10.5*e^-2.56=0.81, r=14 10.5*e^-3.48=0.32, r=15 0.19. Boat at 18.4: height 10.5*e^-6.03=0.025. But island plane extends to 18 (corners 25) so boat at 18.4 just beyond island mesh edge? Island size 36, edge at x=±18, z=±18. Boat x=12,z=14 is within square (since 12<18,14<18)! The island mesh is a square; even if height at r=18 low, but boat overlaps square's corner? At (12,14), r=18.4, height ~0.025 (above water). That's beach/land, boat on land. Problem.

Need island mesh shape not square? We can make an island disc with radial mesh, so outside radius not drawn. Better create custom radial island geometry as a disc, radius 16. Then boat at 18.4 outside. Good.

Let's create island geometry as a radial disc: center vertex plus rings. E.g. rings 0..R with segments 96. Build positions and indices. This avoids square corners. Island radius 16. Height function peaks 10. At r=16 h ~0.1. Boat at 18.4 offshore. Great. Need island about 32 across (16 radius) fits 30-50. Good.

Construct radial island:
- radialSegments = 48 (rings), angularSegments = 96. vertices: center at (0, h(0),0), plus rings r = (i/radialSegments)*RADIUS for i=1..radialSegments, with angular segments. Total vertices = 1 + 48*96 = 4609. Fine.
- For each ring i and angle j: angle = 2π*j/ANG. x = r cos(angle), z = r sin(angle). y = islandHeight(x,z). Color.
- Indices: center triangles to ring1: for j: center index 0, ring1[j], ring1[j+1]. For rings between i and i+1: two triangles per quad: a = base + j, b=base+(j+1)%ang, c=nextBase+j, d=nextBase+(j+1)%ang. indices: a,c,b? Need orientation. Since plane viewed from above, triangles should wind so normals up. Let's check: In xz plane with y up, if vertices arranged CCW when viewed from above? Need compute. Could set material side DoubleSide or compute normals. But shadow? Better ensure winding. We can use `geometry.computeVertexNormals()` and material maybe FrontSide. If winding wrong normals down and lighting weird. Let's derive.

Coordinates: x = r cos θ, z = r sin θ. Viewed from above looking down -Y, x right, z? Camera above, z toward viewer? Orientation tricky. Use standard plane x,z. For a triangle with vertices at (0,0,0), (r,0,0), (0,0,r) (θ=0 and θ=90), cross product (v1-v0)x(v2-v0) = (r,0,0)x(0,0,r) = (0* r -0*0 =0, 0*0 - r*r = -r^2, r*0 -0*0=0) => normal -Y. So this winding gives downward. Need reverse: (center, ring at θ=90, ring at θ=0) => normal +Y. Or use indices center, b, a. We'll compute.

For quad between ring i and i+1: vertices a (inner θ), b (inner θ+), c (outer θ), d (outer θ+). Need normal up. Cross of (c-a) x (b-a)? Let's derive with θ=0: a=(r1,0,0), b inner θ+small=(r1 cosδ, 0, r1 sinδ), c=(r2,0,0), d=(r2 cosδ,0,r2 sinδ). Want +Y normal. Triangle a,c,d? V1 = c-a = (r2-r1,0,0), V2 = d-a = (r2 cosδ-r1, 0, r2 sinδ). Cross V1×V2: y component = V1.z*V2.x - V1.x*V2.z = 0 - (r2-r1)*r2 sinδ = negative. So a,c,d normal -Y. Reverse a,d,c gives +Y. Triangle a,b,d? V1=b-a=(r1 cosδ-r1,0,r1 sinδ), V2=d-a=(r2 cosδ-r1,0,r2 sinδ). Cross y = V1.z*V2.x - V1.x*V2.z = r1 sinδ*(r2 cosδ-r1) - (r1 cosδ-r1)*r2 sinδ = sinδ[ r1 r2 cosδ - r1^2 - r1 r2 cosδ + r2 r1 ] = sinδ( r1 r2 - r1^2 ) positive if r2>r1. So triangle a,b,d gives +Y. Good. Then triangle b,c,d? Let's test maybe. Standard quad indices: a,b,d and b,c,d? Let's check b,c,d: b=(r1 cosδ,0,r1 sinδ), c=(r2,0,0), d=(r2 cosδ,0,r2 sinδ). V1=c-b=(r2-r1 cosδ,0,-r1 sinδ), V2=d-b=(r2 cosδ-r1 cosδ,0,r2 sinδ-r1 sinδ). y = V1.z*V2.x - V1.x*V2.z = (-r1 sinδ)*(r2 cosδ-r1 cosδ) - (r2-r1 cosδ)*(r2-r1) sinδ = sinδ[ -r1(r2-r1)cosδ - (r2-r1)(r2-r1 cosδ) ]? likely negative. Maybe use a,b,d and a,d,c? Let's derive simpler with two triangles: (a,b,d) + (a,d,c)? a,d,c: V1=d-a, V2=c-a. Cross y = d.z*c.x? d=(r2 cosδ,0,r2 sinδ), c=(r2,0,0); V1=(r2 cosδ-r1,0,r2 sinδ); V2=(r2-r1,0,0); y=V1.z*V2.x - V1.x*V2.z = r2 sinδ*(r2-r1) >0. So a,d,c also +Y? Wait triangle a,d,c: V1=d-a, V2=c-a, cross y = V1.z*V2.x - V1.x*V2.z = r2 sinδ*(r2-r1) - ... = positive. Good. But does a,b,d and a,d,c cover quad? Triangles a,b,d (inner small to outer θ+) and a,d,c (outer θ+ to outer θ and center inner θ). That covers quad? The quad vertices a(inner θ), b(inner θ+), c(outer θ), d(outer θ+). Triangles a,b,d and a,d,c: yes diagonal a-d. Good. Both normals +Y. Great.

Center fan: center, ring1 θ+ (b), ring1 θ (a) gives +Y (as derived center,b,a). So indices: 0, j+1Ring, jRing. Good.

Need angle increasing ccw. Good.

Let's create island radial geometry. Use radius 16.5, radialSegments 48, angularSegments 96. Height function. For r beyond radius? none. At edge radius, height maybe 0.05? Need shoreline. Set islandHeight to `peak * exp(-(r/7.5)^2)` maybe at r=16.5: 10.5*e^-4.84=0.082. Good. Add noise. At edge 0.08 above water. The ocean waves ±1 may cover. Nice. But island mesh edge at y ~0.08, no vertical sides? The radial geometry is just surface, so at edge it ends abruptly at y=0.08; from outside, you may see underside? Since no side walls, but ocean covers. Could be okay. Maybe set edge height slightly below water at radius to avoid gap: `islandHeight` at r=16.5 maybe -0.3? Let's make height function with subtract base:
`h = peak * exp(-(r/7.5)^2) - 0.25`? At center 10.25, at r=7.5 3.61, at r=12 0.56, at r=16.5 -0.17. Then edge below water, hidden by ocean. Good. Peak 10.25. Shoreline at h=0 around r=14.4. Boat at 18.4 water. Good.
Add noise with taper. Use `h = 10.5 * exp(-(r/7.5)^2) - 0.25 + 0.5*Math.sin(x*0.5)*Math.cos(z*0.45)*Math.exp(-Math.pow(r/10,2));` At center noise maybe 0.5*sin0*cos0=0. Peak 10.25. Good. At edge r=16.5 base -0.17 + noise small maybe ±0.04 => below. Good.

Need island radius 16.5 -> diameter 33, fits.

Palm positions within radius ~12:
- (-6,3) r=6.7
- (5,-6) r=7.8
- (-2,9) r=9.2
- (9,4) r=9.8
- (-10,-4) r=10.8
- (4,11) r=11.7
- (-3,-10) r=10.4
All on land. Island height at r=10.8: 10.5*e^-2.07=1.32; good. At r=11.7 10.5*e^-2.43=0.92. Good. Palm bases above water maybe 0.7-4. Good.

Need leaf sway.

Need check boat at (12,14) distance 18.4; island radius 16.5; boat offshore 2 units from shore. Water depth? Ocean only. Good.

Need maybe island group not mesh? Expose mesh. Fine.

Need "island receives shadows." Mesh receiveShadow true.

Need maybe sky visible sun. Good.

Let's craft final code with comments.

Need ensure TypeScript compile. Let's write with explicit types for functions.

Potential issue: `(window as any).__ocean = { heightAt: ..., time: ... };` TypeScript okay.

Need define `const oceanApi = { heightAt: (x: number, z: number, t: number): number => waveHeightAt(x,z,t), time: (): number => waveTime };` Then assign.

Need waveTime mutable. `let waveTime = 0;`.

Potential issue with `heightAt` name conflict with function. use `waveHeightAt`.

Now shader generation. Need be careful with template strings and numeric decimals. GLSL requires float literals with decimal. toFixed gives e.g. "0.450000". Good. For dir maybe `-0.7` -> "-0.700000". Good. For exponent? none. Good.

Need `uTime` uniform available in fragment? Yes for foam. Declare in fragment too? Uniforms can be used in both shaders if declared in each. Need declare `uniform float uTime;` in fragment. Good.

Need `vWorldPos` etc.

Ocean fragment string:
```
const oceanFragmentShader = `
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uHorizonColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
uniform vec3 uCameraPos;
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;

void main() {
    vec3 N = normalize(vNormal);
    vec3 V = normalize(uCameraPos - vWorldPos);

    float ndv = clamp(dot(N, V), 0.0, 1.0);
    float fresnel = pow(1.0 - ndv, 4.0);

    vec3 R = reflect(-V, N);
    float skyMix = clamp(R.y * 1.4 + 0.25, 0.0, 1.0);
    vec3 skyReflection = mix(uHorizonColor, uSkyColor, skyMix);

    float d = length(vWorldPos.xz);
    float shore = 1.0 - smoothstep(12.0, 24.0, d);
    float crest = smoothstep(0.45, 1.0, vHeight);
    float shallow = clamp(crest * 0.45 + shore * 0.55, 0.0, 1.0);

    vec3 waterColor = mix(uDeepColor, uShallowColor, shallow * 0.65);

    float sunDiffuse = max(dot(N, uSunDir), 0.0);
    vec3 H = normalize(uSunDir + V);
    float specular = pow(max(dot(N, H), 0.0), 180.0) * 1.8;

    float foamPattern = sin(vWorldPos.x * 1.7 + uTime * 2.1) * sin(vWorldPos.z * 1.3 - uTime * 1.5);
    float crestFoam = smoothstep(0.55, 1.05, vHeight) * (0.45 + 0.20 * foamPattern);
    float shoreFoam = shore * smoothstep(-0.1, 0.9, vHeight) * 0.35;
    float foam = clamp(crestFoam + shoreFoam, 0.0, 1.0);

    vec3 col = waterColor * (0.55 + 0.55 * sunDiffuse)
             + skyReflection * fresnel * 0.85
             + uSunColor * specular;

    col = mix(col, vec3(0.82, 0.92, 0.96), foam * 0.75);

    float dist = length(uCameraPos - vWorldPos);
    float fogFactor = smoothstep(uFogNear, uFogFar, dist);
    col = mix(col, uFogColor, fogFactor);

    gl_FragColor = vec4(col, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
}
`;
```
Shore smoothstep: island radius 16.5. Water visible outside 16.5. Use shore = 1 - smoothstep(15, 24, d). At d=18.4 shore=0.8? smoothstep(15,24,18.4)= (3.4/9)^2*(3-0.756)=0.142*2.244=0.319; shore=0.68. That means foam near boat area. Fine. At d=24 shore=0. Good. Maybe foam ring around island. Good.

Need specular with sun direction. `uSunColor` maybe color. Use `uSunColor` in vec3. Good.

Need maybe ocean has no shadows. Fine.

Need `uSunDir` normalized. Good.

Need uniform `uTime` in fragment for foam; yes.

Need `uniform float uFogNear;` etc.

Need tone mapping chunks: if `toneMapping` disabled? It's enabled. Good.

Need `oceanMat.fog = false` maybe. ShaderMaterial constructor accepts `fog?: boolean`. Use.

Need set `depthWrite` default true. Fine.

Need maybe `ocean.renderOrder = 0`. Fine.

Need island radial geometry. Let's write function createIslandGeometry.

```
function createIslandGeometry(): THREE.BufferGeometry {
 const radius = 16.5;
 const radialSegments = 48;
 const angularSegments = 96;
 const positions: number[] = [];
 const colors: number[] = [];
 // center
 const centerH = islandHeight(0,0);
 positions.push(0, centerH, 0);
 const c = islandColor(centerH,0,0);
 colors.push(c[0],c[1],c[2]);
 const ringOffsets: number[] = []; // first vertex index for each ring
 for (let i=1; i<=radialSegments; i++) {
   const r = (i/radialSegments)*radius;
   ringOffsets.push(positions.length/3); // index
   for (let j=0; j<angularSegments; j++) {
     const a = (j/angularSegments)*Math.PI*2;
     const x = Math.cos(a)*r;
     const z = Math.sin(a)*r;
     const h = islandHeight(x,z);
     positions.push(x,h,z);
     const col = islandColor(h,x,z);
     colors.push(col[0],col[1],col[2]);
   }
 }
 const indices: number[] = [];
 // center fan to ring1
 const ring1Start = ringOffsets[0];
 for (let j=0; j<angularSegments; j++) {
   const j2 = (j+1)%angularSegments;
   indices.push(0, ring1Start + j2, ring1Start + j);
 }
 // between rings
 for (let i=0; i<radialSegments-1; i++) {
   const inner = ringOffsets[i];
   const outer = ringOffsets[i+1];
   for (let j=0; j<angularSegments; j++) {
     const j2 = (j+1)%angularSegments;
     const a = inner + j;
     const b = inner + j2;
     const c2 = outer + j;
     const d = outer + j2;
     indices.push(a, b, d);
     indices.push(a, d, c2);
   }
 }
 const geo = new THREE.BufferGeometry();
 geo.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));
 geo.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));
 geo.setIndex(indices);
 geo.computeVertexNormals();
 return geo;
}
```
Need check vertex index center fan: center 0, ring1Start+j2, ring1Start+j. We derived center,b,a gives +Y. Good.

Between rings: a,b,d and a,d,c. Derived +Y. Good.

Need `ringOffsets` used; `positions.length/3` before pushing ring. Good. After center positions length 3 => index 1. ringOffsets[0]=1. Good.

Potential issue: At center ring 1, j2. Good.

Need islandHeight function no r > radius? Since radial only up to radius, no outside. But islandHeight also used for palms. Fine. Could clamp at radius? no.

Define islandHeight:
```
function islandHeight(x:number,z:number): number {
 const r = Math.hypot(x,z);
 const base = 10.5 * Math.exp(-Math.pow(r / 7.5, 2)) - 0.25;
 const ripple = 0.45 * Math.sin(x*0.55 + 1.2) * Math.cos(z*0.45 - 0.4) * Math.exp(-Math.pow(r/10,2));
 return base + ripple;
}
```
At center ripple = 0.45*sin1.2*cos(-0.4)=0.45*0.932*0.921=0.386, base 10.25 => 10.64 peak. Good within 5-15. At r=10 base=10.5*e^-1.778 -0.25=10.5*0.169-0.25=1.52; ripple ~0.45*...*e^-1=small. Good. At r=16.5 base=10.5*e^-4.84-0.25=10.5*0.0079-0.25=-0.167. ripple e^-2.72=0.066 * maybe 0.4 = ±0.03. Edge -0.16 below water. Good.

Palm positions need islandHeight maybe positive. At r=11.7 base=10.5*e^-2.43 -0.25=0.92-0.25=0.67; ripple ±. Fine. Some palm base maybe 0.4. Good.

Need island color function:
```
function islandColor(h:number,x:number,z:number): [number,number,number] {
 const sand = [0.82,0.69,0.45];
 const grass = [0.18,0.48,0.16];
 const rock = [0.38,0.36,0.32];
 let t1 = smoothstep(0.2, 2.5, h); // sand to grass
 let t2 = smoothstep(4.0, 8.0, h); // grass to rock
 // mix sand->grass by t1
 const r1 = lerp(sand[0], grass[0], t1); ...
 // then mix to rock by t2
 const r = lerp(r1, rock[0], t2);
 const variation = 0.92 + 0.16 * Math.sin(x*0.9) * Math.cos(z*0.7);
 return [r*variation, g*variation, b*variation];
}
```
Need helper lerp and smoothstep. Good.

Sand near water h<0.2? At shoreline h maybe 0. Use t1 smoothstep(0.1,1.6,h). For h=0.3 t1 small. Good. grass at h=2. sand. Higher rock. Peak h=10 -> rock maybe t2=1. Good. Tropical island peak rock? okay.

Need maybe vertex colors values >1? variation 1.08 max, base <0.82; fine.

Need palm trunk base y = islandHeight(x,z). If base below maybe. All positive.

Need create palm trunk curve. Need maybe top crown p3. Good. Use `palmMat`. Need 7 palms.

Need define `const palmDefs: Array<{x:number;z:number;leanX:number;leanZ:number;height:number;leafCount:number}> = [...]`. Leaf count 8. All leaves count 56. Good.

Need generate leaves. But `leaves` constructed before adding? We need leafData and total count. We'll create leaf geometry and material, compute total. Need InstancedMesh count total. Then add to scene. But crown positions derived while building palms. We can build palms and collect leafData, then create leaves. Or create leaves after building palm leaves data. Order:
1. create island.
2. create palm trunks and leafData; add trunks to scene.
3. compute total leaves, create InstancedMesh, add to scene, expose.
4. update leaves initial.

Need perhaps all palm trunks and leaves use shadow. Good.

Need `leafData` interface:
```
interface LeafData {
  crown: THREE.Vector3;
  yaw: number;
  tilt: number;
  roll: number;
  scale: number;
  phase: number;
}
```
Good.

Need random. Use `let rngState = 123456789; function rng(): number { rngState = (1664525*rngState + 1013904223) >>> 0; return rngState / 4294967296; }` Since multiplication can exceed 2^53? 1664525 * 4294967295 ~ 7.15e15 < 9e15, safe. Good. `>>>0` converts. Good.

Build palms:
```
let leafCountTotal = 0;
for (const def of palmDefs) {
 const baseY = islandHeight(def.x, def.z);
 const p0 = new THREE.Vector3(def.x, baseY, def.z);
 ...
 const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
 const trunkGeo = new THREE.TubeGeometry(curve, 24, 0.18, 8, false);
 const trunk = new THREE.Mesh(trunkGeo, trunkMaterial);
 trunk.castShadow = true; trunk.receiveShadow = true; scene.add(trunk);
 const crown = p3.clone();
 for (let k=0;k<def.leafCount;k++) {
   const yaw = (k/def.leafCount)*Math.PI*2 + rng()*0.25;
   const tilt = -0.22 - 0.25*rng();
   const roll = (rng()-0.5)*0.1;
   const scale = 0.9 + 0.25*rng();
   leafData.push({ crown: crown.clone(), yaw, tilt, roll, scale, phase: rng()*Math.PI*2 });
 }
}
```
Need crown maybe p3 plus y? p3 at trunk top. Good.

Potential issue: The trunk material and leaf material maybe need no mesh standard with vertex colors. Fine.

Need maybe add small sphere at crown? Not required. Could add a coconut cluster small spheres at crown, but extra. Not necessary.

Need leaf instanced mesh count. `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);` leafData.length 56. Good.

Need update leaves initial before render. Use updateLeaves(0).

Need boat:

Potential issue: CapsuleGeometry rotated geometry then mesh scale y. If geometry rotated, its axis along Z. Then scale y 0.55. Good.

Build function maybe:
```
const boat = new THREE.Group();
boat.name = 'boat';
const hullGeo = new THREE.CapsuleGeometry(0.75, 2.5, 8, 16);
hullGeo.rotateX(Math.PI/2);
const hull = new THREE.Mesh(hullGeo, new THREE.MeshStandardMaterial({color:0x5c3b22, roughness:0.75, metalness:0.05}));
hull.scale.set(1,0.55,1);
hull.position.y = 0.0;
...
```
Need hull top. Good.

Deck: `BoxGeometry(1.05,0.12,2.7)` position y=0.44. But hull top at 0.412. deck at y=0.44. Good.
Maybe deck extends to z ±1.35. Hull length 4.0 (z -2 to +2). Fine.
Cabin: `BoxGeometry(0.8,0.55,1.0)` position (0,0.77,-0.7). Cabin bottom 0.495? deck top 0.50. Good.
Mast: `CylinderGeometry(0.045,0.065,3.7,8)` position (0,2.3,0.25). bottom 0.45 top 4.15. Good.
Sail: `PlaneGeometry(1.45,2.5,8,8)` rotateY(Math.PI/2). Material white. position (0,2.4,0.85). Wait plane after rotateY has width along z, height y. Center z=0.85, width 1.45 => z 0.125..1.575. Mast at z=0.25. Sail extends forward. Good. Height y 2.4 ±1.25 => 1.15..3.65. Fine. Sail plane normal along ±X. It is vertical, looks like a triangular? Actually rectangular sail, but okay. Could shape into triangle? Use custom BufferGeometry for sail triangle? The requirement says boat built from primitives, sail can be plane. But a rectangular sail looks square. Maybe use a triangular sail geometry custom (not primitive) but okay. However "at least 3 meshes" not strict. A rectangle might look like a square sail. Could rotate and scale, it's fine. Maybe use `PlaneGeometry(1.6,2.4,8,8)` and manipulate vertices to curve and taper? But then plane. We can create a triangular sail via custom BufferGeometry with vertices, but not necessary. Maybe better: use `PlaneGeometry` and taper via scaling? Hmm.

A simple white sail rectangular is visually okay. Add a boom cylinder. Add flag. Good.

Boom: `CylinderGeometry(0.045,0.045,1.5,8)` rotateX(π/2) to align z, position (0,1.4,0.95), color dark. But boom along z under sail. Good. Add 6 meshes. Fine.

Need boat mesh cast/receive shadows. We can loop.

Boat position set (12,0.25,14) initially? Later update. Group initial at (12,0,14). Before first frame update? Could call updateBoat(0) before render or in loop. It's okay if loop updates before render. initial not important. But __boat position. Good.

Need updateBoat function accepts t. Good.

Potential issue: boat pitch roll with world axes but Group rotation.order 'YXZ'. If yaw 0, rotation.x pitch, rotation.z roll. Good. But rotation order YXZ with y=0, then x, then z. Fine. If yaw 0. Good.

Need maybe `boat.rotation.y = Math.sin(t*0.03)*0.08;` But then sampling not rotated. Keep 0. Could add slight yaw for drift realism, but pitch/roll sample world. Fine. Maybe yaw = 0.1*sin(t*0.02). The slope sampling should ideally rotate axes by yaw. But requirement says sample in front/behind/beside. Not necessarily rotated. If yaw nonzero, boat orientation not matching slope orientation. Use yaw=0 to be accurate. Good.

Need maybe boat heave use average. Good.

Need ready after first render. Good.

Need animation loop:
```
const clock = new THREE.Clock();
let firstFrameDone = false;
renderer.setAnimationLoop(() => {
  waveTime = clock.getElapsedTime();
  oceanMat.uniforms.uTime.value = waveTime;
  oceanMat.uniforms.uCameraPos.value.copy(camera.position);
  updateBoat(waveTime);
  updateLeaves(waveTime);
  renderer.render(scene, camera);
  if (!firstFrameDone) { firstFrameDone = true; (window as any).__ready = true; }
});
```
Need waveTime variable used in oceanApi.time. Good. HeightAt uses passed t. Good.

Potential issue: clock.getElapsedTime() calls getDelta internally? It updates elapsedTime based on oldTime? Actually THREE.Clock.getElapsedTime calls getDelta, which updates oldTime; fine. It returns elapsedTime. Good.

Need on resize set renderer size. Also pixel ratio maybe. `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` initial and resize. Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` and camera aspect. Good.

Need DOM style. Good.

Need no controls. Good.

Let's check strict TS issues with Sky import. The module `three/addons/objects/Sky.js` might not have types? It likely does in `three` package? The addons are JS. In TypeScript with `allowJs`? Usually @types/three includes? Not sure. The prompt expects. We can't fix. Fine.

Need maybe import `Sky` type. `sky.material` is `ShaderMaterial`. Good.

Need maybe `sky.material.uniforms['sunPosition'].value.copy(SUN_DIR);` `sunPosition` uniform maybe `Vector3`. value any. Good.

Potential issue with `sun.shadow.camera` typed `OrthographicCamera` with properties. Good.

Need maybe `sun.shadow.mapSize.set(2048,2048)`. Good.

Need maybe `sun.shadow.camera.bottom = -55`. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix()`. Good.

Need `sun.target` add to scene. Good.

Need maybe `sun.position.copy(SUN_DIR).multiplyScalar(120);` This mutates sun.position. Good.

Need `SUN_DIR` is Vector3. `const SUN_DIR = new THREE.Vector3(0.45, 0.38, 0.28).normalize();` length of components? y=0.38. normalized y ~0.59. Sun elevation ~36°. Good.

Need maybe use sky addon sun position with `sunPosition` uniform expects a vector in world. Use SUN_DIR. Good.

Need scene.fog color. `const FOG_NEAR = 70; const FOG_FAR = 280; const FOG_COLOR = new THREE.Color(0xbfd8ea); scene.fog = new THREE.Fog(FOG_COLOR.getHex(), FOG_NEAR, FOG_FAR);` But `FOG_COLOR.getHex()` returns linear? Three Color.getHex returns sRGB? In modern Three, getHex converts linear to sRGB? It returns color? The Fog constructor accepts ColorRepresentation; if pass Color object better: `new THREE.Fog(FOG_COLOR.clone(), FOG_NEAR, FOG_FAR);` Type `Fog(color: ColorRepresentation,...)` includes Color. Use `scene.fog = new THREE.Fog(FOG_COLOR.clone(), FOG_NEAR, FOG_FAR);`. Does Fog accept Color object? Yes ColorRepresentation includes Color. Good.

Ocean uniform `uFogColor: { value: FOG_COLOR.clone() }`. Good.

Need maybe `uSkyColor` and `uHorizonColor` use new THREE.Color. Good.

Need ensure `uSunColor` maybe `new THREE.Color(0xfff1d6)`. Good.

Need `uDeepColor` and `uShallowColor`. Deep: 0x0c3341, shallow: 0x2f8a86. Good. Use linear.

Need maybe ocean fragment uses `uSunColor * specular`, if sunColor linear. Fine.

Need maybe `vec3 foamColor = vec3(0.85,0.94,1.0)` linear? Fine.

Need maybe tone mapping includes `#include <tonemapping_fragment>` after gl_FragColor. Good.

Potential issue: ShaderMaterial default `toneMapped` true. Yes.

Potential issue: `#include <colorspace_fragment>` in custom shader may require `gl_FragColor` defined. yes.

Need maybe if fragment shader includes two chunks and no newline? fine.

Need maybe not include `#include <tonemapping_fragment>` if compile with `GLSL`? It resolves. Fine.

Need maybe `uniform float uTime;` declared twice? Only in ocean fragment once. Vertex also declares. Fine.

Need maybe `vNormal` from vertex. Good.

Need maybe shader uses `modelMatrix` and `viewMatrix`; ShaderMaterial built-in uniforms. `viewMatrix` built-in. Good.

Need maybe `modelMatrix` built-in. yes.

Need maybe `uv` not used. remove.

Need maybe ocean vertex uses `position` with plane rotated. Good.

Need maybe at wave height, ocean plane y displacement. Good.

Need maybe normals from gradient. Good.

Now, a critical issue: `heightAt` returns displacement at undisplaced position. Our shader displaces only y, no horizontal shift. Good. Matches.

Need expose `__ocean` time current shader wave time. `waveTime` set to clock.getElapsedTime before rendering. Good.

Need maybe testing calls __ocean.heightAt(x,z,__ocean.time()) and compares boat y? Boat y uses avg + 0.25, not exactly center. Requirement says y = heightAt(x,z,time()) plus constant offset. Our boat y uses average of 5 samples, not center. Hmm requirement: "Every frame its height follows the water: y = heightAt(x, z, time()) plus a constant offset, and its pitch and roll follow wave slope (sample heightAt in front...)" They may check y equals heightAt at boat x,z plus constant. Our average violates. Better set boat y = heightAt(bx,bz,waveTime) + 0.25, not average. Then pitch/roll from samples. Do that. Good.

Need boat x,z position. Testing might read __boat.position.x/y/z and compare y to __ocean.heightAt(x,z,time())+offset. Using center exactly meets. Use `boat.position.y = waveHeightAt(bx,bz,waveTime) + 0.25`. Good. Pitch/roll samples separately. Great.

Need boat position x,z drift. They might check within 25. Fine.

Need maybe offset constant. 0.25.

Need boat rotation not affect position? y exact center. Good.

Need maybe boat hull bottom. okay.

Need leaves sway every frame and instanceMatrix.needsUpdate true. yes.

Need all leaves one InstancedMesh with >=30 instances. yes 56.

Need island receive shadows. yes.

Need sun cast shadow. yes.

Need renderer shadow map ≤2048. yes.

Need ocean grid ≤256. 200. yes.

Need large water surface at least 400x400. 400. yes.

Need 3 directional waves with wavelengths speeds. 4. Crest-to-trough 2.06. yes.

Need Fresnel, deep/shallow, specular, foam. yes.

Need sky visible sun. Sky addon. yes.

Need fog. yes.

Need ACES tone mapping. yes.

Need sRGB. yes.

Need camera exact. yes.

Need no OrbitControls. Fine.

Need maybe "good-looking game not demo". Add details: clouds? Not required. Could add a few distant clouds? No external assets. Could add simple cloud sprites? Not necessary. Maybe add rocks and birds? Avoid.

Could add subtle boat foam wake? Not required. Maybe add a small ring? No.

Could add island rocks: few dodecahedron meshes near peak. But not required and could distract. Maybe add 3 rocks on island for realism. But requirements only. Could add. But code length. Fine.

Could add beach ring at edge? Vertex colors.

Could add palm trunks and leaves. Good.

Could add a distant second island? no.

Need maybe sun glare? Sky addon.

Need maybe water foam near boat? not required but good. Could add a wake ring in shader near boat? But boat moves. No.

Need maybe sky fog. fine.

Let's verify TypeScript strict details:

- `const sun = new THREE.DirectionalLight(...); sun.shadow.camera.left = -55;` `sun.shadow.camera` type `OrthographicCamera`, properties exist.
- `sun.shadow.mapSize.set(2048, 2048);` `Vector2.set` exists.
- `new THREE.Fog(FOG_COLOR.clone(), FOG_NEAR, FOG_FAR);` Fog constructor signature maybe `(color?: ColorRepresentation, near?: number, far?: number)`. Good.
- `sky.material.uniforms['sunPosition'].value.copy(SUN_DIR);` `uniforms['sunPosition']` is `IUniform<any>`, `.value` any, fine.
- `oceanMaterial.uniforms.uCameraPos.value.copy(camera.position);` any. fine.
- `oceanMaterial.uniforms.uTime.value = waveTime;` any. fine.
- `new THREE.ShaderMaterial({ uniforms: { ... }, vertexShader, fragmentShader, fog: false })`. `fog` property accepted? ShaderMaterialParameters includes fog?: boolean. yes.
- `const hullGeo = new THREE.CapsuleGeometry(0.75, 2.5, 8, 16); hullGeo.rotateX(...)`. CapsuleGeometry extends BufferGeometry? yes.
- `mesh.castShadow = true`. good.
- `const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafData.length); leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` yes.
- `leaves.setMatrixAt(i, dummy.matrix);` yes.
- `leaves.instanceMatrix.needsUpdate = true;` yes.
- `(window as any).__leaves = leaves;` okay.
- `const leafData: LeafData[] = [];` fine.
- `updateLeaves` function closure uses leaves declared later? Need define after leaves or function references leaves variable declared before? Function hoisting okay if called after leaves initialized. TypeScript accepts function referencing variable declared later with const? Temporal dead zone but function body executed later. Static type okay. But `leaves` declared after function? In TS, using a block-scoped variable before declaration in function body is allowed? Yes, function not executed until after. But lexical scope: the function declaration is hoisted and references `leaves` declared later in same scope; allowed. To avoid confusion, define updateLeaves after leaves creation. Or define with `const leaves` earlier? Need leafData first. Could build leafData, then leaves, then define updateLeaves. Good.

But to compute leafData, need trunks. We can add trunks and leafData. Then create leaves. Then function updateLeafInstances.

Need updateLeafInstances uses `leaves` declared before. Good.

Need call updateLeafInstances(waveTime) in loop; if defined after? It is in scope. Fine.

Need maybe update instance matrices initially after leaves creation. Use updateLeafInstances(0); before loop. Fine.

Potential issue: InstancedMesh bounding sphere/frustum culling. Set `leaves.frustumCulled = false`. Good. Shadow culling? castShadow maybe uses frustum culled false. Good.

Need maybe `leaves.castShadow = true; leaves.receiveShadow = true;`.

Need maybe leaf material `side: THREE.DoubleSide` cast shadows works. Fine.

Potential issue: The leaf geometry has duplicate vertices at base and tip with zero width; computeVertexNormals okay. fine.

Need maybe update instance count? no.

Need maybe random uses `rng()` for leaf yaw etc. Good.

Need maybe use palm index for yaw offset. Add `const palmPhase = palmDefs.indexOf(def) * 0.4;` But `indexOf` O(n) fine. Simpler use a loop index. Use `palmDefs.forEach((def, palmIndex) => { ... })` but need break? Use `for (let pi=0; pi<palmDefs.length; pi++) { const def = palmDefs[pi]; ... }`. Good.

Need maybe `leafData.push` with `crown.clone()` each leaf. Good.

Need maybe crown points p3 are Vector3. Good.

Need maybe palm trunk curve uses CatmullRomCurve3. Good.

Need maybe set trunk material `color: 0x6b4b2a, roughness: 0.9`. Good.

Need maybe trunk cast/receive shadows. yes.

Need maybe leaves cast shadows and receive. yes.

Need maybe island cast shadows too. yes.

Need maybe shadows from palm leaves onto island. Good.

Need maybe DirectionalLight shadow camera covers island and boat. Use left/right -55..55. But light direction oblique; orthographic shadow camera dimensions in light space. Boat at (12,14) and island radius 16.5; area radius ~20. ±55 enough. good.

Need maybe shadow map far enough. light at sunDir*120. Distance to origin 120. near 1 far 300. good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` after left etc. yes.

Need maybe `sun.shadow.bias = -0.0004;` `normalBias = 0.02`. good.

Need maybe Sky scale 5000, camera far 5000? If sky radius 5000 and camera far 5000, at camera position ~50, far plane 5000, sky at far edge maybe clipped? Since sky geometry scale 5000, vertices at 5000 from origin; camera at 50, distance to sky ~4950-5050. Far 5000 might clip some. Use sky scale 3000, camera far 6000. Or sky scale 1000, camera far 3000. Use sky.scale.setScalar(4000); camera far 8000. Depth precision still okay. Use camera far 10000. Good. Ocean 400. Fine.

Need maybe camera near 0.1, far 10000. Depth precision okay because objects near 50. Fine.

Need maybe sky scale 4000. Good.

Need renderer antialias true.

Need maybe set `renderer.outputColorSpace = THREE.SRGBColorSpace;` yes.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;` yes.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));` `window.devicePixelRatio` number. Good.

Need maybe `const renderer = new THREE.WebGLRenderer({ antialias: true });` then set size. Append. Good.

Need maybe document.body.style.background = '#000'; no.

Need maybe "page has no other HTML". append canvas.

Need maybe use `document.body.appendChild(renderer.domElement);`.

Need maybe set canvas style display block. Not necessary.

Need maybe `window.addEventListener('resize', ...)`.

Need maybe `camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(...)`. Good.

Need maybe `renderer.setPixelRatio` after resize? use.

Need maybe expose after first frame. yes.

Now, one concern: The ocean ShaderMaterial receives `uCameraPos` uniform and uses it; but `cameraPosition` built-in also exists maybe. Fine.

Need maybe manual fog near/far matches scene fog. yes.

Need maybe `scene.fog` affects island and boat; ocean manual. Good.

Need maybe island at origin and ocean plane under island. At island center height 10, water y ±1, so ocean below. At shoreline island height -0.16 at edge, ocean wave may cover. Good.

Need maybe island surface has no side walls. At edge it is below water, so hidden. Good.

Need maybe boat at (12,14) y wave+0.25, visible. Good.

Need maybe camera at (35,12,35) looking at (0,2,0) sees island and boat. Boat at (12,14) between camera and island? Camera at 35,35, boat at 12,14, island at 0. The camera looks toward origin; boat is along line, visible. Good.

Need maybe sun direction from x positive? Camera also x positive, sun maybe behind camera? SUN_DIR (0.45,0.38,0.28) -> sun toward +x,+z, same as camera direction from origin? Camera at +x,+z, sun also +x,+z. Sun behind camera, so sky sun maybe not visible in view? Camera looks toward origin from (35,35), so view direction is (-,-). Sun at +x,+z is behind camera. The sun may not be visible in frame. Requirement "visible sun position" perhaps means sky has sun. Could be behind camera, not visible. To have visible sun in frame, sun should be in front of camera, e.g. direction from origin with x negative or z negative relative to camera? Camera at (35,12,35) looks toward origin, view direction negative x,z. Sun visible if SUN_DIR has negative x,z? Wait sun position in sky is direction from viewer toward sun. If sun at (-0.4, 0.4, -0.3), then from camera looking toward origin (negative x,z), the sun direction is also negative x,z, so it may be in frame (toward far horizon beyond island). Good. Choose SUN_DIR = new THREE.Vector3(-0.55, 0.42, -0.32).normalize(); The light comes from behind island relative to camera, illuminating the far side? It creates nice backlit scene, but boat may be in shadow? Directional light from -x,-z toward origin, camera from +x,+z. The camera sees lit side? Light from far side, so surfaces facing camera are away from sun, maybe shadowed. However sun elevation. Hmm. For good lighting, sun from camera side is better. Visible sun can be off-screen; requirement maybe only sky has sun. "with a visible sun position" could mean the sky shader has a sun. It should be visible if camera looks around? Since no controls, not. Maybe choose sun direction more to the left but still in front? If sun direction is (-0.3,0.5,0.4), view direction from camera to origin negative x,z; sun x negative, z positive; in frame maybe x left, z behind? Hard. Let's think coordinate view. Camera at (35,12,35) looking at (0,2,0). View direction d = normalize(-35,-10,-35) ≈ (-0.68,-0.19,-0.68). A sun direction vector S from camera to sun. Sun is effectively at infinity in direction S. If S = (-0.5,0.4,-0.3) normalized (-0.68,0.55,-0.41). Dot with view d = 0.46+(-0.10)+0.28=0.64 positive => visible (within 50°). Good. Sun elevation y=0.55 high, but visible. Light direction from sun to scene = -S = (0.68,-0.55,0.41). Surfaces facing camera have normals roughly +x,+z (toward camera) and up. Light comes from -x,-z? Wait DirectionalLight position = SUN_DIR*120 = negative x,z, so light shines toward origin from negative x,z. A surface facing camera at +x,+z has normal +x,+z, dot with light direction from surface to light S = (-0.68,0.55,-0.41): dot with normal (-? Actually N dot S) negative for x,z but positive y. So boat side facing camera is shadowed, backlit. That may look dramatic but dark. Hemisphere fill helps. Maybe choose sun S = (0.45,0.45,-0.3)? Then dot view = -0.68*0.45 + (-0.19*0.45) + (-0.68*-0.3) = -0.306-0.085+0.204=-0.187, behind camera. Not visible. To have sun visible and lit from camera side, sun direction should be negative x,z (front) but light from front means surfaces facing camera lit? Wait light from sun direction S, if S has negative x,z, light comes from negative x,z. Camera side is +x,+z. So surfaces facing camera are away from light. So backlit. That's common sunset. Could choose sun overhead with some front component: S = (-0.15, 0.9, -0.1). Then dot view positive due y 0.9? view y -0.19 -> -0.17, x 0.10, z0.068 => 0.0? Not visible. Need y positive helps? Dot view y = -0.19*0.9=-0.17. Sun high can be outside view. Camera looks slightly down. Sun high may not be in frame. Requirement maybe not strict visible in view. Use sun at side to light scene nicely.

Maybe use SUN_DIR = (0.5, 0.6, -0.2) normalized. Dot view: -0.68*0.5 + -0.19*0.6 + -0.68*-0.2 = -0.34-0.114+0.136=-0.318 behind. Not visible.

Alternative camera view fixed; sun could be to the right and high; visible if dot > cos(fov/2)=~0.77? FOV 50 => cos25=0.906. Need dot view >0.9 to be inside frame. Sun direction must align with view. View d ≈ (-0.68,-0.19,-0.68). So S ≈ (-0.7,0.0,-0.7) (sun at horizon in front) would be visible. But sun at horizon could be nice sunset. Use S = (-0.55,0.25,-0.55) normalized (-0.65,0.30,-0.65). Dot view = 0.44 -0.057 +0.44=0.82, maybe near edge. Sun slightly above horizon. Light from front-left. Nice sunset, backlit island. But boat side dark; hemisphere fill.

Maybe aim for late afternoon sun from behind-left, but visible. Requirement quality. Backlit with warm sun and bright sky can look good. Use SUN_DIR = new THREE.Vector3(-0.55, 0.32, -0.45).normalize(); and sky turbidity 10. Light intensity 3.0. Hemisphere 1.2. Good. Specular water highlight from sun in view! Great. The sun reflection on ocean will be visible in front. Excellent. Use sun direction negative x,z in front of camera, so the water specular highlight shows. Good.

But shadows: light from front-left, shadows cast toward camera? Fine.

Need directional light position = SUN_DIR*120 (negative x,z, y positive). It shines from front. The boat hull side facing camera (positive x,z) is shadowed, but top deck lit. Hemisphere fills. Could add ambient 0.2. Maybe okay. Island front face backlit, silhouette; maybe dramatic. But "good-looking" needs light. Could choose sun to side but still in frame: S=(-0.4,0.45,-0.1) normalized (-0.65,0.73,-0.16). Dot view = 0.44 -0.139 +0.109=0.41, not in frame. So any sun high is not visible. Maybe not necessary to be in frame. Choose S=(0.4,0.6,0.2) for front lighting from camera side (behind camera), but sky sun behind camera not visible. Requirement says sky with visible sun position; maybe they mean sun has a position visible in sky if camera rotated. No controls. Hmm.

Could add a sun sprite/disc in the sky at a location in frame? But if light direction not matching, not allowed. Could choose sun direction in front but high enough for lighting? Actually with sun in front, light direction S has negative x,z, y positive. The island surfaces facing camera (positive x,z) have normals pointing toward camera. Light from front-left means dot with normals negative in x,z but positive y for slopes. Since island slopes and boat top lit. It might be okay. A sunset scene. Use warm sun. Good.

Let's choose `SUN_DIR = new THREE.Vector3(-0.55, 0.35, -0.45).normalize();` y ~0.44, elevation 26°. Sky sun likely visible near horizon. Dot view = 0.44 + (-0.19*0.44=-0.084) + 0.44 =0.796, within FOV 50? cos25=0.906; 0.796 <0.906, so not centered. Sun may appear near edge or just outside? Camera vertical FOV 50°, horizontal maybe. Dot 0.796 angle 37°, outside half FOV 25°. So not visible in frame. Need S closer to view. Use S = (-0.6,0.2,-0.6) normalized (-0.67,0.22,-0.67). Dot view = 0.455 -0.042 +0.455=0.868, angle 29.7°, still outside 25°. Use S=(-0.65,0.1,-0.65) normalized (-0.70,0.11,-0.70). Dot =0.476-0.021+0.476=0.931, angle 21°, visible near horizon. Sun at horizon, dramatic sunset. Light from front-left nearly horizontal. Shadows long. But scene could be dark. Hemisphere fill 1.0, ambient 0.2. Specular water highlight near horizon. Good.

Maybe choose S=(-0.6,0.3,-0.55) normalized (-0.69,0.35,-0.63). Dot=0.469-0.066+0.428=0.831 angle33°, not in frame. FOV 50 vertical; horizontal FOV for aspect 16:9 ~77°, half 38°. Dot angle33 could be visible horizontally! Camera aspect 1.7, horizontal FOV ~75°, half 37.5°. So sun at angle 33 from view direction may be in frame horizontally. Good. Use S=(-0.6,0.3,-0.55). Sun elevation 20°. Visible at edge. Nice. Use.

Need sky turbidity/rayleigh for sunset. `turbidity = 12`, `rayleigh=2.5`, `mieCoefficient=0.008`, `mieDirectionalG=0.85`. Sun warm. Directional light color 0xffd7a0 intensity 3.2. Hemisphere sky blue ground green. Good.

Need light position = SUN_DIR * 120. It is front-left high. Good.

Need water shader sunDir = surface to sun = SUN_DIR. Specular highlight in front. Good.

Need maybe sun visible in sky. Good.

Need maybe sky sun position vector must be in world? yes.

Need maybe Sky addon sunPosition uniform should be normalized? Example uses `sunPosition.setFromSphericalCoords(1, phi, theta);` unit length. Good. Our normalized unit. Good.

Need maybe directional light target at origin. Good.

Need maybe sky `sky.material.uniforms['sunPosition'].value.copy(SUN_DIR);` good.

Need maybe sun intensity 3.0 with ACES. Good.

Need maybe ambient/hemisphere. 

Need maybe renderer exposure 1.0. Good.

Need maybe water color deep 0x08323d, shallow 0x2b8a84. Good.

Need maybe fog color warm/blue 0xbfd6e2. Good.

Need maybe scene background not.

Need maybe island material roughness 0.95. Good.

Need maybe palm trunk cast shadows. Good.

Need maybe boat sail white. Good.

Let's ensure shader ocean uniform `uSunDir` uses same SUN_DIR. Good.

Need maybe wave time start at 0. At first frame clock.getElapsedTime() ~0. Good.

Need maybe testing calls __ocean.time() after some frames. Good.

Need maybe `heightAt` with time t uses speed*k. Good.

Need maybe wave directions normalized? We should normalize constants. Use values with dirX,dirZ normalized. We can compute in TS but hardcode normalized. Let's choose waves:
1. dir (1,0.35) normalized: length sqrt(1.1225)=1.059, x=0.944, z=0.330. wavelength 22, amplitude 0.45, speed 6.5, phase 0.
2. dir (-0.35,1) normalized: len 1.059, x=-0.330, z=0.944. wavelength 13.5, amplitude 0.30, speed 5.2, phase 1.7.
3. dir (0.65,-0.75) normalized: len 0.992? sqrt(0.4225+0.5625)=0.9925, x=0.655, z=-0.756. wavelength 7.8, amplitude 0.18, speed 3.7, phase 3.4.
4. dir (-0.85,-0.25) normalized: len 0.886, x=-0.959, z=-0.282. wavelength 4.6, amplitude 0.11, speed 2.6, phase 5.2.
Sum amplitude 1.04. Crest-to-trough 2.08. Speeds. Good. Need omega = speed*k. For wave1 k=0.2856, omega=1.856. wave2 k=0.465, omega=2.42. wave3 k=0.805, omega=2.98. wave4 k=1.366, omega=3.55. Fine.

Need maybe heightAt deterministic. Good.

Potential issue: The ocean shader uses `h += amplitude * sin(arg);` with amplitude toFixed. Good.

Need maybe use `float` literals for phase. Good.

Need maybe GLSL `sin` `cos` okay.

Need maybe `grad += ... * c * d;` c=cos(arg). Good.

Need maybe normal y=1. Good.

Need maybe normal z sign. Height gradient wrt z = grad.y. Normal = normalize(vec3(-dhdx, 1, -dhdz)). Good.

Need maybe wave height at x,z. Good.

Need maybe ocean plane geometry rotated; `pos.xz` correct. But because PlaneGeometry originally spans x,y; after rotateX(-π/2), position.y = 0 and z = -origY. The UV mapping? fine. The wave positions use resulting x,z. JS heightAt uses world x,z. Good.

Need maybe the ocean mesh at origin and plane covers -200..200. Good.

Need maybe ocean shader `modelMatrix * vec4(pos,1.0)`. The mesh no transform. Good.

Need maybe `vWorldPos` in world. Good.

Need maybe `uCameraPos` world. Good.

Need maybe specular with `uSunDir` vector. Good.

Need maybe foam near crests and shore. Good.

Potential issue: The ocean plane is only 200 segments; displacement smooth. Fine.

Need maybe large water surface at least 400x400. exactly 400. good.

Need maybe "waves clearly visible crest-to-trough about 0.5-2 units"; total amplitude 1.04 -> crest-to-trough 2.08 ~ slightly above 2. Requirement "about 0.5 to 2". Could reduce amplitude sum to 0.9 => crest-trough 1.8. Let's set amplitudes 0.40,0.26,0.15,0.09 sum 0.90 => 1.8. Good. Wave1 amp .40, wave2 .26, wave3 .15, wave4 .09. Sum 0.90. Crest to trough 1.8. Good. Use.

Need maybe waves visible. yes.

Need maybe boat y offset 0.25; hull bottom at -0.16 submerged, top 0.66. Good.

Need maybe boat pitching with wave slope. Front/back 2 units, slope max derivative? Wave1 amp 0.4*k=0.114 rad? dh over 4? Actually h diff maybe 0.3, pitch ~0.075 rad. Fine. Roll. Good.

Need maybe boat drift slow. `bx = 12 + Math.sin(t*0.06)*1.4; bz = 14 + Math.cos(t*0.05)*1.4;` Max r sqrt(13.4^2+15.4^2)=20.4. good.

Need maybe boat group y = height+0.25. Good.

Need maybe no smoothing. Fine.

Need maybe boat position x,z set; rotation set. Good.

Need maybe group's rotation.y = 0. Maybe if drift, no yaw. Fine.

Need maybe sail orientation. Good.

Need maybe boat shadow. Each mesh cast. Good.

Need maybe "at least 3 meshes in one Group" yes.

Need maybe "about 4 units long" hull length 4.0. Good.

Need maybe "floating at about (12,0,14)" initial x,z exactly 12,14. Good. y wave. "and staying within 25 units of origin" yes.

Need maybe "island centered on origin" yes.

Need maybe "about 30 to 50 units across" radius 16.5 => diameter 33. Good. Peak 10.64. Good.

Need maybe "sand near water and grass or rock higher" yes.

Need maybe palms 7. Leaves 56. Good.

Need maybe leaves sway with instanceMatrix update. yes.

Need maybe `__leaves` is InstancedMesh. yes.

Need maybe `__island` mesh. yes.

Need maybe sun exposure. Good.

Need maybe `__sun` directional. yes.

Need maybe `__ready` after first frame. yes.

Potential issue: The Sky addon's sky dome may be affected by fog? no.

Need maybe add `scene.add(hemi)` and ambient. Good.

Need maybe add `renderer.info.autoReset` no.

Potential issue: `const skyUniforms = sky.material.uniforms; skyUniforms['turbidity'].value = 10;` TypeScript might complain "Object is possibly undefined" if uniforms index signature returns IUniform not undefined. fine.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` after setting. Good.

Need maybe `sun.shadow.camera` is `OrthographicCamera` but `.left` etc. fine.

Need maybe `sun.shadow.mapSize.width = 2048` or `.set`. Good.

Need maybe `renderer.shadowMap.autoUpdate` default true. Fine.

Need maybe update sun target matrixWorld? DirectionalLight target default at origin; if we add sun.target and set position, renderer updates matrixWorld each render. Good.

Need maybe light target position set to (0,0,0) but island peak 10; shadow camera covers. Good.

Need maybe light position 120; shadow camera near 1 far 300. Good.

Need maybe camera far 10000. Good.

Now, one nuance: Ocean ShaderMaterial with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` but `gl_FragColor` may be modified by colorspace. Good. However because we use manual fog color which is linear, tone mapping applies. Fine.

Potential issue: The shader chunks names require `gl_FragColor`; if using WebGL2 with GLSL3? ShaderMaterial default is GLSL1. fine.

Need maybe include `#include <common>`? no.

Need maybe `cameraPosition` built-in uniform not used. fine.

Need maybe use `uniform vec3 uCameraPos;` in fragment only, not vertex. good.

Need maybe update cameraPos uniform each frame. good.

Need maybe create ocean before camera? We can create camera before ocean? Need SUN_DIR. Order: create renderer, scene, camera, lights, sky, ocean, island, boat. Camera can be created early. Good. Ocean uniform uCameraPos initialized to camera.position.clone? We can. But no need.

Need maybe `oceanMaterial.uniforms.uCameraPos.value.copy(camera.position);` every frame. good.

Need maybe set ocean material uniforms `uCameraPos: { value: new THREE.Vector3(35,12,35) }` or camera.position.clone. Good.

Need maybe `uSunDir: { value: SUN_DIR.clone() }` etc. Good.

Need maybe `uTime: { value: 0 }`.

Need maybe ocean geometry has attributes position, uv. Shader uses position. good.

Need maybe ocean mesh `frustumCulled = false`? The mesh bounding sphere is large enough. But after displacement y ±1, bounding sphere radius 282. The camera at 50, plane extends. Frustum culling uses bounding sphere; visible. Fine.

Need maybe ocean.material.side default front; camera above. good.

Need maybe ocean at y displaced not exactly 0; okay.

Need maybe `ocean.receiveShadow` false. fine.

Need maybe island receives shadows from palms and boat? Boat not near island. Palms cast on island. good.

Need maybe leaf InstancedMesh shadow casting with DoubleSide. yes.

Need maybe palm trunks are individual meshes not instanced. Requirement only leaves one instanced. good.

Potential issue: `leafData.length` used for InstancedMesh count; if 56. Good.

Need maybe update leaves matrices every frame; yes. This might be CPU but 56 fine.

Need maybe all leaves use same base crown at trunk top. That looks like a palm crown, but leaves all originate at exact same point. Real palm leaves radiate from crown. Good. Could offset each leaf slightly along crown maybe. Not necessary.

Need maybe leaf geometry length 2.4; palms crown diameter ~4.8, good.

Need maybe palm trunk height 5.2 etc. Good.

Need maybe island height at palm bases and trunk start. Trunk curve starts at base, ends at baseY+height. Good. Crown p3. Leaves there.

Need maybe palm trunks in scene not in island group. Expose island only mesh. fine.

Need maybe add all palm trunks to scene. yes.

Need maybe not group palms with island because island mesh exposed. fine.

Need maybe shadow of leaves on island. yes.

Need maybe make leaf material double side and roughness 0.8. Good.

Need maybe leaf color slightly varied? One material. Good.

Need maybe trunks cast shadows. yes.

Now, let's write final code carefully with no syntax errors.

Potential TypeScript issue: `new THREE.Fog(FOG_COLOR.clone(), FOG_NEAR, FOG_FAR)` - Fog constructor in three types: `constructor(color?: ColorRepresentation, near?: number, far?: number);` Color is ColorRepresentation. yes.

Potential TypeScript issue: `sky.material.uniforms['mieCoefficient'].value = 0.005;` okay.

Potential TypeScript issue: `const skyUniforms = sky.material.uniforms;` type `{ [uniform: string]: IUniform; }` maybe. fine.

Potential TypeScript issue: `sky.scale.setScalar(4000);` yes.

Potential TypeScript issue: `const hullGeo = new THREE.CapsuleGeometry(0.75, 2.5, 8, 16);` CapsuleGeometry constructor signature maybe `(radius?: number, length?: number, capSegments?: number, radialSegments?: number)`. yes.

Potential TypeScript issue: `const sailGeo = new THREE.PlaneGeometry(1.45, 2.5, 8, 8); sailGeo.rotateY(Math.PI / 2);` yes.

Potential TypeScript issue: `const sail = new THREE.Mesh(sailGeo, sailMat);` sailMat DoubleSide. good.

Potential TypeScript issue: `boat.rotation.order = 'YXZ';` Euler.order property type string? `Euler.order` type string, set allowed? It is `order: string` maybe. Good.

Potential TypeScript issue: `boat.rotation.x = pitch;` etc. good.

Potential TypeScript issue: `const bx = 12 + Math.sin(waveTime * 0.06) * 1.4;` good.

Potential TypeScript issue: `const hF = waveHeightAt(bx, bz + 2.0, t);` good.

Potential TypeScript issue: `boat.position.set(bx, waveHeightAt(bx,bz,t)+0.25, bz);` good.

Potential TypeScript issue: pitch sign. Good.

Potential TypeScript issue: `boat.rotation.z = Math.atan2(hR - hL, 2.0);` good.

Potential TypeScript issue: `updateLeafInstances(waveTime)` function declared after leaves. In loop, defined. good.

Potential TypeScript issue: `firstFrameDone` variable. good.

Need maybe `renderer.setAnimationLoop(() => { ... });` callback returns void. good.

Need maybe `window.addEventListener('resize', handleResize);` handleResize function. good.

Need maybe `document.body.style.margin = '0';` body style. good.

Need maybe canvas appended before? `document.body.appendChild(renderer.domElement);`. good.

Need maybe no other HTML. good.

Need maybe all exposures after object creation. good.

Potential issue: Ocean material `uniforms` property dot access to `uTime` might be error if `ShaderMaterial.uniforms` type is `{ [uniform: string]: IUniform }`. Dot access is allowed? Let's verify TypeScript: For type with string index signature, `obj.foo` is allowed? Yes, I think property access with dot is allowed for index signatures. Example: `interface Dict { [key: string]: number } const d: Dict; d.foo` works. It returns number. Good.

Potential issue: `const uniforms = oceanMaterial.uniforms; uniforms.uTime.value = waveTime;` uniforms.uTime type IUniform<any>, `.value` any. Assignment any to any. fine.

Need maybe ocean fragment `uniform float uTime;` but no `uniform float uTime` in vertex? yes vertex declares. ShaderMaterial uniforms shared. Good.

Need maybe tone mapping chunks include `toneMapping(gl_FragColor.rgb)` and `linearToOutputTexel`; these functions are defined by renderer prefix for ShaderMaterial. If not, compile error in runtime but not TS. Fine. For quality.

Could avoid chunks and manually apply? Not necessary.

Need maybe `oceanMaterial.fog = false`. good.

Potential issue: Sky addon might set `depthWrite = false`? Fine.

Need maybe the sun light color and sky. good.

Let's think if ocean heightAt matches shader at waveTime. The shader uses `uTime` and wave parameters. JS uses waveTime. Good. The shader doesn't apply any horizontal shift. Good. The shader's `pos.y += h` at undisplaced x,z. JS returns h. Good. Wave time updated. Good.

Potential issue: Ocean shader vertex `vec2 p = pos.xz;` because plane rotated, pos.y=0. The original plane vertices x,y; after rotateX, x stays, z=-y. JS uses world x,z. Good. The wave function uses dot(dir, p) with p.x=world x,p.z=world z. JS uses x,z. Good.

Need maybe ocean mesh position at 0. good.

Need maybe `heightAt` at boat x,z. Good.

Potential issue: Boat y = heightAt + 0.25 but group rotation around origin; y position is center. Good.

Need maybe "plus a constant offset" exactly. yes.

Need maybe "pitch and roll follow the wave slope (sample heightAt in front of, behind and beside the hull)" yes.

Potential issue: Boat's pitch sign. If front higher, rotation.x negative (nose up). Good.

Potential issue: roll sign. If right higher, rotation.z positive lifts right. Good.

Need maybe boat rotation order YXZ; with yaw 0, pitch then roll. If pitch and roll small, okay. If yaw 0, order not matter much. Good.

Need maybe boat rotation x,z can be > etc. fine.

Need maybe boat sail casts shadow. yes.

Need maybe boat Group exposed. yes.

Need maybe `__boat` is Group. yes.

Need maybe `__island` mesh. yes.

Need maybe `__leaves` InstancedMesh. yes.

Need maybe `__sun` DirectionalLight. yes.

Need maybe `__scene`, `__camera`, `__renderer`. yes.

Need maybe `__ready` after first frame. yes.

Potential issue: If renderer fails, no. fine.

Now, maybe add `scene.add(sun.target)` before sun? DirectionalLight target must be in scene for shadow camera? Actually target matrixWorld updated if in scene. Add. Good.

Need maybe set `sun.target.position.set(0,1,0)`? The shadow camera centered on target at origin; island peak 10. If target at (0,0,0), shadow camera top/bottom ±55 includes. Fine.

Need maybe light position = SUN_DIR * 120, target origin. DirectionalLight direction. Good.

Need maybe shadow camera near 1 far 400. Use far 400 to include. fine.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` required after setting. yes.

Need maybe `sun.shadow.camera.left = -60; right=60; top=60; bottom=-60;` covers. Good.

Need maybe shadow map size 2048. Good.

Potential issue: Shadow camera top/bottom orientation in light space, area 120x120. Island and boat within. Good.

Need maybe sun target at (0,0,0). Good.

Need maybe directional light intensity 3.0. With ACES. Good.

Need maybe hemisphere light intensity 0.8. Ambient 0.15. Good.

Need maybe a subtle warm fill? no.

Need maybe water specular sun color. Good.

Now, final code. Ensure no Markdown outside code block. The user wants single ```ts code block and nothing else. We'll output.

Let's write.

Check `createIslandGeometry` uses `islandColor` and `islandHeight` defined before. yes.

Need maybe `smoothstep` and `lerp` functions before islandColor. yes.

Potential issue: `Array<[number, number, number]>` no.

Let's write code.

Potential issue: `THREE.Float32BufferAttribute` constructor with number[] and itemSize. yes.

Potential issue: `geometry.setIndex(indices)` expects number[] or BufferAttribute? yes.

Potential issue: `pos.setY(i, h);` `pos` typed BufferAttribute, method exists. yes.

Wait island geometry radial, no `pos` attribute? We'll directly build positions. Fine.

Potential issue: `geometry.computeVertexNormals()` on custom geometry with index. yes.

Need maybe `colors` array length matches positions. yes.

Need maybe `new THREE.BufferAttribute(colors,3)`? We use Float32BufferAttribute. good.

Need maybe `leafGeometry.computeVertexNormals()`. good.

Potential issue: leaf geometry indices at base with zero width causing overlapping vertices, normals maybe NaN? computeVertexNormals uses triangle cross product; at base triangles have zero area because width 0? For segment 0, width = 0.34*sin(0)=0, so vertices center, left (same x but y-0.04), right (same x). Triangles include a,b,d where a center base, b center next? Wait indices a, b, d where a=inner center, b=inner left (x=0, y-0.04), d=outer? For i=0, left/right at t=0 have x=0, y=-0.04, center at y=0. So triangle a(center), b(left base), d(outer right) nonzero? b at (0,-0.04,0), d at (w, y, z) nonzero. Cross maybe not zero. Good. Some degenerate maybe but fine.

Need maybe leaf geometry not too many vertices. 9*3=27. fine.

Need maybe leaf base origin at (0,0,0) center. left/right at y -0.04. fine.

Need maybe leaf shape width t. good.

Need maybe leaf material `side: THREE.DoubleSide`. good.

Need maybe leaf instance matrix scale. good.

Potential issue: InstancedMesh with DoubleSide and castShadow: shadow map uses material side? fine.

Need maybe update leaves at t=0 before animation. yes.

Need maybe `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage)` before first set; yes.

Need maybe `leaves.instanceMatrix.needsUpdate = true` after set; yes.

Need maybe update leaves count. good.

Need maybe leafData total 56; if palmDefs leafCount 8 each 7 = 56. Good.

Need maybe palm positions. Let's list 7:
1 (-6, 3) r=6.7
2 (5, -6) r=7.8
3 (-2, 9) r=9.2
4 (9, 4) r=9.8
5 (-10, -4) r=10.8
6 (4, 11) r=11.7
7 (-3, -10) r=10.4
All within radius 16.5. Good. Base heights maybe:
r6.7: 10.5*e^-0.797=4.73-0.25=4.48 + ripple. good.
r7.8: 10.5*e^-1.08=3.57-0.25=3.32.
r9.2: 10.5*e^-1.5=2.34-0.25=2.09.
r9.8: 10.5*e^-1.71=1.89-0.25=1.64.
r10.8: 10.5*e^-2.07=1.33-0.25=1.08.
r11.7: 10.5*e^-2.43=0.93-0.25=0.68.
r10.4: 10.5*e^-1.92=1.54-0.25=1.29.
Good.

Need maybe trunk heights 4.5-5.8. Good.

Need maybe palms lean. Use leanX/leanZ. Values:
(-6,3,0.9,0.3,5.2)
(5,-6,-0.6,0.8,4.8)
(-2,9,0.5,-0.9,5.5)
(9,4,-0.8,0.2,4.6)
(-10,-4,0.7,0.6,5.0)
(4,11,-0.4,-0.7,4.7)
(-3,-10,0.3,0.9,5.4)
Good.

Need maybe trunk radius 0.18, crown diameter. Good.

Need maybe leaves 8 per palm. good.

Need maybe sail material DoubleSide. good.

Potential issue: The boat group is at (12,0,14) initially, then update. The boat rotation maybe. fine.

Need maybe we need to add scene. fog after? fine.

Need maybe sun light target. good.

Need maybe renderer clear color? Sky covers. no.

Need maybe window resize handler uses renderer.setPixelRatio again. fine.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` after pixel ratio? Usually setPixelRatio then setSize. fine.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` before setSize. yes.

Need maybe if devicePixelRatio undefined? In browser number. fine.

Need maybe no controls. good.

Now final answer with code block.

Let's ensure no accidental syntax errors in template strings. We can define shader strings using backticks. Inside fragment string, `#include` lines are literal. Good.

Ocean vertex shader builder:
```
function buildOceanVertexShader(): string {
    let waves = '';
    WAVES.forEach((w) => {
        const k = waveNumber(w);
        const omega = waveOmega(w);
        waves += `
    {
        vec2 d = vec2(${w.dirX.toFixed(8)}, ${w.dirZ.toFixed(8)});
        float arg = ${k.toFixed(8)} * dot(d, p) - ${omega.toFixed(8)} * uTime + ${w.phase.toFixed(8)};
        float s = sin(arg);
        float c = cos(arg);
        h += ${w.amplitude.toFixed(8)} * s;
        grad += ${w.amplitude.toFixed(8)} * ${k.toFixed(8)} * c * d;
    }
`;
    });
    return `
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;

void main() {
    vec3 pos = position;
    vec2 p = pos.xz;

    float h = 0.0;
    vec2 grad = vec2(0.0);
${waves}
    pos.y += h;

    vec3 n = normalize(vec3(-grad.x, 1.0, -grad.y));
    vec4 worldPos = modelMatrix * vec4(pos, 1.0);

    vWorldPos = worldPos.xyz;
    vNormal = normalize(mat3(modelMatrix) * n);
    vHeight = h;

    gl_Position = projectionMatrix * viewMatrix * worldPos;
}
`;
}
```
Note `${waves}` inserted after `float h...`. The waves string starts with newline. Good.

Potential issue: `mat3(modelMatrix)` in GLSL if modelMatrix mat4. Yes.

Need maybe `uTime` in vertex. good.

Potential issue: `waveNumber` and `waveOmega` functions names. JS height uses. Good.

Need maybe WAVES defined before. yes.

Need maybe `waveOmega(w)` = w.speed * waveNumber(w). Good. Wave speed phase. Good.

Need maybe heightAt uses `waveNumber` each loop. fine.

Potential issue: The wave directions are normalized? Hardcoded normalized approximations. Good.

Need maybe amplitudes. WAVES:
```
const WAVES: Wave[] = [
 { dirX: 0.944, dirZ: 0.330, wavelength: 22.0, amplitude: 0.40, speed: 6.5, phase: 0.0 },
 { dirX: -0.330, dirZ: 0.944, wavelength: 13.5, amplitude: 0.26, speed: 5.2, phase: 1.7 },
 { dirX: 0.655, dirZ: -0.756, wavelength: 7.8, amplitude: 0.15, speed: 3.7, phase: 3.4 },
 { dirX: -0.959, dirZ: -0.282, wavelength: 4.6, amplitude: 0.09, speed: 2.6, phase: 5.2 },
];
```
Sum 0.90. Good.

Need maybe wave wavelengths in units. good.

Need maybe `waveHeightAt` returns number. good.

Need maybe `waveTime` let. good.

Potential issue: `const oceanApi = { heightAt: waveHeightAt, time: () => waveTime };` TypeScript infers object. Assign. Fine. But `heightAt` parameter names? no. Could just assign object literal.

Need maybe `window as any` type. Good.

Now final.