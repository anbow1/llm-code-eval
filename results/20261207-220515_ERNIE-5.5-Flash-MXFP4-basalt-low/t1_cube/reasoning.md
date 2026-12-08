We need answer single ts code block only. Need satisfy all. Need create one complete TS file. Import three. Renderer append. strict compile zero errors. Need expose. Animation loop delta. Cube rotates X/Y. Ambient + directional. Camera visible. Background different. No external. __ready after first frame. Need be careful TypeScript strict and THREE types. setAnimationLoop callback time param number maybe XRFrame optional? Type signature likely (time: number, frame?: XRFrame) => void. We can use (time) =>. Delta compute. First frame rendered then ready true. Could set a boolean firstFrame. In loop delta = first? 0 : (time-last)/1000; last=time. rotate. renderer.render. if !ready set ready true. But requirement after first frame rendered set ready. Good.

Need maybe handle tab delta huge? Clamp? Frame independent. Use delta. Could clamp to 0.1 to avoid huge jumps but still delta. Fine. Use const clock? Better manual.

Need no HTML. document.body append. Set body margin? not necessary canvas display block maybe style. No external. Use window inner. camera aspect. cube MeshStandardMaterial color e.g. 0xff6b35, background 0x101820. Ambient 0xffffff intensity maybe 0.6; directional 0xffffff 2.0 position (3,5,4). In newer three physically correct lights intensity. Fine.

Need cube at origin. rotation.x += delta * 0.7; rotation.y += delta * 1.1.

Need renderer setPixelRatio maybe min device. setSize. append. camera z 4.5. fov 50. near .1 far 100. lookAt origin.

Strict compile: `const renderer = new THREE.WebGLRenderer({ antialias: true });` okay. `renderer.setAnimationLoop((time: number) => { ... });` Type may accept. `(window as any).__scene = scene;` etc.

Potential issue `let lastTime: number | null = null;` and first frame. ready false. `const delta = lastTime === null ? 0 : Math.min((time - lastTime) / 1000, 0.1);` lastTime = time. rotate. render. if (!ready) { ready = true; (window as any).__ready = true; } But variable ready maybe `let hasRendered = false`. after render set. Good.

Need perhaps first frame delta 0 means no rotation first frame but continuous after. Fine.

Need renderer canvas style maybe `renderer.domElement.style.display = 'block';` no issue.

Need resize listener. `window.addEventListener('resize', () => {...});` camera.aspect. updateProjectionMatrix. renderer.setSize.

Need output only code block. No explanation. Ensure single ```ts.