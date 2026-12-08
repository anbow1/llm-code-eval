We need answer with single ts code block. Need comply all. Need reason implementation strict zero errors. Need import three, addons maybe none. Create renderer append. Grid 100x100, one InstancedMesh 10000 small cubes. Animation radial wave each frame set each instance Y sin(dist*k - time*speed)*amplitude via setMatrixAt, flag. Colors setColorAt gradient. Reuse Object3D/Matrix4 no allocations loop. Standard material lights. Camera angle whole grid and wave visible.

Need ensure strict. Need write complete TS file. Need choose constants. Need no external assets.

Potential pitfalls:
- InstancedMesh setColorAt needs instanceColor; material color white? Vertex colors? For InstancedMesh instance colors are used automatically? Three MeshStandardMaterial supports instanceColor via USE_INSTANCING_COLOR if instanceColor exists. Yes setColorAt allocates. Need update instanceColor.needsUpdate maybe after initial setColorAt; do once. No need every frame.

- Geometry small cubes, count 10000. positions x,z grid centered. Use BoxGeometry(size,size,size). MeshStandardMaterial maybe roughness .6 metalness .1. Need camera see whole grid and wave. Grid extent 100 * spacing maybe spacing 1, size .6, extent 99. Camera at (70, 60, 70) looking at origin. FOV 45? Need fit 100x100. At distance sqrt(70^2*2+60^2)=116, vertical fov 45, visible height ~96 at target, but grid diagonal projected. Need farther perhaps (90, 80, 90) dist 148, vertical span 122. Grid diagonal 140? Camera angle. Use camera (80, 70, 80), fov 50, dist 133, vertical span 124. Grid diagonal projected maybe 140? Might clip corners. Could set (100, 90, 100), dist 168, fov 50 span 157. Good. But "whole grid and wave visible". Use camera at (85, 75, 85), fov 55 maybe. Let's calculate. Grid x,z -49.5 to 49.5. Camera at (85,75,85), target origin. Distance 141. fov 50 -> vertical height at target = 2*141*tan25 = 131.5. Horizontal depends aspect 16:9 = 234. Grid diagonal projection? Camera direction normalized (0.602,0.531,0.602). Screen vertical axis includes y and horizontal diagonal. Projected extents. Grid corners maybe vertical coordinate? Camera up y. View vertical basis roughly (-? y). Let's derive not needed. Could use camera (95, 85, 95) dist 158.5 fov 50 vertical 147.8. Whole grid likely. Use (90, 80, 90) fov 55 vertical 2*151*tan27.5=157. Good. Fine.

Need animate radial wave. Use elapsed time from clock? Use THREE.Clock. setAnimationLoop((time) =>?) Signature setAnimationLoop(callback: (time: number, frame?: XRFrame) => void) maybe time DOMHighResTimeStamp. Could use clock.getElapsedTime() but getDelta? Need motion delta/elapsed time not frame counts. Use clock.getElapsedTime. Strict types: renderer.setAnimationLoop(() => { const elapsed = clock.getElapsedTime(); ... renderer.render(scene,camera); if (!ready) ... }); After first frame set ready. Need set after first render. Could use let firstFrame = true; inside after render if firstFrame { (window as any).__ready = true; firstFrame = false; }. Or use ready false and set true. Good.

No allocations inside render loop. Need avoid array allocations, object allocations. Reuse dummy Object3D. But Object3D.updateMatrix() no allocations? likely no. setMatrixAt copies. Use dummy.position.set(x, y, 0?) Need grid in XZ plane, cubes y vertical. dummy.position.set(x, y, z). dummy.rotation maybe 0. dummy.scale set once. updateMatrix. setMatrixAt(i, dummy.matrix). setColorAt only initial. Need no allocations in loop. Calling Math.sin no allocation. setMatrixAt no. instanceMatrix.needsUpdate = true. Good.

But Object3D updateMatrix uses quaternion etc no allocation. Reuse matrix? Requirement "Reuse one Object3D or Matrix4 for updates". We'll use const dummy = new THREE.Object3D(); set scale once. For each instance set position and updateMatrix. Fine.

Need positions arrays? If store x,z in Float32Array, no allocations. Could compute x,z each loop from i? For 10000 each frame, computing x = (i % 100 - 49.5)*spacing and z = (Math.floor(i/100)-49.5)*spacing. Mod/floor no alloc. Better precompute basePositions Float32Array(count*2) or x,z arrays. No allocation in loop. Use const positions = new Float32Array(count * 2); fill initial. Then loop for i 0..count-1 const x = positions[i*2], z = positions[i*2+1]. Fine. Color initial gradient. Use const color = new THREE.Color(); loop setHSL? setColorAt copies. Need color per instance. Use color.setHSL maybe gradient. But HSL conversion no allocations? setHSL no. Use color.setRGB? We can use setHSL(0.6 + ...). Need every instance own color. We can create color once outside. In initial loop setColorAt(i, color). Need instanceColor.needsUpdate = true after. Good.

Need potential strict type errors:
- import * as THREE from 'three';
- const renderer = new THREE.WebGLRenderer({ antialias: true }); append.
- renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); setSize.
- scene = new THREE.Scene(); scene.background = new THREE.Color(0x...); maybe fog? no.
- camera = new THREE.PerspectiveCamera(50, aspect, 0.1, 1000); position.set...
- camera.lookAt(0,0,0).
- geometry = new THREE.BoxGeometry(0.6,0.6,0.6); material = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.55, metalness: 0.15 }); InstancedMesh(geometry, material, count). Need set matrix initial? We set in animate first frame, but before render? First animation callback will set matrices before render. Fine. But frustum culling? InstancedMesh bounding sphere computed? Initially matrices identity? Actually instanceMatrix initialized identity? InstancedMesh constructor sets identity matrices? I think yes? It initializes all to identity? Actually InstancedMesh constructor creates instanceMatrix and sets usage, but does it initialize? It calls setMatrixAt? Let's recall three InstancedMesh constructor: this.instanceMatrix = new InstancedBufferAttribute(new Float32Array(count * 16), 16); ... for (let i=0; i<count; i++) this.setMatrixAt(i, _identity); maybe yes. Bounding sphere computed from geometry? InstancedMesh has boundingSphere null and computeBoundingSphere uses instance matrices. If not computed before first render, renderer computes? It may compute bounding sphere. But after wave y changes, bounding sphere maybe stale? Need set mesh.frustumCulled = false to ensure visible. Good. Or compute bounding sphere after initial? Simpler frustumCulled false. No issue.

- Need maybe mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); good.
- mesh.instanceColor?.setUsage? after setColorAt. instanceColor is InstancedBufferAttribute | null. Set usage maybe after. But setColorAt creates. We can after initial loop if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true; no need usage.

- Add lights: AmbientLight(0xffffff, maybe 0.6); DirectionalLight(0xffffff, 2.0); position.set(50,80,30); maybe castShadow no. Need StandardMaterial visible. Ambient + directional.

- Resize handler: function onResize() { camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(window.innerWidth, window.innerHeight); } window.addEventListener('resize', onResize); no remove needed. Strict no issue. Renderer setSize with updateStyle default true. Canvas appended. CSS? body margin default 8 causing canvas not full? Requirement page no other HTML. Could set renderer.domElement.style.display='block'; maybe body margin? We can set document.body.style.margin = '0'; overflow hidden. That's okay. But no HTML. Use canvas. Need ensure renderer size from innerWidth/innerHeight. Good.

- Expose scene camera renderer. Use (window as any).__scene = scene; etc. Need after creation maybe before animation. Fine.

- __ready after first frame rendered. Use let hasRendered = false; inside after render if (!hasRendered) { (window as any).__ready = true; hasRendered = true; }. Could set (window as any).__ready = false initially? not required. Maybe do.

- Time: const clock = new THREE.Clock(); In loop const elapsed = clock.getElapsedTime(); use. Note getElapsedTime calls getDelta internally and updates oldTime; no issue. Motion uses elapsed. Could use renderer.setAnimationLoop((time) => { const elapsed = time * 0.001; ...}) but time starts maybe. Clock simpler. Requirement delta/elapsed. Good.

- Wave formula: const distance = Math.sqrt(x*x + z*z); const y = Math.sin(distance * k - elapsed * speed) * amplitude; Need amplitude maybe 3.0, k 0.35, speed 2.5. Grid spacing 1.0. 100x100 extent 99. radial wave visible. Amplitude 3.5. Camera see. Use k=0.32, speed=2.2, amplitude=3.2. Good.

- Every frame set each instance's Y via setMatrixAt. Use dummy.position.set(x, y, z); dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix); Note dummy.scale set once (1,1,1) but geometry size .55. If dummy.scale set 1 no issue. Could use dummy.scale.setScalar(1) once. Need dummy.rotation? default. Position z. Good.

- Colors gradient by grid position. Use normalized u = i % gridSize / (gridSize -1); v = Math.floor(i/gridSize)/(gridSize-1). color.setHSL(0.55 + 0.25*u? maybe hue 0.55 to 0.85, saturation .8, lightness .35 + .35*v). Need every own color. Color object reused. setColorAt copies. Fine. But setHSL in loop initial only. No issue. Could use setRGB with lerp? Simpler:
const hue = 0.55 + 0.35 * (xNorm + zNorm) * 0.5? HSL. Need gradient. color.setHSL(0.55 + 0.3 * u, 0.75, 0.35 + 0.35 * v); setColorAt. Note HSL hue can exceed 1? 0.55+0.3=0.85 okay. Good. Need ColorManagement? default. Fine.

- Need perhaps material vertexColors? For instanceColor, no need vertexColors. In Three.js, instance color is applied if material supports? WebGLPrograms parameters vertexColors? Let's verify. InstancedMesh instanceColor is used in shader via USE_INSTANCING_COLOR if object.instanceColor !== null. It multiplies diffuseColor. It does not require material.vertexColors. Yes.

- Need maybe set mesh.instanceColor.needsUpdate after setColorAt. In three r160? instanceColor property maybe not in types? InstancedMesh has instanceColor: InstancedBufferAttribute | null. Good.

- Potential TS issue: `renderer.setAnimationLoop(animate);` animate signature no args accepted? Function with no params assignable to callback with params yes. Use `renderer.setAnimationLoop(() => { ... });`.
- `window.devicePixelRatio` okay.
- `document.body.appendChild(renderer.domElement);` okay.
- `document.body.style.margin = '0';` okay.

- Need maybe set `renderer.outputColorSpace = THREE.SRGBColorSpace;` optional. Not necessary but nice. Strict types property exists. Could set toneMapping? no.

- Need "ONE InstancedMesh (not 10,000 separate meshes)" yes.

- Need no external assets/network. yes.

- Need code only block. No explanation.

Need ensure no allocations inside render loop. Potential hidden allocations: `mesh.setMatrixAt` no. `dummy.updateMatrix()` no. `Math.sqrt`, sin no. `instanceMatrix.needsUpdate = true` no. `renderer.render` internal allocations maybe not our concern. Requirement likely our loop. Good.

But careful: `clock.getElapsedTime()` maybe no allocation. Good.

Need maybe avoid `for (let i = 0; i < COUNT; i++)` no allocation. Good.

Need precompute positions and colors. Use `const positions = new Float32Array(COUNT * 2);` fill. In animate use positions. Good.

Could precompute distances too to avoid sqrt each frame? Requirement says sin(distanceFromCenter * k - time * speed). Could precompute distance array, then y = Math.sin(distances[i] * WAVE_K - elapsed * WAVE_SPEED) * WAVE_AMPLITUDE. That is still distance from center precomputed. No allocations. Better performance. Use Float32Array distances. Precompute x,z, distance. In loop use x,z and distance. Good. Requirement "every frame set each instance's Y to sin(distanceFromCenter * k - time * speed) * amplitude" yes using precomputed distance. Good.

Need maybe matrix update all instances. Use dummy.position.set(x, y, z). `dummy.rotation.set(0,0,0)`? default. `dummy.scale.set(1,1,1)` once. `dummy.updateMatrix()`. Good.

Potential issue: `dummy.matrix` is Matrix4. setMatrixAt copies elements. Good.

Need maybe `mesh.instanceMatrix.needsUpdate = true;` after loop. Good.

Need camera angle. Maybe camera at (85, 75, 85) lookAt(0,0,0). With grid size 100 and amplitude 3.2. Need whole grid. Let's more accurately ensure. Camera fov 50, aspect maybe 16:9. Distance 141.5. Vertical half extent at target = tan25*141.5=66.0. Horizontal half = 66*aspect (1.78)=117.5. Grid corners projected. Need vertical screen coordinate of corners. Camera direction d = normalize(-85,-75,-85) from camera to origin. Up world y. Camera right = normalize(cross(d, up))? Let's compute screen vertical basis = cross(right, d) maybe. For camera at (85,75,85), view dir to origin = (-0.602,-0.531,-0.602). Right = normalize(cross(dir, up))? Three lookAt uses z axis = eye-target normalized (0.602,0.531,0.602), x = up cross z = (0.531? wait up (0,1,0) cross z (0.602,0.531,0.602) = (1*0.602 -0*0.531=0.602, 0*0.602 -0*0.602=0, 0*0.531 -1*0.602=-0.602) normalized (0.707,0,-0.707). y = z cross x =? (0.531*-0.707 -0.602*0 = -0.375, 0.602*0.707 -0.602*-0.707=0.851, 0.602*0 -0.531*0.707=-0.375). So screen vertical coordinate for point (x,y,z) = dot(point, ybasis) = -0.375x +0.851y -0.375z. For grid corners x,z ±49.5, y wave ±3.2. Max vertical = 0.375*49.5+0.375*49.5 +0.851*3.2 = 37.125+2.72=39.85. Half vertical view at target 66. So fits. Horizontal coordinate = dot(point, xbasis)=0.707x -0.707z. Max = 0.707*99=70.0. Half horizontal 117.5. Fits. Actually camera sees whole. Good. Could even closer. Fine.

Need maybe renderer antialias true. Good.

Potential strict TS: `const mesh = new THREE.InstancedMesh(geometry, material, COUNT);` material type MeshStandardMaterial. Good.
`mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` exists.
`mesh.instanceColor` after setColorAt maybe type `InstancedBufferAttribute | null`. `if (mesh.instanceColor !== null) { mesh.instanceColor.needsUpdate = true; }` okay.
`scene.add(ambientLight, directionalLight, mesh);` Object3D.add(...object: Object3D[]): this. okay.
`renderer.setAnimationLoop(animate);` animate function no args. Type `XRFrameRequestCallback | null`? Actually setAnimationLoop(callback: XRFrameRequestCallback | null): void; XRFrameRequestCallback = (time: DOMHighResTimeStamp, frame: XRFrame) => void. A zero-arg function is assignable due to fewer params. yes.
`window.addEventListener('resize', onResize);` okay.
`(window as any).__ready = true;` okay.

Need maybe set `renderer.domElement.style.width = '100%'`? setSize sets style. body margin. Fine.

Need no `OrbitControls` addon. Not needed.

Need maybe "Addons from 'three/addons/...'" only if addons. We don't need.

Need answer single ts code block and nothing else. Good.

Let's craft final code. Need maybe include comment? fine. Code only.

Let's ensure no allocations inside render loop from `const y = ...` primitive. `dummy.position.set` no. `mesh.setMatrixAt` no. `mesh.instanceMatrix.needsUpdate = true` no. `renderer.render` maybe. Fine.

Potential issue with `THREE.Color.setHSL` signature in strict: setHSL(h: number, s: number, l: number, colorSpace?: ColorSpace): this. okay. Use `color.setHSL(0.55 + 0.3 * u, 0.8, 0.35 + 0.35 * v);` Good.

Need maybe `const color = new THREE.Color();` reused. Good.

Need maybe `const dummy = new THREE.Object3D();` and set scale once. `dummy.scale.set(1, 1, 1);` geometry already size. Fine.

Need maybe set `mesh.frustumCulled = false;` because dynamic y and bounding sphere. Good.

Need maybe `scene.fog`? no.

Need maybe `renderer.setClearColor`? scene background. fine.

Need maybe directional light target? default target at origin. Add target? DirectionalLight target default Object3D at 0,0,0 but not in scene? It works? DirectionalLight target default at origin, target must be added to scene if changed. Default target matrixWorld? It is at origin, but if not added, matrixWorld identity. Works. Could add `directionalLight.target` to scene? not necessary but safe. `scene.add(directionalLight.target);` target is Object3D. But then scene.add ambient, directional, target, mesh. Fine. No issue. Use position (40,80,20). Good.

Need maybe ambient intensity 0.8, directional 2.2. With standard material and color instance. Good.

Need maybe color management: `renderer.outputColorSpace = THREE.SRGBColorSpace;` default already. Fine.

Potential issue: instance colors with MeshStandardMaterial and color white. Good.

Need maybe `mesh.instanceColor` needsUpdate after initial setColorAt. Good.

Need maybe first frame: animate called by setAnimationLoop after setup. It updates matrices and colors already. Render then ready. Good.

Need maybe if tab hidden? no.

Let's final.