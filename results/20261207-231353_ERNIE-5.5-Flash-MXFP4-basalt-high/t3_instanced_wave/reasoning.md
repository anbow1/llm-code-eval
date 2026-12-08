We need answer single ts code block nothing else. Need create complete TypeScript file compiles strict, import three. One InstancedMesh 100x100 10000 small cubes. Animate radial wave every frame set each instance's Y via setMatrixAt, flag update. setColorAt own color gradient. Reuse Object3D/Matrix4 no allocations inside render loop. MeshStandardMaterial Ambient + Directional. Camera angle whole grid wave visible. Expose window scene camera renderer ready after first frame. Use setAnimationLoop delta/elapsed. No allocations inside render loop. Need be careful: no allocations inside render loop includes creating vectors? We'll preallocate. Need perhaps handle setColorAt per instance? Requirement "Give every instance its own color with setColorAt (e.g. gradient by grid position)." Could set colors once initially, not every frame. That's fine. Need one InstancedMesh. For positions: grid 100x100, cubes small. Coordinates maybe x/z on plane, y waves. Camera at angle to see whole grid. 100x100 extents choose spacing 1, cube size .7? Grid from -49.5 to 49.5. Camera perspective angle maybe position (70, 60, 90), lookAt(0,0,0). Need whole grid visible. Could choose grid size 100 maybe cube size 0.75, spacing 1. Camera position (65, 60, 85) fov 50 maybe entire grid? Need whole grid visible. We can set camera at (70,70,90) lookAt(0,0,0), far 500. But with plane 100, diagonal ~141, camera distance sqrt(70^2+70^2+90^2)=132. With fov 50, visible vertical extent at distance ~132 is 2*132*tan25=123, maybe not enough for diagonal 141, but projection orientation and angle? Better camera (100,90,120), fov 50, distance ~180; vertical 168. Or set camera (90,80,110), fov 50. Need whole grid. Could use (80, 90, 110) distance 158, fov 50 => vertical 147, horizontal aspect wide enough. Grid diagonal 141 projected perhaps 100? Should fit. Or use fov 45 and distance 200. Let's choose camera position (80, 75, 100), fov 50; distance sqrt(6400+5625+10000)=148.5, vertical = 138.5; grid diagonal 141 may be tight. Use (100,90,120) dist 178.8, vertical 166.5. Safe. Set far 1000. But "camera at an angle so whole grid and wave visible." Good. Maybe lookAt(0, 0, 0).

Need no allocations inside render loop. We can preallocate dummy = new THREE.Object3D. But requirement "setMatrixAt" not necessarily setMatrixAt matrix? We can reuse dummy Object3D; update dummy.position.y each instance, dummy.rotation? If using dummy.updateMatrix() allocates? It updates local matrix using internal matrix, no allocation. Then setMatrixAt(i, dummy.matrix). Good. But if every frame for each instance, updateMatrix on object? It calls updateMatrix no allocation. But maybe more efficient use Matrix4? Need reuse one Object3D or Matrix4. Use dummy Object3D. Need set position x/z each frame? x/z constant. Set once? But dummy reused; could set x/z each frame or store arrays. Requirement animate Y only. But if dummy position x,z remain last values, we need set x and z for each instance. We can set x = (i % count - 49.5)*spacing; z = (floor(i/count)-49.5)*spacing; y = wave. Use dummy.position.set(x, y, z) then updateMatrix, setMatrixAt. That's no allocation. Need center distance from origin. Precompute radius array (Float32Array) or can calculate sqrt each instance each frame; no allocation. Better precompute distance array and maybe x,z arrays? Could precompute Float32Array positions for x, z, distance, and use dummy.position.set(xValues[i], y, zValues[i]). Reusing dummy. Good. But dummy.position.set no alloc. updateMatrix may compute quaternion? no.

SetColorAt gradient by grid position once. Need use color object reused. Could instantiate THREE.Color once outside loop; setRGB and setColorAt. But setColorAt copies color into instanceColor array, no alloc after initial. Need call instanceColor.needsUpdate = true after all. We can do initial. Need ensure InstancedMesh.instanceColor exists. setColorAt first creates buffer. After set all set needsUpdate.

Need maybe material with vertexColors? For instance color, MeshStandardMaterial automatically uses instanceColor? In Three.js, InstancedMesh with setColorAt and material supports per-instance color when instanceColor defined. Need material.vertexColors? Actually instanceColor is handled by shader via USE_INSTANCING_COLOR; material vertexColors not needed? In Three.js, WebGLProgram checks object.instanceColor and defines USE_INSTANCING_COLOR; color_vertex includes instanceColor if USE_INSTANCING_COLOR. It multiplies vColor. So no vertexColors needed. Could set material.vertexColors = true? If no geometry color attribute, might cause issue? It might require color attribute if vertexColors true. Avoid. MeshStandardMaterial default color white.

Need lights AmbientLight + DirectionalLight. Add both. Maybe ambient intensity 0.7, directional intensity 2? Standard color. Need use renderer physically correct? Not necessary.

Need handle resize. add listener with function. Need setAnimationLoop. Need time from clock? Use elapsed. Need no allocations inside loop. Use THREE.Clock? clock.getDelta returns number no alloc. But first frame? use elapsedTime variable. Could use performance.now. Need after first frame set ready true. In animation loop after render? "After the first frame is rendered, set __ready=true." So set after renderer.render. Need only once. Use boolean firstFrame maybe. At top of animate? We'll set after render first time. Could set (window as any).__ready = true; inside if (!ready). But no allocations. Boolean fine.

Need careful with time. Use clock = new THREE.Clock(); inside animate: const elapsed = clock.getElapsedTime(); Actually getElapsedTime calls getDelta, no allocation. But if we use setAnimationLoop, clock autoStart. Good. Could use performance.now()/1000 with initial. But no need. However "Motion must use delta/elapsed time, not frame counts." We use elapsed. Good.

Need choose k speed amplitude. Use constants outside. k = 0.25? Grid 100, radial. wave visible. maybe k=0.35, speed=3, amplitude=2.5. Y = sin(radius * k - elapsed * speed) * amplitude. That matches "sin(distanceFromCenter * k - time * speed) * amplitude". Maybe amplitude 3.0. Cube size 0.7? spacing 1.0. If y amplitude 3 and cubes size 0.8, some overlap? Not issue. Whole grid visible with y ±3. Camera view.

Need create grid 100x100, count 10000. geometry BoxGeometry(0.75, 0.75, 0.75). One InstancedMesh. Set frustumCulled = false? Important because InstancedMesh bounding sphere computed maybe based on instance matrices initially? It may compute bounding sphere at render; instance matrix changes but bounding sphere maybe not updated. If false no culling. Set false.

Need initial setMatrixAt? In animate first frame does all. Could set initial perhaps not needed, but for first render, animate fills. Need setColorAt initial. instanceMatrix.setUsage(THREE.DynamicDrawUsage) maybe. instanceColor maybe static. Need set instanceMatrix.needsUpdate each frame. Also setColorAt all initial. For gradient: color.setHSL? Could do based on normalized x and z. Need each own. Use Color preallocated. For i, nx = x/max, nz = z/max; color.setHSL(0.55 + 0.35 * nx? maybe hue). Need avoid allocations. setHSL uses internal? likely no. setColorAt copies. Use color.setHSL(0.6 + 0.4 * ((ix/99)*? maybe), etc). Need gradient by grid position. Could use hue based on x and z, saturation 0.8, lightness 0.5+0.25*nz. But if call setHSL each instance okay once. Need maybe set RGB. Use setHSL.

Need potential TypeScript strict issues:
- import * as THREE from 'three';
- Addons? none.
- window as any. Fine.
- const dummy = new THREE.Object3D();
- Arrays typed: const xPositions = new Float32Array(count); etc.
- scene = new THREE.Scene(); scene.background = new THREE.Color(0x...). Color allocation outside loop okay.
- renderer = new THREE.WebGLRenderer({ antialias: true }); setPixelRatio(Math.min(window.devicePixelRatio, 2)); setSize...
- appendChild(renderer.domElement)
- camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1000); camera.position.set(100, 90, 120); camera.lookAt(0,0,0); But to have whole grid, maybe check.
- lights: const ambient = new THREE.AmbientLight(0xffffff, 0.8); scene.add(ambient). Directional light position (60,100,40) etc. Directional doesn't need target? default at origin. Maybe intensity 2.0. Use 0xffffff.
- Geometry: new THREE.BoxGeometry(0.72, 0.72, 0.72)
- material: new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.45, metalness: 0.1 });
- instanced = new THREE.InstancedMesh(geometry, material, count); instanced.instanceMatrix.setUsage(THREE.DynamicDrawUsage); instanced.frustumCulled = false; scene.add(instanced)
- Colors: for (let i=0; i<count; i++) { const ix=i%gridSize; const iz=Math.floor(i/gridSize); ...; xPositions[i]=(ix - (gridSize-1)/2)*spacing; zPositions[i]=(iz - (gridSize-1)/2)*spacing; distance[i]=Math.sqrt(x*x+z*z); gradientColor.setHSL(...); instanced.setColorAt(i, gradientColor); } instanced.instanceColor!.needsUpdate = true; Wait instanceColor type? In TypeScript, InstancedMesh.instanceColor: InstancedBufferAttribute | null. With strict null checks, need guard. `if (instanced.instanceColor) instanced.instanceColor.needsUpdate = true;` after loop. Or use const instanceColor = instanced.instanceColor; if (instanceColor) ... Good.

- animate function: `const animate = (): void => { const time = clock.getElapsedTime(); for (let i = 0; i < count; i++) { const y = Math.sin(distances[i] * k - time * speed) * amplitude; dummy.position.set(xPositions[i], y, zPositions[i]); dummy.updateMatrix(); instanced.setMatrixAt(i, dummy.matrix); } instanced.instanceMatrix.needsUpdate = true; renderer.render(scene, camera); if (!hasRendered) { hasRendered = true; (window as any).__ready = true; } }; renderer.setAnimationLoop(animate);` But `renderer.setAnimationLoop` callback signature receives time and frame maybe. Our animate no args okay? Function with fewer params assignable. Need `const animate = (): void => ...` fine.
- Note: `clock.getElapsedTime()` returns elapsed. On first frame time near 0. Use speed etc.
- "Animate a radial wave: every frame set each instance's Y ... via setMatrixAt" We do. Good.
- no allocations inside render loop: `dummy.position.set` no alloc; updateMatrix uses dummy.matrix; setMatrixAt no. `Math.sin`, no. But `instanced.setMatrixAt` maybe writes matrix elements from dummy.matrix; no allocations. `renderer.render` internally may allocate? We can't control. They likely mean our loop. Good.
- But `setMatrixAt` in three: if instanceMatrix array exists. No allocation. Fine.
- Need flag instanceMatrix for update every frame. Good.
- "Give every instance its own color with setColorAt (e.g. a gradient by grid position)." We set once. Good.

Potential issue: If material uses instanceColor, renderer may need `instanced.instanceColor!.needsUpdate = true` only initial. Good.

Need no external assets/network. Good.

Need single ts code block. Should we include code comments? Fine. Must only code block. Need no HTML. The page has no other HTML; we create canvas and append. Good.

Need maybe expose scene/camera/renderer. `window as any.__scene = scene;` etc. Need exact. Also ready after first frame. Use `(window as any).__ready = true;` after first render. Need maybe set false initially? Not required but could. Better set false before loop maybe. But after first. We can set `(window as any).__ready = false;` before loop. Then true after first. Fine.

Need perhaps use `THREE.ColorManagement`? default okay.

Need maybe set tone mapping? no.

Need consider whole grid visible. Let's verify camera. Grid extents x,z ±49.5. Y ±3. Camera at (100, 90, 120). Look at 0. Distance sqrt(10000+8100+14400)=sqrt32500=180.28. FOV 50 vertical half angle 25 tan=.4663, vertical half extent at target 84.0; total 168.1. But grid is tilted; projected vertical dimension maybe sqrt(x? camera up). Need compute view. Camera from (100,90,120). View direction normalized (-0.555,-0.499,-0.666). Up world (0,1,0), camera up = normalize(up - dot(up, dir)*dir)? dot up with forward? Let's calculate. Camera's up vector projected perpendicular to forward. Forward from camera to target = (-100,-90,-120)/180.3 = (-0.5547,-0.4992,-0.6657). dot up with forward = -0.4992. Up vector = (0,1,0) - (-0.4992)*forward? Actually up' = up - dot(up, forward)*forward = (0,1,0) +0.4992*(-0.5547,-0.4992,-0.6657) = (-0.2769,0.7508,-0.3324). Normalize length sqrt(0.0767+0.5637+0.1105)=sqrt0.7509=0.8666; up = (-0.3195,0.8664,-0.3835). Right = forward x up? Need vertical extent of grid relative camera up. Project grid point (x,0,z) onto up. Max abs = 49.5*0.3195 + 49.5*0.3835 = 49.5*0.703=34.8. Vertical half extent 84 > 34.8, plenty. Horizontal: right = forward cross up? Compute maybe (0.769?); x/z. Project extent maybe 49.5*(0.769+0.640?) ~69.8. Horizontal half extent = vertical * aspect. If aspect 1.6, half width 134. Good. If portrait, aspect <1. Could need handle. Requirement size from window. For portrait, horizontal half extent = 84*aspect. If aspect 0.5, 42, grid horizontal extent maybe 70 -> clipped. Could adjust camera based on aspect? But "camera at an angle so whole grid visible." For typical landscape. Could set camera further for portrait? Could handle resize maybe adjust camera position? But not necessary? Maybe better set camera at greater distance like (120,110,140), fov 50, distance 217, vertical half extent 101. Horizontal half at aspect 0.5 =50.5, still maybe clipped. For aspect 0.5 and grid projected width 69.8, need vertical half >=139.6, distance >= 299. So use camera far enough to fit any aspect? But too far grid small. Could set camera based on aspect on resize. Need ensure whole grid visible for all aspect? Could adapt camera distance based on aspect. But requirement "camera at an angle so whole grid and wave visible." We can compute fit distance to grid bounding sphere based on fov and aspect, adjust camera position. But camera at angle. However simpler with fixed far camera. Maybe use camera (140,120,160), fov 50, distance 247, vertical half 115, aspect portrait 0.5 width half 57.5, projected width maybe 70, still slight. Use fov 60? vertical half = d*tan30=142 at d=247, horizontal half=71 at aspect .5. Whole. But wide angle maybe distorted. Could choose camera (140,120,160), fov 55, distance 247, vertical half = d*tan27.5=128.6, horizontal at .5=64.3, width 70. still. Fov 60 gives 142 and 71. Fine. But on mobile portrait 0.46, 65.3 <70 slight. Could use fov 65: tan32.5=.637, half=157, width 72.2 at .46. Fine. But fixed camera might be okay. Alternatively on resize adjust camera position scaling. But need no allocations in render loop only; resize can allocate maybe. Simpler fixed camera at (120, 100, 140), fov 55, grid appears okay. The user likely tests screenshot in landscape. We don't need overengineer.

But should whole grid visible? Let's maybe compute camera using bounding sphere fit with aspect, but then camera position angle. We can set initial based on aspect. However resize handling should update. Could have function updateCamera to scale distance. But the camera position maybe need update. We can define base direction vector normalized (0.6,0.55,0.7) and distance based on max(horizontal, vertical) plus margin. But this allocates? Only on resize. Fine. But requirement no allocations inside render loop, resize not render loop. We can.

However we need not overcomplicate. But ensure "whole grid and wave visible." A fixed camera at (110, 90, 130) with fov 50 likely. Let's determine projected extents more accurately.

Camera position p=(100,90,120), target origin. forward f = normalize(-p)=(-0.555,-0.499,-0.666). up projected u = ( -0.319,0.866,-0.383 ) as above. right r = f × u? Need camera right = normalize(cross(f, worldUp))? Actually for lookAt, camera's local x = normalize(cross(up, forward?)). Let's compute cross(f, up)? With f (-.555,-.499,-.666), u (0,1,0) maybe right = normalize(cross(up, -f?)). Let's not. Horizontal projected extent likely x,z combination. For camera from (100,90,120), right roughly direction perpendicular to horizontal projection (100,120) = (0.768,0,-0.640) or (-0.768,0,0.640). Projection of (x,0,z) onto right = 0.768x -0.640z. max =49.5*1.408=69.7. Good. Need half width >=69.7. For aspect 1.5, vertical half 84, width 126. fine. For aspect 0.5, width 42. bad. But typical desktop. Could choose camera at (140,120,160), distance 249.5, fov 50 vertical half 116.3, at aspect 0.5 width 58.2 still less than 70. Need camera further. Use (160,140,180) distance 278, vertical half 129.8, width 64.9 at 0.5. Still. (180,160,200) distance 313, vertical half 146, width 73 at 0.5. Great. But grid will be small on landscape (vertical half 146 vs projected 35, grid only 24% height). Could use fov 40 and distance 300? vertical half 109, worse. To fit portrait need far. Could adapt on resize.

Maybe implement fit camera using bounding sphere/box and aspect. But then camera at angle. Need camera position distance. Compute maximum required distance for perspective to fit grid. For a camera looking at origin with direction d, to fit bounding box, can compute projected extents and depth. Could use simple bounding sphere radius ~70.0 (half diagonal sqrt(49.5^2+49.5^2+3^2) = 70.0). For perspective camera, distance = radius / sin(min(vFov/2, hFov/2))? For bounding sphere fit: distance = radius / sin(min(vFov/2,hFov/2)). With fov 50, vFov half 25, hFov half = atan(tan25*aspect). For aspect 1.5, hFov half=atan(.466*1.5=0.699)=34.96, min=25. distance=70/sin25=165.6. For aspect .5, hFov half=atan(.233)=13.1, distance=70/sin13.1=309. So adaptive distance 166 to 309. Camera direction (0.555,0.499,0.666) maybe. At distance 166, camera (92,83,110). For aspect .5, camera (172,155,205). That fits sphere. Good. Could implement this. But "camera at an angle" yes. We can update camera position on resize. Use direction normalized. However if using bounding sphere radius 70, with wave amplitude 3, sphere radius 70. Maybe margin 1.1. Use distance = radius / sin(minFov/2) * 1.05. Need set camera position based on direction and distance. But if we look at origin, camera orientation remains. On resize, set camera aspect and update projection, then recompute distance. Good.

Need no allocations inside render loop. Resize function can allocate? Use preallocated maybe. But not necessary. But if strict no allocations inside render loop, only animate. We'll keep.

Need maybe update camera on initial. We can define `const cameraDirection = new THREE.Vector3(1, 0.85, 1.2).normalize();` But that's vector allocation outside loop. Then `const cameraDistance = ...` maybe. `function updateCamera(): void { const aspect = window.innerWidth / window.innerHeight; camera.aspect=aspect; const vFov = THREE.MathUtils.degToRad(camera.fov); const hFov = 2*Math.atan(Math.tan(vFov/2)*aspect); const limiting = Math.min(vFov/2, hFov/2); const distance = (gridRadius * 1.1) / Math.sin(limiting); camera.position.copy(cameraDirection).multiplyScalar(distance); camera.lookAt(0,0,0); camera.updateProjectionMatrix(); }` This uses copy/multiply, no loop. Good. But if aspect huge, limiting 25, distance ~? Fine. For 100x100 grid, radius sqrt(49.5^2*2+3^2) = 70.0. Add amplitude 3 -> 70.0. Use 1.15 margin. At aspect 16/9, distance = 70*1.15/sin25=190.5. Camera (106.3,90.3,127.6). Good. Vertical half = 88.8, projected vertical 34.8, grid occupies 39% height? Actually due depth perspective, okay. Maybe a bit small. If use radius based on actual projected extents, can zoom more. But requirement whole grid visible; safe. Could use 1.05. Distance 174. At 16/9, good. At portrait 0.5, distance 70*1.05/sin13.1 = 324. Maybe too far but fine. Could also use bounding box fit more precise. But okay.

However if we set camera at (0,0,0)? no. Use direction (1, 0.8, 1.15) normalized. This is angle. Then camera position copy multiply distance. Need if resize called before camera? We can define after.

But maybe "Camera at an angle so the whole grid and the wave are visible." We can just set camera.position.set(90, 80, 110); camera.lookAt(0,0,0); likely enough for landscape. Simpler. But adaptive more robust. Need not overdo.

Need maybe `gridRadius` computed from half extents. We can compute. Let's design complete code:

```ts
import * as THREE from 'three';

const GRID_SIZE = 100;
const INSTANCE_COUNT = GRID_SIZE * GRID_SIZE;
const SPACING = 1;
const CUBE_SIZE = 0.72;
const WAVE_K = 0.28;
const WAVE_SPEED = 3.2;
const WAVE_AMPLITUDE = 2.8;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x05070f);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setAnimationLoop? after.
document.body.appendChild(renderer.domElement);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.1, 2000);
const cameraDirection = new THREE.Vector3(1.0, 0.82, 1.15).normalize();
const gridRadius = Math.sqrt(2) * ((GRID_SIZE - 1) * SPACING * 0.5) + WAVE_AMPLITUDE;
function fitCamera(): void {
  const aspect = window.innerWidth / window.innerHeight;
  camera.aspect = aspect;
  const vFov = THREE.MathUtils.degToRad(camera.fov);
  const hFov = 2 * Math.atan(Math.tan(vFov * 0.5) * aspect);
  const limiting = Math.min(vFov * 0.5, hFov * 0.5);
  const distance = (gridRadius * 1.08) / Math.sin(limiting);
  camera.position.copy(cameraDirection).multiplyScalar(distance);
  camera.lookAt(0,0,0);
  camera.updateProjectionMatrix();
}
fitCamera();

window.addEventListener('resize', () => { renderer.setSize(window.innerWidth, window.innerHeight); fitCamera(); });
```
But resize listener arrow function allocation? Not in render loop. Fine. However `fitCamera` uses Math.sin etc. Fine.

Lights:
```
const ambientLight = new THREE.AmbientLight(0xffffff, 0.85);
scene.add(ambientLight);
const directionalLight = new THREE.DirectionalLight(0xffffff, 2.2);
directionalLight.position.set(60, 100, 80);
scene.add(directionalLight);
```
Maybe intensity high? With MeshStandard, ambient 0.8 + directional 2.2 might overexpose but okay. Use toneMapping? no. Could set directional 1.8, ambient 0.7. Fine.

Instanced:
```
const geometry = new THREE.BoxGeometry(CUBE_SIZE, CUBE_SIZE, CUBE_SIZE);
const material = new THREE.MeshStandardMaterial({
 color: 0xffffff,
 roughness: 0.42,
 metalness: 0.12,
});
const mesh = new THREE.InstancedMesh(geometry, material, INSTANCE_COUNT);
mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
mesh.frustumCulled = false;
scene.add(mesh);
```
Maybe set `mesh.castShadow` no shadows. Fine.

Precompute:
```
const xPositions = new Float32Array(INSTANCE_COUNT);
const zPositions = new Float32Array(INSTANCE_COUNT);
const distances = new Float32Array(INSTANCE_COUNT);
const dummy = new THREE.Object3D();
const gradientColor = new THREE.Color();
const half = (GRID_SIZE - 1) * SPACING * 0.5;
for (let i=0; i<INSTANCE_COUNT; i++) {
  const ix = i % GRID_SIZE;
  const iz = Math.floor(i / GRID_SIZE);
  const x = (ix * SPACING) - half;
  const z = (iz * SPACING) - half;
  xPositions[i] = x;
  zPositions[i] = z;
  distances[i] = Math.sqrt(x*x + z*z);
  const nx = ix / (GRID_SIZE - 1);
  const nz = iz / (GRID_SIZE - 1);
  gradientColor.setHSL(0.55 + 0.35 * nx, 0.75, 0.42 + 0.28 * nz); // hue 0.55 to 0.9? Actually hue can >1 okay. Maybe use (0.55 + 0.35*nx) % 1? setHSL accepts. Good.
  mesh.setColorAt(i, gradientColor);
}
if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
```
But `setHSL` maybe uses color space? fine. Need `instanceColor.needsUpdate` after loop.

Need initial dummy matrices? Animate first frame. But if test checks scene before first animation? __ready after first. Fine. Could initialize mesh matrices once before loop? Not required. But maybe first render only after loop. Fine.

Need maybe set dummy position initially? not necessary. But for first frame, loop sets.

Animate:
```
const clock = new THREE.Clock();
let firstFrame = true;
const animate = (): void => {
  const elapsed = clock.getElapsedTime();
  for (let i=0; i<INSTANCE_COUNT; i++) {
    const wave = Math.sin(distances[i] * WAVE_K - elapsed * WAVE_SPEED) * WAVE_AMPLITUDE;
    dummy.position.set(xPositions[i], wave, zPositions[i]);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
  }
  mesh.instanceMatrix.needsUpdate = true;
  renderer.render(scene, camera);
  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
};
renderer.setAnimationLoop(animate);
```
Need expose:
```
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```
Should expose before or after? anywhere. Maybe after renderer created. Good.

Potential issue: `dummy.updateMatrix()` uses dummy.matrixAutoUpdate. It will call updateMatrix and update local matrix. Good. But `dummy.position.set` and update matrix. Does updateMatrix update quaternion? no, uses position/quaternion/scale. We only change position. Good.
- Need if `dummy.matrix` identity? updateMatrix composes. Good.
- No allocations inside loop except maybe `setMatrixAt` calls? No.

Could optimize using Matrix4 and compose? But Object3D okay.

Need `renderer.setAnimationLoop` with animate. Need call `renderer.setAnimationLoop` after all. Good.

Need "Motion must use delta/elapsed time, not frame counts." We use clock elapsed. Good.

Need "After the first frame is rendered, set __ready true." We set after render. Good.

Need "Create the WebGLRenderer yourself and append its canvas to document.body." Yes.

Need "The page has no other HTML." We don't create other HTML. Body existing. Fine.

Need "No external assets." yes.

Need "Reply with single ts code block and nothing else." We'll output code block only.

Let's consider whether `instanceColor.needsUpdate = true` type. In strict TS, `mesh.instanceColor` may be null. We guard. But after setColorAt, it exists. Good.
Could also set `mesh.instanceColor!.needsUpdate = true;` but non-null assertion okay. But strict no issue. Guard safer.

Potential issue with `THREE.MathUtils.degToRad` exists. yes.

Potential issue with `gridRadius` formula: half diagonal = sqrt((49.5)^2+(49.5)^2) = 70.0. Add amplitude 2.8 = 72.8. Then *1.08 = 78.6. At aspect 16/9 limiting 25°, sin=.4226, distance=186.0. Camera pos = direction normalized *186. Direction (1,0.82,1.15) length sqrt(1+0.6724+1.3225)=sqrt2.9949=1.7306, normalized (0.5778,0.4738,0.6645). pos (107.5,88.1,123.6). Good. Vertical half extent at distance 186: tan25*186=86.8. Projected vertical 34.8. Plenty. Horizontal half =86.8*1.777=154.3. Good. For portrait aspect .5, limiting hFov/2 = atan(tan25*.5)=atan(.233)=13.1, sin=.227, distance=346.2. Camera (200,164,230). Horizontal half =346*tan13.1=80.8, projected horizontal 69.7. Good. Vertical huge. Whole visible. Fine.

Need maybe grid too small on desktop? At distance 186, vertical half 86.8, grid projected vertical 34.8, so height 40% of viewport. Actually with perspective, maybe. It's visible. Fine.

Could reduce margin to 1.0, distance 172, still. Good.

Potential issue: camera far = 2000 enough. yes.

Potential issue: wave y ±2.8, cubes .72. At peaks, some cubes separated; okay.

Potential issue: Using `AmbientLight` and `DirectionalLight`, but no shadows. fine.

Potential issue: Material needs `flatShading`? no.

Potential issue: `setColorAt` with `MeshStandardMaterial` but if material's color is white, works. Need `mesh.instanceColor` created after first setColorAt. Then `mesh.instanceColor.needsUpdate` true. Good.

Potential issue: Need `geometry` maybe not reused? one instanced mesh. yes.

Potential issue: instance matrices update. Need set `mesh.instanceMatrix.needsUpdate = true` every frame. yes.

Potential issue: "every frame set each instance's Y to sin(...) * amplitude via setMatrixAt" We do dummy position y. Could explicitly use `dummy.position.y = ...`? But need x,z. Fine. Maybe set only y and x,z from arrays. Good.

Potential issue: no allocations inside render loop: `clock.getElapsedTime()` calls `getDelta`, no alloc. `Math.sin` no. `dummy.position.set` no. `dummy.updateMatrix` no alloc. `mesh.setMatrixAt` no alloc. `renderer.render` maybe but not