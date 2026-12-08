We need answer with single ts code block only. Need build complete TypeScript file compiling strict with imports three. Need create renderer append canvas body, size, resize, animation loop delta, expose globals, ready after first frame. Mini solar system requirements. Need no external assets. Need be careful physically based light intensity/decay: PointLight intensity maybe high due decay 2, distance 0. Use intensity e.g. 400? At distances 4,7,10 illuminance intensity/d^2. Three r155+ physically correct by default? PointLight intensity candela. MeshStandard. Need visible. Sun MeshBasicMaterial. Ambient weak. Planets orbit XZ plane. Each planet mesh position updated. Spin own axis. Moon child of planet mesh, orbit that planet. If moon child of planet mesh and planet spins, moon's local orbit rotates with planet spin, but okay "orbiting that planet". Could instead pivot child? Requirement explicitly planet.add(moon). If moon added as child and we update moon.position local each frame, planet rotation also affects. Fine. But if planet mesh rotates on own axis, moon local orbit plane rotates too. Still orbits.

Need whole system visible camera above side look origin. Distances 10, moon maybe 1.2. Camera at (0,18,22) maybe fov 50. Whole visible. Sun radius 1.2, planets .35-.55. Orbits maybe visual rings? Not required but nice. No external. Use line loops for orbits. All XZ plane. Need Y up. Use orbit angle. Planet positions x=cos(angle)*dist, z=sin(angle)*dist, y=0. Spin: rotation.y += spinSpeed*dt (own axis Y). Moon local position x=cos(moonAngle)*moonDist, y maybe 0.15? "orbiting that planet" in XZ local plane. moon y=0. Moon child. If planet rotates, moon orbit rotates. Fine.

Need strict TS. Types. `const clock = new THREE.Clock();` renderer.setAnimationLoop(() => { const dt = Math.min(clock.getDelta(), 0.05); ... renderer.render; if first frame ready; }); Need first frame rendered set ready after render. `let firstFrame = true;` after render if firstFrame { firstFrame=false; (window as any).__ready=true; }.

Need expose scene camera renderer after creation. Could before loop. Fine.

Need no HTML other than canvas. Body exists. Append. Canvas style maybe display block. no external.

Potential issue `renderer.outputColorSpace = THREE.SRGBColorSpace;` okay. toneMapping maybe ACES. PointLight physically based intensity. Set `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;` PointLight intensity 500, decay 2, distance 0. At d=4 illuminance 31, d=10 5. Standard material. Ambient 0.15. Sun basic. Planets visible. Point light at origin inside sun sphere. Does sun mesh block light? Three.js lights don't get blocked unless shadows, so okay. Sun mesh basic no shadows.

Need planets MeshStandardMaterial colors. Sun sphere. Maybe add glow? no external. Could add sprite? no. Keep simple.

Need orbits line loops with BufferGeometry points. All XZ plane y=0. Use LineBasicMaterial transparent opacity .25. Orbits not required but helps. Use `new THREE.EllipseCurve`? For XZ manually.

Need moon as child. `planet2.add(moon);` moon position local. Since planet2 mesh rotates, moon's position updated local. The moon's own spin optional. Requirement every planet spins; moon not necessarily. Could spin moon too.

Need camera aspect. `camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 200); camera.position.set(0, 16, 22); camera.lookAt(0,0,0);` whole system visible. At fov 50, distance ~27, vertical half extent 12.6, horizontal depends aspect. System radius 10 plus. At aspect narrow maybe horizontal half 12.6*aspect; if aspect <0.8 could clip. Typical. Could set camera (0,18,24), fov 55. Whole visible. For portrait aspect 0.5 horizontal half ~? distance 30, vertical half 15.6, horizontal 7.8, system radius 10 clipped. Need responsive maybe adjust camera distance based aspect? Requirement handle resize camera aspect + renderer size. Whole visible likely landscape. Could make camera farther (0,22,30), fov 50, distance 37, vertical half 17.3, horizontal at 0.5 8.6 still. Could on resize adjust? Not necessary but robust. Maybe set camera position based on aspect in resize to fit. But camera above side. Could compute distance. Simpler camera at (0, 20, 28), fov 55. At aspect 1 horizontal half ~? distance 34.4, tan27.5=.520, vertical 17.9, horizontal 17.9. Good. At portrait .5 horizontal 8.9, radius 10 slightly clip. Could set camera z 34 y24 distance 41.6 vertical 21.6 horizontal 10.8 at .5. Good. Whole visible. Camera (0,24,34), fov 55. Sun appears small but okay. Maybe (0,20,30) fov 60. distance 36, vertical 20.8, horizontal 10.4 at .5. Good. Use fov 55, pos (0,22,32), distance 38.8 vertical 20.2 horizontal 10.1 at .5. Fine. At aspect 0.4 clip. okay.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` resize update pixel ratio? handle. `window.addEventListener('resize', onResize);` onResize set size and aspect. Maybe pixel ratio too.

Need use delta elapsed not frame counts. Use clock delta. For orbit angles initial. `planet.userData.orbitAngle` etc but strict any okay. Better arrays typed.

Define interface PlanetData { mesh: THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>; distance:number; angle:number; speed:number; spin:number; } But moon child. `const planets: PlanetData[] = [];`. `planet2` variable. Need add moon after. `const moon = new THREE.Mesh(...); moon.position.set(1.2,0,0); planet2.add(moon);` Moon local orbit update. `moon.userData.angle`. Use separate variable `let moonAngle = 0; const moonDistance=1.2; const moonSpeed=2.4;` update `moon.position.set(Math.cos(moonAngle)*moonDistance, 0, Math.sin(moonAngle)*moonDistance);` Because child of rotating planet, local axes rotate. Fine.

Need planet spin own axis. `p.mesh.rotation.y += p.spin * dt;` But if mesh position set and rotation y. Good. Moon child rotates with planet. Moon orbit local. Fine.

Potential issue `planet.add(moon)` and then planet mesh rotation causes moon orbit. Requirement "moon added as child of planet mesh (planet.add(moon))" exact. Do.

Need sun point light at origin. `const sunLight = new THREE.PointLight(0xfff2cc, 600, 0, 2); sunLight.position.set(0,0,0); scene.add(sunLight);` In recent three physically correct default, intensity 600. At d=4 37.5. Good. Ambient 0.18. Tone mapping. Might be bright. Fine.

Need maybe `sun` MeshBasicMaterial color 0xffcc33. Add to scene. PointLight at origin. Sun sphere radius 1.1. Planets distances 4,7,10. Radii .45,.6,.7. Moon .18. Orbits line. Camera whole.

Need compile strict. `window as any` okay. `document.body.appendChild(renderer.domElement);`. `renderer.domElement.style.display = 'block';` okay.

Need import * as THREE from 'three'; no addons needed. Single code block.

Need be cautious with `THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>` generic works. `new THREE.Mesh(new THREE.SphereGeometry(...), new THREE.MeshStandardMaterial(...))` inferred. PlanetData mesh type. Good.

Need set `mesh.rotation.y` spin. Position y=0. Orbits line at y=0. Maybe line z-fighting with planets no.

Need `scene.add(...)` etc.

Need animation loop first frame. `renderer.setAnimationLoop(() => { ... });` It starts. `clock.getDelta()` first call maybe small. `const dt = Math.min(clock.getDelta(), 0.1);` If tab inactive. Good.

Need set ready after first render. `let hasRendered = false;` after render if !hasRendered. Set true. Good.

Need resize listener. `function onWindowResize(): void { camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(window.innerWidth, window.innerHeight); renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); }` Order pixel ratio before setSize maybe. Use setPixelRatio then setSize. Initial same. `renderer.setPixelRatio` before setSize. Fine.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight, false?)` default true updates style. Append. Fine.

Need no network. Good.

Need final only code block. Ensure no extra text.