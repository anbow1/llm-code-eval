We need produce one TypeScript file. Need strict compile. Need imports from three and addons. Need scene with water ShaderMaterial custom with Gerstner waves, JS heightAt matching. Boat group primitives with pitch/roll based on heightAt samples. Island procedural mesh with vertex colors, palms with InstancedMesh leaves (one InstancedMesh all leaves >=30), sway updating matrices. Sky: use Sky addon? Need ensure compatible types. Sky from 'three/addons/objects/Sky.js'. Import OrbitControls from 'three/addons/controls/OrbitControls.js'. We can use Sky addon. But need fog, sun direction. Need __sun DirectionalLight. Need camera exact (35,12,35) lookAt (0,2,0). OrbitControls if allowed, start there and not move. Could avoid controls to keep camera. We can use no controls. Simpler.

Need compile with tsc --strict zero errors. Need careful typings. Three addons types? In typical @types/three includes addons? 'three/addons/...' declarations yes in modern three types? We assume typical environment. Need avoid strict errors.

Single file. Use `import * as THREE from 'three'; import { Sky } from 'three/addons/objects/Sky.js';` etc. For Sky, `const sky = new Sky(); sky.scale.setScalar(450000);` Set uniforms. Sky's material uniforms typed? Sky type maybe has `material: ShaderMaterial`. Could access `(sky.material.uniforms as any)['turbidity']`? Need strict no implicit any. Use explicit type.

Need renderer canvas append. Set pixel ratio maybe. Shadow map. Tone mapping. outputColorSpace = THREE.SRGBColorSpace. Need setAnimationLoop with time delta. `let prev = performance.now(); renderer.setAnimationLoop(() => { const now = performance.now(); const dt = (now - prev)/1000...})`. But wave time must use elapsed time. Define `oceanTime` accumulated with dt, capped. `__ocean.time()` returns oceanTime. heightAt uses same wave function. Need match shader. Shader receives uniform uTime. Update each frame `uTime.value = oceanTime`. Good.

Ocean geometry: PlaneGeometry size 480? At least 400x400 centered origin. Use 480? segments <=256. We need grid segments maybe 220x220. Water surface vertical. PlaneGeometry(600,600,220,220), rotateX(-PI/2). Vertex shader displace y. In shader, position is local x,z. After rotateX geometry, local coords? PlaneGeometry lies XY; rotateX(-PI/2) maps local? The geometry attributes after rotation: vertex position transformed? rotateX modifies position attributes; local x,z become horizontal and y? Actually PlaneGeometry has x,y, z=0. rotateX(-pi/2) maps (x,y,z) -> (x, z? y?) formula: y' = y cos - z sin = 0? cos=0, z=0 => y'=0. z' = y sin + z cos = -y. So positions x,z horizontal, y=0. Good. In vertex shader, position.y displaced.

Need compute normals from waves. We can compute analytic derivatives for Gerstner/sine sum. Simpler use sine waves sum with q? Requirements "Gerstner or sine". Use sum of 4 sine directional waves. Displacement y = sum amplitude * sin(k dot xz - speed*t + phase). But crest-to-trough height 0.5-2 units. Sum amplitudes maybe 0.35 +0.25+0.18+0.12=0.9 => height range ±0.9 so crest-to-trough 1.8. Good. Need directions, wavelengths, speeds. Need heightAt same. Need normals from derivatives. For y = sum A sin(k·p - w t + phi), derivative dy/dx = sum A k_x cos(...), dy/dz = sum A k_z cos(...). Normal = normalize(vec3(-dy/dx, 1, -dy/dz))? For surface y=f(x,z), normal proportional (-f_x,1,-f_z). Good.

Shader vertex: compute displaced position. But displacement also can use Gerstner horizontal shift optional ignore. Use sine only. To make realistic, add detail ripples? At least 3 directional waves. We can have 4 large waves + maybe small high frequency. heightAt must match shader. If include all waves, match.

Need foam near crests or shore: fragment shader can compute foam based on wave height above threshold and position near island. Need pass vWorldPosition, vNormal, vWaveHeight, maybe vCrest. In fragment, compute Fresnel with view direction; sky color gradient; sun specular using reflect? Need sun direction uniform. Deep/shallow color. Fog? ShaderMaterial supports fog if `fog: true` and include fog chunks. Need include #include <fog_pars_vertex>, <fog_vertex> in vertex shader and fragment fog pars/fragment to blend far. With custom ShaderMaterial and scene.fog. Need use uniforms fogColor, fogNear? For ShaderMaterial, fog uniforms need? Three injects fog uniforms when fog true? For ShaderMaterial with fog: true, WebGLRenderer sets fog uniforms? I think ShaderMaterial supports fog but you must include chunks and uniforms? In WebGLProgram, fog uniforms added automatically? For ShaderMaterial, `fog: true` includes fog chunks? I need recall: ShaderMaterial has `fog` property. WebGLRenderer refreshes fog uniforms if material.fog true? It likely adds fog uniforms to program. But to be safe, can use built-in material extended with onBeforeCompile? But custom ShaderMaterial for water with fog chunks is common. Need set `fog: true`. Include `#include <fog_pars_vertex>` etc. ShaderMaterial includes uniforms? The renderer updates fog uniforms for ShaderMaterial when fog true? Looking at WebGLMaterials refreshFogUniforms(m_uniforms, fog) checks material.fog? I think yes. We can include uniforms named fogColor, fogNear, fogFar? Or use `uniform vec3 fogColor;` in fragment? The chunk declares them. Since included via chunks. Good. Need maybe `#include <common>`? For tone mapping? ShaderMaterial fragment outputs linear? Renderer tone mapping for ShaderMaterial? Custom ShaderMaterial doesn't automatically include tonemapping chunks unless include. We can include `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`? In custom shader, after gl_FragColor, include `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` to handle renderer tone mapping/output. Yes.

Need compute environment sky reflection: Use gradient based on normalized sun direction and view. Or use skyColor function. Simpler: reflection color mix horizon and zenith based on fresnel. Sun specular = pow(max(dot(reflect(-viewDir, normal), sunDir),0), 100) * intensity. Fresnel = pow(1 - max(dot(normal, viewDir),0), 5). Reflection color = mix(horizonColor, skyColor, ...). Need sun glint.

Need water geometry large: centered origin. It may be under island? Island mesh sits above. Water can cover; island occludes. Need island at origin not water. Need shore foam near island: fragment can compute distance to origin? Island radius ~ 24 maybe; foam near shore if wave height high and near island edge. But island irregular radius. Use `float shore = smoothstep(28.0, 20.0, distance(vWorldPosition.xz, vec2(0.0)))`? Actually foam near shore where distance between 20-30 and wave height > etc. But water under island? Fine.

Need boat at (12,0,14), within 25 of origin. Could drift slowly? We can move boat with slow circle radius maybe centered at (12,14)? Must stay within 25 origin. Starting base position (12,14), drift amplitude 3. But pitch/roll. Need boat group with meshes. Need shadows cast. Build hull from primitives: hull maybe BoxGeometry / Sphere? Need realistic. Use hull as extruded shape? We can create hull using BoxGeometry scaled? A boat ~4 units long. Build group:
- hull: BoxGeometry(4, 1.2, 1.6) with maybe tapered? Could use custom BufferGeometry or multiple boxes. Use primitives. Maybe hull from CapsuleGeometry? Three has CapsuleGeometry (r, length, capSegments, radialSegments); rotate? A capsule elongated along y; rotate to z? Hmm. Better create hull using `new THREE.BoxGeometry(4,1.1,1.8)` scaled? Not boat shape. Could use `new THREE.CylinderGeometry(0.0?...)`? Simpler build hull from a custom extruded shape? But primitive requirement at least 3 meshes. Hull can be BoxGeometry with vertices manipulated? A "hull" mesh using `LatheGeometry`? Hmm.
- Could construct hull with `CapsuleGeometry(0.9, 2.2, 6, 12)` oriented horizontally, cut? Capsule is rounded. Not flat bottom.
- Use `Shape`/`ExtrudeGeometry`? That's procedural but generated from primitives? Requirement "built from primitives (hull, deck or cabin, mast and sail; at least 3 meshes in one Group)". Hull can be BoxGeometry. Use box hull plus deck and cabin. Fine.
Need realistic good. Could create hull as group of boxes: main hull box (4 x 0.9 x 1.8), bow wedge maybe ConeGeometry? but group nested? Need group with meshes. We can add a hull mesh, deck mesh, cabin mesh, mast cylinder, sail plane, boom, maybe rope? At least 3. All cast shadows. Use materials wood, white sail. Boat group.

Need floating y = heightAt(x,z,time()) + offset. Need pitch/roll from sample heightAt in front/behind/beside. Boat local forward likely +Z? We set boat group orientation? We can define boat length along z and width along x? Let's choose boat hull box length along x? Need pitch/roll formulas. If boat forward is +Z, length along z. We can orient hull with BoxGeometry(1.6,1.0,4) (width x, height y, length z). Deck etc. Then forward sample at z +2, behind z -2, side at x +1.5. Pitch (rotation.x) from front/back heights: if front higher, bow rises. Boat group rotation.x = ... Use slope dz = (hFront - hBack)/(4). For rotation about X, positive rotation.x tilts +Z? In Three, rotation.x rotates around x axis: y' = y cos - z sin? For small positive, z positive maps y negative? Let's derive: rotating object around x by +θ: point z>0 goes y' = y cos - z sin, so front (+z) lowers. To raise front when hFront higher, need rotation.x negative. So pitch = -atan((hFront - hBack)/length?) perhaps. Roll around z from side heights: side +x. rotation.z positive maps x positive to y positive? Rotation z: x' = x cos - y sin; y' = x sin + y cos. For +θ, +x rises. So if right side higher, roll positive. Use roll = atan((hRight - hLeft)/width). But water sample sides at x±. Use group rotation.set(pitch, yaw maybe, roll). Need use `atan2` maybe. We can calculate pitch = -Math.atan2(hFront - hBack, 4); roll = Math.atan2(hRight - hLeft, 2). Could damp? "follow wave slope" means direct. Maybe smooth over time with lerp for realism but still follows. Height every frame follows exact heightAt plus offset, can also smooth? Requirement y=heightAt + constant offset. Use exact. Pitch roll from heights. Fine.

Need drift slowly while staying within 25. Base at (12,14) distance sqrt(144+196)=18.4. Add drift of 3? Use x = 12 + 2.5*sin(t*0.02), z=14+2.5*cos(t*0.03), max distance ~ sqrt(14.5^2+16.5^2)=21.9 <25. Good. But initial about (12,14). Actually base plus drift maybe near (14.5,16.5), still. "floating at about (12,0,14)" could test initial? At t=0 x=12, z=16.5 if cos=1. Maybe use drift sin with t*0.03 both zero? Use x=12+2*sin(0.02 t), z=14+2*sin(0.025t +0.4)? initial z=14.8. Better use z=14+2*sin(t*0.03), x=12+2*sin(t*0.02+0.2) initial x=12.4. Fine. Or just use fixed x=12, z=14 and drift with small. Requirement may test x,z about. Fine.

Need island centered origin: procedural island about 30-50 across, peak 5-15. Use a mesh built from PlaneGeometry maybe 48x48 segments 64x64, displaced with radial height function. Rotate and position? We need island mesh receives shadows. Use circular-ish island shape with irregular coastline. Could create geometry as a disc grid: use PlaneGeometry(60,60,96,96) rotated -PI/2, then vertex displacement y based on radial distance and noise. But water also covers beneath; island slopes into sea below water around edges. Need material with vertex colors. Use MeshStandardMaterial({ vertexColors: true, roughness: .9, metalness: 0 }). Add colors based on height: sand near water (y 0.1-0.8), grass higher, rock peak. Need compute height function in JS. We can create a custom grid within radius? PlaneGeometry 60x60 covers corners, height negative outside radius. But island geometry could extend under ocean. Fine. But if the plane is 60x60 square, outside radius height below sea. It may be visible? Covered by water alpha? Water opaque-ish. But island square edges under water could maybe not. Fine. However island "about 30-50 across" -> diameter maybe 40. Use radius function: baseRadius = 20 with noise varying. Height= max(0, (1 - d/r)^? * peak etc). Use multiple sine noise. Peak ~ 10. Need island shape at zero water. We can define height = 11 * smoothstep? Let's compute.

Let r = sqrt(x^2+z^2). coast radius maybe 20 + 3 sin(angle*3)+2 sin(angle*5+1). `edge = 20 + 3 sin(theta*3)+2 cos(theta*5+0.7)`. Height = peak * pow(max(0, 1 - r/edge), 1.4)? This gives at center peak = 10.5, at r=edge 0. But near edge slope. Add noise ripples: * (1 + 0.15 sin(x*0.5+z*0.3)). But be careful not below? Use displacement = peak * pow(max(0, 1 - r/edge), 1.6) + small noise smoothstep. Could create plateau? Need sand near water: color by height relative to sea (0). At height < 1 -> sand, 1-3 grass maybe, high rock. Vertex colors use color. Need geometry 60x60 maybe corners outside edge: max(0, ...)=0 at sea level; but then flat sea-level plane outside island at y=0 could z-fight with water. Better set vertices outside edge to negative depth (under water) to avoid plane at sea level. Height = -1.5 outside? Use if r>edge then y=-2.5*(r-edge)/? But geometry square, edge under water. Could hide. At shore height 0. For outside: `y = -0.8 * (r-edge)` clipped maybe -8. But water surface at waves, island under water; no issue. Need vertex colors for underwater sand/dark? Not visible. Could set color dark rock under. But island mesh receives shadows. Use material vertex colors.

Need island mesh geometry: PlaneGeometry(64,64,80,80) rotated before displacement? We can create with segments 96? Need performance. 96x96 ~ 9k vertices okay. Displace then compute normals. Do not rotate geometry? Use PlaneGeometry with XY then set position x,z? Easier create PlaneGeometry(64,64,96,96), rotateX(-PI/2); then for each vertex position.x,z compute y. Update position y. Then compute vertex normals. Then set colors. But PlaneGeometry rotated has positions y=0. Good. Need vertex normals recompute. `geometry.computeVertexNormals()`. Need color attribute.

Need if outside edge and y negative; color maybe dark. At underwater, no matter. To ensure island "about 30-50 units across", use base edge 22 => diameter 44. Good.

Need palms: At least 5. Curved trunk and crown leaves. "Draw ALL leaves of all palms as ONE InstancedMesh with at least 30 instances". Use one InstancedMesh for leaves. Need leaf geometry maybe PlaneGeometry(0.9, 0.25) with a shape? Could use curved leaf geometry from BufferGeometry. Simpler use PlaneGeometry(0.9, 0.3) positioned along? But leaves should look like palm fronds. Use custom leaf shape maybe a `PlaneGeometry(1.8, 0.35, 8, 1)` and in vertex shader? Wait InstancedMesh material can be MeshStandardMaterial. Need leaf geometry with local orientation. We can create a tapered leaf geometry via BufferGeometry manually. Or use PlaneGeometry with some curvature? Could use `Shape`/`ExtrudeGeometry`? Let's create a simple tapered blade geometry along +Z: vertices across width, a strip. But easiest: use PlaneGeometry(2.0, 0.35, 8, 1) with length along X? Need orient leaf outward from trunk. For each palm, place crown center at top; leaves radiate outward/downward. Instance matrix includes translation, rotation, scale. Use leaf geometry along local +Z maybe. A PlaneGeometry(0.35, 2.0, 1, 8) lies in XY plane length along Y. Need set leaf to extend horizontally? We can construct a leaf as a curved surface along local z? Maybe use custom BufferGeometry. Need "good-looking". Could use shape with midpoint raised and tip drooping, but single InstancedMesh can have leaf mesh geometry shaped. Build a leaf geometry in local coordinate along +Z (length 2), width tapering, slight arch. Use vertices: segments along length 8; for each segment, width = 0.35 * sin(pi * t)? maybe leaf broad at base, narrow tip. y = 0.1 * sin(pi*t)?? For arch. Need triangles. But instanced rotations can orient. Use BufferGeometry with positions and indices, normals computed. Material double-sided green MeshStandardMaterial. Each instance transform rotates leaf around y to angle. But leaves should droop: rotate about local X? We can set matrix compose position at crown, quaternion combining yaw and pitch. For each leaf, position = trunk top, rotation around y angle, tilt downward maybe rotation.x? If leaf geometry extends +Z in local, then rotate y to angle around trunk; pitch? Rotate around X to droop downward? If local +Z then rotating around X by + angle moves z downward? Rotate x: z -> y? y' = -z sin? for +θ, z positive goes y negative. So rotation.x = 0.2-0.5 rad droops. Use quaternion from Euler(droop, angle, 0) maybe order XYZ. But leaf geometry maybe along z with arch. Good.

Need create Palm trunks (curved) in Group. At least 5 palm trees. Trunk can be a TubeGeometry along CatmullRomCurve3 or CylinderGeometry segments? Requirement "curved trunk and crown of leaves". For trunk we can make TubeGeometry curve. Use 5-7 palms. Need maybe trunks cast shadows. Build each palm as group with trunk mesh + coconut? Crown all leaves as one InstancedMesh. Add leaves to scene, not palm groups? Expose __leaves. Fine. Need leaves sway by updating instance matrices every frame. Store base transforms and apply sinusoidal rotations/positions. Use `new THREE.Matrix4()` each frame. Need update `instanceMatrix.needsUpdate = true`. Ensure at least 30 instances: 6 palms * 9 leaves =54. Good.

Need leaf instance matrices. For each leaf i, store base position (world), yaw, droop, scale. Every frame compute sway angle = sin(t * 1.3 + phase) * 0.08; maybe wind direction influences. Use `const euler = new THREE.Euler(droop + sway, yaw + sway*0.5, sway*0.3, 'YXZ'?)`. Need matrix compose. For leaf geometry extends +Z; yaw rotates around Y. Droop rotation around X. Order? We can use quaternion multiply. Use `const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(...))`. Need not allocate too much? Fine. Could use temp objects.

Need trunks curved. Use CatmullRomCurve3 points from base to top with slight lean. TubeGeometry(curve, 8, 0.18, 6, false). Material brown. For each palm at island position. Need place on island slope at height computed. Choose positions within radius 18. Compute island heightAt for palm base. Need ensure 5 palms not underwater. Positions: (0,0)? Peak? Need base heights > 0.5. For positions radius 8-16. Use 6 palms. For each: base at (x,z), y=islandHeightAt(x,z), top? trunk leans. Use tube curve points world? We can create trunk geometry with world coordinates? We can create palm group? Simpler create trunk mesh with geometry curve in world coordinates with positions: base (x,y,z) up to top (x+leanX, y+height, z+leanZ). Then leaves crown at top. Trunk mesh added to scene or island group? Requirement island mesh or group as __island; palms can be in island group? If __island Group contains island mesh and palms? But island "receives shadows"; group okay. Expose island as Mesh or Group. We could set __island = islandGroup containing island terrain mesh and trunk meshes, but leaves separate InstancedMesh. __island receives shadows means terrain. Maybe expose islandGroup. But `__island` could be mesh for test; palms separate. Requirement: Expose the island (Mesh or Group) as __island; it receives shadows. We'll make islandGroup with terrain and trunk meshes? But trunks also. But test may check __island.receiveShadow? If Group doesn't have receiveShadow property? Group has no receiveShadow? Actually Object3D maybe has receiveShadow? No Mesh only. To be safe expose terrain mesh as __island (Mesh) and add palms separately. `__island.receiveShadow = true`. Good.

Need scene fog blends far ocean. Use `scene.fog = new THREE.FogExp2(0xbfd9e8, 0.0025)` or Fog(color, near, far). If fog density and sky? Use FogExp2. Need shader fog chunks support FogExp2? `#include <fog_fragment>` uses fogDensity if fog is FogExp2? The fog chunks use `fogFactor` if `USE_FOG` and `FOG_EXP2` define. ShaderMaterial fog true sets defines based on fog type. Good. Use FogExp2.

Need Sky addon setup. `Sky` uses ShaderMaterial with uniforms. Set turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition. Need sun direction. We'll define sun direction from elevation, azimuth. Need DirectionalLight matching. Sky sunPosition uniform is vec3 normalized? Actually sky shader uniform sunPosition: 3D vector in? It expects normalize? In examples: `sun.setFromSphericalCoords(1, phi, theta); sky.material.uniforms['sunPosition'].value.copy(sun);` then directional light position copy. `sun` vector normalized. Use elevation e.g. 12 degrees, azimuth 145 degrees? Need visible sun. Let's compute. `const sunDir = new THREE.Vector3(); sunDir.setFromSphericalCoords(1, MathUtils.degToRad(90 - elevation), MathUtils.degToRad(azimuth))`? In Three spherical, phi from y axis, theta from z? Example uses `phi = MathUtils.degToRad(90 - elevation); theta = MathUtils.degToRad(azimuth); sunPosition.setFromSphericalCoords(1, phi, theta);` Good. Set sky uniform `sunPosition.value.copy(sunDir)`. DirectionalLight position = sunDir * 80? But shadow camera covers island and boat. Could set `sunLight.position.copy(sunDir).multiplyScalar(100)` and target at (0,2,0). Need shadow camera orthographic covers area. DirectionalLight shadow camera is by default OrthographicCamera? DirectionalLightShadow.camera is OrthographicCamera. Need set left/right/top/bottom, near/far. The sun direction high enough. `sunLight.position.set(sunDir.x*100, sunDir.y*100, sunDir.z*100); sunLight.target.position.set(0,0,0); scene.add(sunLight.target)`. Shadow camera: `const cam = sunLight.shadow.camera; cam.left=-45; cam.right=45; cam.top=45; cam.bottom=-45; cam.near=1; cam.far=250; cam.updateProjectionMatrix(); sunLight.shadow.mapSize.set(2048,2048);` Need castShadow true. Shadow bias. Need lights: hemisphere. `HemisphereLight(0xcfe8ff,0x2b3b1e,0.6)`. maybe ambient.

Need boat cast shadows. All meshes. For water receives? Water maybe receiveShadow true? Custom ShaderMaterial receives shadows? ShaderMaterial doesn't include shadowmap chunks unless integrated; water doesn't need. Island receives shadow. Boat receives? Could set boat receiveShadow? maybe.

Need camera at exactly (35,12,35) lookAt (0,2,0). Need no controls. But resize aspect. Need maybe renderer.toneMappingExposure. Use ACESFilmicToneMapping. outputColorSpace = SRGBColorSpace. `renderer.shadowMap.type = THREE.PCFSoftShadowMap`. Set pixel ratio min(devicePixelRatio,2). Use `renderer.setSize(window.innerWidth, window.innerHeight)`. Append canvas.

Need __ready after first frame. Use setAnimationLoop. To set after first rendered frame, maybe `let frames = 0; renderer.setAnimationLoop(() => { ... renderer.render(...); if (!ready) { (window as any).__ready = true; } });` That sets after render. Good.

Need TypeScript strict. Need avoid noUnused? strict doesn't include noUnusedLocals? no, strict includes noImplicitAny, strictNullChecks etc. Can have unused? noUnusedLocals not in strict. But could define unused. Need declare window properties? `(window as any).__scene = scene;` fine. Need no errors with `renderer.setAnimationLoop` callback.

Need import addons. Use `Sky` from 'three/addons/objects/Sky.js'. Type declarations? In Three r160 types maybe addons not fully typed? 'three/addons/objects/Sky.js' may have d.ts? Actually three package has examples/jsm but types are in @types/three/examples/jsm/objects/Sky.d.ts. The import path 'three/addons/objects/Sky.js' maps? Modern three has `examples/jsm/objects/Sky.js`, and package exports `./addons/*` to `./examples/jsm/*`. Types? In package? The three npm package doesn't include types, uses @types/three. @types/three includes `examples/jsm/objects/Sky.d.ts` maybe not path `addons`. But TS resolution with `three/addons/objects/Sky.js` might find package exports and use `three/examples/jsm/objects/Sky` types via module declaration? Need likely. We can use `import { Sky } from 'three/addons/objects/Sky.js';` as instructed. Strict may complain no declaration if not. But standard challenge expects it.

Need possible issue: Sky's material uniforms type. Sky class d.ts from @types/three: 
```
export class Sky extends Mesh {
 constructor();
 material: ShaderMaterial;
}
```
We can access `sky.material.uniforms.sunPosition.value.copy(sunDir)` etc. Uniforms typed `{ [uniform: string]: IUniform }`. In @types, `ShaderMaterial.uniforms: { [uniform: string]: IUniform }`. Access by bracket is fine; value `any`? IUniform<T = any> value: T. `copy` on any? `any` okay. Strict noImplicitAny not if any. But `sky.material.uniforms.sunPosition.value.copy(sunDir)` property might not error because index signature? Accessing dot on index signature if no property? TS allows? For index signature, dot access unknown? It might error TS4111? No that's noPropertyAccessFromIndexSignature not in strict. But `sunPosition` is not known? With index signature, dot access is any. Good.
Need set sky uniforms maybe:
```
const skyUniforms = sky.material.uniforms;
skyUniforms['turbidity'].value = 3.5;
...
skyUniforms['sunPosition'].value.copy(sunDir);
```
`value` any; copy okay.

Need water shader. Need ensure WebGL2? GLSL1? ShaderMaterial default GLSL1. Use `varying` and `attribute`? Three automatically injects `attribute vec3 position;`? For ShaderMaterial, it prepends built-in attributes/uniforms. Need not declare `uniform mat4 modelMatrix` etc. Use `projectionMatrix`, `modelViewMatrix`, `viewMatrix` available? For ShaderMaterial, built-in uniforms: modelMatrix, modelViewMatrix, projectionMatrix, viewMatrix, normalMatrix, cameraPosition? Some built in. We can use `modelMatrix`, `viewMatrix`, `projectionMatrix`. For world position, compute `vec4 worldPosition = modelMatrix * vec4(displaced, 1.0);`. Then `gl_Position = projectionMatrix * viewMatrix * worldPosition`. Actually modelViewMatrix could. Use this. Need varying worldPosition. For normal, compute local gradient normal. Since plane rotated, local x,z horizontal. Good. But modelMatrix no rotation (geometry already rotated). Fine. Need maybe compute displacement per vertex. Since vertex position y=0. Use `vec2 p = position.xz;`. But after geometry rotateX, position.y=0. Good.
Need include fog chunks vertex. The standard `fog_vertex` uses `mvPosition` variable? It requires `vFogDepth = -mvPosition.z;` and uses `mvPosition`. We can compute `vec4 mvPosition = viewMatrix * worldPosition;` then `gl_Position = projectionMatrix * mvPosition;` and include fog_vertex. In vertex shader, after gl_Position? `#include <fog_vertex>` expects `mvPosition` defined. Good.
Need `#include <fog_pars_vertex>` before main? At top. For ShaderMaterial code:
```
precision highp float;
#include <common>
#include <fog_pars_vertex>
uniform float uTime;
uniform vec3 uSunDir;
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vHeight;
...
void main() {
 vec2 p = position.xz;
 float h=0.0; vec2 grad=vec2(0.0);
 // waves
 ...
 vec3 displaced = vec3(position.x, h, position.z);
 vec4 worldPosition = modelMatrix * vec4(displaced,1.0);
 vWorldPosition = worldPosition.xyz;
 vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
 vHeight = h;
 vec4 mvPosition = viewMatrix * worldPosition;
 gl_Position = projectionMatrix * mvPosition;
 #include <fog_vertex>
}
```
Potential fog_vertex expects `mvPosition` and `vFogDepth`; yes.

Need fragment:
```
precision highp float;
#include <common>
#include <fog_pars_fragment>
uniform vec3 uSunDir;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyTop;
uniform vec3 uHorizonColor;
uniform float uTime;
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vHeight;
void main() {
 vec3 N = normalize(vNormal);
 vec3 V = normalize(cameraPosition - vWorldPosition); // cameraPosition built-in uniform?
 vec3 L = normalize(uSunDir);
 float fresnel = pow(1.0 - max(dot(N, V), 0.0), 4.0);
 ...
 vec3 R = reflect(-V, N);
 vec3 skyReflect = mix(uHorizonColor, uSkyTop, smoothstep(-0.1,0.7,R.y)); // or based on R.y
 vec3 waterBase = mix(uDeepColor, uShallowColor, smoothstep(-0.4, 1.2, vHeight));
 // foam: crest and shore
 float crest = smoothstep(0.45, 0.95, vHeight) * smoothstep(0.6, 0.2, abs? )
```
Need crest foam. Height range ±0.9, threshold maybe 0.55. Use `float crestFoam = smoothstep(0.55, 0.95, vHeight);` But wave height local maybe 0.9. Need foam near crests. Add noise? Could use sine. `foam = smoothstep(0.58, 0.9, vHeight) * smoothstep(0.4, 0.0, dot(N,V)?)` etc. Shore foam near island: `float d = length(vWorldPosition.xz); float shore = smoothstep(31.0, 21.0, d) * smoothstep(23.5, 20.0, d)?` Wait we want near island edge (radius ~edge 22) foam. Use `float shoreMask = smoothstep(30.0, 23.0, d) * (1.0 - smoothstep(19.0, 21.0, d))`? Actually ring 19-30. But island sits over center; water visible around shore. Use `float shore = smoothstep(30.0, 24.0, d) * smoothstep(18.0, 23.0, d)`? Let's design: d between 18 and 30. `float shoreBand = smoothstep(32.0, 25.0, d) * smoothstep(17.0, 24.0, d)`; at d=24 both around? smoothstep(32,25,24)=1, smoothstep(17,24,24)=1, at d=30: smoothstep(32,25,30)=~0.28, second=1, at d=20: first=1, second=smoothstep(17,24,20)=~0.18 => low. So ring around 24-30. But island edge ~22, water line at d ~22. Good. Could use actual island edge not available in shader. But approximate. Foam near shore plus crest. 
Need foam color white-ish and maybe noise based on sin(vWorldPosition.x * 2.3 + time * etc). Use `float foamPattern = smoothstep(0.2, 0.9, sin(vWorldPosition.x*2.1+uTime*1.7)*sin(vWorldPosition.z*1.8-uTime*1.3)*0.5+0.5);` Then mix.

Need specular: `float spec = pow(max(dot(R, L),0.0), 120.0) * 2.5;` plus broad `pow(max(dot(N,H),0),80)` where H = normalize(L+V). Use both. Water base with fresnel reflection: `vec3 color = mix(waterBase, skyReflect, clamp(fresnel*0.8 + 0.15, 0.0,1.0)); color += vec3(1.0,0.92,0.75)*spec;` Add sun highlight.
Need tone mapping and colorspace chunks. In ShaderMaterial fragment, `#include <tonemapping_fragment>` transforms gl_FragColor. `#include <colorspace_fragment>`.
Need fog after tonemapping? Usually `#include <fog_fragment>` before tonemapping? Standard material includes fog before tonemapping? In MeshStandardMaterial fragment order: `#include <opaque_fragment>`? Actually meshphysical: after output color, `#include <tonemapping_fragment>`, `#include <colorspace_fragment>`, `#include <fog_fragment>`, `#include <premultiplied_alpha_fragment>`, `#include <dithering_fragment>`. Wait fog after colorspace? Hmm in three, fog is applied before tonemapping? Let's recall MeshStandard fragment:
```
#include <opaque_fragment>
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
#include <premultiplied_alpha_fragment>
#include <dithering_fragment>
```
Actually fog_fragment after colorspace? I think fog applied last. If so fog color in sRGB? Hmm. But we can include fog_fragment after colorspace to match. Or include before tonemapping. Need fog blends far ocean to horizon. Use fog color maybe same as horizon. If fog after colorspace, fogColor is in linear? Wait scene.fog color converted to linear? The fog uniform probably linear. Standard includes fog before tonemapping? Let's check known three shader chunk order in meshphysical.glsl.js:
```
#include <opaque_fragment>
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
#include <premultiplied_alpha_fragment>
#include <dithering_fragment>
```
Yes fog after colorspace. So fogColor is maybe linear? Actually fog_fragment does `gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );` after colorspace conversion, so fogColor must be converted? In WebGLMaterials refreshFogUniforms, `uniforms.fogColor.value.copy(fog.color);` three Color is linearized by ColorManagement? Color set from hex is converted to linear? Since r152, Color stores linear-sRGB. But fogColor uniform maybe needs output sRGB? In standard shader they include fog after colorspace but fogColor linear? This seems bug? Actually fog fragment maybe before tonemapping? Let's not worry. Could set scene.fog color to horizon sRGB and include fog after colorspace. It might produce expected. But use `#include <fog_fragment>` before tonemapping? We can control. For custom shader, include fog_fragment before tonemapping and colorspace: then fogColor linear, correct. But standard includes fog after color? Hmm. Use before tonemapping for physically correct. Does `fog_pars_fragment` require `vFogDepth`; yes. Then:
```
gl_FragColor = vec4(color, 1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
```
To match built-in maybe after. But if fog color mismatch may not be horrible. Use after colorspace with fog color set to sky horizon (sRGB-ish) perhaps. Actually Color from hex is linear, but if applied after sRGB output, dark. We can set fog color to a bright linear? Hmm. But fog is only far ocean; could just set `scene.fog = new THREE.Fog(0xbfd6e6, 80, 260);` and shader include fog before tonemapping? The fog uniform Color is linear. With ACES tone mapping, should produce. Let's use custom ordering:
```
vec3 color = ...
gl_FragColor = vec4(color, 1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
```
If standard does same, okay. To avoid mismatch, use fog color maybe `new THREE.Color(0xa8c8dd)` which is linear? The fog applied after colorspace; if fog color linear, appears dark. But standard three does this, so it must work? Actually in three, ColorManagement converts hex to linear working color, fog uniform is linear, but then fog applied after colorspace? Hmm maybe in standard, fog_fragment is before tonemapping_fragment? Let’s verify. In three r160 meshphysical.glsl.js: 
```
#include <opaque_fragment>
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
```
I recall yes. But fogColor uniform maybe output encoded? `refreshFogUniforms` uses `uniforms.fogColor.value.copy(fog.color);` Color is linear? But `Color` hex from constructor with ColorManagement enabled converts sRGB to linear. Yet when assigned to uniform, WebGLUniforms uploads linear. Fog after colorspace means it mixes sRGB output with linear color, which would look dark. Is there `color_space` for fog? Hmm maybe ColorManagement conversion? Let me think: In three, fog color is not converted? Actually `Color.setHex(hex)` calls `ColorManagement.toWorkingColorSpace(this, SRGBColorSpace)` if colorSpace arg default. So yes linear. But examples show fog works. Maybe fog_fragment is before colorspace. Let's check chunk order from memory: MeshBasicMaterial fragment:
```
#include <opaque_fragment>
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
#include <premultiplied_alpha_fragment>
#include <dithering_fragment>
```
I've seen fog last. But maybe `fogColor` uniform is set with `fog.color` in linear but fog last is intended because tone mapping doesn't affect fog? It might still be okay because fog color visually dark? Hmm. In modern three, fog color is linear and fog last indeed? Let me search memory: In three.js WebGLProgram, fog uniforms are included in fragment. In `fog_fragment.glsl.js`: `gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );`. Many custom shaders include fog after colorspace. They set `fogColor` from scene.fog.color. So it seems standard. The fogColor might be in linear but after output sRGB; maybe they don't care. Actually maybe `colorspace_fragment` converts to output colorspace, and `fogColor` uniform is also converted? RefreshFogUniforms may do `uniforms.fogColor.value.copy( fog.color );` and then if material.fog? no conversion. Hmm.

Could avoid built-in fog in custom water and implement custom fog with our own uniform `uFogColor` in sRGB? But scene.fog required. We can use scene.fog for other objects. For water, implement custom fog manually with `uFogColor` and distance. But requirement scene.fog blends far ocean. Built-in fog can be used by island/boat materials, and water custom fog matches. But test likely checks scene.fog exists. We can implement custom fog using scene fog values. However in shader material, can include fog. Simpler use built-in chunk and scene.fog. Accept.

Need camera and fog. If fog far 260, ocean 600 size extends beyond, far edges fade. Good.

Need water color and sun. Use directional light sun direction. Need `uSunDir` normalized from sunDir. Use sunDir maybe (0.5,0.5,0.3). Ensure visible sky sun. Let's choose elevation 18°, azimuth 140°. Then sunDir y ~ sin(18)=0.309, horizontal cos =0.951. setFromSphericalCoords(1, phi=90-18=72°, theta=140°): x = sin(phi)*sin(theta)? Let's recall Three Spherical: 
```
x = radius * sin(phi) * sin(theta)
y = radius * cos(phi)
z = radius * sin(phi) * cos(theta)
```
phi polar from y. phi=72°, sin=.951, y=cos72=.309; theta=140°, sin=.643, cos=-.766. x=.611, z=-.728. So sun direction (0.611,0.309,-0.728). Light from that direction. Camera at (35,12,35) looking origin, sun behind? If sun z negative (toward -z), camera z positive looking toward origin, sun maybe in front left? The sun visible? Sky dome will show. Directional light position positive from sun? If sunDir points from scene to sun, sun position = sunDir * 100. Light shines from sun to scene. Good.
Need shadow camera covers island and boat: camera from sun side. Set ortho 55. maybe enough.

Need palms. Let's design islandHeightAt function. Need match island geometry exactly. Use function:

```
function islandHeightAt(x: number, z: number): number {
 const r = Math.hypot(x, z);
 const theta = Math.atan2(z, x);
 const edge = 21.0 + 3.2*Math.sin(theta*3.0 + 0.7) + 1.7*Math.cos(theta*5.0 - 0.4);
 if (r >= edge) {
   const d = r - edge;
   return -Math.min(8, 0.35 + d*0.45); // below water
 }
 const t = 1 - r/edge;
 const base = 10.5 * Math.pow(t, 1.55);
 const ridge = 1.8 * Math.max(0, Math.sin(x*0.22 + z*0.17 + 0.9)) * Math.pow(t, 3.0);
 const bump = 0.9 * Math.sin(x*0.55) * Math.cos(z*0.45) * Math.pow(t, 2.2);
 return Math.max(-0.4, base + ridge + bump);
}
```
At center r=0, t=1, base=10.5; ridge adds 1.8*sin(.9)=1.4; bump maybe; peak ~12. Good within 5-15. At edge near r=edge, t=0, base=0; returns 0. Outside negative. At r small, okay. Near water sand if height <0.9. But at edge height 0. Need not too steep. Peak 12.0. Island diameter about edge*2 ~42-48. Good.
But with ridge at center may exceed 15? base 10.5 + ridge 1.4 + bump maybe 0.9 =12.8. Good.
Need island geometry with 64x64 plane. Use 64 size. But edge ~21, corners 45 -> underwater. Fine. Maybe 72x72? Need "about 30-50 across"; 64 square covers; island edge 21 => 42 across. Good.

Need vertex colors:
```
const colorSand = new THREE.Color(0xc9b27a);
const colorWetSand = new THREE.Color(0x8f7652);
const colorGrass = new THREE.Color(0x3d7a36);
const colorRock = new THREE.Color(0x77705e);
const colorUnderwater = new THREE.Color(0x2b3a2f);
```
For each vertex y:
- if y < -0.4: underwater dark (not visible)
- if y < 0.8: wet sand/sand: mix wet sand and sand based on y.
- y 0.8-3.5: sand to grass? Actually sand near water at heights below 1.2, grass above 1.8. `mix(sand, grass, smoothstep(0.9,3.0,y))`.
- y > 5: rock. `mix(grass, rock, smoothstep(5.5,9.5,y))`.
But at peak rock. Add vertex noise variation.
Need island terrain mesh receive shadows. Set castShadow maybe true? Island casts shadows (palm shadows). Requirement receives shadows. We set `receiveShadow = true; castShadow = true` maybe. With vertex colors and MeshStandardMaterial.

Need palm placement: choose positions relative to island in radius maybe 6-17. Need y height. At e.g. (0.0?), peak maybe rock. Trees should be lower. Use positions:
(-6,-2), (5,-7), (-9,8), (8,9), (13,-3), (-12,-10)? Need ensure r < edge and y around >1.5. Let's compute rough edge at angle. For r 15, t=1-15/edge ~0.3, base 10.5*0.3^1.55 ~1.6; plus; y maybe 2. Good. Need height >1.0. Use radius 8-16. Use 6 palms. Some near center high. Fine.
Need palm trunk curve. For each palm base position. Height of trunk 4.5-6.5. Lean x,z. Use CatmullRomCurve3 with points from base y to top. Since island height y. Use world coords:
```
const p0 = new THREE.Vector3(x, y+0.1, z);
const p1 = new THREE.Vector3(x+leanX*0.25, y+height*0.35, z+leanZ*0.25);
const p2 = new THREE.Vector3(x+leanX*0.55, y+height*0.68, z+leanZ*0.55);
const p3 = new THREE.Vector3(x+leanX, y+height, z+leanZ);
const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
const trunkGeo = new THREE.TubeGeometry(curve, 8, 0.16, 6, false);
const trunk = new THREE.Mesh(trunkGeo, trunkMat); trunk.castShadow = true; trunk.receiveShadow = true; islandGroup? 
```
If we add trunks to scene, can also have base at island. Leaves instanced. Need crown center at top p3. Add perhaps coconuts as small spheres? optional. At least 5 palm trees. We'll create 6.

But if we expose __island as terrain mesh, palm trunks are separate. Fine. But visually palms. Could add trunks to scene. Need all leaves one InstancedMesh. Use leaf count = palms.length * 10 = 60. At least 30. Leaf geometry.
Leaf geometry creation. Need implement manually and ensure normals.

Let's create a curved tapered leaf along +Z:
```
function createLeafGeometry(): THREE.BufferGeometry {
 const segments = 8;
 const positions: number[] = [];
 const indices: number[] = [];
 for (let i=0;i<=segments;i++){
   const t = i/segments;
   const z = t * 2.0;
   const width = 0.36 * Math.sin(Math.PI * Math.min(1, t*1.2))? 
   // width base maybe 0.25? Need taper at tip 0, broad middle.
   const w = 0.38 * Math.sin(Math.PI * t) + 0.08 * (1-t); // at base .08, mid .46, tip 0
   const y = -0.22 * t*t + 0.07 * Math.sin(Math.PI*t); // arch
   positions.push(-w, y, z);
   positions.push(w, y, z);
 }
 for i 0..segments-1: indices push left_i, right_i, left_next? Need winding. Use triangles:
 // quad between i and i+1: left_i, right_i, right_next; left_i, right_next, left_next?
 indices.push(2*i, 2*i+1, 2*(i+1)+1, 2*i, 2*(i+1)+1, 2*(i+1));
```
But if y arch and width. Need normals computed. MeshStandardMaterial side: THREE.DoubleSide. Leaves should be visible both. Good.
Leaf local extends +Z; at t=1 z=2.0. Width. Droop via rotation.x? 
Use Matrix4 compose at crown. For each leaf:
```
const yaw = angle + Math.sin(...)? 
const droop = 0.2 + Math.random()*0.25; // rotation around X
const scale = 0.8+...
const quat = new THREE.Quaternion().setFromEuler(new THREE.Euler(droop, yaw, 0, 'YXZ'?))
```
Need careful order. We want orient leaf around Y then droop. If use Euler(droop, yaw, roll, 'YXZ')? Three Euler order 'YXZ' means rotations applied in order? The matrix is R = Ry * Rx * Rz? Actually Euler order defines multiplication. For leaf, yaw first then pitch? We can compose quaternions manually:
```
const qYaw = new THREE.Quaternion().setFromAxisAngle(Y_AXIS, yaw);
const qDroop = new THREE.Quaternion().setFromAxisAngle(X_AXIS, droop);
const q = qYaw.multiply(qDroop);
```
Rotating leaf by q: local z after droop tilts down then yaw around world? q = qYaw * qDroop. Good. But need avoid modifying shared. Use temp.

In animation, sway: `angle = baseYaw + Math.sin(waveTime*1.5 + phase) * 0.08; droop = baseDroop + Math.sin(waveTime*2.0 + phase*0.7) * 0.03;` Use temp matrix compose. Then `leaves.setMatrixAt(i, mat)`. `instanceMatrix.needsUpdate = true`. Note InstancedMesh has `instanceMatrix.setUsage(THREE.DynamicDrawUsage)`. Good.
Need leaf material color variation? InstancedMesh supports per-instance colors via `setColorAt` (requires material vertex?); Could use `instanceColor` for varied greens. Use `const leafColors =`; `leaves.setColorAt(i, color)`. Need material `vertexColors`? For InstancedMesh instanceColor, Three multiplies if material supports? MeshStandardMaterial uses `USE_INSTANCING_COLOR` when instanceColor exists. Set colors. Need call `leaves.instanceColor!.needsUpdate = true`? instanceColor property `InstancedBufferAttribute | null`. Use optional check. Good.

Need boat build. Need use at least 3 meshes in one group. Let's create group with hull mesh, deck, cabin, mast, sail, boom, maybe keel. All in Group. Hull can be a custom BufferGeometry built from a box? Maybe build hull as a `BoxGeometry(1.8, 1.0, 4.0)` with material wood, but looks blocky. We can use `CylinderGeometry`? Could use `ExtrudeGeometry` from a shape outline, but primitive? Still okay. Let's build a nicer hull via `CapsuleGeometry`? CapsuleGeometry(0.75, 2.8, 8, 16); rotateX? Capsule extends y; rotate around X to align length z? Capsule long axis y, rotateX(PI/2) to length z. Then scale x to width? Capsule gives rounded hull. But boat hull shape maybe elongated capsule with flat top. We can use `new THREE.CapsuleGeometry(0.7, 2.6, 8, 16);` rotateX(Math.PI/2) so length z; scale (1.2,0.8,1)? Capsule length total 2.6+2r=4.0 along z. Height after rotate: original radius in x/z? Original capsule axis y; after rotate X, axis z. Cross-section radius 0.7 in x/y? After rotation, radius in x/y? Actually rotateX sends y to z, z to -y; radius remains in x and z, so vertical height becomes 1.4, width 1.4. Need hull height ~1.0; scale y 0.7. Could use hull capsule and deck. But capsule has rounded bottom and top; hull not flat. Could set hull mesh with CapsuleGeometry, but it looks submarine. Maybe okay. Better use a custom hull geometry from box vertices with tapered bow and stern. But requirement primitives; custom is okay? They said built from primitives, hull can be ExtrudeGeometry. Use BoxGeometry is primitive. We can set hull as BoxGeometry and add a bow cone (ConeGeometry) rotated? At least 3 meshes. That can look okay.

Let's build hull using `BoxGeometry(1.8, 1.0, 4.0)`, with material dark wood. Add a bow wedge using `CylinderGeometry(0.0, 0.9, 1.6, 4, 1, false)`? Hmm. A cone as bow at front, rotated? ConeGeometry(0.9,1.6,4) has base radius, apex. Could place at front z=2.0, rotate X=PI/2? Cone axis y, to point along z: rotateX(Math.PI/2) makes apex toward? Cone apex at +y? CylinderGeometry? ConeGeometry base at y=-height/2, apex at +height/2. RotateX(PI/2): +y -> +z? rotation X: y' = y cos - z sin =0, z' = y sin + z cos = y, so apex +z. Good. Place cone at z=2.1 with height 1.2; base radius .9. But cone base at z=1.5, apex at z=2.7. Could be bow. But shape weird. Use hull box length 3.3 from z=-1.65 to 1.65, bow cone from z=1.65 to 2.3. Boat total 4.0. Great.
Need hull maybe include multiple meshes: main hull box, bow cone, deck box, cabin box, mast cylinder, sail plane, boom cylinder. Group. All cast shadow.
Need boat size ~4 units long, width 1.8, height 1.0. Add deck above hull: BoxGeometry(1.5,0.15,3.0) at y=0.55. Cabin: BoxGeometry(1.1,0.8,1.0) at y=1.05, z=-0.5. Mast: CylinderGeometry(0.08,0.08,3.2,8) at y=2.4? Need coordinate relative group origin? Let's set boat group origin at water line (y=0). Hull center y=0.2? Boat height offset constant maybe +0.55. If hull bottom below water? In real boat hull partly submerged. Group y = heightAt + 0.55; then hull center y=0.4? Let's set hull center y=0.35. If group origin at waterline+offset? Suppose group.position.y = heightAt + 0.45. Hull local center y=0.2, so world center above surface by 0.65. Hull height 0.9, bottom at -0.25? Actually bottom 0.2-0.45=-0.25 relative group; world bottom = heightAt+0.2, above surface? Hmm if group y is heightAt+0.35, hull bottom = heightAt+0.35+0.2-0.45=heightAt+0.1. Good not submerged. Need hull sits above water slightly. Maybe offset 0.3 and hull local center -0.1? Let's set group.position.y = heightAt + 0.45. Hull mesh local y = -0.05, height 0.9 => bottom = 0.45-0.05-0.45=heightAt+0.0, top heightAt+0.85. Nice waterline at hull bottom. Boat floats.
Let's define:
- hull box: size (1.8,0.9,3.2), local position y=0.0? bottom -0.45 world heightAt+0.0 if group offset 0.45. Good. center at group y. So hull bottom at y=heightAt. Hull top heightAt+0.9. Group origin is hull center? Then group.position.y = heightAt+0.45. Good.
- bow cone: size height 1.2, radius 0.9, rotate to +z, position z=1.6? Wait hull from z -1.6 to +1.6. Bow cone base at z=1.6, apex z=2.8. Use ConeGeometry(0.9,1.2,4); rotateX(Math.PI/2); position z=2.2? Cone center y? After rotation, apex z = +0.6 from center, base z=-0.6. Place center z=2.2: base z=1.6, apex z=2.8. Hull total length from -1.6 to 2.8 =4.4. Requirement about 4 units; okay maybe reduce. Hull length 2.8 from -1.4 to1.4; bow cone height 1.1 center z=1.95: base 1.4 apex 2.5; total 3.9. Good. Set hull BoxGeometry(1.7,0.85,2.8) at z=-0.1? center? Let's set hull z maybe -0.2? Hmm.
Simpler: hull box length 2.8 center z=-0.1, extents -1.5 to1.3. Bow cone center z=1.85, base z=1.3, apex z=2.4; stern z=-1.5; overall 3.9. Good. Width 1.7.
- deck: box (1.25,0.12,2.2) at y=0.5,z=-0.4.
- cabin: box (0.85,0.6,0.9) at y=0.85,z=-0.9.
- mast: cylinder radius .07 height 3.0 at y=2.3,z=0.1 maybe. Mast base at 0.8? Top 3.8. Boat 4 long, mast okay.
- boom: cylinder radius .05 height? CylinderGeometry(0.05,0.05,1.6,8) rotateZ? Actually boom horizontal along x? Need sail triangular plane. Use sail with BufferGeometry triangle? A triangular sail via `BufferGeometry` vertices. Requirement primitives? sail can be custom. Mesh with double-sided white material. Add mast and sail. For a sail plane, create BufferGeometry triangle from mast top to boom etc. Or use `PlaneGeometry(1.2,2.0)` rotated. A triangular sail looks better. Build BufferGeometry with three vertices:
```
const sailGeo = new THREE.BufferGeometry();
const vertices = new Float32Array([
  0, 3.8, 0.1, // top of mast? in local
  0, 1.0, 1.2, // boom end?
  0, 1.0, 0.1 // mast base? 
]);
```
But need normal maybe. Sail plane x=0? Actually mast at x=0, z=0.1; sail behind? Triangle in YZ plane. Need DoubleSide. Add with group. It will cast shadow. Maybe use a curved sail by plane? Simpler triangle.

Need boat orientation initial. group.rotation.y maybe slight. But pitch/roll set each frame. If set rotation.x/z, preserve y. Use `boat.rotation.set(pitch, yaw, roll);` but yaw maybe from drift path heading? Requirement floating at about (12,0,14). Use yaw = Math.atan2(dx, dz)? For drifting, could compute heading. But group.rotation.set(pitch, yaw + 0.3, roll). Fine. Need not move? Use slow drift. If yaw changes, boat orientation. Could keep yaw fixed 0.2. Maybe drift path. We can compute heading from derivatives of drift to make boat face motion. But motion slow. Let's do:
```
const boatX = 12 + 2.2*Math.sin(t*0.025);
const boatZ = 14 + 2.0*Math.sin(t*0.018 + 0.4);
const dx = 2.2*0.025*Math.cos(t*0.025);
const dz = 2.0*0.018*Math.cos(t*0.018+0.4);
const yaw = Math.atan2(dx, dz); // if forward +z
```
Boat forward local +z. Yaw positive rotates +z toward +x? Rotation Y: x'=x cos + z sin; z'=-x sin+z cos. For local +z, yaw θ -> x'=sin θ, z'=cos θ. So heading x,z = (sinθ, cosθ). `atan2(dx,dz)` gives yaw. Good. But initial dx/dz maybe; okay. However boat pitch/roll based on local orientation? Sampling in front/behind/beside in world axes? Requirement sample heightAt in front, behind and beside hull. If boat yaw not zero, samples should be along boat's forward/side directions in world. We can compute forward vector from yaw and side. Better:
```
const forwardX = Math.sin(yaw); const forwardZ = Math.cos(yaw);
const rightX = Math.cos(yaw); const rightZ = -Math.sin(yaw)? 
```
Right local +x rotated by yaw: (cosθ, -sinθ). Then sample front = boat pos + forward*2.0, back = pos - forward*2.0, right = pos + right*1.0, left = pos - right*1.0. Use heightAt. Pitch = -atan2(hFront - hBack, 4.0)? Roll = atan2(hRight - hLeft, 2.0). Use boat position. Need orientation includes pitch and roll; yaw.

Need heightAt uses same wave time. Need expose `__ocean` object:
```
interface OceanAPI { heightAt(x:number,z:number,t:number):number; time():number; }
(window as any).__ocean = { heightAt, time: () => oceanTime };
```
Need define `heightAt` before? use `function heightAt(x: number,z:number,t:number):number`. Shader uses same wave constants. Need ensure constants match exactly. Define wave config array:
```
type Wave = { dirX: number; dirZ: number; amplitude: number; wavelength: number; speed: number; phase: number };
const waves: Wave[] = [
 { dirX: 0.8, dirZ: 0.6, amplitude: 0.36, wavelength: 18.0, speed: 1.1, phase: 0.0 },
 ...
];
```
Need speed in shader: phase = dot(p, dir)* k - speed*t. Define k = 2π/wavelength. `speed` units rad/s? Use direct. heightAt:
```
function heightAt(x,z,t) {
 let y=0;
 for (const w of waves) {
   const k = 2*Math.PI / w.wavelength;
   const dot = w.dirX*x + w.dirZ*z;
   y += w.amplitude * Math.sin(dot*k - w.speed*t + w.phase);
 }
 return y;
}
```
Wave amplitude sum .36+.28+.18+.12 =0.94, crest-to-trough 1.88. Good. Need directions normalized. Use arrays with normalized dirs. Could wave direction lengths 1. We supply normalized. Wavelength 18, 11, 7, 5? Speeds 1.0, 1.5,2.2,2.9? The small wave speed maybe. We need "different directions, wavelengths and speeds." Good. Use 4 waves. Add maybe 5th ripple? But heightAt match. Use 4. Need clearly visible. Vertex shader uses same constants. To avoid manual mismatch, can inject as uniforms array? But heightAt JS can loop. Shader can have hardcoded const arrays. Need maybe generate shader string from same waves programmatically to avoid mismatch. Good idea: Build vertex shader string with wave constants embedded. But heightAt uses same array. Could generate GLSL function lines from waves. This ensures match. But code complexity. We can just hardcode matching. Need no errors.

Need shader with waves. Use `uniform float uTime;` and hardcoded wave function. We'll write:
```
float waveHeight(vec2 p, float t, out vec2 grad) {
  float h=0.0;
  grad=vec2(0.0);
  // wave 1
  float k = 6.2831853 / 18.0;
  vec2 d = vec2(0.8,0.6);
  float ph = dot(p,d)*k - 1.05*t + 0.0;
  float c = cos(ph);
  h += 0.36*sin(ph);
  grad += 0.36*k*d*c;
  ...
  return h;
}
```
Need dirs normalized. Wave1 dir (0.8,0.6) length 1. Wave2 ( -0.6,0.8) length 1. Wave3 (0.95,-0.31) maybe length 1? 0.95^2+.31^2=0.9025+0.0961=0.9986 not exact. Use (0.96,-0.28) length sqrt(.9216+.0784)=1.0. Good. Wave4 (-0.35,-0.9367)? Need length. Use (-0.5,-0.866) length 1. Nice. Wavelengths 20, 13, 9, 6.5. Speeds 1.1, 1.7, 2.3, 3.0. Amplitude 0.35,0.27,0.18,0.12. Sum .92. Good.
Need include in JS:
waves = [
 {dx:0.8,dz:0.6,a:0.35,wavelength:20,speed:1.05,phase:0.3},
 {dx:-0.6,dz:0.8,a:0.27,wavelength:13,speed:1.65,phase:1.7},
 {dx:0.96,dz:-0.28,a:0.18,wavelength:9,speed:2.25,phase:0.9},
 {dx:-0.5,dz:-0.866,a:0.12,wavelength:6.5,speed:3.0,phase:2.6}
]
```
Sum 0.92, crest-to-trough 1.84. Good. HeightAt exactly.

Need maybe ocean vertex shader "Gerstner" requirement? Sum of sine directional waves satisfies "Gerstner or sine". Good.

Need normal. HeightAt derivative JS not exposed but used for boat? Not. Shader normal computed. Good.

Need ocean mesh position? PlaneGeometry centered origin, rotateX. It spans 600x600 center origin. Set at y=0? Vertex displacement in shader. Mesh position (0,0,0). Good.

Need water receives fog. Use `fog: true`. Need maybe uniforms for fog? `#include <fog_pars_vertex>` and fragment. Good.

Need ocean ShaderMaterial with `side: THREE.DoubleSide`? Ocean viewed from above; default FrontSide okay. But when camera near water? Fine. DoubleSide no. Need depthWrite true. Transparent? No. Use opaque. `transparent: false`.

Need maybe `geometry` normals? Shader computes. Good.

Need sky dome. With Sky addon, set scale 450000. Add scene. `sky.material.depthWrite = false`? Sky usually set. Need include scene fog? Sky material should not fog. Not matter. Need sky visible. It has sunPosition. Fine.

Need sun light and sky uniform same direction. Need use `sunDir` vector. Directional light position `sunDir.clone().multiplyScalar(120)`. `sunLight.target.position.set(0,2,0)`? But directional light direction from position to target. `sunLight.target` should be added to scene. If target at (0,0,0). Use target (0,2,0). Shadow camera covers. Need `sunLight.castShadow = true`. shadow map 2048. `sunLight.shadow.camera` typed OrthographicCamera? In TypeScript, DirectionalLightShadow.camera is OrthographicCamera. Good. Need set `cam.left`, etc. Use maybe `sunLight.shadow.camera.left = -55`. `updateProjectionMatrix()`. Set bias -0.0005? `sunLight.shadow.normalBias = 0.02`.
Need ambient `HemisphereLight`. Maybe use `new THREE.HemisphereLight(0xbfe3ff, 0x5b6b3a, 0.55)`. Need add.

Need renderer. `renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;` `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15; renderer.outputColorSpace = THREE.SRGBColorSpace;` Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));`. Then setSize. Append `document.body.appendChild(renderer.domElement);` Canvas maybe full screen; CSS? We can set style maybe. No HTML. Need body margin? Could set document.body.style.margin = '0'; document.body.style.overflow='hidden'; renderer.domElement.style.display='block'; Fine.

Need resize handler update camera.aspect and renderer.setSize. Could also update pixel ratio? just size.

Need camera lookAt(0,2,0) exactly. `camera.position.set(35,12,35); camera.lookAt(0,2,0);` That sets camera rotation. No controls. Need keep view. Good.

Need ready after first frame. Implement:
```
let firstFrame = true;
renderer.setAnimationLoop(() => {
  const now = performance.now();
  const dt = Math.min(0.05, (now - last)/1000);
  last = now;
  oceanTime += dt;
  ...
  renderer.render(scene, camera);
  if (firstFrame) { (window as any).__ready = true; firstFrame=false; }
});
```
But `__ready` should be set after first frame rendered. Set after render. Good.
Need initial last? If set `last = performance.now()` before loop, first dt small. Good.

Need animation: ocean shader uTime updated. `waterMaterial.uniforms['uTime'].value = oceanTime;` Need typed. `const waterUniforms: { [key: string]: THREE.IUniform } = waterMaterial.uniforms;` But IUniform maybe `THREE.IUniform` exported? In @types/three, IUniform is exported? Yes `IUniform<T = any>`. Could use bracket and `.value`. Use `waterMaterial.uniforms.uTime.value = oceanTime;` This property may be `any`. With strict, okay? Dot access on index signature not error unless noPropertyAccessFromIndexSignature. Not in strict. Fine.
Need sky uniform update only once.

Need boat update. Need use `heightAt` for samples. Need compute y. `const hCenter = heightAt(boatX, boatZ, oceanTime); boat.position.set(boatX, hCenter + 0.45, boatZ);` Pitch/roll. Need boat rotation. Compute:
```
const hF = heightAt(boatX + fwdX*2.0, boatZ + fwdZ*2.0, oceanTime);
const hB = heightAt(boatX - fwdX*2.0, boatZ - fwdZ*2.0, oceanTime);
const hR = heightAt(boatX + rightX*1.0, boatZ + rightZ*1.0, oceanTime);
const hL = heightAt(boatX - rightX*1.0, boatZ - rightZ*1.0, oceanTime);
const pitch = -Math.atan2(hF - hB, 4.0);
const roll = Math.atan2(hR - hL, 2.0);
boat.rotation.set(pitch, yaw, roll);
```
Need note rotation order default 'XYZ'. If yaw then pitch order? Default Euler order XYZ means rotation matrix = Rx * Ry * Rz? Actually Three Euler order XYZ applies? The rotation order maybe R = Rz * Ry * Rx? Need not matter. But yaw + pitch. Use `boat.rotation.order = 'YXZ'` perhaps to yaw first, then pitch/roll. In Three, Euler order 'YXZ' means? For orientation, if we want yaw then pitch, set order 'YXZ'. Need set `boat.rotation.order = 'YXZ'` after creation. But then rotation.set(pitch, yaw, roll) with order YXZ computes Ry * Rx * Rz? This is good. Then pitch local x after yaw. Roll local z. Use. Good.
Need boat child meshes cast shadows. Iterate `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });` strict, obj is Object3D. `instanceof THREE.Mesh` works. Need also maybe sail double side. Good.

Need island geometry. Need `const islandGeo = new THREE.PlaneGeometry(64,64,96,96); islandGeo.rotateX(-Math.PI/2);` Then positions. Need types: `const pos = islandGeo.attributes.position as THREE.BufferAttribute;` Or `islandGeo.attributes.position` type maybe `BufferAttribute | InterleavedBufferAttribute`. With strict, property maybe `BufferAttribute`. We can cast. Need write:
```
const posAttr = islandGeo.getAttribute('position') as THREE.BufferAttribute;
const colors = new Float32Array(posAttr.count * 3);
for (let i=0; i<posAttr.count; i++) { const x = posAttr.getX(i); const z = posAttr.getZ(i); const y = islandHeightAt(x,z); posAttr.setY(i,y); ... }
posAttr.needsUpdate = true;
islandGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));
islandGeo.computeVertexNormals();
```
Need PlaneGeometry rotated has y=0; z = -original y. But position.z computed. Good.
Potential issue: `PlaneGeometry(64,64,96,96)` has 97*97=9409 vertices, fine. Water 220*220 = 48k. Good. Shadow 2048.

Need island mesh material. `MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0, flatShading: false })`. Maybe add `map` no. Good.
Need island receive shadows. `islandMesh.receiveShadow = true; islandMesh.castShadow = true;`. Add to scene. `(window as any).__island = islandMesh;`.

Need island vertex color. Use `THREE.Color` and `lerpColors`? For each vertex:
```
const c = new THREE.Color();
if (y < -0.2) c.setHex(0x3a4d48); else { sand... }
colors[i*3]=c.r;...
```
Need Color r g b in linear? Vertex colors expected linear? Three Color from hex is linear. Good. Use constants. But vertex colors with MeshStandardMaterial and color management: vertex colors are linear. Good.
Let's design color:
```
const wetSand = new THREE.Color(0x9d8a63);
const sand = new THREE.Color(0xd8c08a);
const grass = new THREE.Color(0x4c7c37);
const darkGrass = new THREE.Color(0x315b2c);
const rock = new THREE.Color(0x77705e);
const underwater = new THREE.Color(0x3a4a46);
function colorForHeight(y,x,z) { ... }
```
Need maybe noise to vary. `const n = Math.sin(x*0.8+z*0.6)*0.5+0.5`. Use color lerp. For y:
- < -0.3 underwater.
- < 0.5 wetSand to sand.
- 0.5-2.5 sand to grass? maybe grass should start around 1.0. Use `if (y < 1.0) sand; else if (y < 4.5) mix grass/darkGrass; else rock`.
But requirement sand near water and grass/rock higher. Good.
```
if (y < -0.3) c.copy(underwater)
else if (y < 0.8) c.lerpColors(wetSand, sand, smoothstep(-0.3,0.8,y))
else if (y < 3.2) c.lerpColors(sand, grass, smoothstep(0.8,3.2,y))
else c.lerpColors(grass, rock, smoothstep(4.0,9.0,y))
```
Need use `clamp`. `THREE.MathUtils.smoothstep(x,min,max)` exists? `MathUtils.smoothstep(x,min,max)` yes. Use. Need no issue.

Need palm leaf placement and trunk. Need maybe group for island? We can create `const islandGroup = new THREE.Group();` Add terrain and trunks? But expose mesh. Could add palms to islandGroup and scene. Expose mesh. Fine. But trunks use world coordinates; if in group at origin no transform. Good. Need islandGroup receives shadows? Not. Expose mesh.

Palm placement: Use deterministic list. Need palm base height function. Use islandHeightAt. Need ensure base y > 0.4 for visible. Let's choose:
```
const palmPositions: Array<[number, number]> = [
 [-4.5, -2.0],
 [5.5, -6.0],
 [-9.0, 7.0],
 [8.0, 9.5],
 [13.5, -5.0],
 [-13.0, -7.0],
];
```
Compute edge: r values: sqrt(4.5^2+2^2)=4.9 -> high, y maybe 9.8? tree at high. r=8.2 -> y ~4.8. r=11.4 -> y ~2.5. r=12.4 -> y ~2.3. r=14.4 -> y ~1.5. r=14.9 -> y ~1.3. Good. But at center high maybe rock. Palms at y 9.8 might look on peak. Fine. At least 5. Use 6. Trunk height maybe 4.5-6.0. Palm 6 on island slope; base height 1.3, top ~6.5. Fine.
Need if base y maybe below 0? no. fine.
Need trunk curved. Use lean. `const leanX = Math.sin(index*2.1)*1.2; leanZ = Math.cos(index*1.7)*0.9;` top x+lean. `trunkHeight = 4.8 + 0.4*index % ...`. Catmull points. Add trunk to scene? Add to `islandGroup`? If we add to islandGroup and add islandGroup to scene. Expose islandMesh. Fine. Need each trunk cast shadows. Good.
Need palms leaves positions at top crown. Use top point. Need maybe crown center equals end of trunk. Leaves base at top. Use instance matrices. Need leaves all one InstancedMesh. Add to scene. Use leaf geometry and material.
Need leaf count: `palms.length * 12` =72. At least 30. Good. But maybe too many leaves okay. Use 10 per palm =60. Need all leaves of all palms one InstancedMesh. Yes.
Need set leaves bounding sphere? InstancedMesh has compute? In newer Three, need `leaves.computeBoundingSphere()` maybe. Add. Also `leaves.castShadow = true; leaves.receiveShadow = true;` Need shadows. Maybe castShadow. InstancedMesh shadows okay.
Need leaf instance matrices. Use `baseLeafData` array with position, yaw, droop, scale, phase. We need leaf position at crown. For each palm, top point. For each leaf angle = (j/n)*2π + random. Droop maybe 0.18+ (j%3)*0.08. Scale maybe 0.8. Leaf geometry length 2, scale 0.75-1.0. Crown radius? Leaves all start at same top point, radiating. That's okay. If all start same, star shape. More realistic: leaves attach at slightly different heights around crown. Could position offset along trunk? Use small radius around crown center? Leaves from crown. Use `pos = top + (cos angle * 0.15, -0.1, sin angle *0.15)` maybe. But leaf geometry from base extends. Fine.
Need instance matrix composition:
```
const m = new THREE.Matrix4();
const q = new THREE.Quaternion();
const pos = new THREE.Vector3();
const scale = new THREE.Vector3();
...
m.compose(pos, q, scale);
leaves.setMatrixAt(i, m);
```
Use temp per frame. For animation:
```
const sway = Math.sin(oceanTime * 1.3 + data.phase) * 0.1;
const droop = data.droop + Math.sin(oceanTime * 1.8 + data.phase * 1.7) * 0.035;
const yaw = data.yaw + Math.sin(oceanTime * 1.1 + data.phase + 1.2) * 0.06;
const qYaw = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0), yaw);
const qDroop = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1,0,0), droop);
q.copy(qYaw).multiply(qDroop);
pos.copy(data.position);
// maybe slight position sway: pos.y += Math.sin(...) * 0.03
m.compose(pos, q, data.scale);
leaves.setMatrixAt(i,m);
```
Need using `new THREE.Vector3(0,1,0)` every frame? Could constants outside. Fine. Use `const Y_AXIS = new THREE.Vector3(0,1,0); const X_AXIS = new THREE.Vector3(1,0,0);` but `setFromAxisAngle` expects vector. Good.
Need avoid allocating quats? Use temp. Set `qYaw.setFromAxisAngle(Y_AXIS, yaw)`, `qDroop...`, `q.copy(qYaw).multiply(qDroop)`. Good.

Need leaf colors. Use setColorAt. `const leafColor = new THREE.Color(); leafColor.setHSL(0.27 + ..., 0.5, 0.25...)` But `setHSL` uses working color? fine. Use. Need material `vertexColors` maybe? For instance color, no need vertex colors. In Three, InstancedMesh instanceColor requires material vertexColors? Actually if geometry has no vertex colors and instanceColor exists, shader uses `USE_INSTANCING_COLOR` and multiplies diffuse. Material doesn't need vertexColors. Good. Set. Need `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;` after set. instanceColor created by setColorAt. Good.

Need sail material. Use `MeshStandardMaterial({ color: 0xf4f1e6, side: THREE.DoubleSide, roughness: 0.8 })`. Need sail mesh custom geometry with normals. Could use `BufferGeometry` triangle and compute normals. Create:
```
const sailGeometry = new THREE.BufferGeometry();
const verts = new Float32Array([
 0.0, 3.2, 0.15, // top
 0.0, 1.2, 0.9, // boom endpoint (forward?)
 0.0, 1.2, 0.15 // mast base
]);
sailGeometry.setAttribute('position', new THREE.BufferAttribute(verts,3));
sailGeometry.setIndex([0,1,2]);
sailGeometry.computeVertexNormals();
```
But triangle in x=0 plane, all z? Normals. Double side. Add to boat. Need relative to group origin. Mast position? Let's define boat local coords:
- Hull center y=0, z=-0.1.
- Deck y=0.55, z=-0.2.
- Cabin y=0.85, z=-0.9.
- Mast at x=0, y=2.4, z=0.35? Cylinder height 3.2 center at y=2.1 (base y=0.5, top y=3.7). Place z=0.4.
Sail triangle top at (0, 3.6, 0.4), bottom front at (0,0.7,1.5), bottom mast at (0,0.7,0.4). But triangle should be attached along mast and boom. Need mast at z=0.4. Sail extends forward to boom end z=1.4. Good.
- Boom: cylinder radius .05 height length 1.3 along z? Cylinder along y default. RotateX(PI/2) to align z. Position y=0.8,z=0.9. It might intersect. `const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.04,0.04,1.2,8), woodMat); boom.rotation.x = Math.PI/2; boom.position.set(0,0.8,1.0);`
- Mast: `CylinderGeometry(0.06,0.08,3.2,8)` position y=2.2,z=0.4. base at y=0.6, top 3.8.
Sail: top y=3.7, bottom y=0.9, z=0.4 to 1.4. Good.
Need boat around 4 units long: hull extents from z=-1.5 to2.4 maybe 3.9. Mast top y=4.2 maybe. Group size. Fine.

Need cabin, deck, hull. Add maybe windows? Could add small boxes? Not necessary. "good-looking" maybe add windows as mesh? Use MeshStandardMaterial dark blue. Add two small spheres? Maybe too. At least 3 meshes. We'll add portholes maybe simple boxes. But boat group. Need hull bow. Let's build:
```
const hull = new Mesh(new BoxGeometry(1.7,0.85,2.8), hullMat); hull.position.set(0,-0.05,-0.1);
const bow = new Mesh(new ConeGeometry(0.85,1.1,8), hullMat); bow.rotation.x = Math.PI/2; bow.position.set(0,-0.05,1.95); // base at z=1.4, apex 2.5
```
Cone geometry radius .85, height 1.1; after rotate x, its base circle? The base is at y=-0.55 before rotation; after rotate z=-0.55, apex z=+0.55. position z=1.95 -> base 1.4, apex 2.5. Good. But cone base radius .85 vs hull width .85, okay. Hull length from center -0.1±1.4 => -1.5 to1.3. Bow base at 1.4 slight gap? hull top? base at z=1.4 just after hull end 1.3. fine.
Stern maybe add a cone? no.
Deck box length 2.2 from z=-1.3 to0.9 at y=0.45? Wait hull top y=0.375 (center -0.05+0.425). Deck at y=0.45 with height .12, bottom .39. Good.
Cabin at z=-0.8 y=0.75. Cabin bottom 0.45, height .7. Good.
Mast at z=0.3. Sail.

Need boat position offset. If hull bottom local y=-0.475 (center -0.05 -0.425). Group y = heightAt + 0.55 => bottom = heightAt+0.075. So boat sits slightly above water. Good. But "floating" maybe hull partly submerged; set offset 0.35 so bottom = heightAt-0.125 (partly submerged). Then deck above. Use constant offset 0.42. Hull bottom = heightAt+0.42-0.475=heightAt-0.055. Slight submerged. Good. Set offset 0.42. Requirement y = heightAt + constant offset. group.position.y = heightAt + 0.42. Good. Hull bottom underwater by .055, realistic.

Need heightAt x,z for boat. Water waves have waves. Good.

Need drift: Boat at about (12,0,14). At t=0 maybe x=12 +2*sin(0)=12; z=14+2*sin(0.3)=14.59. Hmm about. Could use both sin with no phase. At t=0 exactly 12,14. Use x=12+1.8*Math.sin(t*0.025); z=14+1.6*Math.sin(t*0.019). At t=0 exactly. Dist max sqrt(13.8^2+15.6^2)=20.8. Good. Heading yaw calculation:
dx/dt = 1.8*.025*cos(t*.025) =0.045 cos; dz/dt=1.6*.019*cos(t*.019)=0.0304 cos. yaw = atan2(dx,dz). At t=0 =atan2(.045,.0304)=0.977 rad. Boat heading mostly x. But initial boat orientation maybe weird. It might drift diagonally. Fine. But requirement floating at about (12,0,14) maybe orientation not important. Could keep yaw = atan2(dx,dz) + π/2? Hmm. Our boat forward +z; if drifting toward +x,+z, yaw ~0.98, boat faces x+z. Good.
But at t=0, z derivative .0304, x .045, so heading. Fine. Maybe use slower drift and centered around. Good.

Need camera view. With water waves, sky, island, boat. Camera (35,12,35) looking (0,2,0). The boat at (12,14) is between camera and island? Camera at (35,12,35) looking toward origin. Boat at (12,14) roughly on line? Vector to boat from camera (-23,0,-21); camera view direction (-35,-10,-35). Boat might be near center. Good. Island center. Palm visible. Nice.

Need sky sun direction. Camera is looking toward origin; sun direction (0.611,0.309,-0.728) from origin toward sky? The sun appears in direction from camera? If sky dome centered origin with sunPosition vector, sun visible at that direction. Camera at (35,12,35) looking negative x,z; sun at x positive, z negative. Sun might be off to right/front, visible? The view frustum covers toward origin (-35,-10,-35) direction. Sun direction from origin (0.611,.309,-.728) is toward +x,-z, which is roughly right and front? Camera at +x,+z looking -x,-z, so sun vector points +x,-z: it's to right of view direction? Dot with view dir: (-0.707,-0.2,-0.707) dot (0.611,.309,-.728)= -0.432+? -0.0618 -0.618 +0.515 = -0.56? Actually negative means sun behind? Wait view direction from camera to origin = (-35,-10,-35) normalized (-.707,-.202,-.707). Sun direction from origin to sky is (0.611,.309,-.728). Dot = -0.432 -0.0618 +0.515 =0.021. Almost perpendicular, maybe at edge. Sun might not be visible in camera? It may be at 90° to view, likely outside. Need visible sun position. Could choose sun direction so visible in camera view. Camera looks toward -x,-z (from +x,+z). For sun visible in front, sun direction from origin should also be roughly -x,-z (above horizon). So choose sunDir x negative, z negative? Then sun appears in front of camera? From camera at +x,+z, looking -x,-z, a point at negative x,z beyond origin is in view. So sun direction should be (-0.5, 0.4, -0.6). Set azimuth maybe 220°? Let's compute theta? setFromSpherical theta. Need x negative, z negative. theta between 180 and270? For theta=230°, sin=-0.766, cos=-0.643. phi=70°, sin=.94. x=-.72, z=-.60, y=.342. Good. Sun direction (-0.72,0.342,-0.60). This is in view direction (camera looking -x,-z), yes sun visible. But directional light position = sunDir*100 => negative x,z, light from front-left? Shadows cast toward camera? Fine. Need sun visible. Great. Use elevation 20° -> phi=70°, azimuth 230°. sunDir = (-0.72? let's compute exactly). `phi = degToRad(90 - 20)=70`, sin=.9397, y=cos70=.342; theta=230°, sin=-.7660, cos=-.6428; x=-.7198, z=-.6039. Good. Sun vector (-0.720,.342,-.604). Sun appears front-left. Good.
Directional light at sunDir*120 = (-86,41,-72), target (0,2,0). Light direction toward target. Shadow camera. Good. However camera at (35,12,35) looking origin; sun is beyond origin at -86 etc, sky sun appears in view near horizon? elevation 20°, maybe above horizon. Good. Camera looking slightly down (from 12 to 2). Sun at 20° elevation could be above view center; visible if FOV 45? Camera vertical FOV maybe 50. View elevation angle from camera to target: target y=2, camera y=12, horizontal distance 49.5, angle down -11.5°. Sun elevation +20°, difference 31.5° above view center; vertical half FOV 25°, maybe just outside top! Need set camera fov maybe 50, half 25; sun 31.5 above center might be outside. Lower sun elevation to 12° (phi=78): y=cos78=.208. Difference above view center=12+11.5=23.5°, within 25. Good. Sun close to top. Use elevation 12°. Then sunDir y=.208, horizontal .978. theta=230: x=-.749, z=-.628. Sun visible near horizon and upper frame. Good. Use that. Sky sun elevation 12, azimuth 230. Camera. Nice.
Directional light position = sunDir * 130 = (-97,27,-82). Target at (0,0,0). Shadows long. Shadow camera near/far 1-300. Ortho 60. Fine. Need shadow of palms? Sun low, shadows long. Good. Maybe peak high; shadows cover.
Need sky `sunPosition` from sunDir? In Sky addon, uniforms.sunPosition is direction? Example sets sun vector from setFromSphericalCoords, so yes position on infinite dome. Good.

Need scene background? Sky dome covers. Could set scene.background = null. Sky dome scale 450000. Fog. Maybe background color? Use `scene.background = new THREE.Color(0x9dcbe8)`? But sky dome covers. Fine.

Need sky dome renderOrder? Not. Add scene.

Potential issue Sky addon material uniforms and fog. It uses custom shader with no fog. Good.

Need maybe fog near 90 far 260. With ocean size 600, far edges at ~300 from camera? Fog far 320. Use Fog(0xb9d5e4, 90, 320). At distant ocean fade. `scene.fog = new THREE.Fog(0xb9d5e4, 80, 300);`. But custom shader fog uses Fog (linear). Good.
Need fog in shader. Include `#include <fog_pars_vertex>` and `#include <fog_fragment>`. Need fragment include after tone map? Let's decide. I can use built-in fog after colorspace as standard. But set fog color maybe scene fog color. Should be fine. We can include fog_fragment after colorspace. Need `fog_pars_fragment` declares `uniform vec3 fogColor; varying float vFogDepth;` and `#ifdef FOG_EXP2` etc. Since scene Fog linear `FOG_EXP2` false, uses `fogNear/fogFar`. Good. ShaderMaterial fog: true. Renderer adds fog uniforms. Good.

Need maybe `uTime` in fragment for foam pattern. Good.

Need water shader world position. Need normal. Need cameraPosition built-in available? In ShaderMaterial, `cameraPosition` uniform included for all? I think `cameraPosition` is built-in uniform in WebGLRenderer? It is included in standard `common`? Actually ShaderMaterial built-in uniforms include `cameraPosition`? For ShaderMaterial, WebGLProgram includes cameraPosition? I recall built-in uniforms list includes `viewMatrix`, `modelMatrix`, `modelViewMatrix`, `projectionMatrix`, `normalMatrix`, `cameraPosition`, `isOrthographic`. Yes cameraPosition uniform is provided for all materials if referenced? The renderer's built-in uniforms include cameraPosition. In ShaderMaterial, vertex/fragment prefix maybe includes. Actually `WebGLProgram` prepends uniforms only for built-in materials? For ShaderMaterial, it uses `ShaderMaterial` prefix with uniforms? Let me recall: For `ShaderMaterial`, the prefix includes:
```
uniform mat4 viewMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
...
```
Yes. So cameraPosition available. Good.

Need `#include <common>` in fragment? Maybe not needed. But fog chunks require common? `fog_pars_fragment` no common. `tonemapping_fragment` uses toneMapping functions from `<tonemapping_pars_fragment>`? Actually ShaderMaterial automatically includes tonemapping functions? For custom ShaderMaterial, WebGLProgram includes tonemapping pars? Hmm. For built-in materials, `#include <tonemapping_pars_fragment>` is included in common? Let's check. In custom ShaderMaterial, if we include `#include <tonemapping_fragment>`, the functions `ACESFilmicToneMapping` are defined by prefix? WebGLProgram adds `tonemapping_pars_fragment` to fragment prefix for all materials? I think yes for ShaderMaterial? The prefix includes `#define TONE_MAPPING` and `#include <tonemapping_pars_fragment>`? Hmm. For RawShaderMaterial no. For ShaderMaterial, WebGLProgram prepends `ShaderChunk.tonemapping_pars_fragment` maybe if toneMapping. I think it does: the fragment prefix includes `#include <tonemapping_pars_fragment>`? Let's verify memory. In WebGLProgram.js, for ShaderMaterial, prefixFragment includes:
```
precision ...
uniform mat4 viewMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
#define TONE_MAPPING
#include <tonemapping_pars_fragment>
#define SRGB_TO_LINEAR ...
```
I think yes. So including tonemapping_fragment works.
Need colorspace_fragment functions? Prefix includes `colorspace_pars_fragment`? Yes maybe. But safe include `#include <colorspace_pars_fragment>`? Standard materials fragment includes `#include <colorspace_fragment>`. The pars functions are in prefix? For ShaderMaterial prefix includes? I think `colorspace_pars_fragment` included by WebGLProgram? Hmm. Actually custom shader examples include `#include <colorspace_fragment>` without pars and works because WebGLProgram adds color space functions? Let's not risk. Could avoid includes and manually approximate? Tone mapping required ACES; renderer tone mapping only applies if material uses tonemapping fragment? Renderer setting doesn't automatically tone map custom shader. We can implement own ACES function in shader and colorspace gamma. But then renderer toneMapping for other materials. For water, we can manually do ACES and sRGB conversion to match. Need custom functions. That avoids include dependency. But fog? Could implement manual fog too. That might be simpler and robust.

Maybe use ShaderMaterial with built-in chunks is typical. Need compile. Since tsc doesn't compile shaders. Runtime works. Use chunks. Fine.

Need water `ShaderMaterial({ uniforms, vertexShader, fragmentShader, fog: true })`. TypeScript compiles. Good.

Need ensure shader attributes? For ShaderMaterial, attributes `position` automatically. Yes.

Need `gl_Position` with `viewMatrix * worldPosition` then `projectionMatrix * mvPosition`. But `fog_vertex` chunk uses `mvPosition`; define `vec4 mvPosition = viewMatrix * worldPosition;`. Good.
Need normal gradient. HeightAt in shader. Need maybe foam. Good.

Need possible issue with `#include <fog_vertex>` in vertex after gl_Position. It uses `mvPosition` and `vFogDepth`. Good.

Need `#include <fog_pars_vertex>` at top. Good.

Need fragment `#include <fog_pars_fragment>`. Good.

Need fragment `#include <tonemapping_fragment>` after gl_FragColor. Need `#include <colorspace_fragment>`. Then `#include <fog_fragment>`. Standard. Good.

Need maybe output color in linear before tonemap. Our colors are linear hex. Good.

Need Sky addon uses tone mapping? It likely includes tonemapping? It is ShaderMaterial built by examples, with fragment includes? It sets material toneMapped? Hmm.

Need `Sky` can have `sky.material.toneMapped = false`? In examples, sky material not tone mapped? Actually Sky shader outputs color and includes `tonemapping_fragment` and `colorspace_fragment`? I think Sky shader has `#include <tonemapping_fragment>`? Not sure. We can set `sky.material.toneMapped = false` to get sky color? But renderer tonemapping then? Hmm. In Three examples, they often set sky.material.toneMapped = false? Let me recall Sky.js from three examples: it includes ShaderMaterial with uniforms and vertex/fragment. Fragment:
```
gl_FragColor = vec4( retColor, 1.0 );
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
Maybe. In examples:
```
const sky = new Sky();
sky.scale.setScalar( 450000 );
scene.add( sky );
...
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.5;
```
No toneMapped false. So fine.

Need maybe set `sky.material.uniforms['sunPosition'].value.copy(sunDir);`. Need `sunDir` normalized. Good.
Need `sky.material.uniforms['turbidity'].value = 8;` etc. Nice sunset? Use elevation 12 -> warm. Turbidity 6, rayleigh 1.5, mieCoefficient 0.005, mieDirectionalG 0.75. Exposure 1.1.
Need visible sun: sun disc. Sky shader has sun. Good.

Need directional light color warm. `new THREE.DirectionalLight(0xfff1d0, 2.5)`. Hemisphere fill. Maybe ambient. `sunLight.intensity=2.2`. Shadows. Use physically correct lights? Three r155 uses `useLegacyLights`? In modern, default physically correct? DirectionalLight intensity 2.5 okay. ToneMapping. Good.
Need maybe `renderer.useLegacyLights`? In newer, removed? Avoid.

Need palms sway in wind by updating instance matrices every frame. We do.

Need "Ocean heightAt returns vertical displacement shader applies at undisplaced position (x,z) at wave time t". Our shader uses position.xz undisplaced and returns sum sine. Good. Need note geometry local position xz after rotation. Since mesh position (0,0,0). Good.
Need if wave height uses phase in radians. JS same.

Need ocean time. `oceanTime` starts 0. Update by dt each frame. `uTime` set before render. __ocean.time returns current. Good. HeightAt called by boat using oceanTime before render. Good. Need shader and JS match. Since uTime updated each frame. Good.

Potential issue: Vertex shader waves hardcoded with constants; JS waves array. Need ensure exact. Could generate shader by mapping waves. This reduces mismatch and allows exact. Let's do generate shader strings using waves and numeric fixed values. But vertex shader needs waveHeight function. We can generate:
```
function buildWaveGLSL(): string {
 let lines = '';
 for (const w of waves) {
   lines += `
  {
    vec2 d = vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)});
    float k = 6.28318530718 / ${w.wavelength.toFixed(6)};
    float ph = dot(p, d) * k - ${w.speed.toFixed(6)} * t + ${w.phase.toFixed(6)};
    float c = cos(ph);
    h += ${w.amplitude.toFixed(6)} * sin(ph);
    grad += ${w.amplitude.toFixed(6)} * k * d * c;
  }`;
 }
 return lines;
}
```
Then vertexShader uses template string:
```
const waveGLSL = buildWaveGLSL();
const waterVertexShader = `
precision highp float;
#include <common>
#include <fog_pars_vertex>
uniform float uTime;
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vHeight;
float waveHeight(vec2 p, float t, out vec2 grad) {
  float h=0.0;
  grad=vec2(0.0);
  ${waveGLSL}
  return h;
}
void main() {
  vec2 p = position.xz;
  vec2 grad;
  float h = waveHeight(p, uTime, grad);
  vec3 displaced = vec3(position.x, h, position.z);
  vec4 worldPosition = modelMatrix * vec4(displaced, 1.0);
  vWorldPosition = worldPosition.xyz;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
  vHeight = h;
  vec4 mvPosition = viewMatrix * worldPosition;
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
`;
```
Need `position` attribute for PlaneGeometry rotated. `position.y` always 0. Good.

Need JS heightAt uses same waves. Could even define `heightAt` exactly loop. Good.

Need water fragment. Let's write detailed shader:
```
precision highp float;
#include <common>
#include <fog_pars_fragment>
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyTop;
uniform vec3 uHorizonColor;
uniform vec3 uFoamColor;
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vHeight;

float hash(vec2 p) { ... } // maybe noise
void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPosition);
  float ndv = max(dot(N, V), 0.0);
  float fresnel = pow(1.0 - ndv, 4.0);
  vec3 L = normalize(uSunDir);
  vec3 R = reflect(-V, N);
  float horizonMix = smoothstep(-0.05, 0.65, R.y);
  vec3 reflection = mix(uHorizonColor, uSkyTop, horizonMix);
  float depthMix = smoothstep(-0.85, 0.85, vHeight); // shallow on crests
  vec3 base = mix(uDeepColor, uShallowColor, depthMix * 0.65 + 0.2);
  // sun specular
  vec3 H = normalize(L + V);
  float spec = pow(max(dot(N, H), 0.0), 120.0) * 2.8;
  float glint = pow(max(dot(R, L), 0.0), 180.0) * 1.5;
  vec3 color = mix(base, reflection, clamp(0.15 + fresnel * 0.85, 0.0, 1.0));
  color += vec3(1.0, 0.85, 0.55) * (spec + glint);
  // foam crest
  float crest = smoothstep(0.52, 0.9, vHeight);
  float dist = length(vWorldPosition.xz);
  float shore = smoothstep(34.0, 24.0, dist) * smoothstep(18.0, 23.0, dist);
  float pattern = 0.5 + 0.5 * sin(vWorldPosition.x*2.3 + uTime*1.7) * sin(vWorldPosition.z*1.9 - uTime*1.3);
  float foamAmount = clamp(crest * 0.45 + shore * (0.35 + 0.35 * pattern) * smoothstep(0.2, 0.8, vHeight), 0.0, 1.0);
  // avoid foam everywhere
  vec3 foam = mix(uFoamColor, vec3(1.0), 0.35);
  color = mix(color, foam, foamAmount);
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}
```
Need foam near shore should maybe only near island, but shore mask. At distance ~24. Fine. But `smoothstep(34,24,dist)` reversed edges: smoothstep(edge0>edge1) works? GLSL smoothstep requires edge0<edge1? If edge0 > edge1, undefined? Actually GLSL smoothstep results may be undefined? It uses clamp((x-edge0)/(edge1-edge0)). With edge0>edge1 denominator negative, result reversed but maybe okay; spec expects edge0<edge1? Not strictly but results undefined? To be safe use `1.0 - smoothstep(24.0, 34.0, dist)`. And `smoothstep(18.0, 23.0, dist)` for inner. `shore = smoothstep(20.0, 24.0, dist) * (1.0 - smoothstep(24.0, 32.0, dist))`; at dist=24 first=1 second=0 -> 0. Hmm. We want ring between 20 and32 with peak around24. Use `float shore = smoothstep(18.0, 23.0, dist) * (1.0 - smoothstep(24.0, 33.0, dist));` At d=23 first=1 second=0 ->1? Wait at d=23 first=1, second=smoothstep(24,33,23)=0 ->1. At d=24 first=1, second=0 =>1. At d=26 second~0.15 =>0.85. At d=30 .75 ->0.25. Good. At d=18 first=0; good. So ring 23-30, near shore. Good. But actual coast ~22; foam from 23-30 just outside island. Good.
Crest foam: `smoothstep(0.55, 0.9, vHeight)`. Sum amplitude 0.92, max 0.92. At crest >0.55. Good.
Need maybe use `vHeight` positive. Good.

Potential issue deep/shallow color from height may be weird; use `depthMix` maybe shallow on crest. Add base. Good.

Need water material uniforms:
```
uniforms: {
 uTime: { value: 0 },
 uSunDir: { value: sunDir.clone() },
 uDeepColor: { value: new THREE.Color(0x063b55) },
 uShallowColor: { value: new THREE.Color(0x1c8a9a) },
 uSkyTop: { value: new THREE.Color(0x6fa8dc) },
 uHorizonColor: { value: new THREE.Color(0xdfeef7) },
 uFoamColor: { value: new THREE.Color(0xf2fbff) }
}
```
Need colors linear? Fine.
Need `SunDir` and directional. Good.
Need maybe `uSunDir` normalized. Good.

Need light and atmosphere sun matching sky's sun direction. DirectionalLight position `sunDir*` and target origin. The light direction vector from light to target is -sunDir, so light comes from sunDir. Good.

Need __sun. `(window as any).__sun = sunLight;`.

Need no external assets. Good.

Need maybe set camera fov 50, near 0.1, far 1000. Exactly position. `camera.position.set(35,12,35); camera.lookAt(0,2,0);`.

Need maybe renderer clear color? Scene background? Sky, but for shadows. Set `scene.background = new THREE.Color(0x9cc9e8)`? Sky covers. Fine.

Need `renderer.setAnimationLoop(null)`? No.

Need strict TypeScript. Potential issues:
- `renderer.setAnimationLoop((time: number) => ...)` callback signature maybe `XRFrameRequestCallback`? Actually `setAnimationLoop(callback: XRAnimationLoopCallback | null)`, callback receives `time: number, frame?: XRFrame`. We can write `renderer.setAnimationLoop(() => { ... })`; no params. Good.
- `performance.now()` available.
- `window` types. Use `(window as any)`.
- `document.body.style`. Fine.
- `THREE.MathUtils.smoothstep` typed.
- `THREE.Color.lerpColors` exists? `Color.lerpColors(color1,color2,alpha)` yes.
- `InstancedMesh.instanceColor` type maybe `InstancedBufferAttribute | null`. Use optional. `if (leaves.instanceColor !== null) leaves.instanceColor.needsUpdate = true;`.
- `leaves.instanceMatrix.needsUpdate = true;` instanceMatrix type `InstancedBufferAttribute`. Good.
- `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` method exists. Good.
- `leaves.setColorAt(i, leafColor)`: exists.
- `leaves.computeBoundingSphere()`: exists? InstancedMesh has computeBoundingSphere in r160? I think yes. `InstancedMesh.computeBoundingSphere()` added. @types maybe? It exists in modern. Could avoid to be safe? Use `leaves.frustumCulled = false;` No compute. But InstancedMesh bounding sphere? It uses geometry bounding sphere? Maybe instanced mesh frustum culling might mishandle. Set frustumCulled = false. Fine. No compute.
- `THREE.CapsuleGeometry` maybe unused. Fine.
- `THREE.BufferAttribute` constructor typed. Good.
- `geometry.setIndex([0,1,2])`: accepts number[]? `setIndex(index: BufferAttribute | number[])`? I think `setIndex(index: number[])` maybe overloaded. Use `sailGeo.setIndex([0, 1, 2]);` okay.
- `THREE.CatmullRomCurve3` typed. `new THREE.TubeGeometry(curve, 10, 0.16, 6, false)`.
- `THREE.ConeGeometry` type.
- `THREE.DynamicDrawUsage`. Good.
- `THREE.PCFSoftShadowMap`. Good.
- `THREE.ACESFilmicToneMapping`.
- `THREE.SRGBColorSpace`.
- `sunLight.shadow.camera` property maybe `OrthographicCamera`. Setting left etc compiles. Need cast? `const shadowCam = sunLight.shadow.camera;` Type maybe `OrthographicCamera`. Good.
- `sunLight.shadow.mapSize.set(2048,2048);` Vector2. Good.
- `sunLight.target.position.set(...)`; target is Object3D. Add to scene. Good.
- `sky.material.uniforms` maybe index. Use bracket. `sky.material.uniforms['turbidity'].value = 6;` maybe value any. Good.
- `sky.scale.setScalar(450000);` Good.
- `sky.material.depthWrite = false`? ShaderMaterial has depthWrite boolean. Good.
- `sky.material.side = THREE.BackSide`? Sky shader likely uses. Not necessary.
- `renderer.outputColorSpace` property exists in r152+. Good.
- `renderer.toneMappingExposure`. Good.

Need maybe TypeScript issue with `THREE.IUniform` not exported? We won't annotate. Use plain uniforms object. ShaderMaterial constructor accepts `uniforms?: { [uniform: string]: IUniform }`; plain object values. Our `uTime: { value: 0 }` inferred as {value:number}. It should satisfy IUniform<any>? IUniform<T=any> value:T. Fine.

Need `waterMaterial.uniforms['uTime'].value = oceanTime;` if `uniforms` index signature value any. Good. Could use `waterUniforms` variable typed? `const waterUniforms = waterMaterial.uniforms; waterUniforms.uTime.value = oceanTime;` no noPropertyAccess. Good.

Need create leaf material before leaves. Need set `leafMaterial.side = THREE.DoubleSide;`. MeshStandardMaterial. `roughness:0.75`. Add `emissive`? no.
Need `leafMaterial.color` maybe green. InstanceColor multiplies. If material color green and instanceColor green, multiply dark. Set material color white and instance colors green. Good. `new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75, metalness: 0.0, side: THREE.DoubleSide })`. Instance colors. Good.
Need leaf normals. computeVertexNormals. Since plane strip with triangles, normals okay. DoubleSide.

Need trunk material. `new THREE.MeshStandardMaterial({ color: 0x6b4f31, roughness: 0.9 })`.
Need island. color. Good.

Need maybe use `scene.add(islandGroup)`? If terrain mesh and trunks. Let's create `const islandGroup = new THREE.Group(); islandGroup.add(islandMesh);` then trunks add to islandGroup. Add islandGroup to scene. Expose islandMesh. Leaves separate add scene. Good. But `__island` mesh receives shadows. Fine.
Need islandGroup root at origin. Good.

Need maybe palm trunks' curves in world coords and islandGroup at origin; same.

Need palm leaves matrix positions in world coords. Good.

Need maybe shadow of leaves with InstancedMesh. castShadow true. Good.

Need boat group. Add to scene. Expose __boat. Need set `boat.position` initial? At t=0 after first frame. Could set initial around (12, heightAt,14) before loop. But loop updates. We can set initial `boat.position.set(12, heightAt(12,14,0)+0.42,14);` so before first frame. Good. But orientation yaw from drift t=0. We can update in loop. If first render inside loop after update. Good.

Need `boat.rotation.order = 'YXZ';` property typed EulerOrder maybe. `boat.rotation.order = 'YXZ';` valid.
Need pitch/roll clamp? Waves amplitude 0.92, slopes maybe wave amplitudes*k. k for 6.5 ~0.966, derivative max .12*.966=.116; total grad maybe .6? Slope. Pitch/roll small. Fine.
Need compute heightAt repeated for boat and maybe camera? no.

Need animation: update leaves every frame. That could be 60 instances, fine. Update water time. Update boat. Maybe slowly rotate palm leaves. Good.

Need maybe ocean mesh receive shadow? ShaderMaterial no shadow. Could set `ocean.receiveShadow = true` but custom shader no shadow. Not needed. Requirements only island/boat shadows.
Need `ocean.castShadow` false. Water doesn't cast.

Need lighting: HemisphereLight. Maybe ambient. Add. `const hemi = new THREE.HemisphereLight(0x9bc8e8, 0x3f4d2e, 0.55); scene.add(hemi);` Fill.
Need maybe `new THREE.AmbientLight(0xffffff,0.15)`? Hemisphere enough.

Need scene fog. `scene.fog = new THREE.Fog(0xb6d4e5, 70, 280);` But for camera at (35,12,35), distance to origin ~50. Island at 50 not fogged much. Ocean far. Boat at ~50. Good. Far ocean at 300 fades. Sky unaffected.
Need fog color sky horizon. Good.
Need maybe water fog uses scene fog. Good.

Need sky. Sky scale 450000; camera far 1000, sky dome huge. It might be clipped? Sky is positioned center and shader draws gradient independent? In examples scale 450000, camera far 2000000? Wait Sky scale 450000 and camera far maybe 2000000? If camera far 1000, sky dome vertices at 450000 beyond far plane; but Sky material maybe `depthWrite=false` and shader? Perspective projection clips? If vertices beyond far plane, the dome might be clipped! In examples camera far 2000000. We set camera far maybe 2000. Sky scale 450000 would be clipped. Need set sky scale less than far plane, e.g., sky.scale.setScalar(400) with camera far 1000. But Sky addon uses position? It is a box? Actually Sky geometry is BoxGeometry(1,1,1)? scale 450000. To appear as dome, any scale. Use `sky.scale.setScalar(500);` far 1000. But fog? Sky unaffected. Need sun. If sky scale 500 centered origin, camera at radius 50 inside. Good. Use 800 maybe < far 1500. Set camera far 1200 and sky scale 900. But ocean 600 size extends 300; far 1200. Good. Sky dome radius 900. It won't clip. Use `sky.scale.setScalar(1000)` camera far 1500. But camera far 1500. Shadow camera far 300. Fine. Let's set camera far 1200, sky scale 800. Actually Sky geometry maybe BoxGeometry(1,1,1), scaling 800. Camera inside. Good. The sky's `sunPosition` is a direction, not affected by scale? The sky shader uses `sunPosition` normalized with worldPosition? It expects normalized? Example uses scale 450000 because sunPosition is vector? Hmm. In Sky.js fragment, `sunPosition` uniform used with `vWorldPosition` normalized? Let's recall: Sky shader:
```
vec3 direction = normalize( vWorldPosition - cameraPosition );
float zenithAngle = acos( max( 0.0, dot( up, direction ) ) );
...
vec3 sunDirection = normalize( sunPosition );
```
But maybe it uses `sunPosition` directly in `sunPosition` uniform and computes `cosTheta = dot(direction, normalize(sunPosition))`. So scale doesn't matter. Use 800.
Need sky material `depthWrite=false`, `depthTest=true`? If dome at radius 800, within far, depthWrite false but depthTest true may be occluded by objects? It draws last? It might render sky after objects? Render order? Sky is opaque? Mesh material transparent? Sky shader material transparent? I think transparent false? It might be drawn with depthWrite false and depthTest true, but if sky drawn before/after ocean? It has huge geometry, depth far. If depthTest true and ocean closer, sky behind ocean. That's fine. If ocean at far edge maybe sky. Good.
But if sky scale 800 and camera far 1200, okay.
Need maybe set `sky.renderOrder = -1`? If sky drawn first, objects overwrite; if drawn last, depthTest prevents. Use renderOrder = -1? But with depthWrite false, if drawn first, background, objects later. Fine. Add.
Need `sky.material.depthWrite = false; sky.material.side = THREE.BackSide?` Sky geometry maybe BoxGeometry outward? In examples no side. Hmm. Keep default.

Need camera far 1000 maybe. Water size 600, sky 800. Far 1200. Good.

Need update camera aspect on resize. `camera.aspect = window.innerWidth/window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(...);` Good.
Need initial renderer setSize.

Potential TypeScript issue: `const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1200);` Good.

Need use `THREE.Vector3` constants. Good.

Need build water ShaderMaterial. Need waveGLSL builder type string. `function buildWaveGLSL(): string { ... }`.

Need ensure numeric values with decimal, no exponent? Use `.toFixed(6)`. Good.

Need shader `waveHeight` function uses `out vec2 grad`; GLSL1 supports out. Good.

Need fragment GLSL uses `cameraPosition` built-in. Good.

Need `smoothstep` with vHeight. Good.

Need avoid name `distance`? We use `float dist`. Good.

Need tone mapping include. Good.

Need `#include <fog_fragment>` requires `vFogDepth` from vertex. Good.

Need if using `Fog` not FogExp2, fog_pars declares fogNear/fogFar. Renderer sets. Good.

Need water `fog: true`. Good.

Need maybe `ShaderMaterial` with `lights: false`. Fine.

Need boat height. Need ensure `heightAt` matches water wave time. We use same oceanTime as uTime. Good.

Need `__ocean.time()` returns oceanTime. At first frame, after update? If called before first frame, returns 0. Good.

Need `__ready` after first frame. Good.

Need maybe expose `__scene`, `__camera`, `__renderer` immediately after creation, before animation. Requirement. Do that after renderer setup. `(window as any).__scene = scene;` etc. Good.

Need exact camera look. We set. No OrbitControls. Fine.
Need shadow map <=2048. Use 2048. Ocean segments <=256. Use 192 or 220. Good. Island 96. Fine. Need water 400x400 at least. Use 620x620? At least. Use 600x600. Center origin. Good. Segments 220 <=256. Good.

Need maybe ocean geometry PlaneGeometry(600,600,220,220). Number vertices 221^2 = 48841. Good.

Need wave height crest-to-trough about 0.5-2 units. Sum amplitudes .92 => crest-to-trough 1.84. Good. Visible. Need waves directions. Good.
Need wave normal. Good.
Need water spec highlight. Good.
Need Fresnel reflection sky. Good.
Need foam. Good.

Need boat within 25 of origin. Drift amplitude 1.8/1.6 from base (12,14), max sqrt(13.8^2+15.6^2)=20.8 <25. Good. Boat group position at t. Good.
Need mesh cast shadows. Traverse. Good.
Need `__boat` group. Good.

Need island size 30-50 across. Edge ~21 => diameter ~42. Good. Peak ~ maybe 12. Need islandHeightAt maybe at center 12.4. Good. Need island mesh receive shadows. Good. Need at least 5 palms. Six. Curved trunk. Crown leaves one InstancedMesh. 6*10=60 instances. Sway update matrices yes. Expose __leaves. Good.

Need all leaves of all palms as ONE InstancedMesh. Yes.
Need sway in wind by updating matrices every frame. yes.

Need sky visible sun position. Sky sun. Good. Directional light as sun matching. Good.
Need scene.fog. ACES. sRGB. Good.
Need performance. Good.

Now code. Need be careful with strict TypeScript.

Let's outline code:

```
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

type Wave = { dx:number; dz:number; amplitude:number; wavelength:number; speed:number; phase:number };

const waves: Wave[] = [...];

function heightAt(x:number,z:number,t:number):number { ... }

function buildWaveGLSL(): string { ... }

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
...
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xb9d6e6, 80, 330);

const camera = new THREE.PerspectiveCamera(...);
camera.position.set(35,12,35);
camera.lookAt(0,2,0);

(window as any).__scene = scene; etc.

// sun
const sunDir = new THREE.Vector3();
const elevation = THREE.MathUtils.degToRad(12);
const azimuth = THREE.MathUtils.degToRad(230);
sunDir.setFromSphericalCoords(1, Math.PI/2 - elevation, azimuth); // phi = pi/2 - elevation. Wait setFromSphericalCoords(radius, phi, theta). phi from y: phi = Math.PI/2 - elevation (since y = cos phi = sin elevation). Good. In earlier phi=90-elev. Use `Math.PI / 2 - elevation`. 
sunDir.normalize();

const sky = new Sky();
sky.scale.setScalar(800);
sky.material.uniforms['turbidity'].value = 5.5;
...
sky.material.uniforms['sunPosition'].value.copy(sunDir);
sky.material.depthWrite = false;
sky.renderOrder = -1;
scene.add(sky);

const sunLight = new THREE.DirectionalLight(0xfff2d4, 2.4);
sunLight.position.copy(sunDir).multiplyScalar(130);
sunLight.target.position.set(0,2,0);
scene.add(sunLight);
scene.add(sunLight.target);
sunLight.castShadow=true;
sunLight.shadow.mapSize.set(2048,2048);
const sc = sunLight.shadow.camera;
sc.left=-60; sc.right=60; sc.top=60; sc.bottom=-60; sc.near=1; sc.far=320; sc.updateProjectionMatrix();
sunLight.shadow.bias = -0.0002;
sunLight.shadow.normalBias = 0.03;
(window as any).__sun = sunLight;

const hemi = new THREE.HemisphereLight(...); scene.add(hemi);
```

Need `Sky.material.uniforms['turbidity']` maybe type. Good.

Water:
```
const waterUniforms = {
 uTime: { value: 0 },
 uSunDir: { value: sunDir.clone() },
 uDeepColor: { value: new THREE.Color(0x073b52) },
 ...
};
const waterMaterial = new THREE.ShaderMaterial({
 uniforms: waterUniforms,
 vertexShader: waterVertexShader,
 fragmentShader: waterFragmentShader,
 fog: true
});
const oceanGeometry = new THREE.PlaneGeometry(600,600,220,220);
oceanGeometry.rotateX(-Math.PI/2);
const ocean = new THREE.Mesh(oceanGeometry, waterMaterial);
ocean.frustumCulled = false? Hmm large plane. If geometry vertices displaced, bounding box not updated? Plane is flat; bounding sphere computed from flat plane. Displacement up to 0.92, within bounding sphere? Geometry bounding sphere radius ~424, yes, okay. No need. Add scene.
```
Need `waterVertexShader` constructed after waves. Good.

Need maybe ocean receiveShadow? no.

Island:
```
function islandHeightAt(x:number,z:number):number { ... }
```
Need island function before creation. `smoothstep`? Use direct.

```
const islandGeo = new THREE.PlaneGeometry(64,64,96,96);
islandGeo.rotateX(-Math.PI/2);
const pos = islandGeo.getAttribute('position') as THREE.BufferAttribute;
const colors = new Float32Array(pos.count*3);
const sand = new THREE.Color(0xd9c28b); ...
const c = new THREE.Color();
for (let i=0;i<pos.count;i++) {
 const x=pos.getX(i); const z=pos.getZ(i); const y=islandHeightAt(x,z); pos.setY(i,y);
 // color
 ...
}
pos.needsUpdate=true;
islandGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));
islandGeo.computeVertexNormals();
const islandMat = new THREE.MeshStandardMaterial({ vertexColors:true, roughness:0.95, metalness:0.0 });
const islandMesh = new THREE.Mesh(islandGeo, islandMat); islandMesh.receiveShadow=true; islandMesh.castShadow=true; 
(window as any).__island = islandMesh;
const islandGroup = new THREE.Group(); islandGroup.add(islandMesh); scene.add(islandGroup);
```
Need color function. Use `THREE.MathUtils.smoothstep`. 
```
let rr=0,gg=0,bb=0
if (y < -0.4) { c.copy(underwater); } else if (y < 0.9) { c.copy(wetSand); c.lerp(sand, THREE.MathUtils.smoothstep(y,-0.4,0.9)); } ...
```
But `Color.lerp` mutates. Need no issue. Could use `c.copy(...);`. In loop allocate? Use one `const c = new THREE.Color()`. Good. For grass etc, `c.copy(sand); c.lerp(grass, smoothstep)`. For high, `c.copy(grass); c.lerp(rock, smoothstep(y,4.2,9.5));`. Add small noise maybe `c.multiplyScalar(0.9 + 0.1*(...))` but Color multiply scalar. Fine. Need ensure not too dark. Maybe skip.

Palm trunks:
```
const palmLocations: Array<[number, number]> = [...];
const trunkMat = ...
const palmData: Array<{ position: THREE.Vector3; yaw: number; droop: number; scale: number; phase: number }> = [];
const leafCountPerPalm = 10;
const leafInstances: Array<...> = [];
for (let p=0; p<palmLocations.length; p++) {
 const [x,z]=palmLocations[p];
 const baseY=islandHeightAt(x,z);
 const height=4.2 + (p%3)*0.45;
 const leanX=Math.sin(p*2.1)*1.2;
 const leanZ=Math.cos(p*1.7)*1.0;
 const p0 = new THREE.Vector3(x, baseY+0.05, z);
 ...
 const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
 const trunkGeo = new THREE.TubeGeometry(curve, 10, 0.16, 6, false);
 const trunk = new THREE.Mesh(trunkGeo, trunkMat); trunk.castShadow=true; trunk.receiveShadow=true;
 islandGroup.add(trunk);
 // maybe coconuts: 3 sphere meshes? optional. Add small spheres at crown with coconut material. But at least meshes. Fine.
 const crown = p3;
 for j=0;j<leafCountPerPalm;j++ {
   const angle = (j / leafCountPerPalm) * Math.PI*2 + p*0.37;
   const droop = 0.24 + 0.12 * Math.sin(j*1.3 + p*0.8);
   const scale = 0.85 + 0.12*Math.sin(j*0.7+p);
   const pos = crown.clone().add(new THREE.Vector3(Math.cos(angle)*0.15, -0.05 - (j%3)*0.03, Math.sin(angle)*0.15));
   leafData.push({ position: pos, yaw: angle, droop, scale: new THREE.Vector3(scale, 1, scale?), phase: p*1.7+j*0.6 });
 }
}
```
Wait leaf geometry has scale x width and z length. If composing with scale uniform `new Vector3(scale, scale, scale)`, x width scales too. Fine. But we want length. Use `scale` maybe 0.9. Leaf geometry length 2.0. good.
Need leaf position world. Good.
Need trunk base maybe below terrain? baseY. Good.

Need leaves InstancedMesh:
```
const leafGeo = createLeafGeometry();
const leafMat = new THREE.MeshStandardMaterial({ color:0xffffff, roughness:0.8, metalness:0, side:THREE.DoubleSide });
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.frustumCulled = false;
for (let i=0;i<leafData.length;i++) {
 const data = leafData[i];
 const color = new THREE.Color().setHSL(0.27 + 0.04*Math.sin(i*1.7), 0.55, 0.23 + 0.06*Math.sin(i*2.3));
 leaves.setColorAt(i, color);
}
if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
scene.add(leaves);
(window as any).__leaves = leaves;
```
Need initial instance matrices set? In first animation frame, update. But before first frame, maybe not. Could call updateLeafInstances(oceanTime) after creating. Function defined? We can define before loop. Need update function uses leafData and leaves and temp. We can set initial matrices. Good.

Function `updateLeaves(t: number): void`:
```
const tempMatrix = new THREE.Matrix4(); // if defined outside? Need avoid local allocate? Define outside.
const tempQuat = new THREE.Quaternion();
...
function updateLeaves(t: number): void {
 for (...) {
   const data = leafData[i];
   const sway = Math.sin(t*1.15 + data.phase) * 0.09;
   const droop = data.droop + Math.sin(t*1.9 + data.phase*1.3) * 0.04;
   const yaw = data.yaw + Math.sin(t*0.9 + data.phase+0.7) * 0.06;
   yawQuat.setFromAxisAngle(Y_AXIS, yaw);
   droopQuat.setFromAxisAngle(X_AXIS, droop);
   tempQuat.copy(yawQuat).multiply(droopQuat);
   tempPos.copy(data.position);
   tempPos.y += Math.sin(t*2.1 + data.phase) * 0.02; // small
   tempScale.set(data.scale, data.scale, data.scale); // if data.scale number? Maybe store number. 
   tempMatrix.compose(tempPos, tempQuat, tempScale);
   leaves.setMatrixAt(i, tempMatrix);
 }
 leaves.instanceMatrix.needsUpdate = true;
}
```
Need data scale number. Good. For leaf color? set once.

Need leaf geometry function. Need `BufferGeometry` positions and indices. Let's implement careful:
```
function createLeafGeometry(): THREE.BufferGeometry {
 const segments = 8;
 const positions: number[] = [];
 const indices: number[] = [];
 for (let i=0;i<=segments;i++){
   const t = i/segments;
   const z = t * 2.0;
   const width = 0.12 + 0.34 * Math.sin(Math.PI * Math.min(1.0, t*0.95)); // at t=0 width 0.12; t=0.5 width ~0.46; t=1 width 0.12? Actually sin(pi*0.95)=0.156 so width .173. Need tip narrower. Better width = 0.5 * Math.sin(Math.PI * t) * (1-t*0.35) + 0.05*(1-t); at t=0 width .05; t=.5 .5*.1? Let's compute. Simpler: width = 0.55 * Math.pow(1-t, 0.4) * Math.sin(Math.PI * Math.min(1, t*1.5))? Hmm.
```
Need leaf shape broad mid, narrow tip. Use `width = 0.45 * Math.sin(Math.PI * t) + 0.06;` at t=0 .06, t=.5 .51, t=1 .06. Tip not zero but small. Fine. `y = 0.08 * Math.sin(Math.PI*t) - 0.18 * t*t;` arch up at middle and droop. Good. Need positions `(-width, y, z)` and `(width, y, z)`.
Indices:
```
for (let i=0;i<segments;i++){
 const a=2*i, b=2*i+1, c=2*(i+1), d=2*(i+1)+1;
 indices.push(a,b,d, a,d,c);
}
```
Need check winding. Compute normal? For positions along z, triangles. Fine. `computeVertexNormals()`.
Need leaf material double side. Good.
Need maybe add a central spine? Not necessary.

Need boat creation. Function? Just code.
```
const boat = new THREE.Group();
const hullMat = new THREE.MeshStandardMaterial({ color:0x3f2a1d, roughness:0.65, metalness:0.05 });
const deckMat = new THREE.MeshStandardMaterial({ color:0x8a5a36, roughness:0.75 });
const cabinMat = new THREE.MeshStandardMaterial({ color:0xe8e0cf, roughness:0.6 });
const mastMat = new THREE.MeshStandardMaterial({ color:0x6b4f31, roughness:0.8 });
const sailMat = new THREE.MeshStandardMaterial({ color:0xf5f2e6, roughness:0.75, side:THREE.DoubleSide });
...
```
Hull:
```
const hull = new THREE.Mesh(new THREE.BoxGeometry(1.7,0.85,2.8), hullMat);
hull.position.set(0,-0.05,-0.1);
boat.add(hull);
```
Bow:
```
const bow = new THREE.Mesh(new THREE.ConeGeometry(0.85,1.1,8), hullMat);
bow.rotation.x = Math.PI/2;
bow.position.set(0,-0.05,1.95);
boat.add(bow);
```
ConeGeometry radius .85, height 1.1. But cone axis rotated along z; center at y=-0.05? After rotation, cone extends along z, but its cross-section vertical? Rotating around X maps y axis to z. The cone base circle originally in XZ plane? ConeGeometry has base circle in XZ plane, apex at y. After rotateX(90), base circle lies XY plane? Let's see: original cone base at y=-h/2, vertices x,z. RotateX: y' = y cos - z sin = -z (because cos=0), z' = y sin + z cos = y. So base circle vertices x, y'=-z, z'=-h/2. So cross-section in x-y with radius .85; yes vertical height radius. Good. Cone apex at z'=+h/2. Good. So bow cone is a vertical cross-section? It forms pointed wedge with circular cross-section, vertical extent 1.7? Because base radius .85 -> vertical from -0.85 to0.85; height maybe more than hull. With position y=-0.05, bow extends y from -0.9 to0.8. Hull vertical from -0.475 to0.375. Bow may be too tall. Need scale bow y? We can scale `bow.scale.y = 0.5`? Since after rotation, vertical dimension is base radius .85. Need same hull height .85. Scale y .5 -> .425 top and bottom. Use `bow.scale.set(1, 0.55, 1)`? But rotation then scale? Object scale applied before rotation? Mesh scale applies to geometry; local y scale? After creating rotated geometry? If set mesh rotation.x and scale.y, scale is local object axes after rotation? Object matrix order T*R*S; scale y before rotation, so scaling local y (cone axis) would shorten length, not vertical. Hmm. Better create cone rotated at geometry level and scale geometry? Simpler use `ConeGeometry(0.85,1.1,8)` and set `bow.scale.set(1, 0.55, 1)`? Actually geometry's local y axis (cone axis) after mesh rotation is mapped to z. Scaling geometry's local y by 0.55 shortens length along z, not vertical. Scaling local x/z affects cross-section; we want vertical (world y after rotation corresponds local z? Because rotation X maps local z to local? Rotation X: world y = -local z. So to reduce vertical, scale local z, not y. The cone base radius in local x/z. Set scale.z? But mesh scale local z. Then after rotation, local z maps to y, so scaling z reduces vertical height; local x remains width. And scale.y reduces length. Need set `bow.scale.set(1.0, 1.0, 0.55)` maybe. But rotation.x then scale z. Cross-section vertical reduced. Good. But object matrix scale then rotation. So `bow.scale.set(1,1,0.55);` reduces base circle z => vertical after rotation. Fine. But length .55? Wait scale local y affects length; leave 1. Good. So bow height along z =1.1, vertical thickness = .85*.55*2=0.935. Good close hull. Use. But perhaps not necessary. Cone geometry maybe fine.
Need hull shape. Good.
Deck:
```
const deck = new THREE.Mesh(new THREE.BoxGeometry(1.35,0.12,2.2), deckMat);
deck.position.set(0,0.44,-0.2); boat.add(deck);
```
Cabin:
```
const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.95,0.65,0.9), cabinMat);
cabin.position.set(0,0.83,-0.85); boat.add(cabin);
```
Need maybe cabin roof darker. Add roof box maybe. Not needed.
Mast:
```
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.06,0.08,3.2,8), mastMat);
mast.position.set(0,2.1,0.35); boat.add(mast);
```
Base at y=0.5, top 3.7. Good.
Boom:
```
const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.04,0.04,1.3,8), mastMat);
boom.rotation.x = Math.PI/2;
boom.position.set(0,0.9,1.05); boat.add(boom);
```
Rotation x maps length along z. Center z 1.05, length 1.3 from 0.4 to1.7. Good. The boom starts near mast at z0.4. Good.
Sail triangle:
vertices:
top mast at (0,3.65,0.35); bottom boom at (0,0.95,1.6); bottom mast at (0,0.95,0.35). Need normal. `sailGeo.computeVertexNormals()`. Mesh `sail` at group no position.
But triangle orientation x=0 plane. The hull mast at x=0, so sail is vertical plane. Good.
Need maybe sail curvature? Simple triangle. Add.
Need portholes:
```
const glassMat = new THREE.MeshStandardMaterial({ color:0x2b3b44, roughness:0.3, metalness:0.1 });
const porthole = new THREE.Mesh(new THREE.CircleGeometry(0.12, 12), glassMat); porthole.position.set(0.46,0.85,-0.85); porthole.rotation.y = Math.PI/2? 
```
Maybe unnecessary. Add two circles on cabin sides? CircleGeometry plane XY; to face +x, rotateY(π/2). This adds meshes. Fine. But not required. Could add. Keep code not too long. Good.

Need boat offset and initial. `const BOAT_OFFSET = 0.42;` maybe global. Need update.
Need boat traverse cast shadow. `boat.traverse((obj: THREE.Object3D) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });`
Need `boat.rotation.order = 'YXZ';` Good.
Need `scene.add(boat); (window as any).__boat = boat;`

Need updateBoat function. Use constants. 
```
function updateBoat(t: number): void {
 const x = 12 + 1.8 * Math.sin(t * 0.025);
 const z = 14 + 1.6 * Math.sin(t * 0.019);
 const dx = 1.8 * 0.025 * Math.cos(t * 0.025);
 const dz = 1.6 * 0.019 * Math.cos(t * 0.019);
 const yaw = Math.atan2(dx, dz);
 const fwdX = Math.sin(yaw); const fwdZ = Math.cos(yaw);
 const rightX = Math.cos(yaw); const rightZ = -Math.sin(yaw);
 const h = heightAt(x, z, t);
 const hF = heightAt(x + fwdX * 2.0, z + fwdZ * 2.0, t);
 ...
 const pitch = -Math.atan2(hF - hB, 4.0);
 const roll = Math.atan2(hR - hL, 2.0);
 boat.position.set(x, h + BOAT_OFFSET, z);
 boat.rotation.set(pitch, yaw, roll);
}
```
Need yaw at t: derivative positive. But if dx/dz both zero? no. Good. Need boat within 25. Good.

Need initial updateBoat(0). Good.

Need leaves update(0). Good.

Need animation loop. Need `let oceanTime = 0; let previous = performance.now(); let ready = false;`
```
renderer.setAnimationLoop(() => {
 const now = performance.now();
 const dt = Math.min(0.05, Math.max(0, (now - previous) / 1000));
 previous = now;
 oceanTime += dt;
 waterMaterial.uniforms['uTime'].value = oceanTime;
 updateBoat(oceanTime);
 updateLeaves(oceanTime);
 renderer.render(scene, camera);
 if (!ready) { (window as any).__ready = true; ready = true; }
});
```
Need first frame render after updating. Good.
Potential issue: `waterMaterial.uniforms['uTime'].value = oceanTime;` uniforms value typed any. Good.
Need `__ocean` expose. Define after ocean creation:
```
(window as any).__ocean = { heightAt, time: () => oceanTime };
```
But oceanTime defined later? Need if variable declared before? Yes define `let oceanTime = 0;` before exposing. Need `heightAt` function. Could expose after oceanTime initialization. Put `let oceanTime = 0;` near top before. Then after water create: `(window as any).__ocean = { heightAt, time: (): number => oceanTime };`
Need TypeScript no issue. Fine.

Need `__ready` initial? maybe not set. fine.

Need resize:
```
window.addEventListener('resize', () => {
 camera.aspect = window.innerWidth / window.innerHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(window.innerWidth, window.innerHeight);
});
```
Need renderer setPixelRatio. Good.

Need maybe animation starts after initial update; first render.

Need `renderer.setAnimationLoop` callback type. Fine.

Potential strict issue: `sky.material.uniforms['sunPosition'].value.copy(sunDir);` `value` is `any`, so `.copy` exists. Fine. But TS may complain `Object is possibly 'undefined'`? `uniforms['sunPosition']` with index signature returns IUniform (not undefined? In TS index signature `{[uniform:string]: IUniform}`; access maybe IUniform. With noUncheckedIndexedAccess? Not in strict (noUncheckedIndexedAccess is not part of strict). So no. If it were, could error; not. Good.
Need `waterMaterial.uniforms['uTime']` similar. Fine.
Need `pos.getX(i)` etc. BufferAttribute count. Good.
Need `THREE.MathUtils.smoothstep(x,min,max)`: signature `smoothstep(x: number, min: number, max: number): number`. Good.

Need `Color.setHSL`. Fine.

Need perhaps `new THREE.Color().setHSL(...)` returns Color. Good.
Need `leaves.setColorAt(i, color)`. `color` type Color. Good.

Need `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;` instanceColor type `InstancedBufferAttribute | null`. Truthy. Good.
Need maybe after initial matrices set, `leaves.instanceMatrix.needsUpdate = true` in updateLeaves.

Potential issue: `THREE.CatmullRomCurve3([p0,p1,p2,p3])` typed. Good.
Need TubeGeometry path. Good.

Need palm leaves count maybe data.length. Good.
Need `leafData` type. Define interface:
```
interface LeafData {
 position: THREE.Vector3;
 yaw: number;
 droop: number;
 scale: number;
 phase: number;
}
```
Need arrays. Good.

Need `palmLocations: Array<[number, number]>`. Destructure. Good.

Need color attribute in island geometry. `pos.count` maybe getter. Good. `colors` Float32Array. Good.
Need `const colorAttr = new THREE.BufferAttribute(colors, 3); islandGeo.setAttribute('color', colorAttr);`
Need `islandMat` vertexColors true. Good.
Need `islandGeo.computeVertexNormals()` after colors? before/after. fine.

Need islandHeightAt using `Math.pow`. Good. Need smooth. Implement:
```
function islandHeightAt(x: number, z: number): number {
 const r = Math.hypot(x, z);
 const theta = Math.atan2(z, x);
 const edge = 21.0 + 3.2*Math.sin(theta*3.0 + 0.7) + 1.7*Math.cos(theta*5.0 - 0.4);
 if (r >= edge) {
   return -Math.min(7.0, 0.25 + (r - edge) * 0.35);
 }
 const t = 1.0 - r / edge;
 const base = 10.5 * Math.pow(t, 1.55);
 const ridge = 1.9 * Math.max(0, Math.sin(x*0.22 + z*0.17 + 0.9)) * Math.pow(t, 3.0);
 const ripple = 0.55 * Math.sin(x*0.55 + 0.5) * Math.cos(z*0.45 - 0.2) * Math.pow(t, 2.2);
 return Math.max(-0.2, base + ridge + ripple);
}
```
At center t=1, base=10.5, ridge =1.9*sin(.9)=1.488, ripple maybe .55*sin(.5)*cos(-.2)=.55*.479*.980=.258 =>12.25. Good. At r near edge y=0. At r=15, if edge ~22, t=.318, base=10.5*.318^1.55=10.5*0.17=1.78; ridge ~1.9*sin(...)*.032 (small); y ~1.8. Good. At r=19 t=.136, base=10.5*.046=0.48. Good. Sand near water. Good.
Need outside negative. At r edge +? y negative. Good. Since island plane 64x64, corners r=45, edge avg 21; y=-min(7, .25+24*.35=8.65) => -7. So island mesh underwater. Good. Water covers. Good.
Need maybe at island edge height 0 exactly. For water waves, island shore at y=0 but waves maybe cover. Fine.
Need palms base y. Choose radii 8-15, heights ~2-5. Good. Some at center high. Good.

Need island diameter 42. Good.

Need maybe island mesh geometry size 64, enough. Good.

Need potential z-fighting where island edge at y=0 and water wave maybe. But water opaque, island edge slopes. Fine.

Need water plane size 600. It covers island outside. Since island mesh underwater at edges. Good.
Need maybe island terrain is visible above waves; shore. Fine.

Need water shader foam near shore ring uses distance 18-33. But actual island edge depends theta 18-25. Good.

Need shadows. Island receives shadows from palms. But palm leaves instanced cast shadows. Good.
Need directional light shadow camera covers island and boat. Ortho 60 centered target (0,2,0). Does it cover boat at (12,14)? Distance 18.4 <60. Good. Island radius 22 <60. Good.
Need light target added. Good.

Need maybe shadow camera orientation: DirectionalLight position from sunDir*130 (-97,27,-82), target (0,2,0). Orthographic camera has left/right etc. The shadow camera looks from light to target; its frustum in light space. Ortho 60 covers. Good.

Need maybe shadow map 2048. Good.

Need renderer shadowMap.autoUpdate? default. Fine.

Need tone mapping and exposure. Good.
Need maybe set `renderer.physicallyCorrectLights`? Removed. Skip.
Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap`. Good.
Need maybe `renderer.setClearColor`? Sky. Fine.

Potential TypeScript issue: `renderer.setAnimationLoop(() => { ... });` callback expects XRFrame? It compiles. Good.
Need `performance.now()` returns DOMHighResTimeStamp. good.

Need maybe `window.innerWidth / window.innerHeight`. good.

Now shader code details. Need include `precision highp float` maybe WebGLProgram adds? For ShaderMaterial, prefix includes precision. But can include? It may duplicate? Including precision in shader string is okay? WebGLProgram already prepends `precision highp float;`? Actually for ShaderMaterial it prepends precision too. Duplicate precision directives allowed? Multiple precision statements okay. But custom shaders often include no precision. However adding `precision highp float;` may be okay. Fine.

Need vertex shader includes `#include <common>` maybe includes `PI` etc. Good. `#include <fog_pars_vertex>`. Need maybe `varying vec3 vWorldPosition;` etc. Good.
Need `uniform float uTime;` but we use. Good.
Need maybe `uniform vec3 uSunDir` in vertex? not needed. Fragment uses. Fine.
Need `out vec2 grad` in waveHeight. GLSL function with out param. Good.

Need fragment shader includes: `#include <common>` includes defines? Fine. `#include <fog_pars_fragment>`. Need `uniform float uTime;`, etc. Need `varying vec3 vWorldPosition; varying vec3 vNormal; varying float vHeight;`. Good.
Need cameraPosition uniform built-in. Good.
Need `smoothstep` with vHeight. Good.

Let's think about Fresnel reflection. Reflect vector `R = reflect(-V, N)`. For water surface normal up, V from camera to water? `V = normalize(cameraPosition - vWorldPosition)` points from surface to camera. `reflect(-V, N)` reflects view ray? In shader, incident direction from camera to surface is -V? Reflection of direction from surface to camera? Actually reflection formula: reflect(I,N) where I is incident vector pointing toward surface (from eye to surface). So I = -V. R = reflect(I,N) = reflect(-V,N). Good. Then sky mix based on R.y. Good.

Specular `H = normalize(L+V)`, dot(N,H). Good.
Need sun glint. Good.
Need water base maybe dark. Colors. Good.
Need foam pattern. Good.

Need water uniform fog? ShaderMaterial with fog true. Include fog chunks. Good.

Potential runtime GLSL error: Using `#include <tonemapping_fragment>` after `gl_FragColor` but no `toneMapping` defines? ShaderMaterial with renderer toneMapping ACES and `material.toneMapped` default true? WebGLProgram sets `TONE_MAPPING` and includes `tonemapping_pars_fragment` if toneMapping != NoToneMapping and material.toneMapped true. Good. `ShaderMaterial.toneMapped` exists default true. So fine.
Need `colorspace_fragment` includes `linearToOutputTexel` function? WebGLProgram prefix includes colorspace pars? Hmm. For ShaderMaterial, WebGLProgram may include `colorspace_pars_fragment` if outputColorSpace? I think yes. If not, shader compile error. Let's verify. In WebGLProgram, prefixFragment for ShaderMaterial:
```
precision highp float;
#define SHADER_NAME ...
uniform mat4 viewMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
#define TONE_MAPPING
#include <tonemapping_pars_fragment>
#define SRGB_TO_LINEAR ...
#define LINEAR_TO_SRGB ...
#include <colorspace_pars_fragment>
...
```
Actually likely. Good.

Need `#include <fog_fragment>` after colorspace. Standard. Fine.

Need water geometry after rotateX. Need normals? Not attribute. Shader ignores normal. Good.

Need sky scale 800 and camera far 1200. Sky dome at 800. Camera at 35,12,35 inside. Good. But Sky's `scale.setScalar(800)` may transform world position 800; its mesh shader gradient uses `vWorldPosition` and camera. Good.
Need sun visible maybe. Sun elevation 12°, azimuth 230. Camera look at origin. Sun direction? It will be at world position sunDir*? The sky shader samples direction; sun appears maybe. Camera facing view direction (-35,-10,-35) normalized (-0.707,-0.202,-0.707). Sun direction (-0.75,0.208,-0.628). Dot with view = 0.530? compute -0.75*-0.707=0.530; 0.208*-0.202=-0.042; -0.628*-0.707=0.444; total .932. That's angle 21° from view center. Sun visible near center, good. Actually camera look at target y=2, view direction down; sun elevation 12°, difference? Dot .932 => 21.2° angle. With fov 50 vertical half 25, horizontal wider, sun within. Great. Good.

Need maybe sun light intensity and sky exposure. Use sky turbidity 6, rayleigh 1.5, mieCoefficient .005, mieDirectionalG .8, exposure 1.1. ToneMapping ACES. Good.

Need if sky scale 800 and far 1200, okay.

Need maybe fog far 330; water size 600. Distances from camera to far ocean corners > 400, fogged fully. Good. Sky unaffected by fog but horizon maybe fog. Good.

Need maybe fog near 90. Boat at ~50 not fog. Island ~50. Good.

Need maybe sky horizon color matches fog. Fog color 0xb8d5e4. Sky horizon maybe light. Good.

Need initial wave time 0. At t=0 boat height. Good.

Need __ocean.time returns wave time in seconds shader uses right now. `oceanTime` updated. Good. But if called after render, matches. Good.

Need `heightAt` at t given. Good.

Potential issue: Shader's wave function uses `position.xz` local undisplaced. The geometry is rotated, so world xz = local xz. Mesh position zero, rotation identity. Good.
Need ocean centered origin. Good.

Need maybe use `PlaneGeometry(600,600,220,220)` then rotateX. Position attributes after rotate. Good.

Need `heightAt` wave time and uTime exactly. Good.

Need maybe JS wave constants. Build GLSL uses `w.dx` etc. JS heightAt uses same amplitude. Good.

Need maybe speed in shader `- speed * t`; JS `- w.speed * t`. Good.
Need phase. Good.

Need compute gradient. `grad += amplitude*k*d*cos(ph)`. JS no. Shader normal. Good.

Need maybe wave coordinate dot normalized. Good.

Need perhaps add small high frequency waves to normals? Already 4. Good.

Need boat pitch/roll. HeightAt samples. Good.

Need "Every frame its height follows water: y = heightAt(x,z,time()) plus constant offset." We set group y. Good.
Need "pitch and roll follow wave slope (sample heightAt in front, behind, beside hull)." We sample. Good.

Need "boat staying within 25 units" drift. Max 20.8. Good.
Need "about 4 units long" hull + bow 3.9. Good.

Need island peak 5-15. 12. Good.
Need at least 5 palms. 6. Good.
Need all leaves one instanced mesh at least 30 instances. 60. Good.
Need instance matrices every frame. yes.
Need island receive shadows. yes.
Need expose __island. Mesh. Good.

Need "mast and sail; at least 3 meshes in one Group". yes.

Need maybe boat meshes cast shadows. traverse. Good.

Need "sky: gradient sky dome or Sky addon with visible sun position." Sky addon. Good.
Need "DirectionalLight as sun matching sky's sun direction, casting shadows." yes.
Need "hemisphere or ambient fill". yes.
Need scene.fog. yes.
Need ACES. yes.
Need sRGB. yes.

Need "PerspectiveCamera at exactly (35,12,35) looking at (0,2,0); keep this view." We set exact. No controls. Good.
Need "run smoothly" okay.

Now implementation details and TypeScript potential errors:

`sky.material.uniforms['turbidity'].value = 5.5;` If TypeScript @types Sky maybe `Sky` has `material: ShaderMaterial` and `ShaderMaterial.uniforms` index signature. Good.

`sunLight.shadow.camera` type `OrthographicCamera`; updateProjectionMatrix. Good.

`hemi` variable? unused? `const hemi = ...; scene.add(hemi);` no issue. Could name ambientFill.

`scene.background` maybe set. No.

Need `document.body.style.margin = '0';`. Fine.

Need renderer.domElement style. `renderer.domElement.style.display = 'block';` style property. Good.

Need `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` devicePixelRatio exists. Good.

Need `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe use `window.addEventListener('resize', () => { ... })`. Fine.

Need `let previous = performance.now();` before loop. Good.

Need update leaf matrices initial. We call `updateLeaves(0)` after creation. Good. But `updateLeaves` uses `oceanTime`? no arg. Good.

Need `updateBoat(0);` after boat creation. Good.

Need animation loop. Good.

Need `__ready` after first render. Good.

Need no external assets. Good.

Let's consider shader fog. ShaderMaterial with `fog: true`. If using `ShaderMaterial` and include fog chunks, renderer supplies fog uniforms? Let's verify. In WebGLMaterials.refreshMaterialUniforms, if material.isShaderMaterial? It only refreshes uniforms from material? Actually for ShaderMaterial, uniforms are user-provided; fog uniforms are added by WebGLRenderer? In WebGLRenderer.setProgram, it calls `materialProperties.uniforms`? Hmm. Let's recall: For ShaderMaterial, `WebGLRenderer` calls `refreshMaterialUniforms(uniforms, material, ...)`? It might not refresh fog. The program has uniforms for fog if chunks, but the uniform values come from material.uniforms. For ShaderMaterial, you must include fog uniforms yourself? Standard examples with ShaderMaterial fog use:
```
uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, ...]),
fog: true
```
Aha! Important. For ShaderMaterial, built-in fog uniforms are not automatically in material.uniforms? The renderer sets fog uniforms only for built-in materials? Let's check. In WebGLRenderer, `refreshFogUniforms` is called in `setProgram` for materials with `material.fog === true`? It uses `materialProperties.uniforms` which for ShaderMaterial is `material.uniforms`? Actually for ShaderMaterial, WebGLProperties stores uniforms? It uses `material.uniforms`. If fog uniforms absent, refreshFogUniforms may set them? Let's recall code:
```
if ( material.isShaderMaterial || material.isRawShaderMaterial ) {
  ...
} else {
  ...
}
```
`refreshFogUniforms` maybe:
```
if ( material.fog === true ) {
  refreshFogUniforms( m_uniforms, fog );
}
```
Where m_uniforms = materialProperties.uniforms. For ShaderMaterial, materialProperties.uniforms = material.uniforms? Maybe it can add fog uniforms? Hmm. `refreshFogUniforms` expects uniforms.fogColor, fogNear etc; if absent, error? It might assign new properties? In JS, `uniforms.fogColor.value.copy(...)` would fail if undefined. Thus ShaderMaterial fog requires merging `UniformsLib.fog` into uniforms. Common Three custom shader examples use `UniformsUtils.merge([UniformsLib.fog, custom])` and `fog: true`. Good catch.

Need include fog uniforms. Use:
```
import * as THREE from 'three';
...
const uniforms = THREE.UniformsUtils.merge([
  THREE.UniformsLib.fog,
  { uTime: { value: 0 }, ... }
]);
```
`THREE.UniformsLib` exported? Yes. `UniformsUtils.merge` exists. Need types. `UniformsLib` maybe exported in @types/three. Yes. `UniformsLib.fog` property. Use. This ensures fog uniforms. Then `fog: true`. Good.
Need note `UniformsUtils.merge` clones uniforms; `uDeepColor` Color etc. Values okay. The merged object's uTime value number? `UniformsUtils.merge` clones but returns `{ [uniform:string]: IUniform }`. Good. Then update `uniforms.uTime.value = oceanTime`. Good.

Need shader fog chunks require fog uniforms. Good.

For water uniforms, define:
```
const waterUniforms = THREE.UniformsUtils.merge([
  THREE.UniformsLib.fog,
  {
    uTime: { value: 0 },
    uSunDir: { value: sunDir.clone() },
    ...
  }
]);
```
But `UniformsUtils.merge` may clone `sunDir`? It clones values if clone method? It might clone Color and Vector3; okay. Need `uSunDir` value Color? Vector3; clone. But then `sunDir` reference? We can use waterUniforms.uSunDir.value anyway. Need no issue.
Need if `UniformsUtils.merge` shallow? Fine.
Need `waterUniforms.uTime.value = oceanTime`.
Need typed. `const waterUniforms = THREE.UniformsUtils.merge([...]);` inferred return type `{ [uniform: string]: IUniform }`. Good.
Need shader uses `uniform vec3 uSunDir`, etc. Good.

Need fog uniforms included. Good.

Need sky material uniforms not fog. Sky separate. Good.

Need maybe water `fog: true` and uniforms. Good.

Need `ShaderMaterial` constructor with `uniforms: waterUniforms`. Good.

Need ensure `UniformsLib.fog` exists typed. In @types/three, `UniformsLib` variable? I think exported `UniformsLib: { [key: string]: UniformsGroup? }` Hmm. Let's recall @types/three: `export const UniformsLib: { [name: string]: IUniform; };` maybe groups. Actually `UniformsLib` is a namespace with properties `common`, `specularmap`, `envmap`, `aomap`, `lightmap`, `emissivemap`, `bumpmap`, `normalmap`, `displacementmap`, `roughnessmap`, `metalnessmap`, `gradientmap`, `fog`, `lights`, `points`, `sprite`. In types maybe `UniformsLib` object. Good.
Need `UniformsUtils.merge( uniforms: Array<{ [uniform: string]: IUniform }> ): { [uniform: string]: IUniform }`. Good.

Need maybe `THREE.UniformsUtils.merge` will clone `uTime` etc. Fine.

Need maybe if `waterUniforms.uTime` access, value any. Good.

Need `waterUniforms['uTime']` no issue. Use bracket.

Need maybe no external asset.

Now potential issue with shader `#include <fog_pars_vertex>` and `#include <fog_vertex>` requiring `vFogDepth` and `mvPosition`; we have. Good.
Need `#include <fog_pars_fragment>` declares fogColor etc. Good.
Need `#include <fog_fragment>` applies using `vFogDepth`. Good.

Need water fragment includes `#include <common>` maybe common defines `PI`. Good.

Need maybe `gl_FragColor` and tone mapping. Fine.

Need if ShaderMaterial has fog but `UniformsLib.fog` provides fogColor, fogNear, fogFar, fogDensity. Good.

Need maybe water fragment `#include <fog_fragment>` after `colorspace_fragment` standard. Good.

Need maybe `scene.fog.color` linear. Fine.

Now TypeScript specifics with `UniformsUtils.merge` and `UniformsLib.fog`. Fine.

Need perhaps `THREE.UniformsLib.fog` not exported as `UniformsLib` but as `UniformsLib` from three. It is. Good.

Need maybe `new THREE.Fog(0xb9d6e6, 80, 330)` color. Good.

Need `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Need `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Need camera far maybe 1200. Good.

Need sky scale 800. Good. But if camera far 1200, sky at radius 800. Good. Fog may affect sky? Sky material own shader no fog. Good.

Need water shader uTime set. Good.

Need boat update in animation. Good.

Need maybe ocean waves use time that accumulates dt. If tab inactive dt capped to 0.05, waves slow but okay. `Math.min(0.05, ...)`. Good.

Need expose heightAt globally? __ocean. Good.

Need maybe add `window` type any. Good.

Let's write full code carefully.

Code:

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

type Wave = {
  dirX: number;
  dirZ: number;
  amplitude: number;
  wavelength: number;
  speed: number;
  phase: number;
};

const waves: Wave[] = [
  { dirX: 0.8, dirZ: 0.6, amplitude: 0.35, wavelength: 20, speed: 1.05, phase: 0.25 },
  { dirX: -0.6, dirZ: 0.8, amplitude: 0.27, wavelength: 13, speed: 1.65, phase: 1.7 },
  { dirX: 0.96, dirZ: -0.28, amplitude: 0.18, wavelength: 9, speed: 2.25, phase: 0.9 },
  { dirX: -0.5, dirZ: -0.866, amplitude: 0.12, wavelength: 6.5, speed: 3.0, phase: 2.6 }
];

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of waves) {
    const k = (Math.PI * 2) / w.wavelength;
    const phase = (w.dirX * x + w.dirZ * z) * k - w.speed * t + w.phase;
    h += w.amplitude * Math.sin(phase);
  }
  return h;
}

function buildWaveGLSL(): string {
  let glsl = '';
  for (const w of waves) {
    glsl += `
    {
      vec2 d = vec2(${w.dirX.toFixed(6)}, ${w.dirZ.toFixed(6)});
      float k = 6.28318530718 / ${w.wavelength.toFixed(6)};
      float ph = dot(p, d) * k - ${w.speed.toFixed(6)} * t + ${w.phase.toFixed(6)};
      float c = cos(ph);
      h += ${w.amplitude.toFixed(6)} * sin(ph);
      grad += ${w.amplitude.toFixed(6)} * k * d * c;
    }`;
  }
  return glsl;
}
const waveGLSL = buildWaveGLSL();
```

Need `toFixed` exists. Good.

Then vertex shader. Use template literal with `${waveGLSL}`.

Let's write fragment. Need avoid GLSL reserved `distance`? fine.

Potential issue: In GLSL, `float pattern = 0.5 + 0.5 * sin(...) * sin(...);` okay.
Need `shore` maybe:
```
float dist = length(vWorldPosition.xz);
float shore = smoothstep(18.0, 23.0, dist) * (1.0 - smoothstep(24.0, 33.0, dist));
```
At dist=23: first=1, second=0 ->1. At dist=24 second=0 ->1. At dist=28 second smoothstep(24,33,28)= (4/9)^2? smoothstep=0.198? Actually smoothstep with t=(28-24)/9=.444; smoothstep=.444^2*(3-2*.444)=.197*.? 3-.888=2.112; .197*2.112=.416. So shore=.584. At dist=30 t=.667; smoothstep=.667^2*(3-1.333)=.444*1.667=.741; shore=.259. Good.
Need crest `smoothstep(0.5,0.9,vHeight)`. Good.
Need foamAmount maybe `crest * 0.55 + shore * 0.55 * (0.5 + pattern*0.5) * smoothstep(0.0,0.6,vHeight);`
But if shore at distance ~24 and height maybe negative, use smoothstep(-0.2,0.6,vHeight). At waves trough, no foam? Maybe. Fine.
Need color. Good.

Need spec. Use `float spec = pow(max(dot(N, H), 0.0), 140.0) * 3.0;` plus `glint`. Good.

Need water material. Good.

Need define `oceanTime` before __ocean. Put `let oceanTime = 0;` before ocean creation maybe after renderer. Fine.

Need create scene before renderer? Usually renderer first. Need `(window as any).__renderer = renderer;` after. Good.

Need set body styles. Good.

Need camera. Good.

Need sky and sun. Good.

Need water. Good.

Need island. Good.

Need palms. Good.

Need boat. Good.

Need update functions. Good.

Need animation. Good.

Let's consider TypeScript compile for `THREE.Color().setHSL` with `h,s,l` all numbers. Good.

Need `const leafColor = new THREE.Color();` set. Good.

Need `leafData` interface and array. Good.

Need `leafCountPerPalm = 10;` total 60. Good.

Need maybe trunk group cast shadow. Good.

Need create coconuts? Not necessary. Could add small spheres at crown for visual. But at least 5 palms. Fine.
Need maybe leaf instances all leaves of all palms. Yes.

Need update leaf matrices uses `data.scale` number. Good.
Need `tempScale.set(data.scale, data.scale, data.scale)`; leaf geometry extends z 2; uniform scale. Fine.
Need `tempPos.copy(data.position); tempPos.y += Math.sin(...) * 0.025;` Good.
Need temp variables:
```
const yAxis = new THREE.Vector3(0,1,0);
const xAxis = new THREE.Vector3(1,0,0);
const yawQuat = new THREE.Quaternion();
const droopQuat = new THREE.Quaternion();
const leafQuat = new THREE.Quaternion();
const leafPos = new THREE.Vector3();
const leafScale = new THREE.Vector3();
const leafMatrix = new THREE.Matrix4();
```
These global. Good.

Need `updateLeaves(t: number): void`.
Need `leaves.instanceMatrix.needsUpdate = true;`.
Need `leaves.instanceColor` update initially. Good.

Need `updateBoat(t)`. Use `heightAt`. Good.

Potential issue: `boat.rotation.set(pitch, yaw, roll);` with order YXZ. Euler.set has optional order? We set boat.rotation.order. Good.
Need yaw maybe around 0.98; boat initial heading. Good. But the boat's mast/sail orientation. Fine.

Need maybe boat's hull local forward +z. Good.

Need island mesh and palms at center. The boat at (12,14). Island radius 21, boat at distance 18.4 from origin? Wait boat at (12,14) distance 18.4, which is inside island edge ~21! The boat is on land/at island, not next to island on ocean! Requirement boat floating at about (12,0,14) next to tropical island centered origin. Island about 30-50 across radius 15-25. Boat at distance 18.4 could be inside island shore. Need adjust island radius so boat is outside? Hmm requirement boat at about (12,14) and island centered origin 30-50 across. If island radius ~21, boat at 18.4 is inside island. That's bad. Need island edge such that boat at distance 18.4 is in water? But island 30-50 across means radius 15-25. Boat at 18.4 could be inside. We need make island smaller? "about 30 to 50 units across" means diameter. Could make island diameter 30 => radius 15. Boat at 18.4 outside. But palms at radius up to 15. Use edge ~14-16. Peak still 5-15. That works: island across ~30-36. Boat at distance 18.4 just offshore. Good. But requirement "30 to 50 units across"; radius 15-18. Let's set edge = 15.0 + 2.0 sin... +1.0 cos... => diameter about 30-36. Boat at distance 18.4 outside edge maybe 15-18, could be near shore. Need ensure boat outside island. Use island edge max 17 maybe. Boat distance 18.4, water around. But drift can go as low? Boat x=12±1.8, z=14±1.6. Min distance at (10.2,12.4)=16.0; max 20.8. Island edge could be up to 18 at some angles. At boat angle ~40°, edge? Need compute. We need island smaller enough so boat remains outside. Use edge base 13.5 + 2.2 sin +1.2 cos => max 16.9. Boat min distance 16.0 near edge. It might overlap shoreline. Hmm. But requirement island 30-50 across: diameter 27-34 with base 13.5. "about 30 to 50" okay 27 maybe slightly. Use base 15, max 18.3; boat min 16 maybe inside. Not ideal.
Maybe adjust boat drift to stay farther? Requirement "floating at about (12,0,14)" and within 25. Distance 18.4. Island diameter maybe 30 => radius 15; boat outside. Use island edge base 14, max 16.5. Diameter ~28-33. Slightly below 30 but okay "about". Need palm positions radius <=12. Use edge 14.5 + 2.0 sin +1.0 cos => min 11.5 max 17.5. Boat min 16 could be near/inside at angle where edge max. Need maybe boat drift amplitude small, min distance 17.0? Use drift x=12+1.3sin, z=14+1.2sin => min 16.4. Island edge max 17.5. Hmm. Need ensure boat at about (12,14) outside. Set island edge max 15.5. Base 13.4 +1.6+0.5 =15.5. Diameter up to31. Boat min 16.4 outside. Good. Peak 10.5. Palms positions within radius 10-12. Island across 27-31. Good.
But maybe test expects island 30-50 across. Use base 15.0, edge max 17.5, boat at 18.4 outside, min drift 16.4 could overlap if edge at that angle. Need compute edge at boat angle. At (12,14), theta=atan2(14,12)=0.862 rad (49.4°). Edge = base 15 +3.2 sin(3θ+0.7)+1.7 cos(5θ-0.4). Compute: 3θ=2.586+0.7=3.286 sin=-0.144 -> -0.46; 5θ=4.31-0.4=3.91 cos=-0.70 -> -1.19. Edge=13.35. Good! At boat angle edge 13.35, boat distance 18.4 outside by 5. At drift min 16.4 still outside. Great. The max edge 17.5 occurs elsewhere. Boat angle maybe changes little; fine. So island diameter 30-? base 15, min edge 15-4.9=10.1, max 19.9? Wait base 15 +3.2 sin +1.7 cos => max 19.9, min 10.1. Diameter maybe 20-40. Requirement 30-50 average. Maybe too irregular. Use base 16, ampl 2.5 and1.0 => max 19.5, min 12.5. diameter 25-39. Good. At boat angle: 16+2.5 sin(3.286)=16-0.36 +1.0 cos(3.91)=16-0.36-0.70=14.94. Boat 18.4 outside. Good. Average diameter 32. Peak 10.5. Use base 16, ampl 2.5,1.0. Island across 25-39, about 30-40. Good. Palms positions radius up to 12. Good.
Need island geometry 64x64. Edge max 19.5 within. Good. Boat outside. Good.
Need palm positions: choose radius 6-13 within edge. At some angles edge 12.5, need radius <=10. Use positions:
[-4.5,-2] r4.9; [5.5,-6] r8.1; [-9,7] r11.4; [8,9.5] r12.4 but edge at angle maybe? Need check maybe. [13.5,-5] r14.4 could be near/outside depending edge. Use smaller. Let's choose safe r <=11:
[-4.5,-2.0] r4.9
[5.5,-6.0] r8.1
[-9.0,7.0] r11.4
[8.0,5.0] r9.4
[10.5,-3.0] r10.9
[-10.0,-5.0] r11.2
All within min edge 12.5. Good. 6 palms. Heights. Good. Island diameter 25-39. Good.
Need boat outside island at distance 18.4. Good.

Need islandHeightAt edge function with base 16.0, 2.5 sin, 1.0 cos. Peak maybe 10.8. Good.
```
const edge = 16.0 + 2.5*Math.sin(theta*3.0+0.7)+1.0*Math.cos(theta*5.0-0.4);
```
At boat angle edge 14.94. Boat outside. Good.
Need palms at r 11.4, edge maybe? For (-9,7): theta=-0.66? atan2(7,-9)=2.46 rad? Edge =16+2.5 sin(7.38+0.7=8.08 sin .93? wait) +1cos(12.3-0.4=11.9 cos .??). Could be. But likely >13. Use. Some palms could be near edge but okay.
Need island peak base 10.5, ridge. Good.

Need water shore foam ring around distance 15-30? Island edge 12.5-19.5. Foam should near shore ~15-30. Use shore mask around 14-26. Let's update fragment: `float shore = smoothstep(12.0, 18.0, dist) * (1.0 - smoothstep(19.0, 28.0, dist));` This ring around 18-19. But island edge variable. Better ring 12-24. At d=18 first=1, second=0 ->1; d=22 second smoothstep(19,28,22)=0.16 ->0.84. d=26 .7 ->0.3. Good. Foam from 16-26. Boat at d~18.4 will be in foam? Could be. But maybe okay. Maybe foam near shore, boat maybe in ring. Not ideal but okay. We can restrict to d < 20? Hmm. Water foam near shore not on boat. Boat at 18 could be over foam. That's fine maybe.
Need actual island edge at boat angle 15; boat 18 just offshore, foam ring plausible. Good.

Need wave height maybe at boat area. Good.

Need island height function uses `Math.max(-0.2, base+...)` inside edge; at edge y=0. Good. Outside negative. Good.

Need colors. For island y maybe 0-11. Sand at y<1.0; grass 1-4.5; rock above. Good.

Need palms base y. At r 11.4, t=1-11.4/edge. Need edge around? likely 15, t=.24, base=10.5*.24^1.55=10.5*.116=1.22. Good. Some y maybe 2. Good. Palms visible. Good.

Need maybe trunk height total from base y plus 5.0. Good.

Need leaves count. Good.

Need boat within 25. yes.

Need maybe camera at 35,12,35; distance to boat 18? boat visible. Island center. Good.

Need maybe boat too close to island shore? At (12,14) distance 18.4. Island edge at angle ~15, so boat is about 3 units offshore. Good.

Need water wave near shore. Good.

Now TypeScript compile code. Let's ensure no implicit any in callbacks. `renderer.setAnimationLoop(() => { ... });` no param, no implicit. `window.addEventListener('resize', () => { ... });` no param. `boat.traverse((obj) => { ... });` The callback parameter type inferred from traverse signature `(object: Object3D) => void`. No implicit any. Good.
Need `for (const w of waves)` types. Good.
Need `palmLocations` arrow maybe. Good.
Need `leafData` interface. Good.

Potential strict issue with `THREE.UniformsUtils.merge` and object with nested values: The type of array elements? `UniformsLib.fog` type `{ [uniform: string]: IUniform }`. The custom object maybe inferred `{uTime:{value:number},...}` not exactly `{[uniform:string]: IUniform}`? It may satisfy because IUniform<any> value any. `merge` parameter maybe `Uniforms[]`? Let's check d.ts:
```
export namespace UniformsUtils {
  function merge(uniforms: any[]): any;
  function clone(uniforms_src: any): any;
}
```
Maybe `merge` returns any. If returns any, then waterUniforms is any; no issues. But if strict noImplicitAny? Declared any fine. Good.
Need `UniformsLib` type. Fine.

Need maybe `ShaderMaterial` uniforms property accepts `{ [uniform: string]: IUniform }`. If waterUniforms any, okay.

Need `waterUniforms['uTime'].value = oceanTime;` if waterUniforms any, fine.

Need maybe `sky.material.uniforms['sunPosition'].value.copy(sunDir);` fine.

Potential issue: `THREE.Sky`? Imported.

Need `sky.material.uniforms['turbidity'].value = 5.5;` If sky.material.uniforms index signature. Fine.

Need `scene.add(sunLight.target)` after adding sunLight? Usually target can be added before/after. Add both. `sunLight.target.position.set(0,2,0); scene.add(sunLight); scene.add(sunLight.target);` Good.

Need maybe shadow camera `sunLight.shadow.camera` type `OrthographicCamera`; set `near`, `far`, etc. Good.
Need `sunLight.shadow.camera.updateProjectionMatrix();`. Good.
Need `sunLight.shadow.normalBias = 0.02;` property exists. Good.
Need `sunLight.shadow.bias = -0.0003;` property exists. Good.

Need `renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;`. Good.

Need maybe set `renderer.toneMappingExposure = 1.15;`.
Need maybe set `renderer.outputColorSpace = THREE.SRGBColorSpace;` property in types. Good.

Need sky `sky.material.depthWrite = false`; sky.material type ShaderMaterial. Good.
Need `sky.renderOrder = -1`; Mesh.renderOrder property. Good.
Need maybe `sky.material.side = THREE.BackSide`? Not needed.

Need water `ocean.frustumCulled = false;` maybe. `Mesh.frustumCulled`. Good. Better set false because large plane? no. Fine.

Need island `islandMesh.castShadow = true; islandMesh.receiveShadow = true;`. Good.

Need palm trunk `trunk.castShadow = true; trunk.receiveShadow = true;`. Good.
Need leaves `leaves.castShadow = true; leaves.receiveShadow = true; leaves.frustumCulled = false;`. Good.
Need maybe `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);`. Good.

Need boat meshes all shadows. `boat.traverse` sets. Good.

Need `window as any` casts. Good.

Potential issue with `const posAttr = islandGeo.getAttribute('position') as THREE.BufferAttribute;` If getAttribute returns `BufferAttribute | InterleavedBufferAttribute`, cast okay. `posAttr.count`. Good.
Need `new THREE.BufferAttribute(colors, 3)` type. Good.
Need `islandGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));` Good.
Need `islandGeo.computeVertexNormals();`. Good.

Need maybe if y outside negative, color underwater. Good.

Need `THREE.MathUtils.smoothstep(y, -0.2, 0.9)` returns. Good.

Need Color copy and lerp. Good.
Need `const islandColor = new THREE.Color();` inside loop. Good.

Need maybe colors normalized 0-1. Good.

Need `sand`, `wetSand`, etc. Define global or local.
```
const wetSand = new THREE.Color(0x9c8257);
const sand = new THREE.Color(0xd6bd82);
const grass = new THREE.Color(0x477a36);
const darkGrass = new THREE.Color(0x2f582d);
const rock = new THREE.Color(0x77705e);
const underwater = new THREE.Color(0x344642);
```
Need maybe use darkGrass in grass mix. 
```
else if (y < 3.8) {
  islandColor.copy(sand);
  islandColor.lerp(grass, smoothstep(y, 0.9, 3.8));
} else {
  islandColor.copy(grass);
  islandColor.lerp(darkGrass, 0.3?);
  islandColor.lerp(rock, smoothstep(y, 4.2, 9.5));
}
```
No need darkGrass maybe. Use.
Need for y 0.9-3.8 grass. For high rock. Good.

Need `Math.sin(x*0.8+z*0.6)` variation maybe:
```
const shade = 0.94 + 0.06 * Math.sin(x * 1.1 + z * 0.7);
islandColor.multiplyScalar(shade);
```
Could make colors varied. Good. But if multiply underwater too? fine. Need `multiplyScalar`. Good.

Need maybe wet sand to sand:
```
if (y < -0.2) islandColor.copy(underwater);
else if (y < 1.0) { islandColor.copy(wetSand); islandColor.lerp(sand, MathUtils.smoothstep(y, -0.2, 1.0)); }
...
```
At y=0 edge, wet sand to sand mix smoothstep(0,-.2,1)=0.166; dark. Good. Sand near water. Fine.

Need palms base. `const baseY = islandHeightAt(x, z);` if negative? positions safe. Good.

Need trunk curve. Use p0..p3. Need `new THREE.Vector3` each. Good.
Need maybe `trunkHeight = 4.6 + (i % 3) * 0.45`. Good. `leanX = Math.sin(i * 2.1) * 1.1; leanZ = Math.cos(i * 1.7) * 0.9;`.
Need crown at p3. Leaves. Good.

Need maybe add a small coconut cluster. Could add 3 small SphereGeometry meshes per palm. Adds more meshes. Not required. Maybe skip to keep concise. But "crown of leaves" enough.

Need leaf geometry local +Z. Droop rotation. Good.
Need leaf positions with slight crown radius. Good.
Need yaw/droop. `droop` positive rotates leaf down? Leaf local +Z; rotation x positive maps z to y? Rotate X: y' = y cos - z sin; z' = y sin + z cos. For local z positive, y' = -z sin, so positive droop lowers tip. Good. base droop 0.22 rad. Good.
Need `leafQuat.copy(yawQuat).multiply(droopQuat);` This applies droop first then yaw? q = qYaw * qDroop. When applied to vector, qDroop first, then yaw. So leaf droops down then yaw around. Good.
Need maybe roll sway? Not needed. Could add roll but no.

Need update leaf position y sway. Good.

Need `leaves.instanceMatrix.needsUpdate = true` every frame. Good.
Need `leaves.instanceColor` initial. Good.

Need update boat. Need local forward vector. `yaw = Math.atan2(dx, dz);` If dx and dz zero? not. Good.
Need heights. `hF` etc. Need pitch. Good.
Need maybe clamp pitch/roll to small? Could clamp to ±0.25 to avoid crazy. But wave slopes maybe fine. Requirement follows slopes. No clamp. Maybe `const pitch = -Math.atan2(hF - hB, 4.0);` with hF-hB up to 1.8, angle .42 rad (24°), okay. Roll .44 rad. Fine.
Need boat y exact. Good.

Need animation. Need initial updateLeaves and updateBoat before loop. Good.
Need `let previousTime = performance.now();` after setup. Good.
Need `let firstFrame = true;`. Good.

Need maybe set `(window as any).__ready = false;`? Not necessary. Could set false initially. Requirement after first frame true. If set false before. Fine:
```
(window as any).__ready = false;
```
Then after render set true. Good.

Need maybe do a render before loop? If loop sets animation, first frame in callback. Fine. But to set ready after first frame, use in callback. Good.
Need if renderer.setAnimationLoop called after all. Good.

Need maybe if user tests __ready immediately, asynchronous. Good.

Need maybe no animation if error. fine.

Need check `renderer.setAnimationLoop` callback receives time? We ignore. Use performance.now. Good.

Potential issue: `renderer.setAnimationLoop(() => { ... });` With strict, callback can be `null | XRFrameRequestCallback`, and our arrow no args is assignable? A function with fewer parameters is assignable to one with more? Yes. Good.

Need maybe `waterMaterial.uniforms['uTime'].value = oceanTime;` if merged uniform value cloned. Good.

Need maybe `sky.material.uniforms['sunPosition'].value.copy(sunDir);` if `sunPosition` uniform value is Vector3. Good.

Need create `sunDir` before water and sky. Good.

Need maybe set water `uSunDir` to `sunDir.clone()`. Good.

Need shader `uSunDir` matches light. Good.

Need "Fresnel reflection of the sky". We use horizon and sky colors. Good.

Need "deep/shallow color". yes.

Need "specular highlight". yes.

Need "foam near crests or shore". yes.

Need "sum of at least 3 directional waves". 4. Good.

Need "different directions wavelengths speeds". yes.

Need "waves clearly visible crest-to-trough about 0.5-2". sum amplitude .92 => crest-to-trough 1.84 (if all align). Good.

Need "Expose same wave function to JS". yes.

Potential issue: Shader's waves use `uTime` which starts 0 and increments. JS heightAt with oceanTime. Good.

Need maybe if animation dt capped, oceanTime not real elapsed but wave time. Time() returns. Good.

Need maybe `heightAt` uses waves constants exactly; shader generated from same. Great.

Need maybe no external assets.

Now, let's ensure code doesn't include `OrbitControls` unnecessary. No.

Let's write code in final exactly. But before final, think about TypeScript strict and addon import path. Some TS setups use `moduleResolution: bundler` and package exports. `three/addons/objects/Sky.js` import might not have types. However instructions mandate addons from 'three/addons/...'. We must follow. If tsc --strict with typical @types/three, might fail? The challenge expects. We can declare? Could add `// @ts-ignore`? Hard rules? Could add a module declaration? But single file. Need "compile with tsc --strict zero errors." If types missing, importing Sky may error. To be safe, could avoid addon import and implement custom sky dome, no external addon. But prompt says sky: gradient sky dome or Sky addon. We can use gradient sky dome ourselves, avoiding addon import. However user asked "Import addons from 'three/addons/...'." It says Addons from 'three/addons/...'. It doesn't require using addons. We can avoid addon import entirely. But hard rules mention Addons from path if used. To avoid type resolution issues, implement sky dome with ShaderMaterial. That may be safer. But the prompt specifically mentions Sky addon as option. Custom gradient sky dome with visible sun is allowed. Then no addon import. But they said "Import Three.js as ... Addons from 'three/addons/...'." Using no addons is okay. However adding a sky dome with sun disc and gradient is good. TypeScript simpler. But "visible sun position" can be sun disc via shader. Need directional light matching. We can implement. Which is better for tsc strict? Avoid potential addon types. But user asked maybe expects Sky addon? Not mandatory. Let's implement custom sky dome ShaderMaterial, no external addons. That guarantees compile if no addon types. But hard rule: "Addons from 'three/addons/...'." It's an instruction if using addons; not using is fine. Yet maybe they specifically want a Sky addon? Prompt: "A sky: a gradient sky dome or the Sky addon..." Either. Custom sky dome is acceptable. Good.

Let's decide. Custom sky dome avoids import `Sky`; but adds more shader code. We already have custom water. Could implement sky dome with `SphereGeometry(800,32,16)` and ShaderMaterial with gradient + sun disc. Need sky dome visible sun. Use `BackSide`, depthWrite false, fog false. It will not be affected by fog. Need sun direction uniform. Shader computes direction from camera? For sky dome, `vWorldPosition` and cameraPosition; direction = normalize(vWorldPosition - cameraPosition). Gradient based on direction.y. Sun disc: `float sunDot = dot(direction, uSunDir); float sun = smoothstep(0.9995, 0.9999, sunDot);` Actually visible sun angle small. Add glow `pow(max(sunDot,0), 1200)`. Need sky colors. Good. This is straightforward. Use one ShaderMaterial. No addon import. Then all code compiles if only three types. This might be safer. But prompt says "A sky: a gradient sky dome or the Sky addon, with a visible sun position." Custom gradient sky dome with sun disc satisfies. Good.

Need maybe also no addons import. Hard rule "Addons from 'three/addons/...'." Not triggered. Good. But maybe test expects `__sun` only. Fine.

Let's implement custom sky dome. Need ensure sky sphere radius 800 within camera far 1200. Camera inside. Shader material on sphere with side BackSide? If sphere radius 800 and camera inside, need BackSide to render inner surface. Use `side: THREE.BackSide`, `depthWrite:false`. It will render background. Render order maybe -1. Good.
Need sky ShaderMaterial uniforms:
```
uSunDir: {value:sunDir.clone()},
uTopColor: {value:new THREE.Color(0x2c6dab)},
uHorizonColor: {value:new THREE.Color(0xdbe8ee)},
uSunColor: {value:new THREE.Color(0xfff0c8)}
```
Fragment:
```
varying vec3 vWorldPosition;
uniform vec3 uSunDir; ...
void main() {
 vec3 dir = normalize(vWorldPosition - cameraPosition);
 float h = clamp(dir.y*0.5+0.5?); 
 float t = smoothstep(-0.05, 0.75, dir.y);
 vec3 col = mix(uHorizonColor, uTopColor, t);
 float sunDot = max(dot(dir, normalize(uSunDir)),0.0);
 float sunDisc = smoothstep(0.9995,0.9999,sunDot); // radius
 float glow = pow(sunDot, 80.0)*0.35;
 col += uSunColor*(sunDisc*3.0 + glow);
 // maybe horizon haze
 gl_FragColor=vec4(col,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Need `cameraPosition` built-in. For sky dome centered at origin, camera at 50 from origin; direction from camera to sky vertex? Since sphere radius 800, camera inside offset 50, direction slightly distorted but okay. Could use `normalize(vWorldPosition)`? For sky dome centered at origin, direction from origin. But for camera inside sphere, using `normalize(vWorldPosition - cameraPosition)` gives correct view. Good.
Need sky dome maybe fog? Material fog false by default. No fog. Good.
Need sun visible. Good.
Need sky sphere scale? SphereGeometry(800,32,16). Good.
Need no addon. Great.

Need maybe use `renderer.setClearColor`? Sky covers. Fine.

Need tone mapping for sky. Good.
Need maybe sky shader material uniform fog? no.

Need sun light direction same. Good.
Need maybe sky material `side: THREE.BackSide`, `depthWrite:false`, `depthTest:false`? If depthTest false, sky draws over objects if renderOrder? Set renderOrder = -1 and depthTest false? If depthTest false and renderOrder -1, sky drawn first, then objects overwrite. Good. Use `depthTest: false`, `depthWrite: false`, `side: THREE.BackSide`, `renderOrder=-1`. But a huge sphere with depthTest false maybe render first. Fine.
Need if depthTest false, sky drawn first. Good.
Need maybe `sky.frustumCulled = false`? Sphere radius 800. Camera far 1200. Frustum culls if outside? Sphere should intersect. But camera inside sphere; bounding sphere radius 800 centered origin, camera 50 away; sphere intersects frustum? The camera is inside, yes. But frustum culling may be affected? It's visible all around. Set false. Good.
Need `skyMesh.renderOrder = -1` and material depthTest false. Good.

Need maybe sky background fills view. Good.

Need maybe sun disc position in direction. Good.

Now water shader uses built-in fog chunks. Need uniforms merged with fog. Good.

Need maybe sky shader uses `#include <common>`? Not necessary but tone mapping includes. Use `gl_FragColor`. Good.

Need TypeScript compile. No addon.

Need instructions "Import Three.js as import * as THREE from 'three'; Addons from 'three/addons/...'." We only import three. Good.

Potential issue: Hard rules mention addons maybe expected? No.

Now let's produce final code.

Need review for strict compile errors:

1. `const leafColor = new THREE.Color().setHSL(...)` returns Color. Good.
2. `leaves.setColorAt(i, leafColor);` `leafColor` reused? If setColorAt copies. Good.
3. `if (leaves.instanceColor !== null) { ... }` but TypeScript may think instanceColor is `InstancedBufferAttribute | null`; truthiness check. Good.
4. `updateLeaves` uses `leaves.instanceMatrix.needsUpdate`. Good.
5. `const leafMatrix = new THREE.Matrix4();` etc. Good.
6. `leafData` interface. Good.
7. `palms` variable? use `palmLocations`.
8. Need maybe if `THREE.MathUtils.smoothstep` exists. @types includes. Good.

Let's draft code:

```
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xb8d4e2, 80, 340);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1200);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ready = false;
let oceanTime = 0;
```

Need `let oceanTime` before __ocean. Good.

Sun:
```
const sunDir = new THREE.Vector3();
const sunElevation = THREE.MathUtils.degToRad(12);
const sunAzimuth = THREE.MathUtils.degToRad(230);
sunDir.setFromSphericalCoords(1, Math.PI / 2 - sunElevation, sunAzimuth);
sunDir.normalize();
```
Is `Math.PI / 2 - elevation` correct? At elevation 12°, phi=90-12=78°, y=cos78=.208. Good. `setFromSphericalCoords` formula y=cos phi. Good.

Sky shader:
```
const skyUniforms = {
 uSunDir: { value: sunDir.clone() },
 uTopColor: { value: new THREE.Color(0x2b6fa8) },
 uHorizonColor: { value: new THREE.Color(0xddebf3) },
 uSunColor: { value: new THREE.Color(0xffe1a8) }
};
const skyMaterial = new THREE.ShaderMaterial({
 uniforms: skyUniforms,
 vertexShader: `...`,
 fragmentShader: `...`,
 side: THREE.BackSide,
 depthWrite: false,
 depthTest: false,
 fog: false
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(800, 32, 16), skyMaterial);
sky.renderOrder = -1;
sky.frustumCulled = false;
scene.add(sky);
```
Need maybe Sky shader vertex uses `varying vec3 vWorldPosition; void main(){ vec4 world = modelMatrix * vec4(position,1.0); vWorldPosition = world.xyz; gl_Position = projectionMatrix * viewMatrix * world; }`. Good. For sphere modelMatrix includes scale? No scale. Good.
Fragment uses `cameraPosition`. Good.
Need tone mapping and colorspace includes. Good.
Need `#include <common>`? For tone mapping functions. We include in fragment maybe. Use `#include <common>`? Actually for ShaderMaterial prefix handles. But if we include `<common>`, okay. Use.
Need no fog. Good.

Directional light:
```
const sunLight = new THREE.DirectionalLight(0xfff0cf, 2.6);
sunLight.position.copy(sunDir).multiplyScalar(140);
sunLight.target.position.set(0, 2, 0);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -60; ...
sunLight.shadow.camera.updateProjectionMatrix();
sunLight.shadow.bias = -0.00025;
sunLight.shadow.normalBias = 0.025;
scene.add(sunLight);
scene.add(sunLight.target);
(window as any).__sun = sunLight;
```
Need if setting shadow camera before adding? fine.
Need hemisphere:
```
const fill = new THREE.HemisphereLight(0xa7cce8, 0x42502f, 0.55);
scene.add(fill);
```
Maybe ambient.

Water:
```
const waterUniforms = THREE.UniformsUtils.merge([
  THREE.UniformsLib.fog,
  {
    uTime: { value: 0 },
    uSunDir: { value: sunDir.clone() },
    uDeepColor: { value: new THREE.Color(0x063c55) },
    uShallowColor: { value: new THREE.Color(0x1d8c9a) },
    uSkyTop: { value: new THREE.Color(0x437fae) },
    uHorizonColor: { value: new THREE.Color(0xd9e9f1) },
    uFoamColor: { value: new THREE.Color(0xedf9ff) }
  }
]);
```
Need `THREE.UniformsLib.fog` maybe exists. Good.

Shader vertex uses `waveGLSL`. Need `waterVertexShader` defined after waveGLSL. Good.
Fragment. Good.
```
const waterMaterial = new THREE.ShaderMaterial({
 uniforms: waterUniforms,
 vertexShader: waterVertexShader,
 fragmentShader: waterFragmentShader,
 fog: true
});
const oceanGeometry = new THREE.PlaneGeometry(600,600,220,220);
oceanGeometry.rotateX(-Math.PI/2);
const ocean = new THREE.Mesh(oceanGeometry, waterMaterial);
ocean.frustumCulled = false;
scene.add(ocean);
(window as any).__ocean = { heightAt, time: () => oceanTime };
```
Need `heightAt` function declared earlier. Good.

Need if `THREE.UniformsUtils.merge` returns any, TypeScript no error. If returns object, fine.

Island function. Need define `islandHeightAt` before island creation. We can define near heightAt.

Let's insert `islandHeightAt` after `heightAt`:
```
function islandHeightAt(x: number, z: number): number {
 const r = Math.hypot(x, z);
 const theta = Math.atan2(z, x);
 const edge = 16.0 + 2.5 * Math.sin(theta * 3.0 + 0.7) + 1.0 * Math.cos(theta * 5.0 - 0.4);
 if (r >= edge) {
   return -Math.min(7.0, 0.25 + (r - edge) * 0.35);
 }
 const t = 1.0 - r / edge;
 const base = 10.5 * Math.pow(t, 1.55);
 const ridge = 1.9 * Math.max(0, Math.sin(x * 0.22 + z * 0.17 + 0.9)) * Math.pow(t, 3.0);
 const ripple = 0.55 * Math.sin(x * 0.55 + 0.5) * Math.cos(z * 0.45 - 0.2) * Math.pow(t, 2.2);
 return Math.max(-0.2, base + ridge + ripple);
}
```
Need maybe at r just inside edge, y maybe negative due ripple? max -0.2. At edge y=0. If ripple negative, max -0.2. That might create slight underwater pit near shore. Fine.
Need island edge max. Good.

Island:
```
const islandGeometry = new THREE.PlaneGeometry(64,64,96,96);
islandGeometry.rotateX(-Math.PI/2);
const positionAttr = islandGeometry.getAttribute('position') as THREE.BufferAttribute;
const colors = new Float32Array(positionAttr.count * 3);
const wetSand = new THREE.Color(0x9b8357);
...
const tmpColor = new THREE.Color();
for (let i = 0; i < positionAttr.count; i++) {
 const x = positionAttr.getX(i);
 const z = positionAttr.getZ(i);
 const y = islandHeightAt(x,z);
 positionAttr.setY(i,y);
 if (y < -0.2) tmpColor.copy(underwater);
 else if (y < 1.0) { tmpColor.copy(wetSand); tmpColor.lerp(sand, THREE.MathUtils.smoothstep(y,-0.2,1.0)); }
 else if (y < 3.8) { tmpColor.copy(sand); tmpColor.lerp(grass, THREE.MathUtils.smoothstep(y,1.0,3.8)); }
 else { tmpColor.copy(grass); tmpColor.lerp(rock, THREE.MathUtils.smoothstep(y,4.0,9.5)); }
 const shade = 0.94 + 0.06 * Math.sin(x * 1.1 + z * 0.7);
 tmpColor.multiplyScalar(shade);
 colors[i*3] = tmpColor.r;
 colors[i*3+1] = tmpColor.g;
 colors[i*3+2] = tmpColor.b;
}
positionAttr.needsUpdate = true;
islandGeometry.setAttribute('color', new THREE.BufferAttribute(colors,3));
islandGeometry.computeVertexNormals();
const islandMaterial = new THREE.MeshStandardMaterial({ vertexColors:true, roughness:0.95, metalness:0.0 });
const islandMesh = new THREE.Mesh(islandGeometry, islandMaterial);
islandMesh.receiveShadow = true;
islandMesh.castShadow = true;
const islandGroup = new THREE.Group();
islandGroup.add(islandMesh);
scene.add(islandGroup);
(window as any).__island = islandMesh;
```
Need Color variables. Good.
Potential issue: `tmpColor.multiplyScalar(shade)` with Color linear; okay.
Need after `positionAttr.needsUpdate`. Good.

Palms:
```
const trunkMaterial = new THREE.MeshStandardMaterial({ color: 0x6a4b2f, roughness: 0.9 });
const palmLocations: Array<[number, number]> = [
 [-4.5,-2.0],
 [5.5,-6.0],
 [-9.0,7.0],
 [8.0,5.0],
 [10.5,-3.0],
 [-10.0,-5.0]
];
interface LeafInstanceData { ... }
const leafData: LeafInstanceData[] = [];
const leafCountPerPalm = 10;
for (let i = 0; i < palmLocations.length; i++) {
 const [x,z] = palmLocations[i];
 const baseY = islandHeightAt(x,z);
 const height = 4.4 + (i % 3) * 0.45;
 const leanX = Math.sin(i * 2.1) * 1.15;
 const leanZ = Math.cos(i * 1.7) * 0.95;
 const p0 = new THREE.Vector3(x, baseY + 0.05, z);
 const p1 = new THREE.Vector3(x + leanX * 0.25, baseY + height * 0.35, z + leanZ * 0.25);
 const p2 = new THREE.Vector3(x + leanX * 0.55, baseY + height * 0.68, z + leanZ * 0.55);
 const p3 = new THREE.Vector3(x + leanX, baseY + height, z + leanZ);
 const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
 const trunkGeometry = new THREE.TubeGeometry(curve, 10, 0.16, 6, false);
 const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);
 trunk.castShadow = true;
 trunk.receiveShadow = true;
 islandGroup.add(trunk);
 for (let j=0; j<leafCountPerPalm; j++) {
   const angle = (j / leafCountPerPalm) * Math.PI * 2 + i * 0.37;
   const droop = 0.24 + 0.1 * Math.sin(j * 1.3 + i * 0.8);
   const scale = 0.85 + 0.1 * Math.sin(j * 0.7 + i);
   const position = p3.clone();
   position.x += Math.cos(angle) * 0.18;
   position.z += Math.sin(angle) * 0.18;
   position.y += -0.05 - (j % 3) * 0.03;
   leafData.push({ position, yaw: angle, droop, scale, phase: i * 1.7 + j * 0.6 });
 }
}
```
Potential issue: `const [x,z] = palmLocations[i];` if array possibly undefined? With strict noUncheckedIndexedAccess not on. Fine.
Need `palmLocations[i]` type `[number,number]`. Good.
Need baseY maybe island height. Good.

Leaf geometry function. Need define before leaves. We can define function above. Good.
```
function createLeafGeometry(): THREE.BufferGeometry {
 const segments = 8;
 const positions: number[] = [];
 const indices: number[] = [];
 for (let i = 0; i <= segments; i++) {
  const t = i / segments;
  const z = t * 2.0;
  const width = 0.06 + 0.45 * Math.sin(Math.PI * t);
  const y = 0.08 * Math.sin(Math.PI * t) - 0.18 * t * t;
  positions.push(-width, y, z);
  positions.push(width, y, z);
 }
 for (let i=0; i<segments; i++) {
  const a = i*2; const b=a+1; const c=a+2; const d=a+3;
  indices.push(a,b,d, a,d,c);
 }
 const geometry = new THREE.BufferGeometry();
 geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
 geometry.setIndex(indices);
 geometry.computeVertexNormals();
 return geometry;
}
```
`Float32BufferAttribute` exists. Good. `setIndex(indices)` accepts number[]? In @types, `setIndex(index: BufferAttribute | number[])`. Good.

Leaves:
```
const leafGeometry = createLeafGeometry();
const leafMaterial = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, metalness: 0.0, side: THREE.DoubleSide });
const leaves = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafData.length);
leaves.castShadow = true;
leaves.receiveShadow = true;
leaves.frustumCulled = false;
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
for (let i = 0; i < leafData.length; i++) {
 const leafColor = new THREE.Color();
 leafColor.setHSL(0.27 + 0.035 * Math.sin(i * 1.7), 0.55, 0.22 + 0.06 * Math.sin(i * 2.3));
 leaves.setColorAt(i, leafColor);
}
if (leaves.instanceColor !== null) leaves.instanceColor.needsUpdate = true;
scene.add(leaves);
(window as any).__leaves = leaves;
```
Need updateLeaves defined later but can call after. Need temp vars. Good.

Update leaf function must be before call. Define after leaves. Good.

```
const Y_AXIS = new THREE.Vector3(0,1,0);
const X_AXIS = new THREE.Vector3(1,0,0);
const yawQuat = new THREE.Quaternion();
const droopQuat = new THREE.Quaternion();
const leafQuat = new THREE.Quaternion();
const leafPos = new THREE.Vector3();
const leafScale = new THREE.Vector3();
const leafMatrix = new THREE.Matrix4();

function updateLeaves(t: number): void {
 for (let i=0;i<leafData.length;i++) {
  const data = leafData[i];
  const swayYaw = Math.sin(t * 1.1 + data.phase) * 0.07;
  const swayDroop = Math.sin(t * 1.8 + data.phase * 1.3) * 0.035;
  const yaw = data.yaw + swayYaw;
  const droop = data.droop + swayDroop;
  yawQuat.setFromAxisAngle(Y_AXIS, yaw);
  droopQuat.setFromAxisAngle(X_AXIS, droop);
  leafQuat.copy(yawQuat).multiply(droopQuat);
  leafPos.copy(data.position);
  leafPos.y += Math.sin(t * 2.1 + data.phase) * 0.025;
  leafScale.set(data.scale, data.scale, data.scale);
  leafMatrix.compose(leafPos, leafQuat, leafScale);
  leaves.setMatrixAt(i, leafMatrix);
 }
 leaves.instanceMatrix.needsUpdate = true;
}
updateLeaves(0);
```
Need `leafData[i]` type. Good.

Boat:
```
const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
const hullMaterial = new THREE.MeshStandardMaterial({ color: 0x3e2a1d, roughness: 0.65, metalness: 0.05 });
...
```
Need `boat.rotation.order = 'YXZ';` property order type. Good.

Hull and bow. Need `bow.scale.set(1,1,0.55);`? Let's think. ConeGeometry base radius .85, height 1.1; rotate x. The bow vertical extent after rotate: local z coordinates ±.85 (base circle). Object scale z=.55 reduces vertical to ±.4675. Local y length 1.1 remains. Good. So bow height vertical .935. Hull height .85. Close. Use scale z .6. `bow.scale.set(1, 1, 0.6);` Good.

```
const hull = new THREE.Mesh(new THREE.BoxGeometry(1.7,0.85,2.8), hullMaterial);
hull.position.set(0,-0.05,-0.1);
boat.add(hull);

const bow = new THREE.Mesh(new THREE.ConeGeometry(0.85,1.1,8), hullMaterial);
bow.rotation.x = Math.PI / 2;
bow.scale.set(1, 1, 0.6);
bow.position.set(0,-0.05,1.95);
boat.add(bow);
```
Need bow base z at position 1.95 - .55? Wait cone local y length 1.1 after rotation maps to z; center z=1.95, base z=1.95-0.55=1.40, apex z=2.50. Hull ends z=-0.1+1.4=1.3. base 1.4 slight gap .1. Could set position 1.85 -> base 1.3 apex 2.4. Use 1.85. Good.
Need hull extents z -1.5 to1.3. Bow base 1.3 apex 2.4. total 3.9. Good. Set bow.position.set(0,-0.05,1.85).
Deck:
```
const deck = new THREE.Mesh(new THREE.BoxGeometry(1.35,0.12,2.2), deckMaterial); deck.position.set(0,0.43,-0.2); boat.add(deck);
```
Hull top y=-0.05+0.425=0.375. Deck bottom y=0.43-0.06=0.37. Good.
Cabin:
```
const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.95,0.65,0.9), cabinMaterial); cabin.position.set(0,0.82,-0.8); boat.add(cabin);
```
Cabin bottom 0.495, above deck top 0.49. Good.
Mast:
```
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.06,0.08,3.2,8), mastMaterial); mast.position.set(0,2.1,0.35); boat.add(mast);
```
Mast base y=0.5, top 3.7. Good.
Boom:
```
const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.04,0.04,1.3,8), mastMaterial); boom.rotation.x=Math.PI/2; boom.position.set(0,0.95,1.05); boat.add(boom);
```
Boom z from .4 to1.7. Good. y=0.95. Good.
Sail geometry:
```
const sailGeometry = new THREE.BufferGeometry();
sailGeometry.setAttribute('position', new THREE.Float32BufferAttribute([
  0.0, 3.65, 0.35,
  0.0, 0.95, 1.65,
  0.0, 0.95, 0.35
], 3));
sailGeometry.setIndex([0,1,2]);
sailGeometry.computeVertexNormals();
const sail = new THREE.Mesh(sailGeometry, sailMaterial);
boat.add(sail);
```
Need triangle maybe top to boom. Good. But sail might be outside? fine.
Need portholes? optional. Could add:
```
const cabinGlassMaterial = new THREE.MeshStandardMaterial({ color:0x22343c, roughness:0.3, metalness:0.1 });
for (const side of [-1,1]) {
 const port = new THREE.Mesh(new THREE.CircleGeometry(0.12, 12), cabinGlassMaterial);
 port.position.set(side*0.481,0.85,-0.8);
 port.rotation.y = side > 0 ? Math.PI/2 : -Math.PI/2;
 boat.add(port);
}
```
Need `CircleGeometry` plane XY, rotate y to face ±x. Good. Adds meshes. Fine.
Need maybe cabin roof? Could add roof box (1.0,0.1,0.95) at y=1.18. Maybe. Not necessary.
Need boat traverse:
```
boat.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });
```
Need `const BOAT_OFFSET = 0.42;`.
`scene.add(boat); (window as any).__boat = boat;`

Need updateBoat function. Define after.
```
const BOAT_OFFSET = 0.42;
function updateBoat(t: number): void { ... }
updateBoat(0);
```
Need use `yaw` maybe if dx/dz. Good.
```
const boatX = 12 + 1.8 * Math.sin(t * 0.025);
const boatZ = 14 + 1.6 * Math.sin(t * 0.019);
const dx = 1.8 * 0.025 * Math.cos(t * 0.025);
const dz = 1.6 * 0.019 * Math.cos(t * 0.019);
const yaw = Math.atan2(dx, dz);
const forwardX = Math.sin(yaw);
const forwardZ = Math.cos(yaw);
const rightX = Math.cos(yaw);
const rightZ = -Math.sin(yaw);
const h = heightAt(boatX, boatZ, t);
const hFront = heightAt(boatX + forwardX * 2.0, boatZ + forwardZ * 2.0, t);
const hBack = heightAt(boatX - forwardX * 2.0, boatZ - forwardZ * 2.0, t);
const hRight = heightAt(boatX + rightX * 1.0, boatZ + rightZ * 1.0, t);
const hLeft = heightAt(boatX - rightX * 1.0, boatZ - rightZ * 1.0, t);
const pitch = -Math.atan2(hFront - hBack, 4.0);
const roll = Math.atan2(hRight - hLeft, 2.0);
boat.position.set(boatX, h + BOAT_OFFSET, boatZ);
boat.rotation.set(pitch, yaw, roll);
```
Need boat within 25. Good.

Need animation loop. Before loop `updateLeaves(0)` and `updateBoat(0)` done. Good.

```
let previousTime = performance.now();
let firstFrame = true;
renderer.setAnimationLoop(() => {
 const now = performance.now();
 const dt = Math.min(0.05, Math.max(0, (now - previousTime) / 1000));
 previousTime = now;
 oceanTime += dt;
 waterUniforms['uTime'].value = oceanTime;
 updateBoat(oceanTime);
 updateLeaves(oceanTime);
 renderer.render(scene, camera);
 if (firstFrame) {
   (window as any).__ready = true;
   firstFrame = false;
 }
});
```
Need `waterUniforms['uTime']` if waterUniforms any. Good.
Need maybe update sky? no.

Need resize after. Good:
```
window.addEventListener('resize', () => {
 camera.aspect = window.innerWidth / window.innerHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(window.innerWidth, window.innerHeight);
});
```
Need maybe setPixelRatio again if devicePixelRatio changed? Not needed.

Need ensure `__ready` false initially. We set.

Need maybe use `const waterVertexShader = ...` before waterMaterial. Good.

Now, potential issue with shader fragment using `smoothstep` with reversed edge? Avoid reversed. Use correct order. Good.
Need maybe `float depthMix = smoothstep(-0.85, 0.85, vHeight);` good.
Need `float crest = smoothstep(0.52, 0.9, vHeight);`.
Need `float shore = smoothstep(12.0, 18.0, dist) * (1.0 - smoothstep(19.0, 28.0, dist));` good.
Need foamAmount:
```
float foamAmount = clamp(crest * 0.45 + shore * (0.35 + 0.45 * pattern), 0.0, 0.85);
```
Maybe foam near shore always; wave height doesn't matter. Add `smoothstep(-0.2,0.4,vHeight)` maybe.
```
float shoreFoam = shore * smoothstep(-0.1, 0.5, vHeight) * (0.25 + 0.5 * pattern);
float foamAmount = clamp(crest * 0.55 + shoreFoam, 0.0, 0.9);
```
At shore, if wave trough negative, foam low. Good. Foam near crests and shore. Good.
Need foam color. Good.
Need maybe `vec3 foam = mix(uFoamColor, vec3(1.0), 0.25);` Good.

Need sun spec. Good.
Need `color += ...` maybe tone map. Good.

Need maybe color reflection uses `R.y`. Good.
Need `float fresnel = pow(1.0 - ndv, 4.0);` Good.
Need `float reflMix = clamp(0.12 + fresnel * 0.88, 0.0, 1.0);` Good.
Need base mix. Good.

Need maybe deep shallow color. Good.

Need water normal from gradient. Good.

Need maybe shader output sRGB and fog. Good.

Need sky shader tone mapping and colorspace. Good.

Potential issue: `depthTest: false` for sky material with renderOrder -1 means sky is rendered first and ignores depth; objects render after with depth. Good.
Potential issue: Sky sphere material side BackSide; `depthTest=false` and `depthWrite=false`; good.
Need maybe `sky.position` at 0. Good.

Need camera exact. Good.

Need `scene.fog` blends far ocean. For water shader, fog chunks use uniform fog. Good.
Need other materials use fog automatically because scene.fog and material.fog true default. Island, boat, palms fog. Good. For sky no fog. Good.

Potential issue with Shadow: `sunLight.position.copy(sunDir).multiplyScalar(140);` DirectionalLight at (-104.7,29.1,-87.7). Target at (0,2,0). Light points toward target. Shadow camera orientation. Ortho camera near 1 far 320. Distance from light to origin ~140, shadow camera far 320 covers. Good.
Need light shadow camera top/bottom 60. Covers maybe island and boat. Directional light shadow camera centered at light looking target. Ortho 60 in light's X/Y. Island radius 20, boat 18. Good.

Need maybe shadow map bias. Good.

Need maybe palms on island group. But islandGroup only terrain and trunks. Leaves separate scene. Good.

Need `__island` mesh. Good.

Need maybe ocean does not receive shadows from boat? Not required. Custom shader no shadows. Fine.

Need maybe boat group position at about (12,0,14). At t=0 updateBoat(0) sets y heightAt(12,14,0)+.42. heightAt may be positive. Good. x=12, z=14. Good.

Need maybe heightAt at t=0 with waves. Good.

Need maybe the boat group name? no.

Need all meshes cast shadows. We traverse. Good.

Need maybe InstancedMesh leaves cast shadow, yes.

Need maybe no external assets.

Need potential TypeScript strict issue with `THREE.UniformsLib.fog`: In @types, `UniformsLib` might be namespace not const? Let's verify. In @types/three, from src/renderers/shaders/UniformsLib.d.ts? I recall declaration:
```
export const UniformsLib: {
  common: IUniform;
  specularmap: IUniform;
  ...
  fog: IUniform;
  ...
};
```
Something like. Access `THREE.UniformsLib.fog` okay. If not, compile error. Could avoid using UniformsLib and manually include fog uniforms:
```
const waterUniforms = {
 fogColor: { value: new THREE.Color(0xffffff) },
 fogNear: { value: 1 },
 fogFar: { value: 1000 },
 fogDensity: { value: 0.00025 },
 uTime: ...
}
```
Then set fog uniforms manually and update? But renderer should update? If we include fog uniform names, WebGLRenderer's refreshFogUniforms sets them. Need initial values not important. Could include manual fog uniforms and avoid UniformsLib types. But for ShaderMaterial fog, renderer refreshFogUniforms expects uniforms.fogColor etc; if we provide them, works. It may also need `fogDensity` if FOG_EXP2 but scene Fog uses fogNear/far. Provide both. We can use manual uniforms. Then no UniformsLib import. But we need ensure fog uniforms initial. Good.
```
const waterUniforms = {
  fogColor: { value: new THREE.Color(0xb8d4e2) },
  fogNear: { value: 80 },
  fogFar: { value: 340 },
  fogDensity: { value: 0.0 },
  uTime: { value: 0 },
  ...
};
```
Then `ShaderMaterial({ uniforms: waterUniforms, fog: true })`. Renderer refreshFogUniforms will update these. Does WebGLRenderer update ShaderMaterial uniforms from material.uniforms? It will set uniforms by names; yes. `refreshFogUniforms` receives `m_uniforms` = material.uniforms. It updates fogColor etc. Good. This avoids UniformsUtils. But is it guaranteed? In `setProgram`, for ShaderMaterial, the uniforms are `material.uniforms`; then `refreshFogUniforms` is called with materialProperties.uniforms? Let's recall:
```
if ( material.isShaderMaterial ) {
  materialProperties.uniforms = material.uniforms;
} else { ... }
...
if ( material.fog === true && fog !== null ) {
  if ( materialProperties.fog === undefined ) materialProperties.fog = ...
  refreshFogUniforms( m_uniforms, fog );
}
```
Maybe `m_uniforms` is materialProperties.uniforms. If our uniforms have names, good. Should be fine. Common custom ShaderMaterial fog examples use `THREE.UniformsUtils.merge([ THREE.UniformsLib.fog, custom ])`. But manual names identical to UniformsLib.fog works. Need include `fogColor`, `fogNear`, `fogFar`, `fogDensity`. Good. Use manual to avoid addon? No addon. But `UniformsUtils` is part of three, types likely. Either okay. Manual is safer from type perspective and simpler. However if renderer doesn't update ShaderMaterial fog uniforms, our initial values equal scene fog so okay. It still works. Good.

Need if fog type Fog, shader chunk uses `fogNear/fogFar`. Manual defaults match scene. Good.
Let's use manual fog uniforms in water. No `UniformsUtils`. Good.

Need waterUniforms type inferred. Access `waterUniforms.uTime.value` (no index). Since object literal with property uTime known, dot access okay. Good. `waterUniforms.uTime.value = oceanTime;` compiles. Great.
Need ShaderMaterial uniforms accepts object with known props? It expects `{ [uniform: string]: IUniform }`; object literal with known props is assignable? Yes, because all values have value. Good.

Need no addon. Good.

Need maybe sky uniforms. Use known props.

Let's use manual fog.

Now check shader includes `#include <fog_pars_fragment>` expects uniforms declared. We provide uniforms. Good.

Need maybe `ShaderMaterial` constructor `fog: true` but no `lights`? fine.

Need no `THREE.UniformsLib`. Good.

Now ensure TypeScript `waterUniforms.uTime` type maybe inferred as `{ value: number }`. Assignment works. Good.

Need maybe `waterUniforms.uSunDir.value` Vector3. Good.

Need maybe `waterUniforms.fogColor.value` Color. Renderer may update. Good.

Need maybe `waterUniforms.fogDensity.value` number. Good.

Need no issue.

Now shader fragment uses `uniform vec3 fogColor` via chunk; our uniforms. Good.

Potential issue: ShaderMaterial fog needs `fogColor` uniform value but WebGLRenderer's refreshFogUniforms might not be called for ShaderMaterial? Actually I think it is; if not, our defaults match. Good. But if scene.fog changes never. Fine.

Now need maybe `THREE.Fog` near 80 far 340. Our water uniforms same. Good.

Need maybe colorspace/toneMapping include. Good.

Now final code length. Need include all. Let's write final.

Before final, let's double-check strict compile with no addons:
- Import only `import * as THREE from 'three';`. Good.
- `renderer.outputColorSpace` property in types maybe introduced. If @types/three older? Challenge likely modern. Good.
- `renderer.setAnimationLoop` type. Good.
- `THREE.MathUtils.degToRad`. Good.
- `THREE.Float32BufferAttribute`. Good.
- `THREE.DynamicDrawUsage`. Good.
- `THREE.SRGBColorSpace`. Good.
- `THREE.PCFSoftShadowMap`. Good.
- `THREE.ACESFilmicToneMapping`. Good.
- `THREE.BackSide`, `THREE.DoubleSide`. Good.

Potential issue: `renderer.outputColorSpace = THREE.SRGBColorSpace;` if types older use `outputEncoding = THREE.sRGBEncoding`. But modern. Fine.

Potential issue: `renderer.setPixelRatio` okay.
Potential issue: `performance.now()`. Good.

Need maybe use `const skyMaterial = new THREE.ShaderMaterial({ uniforms: skyUniforms, vertexShader: skyVertexShader, fragmentShader: skyFragmentShader, side: THREE.BackSide, depthWrite: false, depthTest: false });` ShaderMaterial params include depthTest? Yes Material has depthTest property, constructor params? `ShaderMaterialParameters` extends MaterialParameters includes depthTest? MaterialParameters includes depthTest? Yes.
Need `fog: false`? optional. Not needed. But can set `fog: false`. Good.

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
Need built-in `position` attribute. Yes.

Sky fragment:
```
precision highp float;
#include <common>
varying vec3 vWorldPosition;
uniform vec3 uSunDir;
uniform vec3 uTopColor;
uniform vec3 uHorizonColor;
uniform vec3 uSunColor;
void main() {
  vec3 dir = normalize(vWorldPosition - cameraPosition);
  float t = smoothstep(-0.02, 0.75, dir.y);
  vec3 col = mix(uHorizonColor, uTopColor, t);
  float sunDot = max(dot(dir, normalize(uSunDir)), 0.0);
  float disc = smoothstep(0.99955, 0.9999, sunDot);
  float glow = pow(sunDot, 90.0);
  col += uSunColor * (disc * 4.0 + glow * 0.4);
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
Need `smoothstep(0.99955,0.9999,sunDot)`. With sunDot near 1. Sun disc radius angle: arccos(0.99955)=~0.03 rad =1.7°; perhaps sun disc too small? 0.9999 ~0.014 rad=0.8°, actually disc larger at 0.99955. Sun angular diameter 0.5°, so okay. Glow. Good.
Need maybe horizon color. Good.
Need `normalize(uSunDir)` if uniform vector normalized already. Fine.

Water vertex:
Let's craft:
```
const waterVertexShader = `
precision highp float;
#include <common>
#include <fog_pars_vertex>
uniform float uTime;
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vHeight;

float waveHeight(vec2 p, float t, out vec2 grad) {
  float h = 0.0;
  grad = vec2(0.0);
  ${waveGLSL}
  return h;
}

void main() {
  vec2 p = position.xz;
  vec2 grad;
  float h = waveHeight(p, uTime, grad);
  vec3 displaced = vec3(position.x, h, position.z);
  vec4 worldPosition = modelMatrix * vec4(displaced, 1.0);
  vWorldPosition = worldPosition.xyz;
  vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
  vHeight = h;
  vec4 mvPosition = viewMatrix * worldPosition;
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
`;
```
Need note after geometry rotateX, position.z is horizontal. Good. `position.y` always 0. Good.

Water fragment:
```
const waterFragmentShader = `
precision highp float;
#include <common>
#include <fog_pars_fragment>
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyTop;
uniform vec3 uHorizonColor;
uniform vec3 uFoamColor;
varying vec3 vWorldPosition;
varying vec3 vNormal;
varying float vHeight;

void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPosition);
  vec3 L = normalize(uSunDir);
  float ndv = max(dot(N, V), 0.0);
  float fresnel = pow(1.0 - ndv, 4.0);
  vec3 R = reflect(-V, N);
  vec3 reflection = mix(uHorizonColor, uSkyTop, smoothstep(-0.05, 0.75, R.y));
  float depthMix = smoothstep(-0.85, 0.85, vHeight);
  vec3 base = mix(uDeepColor, uShallowColor, 0.2 + 0.55 * depthMix);
  vec3 H = normalize(L + V);
  float spec = pow(max(dot(N, H), 0.0), 140.0) * 3.0;
  float glint = pow(max(dot(R, L), 0.0), 180.0) * 1.4;
  vec3 color = mix(base, reflection, clamp(0.14 + fresnel * 0.86, 0.0, 1.0));
  color += vec3(1.0, 0.86, 0.58) * (spec + glint);

  float crest = smoothstep(0.52, 0.9, vHeight);
  float dist = length(vWorldPosition.xz);
  float shore = smoothstep(12.0, 18.0, dist) * (1.0 - smoothstep(19.0, 28.0, dist));
  float pattern = 0.5 + 0.5 * sin(vWorldPosition.x * 2.3 + uTime * 1.7) * sin(vWorldPosition.z * 1.9 - uTime * 1.3);
  float shoreFoam = shore * smoothstep(-0.1, 0.5, vHeight) * (0.25 + 0.55 * pattern);
  float foamAmount = clamp(crest * 0.55 + shoreFoam, 0.0, 0.9);
  vec3 foam = mix(uFoamColor, vec3(1.0), 0.25);
  color = mix(color, foam, foamAmount);

  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}
`;
```
Need maybe `<fog_fragment>` after colorspace. Good.
Potential issue: GLSL `cameraPosition` uniform is declared by ShaderMaterial prefix. Good.
Potential issue: `#include <common>` might define `saturate` etc. Good.
Need maybe `vWorldPosition` from vertex. Good.

Now water uniforms manual:
```
const waterUniforms = {
  fogColor: { value: new THREE.Color(0xb8d4e2) },
  fogNear: { value: 80 },
  fogFar: { value: 340 },
  fogDensity: { value: 0.0 },
  uTime: { value: 0 },
  uSunDir: { value: sunDir.clone() },
  uDeepColor: { value: new THREE.Color(0x05384f) },
  uShallowColor: { value: new THREE.Color(0x1a8f9d) },
  uSkyTop: { value: new THREE.Color(0x3b78a7) },
  uHorizonColor: { value: new THREE.Color(0xd8e9f2) },
  uFoamColor: { value: new THREE.Color(0xf0fcff) }
};
```
Need maybe `fogColor` should match scene.fog color. Scene.fog color 0xb8d4e2. Good.
Need `fogNear` 80 far340. Good.

Now island and palms.

Need maybe `islandMesh.receiveShadow = true` and cast. Good.
Need maybe island material vertexColors. Good.

Need maybe `islandGroup` includes terrain and trunks. Add to scene before leaves? Leaves add separately. Good.

Need maybe palms trunks cast shadow but leaves `receiveShadow` true. Good.

Need maybe leaves instance matrices initial update. Good.

Need boat. Good.

Need update functions. Good.

Need maybe set `boat.position` before first render. updateBoat(0) call. Good.

Need maybe initial updateLeaves(0) after leaves creation and before update functions? We define updateLeaves then call. Good.

Need maybe initial __ready false. Good.

Need animation loop. Good.

Need maybe resize handler after loop. Good.

Need final code only. But before final, let's consider exact shader math and heightAt matching. `waveGLSL` uses `float ph = dot(p,d)*k - speed*t + phase;` JS uses `(dirX*x + dirZ*z)*k - speed*t + phase`. Match. Good.

Need if `uTime` oceanTime set. Good.

Need heightAt returns vertical displacement at undisplaced x,z. Shader uses displaced y = h. Good. It doesn't apply horizontal shift. Good.

Need waves sum amplitude 0.35+0.27+0.18+0.12=0.92. Crest-to-trough max 1.84. Good.
Need wave directions normalized. Check wave4 dir (-0.5,-0.866) length sqrt(.25+.749956)=1.0. Good. wave3 0.96^2=0.9216, .28^2=.0784 sum1.0. wave2 .36+.64=1.0. wave1 .64+.36=1.0. Good.
Need wavelengths 20,13,9,6.5. Speeds. Good.

Need maybe wave slopes. Good.

Need ocean 600x600. Good.
Need segments 220. Good.

Need boat within 25. Good.

Need island diameter. Edge base 16 + amplitudes 2.5+1 => max 19.5, min 12.5. Diameter average 32; min 25, max 39. "about 30 to 50" okay. Could increase base to 17? Then boat at angle edge 15.94, still boat 18.4 outside. Diameter average 34. Max 37.5, min 26.5. Good. Use base 16.5? Diameter 33. Boat outside. Let's use edge = 16.5 + 2.5 sin + 1.0 cos. At boat angle edge =16.5-0.36-0.70=15.44. Boat 18.4 outside by 3. Good. Island across 26-40. Good. Palms safe edge min 13.0. Palms r up to 11.4. Good. Use 16.5. At palm (-9,7) r11.4 edge maybe? likely >14. Good. Island peak good. Let's use 16.5.

Need boat min distance 16.4 could be near edge at some angle. At boat angle edge 15.4; min drift at (10.2,12.4) angle 0.883, edge? 3θ=2.649+0.7=3.349 sin=-0.204*2.5=-0.51; 5θ=4.415-0.4=4.015 cos=-0.649*1= -.649; edge=16.5-.51-.65=15.34. Boat distance 16.0 outside by .66. Good. Max drift distance 20.8. Fine.
Need palms positions all within min edge ~13.0. [-9,7] r11.4, [10.5,-3] r10.9, [-10,-5] r11.2, [8,5] r9.4. Good.
Need island across 26-40. Good enough.

Need islandHeightAt edge formula. Good.

Need maybe island height at palm positions. For (-9,7) r11.4, edge maybe? Let's compute roughly theta=atan2(7,-9)=2.48. 3θ=7.44+0.7=8.14 sin=0.95? sin 8.14 = .95? 8.14-2π=1.857, sin=.958. +2.5*.958=2.395. 5θ=12.4-0.4=12.0 cos=.84? cos12=.844. +.844. edge=16.5+2.395+.844=19.74. t=1-11.4/19.74=.422. base=10.5*.422^1.55. ln.422=-.863*1.55=-1.338 exp=.262. base=2.75. ridge small . maybe .5. y~3.0. Good.
[10.5,-3]: theta=-0.278. 3θ=-.834+0.7=-.134 sin=-.134*2.5=-.335; 5θ=-1.39-0.4=-1.79 cos=-.217; edge=16.5-.335-.217=15.95. t=.342; base=10.5*.342^1.55=.342^.? exp(-1.073*1.55=-1.663)=.189*10.5=1.98. y~2.2. Good.
[ -10,-5]: theta=atan2(-5,-10)=-2.678 or 3.605? atan2 returns -2.678. edge: 3θ=-8.034+0.7=-7.334 sin? -7.334+2π=-1.05 sin=-.867*2.5=-2.17; 5θ=-13.39-0.4=-13.79 cos? -13.79+4π=-1.22 cos=.343; edge=16.5-2.17+.343=14.67. t=1-11.18/14.67=.238. base=10.5*.238^1.55: ln=-1.435*1.55=-2.225 exp=.108*10.5=1.13. y~1.3. Good. Palm visible.
Need [5.5,-6] theta=-.828. edge:3θ=-2.484+.7=-1.784 sin=-.978*2.5=-2.45; 5θ=-4.14-.4=-4.54 cos=-.17; edge=16.5-2.45-.17=13.88. r=8.14, t=.414, base=10.5*.414^1.55: ln=-.883*1.55=-1.369 exp=.254*10.5=2.67. Good.
Need [8,5] theta=.559; edge:3θ=1.677+.7=2.377 sin=.689*2.5=1.72; 5θ=2.795-.4=2.395 cos=-.68? cos2.395=-.68; edge=16.5+1.72-.68=17.54. t=1-9.43/17.54=.462; base=3.3. Good.
[-4.5,-2] r4.9; edge likely. high. Good.
So palms at heights 1.3-? All above 1. Good. Six. Good.

Need island peak. Good.

Need maybe island edge at boat angle 15.4, boat at 18.4, outside by 3. Good.

Need sun shadow camera covers palms. Good.

Now possible runtime issue: Sky material with depthTest false and renderOrder -1; sky drawn first, but since depthTest false, it fills entire screen. Objects drawn later. Fine. But because sky sphere geometry has backside and camera inside, it renders all directions. Good.
Need sky material fragment uses `cameraPosition` and `vWorldPosition`. Since sphere radius 800 centered origin, camera at (35,12,35), direction to sky vertex. Good. The horizon gradient may be slightly distorted, but okay. The sun direction is correct because sky vertex in direction. Good.

Need maybe background black if sky not covering due clipping? camera far 1200, sphere radius 800, far plane 1200, inside. Sphere vertices at radius 800 < far. But camera position offset 50, some far side distance 850 < 1200. Good. No clip. Frustum culled false. Good.

Need maybe sky sphere with side BackSide and depthTest false. Good.

Need maybe sky tone mapping and colorspace. With renderer ACES, sky material toneMapped default true. Good. The sun disc may tone map. Fine.

Need maybe water fragment includes fog after colorspace and tone mapping. Good.

Potential issue: `#include <fog_fragment>` after colorspace expects `fogColor` uniform in linear; but okay. It will fog to color. Good.

Need maybe fog affects water near shore? Near distance 50 less near 80, no. Far ocean fog. Good.

Need maybe scene.fog color and water fogColor initial match. Good.

Need maybe mesh standard materials automatically use scene fog. yes.

Need maybe renderer clear color irrelevant. Good.

Need maybe no page HTML. We append canvas.

Need maybe body style margin. Good.

Need maybe final no extra text.

Let's write final code now.

Need ensure no TypeScript issue with interface `LeafInstanceData` declared after use? We'll declare before loop. Good.
Need updateLeaves function uses `leafData`. Good.

Need maybe `const leafGeometry = createLeafGeometry();` function defined before. Good.

Need maybe `THREE.Float32BufferAttribute` constructor with number[] positions. Good.
Need `geometry.setIndex(indices);` indices number[]. Good.
Need computeVertexNormals. Good.

Need maybe create leaf geometry has positions length (segments+1)*2*3. Indices okay.
Need winding. If normals computed, double side. Fine.

Need maybe update leaf instance matrices base after creation. Good.

Need maybe leaf positions use `p3.clone()` then mutate. Good.
Need `leafData.push({ position, yaw: angle, droop, scale, phase: i * 1.7 + j * 0.6 });` object matches interface. Good.

Need maybe `scale` is number. Good.

Need updateLeaves `leafScale.set(data.scale, data.scale, data.scale)`. Good.

Need maybe leaf color HSL. Good.

Need maybe `if (leaves.instanceColor !== null)` TypeScript: `instanceColor` maybe nullable. Good.

Need boat portholes. Need `for (const side of [-1,1])` side inferred number. Good.
Need `port.rotation.y = side > 0 ? Math.PI / 2 : -Math.PI / 2;` Good.

Need maybe sail geometry triangle. Good.
Need sail material. Good.

Need maybe `boat.traverse((obj) => { ... })` callback type inferred. Good. `obj instanceof THREE.Mesh`. Good.

Need updateBoat uses `Math.atan2(dx, dz)`. Good. At t=0 dx and dz positive. Good. Boat pitch/roll. Good.

Need animation loop. Good.

Let's ensure `waterUniforms.uTime.value = oceanTime;` waterUniforms object has uTime property. Good.
Need `renderer.setAnimationLoop`. Good.

Need maybe if `firstFrame` type boolean. Good.

Need maybe `previousTime` initialized after setup. Good.

Need maybe `window.addEventListener` after. Good.

Now final code.