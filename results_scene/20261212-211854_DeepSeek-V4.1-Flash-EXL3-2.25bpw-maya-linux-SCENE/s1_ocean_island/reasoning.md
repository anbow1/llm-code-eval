We need answer must be one ts code block only. Need build scene. Need careful compile strict. Need expose. Let's plan.

We need produce complete TypeScript single file. Import THREE, addons maybe Sky. But Sky addon requires imports. Could use gradient sky dome ourselves, simpler and no external assets. Need visible sun position. Use sky dome shader gradient plus sun disk? A dome mesh with BackSide shader. Or use Sky addon. Need sun direction matching DirectionalLight. Sky addon works but need update sun with uniform. However compile with types? three types support addons? Since import from 'three/addons/objects/Sky.js' may not have type declarations? Usually three package has examples/jsm types? Need tsc strict. Using custom Sky is safer.

Need ocean ShaderMaterial with vertex shader waves and fragment shading. Need heightAt JS matching wave function. At least 3 waves. Need ocean 400x400, grid <=256 segments. Use PlaneGeometry(400,400,200,200) maybe. Vertex shader uses wave sum. Need normals from waves. Could compute displacement and normal in vertex shader by analytic derivatives. Need pass world position, wave height, normal. Need Gerstner horizontal shifts? heightAt ignores. Use sine waves maybe simpler; normals analytic. Need clearly visible crest-to-trough height about 0.5-2: sum amplitude maybe 0.9. Use amplitudes .22? Need total crest-trough maybe 2*sum amplitudes. Let's choose amplitudes 0.25,0.18,0.12,0.10 -> total .65, crest-trough 1.3. Four waves. Different dirs, wavelength, speed.

Need ocean shading well:
- Vertex shader computes wave displacement and normal. We can use geometry plane rotated? Better use PlaneGeometry with rotation -PI/2. Shader works in local plane coordinates? If mesh rotated, vertex shader uses position x,y before rotation. Easier create PlaneGeometry and rotate geometry -PI/2 so vertices x,y,z? PlaneGeometry coordinates x,y, z=0. rotateX(-PI/2) yields y=0 and z from former y? Need wave x,z coordinates. Then geometry positions have x,z plane. Vertex shader can use position.x, position.z. Normal initial up. Displacement y.

- Need displacement. Use sine waves: h = sum A_i sin(dot(dir_i, p)*k + t*omega + phase). Derivatives: dh/dx = A*k*dir.x*cos(...); dh/dz analogous. Normal normalize(vec3(-dh/dx, 1, -dh/dz)). But if horizontal shift not included, okay. Add Gerstner? Requirement says Gerstner or sine, heightAt ignore horizontal shift for Gerstner. Sine sufficient. Need crest foam near crests. Fragment compute foam from wave height and maybe distance to shore. Need shore foam near island radius maybe. Ocean covers under island? Island mesh sits over water. Foam near shore can use distance to origin? But island not centered exactly? Island centered origin, radius 20-ish. Foam around shore at radius 22? Could compute foam factor in fragment from radial distance in xz: smoothstep around 22 etc. But island coastline irregular; simple. Better island radius maybe variable by angle, but ocean foam ring okay. We can add foam using crest factor from vWaveHeight (h / total amplitude). Need color. Deep/shallow based on wave height and distance to island? Shallow near island: mix deep and shallow by radial distance to island shore. Use world xz. Fresnel reflection sky color based view direction and normal. Specular sun highlight using half vector/pow. Fog should match? ShaderMaterial doesn't automatically include scene.fog unless we implement fog uniforms / use fog. Requirement scene.fog blends far ocean. Could set scene.fog and manually implement fog in ocean shader with uniform fog color/ distance. Fragment uses depth? Need view distance. Compute in vertex or fragment vWorldPosition, cameraPosition available in ShaderMaterial? cameraPosition uniform provided if material? In ShaderMaterial, cameraPosition is built-in uniform available? I think Three injects cameraPosition. We can use cameraPosition. Need fog with scene.fog color. Use uniform fogColor and fogNear/fogFar. We can include. For island/boat standard materials with fog true. The shader material has fog false by default, implement manual.

Need ocean wave function in JavaScript match. Need time. Use one clock elapsed. The shader uses uTime updated each frame to elapsed. __ocean.time returns current wave time. heightAt matches. Need compute same.

Wave definitions:
const WAVES = [
 {dir:[1,0.2] normalized, amplitude:0.35, wavelength:18, speed:0.9?},
 etc. Need formula consistent. We can define wave number k=2π/wavelength; angular speed = speed*k? Or direct frequency. Use "speed" units? For ocean, phase = dot(dir, p)*k + t*speed. If speed is phase rad/s around 0.8-1.6. Different wavelengths. Let's define waves array with dx, dz unit, amplitude, wavelength, phaseSpeed. JS and GLSL share constants. Need ensure directions normalized. Let's choose:
1: dir (1,0.25) normalized; amp 0.35; wavelength 22; speed 1.1
2: dir (-0.4,1) normalized; amp 0.25; wavelength 14; speed 1.5
3: dir (0.8,-0.6) normalized; amp 0.16; wavelength 9; speed 2.0
4: dir (-0.7,-0.3) normalized; amp 0.09; wavelength 5; speed 2.6
Total amplitude .85, crest-trough 1.7. Good. But summing waves can be max 1.7 crest. HeightAt around.

Need vertex shader manually define constants or uniforms arrays. To guarantee matching, define uniforms uWaveDir etc? Could pass arrays, but compile. Simpler hardcode in GLSL and JS mirror. Risk mismatch; need careful same normalized dirs. Use hardcoded numeric values in both. We can define arrays in TS and generate? We cannot dynamically generate GLSL perhaps possible: build ShaderMaterial source string from WAVES array via template, ensuring matching. Good. Use WAVES with values, generate GLSL functions from constants. But need compile strict, no issues. Could write waveShader function producing string. Let's build GLSL with uniform uTime and hardcoded wave loop from array. Use JS generate lines. Need ensure numeric precision enough. Or define constant arrays in shader uniform but not necessary.

Maybe define arrays as uniforms:
uniform vec4 uWaves[4]; // x,y dir, z amplitude, w wavelength? Need speed/phase separate. Uniform arrays and JS heightAt use WAVES. Uniform arrays set in JS. Could ShaderMaterial set uWaveDir, uWaveParams. This ensures exact values. But need in GLSL loops. Use uniform vec2 uWaveDir[4]; uniform vec3 uWaveParams[4]; // amplitude, wavelength, speed. Then vertex loops 4. In JS same WAVES. Great. Uniform arrays supported. Need type. Set value arrays of THREE.Vector2 and Vector3. But in shader, uWaveDir[i] etc. Use #define NUM_WAVES 4. In vertex:
uniform vec2 uWaveDir[NUM_WAVES]; // normalized
uniform vec3 uWaveParams[NUM_WAVES]; // amplitude, wavelength, speed
vec3 displaced = position; float h=0; vec2 grad=vec2(0);
for(int i=0; i<NUM_WAVES; i++){ float k=6.28318530718/uWaveParams[i].y; float phase = dot(uWaveDir[i], position.xz) * k + uTime * uWaveParams[i].z + float(i)*0.7; float s=sin(phase); float c=cos(phase); float a=uWaveParams[i].x; h += a*s; grad += a*k*uWaveDir[i]*c; }
displaced.y += h;
normal = normalize(vec3(-grad.x, 1.0, -grad.y)); But note gradient derivative dh/dx = sum a*k*dir.x*cos. normal = normalize(vec3(-dhdx, 1, -dhdz)). Yes.
Need maybe add micro ripple? For picture, fragment normal can add detail via waves? But normal computed at vertices, low resolution maybe. Could also in fragment compute high-frequency normal or use derivatives? Not needed but good. Could compute normal analytically at vertex with 200 segments enough.

However ocean grid 200x200; wave wavelengths 5 min, resolution 2 units; okay. Need 256 max.

Vertex output:
varying vec3 vWorldPosition; varying vec3 vNormal; varying float vHeight; varying vec2 vXZ; maybe varying float vWaveHeight. Need world position transformed. Since mesh position at origin. Use modelMatrix * vec4(displaced,1). Need vWorldPosition. Need normal? Normal in local after rotated geometry? If geometry rotated so normal up? We set normal manually in local coordinates then transform by normalMatrix. But if mesh no rotation after geometry rotate? We can create geometry PlaneGeometry then rotateX(-PI/2), so local coordinates horizontal; model matrix identity. normal computed vec3(-grad.x,1,-grad.y) in local/world. Use modelMatrix. Simpler set mesh no rotation after geometry rotated. Need vNormal = normalize(mat3(modelMatrix)*normal?) Actually normal transform with model? Since no scale maybe. Use normalMatrix? Shader has normalMatrix? In ShaderMaterial normalMatrix available? Yes built-in uniform normalMatrix. But vertex shader can use normalMatrix * normal. However normalMatrix includes view? It's model-view normal? In Three, normalMatrix is mat3 inverse transpose modelViewMatrix, so vNormal would be view-space. We want world-space for lighting. We can compute using modelMatrix mat3; but no model scale. Use normalize(mat3(modelMatrix) * normal). Mesh no rotation and scale identity. Fine. vWorldPosition.

Fragment:
uniform vec3 uSunDirection; // normalized from scene sun to sun? DirectionalLight position direction. For sky sun direction. Need light direction from surface to sun. For specular. DirectionalLight.position maybe (100,80,-80) target origin, direction from target to position normalized. use uSunDirection = normalize(position - target.position? Actually sun position). In shader sunDir surface->sun = normalize(sun.position - target?) or just normalized light position. Use same.
uniform vec3 uSunColor; uniform vec3 uDeepColor, uShallowColor, uSkyColor; uniform vec3 uFogColor; uniform float uFogNear,uFogFar; uniform float uTime; maybe uIslandShoreRadius.

Shading:
vec3 N = normalize(vNormal);
vec3 V = normalize(cameraPosition - vWorldPosition);
float fresnel = pow(1.0 - max(dot(N,V),0.0), 3.0); maybe mix 0.2. 
vec3 skyReflect = mix(uSkyHorizon, uSkyZenith, pow(...))? Need reflect vector. vec3 R = reflect(-V,N); float up = clamp(R.y*0.5+0.5); skyColor mix horizon/zenith. 
shallow/deep based on vHeight and shore proximity:
float radial = length(vXZ);
float shore = smoothstep(34.0, 18.0, radial)? Actually island radius ~ 20, shallow near shore. Shallow factor = smoothstep(30, 16? Wait radial smaller near island => shallow. Use float shallowMask = smoothstep(32.0, 18.0, radial); Because when radial 18 =>1, radial 32 =>0. But ocean under island? Island covers center. Water maybe around. radial near 20 shallow. deep for far. But wave heights also. base = mix(uDeep, uShallow, shallowMask *0.6). 
Also crest foam: float crest = smoothstep(0.55, 0.8, vHeight); (total amplitude .85). Add foam color. Also shore foam ring: smoothstep around radial maybe if radial < 23? But island mesh covers center. We can add foam near shore using float shoreFoam = smoothstep(21.0, 17.0, radial) *? Actually at radial 18 -> foam. But island beach at radius ~20. Need visible foam. Use ring function: smoothstep(24,20,radial) maybe foam high near 20 then fade. Because island covers. Might be okay. But if island radius ~20, foam right at edge. Water may not visible under island. We'll make island shoreline radius ~20-23. foam factor smoothstep(24,20, radial). But wave displacement in world unaffected by island. Good.
Specular: vec3 H=normalize(uSunDirection+V); float spec=pow(max(dot(N,H),0.0),80.0)*1.4; sun color.
Diffuse water? Add subtle. Color combine.
Foam: white-ish with slight noise procedural based on sin/fract? Need no textures. Could use simple functions. Add crest foam. Use hash? Fragment can use sin dot. Add waves ripple.
Fog: float dist = length(cameraPosition - vWorldPosition); float fogFactor=smoothstep(uFogNear,uFogFar,dist); color=mix(color,uFogColor,fogFactor);
Need set tone mapping etc. ShaderMaterial colors in linear? Renderer outputColorSpace sRGB, tone mapping applies? ShaderMaterial output passes through tone mapping? Three includes tone mapping only if material.toneMapped true? ShaderMaterial fragment doesn't include tonemapping chunks, so likely tone mapping not applied automatically? Actually WebGLRenderer applies tone mapping in shader chunks only if material has toneMapped and built-in chunks? For ShaderMaterial, no tone mapping unless you include <tonemapping_fragment>. Similarly colorspace_fragment? ShaderMaterial doesn't automatically. Need include #include <tonemapping_fragment> and <colorspace_fragment> at end? ShaderMaterial supports includes. But if we set uniforms already linear colors, output needs color space conversion. For standard materials automatic. For ocean shader, manually include chunks. Need ensure toneMapping set ACES and output color space sRGB. Use:
gl_FragColor = vec4(color,1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
In ShaderMaterial, Three injects tone mapping code if uniforms? Need defines? It can compile includes. Need not.

But for custom sky dome shader, also include tone mapping/colorspace maybe. For custom island? Use MeshStandardMaterial vertex colors. Good.

Island procedural:
Need island mesh centered origin, 30-50 units across, peak 5-15. Generate heightfield radial with noise. Use Circle or plane grid maybe 80x80? Need island slope. Mesh geometry: create grid 50x50 units? Need 30-50 across. Use PlaneGeometry(50,50,64,64) rotated flat, displace y with function. But edges should be submerged under water at -? Ocean waves; island mesh should extend to water and below. Height function based on radial distance and angle. Need height at center peak ~8, at radius 22 shoreline 0 or -1, at radius 25 below water negative. Plane size 50 x 50. Use grid maybe 80 segments. Vertex colors based height: sand near water, grass higher, rock. Need normals computeVertexNormals. Add separate beach? Vertex colors okay. Island receives shadows (receiveShadow true). Cast? maybe true.

Height function: Use radius and pseudo-noise. Let base = max(0, 1 - (r/R))? Need island centered. Use elliptical/noisy radius. At center 8. Use function:
function islandHeight(x,z) {
 const r = Math.sqrt(x*x+z*z);
 const angle = Math.atan2(z,x);
 const shoreRadius = 20 + 3*Math.sin(angle*3)+1.5*Math.sin(angle*7+1.0) maybe.
 const normalized = r / shoreRadius;
 // Main dome: h = peak * pow(1 - normalized, 1.8)? But at r < shore, positive; at center peak.
 let h = 9 * Math.pow(Math.max(0,1-normalized),1.7);
 // Add smaller hills using sin. 
 h += 1.5 * sin(x*0.5)*cos(z*0.4) * smooth? Need not too rough.
 // Slope underwater near edges: h -= smooth? Need beyond shore negative.
 if (normalized > 1) h = -2*(normalized-1)*5? Actually plane extends 25; shore 20; negative from 0 down -5 at r=25.
 h -= Math.max(0, r - shoreRadius)*0.5;
 // maybe beach plateau.
 return h;
}
But if h at center 9 plus noise 1.5, peak 10. Good. At r shore, h=0 (or noise), then negative outward. But plane size 50 half 25; shore at ~20, edges at 25 height -2.5. Good.

Need vertex colors based height and slope/noise. For each vertex after displacement, compute color:
if h < 0.2 sand (yellow), h < 2.5 grass? Actually near water sand up to 1.2; higher grass; >6 rock. Use smooth interpolation. Add noise variation. Need "sand near water and grass or rock higher". Vertex colors:
const sand = new THREE.Color(0xd8c08a), wetSand=..., grass=0x4f7c3a, rock=0x6b6258.
For each vertex:
let t = clamp((h + 0.3)/...)
mix sand->grass between h=0.7 and 3.5; rock above 6.5. Add darker. Use MeshStandardMaterial vertexColors true roughness .9. Need maybe flatShading? no.

Palm trees: at least 5. Trunk curved. Use groups? Requirement leaves ALL as one InstancedMesh with >=30 instances, sway updated every frame. Need palms on island; create 6 palm trees, each trunk maybe Mesh (CylinderGeometry) curved? Could use TubeGeometry along curve for trunk; 6 trunk meshes; crown leaves instanced. Need all leaves in one InstancedMesh. Use PlaneGeometry or custom shape? Leaves are elongated leaf shape geometry maybe a simple plane/custom BufferGeometry tapered. Use InstancedMesh with leaf geometry and MeshStandardMaterial double side; instances = palms * leaves per palm e.g. 6 palms * 8 leaves =48. Need sway update instances every frame. Compute base matrices for each leaf based palm position/orientation. Each frame set instance matrix with sway rotations? Need update instance matrices. Could store per-leaf base data.

Palm positions need on island with height. Choose coordinates within radius 8-16, ensure heights positive. e.g. palms at (8,?,3), (-7,?,6), etc. Need heights. Use islandHeight to set y. Trunk curved: use quadratic curve from base to top leaning. Build TubeGeometry along CatmullRomCurve3? But the curve needs local? Create per palm group at base position. Trunk mesh from base y=0 to top y=5 with curve offset. Use TubeGeometry curve points. We can create a trunk mesh under a palm group placed at (x, y_island, z). But island mesh y height at x,z. Need group position at base. The trunk geometry local from (0,0,0) to (leanX,5,leanZ). TubeGeometry. Add crown leaves instances global, not groups? Could create instances in world coordinates using palm transform. Need base matrices for leaves computed from palm base and trunk top. Each palm has a "crown position" = base + trunk top offset. Leaves arranged around crown.

We need leaves InstancedMesh. Custom leaf geometry: maybe shape plane: length 2.5 width .5, tapered. Create BufferGeometry from vertices? Need double sided. Could use PlaneGeometry(0.5,2.2,1,1) and translate so base at origin and extends in +? But leaves radiate. Simpler leaf is a flat elongated diamond (quad) with 5 vertices? Use BufferGeometry with positions, normals, uv? No texture. MeshStandardMaterial color green, side DoubleSide, roughness. We can construct custom geometry in local coords: leaf lying in XZ? Need orient. For instanced leaf, base matrix rotates.

Design leaf geometry along +Z? Let's define leaf local: extends along +Z from 0 to 2.4, width in X max at mid. Vertices:
positions: (0,0,0), (-0.18,0,0.6), (-0.35,0,1.2), (-0.15,0,1.9), (0,0,2.4), (0.15,0,1.9),(0.35,0,1.2),(0.18,0,0.6). Triangles fan? Need geometry with triangles connecting central spine? Could create triangles from base to side to tip etc. But flat plane at y=0. Need normals (0,1,0). DoubleSide. Maybe use ShapeGeometry? Simpler create PlaneGeometry(0.6,2.4,1,1), translate(0,0,1.2), rotateX(-PI/2) to lie in XZ with length along z. But rectangle leaves; okay. Can taper via custom.

Maybe use BufferGeometry with vertices and indices. Need normals. Let's implement:
const leafGeometry = new THREE.BufferGeometry();
const verts: number[] = [
  0,0,0,
  -0.22,0,0.7,
  -0.38,0,1.35,
  -0.16,0,2.0,
  0,0,2.6,
  0.16,0,2.0,
  0.38,0,1.35,
  0.22,0,0.7
];
Indices: triangles: 0,1,2; 0,2,3; 0,3,4; 0,4,5; 0,5,6; 0,6,7; 0,7,1. But this makes fan from base with all triangles, covers. Normals all up. Good. Need uv? not needed. Need compute normals? Could set normal attribute all (0,1,0). Or call computeVertexNormals. Double side.
Could color? MeshStandardMaterial color #3f8f3f, roughness .7, side DoubleSide. instance leaves cast shadows? InstancedMesh castShadow true, receiveShadow? Maybe. Leaves shadows maybe expensive but fine. 

Need sway matrices every frame. Each leaf instance matrix: For each leaf, base pos = palm crown; rotation around yaw with angle around palm, tilt downward/outward, plus sway. Use Matrix4 compose from position, quaternion, scale. Need update every frame. Compute per leaf base rotation maybe via quaternion from Euler. To sway, modify rotation: add sin(elapsed*speed + phase) * 0.18 to roll/yaw. Need build matrix with position unaffected? Could rotate leaf around its base at crown; local leaf extends from origin. Matrix position at crown, rotation tilted outward. Sway rotate. Good. For each instance:
const m = new THREE.Matrix4(); const q = new THREE.Quaternion(); const e = new THREE.Euler(); 
e.set(tilt? leaf local extends along +Z; we want leaves radiate outward and droop. If rotate around x? Let's reason.
Leaf local plane horizontal (XZ), extends +Z. To make it radiate outward from crown at angle yaw around Y, and droop down: rotation order. Set e = new THREE.Euler(droop, angle, sway?) with Euler order maybe 'YXZ'. We can use q.setFromEuler(new Euler(tilt, yaw, sway, 'YXZ'))? Need leaf base at crown. The leaf's +Z direction after yaw points outward. Droop: rotate around local X? If leaf extends +Z, rotating around X tilts it down/up. Positive x rotation rotates z toward -y? Actually rotation around X: z axis becomes (0, -sin, cos)? For positive θ, y of vector z = -sinθ? Vector (0,0,1) -> (0, -sinθ, cosθ). So positive tilt droops down. Good. Use droop = 0.35 + random*0.25. yaw = angle around palm + random. sway = sin(t*speed+phase)*0.2 maybe around Z? Could rotate around y/z. Need visible. Add to e.z or e.x. Need update matrices each frame.

But leaf crown positions and per-leaf base data. For each palm, need trunk top and crown. Let's generate palms deterministic. Need trunk curved. Use palm positions. We need set islandHeight. Height at chosen points.

Let's choose palm positions:
[9,3], [-7,7], [4,-9], [-9,-4], [12,-4], [1,12], maybe 6. Need island height > 0. Use our islandHeight. We need ensure. shoreRadius ~20 + sin variation. At radius sqrt(9^2+3^2)=9.5 -> h ~9*(1-0.475)^1.7 = 9*0.525^1.7=9*0.325=2.9 plus noise. Good. Some higher. At radius 9 etc. All above water.

Trunks:
const lean = new THREE.Vector3(Math.sin(angle)*1.2, 5, Math.cos(angle)*1.0) maybe. Use CatmullRomCurve3 with points (0,0,0), (0.15,1.5,0.1), (0.7,3.2,0.4), (1.2,5,0.9). TubeGeometry(curve, 8, 0.22, 6, false). Add mesh at base position. But TubeGeometry built along curve local. Mesh position at island height. Good. Trunk color brown. Cast/receive shadows.

Crown position = basePos + curve last point? Use lean top. Leaves origin at top. Need maybe a small sphere at crown? Could add Mesh sphere or cone? Requirement at least 3 meshes in boat group; island not. For palms, trunk meshes and leaves instanced. Fine.

Need boat built from primitives, group, hull, deck/cabin, mast and sail >=3 meshes. Position about (12,0,14), stay within 25 units. It may drift slowly. Need every frame y = heightAt(x,z,time()) + offset. Pitch/roll follow wave slope by sampling heightAt front/behind/beside. Need expose __boat group. Meshes cast shadows.

Boat group local geometry: about 4 units long. Hull from primitives. Could use CapsuleGeometry? or BoxGeometry + cone? Need realistic good-looking. Use hull shape from Extrude? But primitives. We can use hull as a scaled BoxGeometry with tapered? Use ConeGeometry? Maybe combine hull bottom from BoxGeometry and bow wedge. Simpler: Use BoxGeometry(1.3,0.7,4.0) maybe hull; but looks boxy. Better use CapsuleGeometry? Boat hull could be a stretched sphere/ellipsoid: SphereGeometry(1,32,16) scaled (0.9,0.5,2.0) giving hull. But primitive mesh only one. Add deck as Box. Cabin. Mast cylinder. Sail shape as PlaneGeometry or custom triangle. Use Group.

Hull: Mesh(SphereGeometry(1,32,16), MeshStandardMaterial wood/dark blue) scale (1.0,0.45,2.1) maybe half below. But center y? Boat group origin at waterline? Hull sphere center at y=0? Need offset. If group y = height + offset, hull center maybe y=0.35? Let's set hull center y=0.2, scale y .45. Hull bottom -0.25, deck y .45. Boat floats. group origin near waterline.

Maybe hull uses custom tapered box? Use BoxGeometry with scale? A sphere ellipsoid okay. Add a white stripe? no.

Hull mesh: ellipsoid scale (0.9,0.45,2.1), center y=0.15. It casts shadows. color red/brown? Realistic boat maybe white hull with red bottom. Use MeshStandardMaterial color 0xe8e0cf. Add a lower hull (dark red) as another ellipsoid slightly below? Could add mesh. At least 3 meshes: hull, cabin, mast, sail, deck. Deck box (1.5,0.12,2.9) at y=0.5. Cabin box (1.2,0.55,1.2) at y=0.85 z=-0.5. Mast cylinder radius .08 height 3 at y=2.0 z=0.6? Sail plane/triangle attached. Need sail. Use BufferGeometry triangle or PlaneGeometry. Better custom triangular sail from mast. Use BufferGeometry with vertices, MeshStandardMaterial white, side DoubleSide. It should cast shadow maybe. Could create sail as triangle in XY plane with vertices (0,0),(0,2.2),(1.0,0). Local? Mast at z=0.6? Need orient. Boat mast vertical at local x=0,z=0.5. Sail extends toward -z? Let's define mast at z=0.4, y=1.7. Sail geometry in plane YZ? Use triangle vertices (0,0.7,0.4),(0,3.5,0.4),(1.0,3.5? no). Need looks. Could create sail as PlaneGeometry(1.4,2.2) rotated? But plane in XY; place around mast. Use custom geometry with vertices:
(0,0.7,0.4), (0,3.3,0.4), (1.2,3.3,0.4) maybe triangle along x. But boat forward z. A sail should be in vertical plane along z (fore-aft) not x. Actually mast at z=0.5; sail triangle between mast and boom extending along z? On a sailboat, sail is fore-aft plane, width along z, vertical y. So use vertices around mast? Use plane in YZ at x=0: (0,0.8,0.4), (0,3.4,0.4), (0,0.8,-1.2). That's triangular sail behind mast along z. In y-z plane, visible from camera maybe. DoubleSide. Add slight curve? Could use BufferGeometry with 3 vertices. But flat triangle okay. Maybe use PlaneGeometry and rotate y? Triangular better.

Need mast and sail at local. Boat orientation yaw maybe fixed or drift. We set group position at x,z drifting. Need pitch/roll follow wave slope. We need boat "forward" direction in world relative to group. Since group rotation around y maybe set slowly? Could use group orientation based on yaw and wave slopes. Need y from heightAt. Sample front/behind/beside. Compute forward vector according to yaw. We can set yaw from drift. Let group rotation order? We need apply pitch/roll. Simpler: choose fixed yaw = maybe -? Boat at (12,14). Camera (35,12,35), looking origin. Boat near. Fixed yaw maybe angle to face camera? Use yaw = Math.PI*0.75? Need boat group local z forward. We can set rotation with Euler('YXZ')? Need pitch and roll align with world slope.

Compute slope along boat forward and side. Forward vector f = (sin(yaw),0,cos(yaw))? If local +Z forward transformed by yaw about Y: f=(sin yaw,0,cos yaw) (since rotation Y: z -> (sin,0,cos)). Side vector s = (cos yaw,0,-sin yaw) maybe local +X transformed. 
Sample heights:
hFront = heightAt(x + f.x*1.8, z + f.z*1.8,t)
hBack = heightAt(x - f.x*1.8, z - f.z*1.8,t)
hRight = heightAt(x + s.x*1.0, z + s.z*1.0,t)
hLeft = heightAt(x - s.x*1.0, z - s.z*1.0,t)
pitch = atan2(hFront - hBack, 3.6)? Need rotation around local X. If front higher, boat pitches up? Need signs. Group rotation x maybe? For Euler('YXZ'), rotation around X after yaw? Hard. Could compute quaternion from normal/slope. Simpler use Euler(pitch, yaw, roll, 'YXZ')? For yaw first then pitch/roll. Need sign maybe not crucial. Let pitch = Math.atan2(hBack - hFront, 3.6)? If front higher, bow should rise: rotate around local X negative? Let's derive. Boat local +Z front. Rotation around X positive tilts +Z to -Y (down), so front lower. Thus if front higher, need negative pitch. pitch = Math.atan2(hBack - hFront, length) maybe negative when front higher. Set group.rotation.x = pitch. Roll around Z: positive rotates local +X to +Y? For right higher, maybe roll? If right higher, boat should tilt right? local +X (starboard) transformed. Rotation around Z positive: x axis -> (cos,sin,0) so right rises. So roll = atan2(hRight - hLeft, 2.0). But with rotation order YXZ? Let's set group.rotation.set(pitch, yaw, roll, 'YXZ')? The Euler order 'YXZ' means rotations applied? Three Euler order. It may be okay. Need use quaternion? Good.

Alternatively set boat.up based on wave normal and yaw. But sampling is required. Use pitch/roll.

Boat y = heightAt(x,z,t) + 0.3 maybe. But heightAt returns displacement of undisplaced position. Group origin at waterline. Add 0.25. Good.

Drifting: position x=12+sin(elapsed*0.05)*6? Need stay within 25 of origin. Starting (12,14). Drift slowly within 25. Use x=12 + sin(t*0.04)*4, z=14+cos(t*0.03)*4. Both radial sqrt maybe 16. okay. Need "at about (12,0,14)"—starts there maybe at t=0 sin 0 =12, cos0=14. Good. y computed. But test may check __boat.position.y after frame equals heightAt current. Use. Need maybe initial t=0. Good.

Ocean time: elapsed from Clock. __ocean.time() returns current wave time. Need animation: renderer.setAnimationLoop((time)=>...). Use clock.getDelta and perhaps clock.elapsedTime. Better use performance.now? Need time starts at 0 and delta. Use THREE.Clock, delta=clock.getDelta(), elapsed=clock.elapsedTime. In setAnimationLoop callback receives time ms. Use clock. After first frame ready. Update uTime to elapsed. __ocean.time returns currentWaveTime variable. Ocean.heightAt uses same wave params. Need ensure first frame sets time. We'll initialize currentWaveTime=0. loop updates.

Need expose __scene __camera __renderer, __ready. Camera exactly (35,12,35) looking at (0,2,0). OrbitControls allowed but start there and no movement. Could avoid OrbitControls to simplify. Use camera.position.set(35,12,35); camera.lookAt(0,2,0). Add maybe no controls. Keep.

Light: DirectionalLight as sun matching sky sun direction. Need visible sun position. Use sky dome shader with sun disk. Sun direction define e.g. normalized(0.6,0.45,-0.5) maybe from origin to sun? For directional light, set position = sunDir * 120? Then target at (0,0,0). Need if sunDir points from origin to sun (up). DirectionalLight position should be sunDir * 100 (sun location), target origin. Light rays from sun to origin opposite. In ocean specular, sunDir = normalize(sun.position) (surface to sun). Good. For sky sun visible: dome vertex passes direction. Fragment uses uSunDir and dot(viewDir, uSunDir) to draw sun disk. Need sky dome large sphere. Add Mesh SphereGeometry(500,32,16) with BackSide custom ShaderMaterial. vWorldPosition? Use position normalized. The dome centered origin. If camera inside, BackSide. Fragment:
varying vec3 vWorldPosition; uniform vec3 uSunDir; uniform vec3 uHorizonColor; uniform vec3 uZenithColor; uniform vec3 uSunColor;
vec3 dir = normalize(vWorldPosition - cameraPosition?) Actually sphere centered origin; camera position not at origin? camera at 35,12,35 inside sphere radius 500. Direction from camera to fragment: normalize(vWorldPosition - cameraPosition). Use. For gradient based dir.y. 
color = mix(horizon, zenith, smoothstep(-0.05,0.8,dir.y)) maybe. Add sun glow: float sunDot = max(dot(dir, uSunDir),0); float disk = smoothstep(0.9995,0.9999,sunDot) maybe too narrow; with sphere segments, maybe. Add glow pow(sunDot, 500)*2.0 plus pow(sunDot,8)*0.2. Sun color warm. Need visible sun. Sun disk color. Also add clouds? Maybe no textures. Could procedural clouds via smooth noise? Not required. But good-looking. Could add layered noise? Without texture, use sine noise in sky shader. Might be okay. But main quality ocean/island. Add sun halo.

Sky dome should not cast shadows, material depthWrite false? It is huge sphere. Need render. Set side BackSide, depthWrite false. It will be behind. Use renderer.

Fog: scene.fog = new THREE.Fog(0xb8d4e6, 80, 260) maybe horizon. The ocean extends 400, camera at distance ~49 from origin. Far ocean corners ~? Fog blends. Use Fog(0xb5d0e0, 80, 260). For sky maybe custom shader includes fog? Sky dome should not be fogged (or maybe gradient). Standard materials use fog. Ocean custom fog.

Need renderer settings: antialias true, shadowMap enabled type PCFSoftShadowMap, toneMapping ACESFilmicToneMapping, outputColorSpace SRGBColorSpace, maybe toneMappingExposure 1.1. Pixel ratio min(devicePixelRatio,2). Size. Append canvas.

Need performance: ocean grid <=256. Use 220? Let's use 200x200 or 180x180. 400x400. At least 400x400 units. PlaneGeometry(400,400,192,192) -> 193 vertices, okay. Use 200. Shadows map <=2048. Set sun.shadow.mapSize.set(2048,2048). Shadow camera covers island and boat: left/right -60, top/bottom 60, near .5 far 250. Directional light position sunDir*120. target origin. Need add target scene? DirectionalLight target automatically object3D but need scene.add(light.target)? Usually light.target must be in scene for position to update? If target default at origin, target matrix maybe. Add scene.add(sun.target). Set target.position 0. Shadow camera covers. good.

Hemisphere/ambient fill. HemisphereLight sky color, ground color, intensity maybe 0.8. AmbientLight maybe small. Sun DirectionalLight intensity 3? With ACES. Use physically correct? Use intensity 2.5. Hemisphere 0.6. Need good.

Island material: MeshStandardMaterial vertexColors true roughness .9 metalness 0.0. To make high quality maybe add two meshes? The requirement "sand near water and grass or rock higher up (vertex colors, a shader, or several materials)". Vertex colors enough. Need receive shadows. Maybe cast shadows too? Island can cast shadow? Set castShadow true. Large geometry.

Could add some rocks and bushes? Not needed but quality. Could add a few rocks on island with primitives? Maybe simple. Palm trees. Maybe add beach? The island mesh colors. Good.

Need palm leaves InstancedMesh. Requirement ALL leaves as ONE InstancedMesh with at least 30 instances. Use 6 palms * 8 leaves =48. Need expose __leaves. Instance matrices updated every frame. Need initial set. In animation loop update all instance matrices every frame. Need perhaps update count. Set instanceMatrix.setUsage(THREE.DynamicDrawUsage). Good.

Need leaf transform base arrays. Use perLeaf data storing palm crown, angle, tilt, phase, speed, scale. Then each frame compute matrix. Could precompute base quaternion? Need sway. Could optimize.

Let's design palm generation.

Data:
interface PalmSpec { x:number; z:number; leanX:number; leanZ:number; height:number; phase:number; }
const palmPositions = [
 {x: 8, z: 4, leanX:0.8, leanZ:0.4},
 {x: -6, z: 8, leanX:-0.6, leanZ:0.5},
 {x: 4, z: -8, leanX:0.4, leanZ:-0.7},
 {x: -9, z: -3, leanX:-0.8, leanZ:-0.4},
 {x: 12, z: -2, leanX:1.0, leanZ:0.0},
 {x: 0, z: 11, leanX:0.2, leanZ:0.8}
];
Need islandHeight at these. Let's check shore radius formula: shoreRadius = 20 + 2.5*sin(angle*3 +0.5)+1.2*sin(angle*5+1.3). At (0,11) angle π/2=1.57: sin(4.71+.5=5.21)= -0.88? 20-2.2+ sin(9.15)*1.2 ~ -0.2 => 17.6. normalized 11/17.6=.625. h=9*(.375)^1.7=.9? Actually .375^1.7=.188*9=1.69 plus noise. Positive. Good. At (12,-2) r=12.2 angle -0.165: shore 20 + 2.5*sin(-0.495+0.5=0.005?) ~0.01 +1.2*sin(-0.825+1.3=.475)=0.55 =>20.56. h=9*(1-.59)^1.7=9*.41^1.7=9*.22=1.98. okay. At (-6,8) r=10, angle 2.214: sin(6.642+.5=7.142)=0.79*2.5=1.98; sin(11.07+1.3=12.37)= -0.07? => shore~21.9. h=9*(.543)^1.7=3.2. Good.

Trunk height maybe 4.5 + variation. Crown y base + 4.5. Leaf origin.

Need trunk mesh with curve points. Use local curve:
const curve = new THREE.CatmullRomCurve3([
 new THREE.Vector3(0,0,0),
 new THREE.Vector3(leanX*0.1,1.6,leanZ*0.1),
 new THREE.Vector3(leanX*0.35,3.2,leanZ*0.35),
 new THREE.Vector3(leanX,4.8,leanZ)
]);
const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.18, 6, false);
But TubeGeometry curve points relative. Mesh at palm base. Material brown. Cast shadow. Need maybe top at leanX,4.8,leanZ. Crown pos = base+(leanX,4.8,leanZ). Some small sphere at top? maybe no, leaves cover.

Need palm group? Could create trunk mesh directly at base position; no group necessary. Expose? Not required. Leaves instanced world. But maybe use group for each palm? not needed. We can still.

Leaves: For each palm, nLeaves=8. Angle around crown = i/n *2π + palm.angle. tilt = 0.25 + variation. scale maybe 0.9-1.15. Leaf local extends +Z. Need matrix. Position crown. rotation q from Euler(tilt, yaw, sway, 'YXZ')? Wait rotating around Y then X? We want first yaw around Y, then tilt down around local X. Euler order 'YXZ' applies? Three Euler order 'YXZ' means rotation matrix = Y * X * Z? Actually Euler order in Three is order of rotations applied? The matrix is made as R = R_y * R_x * R_z? For 'YXZ' yes y first? Hmm. Could use quaternion multiplication to ensure: qYaw (around Y) then qTilt (around X) then qSway (around Z). q = qYaw * qTilt * qSway? For applying tilt in local after yaw, q = qYaw * qTilt. In Three, q.multiplyQuaternions(qYaw, qTilt) gives qYaw * qTilt, so local +Z first tilted then yawed? Actually vector transformed by q = qYaw*qTilt: apply qTilt then qYaw. That is correct: leaf extends +Z; tilt around X (droop), then yaw around Y to radial direction. But if we yaw first then tilt around world X, not desired. Use qTilt first then qYaw. Let's compute:
const qTilt = new Quaternion().setFromAxisAngle(new Vector3(1,0,0), tilt + sway?); 
const qYaw = new Quaternion().setFromAxisAngle(new Vector3(0,1,0), yaw);
const q = qYaw.multiply(qTilt)? qYaw*qTilt. Then vector = qTilt applied then qYaw. Good. Add sway: maybe around X or Z local. We can incorporate tilt with sway. Also maybe twist around leaf z? Need visible sway. Use tilt = baseTilt + sin(t*speed+phase)*0.15. yaw = baseYaw + sin(t*speed*0.7+phase)*0.1. Need matrix update. Use q.setFromEuler maybe but quaternion multiplication.

Need update instance matrices every frame. Could for each leaf:
const sway = Math.sin(elapsed * leaf.speed + leaf.phase) * 0.18;
const tilt = leaf.tilt + sway;
const yaw = leaf.yaw + Math.sin(elapsed * leaf.speed * 0.6 + leaf.phase) * 0.08;
set qTilt from axis X tilt, qYaw from Y yaw, q = qYaw.multiply(qTilt). Maybe rotate around local Z for side? Add qSway? Could simplify. Need use matrix.compose(pos,q,scaleVec). Since leaf scale maybe (1,1,1) but base leaf geometry length 2.6. scale x/y? Use scale maybe 1.1. Set matrix.

Need Matrix4 reused? If reusing same object each leaf and setMatrixAt copies values. Good. Need create temp q etc. Could reuse. But careful qYaw.multiply(qTilt) modifies qYaw. Use q.copy(qYaw).multiply(qTilt). Fine. Need scale vector per leaf. Data.

InstancedMesh construction: leafMesh = new THREE.InstancedMesh(leafGeo, leafMat, totalLeaves). Set castShadow true; receiveShadow true? Instanced leaves. Need matrixAutoUpdate? Doesn't matter. `leafMesh.frustumCulled = false`? Important: instanced mesh bounding sphere computed from geometry only, instances may be outside causing culling incorrectly. Set frustumCulled=false. Expose. Add to scene. Set instanceMatrix DynamicDrawUsage. At init set matrices at t=0 via updateLeafMatrices(0). Then during loop call.

Need all leaves of all palms one InstancedMesh. Good.

Need boat shadows: hull, deck, cabin, mast, sail castShadow. Group maybe castShadow? Meshes individually. `mesh.castShadow = true`. Set boat group as __boat. Need boat within 25 units. Its position radial around 17; drift sin*4 maybe max 20.4. within 25. Good.

Need ocean heightAt JS. Build WAVES. Need define normalized dirs and values. Could use helper normalize:
const rawWaves = [
 { dx:1, dz:0.3, amplitude:0.34, wavelength:22, speed:1.1 },
 ...
];
Normalize dir via length. In shader uniforms use normalized. heightAt uses same WaveData. Need uniform arrays. In ShaderMaterial uniforms:
uWaveDir: { value: WAVES.map(w => new THREE.Vector2(w.dx,w.dz)) }
uWaveParams: { value: WAVES.map(w => new THREE.Vector3(w.amplitude,w.wavelength,w.speed)) }
Need uniform arrays of vec2/vec3. Shader uses `uniform vec2 uWaveDir[NUM_WAVES];`. value array of Vector2 works. For vec3 array array of Vector3. Good.

Need ensure heightAt phase same: phase = (dir dot position) * k + t * speed + i * 0.7. Use same in GLSL. In GLSL loop int i; use float(i)*0.7. JS uses index*0.7. Good. In shader uWaveDir[i] normalized. Need if position.xz. Okay.

Need wave time in shader: uTime updated = elapsed. __ocean.time returns waveTime. Good.

Need wave amplitudes sum .34+.24+.16+.09=.83; crest-to-trough 1.66. Good. Check waves:
Wave directions normalized:
1 (1,0.35), amp .34, wavelength 24, speed 1.0
2 (-0.45,1), amp .24, wavelength 15, speed 1.35
3 (0.8,-0.65), amp .16, wavelength 9.5, speed 1.9
4 (-0.7,-0.35), amp .08, wavelength 5.5, speed 2.6
Normalize. Good.

Ocean geometry size 400x400. But requirement water surface at least 400x400 centered origin. PlaneGeometry(400,400,200,200) after rotate. Center origin. Good. Camera at (35,12,35) sees. Need maybe ocean extends far and fog. Good.

Ocean fragment details:
Need compute world normal. vNormal maybe not normalized? Use normalize.
Compute base water color. Add depth variation from wave height and distance to shore. But island covers center; radial distance to origin. Use `float shallow = smoothstep(32.0, 18.0, length(vXZ));` Actually smoothstep(edge0,edge1,x) returns 0 when x<=edge0? If edge0=32, edge1=18 reversed? GLSL smoothstep expects edge0<edge1; if reversed undefined? Avoid reversed. Use `1.0 - smoothstep(18.0, 34.0, length(vXZ))` gives shallow near origin. Good.
float nearShore = 1.0 - smoothstep(16.0, 34.0, r); // 1 inside 16, 0 beyond 34. But island radius ~20. At r=20, smoothstep(16,34,20)=0.235 => 0.765 shallow. Good. At r=34 0. So shallow water near island.
However at center under island hidden. Fine.
Deep/Shallow colors: deep = (0.02,0.10,0.18) linear? Need colors. Standard colors set in THREE.Color from hex converted? If we set uniform value new THREE.Color(0x0a3d62), color components are sRGB? Three Color with hex in linear? Actually Color stores linear? In recent Three, Color.setHex converts? It may store linear? THREE.ColorManagement enabled; when set hex, converts sRGB to linear? I think Color constructor from hex converts using SRGBToLinear if color management enabled? Unsure. For custom shader we can use. Fine. But if output colorspace included, maybe. Better use Color hex. Tone mapping. Use deepColor 0x0b3a58, shallowColor 0x2fa7a0, skyHorizon 0xcfe7f5, skyZenith 0x6ab7e8, foam 0xe9f4f2, sunColor 0xfff2cf. Should look.

Fragment:
vec3 N = normalize(vNormal);
vec3 V = normalize(cameraPosition - vWorldPosition);
float ndv = clamp(dot(N,V),0.0,1.0);
float fresnel = pow(1.0-ndv, 3.0); maybe mix(0.04,1.0,fresnel) typical. Use float fresnel = 0.04 + 0.96*pow(1.0-ndv,5.0).
vec3 R = reflect(-V,N); float skyY = clamp(R.y,0.0,1.0); vec3 skyRef = mix(uSkyHorizon, uSkyZenith, smoothstep(0.0,0.6,skyY)); Add sun reflect: float sunSpec = pow(max(dot(R,uSunDir),0.0), 220.0) *? Actually specular reflection of sun via reflect. Use `float spec = pow(max(dot(R, uSunDir), 0.0), 400.0);` but for water sparkle. Or half vector. Use both.
vec3 water = mix(uDeep, uShallow, shallow*0.5 + crest*0.2);
water += uSunColor * spec * 1.5.
fresnel mix sky.
Foam:
float crestFoam = smoothstep(0.55, 0.9, vHeight); // height max .83. But positive crest at waves. Sum could >.55. Good.
float shoreFoam = (1.0 - smoothstep(18.0, 24.0, r)) * smoothstep(14.0, 20.0, r)? Hmm at r<14 under island no need. Use ring near 20: `float shoreFoam = smoothstep(17.0, 21.0, r) * (1.0 - smoothstep(23.0, 27.0, r));` This creates foam ring between 17 and 27, but island covers center. Actually foam near shoreline r around 20-23. Use `1.0 - smoothstep(20.0, 26.0, r)` and `smoothstep(12.0, 20.0, r)`? At r=20: first 1, second 1 => foam. At r=15 sand? Could add. But island covers. Better `float shoreFoam = smoothstep(18.0, 21.0, r) * (1.0 - smoothstep(23.0, 30.0, r));` At r=20 high; at r>30 0. But r<18 0. So foam ring. Good. Add procedural foam noise: `float n = 0.5 + 0.5*sin(vXZ.x*1.7 + vXZ.y*2.1 + uTime*2.0) * sin(vXZ.x*2.7 - vXZ.y*1.3 - uTime*1.6);` Use to modulate. Add crest foam with noise. Use foam = clamp(crestFoam + shoreFoam*0.8,0,1) * noise. Need no over foam. 
Could also foam near boat? not needed. 
Fog: compute distance. But vWorldPosition includes waves. Camera uniform. `float fogFactor = smoothstep(uFogNear, uFogFar, distance(cameraPosition, vWorldPosition));` mix to fog color. Need fog color uniform. Set uFogNear/Far.

Need tone mapping chunks. Include at end. But custom uniforms should be linear. Good.

Potential issue: ShaderMaterial with includes <tonemapping_fragment> may require `#include <tonemapping_pars_fragment>`? In Three, tonemapping_pars_fragment defines toneMapping functions; WebGLProgram automatically inserts? For ShaderMaterial, fragment shader contains includes processed. Need include both pars and fragment? Usually material fragments include `#include <tonemapping_pars_fragment>` near top and `#include <tonemapping_fragment>` at end? Let's check Three shader chunks. For MeshStandardMaterial fragment includes tonemapping_pars_fragment near top? In ShaderLib meshphysical fragment, at end `#include <tonemapping_fragment>`, `#include <colorspace_fragment>`. The pars are injected by WebGLProgram? Actually WebGLProgram prepends common uniforms, then shader has #include <tonemapping_pars_fragment>? Let's recall. In ShaderMaterial, if you include `<tonemapping_fragment>`, the chunk is:
#if defined( TONE_MAPPING )
 gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif
It requires toneMapping function defined by `<tonemapping_pars_fragment>`. WebGLProgram may prepend tonemapping_pars? Three's WebGLProgram resolves includes in shader source, but the pars chunk may not be included automatically unless material shader includes it. For built-in shaders, fragment shaders include `#include <tonemapping_pars_fragment>` in ShaderChunk? Let me recall ShaderLib basic fragment:
```
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
...
#include <tonemapping_pars_fragment>
#include <colorspace_pars_fragment>
#include <alphamap_pars_fragment>
...
void main() { ... #include <tonemapping_fragment> #include <colorspace_fragment> ... }
```
Maybe yes. For custom shader we need include `<tonemapping_pars_fragment>` and `<colorspace_pars_fragment>` near top. Or set material.toneMapped false and do manual? Better include pars and chunks. But if renderer toneMapping ACES, defines TONE_MAPPING? WebGLRenderer sets toneMapping define. For custom ShaderMaterial if material.toneMapped true (default), program includes TONE_MAPPING. Need function. Include `#include <tonemapping_pars_fragment>` before main. Also `<colorspace_pars_fragment>`? Need colorspace_fragment uses linearToOutputTexel function defined in colorspace_pars_fragment. Include. Use at top:
```
#include <common>
#include <tonemapping_pars_fragment>
#include <colorspace_pars_fragment>
```
Need ShaderMaterial supports #include. Yes.

But potential GLSL compile issue with `cameraPosition` uniform in ShaderMaterial. Three automatically adds cameraPosition? I think ShaderMaterial vertex/fragment may have `cameraPosition` uniform injected? Actually common uniforms include `cameraPosition` only if shader declares it? In built-in shaders, `cameraPosition` is declared in fragment? Let's recall: Three's WebGLProgram automatically adds uniforms: `uniform mat4 modelMatrix; uniform mat4 modelViewMatrix; ... uniform vec3 cameraPosition;`? For vertex and fragment? It adds `cameraPosition` to fragment? In default ShaderMaterial, built-in uniforms are automatically available? Hmm. Three docs: "ShaderMaterial ... built-in uniforms and attributes are automatically provided: modelMatrix, modelViewMatrix, projectionMatrix, viewMatrix, normalMatrix, cameraPosition, ..." Yes. So can use cameraPosition.

Need sky shader includes tonemapping/colorspace. Or set toneMapped false? Better include. But sky should not be fogged. Use depthWrite false, side BackSide. Render order? Sky sphere at radius 400? If ocean size 400, sky radius 500. Camera inside. Need not be occluded by far ocean? The sky sphere encloses. Because depthWrite false, rendering order maybe? Set material.depthWrite=false, side=BackSide; sky mesh renderOrder=-1? Actually if depthWrite false and depthTest true, it will draw behind? It may be drawn over? With renderOrder -1, drawn first. Good. But if depthTest true, depth buffer empty at start, sky drawn. Then ocean draws over. Fine. Add skyMesh.renderOrder = -1. Material.fog false. Sky material tone mapping? If renderOrder -1, still.

Need maybe distant clouds. Not essential. Could implement in sky shader with procedural clouds from direction coordinates and time? But sky dome static? maybe slow. Keep simple gradient sun.

Need sky sun direction and directional light. Sun direction maybe `const sunDir = new THREE.Vector3(0.55,0.38,-0.45).normalize();` Wait sun visible in sky, camera at (35,12,35) looking at origin; if sunDir is direction from origin to sun, sky sun appears at position sunDir*radius. If sunDir y positive. But if sunDir has z -0.45, from origin sun behind camera? Camera at +x,+z looking origin direction is (-35,-10,-35) from camera. Sun at (0.55,0.38,-0.45)*500 is +x, -z; relative to camera maybe behind? If sun direction from camera? Need visible sun position. Better choose sunDir = normalize(-0.45, 0.5, -0.6)? Camera looking from +x,+z toward origin, view direction (-0.7,-0.2,-0.7). If sun at direction (-0.5,0.5,-0.6), relative camera maybe left? Camera at 35,12,35, sun sphere position (-250,250,-300), direction from camera (-285,238,-335) normalized. This is within view? Camera view direction to origin (-35,-10,-35). Sun ray (-0.6,0.5,-0.7). Dot with view forward: (-0.6*-35 +0.5*-10 + -0.7*-35)/(...) = 21-5+24.5=40.5/(47.5*?) positive. So visible. Good. But directional light position = sunDir*120 = (-54,60,-72). Light from left/behind. Shadows. Good. Need sun visible near top-left maybe. Use sunDir = new THREE.Vector3(-0.5,0.55,-0.55).normalize(); Sun fairly high. Camera view contains? yes.

Sun light target origin. sun.position.copy(sunDir).multiplyScalar(120); target (0,0,0). Set shadow camera. Need light direction from surface to sun = sunDir. For ocean uSunDir. Good.

Sky dome radius 500 but fog far 260. Sky unaffected.

Need maybe add distant horizon gradient via sky. good.

Need renderer tone mapping and output. Need set `renderer.shadowMap.type = THREE.PCFSoftShadowMap`. Use `renderer.setSize(window.innerWidth, window.innerHeight);` append canvas. `renderer.domElement.style.display='block'`; maybe body margin? No HTML. Could set document.body.style.margin='0'; overflow hidden; background. Fine.

Need handle resize. function onResize() { camera.aspect=window.innerWidth/window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(...); renderer.setPixelRatio? Pixel ratio set initial. Resize maybe keep pixel ratio. } Add event.

Need first frame ready. In animation loop, after renderer.render(scene,camera), firstFrame check set __ready true. Need expose scene/camera/renderer before. Also __ocean etc. Need after creation. We can set __ready false initially? Maybe. Set `(window as any).__ready = false;` then after render set true.

Potential strict compile issues:
- No DOM types? TypeScript in browser with DOM lib. window/document available. `window as any`.
- Addon import maybe none except three. Good.
- Need avoid unresolved `THREE.MeshStandardMaterial` etc.
- Use `new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));`. Need types.
- For custom geometry indices: `leafGeometry.setIndex(indices);`.
- `leafGeometry.computeVertexNormals()` for flat. But all vertices plane, normals maybe. Use computeVertexNormals. Good.

Need use ShaderMaterial uniforms typed. `uniforms: { uTime: { value: 0 }, ... }` accepted. Type inference. `ShaderMaterial` uniforms property `Record<string, IUniform>`. Fine.

Potential issue with `THREE.Vector2` arrays in uniform value. Type not strict issue because value any.

Need `renderer.setAnimationLoop((time: number) => { ... });` Three setAnimationLoop callback signature ((time: number) => void) | null? In types maybe `XRFrameRequestCallback`. Type okay. Use `renderer.setAnimationLoop((timeMs: number) => { ... });` But timeMs unused. Could use `_time: number`. Need no noUnused? tsc --strict does not include noUnusedLocals unless tsconfig? Strict doesn't include noUnusedLocals. But avoid unused. Could use clock.getDelta instead of timeMs, but parameter can be named. Use `_time` unused okay no error if noUnused false. But to be safe, use timeMs? We can use for fallback? Use clock. We can omit parameter? Type requires? Function no params accepted? `setAnimationLoop(() => { ... })` works. Use no param. Good.

Need animation update:
- waveTime += delta? THREE.Clock elapsed. Use `const delta = clock.getDelta(); waveTime += delta;` The shader uses waveTime. That is stable. `clock.getDelta` returns time since last call. Use this. Ocean uTime.value = waveTime. __ocean.time returns waveTime. `__ocean.heightAt(x,z,t)` uses WAVES. Need t maybe waveTime. Good.
- Boat position drift uses waveTime.
- Leaves sway uses waveTime.
- Sun static.
- render.

Need boat pitch/roll using wave slope. We need update group rotations. Compute with current yaw. Drift x,z changes. yaw maybe fixed at e.g. Math.PI * 0.65? Let's choose boat faces such that sail visible. Camera at (35,12,35), boat at (12,14). Direction from camera to boat (-23,2,-21). Boat should maybe oriented toward camera/forward? If local +Z forward. To face toward island (-12,-14), yaw = atan2(-12,-14)? For local +Z direction f=(sin yaw, cos yaw). Want f = normalized(-12,-14) = (-0.65,-0.76). yaw = atan2(f.x,f.z)=atan2(-0.65,-0.76)= -2.43 rad (or 3.85). Could set boat stern toward camera. Maybe boat faces island; sail plane visible? Fine. But at start position x=12,z=14, facing origin. Use yaw = atan2(-12,-14) = -2.43. Boat within.
Alternatively fixed yaw = -2.4 + slow drift orientation? Could add slow yaw = -2.4 + sin(waveTime*0.03)*0.2. But pitch/roll. Use yaw = Math.PI + Math.atan2? Need local +Z. Let's define `const chaseYaw = Math.atan2(-boatX, -boatZ)`? If boat faces origin, vector toward origin = (-x,-z). local +Z forward = (sin yaw, cos yaw). So yaw = atan2(-x, -z). At x=12,z=14, atan2(-12,-14) = -2.43. Good. Add slow variation `+0.12*Math.sin(waveTime*0.12)`. But then stays within. Boat y.

Pitch: Compute forward f = (sin(yaw),0,cos(yaw)). Side s = (cos(yaw),0,-sin(yaw))? local +X transformed by yaw: x axis -> (cos yaw,0,-sin yaw). yes.
Sample front/back along f at ±2.0. height difference. pitch = Math.atan2(hBack - hFront, 4.0)? If front higher, hFront>hBack => numerator negative => rotation.x negative. Earlier positive x rotates +Z down. negative x rotates +Z up. So negative pitch raises front. Good.
Roll = Math.atan2(hRight - hLeft, 2.0)? Rotation.z positive rotates +X up. If right higher, roll positive tilts right up. Good.
But in Euler order YXZ? `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Wait Euler order 'YXZ' means rotation around Y, then X, then Z. That should yaw first then pitch/roll? Need local? Three Euler order is applied as intrinsic? Actually Euler angles order defines rotation matrix as R = R_y * R_x * R_z for 'YXZ'? If local pitch/roll after yaw? Let's use quaternion composition: qYaw * qPitch * qRoll. Apply qRoll then qPitch then qYaw? Hmm. We want yaw then pitch around boat local X then roll around local Z maybe. Quaternion q = qYaw * qPitch * qRoll means vector transformed by qRoll first, then qPitch, then qYaw? Actually q = qYaw * qPitch * qRoll, vector v -> qRoll v, then qPitch, then qYaw. That is roll local? Not quite. If yaw applied last, local axes after? Hmm. Common Euler('YXZ') maybe yaw, pitch, roll in local sequence. We'll use Euler to be simpler. Test may not verify exact. It just needs y follows. It may check pitch/roll nonzero. Good.

Need use `boat.rotation.order = 'YXZ'`? Euler constructor has order parameter. Could set `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Does Euler.set accept order? Yes `set(x,y,z,order?)`. In Three types maybe order param. Use `boat.rotation.set(pitch, yaw, roll, 'YXZ');`. Good.

Potential issue: group position y and rotation order. `boat.position.set(boatX, heightAt + 0.32, boatZ);`.

Need boat "Every frame its height follows water: y=heightAt(x,z,time()) plus constant offset". Yes. But group rotation may alter hull. Good.

Need boat within 25 units origin. Our drift: x=12 + Math.sin(waveTime*0.045)*3.5; z=14 + Math.cos(waveTime*0.035)*3.5; radial max maybe sqrt(15.5^2+17.5^2)=23.4? Wait at t where sin=1 x=15.5; cos=-1 z=10.5 radial 18.7. Max could both at positive? sin(ωt)=1 and cos(ω't)=1 not simultaneous maybe but max x=15.5,z=17.5 radial 23.4 within 25. At start x=12,z=14. Good. But at t=0 cos=1 => z=17.5 not 14! We need start at about (12,0,14). Use `z = 14 + Math.sin(waveTime*0.031)*3.5` instead of cos, so at t=0 z=14. x=12 + sin(0)=12. Good. But both sin with different freq. Max x=15.5,z=17.5 radial 23.4. within 25. Good. Use plus maybe negative -3.5 => x=8.5,z=10.5 radial 13.5. Good. So:
const boatX = 12 + Math.sin(waveTime * 0.05) * 3.0;
const boatZ = 14 + Math.sin(waveTime * 0.037 + 0.7?) * 3.0 would start z=14+sin(.7)*3 not 14. Use no phase. Good. At t=0 at 12,14. Both vary. At t maybe x=15,z=17 radial 22.7. Good. Use amplitude 3.0. within 25. Great.

Need boat y offset constant maybe 0.25. __boat.position initially set? At t=0 we can set. Test likely after ready and maybe animation. Need current. Good.

Island height function. Need maybe generate geometry with vertices. Use `const islandGeo = new THREE.PlaneGeometry(52, 52, 80, 80); islandGeo.rotateX(-Math.PI/2);` It produces positions with x and z? PlaneGeometry orientation XY. RotateX(-π/2): y' = z? Let's check. PlaneGeometry vertices (x,y,0). rotateX(-90): y' = y*cos - z*sin = 0? For vector (x,y,0), rotation about X by -90: y' = y cos(-90) - z sin(-90)=0 -0 =0; z' = y sin(-90)+z cos = -y. So plane goes x, z=-y. Good. So x,z plane. Then displace y. Need iterate positions: for each vertex, x=positions[i], z=positions[i+2]; y=islandHeight(x,z); set y. Need colors. After displacement, compute normals. For colors, use height before? Use h. Need maybe store. Then `islandGeo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3)); islandGeo.computeVertexNormals();` Then mesh. Geometry plane size 52; half 26. Island across ~40? Shore radius ~20; plane extends ±26 with underwater. Island above water radius maybe ~20 => 40 across. "about 30 to 50 units across". Good. Peak ~? islandHeight center 9 plus noise perhaps 8? Need 5-15. Good. Ensure island top near center. Add noise:
```
function islandHeight(x,z) {
 const r=Math.hypot(x,z);
 const angle=Math.atan2(z,x);
 const shoreRadius = 20.0 + 2.2*Math.sin(3*angle+0.7)+1.4*Math.sin(5*angle-1.2);
 // dome
 const q = Math.max(0, 1 - r/shoreRadius);
 let h = 9.0 * Math.pow(q, 1.7);
 // ridges
 h += 1.3 * Math.sin(x*0.35+1.0) * Math.cos(z*0.32-0.5) * clamp(q*1.5,0,1);
 h += 0.6 * Math.sin(x*0.75 - z*0.55) * q;
 // underwater slope
 if (r > shoreRadius) h -= (r - shoreRadius) * 0.55;
 else h +=? 
 // flatten beach near shore? maybe h -= 0.2? 
 return h;
}
```
At r=shore, h might noise +/- maybe. At r>shore, negative. Good. At center q=1 h=9+noise~9.5. Peak. Good.

Need colors:
```
const sand = new THREE.Color(0xd6c08a);
const grass = new THREE.Color(0x567c35);
const rock = new THREE.Color(0x6e665b);
const wet = new THREE.Color(0x9f8f64);
function colorForHeight(h, x,z) {
 let c = new THREE.Color();
 if (h < 0.4) c.copy(wetSand)?? etc.
 // blend sand->grass
 const grassT = smoothstep(0.4, 4.5, h) maybe.
 const rockT = smoothstep(6.5, 9.5, h);
 c.copy(sand).lerp(grass, smoothstep(0.3,3.5,h)).lerp(rock, smoothstep(6.0,9.0,h));
 // add noise variation
 const n = 0.94 + 0.06 * Math.sin(x*1.7+z*1.3);
 c.multiplyScalar(n)
}
```
Color multiplyScalar on Color. Need careful with color management. Fine.
But colors attribute should be linear? MeshStandardMaterial vertexColors interprets as linear? In Three, vertex colors may be expected linear? When setting values from Color (which is linear after conversion?) `Color.getRGB` returns linear? Three Color stores linear in recent versions? Actually Color components are linear-sRGB? Since r152 ColorManagement enabled, setHex converts sRGB to linear? Need remember. Color.r/g/b are linear. If `vertexColors`, Three expects linear? likely. So okay. If we multiply. 
For underwater h<0 maybe wet sand dark. Use blend to wet for h<0.2? Add.
```
const wetSand = new THREE.Color(0x9a8759);
const sand = new THREE.Color(0xdfca96);
const grass = new THREE.Color(0x4d7a36);
const darkGrass = ...
const rock = new THREE.Color(0x71675a);
```
Use `c.copy(wetSand).lerp(sand, smoothstep(-0.5,0.5,h))` then lerp grass etc. Good.

Need island receive shadows. `islandMesh.receiveShadow = true; islandMesh.castShadow = true;` For large terrain cast shadow? Self shadow? yes maybe. Shadow map camera. It will cast. Fine.

Need maybe add beach ring? vertex colors. Good.

Need maybe ocean water under island? Island plane covers origin to 26. Ocean plane beneath, z-fighting? Island y >0 mostly; underwater where y negative might intersect ocean surface; okay because island underwater below water. At shoreline y around 0, ocean wave surface ±0.83, so water waves overlap beach. That is realistic. Could set island not receive? It receives shadows.

Need maybe add rocks and vegetation? Palms enough. Maybe add a couple of rocks using instanced? Not required. Could add small boulders for quality: separate meshes on island. But not necessary; more code. However graphics quality matters. Could add rocks: 5 DodecahedronGeometry scaled random, position on island, receive/cast shadows, dark rock material. And maybe a lagoon? But time. We can include a few rocks for visual.

Need maybe add clouds? No. Need maybe tone mapping.

Need all leaves instanced and update matrices. Need ensure `__leaves` is InstancedMesh. Good.

Need maybe expose island as Mesh. `__island = islandMesh`.

Potential issue with sky shader and cameraPosition. If sky sphere radius 500 and camera inside, vWorldPosition is position transformed by modelMatrix. Normalize(vWorldPosition) from origin not camera, but sphere centered origin. Direction from camera should use vWorldPosition - cameraPosition. Good. If camera position inside, for gradient we need direction. Use `vec3 dir = normalize(vWorldPosition - cameraPosition);` Then sky gradient based dir.y. Sun dot. Good. But for a sphere centered at origin radius 500, camera at (35,12,35), directions around. Fine. Could gradient based normalized position from origin instead? Horizon is not exactly. Use camera-based. Good.

Need sun disk visible with sphere segments. Sun dot threshold. Sky sphere radius 500, sunDir direction. `float sunDot = dot(dir, uSunDir);` disk = smoothstep(0.9993,0.9999,sunDot); This is ~0.04 rad? dot 0.9995 angle 1.8°? Actually 0.9995 ~1.8 deg. Good. Sphere segments 32 maybe geometry coarse but fragment continuous. Good. Add glow `pow(max(sunDot,0.0), 200.0)*0.4` etc.
Need gradient:
```
float h = clamp(dir.y, -1.0, 1.0);
vec3 sky = mix(uHorizon, uZenith, smoothstep(-0.05,0.75,h));
float ground = smoothstep(0.0, -0.1, h)? For below horizon maybe darker. Sky dome below horizon? Camera sees maybe. Ocean covers. Use.
vec3 col = sky;
col += uSunColor * (pow(max(sunDot,0.0), 350.0)*2.5 + pow(max(sunDot,0.0), 12.0)*0.08);
col = mix(col, uSunColor, smoothstep(0.9995,0.99995,sunDot)*0.9); maybe.
```
Need sun "visible position": sun disk. Good. Could set sun color white warm. Include tone mapping/colorspace. Sky material `toneMapped: true`. Need maybe no fog. `fog:false`.

Need ocean fragment uses cameraPosition. Good.

Need ocean wave normal. Vertex shader uses position.xz after geometry rotated. ShaderMaterial with PlaneGeometry geometry rotated before. Good. Need ensure modelMatrix identity. normal computed local with y. vNormal = normalize(mat3(modelMatrix)*normal). In modelMatrix, if no rotation, okay. If we later not rotate mesh. Good.

Need `ShaderMaterial` ocean side FrontSide. Plane rotated flat; from above camera, front? PlaneGeometry front side normal +Z originally. After rotateX(-π/2), front side faces +Y? Let's check. PlaneGeometry normal (0,0,1). rotateX(-90): normal (0,1? maybe) -> (0,1,0). Good. Camera above, visible. Good. If using ShaderMaterial vertex sets normal manually, side FrontSide. It will render top. Good.
Need ocean plane at y=0. Good.

Need `depthWrite true`. Good.

Need wave sum in shader includes maybe small horizontal shift? Requirement says heightAt returns vertical displacement your shader applies at undisplaced position. If we use sine only no horizontal shift, exact. Good.

Need maybe ocean heightAt should include phase index offset. yes.

Need wave shader normal calculations should match height field. Good.

Need `uniform float uTime;` and `uniform vec2 uWaveDir[NUM_WAVES];` etc. In GLSL arrays need constant loop. Use `for (int i = 0; i < NUM_WAVES; i++)`. Good.

Need generate uniforms:
```
const WAVES: Wave[] = raw.map...
const oceanUniforms = {
 uTime:{value:0},
 uWaveDir:{value: WAVES.map(w => new THREE.Vector2(w.dx,w.dz))},
 uWaveParams:{value: WAVES.map(w => new THREE.Vector3(w.amplitude,w.wavelength,w.speed))},
 uSunDir:{value: sunDir.clone()},
 ...
};
```
SunDir defined before ocean. Need set. Good.
But uniform arrays need same order.

Potential issue in GLSL `dot(uWaveDir[i], position.xz)` position is vec3. In vertex shader, position includes y=0 before displacement. Good. Use `vec2 p = position.xz;`.
Need vWorldPosition = (modelMatrix * vec4(displaced,1.0)).xyz; But for ocean mesh no rotation; okay. Use `vec4 world = modelMatrix * vec4(displaced, 1.0);`. vNormal = normalize(mat3(modelMatrix) * n). Good. But world includes plane positions. Fragment r=length(vXZ) where vXZ = p. After waves horizontal shift none, matches. Need pass vXZ = p. Good. vHeight = h.

Ocean fragment with fog. Need `uFogColor` set from scene.fog.color. Fog near/far maybe. `scene.fog = new THREE.Fog(0xcfdbe8, 80, 300)`. Need uniform fog color maybe `new THREE.Color(0xcfdbe8)`; if fog color property linear? Use fogColor.value = fog.color.clone? If fog color is Color. Set.
Need custom shader includes fog? `fog: true` not. Manual. Good.

Need update uniform fog if scene fog color? static.

Need renderer pixel ratio. Maybe cap 2 for performance.

Need camera aspect. Set after renderer. `const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 1000);` set position exact, lookAt exactly. `camera.position.set(35,12,35); camera.lookAt(0,2,0);` Good.
Need after lookAt, camera rotation. OrbitControls not used. Good.

Need scene fog. Need background? Sky dome visible. Set scene.background maybe not needed. Sky provides. If sky dome radius 500 and camera inside, all directions. But scene background default black if sky doesn't cover? Sphere covers all. Good.

Need directional light shadow camera covers island and boat:
```
sun.shadow.camera.left = -50; right=50; top=50; bottom=-50; near=0.5; far=250;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.bias = -0.0002;
sun.shadow.normalBias = 0.02;
```
Need intensity maybe 3.0. With ACES exposure 1.15. Hemisphere. Set `sun.position.copy(sunDir).multiplyScalar(90);` target origin. Shadow camera near/far. Direction. Good. For shadow camera at light position? Three DirectionalLight shadow camera positioned at light? It uses light position and target. Orthographic. Good.

Need boat shadow receives? boat meshes cast shadow. Hull maybe receiveShadow true. Good.

Need maybe ocean doesn't cast shadows. no.

Need maybe island casts shadow on water? Ocean ShaderMaterial doesn't receive shadows (custom shader). Ocean won't show island shadow. Fine. Requirement island receives shadows, boat casts shadows. Island receives sun shadows from palms? Yes. Ocean no receive. Good.

Need maybe use `MeshStandardMaterial` for island with `roughness:0.95`. Need vertexColors. `flatShading? false`. Good.

Need maybe add some ambient occlusion? no.

Need possible TypeScript strict errors with `THREE.Color` methods. Color.lerp exists. `smoothstep` helper.

Need implement helper clamp/smoothstep. Avoid name conflict with THREE.MathUtils. Use `THREE.MathUtils.clamp`, `THREE.MathUtils.smoothstep`? Three MathUtils has smoothstep(x,min,max). Could use. But signature? `smoothstep(x, min, max)` returns. Yes. Use custom functions to avoid type. Fine.
```
function clamp(v:number,min:number,max:number): number { return Math.min(max, Math.max(min,v)); }
function smoothstep(edge0:number, edge1:number, x:number): number { const t=clamp((x-edge0)/(edge1-edge0),0,1); return t*t*(3-2*t); }
```
Need no unused.

Need build palms:
```
const palmData: Palm[] = [];
const palmDefs = [...]
for (const def of palmDefs) {
 const baseY = islandHeight(def.x, def.z);
 const leanX = def.leanX; const leanZ = def.leanZ; const trunkHeight = 4.5 + def.variant;
 const curve = new THREE.CatmullRomCurve3([...]);
 const trunkGeo = new THREE.TubeGeometry(curve, 10, 0.18, 6, false);
 const trunkMat = ...
 const trunk = new THREE.Mesh(trunkGeo, trunkMat);
 trunk.position.set(def.x, baseY, def.z);
 trunk.castShadow=true; trunk.receiveShadow=true;
 scene.add(trunk);
 const crown = new THREE.Vector3(def.x+leanX, baseY+trunkHeight, def.z+leanZ);
 // leaves for 8 angles
 for (let i=0;i<8;i++) { leafData.push({ position:crown.clone(), yaw: (i/8)*Math.PI*2 + def.angle, tilt: 0.35+..., phase:..., speed:...}) }
}
```
Need curve top y = trunkHeight; Points scaled:
new Vector3(0,0,0),
new Vector3(leanX*0.08, trunkHeight*0.35, leanZ*0.08),
new Vector3(leanX*0.35, trunkHeight*0.7, leanZ*0.35),
new Vector3(leanX, trunkHeight, leanZ)
But TubeGeometry points local, top = leanX, trunkHeight, leanZ. Crown = base + (leanX, trunkHeight, leanZ). Good.
Need trunk material shared: trunkMat.
Need perhaps palm crown small sphere (coconut) as mesh? Could add one sphere per palm? Not required. Leaves. Maybe add a small Mesh sphere at crown and add scene; no.

Leaf instances count: palmDefs length maybe 7? Let's use 7 palms, leaves per palm 8 => 56. At least 5 palms. Need "at least 5 palm trees on it". 7. Good. Instance 56 >=30. Great.
Palm defs:
1 (8,4,lean 0.8,0.4, height 4.6)
2 (-6,8,lean -0.6,0.5,h4.9)
3 (4,-8,lean 0.5,-0.7,h4.3)
4 (-9,-3,lean -0.8,-0.4,h5.0)
5 (12,-2,lean 1.0,0.2,h4.8)
6 (0,11,lean 0.3,0.9,h4.2)
7 (-4,3,lean -0.4,0.2,h5.2) radius 5, on island. But two palms close maybe okay. Maybe use (13,6) radius 14.3. Check island height. Good.
Need base positions not underwater. islandHeight. Good.

Need leaf geometry. We can create custom:
```
const leafVerts = new Float32Array([
  0,0,0,
  -0.22,0,0.7,
  -0.40,0,1.35,
  -0.15,0,2.0,
  0,0,2.6,
  0.15,0,2.0,
  0.40,0,1.35,
  0.22,0,0.7
]);
const indices = [0,1,2,0,2,3,0,3,4,0,4,5,0,5,6,0,6,7,0,7,1];
const leafGeo = new THREE.BufferGeometry();
leafGeo.setAttribute('position', new THREE.BufferAttribute(leafVerts,3));
leafGeo.setIndex(indices);
leafGeo.computeVertexNormals();
```
Compute normals for planar fan. Triangles all share base. Normals maybe not all up due to winding? Need double side. MeshStandardMaterial DoubleSide. Good. But if winding inconsistent, normals maybe. computeVertexNormals per face; double side. Fine.

Could add slight curve to leaves? It lies flat; tilt droops gives plane. Realistic enough. Could create leaf with slight arc along y? Use positions y = -0.1*(z/2.6)^2? But then double side. Better no.

Need leaf material color green, roughness .65, metalness 0.0, side DoubleSide. Maybe slight emissive? no.

Need update matrices. Use `const dummy = new THREE.Object3D`? But need quaternion. Use Matrix4 compose. Could use Object3D and updateMatrix. But per leaf we need data. Use temp Matrix4, tempQuaternion. Need no allocations each frame? Fine.
```
function updateLeafInstances(t:number) {
 for (let i=0; i<leafData.length; i++) {
  const leaf = leafData[i];
  const sway = Math.sin(t*leaf.speed + leaf.phase) * leaf.swayAmp;
  const yawSway = Math.sin(t*leaf.speed*0.6 + leaf.phase*1.3) * 0.06;
  qTilt.setFromAxisAngle(axisX, leaf.tilt + sway);
  qYaw.setFromAxisAngle(axisY, leaf.yaw + yawSway);
  q.copy(qYaw).multiply(qTilt);
  matrix.compose(leaf.position, q, leaf.scale);
  leaves.setMatrixAt(i, matrix);
 }
 leaves.instanceMatrix.needsUpdate = true;
}
```
Need q.copy(qYaw).multiply(qTilt) if qYaw set. Good. But qYaw is temp quaternion; q.copy(qYaw).multiply(qTilt) yields qYaw*qTilt. Since qTilt first then yaw, good.
Need `leaf.scale` Vector3. Use one per leaf? Could use same scale. In data store scaleX? `scale: new THREE.Vector3(1,1,1)`.
Need data interface:
```
interface LeafInstanceData {
 position: THREE.Vector3;
 yaw: number;
 tilt: number;
 phase: number;
 speed: number;
 swayAmp: number;
 scale: THREE.Vector3;
}
```
Need `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` after construction? Set before. Then set matrices. Good.

Need animate leaf matrices every frame; even if t. Good.

Need maybe trunk sway? Requirement only leaves. Could also sway trunk? not needed.

Need boat group initialization and animation:
Create materials:
hullMat = MeshStandardMaterial({ color: 0xf0e8d8, roughness:0.55, metalness:0.1 });
hullBottomMat = MeshStandardMaterial({color:0x8a2e2a,...}) maybe. Need at least 3 meshes. Use hull ellipsoid with white. Add lower hull ellipsoid? Could be same? Maybe hull mesh and bottom mesh. But at least 3: hull, deck, cabin, mast, sail. Good.

Hull geometry: SphereGeometry(1,32,16); mesh.scale.set(0.9,0.45,2.1); mesh.position.y=0.12. But sphere front/back symmetrical. Add bow? Could add cone at front? Maybe a small bow mesh? But okay.
Deck: BoxGeometry(1.4,0.12,2.8), position y=0.52, z=-0.1, material wood.
Cabin: BoxGeometry(1.1,0.55,1.1), position y=0.85,z=-0.6. Maybe with roof? Add small roof BoxGeometry.
Mast: CylinderGeometry(0.06,0.06,3.0,8), position y=2.0,z=0.6. Material dark.
Sail: custom triangular BufferGeometry. Need positions and normals. Use:
```
const sailGeom = new THREE.BufferGeometry();
sailGeom.setAttribute('position', new THREE.Float32BufferAttribute([
 0, 0.7, 0.6,
 0, 3.3, 0.6,
 0, 0.8, -1.4
],3));
sailGeom.setIndex([0,1,2]);
sailGeom.computeVertexNormals();
```
This sail plane normal maybe x. With DoubleSide. Mesh position? The sail geometry includes mast z=0.6. Put mesh at boat origin. But mast at x=0. We can use vertices with x=0, y etc. The triangle lies in YZ plane; from camera at (35,12,35), boat yaw -2.43 and x=12,z=14, camera sees boat from northwest? The sail plane x=0 maybe visible at angle? Since boat facing origin, sail plane is longitudinal, camera sees side? Camera at +x,+z relative boat; boat forward toward origin (-x,-z), sail plane along forward direction, camera likely sees from rear-side, sail visible. Good.
But if sail plane at x=0 only, triangle has no thickness. MeshStandardMaterial side DoubleSide. castShadow true. Good.
Maybe add boom cylinder horizontal. Not required. Could add. 
Need mast and sail as one? Good.

Boat group position and rotation. Add all. `boat.rotation.order='YXZ'`. Set initial y. Expose.

Potential issue: boat group rotation around yaw, pitch, roll. Hull ellipsoid center y=0.12, deck at .52. Group origin at waterline. HeightAt + 0.25. Hull bottom around y=-.33, okay in water. Good.

Need boat "floating at about (12,0,14)" maybe initial y = heightAt(12,14,0)+0.3. heightAt at t=0 may be nonzero. But about y=0. Requirement says about (12,0,14); if heightAt(12,14,0) maybe 0.2. We can set boat group initial y=heightAt + offset. Tests may expect x/z. Fine.

Need `__boat` group. `boat.position` used. Expose. Good.

Need ocean wave function:
```
function heightAt(x:number,z:number,t:number):number {
 let h=0;
 for (let i=0; i<WAVES.length; i++) {
  const w = WAVES[i];
  const k = 2*Math.PI/w.wavelength;
  const phase = (w.dx*x + w.dz*z)*k + t*w.speed + i*0.7;
  h += w.amplitude * Math.sin(phase);
 }
 return h;
}
```
WAVES normalized. Good. Shader same. Need `time()` returns waveTime. Use closure:
```
const oceanApi = { heightAt, time: () => waveTime };
(window as any).__ocean = oceanApi;
```
But waveTime declared later? Let `let waveTime = 0` before. Need define heightAt function before ocean material? yes. It uses WAVES. Good.

Need wave gradient for boat. Could implement `waveSlopeAt` but use heightAt samples. Good.

Need maybe ocean normals in shader exactly. Need no horizontal shift. Good.

Need update uTime uniform. Need reference `waveTimeUniform`? Could use `oceanMaterial.uniforms.uTime.value = waveTime`. Since uniforms typed maybe `oceanMaterial.uniforms.uTime.value`. TypeScript: ShaderMaterial.uniforms is `{ [uniform: string]: IUniform }`; accessing .uTime.value okay? `IUniform` has value: any. strict fine. Maybe no `noUncheckedIndexedAccess` not in strict. okay.

Need sun direction uniform in ocean. Set before material. `const sunDir = new THREE.Vector3(-0.55,0.55,-0.45).normalize();` Need direction. Good.

Need sky material uniforms. Use `sunDir.clone()`. Sky gradient colors. Use same. Sky material `side: THREE.BackSide`, `depthWrite:false`, `fog:false`. Need `uniforms`. Fragment includes cameraPosition. Need include common. Vertex:
```
varying vec3 vWorldPosition;
void main(){
 vec4 world = modelMatrix * vec4(position,1.0);
 vWorldPosition = world.xyz;
 gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
}
```
Fragment:
```
uniform vec3 uSunDir;
uniform vec3 uZenithColor;
uniform vec3 uHorizonColor;
uniform vec3 uSunColor;
varying vec3 vWorldPosition;
#include <common>
#include <tonemapping_pars_fragment>
#include <colorspace_pars_fragment>
void main(){
 vec3 dir = normalize(vWorldPosition - cameraPosition);
 float h = clamp(dir.y, -1.0, 1.0);
 vec3 sky = mix(uHorizonColor, uZenithColor, smoothstep(-0.05,0.75,h));
 // maybe darken below horizon
 sky = mix(sky * 0.75, sky, smoothstep(-0.25,0.05,h)); // hmm
 float sunDot = max(dot(dir, normalize(uSunDir)),0.0);
 float glow = pow(sunDot, 12.0)*0.10 + pow(sunDot, 200.0)*0.45;
 vec3 col = sky + uSunColor * glow;
 float disk = smoothstep(0.9993,0.99985,sunDot);
 col = mix(col, uSunColor * 2.2, disk);
 gl_FragColor = vec4(col,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Need maybe use `smoothstep` built-in. Good.
Need clamp? GLSL has clamp. Good.
Potential issue with `cameraPosition` when sky sphere huge. Good.

Need ocean fragment similar includes. Use `#include <common>` maybe. `#include <tonemapping_pars_fragment>` and colorspace. Also maybe fog? manual. Good.
Ocean fragment:
```
uniform vec3 uSunDir; uniform vec3 uDeepColor; ...
varying vec3 vWorldPosition; varying vec3 vNormal; varying float vHeight; varying vec2 vXZ;
#define ...
void main(){
 vec3 N=normalize(vNormal);
 vec3 V=normalize(cameraPosition - vWorldPosition);
 float ndv = clamp(dot(N,V),0.0,1.0);
 float fresnel = 0.04 + 0.96*pow(1.0-ndv,5.0);
 vec3 R=reflect(-V,N);
 float skyT=clamp(R.y*0.8+0.1,0.0,1.0);
 vec3 skyRef=mix(uHorizonColor,uZenithColor,smoothstep(0.0,0.7,skyT));
 // sun spec reflection
 float sunRef = pow(max(dot(R, normalize(uSunDir)),0.0), 180.0);
 // direct spec
 vec3 H=normalize(normalize(uSunDir)+V);
 float spec=pow(max(dot(N,H),0.0), 120.0);
 float r=length(vXZ);
 float shallow = 1.0 - smoothstep(16.0,34.0,r); // near island shallow
 vec3 base = mix(uDeepColor,uShallowColor, shallow*0.75);
 base = mix(base, uShallowColor, smoothstep(-0.2,0.9,vHeight)*0.25);
 vec3 col = mix(base, skyRef, fresnel);
 col += uSunColor * (spec*1.2 + sunRef*1.6); maybe.
 float crest = smoothstep(0.45,0.8,vHeight);
 float shore = smoothstep(17.0,20.0,r) * (1.0 - smoothstep(23.0,30.0,r)); // ring
 float foamNoise = 0.5 + 0.5*sin(vXZ.x*2.3 + vXZ.y*1.7 + uTime*2.1)*sin(vXZ.x*1.2 - vXZ.y*2.4 - uTime*1.3);
 float foam = clamp((crest*0.8 + shore*0.65)*foamNoise, 0.0, 1.0);
 col = mix(col, uFoamColor, foam*0.75);
 col = mix(col, uFogColor, smoothstep(uFogNear,uFogFar, distance(cameraPosition,vWorldPosition)));
 gl_FragColor = vec4(col,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Could use `uHorizonColor` and `uZenithColor` for water sky reflection. Need uniforms. Good.
Spec formula: `normalize(uSunDir)` maybe uSunDir already normalized. Use `vec3 L = normalize(uSunDir);`. 
Need `pow` with high exponents maybe. Fine.

Need "deep/shallow color". Yes.

Need "foam near crests or near shore". Yes.

Need "Fresnel reflection of sky". Yes.

Need "specular highlight from sun". Yes.

Need normal from waves. Yes.

Need maybe high-frequency ripples? The vertex normal from only 4 waves may be smooth; fragment spec highlight maybe broad. We can add procedural micro-normal in fragment to improve. But this would not match heightAt? It's shading detail, okay. Add tiny ripple normal:
```
float rippleX = 0.04 * sin(vXZ.x*5.0 + uTime*3.0) + 0.02*sin(vXZ.y*7.0 + uTime*2.0);
...
N = normalize(N + vec3(rippleX, 0.0, rippleZ));
```
But normal in world; okay. Need maybe no. Could improve spec and sparkle. But can introduce mismatch? heightAt still main. Fine. Use small perturb:
```
vec3 N = normalize(vNormal);
float eps = 0.025;
float ripX = sin(vXZ.x*4.1 + uTime*3.2) * 0.035 + sin((vXZ.x+vXZ.y)*7.3 - uTime*2.7)*0.02;
float ripZ = cos(vXZ.y*4.7 + uTime*2.9) * 0.035 + cos((vXZ.x-vXZ.y)*6.1 + uTime*3.1)*0.02;
N = normalize(vec3(N.x + ripX, N.y, N.z + ripZ));
```
But N.y ~1, perturb small. Good. Spec highlights. This isn't height function but shading only. Fine.

Need maybe ocean geometry uses 192 segments. Need vNormal interpolation. Fine.

Need maybe plane geometry huge but camera near. It has 200 segments, resolution 2 units. Good.
Need maybe ocean height at center under island; island covers. fine.

Need island geometry. Need maybe create height attribute? Need set position y. Use `const pos = islandGeo.attributes.position;` Type: `BufferAttribute`. Access `pos.getX(i)`? Use `pos.getX`, getY, getZ. Better:
```
const pos = islandGeo.attributes.position as THREE.BufferAttribute;
for (let i=0;i<pos.count;i++){
 const x=pos.getX(i); const z=pos.getZ(i);
 const y=islandHeight(x,z);
 pos.setY(i,y);
 ...
}
pos.needsUpdate=true;
```
After rotateX, y? yes z from original. `getZ`. Good. Need colors array length count*3. Use `const colors = new Float32Array(pos.count*3);`.
Color calculation:
```
const wet = new THREE.Color(0x8f8158);
const sand = new THREE.Color(0xe0c98f);
const grass = new THREE.Color(0x4f7a34);
const rock = new THREE.Color(0x6b6358);
const c = new THREE.Color();
for... {
 const h = islandHeight(x,z);
 const sandMix = smoothstep(-0.4,0.8,h);
 c.copy(wet).lerp(sand, sandMix);
 const grassMix = smoothstep(0.6,3.8,h);
 c.lerp(grass, grassMix);
 const rockMix = smoothstep(6.2,9.0,h);
 c.lerp(rock, rockMix);
 const shade = 0.88 + 0.12*Math.sin(x*1.7+z*1.3)*Math.cos(x*0.9-z*1.1);
 c.multiplyScalar(shade);
 colors[i*3]=c.r; ...
}
```
But `c.copy(wet).lerp(sand, sandMix)` then `c.lerp(grass, grassMix)` etc. Good.
Need maybe add grass darker variation. Fine.
Set color attribute. `islandGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));`
Compute normals. `islandGeo.computeVertexNormals();`
Mesh StandardMaterial with vertexColors true. But note after compute normals, normals.

Need maybe island under water side no? Fine.

Need rocks maybe:
```
const rockMat = new THREE.MeshStandardMaterial({color:0x6f6a5f, roughness:0.95});
for positions: [(-4, -12), (6,9)] maybe. DodecahedronGeometry(0.8,0); scale. y=islandHeight+0.2. Add. cast/receive. 
```
But on island height positive. Not required. Could add to enhance. But may not interfere. Keep small.

Need maybe use a small sandy beach ring separate? no.

Need maybe boat materials with environment? No env map. But directional/hemisphere enough. Could add a simple fake reflection? Standard materials with roughness. Good.

Need maybe water shader uses scene fog color but sky gradient maybe. Good.

Need need use `renderer.outputColorSpace = THREE.SRGBColorSpace;` Type supports. `renderer.toneMapping = THREE.ACESFilmicToneMapping;`. Good.
Need set `renderer.setClearColor` maybe sky color? With sky dome, no matter. But set 0x9cc7e8. Good.
Need create scene first.

Potential TypeScript strict issues:
- `THREE.Color` has `.lerp`? Yes.
- `Float32Array` setIndex accepts number[]? `setIndex(indices)` yes.
- `BufferGeometry.computeVertexNormals()`.
- `ShaderMaterial` property `fog`? ShaderMaterial has `fog`? Material has fog bool. `new THREE.ShaderMaterial({ ..., fog: false })` accepted. Yes.
- `MeshStandardMaterial` options `vertexColors: true`.
- `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` devicePixelRatio maybe number. good.
- `window.innerWidth` DOM.
- `document.body.style.margin = '0';` style.
- `renderer.domElement.style.width` not needed.
- `document.body.appendChild(renderer.domElement);`

Need maybe `renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;` okay.

Need maybe `sun.shadow.camera` type? DirectionalLightShadow camera OrthographicCamera. `sun.shadow.camera.left = -60` etc. Type okay. `sun.shadow.camera.updateProjectionMatrix()`? Need after changing. Do it. Good.
- `sun.shadow.mapSize.set(2048,2048)`.
- `sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02;` types.
- Need `scene.add(sun.target)`? DirectionalLight target is Object3D not necessarily added; but for matrix, add. `sun.target.position.set(0,0,0); scene.add(sun.target);`
- `sun.position.copy(sunDir).multiplyScalar(120)`.

Need sky mesh with SphereGeometry(500,32,16). It will be visible. But camera far plane 1000, so sky at radius 500 visible. Ocean extends 400, okay. Use far 1000. Sky radius maybe 450? Camera at 49 distance origin, radius 500 encloses. good.
Need sun direction maybe negative x,z. Good.

Need maybe no external assets. okay.

Now we must produce only code block. But before final, ensure code complete. Let's draft fully.

Need choose exact order:
1 imports.
2 helper functions/types.
3 WAVES, wave functions.
4 renderer setup, scene, camera.
5 sky.
6 lights.
7 ocean.
8 island.
9 palms/leaves.
10 boat.
11 expose.
12 animation loop.
13 resize.

Need `waveTime` declared before ocean API? yes.

Potential issue: `window as any` assignments after `const oceanApi`. Need `__ready` set false early. Could after renderer. Fine.

Need first frame ready after render: `if (!ready) { ready = true; (window as any).__ready = true; }`.

Potential issue: `__ready` initial false, test expects after first frame. Good.

Need `__ocean.time()` returns waveTime. But if first frame not rendered, waveTime maybe 0. Fine.

Need shader wave uniforms. Need ensure `uWaveDir` arrays use normalized dirs. In rawWaves map:
```
interface Wave { dx:number; dz:number; amplitude:number; wavelength:number; speed:number; }
const WAVES: Wave[] = raw.map(w => { const len=Math.hypot(w.dx,w.dz); return {...w, dx:w.dx/len, dz:w.dz/len};});
```
Need raw with proper. Type:
```
const rawWaves: Wave[] = [...]
```
Wave dx dz included. Good.
`Math.hypot`.

Shader NUM_WAVES maybe use constant string `const NUM_WAVES = WAVES.length;` In GLSL:
```
#define NUM_WAVES 4
```
Need value in template? If WAVES length fixed 4. Use `const NUM_WAVES = WAVES.length;` then template string `${NUM_WAVES}`. But GLSL loop condition uses constant. `for (int i = 0; i < ${NUM_WAVES}; i++)`. Since string interpolation gives "4". Good. But TypeScript template. Fine. Or just #define 4. Since WAVES length 4. Could hardcode. Better generate:
```
const waveCount = WAVES.length;
const oceanVertexShader = `
#define NUM_WAVES ${waveCount}
...
`;
```
Need no issue.

Need define uniforms arrays with WAVES. For shader arrays uniform length fixed. If length mismatch no. Good.

Ocean material vertex shader:
```
uniform float uTime;
uniform vec2 uWaveDir[NUM_WAVES];
uniform vec3 uWaveParams[NUM_WAVES];
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vHeight;
varying vec2 vXZ;
void main() {
 vec2 p = position.xz;
 float h = 0.0;
 vec2 grad = vec2(0.0);
 for (int i = 0; i < NUM_WAVES; i++) {
   float k = 6.28318530718 / uWaveParams[i].y;
   float phase = dot(uWaveDir[i], p) * k + uTime * uWaveParams[i].z + float(i) * 0.7;
   float s = sin(phase);
   float c = cos(phase);
   float a = uWaveParams[i].x;
   h += a * s;
   grad += a * k * uWaveDir[i] * c;
 }
 vec3 displaced = vec3(position.x, position.y + h, position.z);
 vec3 n = normalize(vec3(-grad.x, 1.0, -grad.y));
 vec4 world = modelMatrix * vec4(displaced, 1.0);
 vWorldPosition = world.xyz;
 vNormal = normalize(mat3(modelMatrix) * n);
 vHeight = h;
 vXZ = p;
 gl_Position = projectionMatrix * viewMatrix * world;
}
```
Wait gl_Position should be projectionMatrix * viewMatrix * world, not modelView. Since world already modelMatrix. Good. Or use projectionMatrix * modelViewMatrix * displaced. Both. Use `projectionMatrix * viewMatrix * world`. Good.
But `modelMatrix` and `viewMatrix` available. Good.
`position.y` is 0. `displaced = vec3(position.x, position.y + h, position.z)`. Good.

Potential issue: PlaneGeometry rotated then position y=0. yes.
Normal transform with modelMatrix mat3. If plane geometry rotated before, no mesh rotation. Good.

Fragment:
```
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uHorizonColor;
uniform vec3 uZenithColor;
uniform vec3 uFoamColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying ...
#include <common>
#include <tonemapping_pars_fragment>
#include <colorspace_pars_fragment>
void main() { ... }
```
Need `#include` after varying? Common includes maybe defines. Fine.
Use `distance(cameraPosition, vWorldPosition)`; cameraPosition vec3. Good.
Need `vec3 L = normalize(uSunDir);`. 
Potential issue: `smoothstep` reversed? For shallow `float shallow = 1.0 - smoothstep(16.0, 34.0, r);` okay. For foam ring `float shoreFoam = smoothstep(17.0, 20.0, r) * (1.0 - smoothstep(23.0, 30.0, r));` At r 17 0, at 20 1, at 23 1, at 30 0. good.
Crest: vHeight max ~0.83, so smoothstep(0.45,0.8,vHeight) works. But negative trough no foam. good.
Foam noise:
```
float foamNoise = 0.55 + 0.45 * sin(vXZ.x * 2.3 + vXZ.y * 1.7 + uTime * 2.1) * sin(vXZ.x * 1.4 - vXZ.y * 2.7 - uTime * 1.6);
float foam = clamp((crest*0.85 + shoreFoam*0.55) * foamNoise, 0.0, 1.0);
```
At crest, foam. good.
Need maybe shallow color base. `vec3 base = mix(uDeepColor, uShallowColor, shallow * 0.65); base = mix(base, uShallowColor, smoothstep(0.1, 0.8, vHeight)*0.15);` Good.

Spec:
```
float spec = pow(max(dot(N,H),0.0), 140.0);
float sunRef = pow(max(dot(R,L),0.0), 260.0);
col += uSunColor * (spec*1.4 + sunRef*1.2);
```
Need maybe water reflection sky. `vec3 R = reflect(-V,N);`
Fresnel = `0.04 + 0.96*pow(1.0-clamp(dot(N,V),0.0,1.0),5.0)`. For grazing, high reflection. Good.
Need maybe deep/shallow. Good.

Sky shader should use `#include <tonemapping_pars_fragment>` etc. Need maybe renderer toneMappingExposure. Good.

Need sky visible sun position. We set sunDir. Directional light matches. Good.

Potential issue: the SkyShader `cameraPosition` not defined? In ShaderMaterial three automatic. Good.

Need maybe sky material depthTest false? If depthTest false, sky could render over? With renderOrder -1 and depthWrite false, depthTest true default. Fine. Use `depthWrite:false`, `depthTest:true`, side BackSide. Maybe set `skyMesh.frustumCulled=false`. Good.

Need maybe scene.fog color. Use `new THREE.Fog(0xc8d8e2, 70, 260);`. Ocean uses fog. Sky no. Standard boat/island fog.
Need horizon color maybe 0xbcd6e6; zenith 0x5c9fdb. Sun color 0xffefc9. Use. Tone mapping. Good.

Need maybe sun intensity. `sun` DirectionalLight color 0xfff2d0, intensity 3.2. Hemisphere light sky 0xbfd9ff, ground 0x6b5a3a, intensity 0.7. Ambient maybe 0.15? Hemisphere enough. Add AmbientLight? Requirement "hemisphere or ambient fill". We add hemisphere. Good.

Need maybe boat receives shadow? yes.

Need maybe island material uses `vertexColors: true`, but if colors are set as Float32BufferAttribute. Good.

Need `islandMesh.castShadow = true; islandMesh.receiveShadow = true;` Large island casts shadows. Good.

Need palm trunk cast shadow, receive. Leaves cast shadow? Requirement only boat casts shadows; leaves can cast. InstancedMesh.castShadow=true. Good. Could be expensive but fine. shadow map 2048. Leaves 56 instances. Good.

Need maybe leaf matrices initial update before render. Use updateLeafInstances(0). Good.
Need maybe `leaves.instanceMatrix.needsUpdate = true` every frame. Good.
Need maybe `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` after construction. Good.

Need maybe set `leaves.count = leafData.length`? InstancedMesh constructor count = total. Good. `leafData.length` maybe 56. We create after data built. Need build leafData before instanced mesh. yes.

Need create leaves material before. Good.

Need add leaves to scene. Expose.

Potential issue: All leaves in one InstancedMesh; trunk meshes separate. good.

Need boat construction with group. Need maybe hull ellipsoid; using SphereGeometry has 32x16. The hull is one mesh. Add deck, cabin, mast, sail. At least 3. Good. Meshes castShadow.
Need boat group itself castShadow? Not necessary. But maybe `boat.traverse(obj => { if (obj instanceof THREE.Mesh) obj.castShadow=true; })` after adding. Need strict with instanceof. Fine.
Need maybe boat group receive shadows? mesh.receiveShadow = true maybe. Hull. Good.

Need create boat materials. Use `roughness`.
Hull: white, metalness .1, roughness .35. Maybe realistic. Deck wood color 0x6b4a2f. Cabin white. Mast dark 0x4a3320. Sail off-white 0xf7f2dd. Add boom? maybe. 
Could add a flag? no.

Need maybe boat local hull orientation: local +Z forward. Sphere scaled z=2.1. Cabin at z=-0.6 (behind mast). Mast at z=0.5. Sail extends from mast z=0.6 to -1.4 (behind). Actually sail triangle vertices: (0,0.7,0.6), (0,3.2,0.6), (0,0.7,-1.3). This is triangle with vertical mast edge at z=.6? Wait triangle vertices A=(0,0.7,0.6), B=(0,3.2,0.6), C=(0,0.7,-1.3). It is right triangle with vertical edge AB at z=.6, bottom horizontal AC to z=-1.3. But sail should be triangular between mast top and boom at bottom extending behind. That triangle has two vertices at mast (bottom and top) and one at boom aft? Actually a sail triangle has three points: mast top, mast bottom, boom aft. Here A bottom mast at z=.6, B top mast at z=.6, C bottom aft at z=-1.3. That is triangular sail. Good. But area only lower? It's a triangle with top at mast, bottom spans aft; typical. Good. It casts shadow. It will look like sail. Maybe need not have mast bottom at .7. Good. Material DoubleSide.
Need maybe boat group rotation yaw = maybe -2.43. local +Z forward toward origin? At boat (12,14), vector to origin (-12,-14). local +Z after yaw f=(sin(-2.43)=-0.65, cos=-0.77), yes. Good. Sail plane along z, visible. Good.
Need if boat is facing origin, hull bow at local +Z. Good.

Need compute yaw each frame with drift. Use target origin maybe. `const yaw = Math.atan2(-boatX, -boatZ) + Math.sin(waveTime * 0.08) * 0.08;` Slight. At t=0 yaw = atan2(-12,-14)= -2.43. Good.
Then f=(sin(yaw), cos(yaw)). Use. Sample heights at ±1.8 along f. side=(cos yaw, -sin yaw). sample ±1.0. 
pitch = Math.atan2(hBack - hFront, 3.6) * 0.8? Need pitch maybe enough. Height diff across 3.6 can be ~0.5, pitch 0.14 rad. Multiply maybe 1.0. Good.
roll = Math.atan2(hRight - hLeft, 2.0) maybe 0.1. Good.
Set boat.position, boat.rotation.
Need group origin at waterline, height plus .25. Add small bob? Wave height already. Constant offset 0.3. Good.
Need "pitch and roll follow wave slope (sample heightAt in front, behind, beside hull)". yes.

Need maybe boat should stay within 25 units origin. x,z drift amplitudes 3.0 so max ~23.4. Fine.
Need also at about (12,0,14): At t=0 x=12,z=14, y wave height + .3; rotation yaw etc. Good.

Need `__boat` group expose.

Need maybe `__island` as Mesh. Good.

Need need `__leaves` as InstancedMesh. good.

Need perhaps `__ocean` object with heightAt and time. The API object should include functions. Good.

Need maybe "time() returns wave time in seconds that the shader uses right now". Our waveTime incremented via clock delta; shader uniform same. Good.

Need maybe after ready, `__ready=true`. Good.

Potential issues with `THREE.Clock`: after creating renderer and setAnimationLoop, clock starts at first getDelta. At first loop, delta maybe small. waveTime maybe 0.01. __ready after render. Good.

Need maybe initial `waveTime = 0`, `const clock = new THREE.Clock();` Then setAnimationLoop. Good.
Need maybe `clock.getDelta()` returns 0 on first. Good.

Need maybe renderer.setAnimationLoop callback no params. According to types, `setAnimationLoop(callback: XRFrameRequestCallback | null): void;` XRFrameRequestCallback `(time: DOMHighResTimeStamp, frame: XRFrame) => void`. A zero-arg function is assignable? In TS, functions with fewer params assignable. Yes. Or use `() => {}`. Fine.

Need maybe use `setAnimationLoop` not requestAnimationFrame. Good.

Need maybe first frame rendered, setReady. Fine.

Need resize handler. Set camera.aspect and renderer.setSize. Could also set pixel ratio. Fine.
Need set body margin/overflow. Use:
```
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#87b7da';
```
No other HTML. Appended canvas. Good.

Need maybe renderer canvas fit. `renderer.domElement.style.display='block';`. `renderer.domElement.style.width='100%'?` renderer.setSize sets width/height attributes and CSS size. Good.

Need maybe antialias true and high-performance. Good.

Need maybe `renderer.setClearColor(0x89b6dc, 1);` Actually sky dome. Fine.

Need maybe `scene.background = new THREE.Color(0x8fc6e8);`? If sky dome covers, no. But if custom sky sphere at radius 500 and camera far 1000, background not seen. Could set anyway. Good.

Need maybe light shadow camera covers island and boat. Island spans 52, boat at 12,14. Sun shadow camera left/right -60 top/bottom 60, near 0.5 far 260. With light position 120*dir maybe (-66,66,-54). Shadow camera looking at origin. Orthographic covers. Good. Need set `sun.shadow.camera.updateProjectionMatrix()`.
Need maybe `sun.shadow.camera.near = 1; far=300;`. Good.

Potential issue: DirectionalLight shadow camera orientation: target at origin. Light position around (-66,66,-54). Camera covers. Good.

Need maybe castShadow for leaves and boat. Good.

Need maybe "small boat rocking on an ocean next to a tropical island." Good.

Now compile details. Let's write code with types.

```
import * as THREE from 'three';

type Wave = { dx:number; dz:number; amplitude:number; wavelength:number; speed:number; };
const rawWaves: Wave[] = [...]
const WAVES: Wave[] = rawWaves.map(w => { const inv=1/Math.hypot(w.dx,w.dz); return {dx:w.dx*inv, dz:w.dz*inv, amplitude:w.amplitude, wavelength:w.wavelength, speed:w.speed}; });
const waveCount = WAVES.length;
let waveTime = 0;
function heightAt(x:number,z:number,t:number):number {
 let h=0;
 for (let i=0;i<WAVES.length;i++){
  const w = WAVES[i]!; // strict? noUncheckedIndexedAccess not strict, but `WAVES[i]` type Wave. With strict, no noUnchecked. Could use `const w = WAVES[i];` fine. If noUnchecked disabled, type Wave. Fine.
  const k = Math.PI*2/w.wavelength;
  h += w.amplitude * Math.sin((w.dx*x + w.dz*z)*k + t*w.speed + i*0.7);
 }
 return h;
}
```
Need avoid `WAVES[i]!` because no need. But strict with noUnchecked? not. Could use `!` safe. Use `const w = WAVES[i];` if no noUnchecked. Fine. Use `!` safe.

Need helper clamp/smoothstep:
```
function clamp01(v:number):number { return Math.max(0, Math.min(1, v)); }
function smoothstep(edge0:number, edge1:number, x:number):number {
 const t = clamp01((x-edge0)/(edge1-edge0));
 return t*t*(3-2*t);
}
```
If edge1=edge0? none. Good.

Need islandHeight function uses smoothstep? no.

Need create renderer:
```
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#7db0d4';
document.body.appendChild(renderer.domElement);
```
Need `powerPreference` accepted in WebGLRendererParameters. yes.

Scene:
```
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8bb7dd);
const fogColor = new THREE.Color(0xc7d9e5);
scene.fog = new THREE.Fog(fogColor, 75, 280);
```
THREE.Fog constructor accepts color as Color? `new THREE.Fog(color: ColorRepresentation, near?, far?)`. Color accepted? likely `ColorRepresentation` includes Color. Good. Or `scene.fog = new THREE.Fog(0xc7d9e5, 75, 280); const fogColor = scene.fog.color;` But fog color used ocean uniform. Simpler:
```
const fogColor = new THREE.Color(0xc7d9e5);
scene.fog = new THREE.Fog(fogColor.clone(), 75, 280);
```
Fog accepts Color. Good.

Camera:
```
const camera = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.1, 1000);
camera.position.set(35,12,35);
camera.lookAt(0,2,0);
```
Need exact. Good.

Sun dir:
```
const sunDir = new THREE.Vector3(-0.55,0.55,-0.45).normalize();
```
Need maybe visible. Good.

Sky:
```
const skyUniforms = {
 uSunDir: { value: sunDir.clone() },
 uZenithColor: { value: new THREE.Color(0x4f93d0) },
 uHorizonColor: { value: new THREE.Color(0xc6e0ef) },
 uSunColor: { value: new THREE.Color(0xfff1cf) }
};
const skyMaterial = new THREE.ShaderMaterial({...});
```
Need `uniforms` values. ShaderMaterial parameter `side: THREE.BackSide`, `depthWrite:false`, `fog:false`, `toneMapped:true`. Does ShaderMaterial have `toneMapped`? Material has. Good. Add mesh sphere. `const sky = new THREE.Mesh(new THREE.SphereGeometry(480,48,24), skyMaterial); sky.renderOrder = -10; sky.frustumCulled=false; scene.add(sky);` Radius 480. Camera far 1000. ocean 400. Good. Should sky radius larger than ocean corners distance camera? Camera at 49 from origin; ocean corner at (200,0,200), distance camera ~252. Sky radius 480 from origin; camera within. Ray to ocean corner still inside sky. Sky surface at 480. Since ocean at 200, inside. Good. Far plane 1000. Fine.

Maybe use radius 500. Good.

Sky fragment uses `vWorldPosition` world. `dir = normalize(vWorldPosition - cameraPosition)`. Good.

Sun light:
```
const sun = new THREE.DirectionalLight(0xfff2d6, 3.0);
sun.position.copy(sunDir).multiplyScalar(120);
sun.target.position.set(0,0,0);
scene.add(sun.target);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-60; right=60; top=60; bottom=-60; near=1; far=260;
sun.shadow.bias=-0.0004;
sun.shadow.normalBias=0.025;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
```
Need shadow map size <=2048. yes.
Hemisphere:
```
const hemi = new THREE.HemisphereLight(0xbcd7ff, 0x66553d, 0.8);
scene.add(hemi);
```
Maybe ambient:
```
scene.add(new THREE.AmbientLight(0x9fb9d5, 0.15));
```
Optional. Hemisphere enough. Add to fill. Good.

Ocean uniforms and material. Need `uniform` array values. Use new Vector2 etc. Set:
```
const oceanUniforms = {
 uTime:{value:0},
 uWaveDir:{value: WAVES.map(w=>new THREE.Vector2(w.dx,w.dz))},
 uWaveParams:{value: WAVES.map(w=>new THREE.Vector3(w.amplitude,w.wavelength,w.speed))},
 uSunDir:{value:sunDir.clone()},
 uDeepColor:{value:new THREE.Color(0x06344f)}, 
 uShallowColor:{value:new THREE.Color(0x2ba99b)},
 uHorizonColor:{value:new THREE.Color(0xc0ddeb)},
 uZenithColor:{value:new THREE.Color(0x5e9dcc)},
 uFoamColor:{value:new THREE.Color(0xe8f4f0)},
 uFogColor:{value:fogColor.clone()},
 uFogNear:{value:75},
 uFogFar:{value:280}
};
```
Wait scene fog near/far same. Good.
Need sun color maybe `uSunColor` for ocean spec. Add uniform `uSunColor:{value:new THREE.Color(0xfff3d4)}`. Good.
Ocean shader fragment uses uSunColor. yes.

Ocean geometry:
```
const oceanGeo = new THREE.PlaneGeometry(400,400,200,200);
oceanGeo.rotateX(-Math.PI/2);
const oceanMat = new THREE.ShaderMaterial({...});
const ocean = new THREE.Mesh(oceanGeo, oceanMat);
ocean.frustumCulled = false? Plane at origin. Could keep true. But if wave displacement may exceed bounding? not. Keep.
scene.add(ocean);
```
Need wave shader with `#define NUM_WAVES ${waveCount}`. Good.
Need `oceanMat` uniforms. Need vertexShader string. Use `const oceanVertexShader = ...`; good.
Need fragment string. Include `#include <common>` maybe after uniforms. Need `#include <tonemapping_pars_fragment>` etc. 
Need in fragment use `#define NUM_WAVES`? Not needed. Vertex only.

Potential problem: ShaderMaterial vertex shader uses custom `uniform vec2 uWaveDir[NUM_WAVES];` and `uniform vec3 uWaveParams[NUM_WAVES];`. Three uniform arrays of Vector2/Vector3. Good.
Need uniform `uSunDir` normalized in fragment.

Need fragment includes `#include <common>` but common defines `PI` etc. no issue. Need no naming collision. Good.

Need islandHeight function before island. Define after utils. Good.

Island:
```
const islandGeo = new THREE.PlaneGeometry(52,52,80,80);
islandGeo.rotateX(-Math.PI/2);
const islandPos = islandGeo.attributes.position as THREE.BufferAttribute;
const islandColors = new Float32Array(islandPos.count * 3);
const wetSand = new THREE.Color(0x9c8a5d);
...
const tmpColor = new THREE.Color();
for (...) { const x=islandPos.getX(i); const z=islandPos.getZ(i); const h=islandHeight(x,z); islandPos.setY(i,h); ... }
islandPos.needsUpdate=true;
islandGeo.setAttribute('color', new THREE.BufferAttribute(islandColors,3));
islandGeo.computeVertexNormals();
const islandMat = new THREE.MeshStandardMaterial({ vertexColors:true, roughness:0.95, metalness:0.0 });
const island = new THREE.Mesh(islandGeo, islandMat);
island.castShadow=true; island.receiveShadow=true;
scene.add(island);
```
Need compute colors with `sandMix = smoothstep(-0.5,0.6,h)` etc. If h underwater negative, wet. Good.
Maybe add vertical side? Plane only top. Underwater edges. Fine.

Rocks:
```
const rockMat = new THREE.MeshStandardMaterial({ color:0x70685c, roughness:0.9, metalness:0.0 });
const rockDefs = [{x:-3,z:-11,s:1.0}, ...];
for (...) { const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(def.s,0), rockMat); const y=islandHeight(def.x,def.z)+def.s*0.3; rock.position.set(def.x,y,def.z); rock.scale.set(1,0.65,0.8); rock.castShadow=true; rock.receiveShadow=true; scene.add(rock);}
```
Need ensure on island and height positive. use positions: (-3,-11) radius 11.4; (6,10) radius 11.7; (-10,5) radius 11.2; (9,-7) radius 11.4; (2,6) radius 6.3. Good. rock.
Could add not necessary. Fine.

Palms. Need define `interface PalmDef`. Build trunk. Then leafData.
```
const trunkMat = new THREE.MeshStandardMaterial({ color:0x75512f, roughness:0.9, metalness:0.0 });
const palmDefs = [...]
const leafData: LeafInstanceData[] = [];
for (let p=0;p<palmDefs.length;p++){
 const def=...
 const baseY=islandHeight(def.x,def.z);
 const trunkHeight=def.height;
 const curve = new THREE.CatmullRomCurve3([...]);
 const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.18, 6, false);
 const trunk = new THREE.Mesh(trunkGeo, trunkMat);
 trunk.position.set(def.x, baseY, def.z);
 trunk.castShadow=true; trunk.receiveShadow=true;
 scene.add(trunk);
 const crown = new THREE.Vector3(def.x+def.leanX, baseY+trunkHeight, def.z+def.leanZ);
 for (let i=0;i<8;i++){
  const yaw = (i/8)*Math.PI*2 + def.phase;
  leafData.push({position:crown.clone(), yaw, tilt:0.28 + ((i*37+p*13)%20)/100*0.5, phase: def.phase + i*0.83, speed: 1.2 + (i%3)*0.15, swayAmp:0.16 + (p%3)*0.03, scale: new THREE.Vector3(0.9 + (i%4)*0.07,1,0.9 + (i%3)*0.08)});
 }
}
```
Need trunk curve uses `trunkHeight` not def.height? define:
```
const curve = new THREE.CatmullRomCurve3([
 new THREE.Vector3(0,0,0),
 new THREE.Vector3(def.leanX*0.08, trunkHeight*0.35, def.leanZ*0.08),
 new THREE.Vector3(def.leanX*0.36, trunkHeight*0.7, def.leanZ*0.36),
 new THREE.Vector3(def.leanX, trunkHeight, def.leanZ)
]);
```
Good.

Need leaf geometry before instanced. But leafData built before instanced. Fine.
Leaf material:
```
const leafGeo = new THREE.BufferGeometry();
const leafPositions = new Float32Array([...]);
leafGeo.setAttribute('position', new THREE.BufferAttribute(leafPositions,3));
leafGeo.setIndex([...]);
leafGeo.computeVertexNormals();
const leafMat = new THREE.MeshStandardMaterial({ color:0x3f8c38, roughness:0.7, metalness:0.0, side:THREE.DoubleSide });
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled=false;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(leaves);
```
Need updateLeafInstances function after leaves created. But function uses leafData and leaves. Define after leaves. Call after. Good.
Need `leafData.length >=30`; 7 palms *8=56. Good.

UpdateLeafInstances:
```
const tempMatrix = new THREE.Matrix4();
const tempQ = new THREE.Quaternion();
const tempQTilt = new THREE.Quaternion();
const tempQYaw = new THREE.Quaternion();
const axisX = new THREE.Vector3(1,0,0);
const axisY = new THREE.Vector3(0,1,0);
const tempScale? leaf.scale.
function updateLeafInstances(t:number):void {
 for (let i=0;i<leafData.length;i++){
  const leaf = leafData[i]!;
  const sway = Math.sin(t*leaf.speed + leaf.phase) * leaf.swayAmp;
  const yawSway = Math.sin(t*leaf.speed*0.65 + leaf.phase*1.7) * 0.05;
  tempQTilt.setFromAxisAngle(axisX, leaf.tilt + sway);
  tempQYaw.setFromAxisAngle(axisY, leaf.yaw + yawSway);
  tempQ.copy(tempQYaw).multiply(tempQTilt);
  tempMatrix.compose(leaf.position, tempQ, leaf.scale);
  leaves.setMatrixAt(i, tempMatrix);
 }
 leaves.instanceMatrix.needsUpdate = true;
}
```
Need `leaves` defined before. Function can reference const declared later? Function declaration hoisted but executes later. In TS, referencing const before declaration inside function body is okay if function called after declaration. Fine. But code order: define function after leaves simpler.
Need scale vector used. Good.
Need `tempQTilt.setFromAxisAngle` expects Vector3. axisX. Good.
Need quaternion multiplication: `tempQ.copy(tempQYaw).multiply(tempQTilt)` yields qYaw*qTilt. good.

Initial update `updateLeafInstances(0);`.

Potential issue with leaf matrix: local leaf geometry extends along +Z and y=0. Tilt positive around X makes +Z droop down? earlier yes. Good.
Yaw around Y rotates radial. Good.

Need maybe leaves crown at top. Good.

Boat. Let's write.
```
const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
const hullMat = new THREE.MeshStandardMaterial({ color:0xf2ead8, roughness:0.35, metalness:0.08 });
const deckMat = new THREE.MeshStandardMaterial({ color:0x7b5130, roughness:0.75 });
const cabinMat = new THREE.MeshStandardMaterial({ color:0xf5f2e8, roughness:0.5 });
const mastMat = new THREE.MeshStandardMaterial({ color:0x4b3623, roughness:0.8 });
const sailMat = new THREE.MeshStandardMaterial({ color:0xf6f0d4, roughness:0.6, side:THREE.DoubleSide });
const hull = new THREE.Mesh(new THREE.SphereGeometry(1,32,16), hullMat);
hull.scale.set(0.95,0.48,2.1);
hull.position.y=0.12;
boat.add(hull);
const deck = new THREE.Mesh(new THREE.BoxGeometry(1.45,0.12,2.9), deckMat);
deck.position.set(0,0.5,-0.05);
boat.add(deck);
const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.05,0.55,1.1), cabinMat);
cabin.position.set(0,0.82,-0.55);
boat.add(cabin);
const roof = new THREE.Mesh(new THREE.BoxGeometry(1.2,0.08,1.25), deckMat);
roof.position.set(0,1.12,-0.55);
boat.add(roof);
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.06,0.07,3.1,8), mastMat);
mast.position.set(0,1.75,0.5);
boat.add(mast);
const sailGeo = new THREE.BufferGeometry();
sailGeo.setAttribute('position', new THREE.Float32BufferAttribute([
  0,0.65,0.5,
  0,3.15,0.5,
  0,0.75,-1.45
],3));
sailGeo.setIndex([0,1,2]);
sailGeo.computeVertexNormals();
const sail = new THREE.Mesh(sailGeo, sailMat);
boat.add(sail);
boat.traverse(obj => { if (obj instanceof THREE.Mesh) { obj.castShadow=true; obj.receiveShadow=true; } });
scene.add(boat);
```
Need boat length ~4: hull z scale 2.1 sphere diameter 4.2, plus? good.
Need "about 4 units long" yes.
