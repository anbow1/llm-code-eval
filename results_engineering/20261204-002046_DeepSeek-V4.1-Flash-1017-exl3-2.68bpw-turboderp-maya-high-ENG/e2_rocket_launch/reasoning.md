We need to write a single TS file using Three.js with addons. Need to be careful with imports and strict typing. Use three/addons/objects/Sky.js? Sky addon exists: 'three/addons/objects/Sky.js'. UnrealBloomPass, EffectComposer, RenderPass, OutputPass maybe.

Need to make sure tsc --strict compiles: with three types. Careful with noImplicitAny etc. Everything typed.

Need to expose window.__rocket etc.

Let's plan.

Scene setup:
- renderer: WebGLRenderer antialias, setPixelRatio(min(devicePixelRatio,2)), setSize, shadowMap enabled, toneMapping ACESFilmic, exposure ~0.9, outputColorSpace SRGB.
- append canvas to document.body, style margin 0, overflow hidden.

Camera: PerspectiveCamera(50, aspect, 0.1, 1e7 maybe far 2e7). Near for pad scenes 0.5, far large.

Lights: DirectionalLight sun with shadows, hemisphere light, ambient.

Sky: maybe a custom shader sky sphere driven by altitude, easier to control than Sky addon. Requirement says atmospheric scattering in the sky (e.g. Sky addon or own shader). We can implement a shader sphere: gradient from horizon haze to zenith blue at ground, fading to black at altitude, with sun glow. Also stars: Points with random positions on sphere, opacity driven by altitude.

Ground: Procedural canvas texture for land/scrub. Big plane for land, ocean plane beyond, horizon. Pad concrete with texture, flame trench, tower lattice, masts, roads, buildings.

Rocket: group with cylinder body 3.7 m diameter, height ~70 m total. Build with cylinders: first stage ~42 m tall, interstage darker band, second stage, fairing tapered. Use CylinderGeometry(1.85,1.85,h). Position at pad: rocket base y=0? Pad top y=0? Let's set ground plane y=0, pad top y=2, rocket base at y=2 perhaps. Rocket group origin at its base; rocket sits with base at y=0 local. In the world, rocket.position = (0, padTop, 0). Simulated altitude h is height above pad? state().alt is altitude m; let's have alt be height above the pad (ground). Rocket base world y = padTop + alt.

Physics simulation:
- m0=550000, dry=220000, burnTime=200.
- thrust T0 = 1.3*m0*g0 = 1.3*550000*9.81 ≈ 7,014,150 N.
- mass during burn: m = m0 - (m0-dry)*t/burnTime after clamp; after burn dry.
- thrust limited to 3*m*g0 and zero after burn. So T = min(T0, 3*m*g0) while burning else 0.
- Pitch: 0 at liftoff; after 10 s grow reaching 0.5 rad at 150 s and never decreases. Define pitch(t): t<=10 => 0; t>=150 => 0.5; else smoothstep from 0 to 0.5 over 10..150? "starts to grow (a gravity turn), reaching about 0.5 rad at 150 s". Use pitch = 0.5 * smoothstep(0,1,(t-10)/140) maybe. Never decreases; after 150 remains 0.5? Could continue gravity turn after? Requirement says reaching about 0.5 at 150 and never decreases. Keep 0.5 constant after, or slowly grow. Better keep 0.5 constant after 150 to satisfy. Actually more realistic to keep increasing, but spec says "about 0.5 rad at 150 s and it never decreases". We can grow to 0.5 and hold.
- Equations: vertical accel = (T/m)*cos(pitch) - g(h). Horizontal accel = (T/m)*sin(pitch). Horizontal velocity integrate. Velocity vertical can go negative? Rocket cannot go below pad: if alt <=0 and vy<0, set alt=0, vy=0.
- Integration with substeps max 0.02 s. Use semi-implicit Euler. dt possibly large; substeps.
- acc returned net vertical acceleration. speed speed magnitude.
- trail: one point per step() call, world points of the rocket. Push {x,y,z}. "keep the same array object" on reset: trail.length = 0. Step pushes point per call (not per substep). Use rocket base or center? World point of rocket; use position of rocket body center maybe. Trail should be contrail behind rocket; use rocket's base or center. We'll push a point at rocket position + some offset. Use state alt for y plus padTop.
- paused boolean.
- speed: default time scale; 1 for t<10, then 10. viewer choice keys 1/2/3 set x1/x10/x30. Need state().speed returns current. Define speedValue: if userSpeed !== null use userSpeed else (t < 10 ? 1 : 10). reset clears userSpeed. Also display speed. Buttons.
- __rocket object typed.

Render loop:
- clock delta. If not paused: step(min(delta,1/30)*speed).
- update rocket transform from state.
- camera: low near pad looking up at liftoff. Once rocket clears tower (alt > ~80 m?) transition to chase camera close to rocket within ~100 m. Smooth camera motion. Use lerp of positions and lookAt target.
  - Low camera: position (18, 4, 22), look at rocket mid.
  - Chase: offset from rocket: choose a position relative to rocket maybe behind and side, distance ~60-90 m, following up. Need scale: rocket 70 m tall; within 100 m. Use offset vector (e.g. 55, 30, 55) rotated? At high altitude, camera near rocket so ground recedes. We need see plume and coast. Camera position = rocket center + offset in some direction; look at rocket center plus slight offset. Smooth with exponential lerp.
  - Transition after alt > 90 m (clears tower ~ 90 m). Blend factor based on altitude.
  - At high altitude, keep chase offset; camera far/near adjust? near 0.5 far 1e7 okay.
- Sky altitude: fade sky to black, stars opacity.
- Plume: create particle system / sprites for smoke and flame. Flame mesh: cone/cylinder with additive shader, length grows with altitude; flicker light PointLight.
- Clouds from many soft sprites (points with canvas radial texture). Use THREE.Points with custom ShaderMaterial? Easier: sprite texture via canvas, then many THREE.Sprite objects? Hundreds of sprites fine. But strict TypeScript and performance. Use Points with custom shader that has size attenuation and soft circular alpha. For smoke: PointsMaterial with map = canvas texture, transparent, depthWrite false, blending Normal. Points size large. But PointsMaterial size in world units? With sizeAttenuation true, size is in pixels? Actually size is in world units scaled. Could use custom ShaderMaterial for better control. Simpler: use InstancedMesh of planes with billboard? Maybe sprites are easier: THREE.Sprite with SpriteMaterial(map). But 200 sprites okay. Each smoke puff has position, velocity, life, scale. Update per frame. Use soft radial gradient canvas texture with white->transparent, plus maybe noise. SpriteMaterial color and opacity. But each sprite needs own opacity/scale; can set material per sprite (clone) but expensive. Use one texture and per-sprite material? We can use a custom shader with instanced billboards.

Alternative: use THREE.Points with ShaderMaterial: attributes position, size, alpha, color. Vertex shader gl_PointSize = size * (300.0 / -mvPosition.z) maybe. Fragment samples a soft circle computed procedurally (`smoothstep`). Need a texture for soft cloud? Procedural circle with fbm noise? We can compute in fragment shader using gl_PointCoord and a noise function to appear soft. Use alpha = smoothstep(0.5,0.0,length(p)) * noise. Good.

For smoke, use many particles emitted at liftoff, rolling sideways then rising. We'll maintain arrays of SmokeParticle {pos, vel, age, life, size, rot?}. Use Points geometry with dynamic attributes updated each frame. For simplicity, use BufferGeometry with position, size, alpha, color attributes. ShaderMaterial vertex/fragment. Update arrays and set needsUpdate. Limit ~600 particles.

Flame plume: Use a cone mesh with additive shader or simple MeshBasicMaterial with vertex colors? Better custom shader with gradient. Could use a cone geometry oriented downward (rocket base) with additive blending, plus inner core. Scale with altitude and throttle. Also Mach diamonds via a few small glowing spheres in the plume. Flicker light.

At altitude: plume grows longer/wider as air thins. Implement plumeLength = base * (1 + alt/20000) maybe capped; plume width similarly grows. Since rocket climbs fast, at 100 km plume huge. Use length = 25 + alt*0.002? Need not too huge. Let's define: at ground ~30 m, at 100 km ~ 300 m. Use scale factor grow = 1 + alt/30000 maybe. Hmm.

Contrail: trail points from rocket, draw line with BufferGeometry and LineBasicMaterial white transparent; line should widen? Could use Line with vertex colors alpha? Use a tube? A line is fine but "visible white contrail". Use a Line with linewidth (ignored) but visible. Maybe use a Points trail as small puffs along trail? Requirement says drawn from trail points. Use Line geometry updated from trail. Use white semi-transparent. The trail persists and drifts slowly: we can store trail points and add drift offset over time? But trail array is required to keep points world. We can render trail from trail points with a slight lateral drift applied in rendering? Simpler: draw line from trail points; drift can be simulated by updating rendered positions using elapsed offset. But trail should stay; "drifts slowly" maybe add drift to line material? Could store render positions separate. Let's make a TrailLine with points from trail, and in update, offset x,z by a small function of age? Maybe not essential. Could apply a global drift to the rendered geometry positions: shift older points downwind slowly. To keep simple: use a custom shader? I'd rather create a line with positions from trail points, and also add a second wider line with points offset slightly. But requirement mostly about visuals.

Maybe use trail points to emit small sprite puffs? But trail one per step, step called per frame with speed, so at 10x, positions skip. Trail line is fine.

Stars: Points with random positions on a huge sphere radius e.g. 5e6? Camera far 2e7. Stars opacity based alt >70 km ramp to 100 km. Use PointsMaterial size 2, sizeAttenuation false? Actually with huge radius, point size attenuation weird. Use sizeAttenuation false, depthWrite false, transparent, opacity. Put stars in sky group attached to camera? Simpler: create points on sphere radius 1e6 centered at origin; camera moves up, but sphere huge. Since camera moves to 100 km, stars sphere radius should be ~1e7 and far >. Use far 2e7. Set stars at radius 5e6. Render additive. Opacity set.

Sky shader sphere: radius 8e6, BackSide, uniforms topColor, horizonColor, bottomColor, sunDirection, altitudeFactor. Actually we want altitude-driven. Could use a huge sphere with shader computing gradient based on normalized direction y. At low altitude: horizon pale blue-white, zenith blue. At high: black. Use uniform uAltitude = alt. Mix.

Need handle camera inside sphere always. Sphere radius 5e6 but camera at 100 km, fine. Far 2e7.

Atmosphere aerial perspective: fog. Use scene.fog = new THREE.FogExp2(color, density). But fog affects sky sphere? ShaderMaterial fog false. For ground and objects, fog with color that shifts with altitude (pale blue at ground, black at space). Update fog color based on altitude? At altitude, fog color should black-ish. Use scene.fog.color.lerp. But Fog affects distant ocean etc. Fine.

Ground: Large plane 20000 x 20000 at y=0 with procedural texture. Could make land plane 10000x10000 with green scrub canvas texture repeated. Ocean plane further east (positive z?) Let's set coordinate: pad at origin. Atlantic Ocean on horizon behind pad. Choose ocean to the east: x large positive? Put ocean plane from x=1500 to 8000? We'll create a huge ocean plane at y=-1 maybe, color dark blue, at z? Let's define: ground land is a plane 12000x12000 centered at (0,0,0) with texture. Ocean is a plane 20000x20000 at y=-0.5 positioned x=12000? Hmm. Simpler: make a circular land disc of radius 6000 around origin (green), and a giant ocean plane at y=-1 covering beyond, but land disc occludes near. Ocean plane 40000x40000 at y=-2, color. Land disc radius 6000 so horizon ocean visible beyond 6 km. But from low camera, ocean horizon behind pad maybe visible. Add a coastline? Could just have ocean plane large beneath land plane? Land plane 8000x8000 at y=0; ocean plane 40000x40000 at y=-1.5; from camera, ocean visible beyond land edges. Choose ocean to +z? Put land plane 12000x12000, ocean plane huge. The edges at 6 km appear distant/hazy. Fine. But "Atlantic Ocean on the horizon behind the pad" — camera at origin looking at rocket (up), ocean behind pad direction. Set ocean starting at z = -4000? Hmm.

Better: Use a large land plane 16000x16000 at y=0, and ocean plane 60000x60000 at y=-2, so ocean visible beyond land edges in all directions. But horizon distance at 4 m eye height is ~7 km; land plane edge at 8 km so land fills to horizon; ocean not visible from low camera. Need ocean visible behind pad: place pad near coast, with ocean starting e.g. 1200 m in -z direction. Land plane covers z from -? We can make land plane 4000x4000 centered at (0,0,2000) so it extends z from 0 to 4000? Wait pad at origin; coast behind at z negative. Let's set land region: a big plane covering x [-6000,6000], z [-800,8000] (coast at z=-800). Ocean beyond z<-800. That's more complex but doable with two planes.

Maybe simplest: land plane 12000x12000 centered at (0,0,4000) so it spans z from -2000 to 10000, x ±6000. Ocean plane 60000 at y=-1 spans z -30000..30000, visible where land absent. From camera looking toward rocket (up), ocean is behind if camera positioned south of pad looking north? We can position low camera at (25, 4, 30) looking at rocket; ocean at z negative would be behind camera. Requirement "Atlantic Ocean on the horizon behind the pad" from the view of the pad. If camera looks from south toward north, ocean behind pad is north (z negative). Then low camera at +z looking toward -z. Rocket at origin. So ocean at z<-2000. Land spans z>-2000. So land plane centered at (0,0,4000), size 12000 -> z from -2000 to 10000. Coastline at z=-2000. Ocean beyond. Good. Low camera at (25,4,40) looking at rocket (0,35,0) direction roughly -z and up, ocean behind rocket at z=-2000 visible above horizon. Good.

Land texture: canvas 512x512 with green/brown noise, repeat 200. Use MeshStandardMaterial roughness 1.

Roads: a few dark thin planes with markings. Buildings: low boxes with gray materials around 500-2000 m away. Could add some.

Pad: concrete pad 120x120, thickness 1.5 at y=0.5? Top at y=2? Let's set pad top y=0.8 maybe. Rocket base at y=padTop=1.0. Flame trench: a dark recessed rectangle in pad, e.g. BoxGeometry(16,1,40) dark inside, or use a dark plane on top with lower y. Perhaps create a trench cut: use two concrete slabs leaving a gap? Simpler: add dark box at center lower than pad, with smoke emitting from both ends. Rocket sits above trench on a launch mount? We can place rocket base at y=2.0 with a launch mount (steel supports). But physics uses altitude above pad. Let's set padTop = 1.0, rocket base world y = padTop + alt. Trench is at y ~0.6 dark. Rocket base at 1.0.

Launch tower: lattice tower next to rocket. Build with cylinders/boxes? Use thin BoxGeometry struts forming a lattice tower ~85 m tall, 8 m x 8 m square, at x=-12, z=0. Need many struts. Could build procedurally with helper functions for lattice: vertical columns, horizontal rings every 6 m, diagonal braces. Use InstancedMesh? Simpler use Group with Mesh boxes. Maybe ~200 meshes okay. Use BoxGeometry(0.3, length, 0.3) for vertical and diagonal. For diagonal, use cylinder between points or box with rotation. Could create a helper `createStrut` that uses CylinderGeometry radius 0.2, length, oriented between two points. But many geometries/material shared. Use one material.

Lightning masts: tall lattice masts ~100 m with small lattice structure; 4 around pad. Could use simple tapered cylinders plus cross braces, or just tall thin lattice. Create `makeLatticeMast` with triangular lattice.

Rocket:
Group. Body: CylinderGeometry(1.85,1.85,42) at y=21. White MeshStandardMaterial. Interstage darker band at y=42? First stage height 42, interstage 6 m dark gray, second stage 14 m white, fairing 8 m tapered. Total 70. Let's stack:
- engine section (y 0-3): dark gray cylinder 3.7 diam, 3 m, with 9 nozzle cones at base.
- first stage tank y=3..40 (37 m) white.
- interstage y=40..46 (6 m) dark gray / black.
- second stage y=46..60 (14 m) white with band.
- fairing y=60..70 (10 m) white, tapered cone/ogive. Nose fairing maybe cylinder + cone.
Also add grid fins near top? maybe.
Markings: Canvas texture with flag and "SpaceX"? We can draw a US flag and lettering "FALCON" maybe. No external fonts; use canvas default fonts. Create a 512x512 canvas with white background, draw a flag rectangle with stripes, blue canton with stars, and text "FALCON 9" vertically? Then apply as a decal onto a plane attached to body. Use a Mesh with PlaneGeometry(4,8) position on side of cylinder. Or use the texture on the body cylinder? Better create plane slightly offset from cylinder surface facing outward. Use `MeshStandardMaterial({map: decalTexture, transparent:true})`.

Engine nozzles: 9 small cones pointing down at base. Each ConeGeometry(0.45,1.2,12) rotated? Cone points up by default? ConeGeometry apex at +y? Actually ConeGeometry has apex at top (+y). To make nozzle bell, use CylinderGeometry(0.25,0.5,1.2,12,1,true) open ended, black metal. Position around base.

Flame: Create a group at rocket base (local y=-1?) attached to rocket. The plume extends downward. Use cone geometry with apex at top? We want plume from engine downward. Use CylinderGeometry with radiusTop small, radiusBottom larger? Actually plume expands downward. Create a cone geometry with radiusTop 0.2, radiusBottom 3, height 1, open-ended, rotated? CylinderGeometry(0.2,3,1,16,1,true) with origin centered; position y=-0.5 so top at 0 and extends down to -1. Scale y by length. MeshBasicMaterial additive, vertex colors? Use ShaderMaterial gradient based on uv.y. Add inner core cylinder. Add mach diamonds as small bright spheres inside.

For engine plume flicker: point light at rocket base, intensity flicker.

Smoke particles: emitted at pad around base, rolling sideways out of trench (along x? The trench runs z? Let's define trench along z from -25 to 25, width 12 in x. Smoke rolls out along +x and -x? "roll sideways out of the flame trench along the ground". If trench runs along x, smoke exits along ±x. Let's set trench along x: dark recessed box length 50 in x, width 14 in z. Rocket at center. Smoke emits at x ±20, y=1.5, z random ±5 and moves outward along x then rises.
At liftoff, spawn many smoke particles each frame. Use particle arrays. For rendering, use Points with BufferGeometry attributes. Up to 800.

Trail contrail: line geometry with trail positions. Use LineBasicMaterial white opacity 0.5. Add slight drift by offsetting render positions based on index/age? We can maintain `trailDrift` not needed. We'll draw line from array. Also maybe use points for width? Line okay.

Stars: create 3000 stars on sphere radius 4e6. Shader? Use PointsMaterial size 3, sizeAttenuation false, color white, transparent, opacity updated. Since far 2e7, okay. But points with sizeAttenuation false are in pixels, good.

Sky shader: Use a big sphere with ShaderMaterial. Need uniforms for sun direction and altitude. Vertex passes world position; fragment: normalize direction; compute y = dir.y. At ground: horizon color pale #cfe3f0, zenith #3a7bd5. At high: mix to black. Use exponent. Add sun disk maybe. Use `uAlt` normalized (alt/100000). `vec3 groundSky = mix(horizon, zenith, pow(max(y,0),0.5));` and `spaceSky = vec3(0.0)` but near horizon at altitude maybe dark blue. Mix by `smoothstep(0,1, alt/100000)`. Also camera below horizon: use bottom color. Add haze near horizon: mix with pale. Add sun glow using dot(dir, sunDir). Use a sun disc.

Actually sky sphere follows rocket altitude? It's centered at origin; camera at high altitude inside sphere, direction computed from world position - sphere center? If sphere huge radius 5e6 and camera at 100 km, negligible. Good.

Fog: use FogExp2 with color updated: at ground pale blue, at high dark. But fog affects ocean/land and maybe rocket? Rocket near camera; at high altitude fog density should decrease. Update `scene.fog.density = 0.0002 * (1 - altFactor)` maybe. At ground, 0.00018? Aerial perspective 8 km distance -> exp(-(0.00018*8000)^2?) FogExp2 density 0.0002, at 8km factor exp(-1.6^2)=0.077 strong. Good. At high altitude, zero.

Camera and controls: no OrbitControls required. Use own smooth camera. Maybe allow pointer? Not needed. Buttons overlay: create DOM elements for speed buttons and overlay. Need style. The page has no other HTML, we can create overlay with document.createElement. Good.

Testing ready: set __ready after first frame. Use flag.

Need `window.__scene`, `__camera`, `__renderer` immediately.

Types: declare global? Use `(window as any)`. For __rocket, assign typed object; TypeScript: interface RocketSim. `const rocketSim: RocketSim = {...}` then `(window as any).__rocket = rocketSim;`. But state function returns typed.

Need careful with `THREE.Points` attributes updates. Use `Float32Array` typed.

Potential compile issues:
- `new THREE.BufferAttribute(array, 3)` okay.
- `attribute.needsUpdate = true`.
- `renderer.setAnimationLoop((time: number) => {...})` signature `(time: number) => void`? In three types, `setAnimationLoop(callback: XRFrameRequestCallback | null)`. Actually WebGLRenderer.setAnimationLoop(callback: XRFrameRequestCallback | null). Its signature `(time: number, frame?: XRFrame) => void`. Using `(time: number) =>` is fine.
- `renderer.outputColorSpace = THREE.SRGBColorSpace`.
- Sky addon not used, custom shader.
- EffectComposer imports: 'three/addons/postprocessing/EffectComposer.js', RenderPass.js, UnrealBloomPass.js, OutputPass.js. Types included in three? The addons have d.ts? three package includes types for addons? Usually `three/addons` types are in examples/jsm with .d.ts? In modern three with `@types/three`? The import path 'three/addons/...' maps to examples/jsm; TypeScript may not have types unless `three/examples/jsm` types exist. The prompt says compile with tsc --strict, likely with three types and addons typed. We'll assume. Need to avoid `Sky` addon maybe.

Postprocessing: EffectComposer(renderer), RenderPass(scene, camera), UnrealBloomPass(new THREE.Vector2(w,h), strength, radius, threshold), OutputPass(). setSize on resize. composer.render().

But using composer with camera far 2e7 and bloom may be heavy. Fine.

Need ensure CSS style body. Create style element or set style on body. Use `document.body.style.margin = '0'; overflow hidden; background black`.

Overlay: create div with position absolute, top left, monospace, color white, text shadow, pointer-events none; speed buttons at bottom or top right. Buttons need pointer-events auto. Create a container.

Speed logic:
- `viewerSpeed: number | null = null`.
- `currentSpeed()` returns viewerSpeed ?? (state.t < 10 ? 1 : 10).
But after reset viewerSpeed null.
- keys 1/2/3 set viewerSpeed = 1/10/30.
- Buttons set viewerSpeed and update display.
- The render loop computes speed each frame, step(dt*speed).

But note: state().speed returns current value. Since speed depends on t, at t<10 returns 1 even if viewer chose? Spec: "It is 1 for the liftoff (t < 10 s) and then 10, unless the viewer chose a speed: keys 1,2,3 set x1, x10, x30. state().speed returns the current value; reset() clears the viewer's choice." So viewer choice overrides even at t<10? "unless the viewer chose" yes. So if viewer chose 30, returns 30 even at t<10. Good.

Physics details:
State object fields:
```
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; }
```
`vel` could be vertical velocity? Requirement state(): { t, alt (m), vel (m/s), acc (net vertical acceleration), pitch, speed }. So vel is vertical velocity. Track horizontal velocity separately internally (vx). speed magnitude = sqrt(vel^2 + vx^2).
At reset: t=0, alt=0, vel=0, acc=0, pitch=0, vx=0. trail length 0.
Step(dt): if dt<=0 return? clamp. Use substeps max 0.02. `let remaining = dt; while (remaining > 0) { const h = Math.min(0.02, remaining); ... remaining -= h; }`
Integrate:
```
const tMid = t + h/2;
const m = massAt(tMid);
const thrust = tMid < 200 ? Math.min(T0, 3*m*g0) : 0;
const pitch = pitchAt(tMid);
const gLocal = gAt(alt);
const aVert = (thrust/m)*Math.cos(pitch) - gLocal;
const aHoriz = (thrust/m)*Math.sin(pitch);
vel += aVert*h;
vx += aHoriz*h;
alt += vel*h;
x += vx*h; // horizontal position; choose x direction.
if (alt < 0) { alt=0; if(vel<0) vel=0; }
t += h;
```
But if rocket starts on pad, altitude positive due to thrust, okay. Need horizontal position maybe x = horizontal distance. We track `posX`. At reset posX=0. Rocket world x = posX? For a gravity turn, thrust tilted; rocket moves downrange. We need orientation of rocket? We could rotate the rocket model to pitch angle. In real gravity turn, rocket pitches over; its axis pitches. We can set rocket rotation around z? Let's set rocket tilt in +x direction: rotation.z = -pitch? If pitch is angle from vertical toward +x, rocket's local up axis tilts toward +x by pitch. Rotation around z by -pitch tilts +y toward +x? For rotation around z, a vector (0,1,0) rotates to (-sin, cos, 0) for positive angle? Rotation matrix z: x' = x cos - y sin = -sin for y=1, so positive rotation tilts top toward -x. To tilt toward +x, rotate by -pitch. So `rocketGroup.rotation.z = -pitch`. But the plume is attached to rocket group so tilts as well. Position base: world position = (posX + pad?; padTop+alt; 0). Actually if rocket rotates around its base, its center shifts. Fine. We'll set group position to (posX, padTop+alt, 0). Rocket group origin at base? We built mesh with y from 0 upward. So rotation about base. Good.

But if rocket tilts, the group origin at base and body extends along tilted axis. Good.

However physics `alt` is vertical altitude of base. Fine.

Trail points: push {x: posX, y: padTop+alt, z: 0}? "world points of the rocket" one per step call. Could use center of rocket: base + rotated up * 35? Simpler use base point. But contrail should be behind rocket; base is okay. Maybe use rocket center (y + 35*cos, x + 35*sin?) Let's use a fixed point at body center transformed by rocket group? We can compute after updating rocket transform: `rocketGroup.localToWorld(new Vector3(0,35,0))` but trail needs in sim step independent of render. Could approximate: point = {x: posX + Math.sin(pitch)*35? Actually tilted rocket center. Let's use base point for simplicity. The requirement just says points of the rocket. Base is part of rocket.

Trail drift: We can apply in render line: keep `trailPoints` and create render positions with slight drift based on point index/time? Simple: use trail directly. Might be acceptable. But "contrail stays in the sky and drifts slowly." We can implement drift by adding a small offset to line vertices over time. Store `trailRenderOffsets`? Or recompute positions from trail with drift: for index i, age = t - timeAtPoint? We don't store times. Could store a parallel times array. But trail required array of points, can have extra hidden array `trailTimes`. On step push time. For rendering, offset x by wind * (t - pointTime), z by windZ. Use `wind = 0.5 m/s` low, higher? That would drift. We can add a subtle drift. But trail points are frozen in world per spec; rendering can offset. We'll maintain `trailTimes: number[]`. On reset clear. But "trail: array of {x,y,z} world points" no time. Extra internal okay. In render, update line geometry positions: for each point, offset x += 0.2 * (t - time) maybe cap? But if time large, old trail drifts far; realistic. Use small 0.8 m/s. At 500 s, old points drift 400 m, okay.

But line geometry with maybe thousands of points. Trail one per frame; at 60fps and speed 10, flight 200 s sim -> 1200 points. Fine.

But if paused, step not called, trail not grow. Good.

Rocket clearing tower: tower height ~85 m. Camera transition when alt > 100 m. Low camera position: (30, 6, 55) looking at rocket center. At alt=0, rocket center y=36, camera look up. Chase camera: offset = (60, 25, 60)? Distance sqrt(60^2+25^2+60^2) ~88. Good within 100. But as rocket ascends, camera follows. Use `chaseOffset = new THREE.Vector3(55, 18, 55)`. Actually if rocket tilts downrange (+x), camera offset relative to rocket. We want see rocket and Earth. Use offset (70, 15, 70) distance ~100. Hmm. Maybe (55, 25, 55) distance ~82. Look at rocket center (body y+35 transformed). Camera smooth. At altitude, camera near rocket, seeing Earth below if camera above and behind? Offset with positive y means camera above rocket; looking down at rocket and Earth? To see Earth's curve, camera should be above rocket looking back? If camera is 25 m above rocket center and 55 m behind, look at rocket, Earth below visible. Good.

Smooth camera: each frame compute desired position; `camera.position.lerp(desired, 1 - Math.exp(-k*dt))`. But if dt small, use k ~2. For lookAt target, use a smooth target vector lerp. Use `camera.lookAt(smoothTarget)`. Need initialize on reset perhaps. If rocket jumps due to high speed, smoothing may lag. But okay.

At liftoff, low camera near pad. Once alt > 100, transition to chase. Use blend factor `smoothstep(90, 250, alt)`. Desired position = lerp(lowPos, chasePos, blend). But chasePos depends rocket. If blend starts at 90, rocket center at 125, chase offset. Low camera at ground. At alt 90, low camera still. Then smoothly moves. At alt 250 fully chase. Good. Also at high altitude, low camera no longer relevant.

But if reset while camera high, need smoothly reset? Maybe on reset, snap camera to low. We can set a flag `resetPending`? Simpler: on reset, set camera.position to low camera, smoothTarget to rocket center. But reset is called externally; render loop can detect state.t < previous? Maybe not. We can attach reset function to also set camera? __rocket.reset is defined in sim; we can make it call a callback `onReset`. Since we create both, define `simReset` and inside reset set `cameraSnap = true`. But camera variables declared later. We can define a mutable `let snapCamera = false;` and in reset set true. Then in animation if snapCamera, set positions directly. Good.

Need overlay update each frame: T+ time, alt km, velocity (speed m/s), speed x. Use `state()`.

Rocket animation:
- `rocketGroup.position.set(posX, padTop + alt, 0)`, rotation.z = -pitch.
- Plume visibility only if t < burnTime and maybe throttle. After burn, no plume. But upper stage? Our model has one plume only. Fine. After burn zero.
- plume length grows with altitude: `const airFactor = 1 + alt / 30000;` base length 40? At ground 40 m. `plume.scale.set(widthFactor, length, widthFactor)`. Since geometry height 1 and origin at top? Need design.

Let's build plume group:
```
const plumeGroup = new THREE.Group();
plumeGroup.position.y = 0; // attach at rocket base
const plumeMat = new THREE.ShaderMaterial({... additive, transparent, depthWrite:false, side: DoubleSide});
const plumeGeo = new THREE.CylinderGeometry(0.35, 2.5, 1, 24, 1, true);
// Cylinder centered at y=0; radiusTop at +0.5, radiusBottom at -0.5? Actually CylinderGeometry radiusTop, radiusBottom, height. So top (y=+h/2) radiusTop small, bottom (y=-h/2) radiusBottom large, expands downward. Good.
const plume = new THREE.Mesh(plumeGeo, plumeMat);
plume.position.y = -0.5; // top at 0, bottom at -1
plume.scale.set(1, 30, 1); // bottom at -30
```
But scaling y by 30 makes top at 0 and bottom -30. Good. Width scaling scales radius too. Use separate x/z scale.

Shader for plume: use uv.y (0 at bottom? CylinderGeometry uv v=0 bottom? Usually v from 0 at bottom to 1 at top maybe). We can use local position. Simpler use ShaderMaterial with varying vUv, fragment: alpha = smoothstep(0.0,1.0,vUv)?? Need bright near top (engine) and fade down. Cylinder uv.v: for side, v is 0 at bottom to 1 at top? I think CylinderGeometry generates uv with v = 1 - (y/height+0.5)? Not sure. Could use world/local y. Pass `vPos` from position in geometry. Fragment: alpha = smoothstep(-0.5, 0.5, vPos.y)?? Hmm.

Alternative use MeshBasicMaterial with vertexColors and a gradient texture? Could generate a canvas gradient texture and map onto cylinder. But cylinder UV may not match. Use ShaderMaterial with `varying vec3 vLocal;` `vLocal = position;` fragment: `float t = (vLocal.y + 0.5); // 0 bottom, 1 top`; intensity = smoothstep(0.0, 0.2, t) * (1.0 - t)? Actually bright near top (engine), fade to bottom. `float core = smoothstep(0.0, 0.35, t);`? Let's define: For cylinder, top at +0.5, bottom -0.5. We want alpha ~1 at top, fading to 0 at bottom. `float a = smoothstep(0.0, 0.6, vLocal.y + 0.5);` But at bottom (-0.5) a=0, top (0.5) a=1. Actually `smoothstep(0.0,0.6, t)` with t from 0 to1 gives bright top. Good. Also radial edge fade? use normal? For cylinder, side edges not radial. Add noise flicker in fragment with time uniform. Color mix from white-yellow at top to orange at bottom. Use `mix(vec3(1.0,0.3,0.05), vec3(1.0,0.95,0.7), pow(t,2.0))`. Additive.

Add inner core cylinder radius small, material brighter.

Mach diamonds: add 3-4 small spheres with MeshBasicMaterial white/yellow additive at y positions along plume. Or just a few emissive spheres attached to plume group, reposition based on length. They should flicker. Fine.

Point light: at rocket base, color orange, intensity high at liftoff, flickers. It should move with rocket. Add to rocketGroup. Intensity = burning ? (alt low ? 8 : 0?) Three light intensity units with physically correct? renderer.useLegacyLights? In modern three, lights use physical units. Maybe set intensity 2000? Need visual. PointLight decay default 2. Set distance 300, intensity 5000? Let's use `new THREE.PointLight(0xffaa55, 0, 400, 2)` and set intensity to maybe 10000 * flicker, but with decay 2 at 50 m intensity falls. To light pad around 20 m, intensity 20000? Hmm. In three r155+ default `useLegacyLights=false`; point light intensity in candela. Directional light intensity 3. For a flame, set intensity 2e6? Could be too bright/bloom. Use 5000 and distance 0. At 20 m, received ~5000/(20^2)=12.5, very bright. Good. Use 20000 for dramatic. But bloom threshold. We'll use 2000? Let's test mentally. Directional sun intensity 3. Point at 10 m with 5000 -> 50 units, too high. Use 1000 -> 10. Use 500. We'll set base 600, flicker ±50%. It lights pad. Fine.

Smoke particles:
- Manage arrays:
```
interface Puff { pos: THREE.Vector3; vel: THREE.Vector3; age: number; life: number; size: number; color: THREE.Color; }
const puffs: Puff[] = [];
const MAX_PUFFS = 700;
```
At each frame if burning and alt < 500 maybe emit; emission rate depends. Use accumulator `smokeAccumulator += dt * (alt<200 ? 80 : ...)`. But step is called at speed; render loop should spawn based on real time or simulated? Use real dt for visuals. We can emit when state.t < 20 or while rocket near pad: `if (state.t < 30 && !paused)` emit. Use real frame dt. Spawn at trench ends: pos x = ±(12+Math.random()*8), y=1+random*3, z=random ±8. Velocity outward x ±(6..18), z random ±3, y small. Age 0, life 8-15 s, size 8-20 m. They roll sideways then rise: velocity y increases with age? We can in update: `p.vel.y += 0.6*dt`, `p.vel.x *= drag`, etc. Also expand size. Fade alpha.
- Also emit at rocket base as it rises, steam trail? For ascent, plume smoke? Maybe not; contrail line.

Rendering puffs: Use Points with attributes: position (vec3), size (float), alpha (float), tint (vec3). ShaderMaterial:
vertex:
```
attribute float size;
attribute float alpha;
attribute vec3 tint;
varying float vAlpha;
varying vec3 vTint;
void main() {
  vec4 mv = modelViewMatrix * vec4(position,1.0);
  gl_Position = projectionMatrix * mv;
  gl_PointSize = size * (300.0 / max(1.0, -mv.z));
  vAlpha = alpha;
  vTint = tint;
}
```
But size in world units and gl_PointSize scaling: `size * (renderer height? / -mv.z)`. Standard formula: `gl_PointSize = size * (scale / -mv.z)` where scale = renderer.getSize height / (2*tan(fov/2)). We can pass uniform `uScale`. Set in resize: `uScale = window.innerHeight / (2 * Math.tan(fov*PI/360))`. Actually gl_PointSize in pixels. If size is world units, projected pixel size = size * (height / (2*tan(fov/2))) / (-mv.z). So set uniform `uPixelScale = height / (2*tan(fov/2))`. Then gl_PointSize = size * uPixelScale / max(1.0, -mv.z). Good. But Points size may be huge; clamp maybe in shader? Use min(gl_PointSize, 800.0). Fine.
fragment:
```
float d = length(gl_PointCoord - 0.5);
float a = smoothstep(0.5, 0.0, d);
// add noise? Use simple hash based on gl_PointCoord?
a *= vAlpha;
a *= 0.7 + 0.3 * sin(...)? Hard.
gl_FragColor = vec4(vTint, a);
```
Need soft. Add radial falloff. Maybe use `float a = pow(max(0.0, 1.0 - d*2.0), 2.0);` Good.
Also depthWrite false, transparent, blending Normal. But smoke should be white/gray, not additive. Use NormalBlending. For many overlapping, alpha. Sorting issue; disable depthTest? Use depthTest true, depthWrite false. Points sort not per particle but overall. Fine.
Need vertex shader with `uniform float uPixelScale`.
Set `geometry.setAttribute('position', new THREE.BufferAttribute(posArray,3))` etc. Max count. Update arrays each frame, set drawRange.

Need handle buffer sizes if puffs > MAX, remove oldest. Use while puffs.length > MAX shift. Use arrays fixed length MAX. Update.

Color: white to light gray, with a warm tint near flame. Use tint.

Puffs fade: alpha = (1 - age/life)^1.5 * maybe 0.5. Size grows: size = initial * (1 + age*0.3). Position update.

At liftoff, also "blinding white-yellow core at the nozzles fading to orange" handled by plume. "Mach diamonds" with spheres. "flickering light from plume that lights the pad and rocket" point light. "large billowing white steam and smoke clouds that roll sideways out of the flame trench along the ground and then rise" puffs.

Ascent plume grows longer and wider as air thins: plume scale based on alt. At ground maybe length 35, width 2. At 100 km length 300, width 20. Use `air = 1 + alt/25000`, length = 35 * min(air, 8); width = 1 + alt/40000; but at ground width 1. At 100 km width 3.5? "wider". Fine.

Contrail: Line geometry. Update positions from trail points with drift. Need a `Float32Array` large enough. Since trail length unknown, create max? Use dynamic buffer: allocate e.g. 20000 points *3. Trail max one per frame; flight could be minutes at 60fps ~ 200s sim at 30x -> 6.6s real? Actually flight burn 200 s sim. At speed 30, real ~6.7 s, 400 frames. At speed 1, 200 s real 12000 frames. Could be 12000 points. Allocate 20000. Use `setDrawRange(0, count)`. In update, copy trail points with drift. But if trail grows beyond, okay. Use dynamic `BufferAttribute` with max 30000. If more, skip oldest? We can cap. Use `const maxTrail = 20000;` If trail length > maxTrail, only use last maxTrail points. Draw line. Actually trail is array of points; could be large but fine. Use line geometry with max 40000. Memory 480KB. Fine.

But requirement trail one per step call. We'll push in step. In render update line from trail. At reset trail.length = 0.

Trail line at high altitude: white contrail. Material `LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.55, depthWrite:false})`. Maybe use additive? White.

Stars: create with random directions. Need visible above 70 km and clearly above 100. Use `stars.material.opacity = smoothstep(70000, 100000, alt)`. But stars are points on sphere; if opacity 0 at ground. Good. Also can scale size.

Sky shader details. Let's write:

```
const skyGeo = new THREE.SphereGeometry(4_000_000, 32, 16);
const skyMat = new THREE.ShaderMaterial({
 side: THREE.BackSide,
 depthWrite: false,
 fog: false,
 uniforms: {
   uSunDir: { value: new THREE.Vector3(0.4,0.6,0.2).normalize() },
   uAlt: { value: 0 },
 },
 vertexShader: `
 varying vec3 vDir;
 void main() {
   vDir = normalize(position);
   gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
 }
 `,
 fragmentShader: `
 uniform vec3 uSunDir;
 uniform float uAlt;
 varying vec3 vDir;
 void main() {
   float altF = clamp(uAlt / 100000.0, 0.0, 1.0);
   float y = clamp(vDir.y, -1.0, 1.0);
   vec3 horizon = vec3(0.72, 0.82, 0.90);
   vec3 zenith = vec3(0.16, 0.38, 0.72);
   vec3 groundCol = mix(horizon, zenith, pow(clamp(y,0.0,1.0), 0.45));
   groundCol = mix(vec3(0.85,0.88,0.82), groundCol, smoothstep(-0.2,0.05,y));
   vec3 spaceCol = vec3(0.0);
   // at high altitude, sky black but horizon still slightly blue near 0? 
   float spaceMix = smoothstep(0.0, 1.0, altF);
   vec3 col = mix(groundCol, spaceCol, spaceMix);
   // sun glow
   float sun = max(dot(normalize(vDir), uSunDir), 0.0);
   col += vec3(1.0,0.9,0.7) * pow(sun, 500.0) * (1.0 - spaceMix*0.8);
   col += vec3(1.0,0.85,0.6) * pow(sun, 8.0) * 0.08 * (1.0 - spaceMix);
   gl_FragColor = vec4(col, 1.0);
 }
 `,
});
```
But at high alt, the sphere around camera still shows black. Good. At 70km, spaceMix=0.7 -> mostly black. Stars opacity ramp. Good.

Need add sun disc? The glow suffices.

Ocean: MeshStandardMaterial color 0x1a3f5c roughness 0.15 metalness 0.0. Could add a simple shader with waves? Not required. Maybe use a plane with texture? We can use a procedural canvas texture with blue noise. But okay. Add large plane 60000 rotated -PI/2 at y=-1.5, position z=-? It will show beyond land. Land plane at y=0, ocean at y=-1, z from -2000. Use land plane 20000x20000 centered (0,0,8000) so covers z -2000 to 18000 and x ±10000. Ocean plane 80000x80000 centered (0,-2,-10000) maybe covers all; land occludes near. Ocean plane y=-1 maybe. But land plane is above. Good.

Land texture: canvas 512:
```
ctx.fillStyle = '#3d5a2a'; fill;
for many random dots with greens/browns...
```
Add roads: dark lines planes. Buildings: boxes. Use a group.

Pad concrete texture: canvas with gray base and noise cracks. Use MeshStandardMaterial map, roughness 0.9. Pad box 140x2x140 at y=0? Top at y=1.0 if box height 2 centered y=0. So top y=1.0. Good. Pad position y=0 (center), height 2 -> top 1. Rocket base at padTop=1.

Flame trench: dark box (40 x 1.5 x 14?) Actually cut into pad. Use a BoxGeometry(50, 1.2, 16) at y=0.4? It would be above pad? To look recessed, place dark box with top at y=0.8 below pad top 1.0. Material black. Add glowing orange plane inside maybe. Smoke exits at x ±25. The trench is along x. Fine.

Launch mount: steel structure at center. Rocket base at y=1.0; maybe add a launch mount ring at y=0.5, but rocket sits on it. Add four hold-down clamps.

Lattice tower: next to rocket at x = -12, z=0, height 85. Build with shared material dark gray. Use `makeStrut(a,b,radius=0.25)` that creates cylinder between points. Helper:
```
function strut(a: THREE.Vector3, b: THREE.Vector3, radius: number, mat: THREE.Material): THREE.Mesh {
 const dir = b.clone().sub(a);
 const len = dir.length();
 const geo = new THREE.CylinderGeometry(radius, radius, len, 6);
 const mesh = new THREE.Mesh(geo, mat);
 mesh.position.copy(a.clone().add(b).multiplyScalar(0.5));
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());
 return mesh;
}
```
Need shared geometry? It creates many geometries; fine. Use BoxGeometry? Cylinder okay.

Build tower with verticals at 4 corners, horizontal rings every 5 m, diagonals. Use group. For each level y=0..85 step 5, add horizontals on each side, diagonals alternating. Could be ~4*17 + 4*17 + 4*17 = 204 meshes. Fine.

Lightning masts: 4 at positions (80, 0, 40), (-80,0,40), (80,0,-50), (-80,0,-50). Height 100. Build simple lattice: 3 legs? Could use a tapered cylinder plus crossbars. Use a group with 4 vertical struts and rings every 8 m, maybe thin. Keep simpler: use a narrow lattice tower function with width 3, height 100. Might add ~100 meshes each; 4 = 400. Total fine.

Buildings: low boxes at random positions around pad. Use BoxGeometry with gray/white, some roofs. Add roads: dark planes at y=0.02.

Vegetation: ground texture enough. Maybe add some low bushes (InstancedMesh of spheres) around? Not necessary, texture gives green scrub. Could add a few trees as dark green cones? But from low camera, ground plane texture repeated. Fine.

Rocket markings: create canvas texture:
```
const c = document.createElement('canvas'); c.width=512; c.height=1024; ctx...
ctx.fillStyle='#f4f4f4'; fill; maybe transparent? We want decal with flag and text. Use transparent background to overlay.
draw flag at top: x=40,y=80,w=180,h=110, stripes red/white, blue canton with stars.
ctx.fillStyle='#111'; font='bold 72px sans-serif'; fillText('FALCON', ...) rotate? 
```
Then plane geometry 3.2 x 8? Place on side of cylinder at y=25, x=1.86? Cylinder radius 1.85, plane facing +z? The rocket body is vertical, side surface at z=1.85. A plane with normal +z at z=1.86, width 3.5, height 8, centered y=25. Rotate? PlaneGeometry lies in XY plane, normal +z. Good. Place at (0,25,1.86). Texture transparent. Use `MeshBasicMaterial`? Use MeshStandardMaterial map transparent, alphaTest? Use `transparent: true`, `polygonOffset` maybe. It will be flat on cylinder tangent but okay.

Need maybe two decals on both sides? Add one on +z and one on -z with rotation Y PI. Fine.

Rocket colors: white body #f2f2f2, dark band #222, interstage #2a2d30, fairing #f7f7f7.

Engine section: dark gray cylinder y 0..3.5, radius 1.85. Nozzles at base: nine cones arranged in 3x3 grid? Actually 9 engines in circle. Place one center and 8 around radius 1.1. Each nozzle ConeGeometry? Use CylinderGeometry(0.18,0.42,1.4,12,1,true) black, position y=-0.7 relative to engine section? Since rocket origin at base, nozzles should be at y=0? The engine section bottom is y=0. Nozzles extend below y=0? But rocket base on pad. Let's have engine section from y=0.2 to 3.5 and nozzles from y=0 to 1.4? Actually nozzle bells at base, extending down to y=0. Set nozzle center y=0.7, height 1.4, so bottom at 0. Good. The rocket base at padTop=1, so nozzle bottoms at pad top. Fine.
Engine section cylinder y=0.2..3.5 maybe center 1.85 height 3.3. Nozzles at y=0.7. Good.

First stage body y=3.5..42, height 38.5, center 22.75.
Interstage y=42..48, height 6, dark.
Second stage y=48..62, height 14.
Fairing y=62..70, use CylinderGeometry(1.85,1.85,4) plus cone 4? Actually fairing: cylinder 4 m, then cone height 4? Total 8. y=62..70. Cylinder y=62..66, cone from 66..70 with radius bottom 1.85 to top 0.1. ConeGeometry(1.85,4,24) apex at top, center y=68. Good. Nose at 70.

Total height 70. Good.

Add interstage darker band visible. Add a darker band at y=48? Fine.

Need physically based materials: MeshStandardMaterial with metalness/roughness, envMap? No environment. Could use `MeshPhysicalMaterial` with clearcoat for white body. Use `MeshStandardMaterial({color, roughness:0.45, metalness:0.0})`. Add environment? No HDR. Could create a simple PMREM from sky? That's complex. We can use ambient and hemisphere. PBR materials still.

Shadows from sun: directional light castShadow, shadow camera size around pad (e.g. 200). Shadow map 2048. But as rocket ascends, shadow camera fixed at pad; rocket high won't cast on ground. Fine. Maybe skip shadow for high. Set sun position (100, 200, 150) target origin. Shadow camera left/right ±200, top/bottom ±200, near 1 far 1000. Rocket shadows. Ground receiveShadow. Rocket castShadow.

But rocket goes up to 100 km, shadow camera far 1000 won't include; okay.

Sun direction for sky should match directional light: normalize(100,200,150).

Fog: scene.fog = new THREE.FogExp2(0xcfe0ea, 0.00012). Update density as altitude. Need the sky sphere material fog false (ShaderMaterial default fog false? ShaderMaterial has fog property false by default; okay).

Renderer: setClearColor? Sky sphere covers.

Camera far: 2e7. Near: 0.5. At high altitude, near 0.5 okay, but ground objects far. Depth precision might be poor. Use logarithmicDepthBuffer? `new WebGLRenderer({antialias:true, logarithmicDepthBuffer:true})` could help but may cause issues. Use far 5e6? Sky sphere radius 4e6, need far > 4e6. Use far 8e6. Depth precision with near 0.5 and far 8e6 is bad. Set near 1? At chase, rocket 80 m away, near 1 okay. Use near 1, far 1e7. Still ratio large. logarithmicDepthBuffer true helps. But bloom/composer with log depth? Should be okay. Use near 1.

But low camera looks at rocket 40 m away; near 1 fine. Smoke puffs near camera maybe okay.

Stars radius 2e6. Sky sphere radius 3e6. Far 6e6. Use sky radius 3_000_000, stars 2_500_000. Far 5_000_000. Camera at 100 km, inside. Good. Near 1. Depth ratio 5e6, with log depth okay.

But fog exp2 at 5e6? Fog affects sky? no. Ground at 10 km distance maybe fog. Fine.

Postprocessing: EffectComposer with RenderPass, UnrealBloomPass, OutputPass. Set renderer.toneMapping = ACESFilmicToneMapping, exposure 1.0. OutputPass handles tone mapping? Actually OutputPass applies tone mapping and color space conversion; if renderer toneMapping set, composer's OutputPass uses renderer.toneMapping? In three, OutputPass reads renderer.toneMapping? I think OutputPass has `toneMapping` uniform from renderer? Not sure. Standard pattern: set renderer.toneMapping, composer with RenderPass + UnrealBloomPass + OutputPass. OutputPass applies tone mapping and color space. Set renderer.outputColorSpace. Fine.

But if using OutputPass, renderer's autoClear? composer handles.

Resize: update camera aspect, renderer setSize, composer setSize, bloom resolution maybe. Also update smoke uniform uPixelScale.

Overlay: `const overlay = document.createElement('div');` style. Update text with `overlay.textContent = ...` maybe use innerHTML for line breaks. Use pre? Use monospace. Set white-space: pre. Buttons: create container with 3 buttons. Buttons style. Attach click handlers. Keys event listener.

Need to be careful with `window` typing: `(window as any).__rocket = rocket;` etc.

Potential compile errors from addons imports: need `import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';` etc. The TypeScript module resolution for 'three/addons' may be okay if using `three` package's exports. In recent three, `three/addons/*` maps to examples/jsm/* and has types via `three/addons`? I think yes. The prompt explicitly says addons from 'three/addons/...'. Good.

Strict mode: No implicit any. Functions typed. Avoid `any` except window casts. Use `THREE.Vector3` etc.

Need handle `requestAnimationFrame`? Use setAnimationLoop.

Physics functions:
```
const g0 = 9.81;
const R = 6371000;
const m0 = 550000;
const dry = 220000;
const burnTime = 200;
const T0 = 1.3 * m0 * g0;
const padTop = 1.0;
```
Mass at time t:
```
function massAt(t: number): number {
 if (t <= 0) return m0;
 if (t >= burnTime) return dry;
 return m0 + (dry - m0) * (t / burnTime);
}
```
Linear. At t=200 returns dry.

Thrust:
```
function thrustAt(t: number, m: number): number {
 if (t >= burnTime) return 0;
 return Math.min(T0, 3 * m * g0);
}
```
At t=0, T0=7,014,150; 3*m*g0=16,186,500; so T0.

Pitch:
```
function pitchAt(t: number): number {
 if (t <= 10) return 0;
 if (t >= 150) return 0.5;
 const u = (t - 10) / 140;
 return 0.5 * u * u * (3 - 2 * u); // smoothstep
}
```
Never decreases. Good. But between 10 and 150, smoothstep derivative zero at 10 and 150. Fine. "after 10 s it starts to grow" yes.

Gravity:
```
function gravityAt(h: number): number { const r = R/(R+h); return g0*r*r; }
```

State:
```
let t=0, alt=0, vel=0, vx=0, posX=0, acc=0, pitch=0;
```
Step:
```
function step(dt: number): void {
 if (!isFinite(dt) || dt <= 0) { 
   // still push trail? Spec one per step call. If dt=0 maybe push? Better clamp small.
 }
 let remaining = dt;
 const maxSub = 0.02;
 let guard = 0;
 while (remaining > 1e-9 && guard++ < 100000) {
   const h = Math.min(maxSub, remaining);
   const tm = t + h*0.5;
   const m = massAt(tm);
   const thrust = thrustAt(tm, m);
   const p = pitchAt(tm);
   const gLoc = gravityAt(alt);
   const aV = (thrust/m)*Math.cos(p) - gLoc;
   const aH = (thrust/m)*Math.sin(p);
   vel += aV*h;
   vx += aH*h;
   alt += vel*h;
   posX += vx*h;
   if (alt < 0) { alt = 0; if (vel < 0) vel = 0; }
   t += h;
   acc = aV; // net vertical acceleration at last substep
   pitch = pitchAt(t);
   remaining -= h;
 }
 // after loop push trail point
 trail.push({ x: posX, y: padTop + alt, z: 0 });
 trailTimes.push(t);
 // maybe cap trail? no
}
```
But if dt=0, no substeps, still push trail? The spec step(dt) advances by dt; one point per step call. If dt=0, push duplicate. Fine. But if dt negative? ignore? We'll clamp dt to >=0. If dt=0, push trail maybe. Not important.

Need ensure `acc` is net vertical acceleration. At reset acc=0. At liftoff T/m - g = 1.3g - g = 0.3g = 2.943. Good.

But thrust limited to 3*m*g0 after mass drops? At t near 200, m=220000, 3*m*g0=6.47e6, T0=7.014e6, so limited to 6.47e6. Good.

After burn, thrust=0, gravity pulls down. Rocket can descend, alt can go negative; clamp. It might fall back. Good. The "cannot go below pad" handled.

Horizontal speed at high altitude. We don't cap. Fine.

Trail point world: y = padTop + alt. But if rocket tilted, base same. x = posX. Good.

Reset:
```
function reset(): void {
 t=0; alt=0; vel=0; vx=0; posX=0; acc=0; pitch=0;
 trail.length = 0;
 trailTimes.length = 0;
 userSpeed = null;
 paused = false? Spec paused boolean; reset maybe not clear paused? It says reset(): time 0, rocket on pad, trail emptied (keep same array object). Doesn't mention paused. Leave paused unchanged? But reset clears viewer's choice. Probably also reset paused to false? Not specified. We'll leave paused unchanged? Hmm. Testing may expect paused false after reset? Maybe set paused = false for clean. But spec only says reset clears viewer's choice. I'd set paused = false as sensible. But maybe tests set paused then reset expecting? Not likely. We'll set paused=false.
 snapCamera = true;
}
```
But reset references `snapCamera` declared earlier? Need declare `let snapCamera = false;` before rocket object. The `reset` function can set it. Fine. Also userSpeed variable.

Speed:
```
let userSpeed: number | null = null;
function currentSpeed(): number {
 if (userSpeed !== null) return userSpeed;
 return t < 10 ? 1 : 10;
}
```
State returns `speed: currentSpeed()`.

`state()` returns t, alt, vel, acc, pitch, speed, plus maybe speed magnitude? The required state has `speed` as playback speed, not rocket speed. Wait spec: state(): { t, alt (m), vel (m/s), acc, pitch (rad), speed }. And "speed is the time scale... state().speed returns the current value". So `speed` is playback speed. Then how to get rocket speed magnitude? They didn't ask for magnitude; `vel` is vertical velocity. But overlay wants velocity. Use sqrt(vel^2+vx^2) internally, but not exposed? Could include extra field `velH`? Strict interface can have extra? Tests may only read specified. We can include `velH` or `speedMagnitude` extra; harmless. But maybe `speed` expected time scale. We'll set `speed` = currentSpeed. Add `velocity` = magnitude? Actually overlay can use state().vel vertical? It says mission data (T+ time, altitude, velocity). We can display magnitude from internal. We can expose `velH` extra or `velocity`. But interface can include `velH` and `velocity`. Let's include `velH: number` and `velocity: number` for overlay. Not prohibited. But state() return type can have extra fields. Tests won't mind. Use `velocity`.

However `speed` naming conflict. Good.

RocketSim interface:
```
interface RocketSim {
 reset(): void;
 step(dt: number): void;
 state(): RocketState;
 trail: { x: number; y: number; z: number }[];
 paused: boolean;
}
interface RocketState {
 t: number; alt: number; vel: number; acc: number; pitch: number; speed: number; velH: number; velocity: number;
}
```
`trail` array typed. `trail: TrailPoint[]`.

Need `trail` same array object; reset `trail.length = 0`. Good.

Need use `Math.min` etc.

Now rendering details.

Let's write code structure:

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// Physics types and object
...
// Renderer
const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
...
```
Need style body. Set `document.body.style.margin = '0'; document.body.style.overflow = 'hidden'; document.body.style.background = '#000';` and canvas display block.

Scene, camera, fog.
```
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xcfe0ea, 0.00012);
const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 1, 6_000_000);
```
But at pad, camera 60 m from rocket, near 1 okay. At high, rocket is 80 m, near 1. Fine. But smoke particles could be closer than 1? Low camera 40m away, smoke at 20m, okay.

Lights:
```
const sunDir = new THREE.Vector3(0.45, 0.7, 0.25).normalize();
const sun = new THREE.DirectionalLight(0xfff4e6, 3.2);
sun.position.copy(sunDir).multiplyScalar(400);
sun.target.position.set(0, 0, 0);
scene.add(sun.target);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
const sc = sun.shadow.camera as THREE.OrthographicCamera;
sc.left=-250; sc.right=250; sc.top=250; sc.bottom=-250; sc.near=1; sc.far=1500;
scene.add(sun);
```
But sun position at 400 length, target origin, shadow camera far 1500. If rocket ascends, no shadow. Fine.

Hemisphere light: `new THREE.HemisphereLight(0xbfd8ff, 0x3a4a2a, 0.6)`.
Ambient maybe.

Sky sphere: add to scene. Need center? Since camera moves up to 100 km, sky sphere centered at origin. At 100 km, direction from world position relative to sphere center is slightly off but negligible. However if camera at 100 km and sphere radius 3e6, okay.

Maybe better attach sky to camera position? If sky sphere centered at camera, no parallax. But shader vDir = normalize(position) from sphere center; if sphere follows camera, vDir is direction from camera, good. Add sky to scene and in animation set `sky.position.copy(camera.position)`? But then sky sphere centered at camera, stars too? Hmm. If sky follows camera, directions correct. Stars should be at fixed directions, but if stars sphere follows camera, stars won't parallax (correct for infinite stars). Could set stars position copy camera. But stars radius 2.5e6. Fine. But fog etc. Let's keep sky and stars centered at origin? Camera moves 100 km, relative to 3e6 negligible, stars direction changes by 0.03 rad, fine. But more correct to update sky.position.copy(camera.position) each frame. However if sky sphere moves with camera, its world position uniforms vDir from local position? Vertex uses `position` (local) not world, so normalized direction unaffected. Good. Set sky.position.copy(camera.position). Stars position copy camera. But then stars are at camera-centered sphere; okay. But if camera moves, stars don't parallax, which is realistic. Add stars to scene and update position to camera position each frame. But then stars radius 2.5e6 and camera far 6e6. Good. However if star sphere follows camera, it may be clipped by near? no.

But sky sphere must render behind everything. With depthWrite false and BackSide, it works. Set `renderOrder = -1`.

Ground: create land plane. Use texture.

```
const landTex = makeGroundTexture();
landTex.wrapS = landTex.wrapT = THREE.RepeatWrapping;
landTex.repeat.set(120, 120);
const landMat = new THREE.MeshStandardMaterial({map: landTex, color:0xffffff, roughness:1, metalness:0});
const land = new THREE.Mesh(new THREE.PlaneGeometry(20000, 20000), landMat);
land.rotation.x = -Math.PI/2;
land.position.set(0, 0, 8000 - 2000?);
```
Wait to have coast at z=-2000 and land extends to z=18000, center z=8000, size 20000 -> z from -2000 to 18000. x ±10000. Good. Land y=0. Ocean plane huge at y=-1.5, centered z=0, size 60000. But ocean plane at y=-1.5 under land; land covers near region. At z<-2000, ocean visible. Good. Ocean also under land, but land opaque covers. At edges, ocean.

Ocean material: color 0x123a52, roughness 0.2, metalness 0.1. Maybe add a procedural canvas texture with subtle waves, repeat. Fine.

Ground texture:
```
function makeNoiseTexture(size: number, base: string, colors: string[]): THREE.CanvasTexture { ... }
```
Need avoid using `document.createElement('canvas')` with `ctx` null check. Strict: `const ctx = canvas.getContext('2d'); if (!ctx) throw new Error(...)`. Good.

For concrete texture, gray with random specks and cracks. For ground, green/brown.

Roads: create dark planes using BoxGeometry? Use `PlaneGeometry(200, 8)` rotated. Place at y=0.05. Need avoid z-fighting. Use `polygonOffset` or y=0.02. Add a few roads: one along x at z=500, one along z at x=800, etc. Add road markings? maybe not.

Buildings: create group of boxes. Use loop with deterministic pseudo-random (seeded). At positions around pad within 500-3000 m, avoid ocean? z > -1800. Use simple `MeshStandardMaterial` colors. Add flat roofs? Boxes. Maybe 20 buildings.

Launch pad: concrete pad box 140x2x140 centered y=0 (top y=1). Material concrete texture repeat. Add a raised launch mount? Rocket base at y=1. Add a steel launch mount ring at y=0.8 maybe.

Flame trench: dark box length 60 x width 16, top at 0.8. Use BoxGeometry(60,1.2,16) position y=0.3? Center y=0.3, top 0.9. Pad top 1.0, so it's slightly recessed. Material black. Add inner glow plane? Maybe add an orange emissive plane inside trench that lights up at ignition. Use MeshBasicMaterial color orange, emissive? `MeshBasicMaterial({color:0xffaa33})` plane at y=0.95? But pad top 1.0. Place at y=0.95 inside trench, visible. Opacity based burn. We can animate. Add `trenchGlow` mesh.

Smoke out of trench: spawn at x = ±30, y=1.2, z random ±8.

Tower: at x=-14, z=0? Rocket radius 1.85, tower width 8, so nearest edge x=-14+4 = -10, gap ~8. Fine. Build lattice tower height 85, base y=0. Use 4 corners relative: (-4,-4), (4,-4), (4,4), (-4,4) in tower local x,z. Tower group position (-14, 0, 0). Vertical struts. Horizontal rings at each level. Diagonal braces. Add an umbilical arm toward rocket at y=50? A horizontal strut from tower to rocket? Could add an arm at x=-10..-2? But rocket is at x=0. Add a box arm. Fine.

Lightning masts: tall lattice at positions. Use narrower width 3, height 100. At (70,0,50), (-70,0,50), (70,0,-60), (-70,0,-60). Maybe add a small sphere at top.

Rocket group: build. Need shadows: set castShadow on all rocket meshes. Use helper `addRocketMesh(geo, mat, y)`.

Materials:
```
const whiteMat = new THREE.MeshStandardMaterial({color:0xf3f3f0, roughness:0.35, metalness:0.05});
const darkMat = new THREE.MeshStandardMaterial({color:0x1c1f22, roughness:0.55, metalness:0.4});
const metalMat = new THREE.MeshStandardMaterial({color:0x6b6f73, roughness:0.35, metalness:0.8});
const fairingMat = new THREE.MeshStandardMaterial({color:0xf7f7f3, roughness:0.3, metalness:0.05});
```
Nozzles dark metal.

Need `rocketGroup.position.y = padTop + alt` and rotation z. The rocket group is added to scene.

Flame attached to rocketGroup at y=0 (base). Since rocket group origin at base. Good. The plume extends downward. At pad, the plume hits the pad/trench. Smoke.

Point light attached to rocketGroup at y=-2 maybe. It moves with rocket. At liftoff, lights pad. At altitude, no pad. Fine.

Mach diamonds: create `machGroup` with 3 spheres at y=-6, -12, -18? But these are in plume group; scale with plume? Could add to plume group. Need update positions when plume length changes. Use mesh positions y = -length * fractions. We can set each frame. Or add to plumeGroup and scale? Simpler: create `machDiamonds: THREE.Mesh[]` appended to rocketGroup, positions updated each frame. Use small spheres with MeshBasicMaterial additive. Their scale based on altitude. They should be inside plume. We'll update.

Plume shader with time uniform for flicker:
```
const plumeUniforms = { uTime: {value:0}, uIntensity: {value:1} };
```
Fragment uses `uTime` to flicker. Good.

Smoke Points shader:
```
const smokeGeo = new THREE.BufferGeometry();
const smokePos = new Float32Array(MAX_PUFFS*3);
const smokeSize = new Float32Array(MAX_PUFFS);
const smokeAlpha = new Float32Array(MAX_PUFFS);
const smokeTint = new Float32Array(MAX_PUFFS*3);
smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePos,3));
...
smokeGeo.setDrawRange(0, 0);
const smokeMat = new THREE.ShaderMaterial({
 uniforms: { uPixelScale: { value: 1 } },
 vertexShader: ...,
 fragmentShader: ...,
 transparent: true,
 depthWrite: false,
 depthTest: true,
 blending: THREE.NormalBlending,
});
```
Need `gl_PointSize` and clamp. Use `attribute float aSize; attribute float aAlpha; attribute vec3 aTint;` But attribute names `size` maybe conflict? Use `aSize`. Set attributes accordingly.

Vertex:
```
uniform float uPixelScale;
attribute float aSize;
attribute float aAlpha;
attribute vec3 aTint;
varying float vAlpha;
varying vec3 vTint;
void main() {
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mvPosition;
  gl_PointSize = clamp(aSize * uPixelScale / max(1.0, -mvPosition.z), 1.0, 1400.0);
  vAlpha = aAlpha;
  vTint = aTint;
}
```
Fragment:
```
varying float vAlpha;
varying vec3 vTint;
void main() {
  vec2 p = gl_PointCoord - vec2(0.5);
  float d = length(p);
  if (d > 0.5) discard;
  float a = pow(max(0.0, 1.0 - d*2.0), 2.2);
  // soft noise-ish variation
  a *= 0.85 + 0.15 * sin((gl_PointCoord.x + gl_PointCoord.y) * 20.0);
  gl_FragColor = vec4(vTint, a * vAlpha);
}
```
Good.

But smoke needs to be lit? Shader unlit. Use tint from white to warm gray; appears white. Fine.

Need update smoke buffer each frame. Allocate max 900. `puffs` array. On each update:
```
let count = 0;
for (let i=0; i<puffs.length; i++) {
 const p = puffs[i];
 p.age += dt;
 if (p.age > p.life) { continue; }
 // update pos
 p.pos.addScaledVector(p.vel, dt);
 // buoyancy
 p.vel.y += 1.2 * dt;
 p.vel.x *= Math.exp(-0.5*dt);
 p.vel.z *= Math.exp(-0.5*dt);
 const lifeF = p.age/p.life;
 const alpha = Math.pow(Math.max(0,1-lifeF), 1.5) * 0.55;
 const size = p.size * (1 + lifeF*1.8);
 smokePos[count*3] = p.pos.x; ...
 smokeSize[count] = size;
 smokeAlpha[count] = alpha;
 smokeTint...
 count++;
}
// remove dead
puffs = puffs.filter(...) but `puffs` const? Use `let puffs: Puff[] = []` or filter in place. Use `for (let i=puffs.length-1; i>=0; i--) if (puffs[i].age > puffs[i].life) puffs.splice(i,1);`
```
But if we filter before updating, okay. Use max count. If puffs > MAX, splice oldest. Need keep array.

Emission: in animation, if sim burning and near pad:
```
if (state.t < burnTime && state.alt < 400) {
  smokeAccumulator += dt * (state.alt < 20 ? 90 : 30);
  while (smokeAccumulator >= 1 && puffs.length < MAX) { spawn...; smokeAccumulator -= 1; }
}
```
At t<10 maybe heavy. But at high speed (30x) dt*speed? The render loop calls step(dt*speed); for visuals use real `dt` not scaled? Smoke should billow in real time, but if playback speed 30, liftoff 10 s sim takes 0.33 s real; we still want dramatic smoke. Use sim time for emission? Could emit based on real dt * 90 * (speed?) But if speed 30, the rocket leaves pad in 0.3s, smoke should still billow. Use emission proportional to `dt * speed` maybe to match. But at speed 1, 90 puffs/s; at speed 30, 2700/s too many. Cap. Use `rate = 80 * Math.min(speed, 3)`? Hmm. Simpler use real dt with rate 120/s during first 15 s sim; at speed 30, first 10 s sim in 0.33s -> 40 puffs only. We want lots. Use `smokeAccumulator += dt * 120 * Math.min(4, currentSpeed())` maybe. At speed 30, 480/s for 0.33 s -> 160 puffs. Good. At speed 1, 120/s for 10s -> 1200 but capped 800. Fine.

But need spawn at trench ends. Use `Math.random()`. Emit at both ends. Maybe emit 2 per spawn. Use `spawnSmoke(count)`.

Smoke particle positions: `new THREE.Vector3(x, y, z)`. Velocity outward. Use:
```
const side = Math.random() < 0.5 ? -1 : 1;
const p = {
 pos: new THREE.Vector3(side * (28 + Math.random()*8), 1 + Math.random()*4, (Math.random()-0.5)*10),
 vel: new THREE.Vector3(side * (8 + Math.random()*18), 1 + Math.random()*2, (Math.random()-0.5)*4),
 age: 0,
 life: 8 + Math.random()*10,
 size: 8 + Math.random()*14,
 tint: new THREE.Color().setRGB(0.9,0.9,0.92) maybe warm near base
};
```
Tint as floats. Use `THREE.Color` per particle? Could store r,g,b numbers. Puff interface with tint: THREE.Color. Then in update copy.

Near flame, tint warm: mix white with orange based on random and position. Use `tint = new THREE.Color().setRGB(0.95,0.93,0.9)` mostly. Some warm `0.95,0.75,0.55`. But smoke should be white steam. Use mostly white. Add orange tint for first few.

Also large "steam" clouds rolling sideways: puffs size large, maybe 15-30 m. Low camera at 40 m; puffs near. Fine.

At ascent, we may want exhaust smoke trail? The contrail line is enough.

Camera:
Define:
```
const lowCamPos = new THREE.Vector3(38, 5, 62);
const chaseOffset = new THREE.Vector3(55, 22, 55);
const camTarget = new THREE.Vector3();
const desiredPos = new THREE.Vector3();
```
At reset, snap. In animation:
```
const s = sim.state();
const alt = s.alt;
const pitch = s.pitch;
const baseX = ...? We need posX. Not exposed. We can expose `posX` in state extra: `downrange: number`. Yes include `downrange`. Then computing rocket center:
const rocketBase = new THREE.Vector3(s.downrange, padTop + s.alt, 0);
const rocketCenter = new THREE.Vector3(
  s.downrange + Math.sin(s.pitch) * 35,
  padTop + s.alt + Math.cos(s.pitch) * 35,
  0
);
```
Because rocket tilts toward +x, top moves +x by sin(pitch)*35. Good.

Low camera looks at rocketCenter at liftoff. At alt 0, rocketCenter y=1+35=36. Low camera (38,5,62) distance ~72. Looking up at 36 m. Good. Maybe camera too high? It should look up at liftoff. y=5, target y=36, angle ~28 degrees up. Good.

Chase camera desired position = rocketCenter + offset. But offset should maybe be in world coordinates, not rotated. At high altitude, rocket tilted; camera behind and above. Use offset (60, 25, 60). Distance ~89. Look at rocketCenter. Good. At high altitude, camera at rocketCenter + offset, so Earth below. But if rocket is 100 km up, camera at 100 km + 25, sees Earth below with horizon. Good.

Blend: `const blend = smoothstep(90, 300, alt);` desiredPos = lowCamPos.clone().lerp(chasePos, blend). But lowCamPos fixed at ground; as rocket ascends, at blend 0.5 camera could be at y ~ half of 100km? Actually chasePos y ~ 50 km at alt 50 km, low y=5, blend maybe 0.3, camera at 15 km, far from rocket? That would look odd. Better transition should happen quickly once rocket clears tower, over small altitude range (90 to 150 m), so camera quickly goes to chase. Use smoothstep(90, 180, alt). At alt 90, still low; at 180, chase. Over 90 m at speed maybe 100 m/s, ~1s. Fine. But low camera to chase at alt 180: rocket at y~181, chase at ~206, camera moves from 5 to 206 in 1s, smooth but fast. Acceptable. To be smoother, use blend over 80..300 maybe but then camera lags far below rocket. Need camera follow. Use a dynamic transition based on time since clearing tower? Could use blend = smoothstep(80, 140, alt). The rocket clears tower at ~80 m. Use 80..140. At 140, camera at chase. Good.

But "once the rocket clears the tower the viewer travels with it" — okay.

Camera smoothing: `camera.position.lerp(desiredPos, 1 - Math.exp(-2.5*dt))`. If desired jumps, smooth. But at high speed, camera may lag. Use k=4. At reset snap.

Need smooth look target:
```
if (snapCamera) { camera.position.copy(desiredPos); smoothTarget.copy(rocketCenter); snapCamera=false; }
else { camera.position.lerp(desiredPos, 1 - Math.exp(-3.0*dt)); smoothTarget.lerp(rocketCenter, 1 - Math.exp(-4.0*dt)); }
camera.lookAt(smoothTarget);
```
But if camera is far below rocket during transition, lookAt target smooth. Fine.

Maybe camera should not clip through rocket. Chase offset positive z/x/y. Good.

At high altitude, Earth curve: our ocean plane is flat and huge. From 100 km, a flat plane extends to horizon; it will look like a plane, not curve. Could create a large sphere for Earth? That's more realistic. We could replace flat ocean/land with a spherical Earth? But the pad and local scene are flat. A hybrid: use a giant sphere for Earth surface at radius R centered at (0,-R,0) so local ground at y=0. But then land plane would be tangent? Actually if we use a sphere of radius R, at local origin the sphere surface is flat. But the local pad and land plane at y=0 would intersect sphere? The sphere centered at (0, -R, 0) has surface at y=0 at origin. Around origin, sphere curves downward. A flat land plane at y=0 would float above sphere at distance. Not good. Could hide sphere and use local plane at low altitude, switch to sphere at high altitude? Requirement: "view of the coast, the curve of the Earth and then space". We need curve of Earth at high altitude. We can create a large Earth sphere with radius R and position such that at origin surface y=0, and place local scene on top? The local land plane would be slightly above the sphere near origin (sphere curves down by d^2/(2R), at 10 km down by 7.8 m, noticeable). But at low altitude, local plane covers. At high altitude, we can show Earth sphere and hide local land/ocean? Maybe.

Simpler: create a huge sphere for Earth (radius 6,371,000) with blue/green material, position center at (0, -R + 1, 0) so its surface at y=1. But the local ground plane at y=0 would be inside? The sphere surface at origin y=1, and curves downward. Local plane at y=0 is below sphere at origin, hidden. Need local plane at y=0 slightly above sphere? Hmm.

Alternatively use a large circular disc for Earth with a slight curvature shader? Too complex.

Could make a "Earth curve" as a huge ring/horizon at high altitude? Maybe not necessary for tests. But requirement says curve of Earth. We can create a large sphere `earthSphere` radius R, centered at (0, -R, 0) (so surface at y=0 at origin). Add it with material blue/green, but only visible at high altitude? The local land plane at y=0 would be exactly on sphere at origin, but at 10 km from origin, sphere surface is y = -7.8 m, so local plane floats 7.8 m above; at 100 km distance, sphere surface y=-785 m, local plane floats 785 m above. From low camera, local plane appears flat, which is okay. At high altitude, the local plane would still be visible as a flat sheet over the sphere, ruining curve. We can fade out/hide local land/ocean when altitude > e.g. 20 km. The local pad and rocket near camera; ground not needed. Use `land.visible = alt < 30000`? At high altitude, hide land/ocean, show Earth sphere. But the transition could be jarring. We can fade opacity? MeshStandardMaterial transparent opacity. Or simply hide at 30 km. At 30 km, camera chase near rocket, ground far below; local plane might look like a small patch. Earth sphere visible beyond. If hide local plane, Earth sphere surface at origin y=0 (relative to world) and camera at 30 km, sees sphere. But the pad would be gone. The rocket and tower? Tower is at ground, far below; not visible anyway. But the pad should be visible near launch if camera is at 30 km? It's tiny. Hiding is okay.

However Earth sphere with center (0,-R,0) and local origin at its surface. The local pad sits on surface. At high altitude, camera at (x, R+alt? wait alt is above ground). The rocket altitude is y=padTop+alt. The Earth sphere center at (0,-R,0), surface at y=0. The camera at y ~ 100 km. The Earth sphere radius R, so it fills the lower hemisphere. Good. Need material with procedural texture? Use a simple MeshStandardMaterial with color 0x2c5a3a? But from space, Earth should look blue/green with clouds. Could use a canvas texture with blue oceans and green land, or just colors. Better create a procedural texture on sphere with blue base and green/brown patches and white clouds. But no external assets, canvas okay. A 2048x1024 canvas texture for Earth. Draw blue background, random green/brown continents, white cloud swirls. Apply to sphere. But sphere radius 6.371e6, texture repeated once. Camera near rocket at 100 km, Earth below. The texture would show. Good.

But local land plane at y=0 and ocean plane at y=-1.5 would be at Earth surface near origin. If Earth sphere is also present, near origin the sphere surface at y=0, local planes at y=0 and -1.5. Z-fighting/intersection. We can hide Earth sphere at low altitude (alt < 20000) and show local land. At high altitude (alt > 20000), hide local land/ocean and show Earth sphere. There will be a transition but maybe acceptable. Or fade with transparent materials. Could set local land material transparent and opacity = 1 - smoothstep(15000, 30000, alt), and Earth sphere material transparent opacity = smoothstep(15000,30000,alt). But transparent large planes can cause sorting. Simpler hide/show. Since camera at 15 km, ground far, transition not noticeable? At 15 km camera chase, rocket at 15 km, ground 15 km below; local pad visible as tiny dot. Hiding local land at 20 km, Earth sphere appears. Should be okay.

But if Earth sphere is visible at low altitude, it would be below local ground and not visible (local ground covers). At high alt, local ground hidden, Earth sphere shows. So we can always have Earth sphere, just hide local land when alt > 25000. Ocean plane hidden too. But the Earth sphere surface at y=0 is exactly where local land plane is. At low altitude, land plane at y=0 covers sphere? The sphere is below y=0 for any x,z except origin, so land plane at y=0 is above sphere and occludes it. At origin, z-fighting, but pad covers. Good. So Earth sphere can always exist. At high altitude, hide land/ocean, sphere shows. Nice.

But Earth sphere radius 6,371,000 and far 6,000,000? Need far > Earth sphere diameter? Camera at 100 km, Earth sphere extends below; far plane distance from camera to far side of Earth ~6.4e6, so far must be > 6.5e6. Set camera far = 20_000_000. Sky sphere radius 15e6? Wait sky sphere must be beyond Earth? If Earth sphere is radius 6.371e6 and camera at 100 km, sky sphere radius maybe 20e6. Far 30e6. Depth precision with log depth okay. Use far 30_000_000, near 1. logarithmicDepthBuffer true.

But stars at radius 20e6, sky at 25e6, far 40e6. Use far 40e6. Fine. But shadow camera far 1500. Good.

Actually if sky sphere follows camera, radius 5e6, stars 4e6. Earth sphere radius 6.371e6 centered at (0,-R,0). At camera at 100 km, distance to far side of Earth ~6.4e6, so far > 6.4e6. Set far 20e6. Sky sphere radius 10e6, stars 8e6. But sky sphere centered at camera, radius 10e6; far 20e6. Good. However Earth sphere radius 6.371e6 > sky sphere radius? Sky sphere radius 10e6, so Earth inside sky sphere. Good.

At low altitude, sky sphere centered at camera (origin-ish) radius 10e6, Earth inside. Fine.

Stars sphere radius 9e6 centered at camera. But if Earth sphere inside, stars behind Earth. Fine.

Postprocessing with far 20e6 and near 1: log depth. Good.

Earth sphere material: MeshStandardMaterial? At high altitude, sun lighting. Use MeshBasicMaterial with texture to avoid lighting issues? Use MeshStandardMaterial with map, roughness 1. But shadows? no. Add a slight atmosphere rim? Could add a second sphere slightly larger with additive blue shader for atmosphere glow. Nice. But not required.

Earth texture canvas 1024x512. Draw blue base with gradient, green/brown blobs, white clouds. Use `ctx.ellipse`. Good.

But the Earth sphere surface at origin y=0: center (0, -R, 0). The sphere geometry is centered at its local origin; set position y = -R. The top of sphere is y=0. Good. The local land plane at y=0 is tangent. At x=0,z=0, the sphere intersects plane. The pad box from y=-1 to 1. It will hide intersection. At distances, land plane is above sphere. Good.

But if Earth sphere is visible at low altitude beyond land edges, it might show as a blue/green curved surface below the ocean plane. The ocean plane at y=-1.5 covers sphere? Ocean plane is above sphere near origin? At distance 10 km, sphere surface y=-7.8, ocean plane y=-1.5 above, so ocean covers. At 100 km, sphere y=-785, ocean plane y=-1.5 above, covers. So Earth sphere hidden by ocean plane if ocean plane is large enough. If ocean plane is 80,000 x 80,000, it covers out to 40 km, but horizon at low altitude ~7 km, so fine. At high altitude, hide ocean and land, Earth sphere shows. Good.

But at high altitude, if ocean plane hidden, land hidden, Earth sphere shows. But the pad/tower still visible? They are tiny, far below. Could hide tower/pad at high altitude? The tower is at ground, at 100 km altitude, it's invisible. But its geometry is still at origin; camera at 100 km looking at rocket, tower far below, maybe visible as a tiny speck. Fine. Shadows? no.

Need local scene hide at high altitude? Only land/ocean; pad/tower can stay. Maybe hide pad/tower at > 50 km? They are 5 km below? At 100 km, they are 100 km away, tiny. Fine. But Earth sphere surface at y=0, pad at y=0. If land hidden, pad/tower still at surface, visible as tiny. Good.

Actually at high altitude, the Earth sphere is huge; the rocket at 100 km above its surface. Camera near rocket. The Earth below is 100 km away. The pad at surface. Good.

Need sky altitude: `skyMat.uniforms.uAlt.value = s.alt`. Also update fog color/density based on alt. `scene.fog.density = 0.00010 * Math.max(0, 1 - alt/20000)` maybe. At 20 km no fog. Fog color: ground pale blue, high black. Use `fogColor.copy(groundFogColor).lerp(spaceFogColor, smoothstep(0,100000,alt))`. But FogExp2 color affects distant objects; at high alt no fog density. Fine.

Sun direction: use `sunDir` uniform.

Stars opacity: `starsMat.opacity = smoothstep(70000, 100000, alt)`. But stars should appear above 70 km and clearly above 100. Use `Math.min(1, Math.max(0, (alt-70000)/30000))`. At 100 km =1. Good. Also maybe stars visible at 70 km barely. Use PointsMaterial transparent. `stars.visible = alt > 60000`. But opacity 0 at 70. Set visible true always. `starsMat.opacity = ...`. Need stars not affected by fog. PointsMaterial fog false. Set `fog:false`.

Need sky sphere uAlt update and position copy camera. Stars position copy camera. Earth sphere fixed.

But if sky sphere follows camera and camera at 100 km, the horizon direction in shader is based on local dir. Good. But at high altitude, the horizon should be lower? The sky sphere shader uses dir.y; the horizon at y=0. At high altitude, looking down, the Earth fills lower hemisphere; sky black above. Good.

Need ensure sky sphere renders before Earth? renderOrder -1 and depthWrite false. Earth sphere depthWrite true. Should be fine.

Postprocessing bloom: UnrealBloomPass with strength 0.8, radius 0.6, threshold 0.7. At high altitude, plume bright. Good.

Potential issue: `EffectComposer` with `OutputPass` and renderer.toneMapping. Fine.

Now code details, avoid errors.

Let's write helper functions.

Texture functions:

```ts
function makeCanvasTexture(size: number, draw: (ctx: CanvasRenderingContext2D, size: number) => void): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  draw(ctx, size);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  return tex;
}
```
For non-square textures (Earth, markings), need width/height. Make generic:
```ts
function makeCanvasTexture2(w:number,h:number, draw:...): THREE.CanvasTexture
```
Use.

Ground texture:
```ts
const groundTex = makeCanvasTexture2(512,512,(ctx,s)=>{
 ctx.fillStyle = '#3e5b2e'; ctx.fillRect(0,0,s,s);
 for (let i=0;i<8000;i++) {
   const x=Math.random()*s, y=Math.random()*s;
   const g = 70 + Math.random()*80;
   const r = 40 + Math.random()*60;
   const b = 30 + Math.random()*40;
   ctx.fillStyle = `rgb(${r|0},${g|0},${b|0})`;
   ctx.fillRect(x,y,1+Math.random()*2,1+Math.random()*2);
 }
 // darker patches
 for (let i=0;i<300;i++)...
});
groundTex.repeat.set(80,80);
```
But if texture repeat, 512 * 80, okay.

Concrete:
```ts
ctx.fillStyle='#8b8d88'; fill; noise; cracks lines; expansion joints.
```

Marking texture with transparent background:
```ts
const c = document.createElement('canvas'); c.width=512; c.height=1024; ctx.clearRect...
// flag
ctx.fillStyle='#ffffff';? Actually body is white, so flag with red stripes. Draw blue canton.
...
ctx.font = 'bold 86px Arial, sans-serif'; ctx.fillStyle='#111'; ctx.fillText('FALCON', 60, 700);
```
Use `ctx.rotate(-Math.PI/2)` maybe to make text vertical? Plane is vertical, so text horizontal. Fine.
But plane size maybe 3.2 x 8? Aspect 512x1024 = 0.5. Plane width 3.2, height 6.4. Good.

Texture transparent: `tex.colorSpace = SRGB`, `tex.premultiplyAlpha`? Not necessary. Material `transparent: true`, `alphaTest: 0.05`, `depthWrite: false`, `polygonOffset: true`, `polygonOffsetFactor: -1`. Use MeshStandardMaterial map. But transparency with standard material may sort. Fine. Maybe use MeshBasicMaterial for decal to avoid lighting. But physically based? Decal can be standard. Use `MeshStandardMaterial({map: tex, transparent: true, roughness:0.5, metalness:0.0, alphaTest:0.01})`.

But canvas texture background transparent. Good.

Earth texture:
```ts
const earthTex = makeCanvasTexture2(2048,1024,(ctx,w,h)=>{
 const grad = ctx.createLinearGradient(0,0,0,h);
 grad.addColorStop(0,'#0a2a4a'); grad.addColorStop(0.5,'#1b6a8a'); grad.addColorStop(1,'#0a2a4a');
 ctx.fillStyle=grad; ctx.fillRect(0,0,w,h);
 // continents
 for (let i=0;i<40;i++) { random ellipse green/brown; }
 // clouds
 for (let i=0;i<200;i++) { white translucent ellipse }
});
earthTex.wrapS = RepeatWrapping? For sphere, no need. Set colorSpace SRGB.
```
Sphere geometry `new THREE.SphereGeometry(R, 64, 32)`, position y=-R. Material `MeshStandardMaterial({map: earthTex, roughness:1, metalness:0})` maybe also emissive slight. But directional sun lights Earth; at high altitude, sun direction. Fine. However Earth sphere is huge; camera inside? Camera at 100 km, Earth radius 6.371e6, camera outside sphere (distance from center R+100km > R). Good.

But at low altitude, camera at y=5, distance from Earth center R+5, outside. Fine.

Earth sphere surface at y=0 at origin, but camera at 5 is outside. Good.

Potential issue: Sphere with BackSide? We are outside, so FrontSide default. Good.

At low altitude, the Earth sphere is mostly below the local land plane; local land plane covers. But because Earth sphere is huge and local land plane 20000x20000, at distances beyond 10 km, Earth sphere might be visible above? No, sphere surface drops below y=0, so land plane at y=0 is above and covers. But if ocean plane at y=-1.5, sphere surface at distance >~4.4 km drops below -1.5? Actually at 4.4 km, drop = d^2/(2R)=1.5m. Beyond, sphere below ocean plane, so ocean covers. Good. Ocean plane 80000 covers 40 km. Horizon 7 km. So Earth hidden at low altitude. Good.

But the ocean plane itself at y=-1.5 is flat; at high altitude if hidden, okay.

Need hide land/ocean at high altitude. Use:
```
const groundVisible = alt < 25000;
land.visible = groundVisible;
ocean.visible = groundVisible;
```
Maybe at alt > 25000, Earth sphere visible. Good.

But at high altitude, the pad and tower still at y=0 on Earth surface. If land hidden, they sit on Earth sphere, okay. At 25 km, tiny. Fine.

Camera chase at high altitude: rocket at 25 km, camera at 25 km + 25 m, looking at rocket. Earth below. Good.

Rocket position: at alt, y = padTop + alt. At 100 km, y=100001. Earth sphere surface at y=0. Good.

Now physics: vertical velocity at 100 km maybe huge. Let's estimate: thrust T0=7.014e6, m=550000, acc=12.75-9.81=2.94 at liftoff. After 200 s, mass dry 220000, thrust limited 6.47e6, acc=29.4 - g ~ 21. At 200 s, velocity maybe ~5 km/s. Altitude maybe ~100 km. Good. Horizontal velocity grows. Pitch 0.5 rad, thrust horizontal component ~sin(0.5)=0.479 of T/m. At late burn, T/m ~29.4, horizontal acc ~14 m/s^2, vertical acc ~26 - g ~ 17. So horizontal velocity ~1-2 km/s. Good. "view of the coast, curve of Earth and then space" plausible.

But after burn, no thrust, rocket continues upward, gravity decelerates. At 200 s, alt maybe >100 km? Let's approximate. Could be around 100 km. Good.

Need camera chase stays within 100 m. Offset 60,25,60 distance ~89. Good.

Need pitch never decreases. Our pitchAt holds 0.5 after 150. Good. But if t resets, pitch 0.

Now rocket orientation: `rotation.z = -pitch`. At pitch 0.5, top tilts +x. Position base at (posX, padTop+alt). The rocket center used for camera: x = posX + sin(pitch)*35, y = padTop+alt + cos(pitch)*35. Good.

But the plume attached to rocket base extends downward along local -y, so when tilted, it points opposite to thrust? Thrust direction is along rocket axis +y, plume opposite -y. Good.

Smoke emission at pad uses world positions, independent.

Need trail point maybe use base. But contrail should follow rocket center. We can push center point in step using pitch:
```
const centerX = posX + Math.sin(pitch)*35;
const centerY = padTop + alt + Math.cos(pitch)*35;
trail.push({x: centerX, y: centerY, z: 0});
```
But `pitch` at end of step. Good. World point of rocket. Use center. The trail line then follows center. Good.

Need `trailTimes` for drift. On step push t.

Physics `step` must be called with any dt, use substeps. If dt huge, guard. Use `const maxSteps = 200000;` while. If dt=1000, 50,000 substeps, okay. Use guard to avoid infinite. But strict? Fine.

Need `paused` boolean. If paused, render loop doesn't call step. But still update visuals? The plume flicker and smoke should continue? Paused means simulation paused, but rendering continues. Smoke particles can still update? If paused, maybe freeze smoke too? Not specified. We can update visuals with dt regardless, but no step. Smoke should perhaps freeze. Not critical. We'll still update smoke based on real dt if not paused? "when true, the render loop does not call step()" only. So visuals can continue. But smoke emission depends on state; if paused at liftoff, smoke continues billowing. Fine. Use `if (!sim.paused)` for step, but smoke update every frame. Emission only if !paused and t<... maybe.

Now overlay buttons. Need keys 1,2,3. Add event listener:
```
window.addEventListener('keydown', (e: KeyboardEvent) => {
 if (e.key === '1' || e.key === '2' || e.key === '3') { ...; }
 if (e.key === ' ') { sim.paused = !sim.paused; }
});
```
Not required but nice. Buttons: create with text 'x1', 'x10', 'x30'. On click set userSpeed. Update button styles. Need type for event listener. `button.addEventListener('click', () => { ... })`.

Overlay update: `overlay.textContent = ...`. Use `toFixed`.

Need maybe display "SPEED x10". Use state.speed.

Now build functions.

Let's write code step by step.

Top:

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

interface TrailPoint { x: number; y: number; z: number; }
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; velH:number; velocity:number; downrange:number; }
interface RocketSim { reset(): void; step(dt:number): void; state(): RocketState; trail: TrailPoint[]; paused: boolean; }
```

Physics constants and variables.

`let snapCamera = false;`

`const rocketTrail: TrailPoint[] = [];`
`const rocketTrailTimes: number[] = [];`

`let simT=0, simAlt=0, simVY=0, simVX=0, simX=0, simAcc=0, simPitch=0;`
`let viewerSpeed: number | null = null;`
`let pausedFlag = false;`

Functions massAt, thrustAt, pitchAt, gravityAt.

`function currentPlaybackSpeed(): number { if (viewerSpeed !== null) return viewerSpeed; return simT < 10 ? 1 : 10; }`

`function state(): RocketState { const velocity = Math.hypot(simVY, simVX); return { t: simT, alt: simAlt, vel: simVY, acc: simAcc, pitch: simPitch, speed: currentPlaybackSpeed(), velH: simVX, velocity, downrange: simX }; }`

Step:
```ts
function stepSim(dt: number): void {
  if (!Number.isFinite(dt) || dt <= 0) {
    // Still push a trail point for this call.
    const centerX = simX + Math.sin(simPitch) * 35;
    const centerY = padTop + simAlt + Math.cos(simPitch) * 35;
    rocketTrail.push({ x: centerX, y: centerY, z: 0 });
    rocketTrailTimes.push(simT);
    return;
  }
  let remaining = Math.min(dt, 1e6);
  let guard = 0;
  while (remaining > 1e-7 && guard < 200000) {
    const h = Math.min(0.02, remaining);
    const tm = simT + h * 0.5;
    const m = massAt(tm);
    const thrust = thrustAt(tm, m);
    const p = pitchAt(tm);
    const gLocal = gravityAt(simAlt);
    const aV = (thrust / m) * Math.cos(p) - gLocal;
    const aH = (thrust / m) * Math.sin(p);
    simVY += aV * h;
    simVX += aH * h;
    simAlt += simVY * h;
    simX += simVX * h;
    if (simAlt < 0) {
      simAlt = 0;
      if (simVY < 0) simVY = 0;
      if (simVX > 0) simVX *= 0.98; // maybe friction? not needed
    }
    simT += h;
    simAcc = aV;
    simPitch = pitchAt(simT);
    remaining -= h;
    guard++;
  }
  const centerX = simX + Math.sin(simPitch) * 35;
  const centerY = padTop + simAlt + Math.cos(simPitch) * 35;
  rocketTrail.push({ x: centerX, y: centerY, z: 0 });
  rocketTrailTimes.push(simT);
}
```
But if dt <=0, pushing duplicate. Fine. Should `dt` negative? ignore. Use `Math.max(0, dt)`? The spec says advances by dt; dt any. If negative, maybe do nothing. Fine.

Note: if `simAlt <0` at start and thrust not enough, we set alt 0 and vy 0. But gravity should still act. Good. Horizontal friction not needed; remove to avoid side effects. The rocket on pad can still build horizontal velocity if pitch >0 while alt=0? At t<10 pitch=0. After 10, if still on pad? Thrust > gravity, so it lifts. Fine.

But if the rocket falls back to pad and thrust zero, we set vy=0, so it sits. Good. But if thrust is on and alt=0, vy positive. Good.

`simPitch` after substep might be based on new time. Good.

Reset:
```ts
function resetSim(): void {
  simT = 0; simAlt = 0; simVY = 0; simVX = 0; simX = 0; simAcc = 0; simPitch = 0;
  viewerSpeed = null;
  pausedFlag = false;
  rocketTrail.length = 0;
  rocketTrailTimes.length = 0;
  snapCamera = true;
}
```
But `rocketSim.paused` is a property; we need keep paused sync. We can define rocketSim object with getter/setter? Simpler: `const rocketSim: RocketSim = { reset: resetSim, step: stepSim, state, trail: rocketTrail, paused: false };` Then resetSim sets `rocketSim.paused = false`. But rocketSim defined after functions? We can define later. `resetSim` references rocketSim which is defined later; function declaration hoisted, but variable `rocketSim` in TDZ? Function called after initialization. Fine. But TypeScript might complain "Block-scoped variable 'rocketSim' used before its declaration" if function body references? It allows? It might error TS2448? Actually referencing a `const` declared later inside a function body is okay because it's not executed until later; TypeScript doesn't error for function declarations? It might not. To be safe, use a variable `let pausedFlag` and expose `paused` via getter/setter? The spec wants `paused: boolean` property. We can create object:
```ts
const rocketSim: RocketSim = {
  reset: resetSim,
  step: stepSim,
  state: (): RocketState => state(),
  trail: rocketTrail,
  paused: false,
};
```
resetSim sets `pausedFlag = false` and `rocketSim.paused = false`? Same issue. Could use `pauseState` variable and define `paused` as getter? Interface property can be accessor:
```ts
const rocketSim = {
  reset: resetSim,
  step: stepSim,
  state,
  trail: rocketTrail,
  get paused(): boolean { return pausedFlag; },
  set paused(v: boolean) { pausedFlag = v; },
} as RocketSim;
```
TypeScript object with getter/setter satisfies boolean property. This is clean. `resetSim` sets `pausedFlag = false`. Use `let pausedFlag = false`. The sim object's `paused` getter returns pausedFlag. Render loop checks `rocketSim.paused`. Good. `as RocketSim` maybe needed? Structural typing with getter should match. We can annotate:
```ts
const rocketSim: RocketSim = {
  reset: resetSim,
  step: stepSim,
  state,
  trail: rocketTrail,
  get paused(): boolean { return pausedFlag; },
  set paused(v: boolean) { pausedFlag = v; },
};
```
This should compile. However `reset` function name `resetSim`; `state` function name `state` maybe conflict with state function. Good.

Need `(window as any).__rocket = rocketSim;`.

Now renderer setup. Need maybe create overlay before animation.

Let's write creation functions.

`function makeCanvasTexture(w:number,h:number, draw:(ctx:CanvasRenderingContext2D,w:number,h:number)=>void): THREE.CanvasTexture`.

Set `tex.colorSpace = THREE.SRGBColorSpace;` For normal maps no, but all color.

Ground texture repeat:
```ts
groundTex.wrapS = groundTex.wrapT = THREE.RepeatWrapping;
groundTex.repeat.set(120,120);
```
But `makeCanvasTexture` sets RepeatWrapping. Fine.

Concrete texture repeat for pad: `padTex.repeat.set(4,4)`.

Ocean texture: maybe use a simple color material with roughness. Could add a canvas texture with wave lines. Use a 512 texture, blue with subtle lighter lines, repeat 200. Good.

Roads and buildings.

Helper `addStrut(group, a, b, radius, mat)`:
```ts
function addStrut(parent: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3, radius: number, mat: THREE.Material): void {
  const dir = b.clone().sub(a);
  const len = dir.length();
  if (len < 1e-6) return;
  const geo = new THREE.CylinderGeometry(radius, radius, len, 6);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
}
```
Note `a.clone().add(b)` modifies clone; `a` untouched. Good.

Build tower:
```ts
function buildLatticeTower(width:number, height:number, levelStep:number, radius:number, mat:THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const hw = width/2;
  const corners = [new THREE.Vector3(-hw,0,-hw), ...];
  // verticals
  for each corner: addStrut(g, corner, corner.clone().setY(height), radius, mat);
  // rings + diagonals
  for (let y=0; y<=height; y+=levelStep) {
    const y2 = Math.min(y+levelStep, height);
    // horizontal at y
    for i: addStrut(g, corners[i].clone().setY(y), corners[(i+1)%4].clone().setY(y), radius*0.8, mat);
    if (y2 > y) {
      // diagonals on each side
      for i: addStrut(g, corners[i].clone().setY(y), corners[(i+1)%4].clone().setY(y2), radius*0.7, mat);
      // maybe alternate
    }
  }
  return g;
}
```
This adds many struts. Good. For tower width 8, height 85, step 5 -> 17 levels, 4*17 horizontal + 4*17 diagonal = 136, plus 4 vertical = 140 meshes. Fine.

Lightning masts: width 3, height 100, step 8 -> ~13 levels *8 = 104 meshes each *4 = 416. Total ~556. Fine. Could reduce step 10 -> 10 levels -> 80 each, 320. Good.

Tower group position (-14,0,0). Lightning masts positions.

Add a small beacon sphere on top of masts maybe red. Use MeshBasicMaterial.

Rocket building:
```ts
const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, padTop, 0);
scene.add(rocketGroup);

function addRocketMesh(geo: THREE.BufferGeometry, mat: THREE.Material, y: number): THREE.Mesh {
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.y = y;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  rocketGroup.add(mesh);
  return mesh;
}
```
Use CylinderGeometry(1.85,1.85,height,32). Need no open ends? closed. Good.

Engine section: `addRocketMesh(new THREE.CylinderGeometry(1.85,1.85,3.5,32), darkMat, 1.75)` -> from y=0 to 3.5.
First stage: height 38.5, center 3.5+19.25=22.75. `addRocketMesh(new THREE.CylinderGeometry(1.85,1.85,38.5,32), whiteMat, 22.75)`.
Interstage: height 6, center 42+3=45. dark. Actually first stage top at 42, interstage 42..48, center 45. Good.
Second stage: height 14, center 48+7=55. white. Add a dark band? A cylinder ring at y=48.2 maybe. Already interstage.
Fairing cylinder: height 4, center 62+2=64. white.
Fairing cone: `ConeGeometry(1.85,4,32)` center y=68. Cone apex at +2? Actually ConeGeometry height 4 centered at 0, apex at +2, base at -2. Position y=68 -> base at 66, apex at 70. Good. Use `ConeGeometry(1.85,4,32)`. But a cone is straight; fairing ogive better. Could use LatheGeometry for ogive. But cone is okay. Use `THREE.ConeGeometry(1.85,4,32,1,false)`. Good.

Engine nozzles: 9 nozzles. Use `CylinderGeometry(0.18,0.45,1.2,16,1,true)`. For each of 9 positions in a pattern. Engine section bottom at y=0? Wait engine section from y=0 to 3.5. Nozzles should be at y=0.6? If nozzle center y=0.6, height 1.2 -> bottom 0, top 1.2. Good. Place at y=0.6. They overlap engine section. The cylinder radius top small 0.18, bottom 0.45. The bell expands downward. Good.
Positions: center (0,0.6,0), and 8 around radius 1.0. Use angle loop. For i 0..7, x=cos*1.1, z=sin*1.1. But rocket radius 1.85, nozzle radius 0.45, fits. Add to rocketGroup. Material dark metal. `nozzle.castShadow = true`.

Add a central engine maybe. Good.

Decal planes: On +z and -z. `PlaneGeometry(3.2, 7)` at y=25, z=1.86. For -z, rotation.y = Math.PI, position z=-1.86. Material map markingTex. But the plane on cylinder tangent; from side, looks okay. Use `polygonOffset`. Add to rocketGroup. Also maybe a flag on the other side. Good.

Flame: 
```ts
const plumeUniforms = { uTime: {value:0}, uIntensity: {value:1} };
const plumeMat = new THREE.ShaderMaterial({
 uniforms: plumeUniforms,
 vertexShader: `varying vec3 vLocal; void main(){ vLocal = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
 fragmentShader: `uniform float uTime; uniform float uIntensity; varying vec3 vLocal;
 void main(){
   float t = clamp(vLocal.y + 0.5, 0.0, 1.0);
   float a = smoothstep(0.0, 0.75, t) * (1.0 - smoothstep(0.92, 1.0, t) * 0.2);
   float flick = 0.82 + 0.18 * sin(uTime * 37.0 + vLocal.x * 15.0 + vLocal.z * 11.0);
   vec3 col = mix(vec3(1.0,0.25,0.03), vec3(1.0,0.92,0.6), pow(t, 2.0));
   gl_FragColor = vec4(col * flick * uIntensity, a * 0.9);
 }`,
 transparent: true,
 blending: THREE.AdditiveBlending,
 depthWrite: false,
 side: THREE.DoubleSide,
});
```
But with additive, alpha not used? Additive uses source alpha? For AdditiveBlending, `gl_FragColor.a` is ignored? Actually blending src alpha maybe SrcAlpha, One? Three AdditiveBlending is `SrcAlpha, One`, so alpha matters. Good.

Plume mesh:
```ts
const plumeGeo = new THREE.CylinderGeometry(0.35, 2.6, 1, 24, 1, true);
const plume = new THREE.Mesh(plumeGeo, plumeMat);
plume.position.y = -0.5;
plume.scale.set(1, 35, 1);
plume.renderOrder = 2;
rocketGroup.add(plume);
```
But cylinder top at +0.5 radiusTop 0.35, bottom -0.5 radiusBottom 2.6. Scaling y by 35 -> top at 0? Wait mesh position y=-0.5, geometry centered -0.5..0.5. With scale y=35, geometry y ranges -17.5..17.5, mesh position -0.5 => -18..17. That's wrong. We want top at 0 and bottom negative. Need set `plume.position.y = -0.5 * length`? But scale applied to geometry before position. Geometry local y -0.5..0.5; scaled by length -> -0.5L..0.5L. To place top at 0, position y = -0.5L. But scaling y also scales the radius? No, scale.x/z separate. We can set position y each frame = -0.5 * length. Or use geometry translated so top at 0: `plumeGeo.translate(0, -0.5, 0)` making y range -1..0. Then scale y by length -> -length..0. Position y=0. That's easier. Create geometry, translate(0,-0.5,0). Then mesh position y=0, scale.y = length. Top at 0, bottom at -length. Good.

Similarly inner core: CylinderGeometry(0.18,0.8,1,16,1,true).translate(0,-0.5,0); scale. Material brighter.

Mach diamonds: add to plume group? Since plume geometry scaled, adding children to plume would scale them too. Better add to rocketGroup at y positions. Create 4 spheres with MeshBasicMaterial additive. Update positions y = -length * f. Scale based on width. Good.

Plume length update:
```ts
const burn = simT < burnTime && simT >= 0;
const throttle = burn ? Math.min(1, thrustAt(simT, massAt(simT)) / (m0 * g0 * 1.3)) : 0; // T0
plume.visible = burn && simAlt < 200000? maybe after 200s none. At high altitude, plume long. 
const air = 1 + Math.max(0, simAlt) / 25000;
const length = 32 * Math.min(air, 7);
const width = 1 + Math.min(air, 6) * 0.35? 
plume.scale.set(width, length, width);
```
At ground length 32 m. Rocket is 70m, plume 32m, okay. At 100km air=5, length 160m, width=1+5*0.35=2.75. Maybe wider. Use `width = 1 + Math.min(air-1, 8) * 0.45`? At ground 1, at 100km (air=5) width=2.8. Good.
But if simAlt > 100km, air=5, length=160. Fine.
Inner core scale width maybe 0.5*width, length*0.6.
Mach diamonds positions along length, scale with width.

Point light intensity: `burn ? 800 * flicker : 0`. At high altitude, still 800; in space no air but flame. Fine.

Trench glow: visible if simT < 20 and burning. Set material opacity. Use MeshBasicMaterial transparent.

Smoke spawn: as described.

Contrail line:
```ts
const maxTrailPoints = 40000;
const trailPositions = new Float32Array(maxTrailPoints*3);
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions, 3));
trailGeo.setDrawRange(0,0);
const trailMat = new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.55, depthWrite:false});
const trailLine = new THREE.Line(trailGeo, trailMat);
scene.add(trailLine);
```
Update:
```ts
function updateTrailLine(): void {
  const n = Math.min(rocketTrail.length, maxTrailPoints);
  const start = rocketTrail.length - n;
  const now = simT;
  for (let i=0;i<n;i++) {
    const p = rocketTrail[start+i];
    const tPoint = rocketTrailTimes[start+i] ?? now;
    const age = Math.max(0, now - tPoint);
    const drift = Math.min(age * 0.6, 2000);
    trailPositions[i*3] = p.x + drift; // wind +x? 
    trailPositions[i*3+1] = p.y;
    trailPositions[i*3+2] = p.z + drift * 0.3;
  }
  trailGeo.setDrawRange(0, n);
  (trailGeo.attributes.position as THREE.BufferAttribute).needsUpdate = true;
}
```
Wait trail points are in world; if we add drift, line drifts. But the trail should stay in sky and drift slowly. Use wind direction maybe (1,0,0.3) * age * 0.5. Good. But at low altitude, the contrail near pad drifts. Fine.

However trail line with thousands of points may be thick? LineBasicMaterial width ignored. At high altitude, line is white. Good. Maybe use `THREE.Line` with vertex colors for alpha fade? Not needed.

Stars:
```ts
const starCount = 2500;
const starPositions = new Float32Array(starCount*3);
for each random direction on sphere radius 9_000_000.
const starGeo = new THREE.BufferGeometry();
starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions,3));
const starMat = new THREE.PointsMaterial({color:0xffffff, size:2.2, sizeAttenuation:false, transparent:true, opacity:0, depthWrite:false, fog:false});
const stars = new THREE.Points(starGeo, starMat);
scene.add(stars);
```
Set stars.position copy camera each frame. But if stars are on sphere radius 9e6 and camera at 100km, distance from camera to stars ~9e6. Far 20e6, okay. But with sizeAttenuation false, size in pixels. Good.

Sky sphere:
```ts
const skyGeo = new THREE.SphereGeometry(12_000_000, 32, 16);
...
const sky = new THREE.Mesh(skyGeo, skyMat);
sky.renderOrder = -1000;
scene.add(sky);
```
Update sky.position.copy(camera.position). But if sky sphere centered at camera, its vertices are at distance 12e6, far 20e6. Good. However Earth sphere radius 6.371e6; sky sphere radius 12e6, Earth inside. Good.

But if sky sphere follows camera, and camera is at 100 km, the sphere center at camera. Earth sphere center at -R. The sky sphere encloses Earth. Fine.

At low altitude, sky sphere centered at camera at y=5, radius 12e6. Earth inside. Good.

Fog: Sky ShaderMaterial default fog false. Good. Stars PointsMaterial fog false.

Earth sphere: Add to scene. Material maybe `MeshStandardMaterial({map: earthTex, roughness:0.95, metalness:0})`. But directional light shadow? It casts shadow? The Earth sphere huge, could cast shadow on local scene? Actually at low altitude, the Earth sphere is below local plane; if castShadow true, it could cast weird shadows. Set castShadow false, receiveShadow false. Good.

But at high altitude, Earth is lit by sun. Fine.

Sun light position: if sunDir (0.5,0.6,0.3), sun.position = sunDir * 1000. Earth lit from above. Good.

Need `scene.add(sky)` before earth? Render order. Sky renderOrder -1000. Earth normal. Fine.

`land` and `ocean` visibility toggle.

Buildings/roads maybe group. Use seeded random? Not necessary, but deterministic for consistent. Use `let seed = 12345; function rand(): number { seed = (seed*16807)%2147483647; return seed/2147483647; }`. Use for textures too? Fine.

Canvas textures use Math.random; acceptable. But for stable, no.

Need perhaps avoid too many random geometry each reset. Assets static.

Now animation loop. Need clock:
```ts
const clock = new THREE.Clock();
let firstFrame = false;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 1/30);
  const speed = currentPlaybackSpeed();
  if (!rocketSim.paused) stepSim(dt * speed);
  const s = state();
  // update rocket transform
  rocketGroup.position.x = s.downrange;
  rocketGroup.position.y = padTop + s.alt;
  rocketGroup.rotation.z = -s.pitch;
  // update visuals
  updatePlume(s, dt);
  updateSmoke(dt, s);
  updateTrailLine();
  updateCamera(dt, s);
  updateEnvironment(s);
  updateOverlay(s);
  composer.render();
  if (!ready) { (window as any).__ready = true; ready = true; }
});
```
But `clock.getDelta()` first call maybe 0. Fine. Need `stepSim(dt*speed)` exactly min(delta,1/30)*speed. `dt` already min. Good. But if paused, no step. Fine.
Note: we call `state()` after step. Good.

But if `rocketSim.paused` true, we still update visuals with dt. Smoke emission should maybe not. Use `if (!rocketSim.paused) emitSmoke(dt, s)`. Good.

Update camera:
```ts
const lowPos = new THREE.Vector3(38, 5, 62);
const chaseOffset = new THREE.Vector3(58, 24, 58);
const smoothTarget = new THREE.Vector3();
let cameraInitialized = false;
function updateCamera(dt: number, s: RocketState): void {
  const rocketCenter = new THREE.Vector3(
    s.downrange + Math.sin(s.pitch) * 35,
    padTop + s.alt + Math.cos(s.pitch) * 35,
    0
  );
  const chasePos = rocketCenter.clone().add(chaseOffset);
  const blend = smoothstep(90, 180, s.alt);
  const desiredPos = lowPos.clone().lerp(chasePos, blend);
  if (snapCamera || !cameraInitialized) {
    camera.position.copy(desiredPos);
    smoothTarget.copy(rocketCenter);
    cameraInitialized = true;
    snapCamera = false;
  } else {
    const posLerp = 1 - Math.exp(-3.5 * dt);
    const tarLerp = 1 - Math.exp(-4.5 * dt);
    camera.position.lerp(desiredPos, posLerp);
    smoothTarget.lerp(rocketCenter, tarLerp);
  }
  camera.lookAt(smoothTarget);
}
```
But `cameraInitialized` declared outside. Good. `smoothstep` helper:
```ts
function smoothstep(edge0:number, edge1:number, x:number): number {
 const t = Math.min(1, Math.max(0, (x-edge0)/(edge1-edge0)));
 return t*t*(3-2*t);
}
```
Use for blend and sky.

At high alt, chasePos = rocketCenter + (58,24,58). But camera looks at rocketCenter. The rocket is centered. Earth below? Camera y is rocketCenter.y + 24, looking at rocketCenter. The Earth is below. Good.

But if rocket is tilted, rocketCenter x shifts. Chase offset world x positive means camera is downrange side. Fine.

At liftoff, lowPos (38,5,62) and target rocket center (0,36,0). The camera is southeast. Ocean behind rocket at z=-2000. Looking from +z toward -z, ocean visible behind. Good.

At chase, camera at rocketCenter + (58,24,58). Looking at rocket, the ocean/coast may be in background? If rocket is overhead, camera below/behind? Actually camera is above? y +24 means above rocket center. Looking down at rocket. The background is Earth below. Good.

Maybe chase offset should have negative y? To see rocket against sky, camera slightly below? But at high altitude, Earth below, so camera above rocket looking down sees Earth behind rocket. At liftoff, chase after clearing tower: camera above rocket looking down, sees ground behind. That's okay. "like a chase plane" could be beside. Use offset (60, 10, 60) less above. Distance 85. At high altitude, Earth curve visible. Let's use (55, 18, 55). Distance ~81. Good.

Now update environment:
```ts
function updateEnvironment(s: RocketState): void {
  const alt = s.alt;
  const altF = smoothstep(0, 100000, alt);
  skyMat.uniforms.uAlt.value = alt;
  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  const starF = smoothstep(70000, 100000, alt);
  (stars.material as THREE.PointsMaterial).opacity = starF;
  // fog
  const fog = scene.fog as THREE.FogExp2;
  fog.color.copy(groundFogColor).lerp(spaceFogColor, altF);
  fog.density = 0.00011 * (1 - smoothstep(0, 25000, alt));
  // hide local ground at high altitude
  const showLocal = alt < 25000;
  land.visible = showLocal;
  ocean.visible = showLocal;
  earth.visible = true;
  // maybe tower/pad visible always
}
```
But if `scene.fog` is `FogExp2`, type cast. `spaceFogColor = new THREE.Color(0x000000)`. At high altitude density 0, color irrelevant. Fine.

Stars opacity only if `starsMat`. Good.

Sky uniforms type: `skyMat.uniforms.uAlt.value = alt` but `uniforms` is `{ [key: string]: THREE.IUniform }`; value typed any. Strict okay. Could define typed uniforms:
```ts
const skyUniforms = { uSunDir: { value: sunDir.clone() }, uAlt: { value: 0 } };
const skyMat = new THREE.ShaderMaterial({ uniforms: skyUniforms, ... });
```
Then `skyUniforms.uAlt.value = alt;` fine. Similarly plumeUniforms.

Earth visibility: always true. But at low alt, local ground covers. At high, local hidden. Good.

Need update the trench glow and plume. `updatePlume(s, dt)`:
```ts
const burning = s.t < burnTime && s.t >= 0;
const m = massAt(s.t);
const thrust = thrustAt(s.t, m);
const throttle = m > 0 ? thrust / (1.3 * m0 * g0) : 0;
const air = 1 + Math.max(0, s.alt) / 25000;
const length = 34 * Math.min(air, 8);
const width = 1 + Math.min(air - 1, 9) * 0.38;
plume.visible = burning;
innerPlume.visible = burning;
plume.scale.set(width, length, width);
innerPlume.scale.set(Math.max(0.2, width*0.45), length*0.65, Math.max(0.2, width*0.45));
plumeUniforms.uTime.value += dt * 10;
plumeUniforms.uIntensity.value = 0.7 + throttle * 0.6;
// mach diamonds
for (let i=0;i<mach.length;i++) {
  const f = 0.18 + i*0.18; // 
  mach[i].position.set(0, -length * f, 0);
  const sc = Math.max(0.1, width * (0.25 - i*0.03));
  mach[i].scale.setScalar(sc * (0.8 + Math.random()*0.4)); // random flicker? use time
  mach[i].visible = burning && length > 10;
  (mach[i].material as THREE.MeshBasicMaterial).opacity = ...
}
// point light
flameLight.intensity = burning ? 900 * (0.75 + 0.25 * Math.sin(performance.now()*0.03)) : 0;
```
But use time uniform for flicker, not performance.now? Use `elapsed`. We can use `clock.elapsedTime`. Simpler use `s.t` for deterministic? For flicker, use `performance.now() * 0.03`. Fine. But for tests, animation. Use `elapsedTotal += dt` global. We can pass `elapsed` to updatePlume. `updatePlume(s, dt, elapsed)`.

Mach diamonds material opacity maybe additive. Use `MeshBasicMaterial({color:0xfff3c4, transparent:true, opacity:0.8, blending:THREE.AdditiveBlending, depthWrite:false})`. Each has own material? If same material, opacity shared. Use one material for all, opacity flicker common. Good.

Trench glow material opacity = burning && s.alt < 100 ? 0.8 : 0. Use `trenchGlow.visible`.

Point light intensity: At ground, light pad. At high altitude, still lights rocket? It's attached to rocket base, so lights rocket and plume. Fine. Intensity maybe 1200. Use `flameLight.intensity = burning ? 1200 * flicker : 0;`. With decay 2, at 5 m -> 48, bright. Good. Distance 500.

Smoke update and emission:
```ts
interface Puff { pos: THREE.Vector3; vel: THREE.Vector3; age: number; life: number; size: number; tint: THREE.Color; }
let puffs: Puff[] = [];
let smokeAccumulator = 0;
const MAX_PUFFS = 900;
function emitSmoke(dt: number, s: RocketState): void {
  if (s.t >= burnTime || s.alt > 600) return;
  const speedFactor = Math.min(4, currentPlaybackSpeed());
  smokeAccumulator += dt * 100 * speedFactor;
  while (smokeAccumulator >= 1) {
    smokeAccumulator -= 1;
    if (puffs.length >= MAX_PUFFS) break;
    const side = Math.random() < 0.5 ? -1 : 1;
    const pos = new THREE.Vector3(
      side * (26 + Math.random()*18),
      1.2 + Math.random()*5,
      (Math.random()-0.5)*12
    );
    const vel = new THREE.Vector3(
      side * (4 + Math.random()*16),
      0.5 + Math.random()*2.5,
      (Math.random()-0.5)*5
    );
    const warm = Math.random() * 0.25;
    const tint = new THREE.Color().setRGB(0.92 + warm*0.06, 0.9 - warm*0.1, 0.88 - warm*0.2);
    puffs.push({ pos, vel, age: 0, life: 9 + Math.random()*12, size: 9 + Math.random()*18, tint });
  }
  // also emit some at rocket base if alt < 50
  if (s.alt < 80) {
    // maybe not necessary; trench smoke enough
  }
}
```
But if `puffs.length >= MAX`, we still loop? break. Good. But smokeAccumulator could grow huge if capped. Set `smokeAccumulator = Math.min(smokeAccumulator, 5)`? Or reset. Use `if (puffs.length >= MAX_PUFFS) { smokeAccumulator = 0; break; }`. Good.

Update smoke:
```ts
function updateSmoke(dt: number): void {
  // update puffs
  for (let i = puffs.length - 1; i >= 0; i--) {
    const p = puffs[i];
    p.age += dt;
    if (p.age >= p.life) {
      puffs.splice(i, 1);
      continue;
    }
    p.pos.addScaledVector(p.vel, dt);
    p.vel.y += 1.1 * dt;
    p.vel.x *= Math.exp(-0.35 * dt);
    p.vel.z *= Math.exp(-0.35 * dt);
    p.vel.y *= Math.exp(-0.1 * dt);
  }
  // fill arrays
  const count = Math.min(puffs.length, MAX_PUFFS);
  for (let i=0;i<count;i++) {
    const p = puffs[i];
    const lifeF = p.age / p.life;
    const alpha = Math.pow(Math.max(0, 1 - lifeF), 1.6) * 0.55;
    const size = p.size * (1 + lifeF * 2.0);
    smokePos[i*3] = p.pos.x;
    smokePos[i*3+1] = p.pos.y;
    smokePos[i*3+2] = p.pos.z;
    smokeSize[i] = size;
    smokeAlpha[i] = alpha;
    smokeTint[i*3] = p.tint.r;
    smokeTint[i*3+1] = p.tint.g;
    smokeTint[i*3+2] = p.tint.b;
  }
  smokeGeo.setDrawRange(0, count);
  (smokeGeo.attributes.position as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.attributes.aSize as THREE.BufferAttribute).needsUpdate = true;
  ...
}
```
Need attributes names: position, aSize, aAlpha, aTint. `smokeGeo.attributes.aSize` exists. TypeScript: `smokeGeo.attributes.aSize` is `BufferAttribute | InterleavedBufferAttribute`. Cast to `THREE.BufferAttribute`. Good.

Puffs array splice while iterating backwards okay.

But `puffs` array order: newest at end. Points rendering order not sorted. Fine.

Smoke shader alpha with `gl_FragColor = vec4(vTint, a * vAlpha);` and NormalBlending. With many overlapping, will look volumetric. Good.

Need maybe set `renderOrder` for smoke? Not necessary. `depthWrite:false`. It will blend with plume. Fine.

But smoke points may be sorted incorrectly with plume; okay.

Need `uPixelScale` update on resize:
```ts
function updatePixelScale(): void {
 smokeMat.uniforms.uPixelScale.value = window.innerHeight / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) * 0.5));
}
```
Actually `Math.tan((fov*PI/180)/2)`. Use `Math.tan(THREE.MathUtils.degToRad(camera.fov) * 0.5)`. Good. Set initial and on resize.

At resize:
```ts
window.addEventListener('resize', () => {
 camera.aspect = innerWidth/innerHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(innerWidth, innerHeight);
 composer.setSize(innerWidth, innerHeight);
 updatePixelScale();
});
```
`composer.setSize` exists. Good.

Need `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))` initial.

Overlay:
```ts
const overlay = document.createElement('div');
overlay.style.position = 'absolute';
overlay.style.left = '14px';
overlay.style.top = '12px';
overlay.style.color = '#fff';
overlay.style.font = '13px/1.5 ui-monospace, SFMono-Regular, Menlo, monospace';
overlay.style.textShadow = '0 1px 3px rgba(0,0,0,0.8)';
overlay.style.whiteSpace = 'pre';
overlay.style.pointerEvents = 'none';
document.body.appendChild(overlay);
```
Buttons container:
```ts
const controls = document.createElement('div');
controls.style.position = 'absolute';
controls.style.left = '14px';
controls.style.bottom = '14px';
controls.style.display = 'flex';
controls.style.gap = '8px';
document.body.appendChild(controls);
const buttonEls: HTMLButtonElement[] = [];
const speeds = [1,10,30];
for (const sp of speeds) { ... }
```
Button style. On click: `viewerSpeed = sp; updateButtonStyles();`. But `viewerSpeed` is module-level let. Use function `setViewerSpeed(sp: number | null)`.
```ts
function setViewerSpeed(sp: number | null): void {
  viewerSpeed = sp;
  updateSpeedButtons();
}
```
But reset sets viewerSpeed null. Need call updateSpeedButtons? Reset called before overlay maybe? It can set variable; button styles update each frame? We can update each frame in overlay. Simpler update buttons in animation when speed changes? Use a function `updateSpeedButtons` that sets `button.style.opacity` based on current speed equals sp and viewerSpeed not null. Call in overlay update. But if reset, styles update next frame. Fine.
Button text: `x${sp}`. On click `viewerSpeed = sp`.
Maybe add pause button? Not required. Could add "PAUSE" button? Not required but nice. Skip to keep.

Keydown:
```ts
window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.key === '1') viewerSpeed = 1;
  else if (e.key === '2') viewerSpeed = 10;
  else if (e.key === '3') viewerSpeed = 30;
  else if (e.key === ' ') { rocketSim.paused = !rocketSim.paused; e.preventDefault(); }
});
```
Need `rocketSim` defined before event listener? We can add event listener after rocketSim defined. Fine.

Overlay update:
```ts
function updateOverlay(s: RocketState): void {
  const tStr = s.t.toFixed(1);
  const altKm = (s.alt/1000).toFixed(2);
  const vel = s.velocity.toFixed(0);
  overlay.textContent = `T+ ${tStr} s\nALT ${altKm} km\nVEL ${vel} m/s\nSPEED x${s.speed}${rocketSim.paused ? '  PAUSED' : ''}`;
  for (let i=0;i<buttonEls.length;i++) {
    const active = viewerSpeed === speeds[i];
    buttonEls[i].style.background = active ? 'rgba(255,255,255,0.85)' : 'rgba(0,0,0,0.35)';
    buttonEls[i].style.color = active ? '#111' : '#fff';
  }
}
```
Speeds array defined. Good.

But if viewerSpeed null, no button active. Fine.

Need maybe show "x10" default active? If viewerSpeed null, current speed 10 after 10s. Could highlight current speed? Not necessary. But nice. Use `Math.abs(s.speed - speeds[i]) < 0.5`. But default 1/10 not viewer choice. Could highlight current. Use active = Math.abs(s.speed - speeds[i]) < 0.5. Then at t<10, x1 active; after, x10. Good. But if viewer chose, same. Use that. No need viewerSpeed check. Good.

Now code length. Need ensure no missing declarations.

Let's write all functions.

Potential issue with `THREE.MathUtils.degToRad` type. Fine.

Potential issue: `renderer.setAnimationLoop` callback type expects `(time: number, frame?: XRFrame) => void`. We can pass `(): void => {}`. It's okay? Type is `XRFrameRequestCallback | null`; `() => void` is assignable? Function with fewer params is assignable. Yes.

Potential issue: `composer.render()` after renderer setAnimationLoop. Fine.

Potential issue: `UnrealBloomPass` constructor signature `(resolution: Vector2, strength?: number, radius?: number, threshold?: number)` yes.

Potential issue: `OutputPass` import. yes.

Potential issue: `THREE.SRGBColorSpace` exists. yes.

Potential issue: `THREE.PCFSoftShadowMap`. yes.

Potential issue: `MeshStandardMaterial` with `polygonOffset` etc. yes.

Potential issue: `CylinderGeometry` param `openEnded` at end. yes.

Potential issue: `SphereGeometry(R, 64, 32)` with R=6371000. Fine, but huge geometry with radius. Texture mapping. Good.

But `SphereGeometry` radius 6371000 and camera far 20e6. Fine.

Potential issue: Earth sphere center at y=-R, but local ground plane at y=0. The sphere top at y=0 exactly. The land plane at y=0. Z-fighting at origin? Pad covers. Fine.

But the ocean plane at y=-1.5; it is inside the Earth sphere? At origin, sphere surface y=0, ocean plane y=-1.5 is below sphere surface, so it's inside the sphere. The Earth sphere will occlude ocean plane? Wait if ocean plane is inside Earth sphere (below surface), the sphere surrounds it; from outside, the sphere front surface at y=0 is above ocean plane, so ocean plane is hidden by Earth sphere! At low altitude, ocean plane at y=-1.5 is inside Earth sphere; the sphere surface at y=0 covers it. Hmm. The land plane at y=0 coincides. But ocean plane at y=-1.5 would be hidden by Earth sphere. We want ocean visible at low altitude beyond coast. So we need Earth sphere hidden at low altitude. Yes, set earth.visible = alt > 25000. At low altitude, hide Earth sphere; local land and ocean visible. At high altitude, show Earth sphere and hide local land/ocean. Good.

But at low altitude, the Earth sphere hidden. At high altitude, local land/ocean hidden, Earth sphere visible. Transition at 25 km. Good.

So:
```ts
const localGround = alt < 25000;
land.visible = localGround;
ocean.visible = localGround;
earth.visible = !localGround;
```
At alt 25 km, switch. Fine. Could use two thresholds: land visible alt<20000, earth visible alt>15000, overlap? Not necessary.

But at high altitude, the pad/tower still at y=0 on Earth sphere. Good.

At low altitude, Earth hidden. Good.

Need local land plane size maybe 40000x40000 to horizon; but at high altitude hidden. Fine. Use land plane 30000x30000 centered z=13000? Let's define coast at z=-2000. Land plane size 30000, center z=13000 -> z from -2000 to 28000. x ±15000. Ocean plane size 100000 at y=-1.5 centered z=0. At low altitude, ocean visible beyond land edge. Horizon 7 km, land edge at z=-2000 is 2 km away; ocean visible beyond. Good. Land extends far in +z. Good.

But the land plane at y=0 and ocean at y=-1.5; at coast z=-2000, there's a cliff 1.5m. Fine.

Roads and buildings on land z > -1800. Good.

Ocean plane huge 100000x100000 at y=-1.5. At low altitude, horizon is ocean. Good.

But if land plane is 30km, from low camera looking north (-z), ocean at z<-2000 visible. Good.

Need maybe add a beach strip? Not necessary.

Now Earth texture: if Earth sphere visible at high altitude, it should look like Earth from 25km. Texture resolution 2048x1024; okay. But at 25km, the view scale is huge; texture may look low-res but fine. Could use 4096x2048 but memory. Use 2048.

Now shadows: Directional light at (sunDir * 800) with target origin. Shadow camera ortho ±300. Rocket 70m tall. Good. Pad and tower cast shadows. Land receiveShadow. The tower far from origin 14m, within ±300. Masts at ±70, within. Good.

But shadow camera near/far: sun position at 800 length, target origin, far 1500. Good.

However Earth sphere huge not cast. Fine.

Now some additional realism: Add a small "flame trench" glowing orange plane and a launch mount.

Launch mount: maybe a `BoxGeometry(10,0.8,10)` at y=0.6 dark steel under rocket. But rocket base at y=1.0. If mount top at 1.0, it supports. Add a ring? Use a box 8x0.8x8 at y=0.6 (top 1.0). But rocket base sits on it. Fine.

Hold-down clamps: four small boxes around base. Not necessary.

Tower umbilical arm: add a horizontal strut from tower to rocket at y=55. Tower at x=-14, rocket at x=0. Arm from (-10,55,0) to (-2,55,0). Add box/cylinder. Good.

Lightning masts: At positions, build lattice. Add small red beacon sphere at top. Use `new THREE.Mesh(new THREE.SphereGeometry(0.8, 8, 8), new THREE.MeshBasicMaterial({color:0xff2200}))`. Place at top.

Now buildings: Add a few hangars with white roofs. Use `BoxGeometry`. Place around x/z. Avoid pad area. Use positions like (300,0,500), (-400,0,600), etc. Height 8-20. Use materials. Add roads as dark planes along x and z. Use `PlaneGeometry` rotated -PI/2, y=0.03. Need not z-fight. Maybe use `MeshBasicMaterial` dark gray. Roads at y=0.05. Fine.

Vegetation: ground texture. Maybe add some low bushes as instanced spheres? Could add a few `ConeGeometry` trees, but not needed. The ground texture with green/brown noise will look like scrub.

Now code.

Let's ensure strict TypeScript no errors.

Potential issue with `rocketSim` object using `get paused()` in an object literal annotated as `RocketSim`. TypeScript supports getters in object literals. Yes.

Potential issue: `state` function name and object property `state`. Use `state: getState` to avoid confusion.

Let's name functions `getState`, `stepSim`, `resetSim`.

Now write.

```ts
function getState(): RocketState { ... }
```

`rocketSim`:
```ts
const rocketSim: RocketSim = {
  reset: resetSim,
  step: stepSim,
  state: getState,
  trail: rocketTrail,
  get paused(): boolean { return pausedFlag; },
  set paused(v: boolean) { pausedFlag = v; },
};
```
`resetSim` sets pausedFlag = false. Good.

But `resetSim` also needs to update `viewerSpeed`. Good.

`snapCamera` declared before `resetSim`? `let snapCamera = false;` before. Good.

Now `stepSim` references `padTop`. Define padTop before. Good.

Now code order: Physics first, then rocketSim, then renderer. But `resetSim` sets snapCamera which is declared. Fine.

Now texture functions, scene setup.

Let's draft the full file mentally.

Need ensure no `any` except window casts. Use `const ctx = canvas.getContext('2d'); if (!ctx) throw new Error('...');`.

`makeCanvasTexture`:
```ts
function makeCanvasTexture(w: number, h: number, draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas is not available');
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 4;
  return tex;
}
```
`tex.anisotropy` okay.

Ground texture draw: Use `Math.random`. Need no `ctx` null. Good.

Concrete texture: draw base, noise, cracks. For cracks use `ctx.strokeStyle`. Fine.

Marking texture: draw transparent. Need `ctx.clearRect(0,0,w,h)`. Then flag. Draw text. Use `ctx.save/restore`? Fine.

Earth texture: draw gradient, continents, clouds. Use `ctx.globalAlpha`. Fine.

Now build scene.

```ts
const scene = new THREE.Scene();
const groundFogColor = new THREE.Color(0xcfe0ea);
const spaceFogColor = new THREE.Color(0x000000);
scene.fog = new THREE.FogExp2(groundFogColor.getHex(), 0.00011);
```
`new THREE.FogExp2(color?: number, density?: number)`. `groundFogColor.getHex()` returns number. Good.

Camera.

Renderer.

Lights.

Sky.

Earth.

Land/ocean.

Pad/tower.

Rocket.

Flame.

Smoke.

Trail.

Stars.

Composer.

Overlay and buttons.

Animation.

Need order: create camera before sky? Sky uniforms use sunDir. Good.

Let's write sunDir:
```ts
const sunDir = new THREE.Vector3(0.45, 0.62, 0.3).normalize();
```
Sun position = sunDir.clone().multiplyScalar(900). DirectionalLight position. Target origin. Good.

Sky shader uses sunDir.

`skyUniforms = { uSunDir: { value: sunDir.clone() }, uAlt: { value: 0 } };`

Sky shader vertex: use `vDir = normalize(position);` Note if sky sphere position changes with camera, local position still centered. Good.

Fragment: Need `precision` automatically? ShaderMaterial adds. Good.

Use `gl_FragColor`. Fine.

Sky sphere geometry radius 12_000_000. Far 30_000_000. Good.

Stars radius 9_000_000.

Earth radius 6_371_000. Position y=-R. Far 30e6. Good.

But if camera at low altitude y=5, distance to Earth sphere surface at origin 5, but Earth sphere hidden. At high altitude, camera y=100000. Good.

Now ocean plane size 120000. At y=-1.5. It might extend beyond Earth sphere? At high altitude hidden. Good.

Land plane size 30000, center z=13000. At y=0. Good.

Pad: BoxGeometry(140,2,140) position y=0 (center), top=1. Material concrete. receiveShadow true. Good.

Pad texture repeat 6,6.

Trench: BoxGeometry(60,1.2,16) position y=0.35? center y=0.35, top 0.95, bottom -0.25. Pad top 1.0, so trench top 0.95 slightly recessed. Material black. Add to scene. But it's a solid box, not a cut; it will look like a dark strip on top of pad. Fine. `trench.receiveShadow = true`.

Trench glow: PlaneGeometry(54,10) rotated -PI/2 at y=0.96, position z=0. MeshBasicMaterial orange transparent. It will glow. But if plane at 0.96 and trench top 0.95, slightly above. Fine. Set opacity 0 initially. Add. Actually plane rotated -PI/2 lies in XZ plane. Its normal +y. Good.

Launch mount: BoxGeometry(8,0.8,8) position y=0.6. dark steel. top at 1.0. Rocket base at 1.0. Good.

Tower: buildLatticeTower(8, 85, 5, 0.22, towerMat). Position (-14,0,0). Add. Maybe tower base y=1? It should stand on pad. Set group position y=1.0? Pad top 1.0. Tower height 85 above pad -> top 86. Rocket 70. Tower taller. Good. Set `tower.position.set(-14, padTop, 0)`. The struts from y=0 to 85 local, so top 86 world. Good.

Lightning masts: buildLatticeTower(3, 100, 10, 0.12, mastMat). Position at (75, padTop, 55)? Pad is 140, so masts can be outside pad at ground y=0. But set y=padTop? They are around pad on ground. Use y=0. Maybe pad top 1, but masts on ground. Use y=0. Height 100. Fine. Positions: (80,0,60), (-80,0,60), (80,0,-70), (-80,0,-70). Add beacon at top: `const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.9, 8, 8), new THREE.MeshBasicMaterial({color:0xff2200})); beacon.position.y = 100; group.add(beacon);` But group local y=100. Good.

Tower umbilical arm: addStrut(tower, new Vector3(-10,55,0), new Vector3(-2,55,0)...)? But tower group local coordinates. If tower position (-14,1,0), local x=-10 is world -24? Wait tower local corners ±4, world tower at x=-14. The side nearest rocket is local x=+4 -> world -10. Rocket at x=0. Arm from world (-10, y, 0) to (-2, y, 0). Add to scene not tower. Use `addStrut(scene, new Vector3(-10, 56, 0), new Vector3(-2, 56, 0), 0.25, towerMat)`. But `addStrut` expects parent Object3D; scene is Object3D. Good. Or add to a group. Fine.

Tower top maybe 86. Rocket at 70. Arm at 56. Good.

Buildings/roads:
```ts
const buildingGroup = new THREE.Group();
scene.add(buildingGroup);
for (let i=0;i<18;i++) { const w=...; ... }
```
Use deterministic random? Fine. Add boxes. Use materials. Some at z< -1800? Avoid. Place at z between -1500 and 5000, x between -3000 and 3000, but avoid radius < 200 of pad. Use random. Could use fixed positions for reliability. Use array of positions:
```
const buildingSpots: [number,number][] = [[420, 800], [-650, 1200], [900, 1600], ...];
```
For each, box. Good.
Roads: a road along x at z=700, width 12, length 6000. Another along z at x=900. Use PlaneGeometry. Add center line? Not necessary.

Vegetation: perhaps add a few `Mesh` of low bushes using `SphereGeometry` scaled? Could add 100 cones? But camera low near pad; ground texture may look flat. Add some low scrub bushes around in a ring using `InstancedMesh`? Let's do simple: create 300 small green `DodecahedronGeometry(1.5)` instanced? But at 1 unit = 1m, bushes 1-3m. Use `InstancedMesh` with 200 instances. Need set matrix. This adds realism. But strict code. Use `THREE.InstancedMesh(geo, mat, count)`, matrix. Set positions within radius 3000, avoid pad radius 100. Use `const dummy = new THREE.Object3D(); dummy.position...; dummy.scale...; dummy.updateMatrix(); inst.setMatrixAt(i, dummy.matrix);` Good. Add castShadow false, receiveShadow true. Color green. Nice.

But at high altitude, local ground hidden; bushes still visible? They are at y=0, maybe tiny. Could hide with ground? Not necessary. But if Earth sphere visible and land hidden, bushes could float. At 25km, they are tiny. Fine. Could hide bushes when alt > 25000. Add to `localScenery` group and toggle. Simpler: include bushes in a group `localStuff` with land/ocean/pad/tower? But pad/tower should remain? At high alt, they are negligible. Hide all local scenery at high alt to avoid floating. But the rocket is at high alt. The pad/tower at ground would be invisible anyway. Hide them with local ground. Let's create `localGroundGroup` containing land, ocean, roads, buildings, bushes, pad, trench, tower, masts? But tower/masts at ground. At high alt, hide. That simplifies. However at alt 25km, if camera is near rocket, ground is 25km below; hiding pad/tower okay. The rocket is separate. So create `localGroundGroup` and add land, ocean, pad, trench, tower, masts, buildings, roads, bushes. Toggle visibility at 25000. At low alt, visible. At high, hidden. Earth sphere shown. Good. But the launch pad could be visible from chase at 10km? If threshold 25km, at 10km it's visible. Fine.

But smoke particles are independent; at high alt, smoke from pad might still exist? They fade. Fine.

Need `localGroundGroup` visibility. Add all local scenery to it. But if we hide at 25km, the pad goes away. At 25km, camera near rocket, not looking at pad. Fine.

But the rocket group is separate, not in localGroundGroup. Good.

Now `earth.visible = alt >= 25000`. At low alt, earth hidden. At high, localGroundGroup hidden, earth visible. Good.

At exactly transition, maybe no ground for a frame? Both toggled same frame: `localGroundGroup.visible = alt < 25000; earth.visible = alt >= 25000;`. Good.

Now localGroundGroup includes ocean plane at y=-1.5. Good.

Need the sky and stars not in group.

Now code for earth texture.

Potential issue: Earth sphere material with map and huge sphere; the texture maps with equirectangular. Good.

Now composer:
```ts
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.75, 0.55, 0.72);
composer.addPass(bloom);
composer.addPass(new OutputPass());
```
Set bloom resolution? Constructor takes resolution. On resize, `bloom.setSize`? `composer.setSize` will call passes setSize. Good.

Now `renderer.setAnimationLoop`:
```ts
const clock = new THREE.Clock();
let ready = false;
let elapsed = 0;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 1 / 30);
  elapsed += dt;
  const speed = currentPlaybackSpeed();
  if (!rocketSim.paused) {
    stepSim(dt * speed);
  }
  const s = getState();
  // update rocket
  rocketGroup.position.x = s.downrange;
  rocketGroup.position.y = padTop + s.alt;
  rocketGroup.rotation.z = -s.pitch;
  updatePlume(s, dt, elapsed);
  if (!rocketSim.paused) emitSmoke(dt, s);
  updateSmoke(dt);
  updateTrailLine();
  updateCamera(dt, s);
  updateEnvironment(s);
  updateOverlay(s);
  composer.render();
  if (!ready) {
    (window as any).__ready = true;
    ready = true;
  }
});
```
But `getState()` returns speed based on simT. If paused, speed still same. Good.

If `dt` is 0, smoke etc. fine.

`updatePlume` uses `s.t`, `s.alt`. Good.

`emitSmoke` uses `currentPlaybackSpeed()` maybe. Good.

Need `updateSmoke` after emit. Good.

Need `updateCamera` before `updateEnvironment`? environment sets sky position copy camera; camera updated first. Good.

Need `updateEnvironment` also hide local group. Good.

Now `rocketGroup.position.x` set to `s.downrange`. But `rocketGroup` was initialized at (0,padTop,0). Good. Rotation z. Good.

Trail line: if trail empty, drawRange 0. Fine.

Need `window.__scene`, `__camera`, `__renderer` immediately after creation:
```ts
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```
Set after renderer/camera/scene created. Good. Also `(window as any).__rocket = rocketSim;`. Good.

Ready after first composer.render. Good.

Now let's check strict TypeScript issues.

1. `THREE.Material` vs `THREE.MeshStandardMaterial`: addStrut accepts `THREE.Material`, Mesh constructor accepts `Material | Material[]`. Good.

2. `mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());` dir is Vector3. Good.

3. `const corners = [new THREE.Vector3(-hw,0,-hw), ...]`; when using `corners[i]` type Vector3. Good.

4. `buildLatticeTower` returns Group. Good.

5. `ctx.fillStyle` etc. Good.

6. `tex.anisotropy = 4`. Good.

7. `THREE.MathUtils.degToRad`. Good.

8. `smokeMat.uniforms.uPixelScale.value` type any; fine.

9. `stars.material` is `Material | Material[]`. Cast: `const starMat = new THREE.PointsMaterial(...)`; then use starMat.opacity directly. Good.

10. `plumeUniforms.uTime.value += dt * 10;` value any, fine. But if value typed any, okay. Could define `const plumeUniforms = { uTime: { value: 0 }, uIntensity: { value: 1 } };` then `plumeUniforms.uTime.value += ...` works (number). Good.

11. `skyUniforms.uAlt.value = s.alt;` works.

12. `scene.fog` type `Fog | FogExp2 | null`. We set `scene.fog = new THREE.FogExp2(...)`. In update, cast `const fog = scene.fog as THREE.FogExp2;`. Good.

13. `mesh.geometry` etc. Fine.

14. `mach` array type `THREE.Mesh[]`. `mach[i].material` type `Material | Material[]`. Cast to MeshBasicMaterial. Good.

15. `flameLight` PointLight. Good.

16. `trenchGlow.material` type Material | Material[]. Cast. Good.

17. `smokeGeo.attributes.position` type `BufferAttribute | InterleavedBufferAttribute`. Cast to BufferAttribute. Good.

18. `smokeGeo.setDrawRange(0, count)` exists. Good.

19. `renderer.outputColorSpace = THREE.SRGBColorSpace;` exists.

20. `renderer.toneMapping = THREE.ACESFilmicToneMapping;` exists.

21. `camera.lookAt(smoothTarget)` accepts Vector3. Good.

22. `THREE.Clock` getDelta. Good.

23. `window.addEventListener('keydown', (e: KeyboardEvent) => {...})`. Good.

24. `buttonEls` array. Good.

25. `document.body.appendChild(renderer.domElement)` okay.

26. CSS style properties: `style.font = '...'` okay. `style.pointerEvents = 'none'` okay.

27. `button.style.border = '1px solid rgba(255,255,255,0.5)'` etc.

28. `button.addEventListener('click', () => { viewerSpeed = sp; });` viewerSpeed is let. Good.

29. `updateSpeedButtons` maybe not needed. Use overlay update.

30. `speeds` array type number[]. Good.

31. `buttonEls[i].style.background` etc. Good.

32. `s.velocity.toFixed(0)` number. Good.

33. `Math.hypot` okay.

34. `Number.isFinite` okay.

35. `guard` loop. Good.

36. `rocketTrailTimes[start + i] ?? now` works with number | undefined. TS target? ES2020? Nullish coalescing okay. Strict. Fine.

37. `Math.min(rocketTrail.length, maxTrailPoints)` and `start = rocketTrail.length - n`. Good.

38. `trailPositions` typed Float32Array. `trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions, 3));` Good. Update needsUpdate cast.

39. `rocketTrail` array push. Good.

40. `state` return `velH`, `velocity`, `downrange` extra. Interface includes. Good.

41. `RocketSim.trail` type `TrailPoint[]` matches. Good.

42. `rocketSim` object with getter/setter in annotated literal. Should compile. Let's confirm: 
```ts
const rocketSim: RocketSim = {
  reset: resetSim,
  step: stepSim,
  state: getState,
  trail: rocketTrail,
  get paused(): boolean { return pausedFlag; },
  set paused(v: boolean) { pausedFlag = v; },
};
```
In TypeScript, object literal with getter/setter is allowed, and type annotation checks property `paused` is boolean. Yes.

43. `resetSim` sets `pausedFlag = false`. Good.

44. `snapCamera` set true in reset. But `resetSim` may be called before `snapCamera` declared? We declare before functions. Good.

45. `currentPlaybackSpeed` uses `simT` and `viewerSpeed`. Good.

46. `viewerSpeed` cleared in reset. Good.

47. `getState` returns `speed: currentPlaybackSpeed()`. Good.

48. `rocketSim.paused` accessed in animation. Good.

49. `window.__ready` set after first frame. Good.

50. `__rocket` assigned. Good.

Now potential issue: The `stepSim` function pushes trail point even when dt<=0. But if `dt` is NaN? `Number.isFinite(dt)` false. Push. Fine. If dt negative, push. Not important.

Now visual details: Need ensure plume shader `vLocal` uses position after geometry translate. We translate geometry by -0.5 y. Then local y ranges -1..0. Fragment `t = clamp(vLocal.y + 1.0, 0.0, 1.0);` Because top at 0 -> t=1; bottom -1 -> t=0. Earlier I used +0.5 for centered geometry. Since translate -0.5, y range -1..0. So use `vLocal.y + 1.0`. Let's set that. Or don't translate geometry and use position y = -0.5*length. Simpler: keep geometry centered and scale, set mesh.position.y = -0.5 * length each frame. Then vLocal.y centered -0.5..0.5. Use t = vLocal.y + 0.5. But scaling y changes vLocal? In vertex shader, `position` is original geometry position before scale, so vLocal.y is -0.5..0.5. Good. The mesh scale transforms it. Position offset -0.5L. So top at 0. We can keep geometry centered and set plume.position.y = -0.5 * length in update. Then `t = vLocal.y + 0.5`. Good. Let's do that, avoid translate. For inner plume same. Update position y = -0.5 * length. But if width scale x/z and length scale y, geometry y -0.5..0.5 -> scaled -0.5L..0.5L; position -0.5L -> -L..0. Good. Top at 0. Good.
So:
```ts
plume.scale.set(width, length, width);
plume.position.y = -0.5 * length;
```
Inner: scale y length*0.7, position y = -0.5 * length*0.7. Good.
Mach diamonds positions y = -length*f. Good.

Fragment `vLocal.y + 0.5` gives 0 at bottom, 1 at top. Good.

Plume shader geometry `CylinderGeometry(0.35,2.6,1,24,1,true)` centered. Good.

Inner plume `CylinderGeometry(0.15,0.9,1,16,1,true)`. Good.

Now `updatePlume`:
```ts
function updatePlume(s: RocketState, dt: number, elapsed: number): void {
 const burning = s.t < burnTime && s.t >= 0;
 const m = massAt(s.t);
 const thrust = thrustAt(s.t, m);
 const throttle = thrust / T0;
 const air = 1 + Math.max(0, s.alt) / 25000;
 const length = 34 * Math.min(air, 8);
 const width = 1 + Math.min(air - 1, 9) * 0.38;
 plume.visible = burning;
 innerPlume.visible = burning;
 plume.scale.set(Math.max(0.2, width), length, Math.max(0.2, width));
 plume.position.y = -0.5 * length;
 innerPlume.scale.set(Math.max(0.1, width*0.4), length*0.7, Math.max(0.1, width*0.4));
 innerPlume.position.y = -0.5 * length * 0.7;
 plumeUniforms.uTime.value = elapsed * 10;
 plumeUniforms.uIntensity.value = 0.6 + throttle * 0.7;
 // mach
 for (let i=0;i<machDiamonds.length;i++) {
   const md = machDiamonds[i];
   const f = 0.16 + i * 0.17;
   md.position.y = -length * f;
   const flick = 0.75 + 0.25 * Math.sin(elapsed * 20 + i * 3.1);
   md.scale.setScalar(Math.max(0.1, width * 0.22 * flick));
   md.visible = burning && length > 8;
 }
 // light
 const flick = 0.7 + 0.3 * Math.sin(elapsed * 31.0 + Math.sin(elapsed*7.0)*2.0);
 flameLight.intensity = burning ? 1100 * flick : 0;
 // trench glow
 const glowMat = trenchGlow.material as THREE.MeshBasicMaterial;
 glowMat.opacity = burning && s.alt < 120 ? 0.85 * flick : 0;
 trenchGlow.visible = glowMat.opacity > 0.01;
}
```
But `throttle = thrust / T0` could exceed 1? T0 is max at liftoff, thrust limited lower later, so ≤1. Good. At t=200, burning false. Good.

Point light attached to rocketGroup at y=-1? It moves. Good.

Mach diamonds positions relative to rocketGroup (not plume). Since plume is a child of rocketGroup, and machDiamonds also child. Their y positions negative. Good. But when rocket pitches, both tilt together. Good.

Now `machDiamonds` material shared. `md.visible` per mesh. Good. `md.scale.setScalar` exists on Vector3. Good.

Now `updatePlume` uses `plumeUniforms.uTime.value = elapsed * 10;` but `elapsed` real time. Good.

Now `emitSmoke` uses `currentPlaybackSpeed()`; if paused not called. Good.

Now `updateSmoke` uses `puffs.splice` while iterating backwards. Good. But if we splice, then fill arrays from puffs. Good.

Need cap puffs before filling. `const count = Math.min(puffs.length, MAX_PUFFS);` But puffs length never > MAX because emission checks. Good.

Need `smokeAccumulator` reset if paused? Not needed.

Now `updateTrailLine` uses `simT` global. If paused, same. Fine. It updates every frame. Good.

Now `updateEnvironment`:
```ts
function updateEnvironment(s: RocketState): void {
  const alt = s.alt;
  const altF = smoothstep(0, 100000, alt);
  skyUniforms.uAlt.value = alt;
  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  starMat.opacity = smoothstep(70000, 100000, alt);
  const fog = scene.fog as THREE.FogExp2;
  fog.color.copy(groundFogColor).lerp(spaceFogColor, altF);
  fog.density = 0.00011 * (1 - smoothstep(0, 25000, alt));
  const localVisible = alt < 25000;
  localGroundGroup.visible = localVisible;
  earth.visible = !localVisible;
}
```
At alt=0, fog.density 0.00011. At 25km, 0. Good. `earth` visible at alt>=25000. Good.

But `sky.position.copy(camera.position)` and `stars.position.copy(camera.position)` every frame. For sky, if camera moves, sphere moves; the shader's vDir is local. Good. For stars, points move with camera; no parallax. Good.

Potential issue: Earth sphere is positioned at (0, -R, 0) and camera at 100km. The sky sphere centered at camera radius 12e6. Earth sphere radius 6.371e6 centered below. The sky sphere encloses Earth. Good.

Now `updateOverlay` uses `speeds`. Good.

Now `updateCamera` uses `smoothTarget` and `cameraInitialized`. Good.

At reset, `snapCamera = true`. But `cameraInitialized` remains true. In update, if snapCamera true, snap. Good. At first frame, snap. Good.

Now `lowPos` maybe should be adjusted if rocket goes downrange. Low camera fixed. Good.

Need ensure `camera.position` initial not (0,0,0)? First frame updateCamera sets. Good.

Now building localGroundGroup. Let's code.

```ts
const localGroundGroup = new THREE.Group();
scene.add(localGroundGroup);
```

Land/ocean add to localGroundGroup. Pad, trench, tower, masts, buildings, roads, bushes. Rocket separate.

But `trenchGlow` also in localGroundGroup. Fine.

Now Earth separate: `scene.add(earth)`.

Sky and stars separate.

Now building roads: Use `MeshBasicMaterial` or Standard. Use `MeshStandardMaterial({color:0x2b2b2b, roughness:1})`. Plane at y=0.05. Add to group. Need rotation. `road.rotation.x = -Math.PI/2; road.position.y = 0.05;` Good.

Buildings: Use `BoxGeometry` with y position height/2. Add.

Bushes: InstancedMesh. Need `THREE.DodecahedronGeometry(1.5, 0)`. Material green. Count 250. For each, random position in ring radius 150..3000, avoid ocean? Land z > -1800. Use random x [-5000,5000], z [-1500,6000], but avoid pad radius < 120. Set y=0.6. Scale random 0.5..1.5. `dummy.updateMatrix(); inst.setMatrixAt(i, dummy.matrix);`. `inst.instanceMatrix.needsUpdate = true;`. `inst.receiveShadow = true;`. `inst.castShadow = false;`. Add to localGroundGroup. Good.

But `InstancedMesh` type and `dummy.matrix`. Good.

Now road positions: one along x at z=600: `PlaneGeometry(6000,12)` rotated -PI/2. Another along z at x=900: `PlaneGeometry(12,6000)`. Good.

Buildings: fixed spots:
```
const spots: [number, number][] = [[450, 900], [-700, 1200], [1200, 1800], [-1500, 2200], [900, 3200], ...];
```
Use loop, height 6+random*10, width 20+random*40, depth 15+random*30. Position y=height/2. Add. Material color random gray. Add. Good.

Need avoid ocean at z<-2000. Spots z>500. Good.

Now pad concrete texture. `padTex.repeat.set(8,8)`. Good.

Trench glow plane: `PlaneGeometry(56, 12)` rotated -PI/2, position y=0.93. Material `new THREE.MeshBasicMaterial({color:0xffaa33, transparent:true, opacity:0, blending:THREE.AdditiveBlending, depthWrite:false})`. Add. It will be at y=0.93, trench top 0.95, slightly inside. Good.

Now tower material: `new THREE.MeshStandardMaterial({color:0x3b3f44, roughness:0.7, metalness:0.5})`. Masts same. Good.

Now `buildLatticeTower` with `addStrut` uses `mesh.castShadow = true; receiveShadow = true;` okay. For many struts, shadows may be heavy but okay.

Now rocket materials. Need maybe `MeshPhysicalMaterial` for white body with clearcoat? Use `MeshStandardMaterial`. Physical based. Add `envMapIntensity`? no env. Fine.

Rocket body markings plane. Need create `decalTex`. Use `makeCanvasTexture(512,1024,...)`. But transparent background. In draw: `ctx.clearRect(0,0,w,h);` Then draw. Good.

Decal material: `new THREE.MeshStandardMaterial({map: decalTex, transparent:true, alphaTest:0.02, roughness:0.5, metalness:0.05, depthWrite:false, polygonOffset:true, polygonOffsetFactor:-1, polygonOffsetUnits:-1})`. `depthWrite:false` may cause it to render behind? It's fine. But transparent decal on cylinder. Good.

Decal plane positions: `new THREE.PlaneGeometry(3.3, 7)`. For +z: position (0, 25, 1.86). For -z: position (0, 25, -1.86), rotation.y = Math.PI. Add to rocketGroup. But the plane is flat and tangent; from side, looks like a sticker. Fine. Maybe use two planes at x=±1.86 with rotation.y = ±PI/2? Better have flag visible from camera. Camera low at +x,+z looking; the +z decal visible. The -z decal not. Add both +z and -z. Good.

Could add a black band at y=48? Interstage. Good.

Engine nozzles: 9. Use `nozzleGeo` shared. `const nozzleGeo = new THREE.CylinderGeometry(0.18,0.45,1.2,12,1,true);` For center and 8 around. Add. `mesh.position.set(x,0.6,z)`. But engine section from y=0 to 3.5; nozzles at 0.6. Good. Material `metalMat` maybe dark. Use `nozzleMat = new THREE.MeshStandardMaterial({color:0x2a2c2e, roughness:0.4, metalness:0.8})`.

Now flame light: `new THREE.PointLight(0xffaa66, 0, 600, 2);` position y=-2. Add to rocketGroup. `flameLight.castShadow = false` (default). Good.

Now smoke shader uniform uPixelScale updated after camera creation. Need call `updatePixelScale()` after smokeMat created. Or set initial in resize. We'll create smokeMat after camera. Good.

Now `updatePixelScale`:
```ts
function updatePixelScale(): void {
  const scale = window.innerHeight / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) * 0.5));
  smokeMat.uniforms.uPixelScale.value = scale;
}
```
`camera.fov` degrees. Good.

Need `smokeMat` declared before function? Function declaration hoisted, but `smokeMat` const defined later. Called after creation. Fine. But TypeScript might complain about used before declaration? It generally doesn't for functions referencing later const? It can if function is called before initialization, but TS doesn't do control flow for that? It may error "Block-scoped variable 'smokeMat' used before its declaration" if the function body references a variable declared later in same scope? I think TS allows because function body is deferred. But to be safe, declare `let smokeMat: THREE.ShaderMaterial;` before function? Or define `updatePixelScale` after smokeMat. We'll define after smokeMat. Good.

Similarly, `resetSim` references `snapCamera` declared before. Good.

Now window event listener after rocketSim. Good.

Let's write code in order:

1. imports
2. interfaces
3. physics constants and functions, rocketSim, window assign.
4. renderer, camera, scene, lights, sky, earth, local ground, pad, tower, rocket, plume, smoke, trail, stars, composer, overlay, events, animation.

Need ensure `padTop` available in physics. Define before.

Let's write.

Potential issue: `THREE.CanvasTexture` colorSpace for marking texture with transparency. Fine.

Potential issue: Using `ctx.font = 'bold 72px sans-serif'` no external font. Fine.

Potential issue: The flag drawing. Need stripes. Use loops.

```ts
const flagX=48, flagY=90, flagW=220, flagH=130;
for (let i=0;i<13;i++) {
 ctx.fillStyle = i%2===0 ? '#b22234' : '#ffffff';
 ctx.fillRect(flagX, flagY + i*(flagH/13), flagW, flagH/13);
}
ctx.fillStyle='#3c3b6e';
ctx.fillRect(flagX, flagY, flagW*0.42, flagH*0.54);
ctx.fillStyle='#fff';
for (let i=0;i<5;i++) for (let j=0;j<4;j++) { ctx.beginPath(); ctx.arc(flagX+10+i*18, flagY+8+j*16, 3,0,Math.PI*2); ctx.fill(); }
```
Fine.

Text: `ctx.fillStyle='#111'; ctx.font='bold 88px sans-serif'; ctx.fillText('FALCON', 40, 760);` Maybe vertical? It's on 3.3x7 plane, text horizontal. Good. Add "9" maybe. Fine.

Now ground texture. Good.

Now earth texture. Use random continents:
```ts
for (let i=0;i<32;i++) {
 const x = Math.random()*w;
 const y = h*0.15 + Math.random()*h*0.7;
 const rx = 20 + Math.random()*180;
 const ry = 15 + Math.random()*90;
 ctx.fillStyle = `rgba(${30+Math.random()*60|0},${80+Math.random()*80|0},${40+Math.random()*40|0},0.8)`;
 ctx.beginPath();
 ctx.ellipse(x,y,rx,ry,Math.random()*Math.PI,0,Math.PI*2);
 ctx.fill();
}
```
But `ctx.ellipse` supported. Fine. Clouds white translucent.

Now `earthTex` wrapS/T? For sphere, default ClampToEdge? Actually SphereGeometry uses uv 0..1, no repeat. `makeCanvasTexture` sets RepeatWrapping; fine. But at seam, repeat maybe. Use `earthTex.wrapS = THREE.RepeatWrapping;` It's fine. But for Earth, if repeat, seam okay. Could set `earthTex.wrapS = THREE.RepeatWrapping; earthTex.wrapT = THREE.ClampToEdgeWrapping;`. `THREE.ClampToEdgeWrapping` exists. Good.

Now create Earth material. `MeshStandardMaterial({map: earthTex, roughness:1, metalness:0})`. Maybe `emissive: 0x000000`. Fine. But at high altitude, Earth lit by directional light. The sun light's shadow camera far 1500, but Earth sphere at huge distance, directional light still lights it (directional light infinite). Good.

Now sky shader uses `uSunDir` and `uAlt`. Need `vDir` normalized. In fragment, `vec3 dir = normalize(vDir);` Actually vertex passes normalized already. Good.

Sky fragment:
```glsl
uniform vec3 uSunDir;
uniform float uAlt;
varying vec3 vDir;
void main() {
  vec3 dir = normalize(vDir);
  float altF = clamp(uAlt / 100000.0, 0.0, 1.0);
  float y = dir.y;
  vec3 horizon = vec3(0.70, 0.82, 0.92);
  vec3 zenith = vec3(0.10, 0.32, 0.68);
  vec3 ground = vec3(0.80, 0.84, 0.80);
  float up = clamp(y, 0.0, 1.0);
  vec3 col = mix(horizon, zenith, pow(up, 0.45));
  col = mix(ground, col, smoothstep(-0.25, 0.02, y));
  float spaceMix = smoothstep(0.0, 1.0, altF);
  col = mix(col, vec3(0.0), spaceMix);
  float sun = max(dot(dir, normalize(uSunDir)), 0.0);
  col += vec3(1.0, 0.85, 0.65) * pow(sun, 600.0) * (1.0 - spaceMix * 0.85);
  col += vec3(1.0, 0.72, 0.45) * pow(sun, 8.0) * 0.05 * (1.0 - spaceMix);
  gl_FragColor = vec4(col, 1.0);
}
```
At alt=100km, spaceMix=1, col=0. Sun glow almost gone. Good. At 70km, spaceMix=0.7, mostly black but stars opacity 0? smoothstep(70000,100000,70000)=0. At 85km, 0.5. Good.

But `smoothstep(0.0,1.0,altF)` is same as altF. Could just `col *= 1.0 - altF`? But use mix. Fine. At altF=1, black.

Stars opacity: `smoothstep(70000,100000,alt)`. At 70km 0, at 100km 1. Good. "Stars must appear above about 70 km and be clearly visible above 100 km." At 85km 0.5 visible. Good.

Now star positions: random on sphere radius 9e6. Use uniform distribution:
```ts
const u = Math.random()*2-1;
const theta = Math.random()*Math.PI*2;
const r = Math.sqrt(1-u*u);
x = Math.cos(theta)*r*9e6; y = u*9e6; z = Math.sin(theta)*r*9e6;
```
Good.

Now `starMat.opacity = 0` initial. Good.

Need `starMat.fog = false`; PointsMaterial has fog property. Yes.

Now `localGroundGroup` visibility initially true. Earth initial false. Good.

Now `updateEnvironment` sets `earth.visible = !localVisible`. At first frame alt=0, earth false. Good.

Now `localGroundGroup` includes land/ocean etc. Good.

Now `updateCamera` uses `lowPos` and `chaseOffset` constants. Define before function. Good.

Now `smoothstep` helper. Define before use. Good.

Now issue: `smoothstep` function name may conflict with GLSL? no.

Now `updateOverlay` uses `overlay` and `buttonEls`, `speeds`. Define before. Good.

Now `emitSmoke` uses `MAX_PUFFS`, `puffs`, `smokeAccumulator`, `currentPlaybackSpeed()`. Good. `smokeAccumulator` declared before. Good.

Now `updateSmoke` uses `smokePos`, etc. Define before. Good.

Now `updateTrailLine` uses `rocketTrail`, `rocketTrailTimes`, `simT`, `trailPositions`, `trailGeo`, `maxTrailPoints`. Define before. Good.

Now `updatePlume` uses `plume`, `innerPlume`, `machDiamonds`, `flameLight`, `trenchGlow`, `plumeUniforms`, `burnTime`, `massAt`, `thrustAt`, `T0`. Define before. Good.

Now `updateEnvironment` uses `skyUniforms`, `sky`, `stars`, `starMat`, `scene`, `groundFogColor`, `spaceFogColor`, `localGroundGroup`, `earth`. Define before. Good.

Now `getState` etc.

Now code in one file. Let's write carefully.

Potential TypeScript issue: `ctx.ellipse` available in lib.dom. yes.

Potential issue: `renderer.setAnimationLoop(() => { ... })` callback returns void. Good.

Potential issue: `clock.getDelta()` if animation loop time. Good.

Potential issue: `elapsed += dt` but dt min. Good.

Potential issue: `window.innerWidth` etc. Good.

Potential issue: `document.body.style.background = '#000';` okay.

Potential issue: `document.body.style.overflow = 'hidden';` okay.

Potential issue: `renderer.domElement.style.display = 'block';` okay.

Now let's produce final code.

Double-check physics mass linear: `m0 + (dry-m0)*(t/burnTime)` at t=0 m0, t=200 dry. Good.

Thrust limited to 3*m*g0. At t=0, 3*m*g0=16.18e6 > T0. At t=200, 3*dry*g0=6.47e6 < T0, so thrust 6.47e6. At exact t=200, thrustAt returns 0 because `t >= burnTime`. Good. So at 199.99, 6.47e6. At 200, 0. Good.

Pitch: after 10, smoothstep. At 150, 0.5. Good.

Gravity at alt. Good.

Integration: `simAcc = aV` stores last substep's net vertical acc. If dt=0, acc unchanged. Good.

At reset, `simAcc=0`. Good.

`state().speed` current playback. Good.

`reset()` clears viewer choice and paused. Good. But spec says reset clears viewer's choice. It doesn't say paused. Setting paused false is okay. Maybe if test sets paused true, reset expects paused true? Unlikely. But to strictly follow, maybe reset should not change paused. However "reset(): time 0, the rocket on the pad, trail emptied" no mention paused. It says paused boolean. I'd leave paused unchanged? Hmm. The viewer's choice cleared, but paused is not a choice? It's a flag. Maybe reset should not clear paused. But for clean, some expect paused false. The spec: "reset(): time 0, the rocket on the pad, trail emptied (keep the same array object)" and "reset() clears the viewer's choice." It doesn't say reset clears paused. To be safe, do not modify paused in reset. But if paused was true, reset leaves paused true. That's fine. But our resetSim sets pausedFlag=false currently. We can remove that to follow spec. However initial paused false. Tests might set paused true, call reset, expect? Not specified. I think reset should probably also unpause? The spec only says clears viewer's choice. I'll not change paused to be safe. But then if user pauses and resets, still paused. Acceptable. Do not set paused. So remove `pausedFlag = false` from resetSim. But initial pausedFlag false. Good.

But reset also sets snapCamera true. Fine.

Now `viewerSpeed = null` in reset. Good.

Now `rocketSim.paused` setter updates pausedFlag. Good.

Now step: if paused, render loop doesn't call step. Good.

Now overlay display speed: if viewerSpeed null, speed 1 or 10. Good.

Now buttons highlight current speed using `Math.abs(s.speed - speeds[i]) < 0.5`. If viewerSpeed 30, s.speed 30, x30 active. Good.

Now event listener for keys: if e.key '1', viewerSpeed=1. But after t<10, speed 1 anyway. Good. If e.key '2', speed 10. If '3', 30. Good. Space toggles pause. Not required but okay. Prevent default for space. Good.

Now `updateOverlay` uses `s.speed.toFixed(0)`? speed could be 1/10/30. Use `x${s.speed}`. Good.

Now `overlay.textContent` includes mission data. Good.

Now final code length large but acceptable.

Let's write.

One more thing: `THREE.FogExp2` constructor `new THREE.FogExp2(groundFogColor.getHex(), 0.00011)`. `groundFogColor.getHex()` returns number. Good.

Now `land` plane material with map. `land.receiveShadow = true;` okay.

Ocean material maybe `MeshStandardMaterial({color:0x123a52, roughness:0.25, metalness:0.1})`. At low altitude, ocean flat. Add a slight map? Could use ocean texture. Let's create ocean texture with wave lines for realism. `makeCanvasTexture(512,512, ...)` blue base with lighter horizontal lines. Repeat 200. Use map. Good.

Ocean plane rotated -PI/2, position y=-1.5. receiveShadow false. Good.

Land plane rotated -PI/2, position (0,0,13000). Size 30000. Wait center z=13000 with size 30000 -> z from -2000 to 28000. Good. x from -15000 to 15000. Good.

Ocean plane size 120000, position z=0, y=-1.5. It spans z -60000..60000. At coast z=-2000, ocean visible. Good.

But land plane z from -2000 to 28000; at z=-2000, land edge. Ocean plane at y=-1.5 below. Good.

Roads and buildings should be on land z> -1800. Good.

Now Earth sphere center y=-R. Surface at origin y=0. But land plane at y=0; at z=13000, Earth sphere surface is y= -13000^2/(2R) = -13.3 m. Land plane floats above. But Earth sphere hidden at low alt. At high alt, land hidden. Good.

Now `localGroundGroup.visible = alt < 25000`. At alt 25km, camera near rocket, local ground hidden. Earth visible. Good. But what about the ocean/coast? At 20km, local ground visible; horizon of flat ocean. At 25km, switch to Earth. Acceptable.

Maybe threshold 15km for better Earth curve. Use 12000? At 12km, camera near rocket, ground 12km below. Local flat ground might look odd. Switch at 15km. Use 15000. `const localVisible = alt < 15000;`. At 15km, Earth shows. Good. But at alt 10km, local ground still visible and flat. Fine. Use 15000. In updateEnvironment, `smoothstep(0,25000,alt)` for fog density. Fine.

`earth.visible = alt >= 15000`. Good.

Now `localGroundGroup` includes pad/tower. At 15km, hidden. The rocket at 15km, pad 15km below, tiny. Fine.

Now camera transition at 90..180 m. At alt 180, chase camera. Good.

Now smoke emission at alt < 600. Smoke at pad. At alt > 600, no more. At high speed, smoke may stop quickly. Fine.

Now trail line: at reset trail empty. On step, push center. Good. The line from trail. At start, trail has one point; line invisible. As steps, line. Good.

Need `trailGeo.setDrawRange(0, n)` where n could be 1; Line with 1 point maybe no draw. Fine.

Now `updateTrailLine` drift: `const drift = Math.min(age * 0.45, 1500);` Add x and z. This makes old trail drift. Good.

But if trail points are at high altitude and drift, line floats. Fine.

Now `trailMat` opacity maybe fade with altitude? White contrail in space? A contrail only in atmosphere. At high altitude, should fade. Use `trailMat.opacity = 0.55 * (1 - smoothstep(40000, 100000, s.alt))`? But trail stays in sky and drifts. At high altitude, the trail behind rocket in space should be less visible. The requirement: "the contrail stays in the sky and drifts slowly." It should persist at high altitude? A contrail in space? Actually exhaust plume in vacuum no contrail. But they want visible white contrail behind rocket. Keep opacity 0.55. Fine.

Now potential issue: `trailLine` line width ignored. At high altitude, line thin. Could add `LineBasicMaterial` with `linewidth` but no. Maybe use a tube? Not necessary. Could use two lines with slight offsets to thicken? Not needed. The trail is visible.

Maybe use `THREE.Line` with vertex colors? no.

Now check code for missing `updatePixelScale` call. Call after smokeMat creation and on resize. Good.

Now `smokeMat` shader uses `uPixelScale`. Good.

Now `renderer.setPixelRatio` and composer setSize. Good.

Now `composer.setSize` on resize. Good.

Now window event listener for resize. Good.

Now final code.

Let's write in one block.

Need no markdown outside code block. The prompt says reply with single ts code block and nothing else. Good.

Let's ensure import path exactly `'three/addons/...'`. Good.

Now code.

Potential TypeScript issue: `const smokeGeo = new THREE.BufferGeometry(); smokeGeo.setAttribute('aSize', new THREE.BufferAttribute(smokeSize, 1));` The attribute names used in shader. Good.

Potential issue: `gl_PointSize` max. Fine.

Potential issue: `THREE.ShaderMaterial` with attributes automatically? Yes, attributes are from geometry. Good.

Potential issue: `varying vec3 vTint;` set from attribute. Good.

Potential issue: `aTint` attribute name type. Good.

Now final.

Let's write out.

Check `updateSmoke` fill arrays: `smokeTint` is Float32Array. `p.tint.r` etc. Good.

`smokeSize` array length MAX. Good.

`smokeAlpha` length MAX. Good.

`smokePos` length MAX*3. Good.

Now `emitSmoke` while loop:
```ts
while (smokeAccumulator >= 1) {
  smokeAccumulator -= 1;
  if (puffs.length >= MAX_PUFFS) { smokeAccumulator = 0; break; }
  ...
}
```
Good.

Now `smokeAccumulator += dt * 110 * Math.min(4, Math.max(1, currentPlaybackSpeed()));` But if speed 10, 4; if speed 1, 1. Good. At speed 30, 4. Fine. Actually at speed 10, liftoff t<10 lasts 1 s real, emission 440 puffs. Good. At speed 30, lasts 0.33s, 440/s *0.33=145 puffs. Fine. At speed 1, 110/s *10=1100, capped 900. Good.

Now `emitSmoke` condition `if (s.t >= burnTime || s.alt > 600) return;`. At t<200 and alt<600. At liftoff, t<10, alt<600. Good. After 600m, no smoke. Fine. But smoke from pad should continue even after rocket leaves? It billows. The puffs already emitted continue. Good.

Now `updateSmoke` updates puffs even at high altitude. They fade. Good.

Now `puffs` array can have 900. The shader points. Good.

Now `updatePlume` `flameLight.intensity = burning ? 1100 * flick : 0;`. At t=0, burning true. Good.

Now `trenchGlow` opacity. Good.

Now `machDiamonds` creation:
```ts
const machDiamonds: THREE.Mesh[] = [];
const machMat = new THREE.MeshBasicMaterial({color:0xfff0c0, transparent:true, opacity:0.85, blending:THREE.AdditiveBlending, depthWrite:false});
for (let i=0;i<4;i++) {
 const md = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 8), machMat);
 md.visible = false;
 rocketGroup.add(md);
 machDiamonds.push(md);
}
```
Good.

Now `plume` and `innerPlume` add to rocketGroup. Good.

Now `plumeMat` uniforms `uIntensity`. Good.

Now `updatePlume` uses `innerPlume.position.y`. Good.

Now `plumeUniforms.uTime.value = elapsed * 10;` The shader uses `sin(uTime * 37.0 + ...)`; if uTime=elapsed*10, frequency high. Good.

Now `updatePlume` `const throttle = thrust / T0;` if thrust 0, 0. Good.

Now `updateEnvironment` `starMat.opacity = smoothstep(70000, 100000, alt);` At high alt, 1. Good.

Now `skyUniforms.uAlt.value = alt;` Good.

Now `sky.position.copy(camera.position);` Good.

Now `stars.position.copy(camera.position);` Good.

Now `fog.density = 0.00011 * (1 - smoothstep(0, 25000, alt));` At alt 0, 0.00011. At 25km, 0. Good. But at high alt, fog density 0, so fog color irrelevant. Good.

Now `localGroundGroup.visible = alt < 15000; earth.visible = alt >= 15000;`. Good.

Now `earth` variable is a Mesh. Good.

Now `localGroundGroup` contains land/ocean etc. Good.

Now one more: `renderer.setAnimationLoop` callback uses `elapsed` global. Good.

Now `updateOverlay(s)` after environment. Good.

Now `composer.render()`. Good.

Now `__ready`. Good.

Now first frame sets ready. Good.

Now if `renderer.setAnimationLoop` callback is called with time, we ignore. Good.

Now final code.

Let's ensure no `Math.random` in updatePlume causing non-deterministic flicker; we use sin. Good.

Now `updateCamera` uses `s.alt` and `s.pitch`, `s.downrange`. Good.

Now `cameraInitialized` variable. Good.

Now `snapCamera` set true in reset. Good.

Now `resetSim` does not set paused. Good.

Now `updateCamera` if snapCamera true: set camera position and target, snapCamera=false. Good.

Now `lowPos` constant. Good.

Now `chaseOffset` constant. Good.

Now `smoothTarget` vector. Good.

Now `smoothstep` helper. Good.

Now final.

Check for `THREE.MathUtils.degToRad` import. yes.

Now output.