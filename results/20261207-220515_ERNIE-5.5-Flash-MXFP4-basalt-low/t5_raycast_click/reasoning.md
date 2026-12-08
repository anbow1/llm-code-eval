We need respond with single ts code block. Need implement complete TypeScript strict zero errors, three import. Need create renderer append body, size window, resize. setAnimationLoop. Expose globals. ready after first frame. 5x5 grid cubes XY plane facing camera visible gaps. Each own MeshStandardMaterial color 0x4488ff. Click select red only one; empty clears. Raycaster NDC from canvas bounding rect. Perspective camera straight grid whole visible margin no movement no animation cubes. Ambient + Directional. No other meshes. Need ensure click handling maybe pointerdown/up? "Clicking" use click event. Need account canvas. Need no external assets. Need strict TS. Need maybe event listener typed. Need cubes positions x/y, z=0. Camera at z positive looking at origin. Grid spacing e.g. 1.4, cube size 1.0 gives gaps 0.4. 5 columns positions -2.8,-1.4,0,1.4,2.8. Camera fov 45, distance enough. Need whole grid visible margin. At z=10, vertical visible height = 2*10*tan22.5=8.28; grid height 4.8? Actually extents ±3.3 with cube size 1, margin. Horizontal depends aspect; on narrow portrait horizontal visible = height*aspect. Need whole grid visible for any aspect? Requirement whole grid visible with margin. Camera fixed no movement. Could set camera distance based on aspect at init/resize? "No camera movement" means no animation; resizing could adjust? Better choose camera distance sufficiently large for typical. But portrait aspect maybe width visible less. Need whole grid visible with margin across resize. Could adjust camera z on resize? That is camera movement technically but responsive. Requirement no camera movement likely no animation. Could set camera fov and position fixed. To guarantee all aspect ratios impossible with fixed unless very far, but margin small. Use distance 14, fov 45 => height 11.6, width at aspect .5 =5.8, grid width 6.6 incl margin not fit. Could use distance 20 => width 8.28 at aspect .5, fits. At aspect .3 width 4.97 not. Typical. Could set camera z based on aspect in resize; no animation. But "No camera movement" maybe don't. We can set initial camera distance based on aspect and update on resize? Hmm.

Need only cubes meshes. Lights not meshes. Grid maybe no helper. Use BoxGeometry shared? 25 separate Mesh objects, each own material. Geometry can shared. Fine.

Need selection state. Raycaster intersect cubes. On click compute rect from renderer.domElement.getBoundingClientRect. NDC. Raycaster setFromCamera. Intersect objects cubes false. If hit select. Else clear. Need event listener on canvas. Since canvas appended body and no other HTML. CSS maybe body margin 0, canvas display block. Could set style. Need no external.

Need render loop. Could render each frame. Set ready after first frame. Use let firstFrame = true; renderer.setAnimationLoop(() => { renderer.render(scene,camera); if(firstFrame){ firstFrame=false; (window as any).__ready=true; }}); But requirement after first frame rendered. Good. Time delta not used because no animation. "Motion must use delta/elapsed time, not frame counts." No motion. Fine.

Need strict compile. Types: THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial>[] maybe. Raycaster. Event MouseEvent. Canvas is HTMLCanvasElement. renderer.domElement type HTMLCanvasElement. Append. window listeners. Need maybe use ResizeObserver? window resize.

Need camera aspect update and renderer size. If camera fixed position, whole grid visible with margin. Choose camera z maybe 12, fov 50. Grid extents ±3.3. At z=12, vertical half = 12*tan25=5.59, margin. Horizontal at aspect 1 = 5.59. At aspect 0.5 half width 2.79 <3.3 not fit. Could set z 20, fov 50 => half height 9.3, width at .5 4.66 fits. At aspect .4 width 3.72 fits. At .3 2.79 no. Use z=24 => half height 11.18, width at .3=3.35 just fits extents 3.3 no margin. z=30 => width .3=4.19 margin. But grid appears small on desktop. Requirement whole visible margin. Could use camera distance 18 and adjust on resize to fit aspect. But no camera movement? Hmm.

Maybe use PerspectiveCamera(45, aspect, 0.1, 100), position z=14. At aspect 16/9 width half=14*tan22.5*1.777=10.3, grid small-ish but okay. At portrait 9/16 width half=5.8 fits. At aspect 0.5 width half=2.9 not. Most. Could set z=20. At 16/9 half width=14.7, grid tiny. Not ideal.

Alternative adjust camera position z on resize to fit grid with margin, but no animation. "No camera movement" could mean static camera. Better not.

Could use camera fov dynamically? no.

Could position camera at z=12 and set grid spacing 1.2, cube size .8, extents ±2.8. At aspect .5 half width=2.79 almost. z=13 half width 3.02 fits. Desktop grid moderate. Use spacing 1.25, size .85 extents 2.925. z=14 fov45 half width at .5=3.25 fits. Good. At aspect .4 half width 2.6 no. Fine.

Need visible gaps. size .85 spacing 1.25 gap .4.

Camera at (0,0,14) lookAt(0,0,0). fov 45. vertical half 5.8, grid half 2.925 margin huge vertical. Horizontal at aspect 0.5 half 2.9 slightly less than 2.925. Use z=15 => half width 3.106 at .5 fits. At 16/9 half width 11.05, grid small. But okay. Maybe fov 35 z=18: half height 5.67, width at .5 2.84 no. fov 45 z=15.

Could use camera aspect and on resize adjust z only if needed? But no movement. Hmm.

Maybe set camera position z based on aspect at startup and resize, but requirement "No camera movement" likely means not animated. Resize handling camera aspect only specified. They explicitly: "Size renderer from window... handle resize (camera aspect + renderer size)." No mention camera position. So keep fixed.

Need selection only one. selected: THREE.Mesh<...> | null. On click, if hit object as cube. Set previous material color. Need selected material color red. If clicking selected again? It remains red (only one). Clicking empty clears. Good.

Need ensure click empty background if no intersection. Raycaster intersects only cubes. Good.

Need pointer coords from canvas bounding rect. Use event.clientX - rect.left / rect.width *2 -1; y negative. Good.

Need canvas style touchAction none maybe. Add event listener 'click'. On touch click works.

Need no other meshes. Scene only cubes. Lights. No grid helper.

Need renderer set pixel ratio maybe min(devicePixelRatio,2). setSize. Append. body margin. Could set renderer.domElement.style.display='block'; maybe body style margin 0. Since no HTML, body exists. Set document.body.style.margin='0'; overflow hidden. Fine.

Need TypeScript strict no errors. Use type aliases.

Potential issue THREE.MeshStandardMaterial color property setHex. Fine.

Need import * as THREE from 'three'; no addons needed.

Need expose window any. `(window as any).__scene = scene;` etc. With strict noImplicitAny? explicit any okay. Could use `(window as unknown as Record<string, unknown>)` but requirement exact any. Use any.

Need ready after first frame. Use let hasRendered = false. In loop render then if !hasRendered set. Good.

Need maybe setAnimationLoop callback receives time, frame? no need. Use `renderer.setAnimationLoop(() => { ... });` no unused.

Need camera aspect on resize. `camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(...);` Need setPixelRatio maybe on init only. Size from inner. Good.

Need append canvas before size? either.

Need selection event. `const raycaster = new THREE.Raycaster(); const pointer = new THREE.Vector2();` `const cubes: THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial>[] = [];` BoxGeometry shared `const geometry = new THREE.BoxGeometry(0.85,0.85,0.85);` Each mesh own material. `const material = new THREE.MeshStandardMaterial({ color: 0x4488ff });` Mesh. positions. Add.

Need selected type maybe `THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial> | null`. `let selected: ... = null;`.

Click handler:
```
const handleClick = (event: MouseEvent): void => {
 const rect = renderer.domElement.getBoundingClientRect();
 pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
 pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
 raycaster.setFromCamera(pointer, camera);
 const intersections = raycaster.intersectObjects(cubes, false);
 if (intersections.length > 0) {
   const hit = intersections[0].object as THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial>;
   if (selected !== hit) {
      if (selected) selected.material.color.setHex(0x4488ff);
      selected = hit;
      selected.material.color.setHex(0xff0000);
   }
 } else {
   if (selected) { selected.material.color.setHex(0x4488ff); selected=null; }
 }
};
renderer.domElement.addEventListener('click', handleClick);
```
If clicking selected, no change. If selected null and hit, set. If selected previous and hit different, previous blue, new red. Good.

Need maybe selected material color changes require no needsUpdate for color. fine.

Need render. `renderer.setAnimationLoop(() => { renderer.render(scene,camera); if (!hasRendered) { hasRendered=true; (window as any).__ready=true; } });`

Need no animation of cubes. Static.

Potential issue with raycaster and camera matrices after resize? camera update. render updates. Click before first render maybe camera matrixWorld not updated? Raycaster setFromCamera uses camera.matrixWorld; if click before render, matrixWorld maybe identity? But first frame immediate. Could call camera.updateMatrixWorld() in handler? Not necessary but robust. Maybe scene.updateMatrixWorld? Raycaster intersect uses object matrixWorld; before first render maybe not. But click after load. Fine.

Need whole grid visible with margin. Camera fov 45 z=15. Grid extents x/y ±(2*1.25 + .425)=±2.925. At aspect 0.5 horizontal half=15*tan22.5*0.5=3.106 >2.925 margin .18. At aspect 0.45 half=2.795 <2.925. Hmm. Could increase z=17 => half at .45=3.17 fits. Desktop grid smaller. Use z=16, fov 45, aspect .45 half=2.984 fits barely. At .4 2.65 no. Use z=18. At aspect .4 half=2.98 fits. At .35 2.61 no. Good. Grid on desktop width 5.85 / (2*18*tan22.5*1.777=26.5) ~22% width. Maybe too small but okay. Could reduce fov to 30 and z=18: half height=4.82, width at .4=3.86 fits; desktop width 17.1, grid 34%. Better. fov 30 z=18, vertical half=18*tan15=4.82, grid half 2.925 margin. Horizontal at aspect .4=1.93? Wait half width = half height * aspect =4.82*.4=1.928, not fit. I miscalc. Need aspect. For fov30 z=30 half height=8.04, width .4=3.21 fits. Desktop width 28.6, grid 20%. Similar.

Need balance. Use fov 45 z=18. At aspect 0.4 half width=2.98 fits. At 0.35 no. Fine. Whole grid visible typical. Maybe use z=20 to fit .35 (half width=3.31). Grid desktop 5.85/(2*20*.414*1.777=29.45)=20%. Accept.

Could dynamically adjust camera z on resize while still "no camera movement" maybe not. But requirement whole grid visible with margin for all window sizes. We can set camera position z based on aspect in resize. But "No camera movement" might be interpreted no animation. Yet they explicitly no camera movement. Better fixed.

Maybe use `camera.position.set(0,0,20);` fov 45. Good.

Need maybe renderer clear color black. `renderer.setClearColor(0x111111);` no external. Fine.

Need no other meshes. Lights okay. AmbientLight(0xffffff, 0.8), DirectionalLight(0xffffff, 1.2) position (5,5,10). Since cubes face camera, directional from front. Material standard. Good.

Need maybe shadows? no.

Need code only. Ensure no markdown outside. Single ts code block. Good.

Let's craft final. Need maybe `const cubes: THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial>[] = [];` Type of `new THREE.Mesh(geometry, material)` inferred Mesh<BoxGeometry, MeshStandardMaterial>. Good.

Potential strict issue `selected.material.color` if selected type. fine.

Potential `renderer.domElement` type HTMLCanvasElement. addEventListener click accepts EventListener; function with MouseEvent is okay? `addEventListener('click', handleClick)` where handleClick (event: MouseEvent) => void is accepted because click event map MouseEvent. HTMLCanvasElement addEventListener overload. fine.

Need window resize typed. `window.addEventListener('resize', onResize);` onResize no args okay.

Need set body style. `document.body.style.margin = '0';` body exists. `document.body.style.overflow = 'hidden';`.

Need append canvas. `document.body.appendChild(renderer.domElement);`.

Need set size before append? either.

Need `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` then setSize. On resize maybe pixel ratio changes not update; okay.

Need camera aspect initial. `const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 100);` position z=20. lookAt.

Need grid positions. `const spacing = 1.25; const cubeSize = 0.85; for (let row=0; row<5; row++) for (let col=0; col<5; col++) { const x=(col-2)*spacing; const y=(row-2)*spacing; ... }` row y. Fine.

Need each own material. yes.

Need selected clear. Good.

Need first frame ready. `let firstFrame = true;` in loop after render. Good.

Need no animation. setAnimationLoop still runs. Fine.

Need maybe use `renderer.render` each frame. Good.

Need final code block only.