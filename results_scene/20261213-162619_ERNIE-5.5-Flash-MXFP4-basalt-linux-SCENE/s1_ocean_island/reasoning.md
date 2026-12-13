We need answer single ts code block only. Need craft complete TypeScript file with imports. Must compile strict. Need implement all. Need think carefully.

We need generate scene realistic. Must include ocean shader large at least 400x400 centered origin, waves sum >=3 directions wavelengths speeds, crest height 0.5-2. Expose __ocean heightAt/time match shader. Boat at 12,0,14 within 25 drift slowly, y water + offset, pitch roll sample, meshes shadows. Island procedural centered, 30-50 across, peak 5-15, sand/grass/rock vertex colors. >=5 palms, leaves ALL one InstancedMesh >=30 instances, sway matrices every frame. __leaves. island receives shadows. Sky gradient or addon. Sun directional matching, shadows camera covers island boat. Expose __sun. Hemisphere. Fog, ACES/sRGB. Camera exactly 35,12,35 look at 0,2,0. Performance ocean <=256 segments, shadow <=2048. Set animation loop. renderer created appended body. resize. ready after first frame. Expose scene camera renderer. Need no external assets.

Need ensure tsc --strict no errors. Need types for window properties cast any. Need imports. Three version maybe available. Addons import okay. Could avoid OrbitControls to keep camera fixed. Need camera "at exactly (35,12,35) looking at (0,2,0)". Camera lookAt. No controls.

Need write robust realistic shaders.

Approach:

Renderer:
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); maybe max 1.75 for perf. shadowMap.enabled true; type PCFSoftShadowMap; toneMapping ACESFilmic; toneMappingExposure maybe 1.1; outputColorSpace = THREE.SRGBColorSpace (r152+). size.

Scene fog: THREE.FogExp2? Requirement scene.fog. Use Fog(0xbcd8ea, 80, 360) or FogExp2. Better FogExp2 with density 0.0028 and sky color; but if Sky shader doesn't respect fog? sky. Ocean fog shader manual. Island fog by material. Fog should blend far ocean horizon. Sky gradient dome with shader, no fog. Set scene.fog = new THREE.Fog(0xb8d7e8, 110, 330) maybe water extends 1000, camera near 0, island. At camera 50 distance, horizon. Need fog ocean shader with fog uniforms based on camera distance; ShaderMaterial fog true and include chunks? We can manually compute fog with distance from camera and fog color/near/far. Simpler custom.

Sky: ShaderMaterial BackSide sphere radius 800 maybe with gradient and sun glow. Need visible sun position. Use sunDir vector normalized. Camera far 2000. Sky shader vertex passes world position; fragment computes direction. gradient based y, sun dot, sun disk. Need colors. Alternatively Sky addon requires uniforms and tone mapping. But custom no assets. Use sky dome.

Sun DirectionalLight position sunDir * 120. shadow camera covers island and boat: left -60 right 60 top 60 bottom -60 near 1 far 300 maybe. Map 2048. Need target origin. intensity maybe 3.0 with physically correct? Three r155 default useLegacyLights false. Need maybe 3.0. Hemisphere 0.6. Ambient? Hemisphere fill.

Ocean:
Geometry PlaneGeometry(1000,1000,256,256) maybe at y=0 rotateX(-PI/2) geometry? ShaderMaterial with vertex displacement. If plane geometry rotateX, positions x,z. Better create PlaneGeometry(1000,1000,256,256); rotateX(-PI/2) then positions x,z y=0. But ShaderMaterial vertex needs original undisplaced position x,z. With plane rotated via geometry, position attribute x,z. Vertex uses position.xz. Need compute normal analytically from waves. We can use custom ShaderMaterial with uniforms uTime, sunDirection, deepColor, shallowColor, skyColor, fogColor, fogNear/far, sunColor, cameraPosition (built-in cameraPosition available). Vertex compute wave sum height and derivatives. Need Gerstner? Use sine waves simpler heightAt. At least 3 directional waves. Could use 4. Need height function matches. Sum of directional sine with amplitudes and wavelengths. For normals derivative. Height crest-to-trough: sum amplitudes*2 maybe 1.5. Need visible. Let's choose 4 waves:
dir1 normalized (1,0.35) wavelength 18 amplitude 0.42 speed 1.3
dir2 normalized (-0.55,1) wavelength 11 amp 0.22 speed 1.8
dir3 normalized (0.8,-0.6) wavelength 7 amp 0.12 speed 2.4
dir4 normalized (-0.2,-1) wavelength 26 amp 0.30 speed 0.9. Sum amplitudes 1.06, crest-to-trough up to 2.12. Good. Need shader and JS same constants and formula. Use sin(dot(dir,pos)*k + t*speed?) Usually phase = dot(dir, p)*k - omega*t, with speed = omega/k. height = amp*sin(phase). Need time. JS use same.

Shader function:
float waveHeight(vec2 p, float t) { return ...; }
vec2 waveGrad? For normals: derivatives dh/dx = sum amp*k*dir.x*cos(phase), dh/dz = sum amp*k*dir.y*cos(phase). Normal = normalize(vec3(-dhdx, 1.0, -dhdz)). For Gerstner small shift ignored. Vertex displacement only y.

Ocean shader:
uniform float uTime; uniform vec3 uSunDirection; uniform vec3 uDeepColor; uniform vec3 uShallowColor; uniform vec3 uSkyColor; uniform vec3 uFogColor; uniform float uFogNear; uFogFar; uniform float uSunIntensity; maybe uFoamColor.
varying vec3 vWorldPos; varying vec3 vNormal; varying float vWaveHeight; varying vec3 vViewDir? can compute in fragment using cameraPosition.

Vertex:
vec3 pos = position; // after rotate geometry, y 0, x/z.
float h = waveHeight(pos.xz,uTime);
pos.y += h;
vec4 world = modelMatrix * vec4(pos,1.0);
vWorldPos=world.xyz;
vec2 grad = waveGradient(pos.xz,uTime);
vNormal=normalize(mat3(modelMatrix)*vec3(-grad.x,1.0,-grad.y)); modelMatrix identity (ocean at origin). Need normal matrix? modelMatrix no scale. Use mat3(modelMatrix). But plane geometry rotated already so normal local? We're constructing normal in world x,z; modelMatrix identity. Fine. vWaveHeight = h.
gl_Position = projectionMatrix * viewMatrix * world;

Fragment:
vec3 N=normalize(vNormal);
vec3 V=normalize(cameraPosition - vWorldPos);
float fresnel = pow(1.0 - max(dot(N,V),0.0), 5.0); maybe 0.02 + 0.98*fresnel.
Water base color mix deep/shallow based on height and maybe view? shallow near crests. Use vWaveHeight.
float diffuse = max(dot(N, sunDir),0). spec = pow(max(dot(reflect(-sunDir,N),V),0), 180) * 3.0. Need highlight.
Sky reflection: mix sky color based on reflected ray y. Could approximate uSkyColor plus horizon. reflect(-V? Actually R = reflect(-V,N) (incident from view to surface? reflect(-V,N) yields outgoing? Standard R=reflect(-V,N); if V from surface to camera, incident = -V, reflect around N = direction reflected. Dot with sun etc. For spec use reflect(-sunDir,N) dot V. Fine.
color = mix(deep, shallow, smoothstep(-0.8,1.0,vWaveHeight)); color += fresnel * skyColor * 0.8; color += spec * sunColor. Foam near crests: smoothstep(0.65,1.0,vWaveHeight) * noise? Without texture can use sin patterns. But plus shore foam not needed. Add crest foam with procedural noise from world xz and time maybe. Use simple hash/noise? Could use fbm function. Shader complexity moderate. Could use foam = smoothstep(0.75,1.05,vWaveHeight) * (0.5+0.5*sin(...)) maybe. But waves max maybe 1.06; crest foam. Need no textures. Add subtle.
Fog: float dist = length(cameraPosition - vWorldPos); fogFactor = smoothstep(uFogNear,uFogFar,dist); color=mix(color,uFogColor,fogFactor).
Tone mapping? ShaderMaterial toneMapped default true? ShaderMaterial has toneMapped true? In three, ShaderMaterial toneMapped true default? I think Material.toneMapped true. But custom shader must include tonemapping_fragment/colorspace_fragment? If using ShaderMaterial, renderer appends? Actually ShaderMaterial fragment shader is used as is, no automatic tone mapping/color space unless include chunks. Need include `#include <tonemapping_fragment>` and `<colorspace_fragment>` after gl_FragColor. In ShaderMaterial, includes resolved. Need also fog? We do manual. Need include `#include <common>`? Not necessary but for saturate? Use clamp. For output color space include. For tone mapping, `gl_FragColor = vec4(color,1.0); #include <tonemapping_fragment> #include <colorspace_fragment>`. Three r152 uses colorspace_fragment. If version unknown? Requirement likely modern. Use `THREE.SRGBColorSpace`. Need compile. We can include. If older? likely current. Fine.

Sky shader similar includes tonemapping/colorspace. Use BackSide, depthWrite false. uniforms sunDirection, topColor, horizonColor, sunColor. Vertex varying vWorldPosition. Fragment normalize(vWorldPosition - cameraPosition?) Sky sphere centered at camera? If sphere at origin radius 900 and camera inside near origin. Direction = normalize(vWorldPosition - cameraPosition) maybe. Or normalize(vWorldPosition) since camera near origin. Better use vWorldPosition. But if sphere centered at origin and camera at 35, direction slight. Fine. Sun visible: dot(dir,sunDir), smoothstep for disk, glow. Horizon gradient based dir.y. Add subtle clouds? Not necessary. Maybe procedural clouds in sky for realism? Could add fbm clouds but time? Need not. Could add a few using noise. But sky gradient + sun enough. Realistic maybe add clouds. But performance? Fragment full screen simple. Add simple cloud bands using fbm? Could. But no external assets. Need good-looking. We can implement 2D noise on direction projected? Might be expensive but okay. But not necessary.

Island:
Procedural mesh. Need centered origin, 30-50 across, peak 5-15. Use radial height function with noise. Create PlaneGeometry? Better custom BufferGeometry grid maybe 128x128 over 50x50, height function. Need island slopes into sea. Use PlaneGeometry(48,48,128,128), rotateX(-PI/2), displace y by islandHeight(x,z). Vertex colors based height and slope. Need normals computeVertexNormals. Material MeshStandardMaterial({vertexColors:true, roughness:0.95, metalness:0, flatShading? false}). Receives shadow. Cast? island castShadow maybe true? Requirement receives. Could cast. Need create island group? Mesh exposed. Add some rocks? Could add boulders using dodecahedrons? But requirement island mesh. Could make group with terrain + rocks, expose group. But island itself receives. Use Group. But height sampling for palms. Need island height function same as mesh. Need deterministic noise. Implement value noise / fbm in JS. Need create radial shape.

Island dimensions: base radius ~22 (44 across). Height peak ~10. Need shoreline. Function:
function hash2(x,z) deterministic. valueNoise with smooth interpolation. fbm.
islandHeight(x,z):
r = sqrt(x*x+z*z)
base = 10.5 * smoothstep? Need height at center 10, at r 22 zero below. Use radial profile: h = 10.5 * pow(max(0,1 - r/23), 1.6) maybe at center 10.5. Add noise * (1 - r/23) * 1.5. But slope into sea: for r > 22, negative? Mesh extends 48, we want underwater slope. Could height = 10.5 * smoothstep? Actually for r > 22, height negative gradually to -2 at edge. Formula:
const t = clamp(1 - r/23,0,1); base = 10.5 * Math.pow(t,1.7); // at r=0 10.5, at 23 0.
shore = -1.8 * smoothstep(22, 26, r)? Need below water beyond. Could add -2.5 * smoothstep(20,28,r). At r=23 maybe -? Then shoreline around 21.
noise = fbm(x*0.18,z*0.18)*1.2 * smoothstep(0,0.35,t)? plus small.
Also maybe a secondary hill. Need peak 5-15. center around 10.
But island mesh 48x48, ocean water at y waves. Island mesh y heights; underwater part visible through water? Water opaque mostly. Fine.
Need vertex colors:
height h. If h < 0.4 sand color (0.86,0.76,0.52); h<2.0 sand/grass blend; h>2 grass green; higher rock gray; slope? Compute approximate normal after compute? Vertex colors before normals. Could use height and noise. Need sand near water, grass higher, rock peaks. Use color:
if h < 0.6: sand
else if h < 2.2: mix sand/grass
else if h < 7: grass with variation
else rock mix.
Need color attribute. Use THREE.Color and lerp. Vertex colors in sRGB? Buffer colors linear? Three Color set hex converts? In r152 Color.setHex assumes SRGB? Actually Color.setHex(hex, colorSpace=SRGBColorSpace) converts to linear working. For vertex colors, values expected linear? Three vertex colors are linear? Usually setRGB with values considered linear? Could just use new THREE.Color(hex) and use r,g,b (converted to linear). Fine.

Need maybe add rocks around island. Could create 8 dodecahedron meshes with gray material, cast/receive. But island group. Adds detail. Need not too many.

Palm trees:
At least 5. Need curved trunk and crown leaves. Draw ALL leaves of all palms as ONE InstancedMesh >=30 instances. Need leaves sway by updating instance matrices every frame. Trunks can be meshes (cylinders segments curved). Need leaves one InstancedMesh. Each palm crown maybe 7 leaves => 5 palms*7=35. Use one InstancedMesh with leaf geometry. Need each leaf instance matrix computed each frame based on palm positions and sway. Leaf geometry: could be a custom plane/leaf shape (e.g., elongated diamond) with green material double side. Need realistic palm leaves. Use a custom BufferGeometry for a palm frond with central rib? Simpler: create leaf geometry as a tapered plane with segments curved downward? Since instance matrices can orient and scale. But all leaves same geometry. Could make a palm frond geometry in local coordinates extending along +X, drooping in Y? Then instance matrix rotates around Y and tilts. But sway requires update matrices. We can create geometry with vertices along x from 0 to length 2.2, width varying, y droop maybe -0.4*(x/len)^2, z width. Actually if leaf local extends +X and droops, then instance matrix rotates around Y to radial direction. Need crown at top of trunk. For each leaf, matrix = translation(crown) * rotationY(angle) * rotationZ? Need leaf extends outward and droops. Geometry local x from 0 to L, y droop negative, z width. If rotate around Y angle, leaf extends radial. Add sway by rotating around local? Could compose matrix with quaternion from Euler. Need update every frame. Could use Object3D dummy: position crown, rotation.set(0, angle + sway, tilt?) But geometry local x. If rotate Y angle, x axis points radial. Need tilt around Z? Rotation around Z tilts x-y plane; positive z rotation raises? We can set rotation order YXZ? Simpler use dummy.position, dummy.rotation.set(0, angle + sway*0.2, -0.15 + sway*0.1) maybe. But Euler order XYZ means rotation around X then Y then Z? Actually matrix composed. Fine.

But leaves should be at crown top. Trunk curved. Need palms positions on island with height > maybe 2 and radius < 18. Choose 6 palms. Need deterministic. Use positions e.g. (6,4), (-7,5), (3,-8), (-9,-4), (10,-2), (-2,10). Need island height. Need ensure not underwater. Could sample and adjust? Use fixed and compute y = islandHeight(x,z). If below 1.5 maybe move? We can choose known. Need island radial. Let's design height and choose positions. Could programmatically place palms using list and if h<1.5 skip? Requirement at least 5. Use fixed positions within radius 15 where height likely >2. Need compute. Let's design island height.

Implement noise:
function hash(x:number,z:number):number { let h = Math.sin(x*127.1+z*311.7)*43758.5453; return h - Math.floor(h); }
valueNoise(x,z): floor, frac, smooth, mix.
fbm(x,z): sum octaves.

islandHeight(x,z):
const r=Math.hypot(x,z);
const t=THREE.MathUtils.clamp(1 - r/23, 0, 1);
let h = 11.0 * Math.pow(t, 1.55);
// add central hill maybe
h += 1.2 * Math.exp(-((x-2)^2+(z+1)^2)/40) * t? Hmm.
const n = fbm(x*0.16+10, z*0.16-4); // 0..1
h += (n-0.5)*2.0 * Math.min(1, t*2.5);
// shoreline negative beyond 22
h -= 2.2 * smoothstep(20, 27, r);
// small detail
h += (fbm(x*0.5,z*0.5)-0.5)*0.25 * t;
return h;
At r=0 t=1 h=11 + noise maybe ±1 = 10-12. At r=10 t=0.565 pow1.55=0.414*11=4.55 + noise. At r=15 t=.348 pow=.194*11=2.13 + noise maybe. At r=20 t=.13 pow=.041*11=.45 - smoothstep(20,27,20)=0. So shoreline around 20. At r=23 t=0 h=0 -2.2*smoothstep(20,27,23) ~ -0.9. Good. Island across ~46 (radius 23) within 30-50. Peak ~11. Good.
Palms at radius <=14 height >2. Choose:
(5,6) r7.8 h maybe 5.5
(-7,4) r8.1
(2,-9) r9.2
(-9,-5) r10.3
(9,-3) r9.5
(-3,11) r11.4
Maybe 6. Need at least 5. Use 6.

Trunks: curved. Use TubeGeometry along CatmullRomCurve3 points from base to top with slight lean. Radius maybe 0.16, radialSegments 6, tubularSegments 8. Material brown standard. Each trunk mesh castShadow receive. Need crown position = top point. For leaves instanced, need store palm data {base, top, angleOffset, phase, scale}. Trunk curve points: base (x, y, z), mid (x+leanX*0.4, y+height*0.55, z+leanZ*0.4), top (x+leanX, y+height, z+leanZ). Height 4-6. Lean random. Need trunk geometry. Could use CylinderGeometry segments? TubeGeometry with curve. Need cast shadows. Add maybe coconuts? Not necessary. But at least 3 meshes boat.

Leaves geometry:
Create custom BufferGeometry. Need normals. Could create a frond shape with central spine and leaflets? To look good, maybe create a single leaf blade as a long tapered plane with a slight V cross-section and serrated edges? Since instanced 36, can be moderately detailed. Build vertices along length segments (e.g., 10) with width profile. For each segment i, x = i/segments * length. width = sin(pi * t)^0.7 * maxWidth * (1 - 0.2t). y = -droop * t^2 + maybe central ridge? z ± width/2. Need triangles. Add central ridge y +0.03? Could create 3 vertices per segment: left, center, right, with center y + ridge. Then triangles. Normals compute. Material MeshStandardMaterial({color:0x2f7d32, roughness:0.8, side:DoubleSide, vertexColors? maybe}). Could add vertex colors gradient? Use color attribute maybe. But instanced all same. We can set material color. Need leaves cast shadows? InstancedMesh castShadow true, receiveShadow maybe. Requirement boat meshes cast shadows. Leaves maybe cast. Fine.

Leaf local length maybe 2.4, width 0.55. Instances scale random 0.8-1.2. 6 palms * 7 =42. Good.

Sway update every frame:
const dummy = new THREE.Object3D();
for each leaf data:
  const sway = Math.sin(time*1.3 + phase + i*0.7)*0.12 + Math.sin(time*2.1+...)*0.04;
  dummy.position.copy(top);
  dummy.rotation.set(0, angle + sway*0.5, -0.15 + sway); // Need leaf droop geometry already; rotation around Z tilts.
  dummy.scale.set(scale, scale, scale);
  dummy.updateMatrix();
  leaves.setMatrixAt(index, dummy.matrix);
leaves.instanceMatrix.needsUpdate = true;
Need initial set before first render? In animate update. Fine. But leaves instanceMatrix needs usage DynamicDrawUsage. Set.

Potential issue leaf geometry local extends +X; rotation Y angle. To make crown radial. Add rotation around Z? If rotation order default XYZ, rotation z applied? Matrix = R_x R_y R_z? Three Euler order XYZ means rotation matrix R = R_x * R_y * R_z? Actually makeRotationFromEuler for XYZ: te[0]=c2*c3... It's R_x R_y R_z? Need not exact. Sway visible.

Could also animate trunk? Not required. Leaves only.

Boat:
Group at (12,0,14), about 4 units long. Need hull, deck/cabin, mast/sail at least 3 meshes. Need float at y heightAt + offset. Pitch/roll from slope. Need boat group position x,z maybe drift slowly within 25. Requirement floating at about (12,0,14) staying within 25. Could keep x=12,z=14 and maybe drift small circle? "may drift slowly". Simpler fixed x,z = 12,14. But "Every frame its height follows water: y = heightAt(x,z,time()) plus constant offset". If fixed, okay. Need pitch/roll sample front/back/beside. Need orientation. Boat length along local Z or X? We can build hull length along Z (4 units). Group rotation y maybe -0.6. For sampling front/behind, need world direction based on boat yaw. Could set boat.rotation.y = -0.7. But if we set rotation order? Need pitch/roll. Better group rotation order 'YXZ'; yaw fixed, pitch x, roll z. Boat local forward +Z? Build hull along Z. Sample front/back along local +Z rotated by yaw. Side along local +X. Compute heights:
const yaw = -0.65;
const forward = new THREE.Vector2(Math.sin(yaw), Math.cos(yaw))? For local +Z transformed by rotation Y yaw: x = sin(yaw)*z? Rotation Y: x' = x cos + z sin; z' = -x sin + z cos. For local (0,0,1): x=sin(yaw), z=cos(yaw). Right local +X: x=cos(yaw), z=-sin(yaw).
front = pos + forward*1.6; back = pos - forward*1.6; left/right = pos ± right*0.9.
hFront, hBack, hLeft, hRight.
pitch = atan2(hFront - hBack, 3.2)? Need sign. Boat local +Z forward. Rotation around X positive tilts +Z downward? In Three, rotation X positive rotates Y toward Z? For point (0,0,1), R_x: y' = -sin? Matrix: y' = y cos - z sin; z'= y sin + z cos. For z=1, y'=-sin. So positive pitch lowers front. If hFront > hBack, front should rise => pitch negative. So pitch = -atan2(hFront-hBack, length). Roll around Z: local +X right. Rotation Z positive rotates X toward Y (x'=cos x - sin y; y'=sin x + cos y). For x=1, y'=sin positive => right rises. If hRight > hLeft, right should rise => roll positive. roll = atan2(hRight-hLeft, width). Need maybe clamp. Use boat.rotation.set(pitch, yaw, roll, 'YXZ')? Euler order YXZ means yaw then pitch then roll? Set rotation.order='YXZ'; rotation.y=yaw; rotation.x=pitch; rotation.z=roll. Good.
Height y = heightAt(x,z,t)+0.35? Hull bottom maybe at y=0? Build hull centered with bottom at -0.35, deck at 0.2. Group y = water + 0.25? Need float. Let's design hull geometry: Could use a custom hull shape from primitives? Requirement built from primitives. Use a scaled/rotated? A boat hull can be made from a BoxGeometry scaled? Better use CapsuleGeometry? But "hull" mesh. Could use a custom BufferGeometry? They said built from primitives (hull, deck or cabin, mast and sail; at least 3 meshes). We can use primitive geometries: hull maybe a stretched SphereGeometry half? Or use CylinderGeometry with 4? Need good-looking. Could create hull using LatheGeometry? That's not primitive? It is geometry. But requirement primitives maybe okay. Use a combination: hull as a scaled SphereGeometry (half) or CapsuleGeometry. A small boat 4 long, 1.6 wide, 0.8 high. Use SphereGeometry(1, 24, 12, 0, Math.PI*2, 0, Math.PI/2)? That's top hemisphere. Scale (0.8,0.55,2.0). But need hull shape with pointed bow. Could use custom hull geometry from vertices for better. But "built from primitives" likely means no external model; custom geometry okay? To be safe, use primitives: hull = new THREE.Mesh(new THREE.CapsuleGeometry(0.65, 2.4, 8, 16), material); rotate X 90? Capsule along Y by default, length 2.4 plus caps. Rotate X 90 to align Z. Scale y 0.55? Capsule cross-section circular; scale y 0.55 gives hull. But capsule full rounded, not open deck. Add deck box on top. Could look like a canoe. Use hull capsule scaled (0.85,0.5,1) maybe. Need length 4: CapsuleGeometry(radius=0.65,length=2.7) total 4.0 along Y, rotateX(PI/2) -> along Z. Scale x=1.1, y=0.55? After rotation, local? Mesh scale applied after geometry rotation? If geometry rotated, scale axes world local. Capsule along Z after rotateX. Scale (1.0,0.55,1.0) makes vertical flattened. Good. But capsule ends rounded, boat. Material wood dark. Add deck: BoxGeometry(1.2,0.12,2.6) at y=0.25. Cabin: BoxGeometry(0.9,0.55,1.0) at y=0.55 z=-0.4. Mast: CylinderGeometry(0.05,0.06,3.2,8) at y=1.8. Sail: custom triangle? Requirement sail mesh. Use BufferGeometry triangle or PlaneGeometry? A triangular sail from BufferGeometry, material DoubleSide. Could use THREE.ShapeGeometry? Simpler custom BufferGeometry with vertices (0,0,0), (0,2.2,0), (1.4,0.2,0) maybe in XY plane, position at mast. But sail should be visible from camera. Boat at (12,14), camera (35,35) looking origin; view direction from boat to camera (23,21) roughly. Sail plane orientation? If sail in local X-Y plane (normal Z), boat yaw -0.65, normal world? Could be visible. Add slight curve? Use PlaneGeometry? Triangular sail custom. Need castShadow. Could use MeshStandardMaterial({color:0xf5efe0, side:DoubleSide, roughness:0.9}). Sail mesh castShadow. Add boom maybe cylinder. At least 3 meshes; we'll have hull, deck, cabin, mast, sail, boom = 6. All castShadow. Group exposed.

Need boat meshes cast shadows. Set traverse.

Boat bobbing: y = heightAt + 0.28? Hull center at group origin? Capsule centered at y=0, vertical radius 0.65*0.55=0.36, bottom -0.36. If group y = water + 0.25, bottom at water -0.11, good. Deck at y=0.25 relative -> water+0.5. Good. Constant offset 0.22. Need pitch/roll. Use sample distances. Also maybe slight yaw drift? Keep fixed. Could add gentle yaw oscillation? But then sampling uses yaw. Requirement may drift slowly. We can add x = 12 + sin(t*0.03)*1.5, z=14+cos(t*0.025)*1.0, within 25. But "floating at about (12,0,14)" okay. However camera view fixed. Drift slow. Need heightAt at current x,z. Use boat.position.x/z updated. But pitch sampling uses current. Good. Keep within 25: radius sqrt(12^2+14^2)=18.4 plus 1.5 <25. Good. Use x=12+Math.sin(t*0.035)*1.2; z=14+Math.cos(t*0.028)*0.8. Fine.

Ocean heightAt JS:
const WAVES = [
 {dirX:..., dirZ:..., wavelength:..., amplitude:..., speed:...}, ...
] as const? Need normalize directions in JS and shader constants. To ensure match, define arrays and generate GLSL string? Could hardcode same. Better generate shader wave function string from JS constants to avoid mismatch. Use template literal with constants. Need GLSL compile. Use `const WAVE_GLSL = ...` built from WAVES. But shader code needs constants. Could define:
const waves = [
 { dx: 0.94, dz: 0.34, wavelength: 18, amplitude: 0.42, speed: 1.3 },
...
];
Normalize in JS? Shader uses normalized. We can pre-normalize and store. For each wave, k=2π/wavelength, omega=speed*k? Wait speed units? If speed is phase speed units/s, omega = speed*k. Then phase = dot(dir,p)*k - omega*t. Height = amp*sin(phase). JS same. Need time. Shader uTime. Good.
Generate GLSL:
const waveGLSL = waves.map(w => `h += ${w.amplitude.toFixed(4)} * sin(dot(p, vec2(${w.dx.toFixed(5)}, ${w.dz.toFixed(5)})) * ${k.toFixed(6)} - t * ${omega.toFixed(6)});`).join('\n');
Gradient similarly with cos and amp*k*dir.
But GLSL float literals need decimal. toFixed. Good.
Need JS heightAt uses same normalized dirs and k/omega. Precompute.

Potential issue shader uses `p` vec2 and `t`. Fine.

Ocean geometry 1000x1000 256 segments = 65k vertices, 131k triangles. Fine. Requirement at least 400. Use 900 maybe. Camera far 1500. Sky radius 1200. Fog far 380. Ocean extends 1000. Good. Use PlaneGeometry(1000,1000,256,256). 256 segments exactly. Good.

Need water surface at y=0. Vertex displacement. Island mesh intersects. Ocean opaque; underwater island hidden. Fine.

Need shadows on water? ShaderMaterial doesn't receive shadows unless custom. Not required. Boat/island cast. Directional shadow map covers. Ocean no shadow. Fine.

Need sun direction match sky. Define sunDirection = new THREE.Vector3(-0.45, 0.55, -0.7)? Need visible sun in sky from camera. Camera at (35,12,35) looking origin, view direction roughly (-0.7,-0.2,-0.7). Sun should be in front maybe direction from origin to sun. If sunDir = normalize(-0.5,0.45,-0.75), sun is behind island? Camera looking toward origin from +x+z, direction to origin (-,-). Sun at negative x,z, y positive, so in view beyond island. Good. DirectionalLight position = sunDir * 120. Light shines from sun to origin. Sky sun visible at direction sunDir. Need sun disk. Use sunDir normalized (-0.45,0.52,-0.72). y 0.52 elevation ~31°. Good. Shadows.

Sky shader:
vertex:
varying vec3 vWorldPosition;
void main(){ vec4 worldPosition = modelMatrix * vec4(position,1.0); vWorldPosition = worldPosition.xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }
But sky sphere at origin radius 1200; camera inside. Use BackSide. Fragment:
vec3 dir = normalize(vWorldPosition - cameraPosition);
float h = clamp(dir.y,0.0,1.0);
vec3 sky = mix(horizonColor, topColor, pow(h,0.55));
float sunDot = max(dot(dir, sunDirection),0.0);
sky += sunColor * pow(sunDot, 800.0) * 8.0; // disk
sky += sunColor * pow(sunDot, 20.0) * 0.25; // glow
// horizon haze
sky = mix(sky, horizonColor, smoothstep(0.0,-0.1,dir.y)?) Actually below horizon maybe.
gl_FragColor = vec4(sky,1.0);
#include tonemapping/colorspace.
Need sun disk visible. Use smoothstep(0.9995,0.9999,sunDot) maybe. But tone mapping. Use pow 1200. Sun angular radius small. `float disk = smoothstep(0.9993, 0.9998, sunDot);` Add sunColor*4.0. Glow pow 64 *0.4. Good.
Could add clouds: use fbm? Might be nice. But sky shader with procedural clouds can be expensive. Add simple 2D noise using dir.xz/(dir.y+0.2) maybe. But no need. Maybe add subtle cloud bands using sin. But realistic? Hmm.

Island material with vertex colors and shadows. Need maybe normal map? no external. Could add detail via vertex colors noise. Good.

Need renderer physically correct? In r155 `useLegacyLights` removed? Don't set. Light intensities. Hemisphere 1.2? Directional 3.0. Tone mapping exposure 1.0. Need not too dark.

Need color management. `renderer.outputColorSpace = THREE.SRGBColorSpace;` available. `renderer.toneMapping = THREE.ACESFilmicToneMapping;` `renderer.toneMappingExposure = 1.05;`.

Need shadow map:
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-55; right=55; top=55; bottom=-55; near=1; far=300;
sun.shadow.bias=-0.0005; normalBias=0.03;
sun.shadow.camera.updateProjectionMatrix();
Need sun.target at (0,0,0), add target to scene. DirectionalLight position sunDir*120. Shadow camera covers island and boat. Boat at 18 radius, island 23. 55 enough. Good.

Need maybe contact shadows? no.

Need island receives shadows. MeshStandardMaterial. Terrain castShadow true? It can cast on itself. receive true. Good.

Need leaves InstancedMesh castShadow true, receiveShadow true. But shadow map with instanced leaves? yes.

Need create leaf geometry with normals. Use BufferGeometry and setIndex. Need computeVertexNormals. Need maybe vertex colors? Could set color attribute gradient from base to tip. InstancedMesh material vertexColors true. But all leaves same. Add color attribute. Use THREE.Color. Need color values linear. Use new THREE.Color(0x2f7d32) etc. Could vary. But material color multiplies. If vertexColors true, set material color white. Use color attribute. Good. But leaves need look green. Use base dark, tip lighter. `const c = new THREE.Color().lerpColors(baseColor, tipColor, t);` Colors in linear. Set. Material MeshStandardMaterial({vertexColors:true, side:DoubleSide, roughness:0.75, metalness:0.0}). Need maybe alphaTest? no.

Leaf geometry shape: Let's design with segments=8, length=2.6, maxWidth=0.55. For each i 0..segments:
t=i/segments; x=t*length; width = Math.sin(Math.PI * Math.pow(t,0.8)) * maxWidth * (1 - 0.15*t); maybe at t=0 width 0, at t=1 sin(pi)=0. y = -0.55*t*t + 0.08*Math.sin(t*Math.PI) maybe; center ridge y+0.04*(1-t). z ±width/2. Add center vertex at z=0, y+0.05. For each segment, vertices left, center, right. Indices for quads between segments: left_i, center_i, left_next etc. Need triangles. Simpler create 3 vertices per segment and indices:
for i<segments:
a=i*3 (left), b=a+1(center), c=a+2(right)
d=(i+1)*3, e=d+1, f=d+2
indices: a,b,d; b,e,d; b,c,e; c,f,e? Need orientation. DoubleSide so okay.
At t=0 width 0 all vertices same; degenerate but okay. Could start width small. Use width = Math.sin(Math.PI*t)*maxWidth*(1-0.2*t)+0.02. At t=0 0.02. Fine.
Need normals compute.

Trunk geometry: TubeGeometry(curve, 10, 0.14, 6, false). Material brown. Position? Curve points world coordinates? If add mesh at origin with geometry world coords, okay. But group? Could create trunk mesh with geometry points relative to palm base? Simpler create curve points in world coords and mesh at origin. But then island group? Add to scene. Need palm data top world. Fine. However shadows. Could add to island group? If island group at origin, okay. But island mesh at origin. Add trunks to scene or island group. Expose island group. If island group contains terrain and palms? Requirement island mesh/group. Could make islandGroup = new THREE.Group(); add terrain, rocks, trunks. Leaves InstancedMesh maybe add to scene or islandGroup? Expose leaves. If leaves added to islandGroup, world matrices? InstancedMesh matrices are local to group; group at origin so fine. But update instance matrices with world positions. Group at origin. Fine. But if island group has no transform. Good. Add leaves to scene maybe simpler. But island group receives shadows? Group no. Terrain receives. Fine.

Need palm positions and top. For trunk curve, base y = islandHeight(x,z) - 0.1 maybe. Top = base + height. Need crown. Leaves at top. Use deterministic pseudo random. Need at least 5. Use 6. Need leaves count 6*7=42. Good.

Need create leaf data array:
interface LeafInstance { palmIndex:number; angle:number; phase:number; scale:number; tilt:number; }
For each palm, 7 leaves angles = i/7*2π + palm.angleOffset. Maybe two rings? 7 enough. Total 42. Need all leaves one InstancedMesh. Use count leavesData.length. Set dynamic usage. Add to scene. Expose.

Need animate leaves:
const t = waveTime; // same as ocean time. Use elapsed.
for each leaf:
 const sway = Math.sin(t*1.4 + leaf.phase) * 0.10 + Math.sin(t*2.3 + leaf.phase*1.7)*0.035;
 dummy.position.copy(palm.top);
 dummy.rotation.set(0, leaf.angle + sway*0.6, leaf.tilt + sway, 'YXZ')? Object3D.rotation.set(x,y,z,order?) Euler.set has order optional. Use dummy.rotation.order='YXZ'; dummy.rotation.set(0, angle + sway*0.5, tilt + sway); But rotation around Y then X? With order YXZ, yaw then pitch then roll? Fine.
 dummy.scale.setScalar(leaf.scale);
 dummy.updateMatrix();
 leaves.setMatrixAt(i,dummy.matrix);
Need maybe leaf base at crown, geometry extends +X. Good.

Potential issue all leaves share same geometry and material, but each instance matrix. Fine.

Need animate ocean time. Use clock.getElapsedTime? Requirement time() returns wave time shader uses right now. Use `let waveTime = 0;` In animate, delta = clock.getDelta(); waveTime += delta; ocean uniform uTime.value = waveTime; __ocean.time = () => waveTime. But time() must return current. If called between frames, returns last. Good. Could use elapsed = clock.elapsedTime; but delta. Use waveTime. Need first frame ready after render. Use renderer.setAnimationLoop((time)=>...). In callback, delta from clock. Need first frame. `let firstFrame = true;` after render if firstFrame { (window as any).__ready = true; firstFrame=false; }.

Need expose __ocean before animate? Set after creation:
(window as any).__ocean = { heightAt: (x,z,t)=>oceanHeightAt(x,z,t), time: ()=>waveTime };
Need heightAt uses t parameter. Good.

Need ensure ocean shader uses same wave time. `uTime` updated. time() returns waveTime. Good.

Need camera exactly (35,12,35), lookAt(0,2,0). Use `camera.position.set(35,12,35); camera.lookAt(0,2,0);` No controls. FOV maybe 50, near 0.1, far 2000. Aspect.

Need renderer canvas appended. CSS? Page no other HTML. Set canvas style display block; maybe body margin 0? Could set document.body.style.margin='0'; overflow hidden. But no HTML. Fine. Renderer canvas appended. Need handle resize.

Need shadows and tone mapping. Need maybe renderer.shadowMap.type = THREE.PCFSoftShadowMap. Good.

Need scene background? Sky dome. Set scene.background = new THREE.Color? Sky covers. Could set scene.background = new THREE.Color(0x87b7d9) as fallback. Fine.

Need fog. scene.fog = new THREE.Fog(0xb9d7e8, 90, 380); But sky not fog. Ocean manual. Island standard fog. Boat standard fog. Good. Need far ocean blends. At distance 380, fog. Camera to horizon ~? Ocean 1000. Good. Use FogExp2? Requirement scene.fog. Use Fog. `scene.fog = new THREE.Fog(0xb7d6e8, 100, 420);` At camera distance to far ocean >420 fully fog. Horizon color match sky horizon. Good.

Need sky horizon color maybe 0xb7d6e8. Top 0x2f6fb0. Sun color 0xfff2cc. Deep water 0x063b52, shallow 0x1b8a9a. Need tone mapping.

Need water shader with fog. Need use cameraPosition built-in. In ShaderMaterial, `cameraPosition` is built-in uniform? Yes. Need declare? Three injects `uniform vec3 cameraPosition;`? For ShaderMaterial, built-in uniforms are prepended? Actually WebGLProgram prepends built-in uniforms including cameraPosition? I think yes for ShaderMaterial? Let's recall: ShaderMaterial gets built-in uniforms and attributes prepended by WebGLProgram. `cameraPosition` is included in common? In ShaderMaterial, you can use `cameraPosition` without declaration? Three's WebGLProgram prefix includes `uniform vec3 cameraPosition;` for all? I think yes. But to be safe, declare `uniform vec3 cameraPosition;`? If already declared, duplicate error. In ShaderMaterial examples, they use `cameraPosition` without declaration. So don't declare. Similarly modelMatrix, viewMatrix, projectionMatrix, position. Good.

Need include tonemapping/colorspace. For ShaderMaterial, `#include <tonemapping_fragment>` uses `gl_FragColor`. In newer three, `colorspace_fragment` uses `gl_FragColor = linearToOutputTexel( gl_FragColor );`. Fine.

Potential issue with WebGL2 and GLSL3? ShaderMaterial defaults GLSL1. Use `varying`, `gl_FragColor`. Fine.

Need ocean vertex normal. Since geometry rotated, `position` is x,y,z with y=0. Use `vec2 p = position.xz;`. Good. But if we use PlaneGeometry and rotateX, position y is 0. Great. Need compute world position. `modelMatrix` identity. vNormal = normalize(vec3(-grad.x, 1.0, -grad.y)); This is world normal. If modelMatrix not identity, use mat3(modelMatrix) but no. Fine. Could use `normalMatrix`? no.

Need water fragment:
- base color mix deep/shallow based on height and maybe distance? Use `float shallowMix = smoothstep(-0.9, 0.9, vWaveHeight) * 0.65 + 0.15;` But deep/shallow color. 
- Add subsurface? `float sss = pow(max(dot(V, -sunDir),0.0), 4.0) * ...`? Not necessary.
- Fresnel: `float fresnel = 0.02 + 0.98 * pow(1.0 - max(dot(N,V),0.0), 5.0);`
- Reflection sky: `vec3 R = reflect(-V, N); float skyMix = clamp(R.y*0.5+0.5,0.0,1.0); vec3 reflectedSky = mix(uHorizonColor, uSkyColor, smoothstep(0.0,0.6,R.y));` Need uniforms. Use uSkyColor and uHorizonColor.
- Specular: `vec3 H = normalize(uSunDirection + V); float spec = pow(max(dot(N,H),0.0), 220.0) * 3.0;` plus broader `pow(...,30)*0.15`. Use sun color.
- Foam: `float foam = smoothstep(0.78, 1.02, vWaveHeight) * (0.55 + 0.45*sin(vWorldPos.x*3.1 + vWorldPos.z*2.7 + uTime*2.0));` But vWaveHeight max maybe 1.06. Good. Add `foam *= smoothstep(0.2,0.8, ... )`. Could use noise. Simple.
- Maybe shore foam not needed.
- Distance fade? fog.
- `color = mix(color, uFogColor, fogFactor);`
Need ensure color not too dark. Add ambient? `color += uDeepColor * 0.1`? no.

Need sun specular on water. Good.

Need maybe water transparency? Opaque. Fine.

Need island terrain geometry. Use PlaneGeometry(48,48,128,128). That's 16k vertices. rotateX(-PI/2). For each vertex, x,z, y=islandHeight. Set position y. Compute colors. Need `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));` Need `geometry.computeVertexNormals();`. Material vertexColors. Mesh receiveShadow castShadow. Add to islandGroup. Need maybe terrain extends 48, ocean 1000. Good.

Need color function:
const sand = new THREE.Color(0xd8c08a); grass = new THREE.Color(0x4f7a2a); darkGrass = new THREE.Color(0x2f5d22); rock = new THREE.Color(0x6f6a5e); wetSand = new THREE.Color(0x9c8a63);
For each vertex:
h = y; slope? Could compute approximate normal? We can compute after? Simpler use h and noise. 
if h < 0.15: wetSand
else if h < 1.1: sand lerp wet
else if h < 2.2: mix sand/grass smoothstep
else if h < 6.5: grass with variation
else: mix grass/rock smoothstep(6.5,9.5)
Add noise variation. Need vertex colors in linear. Use color.lerp. Use temp color. 
Potential issue color attribute values >1? no.
Need maybe add rock outcrops at high. Good.

Need add some rocks: create 10 DodecahedronGeometry(0.6,0) meshes with gray material, positions around island at radius 8-18, y=islandHeight+0.2, scale random. Cast/receive. Add to islandGroup. But could clutter. Nice. Need deterministic random. Use seeded function. Could use simple LCG. But not necessary. We can add 8. Need not external. Use `new THREE.DodecahedronGeometry(1,0)`. Material MeshStandardMaterial({color:0x6b6a62, roughness:0.9, flatShading:true}). Each mesh scale. Add. Good.

Need maybe beach? Terrain colors.

Need boat hull. Need create group. Use materials:
woodMat = new THREE.MeshStandardMaterial({color:0x6b3f22, roughness:0.65, metalness:0.05});
deckMat = new THREE.MeshStandardMaterial({color:0xb98a55, roughness:0.8});
cabinMat = new THREE.MeshStandardMaterial({color:0xe8e2d2, roughness:0.7});
mastMat = new THREE.MeshStandardMaterial({color:0x5a3a22, roughness:0.6});
sailMat = new THREE.MeshStandardMaterial({color:0xf7f1df, roughness:0.9, side:THREE.DoubleSide});
Hull: CapsuleGeometry(0.62, 2.7, 8, 16) total length 3.94. rotateX(Math.PI/2). scale.set(1.05,0.55,1.0). Position y=0.0. But after rotateX geometry along Z. Capsule radius 0.62, length 2.7 along Y before rotation. After rotateX, length along Z. Scale y 0.55 -> vertical radius 0.34. x radius 0.65. Good. Hull bottom -0.34. Group y water+0.28 => bottom -0.06. Good.
Deck: BoxGeometry(1.15,0.10,2.6) at y=0.24, z=0.0. But capsule top at y=0.34, deck at 0.24 intersects. Fine. Maybe deck should be at 0.28. 
Cabin: BoxGeometry(0.85,0.55,0.95) at y=0.55, z=-0.55. Add roof? Could add small box roof. But at least 3. 
Mast: CylinderGeometry(0.045,0.06,3.0,8) at y=1.75, z=0.1. 
Sail: custom triangle in XY plane. Need attach to mast. Let's create BufferGeometry with vertices:
(0.05,0.35,0.1), (0.05,2.9,0.1), (1.55,0.55,0.1) maybe. But sail plane local XY at z=0.1. It extends +X from mast. Boat local +X is starboard. Camera sees? Boat yaw -0.65. Sail normal local +Z. World normal after yaw: (sin yaw,0,cos yaw) = (-0.605,0,0.796). Camera from boat to camera (23,21) normalized (0.74,0.67). Dot normal with view? Sail normal points (-0.6,0.8), camera direction from boat (0.74,0.67), dot ~0.09, nearly edge-on! Hmm. Need orient sail so visible. Could rotate sail around Y relative to boat? Or choose boat yaw such that sail plane faces camera. Camera at (35,35), boat at (12,14), vector to camera (23,21) angle atan2(x,z)=atan2(23,21)=0.83 rad. Sail plane normal local +Z after yaw = angle yaw. To face camera, normal should point toward camera angle 0.83. Set boat yaw = 0.83? But boat forward local +Z then points toward camera, not ideal. Sail could be rotated 90° relative to boat, plane normal local +X. If boat yaw -0.65, local +X world angle? Rotation Y of (1,0,0): (cos yaw,0,-sin yaw) = (0.796,0,0.605) angle atan2(0.796,0.605)=0.92, close to camera 0.83. Great. So make sail plane in local YZ plane (normal +X), extending along local Z? But typical sail along boat length. Could make triangular sail with vertices in local YZ plane: (0.1,0.35,-0.2), (0.1,2.9,-0.2), (0.1,0.55,1.5). Normal +X. Then visible from camera. But sail extends forward/back along Z. Good. Use BufferGeometry positions. Need double side. Add at x=0.08. This sail plane normal +X. Boat yaw -0.65 -> normal world (0.796,0,0.605), camera direction (0.74,0.67), dot ~0.99. Great. Sail visible. Good.
Need maybe boom cylinder along Z at y=0.5. Add.
Boat group rotation y = -0.65. Sail plane local YZ. Good.

Need hull maybe capsule. Add a small bowsprit? no.

Need boat shadows. traverse.

Need update boat:
const boat = new THREE.Group(); ...
scene.add(boat);
(window as any).__boat = boat;
Boat initial position set in animate.

Need sampling function:
function sampleWater(x,z,t) { return oceanHeightAt(x,z,t); }
In animate:
const t = waveTime;
const bx = 12 + Math.sin(t*0.035)*1.2;
const bz = 14 + Math.cos(t*0.028)*0.8;
const yaw = -0.65 + Math.sin(t*0.05)*0.03; // slight
const forwardX = Math.sin(yaw), forwardZ = Math.cos(yaw);
const rightX = Math.cos(yaw), rightZ = -Math.sin(yaw);
const halfLen = 1.7, halfBeam = 0.75;
const hC = oceanHeightAt(bx,bz,t);
const hF = oceanHeightAt(bx+forwardX*halfLen, bz+forwardZ*halfLen, t);
const hB = oceanHeightAt(bx-forwardX*halfLen, bz-forwardZ*halfLen, t);
const hR = oceanHeightAt(bx+rightX*halfBeam, bz+rightZ*halfBeam, t);
const hL = oceanHeightAt(bx-rightX*halfBeam, bz-rightZ*halfBeam, t);
const pitch = -Math.atan2(hF-hB, halfLen*2); // maybe clamp
const roll = Math.atan2(hR-hL, halfBeam*2);
boat.position.set(bx, hC + 0.28, bz);
boat.rotation.order='YXZ'; boat.rotation.set(pitch, yaw, roll);
Need boat rotation order set once. If set each frame okay. But `boat.rotation.set(pitch, yaw, roll, 'YXZ')`? Euler.set signature (x,y,z,order?) yes. Use `boat.rotation.set(pitch, yaw, roll, 'YXZ');` But TypeScript Euler.set order param type EulerOrder. String literal okay. Or set order once. Use `boat.rotation.order = 'YXZ';` then set. Good.
Need pitch/roll maybe add damping? Requirement follow slope. Direct okay. Could smooth with lerp? But "follow". Direct.

Need ocean time. Use clock. `const clock = new THREE.Clock(); let waveTime = 0;` In animate:
const delta = Math.min(clock.getDelta(), 0.05); waveTime += delta; // if tab. 
oceanUniforms.uTime.value = waveTime;
...
renderer.render(scene,camera);
if first...
Need setAnimationLoop callback receives time but we use clock. Fine.
Potential issue first frame delta large? clock starts on first getDelta. waveTime small. Fine.

Need ready after first frame rendered. In animate after render. Good.

Need resize:
function onResize(){ const w=window.innerWidth; const h=window.innerHeight; camera.aspect=w/h; camera.updateProjectionMatrix(); renderer.setSize(w,h); renderer.setPixelRatio(Math.min(window.devicePixelRatio,2)); }
window.addEventListener('resize', onResize);
Need initial renderer size. `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));` maybe. For mid GPU. 2 okay. Use 1.75. `renderer.setSize(window.innerWidth, window.innerHeight);`.

Need append canvas. `document.body.appendChild(renderer.domElement);` Set style. `renderer.domElement.style.display='block';` body margin 0. Good.

Need maybe handle context lost? no.

Need compile strict. Need types. Use `const waves = [...] as const;` But accessing properties. Need normalize. Could define interface Wave { dx:number; dz:number; wavelength:number; amplitude:number; speed:number; k:number; omega:number; }. Use array of objects with normalized. Simpler:
interface WaveDef { dx:number; dz:number; wavelength:number; amplitude:number; speed:number; }
const rawWaves: WaveDef[] = [...];
const waves = rawWaves.map(w => { const len=Math.hypot(w.dx,w.dz); const dx=w.dx/len; ... const k=Math.PI*2/w.wavelength; const omega=w.speed*k; return {...w, dx,dz,k,omega}; });
Need TypeScript infer. Define `interface Wave { dx:number; dz:number; wavelength:number; amplitude:number; speed:number; k:number; omega:number; }`.
`const waves: Wave[] = rawWaves.map(...)`.
Need shader string uses waves. Use `waves.map(w => ...).join('\n')`. Template literal. Need toFixed. Good.

Ocean heightAt:
function oceanHeightAt(x:number,z:number,t:number):number {
 let h=0;
 for (const w of waves) {
   const phase = (x*w.dx + z*w.dz)*w.k - t*w.omega;
   h += w.amplitude * Math.sin(phase);
 }
 return h;
}
Matches shader. Shader uses p = position.xz; dot(p, vec2(dx,dz))*k - t*omega. Good.

Need wave gradient JS? Not needed except maybe boat? no.

Need shader wave functions generated:
const waveHeightGLSL = waves.map(w => `  h += ${w.amplitude.toFixed(6)} * sin(dot(p, vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)})) * ${w.k.toFixed(6)} - t * ${w.omega.toFixed(6)});`).join('\n');
const waveGradientGLSL = waves.map(w => `  float ph = dot(p, vec2(...)) * k - t * omega; float c = cos(ph); grad += vec2(dir.x, dir.y) * (amp * k * c);`).join('\n');
Need avoid variable name conflict. In GLSL function:
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  ${waveHeightGLSL}
  return h;
}
vec2 waveGradient(vec2 p, float t) {
  vec2 grad = vec2(0.0);
  ${waveGradientGLSL}
  return grad;
}
In gradient string use unique `float ph = ...; float c = cos(ph); grad += vec2(...) * (...);`. Multiple declarations in same scope? Each line `float ph` redeclared in same function scope -> compile error! Need wrap each in braces or use unique names. Use `{ float ph = ...; ... }` block. Or generate `grad += ... * cos(...)` directly no variable. Simpler:
`grad += vec2(${dx}, ${dz}) * (${amp} * ${k} * cos(dot(p, vec2(...)) * ${k} - t * ${omega}));`
No variable. Good.
Height string no variable. Good.

Need GLSL constants with `.toFixed(6)` yields e.g. 0.942809. Fine.

Ocean vertex shader:
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;
${waveFunctions}
void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float h = waveHeight(p, uTime);
  pos.y += h;
  vec2 grad = waveGradient(p, uTime);
  vec4 world = modelMatrix * vec4(pos, 1.0);
  vWorldPos = world.xyz;
  vNormal = normalize(mat3(modelMatrix) * vec3(-grad.x, 1.0, -grad.y));
  vWaveHeight = h;
  gl_Position = projectionMatrix * viewMatrix * world;
}
Need `viewMatrix` built-in. Good. `modelMatrix` built-in. `projectionMatrix`. Good.

Ocean fragment:
uniform float uTime;
uniform vec3 uSunDirection;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uHorizonColor;
uniform vec3 uSunColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying...
${maybe noise?}
void main() {
 vec3 N=normalize(vNormal);
 vec3 V=normalize(cameraPosition - vWorldPos);
 float ndv = max(dot(N,V),0.0);
 float fresnel = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);
 float heightMix = smoothstep(-0.9, 0.9, vWaveHeight);
 vec3 base = mix(uDeepColor, uShallowColor, heightMix * 0.65 + 0.1);
 vec3 R = reflect(-V, N);
 float skyFactor = smoothstep(-0.05, 0.65, R.y);
 vec3 reflected = mix(uHorizonColor, uSkyColor, skyFactor);
 vec3 color = mix(base, reflected, fresnel * 0.85);
 vec3 H = normalize(uSunDirection + V);
 float spec = pow(max(dot(N,H),0.0), 180.0) * 2.8;
 spec += pow(max(dot(N,H),0.0), 24.0) * 0.12;
 color += uSunColor * spec;
 // crest foam
 float foamPattern = 0.55 + 0.45 * sin(vWorldPos.x * 2.7 + vWorldPos.z * 3.3 + uTime * 1.8);
 float foam = smoothstep(0.72, 1.02, vWaveHeight) * foamPattern;
 foam *= smoothstep(0.0, 0.35, vWaveHeight);
 color = mix(color, vec3(0.92,0.96,0.95), clamp(foam,0.0,0.65));
 // subtle sparkle? no
 float dist = length(cameraPosition - vWorldPos);
 float fogFactor = smoothstep(uFogNear, uFogFar, dist);
 color = mix(color, uFogColor, fogFactor);
 gl_FragColor = vec4(color,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
Need foam color in linear? vec3(0.92...) considered linear, will be bright. Fine.

Potential issue `cameraPosition` in fragment built-in. Good.

Need sky shader uniforms. Use `uSunDirection`, `uTopColor`, `uHorizonColor`, `uSunColor`.
Vertex varying vWorldPosition.
Fragment:
vec3 dir = normalize(vWorldPosition - cameraPosition);
float h = clamp(dir.y, 0.0, 1.0);
vec3 sky = mix(uHorizonColor, uTopColor, pow(h, 0.55));
float sunDot = max(dot(dir, uSunDirection), 0.0);
float disk = smoothstep(0.9992, 0.9998, sunDot);
float glow = pow(sunDot, 64.0) * 0.35 + pow(sunDot, 8.0) * 0.08;
sky += uSunColor * (disk * 5.0 + glow);
// horizon haze below
float below = smoothstep(0.0, -0.15, dir.y); // smoothstep edge0>edge1 undefined? GLSL smoothstep requires edge0<edge1? Results undefined if edge0>=edge1. Use `smoothstep(-0.15, 0.0, dir.y)`? For below horizon, dir.y negative. `float below = 1.0 - smoothstep(-0.12, 0.02, dir.y);` mix to horizon. But sky sphere below horizon maybe hidden by ocean. Fine.
gl_FragColor = vec4(sky,1.0);
#include...
Need sun disk visible. Tone mapping may compress. Use 8.0. Good.

Could add clouds: maybe not. But "realistic good-looking" maybe sky gradient enough. Add some procedural clouds using fbm? Let's consider. A simple cloud layer in sky shader can improve. Need no external. Could implement hash/noise in GLSL and fbm. But full-screen sky fragment cost moderate. Use 3 octaves. Clouds based on direction projected. Need avoid weird. Could add:
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){...}
float fbm(vec2 p){...}
In fragment:
if (dir.y > 0.02) {
 vec2 uv = dir.xz / (dir.y + 0.15) * 0.8;
 float cloud = fbm(uv * 1.5 + vec2(uTime*0.005,0.0));
 cloud = smoothstep(0.55,0.8,cloud) * smoothstep(0.02,0.2,dir.y);
 sky = mix(sky, vec3(0.95,0.96,0.98), cloud*0.55);
}
Need uTime uniform for sky? Could use waveTime. But sky shader time. Add uniform uTime. Update. But no need. Could animate slowly. Nice. But adds complexity. Need ensure no compile errors. Could include. But maybe skip to reduce risk. The scene already good.

Need island terrain maybe add a few palm trees. Need leaves sway. Good.

Need maybe water reflections of island? Not required. Fresnel sky only. Could add fake island reflection? no.

Need shadows on island from palms. Directional shadow map. Leaves cast. Good.

Need sun shadow camera. Need update target. Add sun.target to scene. Position. Good.

Need tone mapping. Good.

Need output color space. Good.

Need no external assets. Good.

Need test compile. Let's write carefully.

Potential TypeScript issues:
- `renderer.outputColorSpace = THREE.SRGBColorSpace;` In @types/three current. Good.
- `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.
- `new THREE.CapsuleGeometry` exists. Good.
- `new THREE.TubeGeometry(curve, 10, 0.14, 6, false)` good.
- `new THREE.InstancedMesh(geometry, material, count)` good.
- `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` good.
- `dummy.rotation.set(0, angle, tilt, 'YXZ')` TypeScript Euler.set signature? In three types: set(x: number, y: number, z: number, order?: EulerOrder): this. EulerOrder type includes 'YXZ'. Good. But if using dummy.rotation.order = 'YXZ' then set(x,y,z). Simpler.
- `boat.rotation.set(pitch, yaw, roll, 'YXZ');` good.
- `scene.fog = new THREE.Fog(...)` good.
- `new THREE.Color().lerpColors(a,b,t)` exists.
- `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` colors number[].
- `const color = new THREE.Color();` reuse.
- `const c = new THREE.Color();` etc.

Need maybe use `THREE.MathUtils.smoothstep`? There is MathUtils.smoothstep(x,min,max). Use custom smoothstep to avoid. Define function smoothstep(edge0,edge1,x). TypeScript. Use for island. Good.

Need random deterministic:
function mulberry32(seed:number):()=>number { return function(){ let t = seed += 0x6D2B79F5; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
Could use for rocks/palms. But fixed positions enough. For rocks use seeded. Need no errors.

Need island height noise. Implement:
function hash2(x:number,z:number):number {
 const s = Math.sin(x*127.1 + z*311.7) * 43758.5453123;
 return s - Math.floor(s);
}
function valueNoise(x:number,z:number):number {
 const xi=Math.floor(x), zi=Math.floor(z);
 const xf=x-xi, zf=z-zi;
 const u=xf*xf*(3-2*xf), v=zf*zf*(3-2*zf);
 const a=hash2(xi,zi), b=hash2(xi+1,zi), c=hash2(xi,zi+1), d=hash2(xi+1,zi+1);
 return a*(1-u)*(1-v)+b*u*(1-v)+c*(1-u)*v+d*u*v;
}
function fbm(x,z):number { let value=0, amp=0.5, freq=1; for i<4 { value += amp*valueNoise(x*freq,z*freq); freq*=2.03; amp*=0.5;} return value; } // range 0..~0.9375
Need islandHeight uses fbm. Good.

Island height:
function islandHeight(x:number,z:number):number {
 const r = Math.hypot(x,z);
 const t = clamp(1 - r/23, 0, 1);
 let h = 11.2 * Math.pow(t, 1.55);
 const n = fbm(x*0.16 + 11.3, z*0.16 - 7.1);
 h += (n - 0.47) * 2.4 * Math.min(1, t*2.8);
 h += (fbm(x*0.55 - 3.2, z*0.55 + 8.4) - 0.5) * 0.35 * t;
 h -= 2.4 * smoothstep(20.0, 27.5, r);
 return h;
}
At center n maybe 0.47, h 11.2. Good. At r=10 t=.565 pow1.55=.414*11.2=4.64 + noise up to ±1.2. Good. At r=15 t=.348 pow=.194*11.2=2.17 + noise. Palms at r 10 height maybe 4. Good.
Need shoreline at r~21. Mesh 48 extends to 24. At r=24 t=0 h=-2.4*smoothstep(20,27.5,24)= -2.4*0.5? smoothstep t=(24-20)/7.5=.533, smooth=.55 => -1.32. Underwater. Good.
Island across diameter ~46. Requirement 30-50. Good.

Need terrain vertex colors. For h below 0 maybe underwater sand. Color. Use `const wetSand = new THREE.Color(0x9b8a62);` etc. Need color values. For each vertex:
const h = islandHeight(x,z);
let col: THREE.Color;
if (h < 0.25) col = wetSand.clone().lerp(sand, smoothstep(-1.5,0.25,h)*0.5?) Hmm. Simpler:
const c = new THREE.Color();
if (h < 0.35) c.copy(wetSand).lerp(sand, smoothstep(-1.0,0.35,h));
else if (h < 1.6) c.copy(sand).lerp(grass, smoothstep(0.35,1.6,h));
else if (h < 6.8) c.copy(grass).lerp(darkGrass, smoothstep(1.6,6.8,h)*0.6); // maybe
else c.copy(darkGrass).lerp(rock, smoothstep(6.8,10.5,h));
Add variation: const v = (fbm(x*0.9+4,z*0.9-2)-0.5)*0.12; c.offsetHSL(0, 0, v); But offsetHSL on linear? okay. Could multiplyScalar(0.9+...). Use `c.multiplyScalar(0.9 + 0.2 * fbm(...))`. Good.
Need `colors.push(c.r,c.g,c.b);`.
Potential issue color attribute expects linear; Color objects from hex are linear. Good.

Need geometry positions. PlaneGeometry(48,48,128,128) has 129*129=16641 vertices. rotateX. Then loop positions. `const pos = geometry.attributes.position as THREE.BufferAttribute;` TypeScript. `pos.getX(i)`, etc. SetY. Need `pos.needsUpdate = true;` after. Compute normals. Good.
Need maybe geometry has index. Fine.

Need rocks positions. Use seeded random. For i<10:
const angle = rand()*Math.PI*2; const radius = 7 + rand()*13; x=cos*radius; z=sin*radius; y=islandHeight(x,z); if y<0.5 continue? Could still. Add. scale 0.4+rand*0.9. Mesh position y+scale*0.3. rotation random. cast/receive. Add to islandGroup. Good.
Need material shared. Good.

Need palms. Define interface Palm { x:number; z:number; baseY:number; top:THREE.Vector3; height:number; leanX:number; leanZ:number; angleOffset:number; phase:number; }
Positions array. For each:
const baseY = islandHeight(x,z) - 0.05;
const height = 4.2 + rand()*1.6;
const leanX = (rand()-0.5)*1.2;
const leanZ = (rand()-0.5)*1.2;
const base = new THREE.Vector3(x, baseY, z);
const mid = new THREE.Vector3(x + leanX*0.35, baseY + height*0.55, z + leanZ*0.35);
const top = new THREE.Vector3(x + leanX, baseY + height, z + leanZ);
const curve = new THREE.CatmullRomCurve3([base, mid, top]);
const trunkGeo = new THREE.TubeGeometry(curve, 10, 0.14, 6, false);
const trunk = new THREE.Mesh(trunkGeo, trunkMat); trunk.castShadow=true; trunk.receiveShadow=true; islandGroup.add(trunk);
Need maybe trunk base radius bigger? Tube constant. Could use Cylinder? Fine.
Palm data push.
Need leaves data after palms. For each palm, 7 leaves:
for (let i=0; i<7; i++) {
 const angle = (i/7)*Math.PI*2 + palm.angleOffset;
 leavesData.push({ palmIndex: pIndex, angle, phase: palm.phase + i*0.7, scale: 0.85 + rand()*0.3, tilt: -0.12 + (rand()-0.5)*0.15 });
}
Need total 42. Good.
Need leaves InstancedMesh count. Add to scene? If add to islandGroup, matrices are local to group (origin). Good. But islandGroup contains terrain and trunks. Add leaves to scene maybe easier. Expose. Requirement all leaves one InstancedMesh. Add to scene. Fine. Shadows. 
Need set initial matrices before first render? In animate before render. But if first frame? animate updates. Good. Could initialize in create. Not necessary but maybe first render after update. Good.
Need `leaves.instanceMatrix.needsUpdate = true;` every frame. Good.
Need maybe `leaves.frustumCulled = false;` because instance matrices update and bounding sphere maybe not computed. InstancedMesh bounding sphere computed from geometry? It may cull incorrectly. Set false. Good.

Need boat. Need sail geometry. Create BufferGeometry:
const sailGeo = new THREE.BufferGeometry();
const sailVertices = new Float32Array([
  0.08, 0.45, -0.25,
  0.08, 2.95, -0.25,
  0.08, 0.55, 1.55,
]);
sailGeo.setAttribute('position', new THREE.BufferAttribute(sailVertices,3));
sailGeo.computeVertexNormals();
Need triangle winding. DoubleSide. Good. Sail mesh position? vertices already local. Add to boat. Cast shadow. 
Boom: CylinderGeometry(0.035,0.035,1.9,6) rotateX(Math.PI/2) to align Z? Cylinder along Y; rotateX(PI/2) -> along Z. Position (0.08,0.5,0.65). Add. 
Mast at (0,1.75,0.1). 
Cabin at (0,0.55,-0.55). 
Deck at (0,0.26,0). 
Hull. 
Maybe add cabin roof: BoxGeometry(0.95,0.08,1.05) at y=0.85 z=-0.55. Add. More meshes. Good.
Need all castShadow. Use boat.traverse(obj => { if ((obj as THREE.Mesh).isMesh) { obj.castShadow=true; obj.receiveShadow=true; } }); But `obj` Object3D; `(obj as THREE.Mesh).isMesh` property exists. TypeScript okay. Or `if (obj instanceof THREE.Mesh)`. Use instanceof. Good.
Need boat group position. Add scene. Expose.

Need maybe boat scale? Hull length 4. Good.

Need lighting. HemisphereLight(0xbcd9ff, 0x4a5a3a, 1.2). Directional 3.2. Ambient? Hemisphere enough. Maybe add ambient 0.2? Requirement hemisphere or ambient. Use hemisphere. 
Sun color 0xfff1d0. intensity 3.0. With ACES exposure 1.0. Might be bright. Fine.
Need `sun.shadow.camera` covers. `sun.shadow.camera.left = -55;` etc. `sun.shadow.camera.near=1; far=300;` `sun.shadow.bias=-0.0004; sun.shadow.normalBias=0.04;` `sun.shadow.mapSize.set(2048,2048);` `sun.shadow.camera.updateProjectionMatrix();`
Need add sun.target. `scene.add(sun.target);`.
Need sun position `sunDirection.clone().multiplyScalar(120)`. `sunDirection` normalized. Good.
Need sky sun direction same. Use uniform value sunDirection. Good.

Need maybe renderer.toneMappingExposure = 1.1. Good.

Need scene.fog color match horizon. `const horizonColor = new THREE.Color(0xb9d8ea);` Use for sky and fog. But fog color should be linear? `new THREE.Color(hex)` linear. Shader uniform color. Good. For scene.fog, Color. Good.

Need ocean uniforms colors. Use new THREE.Color. ShaderMaterial uniforms values. Good.
Need sky uniforms. Good.

Need update sky uTime? If no clouds, no. If add clouds, need. Let's decide. Could add simple clouds to sky for realism. But risk. We can implement with no time? Static clouds. But sky dome static. Fine. Add procedural clouds static based on direction. It will look good. Need GLSL noise functions. Let's consider compile. Use:
float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise21(vec2 p) { vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f); float a=hash21(i); float b=hash21(i+vec2(1.0,0.0)); float c=hash21(i+vec2(0.0,1.0)); float d=hash21(i+vec2(1.0,1.0)); return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }
float fbm21(vec2 p) { float v=0.0; float a=0.5; for(int i=0;i<4;i++){ v += a*noise21(p); p = p*2.03 + 17.1; a*=0.5;} return v; }
In fragment:
if (dir.y > 0.015) {
  vec2 cuv = dir.xz / (dir.y + 0.18);
  float clouds = fbm21(cuv * 1.4 + vec2(3.2, 1.7));
  clouds = smoothstep(0.52, 0.78, clouds);
  clouds *= smoothstep(0.015, 0.18, dir.y);
  vec3 cloudColor = mix(vec3(0.72,0.78,0.84), vec3(1.0,0.98,0.94), smoothstep(0.4,0.9,clouds));
  sky = mix(sky, cloudColor, clouds * 0.55);
}
Need `for(int i=0;i<4;i++)` GLSL1 okay. Could be expensive but sky only. Fine. Add uTime? not needed. Static. Good. But no external. Nice.

Need sky sphere radius maybe 1200. Camera far 2000. Ocean 1000. Sky sphere at origin radius 1200. Camera inside. Good. But if camera at 35, distance to sphere varies. Fine. `depthWrite:false`, `side:THREE.BackSide`, `fog:false`? ShaderMaterial fog false default. Good. `renderOrder=-1`? Sky should render behind. With depthWrite false and BackSide, if rendered after opaque? It may overwrite? DepthTest true, depthWrite false. If sky rendered first or last, depth test against scene? Sky sphere is far, depth ~1. If rendered after, depth test fails where scene. Good. Set renderOrder=-1 maybe renders first, depthWrite false, then scene draws over. Fine. Use `sky.renderOrder = -1;`.
Need sky mesh frustumCulled false? Sphere huge, camera inside. Bounding sphere contains camera, not culled. Fine.

Need ocean renderOrder? default. Island. Fine.

Need maybe water plane at y=0, island. Good.

Need shadow map. Directional light shadow camera. Need `sun.shadow.camera.updateProjectionMatrix()` after setting. Good.

Need maybe `renderer.setAnimationLoop(animate);` animate signature `(time: number) => void`? setAnimationLoop callback receives time, frame? Type `XRFrameRequestCallback`? In three types, setAnimationLoop(callback: XRFrameRequestCallback | null): void; callback `(time: number, frame?: XRFrame)`. We can define `const animate = () => { ... }` no params. Assign okay? Function with fewer params accepted. Use `renderer.setAnimationLoop(animate);` where animate no args. Good.
Need clock. `const clock = new THREE.Clock();` In animate `const delta = Math.min(clock.getDelta(), 0.05);`. Good.

Need first frame ready. `let firstFrame = true;` after render. Good.

Need expose __scene etc. Do after scene/camera/renderer created. Could set early. Need __ocean after ocean. __boat after boat. __island after island. __leaves after leaves. __sun after sun. Good.

Need ensure all exposed. `(window as any).__scene = scene;` etc. TypeScript no issue.

Need maybe `window` exists. Browser. Good.

Need no other HTML. We set body style. Good.

Potential issue `renderer.outputColorSpace` in older three? Current. Fine.

Need maybe `THREE.ColorManagement.enabled = true;` default. no.

Need maybe use `renderer.useLegacyLights`? no.

Need maybe `sun.shadow.camera` type OrthographicCamera. Good.

Need maybe `sun.shadow.mapSize.set(2048,2048);` Vector2. Good.

Need maybe `islandGroup` receives shadows? Mesh. Good.

Need maybe water doesn't receive shadows. fine.

Need maybe boat at y water + offset and pitch/roll. Good.

Need maybe boat within 25. x 12±1.2, z14±0.8 radius max sqrt(13.2^2+14.8^2)=19.8. Good.

Need maybe island center origin. Terrain centered. Good.

Need maybe island peak 5-15. 11.2. Good.

Need maybe leaves all one InstancedMesh. Yes. At least 30. 42. Sway update. Good.

Need maybe leaves cast shadows? yes. `leaves.castShadow = true; leaves.receiveShadow = true;`. InstancedMesh shadows with custom depth material? Three handles. Good.

Need maybe trunk curved. TubeGeometry along curve. Good.

Need maybe palm crown leaves at top. Good.

Need maybe "crown of leaves" all leaves instanced. Yes.

Need maybe boat meshes cast shadows. traverse. Good.

Need maybe sun shadow camera covers island and boat. left/right 55. Good.

Need maybe camera exactly. `camera.position.set(35,12,35); camera.lookAt(0,2,0);` Good. No controls.

Need maybe renderer size from window. Good.

Need maybe motion delta. waveTime += delta. Leaves use waveTime. Boat uses waveTime. Good.

Need maybe `__ocean.time()` returns waveTime. Shader uses uTime. Good.

Need maybe `heightAt` at undisplaced position. Our shader displaces y only, x/z unchanged (sine not Gerstner). So heightAt(x,z,t) matches. Good.

Need maybe wave crest-to-trough 0.5-2. Sum amplitudes 1.06 => max 2.12. Good. But actual sum may not reach max. Visible. Good.

Need maybe at least 3 directional waves. 4. Good.

Need maybe ocean 400x400 centered. 1000. Good.

Need maybe ocean grid <=256. 256. Good.

Need maybe shadow map <=2048. 2048. Good.

Need maybe sky visible sun. yes.

Need maybe fog blends far ocean. yes.

Need maybe ACES and sRGB. yes.

Need maybe no external assets. yes.

Now let's craft code. Need be careful with template literals inside shader strings. We'll use backticks. Need `${waveHeightGLSL}` etc. Need no nested backticks. Fine.

Let's write full file.

Potential TypeScript strict issues:
- `const pos = geometry.attributes.position as THREE.BufferAttribute;` okay.
- `const colors: number[] = [];`
- `const c = new THREE.Color();` reused.
- `c.copy(sand).lerp(grass, ...)` returns Color. Good.
- `c.multiplyScalar(...)`.
- `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));`
- `const rand = mulberry32(12345);` returns function.
- `const palmPositions: Array<[number, number]>`? Use `const palmPositions: { x: number; z: number }[] = [...]`.
- `const palms: Palm[] = [];`
- `interface Palm { top: THREE.Vector3; phase: number; angleOffset: number; }` Need only top etc. Could include.
- `const leavesData: LeafData[] = [];`
- `interface LeafData { palmIndex: number; angle: number; phase: number; scale: number; tilt: number; }`
- In animate, `const palm = palms[leaf.palmIndex];` strict noUncheckedIndexedAccess? tsconfig maybe not. If noUncheckedIndexedAccess true, palm possibly undefined. The prompt says tsc --strict; strict doesn't include noUncheckedIndexedAccess. So okay. But to be safe, use `const palm = palms[leaf.palmIndex]!;` Non-null assertion. Good.
- `const leaf = leavesData[i]!;` if needed. Use for..of.
- `const w = waves[i]` no.
- `const material = new THREE.MeshStandardMaterial({ vertexColors: true, ...})` okay.
- `const leafGeo = createLeafGeometry();` function returns THREE.BufferGeometry. Good.
- `const leafMesh = new THREE.InstancedMesh(leafGeo, leafMat, leavesData.length);` count >0.
- `leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` okay.
- `const dummy = new THREE.Object3D();` global.
- `dummy.rotation.order = 'YXZ';` okay.
- `dummy.rotation.set(0, leaf.angle + sway * 0.55, leaf.tilt + sway);` okay.
- `dummy.scale.setScalar(leaf.scale);` Object3D.scale.setScalar exists. Good.
- `dummy.updateMatrix();`
- `leafMesh.setMatrixAt(i, dummy.matrix);` Need index. Use `for (let i=0; i<leavesData.length; i++) { const leaf = leavesData[i]!; ... }`.
- `leafMesh.instanceMatrix.needsUpdate = true;`
- `boat.rotation.set(pitch, yaw, roll, 'YXZ');` okay. But if rotation.order already set, extra order okay.
- `const hC = oceanHeightAt(bx,bz,t);` etc.
- `boat.position.set(bx, hC + 0.28, bz);`
- `const sunDirection = new THREE.Vector3(-0.45,0.52,-0.72).normalize();`
- `const sun = new THREE.DirectionalLight(0xfff1d0, 3.0);` 
- `sun.position.copy(sunDirection).multiplyScalar(120);` But `copy` returns Vector3, multiply. Good.
- `sun.target.position.set(0,0,0);` add.
- `sun.shadow.camera.left = -55;` etc. `sun.shadow.camera` is OrthographicCamera? In types DirectionalLightShadow camera: OrthographicCamera. Good.
- `sun.shadow.mapSize.set(2048,2048);` Vector2.
- `sun.shadow.camera.updateProjectionMatrix();`
- `scene.add(sun); scene.add(sun.target);`
- `(window as any).__sun = sun;`
- `const hemi = new THREE.HemisphereLight(0xbcd9ff, 0x4a5a3a, 1.1); scene.add(hemi);`
- Maybe add ambient? no.
- `scene.fog = new THREE.Fog(horizonColor, 100, 420);` But `horizonColor` is Color. Fog constructor color: ColorRepresentation. Color okay.
- `scene.background = new THREE.Color(0x87b7d9);` optional. Sky covers. Good.

Need create sky before sun? sunDirection defined before. Use.

Need renderer append. Do at top after renderer. Need scene/camera. Good.

Potential issue `renderer.setAnimationLoop(animate);` animate defined later. Function declaration hoisted? If `function animate() {}` yes. Use function declaration. Good.
Need `const clock = new THREE.Clock();` before animate. Good.
Need `let waveTime = 0; let firstFrame = true;` before animate. Good.
Need ocean uniform update. `oceanUniforms.uTime.value = waveTime;` `oceanUniforms` type? `const oceanUniforms = { uTime: { value: 0 }, ... }`. ShaderMaterial uniforms accepts. Good.
Need sky time? no.

Need maybe update sun? static. no.

Need resize listener. Good.

Need `document.body.style.margin = '0';` etc. Could set. `document.body.style.overflow = 'hidden';`. Good.
Need renderer canvas style width/height? setSize sets. `renderer.domElement.style.display = 'block';`.

Need maybe use `window.innerWidth` etc. Good.

Let's consider visual quality. Ocean shader with normal and spec. Island vertex colors. Palms. Boat. Sky. Good.

Potential issue island terrain material with vertexColors and shadows. Need `flatShading: false`. Good. Roughness 0.95. Maybe add `metalness:0`. Good.

Potential issue terrain normals at shoreline. Fine.

Potential issue ocean plane 1000 with 256 segments = 3.9 units per quad. Waves wavelength 7, 11, 18, 26. 7 wavelength with 3.9 grid undersampled. But vertex shader displacement at vertices; 256 segments over 1000 is coarse. Requirement grid <=256. Waves with wavelength 7 may alias. But visible large waves. Could reduce ocean size to 600? Requirement at least 400. 600 with 256 => 2.34 units per quad, better. But far horizon? Fog far 420, ocean 600 enough. Sky. Use 800? 3.125. Use 600? At least 400. 600 centered origin extends ±300. Camera at 50, far ocean distance ~350. Fog far 420. Horizon maybe edge visible? Sky sphere. Ocean edge at 300 from origin; from camera to far edge maybe 350, fog near 100 far 420 not fully fogged at edge, could see edge. Use 1000 with fog far 380; edge fully fogged. But grid coarse. Could use 800 with 256 => 3.125. Use 1000 but 256. Requirement at least 400. Maybe use 800. At camera (35,35), far edge along -x-z distance ~? point (-400,-400) distance 615. Fog far 420 fully. Good. Use 800. Grid 3.125. Wave 7 still coarse but okay. Could use 512? no max 256. Use 800. At least 400. Good. Use PlaneGeometry(800,800,256,256). Centered. Good. Ocean extends ±400. Fog far 420. Far edge from camera maybe >500. Good. Use 800. Fine.
Need sky sphere radius 1200. Camera far 2000. Good.

Potential issue water vertex displacement at edges with fog. Fine.

Need maybe water normals from waves but coarse. Good.

Need maybe add a second high-frequency normal detail in fragment to improve? Could add procedural normal perturbation using sin. But not necessary. Could add small normal detail:
`vec2 detail = vec2(sin(vWorldPos.x*1.7 + uTime*1.3), cos(vWorldPos.z*1.9 - uTime*1.1)) * 0.03; N = normalize(N + vec3(detail.x,0.0,detail.y));`
This adds sparkle. But normals from waves already. Could. Need not.

Need maybe water color deep/shallow. Good.

Need maybe sun specular. Good.

Need maybe foam near crests. Good.

Need maybe boat sail visible. Good.

Need maybe palm leaves look. Good.

Let's write code now. Need ensure no syntax errors.

Double-check shader strings. We'll define:
const waveHeightGLSL = waves.map((w) => `  h += ${w.amplitude.toFixed(6)} * sin(dot(p, vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)})) * ${w.k.toFixed(6)} - t * ${w.omega.toFixed(6)});`).join('\n');
const waveGradientGLSL = waves.map((w) => `  grad += vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)}) * (${w.amplitude.toFixed(6)} * ${w.k.toFixed(6)} * cos(dot(p, vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)})) * ${w.k.toFixed(6)} - t * ${w.omega.toFixed(6)}));`).join('\n');
Need in GLSL `vec2(0.942809, 0.334...)` okay.
Wave functions:
const waveFunctions = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
${waveHeightGLSL}
  return h;
}

vec2 waveGradient(vec2 p, float t) {
  vec2 grad = vec2(0.0);
${waveGradientGLSL}
  return grad;
}
`;
Need indentation. Good.

Ocean vertex shader:
const oceanVertexShader = `
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;

${waveFunctions}

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  float h = waveHeight(p, uTime);
  pos.y += h;
  vec2 grad = waveGradient(p, uTime);
  vec4 world = modelMatrix * vec4(pos, 1.0);
  vWorldPos = world.xyz;
  vNormal = normalize(mat3(modelMatrix) * vec3(-grad.x, 1.0, -grad.y));
  vWaveHeight = h;
  gl_Position = projectionMatrix * viewMatrix * world;
}
`;
Need `position` built-in. Good.

Ocean fragment:
const oceanFragmentShader = `
uniform float uTime;
uniform vec3 uSunDirection;
...
varying...
void main() {
...
}
`;
Need `#include <tonemapping_fragment>` and `<colorspace_fragment>` inside main after gl_FragColor. Good. Three resolves includes. Need maybe `#include <common>`? no.

Sky fragment with noise functions. Need ensure no name conflict with `noise` built-in? GLSL has `noise` functions? `noise1` etc maybe. Use `hash21`, `noise21`, `fbm21`. Good.
Sky vertex:
`varying vec3 vWorldPosition; void main(){ vec4 worldPosition = modelMatrix * vec4(position,1.0); vWorldPosition = worldPosition.xyz; gl_Position = projectionMatrix * viewMatrix * worldPosition; }` Could use modelViewMatrix. Fine.
Sky fragment:
`vec3 dir = normalize(vWorldPosition - cameraPosition);` cameraPosition built-in. Good.
Clouds:
```
  if (dir.y > 0.015) {
    vec2 cuv = dir.xz / (dir.y + 0.18);
    float clouds = fbm21(cuv * 1.35 + vec2(3.2, 1.7));
    clouds = smoothstep(0.52, 0.78, clouds);
    clouds *= smoothstep(0.015, 0.18, dir.y);
    vec3 cloudColor = mix(vec3(0.70, 0.77, 0.84), vec3(1.0, 0.98, 0.94), smoothstep(0.35, 0.9, clouds));
    sky = mix(sky, cloudColor, clouds * 0.55);
  }
```
Need `fbm21` loop. Good.
Sun:
`float sunDot = max(dot(dir, uSunDirection), 0.0);`
`float disk = smoothstep(0.9993, 0.99985, sunDot);`
`float glow = pow(sunDot, 96.0) * 0.45 + pow(sunDot, 12.0) * 0.08;`
`sky += uSunColor * (disk * 7.0 + glow);`
Tone mapping. Good.
Maybe sun disk too small. 0.9993 corresponds angle ~2.1°. Good.
Need `uSunColor` maybe 0xfff2cc. Good.

Need sky material `side: THREE.BackSide, depthWrite:false, depthTest:true`. `fog:false`. ShaderMaterial has fog property? Material fog boolean? ShaderMaterial has fog boolean? Yes. Set `fog: false`. Good.
Need `skyMesh.renderOrder = -1;`.

Potential issue sky sphere radius 1200 and camera far 2000. Good.

Need island terrain. Let's write helper functions before scene? Need THREE imported. Fine.

Need order:
1 imports.
2 renderer, scene, camera.
3 constants/colors/sunDir.
4 helper noise/islandHeight.
5 sky.
6 lights.
7 ocean.
8 island.
9 palms/leaves.
10 boat.
11 animate/resize.
Need expose.

Potential issue `__ocean` needs oceanHeightAt and waveTime. waveTime declared later? If we set __ocean before `let waveTime = 0`, closure references variable declared later with let? Temporal dead zone only if called before initialization. We set after? Better declare `let waveTime = 0;` near top before __ocean. Then update. Good.
Need `const clock = new THREE.Clock();` near animate. Fine.

Let's structure:
- renderer/scene/camera
- `let waveTime = 0;`
- constants
- helper
- sky
- lights
- ocean (uses waveTime? no)
- `(window as any).__ocean = { heightAt: oceanHeightAt, time: () => waveTime };`
- island
- palms/leaves
- boat
- animate.

Need `__scene`, `__camera`, `__renderer` set after creation. Good.

Need maybe `__sun` after sun. Good.

Need `__island` after islandGroup. Good.

Need `__leaves` after leaves. Good.

Need `__boat` after boat. Good.

Need `__ready` after first render. Good.

Potential issue `heightAt` function signature. `oceanHeightAt` matches. Good.

Need maybe `time()` returns waveTime. Good.

Need maybe shader time uses uTime. Good.

Let's consider if `waveTime` increments before first render. First frame delta maybe 0.016. Shader uTime set. Good.

Need maybe `renderer.setAnimationLoop(animate);` after all. Good.

Need maybe `onResize` before. Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe set `renderer.domElement` style. Good.

Let's write code.

Check strict: `const rawWaves: WaveDef[] = [...]`; `const waves: Wave[] = rawWaves.map((w) => { const len = Math.hypot(w.dx, w.dz); const k = (Math.PI * 2) / w.wavelength; return { dx: w.dx / len, dz: w.dz / len, wavelength: w.wavelength, amplitude: w.amplitude, speed: w.speed, k, omega: w.speed * k }; });` Good.

Need `WaveDef` and `Wave` interfaces. Good.

Need `smoothstep` function name might conflict with GLSL? JS only. Good.
```
function smoothstep(edge0: number, edge1: number, x: number): number {
 const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
 return t * t * (3 - 2 * t);
}
```
If edge0==edge1? not. Good.

Need `clamp` use THREE.MathUtils.clamp. Good.

Need `hash2` etc. Good.

Need `mulberry32` with bitwise. TypeScript okay.
```
function mulberry32(seed: number): () => number {
 let a = seed;
 return () => {
   a |= 0;
   a = (a + 0x6D2B79F5) | 0;
   let t = Math.imul(a ^ (a >>> 15), 1 | a);
   t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
   return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
 };
}
```
Good.

Need create leaf geometry:
```
function createLeafGeometry(): THREE.BufferGeometry {
 const segments = 10;
 const length = 2.6;
 const maxWidth = 0.62;
 const positions: number[] = [];
 const colors: number[] = [];
 const indices: number[] = [];
 const baseColor = new THREE.Color(0x1f5d24);
 const tipColor = new THREE.Color(0x6fae3a);
 for (let i=0; i<=segments; i++) {
   const t = i/segments;
   const x = t*length;
   const width = Math.sin(Math.PI * t) * maxWidth * (1.0 - 0.18*t) + 0.015;
   const y = -0.62 * t * t + 0.06 * Math.sin(t * Math.PI);
   const ridge = 0.045 * (1.0 - t);
   positions.push(x, y, -width*0.5);
   positions.push(x, y + ridge, 0);
   positions.push(x, y, width*0.5);
   const c = baseColor.clone().lerp(tipColor, t);
   for (let j=0; j<3; j++) colors.push(c.r,c.g,c.b);
 }
 for (let i=0; i<segments; i++) {
   const a = i*3;
   const b = a+1;
   const c = a+2;
   const d = (i+1)*3;
   const e = d+1;
   const f = d+2;
   indices.push(a,b,d, b,e,d, b,c,e, c,f,e);
 }
 const geo = new THREE.BufferGeometry();
 geo.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));
 geo.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));
 geo.setIndex(indices);
 geo.computeVertexNormals();
 return geo;
}
```
Need `baseColor.clone()` each segment. Fine. Could reuse. Good.
Need material vertexColors. Good.

Potential issue leaf geometry has degenerate triangles at t=0 width 0.015 not zero. Fine.

Need palm trunk. Use `const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6b4a2f, roughness: 0.9 });` Maybe add slight. Good.
Need leaves material. `const leafMat = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.75, metalness: 0.0 });` Good.

Need maybe leaves color attribute and material color default white. Good.

Need add leaves to scene. Good.

Need update leaves initial? In animate. But if first frame? yes.

Need maybe leaves cast shadows with alpha? no alpha. Good.

Need boat sail material. Good.

Need maybe `const sailGeo = new THREE.BufferGeometry();` positions. Need compute normals. Good.

Need maybe `boat.rotation.order = 'YXZ';` set once. In animate set. Good.

Need maybe `boat.position.set(12, 0.3, 14);` initial. Good.

Need maybe boat group added to scene. Good.

Need maybe `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });` Good.

Need maybe `islandGroup.traverse`? Terrain cast/receive. Trunks cast/receive. Rocks. Good.

Need maybe `terrain.receiveShadow = true; terrain.castShadow = true;`. Good.

Need maybe `islandGroup` add to scene. Expose. Good.

Need maybe `scene.add(islandGroup);` before palms? Palms added to islandGroup. Leaves added to scene. Good.

Need maybe `islandGroup` contains terrain, rocks, trunks. Good.

Need maybe `__island = islandGroup`. Good.

Need maybe `__leaves = leafMesh`. Good.

Need maybe `__boat = boat`. Good.

Need maybe `__sun = sun`. Good.

Need maybe `__ocean` set. Good.

Need maybe `__scene`, etc. Good.

Need maybe `window as any` no errors. Good.

Potential issue `renderer.outputColorSpace = THREE.SRGBColorSpace;` in three r152. Good.
Potential issue `THREE.ACESFilmicToneMapping`. Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));` If devicePixelRatio undefined? window.devicePixelRatio number. Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight, false?)` If false, canvas CSS not set. Use true default. Good.

Need maybe `document.body.appendChild(renderer.domElement);` Good.

Need maybe body margin. Good.

Need maybe `renderer.domElement.style.touchAction = 'none';` no controls. Not needed.

Need maybe `scene.fog = new THREE.Fog(horizonColor, 110, 430);` But horizonColor is Color object. Good.
Need maybe `scene.background = new THREE.Color(0x8fbfdc);` Good.

Need maybe `const skyGeo = new THREE.SphereGeometry(1200, 32, 16);` Good. 32x16 enough. `new THREE.Mesh(skyGeo, skyMat)`. Good.
Need maybe sky material `depthWrite:false`. Good.

Need maybe ocean geometry 800. Good.

Need maybe `const oceanGeo = new THREE.PlaneGeometry(800, 800, 256, 256); oceanGeo.rotateX(-Math.PI/2);` Good.
Need maybe `const ocean = new THREE.Mesh(oceanGeo, oceanMat);` `ocean.frustumCulled = false;`? Plane large, camera inside? Bounding sphere radius 565, camera at 50 inside, not culled. Fine. But vertex displacement y small. Good.
Need maybe `ocean.receiveShadow = false;` default. Good.

Need maybe `oceanMat` uniforms. Good.

Need maybe `const oceanUniforms = { uTime: { value: 0 }, ... }`. ShaderMaterial `uniforms: oceanUniforms`. Good.
Need maybe colors as THREE.Color. Good.
Need maybe `uFogNear: { value: 110 }`, `uFogFar: { value: 430 }`. Match scene fog. Good.
Need maybe `uSunDirection: { value: sunDirection }`. Good.
Need maybe `uSkyColor: { value: skyTopColor }`, `uHorizonColor: { value: horizonColor }`. Good.
Need maybe `uDeepColor`, `uShallowColor`, `uSunColor`. Good.

Need maybe `const skyTopColor = new THREE.Color(0x2f6fb0);` `const horizonColor = new THREE.Color(0xb9d8ea);` `const sunColor = new THREE.Color(0xfff2cc);`. Good.
Need maybe `const deepColor = new THREE.Color(0x063b52);` `const shallowColor = new THREE.Color(0x1b8a9a);`. Good.

Need maybe island colors. Good.

Need maybe `const rockMat = new THREE.MeshStandardMaterial({ color: 0x6f6a5e, roughness: 0.95, flatShading: true });` Good.

Need maybe `const rand = mulberry32(0x9e3779b9);` Good.

Need maybe rocks loop:
```
for (let i=0; i<12; i++) {
 const angle = rand() * Math.PI * 2;
 const radius = 6 + rand() * 14;
 const x = Math.cos(angle) * radius;
 const z = Math.sin(angle) * radius;
 const y = islandHeight(x,z);
 if (y < 0.2) continue;
 const s = 0.35 + rand() * 0.9;
 const rock = new THREE.Mesh(rockGeo, rockMat);
 rock.position.set(x, y + s*0.25, z);
 rock.scale.set(s, s*(0.6+rand()*0.5), s);
 rock.rotation.set(rand()*Math.PI, rand()*Math.PI, rand()*Math.PI);
 rock.castShadow = true; rock.receiveShadow = true;
 islandGroup.add(rock);
}
```
Need `rockGeo` shared. Good.

Need maybe palm positions. Use `const palmPositions = [ {x:5,z:6}, ... ];` Good.
Need maybe ensure height >1.5. Could if not, still. Let's approximate. At (5,6) r7.8 t=.66 pow1.55=.52*11.2=5.8 + noise. Good. (-7,4) r8.1. (2,-9) r9.2 t=.6 pow=.45*11.2=5.0. (-9,-5) r10.3 t=.55 pow=.39*11.2=4.4. (9,-3) r9.5. (-3,11) r11.4 t=.50 pow=.33*11.2=3.7. Good.
Need maybe 6 palms. Good.
Need maybe trunk height 4.5-6.0. Top y ~8-10. Leaves. Good.

Need maybe leaf count 6*7=42. Good.
Need maybe leaf scale 0.9-1.2. Good.

Need maybe `const leafMesh = new THREE.InstancedMesh(leafGeo, leafMat, leavesData.length);` Good.
Need maybe `leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.
Need maybe `leafMesh.castShadow = true; leafMesh.receiveShadow = true; leafMesh.frustumCulled = false;` Good.
Need maybe `scene.add(leafMesh);` Good.
Need maybe `(window as any).__leaves = leafMesh;` Good.

Need animate leaves:
```
const dummy = new THREE.Object3D();
dummy.rotation.order = 'YXZ';
...
for (let i=0; i<leavesData.length; i++) {
 const leaf = leavesData[i]!;
 const palm = palms[leaf.palmIndex]!;
 const sway = Math.sin(waveTime * 1.35 + leaf.phase) * 0.11 + Math.sin(waveTime * 2.2 + leaf.phase * 1.7) * 0.035;
 dummy.position.copy(palm.top);
 dummy.rotation.set(0, leaf.angle + sway * 0.55, leaf.tilt + sway);
 dummy.scale.setScalar(leaf.scale);
 dummy.updateMatrix();
 leafMesh.setMatrixAt(i, dummy.matrix);
}
leafMesh.instanceMatrix.needsUpdate = true;
```
Need `dummy.position.copy(palm.top);` top world. Since leafMesh at scene origin. Good.
Need maybe leaves at top but trunk top. Good.

Need boat animate. Good.

Need maybe `const boatYaw = -0.65 + Math.sin(waveTime * 0.05) * 0.025;` Good.
Need sample. Good.
Need maybe pitch/roll clamp to avoid extreme:
`const pitch = THREE.MathUtils.clamp(-Math.atan2(hF - hB, halfLen * 2), -0.35, 0.35);`
`const roll = THREE.MathUtils.clamp(Math.atan2(hR - hL, halfBeam * 2), -0.35, 0.35);`
Good.
Need boat y. Good.
Need maybe boat position x/z drift. Good.

Need maybe update ocean uniform before boat? yes.
Need maybe `oceanUniforms.uTime.value = waveTime;` Good.
Need maybe sky no time. Good.

Need maybe `renderer.render(scene, camera);` Good.
Need first frame ready. Good.

Need maybe `clock.getDelta()` first call returns time since clock creation. If clock created before heavy scene setup, first delta could be large (scene setup time). We clamp to 0.05. Good. waveTime starts 0.05. Fine. Could create clock after setup. Better create clock near animate after setup. But waveTime declared earlier. We can create `const clock = new THREE.Clock();` near animate after all setup. Good. Then first delta small. Do that. `let waveTime = 0;` near top. `const clock = new THREE.Clock();` before animate. Good.

Need maybe `renderer.setAnimationLoop(animate);` after function. Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `onResize` uses renderer/camera. Good.

Need maybe `document.body.style.margin = '0';` etc. Good.

Potential issue `renderer.setPixelRatio` on resize can reset size? setPixelRatio then setSize. Good.

Need maybe `renderer.shadowMap.enabled = true;` before. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Need maybe `renderer.toneMappingExposure = 1.05;` Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Need maybe `renderer.setClearColor(0x87b7d9, 1);` optional. Scene background. Good.

Need maybe `scene.background = new THREE.Color(0x87b7d9);` Good.

Need maybe `camera.lookAt(0,2,0);` after position. Good. `camera.updateProjectionMatrix()` not needed but aspect. Good.

Need maybe `camera.far = 2000;` Good.

Need maybe `camera.near = 0.1;` Good.

Need maybe `camera.fov = 50;` Good.

Need maybe `renderer.domElement` appended before animate. Good.

Let's write final code. Need single ts code block. Ensure no extra text. Let's produce.

Double-check shader includes. In ShaderMaterial fragment, `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` are resolved by WebGLProgram. Yes.

Potential issue `gl_FragColor` in WebGL2 with GLSL1. Fine.

Potential issue sky fragment uses `cameraPosition` built-in. In ShaderMaterial, yes. If not, compile error. I am quite sure `cameraPosition` is a built-in uniform in ShaderMaterial. Three's WebGLProgram prefix includes `uniform vec3 cameraPosition;` for vertex? Let's recall: `getShaderErrors` etc. In WebGLProgram, prefixVertex includes:
```
uniform mat4 modelMatrix;
uniform mat4 modelViewMatrix;
uniform mat4 projectionMatrix;
uniform mat4 viewMatrix;
uniform mat3 normalMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
...
```
prefixFragment includes:
```
uniform mat4 viewMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
```
Yes. Good.

Potential issue `modelMatrix` in fragment? no.

Potential issue ocean vertex uses `mat3(modelMatrix)` in GLSL1? `mat3(mat4)` constructor allowed? In GLSL ES 1.00, mat3(mat4) maybe allowed? I think yes? Actually GLSL ES 1.00 supports matrix constructors from matrix? It may. To be safe, since modelMatrix identity, just use `vec3(-grad.x, 1.0, -grad.y)`. No need mat3. Use `vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));`. Good. Avoid potential. Do that.

Potential issue ocean plane geometry rotated, modelMatrix identity. Good.

Potential issue sky vertex uses `modelMatrix` and `viewMatrix`. Good.

Potential issue `smoothstep` in sky with edge0<edge1. We use correct. Good.

Potential issue `pow(sunDot, 96.0)` with sunDot 0. Good.

Potential issue `fbm21` loop with int. Good.

Potential issue `hash21` uses `fract` etc. Good.

Potential issue `clouds` variable maybe reserved? no.

Potential issue `dir` variable. no.

Potential issue `sky` variable. no.

Potential issue `uTime` in ocean fragment used for foam. Good.

Potential issue `uSkyColor` etc. Good.

Potential issue `uFogNear`/far. Good.

Potential issue `vWaveHeight` max. Good.

Potential issue foam `smoothstep(0.0,0.35,vWaveHeight)` at negative zero. Good.

Potential issue color values >1 with spec. Tone mapping. Good.

Potential issue `gl_FragColor` alpha. Good.

Potential issue `renderer.outputColorSpace` with ShaderMaterial includes colorspace. Good.

Potential issue island material vertex colors with `vertexColors: true` and color attribute. Good.

Potential issue `geometry.attributes.position` type. Good.

Potential issue `geometry.computeVertexNormals()` after set positions. Good.

Potential issue `PlaneGeometry` rotateX then positions. Good.

Potential issue `terrain` castShadow with 16k vertices. Fine.

Potential issue shadow map covers island and boat. Good.

Potential issue directional light target. Good.

Potential issue sun position and sky sun direction. Good.

Potential issue `sun.shadow.camera` left etc. Good.

Potential issue `sun.shadow.camera.updateProjectionMatrix()` after. Good.

Potential issue `sun.shadow.bias`. Good.

Potential issue `sun.shadow.normalBias`. Good.

Potential issue `renderer.shadowMap.enabled`. Good.

Potential issue `hemi` intensity. Good.

Potential issue `scene.fog` with ShaderMaterial ocean manual. Good.

Potential issue island standard material fog true default. Good.

Potential issue boat standard material fog true. Good.

Potential issue leaves standard material fog true. Good.

Potential issue sky no fog. Good.

Potential issue `scene.background` maybe sky. Good.

Potential issue `__ready` after first render. Good.

Potential issue `window as any` in strict. Good.

Let's write. 