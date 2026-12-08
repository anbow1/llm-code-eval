We need create one TypeScript file, strict compile. Need import three. 5x5 grid cubes in XY plane facing camera. 25 separate meshes. Each own MeshStandardMaterial color 0x4488ff. Click selection raycaster normalized device coords from canvas bounding rect. Perspective camera looking straight at grid whole visible margin no camera movement no cube animation. Ambient + directional. Render loop with setAnimationLoop though no animation needed. Need expose globals. First frame set ready. No other meshes. Could lights are not meshes. Need click handling pointerdown/click. Need account canvas. Use renderer.domElement.getBoundingClientRect. Raycaster intersectObjects(cubes, false). selected variable. On pointerdown compute. If hit select cube set previous material color back and selected. If no hit clear. Need only one selected. We should ensure clicking cube when selected maybe same selected remains? Clicking selected cube: its color red, previous selected same, then set red; fine. Clicking empty clears. Need maybe pointerdown event with button 0. Use canvas addEventListener('pointerdown', ...). Also maybe no animation but render loop needed. SetAnimationLoop render. Motion use delta? No motion. Could render every frame no time use. Fine. Need no external assets.

Need design grid in XY plane. Cubes are BoxGeometry with depth maybe 0.8, size 1? Grid spacing 1.35, 5x5. Centered. Camera at z maybe 12 looking at origin. Perspective fov 45, aspect. Need whole grid visible with margin across aspect ratios. Since no camera movement, choose distance enough for both width and height at worst aspect? Aspect window can be narrow. Camera fixed position; whole grid visible at all window sizes? Requirement "whole grid visible with margin" likely initial. But resize could make narrow. Could adjust camera? "No camera movement" means don't animate/move; but resizing camera aspect only per instructions. Can't reposition. Need choose camera distance based on max dimension? At typical aspect. Whole grid width 5*1.35=6.75 plus cube width 1 => 7.75. Height same. FOV 45 vertical. Distance to fit height: half height 3.875 / tan(22.5)=9.36 plus depth. Add margin 1.3 => 12.2. At aspect <1 width may crop. Could choose distance based on initial aspect and maybe on resize? But no camera movement; could set camera position initially based on aspect, but resize changes aspect. Requirement only camera aspect + renderer size on resize. So fixed position. For narrow screens, width visible = 2*d*tan(fov/2)*aspect. If aspect 0.5, width 5.0 < 7.75. Could set d based on worst? Can't for all aspect. We can set camera farther, e.g., z=20, width at aspect .5 = 8.28, enough. Height huge margin. But "whole grid visible with margin" yes. At aspect 0.4 width 6.62 not enough. Could set z=25. At 0.4 width 8.28. At very narrow 0.3 width 6.2. Could use camera fov maybe 50 and z=25. Need aesthetically grid not too small. Common test viewport likely 16:9. Use z=12 maybe. But instruction says whole grid visible with margin; should ensure. Could set camera z based on window aspect at init? But no camera movement after? The camera could be set once. On resize only aspect update per explicit. So if test resizes, maybe not. Better choose z=14 and fov 50. Vertical half height at z=14: tan25*14=6.53, grid half 3.875 margin. Horizontal at aspect 1: 6.53; aspect .75:4.9 enough; .6:3.92 just enough; .5:3.26 not. Most. Could set z=18, fov 45: half height 7.45, width at .5 7.45, enough; at .4 5.96 not. z=22 fov45: half height 9.11, width .4=7.29 slightly less than 7.75. z=24: width .4=7.95 enough. At aspect .35 width 6.96. Could choose z=28. Grid appears small at 16:9 but still visible. Maybe acceptable. Could set camera fov 40, z=20: half height 7.28, width at .5 7.28, at .4 5.82. Need .4. z=26 fov40: half height 9.46, width .4 7.57 slightly. z=28: width .4 8.16. Good. At 16:9 grid width 7.75 / (2*28*tan20*1.777=36.2) =21% width, height 7.75/(20.4)=38% height. Fine.

But no camera movement. Could compute camera z based on aspect and set once; but on resize only aspect. Maybe okay. Yet "whole grid visible with margin" at initial. Simpler choose z=14, fov 50, maybe test viewport 1280x720 aspect 1.777, grid width 7.75 / (2*14*tan25*1.777=23.2)=33%, height 7.75/(13.05)=59%. Good. At 800x600 aspect1.333 width 7.75/(17.4)=44%. Fine. At mobile aspect .5, cropped. Could choose z=18 fov 50: vertical half 8.39, horizontal at .5 4.19 <3.875? Actually half width needed 3.875, at .5 half width 4.19 enough. So z=18 fov50 handles aspect >=0.462. Good. At 16:9 grid width 7.75/(2*18*tan25*1.777=29.8)=26%; height 46%. Fine. Use z=18. Maybe grid a bit small but okay. Could set fov 45 z=18: half height 7.45, width .5 3.73 <3.875 slightly crop. fov50 z=18 good. Use camera (0,0,18), fov 50. Grid spacing 1.35, cube size 1.0. Total extent centers ±2.7, plus half .5 =3.2? Wait 5 cubes centers at -2.7,-1.35,0,1.35,2.7. Cube size 1 => extent ±3.2, not 3.875. I earlier used spacing 1.35*5? Actually total width = 4*1.35 +1 =6.4, half 3.2. Good. At z=14 fov50 half height 6.53, width .5 3.26 enough barely. Use z=16 fov50 half height 7.45, width .5 3.73 margin. Good. Grid height 6.4/14.9=43%. Fine. Use z=16.

Need lighting. AmbientLight(0xffffff, maybe 0.6), DirectionalLight(0xffffff, 1.2) position (5,5,10). MeshStandardMaterial roughness maybe 0.5 metalness 0.1. Each own material. BoxGeometry shared? Requirement 25 separate Mesh objects. Can share geometry? likely okay. "Do not add any other meshes." Shared geometry not mesh. Each own material. Use new THREE.BoxGeometry(1,1,1) once. 25 meshes. Need maybe bevel? no.

Need renderer antialias true, set pixel ratio min(devicePixelRatio,2), size. Append canvas. Set body margin 0, overflow hidden? Since page no other HTML. We can set document.body.style.margin = '0'; overflow hidden; background maybe. Renderer canvas display block. Need no external.

Need click coordinates: const rect = renderer.domElement.getBoundingClientRect(); pointer.x = ((event.clientX - rect.left)/rect.width)*2 -1; pointer.y = -((event.clientY - rect.top)/rect.height)*2 +1. Raycaster setFromCamera. Intersect. Use event.button maybe pointerdown. Touch pointerdown button 0? pointer event button 0 for touch. Good. Could use 'click' but pointerdown okay. Requirement clicking. Use pointerdown.

Need selection color. selected: THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial> | null. Type strict. Mesh generic maybe. Simpler selected: THREE.Mesh | null; material property Material | Material[]; need cast. Better define type CubeMesh = THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial>; const cubes: CubeMesh[] = []; let selected: CubeMesh | null = null. When create const material = new THREE.MeshStandardMaterial({color:0x4488ff}); const mesh = new THREE.Mesh(geometry, material); mesh.position.set(x,y,0); scene.add(mesh); cubes.push(mesh). Type inference Mesh<BoxGeometry, MeshStandardMaterial>. Good.

On click:
const intersects = raycaster.intersectObjects(cubes, false);
if (intersects.length > 0) {
 const hit = intersects[0].object as CubeMesh;
 if (selected !== hit) {
   if (selected) selected.material.color.setHex(0x4488ff);
   selected = hit;
   selected.material.color.setHex(0xff0000);
 }
 // if same selected, remains red. Could set red anyway.
} else {
 if (selected) { selected.material.color.setHex(0x4488ff); selected=null; }
}
Need only one selected. If click empty, clear. If click selected, no change. Good.

Potential issue raycaster intersects cubes even if behind? Camera looks -z, cubes at z=0, camera z=16. Fine.

Need render loop setAnimationLoop. No animation. Could use clock? Not needed. Requirement motion must use delta/elapsed time, not frame counts. No motion. We can just renderer.render(scene,camera). But maybe they expect use setAnimationLoop. Yes.

After first frame rendered set __ready true. In animation loop:
renderer.setAnimationLoop(() => {
 renderer.render(scene,camera);
 if (!ready) { (window as any).__ready = true; ready = true; }
});
Need first frame rendered. Set after render. Good. Could set ready false initially? Not necessary but maybe (window as any).__ready = false; then true. Expose scene camera renderer before loop. Need window as any. Strict no errors.

Need resize:
function onResize() {
 const width = window.innerWidth; const height = window.innerHeight;
 camera.aspect = width/height; camera.updateProjectionMatrix();
 renderer.setSize(width,height);
}
window.addEventListener('resize', onResize);
Call onResize after camera/renderer created. Need renderer set size initial. Could call.

Need camera lookAt(0,0,0). Position (0,0,16). No movement.

Need maybe renderer.outputColorSpace = THREE.SRGBColorSpace; toneMapping? Not necessary. Color management. MeshStandardMaterial color. Use renderer.setClearColor(0x111111?) Background scene maybe new Color(0x111111). No other meshes. Scene background color. Fine.

Need ensure click on canvas only. Canvas appended body. No other HTML. Body style. Add event listener to renderer.domElement. Need pointer coords from canvas bounding rect. Good.

Need maybe prevent context menu? not necessary.

Need exact import. Use import * as THREE from 'three'; no addons needed. Requirement "Addons from 'three/addons/...'" only if addons. Fine.

Need one complete TS file. Code block only. Need no explanation. Let's craft.

Potential strict issue: `const geometry = new THREE.BoxGeometry(1, 1, 1);` reused. `const cubes: THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial>[] = [];` Mesh generic in newer three types? In three r160+, Mesh<TGeometry extends BufferGeometry = BufferGeometry, TMaterial extends Material | Material[] = Material | Material[]> maybe. `THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial>` works. But if older types? likely. Could avoid generic complexity with interface? Use `let selected: THREE.Mesh | null = null;` and cast material. But strict. Generic okay.

`const hit = intersects[0].object as THREE.Mesh<THREE.BoxGeometry, THREE.MeshStandardMaterial>;` Type assertion okay. `intersects[0]` possibly undefined under noUncheckedIndexedAccess? tsc --strict does not include noUncheckedIndexedAccess by default. But could? They said tsc --strict, no noUnchecked. Fine. To be robust: `const hit = intersects[0]?.object;` then if hit. But type. Use `const hit = intersects[0].object as CubeMesh;` okay.

Need `renderer.domElement.style.display = 'block';` body margin. Canvas. `document.body.appendChild(renderer.domElement);`.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` before setSize. On resize pixel ratio maybe not update? Could. Not required. Could update in resize? no.

Need directional light target? default target at origin. Position (6,8,12). Ambient 0.8. With MeshStandardMaterial color blue. Directional intensity 2? Three r155 lighting physically correct? Ambient intensity maybe 1.5. Use ambient 0xffffff, 1.2; directional 0xffffff, 2.0. Should show. Tone mapping maybe ACES? Could alter colors. Avoid tone mapping. `renderer.outputColorSpace = THREE.SRGBColorSpace;` default. Color 0x4488ff. Fine.

Need grid positions. `const gridSize = 5; const spacing = 1.35; const cubeSize = 1;` for row 0..4 col 0..4:
x = (col - 2) * spacing; y = (2 - row) * spacing? Doesn't matter. Use (row - 2) maybe. Facing camera. z=0. Gaps = .35. Good.

Need "5x5 grid of cubes (25 separate Mesh objects) in XY plane, facing camera" BoxGeometry faces camera. Good.

Need "Do not add any other meshes." Only cubes. Lights no mesh. Scene background no mesh. Good.

Need no animation of cubes. Render loop only.

Potential issue selection on pointerdown and click empty: If clicking cube, event target canvas. Good.

Need maybe pointerdown on canvas with button check. For touch event.button is 0. Use if (event.button !== 0) return; For pointerdown touch button 0. Good. But if pointerdown from pen? 0. Fine.

Need canvas bounding rect. Use `const rect = renderer.domElement.getBoundingClientRect();` if width/height zero? no.

Need maybe `pointer.x` etc. `const pointer = new THREE.Vector2();` global. `raycaster.setFromCamera(pointer, camera);`.

Need first frame ready. `let firstFrame = true;` in loop after render if firstFrame. Set window ready true. Could set false before. Need expose before loop. Fine.

Need resize event. Use `window.addEventListener('resize', handleResize);` maybe also `window.addEventListener('orientationchange', handleResize)` not necessary. Could.

Need maybe `renderer.setAnimationLoop(render);` with function. No delta. Fine.

Need no use of `requestAnimationFrame`. Good.

Let's produce code. Ensure code block only.