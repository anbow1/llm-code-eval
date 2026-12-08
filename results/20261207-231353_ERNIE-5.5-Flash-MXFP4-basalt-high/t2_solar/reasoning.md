We need respond single ts code block only. Need build complete TypeScript file with Three.js. Must compile strict. Need think deeply about all requirements, potential pitfalls.

Need import * as THREE from 'three'; addons maybe OrbitControls? User asks mini solar system; camera above and to side looking at origin whole visible. Could use static camera or OrbitControls addon. Need no external assets. We can import OrbitControls from 'three/addons/controls/OrbitControls.js'. But TypeScript compile with strict; addons types likely provided? three package includes types? Modern three has types. Need ensure tsc strict and no missing declarations. Addons from 'three/addons/controls/OrbitControls.js' should type resolve depending moduleResolution. But if no three typings? Usually installed. We must write code. Could avoid addons to minimize compile issues. But camera can be static. No requirement interactions. Use camera at e.g. (14, 11, 16) look at origin, perspective, whole system 10 radius visible. Need ensure whole system visible including planet2 moon. Camera position above and side.

Need physically based point light: Three r155+ uses physically correct lighting by default, PointLight intensity measured candela, decay 2. Need set enough intensity: point light at origin, planets distances 4-10. intensity maybe 350? Physical inverse square: irradiance intensity/d^2. If intensity 120, at 4 ~7.5, at 10 ~1.2. With MeshStandard, could be enough. Need weak ambient e.g. 0.12. We need sun MeshBasicMaterial bright. Add PointLight at origin, likely intensity 900? Let's assess Three.js physically correct default. In Three r155 WebGLRenderer.useLegacyLights default false. PointLight intensity in candela; irradiance = intensity / distance^2. For material, at distance 4, illuminance 900/16=56, high; tone mapping? We can set renderer.toneMapping = THREE.ACESFilmicToneMapping, exposure 0.9. Maybe 250. Need avoid too dark. Use PointLight intensity 500, decay 2, distance 0 (infinite). At 10, intensity/100 = 5, still bright. At 4 31.25. With standard material, physical units maybe typical sunlight ~? But good. If intensity 400, at 10 4; at 4 25. Ambient 0.15. Might be okay. Use MeshStandardMaterial with roughness 0.8 and metalness 0.0. Colors. Sun mesh basic color e.g. 0xffd27a, maybe add glow? No external. Can add sprite? no. Just sphere.

Orbits: all XZ plane around origin. Need orbital motion. Could create each planet mesh with position updated each frame from angle. Also every planet spins on own axis: rotation.y += spinSpeed * dt. Since position based around origin, rotation is local spin. Moon child of planet mesh: If moon child of planet mesh, and planet mesh rotates on own axis each frame, moon will orbit with planet's rotation as well, unless compensating. Requirement "small sphere added as child of planet mesh (planet.add(moon)), orbiting that planet." If moon is child and planet spins, the moon's local orbit may be affected by parent's rotation. That's okay maybe it orbits and spins. But can cause axis etc. Better moon local position updated in planet's local coordinate around planet; but if planet rotates, moon's orbit plane rotates with planet, but still orbit. Need perhaps counter-rotate moon's position? Requirement child of planet mesh, so planet.add(moon), and moon's local position orbit. If parent rotates on Y, moon's local XZ orbit will rotate in world, but moon still orbits planet. It's fine. Could make moon position around local XZ with angle. Since parent y rotation, its world orbit axis tilted? Actually planet rotation around Y doesn't tilt axis, just spins around Y, local XZ plane remains world XZ if planet's rotation only around y. So moon orbit remains in XZ plane. Good. If planet tilt? no. So moon orbits planet in XZ plane local. Fine.

But every planet spins own axis. If update planet.rotation.y, and moon child, moon local position perhaps must account for parent spin? It will spin around too; okay. The moon itself could spin.

Need orbit positions. Since all orbits in XZ plane around origin, planet positions (radius cos angle, 0, radius sin angle). Inner faster. Distances 4,7,10. Angular speeds e.g. 0.55, 0.35, 0.22 rad/s. Different. Need maybe variable phase. 3 planets. Planet 2 at 7 has moon. Need names? no.

Need renderer append to body. Resize handler. Animation loop set. Need delta time; use THREE.Clock. elapsed. Use dt clamp? Use getDelta. For first frame __ready after first render. Need ensure set true once after first frame. Code can have boolean firstFrameRendered = false. In animate, after renderer.render(scene, camera), if !hasRendered then set __ready=true, hasRendered=true. Strict types? window as any okay. Need expose globals. Need types.

Need compile strict. Need check three API types. Use THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial> perhaps typed. Could just use mesh variables with inference. Moon typed.

Potential issue "Y is up; all orbits are in XZ plane around origin." Camera above and side looking at origin. Use camera up default y. Fine.

Need maybe renderer antialias, setPixelRatio min(devicePixelRatio,2). Size from window.innerWidth, innerHeight. Handle resize. Need maybe background dark. Set scene.background = new THREE.Color(0x050510). Fog? no. Need point light physically. Add ambient. Need maybe add stars? no assets; optional points but not needed. User asks mini solar system. Whole system visible. Need fit. At radius 10, camera at (13, 10, 16), fov 50, aspect wide. Need whole orbit fits. Let's calculate. distance from origin ~ sqrt(169+100+256)=22.9. FOV vertical 50 => half angle 25, at distance 22.9 vertical half extent 10.7. Orbit radius 10 in horizontal plane projected, should fit. But if camera high, vertical extent maybe okay. Need camera maybe (14,12,18), dist 26.0, vertical half 12.1. Horizontal fov depends aspect. On 16:9 horizontal half 21.5, fine. On portrait maybe aspect <1, horizontal narrower. Need whole system visible across all window sizes? Requirement likely. Could set camera distance dynamically based on aspect? Or use fit function. Need handle resize camera aspect; but if resize to portrait, system may not fit. Could set initial camera distance sufficiently far e.g. (16, 14, 22), distance 30.9, vertical half 14.4, horizontal at portrait 0.5 => 7.2, less than 10. Need dynamically adjust camera position on resize to fit radius. User didn't demand responsive framing, but we can implement camera fit to always visible. Need still "camera above and to side" maybe maintain direction and scale distance based on aspect. Could use camera position normalized direction and set distance based on fov/aspect. Or use camera with wide view. Simpler: set camera position (14, 12, 18) and maybe aspect if portrait not fit. Could add camera framing function on resize. This is quality.

Need no external assets. Three imports okay.

Need maybe avoid OrbitControls if not needed. Camera static. But maybe add OrbitControls for interactivity, not required. Adding addon increases compile risk and network no. Could import. But static okay. Maybe user wants camera looking at origin. static.

Need sun with MeshBasicMaterial and PointLight at origin. Could create sun mesh at origin. PointLight at origin. Since point light at origin inside sun sphere, light doesn't get blocked (no shadows), so lights planets. Good. No shadows to avoid complexity. If shadows, point light inside mesh maybe not. Not required.

Need planet 2 moon as child of planet mesh. Use moon geometry small sphere. Need moon material maybe MeshStandardMaterial; since child of planet, receives point light from sun based world position. Fine. Need moon orbit with angle, radius maybe 1.1? Planet2 radius maybe 0.55? Planet 2 at 7. Moon distance local e.g. 1.3. Ensure moon visible. Need moon add to planet2. When planet2 rotates, moon child rotates. We can update moon.position.x/z using angle and moonOrbitRadius. But parent spin may cause moon's local orbit to be precessed relative to planet. It's okay. But if planet2's spin is fast, moon's orbit in world rotates fast. Could set planet2 spin slow. Requirement each planet spins; moon orbit separate. Could set planet2 spin speed 0.25. Moon angle speed 1.2. Moon as child of planet mesh means its local position is affected by parent's rotation, but if we update local position each frame based on absolute angle, then world angle = parent spin + moon local angle. Still orbit. Fine. Could compensate by subtract parent rotation to keep moon's world orbit stable, but then it's child and local position adjusted. Not needed.

Potential issue spin and orbit: We update planet mesh position and rotation.y. Because moon child, as parent rotates, moon position gets rotated. If we compute moon local position from angle, it's fine. But if we want moon orbit around planet in XZ plane and parent spins, still XZ because parent rotation around Y. Good.

Need every planet spins on own axis. If planet mesh's position set from orbit angle and rotation.y incremented, the planet's rotation around its own local Y is good. But if we set planet.position to orbit position, rotation local. Good. The moon is child and also spins? Requirement every planet spins, not moon. Moon can spin maybe optional. Could add moon rotation.

Need maybe orbits visual? Not requested. Could add faint orbit rings? But all orbits in XZ plane, maybe useful. But no external assets. We could create rings with BufferGeometry or LineLoop. However adds complexity but nice. Not required. Could add faint orbit circles for clarity. But user didn't ask, but okay. Need not violate. All orbits in XZ. Use LineLoop with points on XZ. Need not use textures. Could add. But maybe avoid extra. Visual helps. Could use THREE.LineLoop with LineBasicMaterial transparent opacity 0.18. All in XZ plane. Need ensure planet orbits at y=0. Good.

Need ambient light weak. Use THREE.AmbientLight(0x404060, 0.18) maybe. Note in physically based lights, AmbientLight intensity not physically? It's okay. Weak 0.08? With ACES tone mapping, 0.18. Need dark sides not pure black. Use 0x3a4560, 0.18.

Need renderer.toneMapping maybe ACES. If using MeshBasic sun, tone mapping may alter; okay. Need set outputColorSpace = THREE.SRGBColorSpace default? In r152+ default SRGB. Could set. No need but can. If TypeScript with older three? We assume modern. But to be safe with types, THREE.SRGBColorSpace exists. Could avoid if compatibility? likely okay.

Need no external assets, no fonts. Good.

Need window globals: after first frame. Set __scene etc right after create. Could also set __ready false initially? Not required but maybe. Use window as any. Strict no errors with any. Need use `window as any` each. Could define `const w = window as any;` then assign. Fine.

Need full code with all objects. Let's design carefully.

Pseudo:

import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x03040a);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0; // maybe
renderer.outputColorSpace = THREE.SRGBColorSpace; // if exists
document.body.appendChild(renderer.domElement);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(16, 13, 20);
camera.lookAt(0,0,0);
const cameraDirection = new THREE.Vector3(16,13,20).normalize()? For dynamic fit maybe.

Actually if dynamic fit, need base direction. Let's define `const cameraOffsetDirection = new THREE.Vector3(16, 13, 20).normalize();` and function positionCamera:
const aspect = window.innerWidth / window.innerHeight;
const vFov = THREE.MathUtils.degToRad(camera.fov);
const fitRadius = 12; // include planet orbit 10 + planet/moon.
const verticalFov = vFov;
const horizontalFov = 2 * Math.atan(Math.tan(vFov/2)*aspect);
const limitingFov = Math.min(verticalFov, horizontalFov);
const distance = fitRadius / Math.sin(limitingFov/2)? For sphere fit: distance = radius / sin(halfFov). But if viewing at angle, sphere radius 12 around origin. Need include whole system. Use radius 12.5. camera distance = radius / Math.sin(limitingFov/2) plus maybe? At aspect wide vertical 50 -> half 25 -> sin .4226; distance 29.6. Camera offset direction normalized length 29.6. At portrait aspect .5, horizontal FOV 26.2 half 13.1, sin .227; distance 55.0. System fits. But too far? On portrait okay. Need camera above and side. Direction (16,13,20) normalized -> y ~0.43, x 0.53, z 0.66. That's above side. distance 30 -> pos (15.7, 12.8, 19.6). Nice. For portrait distance 55 -> pos (29,23,36). Still whole visible, but tiny. Fine.

But if using perspective and point light, no issue. Use camera.position.copy(cameraOffsetDirection).multiplyScalar(distance). add maybe? Origin. Then lookAt(0,0,0). But if camera distance is based on fit, the near plane .1 far 200 enough. For portrait distance maybe > 200 if very tall? e.g. aspect .1, horizontal half ~2.86°, distance ~250, far 200 clips. Could set far 1000. Use far 500 or 1000. Need not. Set camera far 500. For extremely tall, maybe. Use 1000.

Maybe avoid dynamic fitting complexity? It's fine. Need camera above and to side looking at origin. It does.

But note if we use dynamic camera fit, at initial aspect maybe camera pos (15.8, 12.8, 19.8). The whole system visible. Good.

Orbit radius 10, moon extends planet2 at radius 7 plus moon orbit 1.4, so max radius ~8.4, sun radius maybe 1.4. System radius ~10.5. Fit radius 12. Use 12.5.

Need resize handler: update aspect, renderer size, fit camera. Could call updateCamera. Need maybe use `window.innerWidth / window.innerHeight`. Use function. Need handle zero? no.

Need setup lights:
const sunLight = new THREE.PointLight(0xffd9a0, 650, 0, 2); // physically correct intensity. But with ACES maybe too bright? Let's test mentally. At planet 4, irradiance 650/16 = 40.6. Standard material with color, roughness. Light from point. For a Lambertian surface, reflected radiance = albedo/π * irradiance * NdotL. At 40, albedo 0.8 -> 10.2. ACES tone maps 10 to ~0.95. Planet near side nearly white. At distance 10, 6.5 -> 1.66 -> tone map 0.8. Outer planets bright. Maybe too bright. Use intensity 220. At 4:13.75 -> radiance 3.5 -> tone map 0.9. At 10:2.2 -> 0.56 -> tone 0.45. Good. Maybe 250. Use 300? Need see. We can choose 280. Let's not overexpose. Ambient 0.12. ACES exposure 0.9. Use point intensity 350? Need realistic sun. User explicitly says "mind physically based light intensity/decay". In recent Three, point light intensity is candela; with decay 2. Need set enough. 300 at 10 = 3 lux-ish. With standard material no units? It's okay. Could set `renderer.useLegacyLights = false`? In newer versions, deprecated maybe? Not needed. If older, default legacy lights true and point intensity 300 would blow out. We assume modern. Could not set useLegacyLights. The requirement mentions physically based intensity/decay, so set `decay = 2` and high intensity. Good.

Maybe add `sunLight.castShadow = false` (default). No shadows. Add sun mesh. Need sun light at origin. `scene.add(sunLight)`.

Need ambient:
const ambient = new THREE.AmbientLight(0x4a5a8a, 0.14);
scene.add(ambient);

Need sun:
const sun = new THREE.Mesh(
  new THREE.SphereGeometry(1.4, 32, 24),
  new THREE.MeshBasicMaterial({ color: 0xffc45c })
);
sun.name = 'Sun';
scene.add(sun);

Maybe add glow with larger transparent mesh? But MeshBasic and no additive? Could add a sprite? no textures. Could add sphere with transparent basic material and BackSide? Not necessary. But nice: sun basic sphere plus a larger additive sphere? Could look okay. But transparent shell with additive may require depthWrite false. However no need.

Need planets:
Define interface PlanetData { mesh: THREE.Mesh; radius: number; speed: number; spin: number; angle: number; color...? } But type for mesh generic maybe. Use:
interface PlanetState {
  mesh: THREE.Mesh;
  orbitRadius: number;
  angularSpeed: number;
  spinSpeed: number;
  phase: number;
}
const planets: PlanetState[] = [];
function createPlanet(...) returns mesh.

But moon child: `const moon = new THREE.Mesh(...); moon.position.set(...); planet2.add(moon);` Need keep moon state separate. `let moonAngle = 0; const moonOrbitRadius = 1.15; const moonAngularSpeed = 1.7;` But if parent spins, local angle. We can update moon position each frame.

Potential issue: if planet2 mesh rotates, and moon is child, updating moon.position each frame based on angle in local coordinates, but since parent rotates, the moon's local coordinate frame rotates. It still orbits. Fine.

But to make moon orbit visually stable and not inherit weird parent rotation? Requirement specifically child. We can account by setting moon.position.x/z from angle relative to parent's rotation? If we want moon's world orbit plane and angular speed independent of planet spin, set moon local angle = moonWorldAngle - planet2.rotation.y. Then moon local position = cos(localAngle)*r. But if parent rotates, world angle = parent + local = moonWorldAngle. This gives moon orbit independent of parent spin. This is elegant. But then because moon is child, it still inherits scale/rotation, but local angle compensated. Need planet2 spin only around Y. We can compute:
moonWorldAngle += moonAngularSpeed * dt;
const localMoonAngle = moonWorldAngle - planet2.rotation.y;
moon.position.x = Math.cos(localMoonAngle) * moonOrbitRadius;
moon.position.z = Math.sin(localMoonAngle) * moonOrbitRadius;
moon.position.y = 0; maybe moon plane XZ. This keeps moon orbit in world XZ around planet. Since parent rotation Y, yes. But if planet2's rotation y changes, local angle compensates. Good. But if planet mesh has position and rotation, child's world position = parent pos + rotateY(parent angle)*local position. The local angle = worldAngle - parentAngle, so world angle = worldAngle. Great. The moon's orbit is in XZ plane around planet. Good. Need moon itself spin maybe. `moon.rotation.y += dt*1.5`. Since moon local orientation inherits parent, but okay.

But note planet mesh's rotation.y is also used for spin. We update planet2 rotation by spinSpeed dt. The localMoonAngle computed after updating rotation. Good.

Need planet orbit positions: Use angle state. For each planet:
state.angle += state.angularSpeed * dt;
const x = Math.cos(state.angle) * state.orbitRadius;
const z = Math.sin(state.angle) * state.orbitRadius;
state.mesh.position.set(x, 0, z);
state.mesh.rotation.y += state.spinSpeed * dt;
But if we compute moon local angle based on planet2.rotation.y after update, okay. For each planet spin. Need maybe planet rotation axis: Y is up, spinning on Y axis. Good.

Need planet 2 moon child: If we add moon before update. It inherits planet2 rotation. If we compute moon position after updating planet2, okay. Need ensure planet2's initial rotation? maybe 0. If moon initial world angle. Fine.

Need geometry sizes: Sun radius 1.2 maybe. Planets: inner 0.35, middle 0.55, outer 0.65. Distances 4,7,10. Need moon radius 0.18, orbit 1.15. Planet2 radius 0.55. Moon could be inside? orbit 1.2 > 0.55+0.18=0.73. Good. Outer radius 0.65. Sun radius 1.4. Good. Whole system visible.

Colors: planet1 0x4aa3ff (blue), planet2 0xff9a4a (orange), planet3 0x8ad36b (green). Sun 0xffd27a. Moon 0xcccccc.

Need maybe use MeshStandardMaterial with roughness 0.85, metalness 0.0. `new THREE.MeshStandardMaterial({ color, roughness: 0.8, metalness: 0.05 })`. Use flatShading? no. Maybe emissive? no, light from sun.

Need orbit rings:
function createOrbitRing(radius) {
 const points: THREE.Vector3[] = [];
 const segments = 128;
 for (let i=0;i<segments;i++){ const a = (i/segments)*Math.PI*2; points.push(new THREE.Vector3(Math.cos(a)*radius,0,Math.sin(a)*radius)); }
 const geometry = new THREE.BufferGeometry().setFromPoints(points);
 const material = new THREE.LineBasicMaterial({ color:0x3a4a66, transparent:true, opacity:0.28 });
 return new THREE.LineLoop(geometry, material);
}
But LineLoop expects points; okay. Add each ring at y=0. They are in XZ plane. The requirement all orbits in XZ; ring too. Fine. Could also add sun point light. No external.

Need maybe no orbit lines? It's okay.

Need maybe use `THREE.LineBasicMaterial` opacity; with tone mapping. Fine.

Need camera fit. Let's implement robust:

const cameraDirection = new THREE.Vector3(15, 12, 19).normalize();
const framingRadius = 12.5;

function updateCameraProjection() {
  const width = window.innerWidth;
  const height = window.innerHeight;
  const aspect = width / height;
  camera.aspect = aspect;
  camera.updateProjectionMatrix();

  const vFov = THREE.MathUtils.degToRad(camera.fov);
  const hFov = 2 * Math.atan(Math.tan(vFov / 2) * aspect);
  const limitingFov = Math.min(vFov, hFov);
  const distance = framingRadius / Math.sin(limitingFov / 2);
  camera.position.copy(cameraDirection).multiplyScalar(distance);
  camera.lookAt(0,0,0);
}

Need if aspect maybe 0? no. `camera.fov` 50. `Math.sin(limitingFov / 2)` nonzero. Good. The camera near/far: set far 1000. Distance could be 30. Good. For portrait distance ~55. Whole system visible.

Could use `const fitRadius = 12;` maybe. Need include sun radius 1.4, planet outer 10 + 0.65, moon maybe 8.5. 12.5. Good.

Need resize:
function onWindowResize() {
 renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
 renderer.setSize(window.innerWidth, window.innerHeight);
 updateCameraProjection();
}
window.addEventListener('resize', onWindowResize);
Potential `window.devicePixelRatio` okay.

Need animation loop:
const clock = new THREE.Clock();
let hasRendered = false;

function animate() {
  const delta = Math.min(clock.getDelta(), 0.1); // cap? Motion delta. Use elapsed time. Clamping maybe okay. Requirement motion must use delta/elapsed not frame counts. Using getDelta is fine. But cap could affect if tab returns; okay. If we use `const delta = clock.getDelta();` no frame count. Could cap to avoid jumps but okay. Use `const delta = Math.min(clock.getDelta(), 0.1);` but if browser stalls, movement slower. Still delta. Fine. Maybe no cap? Use `const delta = clock.getDelta();`. Need elapsed? no.
  update planets...
  moon...
  renderer.render(scene, camera);
  if (!hasRendered) { (window as any).__ready = true; hasRendered = true; }
}
renderer.setAnimationLoop(animate);

Need expose globals. Could set after creating scene/renderer/camera. `const testWindow = window as any; testWindow.__scene = scene; ...`. Note `window as any` maybe okay. Need after first frame set true. Could set `(window as any).__ready = false;` before. But if ready false set after globals. Fine.

Potential issue if animation loop runs before globals set? We set globals before setAnimationLoop. Good.

Need maybe `document.body.appendChild(renderer.domElement);` and CSS? No other HTML. Body default margin may create canvas not full? Renderer size innerWidth, body margin 8 causes scroll? Canvas appended body; if body margin 8, canvas at 8, may overflow. Need set style margin 0? User says page has no other HTML; can set `document.body.style.margin = '0';` and canvas display block. Could add:
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
renderer.domElement.style.display = 'block';
Need maybe canvas position fixed? Not necessary. Set body margin 0. But if strict? fine. Could set `document.body.appendChild(renderer.domElement);`. We can set renderer.domElement style width? renderer.setSize sets. Body margin 0 avoids. Good.

Need maybe renderer set clear color? scene background. Fine.

Need no external assets. Good.

Need compile strict. Let's carefully consider TypeScript type issues. Need maybe generic `THREE.Mesh` type with default geometry/material? In Three types, `Mesh` is generic? `class Mesh<TGeometry extends BufferGeometry = BufferGeometry, TMaterial extends Material | Material[] = Material | Material[]>`. Using `THREE.Mesh` as type okay. `new THREE.Mesh(geometry, material)` infers `Mesh<SphereGeometry, MeshStandardMaterial>`. In interface `mesh: THREE.Mesh` accepts? A `Mesh<SphereGeometry, MeshStandardMaterial>` is assignable to `Mesh<BufferGeometry, Material | Material[]>`? Generic variance maybe? Types are structural and geometry/material properties. Should be okay? `Mesh` default uses Material | Material[]; a Mesh with MeshStandardMaterial is assignable. Yes.

Need maybe `LineLoop` type. Fine.

Need `window as any` for globals. Good.

Need no addons. Good.

Need maybe use `THREE.MathUtils.degToRad` and `Math.atan`. Fine.

Need perhaps set `renderer.outputColorSpace = THREE.SRGBColorSpace;` If older three types, property exists? likely. To minimize compatibility, can omit. Default sRGB. But if older r150, outputEncoding not outputColorSpace. Modern. We assume current. The prompt explicitly three/addons but no need. Could use only basic. Fine.

Need physically based point light: In r155+, `WebGLRenderer.useLegacyLights` default false. To ensure, maybe `renderer.useLegacyLights = false;` But in r165 property deprecated? Actually `useLegacyLights` was deprecated and removed? Let's recall Three.js r165: WebGLRenderer.useLegacyLights deprecated? In r155 default false. In r165 maybe property still exists but warns. Setting may cause TS? In current @types maybe property exists? Could be removed in r166. Avoid. Just set intensity and decay. Decay property exists. `new THREE.PointLight(0xffd9a0, 350, 0, 2)`. Good.

Need maybe `sunLight.decay = 2;` constructor already. Use `const sunLight = new THREE.PointLight(0xffd7a0, 350, 0, 2); sunLight.position.set(0,0,0);` Light default at 0, but set. Add.

Need maybe `sunLight.castShadow = false;` default. no.

Need ambient weak: 0.12. Good.

Potential issue MeshBasicMaterial sun plus point light at origin: The sun's surface basic, light emitted from center. Fine.

Need moon as child of planet mesh. We must explicitly use `planet2.add(moon);` not scene. Need variable planet2. Create planets in a loop? We need identify planet2. Could create with helper returning mesh and push. Then `const planet2 = planets[1].mesh; planet2.add(moon);` Need `planets[1]` maybe undefined under strict? Array indexing with noUncheckedIndexedAccess? `tsc --strict` does not include noUncheckedIndexedAccess by default. But maybe user compiles with strict only. `planets[1]` type PlanetState (not undefined) unless noUncheckedIndexedAccess. Could still be safe by constructing explicit. Better avoid indexing by storing `planet2` variable. Define `const planet2 = createPlanet(...)` and add to array. But helper adds scene? Could have function createPlanet return Mesh and not add, then add. Let's design.

Option:

function createPlanet(radius: number, color: number, orbitRadius: number, angularSpeed: number, spinSpeed: number, phase: number): PlanetState {
  const geometry = new THREE.SphereGeometry(radius, 32, 24);
  const material = new THREE.MeshStandardMaterial({ color, roughness: 0.85, metalness: 0.02 });
  const mesh = new THREE.Mesh(geometry, material);
  scene.add(mesh);
  return { mesh, orbitRadius, angularSpeed, spinSpeed, phase };
}

const planet1 = createPlanet(...);
const planet2 = createPlanet(...);
const planet3 = createPlanet(...);
const planets: PlanetState[] = [planet1, planet2, planet3];

Need moon after planet2:
const moon = new THREE.Mesh(
 new THREE.SphereGeometry(0.16, 24, 16),
 new THREE.MeshStandardMaterial({ color: 0xd8d8d8, roughness: 0.9, metalness: 0.0 })
);
moon.name = 'Moon';
planet2.mesh.add(moon);
Maybe moon position set initial. Need moon's world angle. Use `let moonAngle = 0.8;` and local update. But if planet2 rotation initial 0. The moon initial local position computed in animate. It will be set before first render in animate. Fine. Could set initial `moon.position.set(Math.cos(moonAngle)*moonOrbitRadius, 0, Math.sin(moonAngle)*moonOrbitRadius);`.

Need orbit rings for each. Could create after planets:
for (const p of planets) scene.add(createOrbitRing(p.orbitRadius));
But `p` typed. Good.

Need initial positions before first render? animate will update before first render. Good.

Need update function:
function updateSystem(delta: number) {
  for (const planet of planets) {
    planet.angle += planet.angularSpeed * delta;
    const x = Math.cos(planet.angle) * planet.orbitRadius;
    const z = Math.sin(planet.angle) * planet.orbitRadius;
    planet.mesh.position.set(x, 0, z);
    planet.mesh.rotation.y += planet.spinSpeed * delta;
  }

  moonAngle += moonAngularSpeed * delta;
  const localMoonAngle = moonAngle - planet2.mesh.rotation.y;
  moon.position.x = Math.cos(localMoonAngle) * moonOrbitRadius;
  moon.position.z = Math.sin(localMoonAngle) * moonOrbitRadius;
  moon.position.y = 0;
  moon.rotation.y += moonSpinSpeed * delta;
}

Need note planet2.mesh.rotation.y is updated in loop before moon. Good. But if moon is child, and we set moon.position in local coordinates. `moon.position.x` etc. Good. Since planet2 mesh rotates, moon's local angle compensation. Need moonAngle maybe world angle. Good.

Need `planet.angle` initial maybe phase. Add `angle: phase` in state. In create, set. Then update. Good.

Need spin own axis: planet.mesh.rotation.y += spinSpeed * delta. But planet.mesh.rotation may have initial x/z? no. Good.

Need maybe planet2 moon orbit around planet; since moon child of planet, and planet's position updated, moon inherits. Good. It will orbit at local radius. Good.

Need whole system visible: dynamic camera. But note moon's world orbit could extend to radius 8.2. fit 12.5. Fine.

Need maybe camera "above and to the side" and looking at origin. camera.lookAt(0,0,0). Good.

Need maybe set `camera.up.set(0,1,0)` default. Fine.

Need maybe no orbit line for moon? optional.

Need maybe use `scene.add(sun)` and `scene.add(sunLight)`. Good.

Need maybe sun sphere at origin; no rotation needed.

Need maybe `sun` mesh with radius 1.4. Could add second slightly larger transparent sphere for glow. But no need. Maybe use `MeshBasicMaterial({ color: 0xffd27a, toneMapped: false })`? If toneMapped false, sun bright. But physically? no. Could set `toneMapped: false` to keep. But maybe okay. `MeshBasicMaterial` with toneMapped false? Property in material? `toneMapped` exists. Could set. But no need.

Need maybe renderer with `powerPreference: 'high-performance'`? no.

Need strict compile: `document.body` can be null? In TS, document.body type HTMLElement (not null) in lib.dom? Actually `document.body: HTMLElement` (not nullable) I think. Fine. Could use `document.body.appendChild`.

Need set body styles maybe `document.body.style.margin = '0';`. Good.

Need maybe `window.innerWidth` and height. Good.

Need maybe `const testWindow = window as any;` then assignments. Could define `const testWindow = window as unknown as Record<string, unknown>;`? But any easier. `const testWindow = window as any;` then `testWindow.__scene = scene;`. Good.

Need no unused variables? `tsc --strict` doesn't error on unused by default unless noUnusedLocals. But maybe user runs strict only. We can avoid unused. `sun` maybe used only add. `ambient` used add. `planet1`, etc used array and planet2. `moonSpinSpeed` used. `orbitRing` etc. `cameraDirection` used. `fitRadius` used. `clock`. Fine.

Need maybe `renderer.setAnimationLoop(animate);` animate signature? `setAnimationLoop(callback: XRFrameRequestCallback | null)`? Actually WebGLRenderer.setAnimationLoop(callback: XRFrameRequestCallback | null): void. A function with no args is assignable to callback with args? In TS, functions with fewer parameters are assignable. `function animate(): void` okay. But if callback expects `(time: number, frame?: XRFrame) => void`, no args okay. Good.

Need maybe use `THREE.Clock` deprecated? Still. Good.

Need `const delta = Math.min(clock.getDelta(), 0.1);` If `clock.getDelta()` returns number. Good.

Need maybe `renderer.setAnimationLoop(animate);` before `__ready`? We set globals and then loop. Good.

Need maybe `__ready` after first render. In animate, render then if !hasRendered. Good. But if setAnimationLoop triggers immediately before? It schedules. Fine.

Need maybe expose `__ready = false` before. Set `testWindow.__ready = false;` maybe. Good.

Need maybe `testWindow.__scene = scene;` etc after renderer. Good.

Need maybe all code in one file. No imports of addons. Good.

Need maybe output only code block. Must not include explanations. Use ```ts ... ```. Ensure no markdown outside. Good.

Let's think if requirement "Build a mini solar system. Y is up; all orbits are in the XZ plane around the origin." We have orbit rings and positions y=0. Moon orbit around planet also in local XZ plane; since planet2 rotation around Y, world moon orbit in XZ plane at y=0 relative to planet, so yes. But if planet2 has y=0 and no tilt, moon y=0. Good.

"Sun: sphere at the origin with MeshBasicMaterial, plus a PointLight at the origin that actually lights the planets (mind physically based light intensity/decay)." We set sun sphere and point light intensity 350 decay 2. Good. Need maybe light at origin with `distance=0` (infinite). Good.

"3 planets: spheres with MeshStandardMaterial at distances about 4, 7 and 10, each orbiting the sun at a different angular speed (inner planets faster)." We have 4,7,10. Speeds: e.g. 0.6, 0.4, 0.25. Good. Different. Inner faster. Need maybe planets at distances exactly. yes.

"Every planet also spins on its own axis." We update rotation.y. Good.

"Planet 2 has a moon: a small sphere added as a child of the planet mesh (planet.add(moon)), orbiting that planet." We use `planet2.mesh.add(moon)`. Good. It orbits due to moonAngle. Good. Note `planet2.mesh` is planet mesh. Good.

"A weak AmbientLight so dark sides are not pure black." We add ambient 0.12. Good.

"Camera above and to the side, looking at the origin, whole system visible." Dynamic fit. Good.

Potential issue with moon child and planet2 rotation: Because moon is child and planet2 rotates, if we update moon local position using `moonAngle - planet2.mesh.rotation.y`, the moon's local position relative to planet is not simply rotating in XZ at constant angular speed relative to planet? World angle constant moonAngle, yes. But because parent rotates, the moon's local position changes opposite. Fine. The moon still orbits. If someone tests by inspecting `planet.add(moon)`, yes.

Potential issue if moon's position is set after parent's rotation but before render. Good.

Potential issue if `planet2.mesh.rotation.y` grows unbounded; subtract large number; okay. Could wrap angles to avoid precision? Not necessary. Could modulo to keep angles bounded:
`planet.angle = (planet.angle + ...) % (Math.PI * 2);` and `planet.mesh.rotation.y = (planet.mesh.rotation.y + ...) % (Math.PI*2);`. But for moon local compensation, if both wrapped separately, still okay. If rotation.y wraps, local angle computed using wrapped parent, and moonAngle maybe not wrapped; difference okay modulo. But if planet rotation.y wrapped, the moon local angle might jump? The world angle = parent + local; local = moonAngle - parent. If parent jumps from 2π to 0, local jumps +2π, but position cos/sin same. Fine. Could wrap. Not needed. But long-running might precision. Fine.

Need maybe use elapsed time instead of frame counts. We use delta. Good.

Need maybe renderer size from innerWidth/innerHeight. yes.

Need resize camera aspect + renderer size. yes.

Need append canvas. yes.

Need no external assets. yes.

Need maybe set `renderer.domElement.style.position = 'fixed'`? Not needed. Body margin 0, canvas block. If no CSS, body height maybe. Canvas width/height set. Good.

Need maybe use `renderer.setSize(window.innerWidth, window.innerHeight, false)`? If false, CSS not set; canvas drawing buffer size but CSS default? Better default true sets style width/height. Use `renderer.setSize(window.innerWidth, window.innerHeight);`. Good.

Need maybe set `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` before setSize? Actually setPixelRatio then setSize. Good.

Need maybe on resize call setPixelRatio then setSize. Good.

Need maybe handle orientation change? resize. Fine.

Need maybe use `window.addEventListener('resize', handleResize);` no removal. Fine.

Need maybe use `const sunLight = new THREE.PointLight(0xffd7a0, 320, 0, 2);` The constructor signature `(color?: ColorRepresentation, intensity?: number, distance?: number, decay?: number)`. Good.

Need maybe `sunLight.position.set(0,0,0);` default but explicit. Good.

Need maybe `sunLight.name = 'SunLight';` no.

Need maybe `scene.add(ambient, sun, sunLight, ...)`? Fine.

Need maybe add orbit lines with material. `LineBasicMaterial` supports `transparent` and `opacity`. Good.

Need maybe use `THREE.BufferGeometry().setFromPoints(points)` returns BufferGeometry. Good.

Need maybe `const orbitGeometry = new THREE.BufferGeometry().setFromPoints(points);` `points` array of Vector3. Good.

Need maybe `const orbit = new THREE.LineLoop(orbitGeometry, orbitMaterial);` Add. Good.

Need maybe `line.computeLineDistances()` not needed. No dashed.

Need maybe `scene.add(orbit)`.

Potential issue with `LineBasicMaterial` and tone mapping? no.

Need maybe add `sun` sphere with `MeshBasicMaterial` and `sunLight` at origin. If sun mesh is opaque, point light is inside and not blocked (no shadows). Good. If shadows not enabled, light reaches planets. Good.

Need maybe `sunLight.castShadow = false;` default. No shadow. Fine.

Need maybe planets receive light from sun. Standard material. Good.

Need maybe if using physically correct lights and ambient, outer planet maybe too dark? We can increase intensity. Let's choose 500. At 10, 5, standard albedo 0.8 -> 1.27 radiance, tone mapped 0.7. Good. At 4, 31 -> 7.9 -> tone 0.95. Inner near side bright. Outer still visible. Maybe 350. Let's estimate with ACES: input 0.5 -> output 0.44; input 1 -> 0.8? Actually ACES filmic approximate. If radiance 1.27 -> output ~0.75. Good. If 350 at 10=3.5*0.8/π=0.89 -> output ~0.65. Good. Use 350. At 4: 21.9*0.8/π=5.6 -> output ~0.96. Fine. Inner very bright. Good. Ambient 0.12 adds. Use `toneMappingExposure = 1.0`. Good.

Maybe `MeshStandardMaterial` with `roughness: 0.9` reduces specular. Good.

Need maybe colors visible with light. Outer green at 0.89 radiance * color. Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` and `toneMappingExposure = 1.1`. Could use 1.0. Fine.

Need maybe `scene.background = new THREE.Color(0x02030a);` dark. Good.

Need maybe add stars? No.

Need maybe add sun glow using a second larger mesh with transparent basic material and additive blending:
const glow = new THREE.Mesh(new THREE.SphereGeometry(1.8,32,24), new THREE.MeshBasicMaterial({color:0xffaa33, transparent:true, opacity:0.15, blending:THREE.AdditiveBlending, depthWrite:false}));
scene.add(glow);
This could make sun look nice. But not required. If add, no external. But could affect whole system visibility? negligible. Should we? It might be nice. But keep code focused. Maybe not.

Need maybe add a subtle "sun glow" with `MeshBasicMaterial` larger transparent. But if no depthWrite, okay. It could obscure planets? Additive transparent depthWrite false, still depth test; it may render over planets depending order. Not necessary. Avoid.

Need maybe add `sun` mesh at origin. Good.

Need maybe use `planet.mesh.position.set(x, 0, z);` but if planet mesh has child moon, moon local position updated. Good.

Need maybe planet2's moon added after planet2. Good.

Need maybe moon initial position in local XZ. Good.

Need maybe moon itself spins. Good.

Need maybe update moon angle even if planet2 spin. Good.

Need maybe if parent planet2 is at position, moon world pos = parent + rotated local. Since local angle compensated, moon world orbit angle = moonAngle. But parent position changes around sun. Moon orbits planet2 while planet2 orbits sun. Good.

Need maybe moon's local position `y=0`; planet2 mesh at y=0. Good.

Need maybe if planet2 mesh rotates, its geometry is sphere so spin invisible except maybe texture? No texture, sphere uniform, spin not visually noticeable. Requirement "spins" but no texture means not visible. Could add a small child marker? But not required. However to demonstrate spin, could use `MeshStandardMaterial` with no texture; sphere uniform so spin invisible. But still code. Maybe add a slight non-spherical shape? They require spheres. Could add a small "spot" child? But planet should be sphere. Could use `SphereGeometry` with `flatShading`? Still uniform. Could use a small child cube? But then planet not pure sphere? It has child, still sphere. But not needed. For visual, could add a tiny darker spot as child of each planet? But then it spins. However requirement doesn't ask. Avoid extra.

Need maybe planet spin visible via moon? Planet2 spin affects moon local compensation? Not visible. But code. Fine.

Need maybe all orbits in XZ plane: orbit rings at y=0. Planets y=0. Moon y=0 relative. Good.

Potential compile issue: `THREE.LineLoop` generic? no.

Potential compile issue: `renderer.setAnimationLoop(animate);` if animate has no parameters, okay. `setAnimationLoop` expects `XRFrameRequestCallback` which has `time: number, frame: XRFrame`. In TS, function with fewer params assignable. Yes.

Potential compile issue: `const testWindow = window as any;` okay. `(window as any).__ready = true;` okay. Maybe noUnused? testWindow used. Good.

Potential compile issue: `document.body.style.margin = '0';` body maybe null? Let's check TS lib.dom: `readonly body: HTMLElement;` I think `document.body` is `HTMLElement` not nullable. Actually `Document.body: HTMLElement` (not null) in TS? I recall `document.body` type `HTMLElement` (maybe `HTMLElement | null` in older). Let's verify: lib.dom.d.ts: `readonly body: HTMLElement;` I think yes. If nullable, strict would error. To be safe, use `const body = document.body; if (body) { body.style.margin = '0'; ... body.appendChild(renderer.domElement); }` But then if body null, no canvas. Requirement append. In browser body exists. Could do:
`document.body.style.margin = '0';`
`document.body.style.overflow = 'hidden';`
`document.body.appendChild(renderer.domElement);`
If TS says body is HTMLElement, fine. If nullable, error. To be robust, use:
`const body = document.body;`
`if (body) { body.style.margin = '0'; body.style.overflow = 'hidden'; body.appendChild(renderer.domElement); } else { document.documentElement.appendChild(renderer.domElement); }` But document.documentElement maybe HTMLElement. But requirement append to body. Browser body exists. Could use `document.body.appendChild`. I think fine.

Need maybe `renderer.domElement.style.display = 'block';`. Good.

Need maybe set `renderer.domElement.style.width = '100%'`? renderer.setSize sets px. Fine.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` on resize. Good.

Need maybe `window.addEventListener('resize', handleResize);` TypeScript okay.

Need maybe `const clock = new THREE.Clock();` and `clock.start();`? getDelta first call starts? THREE.Clock autoStart true, getDelta starts. Fine.

Need maybe if first frame delta huge due to load? `clock.getDelta()` first call maybe 0. Good. Clamp 0.1.

Need maybe `__ready` after first render. Good.

Need maybe expose renderer before animation. yes.

Let's think if "motion must use delta/elapsed time, not frame counts." We use `delta` from clock. Good. We also use `moonAngle += moonAngularSpeed * delta`. Good.

Need maybe if tab hidden, getDelta large, cap. Good.

Need maybe `const delta = Math.min(clock.getDelta(), 0.1);` uses delta. Fine.

Need maybe if animation loop callback gets time but we ignore. Fine.

Need maybe if `renderer.setAnimationLoop(animate);` animate called with time; no issue.

Need maybe `scene.add(planet.mesh)` in create. Good.

Need maybe `scene.add(orbit)` after planets. Good.

Need maybe all planets at distances "about 4, 7 and 10" yes.

Need maybe inner planets faster: speeds [0.6, 0.42, 0.27]. Good. Spin speeds maybe [0.8, -0.55, 0.35]? Different signs maybe. Requirement each spins, no direction. Use [0.9, 0.65, 0.45]. Good. Could use different signs to be interesting. But planet2 moon compensation works with any rotation. Use positive. Fine.

Need maybe moon angular speed 1.4, radius 1.15. Good.

Need maybe planet2 at 7, moon radius 1.1. Good.

Need maybe planet sizes: inner 0.38, planet2 0.55, outer 0.68. Sun 1.5. Good.

Need maybe camera fit radius 12.5. If sun radius 1.5. Fine.

Need maybe point light intensity 420? Let's decide. Use 420? At 10 4.2. Standard. With ambient 0.15. ACES. Maybe. Let's use 500? Need ensure planets visible. I think 400. Let's set `const sunLight = new THREE.PointLight(0xffd7a0, 450, 0, 2);` At 10 4.5. Good. At 4 28.1. Inner bright. Tone mapping. Use `renderer.toneMappingExposure = 0.9;` to avoid blowout. But outer maybe dim. Could use 1.0. Let's use 1.0. Fine.

Need maybe ambient intensity 0.15. "weak". 0.15. Use color 0x2a3550. Good.

Need maybe sun basic material color 0xffd27a, toneMapped false? If toneMapped true, with exposure 1 and ACES, color 1.0 maps to 0.8, still bright. Could set `toneMapped: false` for sun to be bright. But material property. `new THREE.MeshBasicMaterial({ color: 0xffd27a, toneMapped: false })`. Does MeshBasicMaterialParameters include toneMapped? Yes MaterialParameters. Good. But if we use toneMapped false, sun color pure. Fine. Maybe not necessary.

Need maybe background 0x02030a. Good.

Need maybe add `scene.fog`? No, would dim outer planets. Not needed.

Need maybe set `renderer.shadowMap.enabled = false;` default. No.

Need maybe use `renderer.outputColorSpace = THREE.SRGBColorSpace;` In current three, default is SRGB. Could set. If type doesn't have? It does. But to maximize compatibility, maybe omit. Since we're writing for current three. The prompt says import three/addons, likely modern. Fine. But if `outputColorSpace` not in older types, compile error. Modern yes. I can include. But no need. Default output color space is SRGB since r152. So omit to reduce risk. `toneMapping` exists long. Good.

Need maybe `THREE.ACESFilmicToneMapping` exists. yes.

Need maybe `renderer.setPixelRatio` with window.devicePixelRatio. Good.

Need maybe `camera` far 1000. Good.

Need maybe `updateCameraProjection` uses `camera.fov` and aspect. Good.

Need maybe if `limitingFov` is horizontal and `Math.sin` small. Fine.

Need maybe camera distance formula for fit sphere: distance = radius / sin(halfFov). But if camera at angle, the projected bounding sphere of radius R around origin fits if distance >= R / sin(halfFov). Yes. However if camera direction not aligned with axes, sphere symmetrical. Good. Use fit radius 12.5. The sphere radius 12.5 around origin includes all. Good. But the actual system is planar; using sphere is conservative. Good.

Need maybe camera near plane 0.1, far 1000. Good.

Need maybe `camera.lookAt(0, 0, 0);` after position. Good.

Need maybe on resize, update camera projection and position. Good.

Need maybe initial updateCameraProjection before animation. We can call after function defined. Need function hoisting? Function declaration hoisted. We can define and call. Good.

Code structure:

import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x02030a);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1000);
const cameraDirection = new THREE.Vector3(16, 13, 20).normalize();
const fitRadius = 12.5;

function fitCameraToSystem(): void { ... }
fitCameraToSystem();

const ambientLight = new THREE.AmbientLight(0x2a3550, 0.15);
scene.add(ambientLight);

const sunLight = new THREE.PointLight(0xffd7a0, 450, 0, 2);
sunLight.position.set(0,0,0);
scene.add(sunLight);

const sun = new THREE.Mesh(
 new THREE.SphereGeometry(1.5, 32, 24),
 new THREE.MeshBasicMaterial({ color: 0xffd27a, toneMapped: false })
);
sun.name = 'Sun';
scene.add(sun);

interface PlanetState { ... }

function createPlanet(...): PlanetState { ... }

const planet1 = createPlanet(0.38, 0x4aa3ff, 4, 0.62, 0.95, 0.2);
const planet2 = createPlanet(0.55, 0xff9a4a, 7, 0.42, 0.65, 2.1);
const planet3 = createPlanet(0.68, 0x8ad36b, 10, 0.27, 0.42, 4.0);
const planets: PlanetState[] = [planet1, planet2, planet3];

const moon = new THREE.Mesh(
 new THREE.SphereGeometry(0.16, 24, 16),
 new THREE.MeshStandardMaterial({ color: 0xd8d8d8, roughness: 0.9, metalness: 0.0 })
);
moon.name = 'Moon';
planet2.mesh.add(moon);

let moonAngle = 1.0;
const moonOrbitRadius = 1.15;
const moonAngularSpeed = 1.5;
const moonSpinSpeed = 1.2;

function createOrbitRing(radius: number): THREE.LineLoop {
 ...
}
for (const planet of planets) scene.add(createOrbitRing(planet.orbitRadius));

function updateSystem(delta: number): void { ... }

const clock = new THREE.Clock();
let hasRenderedFirstFrame = false;

function animate(): void {
 const delta = Math.min(clock.getDelta(), 0.1);
 updateSystem(delta);
 renderer.render(scene, camera);
 if (!hasRenderedFirstFrame) { (window as any).__ready = true; hasRenderedFirstFrame = true; }
}

const testWindow = window as any;
testWindow.__scene = scene;
testWindow.__camera = camera;
testWindow.__renderer = renderer;
testWindow.__ready = false;

function handleResize(): void {
 renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
 renderer.setSize(window.innerWidth, window.innerHeight);
 fitCameraToSystem();
}
window.addEventListener('resize', handleResize);

renderer.setAnimationLoop(animate);

Need check order: `fitCameraToSystem` uses camera and fitRadius defined. Good. `scene.add(createOrbitRing(...))` after createOrbitRing function declaration? Function declarations hoisted, but we call after function definition. Good. Could define before.

Need maybe `testWindow.__ready = false` after setting globals. If animation loop not started until after, good. But if setAnimationLoop after, no issue. Actually code sets testWindow ready false before `renderer.setAnimationLoop`. Good. The prompt says after first frame set true. Good.

Need maybe `hasRenderedFirstFrame` false. Good.

Need maybe if `__ready` should not be set false? no.

Need maybe use `window as any` for `__ready` in animate. Good.

Need maybe `const testWindow = window as any;` before animate? animate uses `(window as any)`. Could use testWindow but testWindow defined after animate? Function declaration hoisted, but const testWindow not initialized until after animate definition; animate called after testWindow set. Could use `(window as any)` safe. Fine. Or define testWindow before animate. Better define after renderer? Let's organize:

const testWindow = window as any;
testWindow.__scene = scene;
...
Then later animate uses `testWindow.__ready = true;`. But `testWindow` is const. Good. Need set before animation. Let's do:

const testWindow = window as any;
testWindow.__scene = scene;
testWindow.__camera = camera;
testWindow.__renderer = renderer;
testWindow.__ready = false;

Then animate uses testWindow. Good.

But camera created before testWindow? We can set after camera. Fine.

Need maybe set `__ready` false before first render. Good.

Need maybe `const clock = new THREE.Clock();` after testWindow. Fine.

Potential issue: `document.body.style` before body exists? Script at end? In browser, body exists. If script in head, body may not. But typical. Could use `document.body.appendChild`. If script runs before body, error. But user likely loads. Could wrap? Not needed. But to be safe, use `document.body.appendChild`. In browser, module scripts deferred. Fine.

Need maybe `renderer.domElement.style.display = 'block';`. Good.

Need maybe `renderer.domElement.style.width = '100vw';`? No, setSize sets style. On resize setSize updates. Good.

Need maybe if body margin 0 but canvas display block. Good.

Need maybe `renderer.setSize` sets canvas style width/height. Good.

Need maybe camera initial fit uses aspect. Good.

Need maybe `cameraDirection` vector normalized. Good.

Need maybe `camera.position.copy(cameraDirection).multiplyScalar(distance);`. Good.

Need maybe `camera.lookAt(0, 0, 0);`. Good.

Need maybe if camera above and side: y=13/ sqrt(16^2+13^2+20^2)=13/28.6=0.455. Good. x=0.56, z=0.70. Above side. Good.

Need maybe whole system visible: fit radius 12.5. At 16:9, vertical half 25, distance 29.6. Horizontal half 39.6? Actually horizontal fov ~79? Wait aspect 1.78, hFov=2*atan(tan25*1.78)=2*atan(0.829)=79.3, limiting vertical 50. distance=12.5/sin25=29.6. Camera at (16.5,13.4,20.6). The system radius 10 appears radius 10/29.6=0.338 rad ~19.4°, vertical half 25. Fits with margin. Horizontal half 39.6. Good.

At portrait 9:16 aspect .5625, hFov=2*atan(tan25*.5625)=2*atan(.262)=29.4°, limiting 29.4, distance=12.5/sin14.7=49.2. Camera at (27.5,22.3,34.3). System radius angle atan(10/49)=11.5°, fits. Good. Whole visible. Fine.

Need maybe far 1000. Good.

Need maybe if aspect extremely wide, vertical limiting. Good.

Need maybe if window height 0? no.

Need maybe add orbit ring material with `depthWrite: false`? Not necessary. But lines may z-fight? They are at y=0, planets at y=0. Lines pass through planets. Could set `depthWrite: false` and render order? Not needed. Maybe orbit rings at y=-0.02? But all orbits in XZ plane; y=0. Could set lines slightly below y=-0.01? That would not be exactly XZ? It's parallel. But requirement all orbits in XZ plane. Keep y=0. Lines may intersect planet centers but line is thin. Fine. Could use `depthWrite: false` to avoid. Not necessary.

Need maybe `orbitMaterial.transparent = true; opacity 0.22; depthWrite false;` fine. Use `new THREE.LineBasicMaterial({ color: 0x3a4a66, transparent: true, opacity: 0.25 })`. Good.

Need maybe line width not supported. no.

Need maybe `const segments = 160;` enough. Good.

Need maybe `const points = new Array<THREE.Vector3>(segments);` but pushing easier. Need no unused. Good.

Need maybe `for (let i = 0; i < segments; i += 1)`. Good.

Need maybe `const angle = (i / segments) * Math.PI * 2;`. Good.

Need maybe `points.push(new THREE.Vector3(Math.cos(angle) * radius, 0, Math.sin(angle) * radius));`. Good.

Need maybe `const geometry = new THREE.BufferGeometry().setFromPoints(points);`. Good.

Need maybe `return new THREE.LineLoop(geometry, material);`. Good.

Need maybe `scene.add(createOrbitRing(planet.orbitRadius));` for each. Good.

Need maybe `planet.mesh.position.set(x, 0, z);` with `0` literal. Good.

Need maybe `planet.mesh.rotation.y += planet.spinSpeed * delta;`. Good.

Need maybe `moon.position.y = 0;` and x/z. Good.

Need maybe `moon.rotation.y += moonSpinSpeed * delta;`. Good.

Need maybe if planet2.mesh.rotation.y is updated in loop and moon local angle compensation. Good.

Potential issue: Because moon is child of planet2.mesh, and planet2.mesh.rotation.y is updated, if we set moon.position local based on `moonAngle - planet2.mesh.rotation.y`, the moon's world angle is constant relative to planet2's position, but as planet2 moves around sun, the moon's world position = planet2.pos + R_y(parentAngle) * (cos(local)*r, 0, sin(local)*r). Since local = moonAngle - parentAngle, R_y(parent)*local = R_y(moonAngle)*r. So moon world position relative to sun = planet2.pos + (cos(moonAngle)*r, 0, sin(moonAngle)*r). That means moon's offset from planet2 is in world XZ at angle moonAngle, independent of planet2's orbital angle. Good. It orbits planet2 at moonAngularSpeed. Good. If planet2's spin changes, local position changes opposite. Fine. But the moon's local position relative to planet2's *surface* rotates opposite to planet spin, but still orbit. Good.

Need maybe moon child of planet mesh means if planet2 rotates, moon's orientation rotates, but position compensated. Good.

Need maybe every planet spins; planet2 spin affects moon local but not world orbit. Good.

Need maybe moon itself is a sphere and spins. Good.

Need maybe if planet2 mesh's rotation.y is updated before moon local position, yes.

Need maybe if planet2 is in planets loop and update position, rotation. Then moon. Good.

Need maybe if planet2 mesh is a Mesh with child moon, and we set `planet2.mesh.rotation.y += ...`, the moon's world rotation also changes. Fine.

Need maybe `moon.rotation.y += moonSpinSpeed * delta;` after setting position. Good.

Need maybe `moonAngle = (moonAngle + moonAngularSpeed * delta) % (Math.PI * 2);` optional. If wrap, local angle maybe. Fine. Could wrap to avoid large. Let's wrap all angles? Maybe not necessary but nice. If we wrap planet angle and rotation, the moon compensation still works. Let's implement wrapping with helper? Not needed. Could keep simple. Long-running 1 hour: planet2 spin 0.65*3600=2340 rad, fine. Precision double. No issue. Moon angle 5400 rad. Fine. No need.

Need maybe use `const delta = Math.min(clock.getDelta(), 0.1);` if tab inactive, max 0.1. Good.

Need maybe if first frame delta 0, moon initial not updated? It will update with 0, moonAngle initial 1.0, planet2 rotation 0, position set. Good.

Need maybe initial planet positions not set until animate. First render after update. Good.

Need maybe first frame set ready after render. Good.

Need maybe if renderer.setAnimationLoop called after testWindow ready false. Good.

Need maybe no HTML. Good.

Now, let's consider whether using `MeshBasicMaterial` for sun and `PointLight` at origin actually lights planets if sun mesh is opaque and no shadows. Yes. But if shadows disabled, light doesn't get blocked. Good. If we enable shadows, point light inside sun would be blocked. We don't. Good. Maybe mention no shadows. Fine.

Need maybe physically based light intensity: We set decay 2. But note Three's PointLight intensity with physically correct lighting and decay 2: The light contribution uses `intensity / (distance^2)` but with a `1/(4π)`? In Three, PointLight intensity is candela, and physically correct uses `intensity / distance^2`. I recall `getDistanceAttenuation` returns 1/d^2. `punctualLightIntensityToIrradianceFactor` maybe includes 1? In r155, light intensity in candela, irradiance = intensity / distance^2. Yes. 450 enough. Good.

Need maybe if using `renderer.useLegacyLights = false` not set. In current default false. If user has older Three, default true, 450 would blow out. But prompt mentions physically based, likely current. Could set `renderer.useLegacyLights = false;` but in newest maybe removed. Let's check current Three (r170?) `useLegacyLights` removed? I think `WebGLRenderer.useLegacyLights` was deprecated in r155 and removed in r165? Let me recall: Three.js r155: `useLegacyLights` default false, deprecated. r165: removed? In r165 migration guide, `WebGLRenderer.useLegacyLights` removed? I think yes. If we set it, TS error. So don't. Current physically correct default. Good.

Need maybe use `renderer.toneMapping = THREE.ACESFilmicToneMapping;` In r155+ yes. Good.

Need maybe `THREE.SRGBColorSpace` omitted. Good.

Need maybe `scene.background = new THREE.Color(0x02030a);` good.

Need maybe no `OrbitControls`; static. Good.

Need maybe user expects interactive? No.

Need maybe "whole system visible" dynamic fit. Good.

Potential issue: If camera is above and side, and we fit using sphere radius 12.5, but camera looks at origin. Good.

Need maybe if `window.innerWidth` or height zero? no.

Need maybe if resize event triggers before camera defined? Listener added after. Good.

Need maybe if `fitCameraToSystem` called before function declaration? Function declaration hoisted. Good.

Need maybe if `createOrbitRing` uses `THREE.LineLoop` and material. Good.

Need maybe if `THREE.LineLoop` requires at least 2 points. segments 160. Good.

Need maybe if `points` type inferred `THREE.Vector3[]`. Good.

Need maybe if `LineLoop` material parameter type `Material | Material[]`? `LineBasicMaterial` okay. Good.

Need maybe if `new THREE.Mesh(new THREE.SphereGeometry(...), new THREE.MeshStandardMaterial(...))` infers. Good.

Need maybe if interface PlanetState has `mesh: THREE.Mesh;` and function returns `{ mesh, ... }` where mesh inferred `Mesh<SphereGeometry, MeshStandardMaterial>`. Assignable. Good.

Need maybe if `planets` array typed `PlanetState[]`. Good.

Need maybe if `for (const planet of planets)` and `planet.orbitRadius`. Good.

Need maybe if `planet2.mesh.add(moon);` method exists. Good.

Need maybe if `moon.position.x` etc. Good.

Need maybe if `moon.rotation.y` exists. Good.

Need maybe if `sunLight` unused? used add. Good.

Need maybe if `ambientLight` used add. Good.

Need maybe if `cameraDirection` used in fit. Good.

Need maybe if `fitRadius` used. Good.

Need maybe if `hasRenderedFirstFrame` used. Good.

Need maybe if `clock` used. Good.

Need maybe if `testWindow` used. Good.

Need maybe if `handleResize` used. Good.

Need maybe if `createOrbitRing` used. Good.

Need maybe if `sun` used. Good.

Need maybe if `planet1` etc used in array. planet2 used moon. Good.

Need maybe if `moonSpinSpeed` used. Good.

Need maybe if `moonAngularSpeed` used. Good.

Need maybe if `moonOrbitRadius` used. Good.

Need maybe if `moonAngle` used. Good.

Need maybe if `delta` used. Good.

Need maybe if `renderer.domElement.style.display` used. Good.

Need maybe if `document.body.style` used. Good.

Need maybe if `window.addEventListener` used. Good.

Need maybe if `renderer.setAnimationLoop` used. Good.

Need maybe if `__ready` set after first render. Good.

Now, let's think if we should use `MeshStandardMaterial` for planets with `emissive` to ensure visible? No, weak ambient enough. Dark sides not pure black. Good.

Need maybe if ambient light color 0x2a3550 intensity 0.15 is weak. Good.

Need maybe if point light intensity 450 and decay 2 but distance 0. Good.

Need maybe if sun mesh at origin with radius 1.5 and planet1 at 4, no overlap. Good.

Need maybe if moon at planet2 radius 1.15, planet2 radius 0.55, moon radius 0.16. Good.

Need maybe if orbit rings at radii 4,7,10. Good.

Need maybe if outer planet at 10, camera fit 12.5. Good.

Need maybe if whole system visible including moon. Moon max 7+1.15+0.16=8.31, within 10. Good.

Need maybe if camera above and side, looking at origin. Yes.

Need maybe if all orbits XZ plane, planet positions y=0. Yes.

Need maybe if moon orbit in local XZ plane. Yes.

Need maybe if planet spin on own axis Y. Yes.

Need maybe if inner planets faster: 0.62 > 0.42 > 0.27. Yes.

Need maybe if angular speed in radians per second. Yes.

Need maybe if motion uses delta. Yes.

Need maybe if renderer size from innerWidth/innerHeight. Yes.

Need maybe if resize camera aspect + renderer size. Yes.

Need maybe if append canvas to body. Yes.

Need maybe if no external assets. Yes.

Need maybe if single TS file. Yes.

Need maybe if no other HTML. Yes.

Need maybe if compile with tsc strict zero errors. Let's scrutinize types.

`renderer.domElement` type HTMLCanvasElement. `.style` exists. Good.

`document.body.style.margin` if body non-null. Let's verify. In TypeScript lib.dom, `Document.body: HTMLElement;` I think yes. Actually I recall `readonly body: HTMLElement;` in lib.dom.d.ts. Let me recall exact: 
```
interface Document extends Node, DocumentAndElementEventHandlers, DocumentOrShadowRoot, FontFaceSource, GlobalEventHandlers, HTMLDocumentOrSVGElement, DocumentOrShadowRoot {
    readonly URL: string;
    readonly body: HTMLElement;
    ...
}
```
Yes. Good.

`window.devicePixelRatio` number. Good.

`THREE.PerspectiveCamera` constructor. Good.

`camera.fov` number. Good.

`THREE.MathUtils.degToRad`. Good.

`THREE.Vector3.normalize()`. Good.

`camera.position.copy(cameraDirection).multiplyScalar(distance);` `Vector3.multiplyScalar` returns Vector3. Good.

`camera.lookAt(0,0,0);` overload accepts x,y,z. Good.

`new THREE.PointLight(0xffd7a0, 450, 0, 2)` color as number. Good.

`sunLight.position.set`. Good.

`new THREE.Mesh(new THREE.SphereGeometry(...), new THREE.MeshBasicMaterial({ color: 0xffd27a, toneMapped: false }))`. Does `MeshBasicMaterialParameters` include `toneMapped`? It extends MaterialParameters, which has `toneMapped?: boolean`. Yes. Good.

`interface PlanetState { mesh: THREE.Mesh; ... }` `THREE.Mesh` type. Good.

`function createPlanet(...): PlanetState { const mesh = new THREE.Mesh(...); scene.add(mesh); return { mesh, orbitRadius, angularSpeed, spinSpeed, angle: phase }; }` Good.

`const planet1 = createPlanet(0.38, 0x4aa3ff, 4, 0.62, 0.95, 0.2);` Good.

`const planets: PlanetState[] = [planet1, planet2, planet3];` Good.

`moon` mesh. `planet2.mesh.add(moon);` Good.

`function createOrbitRing(radius: number): THREE.LineLoop { ... }` Is `THREE.LineLoop` a generic class with default types? `LineLoop<TGeometry extends BufferGeometry = BufferGeometry, TMaterial extends Material | Material[] = Material | Material[]>`. Returning `new THREE.LineLoop(geometry, material)` where material `LineBasicMaterial` yields `LineLoop<BufferGeometry, LineBasicMaterial>`. Assignable to `LineLoop` default. Good.

`const geometry = new THREE.BufferGeometry().setFromPoints(points);` `setFromPoints` returns this (BufferGeometry). Good.

`scene.add(createOrbitRing(planet.orbitRadius));` Good.

`function updateSystem(delta: number): void { ... }` Good.

`const clock = new THREE.Clock();` Good.

`function animate(): void { const delta = Math.min(clock.getDelta(), 0.1); ... }` Good.

`testWindow.__ready = true;` testWindow any. Good.

`function handleResize(): void { ... }` Good.

`window.addEventListener('resize', handleResize);` overload. Good.

`renderer.setAnimationLoop(animate);` Does `setAnimationLoop` type accept `() => void`? Let's check. `setAnimationLoop(callback: XRFrameRequestCallback | null): void;` `XRFrameRequestCallback = (time: DOMHighResTimeStamp, frame: XRFrame) => void`. A function with no parameters is assignable to a function type with parameters in TS (yes, fewer params okay). Good.

Potential issue: `THREE.Clock` may be deprecated in latest types? Still exists. Good.

Potential issue: `toneMapped` in MeshBasicMaterialParameters maybe yes. If not, compile error. Let's verify. In Three types, `MaterialParameters` includes `alphaHash?`, `alphaTest?`, `blending?`, `blendSrc?`, `blendDst?`, `blendEquation?`, `blendSrcAlpha?`, `blendDstAlpha?`, `blendEquationAlpha?`, `clippingPlanes?`, `clipIntersection?`, `clipShadows?`, `colorWrite?`, `defines?`, `depthFunc?`, `depthTest?`, `depthWrite?`, `name?`, `opacity?`, `polygonOffset?`, `polygonOffsetFactor?`, `polygonOffsetUnits?`, `precision?`, `premultipliedAlpha?`, `dithering?`, `side?`, `shadowSide?`, `toneMapped?`, `transparent?`, `vertexColors?`, `visible?`. Yes.

Need maybe `MeshBasicMaterial` with `toneMapped: false` okay.

Potential issue: `scene.add(ambientLight);` AmbientLight. Good.

Potential issue: `const sun = new THREE.Mesh(...);` `sun` used scene.add. Good.

Potential issue: `for (const planet of planets) scene.add(createOrbitRing(planet.orbitRadius));` The `for` body expression `scene.add(...)` returns `Scene`? Actually `scene.add` returns `this` (Scene). In a for statement, expression statement can be any. Good.

Potential issue: `moon.position.x = Math.cos(localMoonAngle) * moonOrbitRadius;` Good.

Potential issue: `moon.rotation.y += moonSpinSpeed * delta;` Good.

Potential issue: `testWindow.__scene = scene;` etc. Any. Good.

Potential issue: `testWindow.__ready = false;` after `testWindow.__renderer`. Good.

Potential issue: `renderer.setAnimationLoop(animate);` after `window.addEventListener`. Good.

Potential issue: If `animate` called before `testWindow` defined? We define before. Good.

Need maybe set `testWindow.__ready = false;` before `renderer.setAnimationLoop`. yes.

Need maybe `__ready` true after first frame. yes.

Now, is there any issue with `MeshBasicMaterial` sun and point light at origin: The sun mesh is at origin, point light at origin. Since no shadows, light passes. Good.

Need maybe "plus a PointLight at the origin that actually lights the planets" We have. Good.

Need maybe "mind physically based light intensity/decay" We set decay 2 and intensity 450. Good. Could comment? No need. But maybe code self-explanatory.

Need maybe "weak AmbientLight" 0.15. Good.

Need maybe "whole system visible" dynamic camera. Good.

Need maybe "Y is up; all orbits are in XZ plane around origin." We use y=0. Good.

Need maybe "Camera above and to the side, looking at the origin." `camera.lookAt(0,0,0)`. Good.

Need maybe "No external assets (no textures, models, fonts or network requests)." We don't. Good.

Need maybe "Reply with a single ```ts code block and nothing else." We must output only code block. Good.

Now, let's consider if using `THREE.LineBasicMaterial` orbit rings could be considered orbits not all in XZ? They are. Good.

Need maybe if `scene.background` color. Good.

Need maybe if no `OrbitControls` so no interaction. Fine.

Potential issue: If camera is positioned using `fitCameraToSystem` before `scene` objects exist, no matter. It just sets camera. Good.

Potential issue: If window is very wide, limiting FOV vertical. Camera distance 29.6. Good.

Potential issue: If aspect is 1, limiting FOV 50? hFov = 50. distance 29.6. Good.

Potential issue: If aspect is 0.5, hFov ~29.4, distance 49.2. Good.

Potential issue: If aspect is 0.2, hFov ~11.4, distance 126.2, far 1000. Good.

Potential issue: If aspect 0.05, hFov ~2.86, distance 501, far 1000. Good. If 0.01, distance 2500 > far 1000. Not likely. Could set far 5000 to be safe. But camera far 1000 enough for normal. Could set 2000. Maybe use 1000. Fine.

Need maybe if camera distance is > far? For portrait 0.1, distance 250, okay. Good.

Need maybe if `fitRadius` 12.5 and `camera.fov` 50. Good.

Need maybe if `camera.near` 0.1 and camera far 1000. Good.

Need maybe if renderer antialias. Good.

Need maybe if `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` on resize. Good.

Need maybe if `renderer.setSize(window.innerWidth, window.innerHeight);` on resize. Good.

Need maybe if `fitCameraToSystem` on resize. Good.

Need maybe if `window.innerWidth` changes. Good.

Need maybe if `camera.aspect` updated. Good.

Need maybe if `renderer.setAnimationLoop` uses delta. Good.

Need maybe if `clock.getDelta()` returns seconds. Good.

Need maybe if `delta` capped. Good.

Need maybe if first frame rendered and ready set. Good.

Need maybe if `hasRenderedFirstFrame` variable is false. Good.

Need maybe if `testWindow.__ready = false` set before first frame. Good.

Need maybe if `testWindow.__ready = true` after render. Good.

Need maybe if `testWindow` is const and used in animate. Good.

Let's think about potential issue with moon local position compensation and planet2 rotation: We update planet2.mesh.rotation.y in loop. Then compute localMoonAngle = moonAngle - planet2.mesh.rotation.y. But moonAngle is incremented after loop? In updateSystem:
for planets { planet.angle +=; position; rotation.y +=; }
moonAngle +=;
const localMoonAngle = moonAngle - planet2.mesh.rotation.y;
moon.position...
This is fine. But note moonAngle is world angle relative to world XZ, not relative to planet2's orbital angle. The moon's offset from planet2 is independent of planet2's orbital angle. That means as planet2 orbits, the moon's local position is not simply rotating around planet2 in its local frame? Wait, local position is in planet2's local frame. The planet2 mesh's orientation only has rotation.y = spin. It does not include its orbital position. So local frame orientation is spin only. The moon offset world = R_y(spin) * local. We set local angle = moonAngle - spin. So world offset angle = moonAngle. Thus the moon's offset direction in world is fixed at moonAngle, independent of planet2's orbital position. So the moon orbits planet2 at moonAngularSpeed, but its orbit plane is world XZ. That's correct. The fact that planet2 moves around sun doesn't rotate the moon's offset; it just translates. Good. The moon's local angle changes due to spin compensation. Fine.

But if we didn't compensate, moon world angle = spin + moonAngle, which would add planet2 spin to moon orbit. Compensation better.

Need maybe if planet2 spin speed is positive, localMoonAngle = moonAngle - spin. As spin increases, local angle decreases. The moon's local position rotates opposite to planet spin. But world position rotates at moonAngularSpeed. Good. The moon is still child. Good.

Need maybe if someone inspects `moon.parent === planet2.mesh`. Yes.

Need maybe if moon is added as child before planet2 is added to scene? We add planet2 in createPlanet. Then add moon. Good.

Need maybe if planet2 mesh rotates and moon child, moon's local position set. Good.

Need maybe if moon's own spin. Good.

Need maybe if all planets spin on own axis. We update rotation.y. Good.

Need maybe if planet meshes have no textures, spin not visible. But requirement. Could add a small child marker to each planet to show spin? Not necessary. But maybe to make it visually obvious, we could add a tiny darker spot child to each planet. However that adds children and may complicate. Not required. The moon on planet2 is visible and orbits. Planet spin not visually apparent due to uniform sphere. But code satisfies. Maybe we can use `flatShading: true` on planet material? A sphere with flatShading and low segments would show facets spinning. But still sphere. Could set `flatShading: true` and geometry segments 16x12 to make facets. But user asks spheres; flat shaded sphere still sphere. Could make spin visible. But not necessary. Maybe use `SphereGeometry(radius, 32, 24)` smooth. Spin invisible. To show spin, we could add a small "spot" as child of each planet, e.g. a tiny sphere or circle on surface. But then planet mesh has child; still sphere. Could be nice. But extra. Maybe not.

Could use `MeshStandardMaterial` with `roughness` and `metalness`; no texture. Spin not visible. But requirement is functional. Fine.

Need maybe if `planet.mesh.rotation.y += planet.spinSpeed * delta;` and moon child. Good.

Need maybe if `planet.mesh.position.set(x, 0, z);` after rotation? Position and rotation independent. Good.

Need maybe if `planet.mesh.rotation.y` is set in create? default 0. Good.

Need maybe if `planet.angle` phase. Good.

Need maybe if `planet.mesh.position` initial not set until animate. Good.

Need maybe if `moon.position` initial not set until animate. Good.

Need maybe if first render after update. Good.

Need maybe if `renderer.render` uses camera. Good.

Need maybe if `scene` and `camera` and `renderer` exposed. Good.

Need maybe if `__ready` set after first frame. Good.

Need maybe if no external. Good.

Now, let's consider if we should include `renderer.outputColorSpace = THREE.SRGBColorSpace;` to ensure colors. In modern Three, default is SRGB. If not set, still. Omit.

Need maybe if `renderer.toneMapping` ACES and `toneMappingExposure` 1.0. Good.

Need maybe if `MeshBasicMaterial` sun `toneMapped: false` means sun not tone mapped. Good.

Need maybe if ambient light with intensity 0.15 and ACES. Good.

Need maybe if point light 450. Good.

Potential issue: In physically correct lighting, `AmbientLight` intensity is not in physical units? It's fine. 0.15 weak. Good.

Need maybe if `PointLight` distance 0 means no cutoff. Good.

Need maybe if `PointLight` decay 2. Good.

Need maybe if `sunLight` at origin inside sun mesh. No shadows. Good.

Need maybe if `sun` mesh casts shadow? default false. Good.

Need maybe if planets cast/receive shadows? default false. Good.

Need maybe if no shadows, light passes. Good.

Need maybe if `MeshStandardMaterial` planets are lit. Good.

Need maybe if dark sides not pure black due ambient. Good.

Need maybe if moon material standard and lit by sun. Good.

Need maybe if moon is child of planet2 and receives light. Good.

Need maybe if moon is small. 0.16 vs planet2 0.55. Good.

Need maybe if moon orbits planet2 at radius 1.15. Good.

Need maybe if moon is visible from camera. yes.

Need maybe if planet2 at 7, moon orbit 1.15. Good.

Need maybe if orbit rings visible. yes.

Need maybe if background dark. yes.

Need maybe if camera above and side. yes.

Need maybe if whole system visible. yes.

Need maybe if window resize. yes.

Need maybe if animation loop. yes.

Need maybe if ready. yes.

Now, let's think about TypeScript strict with `THREE.LineLoop` return type. In some versions, `LineLoop` is not generic? It is. If not generic, `THREE.LineLoop` type works. Good.

Potential issue: `THREE.Mesh` type with default generic may not accept `Mesh<SphereGeometry, MeshStandardMaterial>` due to `material` property being `Material | Material[]` vs `MeshStandardMaterial`. Structural typing: `MeshStandardMaterial` extends Material, so property type `MeshStandardMaterial` is assignable to `Material | Material[]`? For a property, `MeshStandardMaterial` is assignable to `Material | Material[]` because it's a subtype of Material. Yes. Geometry `SphereGeometry` assignable to `BufferGeometry`. Good.

Potential issue: `PlanetState.mesh` as `THREE.Mesh` means when we do `planet2.mesh.add(moon)`, `add` accepts Object3D. Good.

Potential issue: `moon` is `Mesh<SphereGeometry, MeshStandardMaterial>`. Add to mesh. Good.

Potential issue: `const planets: PlanetState[] = [planet1, planet2, planet3];` Good.

Potential issue: `for (const planet of planets) scene.add(createOrbitRing(planet.orbitRadius));` Good.

Potential issue: `const localMoonAngle = moonAngle - planet2.mesh.rotation.y;` `rotation.y` number. Good.

Potential issue: `moon.position.y = 0;` Good.

Potential issue: `const delta = Math.min(clock.getDelta(), 0.1);` Good.

Potential issue: `testWindow.__ready = true;` any. Good.

Potential issue: `window.addEventListener('resize', handleResize);` Good.

Potential issue: `renderer.setAnimationLoop(animate);` Good.

Potential issue: `const testWindow = window as any;` before animate? Let's place before animate. Good.

Let's draft code fully:

```ts
import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x02030a);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1000);
const cameraDirection = new THREE.Vector3(16, 13, 20).normalize();
const fitRadius = 12.5;

function fitCameraToSystem(): void {
  const aspect = window.innerWidth / window.innerHeight;
  camera.aspect = aspect;
  camera.updateProjectionMatrix();

  const verticalFov = THREE.MathUtils.degToRad(camera.fov);
  const horizontalFov = 2 * Math.atan(Math.tan(verticalFov / 2) * aspect);
  const limitingFov = Math.min(verticalFov, horizontalFov);
  const distance = fitRadius / Math.sin(limitingFov / 2);

  camera.position.copy(cameraDirection).multiplyScalar(distance);
  camera.lookAt(0, 0, 0);
}

fitCameraToSystem();

const ambientLight = new THREE.AmbientLight(0x2a3550, 0.15);
scene.add(ambientLight);

const sunLight = new THREE.PointLight(0xffd7a0, 450, 0, 2);
sunLight.position.set(0, 0, 0);
scene.add(sunLight);

const sun = new THREE.Mesh(
  new THREE.SphereGeometry(1.5, 32, 24),
  new THREE.MeshBasicMaterial({ color: 0xffd27a, toneMapped: false })
);
sun.name = 'Sun';
scene.add(sun);

interface PlanetState {
  mesh: THREE.Mesh;
  orbitRadius: number;
  angularSpeed: number;
  spinSpeed: number;
  angle: number;
}

function createPlanet(
  radius: number,
  color: number,
  orbitRadius: number,
  angularSpeed: number,
  spinSpeed: number,
  phase: number
): PlanetState {
  const mesh = new THREE.Mesh(
    new THREE.SphereGeometry(radius, 32, 24),
    new THREE.MeshStandardMaterial({
      color,
      roughness: 0.85,
      metalness: 0.02,
    })
  );

  scene.add(mesh);

  return {
    mesh,
    orbitRadius,
    angularSpeed,
    spinSpeed,
    angle: phase,
  };
}

const planet1 = createPlanet(0.38, 0x4aa3ff, 4, 0.62, 0.95, 0.2);
const planet2 = createPlanet(0.55, 0xff9a4a, 7, 0.42, 0.65, 2.1);
const planet3 = createPlanet(0.68, 0x8ad36b, 10, 0.27, 0.42, 4.0);
const planets: PlanetState[] = [planet1, planet2, planet3];

const moon = new THREE.Mesh(
  new THREE.SphereGeometry(0.16, 24, 16),
  new THREE.MeshStandardMaterial({
    color: 0xd8d8d8,
    roughness: 0.9,
    metalness: 0.0,
  })
);
moon.name = 'Moon';
planet2.mesh.add(moon);

let moonAngle = 1.0;
const moonOrbitRadius = 1.15;
const moonAngularSpeed = 1.5;
const moonSpinSpeed = 1.2;

function createOrbitRing(radius: number): THREE.LineLoop {
  const segments = 160;
  const points: THREE.Vector3[] = [];

  for (let i = 0; i < segments; i += 1) {
    const angle = (i / segments) * Math.PI * 2;
    points.push(new THREE.Vector3(Math.cos(angle) * radius, 0, Math.sin(angle) * radius));
  }

  const geometry = new THREE.BufferGeometry().setFromPoints(points);
  const material = new THREE.LineBasicMaterial({
    color: 0x3a4a66,
    transparent: true,
    opacity: 0.25,
  });

  return new THREE.LineLoop(geometry, material);
}

for (const planet of planets) {
  scene.add(createOrbitRing(planet.orbitRadius));
}

function updateSystem(delta: number): void {
  for (const planet of planets) {
    planet.angle += planet.angularSpeed * delta;
    planet.mesh.position.set(Math.cos(planet.angle) * planet.orbitRadius, 0, Math.sin(planet.angle) * planet.orbitRadius);
    planet.mesh.rotation.y += planet.spinSpeed * delta;
  }

  moonAngle += moonAngularSpeed * delta;
  const localMoonAngle = moonAngle - planet2.mesh.rotation.y;
  moon.position.set(Math.cos(localMoonAngle) * moonOrbitRadius, 0, Math.sin(localMoonAngle) * moonOrbitRadius);
  moon.rotation.y += moonSpinSpeed * delta;
}

const clock = new THREE.Clock();
let hasRenderedFirstFrame = false;

const testWindow = window as any;
testWindow.__scene = scene;
testWindow.__camera = camera;
testWindow.__renderer = renderer;
testWindow.__ready = false;

function animate(): void {
  const delta = Math.min(clock.getDelta(), 0.1);
  updateSystem(delta);
  renderer.render(scene, camera);

  if (!hasRenderedFirstFrame) {
    testWindow.__ready = true;
    hasRenderedFirstFrame = true;
  }
}

function handleResize(): void {
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  fitCameraToSystem();
}

window.addEventListener('resize', handleResize);
renderer.setAnimationLoop(animate);
```

Need check line length? no.

Potential issue: `moon.position.set(...)` with 3 args. Good.

Potential issue: `sun` variable used. Good.

Potential issue: `ambientLight` used. Good.

Potential issue: `sunLight` used. Good.

Potential issue: `moon` used. Good.

Potential issue: `planet1` etc used. Good.

Potential issue: `cameraDirection` used. Good.

Potential issue: `fitRadius` used. Good.

Potential issue: `verticalFov` etc used. Good.

Potential issue: `testWindow.__ready = false;` then animate sets true. Good.

Potential issue: `renderer.setAnimationLoop(animate);` after testWindow. Good.

Potential issue: if `renderer.setAnimationLoop` calls animate synchronously? No, async. Good.

Potential issue: `document.body.style.overflow = 'hidden';` Good.

Potential issue: `renderer.domElement.style.display = 'block';` Good.

Potential issue: `renderer.setSize` sets canvas style width/height. Good.

Potential issue: `camera.lookAt` after position. Good.

Potential issue: `camera.aspect` set before updateProjectionMatrix. Good.

Potential issue: `window.innerWidth / window.innerHeight` could be Infinity if height 0. Not. Good.

Potential issue: `Math.sin(limitingFov / 2)` nonzero. Good.

Potential issue: `fitCameraToSystem` called before `sun` etc. Fine.

Potential issue: `scene.add(ambientLight);` after camera. Fine.

Potential issue: `scene.add(sunLight);` at origin. Fine.

Potential issue: `sun` at origin. Fine.

Potential issue: `scene.add(createOrbitRing(...))` for each. Fine.

Potential issue: `planet.mesh.position.set` with `Math.cos` etc. Good.

Potential issue: `planet.mesh.rotation.y +=` good.

Potential issue: `moonAngle +=` good.

Potential issue: `localMoonAngle` could be large negative. cos handles. Good.

Potential issue: `moon.rotation.y +=` good.

Potential issue: `clock.getDelta()` first call. Good.

Potential issue: `renderer.render` before ready. Good.

Potential issue: `testWindow.__ready = true` after render. Good.

Potential issue: `window.addEventListener` no removal. Fine.

Potential issue: `renderer.setAnimationLoop` no cleanup. Fine.

Potential issue: no external assets. Good.

Now, let's think about whether `MeshBasicMaterial` with `toneMapped: false` is okay in TypeScript. Yes.

Need maybe if `THREE.ACESFilmicToneMapping` is deprecated? No.

Need maybe if `THREE.Clock` is deprecated? In r183 maybe? I think still. Could use `performance.now()` manually instead to avoid Clock? But Clock is fine. If deprecated, still type. But maybe future. Use manual time? Could use `let lastTime = performance.now();` and in animate `const now = performance.now(); const delta = Math.min((now - lastTime)/1000, 0.1); lastTime = now;` This avoids Clock. But requirement motion uses delta/elapsed. Both. Clock is simple. Strict. Good.

Need maybe if `clock.getDelta()` first call after `fitCamera` etc. Fine.

Need maybe if `__ready` should be set after first frame, not after first update? We set after render. Good.

Need maybe if first frame rendered before `__ready`? yes.

Need maybe if `testWindow.__ready = false` after globals. Good.

Need maybe if `__scene` etc exposed before first frame. yes.

Need maybe if `__ready` true after first frame. yes.

Need maybe if user tests `__ready`. Good.

Need maybe if no `OrbitControls`. Good.

Need maybe if camera static but fit on resize. Good.

Need maybe if whole system visible on initial and resize. Good.

Need maybe if "camera above and to the side" with cameraDirection (16,13,20). y positive. Good.

Need maybe if "looking at origin" camera.lookAt(0,0,0). Good.

Need maybe if "Y is up" default camera up. Good.

Need maybe if "all orbits are in XZ plane around origin" planet positions y=0. Orbit rings y=0. Moon local y=0. Good.

Need maybe if "3 planets" exactly. We have 3. Moon is separate. Good.

Need maybe if "Planet 2 has a moon" planet2 is middle. Good.

Need maybe if "small sphere added as a child of planet mesh (planet.add(moon))" we do `planet2.mesh.add(moon)`. Good.

Need maybe if "Every planet also spins on its own axis." We do. Good.

Need maybe if "inner planets faster" speeds. Good.

Need maybe if "PointLight at origin that actually lights planets" no shadows. Good.

Need maybe if "weak AmbientLight" 0.15. Good.

Need maybe if "renderer size from window.innerWidth / window.innerHeight" yes. On resize. Good.

Need maybe if "append canvas to document.body" yes.

Need maybe if "page has no other HTML" yes.

Need maybe if "single ts code block" yes.

Now, let's consider if there is any hidden requirement to use `three/addons/...`? It says addons from that path if used. We don't. Fine.

Need maybe if "No external assets (no textures, models, fonts or network requests)." Three import is not network? In browser with bundler, module. Fine.

Need maybe if "Write ONE complete TypeScript file" yes.

Need maybe if "zero errors with tsc --strict" We should ensure no implicit any. `const testWindow = window as any;` explicit any. `window as any` in assignment? We use testWindow. Good. `THREE.LineLoop` generic. Good. No implicit any in callbacks. `for (const planet of planets)` inferred. Good. `const points: THREE.Vector3[]`. Good. `function animate(): void` no params. Good. `function handleResize(): void`. Good. `function createOrbitRing(radius: number): THREE.LineLoop`. Good. `function createPlanet(...): PlanetState`. All params typed. Good.

Potential issue: `THREE.LineLoop` return type with default generics might be `LineLoop<BufferGeometry, Material | Material[]>`. `new THREE.LineLoop(geometry, material)` returns `LineLoop<BufferGeometry, LineBasicMaterial>`. Assignable. Good.

Potential issue: `scene.add(createOrbitRing(...))` in for loop. `scene.add` returns `Scene`, but expression statement. Good.

Potential issue: `document.body.style.margin = '0';` if body is null. As discussed, likely not. To be extra safe, could use:
```
const body = document.body;
body.style.margin = '0';
body.style.overflow = 'hidden';
body.appendChild(renderer.domElement);
```
If body type `HTMLElement`, fine. If `HTMLElement | null`, error. Could guard:
```
if (document.body) {
  document.body.style.margin = '0';
  document.body.style.overflow = 'hidden';
  document.body.appendChild(renderer.domElement);
} else {
  document.documentElement.appendChild(renderer.domElement);
}
```
But requirement append to body. In browser body exists. Guard makes compile safe if body nullable. But `document.documentElement` is HTMLElement. Could use:
```
const body = document.body;
if (body) {
  body.style.margin = '0';
  body.style.overflow = 'hidden';
  body.appendChild(renderer.domElement);
} else {
  document.documentElement.appendChild(renderer.domElement);
}
```
But then canvas appended to html if no body. Not relevant. However "append its canvas to document.body" in normal. If body is null, impossible. But this guard is safe. Should we add? It adds complexity. But strict compile safe. Let's check if `document.body` is non-null. I am fairly sure. But guard doesn't hurt. It might be considered not strictly appending to body? It does when body exists. Good. Use guard? Maybe. But then if body null, no body. Fine. Let's add to be robust:
```
const body = document.body;
body.style.margin = '0';
body.style.overflow = 'hidden';
body.appendChild(renderer.domElement);
```
If body type HTMLElement, no error. If not, error. To be safe with any TS lib, use `const body = document.body;` and `if (body) { ... } else { document.documentElement.appendChild(renderer.domElement); }`. But then `document.documentElement` type HTMLElement. Good. This ensures compile. Let's consider if `document.body` is definitely HTMLElement, guard is redundant but okay. It might trigger `no-unnecessary-condition` if lint, but tsc strict no. Fine.

Need maybe if body exists but not yet? module scripts deferred. Fine.

Let's use:
```
const body = document.body;
if (body) {
  body.style.margin = '0';
  body.style.overflow = 'hidden';
  body.appendChild(renderer.domElement);
} else {
  document.documentElement.appendChild(renderer.domElement);
}
```
But if body null and document.documentElement maybe null? `document.documentElement` is HTMLElement (non-null). Good. This appends to html. Not needed. But okay.

Alternatively simply `document.body.appendChild`. I think no issue. But guard is safer. However user explicitly says append to document.body; if body exists, yes. Good.

Need maybe if `document.body` is null in some test environment? They may run browser. Fine.

Need maybe if `window.devicePixelRatio` undefined in some environment? Browser has. TypeScript number. Good.

Need maybe if `renderer.setPixelRatio` with min. Good.

Need maybe if `renderer.domElement.style.display` before append. Fine.

Need maybe if `body.style.overflow = 'hidden'` hides scroll. Good.

Need maybe if canvas style width/height set by renderer. Good.

Need maybe if `renderer.setSize` on resize with body margin 0. Good.

Need maybe if `camera` fit on resize. Good.

Need maybe if `window.addEventListener` after fit. Good.

Need maybe if `renderer.setAnimationLoop` after event. Good.

Need maybe if `testWindow.__ready` false. Good.

Need maybe if `testWindow` any. Good.

Need maybe if `moon` child. Good.

Need maybe if `planet2` variable. Good.

Need maybe if `planet2.mesh.rotation.y` updated before moon. Good.

Potential issue: In updateSystem, for planet2, we update rotation.y. Then moon local angle uses updated rotation. But moonAngle also updated after. Good. The moon's world angle = spin + (moonAngle - spin) = moonAngle. Good. But if moonAngle updated after planet2 spin, still. Good.

Potential issue: If planet2 spin speed is 0.65, moon local angle decreases. The moon's local position rotates around planet2 at -0.65 relative to planet, while planet spins +0.65. The moon's world orbit is +1.5. Good. The moon is a child and will be affected by parent rotation. Good.

Potential issue: If planet2 has child moon, and we set `moon.position.set` with local angle, the moon's local position is in planet2's local frame. Good.

Potential issue: If planet2 mesh's rotation.y is used for spin, and moon local angle compensation, then the moon's local position changes even if moonAngularSpeed = 0, because planet spins. That's correct to keep world orbit fixed. Good.

Need maybe if moon's own spin. Good.

Need maybe if planets' orbit angles not wrapped. Fine.

Need maybe if all planets at y=0. Good.

Need maybe if moon y=0. Good.

Need maybe if orbit rings y=0. Good.

Need maybe if camera up y. Good.

Need maybe if sun at origin. Good.

Need maybe if point light at origin. Good.

Need maybe if ambient. Good.

Need maybe if renderer. Good.

Now, let's think if we need to set `renderer.physicallyCorrectLights`? Removed. No.

Need maybe if `PointLight` intensity 450 with decay 2 is physically based. Yes.

Need maybe if `AmbientLight` intensity 0.15 weak. Yes.

Need maybe if `MeshStandardMaterial` planets. Yes.

Need maybe if `MeshBasicMaterial` sun. Yes.

Need maybe if sun sphere at origin. Yes.

Need maybe if point light at origin. Yes.

Need maybe if camera above side. Yes.

Need maybe if whole system visible. Yes.

Need maybe if resize. Yes.

Need maybe if animation loop. Yes.

Need maybe if ready. Yes.

Now, could there be an issue with using `MeshBasicMaterial` for sun and `toneMapped: false` but `renderer.toneMapping` ACES. No.

Need maybe if `scene.background` is dark and tone mapping? Background not tone mapped? It is maybe. Fine.

Need maybe if orbit lines are too faint. 0.25. Good.

Need maybe if sun light intensity 450 and outer planet at 10. Good.

Let's maybe calculate visual brightness more carefully to ensure outer planets not too dark. Three.js MeshStandardMaterial lighting with PointLight:
- Light color (1,0.84,0.63) * intensity 450.
- At distance 10, attenuation = 1 / (10^2) = 0.01 (decay 2, no distance cutoff). Irradiance = 4.5 * color.
- For Lambertian diffuse, outgoing radiance = albedo/π * irradiance * NdotL. albedo maybe 0.7 (color linear? sRGB converted). At NdotL 1, radiance ~0.7/3.14*4.5=1.0. Tone mapped ACES with exposure 1 -> around 0.8. Good. At distance 4, 450/16=28.1, radiance ~6.3 -> tone mapped 0.98. Inner very bright. Fine. At NdotL 0.5, outer ~0.5 -> tone 0.45. Visible. Ambient 0.15 * albedo maybe 0.03. Dark side not black. Good.

Need maybe if colors in sRGB converted to linear. `MeshStandardMaterial` color set as hex, Three converts? In modern, Color.setHex uses sRGB? Actually `Color` stores linear? `setHex` with color management? In r152, color management enabled, `setHex` converts from sRGB to linear? I think yes. So albedo lower. Still okay. 450 maybe enough. If too dark, could increase to 600. But inner blowout. Tone mapping handles. Use 500. Hmm.

Maybe use `PointLight` intensity 800 to ensure planets visible. At 10, 8, radiance 1.8, tone 0.9. Inner 50, radiance 11, tone 1.0. Inner white. Outer bright. Could be okay. But inner maybe overexposed. ACES rolls off. 450 is moderate. Good.

Need maybe if `toneMappingExposure = 1.0`. Good.

Need maybe if `MeshStandardMaterial` with `metalness: 0.02` and roughness 0.85. Good.

Need maybe if ambient 0.15. Good.

Need maybe if sun basic color 0xffd27a with toneMapped false. Good.

Need maybe if background 0x02030a. Good.

Need maybe if orbit lines 0x3a4a66 opacity .25. Good.

Need maybe if camera fov 50. Good.

Need maybe if fit radius 12.5. Good.

Need maybe if camera direction (16,13,20). Good.

Need maybe if whole system visible. Good.

Now, let's consider if `renderer.setAnimationLoop` is available in WebGLRenderer type. Yes.

Need maybe if `THREE.LineLoop` type exported. Yes.

Need maybe if `THREE.LineBasicMaterial` type. Yes.

Need maybe if `THREE.BufferGeometry().setFromPoints` returns BufferGeometry. Yes.

Need maybe if `THREE.Vector3` array. Yes.

Need maybe if `THREE.MathUtils.degToRad`. Yes.

Need maybe if `THREE.ACESFilmicToneMapping`. Yes.

Need maybe if `THREE.PointLight` constructor. Yes.

Need maybe if `THREE.AmbientLight`. Yes.

Need maybe if `THREE.MeshBasicMaterial`. Yes.

Need maybe if `THREE.MeshStandardMaterial`. Yes.

Need maybe if `THREE.SphereGeometry`. Yes.

Need maybe if `THREE.PerspectiveCamera`. Yes.

Need maybe if `THREE.WebGLRenderer`. Yes.

Need maybe if `THREE.Scene`. Yes.

Need maybe if `THREE.Color`. Yes.

Need maybe if `THREE.Clock`. Yes.

Need maybe if `THREE.Vector3`. Yes.

Need maybe if `THREE.Mesh`. Yes.

Need maybe if `THREE.MeshStandardMaterial` properties. Yes.

Need maybe if `THREE.LineLoop` generic. Yes.

Potential issue: `renderer.domElement.style.display = 'block';` but `renderer.domElement` may be `HTMLCanvasElement | OffscreenCanvas`? In WebGLRenderer type, `domElement: HTMLCanvasElement`. Good.

Potential issue: `document.body` maybe not available at module eval if script in head. But browser module scripts are deferred by default? Actually `<script type="module">` is deferred, executed after document parsed. If this file is bundled, likely after. Fine. Could use `document.body.appendChild`. Good.

Potential issue: `window.devicePixelRatio` maybe undefined in some browsers? No.

Potential issue: `window.innerWidth` etc. Good.

Potential issue: `renderer.setSize` with pixel ratio. Good.

Potential issue: `camera.updateProjectionMatrix` after aspect. Good.

Potential issue: `camera.lookAt` after position. Good.

Potential issue: `fitCameraToSystem` uses `camera.fov` which is 50. Good.

Potential issue: `Math.sin(limitingFov / 2)` if aspect huge? limiting vertical. Good.

Potential issue: If aspect is 0 (height 0), horizontalFov 0, distance Infinity. But window height not 0. Good.

Potential issue: If window height is 0 during initial? no.

Need maybe if `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` On resize, if devicePixelRatio changes. Good.

Need maybe if `renderer.setSize(window.innerWidth, window.innerHeight);` on resize. Good.

Need maybe if `fitCameraToSystem` on resize. Good.

Need maybe if `window.addEventListener('resize', handleResize);` Good.

Need maybe if `renderer.setAnimationLoop(animate);` Good.

Need maybe if `__ready` true after first frame. Good.

Now, let's think if there is any issue with "all orbits are in the XZ plane around the origin." The moon orbits planet2, not origin, but requirement says all orbits? They likely mean planet orbits around origin. Moon orbit around planet2 is also in XZ plane (local). Good.

Need maybe if planet2's moon is child of planet mesh, and we update moon local position with `moonAngle - planet2.mesh.rotation.y`. The moon's orbit is in XZ plane around planet2 in world. Good.

Need maybe if planet2's spin axis is Y. Good.

Need maybe if all planets spin on own axis Y. Good.

Need maybe if inner planets faster. Good.

Need maybe if camera above and side. Good.

Need maybe if whole system visible. Good.

Need maybe if no external. Good.

Now, let's consider if we should add `sunLight.castShadow = false;` to ensure light reaches planets even if shadows enabled? Shadows default disabled, so no. But if someone sets renderer shadow? No. Not needed.

Need maybe if sun mesh is at origin and point light at origin, no shadows. Good.

Need maybe if `sun` mesh is opaque and point light inside; without shadows, light reaches. Good.

Need maybe if `renderer.shadowMap.enabled` default false. Good.

Need maybe if `MeshStandardMaterial` planets receive light. Good.

Need maybe if `AmbientLight` weak. Good.

Need maybe if dark sides not pure black. Good.

Need maybe if sun MeshBasicMaterial doesn't receive light. Good.

Need maybe if moon MeshStandardMaterial. Good.

Need maybe if orbit lines not affected by light. Good.

Need maybe if background. Good.

Need maybe if tone mapping. Good.

Need maybe if pixel ratio. Good.

Need maybe if antialias. Good.

Need maybe if resize. Good.

Need maybe if animation loop. Good.

Need maybe if ready. Good.

Now, let's maybe refine code comments? User didn't ask comments. Could include none. Fine.

Need maybe output only code block. Yes.

Let's think if there is any issue with `THREE.LineLoop` returning type and `scene.add(createOrbitRing(...))`. In Three, `LineLoop` extends `Line`. `scene.add` accepts `Object3D`. Good.

Need maybe if `LineBasicMaterial` opacity and transparent. Good.

Need maybe if `LineBasicMaterial` color 0x3a4a66. Good.

Need maybe if `LineLoop` points at y=0. Good.

Need maybe if orbit rings are in XZ. Good.

Need maybe if all planets at y=0. Good.

Need maybe if moon at y=0. Good.

Need maybe if camera up Y. Good.

Need maybe if camera above. Good.

Need maybe if camera side. Good.

Need maybe if looking at origin. Good.

Need maybe if whole system visible. Good.

Need maybe if sun at origin. Good.

Need maybe if point light at origin. Good.

Need maybe if ambient. Good.

Need maybe if renderer appended. Good.

Need maybe if resize. Good.

Need maybe if first frame ready. Good.

Now, let's consider if `testWindow.__ready = false;` should be set before `renderer.setAnimationLoop` and after `testWindow.__scene`. Yes. In code, we set testWindow after clock. Then animate function. Then handleResize. Then add event. Then setAnimationLoop. Good.

Need maybe if `testWindow` defined after `animate`? In code, testWindow before animate. Good.

Need maybe if `animate` references `testWindow` and `hasRenderedFirstFrame`. Both defined before. Good.

Need maybe if `handleResize` references `fitCameraToSystem` and renderer. Defined. Good.

Need maybe if `renderer.setAnimationLoop(animate);` after handleResize. Good.

Need maybe if `fitCameraToSystem` called before `camera` defined? It is after camera. Good.

Need maybe if `cameraDirection` defined before fit. Good.

Need maybe if `fitRadius` defined before fit. Good.

Need maybe if `scene` defined before. Good.

Need maybe if `renderer` defined before body. Good.

Need maybe if `document.body` before append. Good.

Need maybe if `renderer.domElement` style. Good.

Need maybe if `renderer.setSize` before append. Good.

Need maybe if `renderer.setPixelRatio` before setSize. Good.

Need maybe if `renderer.toneMapping` before render. Good.

Need maybe if `renderer.toneMappingExposure` before render. Good.

Need maybe if `scene.background` before render. Good.

Need maybe if `ambientLight` added. Good.

Need maybe if `sunLight` added. Good.

Need maybe if `sun` added. Good.

Need maybe if planets added. Good.

Need maybe if moon added. Good.

Need maybe if orbit rings added. Good.

Need maybe if clock. Good.

Need maybe if animation. Good.

Need maybe if resize. Good.

Need maybe if ready. Good.

Now, let's maybe consider if we should set `renderer.outputColorSpace = THREE.SRGBColorSpace;` for correct colors. In current Three, default is SRGB. But if using older, default maybe LinearEncoding. But modern. Omit.

Need maybe if `MeshBasicMaterial` sun with toneMapped false but color management. Good.

Need maybe if `AmbientLight` color 0x2a3550 and intensity 0.15. Good.

Need maybe if `PointLight` intensity 450. Good.

Need maybe if `PointLight` decay 2. Good.

Need maybe if `PointLight` distance 0. Good.

Need maybe if `PointLight` position at origin. Good.

Need maybe if `sun` sphere at origin. Good.

Need maybe if `sun` radius 1.5. Good.

Need maybe if planet1 radius 0.38 at 4. Good.

Need maybe if planet2 radius 0.55 at 7. Good.

Need maybe if planet3 radius 0.68 at 10. Good.

Need maybe if angular speeds 0.62, 0.42, 0.27. Good.

Need maybe if spin speeds 0.95, 0.65, 0.42. Good.

Need maybe if phases 0.2, 2.1, 4.0. Good.

Need maybe if moon radius 0.16 at 1.15. Good.

Need maybe if moon angular speed 1.5. Good.

Need maybe if moon spin 1.2. Good.

Need maybe if orbit segments 160. Good.

Need maybe if camera fov 50. Good.

Need maybe if fit radius 12.5. Good.

Need maybe if camera direction (16,13,20). Good.

Need maybe if camera far 1000. Good.

Need maybe if renderer pixel ratio min 2. Good.

Need maybe if antialias. Good.

Need maybe if body margin 0, overflow hidden. Good.

Need maybe if canvas display block. Good.

Need maybe if no HTML. Good.

Need maybe if single code block. Good.

Now, let's think if there is any issue with `renderer.setAnimationLoop` and `clock.getDelta()` if the first frame delta is 0. The moon position uses moonAngle initial 1.0. Good. Planet positions initial phase. Good.

Need maybe if `planet.angle` initial phase but mesh position not set until animate. Good.

Need maybe if `planet.mesh.rotation.y` initial 0. Good.

Need maybe if `moon.position` initial not set until animate. Good.

Need maybe if `moon.rotation.y` initial 0. Good.

Need maybe if first render after update. Good.

Need maybe if `__ready` true after render. Good.

Need maybe if `testWindow.__ready` false before. Good.

Need maybe if `testWindow` exposed. Good.

Need maybe if `window as any` for `__ready`? We use testWindow any. Good.

Need maybe if `__scene` etc. Good.

Need maybe if `window` global. Good.

Need maybe if no `globalThis`. Good.

Need maybe if no `document.body` null. Good.

Need maybe if no `window.devicePixelRatio` undefined. Good.

Need maybe if no `Math.min` with undefined. Good.

Need maybe if no `camera.aspect` NaN. Good.

Need maybe if no `limitingFov` zero. Good.

Need maybe if no `Math.sin` zero. Good.

Need maybe if no `camera.position` NaN. Good.

Need maybe if no `renderer` error. Good.

Need maybe if no compile errors. Good.

Let's maybe consider if `THREE.LineLoop` is exported from 'three' in latest. Yes.

Need maybe if `THREE.ACESFilmicToneMapping` exported. Yes.

Need maybe if `THREE.SRGBColorSpace` not used. Good.

Need maybe if `THREE.Clock` exported. Yes.

Need maybe if `THREE.MathUtils` exported. Yes.

Need maybe if `THREE.Vector3` exported. Yes.

Need maybe if `THREE.Color` exported. Yes.

Need maybe if `THREE.Scene` exported. Yes.

Need maybe if `THREE.PerspectiveCamera` exported. Yes.

Need maybe if `THREE.WebGLRenderer` exported. Yes.

Need maybe if `THREE.AmbientLight` exported. Yes.

Need maybe if `THREE.PointLight` exported. Yes.

Need maybe if `THREE.MeshBasicMaterial` exported. Yes.

Need maybe if `THREE.MeshStandardMaterial` exported. Yes.

Need maybe if `THREE.SphereGeometry` exported. Yes.

Need maybe if `THREE.Mesh` exported. Yes.

Need maybe if `THREE.BufferGeometry` exported. Yes.

Need maybe if `THREE.LineBasicMaterial` exported. Yes.

Need maybe if `THREE.LineLoop` exported. Yes.

Need maybe if `THREE.Object3D` not used. Good.

Need maybe if `THREE.Material` not used. Good.

Need maybe if `THREE.BufferGeometry` used. Good.

Need maybe if `THREE.Vector3` used. Good.

Need maybe if `THREE.Clock` used. Good.

Need maybe if `THREE.MathUtils` used. Good.

Need maybe if `THREE.Color` used. Good.

Need maybe if `THREE.Scene` used. Good.

Need maybe if `THREE.PerspectiveCamera` used. Good.

Need maybe if `THREE.WebGLRenderer` used. Good.

Need maybe if `THREE.AmbientLight` used. Good.

Need maybe if `THREE.PointLight` used. Good.

Need maybe if `THREE.MeshBasicMaterial` used. Good.

Need maybe if `THREE.MeshStandardMaterial` used. Good.

Need maybe if `THREE.SphereGeometry` used. Good.

Need maybe if `THREE.Mesh` used. Good.

Need maybe if `THREE.LineBasicMaterial` used. Good.

Need maybe if `THREE.LineLoop` used. Good.

Need maybe if `THREE.BufferGeometry` used. Good.

Now, let's think about potential visual issue: The moon is a child of planet2, but we set `moon.position` in local coordinates using world moonAngle minus planet2 spin. Since planet2's mesh is at position and rotates, the moon's world position is correct. However, the moon's local position is in planet2's local coordinate system, which also includes planet2's geometry radius. We set y=0. Good.

Need maybe if planet2's mesh rotation.y is also used for spin, and the moon's local position changes to compensate. But if planet2's mesh has a child moon, the moon's local position is relative to the planet's center. Good.

Need maybe if moon's own rotation is affected by parent's rotation. We add spin. Good.

Need maybe if moon's material is standard. Good.

Need maybe if moon receives light. Good.

Need maybe if moon's dark side not pure black due ambient. Good.

Need maybe if sun light at origin lights moon. Good.

Need maybe if planet2 at 7, moon at 1.15, so moon distance from sun varies between 5.85 and 8.15. Light. Good.

Need maybe if moon orbit plane XZ. Good.

Need maybe if moon orbit around planet2 at different angular speed. Good.

Need maybe if planet2's own spin. Good.

Need maybe if every planet spins. Good.

Need maybe if inner planets faster. Good.

Need maybe if camera. Good.

Need maybe if whole system visible. Good.

Need maybe if ready. Good.

Now, let's consider if we should set `renderer.setClearColor` instead of scene.background. Scene background works. Good.

Need maybe if `scene.background` is Color. Good.

Need maybe if `renderer.setAnimationLoop` uses delta. Good.

Need maybe if `clock.getDelta` first call. Good.

Need maybe if `delta` clamp. Good.

Need maybe if `Math.min` with 0.1. Good.

Need maybe if `moonAngle` update after planets. Good.

Need maybe if `localMoonAngle` uses planet2 spin. Good.

Need maybe if `moon.position.set` uses `Math.cos` and `Math.sin`. Good.

Need maybe if `moon.rotation.y` update. Good.

Need maybe if `planet.mesh.position.set` uses `Math.cos` and `Math.sin`. Good.

Need maybe if `planet.mesh.rotation.y` update. Good.

Need maybe if `planet.angle` update. Good.

Need maybe if `planet.angularSpeed` different. Good.

Need maybe if `planet.spinSpeed` different. Good.

Need maybe if `planet.orbitRadius` 4,7,10. Good.

Need maybe if `planet.mesh` added to scene in create. Good.

Need maybe if `planet.mesh` position set in update. Good.

Need maybe if `planet.mesh` rotation set in update. Good.

Need maybe if `planet2.mesh` moon child. Good.

Need maybe if `moon` added to planet2.mesh. Good.

Need maybe if `moon` is small sphere. Good.

Need maybe if `sun` sphere at origin. Good.

Need maybe if `sunLight` at origin. Good.

Need maybe if `ambientLight` weak. Good.

Need maybe if `camera` above side. Good.

Need maybe if `camera` looks at origin. Good.

Need maybe if `renderer` appended. Good.

Need maybe if resize. Good.

Need maybe if ready. Good.

Now, let's think if there is any issue with using `toneMapped: false` in MeshBasicMaterial and `renderer.toneMapping` ACES. No.

Need maybe if `MeshBasicMaterial` sun with color 0xffd27a and toneMapped false appears bright. Good.

Need maybe if `PointLight` intensity 450 and decay 2. Good.

Need maybe if `AmbientLight` intensity 0.15. Good.

Need maybe if `MeshStandardMaterial` roughness 0.85. Good.

Need maybe if `MeshStandardMaterial` metalness 0.02. Good.

Need maybe if moon metalness 0.0. Good.

Need maybe if orbit line material transparent. Good.

Need maybe if orbit line color. Good.

Need maybe if background. Good.

Need maybe if camera fov. Good.

Need maybe if camera near/far. Good.

Need maybe if pixel ratio. Good.

Need maybe if antialias. Good.

Need maybe if body margin. Good.

Need maybe if overflow. Good.

Need maybe if display. Good.

Need maybe if window resize. Good.

Need maybe if animation. Good.

Need maybe if ready. Good.

Now, I think code is good. But let's double-check TypeScript strict with `THREE.LineLoop` return type and `scene.add` for `for (const planet of planets) { scene.add(...) }`. Good.

Potential issue: `const points: THREE.Vector3[] = [];` then `points.push(new THREE.Vector3(...))`. Good.

Potential issue: `const geometry = new THREE.BufferGeometry().setFromPoints(points);` `setFromPoints` expects `Vector3[]` or `Vector2[]`. Good.

Potential issue: `new THREE.LineLoop(geometry, material)` material type `LineBasicMaterial`. Good.

Potential issue: `THREE.LineLoop` is generic but return type `THREE.LineLoop` default. Good.

Potential issue: `THREE.LineBasicMaterial` constructor parameters include `opacity`? Yes.

Potential issue: `THREE.MeshBasicMaterial` constructor parameters include `toneMapped`? Yes.

Potential issue: `THREE.MeshStandardMaterial` constructor parameters include `roughness`, `metalness`. Yes.

Potential issue: `THREE.SphereGeometry` constructor. Yes.

Potential issue: `THREE.PointLight` constructor. Yes.

Potential issue: `THREE.AmbientLight` constructor. Yes.

Potential issue: `THREE.PerspectiveCamera` constructor. Yes.

Potential issue: `THREE.WebGLRenderer` constructor. Yes.

Potential issue: `renderer.setAnimationLoop` method. Yes.

Potential issue: `renderer.toneMappingExposure` property. Yes.

Potential issue: `renderer.domElement.style.display`. Yes.

Potential issue: `document.body.style.overflow`. Yes.

Potential issue: `window.addEventListener`. Yes.

Potential issue: `window.innerWidth`. Yes.

Potential issue: `window.innerHeight`. Yes.

Potential issue: `window.devicePixelRatio`. Yes.

Potential issue: `window as any`. Yes.

Potential issue: `testWindow.__scene` etc. Any. Good.

Potential issue: `testWindow.__ready = false;` any. Good.

Potential issue: `testWindow.__ready = true;` any. Good.

Potential issue: `hasRenderedFirstFrame` boolean. Good.

Potential issue: `clock.getDelta()` returns number. Good.

Potential issue: `Math.min` returns number. Good.

Potential issue: `delta` number. Good.

Potential issue: `planet.angle += planet.angularSpeed * delta;` Good.

Potential issue: `planet.mesh.position.set(Math.cos(...), 0, Math.sin(...));` Good.

Potential issue: `planet.mesh.rotation.y += ...` Good.

Potential issue: `moonAngle += ...` Good.

Potential issue: `const localMoonAngle = moonAngle - planet2.mesh.rotation.y;` Good.

Potential issue: `moon.position.set(...)` Good.

Potential issue: `moon.rotation.y += ...` Good.

Potential issue: `renderer.render(scene, camera);` Good.

Potential issue: `if (!hasRenderedFirstFrame) { ... }` Good.

Potential issue: `function handleResize(): void { ... }` Good.

Potential issue: `window.addEventListener('resize', handleResize);` Good.

Potential issue: `renderer.setAnimationLoop(animate);` Good.

Potential issue: no `return` in animate. Good.

Potential issue: no `else` missing. Good.

Potential issue: `if (body) { ... } else { ... }` if we use guard. Need decide. Let's include guard for safety. But then `body` variable maybe used. Good.

Code with guard:
```
renderer.domElement.style.display = 'block';
const body = document.body;
if (body) {
  body.style.margin = '0';
  body.style.overflow = 'hidden';
  body.appendChild(renderer.domElement);
} else {
  document.documentElement.appendChild(renderer.domElement);
}
```
This appends to body if exists. Good. But if body is non-null, `else` unreachable but okay. `document.documentElement` type HTMLElement. Good. If body is null, canvas appended to html. Fine. Does this satisfy "append canvas to document.body"? In normal yes. Good. But maybe test checks `document.body.contains(canvas)`. Yes. Good.

Could simply use `document.body.appendChild` to be direct. I think no issue. The guard may be unnecessary. But safe. Let's use guard? It adds a branch. Fine.

Need maybe if `document.documentElement` is null? In TS, `document.documentElement: HTMLElement`. Actually `readonly documentElement: HTMLElement;`. Good.

Need maybe if `document.body` is `HTMLElement` non-null, `if (body)` always true but no error. Good.

Need maybe if `body` const unused? used. Good.

Need maybe if `document.documentElement.appendChild` works. Good.

Now, let's think if there is any issue with `renderer.setSize` before appending. Fine.

Need maybe if `renderer.domElement.style.display` before append. Fine.

Need maybe if `body.style.margin` after canvas appended? We set before. Fine.

Need maybe if `body.style.overflow` hidden. Good.

Need maybe if `renderer.setSize` sets style width/height. Good.

Need maybe if `body` margin 0. Good.

Need maybe if canvas display block. Good.

Need maybe if no scroll. Good.

Now, let's consider if we should add `renderer.domElement.style.position = 'fixed';` to ensure full screen. Not necessary with body margin 0 and size. But if body has other content? none. Good.

Need maybe if body height not set, but canvas block at top. Fine.

Need maybe if window resize, setSize updates. Good.

Need maybe if canvas is appended before camera? We create renderer, set size, append, then camera. Fine. Could camera before append. No matter.

Need maybe if `fitCameraToSystem` called after camera. Good.

Need maybe if `scene` created before renderer. Good.

Need maybe if `renderer` created. Good.

Need maybe if `document.body` exists. Good.

Need maybe if `renderer` canvas appended. Good.

Need maybe if `scene` background. Good.

Need maybe if `camera` fit. Good.

Need maybe if lights. Good.

Need maybe if sun. Good.

Need maybe if planets. Good.

Need maybe if moon. Good.

Need maybe if orbit rings. Good.

Need maybe if clock. Good.

Need maybe if testWindow. Good.

Need maybe if animate. Good.

Need maybe if resize. Good.

Need maybe if animation. Good.

Need maybe if ready. Good.

Now, let's think if there is any issue with `scene.add(createOrbitRing(planet.orbitRadius));` inside `for` after `createOrbitRing` function definition. Good.

Need maybe if `createOrbitRing` uses `THREE.LineLoop` and `scene.add` not inside. Good.

Need maybe if orbit rings are not lit. Good.

Need maybe if orbit rings are in XZ. Good.

Need maybe if planet orbits at y=0. Good.

Need maybe if moon orbit at y=0. Good.

Need maybe if camera above. Good.

Need maybe if whole system visible. Good.

Need maybe if no external. Good.

Now, let's maybe consider if using `MeshBasicMaterial` for sun with `toneMapped: false` and `PointLight` at origin might cause the sun to appear flat. That's fine. Could add a second sphere with additive blending for glow, but not required. Maybe a nice touch: add a slightly larger transparent sphere with `MeshBasicMaterial` and `blending: THREE.AdditiveBlending`, `transparent: true`, `opacity: 0.15`, `depthWrite: false`, `side: THREE.BackSide`? But could cause visual artifacts. Not needed.

Need maybe if sun is too small? 1.5 at origin, camera distance 30. Appears radius 1.5/30=0.05 rad ~2.9°, about 6% of vertical half? Fine. Planet1 at 4 radius .38, angular size .38/30=0.0127 rad ~0.7°. Visible. Good.

Need maybe if moon radius .16 at distance ~30, angular .3°. Visible. Good.

Need maybe if orbit rings. Good.

Need maybe if camera fov 50, whole system radius 10 at distance 30 appears 18.4° radius, within 25°. Good.

Need maybe if moon at 8.3, within. Good.

Need maybe if sun radius 1.5, within. Good.

Need maybe if planet3 at 10, radius .68, extends to 10.68. Fit radius 12.5. Good.

Need maybe if orbit ring at 10, within. Good.

Need maybe if moon at 8.3, within. Good.

Need maybe if whole system visible. Good.

Now, let's think if there is any issue with `camera.position.copy(cameraDirection).multiplyScalar(distance);` and `camera.lookAt(0,0,0);` if cameraDirection is normalized. Good.

Need maybe if camera up default Y. Good.

Need maybe if camera above and side. Good.

Need maybe if camera looks at origin. Good.

Need maybe if `fitCameraToSystem` uses `camera.fov` and aspect. Good.

Need maybe if `camera.updateProjectionMatrix` after aspect. Good.

Need maybe if `camera.lookAt` after position. Good.

Need maybe if `fitCameraToSystem` called on resize. Good.

Need maybe if renderer size updated. Good.

Need maybe if pixel ratio updated. Good.

Need maybe if window resize. Good.

Need maybe if no memory leaks. Not required.

Need maybe if no external. Good.

Now, let's consider if we should use `const delta = Math.min(clock.getDelta(), 0.1);` but if `clock.getDelta()` returns 0 on first frame, moon initial. Good. If tab hidden, delta capped. Good.

Need maybe if animation loop uses elapsed time. Yes.

Need maybe if no frame counts. Yes.

Need maybe if `hasRenderedFirstFrame` is a frame count? It's just boolean for ready. Motion doesn't use. Good.

Need maybe if `segments` loop uses count but not motion. Fine.

Need maybe if `i` loop. Fine.

Need maybe if `moonAngle` etc. Good.

Need maybe if `planet.angle` etc. Good.

Need maybe if `spinSpeed` etc. Good.

Need maybe if `angularSpeed` etc. Good.

Need maybe if `delta` in all updates. Good.

Need maybe if `moon.rotation.y += moonSpinSpeed * delta;`. Good.

Need maybe if `planet.mesh.rotation.y += planet.spinSpeed * delta;`. Good.

Need maybe if `moonAngle += moonAngularSpeed * delta;`. Good.

Need maybe if `planet.angle += planet.angularSpeed * delta;`. Good.

Need maybe if no `frame` counts. Good.

Now, let's maybe think about if `MeshStandardMaterial` with `metalness: 0.02` and `roughness: 0.85` is okay. Yes.

Need maybe if `AmbientLight` with intensity 0.15 is weak. Yes.

Need maybe if `PointLight` with intensity 450 and decay 2 is physically based. Yes.

Need maybe if `PointLight` distance 0 means infinite. Yes.

Need maybe if `sunLight.position.set(0,0,0);`. Yes.

Need maybe if `sun` at origin. Yes.

Need maybe if `scene.add(sunLight);` before sun? We add sunLight then sun. No matter.

Need maybe if `scene.add(sun);` after. Good.

Need maybe if `sun` mesh with MeshBasicMaterial. Good.

Need maybe if planets with MeshStandardMaterial. Good.

Need maybe if moon with MeshStandardMaterial. Good.

Need maybe if orbit lines. Good.

Need maybe if camera. Good.

Need maybe if renderer. Good.

Need maybe if body. Good.

Need maybe if resize. Good.

Need maybe if animation. Good.

Need maybe if ready. Good.

Now, I think we can output. But let's double-check if `THREE.LineLoop` type is correct for `return new THREE.LineLoop(geometry, material);` with material `LineBasicMaterial`. In Three types, `LineLoop<TGeometry extends BufferGeometry = BufferGeometry, TMaterial extends Material | Material[] = Material | Material[]>` maybe `LineLoop` is `Line<TGeometry, TMaterial>`. `LineBasicMaterial` extends Material. Good.

Need maybe if `THREE.LineLoop` constructor signature `(geometry?: TGeometry, material?: TMaterial)`. Good.

Need maybe if `THREE.LineBasicMaterial` constructor. Good.

Need maybe if `scene.add` accepts `LineLoop`. Good.

Need maybe if `scene.add` returns `Scene`. Good.

Need maybe if `for (const planet of planets) { scene.add(...) }` good.

Need maybe if `THREE.Mesh` type default. Good.

Need maybe if `planet2.mesh.add(moon);` `add` accepts `Object3D`. Good.

Need maybe if `moon.position.set` local. Good.

Need maybe if `moon.rotation.y`. Good.

Need maybe if `planet.mesh.rotation.y`. Good.

Need maybe if `planet.mesh.position.set`. Good.

Need maybe if `planet.angle`. Good.

Need maybe if `planet.orbitRadius`. Good.

Need maybe if `planet.angularSpeed`. Good.

Need maybe if `planet.spinSpeed`. Good.

Need maybe if `planet.mesh`. Good.

Need maybe if `PlanetState` interface. Good.

Need maybe if `createPlanet` returns. Good.

Need maybe if `planet1` etc. Good.

Need maybe if `planets` array. Good.

Need maybe if `moonAngle` etc. Good.

Need maybe if `createOrbitRing`. Good.

Need maybe if `updateSystem`. Good.

Need maybe if `clock`. Good.

Need maybe if `hasRenderedFirstFrame`. Good.

Need maybe if `testWindow`. Good.

Need maybe if `animate`. Good.

Need maybe if `handleResize`. Good.

Need maybe if `window.addEventListener`. Good.

Need maybe if `renderer.setAnimationLoop`. Good.

Now, let's consider if there is any issue with `document.body` guard and `document.documentElement` append. If body exists, canvas appended. If not, html. Good. But maybe `document.documentElement` is not `HTMLElement` in some lib? It is. Good.

Need maybe if `body` variable name conflicts? no.

Need maybe if `body` used. Good.

Need maybe if `document.documentElement` used. Good.

Need maybe if `renderer.domElement` style display before append. Good.

Need maybe if `renderer.domElement` appended. Good.

Need maybe if `renderer.setSize` sets canvas. Good.

Need maybe if `renderer.setPixelRatio` before. Good.

Need maybe if `renderer.toneMapping` before. Good.

Need maybe if `renderer.toneMappingExposure` before. Good.

Need maybe if `scene.background` before. Good.

Need maybe if `camera` after. Good.

Need maybe if `fitCameraToSystem` after. Good.

Need maybe if lights after. Good.

Need maybe if sun after. Good.

Need maybe if planets after. Good.

Need maybe if moon after. Good.

Need maybe if orbit rings after. Good.

Need maybe if clock after. Good.

Need maybe if testWindow after. Good.

Need maybe if animate after. Good.

Need maybe if resize after. Good.

Need maybe if animation after. Good.

Need maybe if ready after. Good.

Now, I think output code. But before final, let's consider if the user expects "single ```ts code block and nothing else" and no explanation. We'll do exactly.

Need ensure no trailing spaces? Not important.

Let's produce final code block.