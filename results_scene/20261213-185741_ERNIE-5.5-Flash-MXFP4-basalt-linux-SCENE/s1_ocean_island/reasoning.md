We need build one complete TS file. Need obey. Need think carefully and craft high quality scene. Need no assets. Three import, addons maybe Sky? Could do gradient sky dome manually. Need strict TS zero errors. Need one code block only. Need ensure exposed. Need realistic game look.

Let's design robustly.

Need renderer append canvas. Camera exact (35,12,35) lookAt (0,2,0). OrbitControls optional but starts and doesn't move. Could include OrbitControls from three/addons/controls/OrbitControls.js, target etc. But import adds dependency. Fine. But "keep this view" perhaps no controls simpler. Maybe no orbit to ensure exact. Good.

Ocean: at least 400x400 centered origin. PlaneGeometry maybe 512x512? grid 256x256 segments (<=256). Use ShaderMaterial. Need vertex shader sum at least 3 directional Gerstner or sine. Clear visible 0.5-2 crest to trough. We can use 4 directional waves. Need normals from waves and shader colors, Fresnel sky reflection, specular, foam. Expose heightAt same function ignoring horizontal Gerstner shift. If use sine only simpler and horizontal not an issue. Requirement says Gerstner or sine. Sum at least 3 directional waves. Use 4 sine waves (or Gerstner). HeightAt straightforward. But "normals from waves" can compute analytic derivative. Need visually high quality. Could use Gerstner with horizontal shifts but heightAt ignores horizontal. However heightAt returns vertical displacement at undisplaced x,z and shader vertex uses displaced x,z for vertical? If Gerstner, position displaced horizontal and y computed with original coordinates? Standard Gerstner computes displaced x,z and y from original wave phase; vertex y can use undisplaced x,z for height function. HeightAt can match vertical displacement of vertex from original pos ignoring small horizontal. They explicitly say ignore small horizontal. Could do Gerstner. But normals more complex. Could use sum of directional sine waves for clean match and good visual. With 4 waves. Need ocean 512 units, 256 segments yields 2 units per segment; waves wavelengths maybe 28, 17, 9? Visible enough but some small waves undersampled. Could have geometry 256 segments and add normal detail via analytic derivative; fine. Could also add multiple octaves normal shader. Use 512 size and 256 segments. Need far ocean fade into horizon. Fog plus color. Sky dome gradient with sun. Could use custom ShaderMaterial sphere. Camera near origin; sky dome huge. Need horizon visible. Sky gradient, sun disc, maybe clouds? no external assets. Could add procedural clouds? Maybe shader sky with fbm clouds, but code and performance. A beautiful sky gradient and sun with haze enough. Could add distant haze. Need ocean fog. Use scene.fog color matching horizon.

Ocean shader design:
- PlaneGeometry(600,600,256,256), rotateX(-PI/2), position maybe y=0.
- Vertex shader computes waves at position.xz (before displacement) and outputs world position etc. Since plane geometry local and mesh at origin no rotation? Better geometry rotated. Use attributes position already after rotation, vertex shader uses position.xz. Mesh no rotation. Plane local positions after rotate are x,z. Good.
- Use uniforms uTime, uSunDir, uSunColor, uDeepColor, uShallowColor, uSkyColor, uHorizonColor maybe, uFogColor, uFogNear/Far? ShaderMaterial supports fog if fog true and include fog chunks? Could implement custom fog. Need scene.fog. Use ShaderMaterial with fog? If material.fog true and shader includes fog_pars and fog_fragment maybe. But easier custom distance fade based on world position and camera position. But scene fog requirement can still exist. Need far ocean blend. Implement fog in shader: distance from camera; mix with horizon color. Need cameraPosition built-in available in ShaderMaterial? yes uniform cameraPosition auto. Use worldPosition. fogFactor = smoothstep(uFogNear, uFogFar, distance(cameraPosition, worldPosition)). Also sky dome not fog.
- Sun specular: normal analytic. Use viewDir = normalize(cameraPosition - worldPos); half vector with sun. specular = pow(max(dot(normal, halfDir),0), 250) * sun color. Could also Blinn. Need use normal.
- Fresnel = pow(1 - max(dot(normal, viewDir),0), 5) etc. reflect sky color based on reflected ray y. Reflection of sky gradient: mix horizon and zenith based on reflectDir.y. Add sun glint on reflection perhaps. 
- Deep/shallow color based on wave height and maybe depth near island? Could approximate shallow near island using radial distance? Ocean around island; use shallow tint near origin? But boat at (12,14) within island? Wait island centered origin 30-50 across, boat at (12,0,14) would be on island if island radius 20! Hmm island 30-50 units across centered origin. Boat at (12,0,14), distance ~18.4 from origin, likely inside island footprint (radius 15-25). Requirement says boat floating at about (12,0,14) and island centered origin 30-50 across. There is a conflict if island radius >18.4. Need shape island with bay / boat in water at 12,14? Could make island footprint 40 across but carve a lagoon/bay around boat location? Boat at (12,14) distance 18.4, island radius maybe 20; we can shape island so that area at angle 49° is water (bay) while overall 40 across. Need ensure boat stays within 25 units origin. Island centered origin and about 30-50 across. Could make island irregular with a cove at boat position. Need heightAt at boat location water and island mesh not covering. Good.

Alternative island 30 across radius 15, boat at 18.4 just outside. "about 30 to 50 units across" 30 is allowed. Use island radius ~16-18, boat at 18.4 outside. But boat length 4, distance 18.4, hull extends to maybe 16.4, could touch shore if island radius 16. Better island radius max ~15.5, 31 across. Boat 18.4 clear. Camera sees. But island peak 5-15. Could make island 34 across radius 17 but carve bay. Let's design irregular island with max radius 20 but bay toward boat. Simpler: island base radius 15.5 with noise; 31 units across, boat 18.4 away. Fine. "about 30 to 50 units across" 31 okay. Boat about 4 long. At (12,14), 18.4 from center. Good. Camera at (35,12,35) looking at origin, boat in foreground between camera and island? Boat at (12,14) lies along camera direction (35,35) normalized ~ (0.707,0.707), distance 18.4, yes between camera and island. Good. Island radius 16, boat 18.4, close but okay. Need boat maybe extends 2 units toward island, nearest 16.4, just outside. Fine.

Island geometry: procedural radial mesh with rings. Could create custom BufferGeometry grid in polar coordinates? Need vertex colors sand/grass/rock. Need receive shadows. Build a heightfield circular disk with radial rings, maybe 128 radial segments x 64 rings. Center peak. Height function based on radius and angular noise. Need sloping into sea. Use multiple materials? Vertex colors with MeshStandardMaterial vertexColors true. For realistic, vertex colors plus roughness. MeshStandardMaterial with vertexColors, flatShading? Smooth. Could use onBeforeCompile to blend? Simpler vertex colors and maybe roughness. Need sand near water, grass higher, rock peak. Height function:
- base radius R(θ) = 15.5 + 1.8*sin(3θ+...)+1.2*sin(5θ...) maybe. Need irregular.
- normalized r = dist / R(θ).
- if r>1.15 maybe below water; geometry extends to radius 22 with underwater slope. Could create disk radius 24; height negative outside.
- height = peak * (1 - smoothstep(0,1,r?))? Need slope into sea. Use h = peak * pow(max(0,1-r), 1.4) + noise. At r=1 h=0, outside negative. Add beach shelf. Peak 8.5.
- add hills/noise: fbm-ish sin. Need deterministic.
- For r<1: h = peak * (1 - r^1.7) maybe at r=0 8.5, r=0.8 3.4, r=1 0. Add small bumps. For r>1: h = - (r-1)*4 - maybe. Geometry extends to r 1.5. Underwater visible through water? Water opaque mostly; no need but shore.
- Vertex colors based on height and slope: sand for h<1.2; grass for 1.2-5.5; rock >5.5 or steep. Need color variation. MeshStandardMaterial vertexColors, roughness 0.9. Could add second overlay? no.
- Add beach ring? vertex colors enough.
- receiveShadow true, castShadow maybe true? island can cast? It receives. Could cast too. Directional shadow covers island and boat. Need shadow camera bounds maybe -30..30, near/far. Sun position direction e.g. normalize(-0.5, 0.8, -0.3)? Need visible sun in sky. Camera looking from (35,12,35) toward origin, view direction roughly (-0.7,-0.2,-0.7). Sun should be in front-ish? If sun direction from scene to sun = (-0.45,0.55,-0.7)? Then visible maybe left/up. Need light direction from sun position. Let sunDir = normalize(vec3(-0.55, 0.62, -0.56))? DirectionalLight position = sunDir * 80. It shines from sun toward origin. Sky sun disc at direction sunDir. Camera view toward origin; sun at negative x,z (behind island from camera? camera at +x,+z looking toward origin, sun at -x,-z is in front beyond island, visible above island). Good. y 0.62, elevation ~38°. Nice. But shadows cast toward camera? Light from behind island, boat front may be shadowed? Boat at +x,+z between camera and island, sun from -x,-z means boat lit from behind, front facing camera shadow. Could be dramatic but maybe boat dark. Could choose sun from camera-left side: direction (-0.4,0.7,0.5) (sun at -x,+z), visible left of view? Camera at +x,+z, looking -x,-z; sun at -x,+z is left side. Boat lit from left/front. Sky sun maybe at left. Good. Let sunDir = normalize(-0.45, 0.68, 0.58). Light position = sunDir*90. Shadow camera covers island/boat. Boat at (12,14) within. Directional light target (0,0,0). Shadow camera ortho left/right ±35, top/bottom ±35, near 1 far 200. 2048 map. Good.

Sky: custom large sphere with ShaderMaterial side BackSide, depthWrite false. Gradient based on normalized world direction. Sun disc and glow. Could add procedural clouds using fbm in shader? Might be nice. But sky dome at radius 800, camera far 2000. Fog far maybe 350. Sky not fogged. Need sun visible. Use view direction from camera? For sky dome centered at camera? If sphere at origin radius 900 and camera near origin, direction from camera to vertex approximates. Shader varying vWorldPosition; in fragment normalize(vWorldPosition - cameraPosition). Since sphere centered origin and camera offset 50, okay. Better sky mesh position copy camera each frame? But then sun direction relative? If sphere follows camera, world position direction from camera. Could just sphere at origin radius 900; camera inside. vWorldPosition normalized gives direction from origin, slight parallax negligible. Use varying vDir = normalize(position) in vertex (object space). Since sphere centered origin. Fine. Fragment gradient based on vDir.y. Add sun = pow(max(dot(vDir, sunDir),0), 1000) etc. Need tone mapping? ShaderMaterial toneMapped default true? ShaderMaterial toneMapped true? I think yes? For ShaderMaterial, tone mapping applied only if material.toneMapped and renderer? The shader must include tonemapping_fragment? Actually ShaderMaterial does not automatically include tone mapping unless you include chunks? In three, ShaderMaterial fragment shader is used as is; renderer prepends defines but doesn't append tone mapping. Need include `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`? For ShaderMaterial, built-in chunks can be included. Need ensure output colors correct. Could set `toneMapped: false` for sky and output sRGB? Renderer outputColorSpace SRGB, ShaderMaterial output is linear? Three's ShaderMaterial does not auto convert? In recent three, colorspace_fragment chunk needed. Simpler set sky colors already in sRGB? But output conversion? Let's recall: WebGLRenderer outputColorSpace = SRGBColorSpace, for ShaderMaterial, if material.toneMapped true? The renderer injects `#define TONE_MAPPING` etc? Actually WebGLProgram prefixes fragment shader with tone mapping functions and colorspace functions, but the shader must call them. Built-in materials include chunks. ShaderMaterial custom must include `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` at end. If not, colors may appear too bright/dark. We can include. Need strict compile with GLSL chunks. Use `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` after gl_FragColor. In three r160+, chunk names `colorspace_fragment` (formerly encodings_fragment). Current three likely r180? Use `colorspace_fragment` valid. Could avoid include by setting renderer.toneMapping = ACESFilmic and material.toneMapped = false? But output color space conversion still? For ShaderMaterial, WebGLRenderer may not auto convert unless include. Hmm.

Maybe use built-in MeshStandardMaterial for ocean extended onBeforeCompile? Requirement allows. But complex. Custom ShaderMaterial with includes is fine. Need ensure version compatibility. Three latest (0.180?) uses `colorspace_fragment`. Good.

Tone mapping include in ShaderMaterial: Need `#include <tonemapping_fragment>` uses `toneMapping` function defined by renderer prefix if material.toneMapped? I think WebGLProgram includes tonemapping_pars_fragment if parameters.toneMapping !== NoToneMapping. For ShaderMaterial, parameters.toneMapping = material.toneMapped ? renderer.toneMapping : NoToneMapping. So include works. Colorspace include uses linearToOutputTexel. Good.

Ocean shader details:
Vertex:
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
varying float vCrest;
// wave params constants maybe uniforms arrays? GLSL ES 1.0? WebGL2? ShaderMaterial uses GLSL1 by default. Arrays okay. Simpler hardcode function with 4 waves and matching JS.
float waveHeight(vec2 p, float t) { ... }
vec2 waveGrad? For normals.
Use 4 sine waves:
wave1 dir normalize(1.0,0.35), wavelength 32, amplitude 0.55, speed 1.1? For sine h = A * sin(dot(dir,p)*k + t*speed) maybe phase speed. Need crest-to-trough total maybe sum amplitudes 2*sum = 2*(0.55+0.35+0.22+0.12)=2.48. Good. But visible.
Let's define:
const vec2 D1 = normalize(vec2(1.0, 0.35)); k1=2π/34; A1=0.55; omega1=1.15? phase = dot(D1,p)*k1 + t*1.1.
D2 = normalize(vec2(-0.55,1.0)); wavelength 19; A2=0.34; speed 1.45.
D3 = normalize(vec2(0.8,-0.7)); wavelength 11; A3=0.18; speed 1.9.
D4 = normalize(vec2(-0.2,-1.0)); wavelength 6.5; A4=0.09; speed 2.4.
Total max 1.16, crest-to-trough 2.32. Good. But high-frequency 6.5 with grid 2 units ~3 samples per wavelength, okay but alias. Could use 4 waves. Need "clearly visible crest-to-trough 0.5 to 2" total 2.3 maybe slightly >2. Requirement about 0.5 to 2 units. Let's target total 1.8: A 0.48+0.30+0.16+0.08=1.02 => 2.04. Fine. Or 0.45+0.28+0.15+0.07=0.95 =>1.9. Use.

HeightAt JS must exactly match. Define constants arrays in JS and generate GLSL? Could hardcode both carefully. Better define JS wave constants and inject into shader via template string? Single file, can build shader string with constants. But easier to ensure match by define JS array and construct GLSL function string. Need GLSL compile. We can create `const WAVES = [...]` and `const waveGLSL = ...` generated. But template string with numbers. Need ensure same. Could write function `waveHeightGLSL` using constants. Simpler hardcode and duplicate. Risk mismatch. We can generate GLSL from JS array:
```
type Wave = { dir: [number,number]; wavelength:number; amplitude:number; speed:number; };
const WAVES: Wave[] = [...]
const waveGLSL = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  ${WAVES.map((w,i)=>`h += ${w.amplitude.toFixed(4)} * sin(dot(normalize(vec2(${w.dir[0].toFixed(4)}, ${w.dir[1].toFixed(4)})), p) * ${(Math.PI*2/w.wavelength).toFixed(6)} + t * ${w.speed.toFixed(4)});`).join('\n')}
  return h;
}
`;
```
But `normalize(vec2(...))` constant. Fine. Need normals. Could compute gradient in shader similarly generated:
```
vec2 waveGrad(vec2 p,float t) {
 vec2 g=vec2(0.0);
 ... g += dir * k * A * cos(phase)
 return g;
}
```
Then normal = normalize(vec3(-g.x, 1.0, -g.y))? For height y = h(x,z), normal = normalize(vec3(-dh/dx, 1, -dh/dz)). Yes.

JS heightAt:
```
function heightAt(x,z,t) {
 let h=0;
 for (const w of WAVES) {
  const len=Math.hypot(...); dx=..., dz=...
  const k=2π/wavelength;
  h += amplitude*Math.sin((dx*x+dz*z)*k + t*speed);
 }
 return h;
}
```
Shader uses same. Good.

Need time() returns wave time shader uses right now. Maintain `let oceanTime=0;` update with delta in animate, set uniform. `time: () => oceanTime`. The shader uses uTime. After first frame? Need update before render. Good. If tab etc delta clamp? Use clock.getDelta maybe clamp 0.05. Requirement motion delta/elapsed. Use `const dt = Math.min(clock.getDelta(), 0.05); oceanTime += dt;` time matches. Good. Could use elapsed but wave time accumulates. time() returns oceanTime. Fine.

Ocean vertex displacement: position.y += waveHeight(position.xz, uTime). Since geometry rotated, position.y initially 0. Need world position = modelMatrix * vec4(displaced,1). vWorldPos. vNormal computed in world? Mesh no rotation, so same. Use normal. vHeight = h. vCrest maybe smoothstep. Need foam near crests. Use vHeight normalized and slope? Foam = smoothstep(0.55,0.95, h / maxAmp?) plus maybe. But water surface has crests. Could add foam near shore based on distance to island? Hard in shader without island height. Could approximate shallow near origin? But boat at 18.4 and island radius 16. Foam near shore at radius ~16. Use radial distance from origin: `float shore = smoothstep(19.0, 15.0, length(p))`? Actually foam near r 15-18. But island irregular. Could add subtle. Also boat wake? Could add foam around boat position uniform? Nice. Pass uBoatPos maybe. But requirement plus. Could add foam near boat with radial ring, but boat moves. Could update uniform. Might be nice. But ocean shader can use uBoatPos. Add foam = crest foam + shore foam + boat wake. Need not overdo. Water opaque. Add small sparkle.

Ocean fragment:
- normal normalize(vNormal)
- viewDir
- fresnel = 0.02 + 0.98*pow(1-dot(n,v),5)
- reflectDir = reflect(-viewDir,n)
- skyColor = mix(horizonColor, zenithColor, smoothstep(-0.05,0.7,reflectDir.y)) maybe plus sun glow.
- waterColor = mix(deepColor, shallowColor, smoothstep(-0.4,0.8,vHeight)) maybe based height.
- diffuse? Use sun diffuse = max(dot(n,sunDir),0) * 0.2? Water mostly reflection.
- specular = pow(max(dot(n, normalize(sunDir+viewDir)),0), 300) * 3.0; plus broader 40 *0.2.
- sun reflection on water: spec.
- color = mix(waterColor, skyColor, fresnel) + spec*sunColor.
- foam: crest foam based on vHeight and normal? `float crest = smoothstep(0.55, 0.95, vHeight / 1.0);` total max ~0.95. Use `vHeight` threshold 0.55. Add noise? No texture; procedural hash/noise in shader for foam pattern. Could use simple value noise. Need no external. Add foam pattern using sin combos. But no need. Use `foam = smoothstep(0.62,0.9,vHeight) * 0.5` plus shore. Mix white.
- distance fog: `float fogFactor = smoothstep(uFogNear, uFogFar, distance(cameraPosition, vWorldPos)); color = mix(color, uFogColor, fogFactor);` Need horizon color maybe. Scene fog color. Use `uFogColor`. If sky horizon similar.
- tone mapping and colorspace includes.
Potential issue custom shader includes `#include <fog_pars_fragment>` not needed.

Need ocean receive shadows? ShaderMaterial custom doesn't receive shadows unless implement. Requirement boat meshes cast shadows, island receives. Ocean doesn't need receive. Fine.

Boat:
Group at (12,0,14). At least 3 meshes: hull, deck, cabin, mast, sail. Need primitives. Need good-looking. Build hull from maybe CapsuleGeometry? Three has CapsuleGeometry. Hull shape could be a scaled sphere/capsule? Need boat 4 units long. Use `CapsuleGeometry(0.55, 2.4, 8, 16)` oriented along z? Capsule axis Y by default. Rotate X 90 to align Z. Scale x maybe 1.0, y? But capsule gives rounded hull. Could use custom hull geometry from Lathe? Primitives allowed. Use `SphereGeometry` scaled (0.7,0.45,2.0) maybe half? A full ellipsoid looks like hull. Add deck box on top. Better hull: `CapsuleGeometry(0.55, 2.2, 8, 16)` rotate X π/2, scale (1.0,0.65,1.0)? Capsule axis Y, after rotate axis Z. Scale y (vertical) 0.7. Position y=0.25. But capsule full round; waterline hides bottom. Add deck as flattened box or shape. Could use `BoxGeometry(1.2,0.12,3.0)` with bevel? no. Add cabin box, mast cylinder, sail as custom triangle geometry (BufferGeometry) or `PlaneGeometry` shaped? Need sail. Could make triangular sail with BufferGeometry, MeshStandardMaterial DoubleSide. At least 3 meshes. Add boom cylinder. Add railing? maybe.
Need shadows: traverse set castShadow true, receiveShadow maybe. Group exposed. Boat y follows height + constant offset. Pitch/roll from slope sample. Need orientation. Boat forward along local +Z or -Z? Hull capsule axis Z. Let's define boat local forward +Z. Group at x,z. Sample front (x + forward.x*1.6, z + forward.z*1.6), behind, side. But boat may drift/rotate slowly. Need compute heading. Could keep heading fixed or slowly rotate. Requirement may drift slowly. We can set boat position drift within 25 origin. Start (12,14), maybe drift small circular. But heightAt at current. Need pitch/roll follow slope. If boat rotates, sample along local axes. Simpler keep heading angle maybe -? Boat aligned roughly toward island? Camera sees. We can set heading = -0.6? Need boat orientation. We can slowly yaw. But sampling front/behind with heading. Use `boatHeading` updated slowly. Position drift:
```
const boatBase = new THREE.Vector2(12,14);
const drift = 0.6;
boat.position.x = 12 + Math.sin(oceanTime*0.05)*0.8;
boat.position.z = 14 + Math.cos(oceanTime*0.04)*0.6;
```
Distance from origin ~18.4 ±, within 25. Good.
Heading maybe `0.35 + Math.sin(oceanTime*0.03)*0.15`? Need boat forward local +Z transformed by rotation.y = heading. In Three, local +Z rotated by y heading gives (sin heading, 0, cos heading). So forward = (sin h, cos h). Sample.
Height:
```
const h = heightAt(x,z,t);
boat.position.y = h + 0.28; // hull center? 
const frontH = heightAt(x+fx*1.4,z+fz*1.4,t)
...
const pitch = Math.atan2(frontH - backH, 2.8); // rotation around local X? If forward +Z, pitch positive nose up? Need sign.
const roll = Math.atan2(leftH - rightH, 1.4)? 
boat.rotation.set(pitch, heading, roll, 'YXZ')? 
```
Need correct. Three Euler order. If group rotation order 'YXZ', yaw then pitch/roll local. Set `boat.rotation.order='YXZ'; boat.rotation.y=heading; boat.rotation.x = ...; boat.rotation.z=...`. For local forward +Z, pitch around X: positive rotation.x rotates +Z toward -Y? Rotation X positive: z axis -> (0, -sin, cos) so nose down. If front higher, need nose up => rotation.x negative? Let's derive. Rotation around X by angle a: y' = y cos - z sin; z' = y sin + z cos. Local forward (0,0,1) -> (0, -sin a, cos a). So positive a gives forward y negative (nose down). If frontH > backH, slope upward forward, need forward y positive => a negative. So pitch = -atan2(frontH-backH, length). Roll around Z: local right +X? Rotation Z positive: x axis -> (cos, sin,0), so right side up. If rightH > leftH, need right up => positive roll. So roll = atan2(rightH-leftH, width) maybe. Need sample side. Right vector local +X rotated yaw = (cos h, 0, -sin h)? Rotation Y: x axis -> (cos,0,-sin). So right = (cos h, -sin h) in x,z. left opposite. If rightH > leftH, roll positive. Good.
Use smoothing? Requirement every frame follows. Could directly set, maybe add slight damping? It says follows; direct okay. Could use `MathUtils.damp` but then not exact? Fine. Use direct with slope. Add constant offset 0.35. Need boat stays within 25. yes.

Boat visual:
- Hull: CapsuleGeometry(0.55, 2.3, 6, 16) rotate X π/2, scale maybe (1.0,0.75,1.0). Material wood dark brown, roughness 0.55, metalness 0.0. But capsule full, deck on top. Position y=0.1? Group origin at waterline? If group y = water + 0.35, hull center at y=0.0, capsule vertical radius 0.55*0.75=0.41, bottom -0.41 => waterline group y 0.35 => bottom -0.06 submerged. Good.
- Deck: BoxGeometry(1.15,0.12,2.9) at y=0.38, maybe color light wood. But box corners; okay. Could use `CylinderGeometry`? no.
- Cabin: BoxGeometry(0.8,0.55,1.0) at y=0.7 z=-0.3, white/cream. Add roof? maybe.
- Mast: CylinderGeometry(0.045,0.06,2.8,8) at y=1.8 z=0.2. Wood.
- Sail: triangular BufferGeometry with vertices (0,0,0), (0,2.2,0), (1.4,0.2,0)? Need plane in local XY? Sail should be vertical, oriented along boat. Use BufferGeometry positions in local coordinates relative to mast. Could create triangle with points (0,0,0), (0,2.3,0), (1.5,0.1,0) in XY plane at z=0.2? But sail plane normal Z, visible from camera side. DoubleSide. Add slight curve? Could use PlaneGeometry and shape? Simpler triangle. Add second sail? At least one. Use `MeshStandardMaterial({color:0xf5efe0, side:DoubleSide, roughness:0.8})`. Sail cast shadow. Add boom cylinder along X at y=0.2? Maybe.
- Add small flag? optional.
Need group meshes cast shadows. Use traverse.

Island:
Need custom geometry. Let's design with polar grid:
- radial segments 160? <= maybe. rings 80. vertices (rings+1)*(segments+1) ~13k fine. Indices. Need center duplicated? Could use rings from 0 to maxR. At r=0 all segments duplicate; okay. Build positions, colors, indices. Need normals computeVertexNormals.
- max radius maybe 23 (underwater slope). Island radius base 15.8. Height function.
Need deterministic noise. Implement JS `hash2`, `valueNoise2`, `fbm`. Use for island height and color. Need no external.
Height function:
```
function islandRadius(theta) {
 return 15.2 + 1.6*Math.sin(theta*3+0.7) + 0.9*Math.sin(theta*5-1.2) + 0.5*Math.sin(theta*8+2.1);
}
function islandHeight(x,z) {
 const r = Math.hypot(x,z);
 const theta = Math.atan2(z,x);
 const R = islandRadius(theta);
 const rn = r / R;
 let h;
 if (rn < 1) {
   const base = 8.8 * Math.pow(1 - rn, 1.55); // peak 8.8
   const hills = (fbm(x*0.18+10,z*0.18-4)-0.5)*1.6 * smoothstep? 
   h = base + hills * smoothstep(0.15,0.8,rn)? maybe hills near center.
   // beach flatten near edge: multiply by smoothstep? 
 } else {
   h = - (rn-1)*5.0 - 0.4; 
 }
 // add small detail
 return h;
}
```
Need peak 5-15. 8.8 + noise maybe 10. Good. But at center rn=0 base 8.8, hills maybe ±0.8. Fine.
Need slope into sea. At rn=1 h=0. Outside negative. Geometry max radius 23, R~15 => rn 1.5, h=-2.9. Underwater. Good.
Need sand near water and grass higher. Vertex color based on h and slope. Compute normal? We can approximate slope via finite differences or use height. For color:
- if h < 0.35: wet sand dark (0.55,0.45,0.28)
- h < 1.4: sand (0.82,0.72,0.48)
- h < 5.2: grass mix (0.22,0.45,0.16) with variation
- h < 7.2: darker grass/rock mix
- >7.2: rock (0.38,0.36,0.32)
Need slope rock: compute normal? Could compute gradient and if steep > threshold use rock. We can compute normal after geometry and then color? Easier compute approximate gradient:
```
const eps=0.2; const hx=(islandHeight(x+eps,z)-islandHeight(x-eps,z))/(2eps); ...
const slope=Math.hypot(hx,hz);
```
If slope > 1.2 and h>1.5 -> rock. Add noise variation.
Need maybe add a few rocks? Not required. Could add 3 boulders as dodecahedrons on island, cast/receive. Nice but not necessary. Palm trees 5.

Palm trees:
At least 5. Need curved trunk and crown leaves. Draw ALL leaves of all palms as ONE InstancedMesh with at least 30 instances. Sway by updating instance matrices every frame and needsUpdate. Expose __leaves. Need leaves count >=30. If 5 palms * 7 leaves =35. Good. Could do 6 palms * 8 =48. Need one InstancedMesh. Geometry leaf: maybe custom curved plane or cone? Need leaves look like palm fronds. Use a custom BufferGeometry shaped like a long tapered leaf with slight curve, maybe 8 segments, double-sided. Or use `PlaneGeometry(0.35, 2.2, 1, 6)` and bend vertices? Could create geometry once, instance transforms. Need all leaves one InstancedMesh. Use MeshStandardMaterial color green, side DoubleSide, roughness 0.8. Could use vertex colors? no. One material.
Need trunks as separate meshes (5+). Curved trunk: use `TubeGeometry` along CatmullRomCurve3, radius taper? TubeGeometry constant radius. Could use `CylinderGeometry` segments? Curved trunk via several cylinder segments or TubeGeometry. Requirement curved trunk. Use TubeGeometry with curve points, radius 0.12, radialSegments 6, tubularSegments 12. But constant radius. Good. Material brown. Each palm group? We can create trunk mesh and add to island group? Island exposed as Mesh or Group. If island is Group containing terrain and palms/trunks, __island group receives shadows? Requirement "Expose the island (Mesh or Group) as __island; it receives shadows." If group, set terrain receiveShadow. Could make island Group with terrain mesh and palm trunks. But __island receives shadows? Group doesn't have receiveShadow. Better expose terrain Mesh as __island and add palms to scene separately? But island should include palms? Not required. Could create islandGroup and set `islandGroup.traverse` receiveShadow, but group property not. The wording likely accepts group. But to be safe, make `__island` the terrain Mesh, and add palm trunks to scene or to a separate group. But island centered origin includes palms visually. Could add trunks as children of terrain mesh? Mesh can have children. Then __island is Mesh and receives shadows. Add trunks as children of terrain mesh. But terrain mesh at origin, fine. Leaves InstancedMesh added to scene or terrain? If child of terrain, instance matrices local. Fine. Expose leaves. But if terrain mesh has children, its geometry only terrain. Good.
Need palm positions on island. Choose 6 positions with radius 5-11, angles. Need height at position. Need avoid center peak? Palms on slopes. Use deterministic positions:
```
const palmDefs = [
 {x:-6,z:4}, {x:4,z:-7}, {x:8,z:5}, {x:-3,z:-9}, {x:10,z:-2}, {x:-9,z:-3}
]
```
Need ensure on island (r < R). At r ~10, height maybe 2-4. Good. Need not in water. Compute y = islandHeight(x,z). Trunk base at y. Curved trunk: points from base to top with lean. Use CatmullRomCurve3:
p0=(x,y,z), p1=(x+leanX*0.3, y+1.2, z+leanZ*0.3), p2=(x+leanX*0.8, y+2.4, z+leanZ*0.8), p3=(x+leanX*1.2, y+3.2, z+leanZ*1.2). Height ~3.2. Palm crown at top. Need leaves instance matrices. For each palm, leaves count maybe 8. Each leaf geometry local origin at base, extends along +Y? Need orient. We can define leaf geometry along +X maybe easier. Let's design leaf geometry in local space: base at origin, extends along +X, width in Z, slight downward curve in Y. Then instance matrix rotates around Y to radial direction and tilts down. Need all leaves one InstancedMesh. For each leaf:
- position = crown top + small offset.
- rotation: yaw angle around Y, pitch downward around Z? If leaf extends +X, to droop, rotate around Z negative? Rotation Z positive rotates +X toward +Y (up). Negative rotates +X toward -Y (down). So rotation.z = -droop (0.2-0.6). Also yaw around Y. Use Euler order YXZ? Matrix compose with quaternion from Euler(0, yaw, -droop, 'YXZ')? Need order. Could use `new THREE.Euler(0, yaw, -droop, 'YXZ')`. But if yaw around Y then z tilt local? Euler order YXZ applies? Three Euler order 'YXZ' means rotations applied? Quaternion setFromEuler. Fine. Simpler create quaternion: qYaw around Y, qTilt around Z, multiply qYaw * qTilt. Leaf local +X; yaw rotates direction, tilt droops. Good.
- scale maybe length variation. Geometry length 2.2, width 0.45. Instance scale (0.8-1.2, 1, 0.8-1.2). But scaling x length. Use matrix compose(position, quaternion, scale).
- Sway: update every frame. Need base transforms stored. For each leaf, add wind sway: yaw += sin(time*1.3 + phase)*0.08; droop += sin(time*1.7+phase)*0.05; maybe position slight. Update matrices. `leaves.instanceMatrix.needsUpdate = true`.
Need leaves cast shadows? InstancedMesh castShadow true. It may be expensive but okay. Leaves receive? maybe.
Need all leaves of all palms one InstancedMesh. Yes.
Need trunk meshes maybe cast shadows. Add to island mesh children? If terrain mesh has children, shadow map includes. Good.
Need island receives shadows. Terrain receiveShadow true. Trunks receive/cast.

Need sky sun visible. Sky shader:
Vertex:
```
varying vec3 vDir;
void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }
```
But if sky sphere centered origin, camera inside. Use `gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);` with depthWrite false, side BackSide. Need renderOrder -1? Set `sky.renderOrder=-1000`, material.depthWrite=false, depthTest=false? If depthTest false, draws over? Render first with depthWrite false and depthTest false, then ocean draws over. Good. But if sky sphere radius 900 and camera far 2000. Use depthTest false, depthWrite false, side BackSide. `frustumCulled=false`. 
Fragment:
```
uniform vec3 uSunDir; uniform vec3 uZenith; uniform vec3 uHorizon; uniform vec3 uSunColor;
varying vec3 vDir;
float hash...
// maybe clouds using fbm on direction projected
void main(){
 vec3 dir=normalize(vDir);
 float h=clamp(dir.y,0.0,1.0);
 vec3 col=mix(uHorizon,uZenith,pow(h,0.55));
 // sun
 float sd=max(dot(dir,uSunDir),0.0);
 col += uSunColor * pow(sd, 1200.0)*4.0; // disc
 col += uSunColor * pow(sd, 80.0)*0.35; // glow
 col += uSunColor * pow(sd, 8.0)*0.08;
 // horizon haze
 col = mix(col, uHorizon, smoothstep(0.0,-0.15,dir.y)?) 
 // clouds maybe
 gl_FragColor=vec4(col,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Need sun disc visible. If sunDir y 0.68, camera view center y? Camera looks at (0,2,0) from y12, downward. Sun at elevation 43°, might be above view? Camera vertical FOV 50, looking down ~11°, top of view ~14° above horizon. Sun elevation 43° not visible! Need camera view keep exact but sun visible maybe not necessarily in frame? "with a visible sun position" likely sun should be visible in sky. Need choose sun elevation lower, maybe 18-22° so within camera view? Camera at (35,12,35) looking at (0,2,0): direction downward angle atan(10/49.5)=11.4°. Vertical FOV 50 => top ray 13.6° above horizontal. Sun elevation must <13.6° to be visible. That's low, sunset. Could set sunDir y=0.22 (12.7°), x/z negative. But shadows long. Nice tropical sunset. But "realistic good-looking" maybe golden hour. Need sun visible near horizon. Let's set sunDir = normalize(-0.55, 0.28, 0.62)? Elevation asin(0.28)=16.3°, slightly above top? Camera top 13.6. Need y 0.20 =>11.5°. Use sunDir = normalize(-0.62, 0.22, 0.75)? y normalized 0.22/sqrt(0.384+0.048+0.562)=0.22/0.997=0.221 =>12.8°, just visible near top. But sky sun maybe at top edge. Could set camera fov 55? Requirement camera exact position/lookAt, fov not specified. Use fov 55, top angle 16.1°, sun 12.8 visible. Good. But island and boat composition. Use fov 50? Let's use 52. Top ~14.6. Sun 12.8. Fine. Sun direction with x,z negative? Camera at +x,+z looking toward origin, view horizontal direction (-0.707,-0.707). Sun at (-0.62,+0.75) is left of view (x negative, z positive) angle? Dot with view dir (-0.707,-0.707): 0.438-0.530=-0.092, slightly behind? Hmm sun z positive means from camera to sun has +z, while view has -z. It may be to left/back, not in front. Need sun in front of camera: direction from camera to sun should have negative x and negative z (same as view). So sunDir x,z both negative. Use (-0.55,0.22,-0.80) normalized. Elevation 12.8. Horizontal direction angle atan2(z,x)=atan2(-0.8,-0.55)= -124.5°; view horizontal angle atan2(-0.707,-0.707)=-135°. Difference 10.5°, within horizontal FOV ~75. Good. Sun visible upper-left-ish. Light from behind island (negative x,z), boat front shadow. But golden hour backlight can look good, boat silhouette? Need boat visible. Hemisphere fill. Could choose sun x,z negative but less behind: (-0.75,0.22,-0.55) horizontal angle -143.7°, diff 8.7. Still behind island. Boat at +x,+z, sun behind it relative camera? Light direction from sun to scene = (0.75,-0.22,0.55), so lights boat from +x,+z? Wait directional light position = sunDir*100 = (-75,22,-55). Light rays travel from position to target (0,0,0): direction (0.75,-0.22,0.55). At boat (12,14), light comes from direction from boat to sun = (-0.75,0.22,-0.55), i.e., from behind island, so camera-facing side of boat (toward +x,+z) is away from sun? Actually surface normal toward camera (+x,+z) dot lightDir from surface to sun (-x,-z) negative => shadow. Boat dark. But hemisphere fill and maybe add fill directional? Requirement add hemisphere/ambient. Could add a soft fill directional from camera side no shadows, low intensity. That will illuminate boat. Good. Or choose sun from side with x negative z positive? Not in front. Could set sun at (-0.8,0.22,0.2) maybe visible left? Camera view -x,-z; sun z positive is to left/back? Dot with view = 0.566-0.141=0.425 positive actually in front? Wait view dir from camera to origin = (-0.707, -0.2, -0.707). Sun dir (-0.8,0.22,0.2): dot = 0.566 -0.044 -0.141 =0.381 >0, so in front hemisphere, angle ~67° from view center; horizontal FOV maybe 75, at edge. Sun z positive means from camera to sun has +z, but camera at z35, sun at z20? Direction +z? Actually sunDir is direction from origin to sun, not from camera. Camera at (35,12,35), sun at (-80,22,20). Vector camera->sun = (-115,10,-15), mostly -x, slight -z. So in front. Good. Sun at x negative, z positive is left side. Light from sun to boat direction (0.8,-0.22,-0.2), from boat to sun (-0.8,0.22,0.2). Boat camera-facing normal (+x,+z) dot (-0.8,+0.2) negative x but positive z, maybe side lit. Better. Visible sun? Camera->sun horizontal angle atan2(-15,-115)= -172.6°? View angle -135°, diff 37.6°, within horizontal half FOV ~37.5 at fov52 aspect 16:9 horizontal ~78, half 39. So at left edge. Could be visible. But sun elevation 12.7, top. Hmm.

Could increase FOV to 60 to include sun. Camera exact position and lookAt, fov 60. Horizontal FOV ~91 at 16:9, half 45.5. Sun at 37° left visible. Vertical top 18.4°, sun 12.7 visible. Good. Use fov 58 maybe. Game-like wide. Camera at 35,12,35, distance ~51, island 30 across fills. FOV 55. Let's set 55. Sun direction choose (-0.62,0.24,0.35) normalized. Elevation 14.2? y 0.24/sqrt(0.384+0.058+0.1225)=0.24/0.752=0.319 =>18.6°, too high. Need y 0.18. Let's calculate. Want elevation 12° => y=0.208. Horizontal magnitude 0.978. Choose x=-0.75,z=0.45 normalized horizontal length 0.875? Need normalize. Let's set vector (-0.78,0.21,0.42). Length sqrt(0.608+0.044+0.176)=0.910; normalized y=0.231 =>13.4°. Horizontal angle atan2(0.42,-0.78)=151.7° (or -208.3). View angle -135°, diff 16.7°? Wait angle between horizontal vectors: view (-0.707,-0.707) angle -135; sun (-0.78,0.42) angle 151.7 (or -208.3). Difference 73.3°? Let's compute dot = (-0.707*-0.78)+(-0.707*0.42)=0.551-0.297=0.254 => angle 75.3°. Too far left, outside horizontal half 45. Need sun x,z both negative for in front. Choose (-0.78,0.21,-0.42). Horizontal angle atan2(-0.42,-0.78)= -151.7°, diff 16.7°, good. Sun from behind-left. Boat backlit. Add fill. Fine. Sun visible upper-left. Use sunDir = normalize(-0.78,0.21,-0.42). Elevation asin(0.21/0.910)=13.3°. Good. Directional light from behind island. Shadows cast toward camera, dramatic. Boat may be silhouette but fill.

Could instead put sun to right/front? To be visible and light boat, sun should be roughly camera direction but then behind camera not visible. Can't have both. Backlight is fine with fill.

Sky colors: zenith deep blue (0.12,0.32,0.65), horizon warm (0.95,0.72,0.52) maybe sunset. Sun color (1.0,0.75,0.45). Fog color horizon (0.72,0.78,0.82)? If sunset, fog warm. Need ocean deep blue. Tone mapping ACES. Use renderer.toneMappingExposure maybe 1.1. Sky shader colors linear? We can specify colors in linear-ish. Three Color from hex converts sRGB to linear? `new THREE.Color(0x...)` in recent three with color management converts? Yes Color.setHex assumes sRGB and converts to linear working. Uniform colors linear. Shader output then tone mapping + colorspace. Good.
Ocean colors: deep #063a52, shallow #1aa6a0, sky reflect. Use uniforms Color.

Need maybe add sun lens? no.

Clouds: Could add procedural clouds in sky shader. Might improve. Use fbm with 4 octaves based on direction projected. But custom shader compile. Could add simple 2D noise on dir.xz/(dir.y+0.2) to create clouds near horizon. But sun low, clouds. Need not. Maybe add subtle cloud bands:
```
float cloud = fbm(dir.xz/(dir.y+0.25)*2.0 + ...);
cloud = smoothstep(0.55,0.8,cloud) * smoothstep(0.02,0.2,dir.y) * (1-smoothstep(0.5,0.8,dir.y));
col = mix(col, vec3(1.0,0.85,0.75), cloud*0.35);
```
Need fbm functions. Fine.

Ocean shader needs maybe use derivatives? no.

Need renderer settings:
```
const renderer = new THREE.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.05;
renderer.outputColorSpace=THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```
Need body margin 0? Page no other HTML. Can set style. `document.body.style.margin='0'; document.body.style.overflow='hidden';` canvas display block. Fine.
Scene fog: `scene.fog = new THREE.Fog(0xb9c9d6, 80, 320);` But sky horizon warm. Use fog color maybe 0x9fb7c9. Ocean shader uses same. Need far ocean blend. If fog near 90 far 330. Ocean size 600, camera far 1200. Horizon at 300. Good.
Camera: `new THREE.PerspectiveCamera(55, aspect, 0.1, 2000); camera.position.set(35,12,35); camera.lookAt(0,2,0);` exact.
Sun: DirectionalLight color warm, intensity maybe 3.0? Three r155 physically correct lights default? Directional intensity 3 okay. Hemisphere 0.6. Ambient maybe 0.2. Add fill directional from camera side intensity 0.6 no shadow. But requirement sun exposed. Use `__sun = sun`.
Shadow camera: left/right ±32, top/bottom ±32, near 1, far 200. Position sunDir*90. Target 0. Need shadow camera covers boat at (12,14) and island radius 16. Ortho ±32 enough. mapSize 2048. Bias -0.0005, normalBias 0.02. `sun.shadow.camera.near=1; far=220`. `sun.shadow.camera.updateProjectionMatrix()`.
Need maybe shadow camera target at (0,0,0). Add target to scene? DirectionalLight target default at origin but must add target to scene if changing? Default target at (0,0,0) and not in scene? It works if target matrixWorld updated? Usually add target. Do `scene.add(sun.target)`.
Need sun position = sunDir * 90. But directional light direction from position to target. Good.

Need resize handler.

Need expose:
```
(window as any).__scene=scene; ...
(window as any).__ocean={heightAt, time:()=>oceanTime};
(window as any).__boat=boat;
(window as any).__island=islandMesh;
(window as any).__leaves=leaves;
(window as any).__sun=sun;
```
Need after first frame rendered set __ready true. Use flag:
```
let firstFrame=true;
renderer.setAnimationLoop(()=>{ ... renderer.render(scene,camera); if(firstFrame){firstFrame=false;(window as any).__ready=true;} });
```
Need time update before first render. Good.

Potential strict TS issues:
- `window as any` okay.
- ShaderMaterial uniforms types. Use `{ value: ... }`.
- `THREE.ShaderMaterial` with vertexShader strings.
- `BufferGeometry.setAttribute` etc.
- `InstancedMesh` count. `setMatrixAt`.
- `Object3D` matrix. Use `const dummy = new THREE.Object3D();` or Matrix4 compose. For leaves update, use `const m = new THREE.Matrix4(); const q = new THREE.Quaternion(); const e = new THREE.Euler();` etc.
- Need avoid unused variables? tsc noUnusedLocals? `tsc --strict` does not include noUnusedLocals by default. But could. We can keep clean.
- Type for wave dir tuple. `type Wave = { dir: THREE.Vector2? }` but GLSL generation. Use `[number, number]`.
- `Math.hypot` etc.
- `THREE.MathUtils.smoothstep`? There is MathUtils.smoothstep(x,min,max). Use custom.
- Need `islandHeight` used before declaration? function hoisted.
- `fbm` etc.
- `THREE.CatmullRomCurve3` and TubeGeometry.
- `MeshStandardMaterial` with vertexColors true.
- For terrain geometry, color attribute. Need `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));`
- Indices: for rings 0..rings, segments 0..segments. At r=0 duplicates; okay. Build.
- Need normals. `geometry.computeVertexNormals();`
- Terrain mesh receiveShadow true, castShadow true? Island casting shadow maybe. Set both.
- Add trunks as children of islandMesh? If islandMesh has geometry and children, its matrixWorld identity. Fine. But if we add leaves as child of islandMesh, instance matrices local. Good. However `__island` Mesh receives shadows. Great.
- Palm trunk TubeGeometry curve points local to island? If child of islandMesh at origin, use world coords same. Good.
- Leaves InstancedMesh child of islandMesh. Instance matrices positions world local same. Good.
- But leaves need update every frame; if child of island, fine.
- Need leaves castShadow true. InstancedMesh castShadow. Good.
- Need all leaves one InstancedMesh. Yes.
- Need at least 30 instances. Use 6 palms * 8 =48. Good.
- Need palm trunks maybe 6 meshes. At least 5. Good.
- Need curved trunk. TubeGeometry.
- Need leaves geometry. Let's design:
```
function createLeafGeometry(): THREE.BufferGeometry {
 const segs=8; const positions:number[]=[]; const indices:number[]=[];
 for (let i=0;i<=segs;i++){
   const t=i/segs;
   const x=t*2.2;
   const y=-0.35*t*t + 0.12*Math.sin(t*Math.PI); // droop curve
   const width=0.42*Math.sin(Math.PI*Math.pow(t,0.7))*(1-t*0.2)+0.02;
   // two vertices at z ± width/2
   positions.push(x,y,-width/2, x,y,width/2);
 }
 for i<segs: indices push a,b,c etc.
 // maybe central ridge? two vertices enough flat. DoubleSide.
 geometry.setAttribute...
 geometry.computeVertexNormals();
 return geometry;
}
```
But leaf plane horizontal? It extends x, width z, y curve. Good. Normals mostly up. DoubleSide.
Could add a central spine? no.
- Leaf material `MeshStandardMaterial({color:0x2f7d32, roughness:0.75, metalness:0, side:THREE.DoubleSide})`. Maybe vertex colors gradient? Could add color attribute to leaf geometry from base dark to tip light. Nice. Use vertex colors true. Add colors per vertex based on t: mix dark/light. But material color multiplies. Could set material color white and vertex colors. Use `vertexColors:true`. Good.
- Leaves cast shadows. 48 instances.

Palm positions and crown. Need store leaf base data:
```
type LeafInstance = { position: THREE.Vector3; yaw:number; droop:number; scale:number; phase:number; };
const leafInstances: LeafInstance[] = [];
```
For each palm:
- base position (x, y, z)
- lean vector maybe (0.8,0,0.4) normalized * random.
- trunk curve points. Use `new THREE.CatmullRomCurve3([...])`.
- TubeGeometry(curve, 12, 0.11, 6, false). Mesh. Add to islandMesh. cast/receive.
- crown = curve.getPoint(1) maybe top. Add small sphere? Could add coconut cluster? not necessary.
- for j 0..7:
  yaw = j/8*2π + random
  droop = 0.15 + random*0.35
  scale = 0.8+random*0.4
  position = crown + (0,0.05,0)
  leafInstances.push.
Need deterministic random. Implement `let seed=...; function rand(){ seed = (seed*1664525+1013904223)>>>0; return seed/4294967296; }`. Use.
Need leaves matrices initial set. In animate update:
```
const t = oceanTime;
for (let i=0;i<leafInstances.length;i++){
 const L=...
 const sway = Math.sin(t*1.4 + L.phase)*0.09 + Math.sin(t*2.3+L.phase*1.7)*0.03;
 const yaw = L.yaw + sway*0.6;
 const droop = L.droop + Math.sin(t*1.8+L.phase)*0.06;
 e.set(0, yaw, -droop, 'YXZ'); // Euler order? 
 q.setFromEuler(e);
 m.compose(L.position, q, new THREE.Vector3(L.scale,1,L.scale)); // avoid new each frame? use temp scale.
 leaves.setMatrixAt(i,m);
}
leaves.instanceMatrix.needsUpdate=true;
```
Need `Euler` order parameter in set? `e.set(0, yaw, -droop, 'YXZ')` yes. But if order YXZ, rotations? Fine.
Need temp objects outside loop to avoid allocations:
```
const leafMatrix = new THREE.Matrix4();
const leafQuat = new THREE.Quaternion();
const leafEuler = new THREE.Euler(0,0,0,'YXZ');
const leafScale = new THREE.Vector3();
const leafPos = new THREE.Vector3();
```
But L.position is Vector3. Use.
Need leaves instanceMatrix usage dynamic? `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.
Need initial matrices before first render. Call updateLeaves(0) after creation.

Boat update:
Need boat group. Build with materials. Use `const boat = new THREE.Group(); boat.position.set(12,0,14);` Add meshes. Need maybe group rotation order. `boat.rotation.order='YXZ';`
Hull geometry: `new THREE.CapsuleGeometry(0.55, 2.2, 6, 16)`; rotateX(Math.PI/2); scale? If scale mesh, okay. `hull.scale.set(1.0,0.72,1.0)` after rotate? Capsule axis after rotate along Z, vertical radius 0.55, scale y 0.72. But scaling mesh y affects world vertical. Good. Position y=0.05. Material `MeshStandardMaterial({color:0x5a2f1b, roughness:0.45, metalness:0.05})`. Maybe add a lighter stripe? Could add second hull? Not necessary.
Deck: `BoxGeometry(1.05,0.10,2.7)` at y=0.36. But box intersects capsule. Color 0xb98a52. Add cabin `BoxGeometry(0.72,0.5,0.9)` at y=0.66,z=-0.35, color 0xf2ead8. Roof maybe `BoxGeometry(0.82,0.08,1.0)` y=0.95. Mast cylinder at y=1.6 z=0.25 height 2.6. Sail triangle. Need sail geometry:
```
const sailGeo = new THREE.BufferGeometry();
const verts = new Float32Array([
  0.02, 0.15, 0.0,
  0.02, 2.35, 0.0,
  1.45, 0.35, 0.0
]);
sailGeo.setAttribute('position', new THREE.BufferAttribute(verts,3));
sailGeo.computeVertexNormals();
const sail = new THREE.Mesh(sailGeo, new THREE.MeshStandardMaterial({color:0xf7f1df, side:THREE.DoubleSide, roughness:0.85}));
sail.position.set(0.05,0.25,0.25); // relative group? mast at z0.25, sail plane XY at z0.25
```
But triangle points local. Add to boat. Need maybe rotate sail slightly around Y to catch wind? Could set sail.rotation.y=-0.15. Fine.
Boom: cylinder along X? `CylinderGeometry(0.035,0.035,1.5,6)` rotate Z π/2, position (0.75,0.35,0.25). Add.
Flag maybe small triangle at mast top. optional.
Need cast shadows traverse:
```
boat.traverse(obj => { if ((obj as THREE.Mesh).isMesh) { obj.castShadow=true; obj.receiveShadow=true; }});
```
Need boat group y. `boat.position.y = heightAt(...) + 0.32`.
Need boat pitch/roll. Use heading. But if group has sail etc. Fine.
Need boat drift. `const boatDrift = ...` Use oceanTime. Ensure within 25. x=12+sin*0.7, z=14+cos*0.5. Distance max ~19.6. Good.
Heading maybe `0.55 + Math.sin(oceanTime*0.05)*0.12`. But boat local +Z; at heading 0.55 forward (0.52,0.85) toward +x,+z (toward camera) maybe. Could orient across. Fine.
Sample front/back distance 1.5, side 0.7. Use heightAt. Set pitch/roll. Need maybe add constant offset 0.32. 
```
const fx=Math.sin(heading), fz=Math.cos(heading);
const rx=Math.cos(heading), rz=-Math.sin(heading);
const hF=heightAt(x+fx*1.5,z+fz*1.5,t);
...
const pitch = -Math.atan2(hF-hB,3.0);
const roll = Math.atan2(hR-hL,1.4);
boat.rotation.set(pitch, heading, roll, 'YXZ'); // Euler.set signature x,y,z,order
```
But `boat.rotation.set(pitch, heading, roll, 'YXZ')` sets order. Good.
Need maybe clamp pitch/roll to avoid crazy. `THREE.MathUtils.clamp`.
Need boat y follows water at center plus offset. Good.

Ocean time and boat update order: In animate, dt, oceanTime += dt, ocean uniform. Then update boat, leaves. Render. time() returns oceanTime. Good.
Need first frame ready after render.

Potential issue ocean heightAt at boat and shader match. Shader uses `position.xz` after geometry rotated. PlaneGeometry initially XY, rotateX(-π/2): original y becomes z? Let's verify. PlaneGeometry vertices (x,y,0). RotateX(-90): y' = y cos - z sin = 0? For point (x,y,0): y' = y*0 - 0*(-1)=0; z' = y*sin(-90)+0 = -y. So position.xz = (x, -y). Fine. The plane covers x,z. Height function uses x,z. Good. Mesh at origin. vWorldPos = position + y. Fine.
Need geometry segments 256. Plane size 600. At 256 segments, 2.34 units. Good.
Need maybe use `geometry.rotateX(-Math.PI/2);` before shader. Good.

Ocean shader normal: Since plane normal initially +Y after rotate? We compute. vNormal = normalize(vec3(-grad.x, 1.0, -grad.y)); world. Good.
Need vWorldPos. In vertex:
```
vec3 displaced = position;
float h = waveHeight(position.xz, uTime);
displaced.y += h;
vec4 world = modelMatrix * vec4(displaced,1.0);
vWorldPos = world.xyz;
vNormal = normalize(mat3(modelMatrix) * vec3(-grad.x,1.0,-grad.y)); // model no rotation
vHeight = h;
gl_Position = projectionMatrix * viewMatrix * world;
```
Could use `modelViewMatrix` but need world. Use `projectionMatrix * viewMatrix * world`. `viewMatrix` built-in. Good.
Need `vCrest` maybe `smoothstep(0.55,0.95,h)`.
Need `vShore`? compute in fragment from vWorldPos.xz length. Fine.
Need wave gradient function generated. Use constants. In GLSL, `normalize(vec2(...))` inside loop? generated constant. Fine.
Need `waveHeight` and `waveGrad` share. Generate strings:
```
const waveHeightGLSL = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  ${WAVES.map(w => `h += ${w.amplitude.toFixed(5)} * sin(dot(vec2(${w.dir[0].toFixed(5)}, ${w.dir[1].toFixed(5)}), p) * ${k.toFixed(6)} + t * ${w.speed.toFixed(5)});`).join('\n')}
  return h;
}
vec2 waveGrad(vec2 p, float t) {
  vec2 g = vec2(0.0);
  ${WAVES.map(w => `g += vec2(...) * ${...} * cos(...);`).join('\n')}
  return g;
}
`;
```
Need dir normalized in JS. Store normalized dir. Then GLSL no normalize. Good. `const dir = new THREE.Vector2(...).normalize()` but type tuple. Use function.
Wave type:
```
interface Wave { dx:number; dz:number; wavelength:number; amplitude:number; speed:number; }
const WAVES: Wave[] = [
 {dx:0.94, dz:0.33,...}
]
```
Normalize manually. Use `const raw = ...; const len=Math.hypot; dx=...`.
Need k = 2π/wavelength.
JS heightAt uses same.
GLSL generation:
```
const waveGLSL = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  ${WAVES.map(w => {
    const k = (Math.PI*2/w.wavelength).toFixed(8);
    return `h += ${w.amplitude.toFixed(6)} * sin(dot(vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)}), p) * ${k} + t * ${w.speed.toFixed(6)});`;
  }).join('\n  ')}
  return h;
}
vec2 waveGrad(vec2 p, float t) {
  vec2 g = vec2(0.0);
  ${WAVES.map(w => {
    const k = ...
    return `g += vec2(${w.dx...}, ${w.dz...}) * ${(w.amplitude*k).toFixed(8)} * cos(dot(...) * ${k} + t * ${w.speed...});`;
  }).join('\n  ')}
  return g;
}
`;
```
Need GLSL float literals with decimal. toFixed gives. Good.
Potential issue template literal inside shader string with `${}` okay.

Ocean fragment shader:
```
uniform vec3 uDeepColor; ...
uniform float uTime;
uniform vec3 uBoatPos;
varying...
float hash21(vec2 p){...}
float noise...
void main() {
 vec3 n = normalize(vNormal);
 vec3 viewDir = normalize(cameraPosition - vWorldPos);
 float fresnel = 0.02 + 0.98 * pow(1.0 - max(dot(n, viewDir),0.0), 5.0);
 vec3 refl = reflect(-viewDir, n);
 float skyMix = smoothstep(-0.08, 0.65, refl.y);
 vec3 skyCol = mix(uHorizonColor, uZenithColor, skyMix);
 // sun reflection
 float sunSpec = pow(max(dot(n, normalize(uSunDir + viewDir)),0.0), 350.0);
 float sunBroad = pow(max(dot(n, normalize(uSunDir + viewDir)),0.0), 30.0);
 float heightMix = smoothstep(-0.6,0.8,vHeight);
 vec3 waterCol = mix(uDeepColor, uShallowColor, heightMix*0.55);
 // add subsurface? 
 float diff = max(dot(n,uSunDir),0.0);
 waterCol += uSunColor * diff * 0.04;
 vec3 col = mix(waterCol, skyCol, fresnel);
 col += uSunColor * (sunSpec*2.5 + sunBroad*0.12);
 // foam
 float crestFoam = smoothstep(0.55,0.92,vHeight) * 0.55;
 float shore = smoothstep(19.0,15.5,length(vWorldPos.xz)); // careful smoothstep edge0>edge1 undefined? GLSL smoothstep requires edge0<edge1? Results undefined if edge0>=edge1. Use 1.0 - smoothstep(15.5,19.0,r)
 float shoreFoam = (1.0 - smoothstep(15.0,18.5,length(vWorldPos.xz))) * 0.35;
 // boat wake
 float bd = distance(vWorldPos.xz, uBoatPos.xz);
 float wake = (1.0 - smoothstep(0.8,3.2,bd)) * 0.25;
 float foamPattern = 0.55 + 0.45 * noise(vWorldPos.xz*1.7 + uTime*0.2);
 float foam = clamp((crestFoam + shoreFoam + wake) * foamPattern,0.0,0.8);
 col = mix(col, vec3(0.9,0.95,0.95), foam);
 // fog
 float fogFactor = smoothstep(uFogNear,uFogFar,distance(cameraPosition,vWorldPos));
 col = mix(col,uFogColor,fogFactor);
 gl_FragColor=vec4(col,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Need `uBoatPos` update each frame to boat position. But boat y? use xz. Good. Add uniform.
Need shore foam near island radius ~15-18.5. Boat at 18.4 may have shore foam, okay.
Need `noise` function. Use hash:
```
float hash21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f); float a=hash21(i); ...}
```
Need no conflict with built-in noise? `noise` maybe reserved? GLSL has noise functions? `noise` not reserved? Could name `vnoise`.
Need `uFogNear`, `uFogFar`, `uFogColor`. Use scene.fog values. Set uniforms.
Need maybe fog on sky? no.
Need ocean material `side: THREE.DoubleSide`? Plane viewed from above, FrontSide after rotate? PlaneGeometry normal +Z, rotateX(-90) normal +Y? Original normal (0,0,1) -> (0,1,0)? RotateX(-90): y' = -z sin? For normal (0,0,1): y' = 0*cos -1*sin(-90)=1; z'=0. So +Y. Front side visible from above. Good. Use FrontSide. If camera below? no.
Need ocean `frustumCulled` maybe true. Fine.

Sky shader with sun. Need `uSunDir` same normalized. Sky sphere radius 900, camera far 2000. `depthTest:false` and renderOrder -1000. But if depthTest false, it draws regardless; render first. Good. Need `side: THREE.BackSide`. Vertex `vDir = normalize(position);` but sphere geometry positions radius 900. Good. Fragment uses vDir. Since sphere centered at origin, camera not exactly center but okay. Could update sky.position.copy(camera.position) each frame? If sky follows camera, vDir from object position still direction from sphere center (camera), good. But sun direction world. If sky position camera, vertex vDir local = direction from camera. Great. Do `sky.position.copy(camera.position);` each frame? Then sphere always centered camera. But camera moves? fixed. Fine. If sky follows, world sun direction same. Use local position normalized. Good. Need sky not affected by fog. Set `fog:false`.
Sky shader colors. Need maybe `gl_FragColor` and includes. For ShaderMaterial, `#include <tonemapping_fragment>` uses `gl_FragColor`. Good.
Potential issue `#include <colorspace_fragment>` in ShaderMaterial with WebGL2? It uses `linearToOutputTexel(gl_FragColor)`. Fine.
Need maybe set `material.toneMapped = true` default. Good.

Lighting:
```
const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x4a3a22, 0.9);
scene.add(hemi);
const ambient = new THREE.AmbientLight(0xffffff,0.15); // maybe not needed
const fill = new THREE.DirectionalLight(0x9fc4ff,0.7); fill.position.set(30,20,30); scene.add(fill);
```
But fill no shadows. Good. Sun intensity 3.2. With ACES exposure 1.0. Need not overexpose. Hemisphere 0.8. Fill 0.5.
Sun color 0xffd9a0. Sky sun color maybe 0xffd08a.
Need sun visible in sky. Use sunDir normalized. Light position = sunDir*100. Shadow camera. Good.

Island material maybe MeshStandardMaterial vertexColors, roughness 0.95, metalness 0.0. Could add `flatShading:false`. Vertex colors. Need maybe normal map no. To improve, add `onBeforeCompile` for triplanar? no.

Need maybe add shoreline wet sand dark. Vertex colors. Good.

Need add some rocks? Could add 4 dodecahedron meshes on island, gray, cast/receive. Nice. But not required. Could add to islandMesh. Use `DodecahedronGeometry(0.8,0)` scaled. Place at shore. But might clutter. Add 3 boulders. Need no external. Fine. But time.

Need add a few clouds? sky shader. Good.

Need ensure boat visible and not hidden by island. Boat at (12,14), camera at (35,35), island center. Boat between. Good. Boat may be in front of island. Nice.

Need maybe water surface at y=0, island shore. Boat at 18.4 from origin, island radius ~15.5, clear. Camera sees boat and island. Good.

Need camera lookAt (0,2,0) exact. FOV 55. Position exact. No controls.

Need renderer size. Use window inner. Resize. Pixel ratio cap 2 maybe mid-range. Could cap 1.75 for performance. Requirement smooth. Use `Math.min(devicePixelRatio, 1.75)`. Shadow 2048. Ocean 256. Good.

Need maybe use `renderer.info` no.

Need compile strict. Let's write code carefully.

Potential issue `THREE.CapsuleGeometry` exists in three. Yes.
Potential issue `THREE.SRGBColorSpace` exists. yes.
Potential issue `renderer.outputColorSpace` property. yes.
Potential issue `THREE.PCFSoftShadowMap`. yes.
Potential issue `THREE.DynamicDrawUsage`. yes.
Potential issue `InstancedMesh.instanceMatrix.setUsage`. yes.
Potential issue `MeshStandardMaterial` `vertexColors` boolean. yes.
Potential issue `BufferGeometry` index type. Use `geometry.setIndex(indices);` number[] accepted.
Potential issue `Float32BufferAttribute` constructor. yes.
Potential issue `CatmullRomCurve3` points. yes.
Potential issue `TubeGeometry` args. yes.
Potential issue `Euler.set` order param type `EulerOrder`. String literal accepted. yes.
Potential issue `Object3D.rotation.order` type. yes.
Potential issue `MathUtils.clamp`. yes.

Need maybe use `THREE.MathUtils.damp`? no.

Let's plan code structure:

```
import * as THREE from 'three';

// ---------- helpers ----------
const TAU = Math.PI*2;
function smoothstep(edge0, edge1, x) { ... }
function hash2...
function valueNoise...
function fbm...
let seed=...; function rand...
function normalize2...
interface Wave...
const WAVES...
const waveGLSL = ...
function heightAt...
function islandRadius...
function islandHeight...
function createLeafGeometry...
function createSky...
...
// renderer/scene/camera
...
// sky
...
// ocean
...
// island
...
// palms/leaves
...
// boat
...
// lights
...
// animate
...
```

Need order: renderer/scene/camera before sky. Sun before sky? Sky uses sunDir. Define sunDir early. Lights after island? doesn't matter. Need sun for shadow. Expose.

Let's define constants:
```
const SUN_DIR = new THREE.Vector3(-0.78,0.21,-0.42).normalize();
const SUN_COLOR = new THREE.Color(0xffd2a1);
const FOG_COLOR = new THREE.Color(0xa9c0cf);
const FOG_NEAR=70, FOG_FAR=330;
```
But sky horizon maybe warm. Fog color maybe 0xb7c8d2. Ocean horizon. Use `new THREE.Color(0x9fb7c8)`. Sky horizon `0xf2c08a`? If fog color blue, horizon mismatch. Could set fog color to warm haze `0xc8c2b2`. Ocean far blends to warm. Sky horizon warm. Use `FOG_COLOR = new THREE.Color(0xc9c3b4)`. But scene fog color in linear. Good. Ocean deep blue. Sky horizon `0xf4c99a`, zenith `0x2f6fa8`. Fog `0xc9c3b4`. Sun `0xffd39a`.
Need maybe tone mapping exposure 1.0.

Sky shader:
```
const skyMat = new THREE.ShaderMaterial({
 uniforms: {
  uSunDir:{value:SUN_DIR},
  uZenith:{value:new THREE.Color(0x2a5f9e)},
  uHorizon:{value:new THREE.Color(0xf6c78f)},
  uSunColor:{value:new THREE.Color(0xffd39a)},
 },
 vertexShader: `varying vec3 vDir; void main(){ vDir=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
 fragmentShader: `...`,
 side: THREE.BackSide,
 depthWrite:false,
 depthTest:false,
 fog:false
});
```
Need `fog` property in ShaderMaterial parameters? yes `fog?: boolean`. Good.
Fragment fbm:
```
float hash21(vec2 p){...}
float vnoise(vec2 p){...}
float fbm(vec2 p){ float v=0.0; float a=0.5; for(int i=0;i<4;i++){ v+=a*vnoise(p); p*=2.03; a*=0.5;} return v; }
void main(){
 vec3 dir=normalize(vDir);
 float h=clamp(dir.y,0.0,1.0);
 vec3 col=mix(uHorizon,uZenith,pow(h,0.55));
 float sunDot=max(dot(dir,uSunDir),0.0);
 col += uSunColor * pow(sunDot, 1800.0) * 6.0;
 col += uSunColor * pow(sunDot, 90.0) * 0.45;
 col += uSunColor * pow(sunDot, 8.0) * 0.10;
 // clouds
 vec2 cuv = dir.xz / max(dir.y + 0.18, 0.08);
 float cloud = fbm(cuv*1.6 + vec2(3.1,1.7));
 cloud = smoothstep(0.52,0.78,cloud) * smoothstep(0.0,0.12,dir.y) * (1.0-smoothstep(0.45,0.8,dir.y));
 col = mix(col, vec3(1.0,0.86,0.72), cloud*0.35);
 // horizon haze
 col = mix(col, uHorizon, smoothstep(0.08,-0.05,dir.y)); // smoothstep edge0>edge1 invalid. Use 1.0-smoothstep(-0.05,0.08,dir.y)
 gl_FragColor=vec4(col,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Need avoid smoothstep reversed. Use `1.0 - smoothstep(-0.05,0.08,dir.y)`.
Sun disc pow 1800 maybe too small but visible. With tone mapping. Good.
Need sky sphere geometry `new THREE.SphereGeometry(900, 32, 16)`. 32x16 enough. `sky.frustumCulled=false`. Add scene. `sky.renderOrder=-1000`.
Need maybe sky follows camera in animate: `sky.position.copy(camera.position);` But if sky is centered camera, vertex vDir local. Good. However shadow? no.
Need camera far 2000, sphere radius 900. Good.

Ocean:
```
const oceanGeo = new THREE.PlaneGeometry(600,600,256,256);
oceanGeo.rotateX(-Math.PI/2);
const oceanMat = new THREE.ShaderMaterial({...});
const ocean = new THREE.Mesh(oceanGeo,oceanMat);
ocean.frustumCulled=false? maybe false because large. scene.add(ocean);
```
Need `uBoatPos` uniform initial (12,0,14). `uTime`.
Vertex shader string with waveGLSL. Need include `uniform float uTime; varying...`.
Fragment. Need `uniform vec3 uBoatPos;` etc.
Need `uSunDir` uniform value SUN_DIR. `uSunColor`. `uDeepColor`, `uShallowColor`, `uZenithColor`, `uHorizonColor`, `uFogColor`, `uFogNear`, `uFogFar`.
Need `uTime` in fragment for foam pattern. yes.
Need `cameraPosition` built-in. In ShaderMaterial, `cameraPosition` is automatically declared? Three injects `uniform vec3 cameraPosition;` in vertex? Actually WebGLProgram prefix includes `uniform vec3 cameraPosition;` for all? I think yes in vertex and fragment? It includes `uniform vec3 cameraPosition;` in fragment? Let's recall three.js WebGLProgram prefixFragment includes `uniform vec3 cameraPosition;`? It includes `uniform mat4 viewMatrix; uniform vec3 cameraPosition; uniform bool isOrthographic;` yes. So can use. Good.
Need `#include <tonemapping_fragment>` and colorspace. Good.

Potential issue `vNormal` name conflicts? no.
Need `vHeight` varying. Good.
Need `vWorldPos`.
Need `vCrest` maybe not.

Ocean fragment foam shore uses length(vWorldPos.xz). Island radius irregular; okay.
Need boat wake uniform update. `uBoatPos.value.set(boat.position.x, 0, boat.position.z)` each frame. But boat declared later. In animate after boat. Fine.

Island:
```
function islandRadius(theta:number){...}
function islandHeight(x,z){...}
```
Need noise functions deterministic. Use valueNoise:
```
function hash2(x:number,y:number){ const s=Math.sin(x*127.1+y*311.7)*43758.5453; return s-Math.floor(s); }
function vnoise(x,y){ const xi=Math.floor(x), yi=Math.floor(y); const xf=x-xi, yf=y-yi; const u=xf*xf*(3-2*xf); ...; return lerp...}
function fbm(x,y){ let v=0,a=0.5; for i<4 ...}
```
Need islandHeight use fbm. At center maybe. `const n = fbm(x*0.16+11.3, z*0.16-7.1);` returns 0..1. `hills=(n-0.5)*2.2`. Multiply by `smoothstep(0.1,0.65,rn)`? At center maybe hills zero? Could add. Let's design:
```
function islandHeight(x,z){
 const r=Math.hypot(x,z);
 const theta=Math.atan2(z,x);
 const R=islandRadius(theta);
 const rn=r/R;
 let h;
 if (rn < 1.0) {
   const base = 9.2 * Math.pow(1.0-rn, 1.55);
   const detail = (fbm(x*0.22+5.2,z*0.22-2.7)-0.5)*1.8;
   const detailMask = smoothstep(0.05,0.55,rn) * (1.0-smoothstep(0.85,1.0,rn));
   h = base + detail*detailMask;
   // flatten beach near edge
   h *= smoothstep(0.0,0.12,1.0-rn)? no.
 } else {
   h = -Math.pow(rn-1.0,1.2)*5.5 - 0.15;
 }
 return h;
}
```
At rn=0.9 base=9.2*0.1^1.55=9.2*0.028=0.26; detail mask maybe 0.5? Could make negative/positive. Beach. At rn=1 h=0. Outside negative. Good. Peak ~9.2 + detail at center? detailMask at rn0 =0, so 9.2. Good. At rn0.5 base=9.2*0.5^1.55=9.2*0.342=3.15, detail ±0.9. Good. Island 31 across. Peak 9.2. Good.
Need island geometry max radius maybe 24. `const MAX_R=24; rings=72; segments=160;` vertices ~11753. Good.
Build:
```
const positions:number[]=[]; const colors:number[]=[]; const indices:number[]=[];
for (let j=0;j<=rings;j++){
 const rn = j/rings; // 0..1 of max radius? Better radial distance = rn*MAX_R
 const r = rn*MAX_R;
 for (let i=0;i<=segments;i++){
   const theta = i/segments*TAU;
   const x=Math.cos(theta)*r; const z=Math.sin(theta)*r;
   const y=islandHeight(x,z);
   positions.push(x,y,z);
   const col=islandColor(x,z,y);
   colors.push(col.r,col.g,col.b);
 }
}
for j<rings, i<segments:
 a=j*(segments+1)+i; b=a+1; c=a+segments+1; d=c+1;
 indices.push(a,c,b, b,c,d); // orientation? Need normals up. Let's check. For polar grid, angle increasing CCW, r increasing outward. At top view, vertices a (r,θ), b(r,θ+dθ), c(r+dr,θ), d. Triangle a,c,b: vectors c-a outward, b-a tangential. Cross (c-a)x(b-a) maybe? At θ=0, a=(r,0), c=(r+dr,0), b=(r cos dθ, r sin dθ). c-a=(dr,0), b-a≈(0,r dθ). Cross in xz plane: (dr,0,0)x(0,0,r dθ) = (0, -dr*r dθ,0) negative y. So a,c,b normal down. Need a,b,c? a,b,c: (b-a)x(c-a) = (0,0,rdθ)x(dr,0,0) = (0, rdθ*dr,0) positive. So indices a,b,c and b,d,c. Use `indices.push(a,b,c, b,d,c)`. Need check. At θ=0, a=(r,0,0), b=(r cos,0,r sin), c=(r+dr,0,0). b-a=(~0,0,+), c-a=(+,0,0). cross = (0, +,0). Good. So a,b,c. Second b,d,c: d=(r+dr cos,0,(r+dr)sin). b->d outward, c? likely. Use.
```
Need geometry compute normals. Good.
Color function:
```
const sand = new THREE.Color(0xd9c08a); etc. But creating Color per vertex expensive but okay 12k. Better predefine colors and use lerp. 
function islandColor(x,z,y): THREE.Color {
 const slope = ...
 let c: THREE.Color;
 if (y < 0.15) c = wetSand.clone().lerp(sand, smoothstep(-0.2,0.4,y));
 else if (y < 1.3) c = sand.clone().lerp(grass, smoothstep(0.8,1.6,y));
 else if (y < 5.8) c = grass.clone().lerp(darkGrass, ...);
 else c = rock...
 // slope rock
 if (slope>1.1 && y>1.0) c.lerp(rock, clamp((slope-1.1)*0.8,0,0.8));
 // noise variation
 const n = fbm(x*0.5+..., z*0.5...);
 c.offsetHSL(0, 0, (n-0.5)*0.08);
 return c;
}
```
Need avoid allocations? 12k okay. But `offsetHSL` modifies. Use temp colors? Simpler allocate. Fine.
Need `slope` compute islandHeight finite diff. That calls fbm many times, 12k*4 maybe okay. Could approximate slope from geometry normals after compute? But color before. 12k*4* fbm 4 octaves ~200k noise, fine.
Need colors in linear? `new THREE.Color(hex)` converts to linear. Vertex colors attribute values are linear? Three vertex colors are assumed linear? I think yes. Good.
Need material `vertexColors:true`.
Need terrain receiveShadow true, castShadow true. Add to scene. `__island=islandMesh`.
Need add trunks/leaves as children of islandMesh. But if islandMesh castShadow true and has children, okay.
Need maybe add rocks as children.

Palm creation:
```
const palmDefs = [
 {x:-7.2,z:3.4, leanX:0.9, leanZ:0.2, h:3.4},
 ...
];
```
Need ensure positions on island. Use islandHeight. For each:
```
const baseY = islandHeight(x,z);
const top = new THREE.Vector3(x+leanX, baseY+height, z+leanZ);
const mid1 = ...
const curve = new THREE.CatmullRomCurve3([
 new THREE.Vector3(x,baseY-0.1,z),
 new THREE.Vector3(x+leanX*0.25, baseY+height*0.35, z+leanZ*0.25),
 new THREE.Vector3(x+leanX*0.65, baseY+height*0.72, z+leanZ*0.65),
 top
]);
const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.11, 6, false);
const trunk = new THREE.Mesh(trunkGeo, trunkMat);
trunk.castShadow=true; trunk.receiveShadow=true;
islandMesh.add(trunk);
```
Need trunk radius maybe 0.12. At base, could add a wider base cylinder? not necessary.
Crown leaves:
```
for (let j=0;j<8;j++){
 const yaw = (j/8)*TAU + rand()*0.4;
 const droop = 0.18 + rand()*0.45;
 const scale = 0.8+rand()*0.35;
 leafInstances.push({position: top.clone().add(new THREE.Vector3(0,0.05,0)), yaw, droop, scale, phase: rand()*TAU});
}
```
Need maybe leaves at top. Good.
Need create leaves InstancedMesh after all. `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafInstances.length);` Add to islandMesh. `leaves.castShadow=true; leaves.receiveShadow=true; leaves.instanceMatrix.setUsage(DynamicDrawUsage);` Need `leaves.frustumCulled=false`? InstancedMesh bounding sphere maybe computed from geometry not instances? It may cull incorrectly. Set `frustumCulled=false` to be safe. Good.
Need initial update function. Define `updateLeaves(time)` after leaves. Use temp objects. It needs leafInstances. Good.
Need expose leaves. Good.

Potential issue adding leaves as child of islandMesh with islandMesh geometry and material; child matrices. Fine.

Boat creation:
Need maybe use `MeshStandardMaterial` with `flatShading`? no.
Hull capsule: `new THREE.CapsuleGeometry(0.55, 2.2, 8, 16)` parameters radius, length, capSegments, radialSegments. After rotateX, length along Z. Scale y 0.7. But mesh scale y also scales position? position unaffected. Good.
Maybe hull material with `color:0x4a2a18, roughness:0.5`. Add a thin waterline stripe? Could add a torus? no.
Deck: BoxGeometry(1.05,0.12,2.7), position y=0.34. It may float above hull. Good.
Cabin: BoxGeometry(0.75,0.5,0.95), position (0,0.65,-0.35). Add roof box. Windows? Could add small dark boxes on cabin sides? Nice. Add two window meshes? At least 3 meshes already. Could add. But each mesh cast shadows. Fine.
Mast: CylinderGeometry(0.045,0.06,2.8,8) position (0,1.65,0.25). Sail triangle. Add boom.
Maybe add a small flag at mast top: triangle geometry red. Optional.
Need boat scale? Hull length capsule total length = 2.2+2*0.55=3.3, plus deck 2.7. About 4 units? Capsule length 3.3, with bow/stern maybe 3.3. Requirement about 4 units long. Increase capsule length 2.6 => total 3.7. Deck 3.1. Good. Use CapsuleGeometry(0.58,2.6,8,16) total 3.76. Boat length ~3.8. Good.
Boat group at y offset. Hull center at y=0.0. Deck y=0.36. Cabin. Mast. Sail. Good.
Need maybe scale whole boat 1.0. Fine.
Need sail triangle points: (0.02,0.15,0), (0.02,2.45,0), (1.55,0.35,0). Position z=0.25. But sail plane at z=0.25, mast at z=0.25. Good. It extends +X (starboard). Camera from +x,+z sees. DoubleSide.
Need maybe rotate sail y -0.2 to show. Fine.
Need cast shadows traverse. Good.

Boat update:
Need `boatBase` maybe. Use oceanTime. `const bx = 12 + Math.sin(oceanTime*0.045)*0.8; const bz=14 + Math.cos(oceanTime*0.037)*0.6;` At t=0, x=12, z=14.6 not exactly 14. Requirement floating at about (12,0,14). Start should be (12,0,14) maybe. Use cos with phase? `bz=14 + Math.sin(oceanTime*0.037)*0.6` starts 14. x=12+sin*0.8 starts 12. Good. Drift. Use `boat.position.x = 12 + Math.sin(oceanTime*0.05)*0.7; boat.position.z = 14 + Math.sin(oceanTime*0.037+0.4)*0.5 - Math.sin(0.4)*0.5` to start 14? Simpler `14 + Math.sin(oceanTime*0.04)*0.6` starts 14. Good. Distance within 25.
Heading `0.45 + Math.sin(oceanTime*0.03)*0.12`. At t0 0.45. Fine.
Height offset 0.32. `boat.position.y = heightAt(bx,bz,t)+0.32`.
Sample front/back with heading. Need boat local forward +Z. Good.
Pitch/roll. Use `boat.rotation.set(pitch, heading, roll, 'YXZ');` But setting rotation.order via set with order. Good.
Need update uBoatPos after boat. `oceanMat.uniforms.uBoatPos.value.set(bx,0,bz);`
Need update leaves after time. Good.

Potential issue `boat.position.y` plus group rotation around origin at waterline. Hull center at y0, deck etc. Good.

Need maybe boat's sail casts shadow. yes.

Need renderer animation loop:
```
const clock = new THREE.Clock();
let firstFrame = true;
renderer.setAnimationLoop(() => {
 const dt = Math.min(clock.getDelta(), 0.05);
 oceanTime += dt;
 oceanMat.uniforms.uTime.value = oceanTime;
 updateBoat(oceanTime);
 updateLeaves(oceanTime);
 sky.position.copy(camera.position);
 renderer.render(scene,camera);
 if (firstFrame) { firstFrame=false; (window as any).__ready=true; }
});
```
Need `clock.getDelta()` first call maybe large? Clock starts on first getDelta? It returns 0 first? Fine. Could use `const dt = Math.min(clock.getDelta(), 0.05);`.
Need time() returns oceanTime. Good.
Need resize:
```
window.addEventListener('resize', () => {
 camera.aspect = window.innerWidth/window.innerHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(window.innerWidth, window.innerHeight);
 renderer.setPixelRatio(Math.min(window.devicePixelRatio,1.75));
});
```
Set pixel ratio on resize too. Good.
Need initial renderer size. Good.

Need maybe set `renderer.domElement.style.display='block';` body margin. Fine.

Need maybe set `scene.background = null` because sky. Good.

Potential strict issue with `window as any` okay.
Potential issue `THREE.Color` `offsetHSL` exists. yes.
Potential issue `Color.lerp` mutates. yes.
Potential issue `smoothstep` custom name conflicts with GLSL? JS only. Fine.
Potential issue `hash2` etc. no.

Let's write code in detail. Need ensure no syntax errors.

Let's draft.

```
import * as THREE from 'three';

const TAU = Math.PI * 2;
const clamp01 = (v:number)=>Math.min(1,Math.max(0,v));
function smoothstep(edge0:number, edge1:number, x:number): number {
 const t = clamp01((x-edge0)/(edge1-edge0));
 return t*t*(3-2*t);
}
function hash2(x:number,y:number): number {
 const s = Math.sin(x*127.1 + y*311.7) * 43758.5453123;
 return s - Math.floor(s);
}
function vnoise(x:number,y:number): number {
 const xi=Math.floor(x), yi=Math.floor(y);
 const xf=x-xi, yf=y-yi;
 const u=xf*xf*(3-2*xf), v=yf*yf*(3-2*yf);
 const a=hash2(xi,yi), b=hash2(xi+1,yi), c=hash2(xi,yi+1), d=hash2(xi+1,yi+1);
 return (a*(1-u)+b*u)*(1-v) + (c*(1-u)+d*u)*v;
}
function fbm(x:number,y:number): number {
 let value=0, amp=0.5;
 for(let i=0;i<4;i++){ value += amp*vnoise(x,y); x = x*2.03 + 17.1; y = y*2.01 - 9.2; amp*=0.5; }
 return value;
}
let seed=1234567;
function rand(): number { seed = (seed*1664525 + 1013904223) >>> 0; return seed / 4294967296; }
```
Need `seed` maybe number. Good.

Waves:
```
interface Wave { dx:number; dz:number; wavelength:number; amplitude:number; speed:number; }
function makeWave(dx:number,dz:number,wavelength:number,amplitude:number,speed:number): Wave {
 const l=Math.hypot(dx,dz); return {dx:dx/l,dz:dz/l,wavelength,amplitude,speed};
}
const WAVES: Wave[] = [
 makeWave(1.0,0.35,34,0.46,1.05),
 makeWave(-0.55,1.0,19,0.29,1.35),
 makeWave(0.8,-0.7,11,0.15,1.75),
 makeWave(-0.2,-1.0,6.5,0.07,2.2),
];
```
Total amplitude 0.97 crest-to-trough 1.94. Good.
`const WAVE_K = WAVES.map(w=>TAU/w.wavelength);` maybe.
`function heightAt(x,z,t){ let h=0; for i... h += w.amplitude*Math.sin((w.dx*x+w.dz*z)*k + t*w.speed); return h; }`
Need use `WAVE_K[i]`.
GLSL:
```
const waveGLSL = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  ${WAVES.map((w,i)=>`h += ${w.amplitude.toFixed(6)} * sin(dot(vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)}), p) * ${WAVE_K[i].toFixed(8)} + t * ${w.speed.toFixed(6)});`).join('\n  ')}
  return h;
}
vec2 waveGrad(vec2 p, float t) {
  vec2 g = vec2(0.0);
  ${WAVES.map((w,i)=>`g += vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)}) * ${(w.amplitude*WAVE_K[i]).toFixed(8)} * cos(dot(vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)}), p) * ${WAVE_K[i].toFixed(8)} + t * ${w.speed.toFixed(6)});`).join('\n  ')}
  return g;
}
`;
```
Need GLSL `vec2` constructor with two floats. Good.
Potential issue template literal inside template literal? It's a normal template string with `${}`. Fine.

Island radius/height:
```
function islandRadius(theta:number): number {
 return 15.4 + 1.5*Math.sin(theta*3.0+0.7) + 0.9*Math.sin(theta*5.0-1.1) + 0.45*Math.sin(theta*8.0+2.3);
}
function islandHeight(x:number,z:number): number {
 const r=Math.hypot(x,z);
 const theta=Math.atan2(z,x);
 const R=islandRadius(theta);
 const rn=r/R;
 if (rn < 1.0) {
   const base = 9.2 * Math.pow(1.0-rn, 1.55);
   const detail = (fbm(x*0.22+5.2, z*0.22-2.7)-0.5)*1.9;
   const mask = smoothstep(0.04,0.55,rn) * (1.0-smoothstep(0.82,1.0,rn));
   return base + detail*mask;
 }
 return -Math.pow(rn-1.0,1.25)*5.8 - 0.18;
}
```
At rn just >1, negative. Good.
Need maybe beach at y around 0.2. Good.

Island colors:
Predefine:
```
const SAND = new THREE.Color(0xd8bd83);
const WET_SAND = new THREE.Color(0x9b7d50);
const GRASS = new THREE.Color(0x3f7a2e);
const DARK_GRASS = new THREE.Color(0x24501f);
const ROCK = new THREE.Color(0x6b665c);
const ROCK_DARK = new THREE.Color(0x4a4741);
```
Function:
```
function islandColor(x,z,y): THREE.Color {
 const eps=0.25;
 const hx=(islandHeight(x+eps,z)-islandHeight(x-eps,z))/(2*eps);
 const hz=(islandHeight(x,z+eps)-islandHeight(x,z-eps))/(2*eps);
 const slope=Math.hypot(hx,hz);
 let c: THREE.Color;
 if (y < 0.25) {
   c = WET_SAND.clone().lerp(SAND, smoothstep(-0.2,0.5,y));
 } else if (y < 1.5) {
   c = SAND.clone().lerp(GRASS, smoothstep(0.9,1.8,y));
 } else if (y < 5.6) {
   const t = smoothstep(1.5,5.6,y);
   c = GRASS.clone().lerp(DARK_GRASS, t*0.65);
 } else {
   const t = smoothstep(5.6,8.8,y);
   c = DARK_GRASS.clone().lerp(ROCK, t);
 }
 if (slope > 1.0 && y > 0.8) {
   const rockMix = clamp01((slope-1.0)*0.9) * 0.85;
   c.lerp(ROCK_DARK, rockMix);
 }
 const n = fbm(x*0.7+13.1, z*0.7-4.4);
 c.offsetHSL(0.0, 0.0, (n-0.5)*0.07);
 return c;
}
```
Need `offsetHSL` with lightness maybe. Good.
Potential issue `Color.lerp` mutates and returns. Good.
Need `smoothstep` with edge0<edge1. All good.

Create island geometry:
```
function createIsland(): THREE.Mesh {
 const rings=72, segments=160, maxR=24;
 const positions:number[]=[]; ...
 for (let j=0;j<=rings;j++){
  const r = (j/rings)*maxR;
  for (let i=0;i<=segments;i++){
   const theta = (i/segments)*TAU;
   const x=Math.cos(theta)*r;
   const z=Math.sin(theta)*r;
   const y=islandHeight(x,z);
   positions.push(x,y,z);
   const c=islandColor(x,z,y);
   colors.push(c.r,c.g,c.b);
  }
 }
 for (let j=0;j<rings;j++){
  for (let i=0;i<segments;i++){
   const a=j*(segments+1)+i;
   const b=a+1;
   const c=a+(segments+1);
   const d=c+1;
   indices.push(a,b,c, b,d,c);
  }
 }
 const geo=new THREE.BufferGeometry();
 geo.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));
 geo.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));
 geo.setIndex(indices);
 geo.computeVertexNormals();
 const mat=new THREE.MeshStandardMaterial({vertexColors:true, roughness:0.93, metalness:0.0});
 const mesh=new THREE.Mesh(geo,mat);
 mesh.receiveShadow=true; mesh.castShadow=true;
 return mesh;
}
```
Need center duplicate vertices with different colors? At r=0 all same x,z but y same, colors same. Fine. Normals at center may be weird but okay.
Need maybe geometry bounding sphere. computeVertexNormals doesn't compute bounding sphere; renderer computes. Fine.

Leaf geometry:
```
function createLeafGeometry(): THREE.BufferGeometry {
 const segs=8;
 const positions:number[]=[]; const colors:number[]=[]; const indices:number[]=[];
 const baseCol=new THREE.Color(0x1f4f1c);
 const tipCol=new THREE.Color(0x6fae3f);
 for (let i=0;i<=segs;i++){
  const t=i/segs;
  const x=t*2.25;
  const y=-0.38*t*t + 0.10*Math.sin(t*Math.PI);
  const width=0.46*Math.sin(Math.PI*Math.pow(t,0.72))*(1.0-0.18*t)+0.015;
  positions.push(x,y,-width*0.5, x,y,width*0.5);
  const c=baseCol.clone().lerp(tipCol, t);
  colors.push(c.r,c.g,c.b,c.r,c.g,c.b);
 }
 for (let i=0;i<segs;i++){
  const a=i*2, b=a+1, c=a+2, d=a+3;
  indices.push(a,c,b, b,c,d);
 }
 const geo=new THREE.BufferGeometry();
 geo.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));
 geo.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));
 geo.setIndex(indices);
 geo.computeVertexNormals();
 return geo;
}
```
Need triangle orientation? Leaf plane mostly XZ with y curve. DoubleSide so okay.
Need maybe add central ridge? no.

Sky creation:
```
function createSky(): THREE.Mesh {
 const geo=new THREE.SphereGeometry(900,32,16);
 const mat=new THREE.ShaderMaterial({...});
 const mesh=new THREE.Mesh(geo,mat);
 mesh.frustumCulled=false;
 mesh.renderOrder=-1000;
 return mesh;
}
```
Need `depthTest:false` in material. Good.

Ocean creation:
```
function createOcean(): { mesh: THREE.Mesh; material: THREE.ShaderMaterial } { ... }
```
Could inline. Need uniforms. Use `uBoatPos: { value: new THREE.Vector3(12,0,14) }`.
Need `uFogNear` etc. Use constants. Define `FOG_NEAR=80`, `FOG_FAR=340`. Scene fog same. `FOG_COLOR`.
Need ocean material `side: THREE.FrontSide`.
Need maybe `transparent:false`.
Need `depthWrite:true`.
Need vertex shader string:
```
const vertexShader = `
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
${waveGLSL}
void main() {
  vec3 p = position;
  float h = waveHeight(p.xz, uTime);
  p.y += h;
  vec2 g = waveGrad(p.xz, uTime);
  vec4 world = modelMatrix * vec4(p,1.0);
  vWorldPos = world.xyz;
  vNormal = normalize(mat3(modelMatrix) * vec3(-g.x, 1.0, -g.y));
  vHeight = h;
  gl_Position = projectionMatrix * viewMatrix * world;
}
`;
```
Need `mat3(modelMatrix)` in GLSL ES 1.0? `mat3(mat4)` constructor? In GLSL ES 1.00, mat3(mat4) maybe not allowed? Actually matrix constructors from matrix? GLSL ES 1.0 supports mat3(mat4)? I think yes? To be safe, since modelMatrix identity, use `vNormal = normalize(vec3(-g.x, 1.0, -g.y));`. Ocean mesh no rotation/scale. Good. Use that. If modelMatrix identity. Yes.
Need `viewMatrix` built-in. Good.
Fragment shader:
```
uniform float uTime;
uniform vec3 uDeepColor;
...
varying...
float hash21...
float vnoise...
void main(){
 vec3 n=normalize(vNormal);
 vec3 viewDir=normalize(cameraPosition-vWorldPos);
 float ndv=max(dot(n,viewDir),0.0);
 float fresnel=0.02+0.98*pow(1.0-ndv,5.0);
 vec3 refl=reflect(-viewDir,n);
 float skyMix=smoothstep(-0.08,0.65,refl.y);
 vec3 skyCol=mix(uHorizonColor,uZenithColor,skyMix);
 vec3 halfDir=normalize(uSunDir+viewDir);
 float spec=pow(max(dot(n,halfDir),0.0),420.0);
 float broad=pow(max(dot(n,halfDir),0.0),36.0);
 float heightMix=smoothstep(-0.65,0.85,vHeight);
 vec3 waterCol=mix(uDeepColor,uShallowColor,heightMix*0.55);
 waterCol += uSunColor * max(dot(n,uSunDir),0.0) * 0.035;
 vec3 col=mix(waterCol,skyCol,fresnel);
 col += uSunColor*(spec*2.8 + broad*0.10);
 float r=length(vWorldPos.xz);
 float crestFoam=smoothstep(0.52,0.92,vHeight)*0.55;
 float shoreFoam=(1.0-smoothstep(15.2,18.8,r))*0.32;
 float bd=distance(vWorldPos.xz,uBoatPos.xz);
 float wake=(1.0-smoothstep(0.7,3.0,bd))*0.22;
 float pattern=0.55+0.45*vnoise(vWorldPos.xz*1.8 + vec2(uTime*0.15, -uTime*0.11));
 float foam=clamp((crestFoam+shoreFoam+wake)*pattern,0.0,0.85);
 col=mix(col,vec3(0.86,0.93,0.93),foam);
 float fogFactor=smoothstep(uFogNear,uFogFar,distance(cameraPosition,vWorldPos));
 col=mix(col,uFogColor,fogFactor);
 gl_FragColor=vec4(col,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Need `uSunDir` normalized. Good.
Potential issue `vnoise` name maybe conflicts with built-in? no.
Need `uBoatPos` uniform. Good.
Need `uTime` in fragment. Good.
Need `uFogNear` etc.
Need `uZenithColor` and `uHorizonColor` maybe same as sky. Use colors.
Need maybe `uDeepColor` dark. Good.

Need sky and ocean colors match. Define:
```
const ZENITH_COLOR = new THREE.Color(0x2b5f9e);
const HORIZON_COLOR = new THREE.Color(0xf2c28d);
const SUN_COLOR = new THREE.Color(0xffd09a);
const FOG_COLOR = new THREE.Color(0xc7c1b2);
```
But ocean reflect sky uses horizon/zenith. Good.
Need scene.fog color maybe `FOG_COLOR`. `new THREE.Fog(FOG_COLOR, FOG_NEAR, FOG_FAR);` Fog constructor accepts Color. Good.
Need renderer clear color? sky covers. Set `renderer.setClearColor(0x000000,1)`. Fine.

Need maybe sky sun disc color with tone mapping. Good.

Need create sun:
```
const sun = new THREE.DirectionalLight(0xffd2a1, 3.2);
sun.position.copy(SUN_DIR).multiplyScalar(95);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-34; ...
sun.shadow.camera.near=1; far=220;
sun.shadow.bias=-0.0004;
sun.shadow.normalBias=0.03;
scene.add(sun);
scene.add(sun.target);
```
Need shadow camera covers island and boat. Ortho ±34. Sun at distance 95, target 0. Near 1 far 220. Good.
Need maybe `sun.shadow.camera.updateProjectionMatrix();`.
Need fill:
```
const fill = new THREE.DirectionalLight(0x9fc4ff, 0.55);
fill.position.set(35,25,35);
scene.add(fill);
const hemi = new THREE.HemisphereLight(0xbcd8ff, 0x4b3a22, 0.85);
scene.add(hemi);
```
Maybe ambient 0.1. Good.
Need sun target at origin. Add.

Need create boat before sun? no.

Need update leaves function. Need leafInstances and leaves variables. Could define after creation. In animate call.

Need ensure `__leaves` is InstancedMesh. Good.

Potential issue all leaves one InstancedMesh but leaf geometry has vertex colors. Material `vertexColors:true`. Good.

Need maybe add palm trunk material. `const trunkMat = new THREE.MeshStandardMaterial({color:0x6b4a2a, roughness:0.9});` Add.
Need maybe add coconuts? not required. Could add small spheres at crown? But leaves one instanced. Add 2-3 coconut meshes per palm? Extra meshes. Not necessary.

Need maybe add rocks:
```
const rockMat = new THREE.MeshStandardMaterial({color:0x6a665d, roughness:0.95});
for (const def of [...]) { const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(0.8,0), rockMat); ... islandMesh.add(rock);}
```
Could add. But island mesh children. Fine. Maybe not.

Need boat materials. Use `MeshStandardMaterial`. Add window meshes maybe.
Boat:
```
const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
const hullMat = new THREE.MeshStandardMaterial({color:0x4b2a17, roughness:0.5, metalness:0.05});
const hullGeo = new THREE.CapsuleGeometry(0.58,2.6,8,16);
hullGeo.rotateX(Math.PI/2);
const hull = new THREE.Mesh(hullGeo, hullMat);
hull.scale.set(1.0,0.72,1.0);
hull.position.y=0.02;
boat.add(hull);
...
```
Wait scaling mesh y after geometry rotate: hull vertical radius 0.58*0.72=0.418. Group y offset 0.32 -> bottom -0.098. Good.
Deck box at y=0.33. It may be above hull top 0.418? Deck y 0.33 with thickness 0.1 top 0.38, hull top 0.438. Slight inside. Good. Maybe deck y=0.38. Use 0.36. Cabin y=0.62.
Need deck length 3.0, width 1.0. Hull width 1.16. Good.
Cabin box 0.72,0.48,0.9 at y=0.62 z=-0.35. Roof at y=0.9. Add windows as small boxes on sides? Could add two dark boxes at x ±0.37, y0.68,z-0.35, size 0.02,0.18,0.35. But boxes cast shadows. Fine.
Mast cylinder height 2.7 at y=1.65 z=0.25. Top y=3.0. Sail triangle up to 2.45 relative +0.25 =2.7. Good.
Sail geometry positions:
```
const sailGeo = new THREE.BufferGeometry();
sailGeo.setAttribute('position', new THREE.Float32BufferAttribute([
 0.02,0.18,0,
 0.02,2.45,0,
 1.55,0.38,0
],3));
sailGeo.computeVertexNormals();
const sail = new THREE.Mesh(sailGeo, new THREE.MeshStandardMaterial({color:0xf4ecd8, side:THREE.DoubleSide, roughness:0.85}));
sail.position.set(0.03,0.28,0.25);
sail.rotation.y = -0.18;
boat.add(sail);
```
Need sail cast shadow. Good.
Boom cylinder:
```
const boomGeo = new THREE.CylinderGeometry(0.035,0.035,1.55,6);
boomGeo.rotateZ(Math.PI/2);
const boom = new THREE.Mesh(boomGeo, mastMat);
boom.position.set(0.78,0.55,0.25);
boat.add(boom);
```
Mast material wood. Good.
Flag maybe:
```
const flagGeo = new THREE.BufferGeometry(); positions [0,0,0, 0.45,-0.12,0, 0, -0.24,0]; ...
```
Not necessary.
Need maybe add a small cabin roof. Good.
Traverse cast/receive.
`scene.add(boat);`
Need boat initial position. `boat.position.set(12,0,14);` But update first frame sets y. Good.
Need expose.

Potential issue boat group's children cast shadows; `boat.traverse` includes group. Check `if (obj instanceof THREE.Mesh)`? In TS, `obj instanceof THREE.Mesh` works. Use `(obj as THREE.Mesh).isMesh` maybe. `if ((obj as THREE.Mesh).isMesh) { ... }`. Good.

Need create leaves before boat? no.

Need updateLeaves:
```
const leafMatrix = new THREE.Matrix4();
const leafQuat = new THREE.Quaternion();
const leafEuler = new THREE.Euler(0,0,0,'YXZ');
const leafScale = new THREE.Vector3();
function updateLeaves(t:number){
 for (let i=0;i<leafInstances.length;i++){
  const L=leafInstances[i];
  const sway = Math.sin(t*1.35 + L.phase)*0.075 + Math.sin(t*2.2 + L.phase*1.7)*0.025;
  const yaw = L.yaw + sway*0.7;
  const droop = L.droop + Math.sin(t*1.7 + L.phase*1.3)*0.055 + sway*0.15;
  leafEuler.set(0, yaw, -droop, 'YXZ');
  leafQuat.setFromEuler(leafEuler);
  leafScale.set(L.scale, 1.0, L.scale);
  leafMatrix.compose(L.position, leafQuat, leafScale);
  leaves.setMatrixAt(i, leafMatrix);
 }
 leaves.instanceMatrix.needsUpdate = true;
}
```
Need `L.position` maybe Vector3. Good.
Need maybe leaf position sway? Could add small offset but matrix position fixed. Sway rotation enough. Requirement updating matrices every frame. Good.
Need initial `updateLeaves(0);` after leaves created. But function uses leaves defined. Define after leaves. Good.
Need leaves count. `leafInstances.length` 6*8=48. Good.

Need create palms:
```
const palmDefs = [
 {x:-7.2,z:3.6, lx:0.9, lz:0.2, h:3.2},
 {x:4.8,z:-7.0, lx:-0.7, lz:0.8, h:3.5},
 {x:8.2,z:4.6, lx:0.5, lz:-0.9, h:3.0},
 {x:-2.8,z:-9.2, lx:0.8, lz:0.4, h:3.6},
 {x:10.0,z:-2.4, lx:-0.6, lz:0.5, h:3.1},
 {x:-9.6,z:-2.0, lx:0.7, lz:-0.3, h:3.4},
];
```
Need ensure within island radius. At (-9.6,-2) r=9.8, R maybe 15.5, height maybe 1.5. Good. At (10,-2.4) r=10.3. Good. At (8.2,4.6) r=9.4. Good. At (4.8,-7) r=8.5. Good. At (-7.2,3.6) r=8.0. Good. At (-2.8,-9.2) r=9.6. Good. All on island. Good.
Need baseY = islandHeight. Some may be low. Good.
Need trunk curve. Use `new THREE.CatmullRomCurve3([...])`.
Need trunk top. `const top = new THREE.Vector3(x + lx, baseY + h, z + lz);` But curve points should end at top. Use:
```
const p0 = new THREE.Vector3(x, baseY-0.15, z);
const p1 = new THREE.Vector3(x+lx*0.18, baseY+h*0.32, z+lz*0.18);
const p2 = new THREE.Vector3(x+lx*0.55, baseY+h*0.68, z+lz*0.55);
const p3 = new THREE.Vector3(x+lx, baseY+h, z+lz);
const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
```
Need `TubeGeometry(curve, 14, 0.11, 6, false)`. Good.
Need add trunk to islandMesh. `trunk.castShadow=true; trunk.receiveShadow=true;`
Need leaves positions at p3 + y0.05. Good.
Need maybe trunk base at y-0.15 to embed. Good.
Need maybe add a small crown sphere? not necessary.

Need create leaves after palms:
```
const leafGeo = createLeafGeometry();
const leafMat = new THREE.MeshStandardMaterial({vertexColors:true, roughness:0.78, metalness:0.0, side:THREE.DoubleSide});
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafInstances.length);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
islandMesh.add(leaves);
```
Need if leafInstances length 0? no.
Need updateLeaves. Good.

Need maybe islandMesh children include leaves and trunks. `__island=islandMesh`. Good.

Need scene add islandMesh. Good.

Need maybe add rocks as children before leaves. Fine.

Potential issue `islandMesh` has geometry with vertex colors and material. Adding children with their own materials. Fine.

Need maybe `islandMesh.castShadow=true` causes terrain cast shadow. Good.

Need maybe `renderer.shadowMap.enabled` before creating lights. Fine.

Need order of scene setup:
1 renderer, scene, camera.
2 constants.
3 sky.
4 ocean.
5 island/palms/leaves.
6 boat.
7 lights.
8 animate.
Need sun before? Sky uses SUN_DIR constant. Lights after. Fine.

Need expose after all created. Could expose near end. Need `__ocean` with heightAt/time. `time()` returns oceanTime. Need `oceanTime` declared before. `let oceanTime=0;`.
Need `__ready` after first render.

Potential issue `window as any` in TS with DOM lib. Fine.

Need maybe set `document.body.appendChild(renderer.domElement);` before scene? yes.
Need body style. Good.

Let's think visual quality. Ocean shader with sun low, sky sunset. Island green. Boat. Shadows. Should look game-like. Could improve ocean with normal detail and foam. Good.

Need maybe add a subtle horizon line? Sky and fog. Ocean size 600, fog far 340. Camera far 2000. At horizon, ocean fades to fog color. Sky horizon color maybe different. Could set fog color close to horizon. Use `FOG_COLOR = new THREE.Color(0xd8c3a5)` warm. Sky horizon `0xf2c28d`. Ocean far fog warm. Good. Scene fog color warm. But fog also affects island? Island within 20, no. Boat no. Good.
Need maybe `scene.fog = new THREE.Fog(FOG_COLOR, 90, 360);` Ocean far. Good.
Need ocean shader fog near/far same. Use constants.
Need maybe sky horizon color and fog color match. Use `FOG_COLOR = new THREE.Color(0xd9c3a6)` and `HORIZON_COLOR = new THREE.Color(0xf2c28d)`. Slight difference. Fine.
Need sun visible. Sky sun disc at direction. With camera fov 55, sun elevation 13.3, top 16? Actually camera pitch down 11.4, vertical half 27.5 => top 16.1. Sun 13.3 visible. Horizontal sun angle relative view 16.7? Wait sunDir (-0.78,0.21,-0.42) horizontal angle atan2(-0.42,-0.78) = -151.7° (or 208.3). View horizontal angle atan2(-0.707,-0.707)=-135°. Difference 16.7°, within horizontal half ~42. Good. Sun visible upper-left. Great.
Need sun light from behind-left. Boat backlit. Fill from camera side. Good.

Need maybe sky sun disc size. `pow(sunDot, 1800)` with sunDot near 1. Angular radius where cos θ = 0.999? pow 1800. For θ=2°, cos=0.9994, ^1800=0.34. So disc radius ~2°. Visible. Good. Glow. Fine.

Need maybe ocean specular sun reflection. Sun low behind island, specular may be visible. Good.

Need maybe water deep/shallow. `heightMix` based vHeight. Good.

Potential issue ocean plane at y=0 and island shore. Water covers underwater terrain. Since ocean opaque, underwater terrain hidden. At shore, terrain y>0 above water. Good. But ocean plane extends under island; depth test: island above water visible, water at y0. At shoreline, z-fighting? Terrain crosses y0, water plane intersects. Since water opaque and depth test, terrain above water visible, below hidden. At exact intersection, okay. Could add shore foam. Good.

Need maybe boat at (12,14) distance 18.4, island radius ~15.4, water. Good. But island geometry extends to maxR 24 underwater; water covers. Good.

Need maybe boat shadow on water? Ocean custom shader doesn't receive shadows. Requirement only boat meshes cast shadows, island receives. Boat shadow won't show on water. Could be okay. But visually boat floating without shadow. Could add a fake shadow blob under boat? Maybe a transparent circle mesh at water level following boat, but water shader opaque and depth. Could add a dark transparent plane slightly above water? It would be visible. But not required. Could improve. However boat shadow on water not required. Island receives shadows from palms. Good.
Need maybe boat casts shadow on itself. yes.

Need maybe island receives shadows from palms. Directional shadow map covers. Good.

Need maybe leaves cast shadows. yes.

Need maybe all leaves one InstancedMesh but trunk meshes separate. Good.

Need maybe `__leaves` exposed. yes.

Potential strict TS issue with `THREE.ShaderMaterial` `fog` property? In params type `ShaderMaterialParameters` extends MaterialParameters with `fog?: boolean`. yes.
Potential issue `THREE.Fog` constructor color type `ColorRepresentation`. Color accepted. yes.
Potential issue `new THREE.Color(0x...)` with color management. fine.
Potential issue `renderer.outputColorSpace = THREE.SRGBColorSpace;` yes.
Potential issue `renderer.toneMapping = THREE.ACESFilmicToneMapping;` yes.
Potential issue `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` yes.
Potential issue `renderer.setPixelRatio` before setSize? either.
Potential issue `window.devicePixelRatio` maybe undefined? number. fine.
Potential issue `document.body.style.overflow = 'hidden';` fine.
Potential issue `renderer.domElement.style.display = 'block';` fine.
Potential issue `window.addEventListener('resize', ...)`; fine.

Need maybe avoid `Math.pow` with negative base? islandHeight `Math.pow(1.0-rn,1.55)` rn<1 so positive. Outside `Math.pow(rn-1,1.25)` positive. Good.
Need `islandColor` slope calls islandHeight at points maybe outside; fine.
Need `fbm` with negative coords; hash2 uses sin, fine.

Need maybe `islandRadius` can be negative? 15.4 -1.5-0.9-0.45=12.55 positive. Good.
Need island across diameter ~31. Good.

Need maybe boat at (12,14) distance 18.4, island radius at angle atan2(14,12)=0.862 rad. Compute R=15.4+1.5 sin(3*0.862+0.7=3.286) sin=-0.143 => -0.214; +0.9 sin(4.31-1.1=3.21) sin=-0.069 => -0.062; +0.45 sin(6.896+2.3=9.196) sin=0.222? 9.196-2π=2.913 sin=0.226 =>0.102. R=15.23. Boat distance 18.4, nearest hull 16.5, clear 1.3. Good.
Need boat stays within 25. yes.

Need maybe camera view: island radius 15, boat at 18.4, camera at 49.5 distance. Boat appears foreground. Good.

Potential issue sail orientation and boat heading. Fine.

Need maybe update boat pitch/roll with wave slope. At t0 wave heights. Good.
Need maybe constant offset 0.32. Good.

Need maybe `boat.rotation.set(pitch, heading, roll, 'YXZ');` But `Euler.set` signature `(x,y,z,order?)`; yes. It sets order. Good.
Need maybe `boat.rotation.order` already. fine.

Need maybe `heightAt` uses time in seconds. `oceanTime` accumulates. Good.
Need time() returns shader time. Good.

Need maybe first frame `__ready` after render. Good.

Let's consider shader compile issues:
- In ocean vertex, `${waveGLSL}` inserted after varyings. It defines functions. Good.
- In fragment, `uniform vec3 uBoatPos;` etc. Need all uniforms declared. Good.
- `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` in ShaderMaterial. Are these chunks available in ShaderMaterial? Yes, ShaderChunk includes. WebGLProgram resolves includes for all shaders. Good.
- In sky fragment, same.
- `cameraPosition` in fragment. Three prefix includes. Good.
- `viewMatrix` in vertex. Three prefix includes. Good.
- `modelMatrix` in vertex. yes.
- `projectionMatrix` yes.
- `position` attribute. yes.
- `mat3` not used.
- `smoothstep` with `uFogNear,uFogFar` floats. good.
- `distance(cameraPosition,vWorldPos)` cameraPosition vec3. good.
- `vnoise` function name maybe conflict with `noise`? no.
- `hash21` uses `fract`, `dot`. good.
- Sky `fbm` uses `for(int i=0;i<4;i++)`. GLSL ES 1.0 supports. good.
- `pow(h,0.55)` h nonnegative. good.
- `max(dir.y + 0.18, 0.08)` good.
- `smoothstep(0.52,0.78,cloud)` good.
- `1.0-smoothstep(0.45,0.8,dir.y)` good.
- `gl_FragColor` with includes. good.
- Ocean `reflect(-viewDir,n)` good.
- `normalize(uSunDir+viewDir)` could be zero if opposite? sun and view not opposite likely. fine.
- `pow(max(dot(n,halfDir),0.0),420.0)` good.
- `vHeight` range ±0.97. `smoothstep(0.52,0.92,vHeight)` good.
- `shoreFoam` uses r. good.
- `wake` uses uBoatPos. good.
- `pattern` uses vnoise. good.
- `foam` clamp. good.
- `uFogColor` etc. good.
- Need `uZenithColor` and `uHorizonColor` names match. yes.
- Need `uDeepColor`, `uShallowColor`. yes.
- Need `uSunColor`. yes.
- Need `uSunDir`. yes.
- Need `uTime`. yes.
- Need `uBoatPos`. yes.
- Need `uFogNear`, `uFogFar`. yes.
- Need `uFogColor`. yes.

Potential issue ShaderMaterial with `fog:false` for sky and custom fog for ocean. Scene fog exists but ocean material fog false default? ShaderMaterial fog default false? Actually Material.fog default true? For ShaderMaterial, fog default false? I think ShaderMaterial has fog=false default? Not sure. But custom shader doesn't include fog chunks, so no effect. Fine.
Need ocean material `fog:false` maybe set to avoid renderer injecting fog defines? If material.fog true, renderer may add fog uniforms/defines but shader doesn't use. No harm. But set `fog:false` to be explicit. However custom fog uses uniforms. Set `fog:false`. Good.
Need sky `fog:false`.

Potential issue `renderer.setAnimationLoop` callback no args. fine.
Need maybe `clock` start. good.

Need maybe expose `__ocean` after oceanTime declared. Could define near end:
```
(window as any).__ocean = { heightAt, time: () => oceanTime };
```
Need `heightAt` function declaration. good.
Need `__boat`, `__island`, `__leaves`, `__sun`. good.
Need `__scene`, `__camera`, `__renderer`. good.

Need maybe set `__ready` after first frame. good.

Let's think if `islandMesh.add(leaves)` and `islandMesh` has castShadow true. InstancedMesh child of a shadow-casting mesh. Shadow map renders children. Good.
Need `islandMesh.receiveShadow=true`. Terrain receives. Trunks receive. Leaves receive. Good.

Need maybe `leaves.instanceMatrix.needsUpdate=true` every frame. yes.
Need maybe `leaves.computeBoundingSphere` not. frustumCulled false.

Need maybe all leaves of all palms one InstancedMesh. yes.

Need maybe at least 5 palm trees. 6. Curved trunk. yes.

Need maybe island peak 5-15. 9.2. across 31. yes.

Need maybe ocean at least 400x400 centered origin. 600. yes.
Need grid <=256. 256. yes.
Need shadow <=2048. 2048. yes.
Need waves at least 3. 4. crest-to-trough ~1.94. yes.
Need normals from waves. analytic. yes.
Need deep/shallow, Fresnel, specular. yes.
Need foam. yes.
Need heightAt matches. yes.
Need time matches. yes.
Need boat at (12,0,14) about. yes.
Need boat within 25. yes.
Need boat y follows. yes.
Need pitch/roll slope. yes.
Need boat meshes cast shadows. yes.
Need sky sun. yes.
Need directional sun matching. yes.
Need shadows. yes.
Need hemisphere. yes.
Need fog. yes.
Need ACES. yes.
Need sRGB. yes.
Need camera exact. yes.
Need resize. yes.
Need setAnimationLoop. yes.
Need delta. yes.
Need no external assets. yes.

Potential issue "The page has no other HTML." We append canvas. We set body styles. Fine.

Need maybe avoid OrbitControls. Good.

Let's consider visual composition. Camera at (35,12,35) looking at (0,2,0). Island center. Boat at (12,14) between camera and island. Boat might occlude island center? It is small. Good.
Sun at upper-left. Sky gradient. Ocean. Good.

Could add a subtle vignette? no.

Need maybe renderer antialias true. Good.

Potential issue performance: island geometry 72*160 ~11.7k vertices, colors computed with fbm 4 octaves and slope 4 extra height calls each with fbm. ~11.7k*5*4*4 noise = ~936k sin calls, okay. Leaves 48. Ocean 66k vertices. Shadow map 2048. Fine.
Need maybe pixel ratio cap 1.75. Good.

Potential issue `islandColor` calls `fbm` for each vertex, plus slope height calls each call fbm. Fine.

Need maybe use `THREE.Color.offsetHSL` with lightness negative? okay.

Potential issue `new THREE.CapsuleGeometry` in three r180? yes.
Potential issue `TubeGeometry` with CatmullRomCurve3. yes.

Need maybe add `renderer.domElement.setAttribute('aria-label',...)` no.

Let's write final code carefully. Need only code block. But before final, let's mentally compile.

Full code:

```
import * as THREE from 'three';

const TAU = Math.PI * 2;
...
```

Need `clamp01` maybe used. yes.
Need `smoothstep` used. yes.
Need `hash2`, `vnoise`, `fbm`, `rand`. yes.
Need `Wave`, `makeWave`, `WAVES`, `WAVE_K`, `heightAt`, `waveGLSL`. yes.
Need `islandRadius`, `islandHeight`, colors, `islandColor`, `createIsland`. yes.
Need `createLeafGeometry`. yes.
Need `createSky`. yes.
Need `createOcean`. yes.
Need renderer etc.

Order issue: `createSky` uses `SUN_DIR`, `ZENITH_COLOR`, etc. Define constants before. `createOcean` uses `FOG_NEAR`, etc. Define before. `createIsland` uses colors. Define before. Good.

Let's define constants after helpers maybe before renderer? Renderer first? Sky uses renderer? no. We can define renderer first then constants. Fine.

Potential issue `SUN_DIR` is a Vector3 used as uniform value. Three will not clone? fine.
Need `SUN_DIR` normalized. `new THREE.Vector3(-0.78,0.21,-0.42).normalize()`.
Need `FOG_NEAR=80`, `FOG_FAR=360`. Scene fog. Ocean shader. Good.
Need `FOG_COLOR = new THREE.Color(0xd8c3a6)`. Sky horizon maybe `0xf2c28d`. Good.

Let's write renderer:
```
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);
```
Need maybe `document.body.style.background='#000'`; no.
Scene:
```
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(FOG_COLOR, FOG_NEAR, FOG_FAR);
```
Camera:
```
const camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.1, 2000);
camera.position.set(35,12,35);
camera.lookAt(0,2,0);
```
Need exact. yes.

Sky:
```
const sky = createSky();
scene.add(sky);
```
Ocean:
```
const ocean = createOcean();
scene.add(ocean.mesh);
```
Need `ocean.material.uniforms.uTime.value=0`.
Island:
```
const islandMesh = createIsland();
scene.add(islandMesh);
```
Palms:
Need `const leafInstances: LeafInstance[] = [];` define interface before. `interface LeafInstance { position: THREE.Vector3; yaw:number; droop:number; scale:number; phase:number; }`
Need create palms. Use `const trunkMat = ...` maybe inside. Add to islandMesh. Good.
Need leaves. Good.
Need updateLeaves function. Good.
Need boat. Good.
Need lights. Good.
Need animate. Good.

Potential issue `createIsland` returns Mesh with material. It sets cast/receive. Good.
Need `__island` maybe islandMesh. Good.

Let's detail palm creation code:
```
const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6b4a2a, roughness: 0.92, metalness: 0.0 });
const palmDefs = [...];
for (const def of palmDefs) {
 const baseY = islandHeight(def.x, def.z);
 const p0 = new THREE.Vector3(def.x, baseY - 0.18, def.z);
 const p1 = new THREE.Vector3(def.x + def.lx*0.18, baseY + def.h*0.32, def.z + def.lz*0.18);
 ...
 const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
 const trunkGeo = new THREE.TubeGeometry(curve, 14, 0.11, 6, false);
 const trunk = new THREE.Mesh(trunkGeo, trunkMat);
 trunk.castShadow = true; trunk.receiveShadow = true;
 islandMesh.add(trunk);
 for (let j=0;j<8;j++){
  const yaw = (j/8)*TAU + rand()*0.45;
  const droop = 0.16 + rand()*0.42;
  const scale = 0.82 + rand()*0.34;
  const phase = rand()*TAU;
  leafInstances.push({ position: new THREE.Vector3(p3.x, p3.y+0.06, p3.z), yaw, droop, scale, phase });
 }
}
```
Need p3 defined. yes.
Need maybe trunk top p3. Good.
Need leaves count 48. Good.
Need leaf geometry/material. Good.
Need `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafInstances.length);` If length 48. Good.
Need `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);`
Need `islandMesh.add(leaves);`
Need updateLeaves. Good.

Potential issue adding leaves as child of islandMesh after islandMesh added to scene. Fine.

Need maybe add rocks:
```
const rockMat = new THREE.MeshStandardMaterial({ color: 0x6e6a60, roughness: 0.95 });
const rockDefs = [...]
for (...) { const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(0.7,0), rockMat); rock.position.set(...); rock.scale.set(...); rock.rotation.set(...); rock.castShadow=true; rock.receiveShadow=true; islandMesh.add(rock);}
```
Could add. But maybe not necessary. It adds visual. Let's add 4 small rocks near shore. Need ensure not in water? Place at radius 12-14, y=islandHeight. Use deterministic. Good.
```
const rockDefs = [
 {x:-11.5,z:6.0,s:0.9}, {x:12.8,z:2.0,s:0.7}, {x:1.0,z:-13.0,s:1.0}, {x:-4.0,z:12.0,s:0.6}
];
```
At r ~13, height maybe 0.5. Good. Add. But islandMesh children. Fine.

Need boat code. Let's detail:
```
const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
const hullMat = new THREE.MeshStandardMaterial({ color: 0x4b2a17, roughness: 0.48, metalness: 0.04 });
const hullGeo = new THREE.CapsuleGeometry(0.58, 2.6, 8, 16);
hullGeo.rotateX(Math.PI/2);
const hull = new THREE.Mesh(hullGeo, hullMat);
hull.scale.set(1.0,0.72,1.0);
hull.position.y=0.02;
boat.add(hull);
const deckMat = new THREE.MeshStandardMaterial({ color: 0xb98a52, roughness: 0.72 });
const deck = new THREE.Mesh(new THREE.BoxGeometry(1.04,0.11,3.0), deckMat);
deck.position.y=0.36;
boat.add(deck);
const cabinMat = new THREE.MeshStandardMaterial({ color: 0xf1ead8, roughness: 0.65 });
const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.74,0.5,0.95), cabinMat);
cabin.position.set(0,0.64,-0.35);
boat.add(cabin);
const roof = new THREE.Mesh(new THREE.BoxGeometry(0.84,0.08,1.05), new THREE.MeshStandardMaterial({color:0x7a3f24, roughness:0.6}));
roof.position.set(0,0.93,-0.35);
boat.add(roof);
const windowMat = new THREE.MeshStandardMaterial({color:0x17313d, roughness:0.25, metalness:0.1});
for (const sx of [-0.38,0.38]) { const win = new THREE.Mesh(new THREE.BoxGeometry(0.025,0.18,0.38), windowMat); win.position.set(sx,0.68,-0.35); boat.add(win); }
const mastMat = new THREE.MeshStandardMaterial({color:0x6b4a2a, roughness:0.8});
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045,0.06,2.75,8), mastMat);
mast.position.set(0,1.65,0.25);
boat.add(mast);
const sailGeo = new THREE.BufferGeometry();
sailGeo.setAttribute('position', new THREE.Float32BufferAttribute([0.02,0.18,0, 0.02,2.45,0, 1.55,0.38,0],3));
sailGeo.computeVertexNormals();
const sail = new THREE.Mesh(sailGeo, new THREE.MeshStandardMaterial({color:0xf5eedc, roughness:0.86, side:THREE.DoubleSide}));
sail.position.set(0.03,0.28,0.25);
sail.rotation.y=-0.18;
boat.add(sail);
const boomGeo = new THREE.CylinderGeometry(0.035,0.035,1.55,6);
boomGeo.rotateZ(Math.PI/2);
const boom = new THREE.Mesh(boomGeo, mastMat);
boom.position.set(0.78,0.55,0.25);
boat.add(boom);
boat.traverse((obj) => { if ((obj as THREE.Mesh).isMesh) { obj.castShadow=true; obj.receiveShadow=true; } });
boat.position.set(12,0,14);
scene.add(boat);
```
Need `window` variable name conflicts with global `window`? We use `const win`, not window. Good.
Need `sx` loop. Good.
Need `sailGeo` triangle winding? DoubleSide. Good.
Need maybe `boat` group y set in update. Good.
Need `__boat=boat`.

Need lights:
```
const sun = new THREE.DirectionalLight(0xffd2a1, 3.4);
sun.position.copy(SUN_DIR).multiplyScalar(95);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-34; ...
sun.shadow.camera.near=1; sun.shadow.camera.far=220;
sun.shadow.bias=-0.00035;
sun.shadow.normalBias=0.035;
scene.add(sun);
scene.add(sun.target);
const hemi = new THREE.HemisphereLight(0xbcd8ff, 0x4a3b26, 0.9);
scene.add(hemi);
const fill = new THREE.DirectionalLight(0x9fc4ff, 0.55);
fill.position.set(35,22,35);
scene.add(fill);
```
Need maybe fill target default origin. fine.
Need `sun.shadow.camera.updateProjectionMatrix();` after setting. Do.
Need `__sun=sun`.

Need animate update boat function. Could inline in animate or define. Define `function updateBoat(t:number)` after boat. It uses `boat`, `heightAt`. Good.
```
function updateBoat(t:number){
 const bx = 12 + Math.sin(t*0.05)*0.7;
 const bz = 14 + Math.sin(t*0.04)*0.6;
 const heading = 0.45 + Math.sin(t*0.03)*0.12;
 const fx=Math.sin(heading), fz=Math.cos(heading);
 const rx=Math.cos(heading), rz=-Math.sin(heading);
 const hC=heightAt(bx,bz,t);
 const hF=heightAt(bx+fx*1.55,bz+fz*1.55,t);
 const hB=heightAt(bx-fx*1.55,bz-fz*1.55,t);
 const hR=heightAt(bx+rx*0.72,bz+rz*0.72,t);
 const hL=heightAt(bx-rx*0.72,bz-rz*0.72,t);
 const pitch = THREE.MathUtils.clamp(-Math.atan2(hF-hB,3.1), -0.35,0.35);
 const roll = THREE.MathUtils.clamp(Math.atan2(hR-hL,1.44), -0.35,0.35);
 boat.position.set(bx, hC + 0.32, bz);
 boat.rotation.set(pitch, heading, roll, 'YXZ');
 ocean.material.uniforms.uBoatPos.value.set(bx,0,bz);
}
```
Need `ocean` variable accessible. yes. `ocean.material.uniforms.uBoatPos.value` is any? `uniforms` type `{[uniform:string]: IUniform}` value any. `.set` okay. TypeScript may complain `value` is any, okay. Could cast. Fine.
Need `boat.rotation.set(pitch, heading, roll, 'YXZ');` order string literal. good.
Need `THREE.MathUtils.clamp`. yes.
Need boat y constant offset. yes.

Need updateLeaves function uses `leaves` and `leafInstances`. Define after leaves. Good.
Need `const leafMatrix = new THREE.Matrix4();` etc. Good.
Need `leafEuler.set(0, yaw, -droop, 'YXZ');` TypeScript: Euler.set(x,y,z,order?) order type EulerOrder. String literal accepted. good.
Need `leafQuat.setFromEuler(leafEuler);` good.
Need `leafScale.set(L.scale, 1.0, L.scale);` good.
Need `leafMatrix.compose(L.position, leafQuat, leafScale);` good.
Need `leaves.setMatrixAt(i, leafMatrix);` good.
Need `leaves.instanceMatrix.needsUpdate = true;` good.
Need initial `updateLeaves(0);` after function. Good.

Need animate:
```
const clock = new THREE.Clock();
let oceanTime = 0;
let firstFrame = true;
renderer.setAnimationLoop(() => {
 const dt = Math.min(clock.getDelta(), 0.05);
 oceanTime += dt;
 ocean.material.uniforms.uTime.value = oceanTime;
 updateBoat(oceanTime);
 updateLeaves(oceanTime);
 sky.position.copy(camera.position);
 renderer.render(scene,camera);
 if (firstFrame) { firstFrame=false; (window as any).__ready=true; }
});
```
Need `oceanTime` declared before updateBoat? updateBoat uses t param. fine. `__ocean` time closure uses oceanTime declared before? If expose after declaration. We'll expose after animate maybe. But `oceanTime` must be declared before `__ocean` assignment. Place `let oceanTime=0;` before animate. Good.
Need `sky.position.copy(camera.position);` sky follows camera. But sky sphere radius 900, camera far 2000. Good. If sky position camera, its world matrix updated. vDir local. Good.
Need maybe `sky.position.copy(camera.position);` before render. yes.
Need `renderer.render` then ready. good.

Need resize:
```
window.addEventListener('resize', () => {
 const w=window.innerWidth, h=window.innerHeight;
 camera.aspect=w/h;
 camera.updateProjectionMatrix();
 renderer.setPixelRatio(Math.min(window.devicePixelRatio,1.75));
 renderer.setSize(w,h);
});
```
Need maybe renderer.setSize after pixel ratio. fine.

Need expose:
```
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = { heightAt, time: () => oceanTime };
(window as any).__boat = boat;
(window as any).__island = islandMesh;
(window as any).__leaves = leaves;
(window as any).__sun = sun;
```
Need `heightAt` function declaration. yes.
Need maybe `__ready` initially false? Not required. Could set `(window as any).__ready = false;` before loop. Fine.
Need if first frame render throws? no.

Potential issue `ocean.material.uniforms.uBoatPos.value.set` TypeScript: `value` is any. okay. But if `uniforms` typed `{[uniform: string]: IUniform}` and IUniform value any. fine.
Potential issue `ocean.material` type ShaderMaterial. createOcean returns `{ mesh: THREE.Mesh; material: THREE.ShaderMaterial }`. `ocean.mesh` type Mesh. `ocean.material`. good.
Potential issue `islandMesh` type Mesh. `__island` any. good.
Potential issue `leaves` type InstancedMesh. good.

Need maybe `createOcean` returns mesh with material. Implementation:
```
function createOcean(): { mesh: THREE.Mesh; material: THREE.ShaderMaterial } {
 const geometry = new THREE.PlaneGeometry(600,600,256,256);
 geometry.rotateX(-Math.PI/2);
 const material = new THREE.ShaderMaterial({...});
 const mesh = new THREE.Mesh(geometry, material);
 mesh.frustumCulled = false;
 return { mesh, material };
}
```
Need `mesh.frustumCulled=false` maybe. Good.
Need `material.uniforms.uTime.value=0`.
Need `uBoatPos` initial.
Need `side: THREE.FrontSide`. Good.

Potential issue ocean plane 600 and camera far 2000, fog far 360. At horizon, ocean edge at 300 from origin, camera distance maybe 350. Fog far 360, so edge mostly fog. Good. Sky horizon. Fine.
Need maybe ocean plane centered origin. yes.

Need maybe sky sphere radius 900, camera far 2000. good.

Potential issue island geometry at r=0 duplicates with different normals; okay.

Need maybe `islandMesh.castShadow=true` and `receiveShadow=true`. Good.
Need maybe `islandMesh` material vertexColors. Good.

Potential issue `MeshStandardMaterial` with vertexColors and color default white. Good.

Need maybe add `renderer.shadowMap.autoUpdate` default true. good.

Need maybe `sun.shadow.camera` covers boat at (12,14). Ortho ±34. yes.
Need maybe shadow camera target at origin. yes.
Need maybe sun position 95 units. Shadow camera near 1 far 220. good.

Need maybe `sun.shadow.camera.updateProjectionMatrix()` after setting. yes.

Need maybe `scene.add(sun.target);` target at origin. good.

Need maybe `fill` no shadow. good.

Need maybe `hemi` intensity. good.

Potential issue `THREE.Color` `offsetHSL` with lightness maybe >1? clamp? It clamps? likely. fine.

Need maybe `islandColor` returns new Color each vertex. 12k allocations. okay.

Let's think about shader color space. We include tonemapping and colorspace. For ShaderMaterial, `#include <tonemapping_fragment>` uses `gl_FragColor.rgb = toneMapping(gl_FragColor.rgb);` if TONE_MAPPING. `#include <colorspace_fragment>` uses `gl_FragColor = linearToOutputTexel(gl_FragColor);`. Good. Need material.toneMapped default true. For sky and ocean. Good.
Need if renderer.toneMapping ACES, prefix defines. Good.
Need colors uniforms are linear (Color converted). Good.
Need vertex colors for island are linear. MeshStandardMaterial handles. Good.

Potential issue sky shader `uSunColor` color linear. `pow(sunDot,1800)*6` may be >1, tone mapping. good.
Need ocean `uSunColor` spec. good.

Need maybe fog color in shader is linear. `uFogColor` Color. good. Scene fog color linear. good.

Need maybe sky not fogged. good.

Potential issue ocean shader uses `cameraPosition` but ShaderMaterial prefix may not include in fragment if `material.fog`? It always includes. Let's verify three WebGLProgram prefixFragment includes:
```
uniform mat4 viewMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
```
Yes.
Need `viewMatrix` in vertex prefix. yes.

Potential issue `modelMatrix` in vertex. yes.

Need maybe `projectionMatrix * viewMatrix * world` instead of `modelViewMatrix`. good.

Potential issue ocean vertex `vNormal` not transformed by normalMatrix but model identity. good.

Need maybe boat pitch/roll sign. Not critical but requirement. We derived. Good.

Need maybe boat height at center plus offset. yes.

Need maybe boat within 25. x max 12.7, z max14.6, distance ~19.4. good.

Need maybe island centered origin. yes.

Need maybe leaves sway by updating instance matrices every frame. yes.

Need maybe all leaves one InstancedMesh. yes.

Need maybe `__leaves` exposed. yes.

Need maybe `__ocean.time()` returns wave time shader uses right now. In animate, oceanTime increments then uniform set. time() called after render returns same. Good. If called between frames, returns last. good.
Need heightAt uses same WAVES and time. yes.

Potential issue shader wave function uses `p.xz` where p is position after geometry rotate. JS heightAt uses x,z. good.
Need Gerstner horizontal ignored; we use sine. fine.

Need maybe wave crest-to-trough about 1.94. good.

Need maybe ocean grid 256 segments. yes.

Need maybe shadow map 2048. yes.

Need maybe no external assets. yes.

Let's consider if `CapsuleGeometry` is in three core? Yes since r142. Good.

Potential issue `THREE.DodecahedronGeometry` detail 0. yes.

Need maybe add rocks code. Let's include. It uses `rockMat` and `islandMesh.add`. Good.
```
const rockMat = new THREE.MeshStandardMaterial({ color: 0x6c685f, roughness: 0.96, metalness: 0.0 });
const rockDefs = [...]
for (const def of rockDefs) {
 const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(def.s, 0), rockMat);
 const y = islandHeight(def.x, def.z);
 rock.position.set(def.x, y + def.s*0.25, def.z);
 rock.scale.set(1.0, 0.7, 0.9);
 rock.rotation.set(rand()*TAU, rand()*TAU, rand()*TAU);
 rock.castShadow=true; rock.receiveShadow=true;
 islandMesh.add(rock);
}
```
Need `rand()` used. Good.
Potential issue rock at y + s*0.25 may float if terrain slope. Fine.

Need maybe add a few starfish? no.

Need maybe boat sail triangle with no UV. MeshStandardMaterial no map. fine.

Need maybe `sailGeo.computeVertexNormals()` on triangle. good.

Need maybe `boat.traverse` sets castShadow on sail. yes.

Need maybe `boat` group position y set in update. good.

Need maybe `boat` initial y 0 before first update; first render after update. good.

Need maybe `updateBoat` uses `ocean` before defined? Function defined after ocean. yes.
Need maybe `updateLeaves` uses leaves. yes.

Need maybe `createSky` uses `SUN_DIR` and colors. yes.

Let's write code now in final. But before final, let's double-check strict TS issues with tuple types and `WAVES` map. `WAVE_K` inferred number[]. Good.
`makeWave` returns Wave. Good.
`waveGLSL` string. Good.
`heightAt` uses `WAVE_K[i]`. good.
`islandColor` return THREE.Color. good.
`createIsland` `const indices: number[] = [];` good.
`geo.setIndex(indices);` accepts number[]. good.
`new THREE.Float32BufferAttribute(positions,3)` accepts number[]. good.
`createLeafGeometry` same.
`createSky` material uniforms values. good.
`createOcean` material uniforms. good.
`ocean.material.uniforms.uBoatPos.value.set` value any. good.
`leafInstances` interface. good.
`palmDefs` inferred array of objects. good.
`for (const def of palmDefs)` def has x,z,lx,lz,h. good.
`leafInstances.push({ position: new THREE.Vector3(...), yaw, droop, scale, phase });` good.
`new THREE.InstancedMesh(leafGeo, leafMat, leafInstances.length)` good.
`leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` good.
`updateLeaves` uses `leafEuler.set(0, yaw, -droop, 'YXZ');` good.
`boat.traverse((obj) => { if ((obj as THREE.Mesh).isMesh) { obj.castShadow = true; obj.receiveShadow = true; } });` `obj` Object3D has castShadow/receiveShadow. yes.
`sun.shadow.mapSize.set(2048,2048);` Vector2 set. yes.
`sun.shadow.camera.left` etc. camera is OrthographicCamera? DirectionalLightShadow.camera type OrthographicCamera. yes.
`sun.shadow.camera.updateProjectionMatrix();` yes.
`renderer.setAnimationLoop(() => { ... });` yes.
`(window as any).__ready = true;` yes.
`window.addEventListener('resize', () => { ... });` yes.

Potential issue `document.body.style.margin = '0';` body exists. yes.

Need maybe set `renderer.domElement.style.width='100%'`? setSize sets. fine.

Potential issue `THREE.Color` `offsetHSL` method exists. yes.

Potential issue `Math.hypot` with two args. yes.

Potential issue `seed = (seed * 1664525 + 1013904223) >>> 0;` JS bitwise. good.

Potential issue `hash2` with negative. good.

Potential issue `fbm` modifies x,y parameters. fine.

Potential issue `smoothstep` division by zero if edge0==edge1. We don't. good.

Potential issue `islandHeight` at r=0 theta=atan2(0,0)=0, R. rn=0. base 9.2. detail mask smoothstep(0.04,0.55,0)=0. good.

Potential issue `islandColor` at r=0 slope finite diff maybe. fine.

Potential issue `createIsland` rings=72, segments=160. At j=0 all r=0. indices for first ring degenerate triangles between duplicate center vertices. Normals may be weird but okay. Could start j=1? Not necessary. Degenerate triangles at center. Fine.
Need maybe center vertex color. okay.

Potential issue `islandMesh` with children and `castShadow=true` may cast shadow of terrain onto itself? fine.

Potential issue `leaves` child of islandMesh with `frustumCulled=false`. good.

Potential issue `sky.position.copy(camera.position)` each frame but sky is in scene. Its matrixWorld updates. good.

Potential issue `sky` material depthTest false and renderOrder -1000. It will render first. Ocean depth test. good.

Potential issue ocean material depthWrite true. good.

Potential issue `scene.fog` affects MeshStandardMaterial island/boat. Island within 20, fog near 80 so no. Boat no. good.

Potential issue `FOG_NEAR=80`, ocean near camera maybe 50, no fog until 80. Far ocean fades. good.

Potential issue ocean plane size 600, camera at 50 from origin, far edge distance up to 350, fog far 360. good.

Need maybe sky horizon at y=0. Camera looks down, horizon visible. good.

Let's consider if sun visible with sky sphere following camera. vDir local normalized position. Sun direction world. Since sky not rotated, local = world direction. good.

Need maybe `sky` sphere geometry radius 900, camera far 2000. good.

Potential issue `renderer.setPixelRatio` on resize after setSize? We set pixel ratio then size. good.

Need maybe `window.innerWidth` etc. good.

Let's maybe add `renderer.domElement.style.touchAction='none'` no.

Need final only code block. Good.

Let's ensure no markdown outside. final with ```ts.

Double-check ocean shader string interpolation with backticks inside? We use template literal for waveGLSL. Inside map returns template literals with backticks. That's allowed nested? Yes, inside `${...}` expression can contain template literals. Example:
```
const waveGLSL = `
...
${WAVES.map((w,i)=>`h += ...;`).join('\n')}
...
`;
```
This is valid. Need ensure backticks balanced. We'll write carefully.

Potential issue GLSL `vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)})` with negative numbers. fine.
Potential issue `dot(vec2(...), p)` p vec2. good.
Potential issue `g += vec2(...) * float * cos(...)`; good.
Need `WAVE_K[i].toFixed(8)` number. good.

Potential issue `waveHeight` function name maybe conflicts with JS? no.

Potential issue in ocean fragment `float r=length(vWorldPos.xz);` variable r. good.
Potential issue `float bd=distance(vWorldPos.xz,uBoatPos.xz);` good.
Potential issue `vnoise(vWorldPos.xz*1.8 + vec2(uTime*0.15, -uTime*0.11))` vec2 + vec2. good.
Potential issue `smoothstep(uFogNear,uFogFar,distance(...))` uniforms floats. good.
Potential issue `uFogNear` and `uFogFar` names. yes.

Need maybe `uTime` declared in both vertex and fragment. yes.
Need `uBoatPos` only fragment. yes.
Need `uSunDir` both? vertex doesn't use. fragment uses. uniform declared fragment. good.
Need `uSunColor` fragment. good.
Need `uDeepColor` etc. good.

Potential issue sky fragment uses `uSunDir`, `uZenith`, `uHorizon`, `uSunColor`. good.
Need sky vertex `vDir`. good.

Potential issue sky material `depthTest:false` and `depthWrite:false`. good.
Need `side: THREE.BackSide`. good.

Potential issue ocean material `side: THREE.FrontSide`. good.

Need maybe `ocean.mesh.receiveShadow` false. no.

Need maybe boat hull capsule scale y after rotate. good.

Need maybe sail material side DoubleSide. good.

Need maybe `boat` group rotation order set. good.

Need maybe `updateBoat` uses `boat.rotation.set(pitch, heading, roll, 'YXZ');` This resets order each frame. good.

Potential issue `heightAt` at boat uses oceanTime. good.

Need maybe `oceanTime` declared before `updateBoat`? Function uses param. no.
Need maybe `__ocean` assignment after `let oceanTime=0;`. yes.

Let's write final code. Ensure no comments? Comments okay. Single code block. Use `//` comments. Fine.

Let's produce. 