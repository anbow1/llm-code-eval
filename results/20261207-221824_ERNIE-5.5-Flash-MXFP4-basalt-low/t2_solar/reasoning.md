We need answer single ts code block only. Need build complete TypeScript file strict compiles. Need consider imports three/addons maybe none needed. Create renderer append body. Scene camera renderer exposed. Animation loop delta elapsed. Ready after first frame. Mini solar system requirements. Need ensure PointLight physically correct intensity/decay. Three current physically correct default? In r155+ useLegacyLights removed? PointLight intensity candela, decay 2. Need choose high intensity e.g. 800 or 1200 at distances 4-10. Illuminance intensity/d^2: 800/16=50, /100=8. Standard material with tone mapping maybe. Renderer toneMapping ACES, exposure 1. Could set point intensity 1000, distance 0 decay 2. Ambient weak 0.15. Sun MeshBasicMaterial color. Planets standard with colors. Orbits XZ plane. Camera above side (12,14,18?) look origin whole visible. Distances 4,7,10 plus radius. FOV 50, aspect. Need whole visible. camera (14,16,20) distance 29, vertical fov 50 gives height 27 at origin, width depends. System radius 10. Good. Or (13,15,18) dist 26.8 vertical span 25, horizontal 44 at 16:9. Fine.

Need moon child of planet mesh. If moon added as child, its local position orbit. But planet mesh spins own axis; moon as child will spin with planet if planet rotates. Requirement moon child. It will orbit local. Could counter-rotate? Not necessary, but moon orbit may be affected by planet spin; visually okay. To have moon orbit independent maybe create pivot child? But explicit planet.add(moon). Use moon.position set each frame based on local angle. Because parent rotates, world orbit rotates too. Fine.

Need planet spin own axis. If using mesh.rotation.y += spin*dt, and moon child position update. Or use planet.rotation.y. Orbits: maintain angle per planet and set position x=cos(angle)*distance, z=sin(angle)*distance. Since orbit XZ. Planet spin y. Moon local position x=cos(moonAngle)*moonDist, y maybe 0? moon orbit around planet perhaps XZ local. Requirement moon orbiting that planet, no plane specified. Use local XZ, y=0.4? Actually moon local y 0.5. Set x,z.

Need no external assets. No network.

Need compile strict. Types. Use `const planets: Array<{ mesh: THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>; ... }>` maybe strict. Simpler arrays of objects inferred. Need moon reference maybe `let moon: THREE.Mesh | undefined` but strict and use. Could define interface.

Potential issue `renderer.setAnimationLoop((time) => {})` callback time number. Use delta = Math.min((time - last)/1000, 0.05) but first last=time. elapsed += delta. Set ready after first render. Need first frame rendered then ready. In loop render then if !ready set ready. But first callback delta 0, render. Good.

Need `window as any` exposures. `document.body.appendChild(renderer.domElement)`. Style maybe canvas display block. No other HTML. Body margin? no CSS? Can set style. No external.

Need handle resize.

Need physically based light intensity/decay. Set `renderer.useLegacyLights = false`? In newer three property removed? Type definitions maybe no property. Avoid. In r180 physically correct default. PointLight(0xfff2cc, 1200, 0, 2). Note constructor signature (color, intensity, distance, decay). Good.

Need sun MeshBasicMaterial. Maybe add glow? no.

Need planet material roughness etc. Use MeshStandardMaterial. AmbientLight weak e.g. 0x404860, 0.35? "weak" 0.18. With physically correct, ambient intensity 0.2.

Tone mapping. If using ACES and exposure 1.1. Point intensity 1000. At planet distance 4 illuminance 62.5; material color. Might be bright but tone mapping. At 10 10. Good.

Need star background? no external. Could add points? Not required. Keep simple. Background color dark.

Need camera aspect. `camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.1, 200);` position (14, 16, 20). lookAt origin. Whole system visible. At aspect narrow mobile maybe horizontal fov small; system radius 10 may clip horizontally. Need responsive camera distance based aspect? Requirement whole visible. Could adjust camera position on resize based aspect. Simpler camera at (16,18,24), distance 34, vertical span 31.7, horizontal at aspect 0.5 = 15.8 < 20 diameter. On portrait could clip. Could set camera farther based aspect. Or use fov 55 and distance 38. For aspect 0.5 horizontal span = 2*38*tan27.5*0.5=19.8 just under 20 plus planet radius. Need 42. But typical. We can implement function positionCamera based aspect to ensure whole system visible. But camera above side looking origin. Use base direction normalized (0.55,0.65,0.75). Compute distance needed: vertical fov, horizontal. radius 12. `const fitHeightDistance = radius / Math.tan(fov/2); const fitWidthDistance = radius / (Math.tan(fov/2)*aspect); const distance = Math.max(fitHeightDistance, fitWidthDistance)*1.15;` For aspect 0.5, radius 12, tan25=0.466, width distance=12/(0.466*0.5)=51.5*1.15=59.2. camera far 200. Good. For wide aspect, height distance 25.7*1.15=29.6. Direction normalized. This ensures. But if camera distance changes on resize, okay. `camera.position.copy(dir.multiplyScalar(distance))`; lookAt. Need not in animation. Use function updateCamera. Called initial and resize. This meets.

Need renderer size. `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` set size. On resize update.

Need animation. Use `let lastTime = 0; let elapsed=0; let ready=false;` In loop `(time: number) => { if (lastTime===0) lastTime=time; const delta=Math.min((time-lastTime)/1000, 0.05); lastTime=time; elapsed+=delta; ... renderer.render(scene,camera); if(!ready){ready=true; (window as any).__ready=true;} }`. First frame rendered. Good.

Need orbit angles initial. Planets array with orbitRadius, angle, speed, spinSpeed, mesh. Use `THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>` type. But `new THREE.Mesh(new THREE.SphereGeometry(radius,32,24), material)` inferred Mesh<SphereGeometry, MeshStandardMaterial>. Fine.

Moon type `THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>` maybe. Add to planet mesh. Since planet mesh material standard. Moon local position. `moon.position.set(Math.cos(moonAngle)*1.2, 0.35, Math.sin(moonAngle)*1.2);` But because parent rotates, moon's local y remains. Fine.

Need planet 2 has moon. Index 1. Add after create. `const moon = new THREE.Mesh(...); moon.position...; planets[1].mesh.add(moon);` But planets array inferred. Good.

Need sun at origin. PointLight at origin. Add both.

Potential issue PointLight inside sun sphere with MeshBasicMaterial. Light at origin inside sphere; planets lit. Fine. Sun sphere radius 1.6 maybe. Planets at 4 radius .35, 7 .55, 10 .75. Moon .18 at distance 1.1 from planet2. Planet2 radius .55, moon distance 1.2. Good.

Need orbit rings? Not required. Could add subtle rings using LineLoop with BufferGeometry. No external. Helps. But all orbits XZ. Add circles. Use LineBasicMaterial transparent opacity. This is okay. But no need. Whole system visible. Add rings maybe.

Need strict compile. `const orbitMaterial = new THREE.LineBasicMaterial({ color: 0x334455, transparent: true, opacity: 0.35 });` For each radius create points. `const points: THREE.Vector3[] = []; for (let i=0;i<=128;i++){ const a=(i/128)*Math.PI*2; points.push(new THREE.Vector3(Math.cos(a)*radius,0,Math.sin(a)*radius)); } const geometry = new THREE.BufferGeometry().setFromPoints(points);` Add line. Fine.

Need `renderer.outputColorSpace = THREE.SRGBColorSpace;` default. `renderer.toneMapping = THREE.ACESFilmicToneMapping;` `renderer.toneMappingExposure = 1.1;`.

Need maybe `scene.background = new THREE.Color(0x05070d);`.

Need no addons. Import * as THREE.

Need body canvas. `renderer.domElement.style.display='block';` `document.body.style.margin='0';` maybe body exists. Since script at end? Browser module? We just execute. document.body exists if script after body? Usually. Could append. Fine.

Need resize listener. `window.addEventListener('resize', onResize);` onResize uses camera/renderer. `renderer.setSize(window.innerWidth, window.innerHeight); camera.aspect=...; camera.updateProjectionMatrix(); updateCamera();` updateCamera uses camera.aspect. Good. Need maybe setPixelRatio on resize? no.

Need whole system visible initial. updateCamera called after camera created. `const cameraDirection = new THREE.Vector3(0.55,0.7,0.8).normalize();` function uses `const radius=12; const vFov = THREE.MathUtils.degToRad(camera.fov); const fitHeightDistance = radius / Math.tan(vFov/2); const fitWidthDistance = radius / (Math.tan(vFov/2)*camera.aspect); const distance = Math.max(fitHeightDistance, fitWidthDistance)*1.12; camera.position.copy(cameraDirection).multiplyScalar(distance); camera.lookAt(0,0,0);` Note cameraDirection constant normalized. `copy` then multiply. Good. At aspect wide distance ~28.8. Camera y ~0.7/1.2? Norm of (0.55,0.7,0.8)=sqrt .3025+.49+.64=1.196; normalized y .585, distance 28.8 y16.8, x13.2,z19.2. Good.

Need light intensity maybe 1400. At 10 14. With ACES. Fine. Ambient 0.12? "weak". Use 0.18. Dark sides not pure black. Ambient color 0x8899bb intensity 0.18. MeshStandard dark side gets ambient. Good.

Need sun MeshBasicMaterial maybe color 0xffcc33. Add point light color 0xffe0a0 intensity 1400 distance 0 decay 2.0. Note physically based. Good.

Need animation speeds inner faster. e.g. 0.55, 0.32, 0.18 rad/s. Spins 0.8, -0.6, 0.45. Moon speed 1.6. Use elapsed or delta increments. Requirement motion delta/elapsed. Use angles += speed*delta. Good.

Need moon as child. `moon.position.set(Math.cos(moonAngle) * 1.15, 0.25, Math.sin(moonAngle) * 1.15);` Since parent rotates, moon local orbit. Fine.

Need maybe planet mesh rotation y spin. But moon child rotates with planet. The moon's local position updated each frame. Fine.

Need type for planets. Define interface:
```
interface Planet {
  mesh: THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>;
  orbitRadius: number;
  angle: number;
  angularSpeed: number;
  spinSpeed: number;
}
```
Then `const planets: Planet[] = [];`. Create helper `createPlanet(radius,color,orbitRadius,angle,speed,spin)`. Return Planet. Add mesh to scene. For moon need planets[1].mesh.add(moon). Good.

Need moon maybe type. `const moon = new THREE.Mesh(new THREE.SphereGeometry(0.18, 24, 16), new THREE.MeshStandardMaterial({color:0xcccccc, roughness:0.9}));` Add. `planets[1].mesh.add(moon);` Good.

Need update loop:
```
for (const p of planets) {
 p.angle += p.angularSpeed * delta;
 p.mesh.position.set(Math.cos(p.angle)*p.orbitRadius, 0, Math.sin(p.angle)*p.orbitRadius);
 p.mesh.rotation.y += p.spinSpeed * delta;
}
moonAngle += moonSpeed*delta;
moon.position.set(...)
```
Potential moon is child of planet2, and planet2 rotates. Good.

Need render and ready. `renderer.setAnimationLoop((time) => { ... });` Type time maybe number. In three types setAnimationLoop(callback: XRFrameRequestCallback | null) maybe callback `(time: number, frame?: XRFrame)`. Our one arg okay. Strict function parameter bivariance? Fine. Could use `(time: number) => {}`.

Need first frame ready after render. `if (!hasRendered) { hasRendered = true; (window as any).__ready = true; }` This is after render. Good.

Need expose before loop. `(window as any).__scene = scene;` etc. Good.

Need no external assets. Fine.

Need answer only code block. No explanation. Ensure code compiles strict. Let's scrutinize TypeScript.

Imports: `import * as THREE from 'three';` with module resolution maybe. No addons. Fine.

`const scene = new THREE.Scene();` etc.

`const renderer = new THREE.WebGLRenderer({ antialias: true });` append. `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` `renderer.setSize(window.innerWidth, window.innerHeight);` `renderer.outputColorSpace = THREE.SRGBColorSpace;` property exists. `renderer.toneMapping = THREE.ACESFilmicToneMapping;` exists. `renderer.toneMappingExposure = 1.1;`.

`document.body.appendChild(renderer.domElement);` body maybe null? TypeScript `document.body` type HTMLElement (not null? lib.dom says body: HTMLElement). Fine.

`document.body.style.margin = '0';` okay. Could set overflow hidden. Fine.

Camera. `const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);` aspect maybe Infinity if height 0? window inner height >0. Fine.

`const cameraDirection = new THREE.Vector3(0.55, 0.7, 0.8).normalize();`
function:
```
function updateCamera(): void {
 const radius = 12;
 const vFov = THREE.MathUtils.degToRad(camera.fov);
 const halfTan = Math.tan(vFov / 2);
 const fitHeightDistance = radius / halfTan;
 const fitWidthDistance = radius / (halfTan * camera.aspect);
 const distance = Math.max(fitHeightDistance, fitWidthDistance) * 1.12;
 camera.position.copy(cameraDirection).multiplyScalar(distance);
 camera.lookAt(0,0,0);
}
```
If aspect 0? no. Good.

Scene background. Lights.

Sun:
```
const sun = new THREE.Mesh(new THREE.SphereGeometry(1.6, 48, 32), new THREE.MeshBasicMaterial({ color: 0xffcc33 }));
scene.add(sun);
const sunLight = new THREE.PointLight(0xffe0a0, 1400, 0, 2);
sunLight.position.set(0,0,0);
scene.add(sunLight);
scene.add(new THREE.AmbientLight(0x8899bb, 0.18));
```
Maybe `PointLight` constructor distance 0 means no limit. Good.

Orbit rings:
```
const orbitMaterial = new THREE.LineBasicMaterial({...});
for (const radius of [4,7,10]) { ... scene.add(orbit); }
```
No type issue.

Planet interface. Helper:
```
function createPlanet(radius: number, color: number, orbitRadius: number, angle: number, angularSpeed: number, spinSpeed: number): Planet {
 const mesh = new THREE.Mesh(
  new THREE.SphereGeometry(radius, 32, 24),
  new THREE.MeshStandardMaterial({ color, roughness: 0.75, metalness: 0.05 })
 );
 mesh.position.set(Math.cos(angle)*orbitRadius,0,Math.sin(angle)*orbitRadius);
 scene.add(mesh);
 return { mesh, orbitRadius, angle, angularSpeed, spinSpeed };
}
```
Type inference mesh is Mesh<SphereGeometry, MeshStandardMaterial>. Good.

`const planets: Planet[] = [ createPlanet(...), ...];`

Moon:
```
const moon = new THREE.Mesh(new THREE.SphereGeometry(0.18,24,16), new THREE.MeshStandardMaterial({color:0xd8d8d8, roughness:0.9}));
moon.position.set(1.15,0.25,0);
planets[1].mesh.add(moon);
```
Strict noUncheckedIndexedAccess? `tsc --strict` does not include noUncheckedIndexedAccess by default. `planets[1]` type Planet. Fine. If noUncheckedIndexedAccess not strict. okay.

Animation variables:
```
let lastTime = 0;
let elapsed = 0;
let moonAngle = 0;
let hasRendered = false;
```
`elapsed` maybe unused? We can use for moon? We use angles. Requirement motion delta/elapsed. We use delta. `elapsed` if unused with noUnusedLocals? `tsc --strict` doesn't include noUnusedLocals. But could avoid unused. Use elapsed for something? Not needed. But noUnused not strict. Yet safe. Could use `elapsed += delta;` and maybe not use. noUnusedLocals false. Fine. Or use moonAngle = elapsed * 1.6? But then increments. Use elapsed for ready? no. Could omit elapsed. Requirement delta/elapsed time, delta enough. Use delta. No elapsed variable. Fine.

Loop:
```
renderer.setAnimationLoop((time: number) => {
 if (lastTime === 0) lastTime = time;
 const delta = Math.min((time - lastTime) / 1000, 0.05);
 lastTime = time;
 for (const planet of planets) { ... }
 moonAngle += 1.6 * delta;
 moon.position.set(Math.cos(moonAngle)*1.15, 0.25, Math.sin(moonAngle)*1.15);
 renderer.render(scene,camera);
 if (!hasRendered) { hasRendered=true; (window as any).__ready=true; }
});
```
First time lastTime=0 then set to time delta 0. Good. If time could be 0 first, lastTime remains 0 and next frame delta huge? setAnimationLoop time starts >0. Fine. Could use `let lastTime: number | null = null;` and if null. Better:
```
let lastTime: number | null = null;
...
if (lastTime === null) lastTime = time;
const delta = Math.min((time - lastTime)/1000, 0.05);
lastTime = time;
```
Strict okay. Use.

Resize:
```
function onResize(): void {
 renderer.setSize(window.innerWidth, window.innerHeight);
 camera.aspect = window.innerWidth / window.innerHeight;
 camera.updateProjectionMatrix();
 updateCamera();
}
window.addEventListener('resize', onResize);
```
Call updateCamera initial before loop. Good.

Expose:
```
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```
Set before loop. Good.

Need maybe `renderer.domElement.style.width = '100%';` setSize sets style. Fine.

Potential issue physically based light intensity with `MeshStandardMaterial` and `PointLight` intensity 1400. In three r155+ default physically correct. If older three? Types maybe. But okay.

Need "Sun: sphere at origin with MeshBasicMaterial, plus PointLight at origin that actually lights planets (mind physically based light intensity/decay)." We satisfy.

"3 planets: spheres with MeshStandardMaterial at distances about 4,7,10, each orbiting sun at different angular speed inner faster." yes.

"Every planet also spins on own axis." yes rotation.y.

"Planet 2 has moon: small sphere added as child of planet mesh (planet.add(moon)), orbiting that planet." yes.

"Weak AmbientLight." yes.

"Camera above and to side, looking origin, whole system visible." yes.

Need answer code block only. Ensure no markdown outside. Good.

Double-check `THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>` type. In @types/three maybe Mesh generic has 3 params? Current three includes types. `Mesh<TGeometry extends BufferGeometry = BufferGeometry, TMaterial extends Material | Material[] = Material | Material[], TEventMap ...>` two okay. Good.

Potential strict issue `new THREE.MeshStandardMaterial({ color, roughness...})` color number accepted. yes.

Potential `renderer.setAnimationLoop` callback type expects `(time: number, frame: XRFrame) => void`; our callback with fewer params okay. `time` implicit? annotated.

Potential `window as any` okay.

No external assets. Good.

Need final.