We need respond single ts code block only. Need create complete TypeScript file. Must import Three as specified. One cube origin BoxGeometry MeshStandardMaterial, rotates X/Y continuous, ambient+directional, perspective camera visible, bg differs cube, delta time. Renderer appended body, size window, resize, setAnimationLoop, expose scene/camera/renderer, ready after first frame. No external assets. Strict compile. Need think potential strict issues.

Need produce only code block. Need ensure no DOM issues? TypeScript DOM libs assumed. We'll use const scene etc.

Need animate with clock delta. Use THREE.Clock, getDelta. Rotation around X/Y speed perhaps 0.5 and 0.8 rad/s. Continuous. Need first frame ready after rendered. Could in animate: renderer.render(scene,camera); if (!ready) { (window as any).__ready = true; } But window as any property assignment. Need perhaps declared variable firstFrameRendered = false. Set ready once after first render. Set animation loop animate. Renderer creation: const renderer = new THREE.WebGLRenderer({ antialias: true }); renderer.setSize(window.innerWidth, window.innerHeight); renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); document.body.appendChild(renderer.domElement). CSS? "page no other HTML" but can set style? Fine. Body default margin could affect? Canvas appended and set size. Could set renderer.domElement.style.display = 'block'; maybe no need. Background color distinct. Scene background = new THREE.Color(0x101820); cube material color 0xff7043 or 0x4488ff. Need lighting.

Camera at (3, 2.5, 4) lookAt origin. FOV 50. Near 0.1 far 100. Aspect window ratio. Renderer size. Resize handler.

Potential strict noUnused? Not specified tsc --strict only. No noUnused. Fine.

Need maybe use `const clock = new THREE.Clock();` and animate `const delta = clock.getDelta();` rotation.x += delta * 0.7; rotation.y += delta * 1.1. Frame independent. Could use elapsed? delta yes.

Need ensure first frame ready after renderer.render. `let hasRendered = false;` animate. `(window as any).__ready = true;` after first render. Could set only once.

Need expose after creation. "After first frame is rendered, set ready". Do so.

No external assets. Single cube only plus lights. No grid. Fine.

Need maybe if WebGLRenderer fails? no.

Potential issue "single cube at origin" yes mesh.position default 0. Geometry BoxGeometry(1.5,1.5,1.5). Material MeshStandardMaterial({ color: 0xff8a65, roughness: 0.35, metalness: 0.1 }). AmbientLight(0xffffff, 0.6). DirectionalLight(0xffffff, 2.2) position (4,6,3). Since MeshStandard physically correct? Three recent uses intensity. Fine. Could set renderer.toneMapping? no need. Background 0x0b1020. Camera sees.

Need only code block. Ensure TS syntax. `window.addEventListener('resize', onWindowResize);` function. `renderer.setAnimationLoop(animate);` animate signature maybe `(time: number)`? setAnimationLoop callback gets time, XRFrame optional. We can define `const animate = () => { ... }` accepted? Type `XRFrameRequestCallback | null`? Let's recall Three.js WebGLRenderer.setAnimationLoop(callback: XRFrameRequestCallback | null): void. XRFrameRequestCallback = (time: number, frame: XRFrame) => void. A zero-arg function is assignable to function with more args in TS (yes functions can ignore params). So okay. But use clock delta.

Need perhaps `renderer.setAnimationLoop(animate);` after expose. Fine.

Need strict compile: `const container = document.body;` no issue. `renderer.domElement.style.display = 'block';` HTMLCanvasElement style. Fine.

Potential issue import path `'three/addons/...'` none needed. Import * as THREE from 'three'; exact. Good.

Need no extra prose. Final code block only.

Let's craft concise.