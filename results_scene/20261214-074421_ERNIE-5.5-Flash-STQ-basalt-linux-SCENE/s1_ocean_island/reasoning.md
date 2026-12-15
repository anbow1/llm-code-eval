We need answer single ts code block only. Need implement complete scene meets all. Need careful strict TypeScript zero errors. Need reason design.

We need provide one file browser. Imports Three and maybe addons Sky. Need compile tsc --strict. Use types. Need avoid unused? strict doesn't error noUnused unless tsconfig unknown; but zero with strict; noUnusedLocals not part strict. Still good.

Need create WebGLRenderer canvas append body, size window, resize. animation loop. expose.

Scene realistic ocean 400x400 min, center origin. Ocean shader sum at least 3 directional waves. Expose heightAt matching shader. Use time shared. Boat follows. Island procedural 30-50 across peak 5-15, sand/grass. 5 palms, all leaves one InstancedMesh >=30 instances, update matrices every frame and needsUpdate. Island mesh/group shadows. Sky visible sun; directional sun matching; shadows camera cover island and boat. Fog. Tone mapping ACESFilmic sRGB. Camera exact (35,12,35) look at (0,2,0). Performance.

Need think visual quality. Ocean plane 400x400 segments maybe 256. Wave amplitude 0.5-2. Could use custom ShaderMaterial with vertex waves. Need normals computed analytic or finite differences. Since heightAt JS must match shader. Use simple sum sine waves with y displacement at undisplaced x,z, not Gerstner horizontal. At least 3. Make waves maybe:
W1: dir (1,0) wavelength 22, speed 1.1, amp 0.55
W2: dir (0.7,0.7) wavelength 13, speed 1.35 amp 0.35
W3: dir (-0.4,0.9) wavelength 7.5 speed 1.7 amp 0.18
sum crest-to-trough ~? amplitude total 1.08 => 2.16 peak-to-peak, acceptable 0.5-2 (about 2.16 borderline). Need clearly. Could set amps 0.45,0.32,0.2,0.1 total 1.07. fine. heightAt exact. Need water visible. shader uses wave displacement.

Use wave formula sin(k dot dir *? + phase - speed*t). Define k=2π/wavelength. phase maybe -speed*t; in GLSL `sin(dot(dir,pos)*k + phase - speed*t)` where phase 0. JS same. Directions normalized. Need constants shared in both? We can hardcode arrays in JS and GLSL. To ensure match use constants in both.

Could use plane geometry rotated? PlaneGeometry(400,400,256,256) in XY, rotateX(-PI/2). Vertex shader `position` after geometry rotation? In Three shader, position attr already rotated by mesh matrix but shader operates local pre model. If use PlaneGeometry and rotate mesh, local pos XY. Need compute wave based on world x,z. If mesh rotation, easier construct geometry and rotateX so positions are x,z and mesh no rotation. PlaneGeometry(400,400,256,256); geom.rotateX(-Math.PI/2); positions then x,z, y=0. Shader uses position.xz. Good.

Need shader water normal. Use ShaderMaterial. Need lighting with sun dir uniform, camera pos, sky colors, fog maybe manual. Need include toneMapping? ShaderMaterial doesn't automatically tone map unless include tonemapping_fragment? If shader outputs linear and renderer tone mapping, ShaderMaterial not auto unless includes tonemapping. Could manually include `<tonemapping_fragment>` and `<colorspace_fragment>`? For ShaderMaterial, use built-in chunks available. But `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` after gl_FragColor. Need compile. Could also manually do ACES? renderer.toneMapping applies only via shader chunks. Include. But ShaderMaterial with toneMapped true? Include chunks. Need test mentally. In ShaderMaterial fragment, include common? We need uniforms. We can include `#include <common>` maybe for saturate. Use own functions.

Need implement water shading:
- vertex: compute wave height and normal analytic by derivatives. For sine waves, height = A sin(dot(dir,p)*k + phase - omega*t). derivative wrt x = A*k*dir.x*cos(...); derivative wrt z = A*k*dir.y*cos(...). Normal = normalize(vec3(-dhdx, 1, -dhdz)).
- wave time uniform uTime.
- varying vWorldPos, vNormal, vWaveHeight.
- Vertex position = position + vec3(0,h,0). Need normals computed. Since geometry local xz.
- Fragment:
  - deep/shallow color. shallow maybe based on distance to island and wave height? Island centered 0, ocean near shore. Use distance from origin. `shore = smoothstep(45., 18., length(vWorldPos.xz))`? Island radius 25, shallow color inside. But water extends under island; visible near shore. Use shallow mix based on distance < 35. Could blend color.
  - Normal: vNormal from vertex. Add small detail? At least waves visible. Add procedural micro normal using sin high freq? Could but no need maybe. For good quality add ripple normal using derivatives of extra high freq? But heightAt must match only macro? If shader has extra normal-only micro ripples, heightAt mismatch visually not vertical. That's okay? The height function is displacement, micro normals only. Could add high frequency normal perturbation with low amplitude. Fine.
  - viewDir = normalize(cameraPosition - vWorldPos); fresnel = pow(1 - max(dot(normal,viewDir),0), 5) maybe Schlick. sky reflection color gradient based on reflect dir y. Use sky gradient (horizon warm, zenith blue). specular sun = pow(max(dot(reflect(-sunDir,normal),viewDir),0), 200)*sunColor*...; maybe broad glitter.
  - foam crest: smoothstep(0.75, 1.05, vWaveHeight) maybe normalized. Add foam white, but height max ~1.07. Use foam = smoothstep(0.7,1.0,vWaveHeight) * 0.4. Also shore foam based distance <30 and wave. Need not overdo.
  - fog: distance from camera, mix fogColor, exp2 maybe. Since scene.fog; custom shader manual. Use fogColor uniform and density maybe. Could use `#include <fog_pars_fragment>` etc and fog_vertex? Simpler manual `fogFactor = 1.0 - exp(-uFogDensity*uFogDensity*dist*dist)`; mix. Need color in linear? Colors set with THREE.Color are linear? Three.Color values maybe linear? In r? SetHex with color management converts? likely. Shader uniforms color values. For output, include colorspace and tonemapping. Use linear-ish.

- transparent? opaque. side DoubleSide? Plane enough.

Need sky. Use Sky addon. Import `Sky` from 'three/addons/objects/Sky.js'. Need types? @types/three includes addons? The import path resolves if package exports? TS compile maybe module declaration in three/examples/jsm? `three/addons/objects/Sky.js` supported types via package exports? In @types/three package there are addons paths? Usually `three/addons/...` maps to examples/jsm with @types. Could use `three/examples/jsm/objects/Sky.js` safer? User says addons from 'three/addons/...'. Must import addons from that. Use Sky from 'three/addons/objects/Sky.js'. TypeScript @types/three has `examples/jsm/objects/Sky.d.ts` maybe package path? `three/addons` is alias in three package exports; TypeScript module resolution may find @types/three/examples/jsm/objects/Sky? Need know. Modern @types/three has `examples/jsm` and package `three` exports `./addons/*`: types? Actually three package has "exports": { ".": ..., "./addons/*": "./examples/jsm/*", "./examples/jsm/*": ...}; TypeScript can resolve types from @types? If @types/three has package.json? Hmm.

Common TS with three: `import { OrbitControls } from 'three/addons/controls/OrbitControls.js';` works if `moduleResolution: bundler` or node16? With classic node, @types/three has `examples/jsm` but not addons alias. Many setups use `three/examples/jsm/...` for TS. But user hard says addons from 'three/addons/...'. Could use addons for Sky. Need ensure compile. We can add module declaration? But one file can declare module 'three/addons/objects/Sky.js'? That might conflict? Could use `// @ts-ignore`? But zero errors with strict, ts-ignore suppresses. But user requires imports as addons. Could import Sky from 'three/addons/objects/Sky.js' with `// @ts-expect-error`? If module exists, expect-error would error. Better not.

Can avoid Sky addon entirely: build gradient sky dome ourselves, no addon. Requirement sky gradient or Sky addon. So no addon import. Then only import * as THREE. Good. That satisfies "Addons from ..." only if addons used. No addons.

Need sky dome shader or vertex colors. We can create large sphere with ShaderMaterial gradient and sun disk. Must visible sun position. Use BackSide sphere radius maybe 500, depthWrite false, fog false. Gradient based normalized world direction. Sun direction from directional light. Add sun disk glow: dot(dir, sunDir), smoothstep. Need render sky behind. Camera inside sphere. Sphere at origin. Since ocean 400, sky radius 800 maybe. Fog blends ocean to horizon; sky horizon color matches fog. Could use ShaderMaterial with side BackSide, depthWrite false. Should render. Use vertex shader varying vWorldDir = normalize(position) (local sphere). Fragment: `h = normalize(vWorldDir).y`; horizon color, zenith. sun disk = smoothstep(0.9995,0.9999,dot(dir,sunDir)) etc plus glow pow(max(dot,0), 256). Need sun visible. If sun direction is e.g. normalize(-0.5,0.6,0.4). DirectionalLight position = sunDir*100. Camera at (35,12,35) looking origin; sun maybe behind? Need visible in view. We can choose sun direction so in camera view? Camera looks from +x,+z toward origin. View direction roughly (-0.707,-0.2,-0.707). Sky visible behind island in direction from camera through origin: (-x,-z). Sun should be in that general direction to be visible? If sunDir from origin toward sun, camera sees sky in direction from camera to scene (negative x,z). For sun visible in frame, sun direction should have negative x,z (behind island) and positive y. Set sunDir = normalize(-0.55, 0.55, -0.35) maybe. But directional light from sun position = sunDir*100; light shines from sun toward origin. Shadows cast toward camera? Fine. Sun elevation ~? y 0.55 normalized, elevation 33°. Visible above island. Need match sky sun. Good.

Camera at (35,12,35) looking (0,2,0); island at origin, boat at (12,0,14) near camera side? Boat between camera and island? Camera (35,35), boat (12,14) lies along line to origin, so boat in foreground, island behind. Good. Sun behind island (negative x,z) visible above island. Nice.

Directional light shadow camera covers island and boat. DirectionalLight position sunDir*80, target origin. Shadow camera orthographic left/right maybe -45..45, top/bottom -45..45, near 1 far 200. Covers island radius ~25 and boat at 12,14. Need boat within 25. Good. mapSize 2048. Bias. renderer.shadowMap.enabled true, type PCFSoftShadowMap maybe. ToneMapping ACESFilmic, outputColorSpace SRGBColorSpace. physically? Use renderer.toneMappingExposure maybe 1.0.

Need island procedural. Need 30-50 units across, peak 5-15. Use maybe radial height function with noise. Mesh geometry grid? Could use PlaneGeometry 50x50 segments 128? Need island mesh receives shadows, cast? It can cast/receive. Need sand near water, grass/rock higher. Use vertex colors. Need sloping into sea. Need shape irregular. Build custom BufferGeometry grid over [-28,28] maybe 56 across, with radial falloff. Height function:
- radius = sqrt(x^2+z^2)
- base island radius ~24 with irregular boundary using angular noise.
- height = peak * smoothstep? Need below water at edges. Use `h = peak * pow(max(0, 1 - r/R), 1.6)` plus noise. At r=0 peak ~10. At r=R 0. Add noise. Need beach near water: h between -0.5 and 1.5 sand. Grass above 1.5, rock above 7 maybe. Vertex colors based height and slope. Mesh geometry with positions x, y, z. Need normals computeVertexNormals. Need maybe top surface only. For underwater slope, geometry extends below water. Ocean plane at y waves; island mesh intersects. Fine.
- Need 30-50 units across: R ~24 => 48 across. Peak 10. Good.
- Need island centered origin. Add some rocks? Could add extra meshes? Not necessary. But good-looking maybe add rocks and foliage? Requirement at least 5 palms. We can create 6 palms. Need trunks curved. Build each trunk as several cylinder segments or TubeGeometry along curve. Meshes cast shadows. Leaves all one InstancedMesh with >=30 instances. Each palm crown maybe 7 leaves => 6*7=42. Use one InstancedMesh. Need update instance matrices every frame for sway. Need leaves geometry. Use a leaf shape maybe custom BufferGeometry or PlaneGeometry? Leaves should look like palm fronds. Could create a leaf geometry as elongated tapered shape with slight curve, maybe custom BufferGeometry with vertices. InstancedMesh with MeshStandardMaterial, side DoubleSide, color. Each instance transform: position at crown top, rotation around Y and tilt, scale. Need sway by updating matrices every frame. We can precompute base transforms for each leaf (position, quaternion, scale) and each frame apply wind rotation/translation. Need all leaves one InstancedMesh. Must set instanceMatrix.needsUpdate = true every frame. Expose __leaves. Need leaves cast shadows? InstancedMesh castShadow true. Good.

Need palm trunks curved. Could create each trunk as TubeGeometry along CatmullRomCurve3, radius maybe 0.18, radialSegments 6, tubularSegments 12. MeshStandardMaterial brown. Position at island surface. Need 5 palms on island, not in water. Place at radius maybe 8-16, heights from island height function. Need know island height at positions. Could define islandHeight(x,z) JS function. Use for placement. Need ensure above water. Choose positions:
(-8, -6), (7, -9), (12, 4), (-13, 8), (2, 14), (-4, -15) maybe. Radius < 20. Heights. Need trunk base at islandHeight + maybe 0.1. Curved trunk: points from base to top with lean. Use CatmullRomCurve3 with points e.g. base, base + (0.4,2,0.2), base + (1.0,4,0.5), top = base + (1.4,5.5,0.8). Palm height 5-7. Crown at top. Need leaves around top.

Need leaves instanced. Leaf geometry: Could use a custom shape in XY plane? Need orient. Use PlaneGeometry(1, 0.25, 1, 1) maybe too rectangular. Better custom BufferGeometry with vertices forming a long tapered leaf along local +Z? We can create leaf geometry lying along local X? Need transforms. Let's design leaf geometry in local coordinates: length along +Z maybe, width along X, slight droop in Y. Use segments 6, vertices two sides. For i 0..segments, t=i/segments, z=t*length (length 1), width = sin(pi*t)^0.7 * 0.18? Actually palm frond long and narrow. width tapers at tip and base. y = -0.15*t*t maybe droop. Create triangles. Then instance scale length 2.5-4, width maybe 1? If geometry width 0.3 and length 1, scale (1.5,1,3). Need leaf plane double side. Use MeshStandardMaterial color green, roughness .8, side DoubleSide. Could add vertex colors? Not necessary. Maybe use `MeshStandardMaterial({color:0x2f7d32, roughness:0.85, metalness:0, side:THREE.DoubleSide})`. Leaves cast shadows. With 42 instances.

Need update matrices every frame. Precompute base position/quaternion/scale for each leaf. For each leaf, base quaternion from Euler? Need orient leaves radially around crown and tilt downward. We can compute quaternion using `new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, angle, 0, 'YXZ'))`? Need leaf local +Z direction. If geometry along +Z, to point outward radial angle, rotate around Y by angle. Tilt around X? If local +Z, rotation around X tilts up/down. Use Euler(tilt, angle, 0, 'YXZ') maybe. Need leaves droop. Could set quaternion = qY * qX. Use `new THREE.Quaternion().setFromAxisAngle(Y, angle).multiply(new Quaternion().setFromAxisAngle(X, tilt))`. But order. We'll use Euler with order 'YXZ': rotation Y then X? Three Euler order 'YXZ' means? Fine.

Sway: angle offset = sin(time*1.3 + phase)*0.08; tilt offset = sin(time*1.7+phase)*0.05; maybe position slight. Update matrix compose with position, quaternion, scale. Need all leaves. Use temp objects to avoid allocations? Could preallocate. In animate, loop leaves. Set matrix. instanceMatrix.needsUpdate = true. Good.

Need boat. Group at (12,0,14). At least 3 meshes in group: hull, deck/cabin, mast, sail. Cast shadows. Need hull from primitives. Could use a hull shape via LatheGeometry? Requirement built from primitives. Use maybe `CapsuleGeometry`? Boat hull can be a scaled sphere half? Need good-looking. Use `SphereGeometry` scaled (2.2,0.7,1.0) maybe half? Or custom hull from BoxGeometry with bevel? "built from primitives" means use primitives. Could use `CylinderGeometry` rotated? Better: hull = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16, 0, Math.PI*2, 0, Math.PI/2), material) scaled (2.2,0.8,1.1), maybe hemisphere bowl? But sphere top half? Need boat hull. Could use `CapsuleGeometry(0.8, 2.4, 8, 16)` rotated Z? Capsule along Y by default; rotate Z 90 to length X, scale y? Hmm.

Maybe create hull as `SphereGeometry(1, 32, 16)` scaled (2.4,0.75,1.1) and position y=0.1, only lower half? Full ellipsoid looks like blob. Could use `CylinderGeometry(0.9,0.6,3.8,16)` rotated Z? That's a tapered cylinder along Y; rotate Z 90 to length X, scale? It would be a log. Add bow? Could use `ConeGeometry`? Simpler: hull group with main hull mesh (CapsuleGeometry) and deck box. At least 3 meshes. Visual from distance okay.

Let's make hull using `LatheGeometry`? Not primitive? It's built-in geometry. But user says primitives; likely okay but use Sphere/Cylinder/Box. We can create hull from a `SphereGeometry` scaled and clipped? Full ellipsoid partially submerged, water hides lower. Top half visible. Scale (2.4, 0.9, 1.2), position y=0.2. Since water at y ~0, lower half submerged. Looks like boat hull. Add deck as BoxGeometry(3.4,0.12,1.4) at y=0.55, maybe wood. Cabin as BoxGeometry(1.2,0.8,1.0) at y=1.0, x=-0.4. Mast cylinder radius .06 height 3.2 at x=0.3 y=2.2. Sail as custom triangle? Requirement primitives; can use `PlaneGeometry` or `ConeGeometry`? Sail could be `ShapeGeometry` not primitive. Use `PlaneGeometry(1.8,2.2)` with material double side, maybe rotate. But a rectangular sail. Better use `ConeGeometry`? Sail as triangular `BufferGeometry` maybe not primitive. Could use `CircleGeometry(1.2, 3)` triangle? CircleGeometry with 3 segments is triangle, a primitive. Rotate/scale. Use `CircleGeometry(1.4, 3)` gives triangle in XY. Position at mast, rotate? Sail plane vertical. Use MeshStandardMaterial white, side DoubleSide. It casts shadow. Good. Need sail maybe two? At least 3 meshes. Add flag? no.

Boat group position. Need update each frame:
- time = oceanTime.
- x,z maybe drift slowly within 25. Requirement floating at about (12,0,14) and staying within 25. Could keep fixed x=12,z=14; no drift needed. "may drift slowly". Simpler fixed. But if fixed, height follows. Good.
- y = heightAt(x,z,t) + constant offset. Constant offset maybe 0.15? Hull center? If group origin at waterline? Need boat group y = height + 0.15. Hull mesh center y=0.1, so waterline. Good.
- pitch/roll follow slope sample front/back/beside. Need boat local axes. Boat length along X? We can orient boat maybe along X. Camera sees. Let's define boat forward along +X. Sample front (x+2,z), back (x-2,z), side (x,z+1), side2 (x,z-1). Compute slopeX = (hFront - hBack)/(4) maybe pitch around Z? If forward +X, pitch is rotation around Z? In Three, rotation around Z tilts X axis up/down. Roll around X (side-to-side along Z). Need set group.rotation order maybe 'YXZ'? We can set rotation.x = roll, rotation.z = pitch? But boat group's local axes. If forward +X, pitch around Z, roll around X. However group rotation order default XYZ; setting x and z okay. Need maybe yaw fixed. Could set group.rotation.set(roll, 0, pitch) with order 'ZXY'? Simpler group.rotation.x = roll; group.rotation.z = pitch. But rotation around X rolls around forward? Wait local X is forward, rotation around X is roll (side-to-side). Rotation around Z is pitch (nose up/down). Yes.
- slope: pitch = atan2(hFront - hBack, 4) maybe positive if front higher -> bow up. Rotation around Z positive rotates +X toward +Y? Rotation Z positive maps X to Y, so bow up. Good. roll: if side +Z higher than -Z, boat should roll? Rotation around X positive maps +Y to +Z? Actually right-hand around X: Y->Z, Z->-Y. If starboard side (+Z) higher, boat rolls? Need sign maybe `roll = atan2(hSidePos - hSideNeg, 2)`? If +Z water higher, boat should tilt so +Z side up? Rotation around X positive moves +Z down? Let's compute rotation X positive: vector +Z -> (0, -sin, cos) so +Z goes down. To raise +Z, negative rotation. So roll = -atan2(hPosZ - hNegZ, 2). But visual not critical. Use.
- Need maybe smooth? Every frame direct. Could add slight yaw drift? no.
- Boat meshes cast shadows. Set castShadow true for all. receiveShadow maybe.

Need island height JS function for palms and maybe boat? Need island geometry. Need deterministic noise. Use simple pseudo-noise functions. Could use sin/cos. Need island shape. Let's design `islandHeight(x,z)`:
```
function islandRadius(theta: number): number {
  return 23 + Math.sin(theta*3+0.7)*1.8 + Math.sin(theta*7+1.3)*0.9 + Math.cos(theta*11)*0.5;
}
function islandHeight(x,z) {
  const r = Math.hypot(x,z);
  const theta = Math.atan2(z,x);
  const R = islandRadius(theta);
  const t = Math.max(0, 1 - r/R);
  let h = 11.5 * Math.pow(t, 1.7);
  // add bumps
  h += (Math.sin(x*0.55+1.2)*Math.cos(z*0.47-0.8)*0.7 + Math.sin(x*1.3+z*0.9)*0.25) * Math.min(1, t*3);
  // maybe central peak
  h += 2.0 * Math.exp(-(x*x+z*z)/80);
  // ensure below water at edge
  if (r > R) h = -1.5 - (r-R)*0.2? But geometry only to R+? Need mesh extends to 28. Use h = -2.0 + ...? 
  return h;
}
```
Need island mesh across 56. For r>R, height should slope below water. Could set h = -2.5 - (r-R)*0.15? But at outer edge -? Water covers. Geometry 56x56, R~23, outer corners r~39. h negative. Good. But need no holes. Use grid 56x56 segments 128. At r>R, h = -2.0 - (r-R)*0.25 maybe. At r=28, -3.25. Fine.
At center h ~11.5+2=13.5, peak 5-15. Good. At r=10, t=0.56, h=11.5*0.37=4.3 + bumps; grass. Beach near h<1.2. Good.
Need vertex colors based height and slope. Compute normal? For color, use height and radial. Sand if h < 1.4; grass if h < 7; rock if >7 or steep. Need color variation. Use `THREE.Color` and set. For each vertex, color:
- if h < 0.2: underwater sand dark? maybe sand.
- h < 1.6: sand (0.82,0.72,0.48) with variation.
- h < 7: grass (0.18,0.45,0.16) mixed.
- h >=7: rock (0.35,0.33,0.28) maybe.
Need slope? Could compute approximate gradient and if steep rock. But vertex colors enough. Use deterministic noise for variation. Add color attribute. MeshStandardMaterial vertexColors true, roughness 0.95, metalness 0. Maybe flatShading? no. receiveShadow true, castShadow true. Geometry computeVertexNormals.

Need maybe island mesh at y=0? Geometry positions y = height. Mesh position 0. Good. It receives shadows.

Need ocean shader receives shadows? Custom ShaderMaterial won't receive shadows unless implement. Requirement only island receives shadows, boat casts. Ocean not required receive. Could skip. But boat shadow on water would be nice. Implementing shadow in ShaderMaterial complex. Not required. But "Its meshes cast shadows." Boat casts onto island maybe. Ocean no. Fine.

Need sun shadow camera covers island and boat. DirectionalLight target at (0,0,0). Position sunDir*100. Shadow camera left/right ±45, top/bottom ±45, near 1 far 250. But directional light shadow camera orientation covers area perpendicular to light. ±45 enough. Map 2048. Bias -0.0005, normalBias 0.02. Need maybe `sun.shadow.camera.updateProjectionMatrix()`.

Need renderer settings: antialias true, powerPreference high-performance, alpha false. setPixelRatio(Math.min(window.devicePixelRatio, 2)) maybe mid-range; 2 okay. Size. shadowMap.enabled true; type PCFSoftShadowMap. toneMapping ACESFilmicToneMapping; toneMappingExposure 1.0; outputColorSpace SRGBColorSpace. Maybe `renderer.useLegacyLights = false` not in newer? Avoid.

Need scene fog: `scene.fog = new THREE.FogExp2(0xbcd6e8, 0.0045)` or Fog linear? Requirement scene.fog blends far ocean. Use FogExp2. Need water shader uniform fog color/density match. Sky horizon color maybe same. Set fog color e.g. 0xbfd9e8. But with ACES tone mapping, colors. Use `new THREE.Color(0xbfd9e8)`. Note Color constructor with hex converts sRGB to linear? In r152 color management enabled, yes. Shader uniform color linear. Sky shader colors maybe use uniforms with Color. Good.

Need sky shader. Use ShaderMaterial with side BackSide, depthWrite false, fog false. Vertex:
```
varying vec3 vDir;
void main() {
 vDir = normalize(position);
 gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
}
```
But sphere at origin, camera inside. If sphere radius 600, camera at 35,12,35 inside. `vDir` local position normalized. Since sphere not moving. Good. But if camera not at origin, direction from camera to sky point differs; for gradient okay. Sun disk direction should be world direction from camera? Using local position normalized approximates direction from origin, not camera. Camera offset small relative radius 600, fine. Could compute world position and cameraPosition in fragment for accuracy. Vertex varying vWorldPos = (modelMatrix * vec4(position,1)).xyz; fragment dir = normalize(vWorldPos - cameraPosition). Better. Use `vWorldPosition`. Sphere centered origin. Good.
Fragment:
```
uniform vec3 uSunDir; uniform vec3 uHorizon; uniform vec3 uZenith; uniform vec3 uSunColor;
varying vec3 vWorldPosition;
void main() {
 vec3 dir = normalize(vWorldPosition - cameraPosition);
 float h = clamp(dir.y, 0.0, 1.0);
 vec3 sky = mix(uHorizon, uZenith, pow(h, 0.55));
 // below horizon maybe horizon
 float sunDot = max(dot(dir, uSunDir), 0.0);
 float disk = smoothstep(0.9993, 0.9998, sunDot);
 float glow = pow(sunDot, 180.0)*0.6 + pow(sunDot, 12.0)*0.12;
 vec3 col = sky + uSunColor*(disk*3.0 + glow);
 // maybe horizon haze
 gl_FragColor = vec4(col,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Need if using ShaderMaterial and include tonemapping, `toneMapping` function defined by renderer? ShaderMaterial gets `TONE_MAPPING` define? Three injects tonemapping_pars_fragment? For ShaderMaterial, WebGLProgram prepends tonemapping functions? I think ShaderMaterial fragment prefix includes `#include <tonemapping_pars_fragment>`? Actually WebGLProgram builds prefixFragment with `getToneMappingFunction` and `getTexelEncodingFunction`? In modern Three, for ShaderMaterial, prefix includes tone mapping functions? Let's recall. WebGLProgram.js: prefixFragment = [
  customExtensions,
  generatePrecision,
  '#define SHADER_TYPE ' + parameters.shaderType,
  '#define SHADER_NAME ' + parameters.shaderName,
  customDefines,
  parameters.useFog && parameters.fog ? '#define USE_FOG' : '',
  ...
  parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
  parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
  parameters.toneMapping !== NoToneMapping ? getToneMappingFunction('toneMapping', parameters.toneMapping) : '',
  parameters.dithering ? '#define DITHERING' : '',
  parameters.opaque ? '#define OPAQUE' : '',
  ShaderChunk['colorspace_pars_fragment'],
  getTexelEncodingFunction('linearToOutputTexel', parameters.outputColorSpace),
  ...
].join('\n');
```
Yes includes. So `#include <tonemapping_fragment>` works. `#include <colorspace_fragment>` works. Need `gl_FragColor` defined. Good.

Ocean ShaderMaterial fragment include tonemapping/colorspace. Need fog manual before tonemapping. Need `#include <common>`? Could avoid. Use built-in `saturate`? not. Write own clamp.

Need ocean vertex shader with waves. Need use `modelMatrix`? Since mesh at origin, local = world. But for correctness use `vec3 worldPosition = (modelMatrix * vec4(position,1.0)).xyz;` and compute waves based on worldPosition.xz. Then displaced local? If mesh at origin no issue. Could compute `vec3 pos = position; vec2 p = (modelMatrix * vec4(position,1.0)).xz;` but if mesh transformed, displacement local y. Mesh at origin. Use `position.xz`. Simpler. Need vWorldPos = (modelMatrix * vec4(displaced,1)).xyz. Since mesh at origin. Good.

Wave function GLSL:
```
uniform float uTime;
float waveHeight(vec2 p) {
  float h = 0.0;
  h += 0.46 * sin(dot(normalize(vec2(1.0,0.15)), p) * (6.2831853/24.0) + 0.0 - 1.05*uTime);
  h += 0.32 * sin(dot(normalize(vec2(0.65,0.76)), p) * (6.2831853/13.0) + 1.7 - 1.35*uTime);
  h += 0.20 * sin(dot(normalize(vec2(-0.45,0.89)), p) * (6.2831853/7.5) + 3.1 - 1.75*uTime);
  h += 0.08 * sin(dot(normalize(vec2(0.2,-0.98)), p) * (6.2831853/4.2) + 0.4 - 2.2*uTime);
  return h;
}
```
At least 3. Total amp 1.06 => crest-to-trough 2.12. Slight above 2. Requirement "about 0.5 to 2 units" maybe 2.12 okay. Could reduce to 0.42+0.30+0.18+0.07=0.97 => 1.94. Good. Use 0.42,0.30,0.18,0.07. Clearly visible. Wavelengths 24,13,7.5,4.2. Speeds. Need JS exact same. Use constants arrays. To avoid mismatch, define JS `WAVES` array and generate GLSL string? Since one file can build shader string using JS constants. That ensures match. We can define:
```
type Wave = { dirX:number; dirZ:number; wavelength:number; speed:number; amplitude:number; phase:number };
const WAVES: Wave[] = [...]
```
Normalize dirs in JS. For GLSL, generate code string with numbers. Use `waveGLSL` function? In shader string template, embed constants. Need avoid floating precision differences? JS double vs GLSL float; minor. Fine. Use `toFixed(8)`.

`heightAt(x,z,t)` loops WAVES: `h += w.amplitude * Math.sin((w.dirX*x + w.dirZ*z) * (Math.PI*2/w.wavelength) + w.phase - w.speed*t)`. Shader same. Need directions normalized. Use `dirX`, `dirZ`.

For normals in vertex, derivative:
```
vec2 grad = vec2(0.0);
for each wave:
 float phase = dot(dir,p)*k + phase0 - speed*t;
 float c = cos(phase);
 grad += dir * (amp*k*c);
h += amp*sin(phase);
```
GLSL loop over constant array? Could unroll manually via generated string. Simpler generate GLSL function with lines. Use template string with `WAVES.map`. Need `const`? We can generate:
```
float waveHeight(vec2 p, out vec2 grad) { ... }
```
But GLSL ES 1.0? ShaderMaterial uses GLSL1 by default. `out` parameters supported? GLSL ES 1.00 supports out parameters in functions? Yes. But maybe use two functions: `float waveHeight(vec2 p)` and `vec2 waveGrad(vec2 p)` duplicating. Or one function with out. Use `void wave(vec2 p, out float h, out vec2 g)`. Should compile. Or compute in main with generated lines. Simpler:
```
float waveHeight(vec2 p) { float h=0.0; ...; return h; }
vec2 waveGradient(vec2 p) { vec2 g=vec2(0.0); ...; return g; }
```
Generated.

Need `uTime` in vertex. `uniform float uTime;`. Need `varying float vWaveHeight; varying vec3 vWorldPos; varying vec3 vNormal;`.
Vertex:
```
vec3 pos = position;
float h = waveHeight(pos.xz);
vec2 g = waveGradient(pos.xz);
pos.y += h;
vWaveHeight = h;
vNormal = normalize(vec3(-g.x, 1.0, -g.y));
vec4 world = modelMatrix * vec4(pos,1.0);
vWorldPos = world.xyz;
gl_Position = projectionMatrix * viewMatrix * world;
```
Need `viewMatrix` available. Yes.

Fragment:
```
uniform vec3 uDeepColor; uShallowColor; uSkyHorizon; uSkyZenith; uSunColor; uSunDir; uFogColor; uniform float uFogDensity; uniform float uTime;
varying...
void main() {
 vec3 N = normalize(vNormal);
 // micro normal
 float ripple = sin(vWorldPos.x*2.3 + uTime*1.7)*cos(vWorldPos.z*2.1 - uTime*1.3);
 N = normalize(N + vec3(ripple*0.03, 0.0, ripple*0.02)); // maybe
 vec3 V = normalize(cameraPosition - vWorldPos);
 float fresnel = pow(1.0 - clamp(dot(N,V),0.0,1.0), 5.0);
 fresnel = mix(0.02, 1.0, fresnel);
 vec3 R = reflect(-V, N);
 float skyY = clamp(R.y,0.0,1.0);
 vec3 skyRef = mix(uSkyHorizon, uSkyZenith, pow(skyY,0.55));
 // sun specular
 vec3 H = normalize(uSunDir + V); // half vector? For spec use reflect
 float spec = pow(max(dot(R, uSunDir),0.0), 350.0) * 2.5;
 float broad = pow(max(dot(R,uSunDir),0.0), 40.0)*0.25;
 // water color
 float dist = length(vWorldPos.xz);
 float shallow = 1.0 - smoothstep(18.0, 42.0, dist); // near island
 vec3 water = mix(uDeepColor, uShallowColor, shallow*0.65);
 // add wave height tint
 water += vec3(0.02,0.08,0.06) * smoothstep(-0.2,0.8,vWaveHeight);
 // foam
 float crest = smoothstep(0.55, 0.95, vWaveHeight);
 float shoreFoam = (1.0 - smoothstep(20.0, 30.0, dist)) * smoothstep(0.0,0.6,vWaveHeight) * 0.5;
 float foam = clamp(crest*0.55 + shoreFoam,0.0,1.0);
 vec3 color = mix(water, skyRef, fresnel*0.75);
 color += uSunColor * (spec + broad);
 color = mix(color, vec3(0.9,0.95,0.95), foam*0.65);
 // fog
 float fogDist = length(cameraPosition - vWorldPos);
 float fogFactor = 1.0 - exp(-uFogDensity*uFogDensity*fogDist*fogDist);
 color = mix(color, uFogColor, clamp(fogFactor,0.0,1.0));
 gl_FragColor = vec4(color,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Need `cameraPosition` built-in in ShaderMaterial? Yes. `uSunDir` normalized direction from surface to sun. `reflect(-V,N)` gives reflection of view? For specular, reflect(-V,N) is direction from surface to reflected view? Actually reflect(I,N) with I = -V (incident from camera to surface) yields outgoing reflection direction. Dot with sunDir. Good. `R` also sky reflection. Good.

Need ensure water not too dark. Deep color e.g. 0x0a3550, shallow 0x1f8f8a. But Color uniforms linear. Use new THREE.Color(0x0b3b52). With ACES maybe. Could set. Sky horizon 0xbfd9e8, zenith 0x2f6fb0. Sun color 0xfff2d0. Fog 0xbfd9e8.

Need ocean plane 400x400 at origin. But island covers center. Plane segments 256x256 = 65k vertices, okay. 400 size, segment 1.56 units. Waves wavelength 4.2 may alias but okay. Could use 256. Requirement <=256. Good.

Need sky dome radius maybe 700. Camera far 1000. `camera = new PerspectiveCamera(55, aspect, 0.1, 1200);` exact position. LookAt. Need no OrbitControls. Good.

Need renderer append. Set `document.body.appendChild(renderer.domElement);` style? No other HTML. Could set canvas display block. CSS via JS? `renderer.domElement.style.display='block';` okay. No external.

Need window resize. `window.addEventListener('resize', onResize);` update camera aspect, renderer size, pixel ratio maybe. Good.

Need animation loop with delta/elapsed. Use `renderer.setAnimationLoop((time) => { ... })` time in ms? Three setAnimationLoop callback receives time in ms? It passes DOMHighResTimeStamp. Use `const t = time * 0.001;` But wave time should accumulate? If use absolute performance time, okay. Need time() returns wave time shader uses right now. We can set `waveTime = time * 0.001` each frame. But if tab? Fine. Could use clock delta accumulate to avoid jumps? Requirement motion delta/elapsed. Use `const elapsed = time * 0.001;` and `waveTime = elapsed`. But time starts at page load. Fine. For boat and leaves use same. Need `__ocean.time()` returns current waveTime. If called before first frame, 0. Good.

Need first frame ready. In animation loop after render, if !ready set __ready true. But requirement after first frame rendered. Set after renderer.render. Need maybe use `let firstFrame = true;` in loop. Good.

Need expose:
```
(window as any).__scene = scene;
...
(window as any).__ocean = { heightAt, time: () => waveTime };
(window as any).__boat = boat;
(window as any).__leaves = leaves;
(window as any).__island = island;
(window as any).__sun = sun;
```
Need `__boat` Group. `__island` Mesh or Group. Use island mesh. `__leaves` InstancedMesh. `__sun` DirectionalLight.

Need ensure boat stays within 25 of origin. Fixed (12,14) distance 18.4. Good.

Need boat height follows water. Group y = heightAt(12,14,t)+0.18. But boat group origin maybe hull center. Need pitch/roll. Use sample. Need maybe group position x,z fixed. Could add slight drift? Not needed. But "may drift slowly" optional. Keep fixed for stability. However boat should stay within 25. Good.

Need boat pitch/roll follow slope. Use `const hF = heightAt(x+2.2,z,t); hB = heightAt(x-2.2,z,t); hL = heightAt(x,z+1.1,t); hR = heightAt(x,z-1.1,t);`
`const pitch = Math.atan2(hF - hB, 4.4);`
`const roll = -Math.atan2(hL - hR, 2.2);` Need sign maybe. Set `boat.rotation.set(roll, 0, pitch);` But rotation order default XYZ; with x roll and z pitch. Fine. Maybe add slight yaw? no.
Need boat y = height + 0.2. But if group origin at hull center and hull sphere center y=0.1, waterline. Good.

Need boat meshes cast shadows. Set traverse. Also receiveShadow maybe. Sail material side DoubleSide. Need hull material MeshStandardMaterial color white/blue? Let's design:
- hull: SphereGeometry(1, 32, 16) scaled (2.3,0.8,1.15), position (0,0.15,0), material color 0xf2f0e8? Maybe white hull with blue stripe? Could add second mesh? At least 3. Use hull white, deck wood, cabin white, mast brown, sail cream. Good.
- deck: BoxGeometry(3.4,0.12,1.5) at y=0.55, material wood 0x8a5a2b.
- cabin: BoxGeometry(1.1,0.7,1.0) at (-0.5,0.95,0), material 0xf4f1e8, maybe roof? Could add roof box? At least 3. Add roof maybe.
- mast: CylinderGeometry(0.06,0.08,3.4,8) at (0.5,2.2,0), material 0x6b4a2f.
- sail: CircleGeometry(1.5,3) maybe triangle. Need orient vertical. CircleGeometry lies in XY plane, normal +Z. We want sail in X-Y plane? Boat forward X, mast vertical Y, sail plane maybe X-Y (normal Z). CircleGeometry in XY plane, good. Position at (0.5,2.4,0.02)? Triangle vertices? CircleGeometry with 3 segments creates triangle with one vertex at angle 0? It will be in XY. Scale maybe (1.0,1.4,1). Need position. But triangle may look like sail. Use material 0xfff7e0, side DoubleSide, roughness. Cast shadow. Maybe rotate z? CircleGeometry triangle points? Fine.
Could add boom? no.
Need group cast shadows. Set each mesh castShadow = true; receiveShadow = true maybe.

Need island palms positions and heights. Need ensure trunks not floating due island height. Use islandHeight. Need choose positions and compute. Need palm count 6. Leaves per palm 7 => 42. Good.

Need trunk curved. Use CatmullRomCurve3 and TubeGeometry. For each palm:
```
const base = new THREE.Vector3(x, islandHeight(x,z)+0.05, z);
const height = 4.8 + ...
const leanX = ...
const points = [
 base.clone(),
 base.clone().add(new Vector3(leanX*0.2, height*0.35, leanZ*0.2)),
 base.clone().add(new Vector3(leanX*0.7, height*0.7, leanZ*0.7)),
 base.clone().add(new Vector3(leanX, height, leanZ))
];
const curve = new THREE.CatmullRomCurve3(points);
const trunkGeo = new THREE.TubeGeometry(curve, 16, 0.16, 6, false);
const trunk = new THREE.Mesh(trunkGeo, trunkMat);
trunk.castShadow = true; trunk.receiveShadow = true;
island.add(trunk)? 
```
If add trunks to island group? Island is Mesh. Can't add children to Mesh? Object3D can have children, Mesh extends Object3D, yes can add. But island exposed as Mesh; adding palms as children means island group? Requirement island Mesh or Group. If island mesh has children, okay. But if island mesh receives shadows. Could create `islandGroup = new THREE.Group(); islandGroup.add(islandMesh);` and expose group. But requirement island Mesh or Group. Use Group with mesh and palms? But "Expose the island (Mesh or Group) as __island; it receives shadows." Group doesn't receive shadows, mesh does. Fine. But if group, __island.receiveShadow? Not needed. Could expose islandMesh and add palms to scene separately. Simpler: create islandMesh, scene.add(islandMesh); create palms group, scene.add(palmsGroup). Expose islandMesh. Palms not part of island but okay. Requirement island centered origin. Fine. Leaves instanced mesh added to scene. Trunks maybe group.

Need leaves positions relative to crown. For each palm, crown = top point. For each leaf j:
- angle = j / leavesPerPalm * 2π + palmIndex*0.7
- tilt = -0.25 - (j%3)*0.12? Need local +Z. Use quaternion.
- scale length = 2.6 + random*1.2; width scale maybe 1.0; y scale 1.
- base position = crown + small offset (0,0,0). Maybe leaves originate at crown. Need leaf geometry origin at base (z=0) so position at crown. Good.
- Need leaf geometry along +Z, width X, droop Y. Scale x maybe 1.2, y 1, z length. If geometry width 0.35, scale x 1.0 gives width .35; length scale 3 gives 3. Good. Palm fronds 3 units. Crown at height 5. Leaves extend 3. Good.
- Store base position, quaternion, scale, phase.
Need leaf geometry custom. Let's write function createLeafGeometry():
```
const segments=8;
const positions:number[] = [];
const indices:number[] = [];
for (let i=0;i<=segments;i++){
 const t=i/segments;
 const z=t;
 const w=Math.sin(Math.PI*t)*0.16 + 0.01; // width half?
 const y=-0.18*t*t;
 positions.push(-w, y, z, w, y, z);
}
for i<segments: indices push...
```
Need leaf plane with two vertices per segment. Triangles. At t=0 width 0.01, tip 0.01. Good. Normals computeVertexNormals. Material DoubleSide. Could add slight central ridge? Not necessary. Maybe use 3 vertices per segment for fold? But simple. Need leaves visible. Use MeshStandardMaterial color 0x2f7d32, roughness 0.8, side DoubleSide. Maybe `alphaTest` no texture. Good.

Need update instance matrices every frame. Precompute arrays:
```
interface LeafBase { position: THREE.Vector3; quaternion: THREE.Quaternion; scale: THREE.Vector3; phase: number; }
const leafBases: LeafBase[] = [];
...
const dummy = new THREE.Object3D();
function updateLeaves(t:number) {
 for i...
  const sway = Math.sin(t*1.4 + phase)*0.09;
  const sway2 = Math.cos(t*1.1 + phase*1.7)*0.05;
  dummy.position.copy(base.position);
  dummy.position.x += sway*0.15; ...
  dummy.quaternion.copy(base.quaternion);
  dummy.quaternion.multiply(qTmp.setFromEuler(...))? 
```
Need avoid allocations. Could use temp quaternion `windQuat.setFromEuler(euler.set(sway2, sway, 0, 'YXZ'))`; then `dummy.quaternion.copy(base.quaternion).multiply(windQuat);` But multiplying local rotation. Good. `dummy.scale.copy(base.scale); dummy.updateMatrix(); leaves.setMatrixAt(i,dummy.matrix);`
At end `leaves.instanceMatrix.needsUpdate = true;`.
Need leaves count = palms*leavesPerPalm. Set `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` maybe. `leaves.frustumCulled = false`? Since instance matrices update and bounding sphere maybe not. Set false to avoid disappearing. Good.
Need leaves castShadow true, receiveShadow true maybe. `leaves.castShadow = true;`.

Need `instanceMatrix.needsUpdate = true` every frame. Yes.

Need island geometry vertex colors. Need color attribute. Use `new THREE.BufferAttribute(colors,3)`. Material vertexColors. Need `geometry.setAttribute('color', ...)`. Need compute normals. Need maybe `geometry.computeBoundingSphere()`.

Need island height function used for palms. Need be careful with `islandHeight` for r>R returns negative. For positions choose within R. Need deterministic.

Let's design islandHeight robust:
```
const ISLAND_RADIUS = 24;
function islandRadiusAt(theta:number): number {
  return 23.5 + Math.sin(theta*3.0+0.8)*1.6 + Math.sin(theta*7.0-0.4)*0.8 + Math.cos(theta*11.0+1.7)*0.45;
}
function islandHeight(x:number,z:number): number {
  const r = Math.hypot(x,z);
  const theta = Math.atan2(z,x);
  const R = islandRadiusAt(theta);
  if (r >= R) {
    return -2.2 - (r - R)*0.22;
  }
  const t = 1.0 - r/R;
  let h = 11.0 * Math.pow(t, 1.65);
  h += 1.8 * Math.exp(-(x*x+z*z)/70.0);
  const detail = (Math.sin(x*0.55+1.2)*Math.cos(z*0.48-0.7)*0.55 + Math.sin(x*1.25+z*0.85+2.1)*0.18) * Math.min(1.0, t*4.0);
  h += detail;
  // beach flatten? 
  return h;
}
```
At center h=11+1.8=12.8 plus detail maybe. Peak 5-15. At r=20 t=0.15 h=11*0.045=0.5 + detail; beach. At r=23 t=0.02 h=0.02. Good. At r=10 t=0.58 h=11*0.41=4.5. Good.
Need island across 48 (R 23.5 plus variation up to 26? 23.5+1.6+0.8+0.45=26.35 => diameter 52.7, slightly >50. Requirement about 30-50. Adjust base 22.5, variations total 2.85 => max 25.35 diameter 50.7. Use base 22.0, variations 1.4+0.7+0.4=2.5 => max 24.5 diameter 49. Good. Min 19.5 diameter 39. Good. Use R=22.0 + sin*1.4 + sin*0.7 + cos*0.4. Across ~39-49. Good.
Peak 11+1.8=12.8. Good.

Need geometry size 56? If R max 24.5, geometry 56 covers. Use PlaneGeometry(56,56,160,160) rotated. 160x160 = 25k vertices, okay. But island mesh 56 across, ocean 400. Good. Segments 160. Could use 128. Fine. Need vertex colors. For each vertex after rotate, x,z. y=islandHeight. But at outer corners r~39, h=-2.2-(39-22)*0.22=-5.9. Underwater. Good. Geometry extends below. Ocean at y waves ±1, island underwater hidden. Good.
Need maybe island edge at waterline. Fine.

Need color based on h and slope. Compute approximate slope using finite difference:
```
const eps=0.5;
const hx = islandHeight(x+eps,z)-islandHeight(x-eps,z);
const hz = islandHeight(x,z+eps)-islandHeight(x,z-eps);
const slope = Math.hypot(hx,hz)/(2*eps);
```
Color:
```
let c: THREE.Color;
if (h < 1.6) c = sand.clone().lerp(wetSand, smoothstep...);
else if (h < 7.5 && slope < 1.2) c = grass...
else c = rock...
```
Need variation. Use deterministic `noise = Math.sin(x*12.9898+z*78.233)*43758.5453; frac`. Could use simple `0.5+0.5*Math.sin(x*3.1+z*2.7)`. Add.
Need vertex colors in linear? `THREE.Color` setHex converts. Use `color.setHex` and multiplyScalar. When writing to buffer, values linear? Color components are linear after setHex? In Three r152 with ColorManagement, `setHex` converts sRGB to linear working color space. Buffer color attribute expected linear. Good. Use color.
Need maybe `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));` colors array length vertices*3. Good.

Need sun. `const sunDir = new THREE.Vector3(-0.55, 0.62, -0.35).normalize();` DirectionalLight position = sunDir * 120. `sun.target.position.set(0,0,0); scene.add(sun.target);` Need target added. Shadow camera. `sun.castShadow = true;` `sun.shadow.mapSize.set(2048,2048);` `sun.shadow.camera.left=-45; right=45; top=45; bottom=-45; near=1; far=260;` `sun.shadow.bias=-0.0004; normalBias=0.02;` `sun.shadow.camera.updateProjectionMatrix();`
Need `sun.intensity` maybe 3.0? With physically correct? In r155 lights use physical units? DirectionalLight intensity 3 okay. Hemisphere 0.6. Ambient? Add HemisphereLight(skyColor, groundColor, 0.8). Maybe ambient 0.2. Need fill. Use `scene.add(new THREE.HemisphereLight(0xbfd9ff, 0x4a5a3a, 1.2));` With ACES. Maybe sun intensity 3.5. Need not overblown. Use 3.0. Renderer toneMappingExposure 1.0.

Need sky sun disk matching. `uSunDir` = sunDir. Sky horizon color maybe fog. Zenith. Need sun visible. SunDir y 0.62 normalized? Vector length sqrt(.3025+.3844+.1225)=sqrt(.8094)=0.8997; normalized y=.689, elevation 43.5°. Good. x=-.611,z=-.389. Camera view direction to origin (-.707,-.2,-.707); sun direction has negative x,z and positive y. It will be above island, visible. Good.

Need ocean fog density. Scene fog `FogExp2(0xbfd9e8, 0.0035)`. At distance 400, factor 1-exp(-(0.0035*400)^2)=1-exp(-1.96)=0.86. Good. At 100, 0.12. Fine. Water shader uFogDensity same. Sky no fog. Horizon color match.

Need maybe renderer clear color? Sky covers. Set `renderer.setClearColor(0xbfd9e8,1)`.

Need shadows on island. Island receiveShadow true, castShadow true. Palms cast. Boat cast. Sun shadow. Need ocean not receive. Fine.

Need camera lookAt exactly. `camera.position.set(35,12,35); camera.lookAt(0,2,0);` Need maybe update projection. Good.

Need boat group position initial. `boat.position.set(12,0,14);` In animate set y. Need boat within 25. Good.

Need ocean time. `let waveTime = 0;` In animate:
```
const now = time * 0.001;
waveTime = now;
oceanUniforms.uTime.value = waveTime;
...
```
But if using `time` from setAnimationLoop, first call maybe 0? fine. Need time() returns waveTime. If test calls heightAt with time() after frame, matches. Good.

Need water shader uses uTime. Good.

Need maybe use `renderer.setAnimationLoop(animate);` callback type `(time: number) => void`. In TS, setAnimationLoop callback `XRFrameRequestCallback | null`? Actually `setAnimationLoop(callback: XRFrameRequestCallback | null): void;` XRFrameRequestCallback `(time: number, frame: XRFrame) => void`. If we pass `(time: number) => {}` okay fewer params. But strict? Function parameter bivariance? A function with fewer params assignable. Good. Could type `const animate = (time: number): void => { ... }`. Fine.

Need first frame ready. Use `let firstFrame = true;` inside animate after render:
```
renderer.render(scene,camera);
if (!ready) { (window as any).__ready = true; ready = true; }
```
Need `__ready` set after first frame. Good.

Need maybe handle WebGL context? no.

Need TypeScript strict issues:
- `window as any` okay.
- `THREE.ShaderMaterial` uniforms type. Use `const oceanUniforms = { uTime: { value: 0 }, ... }`; ShaderMaterial accepts. Type inference okay.
- `new THREE.Color(0x...)` okay.
- `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` colors number[].
- `const positions: number[] = [];` etc.
- `const indices: number[] = [];`
- `new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(positions,3));` etc.
- `geometry.setIndex(indices);` accepts number[].
- `geometry.computeVertexNormals();`
- `const leafGeometry = createLeafGeometry();`
- `const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafBases.length);` count >0.
- `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` exists.
- `leaves.frustumCulled = false;`
- `const dummy = new THREE.Object3D();` and temp.
- `dummy.quaternion.copy(base.quaternion).multiply(windQuat);` okay.
- `dummy.updateMatrix(); leaves.setMatrixAt(i, dummy.matrix);`
- `leaves.instanceMatrix.needsUpdate = true;`
- Need initialize matrices before first render? In animate first frame updateLeaves called before render. Good. But if test before first frame? no.
- `const leafBases: LeafBase[] = [];` interface.
- Need use `Math.PI * 2`.
- `const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, angle, 0, 'YXZ'));` Euler order type string accepted? `Euler` constructor order?: EulerOrder. String literal 'YXZ' okay. But `new THREE.Euler(tilt, angle, 0, 'YXZ')` type okay.
- For leaf base quaternion, maybe use `new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, angle, 0, 'YXZ'))`. Good.
- Need `const scale = new THREE.Vector3(1.0 + ..., 1.0, length);` But geometry width 0.16, length 1. Scale z length. Good.
- Need leaf position at crown. Add small random offset.
- Need `palmTops` array of Vector3. Use for leaves.
- Need trunk material maybe MeshStandardMaterial. `const trunkMaterial = new THREE.MeshStandardMaterial({ color: 0x6b4a2f, roughness: 0.9 });`
- Need `const palmGroup = new THREE.Group(); scene.add(palmGroup);` Add trunks. Leaves separate scene.
- Need `islandMesh.receiveShadow = true; islandMesh.castShadow = true; scene.add(islandMesh);`
- Need `__island = islandMesh`.
- Need `__leaves = leaves`.
- Need `__boat = boat`.
- Need `__sun = sun`.
- Need `__ocean` object with heightAt and time. `heightAt` function uses WAVES. Need `time: () => waveTime`. Type okay.
- Need `__scene`, etc.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` In newer Three, `outputColorSpace` exists. `THREE.SRGBColorSpace`. Good.
- `renderer.toneMapping = THREE.ACESFilmicToneMapping;` `THREE.ACESFilmicToneMapping` exists.
- `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`
- `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));`
- `renderer.setSize(window.innerWidth, window.innerHeight);`
- `document.body.appendChild(renderer.domElement);`
- `renderer.domElement.style.display = 'block';` okay.

Need ocean ShaderMaterial with `side: THREE.DoubleSide`? Plane from above only. Use FrontSide. Geometry rotated -PI/2, normal? PlaneGeometry normal +Z, rotateX(-90) maps +Z to +Y? Rotation X -90: z axis -> y? Matrix: y' = y cos - z sin = z? For -90, cos0, sin -1: y' = y*0 - z*(-1)=z; z' = y*(-1)+z*0=-y. Normal +Z -> y'=1, z'=0 => +Y. Good. Front side visible from above. Good.
- Need ocean plane at y=0. `ocean.position.y=0;` no rotation because geometry rotated. Good.
- Need `ocean.receiveShadow` false. `ocean.castShadow=false`.
- Need `ocean.frustumCulled = false`? Large plane, camera inside, bounding sphere maybe. It covers. Could set false to avoid culling? Plane 400, camera at 35, inside; bounding sphere radius 282, camera inside, not culled. Fine.
- Need `ocean.renderOrder`? no.

Need sky sphere. `const skyGeo = new THREE.SphereGeometry(700, 32, 16);` `const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite:false, uniforms..., vertexShader, fragmentShader });` `const sky = new THREE.Mesh(skyGeo, skyMat); sky.frustumCulled=false; scene.add(sky);` Need sky render behind. Since depthWrite false and side BackSide, it will render. But if depthTest true, sky at far, ocean/island closer, depth test passes only where no geometry. Good. Render order maybe sky first? If depthWrite false, order doesn't matter much. Set `sky.renderOrder = -1;` maybe. But with depthTest, if sky rendered after, it will fail where geometry depth exists. Fine. If before, writes no depth. Good.
Need sky material `fog: false`? ShaderMaterial has fog property? `fog: false` accepted? ShaderMaterial parameters include fog? I think yes. But not necessary. Use `depthWrite: false, side: THREE.BackSide`.
Need `uSunDir` uniform. `uSunColor` maybe new Color(0xfff1cf). `uHorizon`, `uZenith`.
Need sky fragment include tonemapping/colorspace. Good.

Need maybe ocean shader uses `uSkyHorizon` and `uSkyZenith` same colors. Use Color objects. For uniforms, if same Color object? Use new Color each. Fine.

Need water normal from waves. Vertex normal computed. But vNormal interpolation across large triangles; okay. Need maybe normal in world. Since mesh no rotation, local normal = world. Good.

Need `vWorldPos` in vertex. `vec4 worldPosition = modelMatrix * vec4(displaced, 1.0);` `vWorldPos = worldPosition.xyz;` `gl_Position = projectionMatrix * viewMatrix * worldPosition;` In ShaderMaterial, `viewMatrix` built-in. Good. Could use `modelViewMatrix * vec4(displaced,1)` but need world. Use viewMatrix. Good.

Need ocean fragment uses `cameraPosition` built-in. Good.

Need `#include <tonemapping_fragment>` and `<colorspace_fragment>` in ShaderMaterial. Need ensure `gl_FragColor` not `pc_fragColor`. In GLSL1, gl_FragColor. Three ShaderMaterial default GLSL1. Good. If WebGL2, Three prepends compatibility? It uses GLSL3 only if glslVersion set. Default GLSL1. Good.

Need possible issue: `#include <colorspace_fragment>` in ShaderMaterial uses `linearToOutputTexel` function defined in prefix. Good. `#include <tonemapping_fragment>` uses `toneMapping` function. Good.

Need maybe `ShaderMaterial` with `toneMapped` default true. Good.

Need `uFogDensity` and `uFogColor`. Good.

Need water color maybe not too dark. Use:
```
uDeepColor: { value: new THREE.Color(0x073b52) },
uShallowColor: { value: new THREE.Color(0x1f8f86) },
uSkyHorizon: { value: new THREE.Color(0xbfd9e8) },
uSkyZenith: { value: new THREE.Color(0x2f6fb0) },
uSunColor: { value: new THREE.Color(0xfff1cf) },
uSunDir: { value: sunDir.clone() },
uFogColor: { value: new THREE.Color(0xbfd9e8) },
uFogDensity: { value: 0.0035 },
```
Need sunDir defined before ocean? We can define sunDir early. Order: renderer, scene, camera, sunDir, lights, sky, ocean, island, palms, boat. Fine.

Need maybe water shader `uTime` value. Good.

Need `heightAt` uses WAVES. Need define WAVES before ocean shader. Use normalized dirs. Let's define:
```
interface WaveDef { dirX: number; dirZ: number; wavelength: number; speed: number; amplitude: number; phase: number; }
const RAW_WAVES = [
 { dirX: 1.0, dirZ: 0.18, wavelength: 24.0, speed: 1.05, amplitude: 0.42, phase: 0.0 },
 ...
];
const WAVES = RAW_WAVES.map(w => { const len=Math.hypot(w.dirX,w.dirZ); return {...w, dirX:w.dirX/len, dirZ:w.dirZ/len}; });
```
Need type inference. `const WAVES: WaveDef[] = RAW_WAVES.map(...)`; raw array type maybe. Use explicit.
Need GLSL generation:
```
const waveGLSL = WAVES.map((w, i) => {
 const k = (Math.PI*2/w.wavelength).toFixed(8);
 return `  h += ${w.amplitude.toFixed(6)} * sin(dot(vec2(${w.dirX.toFixed(8)}, ${w.dirZ.toFixed(8)}), p) * ${k} + ${w.phase.toFixed(6)} - ${w.speed.toFixed(6)} * uTime);`;
}).join('\n');
```
But `uTime` used in function. Need `waveHeight` and `waveGradient`.
```
const waveHeightGLSL = `
float waveHeight(vec2 p) {
  float h = 0.0;
${...}
  return h;
}
`;
```
Gradient:
```
vec2 waveGradient(vec2 p) {
  vec2 g = vec2(0.0);
  ...
  float c = cos(...);
  g += vec2(dirX,dirZ) * (amp*k*c);
  return g;
}
```
Need phase expression repeated. Generate.
Need avoid `uTime` in JS? no.
Need `heightAt`:
```
function heightAt(x:number,z:number,t:number): number {
 let h=0;
 for (const w of WAVES) {
  const k = Math.PI*2/w.wavelength;
  h += w.amplitude * Math.sin((w.dirX*x + w.dirZ*z)*k + w.phase - w.speed*t);
 }
 return h;
}
```
Matches shader. Good.

Need maybe time() returns waveTime. Good.

Need ocean vertex shader string with `${waveHeightGLSL}` etc. Need ensure no TypeScript template issues. Use backticks. Good.

Need sky shader. Need maybe use `cameraPosition` in fragment. In ShaderMaterial, `cameraPosition` built-in. Good.
Sky vertex:
```
varying vec3 vWorldPosition;
void main() {
 vec4 worldPosition = modelMatrix * vec4(position, 1.0);
 vWorldPosition = worldPosition.xyz;
 gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
```
Since sphere at origin. Good.
Fragment:
```
uniform vec3 uSunDir; ...
varying vec3 vWorldPosition;
void main() {
 vec3 dir = normalize(vWorldPosition - cameraPosition);
 float h = clamp(dir.y, 0.0, 1.0);
 vec3 sky = mix(uHorizon, uZenith, pow(h, 0.55));
 float sunDot = max(dot(dir, uSunDir), 0.0);
 float disk = smoothstep(0.9992, 0.9998, sunDot);
 float glow = pow(sunDot, 220.0) * 0.8 + pow(sunDot, 18.0) * 0.12;
 vec3 color = sky + uSunColor * (disk * 4.0 + glow);
 gl_FragColor = vec4(color, 1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Need if dir.y negative, h=0, sky horizon. Below horizon not visible due ocean. Good.
Need sun disk visible. `smoothstep(0.9992,0.9998,sunDot)` angular radius ~2.3°? dot threshold 0.9992 => angle 2.3°, quite large. Sun should be small. Use 0.9997 to 0.99995 => angle 1.4° to 0.57°. Good. But with sphere 32 segments, fragment per pixel, fine. Use `smoothstep(0.9996, 0.99995, sunDot)`. Disk 4.0. Good.
Need maybe sun not visible due tone mapping? fine.

Need island material. `new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });` Need `flatShading: false`. Good.
Need geometry positions. Use PlaneGeometry(56,56,160,160); rotateX(-PI/2). Then iterate position attribute:
```
const posAttr = islandGeo.getAttribute('position') as THREE.BufferAttribute;
for (let i=0; i<posAttr.count; i++) {
 const x = posAttr.getX(i);
 const z = posAttr.getZ(i);
 const y = islandHeight(x,z);
 posAttr.setY(i,y);
 ...
}
posAttr.needsUpdate = true;
islandGeo.computeVertexNormals();
```
Need `getAttribute` returns BufferAttribute | InterleavedBufferAttribute. Cast. `posAttr.setY` exists. Good.
Need colors array length count*3. Use `const colors = new Float32Array(posAttr.count*3);` or number[]. Use `const colors: number[] = [];` push. Fine.
Need color variation. Define colors:
```
const sand = new THREE.Color(0xd9c08a);
const wetSand = new THREE.Color(0x9b7a4f);
const grass = new THREE.Color(0x3f7a2e);
const grassDark = new THREE.Color(0x244b1d);
const rock = new THREE.Color(0x6b665c);
const c = new THREE.Color();
...
if (h < 1.5) { c.copy(wetSand).lerp(sand, THREE.MathUtils.smoothstep(h, -0.5, 1.5)); }
else if (h < 7.0 && slope < 1.4) { c.copy(grassDark).lerp(grass, ...); }
else { c.copy(rock); }
const variation = 0.85 + 0.15 * (0.5+0.5*Math.sin(x*3.7+z*5.1));
c.multiplyScalar(variation);
colors.push(c.r,c.g,c.b);
```
Need `THREE.MathUtils.smoothstep(x, min, max)` exists. Yes. But if h negative, smoothstep clamps. Good.
Need slope computed. For outer underwater h negative, sand/wet. Fine.
Need maybe rock if slope > 1.4 even h<7. Use condition:
```
if (h < 1.4) sand...
else if (h < 7.5 && slope < 1.1) grass...
else rock...
```
At beach h 1.4-? grass. Good.
Need color attribute. `islandGeo.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));`
Need `islandGeo.computeVertexNormals();`
Need `islandGeo.computeBoundingSphere();` maybe.

Need island mesh cast/receive. `islandMesh.castShadow = true; islandMesh.receiveShadow = true;`
Need maybe `islandMesh.matrixAutoUpdate` no.

Need palm placement. Need choose positions with height > 1.5 maybe. Let's calculate approximate heights. Use positions:
(-8,-6): r=10, R~? theta atan2(-6,-8)=-2.498? R=22+1.4 sin(3*-2.498+0.8=-6.694)=1.4*0.405? sin -6.694 = -0.405? Actually -6.694+2π=-0.411, sin=-0.4 => -0.56; second sin(7*-2.498-0.4=-17.886) mod 2π? -17.886+6π=0.964, sin .822*0.7=.575; cos(11*-2.498+1.7=-25.778) mod 2π? -25.778+8π=-0.645, cos .8*0.4=.32. R=22.335. t=1-10/22.3=.551. h=11*.551^1.65. .551^1.65 = exp(1.65*-0.596)=exp(-.983)=.374 =>4.11 + central exp(-100/70)=.24*1.8=.43 + detail maybe. ~4.5. Good.
(7,-9): r=11.4, h ~3.8.
(12,4): r=12.65, h~3.2.
(-13,8): r=15.26, h~2.0 maybe.
(2,14): r=14.14, h~2.4.
(-4,-15): r=15.52, h~1.8. Need >1.5. Good. Maybe some near beach. Fine.
Need 6 palms. Leaves 7 each =42. Good.
Need trunk height maybe 4.5-6.0. Crown y = base.y + height. Leaves at crown. Good.
Need trunk curve points. Use deterministic random function. Could use `const rand = mulberry32(12345);` for variation. Need no external. Implement:
```
function mulberry32(a:number) { return function() { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
```
Strict okay. Use for palm variation. But deterministic not necessary. Could use sin. Simpler use index-based. But random nice. Need no unused? okay.
Need `const rand = mulberry32(0x9e3779b9);` Use.
Need create palm positions array. For each:
```
const baseY = islandHeight(x,z) + 0.05;
const height = 4.6 + rand()*1.8;
const leanX = (rand()-0.5)*1.8;
const leanZ = (rand()-0.5)*1.8;
const base = new THREE.Vector3(x, baseY, z);
const p1 = base.clone().add(new THREE.Vector3(leanX*0.15, height*0.32, leanZ*0.15));
...
const top = base.clone().add(new THREE.Vector3(leanX, height, leanZ));
const curve = new THREE.CatmullRomCurve3([base,p1,p2,p3,top]);
const trunkGeo = new THREE.TubeGeometry(curve, 18, 0.14 + rand()*0.05, 6, false);
```
Need TubeGeometry radius constant; okay. Could taper? TubeGeometry constant. Fine.
Need trunk mesh cast/receive. Add to palmGroup.
Need crown top. Store `palmTops.push(top)`.
Need leaves per palm 7. For each leaf:
```
const angle = (j / 7) * Math.PI*2 + i*0.8 + rand()*0.2;
const tilt = -0.35 - rand()*0.25; // local +Z rotated around X? Need sign.
const length = 2.4 + rand()*1.4;
const widthScale = 0.9 + rand()*0.4;
const pos = top.clone().add(new THREE.Vector3((rand()-0.5)*0.15, (rand()-0.5)*0.1, (rand()-0.5)*0.15));
const quat = new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, angle, 0, 'YXZ'));
const scale = new THREE.Vector3(widthScale, 1.0, length);
leafBases.push({ position: pos, quaternion: quat, scale, phase: rand()*Math.PI*2 });
```
Need tilt sign. If local +Z and rotate X positive, +Z goes to -Y? Rotation X positive: z axis -> (0, -sin, cos) so tip down. Good. Use tilt positive 0.15-0.5 to droop. Actually if tilt = 0.3, +Z goes down. Good. Use `0.15 + rand()*0.35`. But leaves should arch outward and droop. Good.
Need angle around Y. Euler order 'YXZ' with x=tilt, y=angle. In Three Euler order 'YXZ' means rotations applied? It constructs matrix from Euler. Should orient. Fine.
Need leaf geometry base at z=0. Good.

Need update leaves every frame. Need use `const windEuler = new THREE.Euler(); const windQuat = new THREE.Quaternion();` outside. In update:
```
for (let i=0; i<leafBases.length; i++) {
 const b = leafBases[i];
 const sway = Math.sin(waveTime*1.35 + b.phase) * 0.08;
 const sway2 = Math.cos(waveTime*1.05 + b.phase*1.7) * 0.05;
 dummy.position.copy(b.position);
 dummy.position.x += sway * 0.12;
 dummy.position.z += sway2 * 0.10;
 windEuler.set(sway2, sway, 0, 'YXZ');
 windQuat.setFromEuler(windEuler);
 dummy.quaternion.copy(b.quaternion).multiply(windQuat);
 dummy.scale.copy(b.scale);
 dummy.updateMatrix();
 leaves.setMatrixAt(i, dummy.matrix);
}
leaves.instanceMatrix.needsUpdate = true;
```
Need `windEuler.set` order parameter? Euler.set(x,y,z,order?) yes. Good.
Need maybe leaves sway in wind with time. Good.

Need boat update. Need `const boatX=12, boatZ=14;` constants. In animate:
```
const h = heightAt(boatX, boatZ, waveTime);
const hF = heightAt(boatX+2.2, boatZ, waveTime);
...
boat.position.set(boatX, h + 0.18, boatZ);
const pitch = Math.atan2(hF - hB, 4.4);
const roll = -Math.atan2(hL - hR, 2.2);
boat.rotation.set(roll, 0, pitch);
```
Need maybe boat group rotation order? Default XYZ. `boat.rotation.set(roll, 0, pitch);` With Euler order XYZ, rotations applied? Fine.
Need maybe add slight yaw? no.
Need boat y follows. Good.
Need boat within 25: sqrt(12^2+14^2)=18.44. Good.

Need maybe boat casts shadows. Set traverse:
```
boat.traverse(obj => { if ((obj as THREE.Mesh).isMesh) { obj.castShadow = true; obj.receiveShadow = true; } });
```
Type: `obj` Object3D; `(obj as THREE.Mesh).isMesh` okay. Or `if (obj instanceof THREE.Mesh)`. Use `if (obj instanceof THREE.Mesh) { ... }`. Good.
Need sail material side DoubleSide. `CircleGeometry(1.4,3)` triangle. Need maybe position. Let's design boat more visually:
- hull sphere scaled (2.3,0.75,1.1), position y=0.05. Color 0xf5f2e8.
- deck box (3.2,0.12,1.35) y=0.55, color 0x8a5a2b.
- cabin box (1.0,0.65,0.9) at (-0.55,0.9,0), color 0xf7f4ea.
- cabin roof box (1.15,0.08,1.0) at (-0.55,1.25,0), color 0x3a6f8f.
- mast cylinder (0.055,0.075,3.2,8) at (0.55,2.0,0), color 0x6b4a2f.
- sail CircleGeometry(1.35,3) at (0.55,2.3,0.03), scale (1.0,1.4,1.0), maybe rotation z? CircleGeometry triangle in XY. It will be vertical plane normal Z. Boat forward X, sail plane X-Y. Good. But triangle with 3 segments has vertices at angles 0, 120, 240. It may look like triangle. Position at mast. Scale. Material cream. Cast shadow.
- maybe boom cylinder? not needed. At least 3 meshes. We have 6.
Need hull sphere full ellipsoid; lower half submerged. Good. But sphere scaled y .75, center .05, bottom -0.7, water hides. Top .8. Deck at .55. Good.
Need boat group origin at waterline. y = h+0.18. Hull center y .05 => waterline around group y. Good.

Need maybe boat orientation. Boat forward +X. Camera at (35,35) sees boat from front-right? Boat at (12,14), camera direction to boat (-23,-21), boat forward +X points right-ish. Fine.

Need ocean size 400 centered origin. PlaneGeometry(400,400,256,256). Good.

Need performance: 256x256 ocean 65k vertices, island 160x160 25k, shadows 2048. Mid-range okay. Draw calls low. Leaves instanced. Good.

Need maybe renderer antialias true. Good.

Need no external assets. Good.

Need final answer single ts code block and nothing else. Need ensure code compiles strict. Let's write carefully.

Potential TS issues:
- `THREE.MathUtils.smoothstep` signature `(x: number, min: number, max: number) => number`. Good.
- `new THREE.Float32BufferAttribute(colors, 3)` accepts number[].
- `geometry.setIndex(indices);` okay.
- `new THREE.TubeGeometry(curve, 18, radius, 6, false);` okay.
- `new THREE.CatmullRomCurve3(points);` points Vector3[].
- `new THREE.CircleGeometry(1.35, 3);` okay.
- `new THREE.CylinderGeometry(0.055, 0.075, 3.2, 8);` okay.
- `new THREE.SphereGeometry(1, 32, 16);` okay.
- `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) ... });` okay.
- `const posAttr = islandGeo.getAttribute('position') as THREE.BufferAttribute;` okay.
- `posAttr.getX(i)` etc.
- `islandGeo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));`
- `const islandMaterial = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });`
- `const islandMesh = new THREE.Mesh(islandGeo, islandMaterial);`
- `scene.add(islandMesh);`
- `const palmGroup = new THREE.Group(); scene.add(palmGroup);`
- `const leafMaterial = new THREE.MeshStandardMaterial({ color: 0x2f7d32, roughness: 0.8, metalness: 0.0, side: THREE.DoubleSide });`
- `const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafBases.length);`
- `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` In @types/three, `InstancedBufferAttribute.setUsage` exists. Good.
- `leaves.castShadow = true; leaves.receiveShadow = true; leaves.frustumCulled = false; scene.add(leaves);`
- `const dummy = new THREE.Object3D();`
- `const windEuler = new THREE.Euler(); const windQuat = new THREE.Quaternion();`
- `windEuler.set(sway2, sway, 0, 'YXZ');` Euler.set signature `(x:number,y:number,z:number,order?:EulerOrder)`. 'YXZ' okay.
- `dummy.quaternion.copy(base.quaternion).multiply(windQuat);` okay.
- `leaves.setMatrixAt(i, dummy.matrix);` okay.
- `leaves.instanceMatrix.needsUpdate = true;` okay.
- `renderer.setAnimationLoop(animate);` animate type `(time: number) => void`. `setAnimationLoop` expects `XRFrameRequestCallback | null`; a function with one param is assignable? In TS strictFunctionTypes, function parameter count: source can have fewer parameters than target? Yes, a function with fewer parameters is assignable to one with more. Good.
- `const animate = (time: number): void => { ... };` uses `time` maybe. Good.
- `let firstFrame = true;` and `let ready = false;` maybe. Use `let hasRendered = false;`.
- `(window as any).__ready = true;` after render. Good.
- Need `waveTime` variable declared before animate. `let waveTime = 0;`.
- Need `__ocean` object created after heightAt and waveTime. `time: () => waveTime`. Good.
- Need `window as any` in module. Fine.
- Need `document.body.appendChild(renderer.domElement);` body exists. Good.
- Need no `OrbitControls`.
- Need `renderer.setSize(window.innerWidth, window.innerHeight);` before append? either. Good.
- Need resize listener. `const onResize = (): void => { camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); renderer.setSize(window.innerWidth, window.innerHeight); };` Good.
- Need `window.addEventListener('resize', onResize);` no cleanup needed.
- Need camera far enough for sky radius 700. `new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.1, 1200);` Good.
- Need sky sphere radius 700 within far 1200. Good.
- Need ocean 400, sky 700. Good.
- Need sun shadow camera far 260; light position sunDir*120, distance 120, far 260 covers. Good.
- Need directional light target. `sun.target.position.set(0,0,0); scene.add(sun.target);` Good.
- Need `sun.shadow.camera.left = -45;` etc. `sun.shadow.camera.updateProjectionMatrix();` Good.
- Need `sun.shadow.mapSize.set(2048, 2048);` `mapSize` Vector2. Good.
- Need `sun.shadow.bias = -0.0004;` `normalBias = 0.02;` Good.
- Need `renderer.shadowMap.enabled = true;` before render. Good.
- Need `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`
- Need `renderer.toneMapping = THREE.ACESFilmicToneMapping;` `renderer.toneMappingExposure = 1.0;`
- Need `renderer.outputColorSpace = THREE.SRGBColorSpace;`
- Need `scene.fog = new THREE.FogExp2(0xbfd9e8, 0.0035);` Color accepts number. Good.
- Need `scene.background`? Sky covers. Could set `scene.background = new THREE.Color(0xbfd9e8);` but sky. Not necessary. Maybe set to fog color for safety. But sky dome covers. If camera inside sphere, yes. Set background maybe.
- Need `scene.add(sky);` sky renderOrder -1. Good.
- Need sky material `depthWrite: false` and `side: THREE.BackSide`. `depthTest: true` default. Good.
- Need sky `frustumCulled = false`. Good.
- Need maybe `sky.renderOrder = -1;` If render first, depthWrite false. Good.
- Need ocean `renderOrder = 0`. default.
- Need island etc.

Potential visual issue: Sky sphere with BackSide and camera inside, but `vWorldPosition - cameraPosition` direction. For back side, position on sphere. Good.
Potential issue: Sky sphere at origin radius 700, camera at (35,12,35) inside. Good.
Potential issue: Ocean plane 400, sky sphere radius 700, horizon at y=0. Ocean extends 200 from origin; camera at 35, looking to origin; far ocean edge at distance maybe 200. Fog blends. Sky horizon visible beyond ocean edge? Ocean plane ends at 200; beyond is sky below horizon? Sky sphere lower hemisphere color horizon. But camera at y=12 looking slightly down; ocean plane covers to 200; beyond edge, sky lower hemisphere horizon color. Could see edge? Fog density at 200: 1-exp(-(0.7)^2)=0.39, not fully fog. Ocean edge at 200 might be visible against sky. Requirement large water at least 400x400. Camera view may see edge? Camera at (35,12,35) looking origin, far plane 1200. Ocean extends ±200. The horizon in view direction from camera to origin and beyond: ocean edge at ~? Camera to far edge in direction (-x,-z) at (-200,-200) distance ~? from camera (35,35) to (-200,-200) ~332. Fog factor 1-exp(-(1.16)^2)=0.74. Edge maybe visible. Need blend far ocean into horizon. Could increase fog density to 0.006 so at 300 factor 0.96. But near island fog at 50 factor 0.09. Good. Use 0.0055. At 200 factor 1-exp(-1.21)=0.70; at 330 0.96. Good. Use 0.0055. Scene fog same. Water shader. Sky horizon same. Good.
Need ocean plane 400, camera at 35, far edge distance ~330, fog 0.96. Good.
Need sky horizon color maybe slightly different. Use same 0xbfd9e8. Good.

Potential issue: Island mesh extends 56x56, ocean plane under. Island underwater outer edges. Good.
Potential issue: Island height at r>R negative, but geometry at corners r~39, h=-5.9. Underwater. Good.
Potential issue: Island vertex colors for underwater maybe sand. Fine.
Potential issue: Island normals at edges. Fine.

Need maybe water shader uses `vWaveHeight` for foam. Max height ~0.97. Crest threshold 0.55-0.95. Good.
Need shore foam near island: dist <30. But island radius ~22, water near shore. Good.
Need shallow color near island. Good.

Need maybe water normal from waves plus micro. Good.
Need specular. Good.

Need boat height and slope. Good.

Need leaves update every frame. Good.

Need `__leaves` instanceMatrix needsUpdate true every frame. Good.

Need `__ocean.time()` returns waveTime. Good.

Need first frame ready. Good.

Need maybe `renderer.setAnimationLoop` callback time is DOMHighResTimeStamp. `waveTime = time * 0.001;` If time starts at e.g. 100, waveTime 0.1. Fine. But `time()` before first frame 0; after first frame matches. Good.
Need maybe use `const elapsed = time * 0.001;` and `waveTime = elapsed;`. Good.
Need if tab hidden, time jumps; okay.

Need maybe boat update uses waveTime. Good.
Need leaves update uses waveTime. Good.

Need maybe ocean uniform `uTime.value = waveTime;` before render. Good.

Need maybe `__ocean.heightAt` uses t parameter. Good.

Need maybe test calls heightAt with time() and compares to shader. Since shader uses `uTime` float, JS double. Minor. Good.

Need maybe `heightAt` returns vertical displacement at undisplaced position. Our shader uses position.xz (undisplaced) and y displacement. Good. For sine no horizontal shift. Good.

Need maybe "at least 3 directional waves with different directions, wavelengths and speeds" yes 4.

Need "crest-to-trough height about 0.5 to 2 units" total amplitude 0.42+0.30+0.18+0.07=0.97 => 1.94. Good.

Need "large water surface at least 400x400 centered origin" yes.

Need "ocean grid at or below 256x256" yes 256.

Need "shadow maps at or below 2048" yes.

Need "boat about 4 units long" hull length 4.6? Sphere scaled x 2.3 => length 4.6. Deck 3.2. Good. About 4. Maybe scale x 2.0 => length 4.0. Use hull scale (2.1,0.75,1.05) length 4.2. Good. Boat group at 12,14. Good.
Need "floating at about (12,0,14)" group y dynamic, x/z fixed. Good.
Need "staying within 25 units of origin" yes.

Need "Every frame its height follows water: y = heightAt(x,z,time()) plus constant offset" yes.
Need "pitch and roll follow wave slope (sample heightAt in front/behind/beside)" yes.

Need "Its meshes cast shadows." yes.

Need "procedural island centered origin about 30-50 across peak 5-15 sloping into sea sand near water grass/rock higher" yes.

Need "At least 5 palm trees: curved trunk and crown leaves. Draw ALL leaves of all palms as ONE InstancedMesh with at least 30 instances, sway by updating instance matrices every frame (instanceMatrix.needsUpdate = true). Expose __leaves." yes 6 palms, 42 leaves.

Need "Expose island as __island; receives shadows." yes islandMesh receiveShadow.

Need "sky gradient dome or Sky addon with visible sun position." yes custom dome with sun disk.
Need "DirectionalLight sun matching sky sun direction casting shadows renderer.shadowMap.enabled shadow camera covers island and boat. Expose __sun. Add hemisphere/ambient." yes.
Need "scene.fog blends far ocean horizon, ACESFilmic or AgX, sRGB." yes.
Need "PerspectiveCamera exactly (35,12,35) looking at (0,2,0); keep view." yes.
Need "renderer canvas append body, size window, resize." yes.
Need "setAnimationLoop, delta/elapsed." yes.
Need "Expose scene/camera/renderer." yes.
Need "After first frame __ready true." yes.
Need "No external assets." yes.

Need final code only. Let's craft code carefully.

Let's write full code.

Potential issue with `THREE.MathUtils.smoothstep` in color. Use `THREE.MathUtils.smoothstep(h, -0.5, 1.5)` returns 0..1. Good.

Potential issue with `islandHeight` for r>=R returns negative; for color at outer underwater. Good.

Potential issue with `islandRadiusAt` using theta. At r=0 theta=0. R maybe. Fine.

Potential issue with `islandHeight` central detail. Good.

Potential issue with `PlaneGeometry` after rotate: position attribute y values initially 0? PlaneGeometry in XY, rotateX(-PI/2) transforms y to z, z to y? Original plane vertices (x,y,0). RotateX(-90): y' = y*cos - z*sin = 0 - 0 =0? Wait original z=0, y'= y*0 - 0*(-1)=0; z'= y*(-1)+0= -y. So positions become (x,0,-y). So x,z. Good. y=0. Then setY. Good.
Need geometry normal after rotate? computeVertexNormals after setY. Good.

Potential issue: `islandGeo.getAttribute('position')` after rotate returns BufferAttribute. Good.

Potential issue: `posAttr.setY(i, y);` then `posAttr.needsUpdate = true;` good.

Potential issue: `colors` array length. Good.

Potential issue: `islandGeo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` colors number[]. Good.

Potential issue: `const islandMesh = new THREE.Mesh(islandGeo, islandMaterial);` `islandMesh.receiveShadow = true;` good.

Potential issue: Palm trunk TubeGeometry with CatmullRomCurve3. Good.
Need `palmGroup.add(trunk);` good.
Need `palmTops.push(top);` top is Vector3. Good.

Potential issue: Leaf geometry indices. Need create triangles with correct winding. Material DoubleSide so okay. Need compute normals. Good.
Leaf geometry:
```
for (let i=0; i<segments; i++) {
 const a = i*2;
 const b = a+1;
 const c = a+2;
 const d = a+3;
 indices.push(a,b,c, b,d,c);
}
```
Need check winding. DoubleSide. Good.
Positions: for each i, push(-w,y,z, w,y,z). Good.
Need `geometry.setIndex(indices);` and compute normals. Good.

Potential issue: `new THREE.InstancedMesh(leafGeometry, leafMaterial, leafBases.length);` if leafBases length 42. Good.
Need `leaves.instanceMatrix.needsUpdate = true;` after update. Good.

Potential issue: `dummy.quaternion.copy(base.quaternion).multiply(windQuat);` This modifies dummy quaternion. Good.
Need `dummy.scale.copy(base.scale);` good.
Need `dummy.updateMatrix();` good.
Need `leaves.setMatrixAt(i, dummy.matrix);` good.

Potential issue: `windEuler.set(sway2, sway, 0, 'YXZ');` Euler.set order parameter type. Good.

Potential issue: `const leafBases: LeafBase[] = [];` interface defined before. Good.

Potential issue: `const rand = mulberry32(0x9e3779b9);` function returns number. Good.
Need `mulberry32` uses bitwise. Strict okay.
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

Potential issue: `const palmPositions: Array<[number, number]> = [...]`; strict. Use `const palmPositions: [number, number][] = [...]`. Good.
Need `for (let i=0; i<palmPositions.length; i++) { const [x,z] = palmPositions[i]; ... }` strict noUncheckedIndexedAccess? `strict` does not include noUncheckedIndexedAccess. So okay. If tsconfig has noUnchecked? not strict. Fine. But to be safe, use `const pos = palmPositions[i]; const x = pos[0];` still possibly undefined if noUnchecked. But not strict. Could avoid by `for (const [x,z] of palmPositions)` but destructuring tuple okay. Use `for (const [x, z] of palmPositions)`. Good. Need index for angle? Use `let palmIndex=0;` increment. Good.
Need `const angle = (j / LEAVES_PER_PALM) * Math.PI * 2 + palmIndex * 0.8 + rand() * 0.25;` Good.
Need `palmIndex++` after leaves. Good.

Potential issue: `const top = base.clone().add(new THREE.Vector3(leanX, height, leanZ));` good.
Need `const p1 = base.clone().add(new THREE.Vector3(leanX * 0.15, height * 0.32, leanZ * 0.15));` etc.
Need `const curve = new THREE.CatmullRomCurve3([base, p1, p2, p3, top]);` good.
Need `const trunkGeo = new THREE.TubeGeometry(curve, 18, 0.13 + rand() * 0.05, 6, false);` good.
Need `const trunk = new THREE.Mesh(trunkGeo, trunkMaterial);` good.
Need `trunk.castShadow = true; trunk.receiveShadow = true; palmGroup.add(trunk);` good.
Need `palmTops.push(top);` good.

Potential issue: Leaves at top but top is Vector3. Good.

Potential issue: Boat hull sphere scaled. Need `hull.scale.set(2.1, 0.75, 1.05);` good.
Need `hull.position.set(0, 0.05, 0);` good.
Need deck etc.
Need `boat.add(hull, deck, cabin, roof, mast, sail);` Object3D.add accepts multiple. Good.
Need `boat.position.set(12, 0, 14);` good.
Need `scene.add(boat);` good.
Need `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });` good.

Potential issue: Sail CircleGeometry triangle may be in XY plane, normal +Z. Boat forward X, sail plane X-Y. Good. Position at (0.55, 2.2, 0.03). Scale (1.0, 1.3, 1.0). But CircleGeometry radius 1.35, triangle vertices at angles 0, 120, 240. It might extend x from -? to 1.35. Position at mast x .55, so sail extends. Fine. Could rotate z? no.
Need maybe sail material side DoubleSide. Good.
Need mast cylinder at (0.55, 2.0, 0). Height 3.2, from y .4 to 3.6. Good.
Need cabin at (-0.55,0.9,0). Good.
Need roof at (-0.55,1.25,0). Good.
Need deck at y .55. Good.
Need hull top .8. Deck .55 intersects. Good.

Potential issue: Boat group y = h+0.18. Hull center .05 => waterline around group y. Good.

Potential issue: Boat pitch/roll rotation around group origin. Good.

Potential issue: `boat.rotation.set(roll, 0, pitch);` With Euler order XYZ, rotation matrix = Rz? Actually Three Euler order 'XYZ' means rotate X then Y then Z? The matrix composition maybe. But small angles. Fine.

Potential issue: Need sample side at z±1.1. Good.
Need `const roll = -Math.atan2(hSidePos - hSideNeg, 2.2);` If hSidePos higher, negative roll. Good.

Potential issue: Boat y follows heightAt at center. Good.

Potential issue: Ocean shader `uTime` uniform in vertex and fragment? We declare in vertex. Fragment uses uTime for micro ripple. Need declare `uniform float uTime;` in fragment too. Good.
Need `uSunDir` in fragment. Good.
Need `uFogDensity`, etc. Good.
Need `uDeepColor`, etc. Good.
Need `varying` names match. Good.

Potential issue: In vertex shader, `modelMatrix` and `viewMatrix` built-in. Good.
Need `projectionMatrix` built-in. Good.
Need `position` attribute built-in. Good.
Need `normal` not used. Fine.

Potential issue: In fragment, `cameraPosition` built-in. Good.
Need `gl_FragColor` and includes. Good.

Potential issue: ShaderMaterial with `#include <tonemapping_fragment>` requires `gl_FragColor` and toneMapping function. Good.
Potential issue: `#include <colorspace_fragment>` uses `linearToOutputTexel`. Good.
Potential issue: If renderer.outputColorSpace = SRGBColorSpace, colorspace fragment converts. Good.

Potential issue: Sky shader includes tonemapping/colorspace. Good.
Potential issue: Sky material `toneMapped` default true. Good.

Potential issue: Ocean ShaderMaterial `fog` property not set; manual fog. Good.
Potential issue: Scene fog affects standard materials island/boat/palms. Good.

Potential issue: `scene.fog = new THREE.FogExp2(0xbfd9e8, 0.0055);` Color hex. Good.
Need water uFogDensity 0.0055. Good.
Need sky horizon same. Good.

Potential issue: `renderer.setClearColor(0xbfd9e8, 1);` good.

Potential issue: `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` On resize. Good.

Potential issue: `window.innerWidth / window.innerHeight` if zero? no.

Potential issue: `camera.lookAt(0,2,0);` after position. Good.
Need maybe `camera.updateProjectionMatrix();` after aspect. Constructor does. Good.

Potential issue: `renderer.domElement.style.display = 'block';` okay.

Potential issue: `document.body.appendChild(renderer.domElement);` body exists. Good.

Potential issue: `__ready` set after first render. Good.
Need maybe `let hasRendered = false;` and in animate:
```
renderer.render(scene, camera);
if (!hasRendered) { hasRendered = true; (window as any).__ready = true; }
```
Good.

Potential issue: `renderer.setAnimationLoop(animate);` after all setup. Good.

Potential issue: Need `waveTime` updated before ocean uniform and boat/leaves. Good.
```
const animate = (time: number): void => {
 const elapsed = time * 0.001;
 waveTime = elapsed;
 oceanUniforms.uTime.value = waveTime;
 updateBoat(waveTime);
 updateLeaves(waveTime);
 renderer.render(scene, camera);
 ...
};
```
Need updateBoat function uses heightAt. Good.
Need updateLeaves function uses leafBases, dummy, etc. Good.

Potential issue: `oceanUniforms` type inferred with `uTime: { value: 0 }` etc. `oceanUniforms.uTime.value = waveTime;` okay. ShaderMaterial uniforms expects `{ [uniform: string]: IUniform }`; inferred object okay. Good.
Need `uSunDir` value `sunDir.clone()` Vector3. Good.

Potential issue: `const oceanMaterial = new THREE.ShaderMaterial({ uniforms: oceanUniforms, vertexShader: oceanVertexShader, fragmentShader: oceanFragmentShader });` Good.
Need `oceanMaterial` maybe `side: THREE.FrontSide`. default. Good.
Need `ocean` mesh. `const ocean = new THREE.Mesh(oceanGeo, oceanMaterial);` `ocean.position.y = 0;` `scene.add(ocean);` Good.
Need `ocean.receiveShadow = false;` default. Good.

Potential issue: `oceanGeo.rotateX(-Math.PI / 2);` method exists. Good.
Need `const oceanGeo = new THREE.PlaneGeometry(400, 400, 256, 256);` Good.

Potential issue: `const skyGeo = new THREE.SphereGeometry(700, 32, 16);` Good.
Need `const skyMat = new THREE.ShaderMaterial({...});` Good.
Need `const sky = new THREE.Mesh(skyGeo, skyMat);` `sky.renderOrder = -1;` `sky.frustumCulled = false;` `scene.add(sky);` Good.

Potential issue: `sunDir` used in sky and ocean and sun. Define before. Good.
Need `const sunDir = new THREE.Vector3(-0.55, 0.62, -0.35).normalize();` Good.
Need `sun.position.copy(sunDir).multiplyScalar(120);` `sun.position` is Vector3. Good.
Need `sun.target.position.set(0,0,0);` `scene.add(sun.target);` Good.
Need `sun.shadow.camera.left = -45;` etc. Good.
Need `sun.shadow.camera.updateProjectionMatrix();` Good.
Need `sun.shadow.mapSize.set(2048, 2048);` Good.
Need `sun.shadow.bias = -0.0004;` `sun.shadow.normalBias = 0.02;` Good.
Need `sun.castShadow = true;` Good.
Need `scene.add(sun);` Good.
Need `const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x4a5a3a, 1.1);` `scene.add(hemi);` Good.
Need maybe ambient? Hemisphere enough. Requirement hemisphere or ambient. Good.

Potential issue: `renderer.shadowMap.enabled = true;` before adding? anytime before render. Good.

Potential issue: `renderer.toneMapping = THREE.ACESFilmicToneMapping;` good.
Need `renderer.outputColorSpace = THREE.SRGBColorSpace;` good.

Potential issue: `scene.background = new THREE.Color(0xbfd9e8);` If sky sphere covers, no issue. But if sky not rendered due culling? frustumCulled false. Good. Set background maybe.

Potential issue: `scene.fog` with ShaderMaterial sky? sky material fog false default? ShaderMaterial fog default false? I think `fog` property default false. Good. Ocean manual. Island standard fog. Good.

Potential issue: `THREE.FogExp2` constructor color can be number. Good.

Potential issue: `islandHeight` uses `Math.pow(t, 1.65)` with t>=0. Good.
Need if r>=R return negative. Good.
Need `const detail = ... * Math.min(1.0, t * 4.0);` t positive. Good.
Need `h += 1.8 * Math.exp(-(x*x + z*z) / 70.0);` good.
Need at center h=12.8. Good.

Potential issue: `islandRadiusAt` uses theta. Good.

Potential issue: Palm positions maybe some at r>R? Check (-13,8) r=15.26 < R~? theta 2.59? R=22+1.4 sin(8.57)=1.4*.75=1.05; second sin(17.73)=? 17.73-4π=5.16 sin=-.9*.7=-.63; cos(30.2)=? 30.2-8π=5.07 cos=.35*.4=.14; R=22.56. Good. (2,14) r=14.14, theta 1.43, R=22+1.4 sin(5.09)=1.4*(-.93)=-1.3; second sin(9.61)=? 9.61-2π=3.33 sin=-.18*.7=-.13; cos(17.43)=? 17.43-4π=4.86 cos=.15*.4=.06; R=20.63. r14<20.6. Good. (-4,-15) r=15.52, theta -1.83, R? 22+1.4 sin(-4.69)=1.4*.999? sin -4.69 = .999? -4.69+2π=1.59 sin .999 =>1.4; second sin(-13.21)=? -13.21+4π=-.64 sin=-.6*.7=-.42; cos(-18.43)=? -18.43+6π=.39 cos=.92*.4=.37; R=23.35. Good. All within. Heights >? (-4,-15) r15.5 t=.336 h=11*.336^1.65. .336^1.65=exp(1.65*-1.09)=exp(-1.80)=.165*11=1.82 + central exp(-241/70)=.032*1.8=.06 + detail. ~1.9. Good. Palm base above water. Good.
Need (7,-9) r11.4 t~.48 h~3.1. Good.
Need (12,4) r12.65 t~.4 h~2.4. Good.
Need (-8,-6) h~4.5. Good.
Need maybe one at (2,14) h~? r14.14 R20.6 t=.313 h=11*.313^1.65. .313^1.65=exp(-1.92)=.146*11=1.61 + central .4? exp(-200/70)=.057*1.8=.10 + detail. ~1.7. Good.
All good.

Potential issue: Palm trunk base at islandHeight +0.05. Good.
Need leaves at top. Good.

Potential issue: `leafBases.length` 42. Good.

Potential issue: `leaves.instanceMatrix.needsUpdate = true;` every frame. Good.

Potential issue: `leaves.setMatrixAt` before first render. Good.

Potential issue: `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` good.

Potential issue: `leaves.castShadow = true;` InstancedMesh cast shadows with standard material. Good.

Potential issue: `palmGroup` not exposed. Fine.

Potential issue: `__island` islandMesh. Good.

Potential issue: `__boat` boat. Good.

Potential issue: `__sun` sun. Good.

Potential issue: `__ocean` object. Good.

Potential issue: `__leaves` leaves. Good.

Potential issue: `__scene`, `__camera`, `__renderer`. Good.

Potential issue: `__ready` after first frame. Good.

Need final answer only code block. Let's produce.

Double-check shader string generation. Need ensure template literals inside shader with `${}`. We'll define `const waveHeightGLSL = ...` using `.map`. Need be careful with backticks inside. Code:

```
const waveHeightGLSL = `
float waveHeight(vec2 p) {
  float h = 0.0;
${WAVES.map((w) => {
  const k = (Math.PI * 2.0 / w.wavelength).toFixed(8);
  return `  h += ${w.amplitude.toFixed(6)} * sin(dot(vec2(${w.dirX.toFixed(8)}, ${w.dirZ.toFixed(8)}), p) * ${k} + ${w.phase.toFixed(6)} - ${w.speed.toFixed(6)} * uTime);`;
}).join('\n')}
  return h;
}
`;
```
Need `uTime` declared before function. In vertex shader string:
```
uniform float uTime;
${waveHeightGLSL}
${waveGradientGLSL}
...
```
Good.
Gradient:
```
const waveGradientGLSL = `
vec2 waveGradient(vec2 p) {
  vec2 g = vec2(0.0);
${WAVES.map((w) => {
  const k = ...
  return `  g += vec2(${w.dirX.toFixed(8)}, ${w.dirZ.toFixed(8)}) * (${w.amplitude.toFixed(6)} * ${k} * cos(dot(vec2(...), p) * ${k} + ... - ... * uTime));`;
}).join('\n')}
  return g;
}
`;
```
Need expression: `g += dir * (amp * k * cos(phase));` Good.
Could simplify by using `float c = cos(...);` but generated one line. Fine.

Need `waveHeight` and `waveGradient` both use uTime. Good.

Need ocean vertex:
```
const oceanVertexShader = `
uniform float uTime;
${waveHeightGLSL}
${waveGradientGLSL}
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;
void main() {
  vec3 displaced = position;
  float h = waveHeight(position.xz);
  vec2 grad = waveGradient(position.xz);
  displaced.y += h;
  vWaveHeight = h;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
  vec4 worldPosition = modelMatrix * vec4(displaced, 1.0);
  vWorldPos = worldPosition.xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;
```
Need `position.xz` is vec2. Good.
Need `modelMatrix` and `viewMatrix` built-in. Good.

Ocean fragment:
```
const oceanFragmentShader = `
uniform float uTime;
uniform vec3 uDeepColor;
...
varying vec3 vWorldPos;
...
void main() {
  vec3 N = normalize(vNormal);
  float micro = sin(vWorldPos.x * 2.7 + uTime * 1.9) * cos(vWorldPos.z * 2.3 - uTime * 1.4);
  N = normalize(N + vec3(micro * 0.025, 0.0, micro * 0.018));
  vec3 V = normalize(cameraPosition - vWorldPos);
  float ndv = clamp(dot(N, V), 0.0, 1.0);
  float fresnel = mix(0.02, 1.0, pow(1.0 - ndv, 5.0));
  vec3 R = reflect(-V, N);
  float skyY = clamp(R.y, 0.0, 1.0);
  vec3 skyRef = mix(uSkyHorizon, uSkyZenith, pow(skyY, 0.55));
  float sunDot = max(dot(R, uSunDir), 0.0);
  float spec = pow(sunDot, 320.0) * 2.4;
  float broad = pow(sunDot, 32.0) * 0.22;
  float dist = length(vWorldPos.xz);
  float shallow = 1.0 - smoothstep(16.0, 42.0, dist);
  vec3 water = mix(uDeepColor, uShallowColor, shallow * 0.7);
  water += vec3(0.015, 0.06, 0.05) * smoothstep(-0.3, 0.9, vWaveHeight);
  float crest = smoothstep(0.55, 0.95, vWaveHeight);
  float shoreFoam = (1.0 - smoothstep(18.0, 30.0, dist)) * smoothstep(0.0, 0.55, vWaveHeight) * 0.55;
  float foam = clamp(crest * 0.55 + shoreFoam, 0.0, 1.0);
  vec3 color = mix(water, skyRef, fresnel * 0.78);
  color += uSunColor * (spec + broad);
  color = mix(color, vec3(0.88, 0.94, 0.94), foam * 0.62);
  float fogDist = length(cameraPosition - vWorldPos);
  float fogFactor = 1.0 - exp(-uFogDensity * uFogDensity * fogDist * fogDist);
  color = mix(color, uFogColor, clamp(fogFactor, 0.0, 1.0));
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;
```
Need `smoothstep` with edge0 < edge1. Good.
Need `pow(1.0 - ndv, 5.0)` okay.
Need `uSunDir` normalized. Good.
Need `uSunColor` maybe >1? Color values <=1. spec 2.4. Good.
Need foam. Good.
Need fog. Good.

Potential issue: `#include <tonemapping_fragment>` inside template string with leading spaces. Three resolves include regex `^[ \t]*#include +<([\w\d./]+)>`? It should. Good.
Need `#include <colorspace_fragment>` same. Good.

Sky fragment:
```
const skyFragmentShader = `
uniform vec3 uSunDir;
...
varying vec3 vWorldPosition;
void main() {
  vec3 dir = normalize(vWorldPosition - cameraPosition);
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 sky = mix(uHorizon, uZenith, pow(h, 0.55));
  float sunDot = max(dot(dir, uSunDir), 0.0);
  float disk = smoothstep(0.9996, 0.99995, sunDot);
  float glow = pow(sunDot, 220.0) * 0.8 + pow(sunDot, 18.0) * 0.12;
  vec3 color = sky + uSunColor * (disk * 4.0 + glow);
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;
```
Need `cameraPosition` built-in. Good.
Need `uHorizon`, `uZenith`, `uSunColor`. Good.
Need `vWorldPosition` varying. Good.
Need sky vertex:
```
const skyVertexShader = `
varying vec3 vWorldPosition;
void main() {
  vec4 worldPosition = modelMatrix * vec4(position, 1.0);
  vWorldPosition = worldPosition.xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;
```
Good.

Potential issue: Sky sphere BackSide, modelMatrix identity. Good.

Need maybe `skyMat.depthWrite = false;` in params. Good.
Need `skyMat.side = THREE.BackSide;` in params. Good.

Potential issue: `new THREE.ShaderMaterial({ uniforms: skyUniforms, vertexShader: skyVertexShader, fragmentShader: skyFragmentShader, side: THREE.BackSide, depthWrite: false });` Good.

Need maybe `skyUniforms` uses `uSunDir: { value: sunDir.clone() }`. Good.

Need `const sky = new THREE.Mesh(skyGeo, skyMat);` `sky.renderOrder = -1;` `sky.frustumCulled = false;` `scene.add(sky);` Good.

Need maybe `scene.background = new THREE.Color(0xbfd9e8);` If sky sphere renders, background not visible. Good.

Need final code. Let's ensure no TypeScript errors due `THREE.Color` in uniforms? fine.

Potential issue: `const oceanUniforms = { uTime: { value: 0 }, ... }` and `new THREE.ShaderMaterial({ uniforms: oceanUniforms, ...})` Type of uniforms property expects `{ [uniform: string]: IUniform }`; object with specific keys is assignable? In TS, object literal with known properties is assignable to index signature if all values IUniform. Yes. `uSunDir: { value: sunDir.clone() }` value Vector3. IUniform value any. Good.
Potential issue: `oceanUniforms.uTime.value = waveTime;` inferred number. Good.

Potential issue: `const skyUniforms = { ... }` same.

Potential issue: `const leafMaterial = new THREE.MeshStandardMaterial({ color: 0x2f7d32, roughness: 0.8, metalness: 0.0, side: THREE.DoubleSide });` good.

Potential issue: `const trunkMaterial = new THREE.MeshStandardMaterial({ color: 0x6b4a2f, roughness: 0.9, metalness: 0.0 });` good.

Potential issue: `const boatHullMaterial = new THREE.MeshStandardMaterial({ color: 0xf5f2e8, roughness: 0.55, metalness: 0.05 });` good.
Need maybe `flatShading` no.

Potential issue: `const sail = new THREE.Mesh(new THREE.CircleGeometry(1.35, 3), sailMaterial);` CircleGeometry triangle. Good.
Need `sail.scale.set(1.0, 1.35, 1.0);` good.
Need `sail.position.set(0.55, 2.25, 0.03);` good.
Need maybe `sail.rotation.z = -0.15;` not necessary.

Potential issue: `boat.add(hull, deck, cabin, roof, mast, sail);` Object3D.add(...objects: Object3D[]): this. Good.

Potential issue: `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });` good.

Potential issue: `const boatX = 12; const boatZ = 14;` used in animate. Good.

Potential issue: `function updateBoat(t: number): void { ... }` uses `boat` defined later? Function declaration hoisted, but boat const defined before animate call. If function defined before boat const? We can define after boat creation. Good.
Need `updateLeaves` after leaves creation. Good.

Potential issue: `const animate = (time: number): void => { ... updateBoat(waveTime); updateLeaves(waveTime); ... };` functions defined before animate. Good.

Potential issue: `renderer.setAnimationLoop(animate);` after animate. Good.

Potential issue: `let waveTime = 0;` before `__ocean` object. Good.
Need `__ocean` object after heightAt and waveTime. Good.

Potential issue: `const ocean = { heightAt, time: () => waveTime };` Type inference. `(window as any).__ocean = ocean;` good.

Potential issue: `heightAt` function declaration before WAVES? Need WAVES defined before heightAt? Function uses WAVES at call time, can be defined after? In JS, const WAVES must be initialized before heightAt called. We define WAVES before heightAt. Good.

Potential issue: `WAVES` map uses `RAW_WAVES` with type. Let's write:
```
interface WaveDef { dirX: number; dirZ: number; wavelength: number; speed: number; amplitude: number; phase: number; }
const RAW_WAVES: WaveDef[] = [...];
const WAVES: WaveDef[] = RAW_WAVES.map((w) => {
 const len = Math.hypot(w.dirX, w.dirZ);
 return { ...w, dirX: w.dirX / len, dirZ: w.dirZ / len };
});
```
Good.

Potential issue: `Math.hypot` available. Good.

Potential issue: `heightAt` uses `for (const w of WAVES)`. Good.

Potential issue: `const k = (Math.PI * 2.0 / w.wavelength).toFixed(8);` in shader generation. Good.

Potential issue: Template string `${WAVES.map(...).join('\n')}` inside shader. Good.

Potential issue: Need no `any` except window. Fine.

Potential issue: `const posAttr = islandGeo.getAttribute('position') as THREE.BufferAttribute;` If getAttribute returns BufferAttribute | InterleavedBufferAttribute, cast okay. Good.
Need `posAttr.count` number. Good.
Need `posAttr.setY(i, y);` method exists on BufferAttribute. Good.
Need `posAttr.needsUpdate = true;` property. Good.

Potential issue: `const colors: number[] = [];` push. Good.
Need `const c = new THREE.Color();` inside loop? Could create outside to avoid allocations. Use `const color = new THREE.Color();` outside. Then `color.copy(...).lerp(...)`. Good.
Need `const sand = new THREE.Color(0xd9c08a);` etc. Good.
Need `color.multiplyScalar(variation);` good.
Need `colors.push(color.r, color.g, color.b);` good.

Potential issue: `THREE.MathUtils.smoothstep(h, -0.5, 1.5)` returns number. Good.
Need `const grassMix = THREE.MathUtils.smoothstep(h, 1.2, 6.5);` etc. Good.
Let's write color logic:
```
let r=0,g=0,b=0;
if (h < 1.5) {
  const wet = 1.0 - THREE.MathUtils.smoothstep(h, -0.4, 1.5);
  color.copy(sand).lerp(wetSand, wet * 0.65);
} else if (h < 7.5 && slope < 1.25) {
  const gm = THREE.MathUtils.smoothstep(h, 1.5, 7.0);
  color.copy(grassDark).lerp(grass, gm);
} else {
  color.copy(rock);
}
const variation = 0.82 + 0.18 * (0.5 + 0.5 * Math.sin(x * 3.7 + z * 5.1));
color.multiplyScalar(variation);
```
Need `wet` maybe. Good.
Need `slope` computed:
```
const eps = 0.6;
const hx = islandHeight(x + eps, z) - islandHeight(x - eps, z);
const hz = islandHeight(x, z + eps) - islandHeight(x, z - eps);
const slope = Math.hypot(hx, hz) / (2.0 * eps);
```
Good.
Need `h` maybe negative. Color sand. Good.

Potential issue: `islandHeight` for outer r>=R returns negative; slope maybe. Fine.

Potential issue: `islandGeo.computeVertexNormals();` after set colors? Normals independent. Good.
Need `islandGeo.computeBoundingSphere();` maybe. Good.

Potential issue: `const islandMesh = new THREE.Mesh(islandGeo, islandMaterial);` `islandMesh.castShadow = true;` `islandMesh.receiveShadow = true;` `scene.add(islandMesh);` Good.

Potential issue: `const palmGroup = new THREE.Group();` `scene.add(palmGroup);` Good.

Potential issue: `const palmTops: THREE.Vector3[] = [];` Good.
Need `let palmIndex = 0;` Good.
Need `for (const [x, z] of palmPositions) { ... }` Good.
Need `const baseY = islandHeight(x, z) + 0.05;` Good.
Need `const height = 4.6 + rand() * 1.8;` Good.
Need `const leanX = (rand() - 0.5) * 1.8;` etc.
Need `const base = new THREE.Vector3(x, baseY, z);` Good.
Need `const p1 = base.clone().add(new THREE.Vector3(leanX * 0.15, height * 0.32, leanZ * 0.15));` etc.
Need `const top = base.clone().add(new THREE.Vector3(leanX, height, leanZ));` Good.
Need `const curve = new THREE.CatmullRomCurve3([base, p1, p2, p3, top]);` Good.
Need `const trunkGeo = new THREE.TubeGeometry(curve, 18, 0.13 + rand() * 0.05, 6, false);` Good.
Need `const trunk = new THREE.Mesh(trunkGeo, trunkMaterial);` Good.
Need `trunk.castShadow = true; trunk.receiveShadow = true; palmGroup.add(trunk);` Good.
Need `palmTops.push(top);` Good.
Need leaves loop:
```
for (let j = 0; j < LEAVES_PER_PALM; j++) {
 const angle = (j / LEAVES_PER_PALM) * Math.PI * 2.0 + palmIndex * 0.8 + rand() * 0.25;
 const tilt = 0.12 + rand() * 0.38;
 const length = 2.4 + rand() * 1.4;
 const widthScale = 0.9 + rand() * 0.45;
 const pos = top.clone().add(new THREE.Vector3((rand() - 0.5) * 0.18, (rand() - 0.5) * 0.12, (rand() - 0.5) * 0.18));
 const quat = new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, angle, 0, 'YXZ'));
 const scale = new THREE.Vector3(widthScale, 1.0, length);
 leafBases.push({ position: pos, quaternion: quat, scale, phase: rand() * Math.PI * 2.0 });
}
palmIndex++;
```
Need `LEAVES_PER_PALM` const 7. Good.
Need `palmTops` maybe unused after leaves? We use top directly, palmTops not needed. Could remove palmTops to avoid unused. But noUnused not strict. But remove. We don't need palmTops. Good.
Need `palmIndex` used. Good.

Potential issue: `const leafBases: LeafBase[] = [];` interface. Good.

Potential issue: `const leafGeometry = createLeafGeometry();` function defined before. Good.
Need `createLeafGeometry` uses `const positions: number[] = []; const indices: number[] = [];` Good.
Need `const segments = 8;` Good.
Need `for (let i = 0; i <= segments; i++) { const t = i / segments; const w = Math.sin(Math.PI * t) * 0.16 + 0.008; const y = -0.18 * t * t; positions.push(-w, y, t, w, y, t); }` Good.
Need `for (let i = 0; i < segments; i++) { const a = i * 2; const b = a + 1; const c = a + 2; const d = a + 3; indices.push(a, b, c, b, d, c); }` Good.
Need `const geometry = new THREE.BufferGeometry(); geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3)); geometry.setIndex(indices); geometry.computeVertexNormals(); return geometry;` Good.
Need maybe `geometry.computeBoundingSphere();` not necessary. Good.

Potential issue: `const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafBases.length);` Good.
Need `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.
Need `leaves.castShadow = true;` `leaves.receiveShadow = true;` `leaves.frustumCulled = false;` `scene.add(leaves);` Good.

Potential issue: `const dummy = new THREE.Object3D();` Good.
Need `const windEuler = new THREE.Euler();` `const windQuat = new THREE.Quaternion();` Good.
Need `function updateLeaves(t: number): void { ... }` Good.
Need `const sway = Math.sin(t * 1.35 + base.phase) * 0.08;` etc.
Need `dummy.position.copy(base.position);` etc.
Need `windEuler.set(sway2, sway, 0, 'YXZ');` Good.
Need `windQuat.setFromEuler(windEuler);` Good.
Need `dummy.quaternion.copy(base.quaternion).multiply(windQuat);` Good.
Need `dummy.scale.copy(base.scale);` Good.
Need `dummy.updateMatrix();` Good.
Need `leaves.setMatrixAt(i, dummy.matrix);` Good.
Need `leaves.instanceMatrix.needsUpdate = true;` Good.

Potential issue: `const base = leafBases[i];` if noUnchecked? not strict. Good.
Need `for (let i = 0; i < leafBases.length; i++) { const base = leafBases[i]; ... }` Good.

Potential issue: `const boat = new THREE.Group();` Good.
Need boat materials. Good.
Need `const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), hullMaterial);` Good.
Need `hull.scale.set(2.1, 0.75, 1.05);` Good.
Need `hull.position.set(0, 0.05, 0);` Good.
Need deck etc.
Need `const deck = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.12, 1.35), deckMaterial);` Good.
Need `deck.position.set(0, 0.55, 0);` Good.
Need cabin etc.
Need roof.
Need mast.
Need sail.
Need `boat.add(hull, deck, cabin, roof, mast, sail);` Good.
Need `boat.position.set(12, 0, 14);` Good.
Need `scene.add(boat);` Good.
Need traverse. Good.

Potential issue: `const boatX = 12; const boatZ = 14;` Could use boat.position.x? But fixed. Good.
Need `function updateBoat(t: number): void { const h = heightAt(boatX, boatZ, t); ... }` Good.
Need `const hFront = heightAt(boatX + 2.2, boatZ, t);` etc.
Need `const pitch = Math.atan2(hFront - hBack, 4.4);` Good.
Need `const roll = -Math.atan2(hSidePos - hSideNeg, 2.2);` Good.
Need `boat.position.set(boatX, h + 0.18, boatZ);` Good.
Need `boat.rotation.set(roll, 0, pitch);` Good.

Potential issue: Boat group rotation order default 'XYZ'. Good.

Potential issue: `const animate = (time: number): void => { const elapsed = time * 0.001; waveTime = elapsed; oceanUniforms.uTime.value = waveTime; updateBoat(waveTime); updateLeaves(waveTime); renderer.render(scene, camera); if (!hasRendered) { hasRendered = true; (window as any).__ready = true; } };` Good.
Need `let hasRendered = false;` before animate. Good.
Need `renderer.setAnimationLoop(animate);` Good.

Potential issue: `window.addEventListener('resize', onResize);` Good.
Need `onResize` defined before. Good.

Potential issue: `const onResize = (): void => { const width = window.innerWidth; const height = window.innerHeight; camera.aspect = width / height; camera.updateProjectionMatrix(); renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); renderer.setSize(width, height); };` Good.
Need `window.innerWidth` maybe 0? no.

Potential issue: `renderer.setSize(window.innerWidth, window.innerHeight);` before append. Good.

Potential issue: `renderer.domElement.style.display = 'block';` Good.

Potential issue: `document.body.appendChild(renderer.domElement);` Good.

Potential issue: `scene.add(sky);` before ocean? order doesn't matter. Good.

Potential issue: `scene.add(hemi);` Good.

Potential issue: `scene.add(sun);` and `scene.add(sun.target);` Good.

Potential issue: `sun.shadow.camera` is OrthographicCamera. Good.

Potential issue: `sun.shadow.mapSize.set(2048, 2048);` Good.

Potential issue: `sun.shadow.camera.left = -45;` etc. Good.

Potential issue: `sun.shadow.camera.near = 1;` `far = 260;` Good.
Need `sun.shadow.camera.updateProjectionMatrix();` Good.

Potential issue: `sun.position.copy(sunDir).multiplyScalar(120);` Good.
Need `sun.target.position.set(0,0,0);` Good.

Potential issue: `sunDir` normalized. Good.

Potential issue: `const sun = new THREE.DirectionalLight(0xfff1cf, 3.0);` Good.
Need `sun.castShadow = true;` Good.

Potential issue: `const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x4a5a3a, 1.1);` Good.

Potential issue: `renderer.toneMappingExposure = 1.0;` Good.

Potential issue: `renderer.shadowMap.enabled = true;` Good.

Potential issue: `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Potential issue: `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Potential issue: `scene.fog = new THREE.FogExp2(0xbfd9e8, 0.0055);` Good.

Potential issue: `scene.background = new THREE.Color(0xbfd9e8);` Good.

Potential issue: `const skyUniforms = { uSunDir: { value: sunDir.clone() }, uHorizon: { value: new THREE.Color(0xbfd9e8) }, uZenith: { value: new THREE.Color(0x2f6fb0) }, uSunColor: { value: new THREE.Color(0xfff1cf) } };` Good.

Potential issue: `const oceanUniforms = { uTime: { value: 0 }, uDeepColor: { value: new THREE.Color(0x073b52) }, uShallowColor: { value: new THREE.Color(0x1f8f86) }, uSkyHorizon: { value: new THREE.Color(0xbfd9e8) }, uSkyZenith: { value: new THREE.Color(0x2f6fb0) }, uSunColor: { value: new THREE.Color(0xfff1cf) }, uSunDir: { value: sunDir.clone() }, uFogColor: { value: new THREE.Color(0xbfd9e8) }, uFogDensity: { value: 0.0055 } };` Good.

Potential issue: `const oceanMaterial = new THREE.ShaderMaterial({ uniforms: oceanUniforms, vertexShader: oceanVertexShader, fragmentShader: oceanFragmentShader });` Good.
Need `const oceanGeo = new THREE.PlaneGeometry(400, 400, 256, 256);` `oceanGeo.rotateX(-Math.PI / 2);` Good.
Need `const ocean = new THREE.Mesh(oceanGeo, oceanMaterial);` `scene.add(ocean);` Good.

Potential issue: `const skyGeo = new THREE.SphereGeometry(700, 32, 16);` Good.
Need `const skyMat = new THREE.ShaderMaterial({ uniforms: skyUniforms, vertexShader: skyVertexShader, fragmentShader: skyFragmentShader, side: THREE.BackSide, depthWrite: false });` Good.
Need `const sky = new THREE.Mesh(skyGeo, skyMat);` `sky.renderOrder = -1;` `sky.frustumCulled = false;` `scene.add(sky);` Good.

Potential issue: Need `renderer.setAnimationLoop` after all. Good.

Potential issue: Need `__ready` after first frame. Good.

Potential issue: Need no external assets. Good.

Let's final. Ensure code block only.