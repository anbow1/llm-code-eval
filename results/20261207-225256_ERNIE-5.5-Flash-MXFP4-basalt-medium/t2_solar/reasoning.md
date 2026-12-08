We need answer single ts code block nothing else. Need implement complete TypeScript file browser. Need strict tsc zero errors. Need import * as THREE from 'three'; addons not needed. Create renderer append canvas body. Size. Resize. setAnimationLoop. Motion delta elapsed. Expose scene camera renderer. Ready after first frame. No external assets.

Need think details. Mini solar system Y up, orbits XZ plane. Sun at origin MeshBasicMaterial sphere. PointLight at origin lighting planets physically based intensity/decay. Three recent physically correct lights default? PointLight intensity candela, decay 2. Need choose intensity enough. With distances 4,7,10, intensity maybe 500? At d 10 intensity /100 =5 lux? Standard material. Sun radius maybe 1.2. Planets at distances 4,7,10, radii .35,.55,.75 maybe. Need whole system visible. Camera above and side, looking at origin. Need maybe perspective camera position (14, 12, 18) or (16,14,20) with fov 45 and aspect. Whole system including moon radius orbit. We need ensure visible all viewport sizes? camera at (14, 12, 18), target 0. System extents ~11.5. FOV 45, distance ~26. enough vertical half at target ~10.8 maybe 11.5 fits borderline. Use (16,14,20), dist ~29, half height 12.0. width depending aspect. Need whole system visible. Could set camera at (15, 14, 18) distance 27.2 half height 11.3. Outer orbit radius 10 plus planet .65 =10.65, fits vertical-ish depending view orientation. Need top-down oblique. Could use (17,16,21) distance 31.4, half height 13.0. Better. Need near/far. Camera maybe fov 45. Renderer antialias, setPixelRatio min 2. Shadow? Not required. Could use no shadows. PointLight at origin, sun mesh basic will not light itself. planets standard.

Need spin each on own axis. Planet mesh rotation on local Y maybe axis tilted? "spins on its own axis" can set rotation.y += spinSpeed*delta. If planet orbits via pivot group rotation.y, then planet mesh local rotation y. Child moon added to planet mesh, so moon inherits planet spin if child of planet. Requirement says planet.add(moon), orbiting that planet. If moon child of spinning planet, moon orbit plane will spin with planet. Could be acceptable? They specifically require child of planet mesh. Need implement moon orbit around planet. Could create pivot? "small sphere added as a child of the planet mesh (planet.add(moon)), orbiting that planet." If moon is child of planet and planet rotates, moon's local position rotates with planet. This means moon orbit is tied to planet spin, but still orbits. Could counter-rotate? Need every planet spins and moon orbits. If moon child of planet, its local orbit will be affected by planet rotation. Could set moon pivot as child? But explicit planet.add(moon), not pivot? We can add moon directly to planet and update its local position each frame using moonAngle; since planet rotates, world orbit precesses with planet spin. That's still orbiting. Could perhaps set moon.rotation? Not needed. Need no external.

Need physically based light intensity/decay. PointLight(0xffffff, maybe 600, 0, 2) at origin. In three r155+ physically correct by default. Need know current three version likely latest. MeshStandardMaterial. Intensity units candela. At distance 10 illuminance 6 lux if 600. Renderer toneMapping maybe ACESFilmic, exposure 1.2. Standard material with color. At d4 37.5 lux, d7 12.2, d10 6. Might be bright inner. Could choose intensity 350. At d4=21.9, d7=7.1, d10=3.5. Ambient 0.15. With ACES exposure 1.1. Fine. Need "actually lights planets". Use PointLight(0xfff2d0, 500, 0, 2). Physically correct decay 2. Maybe set renderer.toneMapping = THREE.ACESFilmicToneMapping; toneMappingExposure=1.1; outputColorSpace = SRGBColorSpace default. Need no issue.

Need maybe add stars? No external assets. Could add Points with BufferGeometry random positions, but not required. Mini solar system. Could add orbit rings using LineLoop with BufferGeometry, material. Orbits XZ plane. This helps visual. Use LineBasicMaterial transparent opacity .25. Need all orbits XZ plane around origin. Planet positions computed x = cos(angle)*distance, z = sin(angle)*distance, y=0. Orbits group? Use line loop points. For planet 2 moon orbit maybe ring? Not necessary but could. Need no external.

Need handle resize. renderer.setSize(window.innerWidth, window.innerHeight); camera.aspect; updateProjectionMatrix.

Need setAnimationLoop. Use clock? THREE.Clock. getDelta. Motion delta. Need first frame ready after render. In animate: const delta = Math.min(clock.getDelta(), 0.05) maybe. update. renderer.render. if !ready set true. Since setAnimationLoop callback first frame. Need expose before? Set window props after creation. Could set before loop. __ready false initial? Requirement after first frame set true. We can set (window as any).__ready = false; then after first render true. Fine.

Need compile strict. Type issues with window any okay. Need no unused? noUnused not necessarily but strict doesn't include noUnused. Could avoid unused.

Need all code in single ts. Need perhaps import * as THREE. No addons. DOM types available? tsconfig likely DOM. Use document.body.appendChild(renderer.domElement). Fine.

Need create scene, camera, renderer. Camera above side. Use PerspectiveCamera(45, aspect, 0.1, 200). position.set(16, 15, 20); lookAt(0,0,0). Whole system visible. Maybe adjust camera based on aspect? Requirement whole system visible. At narrow aspect, horizontal FOV smaller. Need ensure whole system visible for typical. Could implement responsive camera distance based on aspect? Camera above and side, whole system visible. Could set camera position based on aspect maybe. But resize only aspect. If portrait, horizontal FOV narrow and system may crop. Could adjust camera distance on resize based on aspect. Need not overcomplicate. But "whole system visible" should be robust. We can compute camera distance to fit bounding sphere radius ~11.5. For perspective, vertical fov 45, horizontal fov = 2 atan(tan(v/2)*aspect). Need distance = radius / sin(min(vFov,hFov)/2) maybe plus. Set camera direction normalized (0.55,0.5,0.67) and distance based on aspect. But camera above side looking origin. Could create function updateCameraForAspect. On init and resize. Need maybe not change user? no controls. Use bounding radius 12.0. For aspect >=1 vertical limiting: distance = 12 / sin(22.5°)=31.36. For portrait aspect .5 horizontal half fov atan(tan22.5*.5)=11.7°, distance=12/sin11.7=59.2. That's far but whole visible. Could use radius 11.5. Camera direction normalized (0.55, 0.48, 0.68). position = dir*distance. But "above and to side" yes. Need near/far adjust far 300. Good. But if aspect changes, camera distance changes. Fine. But if window aspect extremely wide, vertical limiting. Use bounding sphere radius 12.5. This ensures. However at distance 31, with fov 45, vertical half at target = 12.9, sphere 12.5 fits. Good.

Need maybe include moon orbit radius 1.2 around planet2. Outer extent planet2 orbit 7 + moon orbit 1.2 + moon radius .18 =8.38, less than outer 10.75. Bounding 11.5 enough. Use 12.0.

Need orbits line loops. For each planet distance. Use 128 segments. Orbits XZ plane y=0. Maybe line opacity. Use LineBasicMaterial color 0x334455 transparent opacity 0.35. Since no lights needed. Need maybe line not affected. Fine.

Need sun sphere MeshBasicMaterial color 0xffcc33. Maybe add glow? No external. Could add sprite? no texture. Could add larger transparent sphere with MeshBasicMaterial transparent opacity .1? But might obscure. Not needed.

Need planet materials colors. MeshStandardMaterial({color, roughness:0.75, metalness:0.05}). Maybe emissive slight? no, dark side ambient. Add ambient 0x404060 intensity 0.35? Weak. With physically correct, ambient intensity 0.25. Need dark sides not pure black. Use AmbientLight(0x8899bb, 0.35). In three, ambient intensity maybe 0.35. Good.

Need point light intensity. Let's calculate with ACES. PointLight intensity 800, decay 2. At d4 50, d7 16.3, d10 8. With standard material and exposure 1.0 maybe inner bright. Could use 450. At d4 28, d7 9.2, d10 4.5. ACES maps. Fine. Use 600. Need physically based. `new THREE.PointLight(0xfff1d0, 650, 0, 2);` distance 0 infinite, decay 2. In recent three, physically correct always. Good.

Need maybe renderer.useLegacyLights? Removed. Don't set.

Need animate:
const clock = new THREE.Clock();
let elapsed = 0;
const planets: {mesh: THREE.Mesh; orbitRadius:number; angularSpeed:number; spinSpeed:number; angle:number}[] = [];
Maybe use array of objects. For moon: {mesh, orbitRadius, angularSpeed, angle}. Need planet2 reference. Could store.

At each frame:
const delta = Math.min(clock.getDelta(), 0.1);
elapsed += delta;
for p of planets:
 p.angle += p.angularSpeed * delta;
 p.mesh.position.set(Math.cos(p.angle)*p.orbitRadius, 0, Math.sin(p.angle)*p.orbitRadius);
 p.mesh.rotation.y += p.spinSpeed * delta;
 // maybe tilt? If rotation.x fixed? "spins on own axis" If set rotation.y only, axis Y. Could set mesh.rotation.z = tilt? But then rotation.y local? Euler order. Simpler no tilt. But own axis Y. Fine.
moon.angle += moon.angularSpeed*delta;
moon.mesh.position.set(cos*moon.orbitRadius, 0, sin*moon.orbitRadius); // child of planet. Since planet rotates, local orbit rotates. Good.
Maybe moon should orbit in XZ plane around planet? Requirement all orbits XZ plane around origin for planets. Moon orbit around planet maybe also XZ local. Good.

Need "Planet 2 has a moon: a small sphere added as a child of the planet mesh (planet.add(moon)), orbiting that planet." If moon is child of planet mesh, its local position y maybe 0. It will be at planet's surface? orbit radius 1.1. Planet radius .55. Fine. But because planet mesh rotates, moon's local position rotates. It still orbits. Could perhaps set moon's position each frame based on moonAngle minus planet spin? But moon is child, world position = planet position + planet quaternion * local. If we want moon world orbit independent of planet spin, set local position = inverse planet quaternion * desired world offset. But then moon's local position changes; still child. Could do that to make moon orbit stable in world XZ plane while planet spins. But requirement only says moon added as child and orbiting. Simpler local. But if planet spins fast, moon whips around. Could be visually weird. We can choose planet2 spin slow (0.25 rad/s) and moon angular speed 1.2. Moon local orbit plus planet spin. Fine. Or implement moon as child of planet but counter-rotate local position to maintain world orbit? Need think.

If moon is child of planet mesh, and planet rotates around Y, any local XZ vector rotates. To have moon orbit around planet in world XZ plane at angular speed moonSpeed, we can compute desired world offset angle = moon.angle. The planet's world rotation y = planet.mesh.rotation.y (assuming no parent rotation? Planet mesh is scene child, yes). Local offset angle = moon.angle - planet.mesh.rotation.y. Set moon.position x=cos(localAngle)*r, z=sin(localAngle)*r. Then world angle = local + planet rotation = moon.angle. This makes moon orbit stable world. But moon is still child. This is more correct. However if planet mesh has rotation order and only y, fine. Could do. But if planet2 is child of scene. Yes. This also means moon local position changes due to planet spin. Good. But requirement "moon added as child of planet mesh" satisfied. Need maybe moon's own rotation? not needed. Could set moon.rotation.y += ...? no.

But "Every planet also spins on its own axis." If moon child of planet, moon inherits spin but its position adjusted. Fine.

Need maybe planet orbit via direct position, not pivot. Orbits XZ. Good.

Need maybe use `planet2.add(moon);` exactly. We'll do.

Need create planet data. Could define interface:
interface PlanetData {
  mesh: THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>;
  orbitRadius: number;
  angularSpeed: number;
  spinSpeed: number;
  angle: number;
}
But strict generic maybe. Simpler `mesh: THREE.Mesh`. Access material not needed. Use `THREE.Mesh` okay. For moon `THREE.Mesh`. Need no type errors.

Need maybe create sphere geometry shared? Each planet different radius, can use new SphereGeometry(radius, 32, 24). Fine. Sun geometry. Moon.

Need maybe set `mesh.rotation.y = initial`? no.

Need initial positions before first render. Set angle initial values and positions. Could call update? In animate first frame updates. But before first render, positions set in animate. Fine. But maybe initial angle. Need set positions initially to avoid at origin first? animate before render. Good.

Need camera fit function. Let's design:
const camera = new THREE.PerspectiveCamera(45, window.innerWidth/window.innerHeight, 0.1, 500);
const cameraDirection = new THREE.Vector3(0.55, 0.48, 0.68).normalize();
function updateCamera() {
 const aspect = window.innerWidth / window.innerHeight;
 camera.aspect = aspect;
 const vFov = THREE.MathUtils.degToRad(camera.fov);
 const hFov = 2 * Math.atan(Math.tan(vFov/2) * aspect);
 const limitingFov = Math.min(vFov, hFov);
 const radius = 12.0;
 const distance = radius / Math.sin(limitingFov/2);
 camera.position.copy(cameraDirection).multiplyScalar(distance);
 camera.lookAt(0,0,0);
 camera.updateProjectionMatrix();
}
Need camera above and side. Direction y .48, x .55, z .68. Good. At aspect 16/9, hFov > vFov, distance 31.4. At portrait .5, distance ~59. Good. far 500. Whole system visible. But if aspect extremely small, distance huge maybe > far? far 500, radius 12 / sin(??). For aspect 0.1, hFov ~5.7°, distance 241, within 500. Fine. Could set far 1000. Use 1000.

Need renderer:
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace; // default but okay.
document.body.appendChild(renderer.domElement);
Maybe set canvas style display block? Not necessary but can. `renderer.domElement.style.display = 'block';` no issue. Body margin? Page no HTML, default body margin 8 causing canvas not full? Renderer size window inner, canvas appended, body margin may cause scroll but canvas still size. Could set document.body.style.margin = '0'; document.body.style.overflow = 'hidden'; maybe. Not prohibited. Do it. Need no other HTML. Fine.

Need scene background color maybe 0x05060a. Add fog? no.

Need stars? Could add random points. But no external. It might enhance. But requirement only. Could add starfield with BufferGeometry positions random in sphere. But not necessary. Might complicate. We can add subtle stars. But no need. Simpler.

Need orbit rings. Use `createOrbit(radius, color?)`. For each planet. Use BufferGeometry setFromPoints. Need line loop. `const points: THREE.Vector3[] = []; for (let i=0; i<=128; i++) { const a = i/128*Math.PI*2; points.push(new THREE.Vector3(Math.cos(a)*radius, 0, Math.sin(a)*radius)); }` If i<=128 and LineLoop, duplicate first at end maybe okay. Use i<128. `new THREE.LineLoop(geometry, material)`. Add scene. For moon orbit maybe not because child of planet and would rotate? Could add a ring as child of planet? But planet spins, ring rotates but circle invariant. Could add moon orbit ring as child of planet? But not required. Maybe add a small ring around planet2 as child? But if child of planet, it spins with planet but circle no visual difference. Could add. But "all orbits are in XZ plane around origin" refers planets. Moon orbit around planet. Fine.

Need maybe use `THREE.MathUtils.degToRad`? no.

Need light. `const sunLight = new THREE.PointLight(0xfff2cc, 650, 0, 2); sunLight.position.set(0,0,0); scene.add(sunLight);` In three, PointLight constructor signature (color?, intensity?, distance?, decay?). Good. `decay=2`. Physically based. Maybe `sunLight.castShadow = false` default. No shadows. Fine.

Need sun mesh. `new THREE.Mesh(new THREE.SphereGeometry(1.15, 48, 32), new THREE.MeshBasicMaterial({ color: 0xffcc44 }))`. Add. Maybe `sunMesh.name = 'Sun'`. Not needed.

Need planets:
const planetConfigs = [
 { radius:0.32, distance:4, color:0x9b6bff, angularSpeed:0.9, spinSpeed:1.2, angle:0.4 },
 { radius:0.5, distance:7, color:0x4fa3ff, angularSpeed:0.55, spinSpeed:0.7, angle:2.1 },
 { radius:0.68, distance:10, color:0xff8a5b, angularSpeed:0.32, spinSpeed:0.45, angle:4.0 },
];
Need inner faster: 0.9 > .55 > .32. Good. Maybe angular speed rad/s. Fine.

Create:
const planets: PlanetData[] = [];
let planet2: THREE.Mesh | null = null;
planetConfigs.forEach((cfg, index) => {
 const mesh = new THREE.Mesh(new THREE.SphereGeometry(cfg.radius, 32, 24), new THREE.MeshStandardMaterial({ color: cfg.color, roughness: 0.8, metalness: 0.05 }));
 mesh.position.set(Math.cos(cfg.angle)*cfg.distance, 0, Math.sin(cfg.angle)*cfg.distance);
 scene.add(mesh);
 const data = { mesh, orbitRadius: cfg.distance, angularSpeed: cfg.angularSpeed, spinSpeed: cfg.spinSpeed, angle: cfg.angle };
 planets.push(data);
 if (index === 1) planet2 = mesh;
});
Need TypeScript: planet2 inferred `THREE.Mesh | null`; after forEach, TS may not narrow? We can use `let planet2: THREE.Mesh | undefined;` and later if (planet2) { ... }. But planet2 assigned inside callback; TS control flow maybe sees as possibly undefined. Use if (planet2) add moon. Fine. But if strict, `planet2` type `THREE.Mesh | undefined`. Good.

Moon:
const moon = new THREE.Mesh(new THREE.SphereGeometry(0.16, 24, 16), new THREE.MeshStandardMaterial({ color: 0xdddddd, roughness: 0.9, metalness: 0.0 }));
moon.position.set(1.1, 0, 0);
if (planet2) { planet2.add(moon); } else { scene.add(moon); } // fallback but planet2 always. Need moon orbit data. `const moonOrbit = { mesh: moon, orbitRadius: 1.15, angularSpeed: 1.4, angle: 0.0, parentPlanet: planet2 };` But if planet2 possibly undefined, type. Could create moon after if. Better:
let planet2: THREE.Mesh | null = null;
...
if (planet2 !== null) { planet2.add(moon); } else { scene.add(moon); } // but no.
Need moon update uses parent planet rotation. If planet2 null, no. But guaranteed. Could avoid nullable by create planet2 separately? We can create planets in explicit code, easier and type safe. Let's do explicit to avoid complexity.

Create sun, lights, orbits. Create planet1, planet2, planet3 explicitly. Add. Then moon child of planet2. Data array. This is clear.

Pseudo:
const planet1 = new THREE.Mesh(...); ...
scene.add(planet1, planet2, planet3); // Object3D.add accepts multiple? yes `scene.add(planet1, planet2, planet3);` Type okay.
const planets = [
 { mesh: planet1, orbitRadius:4, angularSpeed:0.9, spinSpeed:1.1, angle:0.3 },
 ...
];
const moon = new THREE.Mesh(...);
planet2.add(moon);
const moonOrbitRadius = 1.15;
let moonAngle = 0;
Need initial moon position maybe set (1.15,0,0). In animate update.

Need update moon local angle relative to planet2 rotation. Since planet2 mesh rotation.y changes. We can compute:
moonAngle += 1.5 * delta;
const localMoonAngle = moonAngle - planet2.rotation.y;
moon.position.set(Math.cos(localMoonAngle)*moonOrbitRadius, 0, Math.sin(localMoonAngle)*moonOrbitRadius);
But planet2 rotation.y may grow unbounded. Fine. However planet2's rotation.y is local. Since planet2 is scene child, world y rotation equals rotation.y. Good. If planet2 has no other rotations. We only set rotation.y. Good. This keeps moon world orbit angle = moonAngle. But note moon is child of planet2, and planet2's position changes. Good.

Need planet spin: `p.mesh.rotation.y += p.spinSpeed * delta;` For planet2, moon local position uses updated rotation. Good.

Need maybe planet axial tilt? If we set rotation.z fixed, then world rotation not just y. Avoid.

Need orbit rings. Add for each distance. Could create function:
function addOrbit(radius: number, color: number, opacity: number): void {
 const segments = 160;
 const positions = new Float32Array(segments * 3);
 for (let i=0; i<segments; i++) { const a = (i/segments)*Math.PI*2; positions[i*3] = Math.cos(a)*radius; positions[i*3+1]=0; positions[i*3+2]=Math.sin(a)*radius; }
 const geometry = new THREE.BufferGeometry();
 geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
 const material = new THREE.LineBasicMaterial({ color, transparent: true, opacity });
 const orbit = new THREE.LineLoop(geometry, material);
 scene.add(orbit);
}
Need no external. Good.

Need maybe moon orbit ring as child of planet2? If add ring to planet2, it will spin but circle invariant. But ring's plane XZ local, planet2 rotates around Y so same. Could add:
const moonOrbitRing = create... but function adds to scene. Could create separate. Not necessary.

Need maybe add a subtle glow around sun using `THREE.Mesh` with `MeshBasicMaterial({color:0xffaa22, transparent:true, opacity:0.15, side:THREE.BackSide})` sphere radius 1.5. But transparent sphere may render weird. Not needed.

Need renderer setAnimationLoop. Use `renderer.setAnimationLoop(animate);` where animate defined. Need first frame ready. `let firstFrame = true;` In animate after render:
if (!hasRendered) { (window as any).__ready = true; hasRendered = true; }
But requirement after first frame rendered set true. Good. Set false before loop. Use `let hasRendered = false;`.

Need clock delta. `const clock = new THREE.Clock();` In animate:
const delta = Math.min(clock.getDelta(), 0.1);
...
renderer.render(scene, camera);
if (!hasRendered) { ... }
Need if tab inactive delta huge clamp. Good.

Need maybe use elapsed? Not necessary, delta enough. Requirement motion must use delta/elapsed, not frame counts. We use delta. Good.

Need resize event:
window.addEventListener('resize', () => {
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  updateCamera();
});
Need updateCamera uses window inner. Good.

Need maybe handle `window.innerWidth` zero? no.

Need expose:
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
Could also __ready false. Fine.

Need compile strict. Check types:
- `new THREE.WebGLRenderer({ antialias: true })` okay.
- `renderer.outputColorSpace = THREE.SRGBColorSpace;` property exists in recent three. If older? likely. Could omit to avoid version. But current. `THREE.SRGBColorSpace` exists r152+. Fine.
- `renderer.toneMapping = THREE.ACESFilmicToneMapping;` exists.
- `new THREE.PointLight(0xfff2cc, 650, 0, 2)` okay.
- `new THREE.MeshStandardMaterial({ color: cfg.color, roughness: 0.8, metalness: 0.05 })` okay.
- `scene.add(planet1, planet2, planet3);` Object3D.add(...object: Object3D[]): this; okay.
- `planet2.add(moon);` okay.
- `const planets: PlanetData[]` interface. Need define interface with mesh: THREE.Mesh; etc. `THREE.Mesh` generic defaults? `Mesh<BufferGeometry, Material | Material[]>` maybe. Fine.
- `moon.position.set` okay.
- `planet2.rotation.y` okay.
- `camera.position.copy(cameraDirection).multiplyScalar(distance);` cameraDirection is Vector3. okay.
- `camera.lookAt(0, 0, 0);` overload okay.
- `renderer.setAnimationLoop(animate);` animate signature `() => void` accepted? setAnimationLoop(callback: XRFrameRequestCallback | null) maybe callback receives time, frame. A function with no args is assignable? In TS, function with fewer params assignable to one with more. yes.
- `window.addEventListener('resize', onResize);` okay.
- `document.body.style.margin = '0';` okay.
- `renderer.domElement.style.display = 'block';` okay.

Need maybe no `THREE.Clock` deprecation? no.

Potential issue: `MeshBasicMaterial` sun with tone mapping? MeshBasicMaterial toneMapped default true, color may be tone mapped. Fine. Could set `toneMapped: false` for sun to bright. Not necessary. But if tone mapping, sun color. Fine.

Need "PointLight at origin that actually lights planets (mind physically based light intensity/decay)." We set decay 2 and intensity 650. Good. Maybe ambient 0.25. Need maybe physically based light intensity with `renderer.useLegacyLights = false` not needed. In three r155, `useLegacyLights` default false. In r165 removed. Fine.

Need maybe planets at y=0. Orbits XZ. Good.

Need camera whole system visible. Our fit uses bounding sphere 12.0. But camera direction and lookAt origin. The bounding sphere radius 12 includes all. For perspective, distance = radius / sin(limitingFov/2) ensures sphere fits in frustum if camera looks at center. Yes. But near/far: near 0.1 far 1000. Good. At aspect 16/9 distance 31.4. Camera y = 0.48/1.0? Direction normalized: (0.55,0.48,0.68) length sqrt(.3025+.2304+.4624)=sqrt(.9953)=.9976, normalized ~(.551,.481,.682). y=15.1, x=17.3, z=21.4. Above and side. Good. At portrait distance 59, y=28.4, x=32.5, z=40.2. Fine.

Need maybe orbit line material affected by tone mapping? LineBasicMaterial toneMapped default true. Fine.

Need maybe stars? Not required. Could add a few points to make space. But no external. Might be nice. But not necessary and could complicate. Keep minimal.

Need final answer only code block. No explanation. Ensure code block labeled ts. Single code block. Good.

Let's craft code carefully.

Potential issue with `const planetData: PlanetData[]` and interface. Use `interface PlanetData { mesh: THREE.Mesh; orbitRadius: number; angularSpeed: number; spinSpeed: number; angle: number; }`. `THREE.Mesh` default generic okay. `planet1` type `THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>` assignable to `THREE.Mesh`? In TS, generic default `Mesh<BufferGeometry, Material | Material[]>`. Is `Mesh<SphereGeometry, MeshStandardMaterial>` assignable to `Mesh<BufferGeometry, Material | Material[]>`? Need check variance. `Mesh` has geometry property `BufferGeometry` and material `Material | Material[]`. SphereGeometry extends BufferGeometry, MeshStandardMaterial extends Material. Should be assignable. But `Mesh` generic maybe invariant due methods? Usually okay. To avoid any issue, type `mesh: THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>`? All planets same. But moon different. For planets all standard. Use `THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>`. Then planet1 inferred exact. Good. But `planet2.rotation` etc. Fine. Or just `THREE.Object3D`? Need position/rotation. Mesh. Use `THREE.Mesh` likely fine. To be safe, define `mesh: THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>`. But `new THREE.Mesh(new THREE.SphereGeometry(...), new THREE.MeshStandardMaterial(...))` inferred `Mesh<SphereGeometry, MeshStandardMaterial>`. Good.

Moon type not in data. Fine.

Need create orbit function before use. Function declaration hoisted. Good.

Need maybe set `renderer.domElement.setAttribute('aria-label', 'Mini solar system')`? no.

Need maybe `document.body.appendChild(renderer.domElement);` after style. Good.

Need maybe set `scene.background = new THREE.Color(0x03040a);` okay.

Need maybe add `const ambient = new THREE.AmbientLight(0x8899bb, 0.35);` In three physically correct, ambient intensity 0.35. Good.

Need maybe sun point light intensity 650. At d10 6.5. Standard material. Fine.

Need maybe add `sunLight.decay = 2;` constructor. Good.

Need maybe `sunLight.distance = 0;` constructor. Good.

Need maybe `sunLight.position.set(0,0,0);` default. Add.

Need maybe sun mesh at origin. Good.

Need maybe use `const sun = new THREE.Mesh(...); sun.name = 'Sun'; scene.add(sun);` no.

Need maybe planet names. no.

Need maybe add orbit rings after planets? order irrelevant. Add before/after. Fine.

Need maybe line opacity. Use 0x2a3b55 opacity .45. Good.

Need maybe create orbit for moon? Could add as child of planet2:
`const moonOrbit = new THREE.LineLoop(... radius 1.15 ...); planet2.add(moonOrbit);` But if child of planet2, it inherits spin. Circle invariant. It might be nice. But requirement only moon. Could add. But if moon local position adjusted to world orbit, ring child rotates but circle same. Fine. But no need.

Need maybe moon is small sphere added as child. We do.

Need update:
function animate(): void {
 const delta = Math.min(clock.getDelta(), 0.1);
 for (const p of planets) {
   p.angle += p.angularSpeed * delta;
   p.mesh.position.set(Math.cos(p.angle) * p.orbitRadius, 0, Math.sin(p.angle) * p.orbitRadius);
   p.mesh.rotation.y += p.spinSpeed * delta;
 }
 moonAngle += moonAngularSpeed * delta;
 const moonLocalAngle = moonAngle - planet2.rotation.y;
 moon.position.set(Math.cos(moonLocalAngle) * moonOrbitRadius, 0, Math.sin(moonLocalAngle) * moonOrbitRadius);
 renderer.render(scene, camera);
 if (!hasRendered) { hasRendered = true; (window as any).__ready = true; }
}
Need `moonAngle` let. `moonAngularSpeed` const. Good.

Potential issue: planet2.rotation.y grows, moon local angle subtract. Fine. But if planet2 rotates, moon's local position changes. Good.

Need initial positions. We can set initial positions in creation:
planet1.position.set(Math.cos(0.3)*4, 0, Math.sin(0.3)*4); etc. Or animate first frame. But before first render, animate updates. Good. But if first frame delta maybe 0? Clock getDelta first call returns time since clock start? Clock autoStart true, first getDelta starts and returns 0. So positions set based on initial angle. Good. Moon position set based on moonAngle 0 and planet2.rotation.y 0 -> (1.15,0,0). Good.

Need maybe `const clock = new THREE.Clock();` before animate. Good.

Need maybe `renderer.setAnimationLoop(animate);` after exposing. Good.

Need maybe `window.__ready` false before. Set `(window as any).__ready = false;` before loop. Good.

Need maybe if WebGL not available? no.

Need maybe no external assets. Good.

Need final code only. Let's ensure no comments? Comments okay. Single code block. Good.

Let's produce.