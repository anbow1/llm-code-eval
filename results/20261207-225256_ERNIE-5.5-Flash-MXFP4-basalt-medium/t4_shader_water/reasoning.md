We need answer single ts code block only. Need create complete TypeScript file, strict tsc zero errors. Need Three.js import. No addons necessary. Requirements renderer appended, resize, setAnimationLoop, expose scene camera renderer, __ready after first frame, no external assets. PlaneGeometry 10x10 128 segments, rotated flat XZ. Custom ShaderMaterial GLSL vertex frag written. Vertex displaces based on position and uTime. Fragment color by height low deep blue high white foam, varying height. Update uTime elapsed. Camera angle. Need ensure shader compile. Need think about plane rotation and displacement. PlaneGeometry lies XY initially, rotate -PI/2 about X to lie XZ. Vertex shader receives position in local coords; if displace local z before model rotation, becomes world y. But shader varying height from local z displacement. Could also compute world position. Simpler: vertex uses position.z += wave based on position.xy and uTime; varying vHeight = position.z. Since model rotation maps local z to world y? Rotation x = -PI/2: local (x,y,z) -> world x, y =? Rotation matrix Rx(-90): y' = y cos - z sin? cos=0, sin=-1: y' = y*0 - z*(-1)= z; z' = y*(-1)+ z*0 = -y. So local z becomes world y. Good. vHeight local displacement. Fragment height normalized maybe range -? Need choose wave amplitude maybe 0.35? Plane 10. Camera at (6,5,7) lookAt origin. Waves clearly. Need deep blue low, white foam high. GLSL color mix smoothstep. Need ensure varying interpolation.

Potential issue tsc strict with shader strings? Fine. Need window any casts. Use `const clock = new THREE.Clock();` setAnimationLoop((time) => ...). Requirement motion delta/elapsed time. Use elapsed from clock getElapsedTime or time? Use clock.getElapsedTime. Update uniform. Render. First frame ready after render. Could set after renderer.render first time. `let firstFrame = true;` in loop after render if first set __ready true. Or `renderer.setAnimationLoop(() => { ... renderer.render(...); if (!ready) ...})`. Need after first frame rendered. Good.

Need create WebGLRenderer append canvas. Set pixel ratio maybe min(devicePixelRatio,2). Size. Camera perspective. Scene background maybe color. No lights.

Shader code:

vertex:
uniform float uTime;
varying float vHeight;
varying vec3 vWorldPosition? not needed.
void main() {
 vec3 p = position;
 float wave1 = sin(p.x * 1.8 + uTime * 1.4) * 0.18;
 float wave2 = sin(p.y * 2.3 - uTime * 1.1) * 0.12;
 float wave3 = sin((p.x + p.y) * 3.0 + uTime * 2.0) * 0.06;
 float h = wave1 + wave2 + wave3;
 p.z += h;
 vHeight = h;
 gl_Position = projectionMatrix * modelViewMatrix * vec4(p,1.0);
}
Maybe waves moving. Need height range -0.36 to 0.36. Fragment normalize with smoothstep(-0.35,0.35,vHeight). Color low deep blue vec3(0.01,0.08,0.35), high white vec3(0.95,0.98,1.0). Add mid cyan maybe. Requirements low deep blue high white foam. Could mix deep blue to cyan to white based height. But "color by height (low = deep blue, high = white foam)" can use mix. Use smoothstep. Add subtle stripes? No need. Need foam only high. `float h = smoothstep(-0.32, 0.34, vHeight); vec3 deep = vec3(0.005,0.03,0.18); vec3 mid = vec3(0.02,0.35,0.65); vec3 foam = vec3(0.95,0.99,1.0); vec3 color = mix(deep, mid, smoothstep(0.0,0.55,h)); color = mix(color, foam, smoothstep(0.65,1.0,h)); gl_FragColor = vec4(color,1.0);` This uses h already smoothstep? Better raw normalized `float heightMix = clamp((vHeight + 0.36)/0.72,0,1);` Then color. But varying vHeight actual. Use smoothstep. Need maybe color by height. Fine.

Need maybe `#include <common>`? not needed. ShaderMaterial GLSL1 default. `gl_FragColor` okay. Three injects precision? ShaderMaterial prepends precision. Fine.

Need TypeScript strict: `const container = document.body;` renderer.domElement style? Set display block maybe. Append. Handle resize. `window.addEventListener('resize', onResize);` no remove needed. Use `renderer.setSize(window.innerWidth, window.innerHeight);`. Camera aspect. `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Strict okay.

Potential tsc issue `renderer.setAnimationLoop((time: number) => { ...})` type accepts XRFrame? In three types `setAnimationLoop(callback: XRFrameRequestCallback | null): void;` callback `(time: number, frame?: XRFrame) => void`. Providing one arg okay? Function parameter bivariance? likely. Use `renderer.setAnimationLoop(() => { ... });` no time. Clock elapsed. Requirement use elapsed. Good.

Need first frame ready. `let hasRendered = false;` inside loop after render. `(window as any).__ready = true;` once. Could set `if (!hasRendered) { hasRendered = true; (window as any).__ready = true; }`.

Need maybe expose scene/camera/renderer before loop. yes.

Need no external assets. Good.

Need "ONE complete TypeScript file" code block only. We need ensure no markdown outside. final code block.

Let's consider if `THREE.ShaderMaterial` uniforms type. `uniforms: { uTime: { value: 0 } }`. update `(material.uniforms.uTime as { value: number }).value = elapsed;` Or `material.uniforms.uTime.value = elapsed;` Type uniforms is `{ [uniform: string]: IUniform }`, value any. Strict no issue. `const material = new THREE.ShaderMaterial({...})`.

Need camera at angle. `camera.position.set(6.5, 5.2, 7.5); camera.lookAt(0,0,0);` Plane 10x10 extends -5..5. Camera sees. Maybe position (7,6,8) fov 50. Good.

Need scene background color maybe `new THREE.Color(0x02040a)`. Fog? no.

Need renderer antialias true. `renderer.outputColorSpace = THREE.SRGBColorSpace;` optional. Shader colors maybe output. If outputColorSpace SRGB, ShaderMaterial output? Three may apply? Not automatically? Doesn't matter. Could omit to avoid color transform? No.

Need plane geometry `new THREE.PlaneGeometry(10, 10, 128, 128);` That's 129*129 vertices ~16k fine. Rotate mesh `mesh.rotation.x = -Math.PI / 2;`. Shader displacement local z. Good.

Potential issue varying `vHeight` from local z after displacement; because plane local y coordinate maps to world -z. Fragment uses height. Fine.

Need perhaps use `side: THREE.DoubleSide`? Camera above, plane front side after rotation? PlaneGeometry normal +z local. Rotate -90 around X: normal local +z -> world +y? Using earlier local z -> world y, so normal points +y, camera above sees front. Good. No need double side. But waves maybe. Fine.

Need "moving wave pattern based on position and float uniform uTime". yes.

Need "Update uTime every frame from elapsed time." Use clock.getElapsedTime. Note THREE.Clock autoStart true, first getElapsedTime starts. Good. Use delta? Requirement motion must use delta/elapsed time, not frame counts. elapsed qualifies. Could use `const elapsed = clock.getElapsedTime();`. Good.

Need maybe `renderer.setAnimationLoop` callback receives time but we use clock. Fine.

Need no use of `performance.now` etc.

Need tsc strict with DOM types. `document.body` possibly null? In TS lib DOM, `document.body` type HTMLElement (not null?) Actually `body: HTMLElement` maybe. `document.body.appendChild` okay. If strictNullChecks, document.body is HTMLElement. Fine.

Need maybe window as any. `(window as any).__scene = scene;` etc. Good.

Need final only code block. Use ```ts. No extra. Good.

Let's craft final. Ensure shader strings no backtick interpolation. Use template literals. GLSL `smoothstep` etc. Vertex shader varying. Fragment precision? ShaderMaterial adds precision. Fine.

Could include `gl_FragColor = vec4(color, 1.0);`.

Let's think if using `vHeight` normalized in fragment with `smoothstep(-0.34, 0.34, vHeight)`. Color:
```
float h = clamp((vHeight + 0.36) / 0.72, 0.0, 1.0);
vec3 deepBlue = vec3(0.005, 0.035, 0.20);
vec3 midBlue = vec3(0.02, 0.38, 0.72);
vec3 foam = vec3(0.96, 0.99, 1.0);
vec3 color = mix(deepBlue, midBlue, smoothstep(0.0, 0.55, h));
color = mix(color, foam, smoothstep(0.62, 1.0, h));
```
At low h=0 deep. High h=1 foam. Good. Maybe add slight height-based brightness? no.

Vertex waves max 0.36 exactly? 0.18+0.12+0.06=0.36. Good.

Could make waves more visible with amplitude 0.45? Requirement plane 10, camera. 0.36 enough. Maybe use 0.22+0.14+0.07=0.43. Fragment range adjust. Let's choose amplitude total 0.42: 0.22+0.14+0.06=0.42. vHeight range ±0.42. Fragment normalize ±0.42. Camera. Fine. Need "deep blue low high white foam". Use.

Maybe wave frequencies: p.x*1.6 + time*1.3, p.y*2.1 - time*1.0, (p.x+p.y)*2.8 + time*1.8. Good.

Potential issue plane geometry local coordinates x,y; after rotation, world z = -local y. Wave pattern based local x,y. Fine.

Need maybe `mesh.frustumCulled = false`? Not necessary, bounding sphere computed from flat plane, displacement small; camera sees. Could set false to avoid culling weird? Not needed. But safe? no.

Need render loop first frame. `let firstFrameRendered = false;` set after render. Good.

Need `window.addEventListener('resize', handleResize);` maybe use arrow. Good.

Need `renderer.domElement.style.display = 'block';` optional. Canvas appended. No other HTML. Good.

Need maybe body margin? no CSS. Canvas at 0,0. Fine.

Need if window innerWidth/height zero? no.

Let's final.