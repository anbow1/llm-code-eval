We need to respond with a single ts code block. Need build complete TypeScript file strict compile. Need ensure import three, addons. Terrain handmade BufferGeometry 128x128 vertices = grid 128x128 vertices. Ambiguity: 128x128 vertices means segments 127x127 cells. 20x20 units centered. Height sum 3 sine/cos layers amplitude about 2. Index two triangles per cell winding up +Y. computeVertexNormals. vertex colors height green low brown middle white high MeshStandardMaterial vertexColors true. Ambient + Directional. OrbitControls damping update every frame exposed. Camera above angle whole visible. Renderer appended body, size, resize, animation loop delta, expose scene camera renderer controls, ready after first frame. No assets. Need code only.

Need reason winding. Grid vertices x from -10 to 10, z from -10 to 10. For cell (i,j) with a = j*(N)+i? Let's define row j z, col i x. a = j*N+i (x_i,z_j), b=a+1 (x_i+1,z_j), c=a+N (x_i,z_j+1), d=c+1. Need triangles face up. Compute cross for triangle (a,c,b): vectors c-a=(0,0,dz), b-a=(dx,0,0), cross (c-a)x(b-a) = (0*0 - dz*0, dz*dx - 0*0, 0) = +Y. So (a,c,b) up. Second (b,c,d): c-b=(-dx,0,dz), d-b=(0,0,dz); cross = (0*? compute: u=(-dx,0,dz), v=(0,0,dz); u×v = (0*dz - dz*0=0, dz*0 - (-dx*dz)=dx dz, (-dx)*0-0=0) +Y. So indices a,c,b and b,c,d. Or a,c,b, b,c,d. Good.

Heights sum 3 sine/cos layers diff frequencies amplitude about 2. e.g. y=0.9*sin(x*0.7)*cos(z*0.6)+0.7*sin((x+z)*1.3)+0.4*cos(x*2.1 - z*1.7). max 2.0. "amplitude about 2" total. Fine. Need vertex colors by height. Need normalize height min/max maybe compute min max after heights. Green low, brown middle, white high. Use THREE.Color lerp. For each vertex based normalized t. Could use low green #2e7d32, mid brown #8d6e63, high white. t<0.5 lerp green brown t*2 else brown white. Colors attribute. MeshStandardMaterial vertexColors true, roughness maybe 0.9, metalness 0.0. Need maybe flatShading false.

Camera above at angle whole visible. Terrain 20x20, y +-2. Camera (18,16,20) looking at (0,0,0), fov 45. Distance ~31, vertical coverage at target ~2*31*tan22.5=25.7, horizontal aspect maybe. Whole visible likely. If aspect narrow maybe horizontal coverage less than 20? At aspect 0.5 horizontal 12.8 not whole. Could set camera distance based aspect? Requirement whole terrain visible. Use camera (18,16,20), fov 50 maybe. For common. Could dynamically frame? Simpler camera (16,14,18) distance 27.8, fov 50 vertical 25.9, horizontal at aspect 1.5 38.8. At portrait aspect .5 horizontal 12.9 not whole. Could position farther (24,20,26) dist 40.6 vertical 37.8, horizontal at .5 18.9 slightly less. (26,22,28) dist 44, vertical 41, horiz 20.5 at .5. Whole. But whole terrain visible at typical. Use camera (22,18,24) maybe. Requirement likely screenshot landscape. Could implement resize adjust camera? But OrbitControls user. Initial whole visible. Use fov 45 and pos (24,20,26), target 0. dist 40.6 vertical 33.6, horiz at 0.5 16.8 not full. At aspect 0.75 25.2. Fine. Could use fov 55 pos (22,18,24) dist 37.3 vertical 38.8, horiz .5 19.4 almost. Use (24,20,26) fov 55 vertical 42.3, horiz .5 21.1. Good. Whole at aspect >=0.5. Fine.

Need renderer set pixel ratio maybe min(devicePixelRatio,2), antialias true. Append. Set clear color maybe sky. Shadow? not required. DirectionalLight castShadow optional but terrain receive. Could add shadows but no need. AmbientLight + DirectionalLight. Need lights. Directional position (10,20,8), intensity 2? Three r? Use 2.5 maybe. Ambient 0.8. MeshStandard with color white and vertex colors.

Need strict TS. OrbitControls import. Types. setAnimationLoop callback time number. Use clock? Requirement motion delta/elapsed not frame. There is no motion except controls damping. But use elapsed in loop maybe subtle? Could update controls. To satisfy use delta/elapsed time, define clock = new THREE.Clock(); animate(time) { const delta = clock.getDelta(); controls.update(); renderer.render...; if first...}. But controls.update doesn't need delta. "Motion must use delta/elapsed time, not frame counts." No motion. Could include elapsed for maybe light? But no need. Use elapsed = clock.getElapsedTime(); maybe not used triggers noUnused? tsconfig noUnused? strict doesn't include noUnused. But avoid unused. Could use delta to update controls? OrbitControls update accepts deltaTime optional in newer three? Type definitions maybe update(deltaTime?: number): boolean. Could call controls.update(delta) but damping is frame-based? Actually update deltaTime for autoRotate. Fine. But requirement updated every frame. Use const delta = clock.getDelta(); controls.update(delta); render. This uses delta. First frame ready after render. Need set ready after first frame rendered. Use let firstFrame = true; in loop render then if firstFrame { (window as any).__ready = true; firstFrame=false; }. Good.

Potential issue setAnimationLoop callback signature time: number, frame?: XRFrame. We can use (time: number) => but time unused. Use no param? setAnimationLoop(callback: XRFrameRequestCallback | null). Function with no args acceptable. But need delta. Use clock. `renderer.setAnimationLoop(() => { const delta = clock.getDelta(); controls.update(delta); renderer.render(scene,camera); ... });` Type okay. `controls.update(delta)` maybe types accept number? Need verify three version. Current @types/three OrbitControls update(deltaTime?: number): boolean. Fine. If older maybe update(): void; passing arg error TS2554. To maximize compile compatibility, call controls.update() no arg and use delta in a harmless way? Requirement motion use delta. Could use `const elapsed = clock.getElapsedTime();` and maybe animate light? But no motion. Use delta to update controls? likely okay. Since no package specified, current three. Use update(delta).

Need expose controls after creation. `(window as any).__controls = controls;`.

Need append canvas. `document.body.appendChild(renderer.domElement);`.

Need no other HTML. CSS? Can set body margin 0 via style? Page no HTML, but can set `document.body.style.margin = '0';` and overflow hidden. Fine. Canvas display block. Not external.

Need geometry positions count 128*128 = 16384. Index count cells 127*127*6 = 96774. Uint16 max index 16383 fits. setIndex with number[] maybe chooses Uint16. Good. Could use Uint32 but no need. `geometry.setIndex(indices);` accepted number[].

Need compute normals after set attributes and index. Vertex colors after heights. Need color attribute. Use Float32BufferAttribute.

Need min/max heights. First create positions and heights array. `const heights = new Float32Array(count);` fill. Then min max. Then colors. positions y set. Could fill positions x,z and y. Use loops.

Height function:
```
function terrainHeight(x:number,z:number): number {
 return (
  0.9 * Math.sin(x * 0.65) * Math.cos(z * 0.55) +
  0.7 * Math.sin((x + z) * 1.15) +
  0.4 * Math.cos(x * 1.9 - z * 1.6)
 );
}
```
Max 2.0. "amplitude about 2" yes.

Color:
```
const low = new THREE.Color(0x2f7d32);
const mid = new THREE.Color(0x8a5a2b);
const high = new THREE.Color(0xf5f5f5);
const color = new THREE.Color();
...
const t = (h-min)/(max-min || 1);
if (t < 0.5) color.copy(low).lerp(mid, t*2); else color.copy(mid).lerp(high,(t-0.5)*2);
colors[...] = color.r...
```
Green low brown middle white high. Good.

Need terrain mesh maybe `receiveShadow = true` but no shadows. Not needed.

Camera lookAt before controls. controls target set (0,0,0). enableDamping true. dampingFactor 0.06. minDistance maybe 5 maxDistance 80. maxPolarAngle Math.PI/2 - 0.05 to not go below. But camera above. Whole visible. `controls.update();`.

Resize:
```
function onResize() {
 const width = window.innerWidth; ...
 camera.aspect = width/height; camera.updateProjectionMatrix(); renderer.setSize(width,height);
}
window.addEventListener('resize', onResize);
```
Need maybe set pixel ratio on resize? no.

Renderer:
```
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setClearColor(0x87b7d9, 1);
document.body.appendChild(renderer.domElement);
```
Set scene background maybe color. `scene.background = new THREE.Color(0x87b7d9);` no external. Fog optional. No.

Need `window as any` exposures. In TS DOM lib. Fine.

Potential strict issue `renderer.setAnimationLoop` callback and `clock.getDelta`. fine.

Need "After first frame is rendered set ready true." We do.

Need maybe use `let firstFrame = true;` and after render. Good.

Need one complete TS file. Could include no comments? Fine.

Need ensure no built-in geometry for terrain. We only use BufferGeometry. No PlaneGeometry. Good.

Need code only in block. No explanation.

Let's craft final. But let's deeply consider compile strict with no `noUnusedLocals`; not issue. `time` not used. Use no param.

Potential `controls.update(delta)` type. If @types/three version maybe update(deltaTime?: number): boolean. Fine. If not, compile error. Could avoid risk by not passing delta and use delta in a no-op? Requirement "Motion must use delta/elapsed time, not frame counts." There is no motion. But they may inspect. Use `const delta = clock.getDelta();` and `controls.update();` then delta unused but strict noUnused false. But requirement maybe. Better use delta in controls update. Current three definitely supports optional delta. Since import addons current. Fine.

Could use `controls.update(delta);` and if returns boolean no issue.

Need `THREE.Color` set with hex. `new THREE.Color(0x2f7d32)`.

Need color attribute usage with MeshStandardMaterial. `vertexColors: true`.

Need geometry compute bounding sphere? computeVertexNormals. Mesh frustum culling uses bounding sphere computed automatically? BufferGeometry boundingSphere null, renderer computes. Fine.

Need index winding. Verify with coordinate. positions loops:
```
for (let j=0;j<N;j++){
 const z = -SIZE/2 + (j/(N-1))*SIZE;
 for (let i=0;i<N;i++){
  const x=...
  const y=...
  positions[offset]=x; positions[offset+1]=y; positions[offset+2]=z;
  heights[j*N+i]=y;
 }
}
```
Indices:
```
for j<N-1:
 for i<N-1:
  const a=j*N+i;
  const b=a+1;
  const c=a+N;
  const d=c+1;
  indices.push(a,c,b, b,c,d);
```
Cross up as computed. Good.

Need `geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));` positions Float32Array accepted. `new THREE.Float32BufferAttribute(positions, 3)` constructor accepts ArrayLike<number>. fine.
`geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));`
`geometry.setIndex(indices);`
`geometry.computeVertexNormals();`

Need maybe `geometry.computeBoundingSphere();` not required.

Lights:
```
const ambient = new THREE.AmbientLight(0xffffff, 1.2);
scene.add(ambient);
const dir = new THREE.DirectionalLight(0xffffff, 2.2);
dir.position.set(12,20,8);
scene.add(dir);
```
Maybe intensity too high with standard material and no tone mapping. Fine. Use 0.9 ambient, 2.0 directional. Colors visible. Renderer outputColorSpace default SRGB. Fine.

Need camera whole visible. `camera = new THREE.PerspectiveCamera(55, aspect, 0.1, 200); camera.position.set(24,20,26); camera.lookAt(0,0,0);`. Distance 40.6. FOV 55 vertical coverage 42.3. horizontal at aspect 0.5 21.1. Good. At aspect 0.4 16.9 not whole but okay. Could set camera farther (28,24,30) dist 47.7 vertical 49.7, horiz .4 19.9 almost. Use (30,26,32) dist 51.6 vertical 53.7, horiz .4 21.5. Whole at aspect .4. But terrain appears smaller. Fine. Use (26,22,28) dist 44.0 vertical 45.8, horiz .5 22.9. Good. At .4 18.3. Use fov 60 maybe. Camera (24,20,26), fov 60 vertical 46.9, horiz .5 23.5, .4 18.8. Good. Use fov 55. Typical.

Maybe "whole terrain visible" with camera angle and target. At (24,20,26) target 0, terrain extents projected. Should fit. Good.

Need controls maxPolarAngle maybe Math.PI/2 - 0.1. minPolar 0.1. target y 0. `controls.enableDamping = true; controls.dampingFactor=0.08; controls.minDistance=8; controls.maxDistance=80; controls.maxPolarAngle=Math.PI/2 - 0.05;` This prevents below. Fine.

Need `controls.update()` initial after target. Then animate.

Potential first frame ready after render. Good.

Need set body style. `document.body.style.margin = '0'; document.body.style.overflow='hidden';` Canvas style display block. Fine.

No external assets.

Final code block only. Ensure no markdown outside.