We need respond with single ts code block only. Need create complete TypeScript file strict compile. Need follow requirements. Need no external assets. Need one InstancedMesh 100x100 small cubes. Animate radial wave set Y via setMatrixAt each frame, flag update. Colors setColorAt gradient. Reuse Object3D/Matrix4 no allocations inside render loop. MeshStandardMaterial, AmbientLight + DirectionalLight. Camera angled whole grid visible. Expose scene camera renderer. ready after first frame. setAnimationLoop delta elapsed. Renderer appended body. resize. Need ensure no allocations inside loop. Need be careful with strict TS and Three typings.

Need write one file. Need decide imports. import * as THREE from 'three'; no addons needed.

Need setup:
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b1020); maybe fog? no need.
const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 1000); position maybe (90,80,110) lookAt(0,0,0). Grid extends -50..50 with spacing maybe 1.0? 100x100 cubes size 0.8, spacing 1.0. Camera distance ~180. Need whole grid visible. FOV 50, at (90,90,110) dist ~169, vertical view height 2*169*tan25=157, enough. aspect wide. Good.

Renderer: new THREE.WebGLRenderer({ antialias: true }); setPixelRatio(Math.min(devicePixelRatio,2)); setSize; append. outputColorSpace? default SRGB. toneMapping maybe ACES? no need. shadow? no.

Lights: AmbientLight(0xffffff, 0.6); DirectionalLight(0xffffff, 2.0) position (40,80,30). MeshStandardMaterial({ roughness:0.35, metalness:0.1, vertexColors? For InstancedMesh setColorAt uses instanceColor and material vertexColors? In Three, instance color is used automatically if instanceColor exists? Need material vertexColors? I think InstancedMesh setColorAt creates instanceColor and shader uses it if defined; material.vertexColors not required? Actually WebGLPrograms parameters.vertexColors = material.vertexColors; instancingColor = object.isInstancedMesh && object.instanceColor !== null. Shader color_vertex includes instanceColor if USE_INSTANCING_COLOR. So no vertexColors needed. But if set material.vertexColors true without geometry color attribute maybe shader expects color attribute? It might error? Better not set vertexColors. setColorAt works.

Geometry BoxGeometry(0.8,0.8,0.8). Count 10000. InstancedMesh. Need setColorAt each. Color gradient by grid position. Use one Color object reused? Setup can allocate. In loop no allocations. We can create color = new THREE.Color() outside and use setHSL? setColorAt copies. For gradient perhaps color.setHSL(0.55 + 0.25 * xNorm, 0.8, 0.55) etc. Need every own color. Use x and z normalized. Color.setHSL. setColorAt(i,color). After loop instanceColor.needsUpdate = true. Note instanceColor maybe null type; after setColorAt non-null but TS type? InstancedMesh.instanceColor: InstancedBufferAttribute | null. Need if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true.

Matrices: const dummy = new THREE.Object3D(); reuse. In loop:
const t = elapsed; for (let i=0; i<count; i++) { const ix = i % GRID; const iz = Math.floor(i / GRID); const x = (ix - (GRID-1)/2)*SPACING; const z = ...; const dist = Math.sqrt(x*x+z*z); dummy.position.set(x, Math.sin(dist*K - t*SPEED)*AMP, z); dummy.rotation.set(0,0,0); dummy.scale.set(1,1,1); dummy.updateMatrix(); mesh.setMatrixAt(i,dummy.matrix); } mesh.instanceMatrix.needsUpdate = true.
No allocations. Math.sqrt no allocation. dummy.position.set no alloc. updateMatrix no alloc. setMatrixAt copies. Good. But requirement "every frame set each instance's Y ... via setMatrixAt" yes.

Could precompute distances and x/z arrays outside loop to avoid sqrt? Requirement formula distance. Precompute distances Float32Array. But still set Y. No allocations. Use precomputed x,z,dist arrays. That's fine. However "every frame set each instance's Y to sin(distanceFromCenter * k - time * speed) * amplitude via setMatrixAt" yes. Use precomputed dist. Could compute x,z each loop no allocation. But precompute is efficient. Need one Object3D reused. Good.

Time: renderer.setAnimationLoop((time) => { const elapsed = time * 0.001; ... }); time from RAF ms. First frame ready after render. Need set __ready true after first frame rendered. Use let firstFrame = true; in loop render then if firstFrame { firstFrame=false; (window as any).__ready=true; }. But "After the first frame is rendered" yes after renderer.render. Good.

Need expose window any. In TS strict, (window as any). Fine.

Resize handler:
const onResize = () => { camera.aspect = window.innerWidth/window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(window.innerWidth, window.innerHeight); };
window.addEventListener('resize', onResize);
Need maybe setPixelRatio on resize? not necessary.

Need camera lookAt. Whole grid and wave visible. Position (95,85,115) lookAt(0,0,0). Maybe wave amplitude 4, grid 100. Camera far 1000. Good.

Need renderer canvas style? append. body no other HTML. Could set style display block. Fine.

Need tone mapping? no.

Potential strict issue: count constant. `const GRID = 100; const COUNT = GRID * GRID;` type number. `const mesh = new THREE.InstancedMesh(geometry, material, COUNT);` okay.
`const dummy = new THREE.Object3D();` matrixAutoUpdate default true; updateMatrix. Could set dummy.matrixAutoUpdate = false? If false updateMatrix still works? updateMatrix composes. Fine. But no need.
Need initial matrices before first render? Loop sets before render. Good.
Need initial colors before render. Good.

No allocations inside render loop: `mesh.instanceMatrix.needsUpdate = true;` no. `renderer.render(scene,camera)` internal allocations not our concern. `time * 0.001`. Good. Avoid `const elapsed = time / 1000` no allocation. Use `const t = time * 0.001`.
Need setColorAt gradient. Use `const color = new THREE.Color();` outside. For each:
const nx = ix/(GRID-1); const nz=iz/(GRID-1); color.setHSL(0.58 + nx*0.18 - nz*0.08, 0.75, 0.45 + nz*0.2); mesh.setColorAt(i,color);
This yields gradient. HSL hue maybe >1? 0.58+0.18=0.76 okay. lightness. Fine.
Need `mesh.instanceColor!.needsUpdate = true;` after. Strict non-null assertion okay. Or if.
Need `mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` optional.
Need maybe `mesh.frustumCulled = false;` because instance bounding sphere computed? InstancedMesh bounding sphere maybe computed from geometry only? It might cull incorrectly? Three InstancedMesh computeBoundingSphere accounts instances? It may compute on demand. But with animated Y, bounding sphere maybe initial. Set frustumCulled=false safe.
Need `scene.add(mesh);`.

Need camera angle whole grid visible. At (100,90,120), fov 50. Distance 180. vertical half 84, grid projected maybe. Fine. Could use (110,95,130). Good.
Need ambient + directional. `const ambient = new THREE.AmbientLight(0xffffff, 0.65); scene.add(ambient);` Directional intensity 2.2. In newer Three physically correct lights? default. Fine.
Need background maybe scene.background = new THREE.Color(0x05070d). No external.

Potential issue with `renderer.setAnimationLoop` callback type: `(time: number) => void` accepted? setAnimationLoop(callback: XRFrameRequestCallback | null): void maybe callback `(time: number, frame?: XRFrame) => void`. A function with one number okay. Strict. Use `renderer.setAnimationLoop((time) => { ... });` inferred number. Good.

Need output only code block. No explanation.

Let's craft code.

Need maybe use `window.innerWidth` at module top; browser. Fine.

Need ensure no `document.body` null? appendChild(renderer.domElement) body exists. TS document.body type HTMLElement. okay.

Need set `renderer.domElement.style.display = 'block';` no issue.

Need no external assets.

Let's produce.