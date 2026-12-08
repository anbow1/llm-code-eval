We need answer single ts code block only. Need create complete TypeScript file strict compiles, imports three and addons? User requires import * as THREE from 'three'; addons if needed. No addons needed. Need renderer append body, size, resize, setAnimationLoop, expose globals, ready after first frame. Plane 10x10 128 segments rotated flat XZ. ShaderMaterial custom vertex/fragment. Vertex displace y based on position and uTime. Since plane geometry lies XY initially, rotate mesh -PI/2 around X to lie XZ. In vertex shader position.xy are plane coords; displacement along local z? If rotate mesh, local z becomes world y (with -PI/2 rotation: local z maps world y? Rotation X -90: y' = z, z'=-y yes local z -> world y). So displace position.z += wave. Varying height = displaced z. Fragment mix deep blue to white foam based height. Need camera angled. Add maybe fog? no. Need color. Need ensure shader compiles WebGL2/GLSL1? ShaderMaterial default GLSL1. Use varying, gl_FragColor. Fine.

Need time update from elapsed. renderer.setAnimationLoop((time)=>...). time in ms. first frame ready after render. Could set ready after first render inside loop with boolean. Need delta/elapsed not frame counts. uTime = time*0.001. Maybe clock? setAnimationLoop time. Use elapsed. Motion uses time.

Need no external assets. No HTML other than canvas appended. CSS body margin 0 overflow hidden maybe via JS style. Since page no other HTML. We can set body style. Renderer antialias true. Camera at (7,6,9) lookAt(0,0,0). Plane 10x10 extends -5..5. Camera enough. Maybe position (8,7,10), fov 50. Waves visible. Need color height normalized. Vertex wave amplitude maybe 0.35. Height varying local z. Fragment smoothstep low/high. Deep blue vec3(0.01,0.08,0.35), high white vec3(0.95,0.98,1.0). Add foam threshold. Use varying vHeight. Normalize in vertex maybe vHeight = displacedZ / amplitude? But requirement pass height. Could pass actual height. Fragment uses smoothstep(-0.35,0.35,vHeight). Deep blue low, white high. Good.

Potential issue ShaderMaterial with rotated mesh and normals irrelevant. Need side DoubleSide? Camera above sees front? Plane default normal +z local, after rotate -90 normal +y? local +z -> world +y, so front visible from above. Fine.

Need TypeScript strict: no implicit any. setAnimationLoop callback time param typed number by types. (window as any). no issue. `const renderer = new THREE.WebGLRenderer({ antialias: true });` append. `document.body.appendChild(renderer.domElement);`. Set style. `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));`. Resize.

Need single code block nothing else. Ensure no markdown outside. Let's craft.

Need "After first frame is rendered, set ready true". In loop after renderer.render, if !ready. `let firstFrame = true;` closure. Set `(window as any).__ready = true; firstFrame=false;`. Expose before loop. Good.

Could use `renderer.setAnimationLoop((time) => { ... });` time maybe DOMHighResTimeStamp. uTime seconds. First frame time maybe. Good.

Need custom shaders strings. Vertex:
uniform float uTime;
varying float vHeight;
void main() {
 vec3 p = position;
 float wave1 = sin(p.x * 1.8 + uTime * 1.6) * 0.18;
 float wave2 = sin(p.y * 2.4 - uTime * 1.2) * 0.12;
 float wave3 = sin((p.x + p.y) * 3.0 + uTime * 2.0) * 0.06;
 float h = wave1 + wave2 + wave3;
 p.z += h;
 vHeight = h;
 gl_Position = projectionMatrix * modelViewMatrix * vec4(p,1.0);
}
Plane local y coordinate. after rotation maps world z negative. Fine.

Fragment:
uniform? no. varying float vHeight;
void main() {
 float t = smoothstep(-0.30, 0.30, vHeight);
 vec3 deep = vec3(0.005,0.05,0.25);
 vec3 shallow = vec3(0.02,0.35,0.65);
 vec3 foam = vec3(0.95,0.98,1.0);
 vec3 color = mix(deep, shallow, smoothstep(-0.3,0.05,vHeight));
 color = mix(color, foam, smoothstep(0.12,0.32,vHeight));
 gl_FragColor = vec4(color,1.0);
}
No tone mapping? ShaderMaterial toneMapped false maybe. Set `toneMapped: false`. Colors output linear? renderer outputColorSpace SRGB default, ShaderMaterial doesn't automatically convert? Three injects colorspace_fragment only if included? For ShaderMaterial, no automatic unless include. Colors may appear as raw. Fine. Could include `#include <colorspace_fragment>`? In r152+ uses colorspace_fragment. But compatibility maybe. Avoid. Deep blue visible.

Need camera angle. `camera.position.set(7.5, 6.5, 9.5); camera.lookAt(0,0,0);`. Plane 10. FOV 50. Good.

Need maybe `scene.background = new THREE.Color(0x050914);` no external. Fine.

Need renderer set clear color. `renderer.setClearColor(0x050914, 1);`.

Potential strict issue `window as any` okay. `document.body.style...`. `window.addEventListener('resize', onResize);` no cleanup needed.

Need no addons import. User hard rule says addons from three/addons if addons. Fine.

Final only code block.