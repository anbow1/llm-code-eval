We need produce one complete TS file. Need obey all. Need think through implementation. Need compile strict. Single code block only.

Need build scene. Ocean custom shader with Gerstner/sine 3 waves, heightAt match. Boat follows. Island procedural vertex colors. Palms instanced leaves 30+, update matrices. Sky maybe gradient dome simpler, visible sun. Directional sun. Shadows. Camera exact. Expose. setAnimationLoop, ready after first frame.

Need careful shader and JS match exactly. Ocean plane at least 400x400 centered origin, segments <=256. Use PlaneGeometry(600,600,256,256) rotated -PI/2? If rotate mesh, shader positions local x,y and after rotation. Better build PlaneGeometry(600,600,256,256), rotateX(-PI/2) geometry, then vertex positions x,z. Shader uses position.xz. Need waves displacement y. Geometry plane local x,z and y=0. Use ShaderMaterial. In vertex, compute wave displacement and normal. Need heightAt same.

Wave function choose sum of 3 directional waves maybe Gerstner. Simpler sine sum with directions and wavelengths/speeds. Need crest-to-trough 0.5-2, visible. 3 sine waves each amplitude ~0.35, 0.22, 0.14 gives peak-to-peak ~1.42. But sum can bigger. Good.

Need ocean shader high quality: deep/shallow color, Fresnel sky reflection, sun specular, foam crests. Fog matching. ShaderMaterial must handle fog manually. Use cameraPosition built-in, sun direction uniform, sky colors. Need maybe use world position. Need waves normals. heightAt JS exact:
function waveHeight(x,z,t) {
 const d1x=..., d1z normalized; k=2pi/wavelength; phase = k*(dot(dir,pos)) - omega*t; amp*sin(phase)
 ...
}
Need decide directions normalized. Define JS arrays matching shader constants.

Waves:
1 dir (1,0.35) normalized, wavelength 9.0, amp .48, speed maybe 1.4? phase = k*dot - speed*k*t? Usually omega = speed * k or specified angular speed. For consistent, define phase = k*dot - omega*t, omega = speed * k where speed units/sec? But "speeds". Could use omega 1.2, 1.8, 2.4. Better phase = dot*k - omega*t with omega = sqrt(g*k)? Realistic. But simple.

Need time shader same. JS time uses elapsed accumulated. Shader uTime = waveTime. Boat uses heightAt(x,z,time()). good.

Wave sum:
const WAVES = [
 {dx:0.8660254, dz:0.5, wavelength:11.0, amplitude:0.46, omega:1.05},
 {dx:-0.4472136,dz:0.8944272, wavelength:7.0, amplitude:0.26, omega:1.45},
 {dx:0.2672612,dz:-0.9639344, wavelength:4.3, amplitude:0.14, omega:2.1}
]
Wait normalized? (0.866,0.5) length1. (-0.447,0.894) length1. (0.267,-0.964) length1. Good. Sum max 0.86 crest-to-trough 1.72. Good. Horizontal ignored.

Shader vertex:
uniform float uTime;
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vCrest;
float waveHeight(vec2 p) { ... } But GLSL cannot loop with arrays? Can hardcode. Need match. Use constants.
vec3 waveNormal? compute analytic derivatives:
For y = A sin(k dot(dir,p) - omega t)
dy/dx = A*k*dir.x*cos(phase)
dy/dz = A*k*dir.y*cos(phase)
normal = normalize(vec3(-dydx, 1.0, -dydz)).
Sum derivatives.
Crest = sum? foam based height normalized maybe smoothstep(0.45,0.75, displacement) plus slope. Need varying vWaveHeight.

Vertex:
vec3 pos = position;
float h = waveHeight(pos.xz);
pos.y += h;
vec4 world = modelMatrix * vec4(pos,1.0);
vWorldPosition=world.xyz;
vNormal = normalize(mat3(modelMatrix) * n); // no nonuniform scale.
gl_Position = projectionMatrix * viewMatrix * world;
Need plane geometry rotated so position.y =0? after rotateX, positions have y~0. Good. modelMatrix identity likely. Shader uses position.xz.

Fragment:
Need sky gradient function based on view direction. Could implement skyColor(dir). Sky dome separate. For reflection approximate sky color with sun.
Deep color vec3(0.008,0.06,0.11), shallow vec3(0.02,0.25,0.30). Mix based on fresnel? Water color. Add sun specular using reflect(-sunDir?).
Sun direction from origin to sun normalized (e.g. normalize(vec3(-0.45,0.55,-0.7))? Need visible sun in sky. Camera at (35,12,35) looking origin. Sun should be visible maybe behind island? Put sun direction (0.45,0.55,-0.7)?? Camera looks toward origin from +x,+z, view dir roughly (-.7,-.2,-.7). Sky visible above horizon. Sun at direction maybe (-0.5,0.55,-0.65) would be in front of camera (negative x,z) and high. Island center. Good. But sun shadows cast from direction. Let sunDir = normalize(vec3(-0.55, 0.72, -0.42)). This is from origin toward sun. DirectionalLight position = sunDir * 80. Light target 0. It shines from sun to origin. Shadow camera covers island/boat. Need shadow camera bounds maybe -45..45. Boat at 12,14 within. island radius ~22. Use left -40 right 40 top 40 bottom -40, near 1 far 200. mapSize 2048. Good.

Sky dome: large sphere with ShaderMaterial side BackSide, depthWrite false, gradient based on normalized world position. Could use built-in Sky addon but more setup. Gradient dome with sun disc. Need visible sun. Use SphereGeometry(450, 32, 16) maybe camera far 1000. Shader varying vWorldPosition. Fragment normalize(vWorldPosition) (dome centered origin) gradient horizon to zenith. Sun disc smoothstep based dot(dir,sunDir). Need tone mapping? ShaderMaterial toneMapped default true? For ShaderMaterial toneMapped property? yes maybe. Output colors linear? renderer outputColorSpace SRGB and toneMapping. Shader colors should be linear-ish. Could include tonemapping/colorspace fragments? For ShaderMaterial, three injects? Actually ShaderMaterial doesn't automatically include tonemapping unless include <tonemapping_fragment> and <colorspace_fragment> in shader. Need add at end. For built-in materials automatic. For custom, include:
#include <tonemapping_fragment>
#include <colorspace_fragment>
These require gl_FragColor. Good. For sky, include too. For ocean. Need ensure compile. Three r? import * as THREE from 'three'; addons path. Shader chunks names available. In r160+ colorspace_fragment. Could avoid include and set colors? But renderer toneMapping applies only via shader chunks. If custom not include, output raw maybe appears too bright/dark but okay. Yet requirement ACES tone mapping set. Better include chunks. Need know GLSL version? ShaderMaterial GLSL1 default. `#include <tonemapping_fragment>` uses `gl_FragColor.rgb = toneMapping(gl_FragColor.rgb);` and colorspace. Should work. Need declare? Three prepends toneMapping functions based renderer? For ShaderMaterial, WebGLProgram includes tonemapping_pars_fragment? I think ShaderMaterial prefix includes tonemapping functions? Let's recall: WebGLProgram prefixFragment includes `parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : ''`, ShaderChunk.tonemapping_pars_fragment, getToneMappingFunction. It is included in prefix for all materials? Yes prefixFragment includes tonemapping_pars_fragment. `colorspace_pars_fragment` maybe. Should be okay. Many examples custom ShaderMaterial include tonemapping_fragment and colorspace_fragment. Good.

Fog: ShaderMaterial fog true and include fog chunks? Need uniforms fogColor/fogNear/fogFar if material.fog=true; but ShaderMaterial fog property? ShaderMaterial has fog boolean default false. Set fog:true. Then need uniforms merge UniformsLib.fog and vertex/fragment fog chunks. Could simpler manually implement fog in ocean/sky? Requirement scene.fog blends far ocean. Ocean shader can use scene.fog values passed uniforms and mix based distance. Sky not fogged. We'll set scene.fog = new THREE.Fog(0xbfd9e6, 90, 360) maybe. Ocean fragment compute fogFactor smoothstep(90,360,distance(cameraPosition,vWorldPosition)); mix color with fogColor. Need pass uFogColor, uFogNear, uFogFar. This visually matches. Island/boat built-in materials use scene.fog automatically. Good.

Ocean large 600. At far edge fog blends horizon. Need horizon sky color similar. Sky horizon color 0xbfd9e6 maybe. With tone mapping color differences. Fine.

Water shading:
vec3 N = normalize(vNormal);
vec3 V = normalize(cameraPosition - vWorldPosition);
float fresnel = pow(1.0 - max(dot(N,V),0.0), 3.0); maybe 5.
vec3 R = reflect(-V,N); // reflection direction
skyCol = skyColor(R) approximate.
deep = ...
shallow = ...
base = mix(deep, shallow, smoothstep(-0.5,0.8,vWaveHeight)); maybe shallow crests.
color = mix(base, skyCol, clamp(fresnel*0.85,0,1));
Sun spec: H=normalize(sunDir+V); spec=pow(max(dot(N,H),0), 250)*3.0; maybe sun disk. Add.
Foam: crest = smoothstep(0.55,0.8,vWaveHeight + 0.15*noise?) Use procedural noise? No textures. Could use sin patterns. `float foam = smoothstep(0.55,0.82,vWaveHeight) * (0.5+0.5*sin(vWorldPosition.x*3.0+vWorldPosition.z*2.0+uTime*2.0));` Add white. Near shore? Need island distance? Could compute radial distance to origin and foam ring near island radius? Island irregular. Could approximate shore foam around radius 18? But island mesh covers. Maybe add foam near shore using distance from origin between 17 and 22? Yet island shape irregular. Could skip or add crest. Requirement plus. Fine.

Need maybe water transparency? Opaque.

Boat: Group at (12,0,14). 4 units long. Build hull from primitives. Could use CapsuleGeometry? Three has CapsuleGeometry. Hull maybe elongated sphere scaled? But "built from primitives". Use BoxGeometry for hull with bevel? We can make hull shape from LatheGeometry? That's not primitive? It is geometry. Could use CapsuleGeometry rotated, scaled. But at least 3 meshes. Better hull: `new THREE.CapsuleGeometry(0.55, 2.4, 8, 16)` oriented along z? Capsule axis Y by default; rotateX(PI/2) to align z, scale y? Hmm hull should boat shape. Could use `SphereGeometry(1, 24, 16)` scaled (0.7,0.45,2.1) gives ellipsoid hull, cut? Looks boat-ish but full ellipsoid. Add deck box on top, cabin box, mast cylinder, sail custom shape (PlaneGeometry maybe triangular via BufferGeometry? Requirement primitives, sail can be shape geometry? Use `THREE.ConeGeometry`? Better sail from `THREE.ShapeGeometry` triangle, but not primitive? It's okay "built from primitives (hull, deck or cabin, mast and sail; at least 3 meshes)" Sail can be PlaneGeometry with triangle? A triangular sail via BufferGeometry maybe. But primitives includes PlaneGeometry; can use a plane and scale? Rectangular sail okay. But "sail" likely triangular. Could create `THREE.Shape` and `ShapeGeometry`, still procedural. Fine. Need meshes cast shadows. Set castShadow true for all. receive maybe.

Boat group position y follows heightAt + offset. Boat local origin at waterline. Hull center maybe y=0.1. Deck y=0.45. Mast up. Pitch/roll from slope. Need sample front/back and sides. Boat length along local z? At position. Need orientation maybe rotate y slowly? Requirement floating at about (12,0,14), may drift slowly. Could keep x,z fixed or drift small circle. If drift, heightAt. Simpler fixed x=12,z=14, slight yaw? But pitch/roll follow slope. Need sample in world coordinates relative to boat orientation? If boat yaw fixed maybe. Let's set boat.rotation.y = -0.6? Then sample front/back along local forward vector. But group rotation order and pitch/roll. Need compute.

Boat group at x,z. We can set yaw fixed 0.5 rad maybe. For slope sampling, forward = (sin(yaw),0,cos(yaw))? Three local +z transformed by yaw: (sin yaw, 0, cos yaw). Right = (cos yaw,0,-sin yaw)? local +x -> (cos yaw,0,-sin yaw). Sample hF = heightAt(x+forward.x*1.8,z+forward.z*1.8,t), hB behind. Pitch around local X? Boat forward local +z, pitch (rotation.x) positive? Need sign. Slope along forward: dh/dforward = (hF-hB)/(3.6). To align boat's local +z with slope upward, rotation.x? For object local +z, rotation.x positive rotates +z toward -? Rotation X: y' = y cos - z sin, z'= y sin+z cos. A point at +z gets y' = -z sin? Actually vector (0,0,1) rotated X angle: (0, -sin? Let's compute standard: y' = y cosθ - z sinθ = -sinθ; z'= y sinθ+z cosθ=cosθ. So positive rotation.x tilts +z downward (negative y). To have front higher when slope positive, need rotation.x negative. So pitch = -atan(slopeForward) maybe. Roll around local z? For local +x, rotation.z positive: x'=cos, y'=sin, so +x rises. Slope right positive => roll positive. So roll = atan(slopeRight). But group rotation order YXZ? Set rotation.order='YXZ'; rotation.y=yaw; rotation.x=pitch; rotation.z=roll. Good. Need sample with boat yaw. Could just use world x/z for front/back ignoring yaw? Requirement sample in front/behind/beside hull. Better with yaw.

Boat y = heightAt(x,z,t)+0.15 maybe hull waterline. Hull ellipsoid center y=0.1, bottom -0.35, waterline around 0.0. Constant offset maybe 0.18. Good.

Need boat stays within 25 origin: x=12,z=14 distance 18.4. fine. Could drift slowly with sin but not necessary. "may drift slowly" optional. Keep fixed.

Island: procedural centered origin, 30-50 across, peak 5-15. Need mesh with vertex colors. Could create radial grid or PlaneGeometry displaced. Better custom radial mesh with rings/segments, irregular radius. Need receive shadows. Use BufferGeometry with vertices rings. Center peak. Radius max ~22 (44 across). Height function: base radius 22 with noise. Height = peak * (1 - r/R)^? plus noise, below water at edges. Need sand near water, grass higher, rock peak. Vertex colors based height and slope maybe. Need normals computed. MeshStandardMaterial vertexColors, roughness. Receive shadow. Cast maybe.

Could create grid plane 50x50 segments 128? But island should slope into sea, edges below water. Use PlaneGeometry(52,52,128,128) rotated, displace y with radial function plus noise. That's 16k vertices, fine. But square edges visible? Height below water at edges, ocean covers. Vertex colors based y. Simpler. Need island centered origin. Height function:
r = sqrt(x^2+z^2)
R = 21 + 2*sin(angle*3)+... irregular
t = clamp(1 - r/R,0,1)
base = 12 * smoothstep? peak 12. `h = 13.0 * Math.pow(t, 1.35)` maybe at center 13, at r=0.8R t=.2 -> 13*.2^1.35=1.45. At r=R 0. Add noise: `+ (noise2(x*0.18,z*0.18)-0.5)*1.8*t` and smaller. At edges negative? Set h -= 1.2*(1-t?) Actually want slope into sea: at r>R, h = -2 - (r-R)*0.15 maybe. For plane vertices beyond R, below water. Use if r>R: h = -1.5 - (r-R)*0.25. At R h maybe 0? Need continuous: at r=R t=0 base 0, noise maybe. Could set h = -0.8 - (r-R)*0.3. At r=R -0.8, water covers. Good. Island visible radius where h>0 slightly less than R. Across ~40. Peak 13. Good.

Need sand near water: color based height:
if h < 0.6 sand (0.76,0.65,0.42)
if h < 2.2 mix sand/grass
grass (0.12,0.35,0.12)
rock above 8 or steep slope (0.35,0.33,0.3)
Need vertex colors in linear? MeshStandardMaterial vertexColors expects linear? Colors set via Color.setRGB maybe in sRGB? Three Color setRGB with colorSpace? Could use new THREE.Color(hex) which converts? In recent three Color(hex) assumes sRGB? Actually Color.setHex(hex, colorSpace=SRGBColorSpace) converts to working linear? I think yes. Use color.setHex. Or setRGB values are linear? Simpler use Color().setHSL etc. For vertex colors, set from Color objects. Fine.

Need maybe add some rocks? Not required. Could add a few boulders as meshes? But island must receive shadows. Additional meshes okay but maybe not needed. Graphics quality. Add rocks maybe 5 dodecahedrons around shore, cast/receive. But leaves instanced. Could add. But keep.

Palm trees: at least 5, curved trunk and crown leaves. All leaves one InstancedMesh >=30. Need trunks as meshes maybe each palm group. Leaves instanced. Need sway update matrices every frame. Need expose __leaves. Need design.

Create 6 palms positions on island where height > maybe 1.5 and < 7. Need sample island height function. Use deterministic positions. Need trunk curved: use TubeGeometry along CatmullRomCurve3, brown material. Each trunk mesh cast shadow. Crown leaves: one InstancedMesh with leaf geometry. Need all leaves all palms. At least 30 instances: 6 palms * 7 leaves =42. Leaf geometry: could use custom curved plane or `PlaneGeometry(0.35, 2.2, 1, 4)` and bend vertices? But InstancedMesh matrices can orient. Need leaves look palm-like. Create leaf geometry as a tapered curved blade along local +Y? Use PlaneGeometry(0.5, 2.4, 1, 6), translate y=1.2 so base at origin, bend along z based y, taper width. But PlaneGeometry vertices; modify positions: for each vertex, y from 0..2.4, x width * (1 - y/2.4*0.8), z = sin(y/2.4*pi)*0.35? Need leaf extends outward from crown. We can orient instance with quaternion. Geometry local +Y is length. Base at origin. Use MeshStandardMaterial color green, side DoubleSide, roughness. InstancedMesh castShadow true, receive maybe. Leaves need sway by updating matrices every frame. Need store per-instance base transform (position, quaternion, scale) and phase. Each frame compose matrix with additional rotation around local? Could apply sway as rotation around base. For each leaf, base quaternion orient outward/down. Add sway quaternion around local X or Z? Need update matrices.

Simpler: leaf geometry along +Y, base at origin. For each palm crown at trunk top. For each leaf i, base quaternion = Euler? We want leaf radiate outward and droop. Use quaternion setFromEuler(new Euler(tilt, yaw, 0, 'YXZ'))? Local +Y rotated by tilt around X then yaw around Y. If tilt ~ 1.0 rad (57°) from vertical, leaf points outward/down? Rotation X positive tilts +Y toward +Z? Vector (0,1,0) rot X: y'=cos, z'=sin. So +Z. Then yaw rotates around Y. Good. Add droop maybe geometry curved. Base quaternion. Sway: multiply by quaternion from Euler(swayX, 0, swayZ) in local? `q.copy(baseQ).multiply(swayQ)` where swayQ around local X/Z small. This rotates leaf around base. Need update matrix. Use temp Object3D? For performance 42 fine. Use Matrix4 compose(position, quaternion, scale). Set instanceMatrix. Need `instanceMatrix.needsUpdate = true`. Also maybe compute bounding sphere? InstancedMesh frustum culling maybe. Set frustumCulled=false? Since matrices update and bounding sphere initial maybe okay. Set false to avoid disappearing. Good.

Need palm positions. Use islandHeight function. Choose positions manually with r ~ 8-15. Need ensure above water. e.g.
(-7, 6), (5, 9), (10,-4), (-11,-5), (2,-12), (-3, 13)? Need island radius ~21. Heights maybe. Use deterministic. Need not on top too high? Palms at h 2-6. Use function.

Trunk curved: define base at (x, h, z), top offset maybe (dx, h+4.5, dz) with curve. Use CatmullRomCurve3 points:
p0 base
p1 base + (0.2,1.5,0.1)
p2 base + (0.7,3.0,0.3)
p3 top = base + (1.2,4.5,0.6) maybe lean.
TubeGeometry(curve, 12, 0.16, 6, false). Trunk material brown. Cast shadow. Crown position = curve.getPoint(1) (top). Store.

Need leaves count per palm maybe 8 => 48. At least 30. Good.

Need leaves all one InstancedMesh. Use count = palms.length*8. Set matrices initial and update.

Need leaf geometry. Let's design:
const leafGeo = new THREE.PlaneGeometry(0.55, 2.6, 1, 8);
leafGeo.translate(0,1.3,0); // base at 0, extends +Y
const pos = leafGeo.attributes.position;
for each vertex: y = pos.getY; t=y/2.6; widthFactor = 1 - t*0.85 maybe; x *= widthFactor; z = Math.sin(t*Math.PI)*0.45 + t*t*0.2? Actually curve downward? Local z. Use z = Math.sin(t*Math.PI)*0.35; maybe. Need normals recompute. Since PlaneGeometry has 2 columns, width taper. Fine. Material side DoubleSide, color 0x2f7d32, roughness .8. Could add slight emissive? no.

Need leaf base at crown. Orientation: quaternion from Euler(tilt, yaw, roll?) Use `new THREE.Euler(1.05 + random*0.25, yaw, 0, 'YXZ')`? Euler order YXZ means yaw then tilt? Three Euler order 'YXZ' applies? Quaternion setFromEuler. Need leaf +Y. If yaw around Y then tilt around X? With order YXZ, rotation matrix = Y * X * Z? Actually order 'YXZ' means rotations applied? It constructs q = qY * qX * qZ? For vector, qY*qX. So local +Y first X tilt then Y yaw. Good. Use Euler(tilt, yaw, 0, 'YXZ'). This points outward at yaw. Good. Add droop via geometry.

Sway: `swayQ.setFromEuler(new Euler(Math.sin(t*1.3+phase)*0.08, 0, Math.cos(t*1.1+phase)*0.06));` multiply base. But if multiply base * sway local axes. Good. Need maybe wind direction. Fine.

Need island receives shadows. MeshStandardMaterial vertexColors. receiveShadow true. castShadow maybe true? Island can cast onto itself/water? Water custom doesn't receive shadows (ShaderMaterial no shadow). Requirement island receives shadows. Set receiveShadow. Maybe castShadow true for island? Could, but large. Not necessary. Boat casts shadows onto island? Sun shadow camera covers. Water won't show shadows. Could add fake? Not required. Boat meshes cast shadows. Island receive. Good.

Need sky sun visible. Use sky dome shader. Need sun direction uniform. Sky dome radius maybe 500, camera far 1000. Scene fog far 360; sky material fog false. Use depthWrite false, side BackSide. Render order -1. Need sun disc. Fragment:
vec3 dir = normalize(vWorldPosition);
float h = clamp(dir.y,0,1);
vec3 zenith = vec3(0.08,0.28,0.62); horizon=vec3(0.72,0.84,0.92); maybe with tone mapping.
sky = mix(horizon, zenith, pow(h,0.55));
sunDot = max(dot(dir, uSunDir),0.0);
sun disc = smoothstep(0.9993,0.9998,sunDot) maybe angular radius ~2°. Add glow pow(sunDot, 350)*0.8 + pow(sunDot,20)*0.15.
color += sunColor * (disc*5 + glow)
Maybe horizon haze.
Need include tonemapping/colorspace. Colors linear? If set values, tone mapping. Fine.

DirectionalLight color warm 0xfff2d0 intensity maybe 3.0? Three r155 physically correct lights? Since r155 useLegacyLights false default, intensity units. DirectionalLight intensity 3 maybe. Hemisphere 0.6. Ambient maybe 0.2. Renderer toneMappingExposure maybe 1.0. Need good.

Need shadows: renderer.shadowMap.enabled = true; type PCFSoftShadowMap. Sun castShadow true. shadow.mapSize 2048. camera left/right etc. Need target. Add sun.target to scene? DirectionalLight target default at 0,0,0; if not added? It is Object3D, target matrixWorld maybe identity if not in scene? Default target at origin, matrixWorld identity, okay. But add target to scene for safety. Position sunDir*80. shadow camera near 1 far 200. left -45 right 45 top 45 bottom -45. Need cover island and boat. Boat at (12,14) within 45. Good. Shadow bias -0.0005, normalBias 0.02.

Need renderer set size, pixel ratio min(devicePixelRatio,2) maybe mid GPU. Use antialias true. outputColorSpace = SRGBColorSpace. toneMapping = ACESFilmicToneMapping; exposure 1.0. shadowMap. Append canvas. CSS? Page no other HTML. Could set body margin 0, overflow hidden via style. That's okay. Canvas display block. Need no external assets.

Camera exactly (35,12,35), lookAt(0,2,0). fov 50, near .1 far 1000. Aspect. No controls needed. Keep view. Could add subtle camera? No, keep exact. No movement.

Animation loop: use renderer.setAnimationLoop((timeMs)=>{ ... }). Need delta/elapsed. Use clock? `const clock = new THREE.Clock();` In loop `const dt = Math.min(clock.getDelta(),0.05); waveTime += dt;` But first frame delta maybe. Use elapsed? Requirement motion delta/elapsed. Use clock. Need after first frame rendered set __ready true. In loop after renderer.render, if !ready set true. Good.

Need update boat each frame using waveTime. Boat y etc. Leaves update using waveTime or elapsed. Ocean uniform uTime = waveTime. Maybe water time should match `time()` returns waveTime. Good.

Need ocean heightAt exposed. `window.__ocean = { heightAt, time: () => waveTime }`. Need heightAt function uses same constants. Shader constants manually. Must ensure exact match. Could generate GLSL string from JS constants to avoid mismatch? In TS, define WAVES and build shader string with template. That ensures same. But GLSL compile with constants. Use `const waveGLSL = WAVES.map(...).join('\n')`. Need careful. Or hardcode and JS same. Better generate.

Define interface Wave { dirX:number; dirZ:number; wavelength:number; amplitude:number; omega:number; }
const WAVES = [...]
function heightAt(x,z,t) { let h=0; for (const w of WAVES) { const k=Math.PI*2/w.wavelength; const phase=k*(w.dirX*x+w.dirZ*z)-w.omega*t; h += w.amplitude*Math.sin(phase); } return h; }
Shader:
float waveHeight(vec2 p) {
 float h=0.0;
 ${WAVES.map(w=>`{ float k=${...}; float phase=k*dot(vec2(${w.dirX},${w.dirZ}), p) - ${w.omega}*uTime; h += ${w.amplitude}*sin(phase); }`).join('\n')}
 return h;
}
Normal:
vec2 grad=vec2(0.0);
for each: phase; grad += dir * (amp*k*cos(phase));
return normalize(vec3(-grad.x,1.0,-grad.y));
Need GLSL float constants with enough decimals. Use helper `f(n)=n.toFixed(8)`. For dir. Good.
Crest varying = h.

Need vertex shader:
uniform float uTime;
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vWaveHeight;
${waveHeightGLSL}
${waveNormalGLSL}
void main() {
 vec3 p = position;
 float h = waveHeight(p.xz);
 p.y += h;
 vec3 n = waveNormal(p.xz);
 vec4 worldPosition = modelMatrix * vec4(p,1.0);
 vWorldPosition = worldPosition.xyz;
 vNormal = normalize(mat3(modelMatrix) * n);
 vWaveHeight = h;
 gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
Need plane geometry rotated so p.y ~0. `PlaneGeometry(600,600,256,256); geometry.rotateX(-Math.PI/2);` Then positions x,z. Good. But plane geometry after rotate has y=0. modelMatrix identity. Fine.

Fragment:
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyHorizon;
uniform vec3 uSkyZenith;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying...
Need skyColor function:
vec3 skyColor(vec3 dir) {
 float h=clamp(dir.y,0.0,1.0);
 vec3 col=mix(uSkyHorizon,uSkyZenith,pow(h,0.55));
 float sunDot=max(dot(normalize(dir),uSunDir),0.0);
 col += vec3(1.0,0.85,0.6)*pow(sunDot,180.0)*1.5;
 return col;
}
But reflection R.y maybe negative? clamp.
Water:
vec3 N=normalize(vNormal);
vec3 V=normalize(cameraPosition-vWorldPosition);
float fresnel = 0.02 + 0.98*pow(1.0-max(dot(N,V),0.0),5.0);
vec3 R=reflect(-V,N);
vec3 sky=skyColor(R);
float depthMix = smoothstep(-0.6,0.9,vWaveHeight);
vec3 base=mix(uDeepColor,uShallowColor,depthMix*0.65);
vec3 color=mix(base, sky, clamp(fresnel,0.0,0.92));
vec3 H=normalize(uSunDir+V);
float spec=pow(max(dot(N,H),0.0),220.0);
color += vec3(1.0,0.9,0.7)*spec*4.0;
float foam = smoothstep(0.55,0.85,vWaveHeight) * (0.55+0.45*sin(vWorldPosition.x*2.7+vWorldPosition.z*3.1+uTime*1.8));
foam += smoothstep(0.75,0.95,vWaveHeight)*0.4;
color = mix(color, vec3(0.9,0.95,0.95), clamp(foam,0.0,0.8));
Fog:
float dist = distance(cameraPosition, vWorldPosition);
float fogFactor = smoothstep(uFogNear,uFogFar,dist);
color = mix(color,uFogColor,fogFactor);
gl_FragColor=vec4(color,1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
Need if using `cameraPosition` built-in in ShaderMaterial? Yes. `modelMatrix`, `viewMatrix`, `projectionMatrix`, `cameraPosition` built-in. Good.

Potential issue `vNormal` name conflicts? no.

Sky shader:
vertex varying vWorldPosition; worldPosition = modelMatrix*vec4(position,1). gl_Position...
fragment uniforms uSunDir, colors. `vec3 dir=normalize(vWorldPosition);` Since sphere centered origin. But camera not at origin; for sky dome, direction from camera should be normalize(vWorldPosition - cameraPosition) for correct. Use that. Sphere radius 500, camera at 35,12,35. Use normalize(vWorldPosition - cameraPosition). Good. Sun visible. Add sun disc. Need sun direction matches light. Use same normalized.

Sky colors need maybe linear values. If using hex convert? We'll define THREE.Color and pass. But ShaderMaterial uniform colors are linear? If `new THREE.Color(0x87b8e8)` in r152 with color management converts sRGB to linear. Good. Use color objects. For shader constants maybe use uniforms. For ocean colors too. Could use uniforms. Need update? static.

Need `uSkyHorizon` etc. Use new THREE.Color(0xbfd9e6) etc. Note Color constructor with hex converts to linear working color space if color management enabled. Good.

Need fog color match sky horizon. scene.fog = new THREE.Fog(0xbfd9e6, 90, 360). But with tone mapping, fog color linear? Three handles. Ocean uniform uFogColor = scene.fog.color (linear). Good.

Need sky material toneMapped? ShaderMaterial toneMapped default true? I think yes. Include chunks. If not, okay.

Need renderer physically correct? `renderer.useLegacyLights` removed? Avoid.

Need create materials. MeshStandardMaterial for island with vertexColors. Need color attribute. Build geometry.

Island geometry details:
const ISLAND_SIZE=54; segments=128 maybe 129x129=16641 vertices. PlaneGeometry(54,54,128,128); rotateX(-PI/2). For each vertex x,z. Compute height. Need color. Use `const colors = new Float32Array(count*3);` set. Need normals computeVertexNormals. Material `new THREE.MeshStandardMaterial({ vertexColors:true, roughness:0.95, metalness:0.0, flatShading:false })`. Maybe add `map` none. Receive shadow. `mesh.castShadow = true`? If island casts shadow on itself and water? Water doesn't receive. Could set castShadow false to save. Requirement island receives shadows. Set receiveShadow true. Maybe castShadow true for palms? Trunks/leaves cast. Island cast not necessary. But sun shadow map includes island? It receives. Fine.

Height function with deterministic noise. Need no external. Implement hash/noise:
function hash2(x:number,z:number){ const s=Math.sin(x*127.1+z*311.7)*43758.5453; return s-Math.floor(s); }
function valueNoise(x,z){ ... bilinear interpolation of hash at integer lattice; smoothstep. }
function islandHeight(x,z) {
 const r=Math.hypot(x,z);
 const angle=Math.atan2(z,x);
 const R=21.5 + 1.8*Math.sin(angle*3.0+0.7)+1.2*Math.sin(angle*5.0-1.2)+0.8*Math.cos(angle*7.0);
 if (r > R) return -1.2 - (r-R)*0.35;
 const t = 1 - r/R;
 let h = 12.5 * Math.pow(t, 1.45);
 h += (valueNoise(x*0.16+10, z*0.16-4)-0.5)*2.2*t;
 h += (valueNoise(x*0.45-3, z*0.45+7)-0.5)*0.7*t;
 // maybe central peak sharper
 h += 1.5 * Math.exp(-r*r/18.0); // adds peak
 // ensure below at edge? At r=R t=0 h=0 + exp small. For r just inside R h positive small. At r>R negative. There's discontinuity at R: inside h ~0.5? exp(-R^2/18) negligible. noise term t=0. h=0. outside -1.2. Discontinuity -1.2 at R; plane vertices may show cliff underwater, hidden. Fine. But at shoreline, water covers. Could smooth: if r>R return -0.8 -...; inside at R 0. There is vertical step underwater. Fine.
 return h;
}
Need island radius across 43-47. Peak maybe 14. Good.

Color:
const h = y; slope? Could compute approximate normal after compute? Color before normals. Use height thresholds and noise.
if h < 0.35: sand wet dark? `color.setHex(0xc2a56b)` maybe.
else if h < 1.8: mix sand to grass.
else if h < 8.5: grass with variation.
else rock.
Need use Color.lerp. Use temp colors. `const sand = new THREE.Color(0xd8c08a); const wetSand=...; const grass=...; const rock=...;` But Color values linear. Vertex colors attribute expects linear. Good.
For each vertex:
let c = new THREE.Color();
if (y < 0.2) c.copy(wetSand).lerp(sand, smoothstep(-0.5,0.4,y))? Actually below water not visible.
else if y<1.6 c.copy(sand).lerp(grass, smoothstep(0.8,1.8,y));
else if y<8.5 c.copy(grass).lerp(rock, smoothstep(6.5,10.5,y));
else c.copy(rock);
Add variation: multiplyScalar(0.85+0.3*noise). Need clamp.
Maybe steep slopes rock: compute slope from height samples? Could approximate after normals but color before. Use `const slope = Math.abs(islandHeight(x+0.5,z)-islandHeight(x-0.5,z)) + ...`; if slope>1.2 mix rock. But expensive 16k*4 okay. Could skip. Height enough.

Need maybe island mesh position y=0. Water at 0. Good.

Palm placement: Need find positions with islandHeight > 1.2 and < 7 maybe. Use predefined polar coordinates. Could manually choose and adjust. Let's calculate approximate heights? Island radius ~21.5. At r=10, t=1-10/21.5=.535, h=12.5*.535^1.45. ln .535=-.625*1.45=-.906 exp=.404*12.5=5.05 plus noise. Good. r=14 t=.349, ^1.45=.219*12.5=2.74. Good. Choose r 8-15. Need not too high. Positions:
angle 0.3 r=10 -> (9.55,2.95)
angle 1.4 r=12 -> (2.0,11.8)
angle 2.5 r=11 -> (-8.8,6.6)
angle 3.6 r=13 -> (-11.6,-5.8)
angle 4.7 r=10 -> (-0.1,-10.0)
angle 5.7 r=14 -> (11.7,-7.9)
Maybe 6. Need islandHeight at these >0. Use function. Could in code loop and if h<1.2 adjust? Simpler use polar and base y = islandHeight. If below water, skip? Need at least 5. Use fixed and likely. Could define positions and for each y = islandHeight; if y<0.8 maybe y=0.8? But trunk base should on island. Better choose. We can compute approximate with noise unknown. Use r=9-12 to ensure. 6 palms at r 9-12. Across. Good.

Palm trunk height 4.2-5.5. Peak island 13, palms on slopes. Crown top y base+4.5. Fine.

Need all leaves instanced. Need leaf count = palms.length * 8 =48. `const leafMesh = new THREE.InstancedMesh(leafGeo, leafMat, leafCount);` Set castShadow true, receiveShadow false maybe. `leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` frustumCulled=false. Add to scene. Expose.

Need store leaf data:
interface LeafInstance { position: THREE.Vector3; quaternion: THREE.Quaternion; scale: THREE.Vector3; phase:number; }
For each palm, crown position. For j 0..7:
yaw = j/8*2PI + palmIndex*0.7 + random? Use deterministic.
tilt = 0.95 + 0.25*Math.sin(j*1.7+palmIndex) maybe.
q.setFromEuler(new Euler(tilt, yaw, 0, 'YXZ'));
position = crown + maybe small offset? base at crown. scale maybe 0.9+0.2*...
phase = palmIndex*1.3+j*0.8.
Need leaves droop. Geometry length 2.6, tilt ~1.0 means mostly horizontal. Good. Some more upright? Could vary tilt 0.7-1.25.

Sway update:
const swayEuler = new THREE.Euler();
const swayQuat = new THREE.Quaternion();
const mat = new THREE.Matrix4();
for each leaf:
 swayEuler.set(Math.sin(waveTime*1.4+phase)*0.07, 0, Math.cos(waveTime*1.1+phase*1.3)*0.05);
 swayQuat.setFromEuler(swayEuler);
 q.copy(base).multiply(swayQuat);
 mat.compose(pos, q, scale);
 leafMesh.setMatrixAt(i, mat);
leafMesh.instanceMatrix.needsUpdate = true;
Need maybe also trunk sway? Not required. Could sway leaves only. Good.

Need boat shadows. Build:
const boat = new THREE.Group();
boat.position.set(12,0,14); // y updated
boat.rotation.order='YXZ'; boat.rotation.y=0.55;
Hull: `new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), hullMat);` scale.set(0.72,0.42,2.05); position.y=0.05. But sphere full, deck covers top. Maybe hull color white with red bottom? Could use two meshes? At least 3. Hull mesh cast. Add deck box `BoxGeometry(1.15,0.12,3.2)` at y=0.38. Cabin `BoxGeometry(0.85,0.55,1.1)` at y=0.72,z=-0.35. Mast cylinder radius .05 height 3.2 at y=2.0,z=0.2. Sail: triangular shape in x-y plane? Need orientation. Boat forward +z, sail plane maybe x-y at z=0.2. Use BufferGeometry triangle vertices (0,0,0), (0,2.4,0), (1.4,0.2,0)? But sail should be vertical, plane x-y. Add mesh with material DoubleSide. Position at mast. Could use `THREE.Shape` with points (0,0),(0,2.4),(1.5,0.2) and ShapeGeometry, then mesh at mast base. ShapeGeometry lies XY. Good. Sail cast shadow. Need maybe boom cylinder. Add. At least 5 meshes. All castShadow. receive maybe.

Need boat group y offset. If hull sphere center at 0.05 and vertical radius .42, bottom -0.37. Waterline should cut hull. Group y = h + 0.18 => bottom h-0.19, top h+0.65. Good. Deck at h+0.56. Fine. Constant offset 0.18. Requirement y = heightAt + constant offset. Yes.

Pitch/roll sample:
const yaw = boat.rotation.y; forward = (sin yaw, cos yaw) in x,z; right = (cos yaw, -sin yaw)? Let's verify local +x after yaw: rotation Y matrix: x' = cos*x + sin*z? Three rotation Y: x' = cos*x + sin*z; z' = -sin*x + cos*z. For local +x (1,0,0) -> (cos,0,-sin). Yes right=(cos, -sin). local +z -> (sin, cos). Good.
const sampleDist=1.8;
hF=heightAt(x+forward.x*d, z+forward.z*d,t)
hB=heightAt(x-forward.x*d,...)
hR=heightAt(x+right.x*d*0.7? width 0.7, z+right.z*d*0.7)
hL=...
slopeF=(hF-hB)/(2*d)
slopeR=(hR-hL)/(2*d*0.7?) Use width sample 0.7. `const halfBeam=0.75`.
pitch = -Math.atan(slopeF); roll = Math.atan(slopeR); Maybe clamp to ±0.35 to avoid extreme. `boat.rotation.x = THREE.MathUtils.clamp(-Math.atan(slopeF), -0.35,0.35);` `rotation.z = clamp(Math.atan(slopeR),...)`.
Need group rotation order YXZ. Setting rotation.y fixed each frame? Set once. In loop set x,z. Good.

Could add slight bobbing? y follows. No extra.

Need boat stay within 25. Fixed.

Need sun direction and sky. Let sunDir = new THREE.Vector3(-0.55,0.72,-0.42).normalize(); But directional light position = sunDir*90. If sunDir y .72, x -.55,z-.42. Camera at +x,+z looking origin. Sun is behind island (negative x,z) and high. Visible above island? Camera view direction from (35,12,35) to (0,2,0): (-35,-10,-35), normalized (-.69,-.2,-.69). Sun dir (-.55,.72,-.42). Dot with view? The sun is more upward, likely visible upper left. Good. But sky dome sun disc at direction from camera. Fine.

Shadow camera: DirectionalLight shadow camera orientation looks from light position to target. left/right ±45. Near 1 far 200. Light at distance 90. Island radius 22, boat 18. Shadow camera orthographic width 90 covers. Good. mapSize 2048. `sun.shadow.camera.near=1; far=200;` `sun.shadow.bias=-0.0004; normalBias=0.03`. Need `sun.shadow.camera.updateProjectionMatrix()`? after setting. Do.

Need hemisphere light: `new THREE.HemisphereLight(0xbdd7ff, 0x4a5a3a, 1.2)` maybe. Ambient maybe 0.15. With physically correct, hemisphere intensity 1.0. Sun 3.0. Tone mapping exposure 1.1. Need not overblown.

Need renderer outputColorSpace = THREE.SRGBColorSpace; toneMapping = THREE.ACESFilmicToneMapping; toneMappingExposure=1.0. `renderer.shadowMap.type = THREE.PCFSoftShadowMap`.

Need window resize. `window.addEventListener('resize', onResize);` set camera.aspect, updateProjectionMatrix, renderer.setSize. Also pixel ratio maybe. Use `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` on init and resize? On resize setPixelRatio maybe. Fine.

Need expose. `(window as any).__scene = scene;` etc. `__ocean`, `__boat`, `__island`, `__leaves`, `__sun`. Also maybe `__ready`.

Need compile strict. Need no unused? tsc noUnused? Not specified, only strict. `strict` doesn't include noUnused. Fine.

Need TypeScript types for window any. Use `(window as any)`. Good.

Potential issue ShaderMaterial uniforms with THREE.Color. fine.

Need `renderer.setAnimationLoop((time: number) => { ... });` Type signature maybe `(time: number, frame?: XRFrame)`. Fine.

Need delta: `const clock = new THREE.Clock();` In loop `const dt = Math.min(clock.getDelta(), 0.05); waveTime += dt;` But `clock.getDelta()` first call after start maybe. Good. Leaves use waveTime. Boat uses waveTime. time() returns waveTime. Shader uTime = waveTime. After render ready. Good.

Need maybe initial render before loop? setAnimationLoop will render. First frame ready after render. Good.

Need water plane segments 256x256 = 65k vertices, 130k triangles. Mid GPU okay. Shadow map 2048. Island 128x128 16k. Fine. Could use 192 segments? Requirement at or below 256. Use 256 for quality. Ocean 600. Good.

Need far plane 1000, sky radius 500. Fog far 360. Camera far 1000. Good.

Need no external assets. All procedural.

Need maybe use `THREE.MathUtils.smoothstep`? There is smoothstep(x,min,max). Could use custom.

Need sky dome not affected by fog. ShaderMaterial fog false default. Good. Render order -1, depthWrite false. But if depthTest true and sphere at 500, it will be behind. Fine. Could set `depthWrite:false`, `side:BackSide`. It will render. Need `frustumCulled=false` maybe sphere contains camera; bounding sphere radius 500, camera inside, frustum culling might cull? For BackSide sphere, bounding sphere intersects. Fine. Set false safe.

Need ocean plane at y=0, extends 600. Sky sphere radius 500, ocean extends beyond sky? Camera far 1000, ocean edge 300 from origin, sky radius 500. Ocean plane corners distance 424, within sky. Horizon at 300, fog far 360. Sky visible beyond. Good. But ocean plane 600x600 centered origin extends ±300. Camera at (35,35) inside. Far ocean edge distance from camera ~? 300. Fog far 360. Good.

Need water plane at y=0 with waves ±0.86. Island shoreline. Boat.

Potential issue ocean shader vertex displacement but normals computed analytic. Good.

Need foam near shore plus. Could add radial shore foam? Since island irregular, maybe not. Crest foam enough.

Need "deep/shallow color" yes.

Need "Fresnel reflection of sky" yes.

Need "specular highlight from sun" yes.

Need "sky gradient with visible sun position" yes.

Need "sun matching sky sun direction" same uniform.

Need "island receives shadows" yes.

Need "boat meshes cast shadows" set all. Need traverse after building: `boat.traverse(obj => { if ((obj as THREE.Mesh).isMesh) { obj.castShadow=true; obj.receiveShadow=true; } });` Type guard. Or set individually. Use helper.

Need leaves cast shadows. InstancedMesh castShadow true. Good.

Need palm trunks cast. Set.

Need maybe leaves material `alphaTest`? Plane geometry no texture, solid. DoubleSide. Good. Could look like paddles. Fine.

Need "curved trunk and crown of leaves" yes.

Need "all leaves one InstancedMesh with at least 30 instances" 48. Good.

Need "sway by updating instance matrices every frame (instanceMatrix.needsUpdate=true)" yes.

Need "island about 30-50 units across" our diameter ~43-47. Good.

Need "peak 5-15 above water" 12.5+1.5=14 maybe. Good.

Need "boat about 4 units long" hull length 4.1. Good. At (12,0,14). Group y updated. Within 25. Good.

Need "heightAt returns vertical displacement shader applies at undisplaced position (x,z) at wave time t" yes. Shader uses p.xz before displacement. Good.

Need "time returns wave time seconds shader uses right now" yes.

Need "same wave function exposed to JS" yes.

Need "sum at least 3 directional waves different directions wavelengths speeds" yes.

Need "crest-to-trough 0.5 to 2" sum max 1.72. Good.

Need "large water at least 400x400 centered origin" 600. Good.

Need "ocean grid <=256" 256. Good.

Need "shadow maps <=2048" 2048. Good.

Need "camera exactly (35,12,35) looking at (0,2,0)" yes.

Need "renderer canvas append body" yes. Page no other HTML. We can set body styles. Good.

Need "setAnimationLoop" yes.

Need "After first frame rendered __ready true" yes.

Need compile strict zero errors. Need be careful with types.

Let's write code. Need decide imports. `import * as THREE from 'three';` no addons needed. Good.

Potential TS issues:
- `const pos = leafGeo.attributes.position;` type BufferAttribute | InterleavedBufferAttribute. Both have getX etc. `pos.setZ` exists? BufferAttribute has setZ, InterleavedBufferAttribute has setZ? I think yes. Could cast `const pos = leafGeo.getAttribute('position') as THREE.BufferAttribute;` to be safe. Use `leafGeo.getAttribute('position') as THREE.BufferAttribute`.
- `geometry.attributes.position` similar.
- `mesh.material` etc.
- `boat.traverse((obj) => { if ((obj as THREE.Mesh).isMesh) { const mesh = obj as THREE.Mesh; mesh.castShadow = true; mesh.receiveShadow = true; } });` okay.
- `leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` okay.
- `new THREE.InstancedMesh(leafGeo, leafMat, leafCount)` okay.
- `const leafMesh = ...` expose.
- `const dummy = new THREE.Object3D()` not needed.
- `const q = new THREE.Quaternion();` etc.
- `swayEuler.set(x,y,z)` order? Euler.set(x,y,z,order?) okay.
- `baseQuat.multiply(swayQuat)` modifies. Need copy base each time. Store baseQuat clone.
- `matrix.compose(position, quaternion, scale)`.
- `leafMesh.setMatrixAt(i, matrix)`.
- `leafMesh.instanceMatrix.needsUpdate = true;`.

Need island geometry vertex colors. `const colors = new Float32Array(position.count * 3);` `color.toArray(colors, i*3)`? Color.toArray accepts array and offset. Type maybe number[] | Float32Array. `color.toArray(colors, i*3);` okay. Or set manually. Use `colors[i*3] = c.r; ...`.
Need position attribute after rotate. `const pos = islandGeo.getAttribute('position') as THREE.BufferAttribute;` Loop i. `const x=pos.getX(i); const z=pos.getZ(i);` y set. `pos.setY(i, h);` After loop `pos.needsUpdate = true; islandGeo.computeVertexNormals();` Need color attribute set before compute? doesn't matter. `islandGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));`.
Need plane geometry rotated: `islandGeo.rotateX(-Math.PI/2);` Then positions x,z. Good. But after rotate, original y coordinate becomes z? PlaneGeometry in XY, rotateX(-90): y' = z? Let's compute: rotateX(-90): y' = y cos - z sin = 0 - z*(-1)? Wait original z=0, y' = y*0 - 0*(-1)=0; z' = y sin + z cos = y*(-1)+0 = -y. So plane XY becomes XZ with z=-y. Fine. positions x,z. Good. Height set y. Good.

Need island size 54, segments 128. 129^2=16641. Good.

Need `islandHeight` uses valueNoise. Implement:
function hash2(x:number,z:number):number { const s = Math.sin(x*127.1 + z*311.7)*43758.5453123; return s - Math.floor(s); }
function smooth(t:number){ return t*t*(3-2*t); }
function valueNoise(x,z){
 const xi=Math.floor(x), zi=Math.floor(z);
 const xf=x-xi, zf=z-zi;
 const u=smooth(xf), v=smooth(zf);
 const a=hash2(xi,zi), b=hash2(xi+1,zi), c=hash2(xi,zi+1), d=hash2(xi+1,zi+1);
 return (a*(1-u)+b*u)*(1-v) + (c*(1-u)+d*u)*v;
}
Need deterministic.

Island height:
function islandRadius(angle:number):number { return 21.5 + 1.8*Math.sin(angle*3+0.7)+1.2*Math.sin(angle*5-1.2)+0.7*Math.cos(angle*7+0.3); }
function islandHeight(x,z){
 const r=Math.hypot(x,z);
 const angle=Math.atan2(z,x);
 const R=islandRadius(angle);
 if (r > R) return -1.2 - (r-R)*0.35;
 const t = Math.max(0, 1 - r/R);
 let h = 12.5 * Math.pow(t, 1.45);
 h += 1.8 * Math.exp(-(r*r)/22.0); // central peak? At r=0 1.8, at r=10 exp(-4.5)=.011*1.8=.02. Good. Peak 14.3.
 h += (valueNoise(x*0.16+10, z*0.16-4)-0.5)*2.0*t;
 h += (valueNoise(x*0.45-3, z*0.45+7)-0.5)*0.6*t;
 return h;
}
At r=R, h=0. outside -1.2. Fine. At r=0 h=14.3. Good.

Need palm positions maybe use r and angle. Could compute y. If y < 0.8, maybe move? Use positions:
const palmSpecs = [
 {x: 8.5, z: 3.0},
 {x: 2.0, z: 10.5},
 {x: -8.0, z: 6.0},
 {x: -10.5, z: -5.0},
 {x: 0.5, z: -9.5},
 {x: 10.0, z: -6.5},
];
Need heights. r values 9.0,10.7,10,11.6,9.5,11.9. Heights ~5.5,4.3,4.9,3.5,5.2,3.4. Good. Add noise. Fine.

Palm trunk curve:
const baseY = islandHeight(x,z);
const height = 4.2 + (i%3)*0.5;
const leanX = Math.cos(i*1.7)*0.9;
const leanZ = Math.sin(i*1.7)*0.9;
const p0 = new Vector3(x, baseY-0.1, z);
const p1 = new Vector3(x+leanX*0.2, baseY+height*0.35, z+leanZ*0.2);
const p2 = new Vector3(x+leanX*0.65, baseY+height*0.7, z+leanZ*0.65);
const p3 = new Vector3(x+leanX, baseY+height, z+leanZ);
const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.16, 6, false);
const trunk = new THREE.Mesh(trunkGeo, trunkMat); trunk.castShadow=true; trunk.receiveShadow=true; scene.add(trunk);
const crown = curve.getPoint(1); // top.
Need maybe add coconut? no.

Leaf count. Use 8 per palm. `const leavesPerPalm=8; const leafCount=palmSpecs.length*leavesPerPalm;`.
Leaf data arrays. For each palm:
for j:
const yaw = (j/leavesPerPalm)*Math.PI*2 + i*0.9;
const tilt = 0.85 + 0.35*Math.sin(j*1.7+i*0.8); // 0.5-1.2
const baseQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, yaw, 0, 'YXZ'));
const scale = new THREE.Vector3(0.9+0.15*Math.sin(j*2.1+i), 0.9+0.2*Math.cos(j*1.3+i), 1.0);
position = crown.clone().add(new Vector3(0,0.05,0))? base at crown. Maybe add small random.
phase = i*1.7+j*0.9.
Store.
Need leaf geometry base at 0. Good.

Potential issue leaves all at same crown and plane geometry double side. Good.

Need leaf material color maybe `0x2f8f3a`, roughness .75, metalness 0, side DoubleSide. Could set `alphaTest` no.

Need maybe leaf shadows expensive but 48 instances one draw. Good.

Need sun shadow camera covers palms. yes.

Need boat geometry. Let's detail:
const hullMat = new THREE.MeshStandardMaterial({ color: 0xf2f0e6, roughness:0.45, metalness:0.05 });
const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), hullMat);
hull.scale.set(0.72, 0.42, 2.05);
hull.position.y = 0.05;
boat.add(hull);
Maybe add bottom stripe? Another mesh? Not necessary.
Deck: BoxGeometry(1.2,0.12,3.3), mat wood 0x8a5a2b, pos y=0.38.
Cabin: BoxGeometry(0.9,0.55,1.1), mat white, pos (0,0.7,-0.35). Add roof? maybe.
Mast: CylinderGeometry(0.045,0.06,3.2,8), mat wood, pos (0,2.0,0.25). Actually mast base y=0.4, height 3.2 center 2.0. top 3.6.
Sail: Shape moveTo(0,0), lineTo(0,2.6), lineTo(1.5,0.15), close. ShapeGeometry. Mesh material sailMat (0xf7f2df, side DoubleSide, roughness .8). Position (0.05,0.55,0.25). But shape coordinates x,y; plane at z=0.25. It will be in XY plane, sail extends x positive. Good. Maybe rotate y? no. Cast shadow.
Boom: CylinderGeometry(0.035,0.035,1.6,6) rotate z? A cylinder along Y; to align X, rotation.z=Math.PI/2. Position (0.75,0.55,0.25). Add.
Maybe flag? no.
Boat group. All cast/receive.
Need hull maybe full sphere looks like egg. Deck covers top. Fine.

Boat group position y updated. Rotation y=0.55. Need maybe scale? no.

Need water time. `let waveTime=0;` `const clock = new THREE.Clock();` In loop:
const dt = Math.min(clock.getDelta(), 0.05);
waveTime += dt;
oceanUniforms.uTime.value = waveTime;
updateBoat(waveTime);
updateLeaves(waveTime);
renderer.render(scene,camera);
if (!ready) { ready=true; (window as any).__ready=true; }
Need first frame. Good.

Need updateBoat uses boat.position.x/z. `const x=boat.position.x; const z=boat.position.z;` y set. `boat.position.y = heightAt(x,z,t)+0.18;`
Need sample. Use yaw = boat.rotation.y. But if rotation order YXZ, rotation.y fixed. Good.
`const forwardX = Math.sin(yaw); const forwardZ = Math.cos(yaw); const rightX = Math.cos(yaw); const rightZ = -Math.sin(yaw);`
`const halfLength=1.7; const halfBeam=0.65;`
hF etc. `const slopeForward = (hF-hB)/(halfLength*2);`
`const slopeRight = (hR-hL)/(halfBeam*2);`
`boat.rotation.x = clamp(-Math.atan(slopeForward), -0.32,0.32);`
`boat.rotation.z = clamp(Math.atan(slopeRight), -0.32,0.32);`
Need maybe pitch sign. Fine.

Potential issue boat's local +z forward, but hull length along z. Good.

Need ocean heightAt function uses `WAVES` with dir normalized. Shader constants. Need GLSL string generation. Use function `glslFloat(n:number){ return n.toFixed(8); }`. For negative? fine. Build:
const waveHeightGLSL = `
float waveHeight(vec2 p) {
  float h = 0.0;
  ${WAVES.map((w) => {
    const k = (Math.PI * 2) / w.wavelength;
    return `{ float k = ${glslFloat(k)}; float phase = k * dot(vec2(${glslFloat(w.dirX)}, ${glslFloat(w.dirZ)}), p) - ${glslFloat(w.omega)} * uTime; h += ${glslFloat(w.amplitude)} * sin(phase); }`;
  }).join('\n  ')}
  return h;
}
`;
But inside template literal, `${}` okay. Need no TypeScript issue. `WAVES.map` returns string. Good.
Normal GLSL:
const waveNormalGLSL = `
vec3 waveNormal(vec2 p) {
  vec2 grad = vec2(0.0);
  ${WAVES.map(... `grad += vec2(dirX,dirZ) * (${amp} * ${k} * cos(phase));`).join('\n  ')}
  return normalize(vec3(-grad.x, 1.0, -grad.y));
}
`;
Need phase repeated. Good.

Could combine in one function to avoid duplicate? Fine.

Need ocean vertex shader uses `uTime` declared. Fragment also uses uTime for foam. Both declare uniform. Fine.

Need ShaderMaterial uniforms:
const oceanUniforms = {
 uTime: { value: 0 },
 uSunDir: { value: sunDir.clone() },
 uDeepColor: { value: new THREE.Color(0x031a2a) },
 uShallowColor: { value: new THREE.Color(0x0b6f73) },
 uSkyHorizon: { value: new THREE.Color(0xbfd9e6) },
 uSkyZenith: { value: new THREE.Color(0x2f6fb0) },
 uFogColor: { value: new THREE.Color(0xbfd9e6) },
 uFogNear: { value: 90 },
 uFogFar: { value: 360 },
};
Need `uSunDir` normalized. Good.

Sky uniforms:
uSunDir, uHorizon, uZenith, uSunColor.
Sky shader uses cameraPosition built-in. Good.

Need scene.fog color maybe new THREE.Color(0xbfd9e6). `scene.fog = new THREE.Fog(0xbfd9e6, 90, 360);` Fog constructor color can be Color. Good.

Need maybe background color? Sky dome covers. Set scene.background = new THREE.Color(0xbfd9e6) maybe. But sky dome. Fine.

Need renderer clear color? default black, sky covers. Fine.

Need `renderer.setAnimationLoop(animate);` after all. Need `animate` function uses `renderer.render`. Good.

Need maybe `window.addEventListener('resize', ...)`; remove not needed.

Need `__ready` set after first frame. Good.

Potential issue custom ShaderMaterial with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` requires `gl_FragColor` and maybe `#include <common>`? No. But colorspace_fragment uses `linearToOutputTexel` function defined in prefix? I think yes. In r152, `colorspace_fragment` chunk: `gl_FragColor = linearToOutputTexel( gl_FragColor );`. Function defined in `colorspace_pars_fragment` included in prefix. Good. Tone mapping chunk uses toneMapping function. Good.

Need if ShaderMaterial `toneMapped` default true? Actually Material.toneMapped = true. Good. If not, chunks still compile? The prefix includes tone mapping only if material.toneMapped? WebGLPrograms parameters.toneMapping = material.toneMapped ? renderer.toneMapping : NoToneMapping. If toneMapped false, `toneMapping` function maybe not defined and chunk compile error? We leave default true. Good.

Need sky shader includes tonemapping/colorspace. Good.

Need water ShaderMaterial `fog: false` default. We manually fog. Good.

Need maybe `depthWrite` for ocean true. Good.

Need ocean plane receive shadows? ShaderMaterial no. Not required. Boat shadows not on water. Could be less realistic. Could implement shadow mapping in water shader? Too complex. Requirement only boat meshes cast shadows, island receives. Fine.

Need maybe add contact shadow under boat? Not necessary.

Need maybe add sun lens? no.

Need "good-looking game not demo" Need visual quality. Add details: island vertex colors, palms, boat, water. Maybe add a few rocks and beach? Could add rocks to island. But not necessary. Could add some low-poly rocks around shore for visual interest. But time. Need ensure not too much.

Could add a few `DodecahedronGeometry` rocks with gray material at shoreline, cast/receive. But island already. Maybe add 6 rocks. Not required but improves. However more code. Fine maybe skip to reduce errors.

Need maybe water color and sky. Good.

Need maybe add `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` On mid GPU 2 maybe heavy at 4K. Could cap 1.75. Requirement smooth. Use `Math.min(window.devicePixelRatio, 1.75)`. But quality. 2 okay. Use 2. Maybe 1.5 for performance. Let's use `Math.min(window.devicePixelRatio, 2)`.

Need maybe ocean segments 256, 130k tris. Fine.

Need maybe island segments 128. Fine.

Need maybe shadow map 2048. Fine.

Need maybe antialias true. Good.

Need maybe `powerPreference: 'high-performance'`. Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` In recent three. Good.

Need maybe `THREE.ColorManagement.enabled = true;` default. Not needed.

Need maybe `scene.fog` affects sky? Sky ShaderMaterial fog false. Good.

Need maybe sky dome radius 500 but camera far 1000. Good.

Need maybe ocean plane 600 extends to 300, sky radius 500. At horizon, ocean edge at 300, fog far 360. The sky dome behind. Good.

Need maybe camera at (35,12,35), near island. Island radius 22, camera distance 50. Good. Boat at (12,14) between camera and island? Camera at (35,35), boat at (12,14) closer to origin. Visible. Island center. Good.

Need maybe sun direction and shadows. Sun at (-0.55,0.72,-0.42)*90 = (-49.5,64.8,-37.8). Shadow camera looks at origin. Island and boat. Good.

Need maybe directional light target at (0,0,0). Add target. Good.

Need maybe shadow camera bounds 45. Boat at (12,14) within. Island radius 22. Good. Shadow map covers. `sun.shadow.camera.left=-45` etc. But directional shadow camera is oriented along light direction; orthographic extents in light space. 45 enough. Good.

Need maybe shadow camera far 200. Light distance 90, scene depth. near 1 far 200. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` after setting. Good.

Need maybe `sun.shadow.mapSize.set(2048,2048);` Good.

Need maybe `renderer.shadowMap.enabled = true;` before render. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`.

Need maybe `sun.shadow.bias = -0.0005;` normalBias 0.02. Good.

Need maybe `sun.shadow.camera.near=1; far=200;`. Good.

Need maybe `sun.target.position.set(0,0,0); scene.add(sun.target);`.

Need maybe `sun.position.copy(sunDir).multiplyScalar(90);` But if sunDir normalized. Good.

Need sky sun disc direction. Use same.

Need maybe sun visible but directional light from behind island. Good.

Need maybe sky gradient horizon color. Good.

Need maybe water reflection sky uses same colors. Good.

Need maybe foam. Good.

Need maybe `uTime` in fragment for foam. Good.

Need maybe `vWaveHeight` varying. Good.

Need maybe water normal from waves. Good.

Need maybe `vNormal` world. Since modelMatrix identity. Good.

Need maybe if ocean mesh rotated? Geometry rotated, mesh no rotation. Good.

Need maybe ocean plane position y=0. Good.

Need maybe water plane at y=0 and island below. Good.

Need maybe boat group y updated. Good.

Need maybe leaves update every frame. Good.

Need maybe `leafMesh.instanceMatrix.needsUpdate = true;` after loop. Good.

Need maybe `leafMesh.computeBoundingSphere()`? Not needed if frustumCulled false. Set false.

Need maybe `leafMesh.castShadow = true;` InstancedMesh cast shadows. Good.

Need maybe `leafMesh.receiveShadow = true;` optional. Set true.

Need maybe `leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.

Need maybe initial matrices set before first render. In setup, after creating leaf data, call updateLeaves(0) to initialize. But updateLeaves uses leafMesh and data. Need define function before? Function declarations hoisted. Could call after. Or in animate first frame updates. But before first render, instance matrices default identity? Actually InstancedMesh initializes matrices to identity? It creates identity? I think instanceMatrix array initialized to identity? Maybe. But first animate updates before render. Good. Still call updateLeaves(0) after creation. Need function defined. Function declaration hoisted. Fine.

Need maybe boat initial y before first render? animate updates before render. Good. But set initial y = heightAt(12,14,0)+0.18 maybe. Do.

Need maybe `__boat` group. Good.

Need maybe `__island` mesh. Good.

Need maybe `__leaves` instanced. Good.

Need maybe `__sun` directional. Good.

Need maybe `__ocean` object. Good.

Need maybe `__scene`, `__camera`, `__renderer`. Good.

Need maybe `__ready` false initially? Not required. Could set `(window as any).__ready = false;` before loop. Then true. Good.

Need maybe `window` exists browser. yes.

Need maybe TypeScript DOM lib. yes.

Need maybe `document.body.appendChild(renderer.domElement);` and style. Good.

Need maybe body margin. `document.body.style.margin = '0'; document.body.style.overflow = 'hidden';` Canvas style display block. Good.

Need maybe renderer canvas style width/height 100%. setSize sets. Good.

Need maybe `renderer.domElement.style.display='block';`.

Need maybe no other HTML. Fine.

Potential issue `PlaneGeometry` after rotateX has bounding sphere etc. Good.

Potential issue `ShaderMaterial` with `uniforms` and `vertexShader` template strings containing `#include` at end. Need ensure `#include` directives start at beginning of line? They can have whitespace? Three resolveIncludes regex `/^[ \t]*#include +<([\w\d./]+)>/gm` so okay. Put on new line. Good.

Potential issue `#include <tonemapping_fragment>` after gl_FragColor. Good.

Potential issue `colorspace_fragment` in r160? Yes. If using older three? The import from 'three' latest. Good.

Potential issue `THREE.SRGBColorSpace` exists. yes.

Potential issue `renderer.outputColorSpace` exists. yes.

Potential issue `THREE.ACESFilmicToneMapping`. yes.

Potential issue `THREE.DynamicDrawUsage`. yes.

Potential issue `THREE.CatmullRomCurve3`. yes.

Potential issue `THREE.TubeGeometry`. yes.

Potential issue `THREE.ShapeGeometry`. yes.

Potential issue `THREE.CapsuleGeometry` not used.

Need maybe leaf geometry modification. Let's write:
const leafGeo = new THREE.PlaneGeometry(0.55, 2.6, 1, 8);
leafGeo.translate(0, 1.3, 0);
const leafPos = leafGeo.getAttribute('position') as THREE.BufferAttribute;
for (let i=0; i<leafPos.count; i++) {
 const y = leafPos.getY(i);
 const t = THREE.MathUtils.clamp(y / 2.6, 0, 1);
 const taper = 1.0 - 0.82 * t;
 leafPos.setX(i, leafPos.getX(i) * taper);
 leafPos.setZ(i, Math.sin(t * Math.PI) * 0.38 + t * t * 0.12);
}
leafPos.needsUpdate = true;
leafGeo.computeVertexNormals();
Need PlaneGeometry has 2 columns, x ±0.275. Taper. Good. At base t=0 width full, tip narrow. z curve. Good. Maybe leaf droops? local z positive. Fine.

Need leaf material maybe `side: THREE.DoubleSide`. Good.

Need maybe leaf color variation per instance? InstancedMesh supports instanceColor. Could set colors for variation. Nice. `leafMesh.setColorAt(i, color)` requires instanceColor. Could add. But not necessary. Could improve. Need if setColorAt, material vertexColors? InstancedMesh instanceColor automatically used if present? In three, if instanceColor exists, shader uses. Need material color white? It multiplies. Could set material color 0xffffff and instance colors green variations. But complexity. Simpler material green. Fine.

Need maybe palm trunk material brown. Good.

Need maybe add coconuts? no.

Need maybe island material roughness. Good.

Need maybe water sun specular. Good.

Need maybe sky sun disc. Good.

Need maybe `uSunDir` in sky and ocean same object? Use uniform value sunDir.clone for each. Fine.

Need maybe `sunDir` normalized. `const sunDir = new THREE.Vector3(-0.55, 0.72, -0.42).normalize();`.

Need maybe `sun.position.copy(sunDir).multiplyScalar(90);` But DirectionalLight position is from target. Good.

Need maybe shadow camera target. Good.

Need maybe `sun.shadow.camera.left = -45;` etc. Need `sun.shadow.camera.top=45; bottom=-45;` Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` after. Good.

Need maybe `sun.shadow.mapSize.width=2048; height=2048;` or set. Good.

Need maybe `sun.shadow.radius`? PCFSoft ignores? no.

Need maybe `renderer.toneMappingExposure = 1.05;`.

Need maybe `scene.fog = new THREE.Fog(0xbfd9e6, 90, 360);` But sky horizon color maybe 0xbfd9e6. Good.

Need maybe `scene.background = new THREE.Color(0xbfd9e6);` If sky dome fails. Good.

Need maybe sky dome material `depthWrite:false`, `side:BackSide`, `fog:false`. ShaderMaterial has fog property? yes. Set `fog:false` in params? ShaderMaterial parameters include fog? I think Material has fog boolean, ShaderMaterial constructor accepts. Could set `skyMat.fog = false;` after. Not necessary default false. But okay.

Need maybe ocean material `side: THREE.FrontSide`. Plane rotated -90, normal up? PlaneGeometry normal +Z, rotateX(-90) normal becomes +Y? Let's compute normal (0,0,1) rotateX(-90): y' = -z sin? y' = y cos - z sin = 0 -1*(-1)=1; z'= y sin+z cos=0. So normal +Y. Good. Front side visible from above. Good.

Need maybe island plane normal up. Good.

Need maybe boat hull sphere. Good.

Need maybe sail shape orientation. ShapeGeometry lies XY with normal +Z. Material DoubleSide. Good. Position at z=0.25. Sail visible from camera? Camera at +x,+z, boat yaw .55. Sail plane normal local +z rotated. Double side. Good.

Need maybe boat group rotation order. Set `boat.rotation.order = 'YXZ';` before setting y. Good.

Need maybe boat position y initial. Good.

Need maybe update boat rotation x/z each frame. Good.

Need maybe `boat.rotation.y = 0.55;` fixed. Good.

Need maybe boat stays within 25. x=12,z=14. Good.

Need maybe `heightAt` uses t. Good.

Need maybe `time()` returns waveTime. Good.

Need maybe if tab inactive, clock delta large, clamp 0.05. Good.

Need maybe use elapsed for leaves? waveTime. Good.

Need maybe `renderer.setAnimationLoop(animate);` animate signature `(time: number) => void`. But we don't use time. Could use `_time` to avoid unused? noUnused not. Use `const dt = Math.min(clock.getDelta(), 0.05);` time param unused. Could omit param? setAnimationLoop callback can be `() => {}`? Type expects `(time: number, frame?: XRFrame) => void`; a zero-arg function is assignable. Use `renderer.setAnimationLoop(() => { ... });` Good. But need delta. Clock. Fine.

Need maybe `const clock = new THREE.Clock();` starts on first getDelta. Good.

Need maybe first frame ready after render. Good.

Need maybe `window.__ready` set false before. Good.

Need maybe if error? no.

Need maybe compile with strict. Let's scrutinize TypeScript.

Imports: `import * as THREE from 'three';`

Constants:
interface Wave { dirX: number; dirZ: number; wavelength: number; amplitude: number; omega: number; }
const WAVES: Wave[] = [...]
function glslFloat(value: number): string { return value.toFixed(8); }
const waveHeightGLSL = `...`; uses WAVES.map((wave) => { ... return `...`; }).join('\n  '). Fine.

`const k = (Math.PI * 2) / wave.wavelength;` inside map. Good.

Shader strings. Need no `${}` conflicts. Fine.

`const oceanUniforms = { uTime: { value: 0 }, ... }` Type inferred. `uSunDir: { value: sunDir.clone() }` etc. Good.

`const oceanMaterial = new THREE.ShaderMaterial({ uniforms: oceanUniforms, vertexShader: oceanVertexShader, fragmentShader: oceanFragmentShader });` Good.

`const oceanGeometry = new THREE.PlaneGeometry(600, 600, 256, 256);` Good.

`oceanGeometry.rotateX(-Math.PI / 2);` Good.

`const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);` Good.

`ocean.frustumCulled = false;` maybe because large. Good.

`scene.add(ocean);`

Sky:
`const skyGeometry = new THREE.SphereGeometry(500, 32, 16);` Good.
`const skyMaterial = new THREE.ShaderMaterial({ uniforms: skyUniforms, vertexShader: skyVertexShader, fragmentShader: skyFragmentShader, side: THREE.BackSide, depthWrite: false });` Good.
`const sky = new THREE.Mesh(skyGeometry, skyMaterial);` `sky.frustumCulled=false;` `sky.renderOrder=-1;` `scene.add(sky);`

Lights:
`const sunDir = new THREE.Vector3(-0.55, 0.72, -0.42).normalize();` But skyUniforms uses sunDir before? Need define sunDir before uniforms. Yes.

Order: scene, camera, renderer, sunDir, sky, ocean, island, palms, boat, lights. Need sunDir before sky/ocean. Good.

`const sun = new THREE.DirectionalLight(0xfff1d0, 3.0);` `sun.position.copy(sunDir).multiplyScalar(90);` `sun.castShadow=true;` etc. `scene.add(sun); scene.add(sun.target);` Good.

`const hemi = new THREE.HemisphereLight(0xbdd7ff, 0x4a5a3a, 1.1);` `scene.add(hemi);` Maybe ambient `new THREE.AmbientLight(0xffffff,0.15)`. Good.

Island:
`const islandGeometry = new THREE.PlaneGeometry(54,54,128,128);` `islandGeometry.rotateX(-Math.PI/2);`
`const islandPos = islandGeometry.getAttribute('position') as THREE.BufferAttribute;`
`const islandColors = new Float32Array(islandPos.count * 3);`
Need color objects outside loop:
`const sandColor = new THREE.Color(0xd8c08a);` etc. `const tempColor = new THREE.Color();`
Loop:
`const x = islandPos.getX(i); const z = islandPos.getZ(i); const h = islandHeight(x,z); islandPos.setY(i,h);`
Color:
`if (h < 0.25) { tempColor.copy(wetSandColor).lerp(sandColor, THREE.MathUtils.smoothstep(h, -0.8, 0.4)); }` Wait `THREE.MathUtils.smoothstep(x, min, max)` signature? In three, `smoothstep(x, min, max)`. Yes. But if h below -0.8 returns 0. Good. Use custom `smoothstep` maybe. To avoid confusion, define `function smoothstep(edge0:number, edge1:number, x:number):number`? But THREE.MathUtils.smoothstep exists. Use custom `smoothstep01`? Simpler:
`const sandMix = THREE.MathUtils.clamp((h + 0.8) / 1.2, 0, 1);` etc. Use `THREE.MathUtils.smoothstep(h, -0.8, 0.4)`. I think correct. Let's verify three MathUtils.smoothstep(x, min, max). Yes.
For grass:
`if (h < 1.8) tempColor.copy(sandColor).lerp(grassColor, THREE.MathUtils.smoothstep(h, 0.8, 1.8));`
`else if (h < 8.5) tempColor.copy(grassColor).lerp(rockColor, THREE.MathUtils.smoothstep(h, 6.0, 10.0));`
`else tempColor.copy(rockColor);`
Add variation:
`const variation = 0.85 + 0.3 * valueNoise(x * 0.7 + 20, z * 0.7 - 11);`
`tempColor.multiplyScalar(variation);`
Set colors. Need `tempColor` reused. Good.
`islandPos.needsUpdate = true; islandGeometry.setAttribute('color', new THREE.BufferAttribute(islandColors,3)); islandGeometry.computeVertexNormals();`
`const islandMaterial = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });`
`const island = new THREE.Mesh(islandGeometry, islandMaterial); island.receiveShadow = true; island.castShadow = false; scene.add(island);`
Expose.

Need maybe island material `flatShading:false`. default.

Palms:
Need `const palmSpecs = [...]`; `const trunkMaterial = new THREE.MeshStandardMaterial({ color: 0x6b4a2b, roughness:0.9 });`
`const leafMaterial = new THREE.MeshStandardMaterial({ color: 0x2f8f3a, roughness:0.8, metalness:0.0, side: THREE.DoubleSide });`
`const leavesPerPalm = 8;`
`const leafCount = palmSpecs.length * leavesPerPalm;`
`const leafGeometry = new THREE.PlaneGeometry(0.55, 2.6, 1, 8);` etc.
`const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafCount);` But variable name `leaves` maybe conflicts? no. Expose `__leaves = leaves`.
`leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage); leaves.castShadow=true; leaves.receiveShadow=true; leaves.frustumCulled=false; scene.add(leaves);`
Need leaf data arrays:
`interface LeafData { position: THREE.Vector3; baseQuaternion: THREE.Quaternion; scale: THREE.Vector3; phase: number; }`
`const leafData: LeafData[] = [];`
Loop palms:
`const baseY = islandHeight(x,z);` maybe if below? Use Math.max(baseY, 0.4)? But should be on island. Use baseY.
`const height = 4.2 + (i % 3) * 0.55;`
`const leanX = Math.cos(i * 1.7 + 0.4) * 0.9;`
`const leanZ = Math.sin(i * 1.7 + 0.4) * 0.9;`
`const p0 = new THREE.Vector3(x, baseY - 0.15, z);`
`const p1 = new THREE.Vector3(x + leanX * 0.18, baseY + height * 0.35, z + leanZ * 0.18);`
`const p2 = new THREE.Vector3(x + leanX * 0.62, baseY + height * 0.7, z + leanZ * 0.62);`
`const p3 = new THREE.Vector3(x + leanX, baseY + height, z + leanZ);`
`const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);`
`const trunkGeometry = new THREE.TubeGeometry(curve, 14, 0.16, 6, false);`
`const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial); trunk.castShadow=true; trunk.receiveShadow=true; scene.add(trunk);`
`const crown = curve.getPoint(1);` Note getPoint(1) returns top. Good.
For j:
`const yaw = (j / leavesPerPalm) * Math.PI * 2 + i * 0.9;`
`const tilt = 0.85 + 0.32 * Math.sin(j * 1.7 + i * 0.8);`
`const baseQuaternion = new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, yaw, 0, 'YXZ'));`
`const scale = new THREE.Vector3(0.9 + 0.12 * Math.sin(j * 2.1 + i), 0.9 + 0.18 * Math.cos(j * 1.3 + i * 0.7), 1.0);`
`const position = crown.clone(); position.y += 0.05;` maybe add small radial offset? no.
`leafData.push({ position, baseQuaternion, scale, phase: i * 1.7 + j * 0.9 });`
Need maybe `crown` is Vector3. Good.
After loop, call updateLeaves(0). But updateLeaves function uses `leaves`, `leafData`, temp objects. Define before call? Function declaration hoisted. But temp objects need defined before call. We can define temp objects before call. Or call after all definitions near animate. Simpler after creating leaves and data, define `const leafMatrix = new THREE.Matrix4(); const leafSwayEuler = new THREE.Euler(); const leafSwayQuaternion = new THREE.Quaternion(); const leafQuaternion = new THREE.Quaternion();` Then function updateLeaves. Function declaration can be after. Call `updateLeaves(0);` after function? Function declarations hoisted but temp consts initialized before call if call after. Put call after function definition. Or just rely first animate. But initial instance matrices maybe identity; first animate before render updates. Fine. No need initial call. But for safety call after definitions. We'll define updateLeaves function after temp objects and call once. Good.

Need updateLeaves uses `leafData` and `leaves`. Good.
```
function updateLeaves(t: number): void {
  for (let i=0; i<leafData.length; i++) {
    const data = leafData[i];
    leafSwayEuler.set(Math.sin(t*1.35 + data.phase)*0.075, 0, Math.cos(t*1.05 + data.phase*1.3)*0.055);
    leafSwayQuaternion.setFromEuler(leafSwayEuler);
    leafQuaternion.copy(data.baseQuaternion).multiply(leafSwayQuaternion);
    leafMatrix.compose(data.position, leafQuaternion, data.scale);
    leaves.setMatrixAt(i, leafMatrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}
```
Need `leafSwayEuler.set` order default XYZ. Fine.

Boat:
Need materials. `const boat = new THREE.Group();` `boat.position.set(12, 0, 14);` `boat.rotation.order='YXZ'; boat.rotation.y=0.55;` `boat.position.y = heightAt(12,14,0)+0.18;` But heightAt defined earlier. Good.
Hull:
`const hullMaterial = new THREE.MeshStandardMaterial({ color: 0xf4f1e8, roughness: 0.4, metalness: 0.05 });`
`const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), hullMaterial);` `hull.scale.set(0.72,0.42,2.05);` `hull.position.y=0.05;` `boat.add(hull);`
Deck:
`const deckMaterial = new THREE.MeshStandardMaterial({ color: 0x8a5a2b, roughness:0.7 });`
`const deck = new THREE.Mesh(new THREE.BoxGeometry(1.18,0.12,3.25), deckMaterial);` `deck.position.y=0.38;` `boat.add(deck);`
Cabin:
`const cabinMaterial = new THREE.MeshStandardMaterial({ color: 0xf7f4ea, roughness:0.5 });`
`const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.9,0.55,1.1), cabinMaterial);` `cabin.position.set(0,0.72,-0.35);` `boat.add(cabin);`
Maybe cabin roof? no.
Mast:
`const mastMaterial = new THREE.MeshStandardMaterial({ color: 0x6b4a2b, roughness:0.8 });`
`const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045,0.06,3.2,8), mastMaterial);` `mast.position.set(0,2.0,0.25);` `boat.add(mast);`
Sail:
`const sailShape = new THREE.Shape(); sailShape.moveTo(0,0); sailShape.lineTo(0,2.6); sailShape.lineTo(1.5,0.15); sailShape.closePath();`
`const sailGeometry = new THREE.ShapeGeometry(sailShape);`
`const sailMaterial = new THREE.MeshStandardMaterial({ color: 0xf7f2df, roughness:0.85, metalness:0.0, side: THREE.DoubleSide });`
`const sail = new THREE.Mesh(sailGeometry, sailMaterial);` `sail.position.set(0.05,0.55,0.25);` `boat.add(sail);`
Boom:
`const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.035,0.035,1.55,6), mastMaterial);` `boom.rotation.z = Math.PI/2;` `boom.position.set(0.75,0.55,0.25);` `boat.add(boom);`
Maybe add small flag? no.
Traverse cast/receive:
`boat.traverse((object) => { const mesh = object as THREE.Mesh; if (mesh.isMesh) { mesh.castShadow = true; mesh.receiveShadow = true; } });`
Need `mesh.isMesh` property exists on Object3D? Type cast to Mesh, isMesh boolean. Good.
`scene.add(boat);`
Expose.

Need maybe boat hull full sphere, deck. Good.

Need updateBoat function. Define after boat. Uses heightAt. Good.
```
function updateBoat(t: number): void {
  const x = boat.position.x;
  const z = boat.position.z;
  const yaw = boat.rotation.y;
  const forwardX = Math.sin(yaw);
  const forwardZ = Math.cos(yaw);
  const rightX = Math.cos(yaw);
  const rightZ = -Math.sin(yaw);
  const halfLength = 1.7;
  const halfBeam = 0.65;
  const hF = heightAt(x + forwardX*halfLength, z + forwardZ*halfLength, t);
  const hB = heightAt(x - forwardX*halfLength, z - forwardZ*halfLength, t);
  const hR = heightAt(x + rightX*halfBeam, z + rightZ*halfBeam, t);
  const hL = heightAt(x - rightX*halfBeam, z - rightZ*halfBeam, t);
  const slopeForward = (hF - hB) / (halfLength * 2);
  const slopeRight = (hR - hL) / (halfBeam * 2);
  boat.position.y = heightAt(x, z, t) + 0.18;
  boat.rotation.x = THREE.MathUtils.clamp(-Math.atan(slopeForward), -0.32, 0.32);
  boat.rotation.z = THREE.MathUtils.clamp(Math.atan(slopeRight), -0.32, 0.32);
}
```
Need boat.rotation.y fixed. Good.

Need maybe boat drift? no.

Need animate:
```
const clock = new THREE.Clock();
let waveTime = 0;
let ready = false;
function animate(): void {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  oceanUniforms.uTime.value = waveTime;
  updateBoat(waveTime);
  updateLeaves(waveTime);
  renderer.render(scene, camera);
  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
}
renderer.setAnimationLoop(animate);
```
Need `oceanUniforms.uTime.value` type any. Good.

Need maybe call updateBoat(0), updateLeaves(0) before loop? Could. But first animate. Fine. But if setAnimationLoop first frame after setup, updates. Good.

Need resize:
```
function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
}
window.addEventListener('resize', onResize);
```
Need setPixelRatio before setSize? Usually setPixelRatio then setSize. On init:
`renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); renderer.setSize(window.innerWidth, window.innerHeight);`
On resize same. Good.

Need maybe camera aspect initial. `const camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.1, 1000);` position. lookAt. Good.

Need maybe renderer canvas append. Good.

Need maybe `document.body.style.margin = '0';` etc. Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `renderer.domElement.style.width = '100%';` setSize sets style width px. Fine.

Need maybe `window.addEventListener('resize', onResize);` after function. Good.

Need maybe expose after all. Good.

Potential issue `heightAt` function name conflicts with ocean? no.

Potential issue `time` property in __ocean object: `time: () => waveTime`. Good.

Potential issue `waveTime` declared after __ocean? Need declare before. Put `let waveTime = 0;` near top before exposing. But animate uses. Good. Expose after. Could declare at top. Need `heightAt` uses WAVES. Good.

Need maybe `__ocean` set before animate. Good.

Need maybe `__ready` false. Good.

Need maybe `window as any` in strict. fine.

Need maybe no `any` errors? no.

Need maybe `THREE.MathUtils.smoothstep` exists. yes.

Need maybe `THREE.MathUtils.clamp` exists. yes.

Need maybe `Color.multiplyScalar` exists. yes.

Need maybe `Color.lerp` exists. yes.

Need maybe `BufferAttribute.setY` exists. yes.

Need maybe `BufferAttribute.needsUpdate` property. yes.

Need maybe `InstancedMesh.instanceMatrix` is InstancedBufferAttribute. `setUsage` exists. yes.

Need maybe `leafMesh.setMatrixAt` exists. yes.

Need maybe `leafMesh.instanceMatrix.needsUpdate` property. yes.

Need maybe `ShapeGeometry` constructor accepts Shape. yes.

Need maybe `TubeGeometry` constructor. yes.

Need maybe `CatmullRomCurve3` constructor. yes.

Need maybe `curve.getPoint(1)` returns Vector3. yes.

Need maybe `new THREE.Euler(tilt, yaw, 0, 'YXZ')` order type is EulerOrder. String literal accepted. yes.

Need maybe `leafSwayEuler.set(x,y,z)` uses default order. fine.

Need maybe `leafQuaternion.copy(...).multiply(...)` returns Quaternion. fine.

Need maybe `leafMatrix.compose(position, quaternion, scale)`. yes.

Need maybe `boat.traverse((object) => { const mesh = object as THREE.Mesh; if (mesh.isMesh) ...})`. Type `object` is Object3D. Cast okay. `mesh.isMesh` boolean. Good.

Need maybe `scene.add(sun.target);` target is Object3D. good.

Need maybe `sun.shadow.camera` type OrthographicCamera. Setting left etc. good.

Need maybe `sun.shadow.mapSize.set(2048,2048);` mapSize is Vector2. good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` good.

Need maybe `renderer.toneMappingExposure = 1.05;` good.

Need maybe `renderer.setClearColor`? no.

Need maybe `scene.background = new THREE.Color(0xbfd9e6);` good.

Need maybe `scene.fog = new THREE.Fog(0xbfd9e6, 90, 360);` good.

Need maybe sky sphere radius 500 and camera far 1000. good.

Need maybe ocean plane 600. good.

Need maybe island plane 54. good.

Need maybe palm leaves count 48. good.

Need maybe update leaves every frame. good.

Need maybe all leaves one InstancedMesh. yes.

Need maybe trunk meshes not instanced. okay.

Need maybe boat meshes cast shadows. yes.

Need maybe island receives shadows. yes.

Need maybe sun casts shadows. yes.

Need maybe shadow camera covers island and boat. yes.

Need maybe `__sun` exposed. yes.

Need maybe `__island` exposed. yes.

Need maybe `__boat` exposed. yes.

Need maybe `__leaves` exposed. yes.

Need maybe `__ocean` exposed. yes.

Need maybe `__scene`, `__camera`, `__renderer`. yes.

Need maybe `__ready` after first frame. yes.

Need maybe no external assets. yes.

Need maybe output only code block. yes.

Let's consider visual quality. Ocean shader maybe water too dark? Deep color 0x031a2a linear? Color constructor converts sRGB to linear, so 0x031a2a becomes very dark linear (~0.001,0.009,0.02). Shallow 0x0b6f73 -> linear ~0.003,0.16,0.17. With tone mapping. Might be okay. Sky horizon 0xbfd9e6 -> linear ~0.52,0.69,0.79. Water reflection. Sun spec. Good.

But ShaderMaterial colors passed as linear. `uDeepColor` etc. Good. Sky shader colors linear. Tone mapping. Good.

Need maybe sky sun disc too bright. `sunDisc = smoothstep(0.9995,0.9999,sunDot);` angular radius ~1.8°. Add `sunColor * sunDisc * 8.0`. With ACES, white. Glow `pow(sunDot, 250.0)*0.8`. Good.

Need maybe sky gradient horizon. `float h = clamp(dir.y, 0.0, 1.0);` For below horizon dir.y negative, h=0 horizon. Good. `mix(horizon, zenith, pow(h,0.55))`. Good.

Need maybe sun visible if dir dot sunDir. Good.

Need maybe ocean reflection skyColor uses `normalize(dir)` and sun. Good.

Need maybe water normal from waves. Good.

Need maybe foam near crests. Good.

Need maybe island vertex colors. Good.

Need maybe palm leaves look. Good.

Need maybe boat. Good.

Potential issue ocean plane at y=0 with waves, but island mesh at y heights. Water may intersect island. Good.

Potential issue island height function at r>R returns negative, but plane extends to 27. At corners r=38, h=-1.2-(38-21.5)*.35=-6.9. Underwater. Good.

Potential issue island radius irregular but plane square. Good.

Potential issue palm positions maybe on steep slope, trunk base. Fine.

Potential issue leaves all at crown but no trunk sway. Fine.

Potential issue leaf geometry PlaneGeometry has only 2 columns, after taper tip. Good.

Potential issue leaves cast shadows with DoubleSide. Shadow map may render both sides? fine.

Potential issue `leafMesh.receiveShadow = true` with InstancedMesh. fine.

Potential issue `boat` group y update but rotation x/z. Good.

Potential issue pitch sign maybe. Let's verify with height slope. Suppose wave slope forward positive (front higher). We want boat bow up. Local +z forward. Rotation.x negative tilts +z upward? Earlier: vector (0,0,1) rot X θ: y' = -sinθ. If θ negative, y' positive. So pitch = -atan(slope) correct. Roll: local +x right. Rotation.z θ: vector (1,0,0) -> y'=sinθ. If right higher slope positive, roll positive. correct. Good.

Potential issue boat's local right vector after yaw: right=(cos, -sin). Good. Sample. Good.

Potential issue boat hull sphere scaled, but group rotation. Good.

Potential issue boat position y = heightAt + 0.18. Requirement y = heightAt + constant offset. yes.

Potential issue boat stays within 25. yes.

Potential issue time() returns waveTime. Shader uTime set before render. yes.

Potential issue heightAt shader match. We generate GLSL from same WAVES. Need ensure GLSL `dot(vec2(dirX,dirZ), p)` with p = position.xz. JS `dirX*x+dirZ*z`. yes. Phase `k*dot - omega*uTime`. JS same. Sum. yes.

Potential issue GLSL float constants with `toFixed(8)` for e.g. 0.86602540. Good. `omega` etc. Good.

Potential issue shader uses `uTime` in both vertex and fragment. Uniform declared in both. Good.

Potential issue ocean vertex shader normal function uses `uTime` declared. Good.

Potential issue `waveHeight` function name maybe conflicts with built-in? no.

Potential issue `#include <tonemapping_fragment>` in fragment after gl_FragColor. Good.

Potential issue `#include <colorspace_fragment>` after tonemapping. Good.

Potential issue if renderer outputColorSpace SRGB and ShaderMaterial includes colorspace. Good.

Potential issue sky shader also includes. Good.

Potential issue built-in materials automatically tone mapped and colorspace. Good.

Potential issue `scene.fog` with ShaderMaterial ocean manual. Good.

Potential issue sky not fogged. Good.

Potential issue water horizon fog color matches sky horizon but tone mapping. Both linear. Good.

Potential issue `uFogNear` 90, far 360. Camera to far ocean edge ~? 300. Fog factor smoothstep 90-360. At 300 ~0.86. Good. Horizon blends. Sky horizon. Good.

Potential issue ocean plane edge at 300, camera at 50 from origin, far edge distance maybe 350. Fog near full. Good.

Potential issue sky sphere radius 500, ocean edge 300, horizon line at y=0. Sky below horizon? Sky sphere covers below too, but ocean covers. Good.

Potential issue camera far 1000. Good.

Potential issue renderer antialias. Good.

Potential issue performance: ocean 256x256, island 128x128, shadows 2048, leaves 48. Fine.

Need maybe add `renderer.info`? no.

Need maybe `window.__ready` after first frame. Good.

Let's think if `ShaderMaterial` with `#include <tonemapping_fragment>` compiles under WebGL2/GLSL3? ShaderMaterial default GLSL1. Three prepends `#version 300 es` only if glslVersion set. Default GLSL1, WebGL2 supports. Chunks use gl_FragColor. Good.

Potential issue `cameraPosition` in fragment is vec3. yes.

Potential issue `modelMatrix` in vertex. yes.

Potential issue `viewMatrix` in vertex. yes.

Potential issue `projectionMatrix`. yes.

Potential issue `position` attribute. yes.

Potential issue `normal` not used. fine.

Potential issue ocean geometry has normals but shader doesn't use. fine.

Potential issue `vNormal` varying name maybe conflicts with built-in? no.

Potential issue `vWorldPosition` varying. no.

Potential issue `vWaveHeight` varying. no.

Potential issue `uSunDir` uniform in sky and ocean. good.

Potential issue `sunDir` normalized. good.

Potential issue sky sun disc uses `uSunDir` normalized. good.

Potential issue directional light position uses sunDir. good.

Potential issue sky sun direction from camera: `normalize(vWorldPosition - cameraPosition)`. Since sky sphere centered origin, direction from camera to point. Sun at infinity direction sunDir. Dot with sunDir. Good.

Potential issue sun visible? Camera looks toward origin from (35,12,35). SunDir (-0.55,0.72,-0.42). The direction from camera to sun is sunDir. Is it within camera frustum? Camera forward = normalize(target - pos) = (-35,-10,-35) normalized (-0.69,-0.197,-0.69). Dot sunDir with forward = (-0.55*-0.69)+(0.72*-0.197)+(-0.42*-0.69)=0.3795-0.1418+0.2898=0.5275. Angle ~58°. FOV vertical 50, horizontal ~? aspect 16:9 horizontal ~75, half 37.5. Sun 58° off center, not visible! Need sun visible in sky. Requirement visible sun position. Need adjust sun direction to be within camera view. Camera looks from (35,12,35) to origin, forward roughly (-0.69,-0.2,-0.69). To be visible, sun direction should have positive dot with forward > cos(37°) ~0.8. Need sunDir more aligned with (-x,-z) and maybe y. But sun should be above horizon. Choose sunDir = normalize(-0.55, 0.45, -0.70). Dot with forward: (-0.55*-0.69)=0.3795 +0.45*-0.197=-0.0887 +(-0.70*-0.69)=0.483 =>0.774. Angle 39.3°, near edge. Horizontal FOV maybe 75 half 37.5, vertical 25. Sun y component .45, forward y -.197, vertical angle? Need compute. Maybe choose sunDir = normalize(-0.45, 0.38, -0.81). Dot =0.3105-0.0749+0.5589=0.7945 angle 37.4. Still edge. Need more forward: sunDir = normalize(-0.35,0.35,-0.87). Dot=0.2415-0.069+0.6003=0.7728. Hmm because y positive reduces. To be centered, sunDir should equal forward plus up. Forward has y -0.2, so sun above horizon means y positive, angle up. Camera pitch down slightly. Sun at y 0.35 is 20° above horizon, camera center points -11° down, so sun 31° above center. Vertical half FOV 25°, not visible. Need camera FOV maybe 55 or sun lower. But sun should be above horizon. Could set sunDir y=0.22, x=-0.45,z=-0.86. Dot =0.3105-0.0433+0.5934=0.8606 angle 30.6. Vertical angle maybe 18° above center? Let's compute camera basis. Forward f=(-0.69,-0.197,-0.69). Up world (0,1,0). Right = normalize(cross(f, up))? Camera right = (f.z? Actually). Need vertical component of sun relative. SunDir s=(-0.45,0.22,-0.86) normalized? length sqrt(.2025+.0484+.7396)=.995. Dot f=0.3105-0.0433+0.5934=0.8606. The component along camera up: camera up = normalize(cross(right, forward))? Let's compute right = normalize(cross(forward, worldUp))? For camera, right = normalize(cross(forward, up))? forward (-.69,-.197,-.69), up (0,1,0). cross(forward, up) = (f.z*1 - f.y*0? formula a×b = (a_y b_z - a_z b_y, a_z b_x - a_x b_z, a_x b_y - a_y b_x) = ( -0.197*0 - (-0.69)*1=0.69, (-0.69)*0 - (-0.69)*0=0, (-0.69)*1 - (-0.197)*0=-0.69). right=(0.707,0,-0.707). Camera up = cross(right, forward) =? right×forward = (0.707,0,-0.707)×(-0.69,-0.197,-0.69) = (0*(-0.69)-(-0.707*-0.197)= -0.139, (-0.707*-0.69)-(0.707*-0.69)=0.4878+0.4878=0.9756, 0.707*-0.197 -0)= -0.139). So up ~(-0.139,0.976,-0.139). Dot sun with up = (-0.45*-0.139)+(0.22*.976)+(-0.86*-0.139)=0.0626+0.2147+0.1195=0.3968. Angle vertical arcsin(0.397/1?) ~23.4°. Vertical half FOV 25°, just visible near top. Good. Sun y=0.22 is 12.7° above horizon, plausible. But directional light low, long shadows. Fine. Need sky sun visible. Use sunDir = new Vector3(-0.45, 0.22, -0.86).normalize(). Dot with forward ~0.86. Vertical ~23°, within 25. Good. But horizontal? right dot = (-0.45*0.707)+(-0.86*-0.707)= -0.318+0.608=0.290. Horizontal angle arcsin(0.29) ~16.9°, within. Good. Sun visible upper left? Actually right positive. Good. Great.

But sun low (y .22) shadows long. Shadow camera far 200, light distance 90. Island shadows long. Fine. Could be nice sunset. Sky colors maybe warm. Use sun color 0xffe0b0. Good.

Need maybe sun disc visible. Good.

Need maybe sky gradient with sun low. Good.

Need maybe water specular. Good.

Need maybe sun direction in sky and light. Good.

Need maybe shadow camera bounds 45, light low, orthographic. Good.

Need maybe shadow camera near/far. Light at 90, scene. far 200. Good.

Need maybe directional light intensity 3.5. With low sun, warm. Hemisphere 1.0. Good.

Need maybe tone mapping exposure 1.1. Good.

Need maybe sky horizon color 0xbfd9e6, zenith 0x2f6fb0. Sun low. Good.

Need maybe water deep/shallow. Good.

Need maybe island colors. Good.

Potential issue sun low and sky sun disc near top edge. Good.

Need maybe camera FOV 50 vertical. Sun vertical 23.4 within 25. Good. If aspect wide, horizontal. Good.

Need maybe if window aspect narrow, horizontal FOV smaller, sun horizontal 17° maybe within? For portrait aspect 0.5, horizontal half FOV ~? vertical 25, horizontal atan(tan25*0.5)=13°, sun 17° outside. But typical. Requirement visible sun position maybe on typical. Could lower horizontal by sun x/z. Choose sunDir more centered horizontally: x=-0.35,z=-0.92,y=0.22. Right dot = -0.35*.707 + -0.92*-.707 = -0.247+0.650=0.403, worse. Need x/z ratio align with camera right? Camera right=(0.707,0,-0.707). To have zero horizontal, sun x = -sun z? Actually dot =0.707(x - z?) right=(.707,0,-.707), dot=.707(x - z). For x=-0.45,z=-0.86, x-z=0.41 positive. To center, x=z. But forward x=z negative. Sun direction with x=z=-0.6, y=0.22, z=-0.6 normalized. Dot forward = (-.6*-.69)*2 + .22*-.197 =0.828-0.043=0.785 angle 38.3. Vertical? up dot = (-.6*-.139)*2 + .22*.976 =0.1668+0.2147=0.3815 angle 22.4. Horizontal zero. Good. Sun centered horizontally, upper. Use sunDir = new Vector3(-0.60, 0.22, -0.60).normalize(). Length sqrt(.36+.0484+.36)=.876, normalized (-.685,.251,-.685). Dot forward = .4727 - .0495 + .4727 = .8959 angle 26.4. Vertical up dot = .0952 + .245 + .0952 = .4354 angle 25.8, slightly outside vertical 25. Hmm normalized y .251. Need lower y .18. sunDir (-0.62,0.18,-0.62) length sqrt(.3844+.0324+.3844)=.9006 normalized (-.688,.200,-.688). Dot forward=.4747-.0394+.4747=.910 angle 24.5. Up dot=.0956+.195+.0956=.386 angle 22.7. Good. Sun centered horizontally, visible. Use sunDir = new Vector3(-0.62, 0.18, -0.62).normalize(). Low sun 10.3° above horizon. Nice. Shadows long. Sky sun visible. Good.

Need maybe sun disc at 22.7° above center, within 25. Good. Great.

Need maybe directional light low. Shadow camera. Good.

Need maybe sky sun glow. Good.

Need maybe water sun specular. Good.

Need maybe sun color warm. Good.

Need maybe hemisphere. Good.

Need maybe island shadow long. Good.

Potential issue shadow camera orthographic extents 45 and light low, shadow camera up vector? DirectionalLight shadow camera uses light position and target, up default (0,1,0). Light direction mostly horizontal, up okay. Orthographic covers. Good.

Need maybe shadow map 2048. Good.

Need maybe boat shadow on island? Boat at (12,14) between sun and island? Sun from (-x,-z), boat at +x,+z, shadow cast away from sun toward +x,+z, not on island. Boat shadow maybe on water not visible. But requirement boat meshes cast shadows, not necessarily visible. Island receives shadows from palms. Good.

Need maybe palm shadows on island. Good.

Need maybe island receives shadows. yes.

Need maybe boat casts shadows but water doesn't receive. Fine.

Could make water receive shadows via custom? Too much. Not required.

Need maybe add a fake shadow under boat? Not necessary.

Need maybe visual quality. Good.

Let's consider if `sunDir` low and sky sun visible but directional light shadow camera near/far. Light position = sunDir*90 = (-61.9,18,-61.9). Distance 90. Shadow camera looks at origin. Orthographic left/right ±45. The light direction is low, so the shadow camera's view plane covers a large area. Good. Near 1 far 200. Scene within. Good.

Need maybe shadow camera bounds 45 might not cover boat at (12,14) and island radius 22 in light space. The projection of scene onto plane perpendicular to light. Max extent maybe 30. 45 enough. Good.

Need maybe shadow map resolution 2048. Good.

Need maybe `sun.shadow.bias=-0.0005` low sun may acne. normalBias 0.03. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap`. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix()`. Good.

Need maybe `sun.shadow.needsUpdate`? no.

Need maybe `sun.target.position.set(0,0,0);` default. Add. Good.

Need maybe `scene.add(sun.target);` good.

Need maybe `hemi` intensity. Good.

Need maybe `ambient` not needed. Hemisphere enough. Add ambient 0.12 maybe. Good.

Need maybe `scene.fog` color. Good.

Need maybe `renderer.setClearColor` not needed.

Need maybe `document.body.appendChild`. Good.

Need maybe `window.innerWidth` etc. Good.

Need maybe `window.addEventListener('resize', onResize);` after function. Good.

Need maybe if `window.devicePixelRatio` undefined? It's number. Good.

Need maybe `Math.min(window.devicePixelRatio, 2)`. Good.

Need maybe `renderer.setPixelRatio` on resize. Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight, false?)` If false, canvas CSS not set. Use default true. Good.

Need maybe canvas style. Good.

Need maybe body margin. Good.

Need maybe `overflow='hidden'`. Good.

Need maybe `touchAction`? no.

Need maybe no OrbitControls. Good.

Need maybe camera exactly. Good.

Need maybe camera lookAt after position. Good.

Need maybe `camera.updateProjectionMatrix()` initial? Constructor. Good.

Need maybe `camera.aspect` initial. Good.

Need maybe `renderer.setAnimationLoop(animate);` after resize listener. Good.

Need maybe `__ready` false before. Good.

Need maybe if first frame render throws? no.

Need maybe code length okay.

Let's think about shader compile details. Ocean vertex shader:
```
uniform float uTime;
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vWaveHeight;

float waveHeight(vec2 p) {
  float h = 0.0;
  { float k = ...; float phase = ...; h += ...; }
  ...
  return h;
}

vec3 waveNormal(vec2 p) {
  vec2 grad = vec2(0.0);
  { float k=...; float phase=...; grad += vec2(...) * (... * cos(phase)); }
  ...
  return normalize(vec3(-grad.x, 1.0, -grad.y));
}

void main() {
  vec3 p = position;
  float h = waveHeight(p.xz);
  p.y += h;
  vec3 n = waveNormal(p.xz);
  vec4 worldPosition = modelMatrix * vec4(p, 1.0);
  vWorldPosition = worldPosition.xyz;
  vNormal = normalize(mat3(modelMatrix) * n);
  vWaveHeight = h;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
```
`mat3(modelMatrix)` in GLSL ES 1.0? Constructing mat3 from mat4 is allowed? In GLSL ES 1.00, mat3(mat4) maybe not? I think matrix constructors from matrix are allowed in GLSL ES 3.00, but in GLSL ES 1.00? Actually GLSL ES 1.00 supports mat3(mat4)? Not sure. To be safe, since modelMatrix identity, just `vNormal = n;` But if ocean mesh no rotation/scale, modelMatrix identity. We can set `vNormal = normalize(n);` because geometry already world aligned and mesh at origin. That avoids mat3. But if modelMatrix identity. Yes. Use `vNormal = n;` (already normalized). Good. Or `vNormal = normalize(mat3(modelMatrix[0].xyz, modelMatrix[1].xyz, modelMatrix[2].xyz) * n);` More complex. Since identity, use n. Good.

Ocean fragment:
```
uniform float uTime;
uniform vec3 uSunDir;
...
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vWaveHeight;

vec3 skyColor(vec3 dir) { ... }

void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPosition);
  float fresnel = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
  vec3 R = reflect(-V, N);
  vec3 sky = skyColor(R);
  float depthMix = smoothstep(-0.6, 0.9, vWaveHeight);
  vec3 base = mix(uDeepColor, uShallowColor, depthMix * 0.65);
  vec3 color = mix(base, sky, clamp(fresnel, 0.0, 0.92));
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N, H), 0.0), 220.0);
  color += vec3(1.0, 0.9, 0.7) * spec * 4.0;
  float foam = smoothstep(0.55, 0.85, vWaveHeight) * (0.55 + 0.45 * sin(vWorldPosition.x * 2.7 + vWorldPosition.z * 3.1 + uTime * 1.8));
  foam += smoothstep(0.78, 0.95, vWaveHeight) * 0.35;
  color = mix(color, vec3(0.9, 0.95, 0.95), clamp(foam, 0.0, 0.8));
  float dist = distance(cameraPosition, vWorldPosition);
  float fogFactor = smoothstep(uFogNear, uFogFar, dist);
  color = mix(color, uFogColor, fogFactor);
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
Need `smoothstep` with edge0<edge1. yes. `uFogNear` 90, far 360. Good.

Sky fragment:
```
uniform vec3 uSunDir;
uniform vec3 uHorizon;
uniform vec3 uZenith;
uniform vec3 uSunColor;
varying vec3 vWorldPosition;
void main() {
  vec3 dir = normalize(vWorldPosition - cameraPosition);
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 color = mix(uHorizon, uZenith, pow(h, 0.55));
  float sunDot = max(dot(dir, uSunDir), 0.0);
  float disc = smoothstep(0.9994, 0.9998, sunDot);
  float glow = pow(sunDot, 220.0) * 0.9 + pow(sunDot, 18.0) * 0.12;
  color += uSunColor * (disc * 7.0 + glow);
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
Need `uSunColor` maybe new Color(0xffe6b0). Good. Sun disc threshold. `smoothstep(0.9994,0.9998)` angular radius ~2°. Good. Glow. Good.

Sky vertex:
```
varying vec3 vWorldPosition;
void main() {
  vec4 worldPosition = modelMatrix * vec4(position, 1.0);
  vWorldPosition = worldPosition.xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
```
Good.

Need maybe sky sphere follows camera? It is centered origin, camera inside. For infinite sky, should follow camera to avoid parallax. But camera fixed, no issue. Sun direction from camera to sphere point. Good.

Need maybe sky sphere radius 500, camera at 50. Fine.

Need maybe ocean plane 600, sky sphere 500. At horizon, ocean edge 300, sky sphere behind. Good.

Need maybe fog far 360, ocean edge 300 from origin, camera distance maybe 350. Good.

Need maybe island radius 22, camera 50. Good.

Need maybe boat at 18. Good.

Potential issue water plane 600 and sky sphere 500: plane corners at 424 from origin, outside sky sphere radius 500? Actually corners distance sqrt(300^2+300^2)=424 <500. Good. Entire plane inside sky sphere. Good.

Need maybe camera far 1000. Good.

Need maybe sky sphere BackSide, depthWrite false. It renders behind. Good.

Need maybe ocean depthWrite true. Good.

Need maybe island depth. Good.

Need maybe transparent? no.

Need maybe `renderer.sortObjects` default. Sky renderOrder -1. Good.

Need maybe `sky.material.depthTest = true` default. It will be behind. Good.

Need maybe if sky sphere is inside ocean? no.

Need maybe `scene.background` color. Good.

Need maybe no external. Good.

Let's think about strict TS with `THREE.MathUtils.smoothstep` maybe signature is `smoothstep(x: number, min: number, max: number): number`. yes.

Potential issue `Color.multiplyScalar` returns Color. yes.

Potential issue `Color.lerp` returns Color. yes.

Potential issue `BufferAttribute` `setY` etc. yes.

Potential issue `PlaneGeometry` `getAttribute` returns BufferAttribute | InterleavedBufferAttribute. Cast. good.

Potential issue `leafGeometry.getAttribute('position') as THREE.BufferAttribute`. good.

Potential issue `leafPos.setZ` exists. yes.

Potential issue `leafGeo.computeVertexNormals()`. yes.

Potential issue `new THREE.InstancedMesh(leafGeometry, leafMaterial, leafCount)` generic? In recent three, InstancedMesh<TGeometry extends BufferGeometry, TMaterial extends Material>. Type inference. good.

Potential issue `leaves.instanceMatrix.setUsage` exists. yes.

Potential issue `leaves.setMatrixAt` exists. yes.

Potential issue `leaves.instanceMatrix.needsUpdate` exists. yes.

Potential issue `leafMesh` variable name. good.

Potential issue `boat.traverse` callback object type. good.

Potential issue `mesh.isMesh` property on Mesh. yes.

Potential issue `sun.shadow.camera` type `OrthographicCamera`. yes.

Potential issue `sun.shadow.mapSize.set`. yes.

Potential issue `sun.shadow.camera.updateProjectionMatrix()`. yes.

Potential issue `renderer.setAnimationLoop(animate);` animate no args. Type `((time: number, frame?: XRFrame) => void) | null`. A function with fewer params is assignable. yes.

Potential issue `clock.getDelta()` returns number. yes.

Potential issue `waveTime` declared before `heightAt`? heightAt doesn't use. __ocean time closure. Need declare `let waveTime = 0;` before animate. Could put near top after WAVES. Good.

Potential issue `heightAt` uses WAVES. good.

Potential issue `__ocean` object uses `time: () => waveTime`. good.

Potential issue `__ready` set false. good.

Potential issue `window as any` repeated. good.

Need maybe code block only. final.

Before final, let's consider if we need add `renderer.domElement` to body before append. yes.

Need maybe `document.body.style.margin = '0';` etc. If body null? Script likely at end? We can assume body exists. But to be safe? The page has no other HTML, script module maybe in body. `document.body` exists. Good.

Need maybe use `document.body.appendChild(renderer.domElement);` after renderer creation. Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `renderer.domElement.style.width = '100%';` not necessary. setSize sets style. Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` before append. Good.

Need maybe `renderer.setPixelRatio` before setSize. Good.

Need maybe `renderer.outputColorSpace`. Good.

Need maybe `renderer.toneMapping`. Good.

Need maybe `renderer.shadowMap.enabled`. Good.

Need maybe `renderer.shadowMap.type`. Good.

Need maybe `renderer.toneMappingExposure`. Good.

Need maybe `scene.fog`. Good.

Need maybe `scene.background`. Good.

Need maybe `camera` exact. Good.

Need maybe `camera.lookAt(0,2,0)`. Good.

Need maybe `camera.position.set(35,12,35)`. Good.

Need maybe `camera.aspect`. Good.

Need maybe `camera.near/far`. Good.

Need maybe `PerspectiveCamera(50, aspect, 0.1, 1000)`. Good.

Need maybe `renderer.setAnimationLoop` after all. Good.

Need maybe `__scene` etc after all. Good.

Need maybe `__ready` after first frame. Good.

Let's think if `heightAt` and shader match with time. In animate, `waveTime += dt; oceanUniforms.uTime.value = waveTime;` then update boat with waveTime, render. Good. `time()` returns waveTime. Good.

Need maybe if `clock.getDelta()` first call returns time since clock creation. Clock created after scene setup, first animate soon. dt maybe small. Good.

Need maybe if tab inactive, clamp 0.05. Good.

Need maybe leaves sway uses waveTime. Good.

Need maybe boat follows. Good.

Need maybe ocean shader time. Good.

Potential issue ocean vertex shader `p.y += h;` but plane geometry rotated has y=0. Good. If geometry has y=0 exactly. yes.

Potential issue island height function and water. Good.

Potential issue palm leaves update every frame but `leaves.instanceMatrix.needsUpdate = true;` yes.

Potential issue all leaves one InstancedMesh. yes.

Potential issue at least 30 instances. 48. yes.

Potential issue at least 5 palms. 6. yes.

Potential issue curved trunk. TubeGeometry along curve. yes.

Potential issue crown of leaves. yes.

Potential issue boat at least 3 meshes. 6. yes.

Potential issue boat about 4 units long. hull scale z 2.05 radius => length 4.1. yes.

Potential issue boat floating at (12,0,14). group x/z. y updated. yes.

Potential issue staying within 25. distance 18.4. yes.

Potential issue every frame height follows. yes.

Potential issue pitch/roll sample. yes.

Potential issue boat meshes cast shadows. yes.

Potential issue island receives shadows. yes.

Potential issue sun casts shadows. yes.

Potential issue shadow camera covers. yes.

Potential issue sky visible sun. yes.

Potential issue ACES. yes.

Potential issue sRGB. yes.

Potential issue fog. yes.

Potential issue ocean grid 256. yes.

Potential issue shadow map 2048. yes.

Potential issue camera exact. yes.

Potential issue no external assets. yes.

Potential issue `__ocean` heightAt. yes.

Potential issue `__boat`, `__island`, `__leaves`, `__sun`. yes.

Potential issue `__scene`, `__camera`, `__renderer`. yes.

Potential issue `__ready`. yes.

I think good.

Let's maybe improve water with normal detail? Not necessary. Could add small high-frequency normal perturbation in fragment? Requirement normals from waves. We have. Could add procedural ripples for realism, but heightAt wouldn't match if normal only? It would still match height, but normal extra. Could. But not needed.

Need maybe foam near shore plus. Crest foam. Good.

Need maybe island sand near water. yes.

Need maybe grass/rock higher. yes.

Need maybe vertex colors. yes.

Need maybe "peak 5 to 15 units above water" 14.3. yes.

Need maybe "30 to 50 units across" diameter ~43-47. yes.

Need maybe "sloping into sea" yes.

Need maybe "small boat rocking" yes.

Need maybe "tropical island" palms. yes.

Need maybe "realistic good-looking" okay.

Potential issue sky sun disc may be hidden by island? Sun direction (-0.62,0.18,-0.62) from camera. Island center at origin, sun behind island? Camera at (35,12,35), looking toward origin. Sun direction from camera is (-0.62,0.18,-0.62), which points beyond origin and slightly up. The island at origin might occlude lower part? Sun elevation 10°, island peak 14 at distance 50 from camera, angular height atan(14/50)=15.6°, so island could occlude sun! Sun behind island, low. The sun disc might be behind island peak. Requirement visible sun position. Need ensure sun visible above island. Camera at (35,12,35), island peak at (0,14,0). Direction from camera to peak: (-35,2,-35) normalized (-0.704,0.04,-0.704). Sun dir (-0.688,0.2,-0.688). Sun is higher than peak direction (y .2 vs .04), so above island. Angular difference ~9°. Island peak angular height from camera: vector to peak y=2, horizontal 49.5, angle 2.3° above horizontal? Wait camera y=12, peak y=14, so only 2 units above camera, distance 49.5, angle 2.3°. Sun y component .2 normalized, elevation 11.5°. So sun well above island. Good. I miscomputed. Island peak below camera? Camera y=12, peak 14, slightly above. Sun 11.5° above horizon. Visible. Good.

Need maybe sky sun at 22.7° above camera center. Camera center points down 11.5°, so sun 11.5° above horizon, relative center 23°. Vertical half FOV 25. Visible near top. Good.

Need maybe sun disc radius 2°, top at 25°, might clip. Center 23°, radius 2°, top 25°, just at edge. Could lower sun y to 0.16 to center 21°. Let's adjust sunDir y=0.16. `new Vector3(-0.62,0.16,-0.62).normalize()`. Normalized length sqrt(.3844+.0256+.3844)=.8916, y=.1795, elevation 10.3°. Up dot? x,z normalized -.6953, y .1795. Up dot = (-.695*-.139)*2 + .1795*.976 = .1932+.1752=.3684 angle 21.6. Good. Sun visible. Use y=0.16. Directional light low. Good. Shadow long. Fine.

Need maybe sky sun color. Good.

Need maybe sun disc threshold. Good.

Need maybe water specular. Good.

Potential issue low sun and shadow camera far. Light position y=14.4, distance 90. Shadow camera looks slightly down. Orthographic. Good. Shadow map covers. Long shadows may extend beyond 45? Palm height 5, sun elevation 10°, shadow length 5/tan10=28. Island radius 22, shadow could extend 28 beyond, within 45? Maybe. Boat. Shadow camera 45. Good. Could increase to 55. Requirement covers island and boat. 45 enough. Long palm shadows maybe. Fine.

Need maybe shadow camera left/right ±50 to be safe. Map 2048. Use ±50. Good. Top/bottom ±50. Near 1 far 220. Light distance 90. Good. Use 50. Fine.

Need maybe shadow map 2048. Good.

Need maybe `sun.shadow.camera.left = -50;` etc. Good.

Need maybe `sun.shadow.camera.far = 220;`. Good.

Need maybe `sun.shadow.bias = -0.0004; normalBias=0.03`. Good.

Need maybe `sun.shadow.radius = 2`? PCFSoft. Not necessary.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap`. Good.

Need maybe `sun.shadow.mapSize.set(2048,2048)`. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix()`. Good.

Need maybe `sun.target` add. Good.

Need maybe `hemi` intensity 1.0. Good.

Need maybe `ambient` 0.12. Good.

Need maybe `scene.fog` near 90 far 360. Good.

Need maybe ocean fog uniform near/far. Good.

Need maybe sky horizon color. Good.

Need maybe water deep/shallow. Good.

Need maybe tone mapping exposure 1.1. Good.

Need maybe renderer clear. Good.

Let's consider if `ShaderMaterial` uniforms with `THREE.Color` are automatically converted? Color object holds linear values. Shader receives linear. Good.

Need maybe `uSkyHorizon` and `uFogColor` same Color object? If pass same Color instance to both uniforms, okay. But if scene.fog color is Color. Use `new THREE.Color(0xbfd9e6)` separately. Fine.

Need maybe `scene.fog = new THREE.Fog(0xbfd9e6, 90, 360);` Fog color is Color. Good.

Need maybe `uFogColor: { value: new THREE.Color(0xbfd9e6) }`. Good.

Need maybe `uSkyHorizon` same. Good.

Need maybe `uSkyZenith` 0x2f6fb0. Good.

Need maybe `uDeepColor` 0x031a2a. Good.

Need maybe `uShallowColor` 0x0b6f73. Good.

Need maybe `uSunColor` 0xffe6b0. Good.

Need maybe sun light color 0xffe6b0. Good.

Need maybe hemisphere sky 0xbdd7ff ground 0x4a5a3a. Good.

Need maybe island colors. Good.

Need maybe boat colors. Good.

Need maybe leaf color. Good.

Potential issue leaf material with DoubleSide and shadows. Good.

Potential issue `leafGeometry` PlaneGeometry has 2 triangles per segment, 8 segments, 18 vertices. 48 instances. Fine.

Potential issue leaves all at crown but no random rotation around local Y? base quaternion yaw. Good.

Potential issue sway rotates around local axes. Good.

Potential issue leaves may intersect trunk. Fine.

Potential issue palm trunk curve top. Good.

Potential issue trunk base y = baseY -0.15, slightly buried. Good.

Potential issue palm positions maybe on island but if baseY <0? We chose. Good.

Let's maybe compute islandHeight at palm positions with noise unknown but likely >0. If some below water, trunk base underwater. Could ensure by using `const baseY = Math.max(islandHeight(x,z), 0.6);` But then trunk floats if island below. Better choose positions. Our positions r 9-12, base height >3. Good.

Need maybe palm at (10,-6.5) r=11.9, height ~3.5. Good.

Need maybe leaves crown at base+4.5 ~8. Island peak 14. Good.

Need maybe boat at (12,14) r=18.4, island height? r=18.4, R~21.5, t=.144, h=12.5*.144^1.45. ln .144=-1.938*1.45=-2.81 exp=.06*12.5=.75 plus noise. Boat at 18.4 might be near shore, water depth maybe island height .75 above water? Wait boat at (12,14) distance 18.4 from origin. Island radius ~21.5, so boat is on island! That's a problem. Boat at (12,14) is within island radius 21.5, and island height at r=18.4 may be ~0.75 above water, so boat would be on land. Requirement boat floating at about (12,0,14) next to island. Need island radius smaller or boat outside. Island across 30-50, radius 15-25. Boat at distance 18.4. Need island radius less than ~17 at that angle, or boat at 12,14 but island not covering. Our island radius 21.5, boat inside. Need adjust island size/radius to 15-18? Requirement island 30-50 across => radius 15-25. Boat at 18.4. Need island radius around 15-17 so boat outside. But island across 30-34. Good. Set island base radius 16.5 with variation ±1.5. Then across ~30-36. Boat at 18.4 outside. Peak 12.5. Slopes steeper. Palms positions need r <14. Our palm positions r 9-12, okay. Boat at 18.4 outside. Good. Need island 30-50 across. Radius 16.5 => diameter 33 plus variation. Good. Peak 14. Good.

But boat at (12,14) distance 18.4, island radius max maybe 18.5 at some angle. At angle atan2(14,12)=0.862 rad. Island radius = 16.5 +1.8*sin(3*0.862+0.7=3.286)=1.8*(-0.142)=-0.256 +1.2*sin(5*0.862-1.2=3.11)=1.2*0.03=0.036 +0.7*cos(7*0.862+0.3=6.334)=0.7*0.999=0.699. R=16.98. Boat r=18.4 outside by 1.4. Island height at r>R negative. Good. Water. Boat floats. Great. Island across ~33. Good.

Need adjust island geometry size maybe 46 instead of 54? Plane 54 still covers. Island radius 16.5, plane 54 extends. Fine. Could use 46. Use 48 maybe. But no matter. Use 54. Island visible radius 17. Across 34. Good.

Need palm positions r 9-12, within. Heights with R=16.5:
r=9 t=.455, h=12.5*.455^1.45. ln .455=-.787*1.45=-1.141 exp=.319*12.5=3.99 + central exp(-81/22)=.025*1.8=.045 + noise. ~4.0. Good.
r=12 t=.273, h=12.5*.273^1.45. ln .273=-1.298*1.45=-1.882 exp=.152*12.5=1.9 + noise. Good. Palms at r=11.9 height ~2.0. Fine.
Need at least 5 palms. 6. Good.

Need boat at (12,14) outside island. Good. But island radius at angle maybe 17, boat 18.4, water. Good.

Need island "about 30 to 50 units across" 34. Good.

Need island peak 14. Good.

Need shoreline near boat? Boat 1.4 units from shore. Nice.

Need boat stays within 25. yes.

Need maybe boat at (12,14) and island radius 17, distance 18.4, close. Good.

Need maybe water depth at boat. heightAt. Good.

Need maybe island geometry size 54, but island radius 17. Plane extends to 27, underwater. Good.

Need maybe palm positions some r=11.9, height ~2.0, trunk base near shore. Good.

Need maybe palm at (-10.5,-5) r=11.6. Good.

Need maybe island radius variation could make some palm outside? Max R ~18.3. All r<12. Good.

Need maybe boat at angle 0.862, R~17, outside. Good.

Need maybe island across 30-50. yes.

Need maybe "small boat rocking on ocean next to tropical island" yes.

Need maybe boat not on island. Good catch.

Need maybe camera at (35,12,35) looking origin. Boat at (12,14) between camera and island, visible. Island radius 17. Good.

Need maybe boat at distance 18.4 from origin, within 25. yes.

Need maybe boat y follows water. yes.

Need maybe island height function central peak 14.3. Good.

Need maybe island radius 16.5. Use `const R = 16.5 + 1.5*sin... +1.0*sin... +0.6*cos...`. Max ~19.6? 16.5+1.5+1+0.6=19.6. Boat at 18.4 could be inside at some angle? At boat angle R~17.0. But island across max 39.2. Requirement 30-50. Good. But boat at angle fixed. Fine. To be safe, reduce variation: 16.8 +1.2+0.8+0.5 max 19.3. At boat angle compute: 16.8 +1.2*sin(3.286=-.142)=-.170 +0.8*sin(3.11=.03)=.024 +0.5*cos(6.334=.999)=.499 =>17.15. Boat 18.4 outside. Good. Max 19.3. Across 38.6. Good. Use base 16.8. Peak 14.3. Good.

Need island height at r=18.4 >R? R 17.15, outside, h=-1.2-(1.25)*.35=-1.64. Water. Good.

Need maybe boat at 18.4, shore 1.25 away. Good.

Need maybe island geometry size 54. fine.

Need maybe palm positions r up to 11.9, inside. Good.

Need maybe island radius at palm angles >12. yes.

Need maybe beach. Good.

Let's adjust islandRadius:
`return 16.8 + 1.2 * Math.sin(angle * 3.0 + 0.7) + 0.8 * Math.sin(angle * 5.0 - 1.2) + 0.5 * Math.cos(angle * 7.0 + 0.3);`
At angle 0: 16.8 +1.2*sin.7=.773 +0.8*sin(-1.2)=-.746 +0.5*cos.3=.478 =>17.305. Good.
At boat angle .862: 16.8 +1.2*sin(3.286)=-.170 +0.8*sin(3.11)=.024 +0.5*cos(6.334)=.499 =>17.153. Good.
Max maybe 19.3. Across 38.6. Good.

Need island height formula uses R. At r=0 peak 14.3. At r=12 t=1-12/17.15=.300, h=12.5*.300^1.45. ln .3=-1.204*1.45=-1.746 exp=.174*12.5=2.18 + central exp(-144/22)=.0014*1.8=.0025 + noise. ~2.2. Good.

Need maybe palm at r=11.9 height ~2.3. Good.

Need maybe boat at 18.4 water. Good.

Need maybe island shore at r~17. Boat 1.4 away. Good.

Need maybe water waves amplitude 0.86, boat. Good.

Need maybe island beach at water. Good.

Need maybe "island centered on origin" yes.

Need maybe "peak 5 to 15" 14.3. yes.

Need maybe "30 to 50 across" 38.6 max. yes.

Need maybe "sloping into sea" yes.

Need maybe "sand near water and grass/rock higher" yes.

Need maybe "at least 5 palm trees" 6. yes.

Need maybe "curved trunk" yes.

Need maybe "crown leaves" yes.

Need maybe "all leaves one InstancedMesh at least 30" 48. yes.

Need maybe "sway update matrices every frame" yes.

Need maybe "island receives shadows" yes.

Need maybe "boat at (12,0,14)" yes. y updated. Good.

Need maybe "staying within 25 units origin" 18.4. yes.

Need maybe "may drift slowly" no.

Need maybe "height follows water y=heightAt+constant offset" yes.

Need maybe "pitch/roll follow slope sample front/back/beside" yes.

Need maybe "boat meshes cast shadows" yes.

Need maybe "sun matching sky" yes.

Need maybe "shadow camera covers island and boat" ±50. yes.

Need maybe "hemisphere or ambient fill" both. yes.

Need maybe "scene.fog blends far ocean" yes.

Need maybe "ACESFilmic or AgX" yes.

Need maybe "sRGB output" yes.

Need maybe "camera exactly" yes.

Need maybe "OrbitControls allowed" not used.

Need maybe "mid-range GPU" yes.

Need maybe "ocean grid <=256" yes.

Need maybe "shadow maps <=2048" yes.

Need maybe "no external assets" yes.

Potential issue sky sun visible with island radius smaller. Sun above. Good.

Need maybe sun direction low and island peak. Camera y=12, island peak 14.3, sun elevation 10°. Sun above. Good.

Need maybe sky sun disc at top. Good.

Need maybe water specular. Good.

Need maybe island shadow. Good.

Let's think about visual composition. Camera at (35,12,35) looking at (0,2,0). Island radius 17, peak 14. Boat at (12,14) between camera and island, distance from camera sqrt(23^2+21^2)=31.1. Boat length 4. Visible. Island behind. Sun upper center. Ocean. Good.

Need maybe boat at (12,14) is to the right? Camera at (35,35), looking to origin. Boat at (12,14) along line to origin, closer. It may appear center. Good.

Need maybe island peak 14, camera y 12, looking at y2, so island peak above center. Good.

Need maybe boat y around 0.2. Good.

Need maybe water horizon. Good.

Need maybe sky. Good.

Potential issue island radius 17 and camera distance 50, island angular size ~37°. Good. Boat at 31 distance, length 4 angular 7°. Good.

Need maybe palm leaves. Good.

Need maybe water waves visible. Amplitude 0.86, wavelength 11/7/4.3. At distance 30, visible. Good.

Need maybe ocean grid 256 over 600 => 2.34 units per quad. Wavelength 4.3 shortest, ~2 vertices per wave, may alias. But okay. Could reduce ocean size to 500? Requirement at least 400. 500 with 256 =>1.95. Better. Use 500x500. At least 400. Centered. Sky radius 500, ocean corners 353 <500. Good. Fog far 360, edge 250 from origin, camera distance maybe 300. Fog. Use 500. Grid 256. Better wave resolution. Requirement at least 400. Use 500. Ocean extends ±250. Camera at 50, far edge distance ~300. Fog far 360. Good. Sky sphere 500. Ocean corners 353 <500. Good. Use 500. Great.

Need maybe fog near 90 far 360. Ocean edge at 250 from origin, from camera maybe 300. Fog factor ~0.8. Horizon. Good.

Need maybe sky sphere radius 500, ocean corners 353. Good.

Need maybe camera far 1000. Good.

Need maybe island plane 54. Good.

Need maybe water plane 500. Good.

Need maybe wave shortest 4.3, grid 1.95. Good.

Need maybe ocean segments 256. Good.

Need maybe island segments 128. Good.

Need maybe shadow map 2048. Good.

Need maybe performance. Good.

Potential issue ocean plane 500, sky sphere 500. At horizon, ocean edge at 250, sky sphere at 500. The sky sphere is behind. Good.

Need maybe fog far 360 > ocean edge distance 300. Good.

Need maybe scene.fog near 90. Island at 50, no fog. Boat at 31. Good.

Need maybe far ocean blends. Good.

Need maybe water color. Good.

Need maybe sun specular. Good.

Need maybe foam. Good.

Let's consider adding a subtle sun reflection path. Specular with low sun. Good.

Need maybe water normal from waves. Good.

Need maybe Fresnel. Good.

Need maybe deep/shallow. Good.

Need maybe foam. Good.

Potential issue `vWaveHeight` max 0.86, foam smoothstep 0.55-0.85. Some crests. Good.

Need maybe foam near shore plus. Could add radial foam around island radius ~17. But island irregular. Maybe not. Crest foam enough.

Need maybe "foam near crests or near shore is a plus" crest. Good.

Need maybe "realistic" okay.

Let's maybe add a simple procedural detail normal in water fragment to break smoothness? Could use sin functions. But normals from waves already. Additional normal perturbation would not affect heightAt but okay. However could make water more realistic. But shader complexity. Maybe not.

Need maybe water specular exponent 220, sun low, highlight. Good.

Need maybe sky reflection. Good.

Need maybe tone mapping. Good.

Potential issue sky shader sun disc with `smoothstep(0.9994,0.9998,sunDot)` and sunDir low. Good.

Need maybe sun visible but small. Good.

Need maybe `uSunColor` intensity 7. With ACES, bright. Good.

Need maybe glow. Good.

Need maybe sky gradient. Good.

Need maybe horizon color. Good.

Need maybe fog color. Good.

Need maybe island colors. Good.

Need maybe palm leaves. Good.

Need maybe boat. Good.

I think final code.

Let's write code carefully. Need ensure no syntax errors. Use template literals for shaders. Need escape backticks? No.

Let's draft full code:

```ts
import * as THREE from 'three';

interface Wave { ... }

const WAVES: Wave[] = [...];

function glslFloat(value: number): string { return value.toFixed(8); }

const waveHeightGLSL = `
float waveHeight(vec2 p) {
  float h = 0.0;
  ${WAVES.map((wave) => {
    const k = (Math.PI * 2) / wave.wavelength;
    return `{ float k = ${glslFloat(k)}; float phase = k * dot(vec2(${glslFloat(wave.dirX)}, ${glslFloat(wave.dirZ)}), p) - ${glslFloat(wave.omega)} * uTime; h += ${glslFloat(wave.amplitude)} * sin(phase); }`;
  }).join('\n  ')}
  return h;
}
`;

...
```
Need `waveHeightGLSL` uses `uTime` declared in vertex. Good.

`waveNormalGLSL` similar.

Need `heightAt` function:
```
function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const wave of WAVES) {
    const k = (Math.PI * 2) / wave.wavelength;
    const phase = k * (wave.dirX * x + wave.dirZ * z) - wave.omega * t;
    h += wave.amplitude * Math.sin(phase);
  }
  return h;
}
```
Good.

Need `smoothstep` custom? Use THREE.MathUtils. Good.

Need `hash2`, `valueNoise`, `islandRadius`, `islandHeight`. Good.

Need `let waveTime = 0;` maybe before heightAt? no.

Need scene setup.

Let's order:
1 imports, interfaces, WAVES, glsl, heightAt, noise/island.
2 renderer/scene/camera.
3 sunDir, sky, ocean.
4 island.
5 palms/leaves.
6 boat.
7 lights? Sun light should be before? Can add after. Sky uses sunDir. Ocean uses sunDir. Sun light after. Fine.
8 animate, resize, expose.

Need `sunDir` before sky/ocean. Good.

Need `scene.fog` before ocean? Ocean uniforms manual. Scene fog for built-ins. Set before. Good.

Need `renderer` before scene? Either. Create renderer first. Append. Then scene. Good.

Need `document.body` style. Good.

Need `const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });` Type `powerPreference` accepted. Good.
`renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));`
`renderer.setSize(window.innerWidth, window.innerHeight);`
`renderer.outputColorSpace = THREE.SRGBColorSpace;`
`renderer.toneMapping = THREE.ACESFilmicToneMapping;`
`renderer.toneMappingExposure = 1.08;`
`renderer.shadowMap.enabled = true;`
`renderer.shadowMap.type = THREE.PCFSoftShadowMap;`
`renderer.domElement.style.display = 'block';`
`document.body.style.margin = '0';`
`document.body.style.overflow = 'hidden';`
`document.body.appendChild(renderer.domElement);`

Need maybe set body background? no.

Scene:
`const scene = new THREE.Scene();`
`scene.background = new THREE.Color(0xbfd9e6);`
`scene.fog = new THREE.Fog(0xbfd9e6, 90, 360);`

Camera:
`const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1000);`
`camera.position.set(35, 12, 35);`
`camera.lookAt(0, 2, 0);`

SunDir:
`const sunDir = new THREE.Vector3(-0.62, 0.16, -0.62).normalize();`

Sky uniforms:
```
const skyUniforms = {
  uSunDir: { value: sunDir.clone() },
  uHorizon: { value: new THREE.Color(0xbfd9e6) },
  uZenith: { value: new THREE.Color(0x2f6fb0) },
  uSunColor: { value: new THREE.Color(0xffe6b0) },
};
```
Sky shaders. Good.

Ocean uniforms. Good.

Need maybe `uFogColor` new Color. Good.

Need ocean material. Good.

Need island. Good.

Need palms. Good.

Need boat. Good.

Need lights:
```
const sun = new THREE.DirectionalLight(0xffe6b0, 3.2);
sun.position.copy(sunDir).multiplyScalar(90);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -50;
...
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 220;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
scene.add(sun.target);
const hemi = new THREE.HemisphereLight(0xbdd7ff, 0x4a5a3a, 1.0);
scene.add(hemi);
const ambient = new THREE.AmbientLight(0xffffff, 0.12);
scene.add(ambient);
```
Need `sun.target.position.set(0,0,0);` default. Add. Good.

Need maybe `sun.shadow.camera.top = 50; bottom=-50;` yes.

Need maybe `sun.shadow.camera.left/right`. yes.

Need maybe `sun.shadow.camera.updateProjectionMatrix()`. yes.

Need maybe `sun.shadow.mapSize.set(2048,2048);` before. good.

Need maybe `sun.shadow.camera` is OrthographicCamera. good.

Need maybe `sun.shadow.normalBias` property. yes.

Need maybe `sun.shadow.bias`. yes.

Need maybe `sun.shadow.radius` no.

Need maybe `sun.target` add. good.

Need maybe `hemi` and ambient. good.

Need animate. Good.

Need expose. Good.

Potential issue `scene.add(sun.target);` target default at 0. good.

Need maybe `sun.position.copy(sunDir).multiplyScalar(90);` But `sunDir` normalized. good.

Need maybe `sun.shadow.camera.far = 220;` light distance 90, scene. good.

Need maybe `sun.shadow.camera.near = 1;`. good.

Need maybe `sun.shadow.camera.left = -50;` etc. good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` after. good.

Need maybe `sun.shadow.mapSize.set(2048, 2048);` good.

Need maybe `sun.shadow.bias = -0.0004;` good.

Need maybe `sun.shadow.normalBias = 0.03;` good.

Need maybe `sun.castShadow = true;` good.

Need maybe `renderer.shadowMap.enabled = true;` good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` good.

Need maybe `renderer.toneMappingExposure = 1.08;` good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` good.

Need maybe `renderer.setPixelRatio` on resize. good.

Need maybe `renderer.setSize` on resize. good.

Need maybe `camera.aspect` on resize. good.

Need maybe `camera.updateProjectionMatrix()`. good.

Need maybe `window.addEventListener('resize', onResize);` good.

Need maybe `onResize` function declaration before listener. good.

Need maybe `renderer.setAnimationLoop(animate);` good.

Need maybe `__ready` false before. good.

Need maybe `let ready = false;` before animate. good.

Need maybe `const clock = new THREE.Clock();` before animate. good.

Need maybe `let waveTime = 0;` near top. good.

Need maybe `updateBoat(0); updateLeaves(0);` before animate? Could call after functions. But animate first. To ensure initial, call after definitions before setAnimationLoop. Need `updateBoat` and `updateLeaves` defined. We can call. Good.

Need maybe `oceanUniforms.uTime.value = 0;` initial. good.

Need maybe `boat.position.y = heightAt(12,14,0)+0.18;` initial. good.

Need maybe `updateBoat(0);` after function. good.

Need maybe `updateLeaves(0);` after function. good.

Need maybe `__boat` etc after. good.

Potential issue `updateLeaves` uses `leafData` and `leaves`; defined. good.

Need maybe `leafData` length 48. good.

Need maybe `leaves.instanceMatrix.needsUpdate = true;` in update. good.

Need maybe `leaves.setMatrixAt` before first render. good.

Need maybe `leaves.instanceMatrix.needsUpdate` after. good.

Need maybe `leafMesh` name `leaves`. Expose. good.

Need maybe `__leaves = leaves;`. good.

Need maybe `__island = island;`. good.

Need maybe `__boat = boat;`. good.

Need maybe `__sun = sun;`. good.

Need maybe `__ocean = { heightAt, time: () => waveTime };`. good.

Need maybe `__scene`, `__camera`, `__renderer`. good.

Need maybe `__ready = false;` before. good.

Need maybe after first render set true. good.

Potential issue if `window` not defined in TS? DOM lib. yes.

Need maybe no `OrbitControls`. good.

Let's consider if `ShaderMaterial` with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` might fail because `gl_FragColor` is not defined in WebGL2 GLSL3? ShaderMaterial default GLSL1, so gl_FragColor defined. Good.

Need maybe `ShaderMaterial` `toneMapped` default true. yes.

Need maybe sky material `depthWrite:false` but `depthTest` true. good.

Need maybe sky `side: THREE.BackSide`. good.

Need maybe sky `fog:false` not needed. good.

Need maybe ocean `side: THREE.FrontSide` default. good.

Need maybe ocean `frustumCulled=false` because large and camera inside? The plane bounding sphere radius 353, camera inside, frustum culling likely not cull. But set false. good.

Need maybe island `frustumCulled` default. good.

Need maybe leaves `frustumCulled=false` because instance matrices update. good.

Need maybe boat group. good.

Need maybe `boat.traverse` cast/receive. good.

Need maybe `island.receiveShadow = true;` good.

Need maybe `island.castShadow = false;` default. good.

Need maybe palm trunks cast/receive. good.

Need maybe leaves cast/receive. good.

Need maybe sun shadow camera covers. good.

Need maybe `scene.fog` affects island/boat. good.

Need maybe water manual fog. good.

Need maybe sky no fog. good.

Need maybe horizon blend. good.

Need maybe `uFogNear`/far match scene.fog. yes 90/360.

Need maybe `uFogColor` match scene.fog color. yes.

Need maybe `uSkyHorizon` match. yes.

Need maybe water reflection sky. good.

Need maybe sun specular. good.

Need maybe foam. good.

Need maybe deep/shallow. good.

Need maybe normals. good.

Need maybe heightAt. good.

I think final.

Let's maybe include a few rocks? Not necessary. Could add simple rocks to island for visual. But more code and potential. Skip.

Need maybe add a small beach ring? Vertex colors. good.

Need maybe add `islandMaterial.flatShading = false`. default.

Need maybe add `islandGeometry.computeVertexNormals()`. good.

Need maybe color attribute. good.

Need maybe `islandPos.needsUpdate = true;` before compute normals. good.

Need maybe `islandGeometry.setAttribute('color', new THREE.BufferAttribute(islandColors, 3));` good.

Need maybe `islandMaterial.vertexColors = true`. good.

Need maybe `island.receiveShadow = true`. good.

Need maybe `scene.add(island)`. good.

Need maybe `__island`. good.

Potential issue `THREE.MathUtils.smoothstep(h, -0.8, 0.4)` if h below min returns 0, above max 1. good.

Need maybe `tempColor.copy(wetSandColor).lerp(sandColor, ...)`. good.

Need maybe `tempColor.multiplyScalar(variation)` can exceed 1? Color components maybe >1, but vertex colors can be >1? It might clamp? Not. Variation max 1.15. Fine. Could clamp. Not necessary. But for color >1, tone mapping. Fine.

Need maybe `wetSandColor` 0x8f7a4e. good.
`sandColor` 0xd8c08a. good.
`grassColor` 0x3f7a2e. good.
`rockColor` 0x6b6a63. good.

Need maybe island height color thresholds. good.

Need maybe `h < 0.25` wet sand. `h < 1.8` sand to grass. `h < 8.5` grass to rock. `else rock`. good.

Need maybe at h=0.25 wet sand to sand. good.

Need maybe at h=1.8 grass. good.

Need maybe at h=8.5 rock. good.

Need maybe peak rock. good.

Need maybe slopes. good.

Need maybe palm trunk material. good.

Need maybe leaf material. good.

Need maybe leaf geometry. good.

Need maybe `leafPos.setZ(i, Math.sin(t * Math.PI) * 0.38 + t * t * 0.12);` At t=1 z=.12. Good. At t=0 z=0. Good.

Need maybe `leafPos.setX(i, leafPos.getX(i) * taper);` At tip taper .18. Good.

Need maybe `leafGeo.computeVertexNormals();` good.

Need maybe `leafMaterial.side = THREE.DoubleSide`. good.

Need maybe `leaves.castShadow = true;` good.

Need maybe `leaves.receiveShadow = true;` good.

Need maybe `leaves.frustumCulled = false;` good.

Need maybe `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` good.

Need maybe `scene.add(leaves);` good.

Need maybe leaf data. good.

Need maybe `const crown = curve.getPoint(1);` returns Vector3. good.

Need maybe `position.y += 0.05;` good.

Need maybe `baseQuaternion` new. good.

Need maybe `scale` new. good.

Need maybe `phase`. good.

Need maybe `leafData.push`. good.

Need maybe `updateLeaves` function. good.

Need maybe `leafSwayEuler.set` with order default. good.

Need maybe `leafSwayQuaternion.setFromEuler`. good.

Need maybe `leafQuaternion.copy(data.baseQuaternion).multiply(leafSwayQuaternion);` good.

Need maybe `leafMatrix.compose(data.position, leafQuaternion, data.scale);` good.

Need maybe `leaves.setMatrixAt(i, leafMatrix);` good.

Need maybe `leaves.instanceMatrix.needsUpdate = true;` good.

Need maybe boat. good.

Need maybe `const boat = new THREE.Group();` good.

Need maybe `boat.position.set(12, 0, 14);` good.

Need maybe `boat.rotation.order = 'YXZ';` good.

Need maybe `boat.rotation.y = 0.55;` good.

Need maybe `boat.position.y = heightAt(12, 14, 0) + 0.18;` good.

Need maybe hull. good.

Need maybe deck. good.

Need maybe cabin. good.

Need maybe mast. good.

Need maybe sail. good.

Need maybe boom. good.

Need maybe traverse. good.

Need maybe `scene.add(boat);` good.

Need maybe `updateBoat` function. good.

Need maybe `boat.rotation.x` and z. good.

Need maybe `boat.position.y`. good.

Need maybe `THREE.MathUtils.clamp`. good.

Need maybe `Math.atan`. good.

Need maybe `heightAt`. good.

Need maybe animate. good.

Need maybe `renderer.setAnimationLoop(animate);` good.

Need maybe `window.addEventListener('resize', onResize);` good.

Need maybe expose. good.

Potential issue `const onResize = () => { ... }` vs function. Use function declaration. good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` on resize. good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` good.

Need maybe `camera.aspect = window.innerWidth / window.innerHeight;` good.

Need maybe `camera.updateProjectionMatrix();` good.

Need maybe no `window.innerWidth` zero. no.

Need maybe `document.body` style. good.

Need maybe `renderer.domElement.style.display = 'block';` good.

Need maybe `renderer.domElement.style.width = '100%';` not needed. setSize sets. good.

Need maybe `renderer.domElement.style.height = '100%';` not needed. good.

Need maybe `document.body.appendChild`. good.

Need maybe `renderer.setAnimationLoop` after. good.

Need maybe `__ready` false. good.

Need maybe after first frame. good.

I think final code ready.

Let's ensure no accidental use of `Math.PI` in shader string? We use JS to compute. good.

Need maybe GLSL `dot(vec2(...), p)` where p is vec2. good.

Need maybe GLSL `grad += vec2(...) * (amp * k * cos(phase));` good.

Need maybe `normalize(vec3(-grad.x, 1.0, -grad.y))`. good.

Need maybe `vNormal = n;` n normalized. good.

Need maybe `vWorldPosition = worldPosition.xyz;`. good.

Need maybe `gl_Position = projectionMatrix * viewMatrix * worldPosition;`. good.

Need maybe ocean fragment `cameraPosition` built-in. good.

Need maybe sky fragment `cameraPosition`. good.

Need maybe `uSunDir` in sky and ocean. good.

Need maybe `uTime` in ocean fragment. good.

Need maybe `uFogNear`, `uFogFar`. good.

Need maybe `uDeepColor`, `uShallowColor`, `uSkyHorizon`, `uSkyZenith`, `uFogColor`. good.

Need maybe `uSunColor` in sky. good.

Need maybe `#include` chunks. good.

Potential issue `#include <tonemapping_fragment>` uses `toneMapping` function but if `renderer.toneMapping` ACES, prefix defines. good.

Potential issue `#include <colorspace_fragment>` uses `linearToOutputTexel`. prefix defines. good.

Need maybe ShaderMaterial `toneMapped` default true. yes.

Need maybe sky material `toneMapped` default true. yes.

Need maybe ocean material `toneMapped` default true. yes.

Need maybe built-in materials tone mapped. yes.

Need maybe renderer outputColorSpace. yes.

Need maybe scene.fog. yes.

Need maybe `renderer.setClearColor` no.

Need maybe `scene.background` color. good.

Need maybe `sky` covers. good.

Need maybe `sky.renderOrder=-1`. good.

Need maybe `sky.frustumCulled=false`. good.

Need maybe `ocean.frustumCulled=false`. good.

Need maybe `leaves.frustumCulled=false`. good.

Need maybe `island` no. good.

Need maybe `boat` no. good.

Need maybe `sun` no.

Need maybe `hemi` no.

Need maybe `ambient` no.

Need maybe `__scene` etc. good.

I think final.

Let's produce code block only.