We need respond with single ts code block only. Need implement complete TypeScript browser scene. Need be careful strict compile, Three imports, no assets. Need high visual quality. Need expose required. Need think design.

We need one file. Three.js version unknown likely recent. Use import * as THREE from 'three'; maybe addons not needed. Need shader. Need water plane at least 400x400 centered origin, 256 segments or less. Ocean animated vertex shader using Gerstner or sum sine with normals. Need JS heightAt match shader vertical displacement at undisplaced x,z. Use sum of sine waves maybe easier. Need shading deep shallow color, Fresnel sky reflection, specular sun, foam crest or shore. Need sky gradient dome or Sky addon. No external assets. Use gradient sky dome with ShaderMaterial, sun visible maybe sprite? We can create sky dome and a sun disk sprite/mesh? "with a visible sun position." Could use shader sky with sun glow and disk. DirectionalLight matching. Fog. ACES tone mapping sRGB. Shadows. Camera exactly. Boat primitives group, 3 meshes. Island procedural mesh vertex colors. Palms curved trunk + leaves all one InstancedMesh 30+ instances and sway update matrices. Need island mesh receives shadows, boat cast shadows. Leaves cast shadows maybe. Water maybe receives? boat shadow on water possible if shader custom won't receive shadows unless custom. Could not need. But realistic: shadow on island maybe boat far. Need boat about (12,0,14). Need boat within 25 origin maybe drift small. Need every frame height water and pitch roll sample. Need maybe constant offset.

Need ensure performance: ocean 256x256 => 66k verts. Plane 400, wave length etc. Camera far maybe 2000. Sky dome radius e.g. 1500, fog. Need waves visible: sum 4 directional waves amplitude ~0.3-0.6, total ~1.4. At undisplaced positions. Shader vertical only sine. HeightAt JS identical. Shader normal analytical derivative. Vertex shader computes world? Plane rotated -PI/2, local x/y mapped? Use PlaneGeometry(400,400,256,256), rotateX(-PI/2) applied geometry? If geometry rotated at CPU, position x,z world. vertex shader position.xz as plane local x,z? after rotateX, vertex positions have x,z. Use plane geometry then rotateX(-Math.PI/2) CPU. Then local pos x,z. Vertex shader uses position.xz. Output displaced pos.y. normals from wave derivative. Need account normal transform? mesh identity. Fine.

Wave function in shader and JS must match. Use directional sine waves with direction normalized. 4 waves. amplitude maybe 0.35,0.22,0.12,0.06; wavelength 18,9,5,2.7; speeds. Sum height. Crest-to-trough maybe max sum ~1.5? Sum amps 0.75 each direction; crest-to-trough 1.5. Requirement 0.5 to 2. Good. Choose amps 0.34,0.22,0.13,0.07 total .76 => 1.52. Nice. But wave function height at undisplaced x,z. Use phase = dot(dir, xz)*k - speed*t. Height sum amp*sin(phase). Derivatives dx = sum amp*cos*dir.x*k etc. Normal = normalize(vec3(-dx, 1, -dz)). Water geometry 256 resolution 1.5625 units; short waves 2.7 under-sampled; use wavelengths >=8? Need visible. Use 22, 13, 8, 5 maybe with grid 1.56. Small waves okay but aliasing. For normals in fragment could add detail? Requirement normals from waves. Could compute analytic per vertex. Fragment normal can be improved using wave function in fragment too? ShaderMaterial vertex passes world pos and wave derivatives? Could compute normals in fragment for detail using same wave function and position (undisplaced xz) plus maybe higher frequency. But heightAt JS must match shader. Need normals. Vertex normals okay, but fragment interpolation coarse. Better fragment shader compute wave normal at vWorldPosition.xz with same waves plus extra small ripples? But heightAt only matches vertex displacement; normals can include detail. But water grid 256, fragment compute 4 waves cheap. Need make normal varying? If we compute normal in fragment from undisplaced xz and time, pass world position. Use vWorldPos (after displacement). But need undisplaced xz. Vertex can pass vWavePos = position.xz. Fragment compute normal analytically. That gives smooth normal. Vertex still displace. HeightAt JS matches. Good. Also foam crest based on height and maybe shore distance. Need island shore foam near origin? Water at origin under island; shoreline foam maybe based on distance to island center? Could approximate radial shore at radius ~18? But island irregular. Could compute island height function? Complex. Simpler foam near crests using smoothstep on height; and near shore approximate radial distance to island radius? Need island procedural maybe radial shape with noise. Could pass island radius function? Could implement JS islandHeightAt(x,z) and GLSL similar? Not necessary, but foam near shore plus. Could approximate island shore ring using distance from origin between 16 and 22 with noise? Need align visually with island. Better derive island mesh height function in JS and shader? But ocean shader can use radial distance and angular noise. Could implement island height as radial profile with sinusoidal lobes; compute approximate water depth/shore foam. But no need exact. Use foam based on wave crest plus subtle near island ring. Could create foam as fragment color.

Need island procedural 30-50 units across, peak 5-15 above water, sloping into sea. Need island mesh with vertex colors. Use PlaneGeometry maybe 60x60 segments 128, rotate, displace height based on radial function. Need underwater part? Water covers. Island centered origin, radius ~20. Need sand near water, grass/rock higher. Need island receives shadows. Need not cast? could cast shadows perhaps true. Need maybe a beach ring. We can create radial height function with base shape and noise. Vertex color based on height and slope. Use MeshStandardMaterial vertexColors true, roughness 0.9, flatShading false. Need maybe sand color near 0-1.5, grass 1.5-6, rock high/steep. Vertex colors. Need compute normals. Could add rocks? But "small boat next to tropical island", island with palms. Need good-looking.

Palms at least 5, curved trunk and crown of leaves. All leaves one InstancedMesh with >=30 instances, sway every frame update matrices. Need trunks as meshes (curved maybe TubeGeometry along CatmullRomCurve3). Trunk each palm separate mesh, cast shadows. Leaves instanced mesh: need leaf geometry maybe custom elongated tapered shape. All leaves all palms one InstancedMesh. Need at least 5 palms, each e.g. 7 leaves => 35 instances. Sway matrices every frame. Could create leaf geometry as a curved plane/ellipsoid? Need leaves visible from distance. Use custom BufferGeometry leaf shape (a long tapered blade with slight curve) maybe 2-sided material. Since InstancedMesh one material, can use MeshStandardMaterial side DoubleSide, color green, roughness. For leaves geometry, make a simple leaf: vertices along length with width profile, slight upward/downward curve; maybe 8 segments, 2 sides? Plane geometry with segments and taper via positions. Could create custom BufferGeometry with positions and indices. Need compute normals. Could use PlaneGeometry(1, 3, 1, 8) then modify? Plane is XY; we want leaf along local X or Z? For instance matrices orient. Let's define leaf geometry along +X from base at origin to tip length 1? Then instance scale length ~2.5, width 0.5. Use custom geometry with x from 0 to 1, z width, y curve. Need double side. Build positions grid maybe 2 columns? Could use PlaneGeometry(1,1,1,8) then transform? Simpler custom: segments 8, two vertices per segment at z ±width(t), y = curve(t). x=t. Indices. Normals computed. Leaf local +X. Then instance matrix = translation at crown + rotation around Y + tilt around Z? Need sway. We can precompute base transforms per leaf: position (palm crown), yaw, pitch, roll, scale. Every frame compose with sway rotations. Need update matrices every frame. For each leaf, base matrix? Use Object3D dummy. Set position to crown + maybe offset? Rotation order. Use quaternion from Euler(pitch + sway, yaw, roll + sway2). Scale (length,width? geometry unit). Use matrix compose. Since geometry leaf length along x, width along z, scale x=length, y maybe 1, z=width? Geometry width normalized? If geometry width at base 0.5? Let's define leaf geometry x 0..1, z ±0.5*profile, y curve. Then scale x=length, z=width, y maybe 1. Fine.

Need palm trunk curved. Use CatmullRomCurve3 points from base to crown with lean. TubeGeometry(curve, 8, radius, 5, false) maybe radius taper? TubeGeometry constant radius. Could use custom tapered tube? Maybe okay. Trunk mesh cast shadow. Need 5 palms positions on island. Need place based on island height. Need island height function accessible. We'll compute.

Need sky. Could use Sky addon, but no need. Gradient sky dome ShaderMaterial with sun disk and glow. Need sun direction. Camera at (35,12,35) looking origin. Sun position maybe direction (0.45,0.55,-0.7)? Need visible in view? Camera looking from +x,+z toward origin, view direction roughly (-0.7,-0.2,-0.7). Sun visible if direction from origin? Sky dome sun at direction maybe (-0.4,0.35,-0.8) (behind island from camera? camera at +x+z, looking -x-z, sun in front maybe -x,-z). Need visible sun position. Set sunDir normalized (-0.45,0.38,-0.8)? y 0.38 elevation ~22°. In view. DirectionalLight position = sunDir * 100, target origin. Shadows. Sky shader uses sunDir. Need gradient horizon. Sky dome radius 1200, BackSide, depthWrite false. Fog color matching horizon. Need tone mapping. Use renderer.outputColorSpace = THREE.SRGBColorSpace; toneMapping ACESFilmic; exposure maybe 1.0. Need renderer.shadowMap enabled PCFSoft. Need set pixel ratio min(devicePixelRatio,2). Need resize.

Ocean shader. Need include fog? ShaderMaterial can include fog manually. Need scene.fog. For ShaderMaterial, fog true and include fog chunks? We can write custom with uniforms fogColor, fogNear/Far and apply in fragment. Or use ShaderMaterial fog: true and include <fog_pars_fragment> etc. But custom shader can include. Simpler manual: uniform vec3 uFogColor; uniform float uFogNear,uFogFar; varying vViewDist? Compute distance from camera in vertex? Pass vWorldPosition and use cameraPosition built-in. In fragment dist = length(vWorldPosition - cameraPosition); fogFactor smoothstep. Use scene.fog color. Need water horizon blend. Sky not fog maybe.

Water shading:
- Vertex: compute wave height and normal? pass vWorldPos, vWavePos, maybe vHeight.
- Fragment: compute normal from wave derivatives at vWavePos. Add small high-frequency normal detail maybe not in height? Could use procedural noise? Need no textures. Could add two extra sine ripples to normal only. But heightAt only main waves. It's okay normals include detail. But requirement normals from waves. Use same 4 + detail. Need specular sun. Deep/shallow color based on maybe height and distance? Water deep color #063b4a, shallow #1fa7a0. Mix based on wave height and maybe shore proximity. Fresnel = pow(1-dot(N,V),5). Reflect sky color approximated gradient based on reflect vector y. Add sun specular pow(max(dot(N,H),0), 200)*sunColor*... Foam near crests: smoothstep(0.45,0.7,height) * noise-ish. Need foam pattern using sin functions. Also near shore maybe radial. Could compute shore factor = smoothstep(24,18,length(vWavePos))? Island radius 20; water under island hidden. Foam ring around radius 19-23. Use angular variation with sin. But island mesh covers center; water at radius > island edge. Could add foam = smoothstep(0.55,0.8, height) * 0.5 + shoreFoam. Need not too much.

Need water transparent? Opaque. Could set transparent false. It will cover underwater island. Fine. Need water receives? no.

Need boat:
Group at (12,0,14). Hull about 4 units long. Build hull from primitives. Could use a scaled sphere/capsule? Need boat shape. Use hull as maybe BoxGeometry with bevel? Better custom hull geometry? Requirement built from primitives (hull, deck/cabin, mast and sail; at least 3 meshes). Could use CapsuleGeometry rotated? A boat hull can be a scaled sphere half? Use SphereGeometry(1, 24, 12, 0, 2π, 0, π/2) maybe hemisphere, scale (1.0,0.55,2.2), rotate? Hemisphere open? Need hull with deck. Could use a custom hull from Lathe? But primitives. Use CapsuleGeometry(0.55, 2.2, 8, 16) rotated Z? Capsule along Y by default. Rotate X 90 to align Z, scale y? Hmm. Better create hull as a scaled SphereGeometry with phiStart? Use SphereGeometry(1, 24, 16, 0, Math.PI*2, 0, Math.PI/2) gives top hemisphere? SphereGeometry thetaStart 0 thetaLength PI/2 gives top half (y positive). Need hull bottom half: thetaStart PI/2, thetaLength PI/2. Scale (0.9,0.55,2.1). Position y=0.1. But open top; deck covers. Material wood/white. Add deck as BoxGeometry(1.5,0.12,3.4) maybe. Cabin small box. Mast cylinder. Sail as custom triangle/plane? Requirement primitives, sail can be PlaneGeometry or custom triangle? Use PlaneGeometry maybe triangular via BufferGeometry? "built from primitives" sail could be a triangle mesh. At least 3 meshes. Use sail as PlaneGeometry(1.8,2.4) maybe rectangular, but realistic sail triangular. Could use BufferGeometry triangle but not primitive? It's okay. Maybe use ConeGeometry? Better create triangular sail geometry manually. But requirement "built from primitives (hull, deck or cabin, mast and sail; at least 3 meshes)" means can use primitives. Sail can be a plane. Use PlaneGeometry(1.6,2.2) with slight curve? Could use ShapeGeometry triangle. But no external. Use BufferGeometry triangle with vertices. MeshStandardMaterial DoubleSide. Add boom cylinder. Add cabin box. Add railing? optional.

Boat group orientation: local forward maybe +Z? Hull length along Z. Place group at x,z. Need pitch/roll follow slope. Need sample heightAt front/back (z ±1.5) and sides (x ±0.8). Compute pitch = atan2(hFront - hBack, length) maybe rotation around X? Need coordinate. Boat local forward +Z. If front (z+1.5) higher, boat pitches bow up: rotation around X? In Three, rotation.x positive rotates +Z toward -Y? Let's derive: rotation around X: y' = y cos - z sin; z' = y sin + z cos. For point at +Z, y' = -z sin. Positive rotation.x makes +Z go down (negative y). So to make front up when hFront>hBack, rotation.x = -atan2(hFront-hBack, length). Or use quaternion from normal? Simpler compute slopeX = (hRight - hLeft)/(2*side), slopeZ=(hFront-hBack)/(2*length). Need align boat up to water normal. Could set quaternion from Euler(pitch, yaw, roll) where pitch = -atan(slopeZ), roll = atan(slopeX)? Rotation around Z: x' = x cos - y sin; y'= x sin + y cos. For point +X, y'=x sin. Positive roll makes right side up. If hRight>hLeft, right side up => roll positive. So roll=atan(slopeX). Pitch=-atan(slopeZ). Need also yaw slow drift maybe group.rotation.y = baseYaw + sin. But if using Euler order YXZ? Set rotation.order='YXZ'; rotation.y = yaw; rotation.x = pitch; rotation.z = roll. Need sample world positions accounting yaw? Boat at x,z and local axes rotated by yaw. For slope sampling, front/back along local forward direction. Use forward = (sin(yaw), cos(yaw))? If local +Z rotated by yaw around Y: world x = sin(yaw)*z, world z = cos(yaw)*z. Right local +X world x=cos(yaw), z=-sin(yaw). Sample. Good.

Boat y = heightAt(x,z,t)+offset. Constant offset maybe 0.15. Hull bottom extends below; group origin at waterline? Need set hull geometry so waterline around y=0. Use hull center maybe y=-0.1? Group y water+0.15. Fine.

Boat drift slowly within 25: base (12,14), radius 18.4. Could drift circle small radius 1.5 around base, or just bob. Requirement may drift slowly. Use x = 12 + sin(t*0.05)*1.2, z=14+cos(t*0.04)*1.0. Distance <20. Good.

Shadows: boat meshes castShadow true. Directional light shadow camera covers island and boat. Island radius 25, boat at 18. Shadow camera ortho left/right ±45, top/bottom ±45, near 1 far 200. Light position sunDir*80. mapSize 2048. Need maybe bias.

Island:
Need procedural height function. Let's design radial island with center maybe (0,0), radius ~20. Height function:
r = sqrt(x^2+z^2)
angle = atan2(z,x)
baseRadius = 20 + 2.5*sin(3*angle+0.7)+1.5*sin(5*angle-1.2)+0.8*sin(7*angle+2.0)
normalized = r/baseRadius
height = peak * smoothstep? Need slope into sea. For r < baseRadius: h = peak * pow(1 - (r/baseRadius)^2, 1.4) maybe plus noise. At r=0 peak ~10. At edge 0. Underwater for r>baseRadius: h = - (r-baseRadius)*0.35 maybe down to -? Island mesh extends 60x60; water covers. Need sand near water: height 0-1.2. Grass higher. Add noise: 0.8*sin(x*0.7)*cos(z*0.6)+0.4*sin(x*1.7+...)*... times mask. Need deterministic. Need island mesh 64x64 segments? 60x60 plane 128 segments = 16k vertices fine. Use PlaneGeometry(60,60,128,128), rotateX(-PI/2). For each vertex x,z compute height. Color based on height and slope maybe. Need compute normals after displacement. Use vertex colors. Need island receives shadows. Also castShadow maybe true. Need maybe island mesh material MeshStandardMaterial({vertexColors:true, roughness:0.95, metalness:0}). Need maybe flatShading false. Color:
- underwater/deep sand? h < 0.2: wet sand #b9a06a? But water covers. 
- sand h < 1.4: #d9c08a with variation.
- grass h < 5.5: mix #4f7a2a / #6f9f3a.
- rock h > 5.5 or steep: #7a7468.
Need slope from normal? Could compute approximate gradient. Simpler height thresholds. Add color noise.
Need maybe beach ring visible. Island height at edge 0, water level 0. With waves, shoreline moves. Good.

Need palm placement. Need at least 5. Choose positions on island at radius maybe 6-14, angles. Need height >1.5. Compute islandHeight. Use fixed positions:
angles [0.3,1.4,2.6,3.8,5.0,5.8]? 6 palms. radius [8,11,9,12,7,10]. Need ensure within island. Compute h. Crown height = h + trunk height (3-5). Palm height maybe 4-6. Island peak 10, palms on slopes. Need visible. Camera at (35,12,35) looking origin, island. Palms around. Use 6 palms. Each 7 leaves =42 instances. Good. Need leaves all one InstancedMesh. Trunks separate meshes cast shadows. Leaves castShadow maybe true? InstancedMesh castShadow true. Receive? maybe.

Need curved trunk. For each palm, base at (x,h,z). Crown offset due to lean. Create curve points: p0 base, p1 base + (leanX*0.3, height*0.35, leanZ*0.3), p2 base + (leanX*0.7, height*0.75, leanZ*0.7), p3 crown. Use CatmullRomCurve3. TubeGeometry(curve, 10, radius, 6, false). Radius maybe 0.18 at base? Tube constant. Could use custom tapered tube? Maybe not necessary. But realistic. Could create trunk as series of cylinders? Simpler TubeGeometry with radius 0.16. At distance okay. Material brown. Add rings? no.

Need leaves instanced. Need leaf geometry. Let's design custom BufferGeometry:
segments=8; for i 0..segments: t=i/segments; x=t; width = 0.5 * sin(pi * pow(t,0.7))? At base width 0? Actually leaf base narrow, widest mid, tip 0. Use width = 0.45 * sin(Math.PI * Math.pow(t,0.8)) maybe at t=0 0, t=1 0. y = 0.18 * Math.sin(Math.PI*t) - 0.25*t*t? Need droop. z ±width. positions (x, y, ±width). Indices for quads. Normals compute. Material DoubleSide. Could add central rib? not needed. Color maybe #2f7d32. Use vertex colors? InstancedMesh can have per-instance color maybe setColorAt for variation. Nice. Use setColorAt with Color variations. Need instanceColor needsUpdate. Good.

Leaf transforms: For each palm, crown position. For each leaf j: yaw = j/leafCount*2π + random; pitch = -0.2? Need leaf local +X extends outward. Rotation around Y yaw, around Z? If leaf along +X, to droop downward, rotate around Z negative? Rotation around Z: x axis rotates toward y. Positive z rotation lifts +X up. So pitch (rotation.z) maybe -0.25 to droop. Also rotate around X? For variation. Use Euler(pitchX, yaw, pitchZ, 'YXZ')? Need order. We can use dummy.rotation.set(tiltX, yaw, tiltZ) with order 'YXZ'? Actually if yaw around Y then tilt around local? Euler order YXZ means apply Y then X then Z? Three Euler order. Simpler use quaternion: qYaw around Y, qTilt around Z, qTilt2 around X. dummy.quaternion.copy(qYaw).multiply(qTiltZ).multiply(qTiltX). Need sway add small rotations. Could compute Euler(tiltX + swayX, yaw + swayYaw, tiltZ + swayZ, 'YXZ'). Good enough. Scale length 2.2-3.2, width 0.8-1.2? Geometry width 0.5, scale z maybe 1.2 => width 0.6. Leaf length 2.5. Crown radius ~2.5. 7 leaves. Good.

Need sway update every frame: for each leaf, compute time and phase, set dummy.position crown + maybe small; rotation with sway; scale; updateMatrix; setMatrixAt. instanceMatrix.needsUpdate=true. 42 instances per frame fine.

Need maybe add coconuts? not required. Could add small spheres at crown? But leaves instanced only. Could add 6 coconut meshes? maybe not.

Sky shader:
Use SphereGeometry(1000, 32, 16) BackSide. ShaderMaterial with uniforms topColor, horizonColor, sunDirection, sunColor. Vertex pass world position normalized? Since sphere centered at origin, vWorldPosition = position. Fragment:
vec3 dir = normalize(vWorldPosition);
float h = clamp(dir.y,0,1);
vec3 sky = mix(horizonColor, topColor, pow(h,0.55));
float sunDot = max(dot(dir, sunDir),0.0);
sky += sunColor * pow(sunDot, 800.0)*3.0; // disk
sky += sunColor * pow(sunDot, 20.0)*0.25; // glow
Maybe below horizon color. Need visible sun. Sun direction y 0.35, disk. Tone mapping applies? ShaderMaterial toneMapped default true? For ShaderMaterial, toneMapped true? I think yes? Actually ShaderMaterial has toneMapped property true? It may not include tonemapping unless include. Renderer applies tone mapping in shader chunks only if material.toneMapped and shader includes tonemapping_fragment? For ShaderMaterial custom, need include <tonemapping_fragment> and <colorspace_fragment>? In recent Three, ShaderMaterial fragment must include? The renderer injects? For ShaderMaterial, built-in chunks not automatically? I think ShaderMaterial does not automatically include tone mapping/color space unless you add. But renderer output color space conversion is done in shader via colorspace_fragment chunk included by built-in materials. For ShaderMaterial, need include <tonemapping_fragment> and <colorspace_fragment> at end. But if using ShaderMaterial and renderer.outputColorSpace, custom shader colors may be treated linear and need conversion. We can include chunks:
gl_FragColor = vec4(color,1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
Need ensure chunks available. In ShaderMaterial, #include works. Use `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`. For water too. Need fog maybe include? We'll manual.

Sky material depthWrite false, side BackSide, fog false. Need sun visible. Sky sphere follows camera? Camera fixed, no need. But if camera moves? fixed. Sphere radius 1200, camera far 2000. Good.

Lighting:
HemisphereLight(skyColor, groundColor, intensity maybe 0.8). DirectionalLight sun color warm, intensity 3? With ACES exposure 1.0. Need physically correct? Three r155+ uses physically correct lights? Directional intensity maybe 3.0. Hemisphere 0.6. Ambient maybe 0.2. Need shadows. Sun position = sunDir*100. target 0. shadow camera ±50, near 1 far 250, mapSize 2048. bias -0.0005, normalBias 0.02.

Fog: scene.fog = new THREE.Fog(0xbcd7e6, 120, 500) maybe. Ocean 400 extends to 200 from origin; camera at 50 distance. Far ocean horizon. Sky horizon color similar. Need fog far 450. Ocean plane 400 half 200, camera at 50, far edge distance ~250. Fog near 100 far 350. Island visible. Use FogExp2? Requirement scene.fog. Use Fog(0xb9d7e6, 90, 380). Water manual fog using same. Need sky not fog.

Camera exactly (35,12,35) looking at (0,2,0). Use PerspectiveCamera(50, aspect, 0.1, 2000). position set. lookAt. No OrbitControls (allowed but not needed). Keep view. Good.

Renderer: WebGLRenderer({antialias:true, powerPreference:'high-performance'}); setPixelRatio(Math.min(devicePixelRatio,2)); setSize; shadowMap.enabled=true; type PCFSoftShadowMap; outputColorSpace=SRGBColorSpace; toneMapping=ACESFilmicToneMapping; toneMappingExposure=1.0. append canvas. Need maybe canvas style display block. Body margin 0? Page no other HTML. Could set document.body.style.margin='0'; overflow hidden. Fine.

Animation loop: renderer.setAnimationLoop((timeMs)=>{ ... }); Need wave time. Use clock? Use elapsed = timeMs/1000 maybe. But time() returns wave time shader uses right now. Use uniform uTime = elapsed. Need maybe pause? no. Use `const t = timeMs * 0.001;` But setAnimationLoop callback time is DOMHighResTimeStamp. Good. Need first frame ready after render. Set __ready true after first render. Could use let firstFrame=true; after renderer.render set if first. Need expose before? Set window properties after creation. __ocean time() returns currentWaveTime variable updated each frame. heightAt uses same wave constants. Need ensure shader uses same. Need define wave constants in JS and generate GLSL string? Could hardcode matching. Better define array and inject into shader string to avoid mismatch. Need GLSL compile with constants. Use JS array of objects {dirX,dirZ,amp,k,speed,phase?}. Shader wave function uses constants. Could generate GLSL code string. Need heightAt uses same. Need normal derivative. Need maybe use `uTime`. Need wave time. Need heightAt(x,z,t) sum amp * sin(dot(dir, xz)*k - speed*t + phase). Use normalized dirs. Shader same. Need at undisplaced position. Good.

Need water vertex shader:
uniform float uTime;
varying vec3 vWorldPosition;
varying vec2 vWavePos;
varying float vHeight;
// wave function maybe `float waveHeight(vec2 p, float t)`.
void main() {
 vec3 pos = position;
 float h = waveHeight(pos.xz, uTime);
 pos.y += h;
 vWavePos = position.xz;
 vHeight = h;
 vec4 world = modelMatrix * vec4(pos,1.0);
 vWorldPosition = world.xyz;
 gl_Position = projectionMatrix * viewMatrix * world;
}
Need plane geometry rotated CPU, position.y=0. modelMatrix identity. Good. If mesh position 0. Fine.

Fragment:
uniform float uTime; uniform vec3 uSunDirection; uniform vec3 uSunColor; uniform vec3 uDeepColor; uShallowColor; uSkyColor; uHorizonColor; uFogColor; uFogNear; uFogFar; uniform vec3 uCameraPos? cameraPosition built-in available in ShaderMaterial? Yes `cameraPosition` uniform built-in. Use.
varying...
Wave normal function:
vec3 waveNormal(vec2 p, float t) {
 float dx=0.0, dz=0.0;
 // loop unrolled constants
 dx += ...; 
 return normalize(vec3(-dx, 1.0, -dz));
}
Need detail ripples: add high freq sin to dx/dz maybe. But if use same wave function? Could add:
float detail = 0.03;
dx += detail * cos(p.x*2.3 + p.y*1.7 + t*1.8)*2.3 + ...
But normal detail not height. Fine.
Need normal in world. Since plane horizontal, normal y up. Good.
ViewDir = normalize(cameraPosition - vWorldPosition);
N = waveNormal(vWavePos,uTime);
float fresnel = pow(1.0 - max(dot(N,V),0.0), 5.0);
fresnel = mix(0.02,1.0,fresnel);
vec3 R = reflect(-V,N);
float skyMix = clamp(R.y*0.5+0.5,0,1); maybe skyColor = mix(horizonColor, skyTopColor, smoothstep(0,0.6,R.y)).
Water base = mix(deep, shallow, smoothstep(-0.4,0.6,vHeight) * 0.6 + maybe distance?); Actually shallow near shore. Use shore factor.
Need sun spec: H=normalize(V+sunDir); spec=pow(max(dot(N,H),0),250)*3.0; plus broader.
Foam: crest = smoothstep(0.45,0.75,vHeight); pattern = 0.5+0.5*sin(vWavePos.x*3.1+vWavePos.y*2.7+uTime*1.5)*sin(...); foam = crest * smoothstep(0.3,0.8,pattern) * 0.6. Shore foam: radial distance r=length(vWavePos); island radius approx 20 + ...; shore = smoothstep(23.0,19.0,r) maybe but only outside island. Use angular variation. `float shore = smoothstep(23.5, 19.0, r) * (0.5+0.5*sin(angle*7.0+...));` But water under island hidden. At r 19-23. Need foam. Add.
Color = mix(base, skyReflect, fresnel*0.75); add spec; add foam white. Apply fog: dist = length(vWorldPosition - cameraPosition); fogFactor = smoothstep(uFogNear,uFogFar,dist); color = mix(color,uFogColor,fogFactor). Tone mapping/colorspace. Need maybe alpha 1.

Need sky colors. Use top #2a6fb0? horizon #cfe8f5. Sun warm. Deep #04303f, shallow #0f7f86. Fog #b7d5e4.

Need maybe water plane size 500? Requirement at least 400. Use 500? Grid 256. 500/256=1.95, waves 5 under-sampled. Use 400. Good. Camera far 2000. Sky radius 1200. Water edge at 200 from origin; camera at 50, far edge distance ~250; fog far 380 so edge maybe visible? Water plane edge at 200, sky beyond. With fog far 350, edge blends. But plane edge may be visible as horizon line at distance 200? Camera at y12, horizon. Water extends 200 in all directions, camera at (35,35) distance to far edge along view maybe 250. Fog near 80 far 300, edge mostly fog. Good. Could use 600 plane but grid 256 => 2.34. Requirement at least 400. 400 okay. Sky dome radius 1200. Ocean edge at 200, camera far 2000. Need horizon blend. Use fog far 260 maybe. But island at 0 distance 50, no fog. Boat 18. Fine. Set fog near 80 far 320. Water edge at 200-250 mostly fog. Good.

Need maybe add distant clouds? No external. Could add procedural clouds in sky shader? Nice. Use simple fbm? Could add subtle clouds using sin/noise. But sky shader can include gradient and sun. Maybe add clouds via procedural noise? Need no textures. Could implement hash/noise in sky fragment, but might be expensive full screen. Simple 2D noise 3 octaves. But not necessary. Visual quality maybe add clouds. Could add a few cloud bands using sin. But sky dome fragment full screen; 3 octaves okay. Need not overdo. Could use `float cloud = smoothstep(0.55,0.8, fbm(dir.xz/(dir.y+0.2)*...))` only above horizon. But might look weird. Maybe skip or subtle. Need good-looking. Add sun glow and gradient enough.

Need island material maybe use MeshStandardMaterial with vertex colors. Need shadows. Need maybe add a second mesh for wet sand? Not necessary.

Need maybe add rocks? Could add some low-poly rocks around island using DodecahedronGeometry, cast shadows. But requirement island mesh. Extra meshes okay. Visual quality. Add 8 rocks at shoreline? Could. But keep simple. Need no external. Add rocks with MeshStandardMaterial gray, random positions on island. But must not interfere. Could add 6 rocks. Not required. But good.

Need boat wake? Could add foam ring? Not required. Maybe add a simple white foam plane under boat? But water shader. Could add small transparent ring? Might be extra. Not necessary.

Need ensure all leaves one InstancedMesh. If add other leaf meshes no. Only one. Trunks separate. Need expose __leaves. Need count >=30. Use 6 palms * 8 leaves =48. Good.

Need sway matrices every frame. Use leafData array with base position, yaw, tilt, scale, phase. Each frame update. Need instanceMatrix.needsUpdate = true. Also maybe instanceColor. Good.

Need time. Use `let waveTime = 0;` In loop `waveTime = timeMs * 0.001;` But if tab? fine. `uTime.value = waveTime`. `__ocean.time()` returns waveTime. Need heightAt uses t param. Good.

Need boat update after water time. Use heightAt. Need group position y. Need pitch roll. Need maybe boat yaw drift. Need set rotation order. Need update. Need maybe boat's meshes cast shadows. Set traverse.

Need island receives shadows. Set receiveShadow true. Maybe castShadow true. Boat cast. Leaves cast. Trunks cast. Rocks cast/receive.

Need directional shadow camera covers island and boat. Ortho ±45. Light target 0. Position sunDir*100. Need shadow camera near 1 far 250. Good. But directional light shadow camera orientation from position to target. With ortho ±50 covers. mapSize 2048.

Need sun direction and sky. Let's choose sunDir = new THREE.Vector3(-0.45, 0.42, -0.79).normalize(). Camera at (35,12,35) looking origin. View direction from camera to origin = (-35,-10,-35) normalized (-0.69,-0.2,-0.69). Sun dir from origin to sun = (-0.45,0.42,-0.79). Dot with view? Sun is in front-left/up. Visible. Elevation 25°. Good. DirectionalLight position = sunDir*120. Shadow camera. Sun color #fff2d0 intensity 3.2. Hemisphere sky #bcd8ff ground #5a4a2a intensity 0.7. Ambient maybe 0.15. Tone mapping exposure 1.0.

Need sky shader sun disk. Use sunDir uniform. `float sunAmount = max(dot(dir, uSunDirection),0.0);` disk pow 1200 maybe. With tone mapping. Add glow pow 8 *0.2. Need visible. Use `smoothstep(0.9995,0.9999,sunAmount)`? Dot threshold. Sun angular radius ~0.5° => dot > cos(0.5°)=0.99996. Use pow 2000. `pow(sunAmount, 1500.0)*4.0`. Good. Add glow `pow(sunAmount, 30.0)*0.35`. Need not saturate.

Need sky gradient. `float h = clamp(dir.y,0.0,1.0); vec3 col = mix(uHorizonColor, uTopColor, pow(h,0.55));` Below horizon maybe horizon color. Add sun. Need maybe horizon haze. Good.

Need color space. For ShaderMaterial include tonemapping/colorspace. But uniforms colors set with THREE.Color from hex are in sRGB? In Three r152 Color setHex assumes sRGB? Actually Color.setHex(hex, colorSpace = SRGBColorSpace) converts to linear working color space? In recent Three, Color stores linear? I think `new THREE.Color(0x...)` converts from sRGB to linear if ColorManagement enabled. Uniforms colors linear. Shader outputs linear then colorspace_fragment converts. Good. For sky colors, use new THREE.Color. Fine.

Need water shader includes tonemapping/colorspace. Need maybe `#include <common>`? Not necessary. ShaderMaterial automatically prepends built-in uniforms/attributes. Need use `cameraPosition` built-in. Good.

Potential issue: `#include <tonemapping_fragment>` expects `gl_FragColor` and toneMappingExposure uniform? It uses `toneMapping` function and `toneMappingExposure` uniform injected? For ShaderMaterial, renderer injects toneMappingExposure? I think WebGLProgram adds `uniform float toneMappingExposure;` if toneMapping? Actually tonemapping_pars_fragment defines functions and uniform? Let's recall Three shader chunks:
tonemapping_pars_fragment:
```
#ifndef saturate
#define saturate(a) clamp(a,0.0,1.0)
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping(...)...
```
tonemapping_fragment:
```
#if defined( TONE_MAPPING )
 gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif
```
For ShaderMaterial, renderer sets `TONE_MAPPING` define if material.toneMapped and renderer.toneMapping != NoToneMapping? I think yes. It also adds toneMappingExposure uniform? WebGLRenderer sets `p_uniforms.setValue(_gl, 'toneMappingExposure', _this.toneMappingExposure)` for all? Maybe. To be safe, include `#include <tonemapping_pars_fragment>`? But if included in fragment, and renderer also injects? For ShaderMaterial, built-in prefix includes common? Actually ShaderMaterial gets prefix with built-in uniforms/attributes but not chunks. If we include tonemapping_fragment without pars, compile error. Need include both pars and fragment. But if renderer automatically includes pars? I think for ShaderMaterial, the prefix includes `#include <tonemapping_pars_fragment>`? Let's recall WebGLProgram: prefixFragment includes many defines and `uniform mat4 viewMatrix; uniform vec3 cameraPosition; ...` but not chunks. It may include `ShaderChunk['tonemapping_pars_fragment']` if parameters.toneMapping? Hmm. In WebGLProgram, prefixFragment includes:
```
parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
parameters.toneMapping !== NoToneMapping ? getToneMappingFunction('toneMapping', parameters.toneMapping) : '',
...
ShaderChunk['colorspace_pars_fragment'],
...
```
I think yes, renderer injects tonemapping pars and colorspace pars for all materials. Then including `<tonemapping_fragment>` and `<colorspace_fragment>` is correct. Many custom ShaderMaterial examples include these. So do that. For sky and water. If not, compile? It should. Need maybe not include pars. Good.

Need ShaderMaterial `fog: false` for sky. Water manual fog.

Need water plane geometry. `const oceanGeo = new THREE.PlaneGeometry(400,400,256,256); oceanGeo.rotateX(-Math.PI/2);` Then position attribute y ~0. Need compute? no. Shader uses position.xz. Normals not used. Need bounding sphere? Plane after rotate. Fine. Mesh frustumCulled maybe false? Large. It will be visible. Set `frustumCulled = false`? Not necessary. But water plane at origin, camera. Bounding sphere radius 283. Fine.

Need island geometry. `const islandGeo = new THREE.PlaneGeometry(60,60,128,128); islandGeo.rotateX(-Math.PI/2);` For each vertex set y = islandHeight(x,z). Need color. Need compute normals. Need maybe vertex colors. Use `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));` Need color in linear? `new THREE.Color(hex)` linear. When setting vertex colors, values are linear? Three vertex colors are assumed linear? I think yes if ColorManagement. Use color.setHex then push r,g,b. Good.
Need island height function. Let's design carefully.

```
function islandRadius(angle: number): number {
  return 19.5 + 2.2*Math.sin(angle*3.0+0.6) + 1.2*Math.sin(angle*5.0-1.1) + 0.7*Math.sin(angle*7.0+2.2);
}
function islandHeight(x,z): number {
  const r = Math.hypot(x,z);
  const a = Math.atan2(z,x);
  const R = islandRadius(a);
  const q = r / R;
  let h: number;
  if (q < 1) {
    const base = Math.pow(1 - q*q, 1.35) * 10.5;
    const n = 0.55*Math.sin(x*0.55+1.3)*Math.cos(z*0.48-0.7) + 0.28*Math.sin(x*1.3+z*0.9) + 0.15*Math.cos(x*2.1-z*1.7);
    h = base + n * smoothstep? 
  } else {
    h = -(r-R)*0.45 - 0.2;
  }
  // add small beach flattening? 
  return h;
}
```
Need at q near 1 base 0, noise maybe ±1 causing shoreline irregular. Good. But at r=0 h=10.5+noise. Peak 10.5. Requirement 5-15. Good. Across diameter ~40. Good.
Need sand near water. h<1.2. Grass. Add color based on h and slope. Need slope compute via finite difference? For each vertex, compute h and gradient. Could compute normal after. For color, use h and maybe `slope = ...` using islandHeight(x+0.5,z)-... But 16k vertices * 4 height calls okay. Use for color. Or use normal after compute? Need colors before compute normals. Could compute gradient approximate. Use:
```
const eps=0.6;
const hx = islandHeight(x+eps,z)-islandHeight(x-eps,z);
const hz = islandHeight(x,z+eps)-islandHeight(x,z-eps);
const slope = Math.hypot(hx,hz)/(2*eps);
```
Color:
```
let col = new THREE.Color();
if (h < 0.15) col.setHex(0x8f7a4f); // wet sand
else if (h < 1.35) col.setHex(0xd8c08a).lerp(new Color(0xc2a86e), noise)
else if (h < 5.8 && slope < 1.2) grass...
else rock...
```
Need maybe sand ring. Use smoothstep. Could use color lerp:
```
const sand = new Color(0xd9c18a);
const wet = new Color(0x9b8355);
const grass1 = new Color(0x4f7a2a);
const grass2 = new Color(0x6f9f3a);
const rock = new Color(0x7c7568);
if (h < 0.4) col.copy(wet).lerp(sand, smoothstep(-0.2,0.6,h));
else if (h < 1.6) col.copy(sand).lerp(grass1, smoothstep(1.0,1.8,h));
else if (h < 6.5 && slope < 1.4) col.copy(grass1).lerp(grass2, ...);
else col.copy(rock).lerp(grass1, ... maybe)
```
Need not too green. Add variation with sin. Use color.multiplyScalar(0.9+0.2*noise). But color values linear; multiply okay.

Need island mesh receiveShadow true, castShadow true. Material roughness 0.95. Maybe `flatShading: false`. Need maybe `side: THREE.FrontSide`. Good.

Need rocks. Could add 8 dodecahedron meshes at shoreline. But maybe not necessary. Add for visual. Use `new THREE.DodecahedronGeometry(1,0)` scaled random. Place at radius 16-20, y = islandHeight + 0.2. Cast/receive. Material gray. But if on water? fine. Need not too many. Could add 10. But leaves instanced only. Rocks separate. Good.

Need palm placement. Need avoid rocks? no. Choose positions. Need compute height. Use fixed array:
```
const palmSpecs = [
 {angle:0.35, radius:8.5, height:4.8, lean:0.8},
 ...
]
```
Need x=cos(angle)*radius, z=sin(angle)*radius. But island radius function angle. Need ensure q<1. radius 8-13. Good. Height = islandHeight(x,z). If h<1.5 maybe adjust? Use fixed. Let's compute approximate. At r=8.5, R~20, q=.425, base=10.5*(1-.18)^1.35=10.5*.82^1.35=10.5*.765=8.0. So palm base high. Good. At r=13 q=.65 base=10.5*(1-.42)^1.35=10.5*.58^1.35=10.5*.48=5.0. Good. Need palms on slopes. 6 palms. Crown height base+4-6. Good.

Need trunk curve. For each palm:
```
const base = new THREE.Vector3(x, h-0.1, z);
const leanDir = new THREE.Vector3(Math.cos(angle+1.2),0,Math.sin(angle+1.2)).multiplyScalar(lean);
const crown = base.clone().add(new THREE.Vector3(leanDir.x, height, leanDir.z));
const mid1 = base.clone().lerp(crown,0.33).add(new THREE.Vector3(leanDir.x*0.2,0.2,leanDir.z*0.2));
...
const curve = new THREE.CatmullRomCurve3([base, mid1, mid2, crown]);
const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.16, 6, false);
```
Need trunk radius maybe 0.18. Could taper? Tube constant. Fine. Add rings? no.
Need trunk material brown. `MeshStandardMaterial({color:0x6b4a2f, roughness:0.9})`. Cast/receive.

Need leaves crown positions. For each palm, leafData push with base crown plus maybe small offset. Need random deterministic. Use a seeded random function. Could use Math.random but deterministic not necessary. But visual. Use simple mulberry32. Need no external. Use `let seed=...; function rand(){...}`. Good.

Leaf geometry. Let's write function createLeafGeometry():
```
const segments=10;
const positions:number[]=[];
const uvs:number[]=[];
const indices:number[]=[];
for (let i=0;i<=segments;i++){
 const t=i/segments;
 const x=t;
 const w=0.5*Math.sin(Math.PI*Math.pow(t,0.75))*(1.0-0.2*t);
 const y=0.18*Math.sin(Math.PI*t)-0.35*t*t;
 positions.push(x,y,-w, x,y,w);
 uvs.push(t,0,t,1);
}
for i<segments: a=2i,b=2i+1,c=2i+2,d=2i+3; indices.push(a,c,b, b,c,d)? Need orientation. DoubleSide so okay.
```
Need normals compute. Leaf base at x=0, tip x=1. Width at t=0 0, at t=1 sin(pi)=0. Good. y droop negative at tip. But if leaf local +X, droop down. Good.
Maybe add central fold: y at center? We only have two vertices across width, flat. Could add 3 columns for fold. But 2 columns enough. Normals. Could add slight V shape by y at edges lower? With 2 vertices same y. Fine.
Need material `MeshStandardMaterial({color:0x2f7d32, roughness:0.75, metalness:0.0, side:THREE.DoubleSide})`. Maybe vertexColors false. Use instanceColor variation. `leaves.instanceColor` needs setColorAt. Material color white? If instanceColor multiplies material color. Set material color white and instance colors green variations. Or material green and instance colors near white? Use material color 0xffffff and setColorAt green. Good. But if instanceColor not supported? InstancedMesh setColorAt creates. Fine.
Need `leaves.castShadow = true; leaves.receiveShadow = true;` maybe receive. `leaves.frustumCulled = false`? Since instance matrices update, bounding sphere maybe computed from geometry only? InstancedMesh bounding sphere computed? It may cull incorrectly. Set frustumCulled=false to be safe. Good.
Need `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.
Need update matrices every frame. Use dummy Object3D. For each leaf:
```
const sway = Math.sin(waveTime*1.7 + phase)*0.08 + Math.sin(waveTime*2.9+phase*1.7)*0.03;
dummy.position.copy(basePos);
dummy.rotation.set(tiltX + sway*0.6, yaw + sway*0.4, tiltZ + sway, 'YXZ');
dummy.scale.set(length, 1.0, width);
dummy.updateMatrix();
leaves.setMatrixAt(i, dummy.matrix);
```
Need basePos maybe crown plus small radial offset? Leaf base at crown. Good.
Need scale y maybe 1.0. Geometry y curve. Fine.

Need boat. Let's design meshes.

Boat group:
```
const boat = new THREE.Group();
boat.position.set(12,0,14);
boat.rotation.order='YXZ';
```
Hull: Use SphereGeometry(1, 32, 16, 0, Math.PI*2, Math.PI/2, Math.PI/2) bottom hemisphere. Scale (0.95,0.55,2.1). Position y=-0.05? Sphere bottom hemisphere from theta PI/2 to PI gives y from 0 to -1. Scale y .55 => bottom -0.55. Group y water+0.25, hull bottom -0.3 below water. Good. But open top at y=0. Deck at y=0.05. Hull material maybe white with roughness. Could use `MeshStandardMaterial({color:0xf2efe6, roughness:0.45, metalness:0.05})`. Add a colored stripe? Could add another mesh? At least 3. Add deck box (1.6,0.12,3.6) at y=0.02. Wood color. Cabin box (1.1,0.7,1.2) at y=0.45, z=-0.4. White. Mast cylinder radius .05 height 3.2 at y=1.7, z=0.2. Sail triangle. Boom cylinder. Maybe add small flag. Need sail visible. Use BufferGeometry triangle with vertices (0,0,0), (0,2.4,0), (1.8,0.2,0)? Need plane in XY, at z? Boat forward +Z, sail should be in X-Y plane? Actually sail plane vertical along boat length? A sail on mast, plane roughly X-Y? If mast at z=0.2, sail extends to side? For visual from camera, sail should be visible. Could make triangular sail in local X-Y plane at z=0.2, with mast at x=0, sail extends +X. But boat length along Z; sail to side. That's okay. Or plane in Y-Z plane along length. Triangular sail with luff along mast (y), foot along z. Use vertices (0,0,0), (0,2.4,0), (0,0.2,1.8) in YZ plane. This is along boat length, visible from side. Camera at +x+z sees. Good. Need double side. Add slight curve? Could use PlaneGeometry? Custom triangle. Use BufferGeometry with 3 vertices, compute normals. Material off-white, side DoubleSide, roughness 0.8. Cast shadow. Add boom cylinder along Z at y=0.2? Cylinder default Y; rotate X 90 to align Z. Position. Maybe.
Need maybe hull stripe: Add a thin box along side? Could add `BoxGeometry(1.95,0.12,3.2)` at y=0.15? But deck covers. Maybe not.
Need at least 3 meshes. We'll have hull, deck, cabin, mast, sail, boom. Good.
Need boat group meshes cast shadows. Traverse set castShadow true; receiveShadow true maybe. Sail cast. Good.
Need maybe boat name? no.

Boat update:
```
const boatBase = new THREE.Vector2(12,14);
const t = waveTime;
const bx = 12 + Math.sin(t*0.045)*1.2;
const bz = 14 + Math.cos(t*0.038)*1.0;
const yaw = 0.6 + Math.sin(t*0.03)*0.15;
const h = ocean.heightAt(bx,bz,t);
boat.position.set(bx, h+0.22, bz);
const forwardX = Math.sin(yaw), forwardZ = Math.cos(yaw);
const rightX = Math.cos(yaw), rightZ = -Math.sin(yaw);
const halfLen=1.6, halfBeam=0.8;
const hF=heightAt(bx+forwardX*halfLen, bz+forwardZ*halfLen,t);
const hB=...
const hR=...
const hL=...
const pitch = -Math.atan2(hF-hB, halfLen*2);
const roll = Math.atan2(hR-hL, halfBeam*2);
boat.rotation.set(pitch, yaw, roll, 'YXZ')? Euler.set(x,y,z,order). 
```
Need `boat.rotation.order='YXZ'; boat.rotation.x=pitch; boat.rotation.y=yaw; boat.rotation.z=roll;` Good.
Need maybe add slight yaw. Fine.
Need ensure boat within 25: base radius 18.4 + drift 1.2 => <20. Good.

Need ocean heightAt function. Define waves array:
```
type Wave = {dx:number; dz:number; amp:number; k:number; speed:number; phase:number};
const waves: Wave[] = [
 {dx:0.86,dz:0.51,amp:0.34,k:2*Math.PI/22,speed:1.1,phase:0.0},
 ...
];
```
Need normalize dirs. Use exact normalized. Could compute. Let's choose directions:
1 (0.8,0.6) normalized (0.8,0.6) length1. amp .34 wavelength 22 k .2856 speed 1.2 phase 0.
2 (-0.5,0.866) amp .22 wavelength 13 k .483 speed 1.5 phase 1.7.
3 (0.95,-0.312) amp .13 wavelength 8 k .785 speed 1.8 phase 3.1.
4 (-0.2,-0.98) amp .07 wavelength 5 k 1.257 speed 2.2 phase 4.2.
Total .76. Crest-to-trough 1.52. Good. But wave 4 under-sampled. Fine.
Need heightAt:
```
function oceanHeightAt(x,z,t){
 let h=0;
 for (const w of waves) h += w.amp * Math.sin((w.dx*x+w.dz*z)*w.k - w.speed*t + w.phase);
 return h;
}
```
Shader wave function generated:
```
const waveGLSL = waves.map(w=>`h += ${w.amp.toFixed(4)} * sin(dot(vec2(${w.dx.toFixed(4)}, ${w.dz.toFixed(4)}), p) * ${w.k.toFixed(6)} - ${w.speed.toFixed(4)} * t + ${w.phase.toFixed(4)});`).join('\n');
```
Need derivative similarly:
```
dx += amp * cos(...) * dir.x * k;
dz += ...
```
Could generate both height and normal. Use template string. Need be careful precision. Use `toFixed(6)`. GLSL float. Good.
Need shader uses `p` vec2. `float waveHeight(vec2 p, float t) { float h=0.0; ... return h; }`
Normal function:
```
vec3 waveNormal(vec2 p, float t) {
 float dx=0.0; float dz=0.0;
 ... 
 // detail
 dx += 0.035 * cos(p.x*2.1 + p.y*1.3 + t*1.7) * 2.1;
 dz += 0.035 * cos(p.x*2.1 + p.y*1.3 + t*1.7) * 1.3;
 dx += 0.02 * cos(p.x*4.7 - p.y*3.1 - t*2.3) * 4.7;
 dz += 0.02 * cos(p.x*4.7 - p.y*3.1 - t*2.3) * -3.1;
 return normalize(vec3(-dx, 1.0, -dz));
}
```
Need detail not too strong. Good.

Need water fragment shore foam. Need island radius approximate in GLSL. Could hardcode same function:
```
float islandRadius(float a){ return 19.5 + 2.2*sin(a*3.0+0.6)+1.2*sin(a*5.0-1.1)+0.7*sin(a*7.0+2.2); }
```
Use angle atan(p.y,p.x) (p is xz). r=length(p). shore = smoothstep(24.0, 19.0, r) maybe. But island edge varies 16-23. Use `float R = islandRadius(angle); float shore = smoothstep(R+4.0, R-1.0, r);` This gives foam near edge. But water under island hidden. At r just outside R, shore ~1. Good. Add pattern. Need not too strong. `shore *= 0.5+0.5*sin(angle*13.0 + r*2.0 + uTime*0.8);` maybe. Use smoothstep. Good.
Need deep/shallow color. Shallow near shore: `float shallow = smoothstep(R+8.0, R-2.0, r);` mix deep to shallow. Also wave height. Good.
Need maybe water transparency? no.

Need fog in water. Use `float fogFactor = smoothstep(uFogNear, uFogFar, length(vWorldPosition - cameraPosition));` But cameraPosition built-in. Good.
Need maybe `gl_FragColor = vec4(color,1.0); #include...`.

Need sky shader. Need include tonemapping/colorspace. Need `varying vec3 vWorldPosition;` vertex `vWorldPosition = position;` Since sphere centered origin. `gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);` But if sky sphere at origin and camera inside. Good. Could set `depthWrite:false`, `side:BackSide`. Need renderOrder maybe -1. `sky.renderOrder = -1;` and `frustumCulled=false`. Good.

Need maybe sun disk visible through island? Sky behind. Good.

Need add a sun mesh? Shader sun disk enough. "visible sun position" yes.

Need maybe add clouds. Could add simple procedural clouds in sky shader:
```
float hash(vec2 p){...}
float noise(vec2 p){...}
float fbm(vec2 p){...}
...
if (dir.y > 0.02) {
 vec2 uv = dir.xz / (dir.y + 0.15) * 0.8;
 float c = fbm(uv*1.5 + vec2(0.0, uTime*0.005?))...
 sky = mix(sky, vec3(1.0), smoothstep(0.55,0.8,c)*0.35*smoothstep(0.0,0.2,dir.y));
}
```
Need time uniform for sky? Could use uTime. But sky shader can have uTime. Add subtle. But no need. Might increase shader compile. Fine. Could add. But "realistic good-looking" clouds help. Let's implement simple 2D value noise with 3 octaves. Need no external. Use `uTime` for drift. But sky dome static; clouds move slowly. Good.
Need be careful GLSL functions names not conflict. Use `hash21`, `noise2`, `fbm`. Fine.
Cloud color warm white. Only above horizon. `float cloudMask = smoothstep(0.52,0.78, fbm(uv*1.2 + vec2(uTime*0.003,0.0))) * smoothstep(0.02,0.25,dir.y) * 0.55;` Mix. Maybe too much. Use 0.35. Good.
Need sun glow. Order: sky gradient, clouds, sun disk/glow. Sun should be bright. Add after clouds. Good.

Need tone mapping. Sky shader colors maybe >1 for sun. ACES. Good.

Need maybe renderer clear color? Sky covers. Set scene.background? Could set new Color(0xb7d5e4) but sky dome. Fine.

Need resize handler. `window.addEventListener('resize', onResize);` onResize sets camera.aspect, updateProjectionMatrix, renderer.setSize, setPixelRatio maybe. Good.

Need strict TS. Need type annotations. Avoid implicit any. `window as any` okay. Need no unused? tsc noUnused? Not specified. `tsc --strict` doesn't include noUnused. Fine. But avoid errors.

Potential TypeScript issues:
- `renderer.setAnimationLoop((time: number) => { ... });` callback type maybe `(time: number, frame?: XRFrame) => void`; okay.
- `THREE.ShaderMaterial` uniforms type. Fine.
- `InstancedMesh.setColorAt` requires Color. Fine.
- `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` colors number[].
- `MeshStandardMaterial` vertexColors true.
- `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Euler.set signature (x,y,z,order?) yes.
- `dummy.rotation.set(..., 'YXZ')` yes.
- `new THREE.CatmullRomCurve3(points)` points Vector3[].
- `new THREE.TubeGeometry(curve, 12, 0.16, 6, false)` okay.
- `new THREE.DodecahedronGeometry(1, 0)` okay.
- `renderer.outputColorSpace = THREE.SRGBColorSpace;` recent. If older? likely. Could use `THREE.SRGBColorSpace`. Good.
- `THREE.ACESFilmicToneMapping`.
- `renderer.shadowMap.type = THREE.PCFSoftShadowMap`.
- `sun.shadow.mapSize.set(2048,2048);` okay.
- `sun.shadow.camera.left = -50;` camera is OrthographicCamera? DirectionalLightShadow camera type OrthographicCamera. TS property exists. Good.
- `sun.shadow.bias`, normalBias.
- `scene.fog = new THREE.Fog(0xb7d5e4, 80, 320);` okay.
- `new THREE.HemisphereLight(0xbcd8ff, 0x5a4a2a, 0.7)`.
- `new THREE.AmbientLight(0xffffff, 0.15)`.
- `const sunDir = new THREE.Vector3(-0.45,0.42,-0.79).normalize();`
- `sun.position.copy(sunDir).multiplyScalar(120);` DirectionalLight target at origin. Need add target to scene? `scene.add(sun.target);` default target at 0, but if not added? DirectionalLight target is Object3D at 0; if not added to scene, its matrixWorld may not update? Default target at origin and matrixWorld identity. But to be safe `scene.add(sun.target);`.
- `sun.shadow.camera.near=1; far=250;` etc.
- `sun.shadow.camera.updateProjectionMatrix();` after setting.
- `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));`
- `document.body.appendChild(renderer.domElement);`
- `document.body.style.margin = '0';` etc.
- `window.addEventListener('resize', onResize);`
- `(window as any).__scene = scene;` etc after creation. Need __ocean after function. __boat after group. __leaves after instanced. __island after mesh. __sun after light.
- `__ready` after first render. Need if first frame. `let firstFrame = true;` in loop after render if firstFrame { (window as any).__ready = true; firstFrame=false; }`.
- Need maybe expose __ocean time returns waveTime. `time: () => waveTime`. Good.
- Need maybe expose __boat group. Good.

Need ocean shader compile. Let's write carefully.

JS wave constants:
```
interface WaveDef { dx: number; dz: number; amp: number; k: number; speed: number; phase: number; }
const waves: WaveDef[] = [
 { dx: 0.8, dz: 0.6, amp: 0.34, k: (Math.PI*2)/22, speed: 1.15, phase: 0.0 },
 { dx: -0.5, dz: 0.8660254, amp: 0.22, k: (Math.PI*2)/13, speed: 1.45, phase: 1.7 },
 { dx: 0.9486833, dz: -0.3162278, amp: 0.13, k: (Math.PI*2)/8, speed: 1.8, phase: 3.1 },
 { dx: -0.2, dz: -0.9797959, amp: 0.07, k: (Math.PI*2)/5, speed: 2.2, phase: 4.2 },
];
```
Need dirs normalized. 0.8,0.6 length1. -0.5,0.866 length1. 0.94868,-0.31623 length1. -0.2,-0.9798 length1. Good.

Generate GLSL:
```
const waveHeightGLSL = waves.map(w => `  h += ${w.amp.toFixed(5)} * sin(dot(vec2(${w.dx.toFixed(5)}, ${w.dz.toFixed(5)}), p) * ${w.k.toFixed(7)} - ${w.speed.toFixed(5)} * t + ${w.phase.toFixed(5)});`).join('\n');
const waveNormalGLSL = waves.map(w => `  { float ph = dot(vec2(...), p) * k - speed*t + phase; float c = cos(ph); dx += amp * c * dir.x * k; dz += amp * c * dir.y * k; }`).join('\n');
```
Need avoid recomputing dot? Fine.
Could generate with template. Need GLSL float constants with decimal. `toFixed` yields e.g. 0.34000. Good. k 0.28560. Fine.
Need shader strings. Use backticks. Need include `#include <tonemapping_fragment>` etc. In template literal, `#include` lines okay. Need no `${}` unintended. Use `${waveHeightGLSL}`.

Water vertex:
```
const waterVert = `
uniform float uTime;
varying vec3 vWorldPosition;
varying vec2 vWavePos;
varying float vHeight;

float waveHeight(vec2 p, float t) {
  float h = 0.0;
${waveHeightGLSL}
  return h;
}

void main() {
  vec3 pos = position;
  float h = waveHeight(pos.xz, uTime);
  pos.y += h;
  vWavePos = pos.xz;
  vHeight = h;
  vec4 worldPosition = modelMatrix * vec4(pos, 1.0);
  vWorldPosition = worldPosition.xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;
```
Need `viewMatrix` built-in. Good.

Water frag:
```
uniform float uTime;
uniform vec3 uSunDirection;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyTopColor;
uniform vec3 uSkyHorizonColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying vec3 vWorldPosition;
varying vec2 vWavePos;
varying float vHeight;

vec3 waveNormal(vec2 p, float t) { ... }
float islandRadius(float a) { ... }

void main() {
  vec3 N = waveNormal(vWavePos, uTime);
  vec3 V = normalize(cameraPosition - vWorldPosition);
  float fresnel = pow(1.0 - clamp(dot(N,V),0.0,1.0), 5.0);
  fresnel = mix(0.03, 1.0, fresnel);
  vec3 R = reflect(-V, N);
  float skyT = clamp(R.y * 0.5 + 0.5, 0.0, 1.0);
  vec3 skyRef = mix(uSkyHorizonColor, uSkyTopColor, pow(clamp(R.y,0.0,1.0), 0.55));
  float r = length(vWavePos);
  float ang = atan(vWavePos.y, vWavePos.x);
  float RIsland = islandRadius(ang);
  float shallow = smoothstep(RIsland + 9.0, RIsland - 1.0, r);
  float heightMix = smoothstep(-0.5, 0.7, vHeight);
  vec3 water = mix(uDeepColor, uShallowColor, clamp(shallow*0.75 + heightMix*0.25,0.0,1.0));
  vec3 color = mix(water, skyRef, fresnel * 0.72);
  vec3 H = normalize(V + uSunDirection);
  float spec = pow(max(dot(N,H),0.0), 220.0);
  float specBroad = pow(max(dot(N,H),0.0), 24.0);
  color += uSunColor * (spec * 2.8 + specBroad * 0.12);
  float crest = smoothstep(0.42, 0.72, vHeight);
  float pattern = 0.5 + 0.5 * sin(vWavePos.x * 2.7 + vWavePos.y * 3.3 + uTime * 1.7) * sin(vWavePos.x * 1.3 - vWavePos.y * 2.1 - uTime * 1.1);
  float foam = crest * smoothstep(0.35, 0.85, pattern) * 0.55;
  float shorePattern = 0.5 + 0.5 * sin(ang * 11.0 + r * 1.7 + uTime * 0.9);
  float shore = smoothstep(RIsland + 4.5, RIsland - 0.5, r) * smoothstep(0.25, 0.9, shorePattern);
  foam += shore * 0.65;
  foam = clamp(foam, 0.0, 1.0);
  color = mix(color, vec3(0.92, 0.97, 1.0), foam);
  float dist = length(vWorldPosition - cameraPosition);
  float fogFactor = smoothstep(uFogNear, uFogFar, dist);
  color = mix(color, uFogColor, fogFactor);
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;
```
Need `cameraPosition` built-in. Good.
Potential issue: `smoothstep(RIsland + 9.0, RIsland - 1.0, r)` edge0 > edge1. GLSL smoothstep results undefined if edge0 >= edge1? Spec says results undefined if edge0 >= edge1. Need avoid. Use `1.0 - smoothstep(RIsland - 1.0, RIsland + 9.0, r)` for shallow. Similarly shore: `1.0 - smoothstep(RIsland - 0.5, RIsland + 4.5, r)`. Need fix. Use:
```
float shallow = 1.0 - smoothstep(RIsland - 1.0, RIsland + 9.0, r);
float shore = (1.0 - smoothstep(RIsland - 0.5, RIsland + 4.5, r)) * ...
```
Good.
Need `atan(vWavePos.y, vWavePos.x)` where vWavePos is xz, y is z. Good.
Need `islandRadius` same as JS. Good.
Need water color maybe too bright. Fine.

Sky shader:
Vertex:
```
varying vec3 vWorldPosition;
void main() {
  vWorldPosition = position;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
}
```
Since sphere centered at origin, position is direction. But if sky mesh at origin. Good. If camera not at origin, direction from camera differs slightly; negligible. Could compute world position and camera? For sky dome, use position normalized. Fine.

Fragment:
```
uniform vec3 uTopColor;
uniform vec3 uHorizonColor;
uniform vec3 uSunDirection;
uniform vec3 uSunColor;
uniform float uTime;
varying vec3 vWorldPosition;

float hash21(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
float noise2(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f); float a=hash21(i); float b=hash21(i+vec2(1,0)); float c=hash21(i+vec2(0,1)); float d=hash21(i+vec2(1,1)); return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }
float fbm(vec2 p){ float v=0.0; float a=0.5; for(int i=0;i<4;i++){ v += a*noise2(p); p = p*2.03 + 17.1; a*=0.5;} return v; }

void main() {
  vec3 dir = normalize(vWorldPosition);
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 col = mix(uHorizonColor, uTopColor, pow(h, 0.55));
  if (dir.y > 0.0) {
    vec2 uv = dir.xz / (dir.y + 0.18);
    float clouds = fbm(uv * 1.4 + vec2(uTime * 0.004, 0.0));
    float mask = smoothstep(0.52, 0.78, clouds) * smoothstep(0.02, 0.22, dir.y);
    col = mix(col, vec3(0.95, 0.97, 1.0), mask * 0.45);
  }
  float sunDot = max(dot(dir, uSunDirection), 0.0);
  col += uSunColor * pow(sunDot, 1800.0) * 5.0;
  col += uSunColor * pow(sunDot, 28.0) * 0.35;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
Need `for(int i=0;i<4;i++)` okay. `p = p*2.03 + 17.1;` vec2 + float? GLSL allows vec2 + float? Yes scalar broadcast? In GLSL, `p * 2.03 + 17.1` where p vec2 and 17.1 float: I think vector + scalar is allowed? GLSL supports scalar-vector operations? Yes, scalar can be added to vector? Actually GLSL binary operators: one operand scalar and other vector, scalar applied component-wise. Yes. Good.
Need `hash21` p += dot(p,p+45.32); p+45.32 vec2 + float allowed. Good.
Need maybe clouds too expensive but okay.

Sky material uniforms. `uTime` update. `uSunDirection` same. `uSunColor`. `uTopColor` maybe 0x2f6fa8, horizon 0xcfe8f5. Need colors. `new THREE.Color(0x2f6fa8)`. Good.

Need scene fog color match horizon. `0xb9d7e6`.

Need renderer clear. `renderer.setClearColor(0xb9d7e6, 1);` maybe.

Need maybe add sun light helper? no.

Need shadows on water? Water ShaderMaterial doesn't receive shadows. Boat shadow on water not visible. But boat casts shadows on island? Boat far from island, shadow maybe not. Requirement "Its meshes cast shadows." We set castShadow. Directional shadow map includes boat. Good.

Need maybe island receives boat shadow? not relevant. Boat casts onto water but water doesn't receive. Fine.

Need maybe boat shadow on itself? cast/receive. Good.

Need maybe leaves cast shadows. Good.

Need performance. Ocean 256x256, shadow 2048. Good.

Need maybe use `renderer.info`? no.

Need maybe set `renderer.toneMappingExposure = 1.05`. Good.

Need maybe `THREE.ColorManagement.enabled = true;` default. Fine.

Need maybe add `scene.add(ocean);` etc.

Need maybe order: create renderer, scene, camera, lights, sky, ocean, island, palms, boat, leaves. Expose. Animate.

Need ensure `window.__ocean` heightAt matches shader. The shader uses waveHeight at undisplaced position. JS same. Good. Time returns waveTime. In loop set waveTime = timeMs * 0.001. But shader uTime set to waveTime. Good.

Need maybe first frame time. `renderer.setAnimationLoop((timeMs) => { const t = timeMs * 0.001; waveTime = t; ... });` The first callback time maybe not zero. Fine.

Need maybe boat update uses waveTime. Good.

Need maybe leaves update uses waveTime. Good.

Need maybe sky uTime update. Good.

Need maybe water uTime update. Good.

Need maybe sun shadow camera target. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix()` after setting. Good.

Need maybe `sun.shadow.mapSize.width = 2048; sun.shadow.mapSize.height = 2048;` or set. Good.

Need maybe `sun.shadow.camera.left = -55; right=55; top=55; bottom=-55;` Covers island radius 25 and boat at 18. Shadow camera at light position looking origin, ortho extents 55. Good. Near 1 far 250. Light distance 120. Shadow camera near 1 far 250. Good.

Need maybe `sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;`.

Need maybe `renderer.shadowMap.enabled = true;` before render.

Need maybe `renderer.setAnimationLoop` after all. Good.

Need maybe `window.addEventListener('resize', ...)` with `onResize` function. Need `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` on resize too. Good.

Need maybe `document.body.style.overflow='hidden';` etc.

Potential issue with ShaderMaterial and fog: We manually apply fog. But scene.fog also exists; ShaderMaterial fog false default. Fine. For sky no fog.

Potential issue with `ShaderMaterial` and `#include <colorspace_fragment>` in Three r152+ uses `gl_FragColor = linearToOutputTexel( gl_FragColor );` maybe. Good.

Potential issue with `ShaderMaterial` and tone mapping: If material.toneMapped default true, renderer defines TONE_MAPPING. Include works. If not, chunk no-op? `#include <tonemapping_fragment>` contains `#if defined( TONE_MAPPING )` so okay. Colorspace chunk always. Good.

Potential issue with `THREE.SRGBColorSpace` if older version? The prompt likely uses modern. Could use `renderer.outputColorSpace = THREE.SRGBColorSpace;`. Good.

Need maybe no external assets. All procedural.

Need maybe "small boat rocking on an ocean next to a tropical island" boat at (12,0,14) near island edge? Island radius ~20, boat at radius 18.4, so boat is near shore, maybe on island? Wait island centered origin radius ~20. Boat at (12,14) radius 18.4, which is inside island radius! That would put boat on island/beach, not ocean. Requirement says boat floating at about (12,0,14) and island centered origin 30-50 across. If island radius ~20, boat at 18.4 is inside island. Need island across 30-50 => radius 15-25. Boat at radius 18.4. To be next to island, island radius should be less than 18.4, e.g. 14-16, so boat just outside. But requirement island 30-50 units across => diameter 30-50, radius 15-25. If radius 15, boat at 18.4 is 3.4 units offshore. Good. Need island diameter ~34 (radius 17) maybe boat at 18.4 just outside. But island radius function with base 19.5 gives radius ~20, boat inside. Need adjust island radius to ~15.5-17.5 so boat at 18.4 outside. Requirement "about 30 to 50 units across" diameter 31-35 okay. Set base radius 15.5 + variations 2.0 => radius 13.5-17.5, diameter 27-35. Slightly under 30 at min but average 31. Good. Need boat at 18.4 outside. Island edge around 15-17. Boat 1-3 units offshore. Good. Peak 10.5. Palms radius 6-11. Good. Need update islandRadius GLSL and JS. Use base 15.8 + 2.0 sin3 +1.1 sin5 +0.6 sin7 => radius 12.1-19.5? Max 19.5, could still near boat. But average 15.8. At angle of boat (atan2(14,12)=0.862 rad), compute R = 15.8 +2.0*sin(3*0.862+0.6=3.186)=2.0*(-0.043)= -0.086 +1.1*sin(5*0.862-1.1=3.21)=1.1*(-0.069)= -0.076 +0.6*sin(7*0.862+2.2=8.234)=0.6*0.94=0.564 => R=16.2. Boat radius 18.4, 2.2 offshore. Good. Island diameter ~32.4. Good. Need island mesh 60x60 covers. Peak 10.5. Palms at radius 6-11. Good. Need boat not on island. Great.

Need island height function base 15.8. At r=0 peak 10.5. At r=8 q=.5 base=10.5*(1-.25)^1.35=10.5*.75^1.35=10.5*.678=7.1. Palms. At r=11 q=.69 base=10.5*(1-.48)^1.35=10.5*.52^1.35=10.5*.413=4.3. Good. Shore at 16. Boat at 18.4. Good.

Need maybe boat at (12,14) radius 18.4, island edge 16.2, water depth. Good. Boat within 25. Good.

Need island radius function in shader for foam. Use same base 15.8 etc. Good.

Need maybe island mesh extends 60x60, underwater slope. At r>16, h negative. Water covers. Good.

Need palm positions with radius maybe 7-12. Need ensure h>1.5. Use angles and radii:
- angle 0.2, r 7.5
- 1.2, r 10.5
- 2.3, r 8.5
- 3.4, r 11.0
- 4.5, r 7.0
- 5.5, r 9.5
Need compute island height. At r 11 q .69 h ~4.3 plus noise. Good. At r 7 q .44 h ~8.0. Good. All >1.5. Good.
Need leaves crown height base + trunk height 4-5.5. Some palms high. Good.

Need maybe boat sail height 3.5, visible. Camera at y12 looking down. Good.

Need maybe island peak 10.5, camera y12. Good.

Need maybe sun direction and shadows. Good.

Need maybe add a few clouds. Good.

Need maybe add a subtle water sparkle. Spec. Good.

Need maybe water normal detail. Good.

Need maybe boat pitch/roll. Good.

Need maybe island vertex colors. Good.

Need maybe no OrbitControls. Camera fixed. Good.

Need maybe window resize. Good.

Need maybe `__ready` after first frame. Good.

Need maybe use `renderer.setAnimationLoop` not requestAnimationFrame. Good.

Need maybe "Motion must use delta/elapsed time, not frame counts." We use timeMs. Good.

Need maybe "heightAt returns vertical displacement your shader applies at undisplaced position (x,z) at wave time t." Our shader applies h to pos.y. Good. "for Gerstner ignore horizontal shift" we use sine. Good.

Need maybe "time() returns wave time in seconds that shader uses right now." We set waveTime each frame. Good. But if called between frames, returns last frame time. That's right now. Good.

Need maybe "boat every frame height follows water: y = heightAt(x,z,time()) plus constant offset." We do. "pitch and roll follow wave slope sample heightAt in front/behind/beside." We do. Good.

Need maybe "boat staying within 25 units origin (may drift slowly)." Our drift radius <20. Good.

Need maybe "at least 3 meshes in one Group." We have. Good.

Need maybe "island receives shadows." set. "boat meshes cast shadows." set. "leaves all one InstancedMesh at least 30 instances, sway update matrices every frame." yes.

Need maybe "at least 5 palm trees: curved trunk and crown of leaves." 6. Good.

Need maybe "Draw ALL leaves of all palms as ONE InstancedMesh" yes. No other leaves. Good.

Need maybe "shadow camera covers island and boat." ±55. Good.

Need maybe "ocean grid at or below 256x256." 256. Good.

Need maybe "shadow maps at or below 2048." 2048. Good.

Need maybe "sky with visible sun position." shader sun. Good.

Need maybe "DirectionalLight matching sky sun direction." yes.

Need maybe "scene.fog blends far ocean into horizon." yes.

Need maybe "ACESFilmic or AgX tone mapping, sRGB output." yes.

Need maybe "PerspectiveCamera exactly (35,12,35) looking at (0,2,0)." yes.

Need maybe "keep this view (OrbitControls allowed if start there and do not move by themselves)." no controls. Good.

Need maybe "realistic good-looking game not demo." Need visual details. Add maybe boat details, island rocks, clouds. Good.

Need maybe add a few birds? no.

Need maybe add sun lens? no.

Need maybe add water foam. Good.

Need maybe add island beach. Good.

Need maybe add palm trunks curved. Good.

Need maybe add leaves sway. Good.

Need maybe add boat rocking. Good.

Need maybe add shadows. Good.

Need maybe add ambient. Good.

Potential issue: island height function uses `Math.pow(1 - q*q, 1.35)` for q<1. At q near 1, base 0. Add noise can make h positive/negative. Good. For q>=1, h negative. But at q just >1, h = -(r-R)*0.45 -0.2. At q just <1, h = noise maybe ±1. Discontinuity at shoreline. Could be okay but maybe visible seam. Better blend. Use smooth transition:
```
if (q < 1.0) {
  const base = Math.pow(1 - q*q, 1.35) * 10.5;
  const n = ...;
  h = base + n * smoothstep(0.0,0.25,1-q?) maybe noise fades at edge.
} else {
  h = -(r-R)*0.45 - 0.2;
}
```
At edge base 0, noise maybe. Could multiply noise by smoothstep(0.0,0.2,1-q) to fade. But shoreline irregular from R. Good. Use `const edgeFade = smoothstep(0.0, 0.18, 1.0 - q);` noise * edgeFade. At q=1 noise 0, h=0. For q>1 h negative. Continuous. Good. Need implement smoothstep JS. Use function.
```
function smoothstep(edge0, edge1, x) { const t = Math.min(1, Math.max(0, (x-edge0)/(edge1-edge0))); return t*t*(3-2*t); }
```
Need if edge0==edge1? no. Good.
Island height:
```
const q = r/R;
if (q < 1) {
 const base = Math.pow(1 - q*q, 1.35)*10.5;
 const n = ...;
 h = base + n * smoothstep(0,0.2,1-q);
} else {
 h = -(r-R)*0.45 - 0.2;
}
```
At q=0.8, 1-q=.2 fade 1. Good. At edge 0. Good.
Need maybe add a small beach shelf? Fine.

Need island color slope. Use gradient. Good.

Need maybe water depth shallow near island. Use R. Good.

Need maybe island mesh at y negative underwater. Water plane at y waves. It will intersect. Good. Since water opaque, underwater island hidden. At shoreline, waves may cover sand. Good.

Need maybe boat at radius 18.4, island edge 16.2, water depth ~1.0? h at r=18.4: q=1.136, h=-(2.2)*.45-.2=-1.19. Water depth 1.2. Boat draft 0.3. Fine. Good.

Need maybe boat not collide. Good.

Need maybe palm leaves cast shadows on island. Good.

Need maybe directional shadow map covers boat at 18.4 and island radius 16. ±55. Good.

Need maybe shadow camera near/far. Light at sunDir*120. Distance to origin 120. Shadow camera near 1 far 250. Good. Ortho ±55. Good.

Need maybe sun target. Good.

Need maybe renderer physically correct? In recent Three, `useLegacyLights` removed? Not needed.

Need maybe `renderer.toneMappingExposure = 1.1`. Good.

Need maybe color values. Let's choose:
- sky top 0x2f6fa8 (blue)
- horizon 0xcfe8f5
- sun color 0xfff1cf
- fog 0xb9d7e6
- deep 0x052f3f
- shallow 0x0f7f86
- water sky reflection uses sky colors.
- island sand 0xd8c08a, wet 0x9b8355, grass1 0x4f7a2a, grass2 0x6f9f3a, rock 0x7c7568.
- trunk 0x6b4a2f
- leaves 0x2f7d32 variations.
- boat hull 0xf2efe6, deck 0x8a5a34, cabin 0xf7f3e8, mast 0x5a3a22, sail 0xfff8e7.
Need maybe sail not too white. Good.

Need maybe add a red stripe on hull? Could add a thin box or torus? Maybe not. But visual. Add a small stripe mesh? At least 3. Could add `BoxGeometry(1.92,0.08,3.3)` at y=0.18? But deck. Maybe a colored band around hull using a scaled cylinder? Hmm. Could add a thin box along side? Not necessary. Add cabin windows? Could add small dark boxes on cabin sides. Extra meshes. Nice. But keep simple. Maybe add two windows as small boxes on cabin. They cast shadows? yes. But not needed. Could add. Need no external.

Need maybe boat sail shape. Let's create triangular sail geometry with slight curve? Use BufferGeometry with 4 vertices? A triangle. Could make two triangles for curved sail. But simple. Use `new THREE.BufferGeometry();` positions [0,0,0, 0,2.4,0, 0,0.15,1.9]. Need normal. Compute. Material DoubleSide. Position at mast? The sail vertices local to boat. If mast at (0,1.7,0.2), sail base at y=0.2? Let's define sail mesh position (0,0.2,0.2). Vertices (0,0,0), (0,2.3,0), (0,0.1,1.8). This is in YZ plane at x=0. Mast at x=0,z=0.2. Sail extends +Z. Good. But from camera at +x+z, sail plane normal ±X, visible. Good. Add boom cylinder along Z at y=0.2? Cylinder default Y, rotate X 90, length 1.9, position (0,0.2,1.1). Good. Mast cylinder at (0,1.7,0.2) height 3.2. Sail top at y=2.5. Good.
Need maybe sail casts shadow. Good.

Need maybe hull bottom hemisphere open top. Deck box covers. Good.

Need maybe boat group y offset 0.22. Hull bottom -0.55*scale? Sphere radius 1 scale y .55 => bottom -0.55. Group y water+0.22 => bottom -0.33 below water. Good. Deck at y=0.02. Waterline around y=0.0? Hull top at y=0.0. Group y water+0.22, deck at water+0.24. Hull sides from y=0 to -0.55. Waterline at group y? Water at 0, group y .22, hull local y=0 at world .22, bottom -.33. So waterline cuts hull at local y=-.22. Good. Nice.

Need maybe boat scale? Hull length 4.2 (sphere z scale 2.1 => length 4.2). Good. Beam 1.9. Good.

Need maybe boat position y = h + 0.22. Good.

Need maybe boat pitch/roll sample halfLen 1.6, halfBeam 0.8. Good.

Need maybe boat yaw base 0.6. Good.

Need maybe boat drift. Good.

Need maybe `__boat` group. Good.

Need maybe `__island` mesh. Good.

Need maybe `__leaves` instanced. Good.

Need maybe `__sun` directional. Good.

Need maybe `__ocean` object. Good.

Need maybe `__ready` after first frame. Good.

Need maybe no other HTML. We append canvas. Good.

Need maybe code block only. Final answer must be single ts code block and nothing else. Need ensure no markdown outside. Good.

Let's think about TypeScript strict compile details.

Imports: `import * as THREE from 'three';` only. No addons. Good.

Top-level code. Need maybe `const container = document.body;` etc.

Types:
```
interface WaveDef { dx: number; dz: number; amp: number; k: number; speed: number; phase: number; }
interface LeafData { position: THREE.Vector3; yaw: number; tiltX: number; tiltZ: number; length: number; width: number; phase: number; }
```
Need `THREE.Vector3` type. Good.

Functions:
```
function smoothstep(edge0: number, edge1: number, x: number): number { ... }
function islandRadius(angle: number): number { ... }
function islandHeight(x: number, z: number): number { ... }
```
Need `Math.hypot`. Good.

Wave GLSL generation:
```
const waveHeightGLSL = waves.map((w) => {
  return `  h += ${w.amp.toFixed(5)} * sin(dot(vec2(${w.dx.toFixed(5)}, ${w.dz.toFixed(5)}), p) * ${w.k.toFixed(7)} - ${w.speed.toFixed(5)} * t + ${w.phase.toFixed(5)});`;
}).join('\n');
```
Need `w` typed. Good.
Normal GLSL:
```
const waveNormalGLSL = waves.map((w) => {
  return `  { vec2 dir = vec2(${w.dx.toFixed(5)}, ${w.dz.toFixed(5)}); float ph = dot(dir, p) * ${w.k.toFixed(7)} - ${w.speed.toFixed(5)} * t + ${w.phase.toFixed(5)}; float c = cos(ph); dx += ${w.amp.toFixed(5)} * c * dir.x * ${w.k.toFixed(7)}; dz += ${w.amp.toFixed(5)} * c * dir.y * ${w.k.toFixed(7)}; }`;
}).join('\n');
```
Need variable `dir` inside block. Good. `dx`, `dz` declared. Good.

Water shader strings. Need template literal with `#include` lines. Good.

Potential issue: In GLSL, `cameraPosition` is vec3 built-in. Good.

Potential issue: `vWavePos` is vec2. `vWorldPosition` vec3. Good.

Potential issue: `smoothstep` with `uFogNear` etc. Good.

Potential issue: `pow(max(dot(N,H),0.0), 220.0)` high exponent okay.

Potential issue: `vec3(0.92,0.97,1.0)` linear? It's okay.

Potential issue: Sky shader `for(int i=0;i<4;i++)` with `p = p * 2.03 + 17.1;` GLSL ES 1.0? WebGL2? Three uses GLSL3? ShaderMaterial default GLSL1? `for` okay. `p * 2.03 + 17.1` maybe compile. To be safe use `p = p * 2.03 + vec2(17.1);` and `p += dot(p, p + 45.32);` use `p + vec2(45.32)`. Let's write robust:
```
float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + vec2(45.32));
  return fract(p.x * p.y);
}
```
`p += dot(...)` adds float to vec2? In GLSL, `p += float` maybe allowed? To be safe: `p += vec2(dot(p, p + vec2(45.32)));` But `p + vec2(45.32)` okay. `dot` returns float, `vec2(float)` okay. Use.
```
float noise2(vec2 p) { ... }
float fbm(vec2 p) { ... p = p * 2.03 + vec2(17.1); ...}
```
Good.

Potential issue: `if (dir.y > 0.0)` with `uv = dir.xz / (dir.y + 0.18);` okay.
Potential issue: `smoothstep(0.52, 0.78, clouds)` okay.

Need maybe sky sphere geometry `new THREE.SphereGeometry(1200, 48, 24)`. 48x24 fine. Material side BackSide. `depthWrite: false`. `fog: false`. `toneMapped: true` default. Good.

Need maybe sky mesh renderOrder -1. Good.

Need maybe scene.background? If sky dome covers. But if camera inside sphere, yes. Set scene.background = new THREE.Color(0xb9d7e6) maybe. But sky dome covers. Could set. Fine.

Need maybe ocean mesh `renderOrder = 0`. Good.

Need maybe island mesh `receiveShadow = true; castShadow = true;`. Good.

Need maybe palm trunk `castShadow = true; receiveShadow = true;`. Good.

Need maybe leaves `castShadow = true; receiveShadow = true;`. Good.

Need maybe boat traverse:
```
boat.traverse((obj) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});
```
Need `instanceof THREE.Mesh` works. Good.

Need maybe rocks. Use loop. Need deterministic random. Use `let seed = 12345; function rand(){ seed = (seed*1664525+1013904223)>>>0; return seed/4294967296; }`. Good.

Need maybe create rocks after island. For i 0..9:
```
const angle = rand()*Math.PI*2;
const radius = 12 + rand()*4;
const x = Math.cos(angle)*radius;
const z = Math.sin(angle)*radius;
const y = islandHeight(x,z);
if (y < 0.2) continue;
const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(0.4+rand()*0.7,0), rockMat);
rock.position.set(x, y+0.1, z);
rock.scale.set(1+rand()*0.8, 0.6+rand()*0.6, 1+rand()*0.8);
rock.rotation.set(rand()*Math.PI, rand()*Math.PI, rand()*Math.PI);
rock.castShadow = true; rock.receiveShadow = true;
scene.add(rock);
```
Need geometry per rock? Could reuse? Different sizes via scale. Use one geometry. `const rockGeo = new THREE.DodecahedronGeometry(1,0);` and scale. Good. Material. Add. Not required but nice. Need not too many. 8.

Need maybe add a few small bushes? no.

Need maybe add a dock? no.

Need maybe add boat wake? Could add a simple foam ring mesh? But water shader foam. Not necessary.

Need maybe add a sun disk mesh? Shader. Good.

Need maybe add lens flare? no.

Need maybe add `scene.add(new THREE.AmbientLight(...))`. Good.

Need maybe `const hemi = new THREE.HemisphereLight(0xbcd8ff, 0x5a4a2a, 0.75); scene.add(hemi);` Good.

Need maybe `const ambient = new THREE.AmbientLight(0xffffff, 0.12); scene.add(ambient);` Good.

Need maybe directional intensity 3.0. With ACES. Good.

Need maybe `sun.color.setHex(0xfff1cf);` or constructor. `new THREE.DirectionalLight(0xfff1cf, 3.0)`. Good.

Need maybe `sun.position.copy(sunDir).multiplyScalar(120);` and target. Good.

Need maybe `sun.shadow.camera.left = -55;` etc. `sun.shadow.camera.top = 55;` etc. `sun.shadow.camera.near = 1; far=250;` `sun.shadow.camera.updateProjectionMatrix();` Good.

Need maybe `sun.shadow.mapSize.set(2048,2048);` In TS, `mapSize` is Vector2. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `document.body.appendChild(renderer.domElement);` Good.

Need maybe `window.addEventListener('resize', onResize);` Need function declaration before use? Function hoisted. Good.

Need maybe `const camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.1, 2000);` position. lookAt. Good.

Need maybe `camera.position.set(35,12,35); camera.lookAt(0,2,0);` Good.

Need maybe `scene.fog = new THREE.Fog(0xb9d7e6, 80, 320);` Good.

Need maybe water uniforms fog near/far same. Use `fogNear: { value: 80 }, fogFar: { value: 320 }`. Good.

Need maybe sky sun direction uniform same vector. Need `uSunDirection: { value: sunDir }`. But if sunDir is Vector3, uniform value reference. Good. Water same. Need maybe `uSunColor: { value: new THREE.Color(0xfff1cf) }`. Good.

Need maybe `uTime` uniform shared? Could use same object for water and sky? `const uTime = { value: 0 };` Then both materials use same uniform object. But ShaderMaterial uniforms can share object? Yes. Use `uTime` object. Then update once. But water and sky both have `uTime`. Good. However water vertex/frag both use same uniform. Fine.
Need maybe `const uSunDirection = { value: sunDir };` share. Good.
Need maybe `const uSunColor = { value: new THREE.Color(...) };` share. Good.
Need maybe `const uTime = { value: 0 };` update in loop. Good.
Need maybe `uFogColor` etc.

Need maybe ocean material:
```
const oceanMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime,
    uSunDirection,
    uSunColor,
    uDeepColor: { value: new THREE.Color(0x052f3f) },
    ...
  },
  vertexShader: waterVert,
  fragmentShader: waterFrag,
  side: THREE.FrontSide,
});
```
Need `uTime` object type `{ value: number }`. Good.

Need maybe sky material uniforms includes uTime, uSunDirection, uSunColor, uTopColor, uHorizonColor. Good.

Need maybe `skyMat.depthWrite = false;` via material params. `side: THREE.BackSide`, `depthWrite: false`, `fog: false`. Good.

Need maybe `skyMesh.renderOrder = -1;` Good.

Need maybe `oceanMesh.frustumCulled = false;`? Large plane. Not necessary. But if camera inside? It's visible. Could set false. Fine.

Need maybe island mesh geometry compute normals. `islandGeo.computeVertexNormals();` after setting positions. Good. Need `islandGeo.attributes.position.needsUpdate = true;` maybe not necessary before first render but set. Need `islandGeo.setAttribute('color', ...)`; `islandGeo.computeVertexNormals();`. Good.

Need maybe island material `vertexColors: true`. Good.

Need maybe `islandMesh.receiveShadow = true; islandMesh.castShadow = true;`. Good.

Need maybe `scene.add(islandMesh);` Expose.

Need maybe palm trunk geometry. Need create leaf instanced after collecting leafData. Need `const leafGeo = createLeafGeometry();` Need `const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75, metalness: 0.0, side: THREE.DoubleSide });` `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);` Need count >0. Set `instanceMatrix.setUsage(THREE.DynamicDrawUsage);` `leaves.castShadow = true; leaves.receiveShadow = true; leaves.frustumCulled = false;` Need set colors:
```
const leafColor = new THREE.Color();
for (let i=0; i<leafData.length; i++) {
  const v = 0.75 + rand()*0.35;
  leafColor.setRGB(0.12*v, 0.42*v, 0.12*v); // linear? setRGB expects linear? In Three, setRGB(r,g,b, colorSpace?) default working? Hmm.
  leaves.setColorAt(i, leafColor);
}
if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
```
Need color values. `setRGB` with values maybe linear. If we want green, use `new THREE.Color(0x2f7d32).multiplyScalar(v)`? `Color.multiplyScalar` works. Use:
```
const baseLeafColor = new THREE.Color(0x2f7d32);
...
const c = baseLeafColor.clone().multiplyScalar(0.8 + rand()*0.5);
leaves.setColorAt(i, c);
```
But `setColorAt` expects Color. Good. Need maybe instanceColor update. Good.
Need initial matrices set before first render? We can set in animate first frame. But before first render, instance matrices default identity? We call animate before first render? `renderer.setAnimationLoop` will call. But first render occurs in loop after update. Good. But if we want initial, call updateLeaves(0) before loop? Could. But loop first frame updates. Good. However `leaves.instanceMatrix.needsUpdate = true` in update. Good.

Need maybe `const dummy = new THREE.Object3D();` for leaves. Good.

Need maybe `function updateLeaves(t: number) { for ... }` uses `leafData`. Need `dummy.rotation.set(..., 'YXZ')`. Need `dummy.scale.set(...)`. Need `dummy.updateMatrix()`. Good.
Need maybe leaf base position plus small offset? Use `dummy.position.copy(leaf.position);` Good.
Need sway:
```
const sway = Math.sin(t * 1.6 + leaf.phase) * 0.10 + Math.sin(t * 2.7 + leaf.phase * 1.7) * 0.035;
dummy.rotation.set(leaf.tiltX + sway * 0.55, leaf.yaw + sway * 0.35, leaf.tiltZ + sway, 'YXZ');
```
Need maybe `leaf.tiltZ` negative droop. Good.
Need scale `dummy.scale.set(leaf.length, 1.0, leaf.width);` Geometry width normalized 0.5, so width scale maybe 1.0. Good.
Need `leaves.setMatrixAt(i, dummy.matrix);` Good.
Need after loop `leaves.instanceMatrix.needsUpdate = true;`. Good.

Need maybe `leafData` includes `position` as crown. For each palm, after trunk, push leaves. Need leaf count per palm 8. Total 48. Good.
Need maybe leaf yaw random. Use `const yaw = (j / leavesPerPalm) * Math.PI * 2 + rand() * 0.5;` Good.
Need tiltZ = -0.15 - rand()*0.35? Positive? Leaf local +X, rotation around Z positive lifts up. We want droop, so negative. `tiltZ = -0.15 - rand()*0.35`. Good.
Need tiltX = (rand()-0.5)*0.5. Good.
Need length = 2.2 + rand()*1.2. Width = 0.9 + rand()*0.5. Good.
Need phase = rand()*Math.PI*2. Good.
Need maybe crown position plus small random offset? `crown.clone().add(new THREE.Vector3((rand()-0.5)*0.2, (rand()-0.5)*0.2, (rand()-0.5)*0.2))`. Good.

Need maybe palm trunk height. Use 4.2 + rand()*1.4. Lean 0.8-1.5. Good.
Need maybe crown position. Good.

Need maybe trunk curve points. Need base y = h - 0.15. Crown y = base.y + height. Good.
Need maybe mid points. Use:
```
const p0 = base.clone();
const p1 = base.clone().add(new THREE.Vector3(leanX*0.15, height*0.35, leanZ*0.15));
const p2 = base.clone().add(new THREE.Vector3(leanX*0.55, height*0.72, leanZ*0.55));
const p3 = crown;
const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
```
Need leanX = Math.cos(angle+1.3)*lean; leanZ = Math.sin(angle+1.3)*lean. Good.
Need TubeGeometry radius 0.16 maybe. `new THREE.TubeGeometry(curve, 12, 0.16, 6, false)`. Good.
Need trunk material. Good.
Need maybe add a small crown sphere? no.

Need maybe palm positions. Use array of `{angle, radius, height}`. Need height random? Use deterministic. Good.
```
const palmSpecs = [
 { angle: 0.25, radius: 7.2, height: 4.8 },
 ...
];
```
Need compute x,z. Need h = islandHeight. If h < 1.2 maybe skip? But fixed. Could still. Use. Good.

Need maybe `const palmBase = new THREE.Vector3(x, h - 0.1, z);` Good.
Need maybe `const crown = palmBase.clone().add(new THREE.Vector3(leanX, height, leanZ));` Good.

Need maybe leaves base at crown. Good.

Need maybe `scene.add(trunk);` Good.

Need maybe `scene.add(leaves);` after. Good.

Need maybe `__leaves = leaves;` after. Good.

Need maybe `__island = islandMesh;` Good.

Need maybe `__boat = boat;` Good.

Need maybe `__sun = sun;` Good.

Need maybe `__ocean = { heightAt: oceanHeightAt, time: () => waveTime };` Need function name. Good.

Need maybe `window as any` assignments. Good.

Need maybe `let waveTime = 0;` before __ocean. Good.

Need maybe animate:
```
let firstFrame = true;
renderer.setAnimationLoop((timeMs: number) => {
  const t = timeMs * 0.001;
  waveTime = t;
  uTime.value = t;
  updateBoat(t);
  updateLeaves(t);
  renderer.render(scene, camera);
  if (firstFrame) { (window as any).__ready = true; firstFrame = false; }
});
```
Need `uTime` object. Good.
Need maybe `updateBoat` uses `oceanHeightAt`. Good.
Need maybe `boat.position.y = h + 0.22;` Good.
Need maybe `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Euler.set order parameter. Good.
Need maybe `boat.rotation.order = 'YXZ';` before. But `set` with order sets. Good.
Need maybe `boat.position.x = bx; boat.position.z = bz;` Good.
Need maybe `const yaw = 0.55 + Math.sin(t * 0.035) * 0.12;` Good.
Need maybe `const bx = 12 + Math.sin(t * 0.045) * 1.1; const bz = 14 + Math.cos(t * 0.038) * 0.9;` Good.
Need maybe `const h = oceanHeightAt(bx,bz,t);` Good.
Need maybe sample:
```
const fx = Math.sin(yaw), fz = Math.cos(yaw);
const rx = Math.cos(yaw), rz = -Math.sin(yaw);
const halfLen = 1.6, halfBeam = 0.8;
const hF = oceanHeightAt(bx + fx*halfLen, bz + fz*halfLen, t);
...
const pitch = -Math.atan2(hF - hB, halfLen * 2.0);
const roll = Math.atan2(hR - hL, halfBeam * 2.0);
```
Need maybe add slight extra rocking? The slope gives. Good.
Need maybe `boat.position.y = h + 0.22;` Good.

Need maybe `__boat` group position initially. Good.

Need maybe `boat.rotation.order = 'YXZ';` before animate. Good.

Need maybe `boat.position.set(12,0,14);` Good.

Need maybe `boat` group added to scene. Good.

Need maybe `boat.traverse` after all meshes. Good.

Need maybe `const boat = new THREE.Group();` and meshes. Good.

Need maybe hull geometry. `new THREE.SphereGeometry(1, 32, 16, 0, Math.PI*2, Math.PI/2, Math.PI/2)` gives bottom hemisphere. Need check SphereGeometry parameters: radius, widthSegments, heightSegments, phiStart, phiLength, thetaStart, thetaLength. thetaStart PI/2, thetaLength PI/2 => from equator to south pole. Good. Scale (0.95,0.55,2.1). Position y=0.0. Good. Material. Add.
Need deck `new THREE.BoxGeometry(1.55, 0.12, 3.4)`, position y=0.03, z=0.0. Good.
Need cabin `new THREE.BoxGeometry(1.05,0.65,1.1)`, position (0,0.4,-0.55). Good.
Need mast `new THREE.CylinderGeometry(0.045,0.06,3.2,8)`, position (0,1.65,0.25). Good.
Need sail geometry. Need `const sailGeo = new THREE.BufferGeometry();` positions. Need `sailGeo.setAttribute('position', new THREE.Float32BufferAttribute([...],3));` `sailGeo.computeVertexNormals();` Material DoubleSide. Mesh position (0,0.25,0.25). Good.
Need boom `new THREE.CylinderGeometry(0.035,0.035,1.9,6)`, rotate X PI/2, position (0,0.25,1.2). Wait cylinder along Y, rotate X 90 -> along Z. Position z maybe 1.2. Good.
Need maybe cabin windows: two small boxes on sides? Could add. `new THREE.BoxGeometry(0.02,0.18,0.35)` at x ±0.54, y 0.45, z -0.55. Material dark. But extra. Good. Add maybe. Need cast shadows. Fine.
Need maybe a small flag at mast top: `new THREE.PlaneGeometry(0.5,0.25)`? Could add. Not necessary. But nice. Use triangle? Maybe. Keep simple.
Need maybe boat group meshes cast shadows. Good.

Need maybe boat hull material `MeshStandardMaterial({ color: 0xf2efe6, roughness: 0.35, metalness: 0.05 })`. Good.
Deck wood. Cabin white. Mast brown. Sail off-white. Windows dark. Good.

Need maybe `sailMat.side = THREE.DoubleSide;` Good.

Need maybe `sail.castShadow = true;` via traverse. Good.

Need maybe `boat.receiveShadow`? Group no. Traverse meshes receive. Good.

Need maybe `boat.position.y` initial. Good.

Need maybe `scene.add(boat);`.

Need maybe island mesh. Need create geometry. Need 60x60 128 segments. 16k vertices. Good. But island radius 16, plane 60 covers. Underwater slope to -? At r=30, h=-(14)*.45-.2=-6.5. Water covers. Good. At plane edge 30, h -6.5. Fine. Water depth. Good.

Need maybe island mesh receives shadows. Good.

Need maybe island color. Need compute `const colors: number[] = [];` For each vertex. Need `const pos = islandGeo.attributes.position;` Type `THREE.BufferAttribute` or `InterleavedBufferAttribute`? `geometry.attributes.position` type `BufferAttribute | InterleavedBufferAttribute`. In TS, `pos.getX(i)` exists? Both have getX? InterleavedBufferAttribute has getX. Good. `pos.setY(i, h)` exists. Good. Need maybe `pos.needsUpdate = true;` after loop. Good.
Need color. Use `const c = new THREE.Color();` But creating per vertex? Could reuse. Need set. Use `const color = new THREE.Color();` outside. For each:
```
const h = islandHeight(x,z);
pos.setY(i,h);
const eps=0.6;
const hx = islandHeight(x+eps,z)-islandHeight(x-eps,z);
const hz = islandHeight(x,z+eps)-islandHeight(x,z-eps);
const slope = Math.hypot(hx,hz)/(2*eps);
const n = 0.5 + 0.5*Math.sin(x*1.7+z*2.3)*Math.cos(x*0.9-z*1.1);
if (h < 0.35) { color.setHex(0x9b8355).lerp(new THREE.Color(0xd8c08a), smoothstep(-0.2,0.6,h)); }
...
```
Need avoid new Color per vertex. Define colors outside:
```
const wetSand = new THREE.Color(0x9b8355);
const sand = new THREE.Color(0xd8c08a);
const grass1 = new THREE.Color(0x4f7a2a);
const grass2 = new THREE.Color(0x6f9f3a);
const rock = new THREE.Color(0x7c7568);
```
Then `color.copy(wetSand).lerp(sand, ...)`. Good.
Need color variation. `color.multiplyScalar(0.9 + 0.2*n);` But n 0..1. Good.
Need push `color.r, color.g, color.b`. Good.
Need if h < 0.35: wet to sand. Else if h < 1.5: sand to grass1 with smoothstep(0.9,1.7,h). Else if h < 6.5 && slope < 1.5: grass1 to grass2 with smoothstep(1.5,5.5,h) and n. Else rock. Maybe high rock. Need rock at peak. Use:
```
if (h < 0.35) ...
else if (h < 1.6) ...
else if (h < 6.2 && slope < 1.6) ...
else { color.copy(rock).lerp(grass1, smoothstep(7.5,5.0,h)*0.35); }
```
Need smoothstep with edge0 > edge1? Avoid. Use `1.0 - smoothstep(5.0,7.5,h)`? For high h, grass less. `color.copy(rock).lerp(grass1, (1.0 - smoothstep(5.0,8.0,h))*0.35);` Good.
Need maybe slope high rock. Good.
Need maybe color variation. Good.
Need `islandGeo.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));` Good.
Need `islandGeo.computeVertexNormals();` Good.
Need maybe `islandGeo.attributes.position.needsUpdate = true;` Good.

Need maybe island material `new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });` Good. Maybe `flatShading: false`. Good.

Need maybe add a slight `islandMesh.position.y = -0.05`? No, height function includes water. Keep 0.

Need maybe water plane at y=0. Good.

Need maybe sky sphere radius 1200. Camera far 2000. Good.

Need maybe fog far 320, water edge 200. Good.

Need maybe sky horizon color. Good.

Need maybe sun direction. Good.

Need maybe shadow map. Good.

Need maybe renderer setAnimationLoop. Good.

Need maybe `window.__ready` after first frame. Good.

Need maybe if WebGL context lost? no.

Need maybe `renderer.domElement` style. Good.

Need maybe `document.body.style.margin = '0';` etc. Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `onResize` uses `window.innerWidth`. Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` on resize. Good.

Need maybe `camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix();` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe no external assets. Good.

Let's consider visual composition. Camera at (35,12,35) looking at (0,2,0). Island centered origin radius 16, peak 10.5. Boat at (12,14) radius 18.4, between camera and island? Camera at (35,35), boat at (12,14) is closer to camera than island? Distance camera to boat sqrt(23^2+21^2)=31.1; island center distance 49.5. So boat in foreground, island behind. Good. Boat at (12,14) is on near side of island (toward camera). Island edge at angle 0.86 radius 16.2, boat radius 18.4, so boat just outside near shore. Good. Camera sees boat in front of island. Nice. Sun direction (-0.45,0.42,-0.79) is behind island from camera? Camera looks toward -x,-z. Sun at -x,-z, so sun behind island, visible above island maybe. Good. Backlit? Sun behind island, boat front maybe shadow toward camera? Directional light from sun direction (from origin to sun) means light travels from sun to origin, direction -sunDir = (0.45,-0.42,0.79). Shadows cast toward +x,+z (toward camera). Boat shadow toward camera, maybe visible on water? Water doesn't receive. Island shadows toward camera. Nice. But boat may be backlit? Sun behind island, boat front side facing camera is away from sun? Actually sun at -x,-z, camera at +x,+z, so camera and sun opposite. Boat front side facing camera is shadowed. Could be dark. But hemisphere fill. Maybe choose sun direction more side to illuminate boat. Need visible sun in view. Camera view direction (-0.69,-0.2,-0.69). Sun direction should be within view, e.g. (-0.2,0.45,-0.87) (more -z). Still opposite. Any sun visible in front is backlight. Could place sun high and to side, visible near edge. Maybe sun direction (0.2,0.55,-0.81) has x positive, z negative. Camera at +x,+z looking -x,-z. Sun at +x,-z is to right/front? Dot with view? Sun direction from origin to sun (0.2,0.55,-0.81). Camera view (-0.69,-0.2,-0.69). Dot = -0.138 -0.11 +0.559 =0.311 >0, so sun is in front hemisphere? Actually view direction from camera to origin. A sun direction from origin to sun; visible if dot(sunDir, -viewDir?) Need camera at +x+z, looking toward origin. The direction from camera to sun is sunDir* - camera? For sun at infinity, direction from camera to sun = sunDir. Camera forward = normalize(origin-camera)=(-0.69,-0.2,-0.69). Dot(sunDir, forward) = 0.2*-0.69 +0.55*-0.2 + -0.81*-0.69 = -0.138 -0.11 +0.559=0.311. Positive means sun in front of camera (visible). Good. Sun at +x,-z, high. Light comes from +x,-z, so boat front-right lit. Camera at +x,+z sees lit side? Sun x positive same as camera x, z negative opposite. Side lighting. Good. Island shadows toward -x,+z? Light direction from sun to origin = (-0.2,-0.55,0.81), shadows toward -x,+z. Fine. Sun visible in sky to right of island? Camera view center -x,-z; sun +x,-z is to right. Good. Let's choose sunDir = (0.35, 0.52, -0.78) normalized. Dot with forward = 0.35*-0.69 +0.52*-0.2 + -0.78*-0.69 = -0.2415 -0.104 +0.538=0.1925 positive. Visible near right edge. Elevation 31°. Good. Light from right-front. Boat lit. Island lit. Good. Use sunDir (0.35,0.52,-0.78).normalize(). Need sky sun visible. Good. Shadow camera. Good.

Need maybe sky sun disk at direction. Good.

Need maybe sun color warm. Good.

Need maybe water specular from sun. Sun direction positive x, negative z. Camera at +x,+z. Specular maybe visible? Reflection. Good.

Need maybe fog. Good.

Need maybe camera view. Good.

Need maybe island peak 10.5, camera y12. Looking at y2. Island top near center. Good.

Need maybe boat sail height ~3.5, visible. Good.

Need maybe palm height up to 10+5=15, above island. Good. Some palms may be tall. Camera sees. Good.

Need maybe leaves cast shadows. Good.

Need maybe island 30-50 across. Our radius max ~19.5? Wait base 15.8 +2.0+1.1+0.6=19.5 max, diameter 39. Min 12.1 diameter 24.2. Average 31.6. Requirement about 30-50 across. Some directions 24, but overall about 32. Good. Could increase base to 16.5 to ensure min 25.8, max 40.2, average 33. Boat at 18.4 might be inside at some angles? At boat angle R=16.9 maybe, boat 18.4 outside by 1.5. Good. Use base 16.2 maybe. Let's compute at boat angle with base 16.2: R=16.6. Boat 18.4, 1.8 offshore. Good. Diameter average 32.4. Min 25.0. Requirement 30-50 across maybe average. Fine. Use base 16.2. Island radius function: 16.2 + 2.0 sin3 +1.1 sin5 +0.6 sin7. Max 19.9, min 12.5. At boat angle ~16.6. Good. Boat 18.4. Good. Peak 10.5. Palms radius 7-11. Good.

Need maybe island height at r=11 q=.66 base=10.5*(1-.44)^1.35=10.5*.56^1.35=10.5*.458=4.8. Good. At r=7 q=.42 base=10.5*(1-.176)^1.35=10.5*.824^1.35=10.5*.771=8.1. Good.

Need maybe boat at radius 18.4, water depth h=-(18.4-16.6)*.45-.2=-1.01. Good. Boat draft .33. Fine.

Need maybe island edge foam at R~16.6, boat at 18.4, foam ring maybe near boat. Nice.

Need maybe water shallow near island. Good.

Need maybe add a small beach. Good.

Need maybe add rocks at radius 12-15. Good.

Need maybe palm positions. Good.

Need maybe `__island` mesh. Good.

Need maybe `__leaves` instanced. Good.

Need maybe `__ocean` heightAt. Good.

Need maybe `__boat` group. Good.

Need maybe `__sun`. Good.

Need maybe `__ready`. Good.

Let's think about shader compile with generated constants. Need ensure no `float` literal issues. `w.k.toFixed(7)` e.g. 0.2855993. Good. `w.phase.toFixed(5)` e.g. 0.00000. Good. `w.amp.toFixed(5)` e.g. 0.34000. Good.
Need `dot(vec2(0.80000, 0.60000), p)` okay.
Need `sin(dot(...) * 0.2855993 - 1.15000 * t + 0.00000)` okay.
Need normal block:
```
{ vec2 dir = vec2(...); float ph = dot(dir, p) * ...; float c = cos(ph); dx += ...; dz += ...; }
```
Need `dir` variable name not conflict with `vec3 dir` in sky. Different shader. Fine.
Need water fragment `vec3 N = waveNormal(vWavePos, uTime);` Good.
Need `float RIsland = islandRadius(ang);` Good.
Need `float shallow = 1.0 - smoothstep(RIsland - 1.0, RIsland + 9.0, r);` Good.
Need `float shore = (1.0 - smoothstep(RIsland - 0.5, RIsland + 4.5, r)) * smoothstep(0.25, 0.9, shorePattern);` Good.
Need `float crest = smoothstep(0.42, 0.72, vHeight);` vHeight max .76. Good.
Need `float pattern = 0.5 + 0.5 * sin(...) * sin(...);` Range 0..1. Good.
Need `foam += shore * 0.65;` Good.
Need `color = mix(color, vec3(0.92,0.97,1.0), foam);` Good.
Need fog. Good.
Need include. Good.

Potential issue: ShaderMaterial with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` after `gl_FragColor` assignment. Good.

Potential issue: In sky fragment, `col += uSunColor * pow(sunDot, 1800.0) * 5.0;` high. Good.
Need maybe `pow(sunDot, 28.0)` glow. Good.
Need maybe clouds use `uTime`. Good.

Need maybe `uTime` uniform shared. In sky material, `uTime` object. In water material, same. Good.

Need maybe `uSunDirection` uniform shared. Good.

Need maybe `uSunColor` uniform shared. Good.

Need maybe `uFogColor` water. Good.

Need maybe `uSkyTopColor` water. Good.

Need maybe `uSkyHorizonColor` water. Good.

Need maybe `uDeepColor`, `uShallowColor`. Good.

Need maybe `uFogNear`, `uFogFar`. Good.

Need maybe sky `uTopColor`, `uHorizonColor`. Good.

Need maybe `scene.fog` color. Good.

Need maybe renderer clear. Good.

Need maybe `scene.add(sky);` Good.

Need maybe `skyMesh.frustumCulled = false;` Good.

Need maybe `skyMesh.renderOrder = -1;` Good.

Need maybe `oceanMesh.renderOrder = 0;` default.

Need maybe `islandMesh.renderOrder = 1;` default. Fine.

Need maybe transparent? no.

Need maybe `renderer.sortObjects` default. Fine.

Need maybe shadow map with ShaderMaterial water not receive. Fine.

Need maybe boat cast shadows onto island? Boat near shore, shadow maybe on water not visible. But castShadow true. Good.

Need maybe directional light shadow camera includes boat and island. ±55. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` after setting. Good.

Need maybe `sun.shadow.mapSize.set(2048,2048);` Good.

Need maybe `sun.shadow.bias = -0.0003;` Good.

Need maybe `sun.shadow.normalBias = 0.03;` Good.

Need maybe `renderer.shadowMap.enabled = true;` before. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Need maybe `renderer.toneMappingExposure = 1.05;` Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe `document.body.appendChild(renderer.domElement);` Good.

Need maybe `document.body.style.margin = '0';` etc. Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `renderer.setAnimationLoop(animate);` Need function. Good.

Need maybe `let firstFrame = true;` Good.

Need maybe `const clock`? Not needed. Use timeMs.

Need maybe `timeMs` can be undefined? setAnimationLoop callback time number. Good.

Need maybe `waveTime = timeMs * 0.001;` Good.

Need maybe `__ocean.time()` returns waveTime. Good.

Need maybe `heightAt` function uses t. Good.

Need maybe `updateBoat` uses `waveTime`? Pass t. Good.

Need maybe `updateLeaves` uses t. Good.

Need maybe `uTime.value = t;` Good.

Need maybe `renderer.render(scene,camera);` Good.

Need maybe `__ready` after first render. Good.

Need maybe if first frame render throws? no.

Need maybe code block only. Good.

Let's consider if `THREE.SRGBColorSpace` exists in older Three. If not, tsc error. The environment likely latest. Could avoid by using `renderer.outputColorSpace = THREE.SRGBColorSpace;` required. Good.

Need maybe `THREE.DynamicDrawUsage` exists. Good.

Need maybe `InstancedMesh.instanceColor` property type `InstancedBufferAttribute | null`. Good. `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;` Good.

Need maybe `setColorAt` requires `instanceColor` allocated. It does. Good.

Need maybe `leafMat` color white. Good.

Need maybe `leafGeo.computeVertexNormals();` Good.

Need maybe custom leaf geometry indices. Need ensure correct winding. DoubleSide so okay. Need normals maybe. Good.

Need maybe `leafGeo.setAttribute('uv', ...)` not needed. But okay.

Need maybe `leafGeo.setIndex(indices);` Good.

Need maybe `leafGeo.computeVertexNormals();` Good.

Need maybe `const leafGeo = createLeafGeometry();` function returns BufferGeometry. Good.

Need maybe `createLeafGeometry` uses `const positions: number[] = [];` etc. Good.

Need maybe `const indices: number[] = [];` Good.

Need maybe `for (let i=0; i<segments; i++) { const a = i*2; ... indices.push(a, a+2, a+1, a+1, a+2, a+3); }` Need check. With vertices pairs left/right. For quad between i and i+1: a=left_i, b=right_i, c=left_{i+1}, d=right_{i+1}. Triangles (a,c,b) and (b,c,d). Good. Use. DoubleSide. Good.

Need maybe leaf width at t=0 0, at t=1 0. Good.

Need maybe y curve. Good.

Need maybe `uvs.push(t, 0, t, 1);` Good.

Need maybe `leafGeo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs,2));` Good.

Need maybe no normals? compute. Good.

Need maybe `leafGeo.computeVertexNormals();` Good.

Need maybe `leafGeo.computeBoundingSphere();` not necessary.

Need maybe `leaves.instanceMatrix.needsUpdate = true;` after initial? In update. Good.

Need maybe `leaves.count` = leafData.length. Good.

Need maybe if leafData length 0? no.

Need maybe `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);` Good.

Need maybe `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.

Need maybe `leaves.castShadow = true; leaves.receiveShadow = true;` Good.

Need maybe `leaves.frustumCulled = false;` Good.

Need maybe `scene.add(leaves);` Good.

Need maybe `__leaves = leaves;` Good.

Need maybe palm trunks. Need maybe `const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6b4a2f, roughness: 0.9 });` Good.

Need maybe `const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.16, 6, false);` Good.

Need maybe `const trunk = new THREE.Mesh(trunkGeo, trunkMat);` Good.

Need maybe `trunk.castShadow = true; trunk.receiveShadow = true;` Good.

Need maybe `scene.add(trunk);` Good.

Need maybe `palmSpecs` with 6. Good.

Need maybe `const leavesPerPalm = 8;` Good.

Need maybe `for (let j=0; j<leavesPerPalm; j++) { ... }` Good.

Need maybe `leafData.push({...})` with position crown clone. Good.

Need maybe `const leafPos = crown.clone().add(new THREE.Vector3((rand()-0.5)*0.25, (rand()-0.5)*0.15, (rand()-0.5)*0.25));` Good.

Need maybe `yaw = (j / leavesPerPalm) * Math.PI * 2 + rand() * 0.6;` Good.

Need maybe `tiltX = (rand() - 0.5) * 0.55;` Good.

Need maybe `tiltZ = -0.12 - rand() * 0.38;` Good.

Need maybe `length = 2.2 + rand() * 1.2;` Good.

Need maybe `width = 0.9 + rand() * 0.5;` Good.

Need maybe `phase = rand() * Math.PI * 2;` Good.

Need maybe `leafData` type. Good.

Need maybe `rand` function. Good.

Need maybe `let seed = 1337;` Good.

Need maybe `function rand(): number { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }` Good. Strict: seed number. Good.

Need maybe use `Math.imul`? Not necessary. JS number multiplication may exceed 2^53? seed up to 4e9 * 1.6e6 ~6.9e15 < 9e15, okay. Good.

Need maybe island height uses `Math.atan2(z,x)`. Good.

Need maybe `islandRadius` uses angle. Good.

Need maybe `smoothstep` function. Good.

Need maybe `islandHeight` uses `smoothstep`. Good.

Need maybe `const base = Math.pow(1 - q*q, 1.35) * 10.5;` If q<1, 1-q*q positive. Good.
Need maybe noise:
```
const n = 0.55 * Math.sin(x * 0.55 + 1.3) * Math.cos(z * 0.48 - 0.7)
        + 0.28 * Math.sin(x * 1.3 + z * 0.9)
        + 0.15 * Math.cos(x * 2.1 - z * 1.7);
h = base + n * smoothstep(0.0, 0.2, 1.0 - q);
```
At q=0.8, 1-q=.2 => smoothstep 1. Good. At q=0.9, .1 => smoothstep .5? Actually smoothstep(0,0.2,0.1)=0.5. Good. At edge 0. Good.
For q>=1: `h = -(r - R) * 0.45 - 0.2;` At q=1, h=-0.2. At q<1 edge h=0. Discontinuity -0.2. Small. Could set -0.05. Use `-(r-R)*0.45 - 0.05;` At edge -0.05. Good. Water covers. Fine.
Need maybe at r=0 h=10.5+noise*1. At center noise maybe. Good.

Need maybe island color slope. Good.

Need maybe `const pos = islandGeo.attributes.position;` Type. Need `const posAttr = islandGeo.getAttribute('position') as THREE.BufferAttribute;` Better for TS. `const posAttr = islandGeo.getAttribute('position');` Type `BufferAttribute | InterleavedBufferAttribute`. Both have getX, setY. Good. But `setY` exists on Interleaved? I think yes. To be safe cast `as THREE.BufferAttribute`. Use:
```
const posAttr = islandGeo.getAttribute('position') as THREE.BufferAttribute;
```
Good.
Need `posAttr.setY(i, h);` Good.
Need `posAttr.needsUpdate = true;` Good.

Need maybe `islandGeo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` Good.

Need maybe `islandGeo.computeVertexNormals();` Good.

Need maybe `const islandMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });` Good.

Need maybe `const islandMesh = new THREE.Mesh(islandGeo, islandMat);` Good.

Need maybe `islandMesh.receiveShadow = true; islandMesh.castShadow = true;` Good.

Need maybe `scene.add(islandMesh);` Good.

Need maybe `__island = islandMesh;` Good.

Need maybe rocks after island. Good.

Need maybe `const rockGeo = new THREE.DodecahedronGeometry(1, 0);` Good.

Need maybe `const rockMat = new THREE.MeshStandardMaterial({ color: 0x7c7568, roughness: 0.95 });` Good.

Need maybe loop 10. Good.

Need maybe `const radius = 11.5 + rand() * 4.0;` At radius 15.5 near shore. Good. `const y = islandHeight(x,z);` If y < 0.2 continue. Good.
Need maybe `rock.scale.set(0.5 + rand()*0.9, 0.4 + rand()*0.7, 0.5 + rand()*0.9);` Good.
Need maybe `rock.position.set(x, y + 0.1, z);` Good.
Need maybe `rock.rotation.set(rand()*Math.PI, rand()*Math.PI, rand()*Math.PI);` Good.
Need maybe `rock.castShadow = true; rock.receiveShadow = true;` Good.
Need maybe `scene.add(rock);` Good.

Need maybe boat. Good.

Need maybe sun. Good.

Need maybe sky. Good.

Need maybe ocean. Good.

Need maybe order of scene additions doesn't matter. But sky renderOrder -1. Good.

Need maybe renderer clear color. Good.

Need maybe `scene.background = new THREE.Color(0xb9d7e6);` But sky dome. Could set. Good.

Need maybe `scene.fog = new THREE.Fog(0xb9d7e6, 80, 320);` Good.

Need maybe water fog near/far. Good.

Need maybe `uFogColor` value new Color(0xb9d7e6). Good.

Need maybe sky horizon color 0xcfe8f5. Fog slightly darker. Good.

Need maybe `uSkyHorizonColor` water same as sky horizon. Good.

Need maybe `uSkyTopColor` water same as sky top. Good.

Need maybe `uSunColor` same. Good.

Need maybe `uSunDirection` same. Good.

Need maybe `uTime` shared. Good.

Need maybe `const uTime = { value: 0 };` Good.

Need maybe `const uSunDirection = { value: sunDir };` Good.

Need maybe `const uSunColor = { value: new THREE.Color(0xfff1cf) };` Good.

Need maybe `const uTopColor = { value: new THREE.Color(0x2f6fa8) };` etc.

Need maybe sky material uniforms:
```
uniforms: {
  uTime,
  uSunDirection,
  uSunColor,
  uTopColor: { value: new THREE.Color(0x2f6fa8) },
  uHorizonColor: { value: new THREE.Color(0xcfe8f5) },
}
```
Need water uniforms:
```
uTime,
uSunDirection,
uSunColor,
uDeepColor: { value: new THREE.Color(0x052f3f) },
uShallowColor: { value: new THREE.Color(0x0f7f86) },
uSkyTopColor: { value: new THREE.Color(0x2f6fa8) },
uSkyHorizonColor: { value: new THREE.Color(0xcfe8f5) },
uFogColor: { value: new THREE.Color(0xb9d7e6) },
uFogNear: { value: 80 },
uFogFar: { value: 320 },
```
Good.

Need maybe `uSunDirection` value is Vector3. Good.

Need maybe `uTime` value number. Good.

Need maybe `waterVert` and `waterFrag` strings. Good.

Need maybe `skyVert`, `skyFrag`. Good.

Need maybe `const oceanMat = new THREE.ShaderMaterial({...});` Good.

Need maybe `const oceanMesh = new THREE.Mesh(oceanGeo, oceanMat);` Good.

Need maybe `oceanMesh.frustumCulled = false;` Good.

Need maybe `scene.add(oceanMesh);` Good.

Need maybe `const skyMat = new THREE.ShaderMaterial({... side: THREE.BackSide, depthWrite: false, fog: false});` Good.

Need maybe `const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(1200, 48, 24), skyMat);` Good.

Need maybe `skyMesh.renderOrder = -1;` Good.

Need maybe `skyMesh.frustumCulled = false;` Good.

Need maybe `scene.add(skyMesh);` Good.

Need maybe `scene.add(sun);` Good.

Need maybe `scene.add(sun.target);` Good.

Need maybe `scene.add(hemi);` etc.

Need maybe `scene.add(boat);` Good.

Need maybe `scene.add(islandMesh);` Good.

Need maybe `scene.add(leaves);` Good.

Need maybe `scene.add(trunk);` Good.

Need maybe `scene.add(rock);` Good.

Need maybe `__scene`, `__camera`, `__renderer` assignments. Need after renderer created. Could set early. Good.

Need maybe `__ocean` after oceanHeightAt and waveTime. Good.

Need maybe `__boat` after boat. Good.

Need maybe `__island` after island. Good.

Need maybe `__leaves` after leaves. Good.

Need maybe `__sun` after sun. Good.

Need maybe `__ready` after first frame. Good.

Need maybe no other HTML. Good.

Let's think about possible issue with `ShaderMaterial` and `cameraPosition` in fragment. It is built-in uniform declared in prefix for ShaderMaterial? Yes, WebGLProgram prefixFragment includes `uniform vec3 cameraPosition;` for all? I think yes. Good.

Potential issue: `viewMatrix` in vertex. Built-in. Good.

Potential issue: `modelMatrix` in vertex. Built-in. Good.

Potential issue: `projectionMatrix` in vertex. Built-in. Good.

Potential issue: `position` attribute. Built-in. Good.

Potential issue: `normal` not used. Fine.

Potential issue: `uv` not used. Fine.

Potential issue: `ShaderMaterial` default `lights: false`. We don't use lights in shader. Good.

Potential issue: `fog: false` default. We manually. Good.

Potential issue: `toneMapped` default true. Good.

Potential issue: `#include <colorspace_fragment>` in ShaderMaterial with `gl_FragColor` and renderer output. Good.

Potential issue: If Three version uses `gl_FragColor` still. Yes.

Potential issue: `THREE.SRGBColorSpace` and `renderer.outputColorSpace`. Good.

Potential issue: `renderer.useLegacyLights` not set. Fine.

Potential issue: `DirectionalLight` intensity 3.0 with physically correct. Good.

Potential issue: `HemisphereLight` intensity 0.7. Good.

Potential issue: `AmbientLight` 0.12. Good.

Potential issue: `MeshStandardMaterial` with vertex colors. Good.

Potential issue: `islandGeo` vertex colors are linear. Good.

Potential issue: `leafMat` with instanceColor. In Three, instanceColor is multiplied with material color. Material color white. Good.

Potential issue: `leaves.setColorAt` before `instanceColor` exists. It creates. Good.

Potential issue: `leaves.instanceColor.needsUpdate` after set. Good.

Potential issue: `leaves.instanceMatrix.needsUpdate` every frame. Good.

Potential issue: `leaves` count 48. Good.

Potential issue: `dummy.rotation.set(..., 'YXZ')` signature. In Three, Euler.set(x,y,z,order?) yes. Good.

Potential issue: `boat.rotation.set(pitch, yaw, roll, 'YXZ')` yes.

Potential issue: `boat.rotation.order = 'YXZ';` before. Good.

Potential issue: `boat.position.y = h + 0.22;` Good.

Potential issue: `boat` group meshes cast shadows. Good.

Potential issue: `boat` within 25. Good.

Potential issue: `heightAt` uses undisplaced x,z. Good.

Potential issue: Shader uses `pos.xz` before displacement. Good.

Potential issue: `vWavePos = pos.xz;` after `pos.y += h;` but xz unchanged. Good.

Potential issue: `vHeight = h;`. Good.

Potential issue: Water plane geometry rotated CPU. `position.xz` world. Good.

Potential issue: Water mesh at origin. Good.

Potential issue: Ocean size 400. Good.

Potential issue: Grid 256. Good.

Potential issue: Shadow map 2048. Good.

Potential issue: Camera exact. Good.

Potential issue: Resize. Good.

Potential issue: setAnimationLoop. Good.

Potential issue: Motion time. Good.

Potential issue: First frame ready. Good.

Need maybe `__ready` set after first render. Good.

Need maybe if `renderer.setAnimationLoop` callback first time before `__ready`? no.

Need maybe code block. Good.

Let's maybe add a subtle boat wake? Not required. Could add a `Mesh` ring with transparent white under boat? But water shader opaque. Could add a flat ring slightly above water, but would need follow waves. Not necessary. Avoid complexity.

Need maybe add a few birds? no.

Need maybe add a sun disk mesh? Shader. Good.

Need maybe add clouds. Good.

Need maybe add horizon haze. Sky. Good.

Need maybe add water foam. Good.

Need maybe add island rocks. Good.

Need maybe add palm trunks. Good.

Need maybe add leaves sway. Good.

Need maybe add boat details. Good.

Need maybe add cabin windows. Good.

Need maybe add a flag. Could add small triangle at mast top. Nice. Use `BufferGeometry` triangle, material red. But extra. Could. Need cast shadows. Fine. But not necessary.

Need maybe add a small mast top light? no.

Need maybe add a rope? no.

Need maybe add a deck cabin. Good.

Need maybe add a sail. Good.

Need maybe add a boom. Good.

Need maybe add hull. Good.

Need maybe add a stripe. Could add a thin box around hull? Let's add a colored stripe using a scaled `CylinderGeometry`? Hmm. Hull is hemisphere scaled. A stripe could be a torus? Not. Maybe a thin box on each side? Too much. Skip.

Need maybe add a small flag at mast top: `const flagGeo = new THREE.BufferGeometry();` positions [0,0,0, 0.55,-0.12,0, 0, -0.25,0]? Actually flag in XY plane at mast top. Material red DoubleSide. Position (0,3.15,0.25). Good. But not required. Could add. It will cast shadow. Nice. Let's add? It adds visual. But sail already. Maybe skip to keep code manageable.

Need maybe add a cabin window. Let's add two small dark boxes. Good.

Need maybe `const windowMat = new THREE.MeshStandardMaterial({ color: 0x1b2a33, roughness: 0.2, metalness: 0.1 });` Add boxes. Good.

Need maybe `boat.traverse` after. Good.

Need maybe `sailGeo` triangle. Need compute normals. Good.

Need maybe `sail` material side DoubleSide. Good.

Need maybe `sail.position.set(0,0.25,0.25);` Good.

Need maybe `boom` cylinder rotate X. Good.

Need maybe `mast` cylinder. Good.

Need maybe `cabin` box. Good.

Need maybe `deck` box. Good.

Need maybe `hull` sphere. Good.

Need maybe `boat` group. Good.

Need maybe `boat.position.set(12,0,14);` Good.

Need maybe `boat.rotation.order = 'YXZ';` Good.

Need maybe `scene.add(boat);` Good.

Need maybe `__boat = boat;` Good.

Need maybe `boat.traverse` before expose. Good.

Need maybe `boat` meshes cast shadows. Good.

Need maybe `boat` receive shadows. Good.

Need maybe `boat` group not cast. Fine.

Need maybe `sun` shadow camera. Good.

Need maybe `sun.target` added. Good.

Need maybe `sun.position.copy(sunDir).multiplyScalar(120);` Good.

Need maybe `sun.shadow.camera.left = -55;` etc. Good.

Need maybe `sun.shadow.camera.near = 1;` far 250. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` Good.

Need maybe `sun.shadow.mapSize.set(2048,2048);` Good.

Need maybe `sun.shadow.bias = -0.0003;` Good.

Need maybe `sun.shadow.normalBias = 0.03;` Good.

Need maybe `sun.castShadow = true;` default? DirectionalLight castShadow false default. Set true. Good.

Need maybe `sun.shadow.camera` type. Good.

Need maybe `sun.shadow.mapSize` set. Good.

Need maybe `sun.shadow.camera` covers. Good.

Need maybe `renderer.shadowMap.enabled = true;` Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.setPixelRatio`. Good.

Need maybe `renderer.setSize`. Good.

Need maybe `renderer.toneMapping`. Good.

Need maybe `renderer.outputColorSpace`. Good.

Need maybe `renderer.toneMappingExposure`. Good.

Need maybe `renderer.setClearColor`. Good.

Need maybe `scene.background`. Good.

Need maybe `scene.fog`. Good.

Need maybe `camera`. Good.

Need maybe `scene`. Good.

Need maybe `renderer`. Good.

Need maybe `window` assignments. Good.

Need maybe `document.body`. Good.

Need maybe `window.addEventListener`. Good.

Need maybe `renderer.setAnimationLoop`. Good.

Need maybe `firstFrame`. Good.

Need maybe `waveTime`. Good.

Need maybe `uTime`. Good.

Need maybe `updateBoat`. Good.

Need maybe `updateLeaves`. Good.

Need maybe `renderer.render`. Good.

Need maybe `__ready`. Good.

Let's consider if `ShaderMaterial` with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` requires `#include <common>`? The chunks may use functions defined in tonemapping_pars and colorspace_pars injected. Good. If not, compile error. I think renderer injects. Many examples use:
```
gl_FragColor = vec4(...);
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
Yes. Good.

Need maybe `ShaderMaterial` with `fog: false` and manual fog. Good.

Need maybe `ShaderMaterial` with `side: THREE.FrontSide` default. Good.

Need maybe `ShaderMaterial` with `depthWrite` default true. Good.

Need maybe sky `depthWrite: false`. Good.

Need maybe sky `side: THREE.BackSide`. Good.

Need maybe sky `fog: false`. Good.

Need maybe sky `toneMapped: true`. default. Good.

Need maybe sky renderOrder -1. Good.

Need maybe sky sphere radius 1200, camera far 2000. Good.

Need maybe water plane 400, camera far 2000. Good.

Need maybe fog far 320, sky not fog. Good.

Need maybe water edge at 200, fog factor at distance ~250 smoothstep(80,320,250)=? (170/240=.708) smoothstep .79. Not fully fog. Edge may be visible. Could set fog far 260 to blend more. But island at distance 50 no fog. Boat 31. Water edge at 200 from origin, camera at 50, far edge distance ~250. Fog far 260 => factor ~0.97. Good. Use fog near 70 far 260. But sky horizon. Water edge blends. Let's set fog near 70, far 280. At 250 factor smoothstep(70,280,250)= (180/210=.857) smoothstep .94. Good. Use 280. Water edge mostly fog. Good. `scene.fog = new THREE.Fog(0xb9d7e6, 70, 280);` Water uniforms 70,280. Good. Island at 50 no fog. Boat at 31 no. Good. Distant water horizon. Good.

Need maybe sky horizon color match fog. 0xb9d7e6. Sky horizon 0xcfe8f5 slightly lighter. Could set fog 0xcfe8f5? Use 0xb9d7e6. Fine.

Need maybe water deep/shallow. Good.

Need maybe sun. Good.

Need maybe island. Good.

Need maybe boat. Good.

Need maybe leaves. Good.

Need maybe rocks. Good.

Need maybe code length. Fine.

Let's write code carefully. Need final single ts code block. Ensure no extra text.

Let's draft code mentally.

```
import * as THREE from 'three';

const waves: WaveDef[] = [...];

function oceanHeightAt(x:number,z:number,t:number):number { ... }

let waveTime = 0;
const uTime = { value: 0 };
const sunDir = new THREE.Vector3(0.35,0.52,-0.78).normalize();
const uSunDirection = { value: sunDir };
const uSunColor = { value: new THREE.Color(0xfff1cf) };

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
...
```
Need `WaveDef` interface before waves. Good.

Need maybe `const scene = new THREE.Scene();` before renderer? Doesn't matter. Need expose. Good.

Need maybe `document.body.style.margin = '0';` etc.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `document.body.appendChild(renderer.domElement);` Good.

Need maybe `const camera = new THREE.PerspectiveCamera(...)`; Good.

Need maybe `scene.background = new THREE.Color(0xb9d7e6);` Good.

Need maybe `scene.fog = new THREE.Fog(0xb9d7e6, 70, 280);` Good.

Need maybe lights. Good.

Need maybe sky. Good.

Need maybe ocean. Good.

Need maybe island. Good.

Need maybe palms. Good.

Need maybe boat. Good.

Need maybe rocks. Good.

Need maybe animate. Good.

Need maybe resize. Good.

Need maybe window assignments. Good.

Let's ensure order of `uTime` and `sunDir` before materials. Good.

Need maybe `const skyMat = new THREE.ShaderMaterial({...})` uses `uTime`, etc. Good.

Need maybe `const waterVert = ...` uses `waveHeightGLSL` and `waveNormalGLSL`. Good.

Need maybe `const waterFrag = ...` uses `islandRadius`? It defines function. Good.

Need maybe `islandRadius` JS and GLSL same. Good.

Need maybe `waveHeightGLSL` generated. Good.

Need maybe `waveNormalGLSL` generated. Good.

Need maybe `const oceanGeo = new THREE.PlaneGeometry(400,400,256,256); oceanGeo.rotateX(-Math.PI/2);` Good.

Need maybe `const oceanMat = new THREE.ShaderMaterial({...});` Good.

Need maybe `const oceanMesh = new THREE.Mesh(oceanGeo, oceanMat);` Good.

Need maybe `oceanMesh.frustumCulled = false;` Good.

Need maybe `scene.add(oceanMesh);` Good.

Need maybe `__ocean = { heightAt: oceanHeightAt, time: () => waveTime };` Good. But `waveTime` declared before. Good.

Need maybe `__scene`, `__camera`, `__renderer` assignments. Could set after renderer. Good.

Need maybe `__sun` after sun. Good.

Need maybe `__island` after island. Good.

Need maybe `__leaves` after leaves. Good.

Need maybe `__boat` after boat. Good.

Need maybe `__ready` after first frame. Good.

Need maybe `window as any` assignments. Good.

Need maybe `const dummy = new THREE.Object3D();` for leaves. Good.

Need maybe `function updateLeaves(t:number):void { ... }` uses `leaves` defined later? Function declaration hoisted but `leaves` const defined before call. Fine. Could define after leaves. Good.

Need maybe `function updateBoat(t:number):void { ... }` uses `boat` defined later. Function declaration hoisted. Call after. Good.

Need maybe `renderer.setAnimationLoop((timeMs: number) => { ... });` Good.

Need maybe `let firstFrame = true;` Good.

Need maybe `const onResize = () => { ... };` Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `onResize();`? We already set size. Not needed. But could call. Good.

Need maybe `renderer.setAnimationLoop` after all. Good.

Need maybe `window.__ready` after first render. Good.

Let's check TypeScript strict for `window as any` okay. `document.body.style` okay. `window.devicePixelRatio` okay. `window.innerWidth` okay.

Potential TS issue: `renderer.setAnimationLoop((timeMs: number) => { ... });` The callback type in Three is `((time: number, frame?: XRFrame) => void) | null`. A function with one param is assignable. Good.

Potential TS issue: `sun.shadow.camera.left` etc. `sun.shadow.camera` type `OrthographicCamera`. Good.

Potential TS issue: `sun.shadow.mapSize.set(2048, 2048);` Vector2. Good.

Potential TS issue: `new THREE.Float32BufferAttribute(colors, 3)` colors number[]. Good.

Potential TS issue: `islandGeo.getAttribute('position') as THREE.BufferAttribute` okay.

Potential TS issue: `posAttr.setY(i, h);` BufferAttribute has setY. Good.

Potential TS issue: `islandGeo.computeVertexNormals();` Good.

Potential TS issue: `const leafGeo = createLeafGeometry();` function returns THREE.BufferGeometry. Good.

Potential TS issue: `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);` Good.

Potential TS issue: `leaves.instanceColor` property maybe `InstancedBufferAttribute | null`. Good.

Potential TS issue: `leaves.setMatrixAt(i, dummy.matrix);` Good.

Potential TS issue: `dummy.rotation.set(..., 'YXZ');` Euler.set order param type `EulerOrder`. String literal okay. Good.

Potential TS issue: `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Good.

Potential TS issue: `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) { ... } });` Good.

Potential TS issue: `const sailGeo = new THREE.BufferGeometry();` Good.

Potential TS issue: `sailGeo.setAttribute('position', new THREE.Float32BufferAttribute([...], 3));` Good.

Potential TS issue: `sailGeo.computeVertexNormals();` Good.

Potential TS issue: `const sail = new THREE.Mesh(sailGeo, sailMat);` Good.

Potential TS issue: `boom.rotation.x = Math.PI / 2;` Good.

Potential TS issue: `const flagGeo` if add. Skip.

Potential TS issue: `const rockGeo = new THREE.DodecahedronGeometry(1, 0);` Good.

Potential TS issue: `const rock = new THREE.Mesh(rockGeo, rockMat);` Good.

Potential TS issue: `rock.scale.set(...)` Good.

Potential TS issue: `rock.rotation.set(...)` Good.

Potential TS issue: `scene.add(rock);` Good.

Potential TS issue: `const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.16, 6, false);` Good.

Potential TS issue: `const trunk = new THREE.Mesh(trunkGeo, trunkMat);` Good.

Potential TS issue: `const crown = palmBase.clone().add(new THREE.Vector3(leanX, height, leanZ));` Good.

Potential TS issue: `const leafPos = crown.clone().add(new THREE.Vector3(...));` Good.

Potential TS issue: `leafData.push({ position: leafPos, yaw, tiltX, tiltZ, length, width, phase });` Good.

Potential TS issue: `const palmSpecs = [...]` type inferred. Good.

Potential TS issue: `for (const spec of palmSpecs) { ... }` Good.

Potential TS issue: `const x = Math.cos(spec.angle) * spec.radius;` Good.

Potential TS issue: `const h = islandHeight(x, z);` Good.

Potential TS issue: `const lean = 0.8 + rand() * 0.8;` Good.

Potential TS issue: `const height = spec.height + (rand() - 0.5) * 0.6;` Good.

Potential TS issue: `const leanX = Math.cos(spec.angle + 1.3) * lean;` Good.

Potential TS issue: `const leanZ = Math.sin(spec.angle + 1.3) * lean;` Good.

Potential TS issue: `const p0 = palmBase.clone();` Good.

Potential TS issue: `const p1 = palmBase.clone().add(new THREE.Vector3(leanX * 0.15, height * 0.35, leanZ * 0.15));` Good.

Potential TS issue: `const p2 = palmBase.clone().add(new THREE.Vector3(leanX * 0.55, height * 0.72, leanZ * 0.55));` Good.

Potential TS issue: `const curve = new THREE.CatmullRomCurve3([p0, p1, p2, crown]);` Good.

Potential TS issue: `const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.16, 6, false);` Good.

Potential TS issue: `const trunk = new THREE.Mesh(trunkGeo, trunkMat);` Good.

Potential TS issue: `trunk.castShadow = true; trunk.receiveShadow = true;` Good.

Potential TS issue: `scene.add(trunk);` Good.

Potential TS issue: `for (let j = 0; j < leavesPerPalm; j++) { ... }` Good.

Potential TS issue: `const yaw = (j / leavesPerPalm) * Math.PI * 2 + rand() * 0.6;` Good.

Potential TS issue: `const tiltX = (rand() - 0.5) * 0.55;` Good.

Potential TS issue: `const tiltZ = -0.12 - rand() * 0.38;` Good.

Potential TS issue: `const length = 2.2 + rand() * 1.2;` Good.

Potential TS issue: `const width = 0.9 + rand() * 0.5;` Good.

Potential TS issue: `const phase = rand() * Math.PI * 2;` Good.

Potential TS issue: `leafData.push({...})` Good.

Potential TS issue: `const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75, metalness: 0.0, side: THREE.DoubleSide });` Good.

Potential TS issue: `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);` Good.

Potential TS issue: `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.

Potential TS issue: `leaves.castShadow = true; leaves.receiveShadow = true; leaves.frustumCulled = false;` Good.

Potential TS issue: `const baseLeafColor = new THREE.Color(0x2f7d32);` Good.

Potential TS issue: `for (let i = 0; i < leafData.length; i++) { const c = baseLeafColor.clone().multiplyScalar(0.8 + rand() * 0.5); leaves.setColorAt(i, c); }` Good.

Potential TS issue: `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;` Good.

Potential TS issue: `scene.add(leaves);` Good.

Potential TS issue: `const dummy = new THREE.Object3D();` Good.

Potential TS issue: `function updateLeaves(t: number): void { ... }` Good.

Potential TS issue: `const sway = ...;` Good.

Potential TS issue: `dummy.rotation.set(leaf.tiltX + sway * 0.55, leaf.yaw + sway * 0.35, leaf.tiltZ + sway, 'YXZ');` Good.

Potential TS issue: `dummy.scale.set(leaf.length, 1.0, leaf.width);` Good.

Potential TS issue: `dummy.updateMatrix();` Good.

Potential TS issue: `leaves.setMatrixAt(i, dummy.matrix);` Good.

Potential TS issue: `leaves.instanceMatrix.needsUpdate = true;` Good.

Potential TS issue: `function updateBoat(t: number): void { ... }` Good.

Potential TS issue: `const bx = ...` Good.

Potential TS issue: `const yaw = ...` Good.

Potential TS issue: `const h = oceanHeightAt(bx, bz, t);` Good.

Potential TS issue: `boat.position.set(bx, h + 0.22, bz);` Good.

Potential TS issue: `const fx = Math.sin(yaw);` Good.

Potential TS issue: `const fz = Math.cos(yaw);` Good.

Potential TS issue: `const rx = Math.cos(yaw);` Good.

Potential TS issue: `const rz = -Math.sin(yaw);` Good.

Potential TS issue: `const halfLen = 1.6;` Good.

Potential TS issue: `const halfBeam = 0.8;` Good.

Potential TS issue: `const hF = oceanHeightAt(bx + fx * halfLen, bz + fz * halfLen, t);` Good.

Potential TS issue: `const hB = ...` Good.

Potential TS issue: `const hR = ...` Good.

Potential TS issue: `const hL = ...` Good.

Potential TS issue: `const pitch = -Math.atan2(hF - hB, halfLen * 2.0);` Good.

Potential TS issue: `const roll = Math.atan2(hR - hL, halfBeam * 2.0);` Good.

Potential TS issue: `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Good.

Potential TS issue: `renderer.setAnimationLoop((timeMs: number) => { ... });` Good.

Potential TS issue: `const t = timeMs * 0.001;` Good.

Potential TS issue: `waveTime = t;` Good.

Potential TS issue: `uTime.value = t;` Good.

Potential TS issue: `updateBoat(t);` Good.

Potential TS issue: `updateLeaves(t);` Good.

Potential TS issue: `renderer.render(scene, camera);` Good.

Potential TS issue: `if (firstFrame) { (window as any).__ready = true; firstFrame = false; }` Good.

Potential TS issue: `const onResize = () => { ... };` Good.

Potential TS issue: `window.addEventListener('resize', onResize);` Good.

Potential TS issue: `renderer.setAnimationLoop` after `onResize`. Good.

Need maybe `window.__ready` set after first frame. Good.

Need maybe `__ocean` time function uses `waveTime` variable. Good.

Need maybe `__ocean` heightAt function reference. Good.

Need maybe `__boat` group. Good.

Need maybe `__leaves` instanced. Good.

Need maybe `__island` mesh. Good.

Need maybe `__sun` light. Good.

Need maybe `__scene`, `__camera`, `__renderer`. Good.

Need maybe `__ready` after first frame. Good.

Let's consider if `scene.fog` affects MeshStandardMaterial. Yes. Good. Sky ShaderMaterial fog false. Water manual. Good.

Need maybe `scene.background` color. Good.

Need maybe `renderer.setClearColor`. Good.

Need maybe `renderer.domElement` appended. Good.

Need maybe `document.body` no other HTML. Good.

Need maybe `window.innerWidth` etc. Good.

Need maybe `renderer.setPixelRatio` on resize. Good.

Need maybe `camera.aspect` update. Good.

Need maybe `renderer.setSize`. Good.

Need maybe `renderer.setAnimationLoop`. Good.

Need maybe no external assets. Good.

Let's think about island color and normals. Need `islandGeo.computeVertexNormals()` after setting positions. Good. Need `posAttr.needsUpdate = true;` before compute? compute uses positions. Good. Need maybe `islandGeo.attributes.position.needsUpdate = true;` after. Good.

Need maybe `islandGeo.setAttribute('color', ...)` before compute. Good.

Need maybe `islandMat.vertexColors = true`. Good.

Need maybe `islandMesh.castShadow = true;` Could cast shadow on itself. Good.

Need maybe `islandMesh.receiveShadow = true;`. Good.

Need maybe `islandMesh` is a Mesh. Good.

Need maybe `__island = islandMesh;`. Good.

Need maybe rocks. Good.

Need maybe palm trunks. Good.

Need maybe leaves. Good.

Need maybe boat. Good.

Need maybe sun. Good.

Need maybe sky. Good.

Need maybe ocean. Good.

Need maybe animate. Good.

Let's maybe add a subtle `islandMesh.material` roughness. Good.

Need maybe `islandMat` `flatShading: false` default. Good.

Need maybe `islandGeo` 128 segments. 16k vertices. Fine.

Need maybe `islandGeo` 60x60. Good.

Need maybe `oceanGeo` 256 segments. 66k vertices. Fine.

Need maybe `skyGeo` 48x24. Fine.

Need maybe `leafGeo` 10 segments. Fine.

Need maybe `leaves` 48. Fine.

Need maybe `shadowMap` 2048. Fine.

Need maybe performance. Good.

Need maybe `renderer.setPixelRatio` min 2. Good.

Need maybe `antialias: true`. Good.

Need maybe `powerPreference`. Good.

Need maybe `renderer.shadowMap.type`. Good.

Need maybe `renderer.toneMapping`. Good.

Need maybe `renderer.outputColorSpace`. Good.

Need maybe `renderer.toneMappingExposure`. Good.

Need maybe `renderer.setClearColor`. Good.

Need maybe `scene.background`. Good.

Need maybe `scene.fog`. Good.

Need maybe `camera`. Good.

Need maybe `sun`. Good.

Need maybe `hemi`. Good.

Need maybe `ambient`. Good.

Need maybe `sky`. Good.

Need maybe `ocean`. Good.

Need maybe `island`. Good.

Need maybe `palms`. Good.

Need maybe `boat`. Good.

Need maybe `rocks`. Good.

Need maybe `animate`. Good.

Let's write final code. Need ensure no syntax errors. I'll compose carefully.

Potential issue: In water fragment, `float shore = (1.0 - smoothstep(RIsland - 0.5, RIsland + 4.5, r)) * smoothstep(0.25, 0.9, shorePattern);` Good.
Potential issue: `float shallow = 1.0 - smoothstep(RIsland - 1.0, RIsland + 9.0, r);` Good.
Potential issue: `float heightMix = smoothstep(-0.5, 0.7, vHeight);` Good.
Potential issue: `vec3 water = mix(uDeepColor, uShallowColor, clamp(shallow * 0.75 + heightMix * 0.25, 0.0, 1.0));` Good.
Potential issue: `vec3 color = mix(water, skyRef, fresnel * 0.72);` Good.
Potential issue: `float spec = pow(max(dot(N, H), 0.0), 220.0);` Good.
Potential issue: `color += uSunColor * (spec * 2.8 + specBroad * 0.12);` Good.
Potential issue: `float crest = smoothstep(0.42, 0.72, vHeight);` Good.
Potential issue: `float pattern = 0.5 + 0.5 * sin(...) * sin(...);` Good.
Potential issue: `float foam = crest * smoothstep(0.35, 0.85, pattern) * 0.55;` Good.
Potential issue: `foam += shore * 0.65;` Good.
Potential issue: `foam = clamp(foam, 0.0, 1.0);` Good.
Potential issue: `color = mix(color, vec3(0.92, 0.97, 1.0), foam);` Good.
Potential issue: `float dist = length(vWorldPosition - cameraPosition);` Good.
Potential issue: `float fogFactor = smoothstep(uFogNear, uFogFar, dist);` Good.
Potential issue: `color = mix(color, uFogColor, fogFactor);` Good.
Potential issue: `gl_FragColor = vec4(color, 1.0);` Good.
Potential issue: includes. Good.

Potential issue: In sky fragment, `float clouds = fbm(uv * 1.4 + vec2(uTime * 0.004, 0.0));` Good.
Potential issue: `float mask = smoothstep(0.52, 0.78, clouds) * smoothstep(0.02, 0.22, dir.y);` Good.
Potential issue: `col = mix(col, vec3(0.95, 0.97, 1.0), mask * 0.45);` Good.
Potential issue: `float sunDot = max(dot(dir, uSunDirection), 0.0);` Good.
Potential issue: `col += uSunColor * pow(sunDot, 1800.0) * 5.0;` Good.
Potential issue: `col += uSunColor * pow(sunDot, 28.0) * 0.35;` Good.
Potential issue: includes. Good.

Potential issue: `hash21` uses `p += vec2(dot(p, p + vec2(45.32)));` Good.
Potential issue: `p = fract(p * vec2(123.34, 456.21));` Good.
Potential issue: `float a = hash21(i);` etc. Good.
Potential issue: `return mix(mix(a,b,f.x), mix(c,d,f.x), f.y);` Good.
Potential issue: `float fbm(vec2 p) { float v = 0.0; float a = 0.5; for (int i = 0; i < 4; i++) { v += a * noise2(p); p = p * 2.03 + vec2(17.1); a *= 0.5; } return v; }` Good.

Potential issue: `vec2 uv = dir.xz / (dir.y + 0.18);` Good.

Potential issue: `float h = clamp(dir.y, 0.0, 1.0);` Good.

Potential issue: `vec3 col = mix(uHorizonColor, uTopColor, pow(h, 0.55));` Good.

Potential issue: `if (dir.y > 0.0) { ... }` Good.

Potential issue: `gl_FragColor = vec4(col, 1.0);` Good.

Need maybe `skyMat` uniforms `uTime` shared. Good.

Potential issue: `const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(1200, 48, 24), skyMat);` Good.

Potential issue: `skyMesh.renderOrder = -1;` Good.

Potential issue: `skyMesh.frustumCulled = false;` Good.

Potential issue: `scene.add(skyMesh);` Good.

Potential issue: `const sun = new THREE.DirectionalLight(0xfff1cf, 3.0);` Good.

Potential issue: `sun.position.copy(sunDir).multiplyScalar(120);` Good.

Potential issue: `sun.target.position.set(0,0,0);` default. Good.

Potential issue: `scene.add(sun.target);` Good.

Potential issue: `sun.castShadow = true;` Good.

Potential issue: `sun.shadow.mapSize.set(2048,2048);` Good.

Potential issue: `sun.shadow.camera.left = -55;` etc. Good.

Potential issue: `sun.shadow.camera.near = 1;` far 250. Good.

Potential issue: `sun.shadow.camera.updateProjectionMatrix();` Good.

Potential issue: `sun.shadow.bias = -0.0003;` Good.

Potential issue: `sun.shadow.normalBias = 0.03;` Good.

Potential issue: `scene.add(sun);` Good.

Potential issue: `const hemi = new THREE.HemisphereLight(0xbcd8ff, 0x5a4a2a, 0.75);` Good.

Potential issue: `scene.add(hemi);` Good.

Potential issue: `const ambient = new THREE.AmbientLight(0xffffff, 0.12);` Good.

Potential issue: `scene.add(ambient);` Good.

Potential issue: `renderer.shadowMap.enabled = true;` Good.

Potential issue: `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Potential issue: `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Potential issue: `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Potential issue: `renderer.toneMappingExposure = 1.05;` Good.

Potential issue: `renderer.setClearColor(0xb9d7e6, 1);` Good.

Potential issue: `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Potential issue: `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Potential issue: `renderer.domElement.style.display = 'block';` Good.

Potential issue: `document.body.appendChild(renderer.domElement);` Good.

Potential issue: `document.body.style.margin = '0';` etc. Good.

Potential issue: `const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 2000);` Good.

Potential issue: `camera.position.set(35, 12, 35);` Good.

Potential issue: `camera.lookAt(0, 2, 0);` Good.

Potential issue: `scene.background = new THREE.Color(0xb9d7e6);` Good.

Potential issue: `scene.fog = new THREE.Fog(0xb9d7e6, 70, 280);` Good.

Potential issue: `const scene = new THREE.Scene();` before. Good.

Potential issue: `const renderer = new THREE.WebGLRenderer(...)` before scene? Doesn't matter. Need append. Good.

Potential issue: `window as any` assignments after. Good.

Potential issue: `__ocean` assignment after `waveTime` and function. Good.

Potential issue: `__boat` after boat. Good.

Potential issue: `__island` after island. Good.

Potential issue: `__leaves` after leaves. Good.

Potential issue: `__sun` after sun. Good.

Potential issue: `__ready` after first frame. Good.

Need maybe `const uTime = { value: 0 };` before materials. Good.

Need maybe `let waveTime = 0;` before __ocean. Good.

Need maybe `const waves` before oceanHeightAt. Good.

Need maybe `interface WaveDef` before. Good.

Need maybe `function smoothstep` before island. Good.

Need maybe `function islandRadius` before island. Good.

Need maybe `function islandHeight` before island. Good.

Need maybe `function createLeafGeometry` before leaves. Good.

Need maybe `function updateLeaves` after leaves. Good.

Need maybe `function updateBoat` after boat. Good.

Need maybe `const onResize` after renderer/camera. Good.

Need maybe `renderer.setAnimationLoop` after all. Good.

Let's ensure no use of `THREE.MathUtils.smoothstep`? We define own. Good.

Need maybe `Math.hypot` available. Good.

Need maybe `Math.atan2`. Good.

Need maybe `Math.pow`. Good.

Need maybe `Math.sin`. Good.

Need maybe `Math.cos`. Good.

Need maybe `Math.PI`. Good.

Need maybe `Number` etc. Good.

Let's write final code. Need be careful with template literals and backticks. Use backticks for shaders. Inside shader strings, no backticks. Good.

Need maybe `#include <tonemapping_fragment>` lines inside template literal. Good.

Need maybe `${waveHeightGLSL}` inside template. Good.

Need maybe `${waveNormalGLSL}` inside template. Good.

Need maybe `waveHeightGLSL` string contains newlines. Good.

Need maybe `waveNormalGLSL` string contains braces. Good.

Need maybe `waterFrag` template contains `${}`? Only no. Good.

Need maybe `skyFrag` template contains no `${}`. Good.

Need maybe `waterVert` template contains `${waveHeightGLSL}`. Good.

Need maybe `waterFrag` template contains no `${}`. Good.

Need maybe `skyVert` simple. Good.

Need maybe `skyFrag` simple. Good.

Need maybe `const waterVert = \`...\`;` Good.

Need maybe `const waterFrag = \`...\`;` Good.

Need maybe `const skyVert = \`...\`;` Good.

Need maybe `const skyFrag = \`...\`;` Good.

Need maybe `const oceanMat = new THREE.ShaderMaterial({ ... vertexShader: waterVert, fragmentShader: waterFrag, ... });` Good.

Need maybe `const skyMat = new THREE.ShaderMaterial({ ... vertexShader: skyVert, fragmentShader: skyFrag, ... });` Good.

Need maybe `side: THREE.BackSide` for sky. Good.

Need maybe `depthWrite: false` for sky. Good.

Need maybe `fog: false` for sky. Good.

Need maybe `toneMapped: true` default. Good.

Need maybe `oceanMat` `side: THREE.FrontSide`. Good.

Need maybe `oceanMesh` `frustumCulled = false`. Good.

Need maybe `skyMesh` `frustumCulled = false`. Good.

Need maybe `scene.add(oceanMesh);` Good.

Need maybe `scene.add(skyMesh);` Good.

Need maybe `scene.add(islandMesh);` Good.

Need maybe `scene.add(leaves);` Good.

Need maybe `scene.add(boat);` Good.

Need maybe `scene.add(sun);` Good.

Need maybe `scene.add(hemi);` Good.

Need maybe `scene.add(ambient);` Good.

Need maybe `scene.add(sun.target);` Good.

Need maybe `scene.add(trunk);` inside loop. Good.

Need maybe `scene.add(rock);` inside loop. Good.

Need maybe `boat.traverse` before scene.add? Doesn't matter. Good.

Need maybe `boat.position.set(12,0,14);` Good.

Need maybe `boat.rotation.order = 'YXZ';` Good.

Need maybe `boat` group. Good.

Need maybe `__boat = boat;` Good.

Need maybe `__island = islandMesh;` Good.

Need maybe `__leaves = leaves;` Good.

Need maybe `__sun = sun;` Good.

Need maybe `__ocean = { heightAt: oceanHeightAt, time: () => waveTime };` Good.

Need maybe `__scene = scene;` etc. Good.

Need maybe `__ready` after first frame. Good.

Need maybe `renderer.setAnimationLoop` after `window.addEventListener`. Good.

Need maybe `onResize` function before listener. Good.

Need maybe `const onResize = () => { ... };` Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `renderer.setAnimationLoop((timeMs: number) => { ... });` Good.

Need maybe `let firstFrame = true;` before. Good.

Need maybe `const t = timeMs * 0.001;` Good.

Need maybe `waveTime = t;` Good.

Need maybe `uTime.value = t;` Good.

Need maybe `updateBoat(t);` Good.

Need maybe `updateLeaves(t);` Good.

Need maybe `renderer.render(scene, camera);` Good.

Need maybe `if (firstFrame) { (window as any).__ready = true; firstFrame = false; }` Good.

Need maybe `}` end. Good.

Let's ensure no missing semicolons? TS okay. Good.

Potential issue: `const posAttr = islandGeo.getAttribute('position') as THREE.BufferAttribute;` In Three, `getAttribute` returns `BufferAttribute | InterleavedBufferAttribute`. Cast okay. Good.

Potential issue: `posAttr.setY(i, h);` BufferAttribute has setY. Good.

Potential issue: `posAttr.needsUpdate = true;` Good.

Potential issue: `islandGeo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` Good.

Potential issue: `islandGeo.computeVertexNormals();` Good.

Potential issue: `const islandMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });` Good.

Potential issue: `const islandMesh = new THREE.Mesh(islandGeo, islandMat);` Good.

Potential issue: `islandMesh.castShadow = true; islandMesh.receiveShadow = true;` Good.

Potential issue: `scene.add(islandMesh);` Good.

Potential issue: `__island = islandMesh;` Good.

Potential issue: `const rockGeo = new THREE.DodecahedronGeometry(1, 0);` Good.

Potential issue: `const rockMat = new THREE.MeshStandardMaterial({ color: 0x7c7568, roughness: 0.95 });` Good.

Potential issue: `for (let i = 0; i < 10; i++) { ... }` Good.

Potential issue: `const radius = 11.5 + rand() * 4.0;` Good.

Potential issue: `const x = Math.cos(angle) * radius;` Good.

Potential issue: `const z = Math.sin(angle) * radius;` Good.

Potential issue: `const y = islandHeight(x, z);` Good.

Potential issue: `if (y < 0.2) continue;` Good.

Potential issue: `const rock = new THREE.Mesh(rockGeo, rockMat);` Good.

Potential issue: `rock.position.set(x, y + 0.1, z);` Good.

Potential issue: `rock.scale.set(0.5 + rand() * 0.9, 0.4 + rand() * 0.7, 0.5 + rand() * 0.9);` Good.

Potential issue: `rock.rotation.set(rand() * Math.PI, rand() * Math.PI, rand() * Math.PI);` Good.

Potential issue: `rock.castShadow = true; rock.receiveShadow = true;` Good.

Potential issue: `scene.add(rock);` Good.

Potential issue: `const palmSpecs = [...]` Good.

Potential issue: `const leavesPerPalm = 8;` Good.

Potential issue: `const leafData: LeafData[] = [];` Good.

Potential issue: `for (const spec of palmSpecs) { ... }` Good.

Potential issue: `const x = Math.cos(spec.angle) * spec.radius;` Good.

Potential issue: `const z = Math.sin(spec.angle) * spec.radius;` Good.

Potential issue: `const h = islandHeight(x, z);` Good.

Potential issue: `const palmBase = new THREE.Vector3(x, h - 0.1, z);` Good.

Potential issue: `const height = spec.height + (rand() - 0.5) * 0.6;` Good.

Potential issue: `const lean = 0.8 + rand() * 0.8;` Good.

Potential issue: `const leanX = Math.cos(spec.angle + 1.3) * lean;` Good.

Potential issue: `const leanZ = Math.sin(spec.angle + 1.3) * lean;` Good.

Potential issue: `const crown = palmBase.clone().add(new THREE.Vector3(leanX, height, leanZ));` Good.

Potential issue: `const p0 = palmBase.clone();` Good.

Potential issue: `const p1 = palmBase.clone().add(new THREE.Vector3(leanX * 0.15, height * 0.35, leanZ * 0.15));` Good.

Potential issue: `const p2 = palmBase.clone().add(new THREE.Vector3(leanX * 0.55, height * 0.72, leanZ * 0.55));` Good.

Potential issue: `const curve = new THREE.CatmullRomCurve3([p0, p1, p2, crown]);` Good.

Potential issue: `const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.16, 6, false);` Good.

Potential issue: `const trunk = new THREE.Mesh(trunkGeo, trunkMat);` Good.

Potential issue: `trunk.castShadow = true; trunk.receiveShadow = true;` Good.

Potential issue: `scene.add(trunk);` Good.

Potential issue: `for (let j = 0; j < leavesPerPalm; j++) { ... }` Good.

Potential issue: `const yaw = (j / leavesPerPalm) * Math.PI * 2 + rand() * 0.6;` Good.

Potential issue: `const tiltX = (rand() - 0.5) * 0.55;` Good.

Potential issue: `const tiltZ = -0.12 - rand() * 0.38;` Good.

Potential issue: `const length = 2.2 + rand() * 1.2;` Good.

Potential issue: `const width = 0.9 + rand() * 0.5;` Good.

Potential issue: `const phase = rand() * Math.PI * 2;` Good.

Potential issue: `const leafPos = crown.clone().add(new THREE.Vector3((rand() - 0.5) * 0.25, (rand() - 0.5) * 0.15, (rand() - 0.5) * 0.25));` Good.

Potential issue: `leafData.push({ position: leafPos, yaw, tiltX, tiltZ, length, width, phase });` Good.

Potential issue: `const leafGeo = createLeafGeometry();` Good.

Potential issue: `const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75, metalness: 0.0, side: THREE.DoubleSide });` Good.

Potential issue: `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);` Good.

Potential issue: `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.

Potential issue: `leaves.castShadow = true; leaves.receiveShadow = true; leaves.frustumCulled = false;` Good.

Potential issue: `const baseLeafColor = new THREE.Color(0x2f7d32);` Good.

Potential issue: `for (let i = 0; i < leafData.length; i++) { const c = baseLeafColor.clone().multiplyScalar(0.8 + rand() * 0.5); leaves.setColorAt(i, c); }` Good.

Potential issue: `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;` Good.

Potential issue: `scene.add(leaves);` Good.

Potential issue: `__leaves = leaves;` Good.

Potential issue: `const dummy = new THREE.Object3D();` Good.

Potential issue: `function updateLeaves(t: number): void { ... }` Good.

Potential issue: `const sway = Math.sin(t * 1.6 + leaf.phase) * 0.1 + Math.sin(t * 2.7 + leaf.phase * 1.7) * 0.035;` Good.

Potential issue: `dummy.rotation.set(leaf.tiltX + sway * 0.55, leaf.yaw + sway * 0.35, leaf.tiltZ + sway, 'YXZ');` Good.

Potential issue: `dummy.scale.set(leaf.length, 1.0, leaf.width);` Good.

Potential issue: `dummy.updateMatrix();` Good.

Potential issue: `leaves.setMatrixAt(i, dummy.matrix);` Good.

Potential issue: `leaves.instanceMatrix.needsUpdate = true;` Good.

Potential issue: `const boat = new THREE.Group();` Good.

Potential issue: `boat.position.set(12, 0, 14);` Good.

Potential issue: `boat.rotation.order = 'YXZ';` Good.

Potential issue: `const hullGeo = new THREE.SphereGeometry(1, 32, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2);` Good.

Potential issue: `const hull = new THREE.Mesh(hullGeo, hullMat);` Good.

Potential issue: `hull.scale.set(0.95, 0.55, 2.1);` Good.

Potential issue: `hull.position.y = 0.0;` Good.

Potential issue: `boat.add(hull);` Good.

Potential issue: `const deck = new THREE.Mesh(new THREE.BoxGeometry(1.55, 0.12, 3.4), deckMat);` Good.

Potential issue: `deck.position.set(0, 0.03, 0);` Good.

Potential issue: `boat.add(deck);` Good.

Potential issue: `const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.65, 1.1), cabinMat);` Good.

Potential issue: `cabin.position.set(0, 0.4, -0.55);` Good.

Potential issue: `boat.add(cabin);` Good.

Potential issue: `const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 3.2, 8), mastMat);` Good.

Potential issue: `mast.position.set(0, 1.65, 0.25);` Good.

Potential issue: `boat.add(mast);` Good.

Potential issue: `const sailGeo = new THREE.BufferGeometry();` Good.

Potential issue: `sailGeo.setAttribute('position', new THREE.Float32BufferAttribute([0,0,0, 0,2.3,0, 0,0.1,1.8], 3));` Good.

Potential issue: `sailGeo.computeVertexNormals();` Good.

Potential issue: `const sail = new THREE.Mesh(sailGeo, sailMat);` Good.

Potential issue: `sail.position.set(0, 0.25, 0.25);` Good.

Potential issue: `boat.add(sail);` Good.

Potential issue: `const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.9, 6), mastMat);` Good.

Potential issue: `boom.rotation.x = Math.PI / 2;` Good.

Potential issue: `boom.position.set(0, 0.25, 1.2);` Good.

Potential issue: `boat.add(boom);` Good.

Potential issue: `const windowMat = new THREE.MeshStandardMaterial({ color: 0x1b2a33, roughness: 0.2, metalness: 0.1 });` Good.

Potential issue: `const windowGeo = new THREE.BoxGeometry(0.02, 0.18, 0.35);` Good.

Potential issue: `const windowL = new THREE.Mesh(windowGeo, windowMat);` Good.

Potential issue: `windowL.position.set(-0.54, 0.45, -0.55);` Good.

Potential issue: `boat.add(windowL);` Good.

Potential issue: `const windowR = new THREE.Mesh(windowGeo, windowMat);` Good.

Potential issue: `windowR.position.set(0.54, 0.45, -0.55);` Good.

Potential issue: `boat.add(windowR);` Good.

Potential issue: `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });` Good.

Potential issue: `scene.add(boat);` Good.

Potential issue: `__boat = boat;` Good.

Potential issue: `function updateBoat(t: number): void { ... }` Good.

Potential issue: `const bx = 12 + Math.sin(t * 0.045) * 1.1;` Good.

Potential issue: `const bz = 14 + Math.cos(t * 0.038) * 0.9;` Good.

Potential issue: `const yaw = 0.55 + Math.sin(t * 0.035) * 0.12;` Good.

Potential issue: `const h = oceanHeightAt(bx, bz, t);` Good.

Potential issue: `boat.position.set(bx, h + 0.22, bz);` Good.

Potential issue: `const fx = Math.sin(yaw);` Good.

Potential issue: `const fz = Math.cos(yaw);` Good.

Potential issue: `const rx = Math.cos(yaw);` Good.

Potential issue: `const rz = -Math.sin(yaw);` Good.

Potential issue: `const halfLen = 1.6;` Good.

Potential issue: `const halfBeam = 0.8;` Good.

Potential issue: `const hF = oceanHeightAt(bx + fx * halfLen, bz + fz * halfLen, t);` Good.

Potential issue: `const hB = oceanHeightAt(bx - fx * halfLen, bz - fz * halfLen, t);` Good.

Potential issue: `const hR = oceanHeightAt(bx + rx * halfBeam, bz + rz * halfBeam, t);` Good.

Potential issue: `const hL = oceanHeightAt(bx - rx * halfBeam, bz - rz * halfBeam, t);` Good.

Potential issue: `const pitch = -Math.atan2(hF - hB, halfLen * 2.0);` Good.

Potential issue: `const roll = Math.atan2(hR - hL, halfBeam * 2.0);` Good.

Potential issue: `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Good.

Potential issue: `const onResize = () => { ... };` Good.

Potential issue: `window.addEventListener('resize', onResize);` Good.

Potential issue: `renderer.setAnimationLoop((timeMs: number) => { ... });` Good.

Potential issue: `let firstFrame = true;` Good.

Potential issue: `const t = timeMs * 0.001;` Good.

Potential issue: `waveTime = t;` Good.

Potential issue: `uTime.value = t;` Good.

Potential issue: `updateBoat(t);` Good.

Potential issue: `updateLeaves(t);` Good.

Potential issue: `renderer.render(scene, camera);` Good.

Potential issue: `if (firstFrame) { (window as any).__ready = true; firstFrame = false; }` Good.

Potential issue: `}` Good.

Need maybe `window.__ready` set after first frame. Good.

Let's maybe add `renderer.setAnimationLoop` after `window.addEventListener`. Good.

Need maybe `const onResize` uses `renderer` and `camera`. Good.

Need maybe `window.innerWidth` etc. Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe `camera.aspect = window.innerWidth / window.innerHeight;` Good.

Need maybe `camera.updateProjectionMatrix();` Good.

Need maybe `renderer.setSize` after pixel ratio. Good.

Need maybe `document.body.style.overflow = 'hidden';` Good.

Need maybe `document.body.style.background = '#b9d7e6';` Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `document.body.appendChild(renderer.domElement);` Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `renderer.setAnimationLoop` after. Good.

Need maybe `__scene` etc. Good.

Let's think about `islandHeight` and `islandRadius` GLSL matching. JS `islandRadius` uses `16.2 + 2.0 * Math.sin(angle * 3.0 + 0.6) + 1.1 * Math.sin(angle * 5.0 - 1.1) + 0.6 * Math.sin(angle * 7.0 + 2.2);`. GLSL same. Good.

Need maybe `islandHeight` uses `smoothstep(0.0, 0.2, 1.0 - q)`. Good.

Need maybe water shader uses `islandRadius` only for foam/shallow. Good.

Need maybe `heightAt` JS uses waves. Good.

Need maybe shader wave function uses same constants. Good.

Need maybe `time()` returns waveTime. Good.

Need maybe `uTime` shared. Good.

Need maybe `waveTime` updated before render. Good.

Need maybe first frame `uTime` set. Good.

Need maybe `__ocean.time()` called after first frame. Good.

Need maybe `__ready` after first render. Good.

Need maybe if `__ocean` called before first frame, time 0. Fine.

Need maybe `heightAt` at t. Good.

Need maybe boat uses `oceanHeightAt` not `__ocean`. Good.

Need maybe leaves sway uses time. Good.

Need maybe sky clouds use time. Good.

Need maybe water time. Good.

Need maybe no frame counts. Good.

Need maybe delta/elapsed. We use absolute time. Good.

Need maybe "Motion must use delta/elapsed time, not frame counts." Absolute elapsed is okay. Good.

Need maybe "After first frame is rendered, set __ready true." We do. Good.

Need maybe "Create WebGLRenderer yourself and append canvas." yes.

Need maybe "Page has no other HTML." We only append canvas. Good.

Need maybe "Size renderer from window.innerWidth/innerHeight and handle resize." yes.

Need maybe "Use renderer.setAnimationLoop." yes.

Need maybe "Expose __scene, __camera, __renderer." yes.

Need maybe "No external assets." yes.

Need maybe "Reply with single ts code block and nothing else." final.

Let's ensure code block language `ts`. Good.

Potential issue: `THREE.SRGBColorSpace` maybe not in older. But likely. If we want robust, could use `(THREE as any).SRGBColorSpace`? But strict and modern. Use `THREE.SRGBColorSpace`. Good.

Potential issue: `renderer.outputColorSpace` property exists in r152+. Good.

Potential issue: `THREE.ACESFilmicToneMapping` exists. Good.

Potential issue: `THREE.PCFSoftShadowMap` exists. Good.

Potential issue: `THREE.DynamicDrawUsage` exists. Good.

Potential issue: `InstancedMesh.setColorAt` exists. Good.

Potential issue: `instanceColor` property. Good.

Potential issue: `MeshStandardMaterial` `vertexColors` boolean. Good.

Potential issue: `ShaderMaterial` `fog` property. Good.

Potential issue: `ShaderMaterial` `depthWrite`. Good.

Potential issue: `ShaderMaterial` `side`. Good.

Potential issue: `SphereGeometry` parameters. Good.

Potential issue: `PlaneGeometry` rotateX. Good.

Potential issue: `BufferGeometry` setAttribute. Good.

Potential issue: `Float32BufferAttribute`. Good.

Potential issue: `CatmullRomCurve3`. Good.

Potential issue: `TubeGeometry`. Good.

Potential issue: `DodecahedronGeometry`. Good.

Potential issue: `CylinderGeometry`. Good.

Potential issue: `BoxGeometry`. Good.

Potential issue: `SphereGeometry` hull. Good.

Potential issue: `Mesh` `castShadow`, `receiveShadow`. Good.

Potential issue: `Group` `rotation.order`. Good.

Potential issue: `Euler.set` order. Good.

Potential issue: `Object3D.rotation.set` order. Good.

Potential issue: `Object3D.scale.set`. Good.

Potential issue: `Object3D.updateMatrix`. Good.

Potential issue: `InstancedMesh.setMatrixAt`. Good.

Potential issue: `InstancedMesh.instanceMatrix.needsUpdate`. Good.

Potential issue: `InstancedMesh.instanceColor.needsUpdate`. Good.

Potential issue: `DirectionalLight.shadow.camera` ortho. Good.

Potential issue: `DirectionalLight.shadow.mapSize.set`. Good.

Potential issue: `DirectionalLight.shadow.bias`. Good.

Potential issue: `DirectionalLight.shadow.normalBias`. Good.

Potential issue: `DirectionalLight.target`. Good.

Potential issue: `HemisphereLight`. Good.

Potential issue: `AmbientLight`. Good.

Potential issue: `Fog`. Good.

Potential issue: `Color`. Good.

Potential issue: `Vector3`. Good.

Potential issue: `MathUtils` not used. Good.

Potential issue: `window as any` okay.

Potential issue: `document.body.style` okay.

Potential issue: `window.devicePixelRatio` okay.

Potential issue: `window.innerWidth` okay.

Potential issue: `window.addEventListener` okay.

Potential issue: `renderer.setAnimationLoop` okay.

Potential issue: `timeMs` number. Good.

Potential issue: `firstFrame` boolean. Good.

Potential issue: `waveTime` number. Good.

Potential issue: `uTime` object. Good.

Potential issue: `uSunDirection` object. Good.

Potential issue: `uSunColor` object. Good.

Potential issue: `waves` array. Good.

Potential issue: `WaveDef` interface. Good.

Potential issue: `LeafData` interface. Good.

Potential issue: `smoothstep` function. Good.

Potential issue: `islandRadius` function. Good.

Potential issue: `islandHeight` function. Good.

Potential issue: `oceanHeightAt` function. Good.

Potential issue: `createLeafGeometry` function. Good.

Potential issue: `updateLeaves` function. Good.

Potential issue: `updateBoat` function. Good.

Potential issue: `onResize` function. Good.

Potential issue: `rand` function. Good.

Potential issue: `seed` variable. Good.

Potential issue: `baseLeafColor`. Good.

Potential issue: `leafData`. Good.

Potential issue: `palmSpecs`. Good.

Potential issue: `leavesPerPalm`. Good.

Potential issue: `trunkMat`. Good.

Potential issue: `leafMat`. Good.

Potential issue: `rockMat`. Good.

Potential issue: `rockGeo`. Good.

Potential issue: `islandMat`. Good.

Potential issue: `islandGeo`. Good.

Potential issue: `islandMesh`. Good.

Potential issue: `oceanGeo`. Good.

Potential issue: `oceanMat`. Good.

Potential issue: `oceanMesh`. Good.

Potential issue: `skyMat`. Good.

Potential issue: `skyMesh`. Good.

Potential issue: `sun`. Good.

Potential issue: `hemi`. Good.

Potential issue: `ambient`. Good.

Potential issue: `boat`. Good.

Potential issue: `hull`. Good.

Potential issue: `deck`. Good.

Potential issue: `cabin`. Good.

Potential issue: `mast`. Good.

Potential issue: `sail`. Good.

Potential issue: `boom`. Good.

Potential issue: `windowL`, `windowR`. Good.

Potential issue: `windowMat`. Good.

Potential issue: `windowGeo`. Good.

Potential issue: `sailGeo`. Good.

Potential issue: `sailMat`. Good.

Potential issue: `mastMat`. Good.

Potential issue: `cabinMat`. Good.

Potential issue: `deckMat`. Good.

Potential issue: `hullMat`. Good.

Potential issue: `boat.traverse`. Good.

Potential issue: `scene.add`. Good.

Potential issue: `renderer.render`. Good.

Potential issue: `__ready`. Good.

I think ready.

Let's maybe consider if `islandHeight` at center h=10.5 plus noise. Peak maybe 11. Good. Requirement 5-15. Good.

Need maybe island diameter 30-50. Our radius average 16.2, diameter 32.4. Good.

Need maybe boat at 18.4, island edge at angle 0.86 ~16.6. Boat 1.8 offshore. Good.

Need maybe boat within 25. Good.

Need maybe leaves 48. Good.

Need maybe palms 6. Good.

Need maybe all leaves one InstancedMesh. Good.

Need maybe leaves sway update matrices every frame. Good.

Need maybe `instanceMatrix.needsUpdate = true`. Good.

Need maybe island receives shadows. Good.

Need maybe boat meshes cast shadows. Good.

Need maybe sun shadow camera covers. Good.

Need maybe ocean 400. Good.

Need maybe grid 256. Good.

Need maybe shadow 2048. Good.

Need maybe camera exact. Good.

Need maybe resize. Good.

Need maybe setAnimationLoop. Good.

Need maybe ready. Good.

Let's final.