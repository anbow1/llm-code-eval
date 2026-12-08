We need answer single ts code block. Need implement complete file. Need obey all. Need think winding. Grid 128x128 vertices, 20x20 XZ centered origin. Indices two triangles per cell (127x127). Winding faces up +Y. Need determine winding in XZ with y up. Standard for grid where vertices ordered z rows, x cols. Let x increasing, z increasing. For triangle (i,j), (i+1,j), (i,j+1) vectors along +x and +z. Cross (dx,0,0) x (0,0,dz) = (0*0 - 0*dz? compute a=(dx,0,0), b=(0,0,dz), a×b = (0*dz-0*0, 0*0 - dx*dz, 0) = (0,-dx dz,0) down. So that order faces down. Need reverse: (i,j), (i,j+1), (i+1,j) => +z cross +x gives +y. Second triangle (i+1,j), (i,j+1), (i+1,j+1)? Need check. For cell p00=(i,j), p10=(i+1,j), p01=(i,j+1), p11=(i+1,j+1). Up winding triangles: (p00,p01,p10) and (p10,p01,p11). Check second: a=p01-p10=(-dx,0,dz), b=p11-p10=(0,0,dz). cross a×b = (a_y*b_z - a_z*b_y = 0 - dz*0=0, a_z*b_x - a_x*b_z = dz*0 - (-dx)*dz=dx dz, a_x*b_y-a_y*b_x=0) up. good. Or use index [a,c,b] etc.

Need height sum 3 sine/cos layers frequencies different amplitude about 2. Total amplitude "about 2" maybe heights within ±2. We can use y = sin(x*0.7)*cos(z*0.55)*0.9 + sin((x+z)*1.3)*0.55 + cos(x*2.1 - z*1.7)*0.35. This total ~1.8. Need colors green low, brown middle, white high. Vertex color by height. Need normalize based min/max. Colors perhaps green [0.15,0.55,0.15], brown [0.55,0.35,0.18], white [0.95,0.95,0.92]. MeshStandardMaterial vertexColors true roughness 1 maybe metalness 0. Need lighting ambient + directional. Camera above angle whole terrain visible. Terrain 20x20, camera e.g. (16, 14, 18) looking at 0,0,0. FOV 45, aspect wide. Whole visible? 20 x 20 diagonal ~28.3. At distance sqrt(16^2+14^2+18^2)=27.5, vertical FOV 45 covers height at distance ~22.8; terrain projected maybe enough. Camera angle. Could set (18,16,20) distance 31.4. Or (18,16,18). OrbitControls target (0,0,0). Min/max distance maybe 8 to 60. enableDamping. Renderer antialias, setPixelRatio? Requirement size from innerWidth/innerHeight. setPixelRatio maybe min(devicePixelRatio,2) acceptable. Need append canvas to body. No other HTML. body margin? Can set style. Need use setAnimationLoop. Motion delta/elapsed. Controls damping updated every frame. We can use clock.getDelta and maybe elapsed. Render loop controls.update(delta?) OrbitControls update accepts deltaTime optional? In recent three update(deltaTime?) yes. But to compile with types, controls.update(delta) likely accepted. Need ensure three version? No package specified. Use standard. `controls.update(delta);` accepted in current. But compatibility? Three r160 OrbitControls update(deltaTime = null) yes. If types older maybe update(): void only? Could call controls.update(); and use elapsed for something? Requirement motion must use delta/elapsed, not frame counts. We can call controls.update(delta) if accepted. To be safe, `controls.update();` doesn't use delta. But no actual motion except damping. Need use delta/elapsed. Could animate slight light? Better use clock.getDelta and elapsedTime, update directional light position with elapsed maybe. But whole terrain static. They require motion use delta/elapsed. We can use `const delta = clock.getDelta(); const elapsed = clock.elapsedTime; controls.update(delta);` and perhaps directional light intensity subtle? But no need. Ensure first frame ready after render. Use let firstFrame = true; renderer.setAnimationLoop(() => { ... renderer.render(scene,camera); if (!ready) { (window as any).__ready = true; } }); Need set after first frame rendered. Fine.

Need compile strict. Need no unused? tsc strict doesn't include noUnusedLocals unless specified. But clean. Need type window any. Need import * as THREE. Addons. Need create scene camera renderer. Need expose before? after. Need handle resize. Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` and camera aspect. On resize.

Need terrain BufferGeometry hand-made. `const geometry = new THREE.BufferGeometry();` positions Float32Array count*3, colors. index maybe Uint32Array? 128*128=16384 <65535 so Uint16Array okay. setIndex accepts BufferAttribute or number[]. Could use `geometry.setIndex(indices);` with number[] but 97k indices memory okay. Better `geometry.setIndex(new THREE.BufferAttribute(indices, 1));` indices Uint32Array? `new THREE.Uint32BufferAttribute(indices,1)`? Need import. `geometry.setIndex(new THREE.BufferAttribute(indices, 1));` with Uint32Array. Strict okay. Or `geometry.setIndex(indices);` where number[] accepted. Use number[] simple. But 127*127*6=96774 numbers, okay. Need computeVertexNormals.

Need colors by height. Need know min max first. Could generate positions and heights array. Compute min/max. Then color. Or use fixed mapping y from -2 to 2. Better compute min max. Need set color attribute. Use `new THREE.Float32BufferAttribute(colors,3)`. MeshStandardMaterial({vertexColors:true, roughness:0.9, metalness:0.0, flatShading:false}). Need maybe side? default front. Up winding.

Need background color. Fog? optional. No external. Could add scene.background Color. Add lights. Directional position (10,18,8), intensity maybe 2.2? Ambient 0.8. Three newer physically correct lights? MeshStandard with intensity. Fine. Could add hemisphere? Requirement Ambient + Directional only? It says AmbientLight + DirectionalLight. Add exactly those, no extra maybe. Use ambient 0.7, directional 2.0. Renderer toneMapping? optional. Need no external.

Potential issue with vertex colors and color space. Colors are linear? Three Color setRGB expects linear? Not critical.

Need maybe use `THREE.Color().setRGB` or setHSL. Height mapping. We'll create low/mid/high colors and lerp. Use temp Color. For each vertex:
```
const t = (heights[i] - minHeight)/(maxHeight-minHeight || 1);
const color = new THREE.Color();
if (t < 0.5) color.copy(lowColor).lerp(midColor, t*2);
else color.copy(midColor).lerp(highColor, (t-0.5)*2);
colors...
```
Green low, brown middle, white high. Need white high. Good.

Camera above terrain at angle whole visible. Camera (16,14,18) maybe. Need whole terrain visible. Let's calculate. Camera at (16,14,18), target (0,0,0), distance 27.6. FOV 45 vertical. At target plane, vertical extent 2*d*tan(22.5)=22.9. Terrain vertical projected due tilt maybe. Horizontal aspect likely >1, width 20. Should fit. But camera tilted, far edge maybe. Use (18,16,20), distance 31.2, vertical 25.8. Good. Set camera fov 45, near 0.1, far 200. Position (18,16,20). Orbit target maybe (0,0,0). Whole terrain visible. If window portrait aspect <1, horizontal FOV smaller and width 20 might not fit. Requirement handle resize, whole terrain visible maybe initial. Could adjust camera based aspect? Not necessary but perhaps set camera position farther if aspect narrow. But window typical. Could set camera (20,18,22) distance 34.6. Better. Terrain 20x20. At distance 34.6, vertical 28.7, horizontal for 16:9 51. Good. At portrait 0.5 horizontal 14.3 <20. Could adjust on resize? Could set camera fov 50 and position (22,20,24) distance 38.3. Whole terrain likely. But "Camera above terrain at an angle, whole terrain visible." We can choose (18,16,20) and controls target. Fine.

Need renderer setAnimationLoop. `const clock = new THREE.Clock();` In loop:
```
const delta = clock.getDelta();
const elapsed = clock.elapsedTime;
controls.update(delta);
directional.position.x = 10 + Math.sin(elapsed*0.1)*2; // motion? not needed and could alter light. But uses elapsed. 
renderer.render(scene,camera);
if (!hasRendered) { hasRendered=true; (window as any).__ready=true; }
```
Need first frame ready after render. Good.

Potential TS strict issue: `const indices: number[] = [];` and `geometry.setIndex(indices);` okay. `geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));` positions number[] okay. `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));` okay. `geometry.computeVertexNormals();`.

Need renderer canvas style. `renderer.domElement.style.display = 'block';` append. Body margin maybe `document.body.style.margin = '0';` and overflow hidden. No other HTML. Fine.

Need expose `(window as any).__scene = scene;` etc. Could expose controls. `(window as any).__controls = controls;`.

Need maybe add `renderer.outputColorSpace = THREE.SRGBColorSpace;` available. Could avoid compatibility. `renderer.toneMapping = THREE.ACESFilmicToneMapping;` okay. But strict no issue. Need no external assets.

Need compile with tsc --strict. Imports from three/addons path types? package includes. Good.

Need answer only code block. Ensure no explanatory text. Let's craft.

Potential nuance: Grid 128x128 vertices means segments 127. 20x20 units centered origin. x = -10 + (i/(N-1))*20; z = -10 + (j/(N-1))*20. Vertex order row-major j then i. positions push x,y,z. Indices as above. Need ensure index winding. Let's verify with actual coordinates. p00 (x,z), p10(x+dx,z), p01(x,z+dz). Up triangle [p00,p01,p10]. Cross (p01-p00)=(0,dy?,dz), (p10-p00)=(dx,dy?,0). Cross y = a_z*b_x - a_x*b_z = dz*dx - 0 = positive. Good. Second [p10,p01,p11]. p01-p10=(-dx, ..., dz), p11-p10=(0,...,dz). y = a_z*b_x - a_x*b_z = dz*0 - (-dx)*dz = positive. Good.

Need height function. Let's define:
```
function terrainHeight(x:number,z:number): number {
 return (
   Math.sin(x * 0.65) * Math.cos(z * 0.55) * 0.95 +
   Math.sin((x + z) * 1.15) * 0.55 +
   Math.cos(x * 1.9 - z * 1.45) * 0.35
 );
}
```
Max possible 1.85. "amplitude about 2" yes. But sum can reach 1.85. Maybe scale 1.05? 0.95+0.55+0.35=1.85. Fine. Could use 1.0+0.6+0.4=2.0. Use 1.0,0.6,0.4. Different frequencies. Good. Height range [-2,2]. Use:
```
Math.sin(x*0.7)*Math.cos(z*0.6)*1.0 +
Math.sin((x+z)*1.25)*0.6 +
Math.cos(x*2.1 - z*1.7)*0.4
```
Total 2.0. Good.

Need color thresholds. t normalized. Low green, mid brown, high white. Use `const lowColor = new THREE.Color(0x2f7d32);` etc. But color values in sRGB? Fine. White `0xf5f5f0`. Middle `0x8b5a2b`. Could use `new THREE.Color().setRGB(0.18,0.48,0.16)` etc. Use hex. Need vertex colors in linear? Three Color from hex converts? In newer three Color.setHex with colorSpace SRGB? Default? Not critical.

Need ambient + directional. Maybe `const ambient = new THREE.AmbientLight(0xffffff, 0.9);` `const sun = new THREE.DirectionalLight(0xffffff, 2.2);` position (12,20,8). Add. Maybe shadows? Not required, no. Could enable shadows? no.

Need controls: `const controls = new OrbitControls(camera, renderer.domElement); controls.enableDamping = true; controls.dampingFactor = 0.06; controls.target.set(0,0,0); controls.minDistance=8; controls.maxDistance=60; controls.maxPolarAngle = Math.PI*0.49;` This prevents below terrain. But "whole terrain visible" maybe maxPolar. Fine. `controls.update();` before loop? yes. Need update every frame. `controls.update(delta);` If types accepts. To be safest compile across versions, call `controls.update();` but requirement motion delta. Could use `controls.update(delta);` likely. Let's check @types/three OrbitControls update signature. In three r180, `update(deltaTime?: number): boolean;` yes. In older @types maybe `update(): void;`? If tsc with current package likely. But no package. We need produce code that compiles with strict. Could avoid passing delta to update and use delta for something else. Requirement "Motion must use delta/elapsed time, not frame counts." Since no motion except damping, but we can animate directional light with elapsed. `controls.update();` still damping is frame-based? OrbitControls damping uses internal? Actually update() with no delta uses fixed? It multiplies by damping factor per call, frame-based. But requirement likely general. To satisfy, use `controls.update(delta);` and maybe fallback? Can't overload. Could call `controls.update(delta);` accepted by current. Good.

Need maybe set `renderer.setAnimationLoop(animate);` and animate signature no args. Use clock. `const clock = new THREE.Clock();` `let firstFrame = true;` In animate:
```
const delta = clock.getDelta();
const elapsed = clock.elapsedTime;
controls.update(delta);
sun.position.x = 12 + Math.sin(elapsed * 0.15) * 2;
sun.position.z = 8 + Math.cos(elapsed * 0.12) * 2;
renderer.render(scene,camera);
if (firstFrame) { firstFrame=false; (window as any).__ready = true; }
```
But moving light might be unnecessary. It uses elapsed. Good. However `sun.position` changes, but target default origin. Fine. Does this violate no motion? no. Could keep static and use elapsed for subtle? Fine.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` This uses window. On resize maybe update pixel ratio? not necessary. Requirement size renderer from innerWidth/innerHeight. `renderer.setSize(window.innerWidth, window.innerHeight);` yes. On resize same.

Need maybe `window.addEventListener('resize', onResize);` and cleanup? no.

Need expose after creation. `(window as any).__scene = scene;` etc. Could expose before animate. Fine.

Need no external assets. Good.

Need ensure `document.body.appendChild(renderer.domElement);` no other HTML. Good.

Need maybe body style margin 0. `document.body.style.margin = '0';` `document.body.style.overflow = 'hidden';` okay. Canvas display block.

Need code only.

Let's produce final.