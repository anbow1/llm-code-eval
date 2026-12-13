We need to produce a single TypeScript file with Three.js scene. Must compile with tsc --strict. Need imports from 'three' and addons. Need to be careful with TypeScript strict errors especially with addon imports types — three addons have types in @types? Typically "three/addons/..." types exist in three package's examples/jsm d.ts? The prompt expects it. We can use imports like:

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

Need tsc strict zero errors. We don't have compiler to verify. Need avoid type errors: window as any okay. For addon modules, types should exist. Risk OutputPass might not exist in older three, but likely. Could use composer with RenderPass + UnrealBloomPass and then output? With ACES tone mapping, output pass needed. Alternatively skip OutputPass to reduce risk? But bloom pass then renderer tone mapping may not apply to composer output? Actually EffectComposer render target may have color space; add OutputPass recommended. We'll use it. tsc strict: need no implicit any; add types.

Need implement physics. Let's design.

Scene:
- Renderer, ACESFilmic tone mapping, exposure ~0.55-0.9, shadowMap enabled, PCFSoft.
- scene fog exponential? Use FogExp2(0xbfd4e0, ~0.00008?) Units meters, huge distances. Sky addon with atmospheric scattering. Sky at ground? Sky addon renders skydome and sun. But sky driven by altitude to black above 100km. Sky addon can be scaled but at 100km it's still blue. Need custom sky shader or Sky addon with uniforms to change? Simpler: use custom large sphere with ShaderMaterial gradient based on altitude, stars. The prompt asks atmospheric scattering e.g. Sky addon or own shader. We'll do custom sky shader with sun and haze and altitude-driven colors + stars points. Good.

- Ground: huge plane or displaced with procedural texture. Florida coast: ground plane green, ocean to horizon behind pad. Need coordinate: launch pad at origin. Rocket axis Y. Atlantic ocean on horizon behind pad. Camera looks toward rocket. Set ocean plane at z negative? Let's define ground extends from z = +? We can create land plane centered at origin, ocean beyond coastline at z = -20000? Hmm. Pad near coast. Camera near pad at (45, 10, 70) looking at rocket? Rocket at origin. The Atlantic on horizon behind pad means in direction behind rocket from camera. Could place ocean plane covering world at y=0 except land? Easier: a giant ocean plane at y=-0.5 from z=-1000 to -200000 and land plane from z=-500 forward. But horizon distances with fog.

We need camera ascend with rocket. At altitude, see coastline and ocean, curve Earth. Ground plane is flat; curve of Earth maybe not visible unless add a large sphere? For realism, could add earth curvature by using large sphere? But physics altitude up to maybe 150km. Camera near rocket at 100km; looking down at Florida. The ground plane at y=0 is flat 200km; horizon won't curve. Could create a large sphere for Earth radius 6.371e6 centered at (0,-R,0), with land and ocean patches? But initial pad at origin, sphere surface y=0 approximately. Use a sphere geometry radius R, centered at y=-R. At small area, curvature negligible. For distant view, sphere gives curvature. But texturing land/ocean on sphere with simple material tricky. Could use a giant circular land disk (radius 50 km) at y=0 plus ocean plane to horizon, and maybe no curvature. Requirement "view of coast, curve of the Earth" realism. Could add curvature by bending ground? Use a custom shader for ground plane with y offset by -x^2/(2R) in vertex shader? Or use Earth sphere with procedural texture. Let's consider.

At 100 km altitude, Earth curvature visible. We can create a planet sphere of radius R with a canvas/procedural texture representing Florida coast (green land + blue ocean) and use it as ground. But the pad and local geometry need sit on sphere surface at origin. At origin (0,0,0), sphere centered at (0,-R,0) has surface y=0. Tangent local plane. For small x,z, sphere surface drops by ~ (x^2+z^2)/(2R). Local pad is within 100m, negligible. We can use a sphere mesh radius R with 256 segments, centered at (0,-R,0), with procedural map generated in canvas: a large texture with land/ocean, coastline. But mapping sphere UV: top? Sphere UV equirectangular. The pad at the north pole? Sphere geometry has poles at y ±R. We want local area at top of sphere? Center (0,-R,0); top point y=0 corresponds north pole? Sphere geometry vertices: phiStart etc. UV maps long/lat. At top pole (y=+R relative center) maps v=1. So place texture such that land at top pole? But then coast orientation? Equirectangular pole distortion huge. Could use a plane-like patch instead. Maybe simpler: giant flat land plane with radial curvature via vertex displacement and ocean plane same? Hmm.

Could make Earth sphere with shader colors: at local top, green land, at z negative ocean? Complex.

Alternative: Use a large flat ground plane out to 200 km, and add a slight downward curvature by using PlaneGeometry with vertex y adjustment based on distance from origin: y = -(x^2+z^2)/(2R). This gives Earth curvature for distant points. The plane can be 400km across, with many segments (e.g. 200x200 => 40k vertices). Ground texture procedural; ocean region beyond coastline. For land vs ocean, use vertex colors or texture. Use canvas texture with coastline and roads/buildings? But large plane with canvas texture 1024 maps 400km, too low resolution for local pad. Could layer: local terrain plane 4km detailed, plus distant earth plane curvature. The local terrain plane (flat) at y=0 for 100km radius could hide curvature? At 100km altitude, if ground extends flat, horizon is wrong. But we can have local detailed terrain only to 2km, then a curved large plane from 2km outward with ocean/land. Simpler: one large curved plane with a procedural shader: compute land vs ocean based on position and noise, color green/blue, plus roads? We need local pad concrete, roads, buildings separate. The ground plane shader can be textured. But a shader with vertex curvature and fragment land/ocean/noise would look good. The plane can be 1000 km across with 512x512 segments (262k vertices, heavy but okay). Or use lower segments around? Need not too heavy.

Maybe use a large PlaneGeometry(400000, 400000, 256,256) rotated -PI/2, with vertex displacement downward curvature. But plane oriented: PlaneGeometry lies in XY, rotate to XZ. To displace Y based on original x,z? We can construct custom geometry with positions at y = -r^2/(2R). Use a plane with many segments. But the surface at radius > maybe 250km. From 100km altitude, horizon at distance sqrt(2 R h) ~ sqrt(2*6.371e6*1e5)= ~1.13e6 m = 1130 km. Need plane ~2000 km. 512 segments over 2000km ~4km cells, okay for distant curvature but local pad fine separately. Use local terrain for near field up to 5km. Distant earth sphere better.

We can implement an Earth sphere: SphereGeometry(R, 128, 64), mesh centered at y=-R. But only top area visible. Use a procedural canvas texture with a coastline. UV mapping pole issue: at top pole is the local area; Florida at top pole, everything distorted but near top only small region. Distances: on sphere, the angular distance for 1000km is 0.157 rad. In equirectangular UV, near pole, longitude variation maps small x? At top pole texture maps all longitudes to one point; local area around pole becomes distorted. To show Florida coast, we need a patch centered at north pole: a circular patch in UV around v=1. But sphere UV at v near 1, u corresponds longitude, so coast line at a specific longitude would be a wedge. Not good.

Alternative use an "Earth patch" as a big sphere segment (not full sphere) with planar projection? Could create a curved disk using a custom PlaneGeometry displaced with y=-r^2/(2R), with texture in x,z coordinates. That's exactly curved plane; no pole distortion. Use two meshes: near detailed 8km flat plane; far curved ground plane 2000km. The seam at 8km maybe okay if far plane y at 8km = -5m, slight below; near plane flat at 0; overlap maybe. Use far plane with same y=0 at origin but curved down. Near plane at y=0.05. Seam hidden by fog. Good.

Far ground: use custom shader with procedural land/ocean. Need coastline. Define land region: perhaps the pad is on a barrier island/coast; ocean to the east (negative z maybe). We can define coastline at z = -1200 m (behind pad), ocean beyond negative z. But from camera looking toward rocket, behind pad is negative z. Place pad at origin, ocean from z < -1500 to -infinite. Land for z > -1500. Also ocean to sides? Florida coast: Atlantic to east. With camera low near pad at z=+70 looking toward -z, ocean behind rocket is good. Define coastal line with sine variation. Far shader computes world position (using world coords) and if z < coastLine(x) -> ocean blue, else land green with noise. Add haze.

The far ground plane size 2,000,000 m, segments maybe 400x400, displaced by curvature. But plane centered at origin with vertices far; r up to 1.4e6, drop = r^2/(2R) = (1e12)/(1.27e7)=78km. At horizon, okay. Could be below camera. Need not render back? Fine. With fog? FogExp2 at altitude? For space, fog should turn off? We can adjust fog density with altitude. But fog on ocean horizon pale haze.

At high altitude, the far ground (curved plane) should show Florida and ocean. If only plane, no Earth curvature around horizon beyond 2000km. Maybe okay.

Need stars above 70km, visible above 100km. Implement Points with random positions on large sphere radius 900000? Sky sphere radius maybe camera far 2e6. Stars at radius 500000, only visible when star opacity >0 based on altitude. Use ShaderMaterial with point size and opacity uniform. Or PointsMaterial with transparent, opacity. Need stars behind. Set depthWrite false.

Sky: custom ShaderMaterial on a huge sphere (radius 600000?) centered on camera? If camera moves up to 100+ km, a sky sphere at radius 800000 centered on camera would move? We can update sky mesh position to camera each frame. Or a skydome sphere radius 1e6 with BackSide; camera within. At high altitude, camera inside. Use vertex shader to compute direction. Need gradient: horizon color pale haze, zenith blue; at altitude colors darken. At 0km, sky blue. At 100km black. Also sun disc? Could draw sun glow via shader. Use uniforms: uAltitude, uSunDir, uTime. Fragment computes y direction; mix horizon/zenith by pow(max(dir.y,0),...), add sun glow. At altitude, horizon color turns dark blue/black. Stars separate.

At high altitude, direction down could show nothing (sky sphere behind earth) – we will see ground below. Good.

Sun light: directional. Set position relative to scene; at high altitude, direction constant. Shadows from sun: directional light with shadow camera covering pad area. For pad shadows. At high altitude, maybe disable shadow? Keep.

Postprocessing bloom. Use EffectComposer, RenderPass, UnrealBloomPass, OutputPass. Need resize composer.

Rocket geometry:
- 70m tall, 3.7m diameter. Use cylinder radius 1.85, height 60? Falcon 9: first stage ~42m, interstage 5m, second stage ~12m, fairing ~13m. Total ~70. Use group positioned at origin (base at y=0?). Rocket mesh group with base at 0; body from y=0 to 70.
- Use MeshStandardMaterial white with roughness 0.35 metalness 0.2.
- Engine section: darker band at base, nozzles: 9 cylinders/cones arranged in circle. Need flame.
- Interstage darker band around y=42-45.
- Markings: canvas texture with flag and "SPACEX" lettering. Create canvas 1024x1024 maybe draw black text and flag. Apply to a thin plane or cylinder side? Use decal plane attached to rocket side. Easier create a CanvasTexture with transparent background and map onto a PlaneGeometry (10m x 18m) placed on side of body at z=1.86+? But plane flat on curved surface; place slightly outside. Or use a cylindrical band texture with map. Could create a texture for body with markings wrapped? Simpler plane decal facing camera? But camera moves around. Add two decals on opposite sides. Use CanvasTexture with transparent background; plane material transparent, map, alphaTest. Place at z = 1.87, y = 55, rotate? Plane default XY facing +Z, good. Put on +z side; camera initially at +z looking toward origin, sees front side. Add on -z side rotated PI.

- Nose fairing: use sphere/cone? A nose cone (ConeGeometry) atop body. Use cylinder tapered? Use LatheGeometry for fairing profile: base radius 1.85, height 13, ogive. Or use CylinderGeometry(1.85, 0.4, 13, 32) plus sphere cap? Let's create Mesh using LatheGeometry from points forming nice nose: radius profile from y=0 radius 1.85 to y=10 radius 1.3 to y=13 radius 0.2? Actually fairing is a cone with rounded tip. Use LatheGeometry with points. Ensure normals maybe computed.

- Second stage/interstage: slightly different color.

- Grid fins? small boxes on interstage.

- Engine nozzles: 9 cone/cylinder nozzles at base. Use CylinderGeometry with openEnded, metal dark, maybe bell shape: cylinder radiusTop 1.0 radiusBottom 1.4 height 1.8? Actually nozzles point down. Place base at y=0. Use cylinders at y=-0.2? The rocket base at y=0 on pad. Flame starts below nozzles. Place nozzle bells from y=0 to y=-1.5. Could rocket body start at y=1? Let's set rocket group base at y=1 (nozzles height). We can model from y=0 to 70, engines at y=0.5. Need pad at y=0, rocket standing with nozzles above pad. Group position y=0; engine nozzles from y=0.5 downward to 0? Fine.

Flame/plume:
- Use a cone or several meshes with additive blending and shader. At launch, core white-yellow at nozzles fading to orange, Mach diamonds. Need plume grows longer/wider with altitude. Use a group anchored at rocket base, moving with rocket. ShaderMaterial for plume: custom gradient along length, noise/flicker. Use CôneGeometry or CylinderGeometry open ended, additive. For upward rocket, flame points downward (negative y). We can use a cylinder along -Y, transparent additive, custom shader with uv.y. Or create several cones. Additive blending, depthWrite false.
- Add a bright core sphere / point light.
- Flickering light: PointLight at base, intensity based on time and throttle. Add to rocket group? For pad lighting, light position updates. A SpotLight? Use PointLight with distance ~300, intensity high, color orange/white. Shadows maybe off for performance.
- Smoke/steam: many soft particles (sprites) with canvas texture radial gradient. Need clouds from flame trench rolling sideways then rise. Use a Sprite system or Points with custom shader. Sprites with opacity. Generate maybe 200 particles. Use procedural radial soft texture on canvas. Each particle has position, velocity, size, life, etc. They spawn at t liftoff and during first ~20s. Since simulation time may be sped x10, we need particle update with scaled time? The render loop step advances physics by dt*speed. For smoke, we can update with real time or with simulated dt? At speed x10, smoke should evolve quickly? Launch lasts minutes; if speed x10, smoke may billow fast. We'll update particles with simulated time delta but capped. The physics step called with dt*speed; use same delta for smoke, but maybe cap to 0.1? Actually smoke should roll over seconds. At x10, it'll do in seconds. Fine. Need particles from trail/con. Update per frame with dtScaled but at speed 30, large jumps; use substeps? Could update with min(delta*speed, 0.05)? Hmm. Visual only. Use `const simDt = Math.min(delta,1/30)*speed` and update clouds with min(simDt, 0.1) plus multiple? We'll just use deltaReal * speed, cap 0.2.

Cloud texture: Generate canvas 64x64 radial gradient white transparent. SpriteMaterial with map, transparent, depthWrite false, blending Normal? For smoke white, normal or additive? Use normal with color gray/white. Soft sprites.

Particle system: individual THREE.Sprite objects for 200? Fine. Each particle assigned sprite, update scale. Need avoid z-fighting? depthWrite false.

- Contra/trail: visible white contrail behind rocket drawn from trail points. Use line segments? Trail array of {x,y,z}. Need update continuously. Use THREE.Line with BufferGeometry dynamic positions. Trail points per step call; one per step() could be thousands when speed. Physics step called every frame; trail point per step. Over flight, ~200s*? If at 60fps, ~? At speed 10, 200 sim seconds in 20 real seconds -> 1200 trail points. Fine. But at x30 200 sim sec in 6.6 real seconds -> 400 points. Wait step is called every frame with dt*speed. Trail one per step call = one per frame, not per sim substep. So ~400 points. Good. Trail represents actual rocket positions each frame; spacing large at high speed, but line okay. However for contrail in sky, we need draw from trail points. Trail array world points includes actual altitude; at speed 30, points spaced 30*0.016*velocity huge (~5km). Still okay. Need maybe append intermediate positions within step? Spec says one per step() call, so we keep exactly. To show contrail, use line with points. Maybe use a tube? Use LineBasicMaterial white transparent. At high altitude thin. Could use a custom shader with alpha based on index? Simpler line.

Need also rocket follows physics state position: alt is altitude; x/horizontal displacement? Physics state includes alt, vel, speed, pitch, acc. Equations: vertical and horizontal acceleration. Need compute horizontal displacement and velocity. state() specified only t, alt, vel, acc, pitch, speed. But trail points x,y,z world points. Rocket x/z horizontal position evolves. We need maintain posX, posZ maybe. Let horizontal direction be +x or -z? For pitch gravity turn, choose along +x maybe. Rocket initially at origin. Pitch angle from vertical, thrust component: vertical T cos(pitch), horizontal T sin(pitch). Gravity vertical. Horizontal acceleration = (T/m)*sin(pitch). No drag (not specified). Mass linear. g(h). Integrate fixed substep <=0.02.

Need throttle limited 3*m*g0: thrust T = 1.3*m0*g0 until burn end, but limited to 3*m*g. At liftoff m0, T=1.3*550000*9.81 = ~7.01e6 N; 3*m*g = 16.2e6, so no limit. As mass decreases, T remains constant, max thrust limit is large, so no limit. But "limited to 3 * m * g0 (throttle)" means T = min(T, 3*m*g0); after burn zero. Fine. At burn m from 550k to 220k. But spec says burn 200s, mass falls linearly from m0 to dry mass. So mass function during burn; after burn dry mass.

Pitch: 0 at liftoff; after 10s grow (gravity turn), reaching about 0.5 rad at 150s, never decreases. Need implement pitch(t): 0 for t<10; from 10 to 150 smooth to ~0.5. Could use pitch = 0.5 * smoothstep((t-10)/140). Ensure nondecreasing. After 150, maybe keep 0.5 or continue? Spec only says reaching about 0.5 at 150 and never decreases. Could keep constant 0.5 after 150. Maybe continue slightly? Keep 0.5. For realism, maybe pitch increases to ~1.2 rad later? But not specified. Use pitch = 0.5 * smoothstep. Need nondecreasing. Use monotonic cubic. At t<10 0. Use t = clamp((t-10)/140), s = t*t*(3-2t), pitch = 0.5*s. Good.

Acceleration: net vertical acceleration = (T/m)*cos(pitch) - g(h) (maybe throttle limit? use effective thrust). At burnout, T=0. state().acc returns net vertical acceleration. vel should be vertical velocity? Spec says state(): { t, alt (m), vel (m/s), acc (net vertical acceleration, m/s^2), pitch, speed }. Likely vel = vertical velocity. speed = total speed (sqrt(vx^2+vy^2)). The display velocity can use total speed? It says velocity; use speed. Trail points x,y,z.

Rocket cannot go below pad: if alt <0 set 0 and vertical velocity max(0)? On pad before liftoff, thrust T=1.3mg > weight, so it lifts immediately at t=0 if step. But spec: pitch 0 at liftoff; after 10s starts. Should launch at t=0. Since T=1.3*m*g0 > m*g0, acc positive. It will lift instantly. Fine. "rocket on the pad" reset at time 0. If user presses play, it lifts. Maybe no hold-down. That's okay. But "Liftoff" t=0. Maybe keep alt=0 until t small? Could hold for t<1s? Not specified. Could let it move. But visual smoke starts at t=0. We'll set smoke emission when t < 20 and altitude low or t around launch. Good.

Physics integration: Use substeps <=0.02. For each substep, update time, mass, thrust, pitch, h, velocities. Need ensure mass linear over burn. At t exactly 200, mass dry. During burn use m = m0 + (dry - m0)*(t/200) clamped. After burn dry. Thrust = t<200 ? min(1.3*m0*g0, 3*m*g0) : 0. Actually if t<burn. Note mass decreases; the limit 3*m*g0 at t=200 = 3*220000*9.81=6.47e6, while T=7.01e6, so throttled near end. Need include.

Vertical velocity, horizontal velocity. Horizontal accel = T*sin(pitch)/m. Vertical accel = T*cos(pitch)/m - g(h). There is no horizontal gravity. Use semi-implicit Euler: v += a*dt, p += v*dt. At h <=0 clamp 0 and vy = max(vy,0). If descending later? It will go up due thrust; at burnout, still high. Later gravity. It may fall. But within scene maybe not. Keep pad floor.

Trail: one point per step() call with current rocket position. Need "keep same array object" on reset. So initialize const trail: {x,y,z}[] = []; reset: trail.length = 0. The window.__rocket.trail = trail. In step, push {x: posX, y: alt, z: posZ}. The rocket object position x, y, z. Note coordinate: vertical y. Use horizontal along z? Let's choose pitch direction +z? Camera initially at z=60 looking toward origin (rocket). If rocket pitches away from camera (negative z?) It might go into distance. Could be fine. For visibility, pitch toward +x? Camera can follow. Use horizontal axis +x, rocket drifts east. Initial camera at (40, 5, 70) looking at rocket; rocket starts moving right. The chase camera can follow. Ocean behind at z negative. Pitch +x means along coast? Fine.

Need camera:
- Low camera near pad looking up at liftoff. Start position maybe (45, 8, 80) looking at rocket mid (0,20,0) or at (0, 30). Need see rocket. Use camera position (60, 5, 90), look at (0, 25, 0). Since rocket is 70m tall, need look at mid 30. Initial camera at 100m distance, FOV 45; rocket fills. At liftoff, camera fixed, rocket ascends; when it clears tower (~80m) and altitude > maybe 100m, switch to chase. "once the rocket clears the tower the viewer travels with it, close to the rocket (within about 100 m, like a chase plane)". Implement camera mode: if altitude < 100m and t< maybe, low camera fixed looking at rocket base/center. Once alt > 100m, chase position relative to rocket, at offset e.g. (60, 10, 90) (distance ~110) looking at rocket center. Smooth interpolation with lerp. Need account high altitude and velocity; camera moves with rocket. Offset could rotate? Keep world offset in +x,+z and slight y to see rocket from side/below. At high altitude, ocean/coast below visible. Camera should be within 100m of rocket: offset length ~80. Use chase offset (45, 8, -60?) Let's choose camera relative to rocket: (55, 12, 70) length ~90. It looks at rocket center (rocket base + 35). At high alt, camera sees rocket and plume and Earth below. Smooth using exponential damping: camera.position.lerp(target, 1 - exp(-k*dtReal)). LookAt target lerp. For low mode: camera fixed; target rocket mid (0, 30, 0) or follow rocket base? When rocket rises, low camera target should track rocket to keep in frame. But then if camera doesn't move, rocket appears smaller. We can keep low camera fixed and look at rocket center; for first 10s, rocket rises to maybe? Let's simulate quickly: acc ~ 1.3g - g = 0.3g = 2.94 m/s^2 initially. At 10s alt ~150m. So it clears tower quickly. Camera low is only few seconds. Good. Keep fixed camera at (50, 4, 90) target (0, 35, 0) maybe with smooth tracking and no switch until alt>80. Then chase.

Wait physics mass decreases over 200s; thrust constant T=1.3*m0*g0 = 7.0MN. Initial acceleration 0.3g=2.94. After 10s mass ~533,500, acc = 7.0e6/533500 - 9.81 = 13.1-9.81=3.3. At 100s mass ~385k, acc=18.2-9.81=8.4. So altitude at 10s: 0.5*3*100=150m; at 20s ~? 600m. Chase starts around alt>80, ~7s. Good.

At t=200 burnout, mass 220k, velocity huge? Let's estimate: average acc maybe ~7 m/s^2, 200s -> v~1400 m/s, altitude ~140km. g decreases. So reaches space. At x30 speed, flight 200s takes ~7s. Fine.

Need speed logic:
- Playback speed: default 1 for t<10, then 10 unless viewer chose speed. Keys 1,2,3 set x1,x10,x30. Buttons set. reset clears viewer's choice.
- Implement chosenSpeed: number | null = null. getSpeed(): if chosenSpeed !== null return chosenSpeed; else return rocket.t < 10 ? 1 : 10. But state().speed returns current. When t crosses 10, speed goes to 10. The render loop computes current speed before step? It calls step(min(delta,1/30)*speed). We should get speed based on current t. If t<10, speed=1; after 10, 10. If chosen, chosen. When step advances beyond 10, next frame speed 10. Good.
- Buttons and overlay: Create DOM overlay with CSS via JS, append to body. Need no other HTML. Create div with styles. Also buttons. Use `document.createElement`. Ensure canvas appended and overlay positioned. Buttons: "x1", "x10", "x30", pause maybe? Spec only three buttons. Add pause toggle? Could add. Also show data. Need update overlay each frame. Speed display from state().speed. Mission data T+ time, altitude km, velocity m/s.

- Pause: `window.__rocket.paused`. Add key 'p' maybe pause. Not required but useful. Could add button pause. But spec only three buttons. Optional. We'll add pause on space? But no need. We can add keyboard 'p'. But key 1,2,3 conflict? Fine. Use 'p' toggles paused maybe. Add button? Not requested; skip or add. Might be okay. Keep simple.

Important: `window.__rocket.reset()`, `step`, `state`, `trail`, `paused` accessible. Define interface for rocket simulator. We need avoid strict property assignment errors.

Potential issue: TypeScript strict with `window as any` okay. `const win = window as any; win.__scene = scene;`.

Need use `requestAnimationFrame`? Use setAnimationLoop.

Need implement `renderer.setAnimationLoop(animate)`. First frame ready: use flag. After renderer.render or composer.render first time set `__ready = true`. But composer.render triggers render; set after. The render loop first call. Good.

Need physics state and rocket object update. We need a single `rocketSim` object.

Let's design code structure.

Imports:
```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```
If using custom sky, don't need Sky addon. But prompt says e.g. Sky addon or own shader; own shader okay. Avoid Sky import to reduce dependency. But maybe use Sky addon? Custom sky is more control. We'll implement own. But then no Sky import. Addons only postprocessing.

Need types for addon imports: EffectComposer, RenderPass, UnrealBloomPass, OutputPass. These should be typed. Good.

Potential strict errors:
- When using `canvas.getContext('2d')`, returns CanvasRenderingContext2D | null. Check null.
- `Texture` etc.
- `MeshStandardMaterial` etc.

Shader uniforms typed as `{ [uniform: string]: THREE.IUniform }` okay.

Let's implement functions.

Renderer:
```ts
const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.9;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```
Set canvas style maybe.

Scene:
```ts
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xaec8dc, 0.00005);
```
Fog density in 1/m: at 1km exp(-0.00005*1000)=0.95, okay; at 100km 0.0067. But at high altitude we want less haze? Adjust density with altitude: set scene.fog.density = lerp(0.00008, 0.000002, alt/100km). Actually at high alt, no fog maybe. We'll update.

Camera:
```ts
const camera = new THREE.PerspectiveCamera(48, innerWidth/innerHeight, 0.5, 5_000_000);
camera.position.set(55, 6, 95);
```
Far 5e6.

Sun:
DirectionalLight color 0xfff3e0 intensity 3? Physically correct? In three r155 lighting units changed, but intensity. Use 3.0. Position at (500,800,300). Shadow camera near/far. Need shadow map 2048, bias.
```ts
sun.position.set(500,800,300);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 2000;
const d=400;
sun.shadow.camera.left=-d; right=d; top=d; bottom=-d;
sun.shadow.bias=-0.0005;
```
Shadow camera centered at origin. But directional light target at origin. At high altitude, shadows only near pad; okay. Could update sun target to rocket? Not necessary; pad shadows. Maybe disable shadow at high alt? Keep.

Add hemisphere/ambient light for fill.

Sky:
Implement custom sky with a sphere radius 1e7? Camera far 5e6. Need sky inside far. Use radius 4e6. But camera at 100km inside. Stars at 3.5e6. Use depthWrite false and renderOrder -1000. The sky sphere centered on camera each frame? Its radius 4e6, camera moves up to 200km, still inside. But if sky sphere centered at origin, and camera at 200km, still inside. At 100km, okay. But we want sky direction relative to camera. The sky shader uses normalized vertex position; if camera moves, direction slightly different but negligible. Better update sky.position.copy(camera.position). But then sphere moves; direction from center. Use vertex position normalized. Set sky.matrixAutoUpdate true; update each frame. Use BackSide, depthWrite false, depthTest false? If depthTest false, drawn behind everything? With renderOrder -1000 and depthWrite false, it will be drawn first but then other objects draw over. If depthTest false, it may overlay? Need depthTest true but sphere at huge radius (inside far) behind. With camera inside sphere, BackSide renders inner surface at distance 4e6. Depth test okay. But if sphere radius 4e6 and far 5e6, ground at far 2e6, so sky behind. Fine. Stars at radius 3.9e6 less than sky? Then sky drawn behind stars? Actually stars should be in front of sky (sky black). Set stars radius 3.5e6, sky 4e6, depthTest false for sky? Hmm. If sky sphere radius 4e6 and stars at 3.5e6, stars are closer and draw over. Good. But sky shader should not occlude stars if depthWrite false. Sky renderOrder -1000. Stars renderOrder -999. Good.

Sky shader:
Uniforms: uAlt (0-100km maybe), uSunDir normalized, uTime.
Vertex: `vWorldDir = normalize(position);` Actually sphere vertices; direction = normalize(position). Since sphere centered at camera? If sky position = camera, vertex pos relative center = position. Use normalize(position). 
Fragment:
```glsl
vec3 dir = normalize(vDir);
float y = clamp(dir.y, -1.0, 1.0);
float h = max(y, 0.0);
float altNorm = clamp(uAlt / 100000.0, 0.0, 1.0);
// ground sky color
vec3 zenith0 = vec3(0.10, 0.32, 0.66); // blue
vec3 horizon0 = vec3(0.75, 0.85, 0.92); // pale
vec3 zenith1 = vec3(0.0, 0.0, 0.005); // black space
vec3 horizon1 = vec3(0.02, 0.04, 0.10); // dark blue
vec3 zenith = mix(zenith0, zenith1, smoothstep(0.15, 1.0, altNorm));
vec3 horizon = mix(horizon0, horizon1, smoothstep(0.05, 0.7, altNorm));
float grad = pow(clamp(y,0,1), 0.55);
vec3 col = mix(horizon, zenith, grad);
// Add haze near horizon
float haze = exp(-abs(y)*12.0) * (1.0 - altNorm*0.8);
col += vec3(0.15,0.20,0.25)*haze;
// sun
float sd = max(dot(dir, uSunDir), 0.0);
col += vec3(1.0,0.8,0.5)*pow(sd, 2000.0)*8.0; // disc
col += vec3(1.0,0.6,0.25)*pow(sd, 30.0)*0.3;
// below horizon darker/earth? sky sphere below horizon not visible due ground. If visible above? 
if (y < 0.0) col = mix(col, vec3(0.02,0.06,0.09), clamp(-y*4.0,0,1));
```
Need gamma? Shader colors are linear? Since renderer tone mapping ACES applies to output? With OutputPass, render target linear. Sky material not toneMapped? MeshBasicMaterial? ShaderMaterial default toneMapped true? Actually ShaderMaterial not automatically tone mapped unless include tonemapping_fragment. Raw ShaderMaterial output won't be tone mapped by renderer? In three, ShaderMaterial fragment output goes through? Tone mapping is applied in material shaders if `toneMapped` and include chunks. Custom shader without chunks won't tone map. But composer OutputPass applies tone mapping? OutputPass shader applies tone mapping? OutputPass includes toneMapping? Let's recall: OutputPass performs tone mapping and color space conversion. Yes, in newer three, OutputPass applies renderer.toneMapping. So custom shader output (linear) then OutputPass tone maps. Fine.

Stars:
Create BufferGeometry positions random on sphere radius 3.9e6. Need opacity based on altitude. Use PointsMaterial size 3000? In world units, point size in pixels if sizeAttenuation true; for far stars, sizeAttenuation false maybe. Use size 2 (pixels). PointsMaterial({color:0xffffff, size:2, sizeAttenuation:false, transparent:true, opacity:0, depthWrite:false}). But size in pixels; okay. Need random distribution. Set renderOrder. Update opacity = smoothstep(70km,100km,alt). Actually "Stars must appear above about 70 km and be clearly visible above 100 km." Use opacity = clamp((alt-60000)/40000,0,1)? Then at 70k some, 100k 1. Use smoothstep. Also maybe reduce with daylight? Fine.

Sky at high altitude: from blue to black at 100km. Use altitude.

Ground/terrain:
Create local terrain (4km x 4km) with procedural texture. Use PlaneGeometry(8000,8000, 64,64) rotated -PI/2, position y=-0.02. Material MeshStandardMaterial with map = grassTexture, roughness. But local terrain should not cover ocean? Pad at origin, ocean behind z<-1500. Local terrain plane 8km covers ocean area incorrectly. We can create two local meshes: land plane for z > coast? Simpler use shader material for local terrain that computes land vs water from world position? A custom shader with procedural colors; but PBR not needed? Ground can be MeshStandardMaterial with vertex colors? Let's create a canvas texture for local terrain representing land and ocean, roads? Canvas size 1024. Map world coords: from -4000 to 4000. Draw ocean for z < -1200 (but plane coordinates after rotation mapping tricky). We can create texture with land green and ocean blue. But we also need distant curved ground; seam. Better: create a shader ground plane that handles land/ocean via world z and noise. Use MeshStandardMaterial? Custom ShaderMaterial with lighting? Could use MeshStandardMaterial.onBeforeCompile to inject procedural color based on world position, but complex. Simpler: use canvas texture on a large flat/curved plane. Generate texture with land/ocean, roads, buildings? The pad concrete separate.

We need Florida coast, flat land green scrub, Atlantic Ocean on horizon behind pad, roads and low buildings around. For local area, create:
- Land plane: large plane with green procedural material (canvas texture grass) covering z > -1000 maybe. Use a PlaneGeometry 8000x8000 centered at (0, -0.05, 3000?) Wait if plane centered at origin, covers both sides. Ocean plane separate at y=-0.1 covering behind. If land plane covers entire area, ocean behind is hidden. We can place land plane only in region z > -1200 using geometry of a plane of size 8000x? Could use a shape: a plane 8000 x 8000 but ocean plane placed above land for z<-1200? Or create ocean plane at y=0.02 (above land) for z<-1200. It would cover land. Use ocean large plane with position z=-100000? Need not cover land. Could create ocean plane from z=-1200 to -2e6. Use PlaneGeometry(4e6, 2e6) positioned at (0, 0.05, -1e6). That covers behind. Land plane from z=-1200 to +? Use PlaneGeometry(4e6, 4000) positioned at (0,0,800)? Hmm.

But camera at high altitude sees curvature. We can use a far curved plane for land/ocean combined with shader. Maybe simpler: create one large custom PlaneGeometry with vertex displacement curvature and a ShaderMaterial that colors based on world position: ocean if z < coast(x) + noise, else land green. Add procedural texture with roads/buildings drawn? Could include roads as part of shader using distance to lines? Too much. Instead create separate local meshes for roads and low buildings near pad. The far plane shader handles green/blue.

Let's do:
- `farGround`: custom geometry from PlaneGeometry(3_000_000, 3_000_000, 256,256) rotated -PI/2? For vertex displacement easiest create a custom PlaneGeometry then modify positions after rotation? Let's create geometry with positions in XZ directly using BufferGeometry? Or use PlaneGeometry(3e6,3e6,128,128), rotateX(-PI/2) then modify y = -(x^2+z^2)/(2R). After rotation, positions array has x, y=0, z. Modify y. Use MeshStandardMaterial? Need land/ocean colors. Use ShaderMaterial that outputs MeshStandard-like? Could use MeshBasicMaterial (unlit) with vertex/fragment shader; but realism wants lighting. Use MeshStandardMaterial with `onBeforeCompile` to mix colors based on world position. More complex but doable.

Alternative: two giant curved planes: ocean plane (blue) and land plane (green) with a coastline shape? Land plane could be a custom ShapeGeometry? But far horizon at high altitude, land area is only near coast. Use land as a large curved plane clipped? Shape with coastline. We can create a `THREE.Shape` for land polygon in x-z, extrude? A flat shape on XZ? ShapeGeometry lies in XY; rotate. Then displace vertices for curvature. Need coastline. Shape can be a rectangle with wavy edge at z = -1200 + sin(x). But shape coordinates across 3e6; could. However 3e6 extends to horizon. Ocean plane covers entire world; land shape above it slightly. So land is a giant polygon covering z > coast(x), ocean plane behind/under. Land shape can be a rectangle from z=coast to z=+3e6 and x ±1.5e6. Since camera is near origin, behind is z negative. It will look like land to the front and ocean in back. But to sides, ocean not visible. Florida coast line perhaps. Good enough.

Need high-altitude view of Florida peninsula and ocean. A straight coastline across entire 3e6 is not realistic; at 100km you'd see coast curve. But acceptable? Could use a peninsula shape: land for z > coast(x) with coast wavy. Maybe also to the east ocean. The camera looks toward rocket, and rocket pitches +x. At high altitude, orientation may change, can see coast. Hmm.

Maybe use a procedural shader with land/ocean based on distance to coastline. Let's not overcomplicate.

Let's make ocean plane: custom curved plane 3e6 x 3e6, color dark blue, at y = -curvature, and land: a large `ShapeGeometry` covering most area except a wavy cutout? Or a curved plane land at y=0.1 with texture that has alpha coastline? Hmm.

Use a single far ground `PlaneGeometry(3_000_000, 3_000_000, 200, 200)` with a custom ShaderMaterial:
- Vertex shader: pass world position; y displacement.
- Fragment: compute `coast = -1200.0 + sin(x*0.00002)*600.0 + sin(x*0.00007)*200.0;`; `float land = step(coast, z);` but z ranges negative/positive. For z > coast land. Color land = mix(scrub green, darker); ocean color = blue with noise. Add haze based on distance. Use MeshBasicMaterial-like unlit but includes fog? ShaderMaterial can include fog uniforms and chunks. For distant ground, unlit might look flat but okay. We can add fake lighting based on normal. Since plane curved, normal mostly up; use sun dot. Fragment: `float light = max(dot(normal, sunDir),0.0);` use varying normal. Color = base * (0.4+0.6*light). Add specular ocean glint maybe. Good. Need fog: use `#include <fog_pars_fragment>` and `#include <fog_fragment>` and uniforms merged? ShaderMaterial supports fog true; need set `fog: true` and include uniforms via UniformsUtils.merge([...THREE.UniformsLib.fog,...]). We can do. Or skip fog and add our own haze based on distance. Simpler: compute distance from camera in vertex and haze in fragment. Use cameraPosition uniform? Built-in `cameraPosition`. Great. Use custom haze mixing to pale blue based on distance and altitude. Use `vWorldPos`, compute `float d = distance(vWorldPos, cameraPosition); float haze = 1.0 - exp(-d*0.000004);` But at high altitude, distance to ground maybe 100km -> haze high, should maybe pale. Use view. Could add.

But we also need local ground detail: local terrain plane with grass texture (canvas) and ocean local? The far ground shader can provide base, but near pad need concrete, roads, buildings. The far ground mesh at y curvature might be visible under pad; near 0 to 4km it's flat enough. It can serve as ground. But we need green scrub vegetation. We can add local vegetation via instanced meshes or a detailed texture. The far shader can have high-frequency noise for vegetation, but at close range will look like noise. Add a local terrain plane (8km x 8km) with canvas texture of grass/scrub, placed at y=0.02. It will cover far plane near origin. But if it covers ocean behind, we can design local terrain texture with ocean at z<-1200. Create local plane with texture that maps land/ocean? Or make local plane only land region. Let's make local land plane 8km x 8km but shift center z=+2800 so it spans z from -1200 to +6800? Width 8000, center z=2800 => z range -1200 to 6800. It covers land only behind coastline. x range ±4000. Great. Add local ocean plane from z=-1200 to -30000 maybe, width 8000? Actually far ocean handles. But local ocean near coastline can be a plane 12000x12000 at y=0.0 behind. Let's add local ocean plane: PlaneGeometry(40000, 40000) centered at (0,0,-22000) covering z -42000 to -2000 maybe, overlapping coastline. Use MeshStandardMaterial blue with roughness 0.2 metalness 0.0, maybe normal? No texture. It will cover far ground in region; far ground ocean anyway. Fine.

Local land texture: canvas 1024 with green base, noise, patches, maybe roads. But roads and buildings separate. The texture repeats? Use map repeat 20,20 on 8km plane; grass detail. Use canvas with green scrub noise. Set wrap repeat. Good. But roads/low buildings separate.

Local land plane geometry: PlaneGeometry(8000,8000) rotated -PI/2, position (0,0.03,2800). If coast at z=-1200, land begins there. The plane edge at z=-1200. Good. The far ground also land there. At edge, slight seam, but coast is there. Ocean plane covers behind.

Coastline: make coast wavy? Local land plane rectangular edge at z=-1200, straight. We can add a beach strip or wavy edge via a ShapeGeometry. Maybe use a custom plane with a wavy boundary? Could create a Shape for land: polygon covering z from coast(x) to +8000, x ±4000. Use ShapeGeometry from a list of points along coast and rectangle corners. But texture UV mapping complicated. Alternatively keep straight coast; acceptable. Add a beach strip (sand color) as a plane 200m wide along coast. Good.

Roads: create road strips on land: long thin planes dark gray at y=0.08. Add a main road leading to pad: a road from z=5000 to 0 maybe with length 5000, width 20, position along z. Also a horizontal road. Add low buildings: boxes with simple materials placed around at distances 500-2000m. Add roads using PlaneGeometry with dark material. Need not too much.

Vegetation: Use instanced low scrub bushes (e.g., 300 small icosahedron or sphere meshes) around pad. But with far view, okay. Maybe instanced mesh of 500 low bushes with dark green material. Use random positions within 2km, avoid pad. InstancedMesh with IcosahedronGeometry(2,1) scaled? Could be heavy but okay. Use 400. Set y=1. Good.

Pad:
- Concrete pad: cylinder or box at origin. Use CylinderGeometry(radius 30, height 1.5, segments) or BoxGeometry(80, 1.2, 80) concrete texture. Pad center at y=0.6. Rocket at (0, 0.6? Actually rocket base at y=1?) Need coordinate. Let's set ground y=0. Pad top y=1.0. Rocket group base at y=1.0. Physics alt measured from pad? The spec alt (m) altitude; rocket cannot go below pad. If pad top y=1, rocket base world y = alt + 1 maybe. But altitude from pad should be 0. Could treat alt=0 = rocket base at pad top y=1.0. Good. Rocket group position.y = padTop + alt? Wait rocket on pad: base at pad top; state alt=0. So group.position.y = padTop + alt. But engine nozzles extend below base? We'll model rocket base (bottom of engine section) at y=0 local. Flame below. So world base = 1.0 + alt. The pad top y=1.0. Good.
- Flame trench: a rectangular depression in pad with dark interior, maybe a box. Pad has central opening. Use pad as a ring? Simpler: a concrete box 80x1x80 with a dark rectangular trench box at base. Add side walls. Create concrete pad as 4 boxes around a central trench? Or a Box with a black plane on top? Need visible flame trench. Use a dark box (20x0.1x70) on pad top, and concrete edges. Maybe cut out using geometry? Simpler: pad is a large box; add dark trench plane slightly above top, leading to sides. At liftoff flame/smoke comes from trench. Good.
- Launch tower: lattice tower next to rocket, height ~80m. Build from thin boxes/cylinders. Use a helper `makeLatticeTower(width, height, levels, material)` with vertical columns and cross braces. Place at x=8, z=0? Tower next to rocket at x=8, height 80. Rocket radius 1.85, tower width 6. Need clear. Place tower at (10,0,0). Build 4 vertical columns at corners of 8x8 at x=10±4 etc. Lattice: verticals cylinders/boxes 0.4. Cross braces between levels using cylinders angled. Need compute orientation for braces. Use LineSegments maybe easier for lattice, but prompt says lattice tower; use boxes/cylinders. Could use `THREE.LineSegments` with LineBasicMaterial for thin lattice, but no lighting. Better use thin cylinders with metal material. Use helper `beamBetween(a,b,radius,material)` creating cylinder aligned along vector. Many beams ~100 meshes. Fine.
- Lightning masts: tall lattice masts around pad, e.g., 3 at radius 60, height 100. Same helper. Add small red lights? Could add spheres at top emissive.
- Umbilical tower arms: horizontal beams to rocket, maybe.

- Rocket details: use group. Need rocket position updated each frame. We can set group.position.set(posX, padTop + alt, posZ). The rocket orientation pitch: thrust from vertical, rocket should tilt by pitch? The rocket's body should pitch as it ascends? For gravity turn, rocket tilts. But if we pitch rocket group around axis, then the engine plume and all tilt. Does physics alt remain vertical height? The rocket's orientation can be tilted by pitch. For visual, rotate group about z or x axis by pitch? Thrust angle from vertical; for gravity turn, rocket points along thrust. We can rotate around z axis? If horizontal direction +x, pitch is rotation around z? Let's define rocket local up +Y. To pitch toward +x, rotate around z by -pitch? Rotation around z by negative angle tilts +Y toward +X? Rotate around z: y-axis maps to (-sin θ, cos θ, 0). For θ negative, x component positive. So rotate z = -pitch to tilt toward +x. Good. But if rocket rotates, its base position? The group origin at base; tilt rotates around base. Visual okay. However engine plume as child rotates with rocket. Good. Physics position x is horizontal displacement of base. Rocket tilts; top moves x. Fine.

- During first seconds pitch 0. Later tilts. Good.

- Rocket scale: build at actual dimensions. 70m tall. Camera chase at 80m distance sees entire rocket.

Flame:
- Create `plumeGroup` as child of rocket group? If rocket rotates, plume rotates with it, good. Local downward along -Y. Need plume grow longer/wider as air thins; update scale based on altitude. However rocket group scale? Use `plume.scale.set(widthScale, lengthScale, widthScale)` with geometry along Y from 0 to -1 maybe. Use cylinder/cone. A cylinder centered at origin length 1; position y=-0.5. Use a custom geometry shaped like a cone: CylinderGeometry(0.15, 1.0, 1, 32, 1, true)? The plume should be wider at top near nozzle? Actually rocket exhaust expands downward; at sea level, plume is narrow and long? Use cone with radiusTop 0.8 near nozzle? Let's create geometry: CylinderGeometry(radiusTop=0.9, radiusBottom=0.25, height=1, openEnded true) oriented along Y; place at y=-0.5 (from -1 to 0), with top at 0? Cylinder centered at y=0; set position y=-0.5. Need wider at nozzle? Exhaust expands as it goes down; radiusBottom bigger maybe. But visual. Use radiusTop 0.8, radiusBottom 1.4? That flares. Use custom shader with uv.y gradient. Add additive blending, side DoubleSide, depthWrite false. Fragment: core color mix from white-yellow at v near 0 (nozzle) to orange at far; noise flicker; alpha fades with v. Add Mach diamonds: periodic bright spots along y via sin. Use `uv.y` from bottom to top? CylinderGeometry uv.y 0 at bottom? Let's set. We can compute `float along = 1.0 - vUv.y;` etc. Need no texture. We can make two overlapping plume meshes: inner core white-blue and outer orange. Also Mach diamond spheres? Maybe shader.

Plume shader:
Uniforms uTime, uAlt, uThrottle, uFlicker.
Vertex pass uv, position. Fragment:
```glsl
float v = clamp(vUv.y,0,1);
float along = 1.0 - v; // 0 at top/nozzle maybe
vec3 core = vec3(1.0,0.95,0.75);
vec3 mid = vec3(1.0,0.45,0.08);
vec3 outer = vec3(0.8,0.12,0.02);
float flick = 0.8 + 0.2*sin(uTime*40.0 + v*20.0) ...
float alpha = smoothstep(0.0,0.1,along) * (1.0-along)*...;
// Mach diamonds:
float diamond = pow(max(0.0, sin(along*30.0 - uTime*5.0)), 8.0);
col += vec3(1.0,0.9,0.7)*diamond*0.6;
col = mix(core, mid, smoothstep(0.0,0.4,along));
col = mix(col, outer, smoothstep(0.3,0.9,along));
gl_FragColor = vec4(col*intensity, alpha);
```
Need additive: alpha can be low, blending Additive. Use transparent true, blending AdditiveBlending, depthWrite false. Because additive, alpha affects brightness. Fine.

Scale plume by `plumeLength` and `plumeWidth`, based on altitude and throttle. At launch sea level length maybe 30m, width ~2m. At high altitude length huge? Real plume expands enormously in vacuum, very wide. But camera near rocket; if plume 200m long/wider, okay. Use length = 30 + alt/1000 * 25? At 100km -> 30+2500? too huge. Maybe cap at 400m. At high alt, plume long/wide. Use `const expansion = Math.min(1, alt / 80000); const length = 25 + expansion*180; const width = 1 + expansion*12;` At 100km length ~205m, width 13. Good. But if camera 80m away, plume may be huge; cinematic. At launch, length 25.

Need attach flame point light to rocket group? PointLight at local (0,-3,0) with intensity. In three r155, intensity units; use 200000? PointLight intensity candela. For a bright flame, maybe 5000? It depends. Use `new THREE.PointLight(0xffaa55, 2000, 500, 2)`? With physically correct? In r155 default useLegacyLights false. PointLight intensity in candela; 2000 might be okay at 100m? Hmm. Simpler use ambient via emissive. But flickering light needed. Set intensity 10000, distance 300, decay 2. At 100m, intensity/d^2 = 1 -> moderate. Use 50000 for strong. We'll tune.

Smoke particles:
Create texture:
```ts
function makeSoftTexture(): THREE.CanvasTexture {
 const canvas = document.createElement('canvas'); canvas.width=128; height=128;
 const ctx = canvas.getContext('2d'); if (!ctx) throw...
 const g = ctx.createRadialGradient(64,64,0,64,64,64);
 g.addColorStop(0, 'rgba(255,255,255,1)');
 addColorStop(0.35,'rgba(255,255,255,0.7)');
 addColorStop(1,'rgba(255,255,255,0)');
 ctx.fillStyle=g; ctx.fillRect(0,0,128,128);
 return new THREE.CanvasTexture(canvas);
}
```
SpriteMaterial map, color 0xf0f0f0, transparent true, opacity per sprite? SpriteMaterial has opacity global; each sprite needs own material to vary opacity. 200 materials maybe okay but heavy. Instead use custom Points with shader per point attributes (size, opacity). Points with soft texture and custom ShaderMaterial using attributes `aSize`, `aOpacity`, `aColor`? Could use PointsMaterial + vertex colors, but size varies per point? PointsMaterial has size global. Custom shader is better. Implement a `SmokeSystem` with BufferGeometry positions, sizes, opacities, velocities. Fragment uses gl_PointCoord to make radial soft circle, with alpha. Use additive? Smoke white with normal blending. Use `THREE.NormalBlending`, transparent, depthWrite false. Points size in world units? Vertex shader: `gl_PointSize = size * (300.0 / -mvPosition.z) * pixelRatio`? Need compute. Use size attribute. Since camera may be far, points should be world-sized. Use `gl_PointSize = aSize * (renderer.getPixelRatio? can't) * (300.0 / -mvPosition.z);` Standard. Need uniform `uPixelRatio`. With points, size is in pixels. Set `gl_PointSize = aSize * uPixelRatio * (300.0 / -mvPosition.z);` but aSize in world units? Usually `size * (scale / -mvPosition.z)` where scale = height/2? Let's just use `aSize * (300.0 / -mvPosition.z) * uPixelRatio`. At z=-100, size=20 -> 60px, maybe too. Use factor 50. We'll tune. For smoke, particles near camera, size 20-100m. Need soft.

But Points don't sort by depth; transparency may be okay with depthWrite false. Render order after ground.

Smoke shader with color attribute? Use white/gray mix. Each particle has life and opacity. We'll store arrays. At each frame update positions and attributes. Number ~400. Spawn over time at pad/trench. Particle initial position near trench at x random ±8, z random ±25? Actually flame trench along z? Say trench along z length 60, smoke rolls sideways out of trench along x directions? The trench opens to sides (x ±). Spawn at (random around 0, y=1, z random ±30), velocity outward x ±, upward. Use velocity: x = sign* (5+rand*15), y=2+rand*5, z=random ±3; then buoyancy y increases, drag. As speed x10, smoke evolves quickly. Need not run out. We can spawn continuously for t<25s, with rate based on simDt. At t=0 start. Also create some initial steam. Use particles with lifetime ~15-25 sim seconds. Recycle when expired. At speed 30, 25s lifetime passes in <1 sec, smoke will vanish quickly, but okay. Maybe use real time for smoke so visible; but then speed changes not reflect. The prompt likely expects smoke during liftoff. With speed 10 default after 10s, liftoff smoke for first 10s real speed, then 10x. Fine.

Could use `spawnSmoke` based on simulated time. At each frame, if t<30, spawn `Math.min(20, Math.ceil(simDt*20))` particles. 400 total. At reset, reset particles to dead. Need keep a group.

Smoke particle update: use positions and velocities. Each particle object {pos: Vector3, vel: Vector3, age, life, size, baseOpacity}. Use buffer attributes updated each frame. Might be simpler use Sprites array with individual SpriteMaterial and opacity. But 400* materials heavy but okay? Better custom Points.

Implement custom Points shader:
Vertex:
```glsl
attribute float aSize;
attribute float aOpacity;
attribute vec3 aColor;
varying float vOpacity;
varying vec3 vColor;
uniform float uPixelRatio;
void main() {
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  gl_PointSize = aSize * uPixelRatio * (300.0 / max(-mvPosition.z, 1.0));
  gl_Position = projectionMatrix * mvPosition;
  vOpacity = aOpacity;
  vColor = aColor;
}
```
Fragment:
```glsl
varying float vOpacity;
varying vec3 vColor;
void main() {
  vec2 uv = gl_PointCoord - 0.5;
  float d = length(uv);
  float a = smoothstep(0.5, 0.1, d); // soft
  if (a <= 0.01) discard;
  gl_FragColor = vec4(vColor, a * vOpacity);
}
```
Normal blending, transparent. Texture not needed; procedural circle with smoothstep. Nice. But points are square, soft radial. Good. For volumetric smoke, layering many. Add slight noise? Use smoothstep. Could use a soft texture for more softness. But shader radial fine.

Maybe use `gl_PointSize` too large if close; clamp min? Fine.

Need color: white/gray. Smoke from cryogenic hydrogen? Falcon 9 uses RP-1/LOX, exhaust white steam? Yes. Color `vec3(0.95,0.97,1.0)` with grayish. Some steam.

Smoke positions: Need spawn from flame trench and ground. Also some from pad. Then rising when rocket leaves. Add "roll sideways out of trench along ground then rise": initial velocity outward x ±; gravity? Smoke buoyancy +y; drag. After age, y rises. Use `vel.y += 2*dt` for buoyancy. Apply drag: vel.multiplyScalar(Math.pow(0.5, dt/5))? Simpler `vel.multiplyScalar(Math.exp(-dt*0.5))`; but horizontal rolling outward. Ground collision y >=1? Smoke can move up. Add wind drift x maybe.

At high altitude, smoke not visible after t>40; okay.

Contrail:
- Use trail points. Create BufferGeometry with positions max e.g. 20000. Update line. `LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.6, blending:NormalBlending, depthWrite:false})`. But at high altitude, white contrail against black. Good. Need maybe fade by altitude? Use white. Use `THREE.Line` with dynamic drawRange. Trail points from sim. But line width 1. To make visible, add second line with additive? Use `Line` only. Could use custom tube? Maybe Line with opacity 0.5. Or create a `Points` along trail? Contrails often puffy. Use line plus a few small smoke particles? But spec: visible white contrail behind rocket drawn from trail points. Use line. Maybe use `LineBasicMaterial` color 0xffffff. At high speed, trail points sparse but line still. Ensure trail array object same. On reset empty; on step push. Update geometry each frame from trail array. Cap maxTrailPoints maybe 5000. If more, we could shift. But spec trail array holds all points. Use dynamic geometry attribute preallocated 10000. If trail length > max, update draw range with first? We can't remove points from trail because keep? Could just set draw range to last max points and copy them. But if more than max, okay. Flight 200s at x30 ~ 400 frames, so under 5000. Fine.

Note: trail points are world points of rocket. Should trail start at launch pad. For `trail` one per step() call. At reset, emptied. In animate, after step, `updateTrailMesh()`.

Rocket world position:
- Physics state `posX`, `posZ`, alt.
- Need rocket group position.y = padTop + alt. If alt=0, base at padTop. In reset, group position set. Update in animate after step. Also group rotation z = -pitch. Since pitch changes, group.rotation.z = -pitch. But position x/z uses base displacement. Good.
- Chase camera target should be rocket center: rocket local center maybe y=35, rotated. Simpler use world position of an object `rocketCenter` at (0,35,0) child of rocket group; getWorldPosition. Or compute from group matrix. Add an Object3D at local (0,35,0) as child, update matrix; use `getWorldPosition`. Need after update matrices. Use `rocketGroup.updateMatrixWorld()` then `rocketCenterObj.getWorldPosition(vec)`. But animate after setting position/rotation, before camera. Do `rocketGroup.updateMatrixWorld(true)`.

Camera follow:
- Low camera fixed at (60, 5, 100). Look target = rocket center maybe. Use smooth lerp for look target. Need if camera fixed and rocket ascends, target tracks rocket; the rocket will move upward in view; after alt>90 switch chase.
- Chase: target camera position = rocketCenter + offset rotated? Offset in world: (40, 10, 80) maybe. But at high altitude, rocket pitches to +x; the camera offset could be behind/side. To see the coast and Earth, offset maybe (70, 15, 70). Distance ~112; prompt within about 100m. Use (55, 12, 65) length 86. At launch, low camera initially at (55, 6, 95) distance ~110. Good.
- Smooth camera: use damping. `const lerpFactor = 1 - Math.exp(-2.5 * dtReal);` camera.position.lerp(targetPos, lerpFactor). But for high speed rocket rising 1000 m/s, lag huge; need camera attached more tightly. Use factor 1-exp(-8*dt), or direct set with slight smoothing. At speed 30, dt=1/60*30=0.5 sim seconds, rocket moves hundreds of meters. Real dt for camera should use real delta, not sim delta to maintain smooth real view. Use realDelta for camera smoothing. Target position computed from current rocket position. With damping ~8/s, camera follows quickly but lags ~vel/8; at 1400 m/s lag 175m >100. Need camera close. Could compute camera target based on rocket position and use direct position? For chase, set camera.position.copy(targetPos) maybe smooth but lag. Prompt says smooth camera motion; can use a spring with high stiffness or use target plus velocity offset. Use `camera.position.lerp(targetPos, 1 - Math.exp(-12*dtReal))`; lag = vel/12 ~116m. Plus offset 86 => distance ~145m. Need within about 100m. Could use stronger factor e.g. 20/s; lag 70m, distance ~110. Or set camera position exactly to targetPos (no lag), and smooth lookAt only. "Smooth camera motion" can be exact relative to rocket, which is smooth. Use direct position but damp orientation. That keeps within 86m. At low altitude, fixed camera. To avoid abrupt switch, blend between fixed and chase over altitude 60-120. But fixed camera looking up; if camera moves with rocket, okay. Could implement blend:
```ts
const chaseAmount = smoothstep(50, 150, alt);
const lowPos = new Vector3(55,5,95);
const chasePos = rocketCenter + offset;
const targetCamPos = lowPos.lerp(chasePos, chaseAmount);
camera.position.lerp(targetCamPos, 1 - exp(-4*dtReal)); // but lag at high alt. 
```
At high altitude, chaseAmount=1; use much stronger damping 15/s. At low, 2/s. Or simply set camera.position.copy(targetCamPos) once chaseAmount>0.5? Hmm.

Let's use dynamic damping: `const followRate = THREE.MathUtils.lerp(2.0, 18.0, chaseAmount); const k = 1 - Math.exp(-followRate*dtReal); camera.position.lerp(targetCamPos,k);` At high alt chaseAmount=1 rate 18; lag at 1400 m/s = 78m, plus offset 86, distance maybe 116m. Within about 100? slightly. Use rate 30 -> lag 47m, total ~98m. Good. Use 30. At launch low rate 2 to smooth. But chaseAmount goes 0 to 1 over alt 50-150; at alt 150, rate 30; camera catches quickly. Good. Camera motion smooth.

Look target: rocketCenter plus leading? Use `camera.lookAt(lookTarget)` each frame. Smooth look target with lerp factor. `lookTarget.lerp(rocketCenter, 1-exp(-10*dtReal))`. At high speed lag small. Good.

Low camera initial position: Need see rocket on pad. If camera at (55,5,95) looking at (0,35,0), distance 110, FOV 48 vertical: visible height at distance ~2*110*tan(24)=98m, rocket 70m fits. Good. At liftoff altitude 150m, rocket center 185m, from camera looking up; might be visible. Chase switch at alt>60.

At high altitude, camera offset (55,12,70) relative to rocket center, looking at rocketCenter. Distance sqrt(55^2+12^2+70^2)=89.8. Good within 100m. It sees rocket and plume below, Earth below if camera is slightly above? Camera y offset +12 relative center; rocket center at alt+35, camera y = alt+47. Looking down slightly? It looks at center, so Earth behind/below. At high altitude, camera sees rocket silhouette against space and Earth below. Good. Maybe offset should be below center to see Earth below? If camera at center + (55, -5, 70), it looks slightly up at rocket, and Earth below is out of view. To see Earth, camera should be above rocket center looking down? Actually a chase plane close to rocket: camera same altitude, looking at rocket; Earth is below, appears in lower part if FOV wide. Rocket center at alt+35; camera at alt+47, looking at center, slight downward, Earth far below will be in lower half. Good.

Need camera near/far: 0.5 to 5e6. At 100km altitude, distant ground below at distance ~100km; sky at 4e6. Good. But at 100km, the curved far plane horizon? okay.

At altitude 100km, ground plane at y=0 is 100km below. Camera far 5e6 sees it. Fog? With fog exp density 0.00008 at distance 1e5, fog factor 1-exp(-8) ~ 1, everything white. Need adjust fog density with altitude. Update scene.fog density = lerp(0.00008, 0.000001, alt/100000). At 100km density 1e-6, distance 100km -> factor 0.1, okay. But ground at 100km should be hazy blue. Use aerial perspective in shader. Fine.

Need far plane curvature: At 100km altitude, horizon at 1130km. Our far plane 3e6 (3,000 km) extends to horizon; okay. At the edges, drop = (1.5e6)^2/(2R)=176km below origin. Camera at 100km above origin, so some edges below camera. Plane may be behind. Good.

Need implement far ground custom shader with vertex curvature and colors.

Let's write ground geometry:
```ts
const farGeo = new THREE.PlaneGeometry(3_000_000, 3_000_000, 180, 180);
farGeo.rotateX(-Math.PI / 2);
const pos = farGeo.attributes.position as THREE.BufferAttribute;
for (let i=0;i<pos.count;i++){
 const x = pos.getX(i); const z = pos.getZ(i);
 const r2 = x*x + z*z;
 pos.setY(i, -r2 / (2*R));
}
farGeo.computeVertexNormals();
```
But PlaneGeometry after rotate has positions y=0, x,z. Set y. Good. At origin y=0. The local terrain plane at y=0.05 will cover. The far plane at z negative and x. We need color land/ocean. Use ShaderMaterial:
Uniforms: uSunDir, uTime, maybe uPadPos. Vertex:
```glsl
varying vec3 vWorldPos;
varying vec3 vNormal;
void main() {
 vec4 wp = modelMatrix * vec4(position, 1.0);
 vWorldPos = wp.xyz;
 vNormal = normalize(mat3(modelMatrix) * normal);
 gl_Position = projectionMatrix * viewMatrix * wp;
}
```
Fragment:
```glsl
uniform vec3 uSunDir;
uniform float uAlt;
varying vec3 vWorldPos;
varying vec3 vNormal;
float hash(vec2 p) ...
float noise(vec2 p)...
void main(){
 float coast = -1800.0 + sin(vWorldPos.x*0.00005)*900.0 + sin(vWorldPos.x*0.000013)*1600.0;
 float landMask = smoothstep(coast-100.0, coast+100.0, vWorldPos.z);
 // ocean color
 vec3 ocean = mix(vec3(0.02,0.16,0.25), vec3(0.05,0.32,0.45), noise(...));
 // land green scrub with patches
 vec3 land = mix(vec3(0.10,0.22,0.06), vec3(0.24,0.35,0.10), noise(vWorldPos.xz*0.0005));
 // beach near coast
 float beach = exp(-abs(vWorldPos.z - coast)/150.0) * 0.4;
 land = mix(land, vec3(0.6,0.55,0.4), beach);
 vec3 base = mix(ocean, land, landMask);
 // lighting
 vec3 n = normalize(vNormal);
 float diff = max(dot(n, uSunDir),0.0);
 vec3 col = base * (0.4 + 0.8*diff);
 // ocean specular
 // haze with distance
 float d = distance(vWorldPos, cameraPosition);
 float haze = 1.0 - exp(-d*0.0000025);
 vec3 hazeCol = mix(vec3(0.65,0.78,0.88), vec3(0.08,0.12,0.20), clamp(uAlt/100000.0,0.0,1.0));
 col = mix(col, hazeCol, clamp(haze*0.8,0.0,1.0));
 // fade at far edge
 gl_FragColor = vec4(col,1.0);
}
```
But `cameraPosition` is built-in uniform in ShaderMaterial? Yes. `uAlt` updated. Need fog? This custom haze handles.

But the far ground plane is unlit and not shadow casting/receiving. It's okay. Add local terrain standard material for near.

Local terrain:
- Use PlaneGeometry(8000,8000, 64,64), rotate, position (0,0.05,2800). But this plane covers x ±4000, z -1200 to 6800. The far plane y at z=6800 is -0.0036, negligible. Local terrain at y=0.05. It will appear. Use MeshStandardMaterial with grass canvas texture repeated. Add maybe vertex color? Use texture.

Create grass texture canvas 512:
```ts
ctx.fillStyle = '#4f6b2a'; fillRect; noise patches using random green/olive dots and strokes. Add darker/lighter speckles.
```
Set wrapS/T RepeatWrapping, repeat(20,20), anisotropy 4. colorSpace = SRGBColorSpace maybe. In three r152, texture.colorSpace = THREE.SRGBColorSpace. Use.
Land plane receives shadow. `mesh.receiveShadow = true`.

But if plane is huge 8km, shadow camera 400m only near pad; okay.

Ocean local:
- Create a plane (30000 x 30000) at (0,0.02,-14000)? Need cover z from -29000 to -1000 maybe. Actually center z=-15000, size 30000 => range -30000 to 0. It overlaps land from z -1200 to 0. But local land plane begins at z=-1200; ocean plane would cover it if y=0.02 < land 0.05? land above. Good. Ocean plane at y=0.0, land at 0.05. But far ground at y=0. Ocean plane can be a simple MeshStandardMaterial with dark blue, metalness 0.1, roughness 0.25. It receives shadows? Not needed. It should cover far ocean. However local ocean plane at y=0.02 and far ground at y=0, so it hides far. Good. Size 30000 around coast. At high altitude, local ocean plane 30km is small; far ground ocean shader handles beyond. Seam at 30km maybe. The far ground ocean color similar. Fine.

Beach strip: plane 8000 x 200 at z=-1300, y=0.08, material sand. Rotate -PI/2. This is a strip along x length 8000, depth 200. Good.

Roads:
- Main road: PlaneGeometry(30, 6000) rotated, position (0,0.1, 2500). But pad at origin; road should go from south z=5000 to pad. Could pass through pad. Use road from z=500 to 5000, width 24. Place at x=0? It might intersect pad; okay start at z=80. Add road segments.
- Cross road: PlaneGeometry(6000, 24) at z=1500.
- Use `MeshStandardMaterial({color:0x222222, roughness:0.95})`.

Buildings:
- Create boxes: low buildings around, using BoxGeometry, materials light gray/white, roofs. Place at random around x,z within 200-2000m, avoid pad. Add maybe 20 buildings. Each mesh. Use `new THREE.Mesh(new THREE.BoxGeometry(w,h,d), mat)` position y=h/2+0.1, etc. Cast/receive shadows. Also add some hangars near pad.

Vegetation:
- InstancedMesh with `new THREE.IcosahedronGeometry(2,0)` repeated 400 times. Position random within 2500m, avoid central 120m, avoid ocean z<-1200. Scale random 0.5-2.5, y maybe 1. Use material dark green roughness. Add second instanced mesh for lighter bushes? Maybe one. Use `THREE.Object3D` dummy to set matrices. Need update.

Concrete pad:
- Pad top at y=1.0. Use BoxGeometry(90,1,90) positioned y=0.5? Top at 1.0. Concrete material with canvas texture. Add flame trench: dark box 18 x 0.2 x 70 at y=1.01, z=0? Actually flame trench under rocket runs along z? Rocket at center. The trench could be below rocket, opening to sides. Use dark rectangular plane on top (width 16, length 70) and add concrete sides? We can add two concrete side walls. Simpler: add black box (16,0.1,70) at y=1.05. But rocket base sits at y=1.0; trench top slightly above pad, weird. Could place trench as a dark plane at y=0.98? Since pad top 1.0, hidden. Need visible. Maybe cut the pad into a ring? Build pad as four boxes around central trench:
  - Left slab: BoxGeometry(36,1,90) at x=-27, y=0.5.
  - Right slab: same x=+27.
  - Front slab: BoxGeometry(18,1,10) at z=+40, y=0.5? Hmm.
Better: Pad 90x90, central trench open. Use four boxes forming rectangle around a central gap of 16x70. But rocket base at center, gap under it. Top at y=1.0. However rocket base at y=1.0 floats over gap. That's realistic (rocket held over flame trench). Add hold-down clamps. Need camera see pad. Good.
Construct:
- `padY = 1.0`, `padH = 1.0`.
- Slabs:
  left slab width (90-16)/2=37, depth 90, x=-(16/2 + 37/2)= -26.5, y=0.5.
  right slab x=+26.5.
But that leaves central strip of width 16 across full depth 90. Good, trench along z. Add dark trench floor at y=0.1, box 16x0.1x90. Add side walls? The slabs themselves form walls. Add back/front? The trench opens both ends z±45. Good.
- Add concrete texture map. The slabs share material. Use BoxGeometry. `receiveShadow`, `castShadow`.
- Add a circular concrete apron under? The pad top at y=1.0, slabs top 1.0. Good.
- Add dark trench floor at y=0.1, dark material.
- Hold-down clamps: small boxes at base around rocket, maybe 4.

Rocket base at y=1.0 + alt. At reset alt=0, base at y=1.0, over trench. Good.

Launch tower:
- Place at x=10, z=0? Rocket radius 1.85, tower width 8, so inner side at x=6; clear. Height 80. Base y=1.0? Tower legs begin on pad. Use y from 0.5 to 80. Lattice helper:
```ts
function addBeam(a: Vector3, b: Vector3, radius: number, mat: Material, parent: Object3D) {
 const dir = b.clone().sub(a);
 const len = dir.length();
 const geo = new THREE.CylinderGeometry(radius, radius, len, 6);
 const mesh = new THREE.Mesh(geo, mat);
 mesh.position.copy(a).add(b).multiplyScalar(0.5);
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());
 parent.add(mesh);
}
```
Need `mesh.quaternion` from vector. Good.
- Tower: four vertical columns at corners (x±3.5,z±3.5) relative tower center. Use beams. Levels every 5m. Horizontal beams around each level and diagonal braces on each face. Use material grey. Add tower top crane? Maybe. Tower height 85. Add umbilical arm at y=50 extending to rocket. Use two beams. Add small service structure.

Lightning masts:
- 4 masts at positions e.g. (60,0,60), (-60,0,60), (60,0,-60), (-60,0,-60), height 110. Lattice with 3 columns? Use similar lattice tower but narrower width 3, levels. Add a sphere at top emissive. Maybe 4 masts. Shadows? Some beams cast shadow. Many meshes, okay.

Could reduce mesh count: tower with ~? 4 columns 85/5=17 levels; horizontal beams 4 per level=68; diagonal braces 4 per level=68; total ~140. Masts 4* (4 columns + 4*30? if levels 10) maybe 4*60=240. Total ~400 meshes. Fine.

Need concrete texture:
Canvas 512 base gray, noise speckles, cracks. Use `MeshStandardMaterial({map: concreteTex, roughness:0.85, metalness:0.05})`. CanvasTexture wrap repeat? For slabs, map. Need UVs from BoxGeometry map okay but stretches. Fine.

Rocket materials:
- bodyMat: MeshStandardMaterial({color:0xf2f2f2, roughness:0.35, metalness:0.15})
- darkMat: color 0x9a9a9a? interstage 0x888888.
- blackMat: 0x111111.
- engineMat: 0x444444 metalness 0.8 roughness 0.3.
- fairingMat: white.

Rocket geometry:
Let's define local coordinates with base at y=0 (bottom of engine section), total height 70.
- Engine section from 0 to 4? Use cylinder radius 1.85 height 4 positioned y=2. Body from y=4 to 43? First stage height 39. Let's:
  - engine skirt: cylinder r=1.85 height 4, y=2.
  - first stage: cylinder r=1.85 height 38, y=4+19=23 (from 4 to 42).
  - interstage: cylinder r=1.85 height 5, y=44.5 (42 to 47) darker.
  - second stage: cylinder r=1.85 height 12, y=53 (47 to 59) white.
  - fairing: LatheGeometry height 11 from y=59 to 70. Use profile.
Total 70.
- Nozzles: 9 small bell nozzles at base. At y=0 to 1.5? The engine section bottom at 0. Place nozzles as cylinders with height 1.8, position y=-0.9? That extends below base. But base at pad top y=1.0; if nozzle extends below, it intersects pad/trench. That's okay in trench. But rocket base local y=0 corresponds bottom of nozzle? Let's set engine section from 0 to 4, nozzles from 0 down to -1.5. Then world base at pad top would put nozzles below pad. Better set rocket group origin at nozzle exit? The rocket height 70 including nozzles. Let's set local y=0 at pad top, nozzles extend from y=0 to y=1.8 (nozzle exits at 0, engine section starts at 1.8). Then body total 70. So:
  - nozzle bells: from y=0 to 1.8.
  - engine skirt: from 1.8 to 5.8.
  - first stage: 5.8 to 43.8.
  - interstage: 43.8 to 48.8.
  - second stage: 48.8 to 60.8.
  - fairing: 60.8 to 70.
Height total 70. Good.
- 9 nozzles arranged: one center at (0,0.9,0), eight around radius 1.25 at angles. Each nozzle bell is a cone/cylinder: use CylinderGeometry(0.28, 0.5, 1.8, 16, 1, true) maybe radiusTop 0.28, radiusBottom 0.5? Nozzle exits wider at bottom? Rocket nozzle bell widens downward. Put center at y=0.9; top at 1.8 radius 0.25, bottom at 0 radius 0.5. `CylinderGeometry(0.28, 0.55, 1.8, 16, 1, true)` with top radius 0.28, bottom 0.55. Position y=0.9. Material dark metal, side DoubleSide. Good.
- Add engine section bottom? Fine.

- Grid fins: small boxes at y=44 on body sides. Add maybe 4 thin boxes. Use black.

- Markings: Create canvas texture 1024x1024 transparent. Draw "SPACEX" vertical? Actual Falcon 9 has "SPACEX" vertically near top and flag. Use canvas 512x1024. Clear. Draw white? On white body, text dark gray/black. Draw a US flag rectangle at y=200; draw text "SPACEX" rotated? Let's create a decal plane 8m x 18m, with canvas showing black "SPACEX" and small flag. Place at z=1.86, y=36? The first stage is white. Plane default in XY, facing +Z. Position (0, 35, 1.87) maybe. But plane geometry width 10, height 20. The rocket body radius 1.85, plane flat at z=1.86; at edges, x ±5, outside cylinder (cylinder x up to 1.85). Plane would float in front of body and stick out sides. Need width less, e.g. 6m, but cylinder width at z=1.86 is zero at x=0? Wait plane at z=1.86 tangent to cylinder at x=0. At x=±2, cylinder surface z=sqrt(1.85^2-x^2) <1.86, so plane outside. It will look like a flat decal floating. Could curve decal. Simpler use a cylinder band with texture? Or use decal plane width 2.5m, height 10m, positioned at z=1.87; at x±1.25, cylinder z=1.35, plane 1.87 floats 0.5m. Noticeable but perhaps okay. Better use a `THREE.CylinderGeometry(1.87,1.87,18,32,1,true, -0.4,0.8)` as a partial cylinder shell around the body with map? Need map for only a patch. The UV of partial cylinder maps angle and height. Could create canvas with text in the correct orientation; wrap around a segment. But text might distort. Could use a decal geometry conforming to cylinder: create a plane curved by mapping points to cylinder. Use a `PlaneGeometry(width,height, 16,1)` then adjust z = sqrt(r^2 - x^2) for each vertex, and set normals? Could create custom BufferGeometry patch on cylinder. Need map UV. That's doable.

Implement `makeCylinderDecal(radius, height, angleSpan, texture)`:
- Create a curved surface patch on cylinder. Use parametric grid: u in [0,1] -> angle from -span/2 to +span/2; v in [0,1] -> y from bottom to top. Position: x = radius * sin(angle) maybe; z = radius * cos(angle) for front centered at +Z. The plane faces +Z. For angle 0, z=radius. Need width in angle. Use segments 24, 1. Build positions and uvs. Normals outward. Add mesh with material transparent map. This patch lies on cylinder. Good.
- Place at y center 35, height 18, span maybe 1.2 rad (±0.6) so width ~ 2*R*sin(0.6)=2*1.85*0.565=2.09m. Text canvas tall. Fine.
- Texture transparent with black text and flag. Mesh material transparent alphaTest 0.1, side FrontSide maybe DoubleSide. DepthWrite false? Use transparent true, alphaTest 0.5. Good.
- Add on both sides? We can create two patches at angle 0 and PI. Use same texture.

Canvas texture: draw canvas 512x1024. Transparent. Draw flag at top maybe 100x80. Text "SPACEX" vertically? Actual text is vertical "SPACEX" along body? Use ctx.save; translate(256,512); rotate(-Math.PI/2); draw text centered. But when mapped to cylinder, horizontal UV u maps around angle, v maps y. If we draw text horizontally across width, it will appear horizontal on body. That's fine. Draw "SPACEX" large centered, and a small flag below. Use font "bold 120px Arial" no external font. Good. Add "FALCON 9" maybe. Flag: draw blue canton, red stripes. Simple.

Fairing:
- Use LatheGeometry from points. Profile: from y=60.8 radius 1.85 to y=70 radius 0.05. Use points array with Vector2(radius, y). Lathe around Y. Need local y offset? LatheGeometry uses points (x=radius, y=height). Put mesh position y=60.8? Actually points y relative. We can create profile with y from 0 to 9.2 and position mesh y=60.8. Use smooth ogive:
```ts
const pts: Vector2[] = [];
for (let i=0;i<=12;i++){ const t=i/12; const y=9.2*t; const r=1.85*(1 - Math.pow(t,1.7)) + 0.05*(1-t);? }
```
Need fairing shape: starts at radius 1.85 at base, widens slight? Falcon fairing is cylindrical lower then tapers. Use:
r = 1.85 * Math.cos(t*Math.PI/2)^0.7? At t=0 r=1.85, t=1 r=0.05. Add a cylinder short at base. Simpler: fairing lower cylinder 2m, then cone 7.2m. Use CylinderGeometry(1.85,1.85,2) at y=61.8; cone (radiusTop 0.05, radiusBottom 1.85, height 7.2) at y=66.2? Actually total 9.2. Let's use LatheGeometry with points including base cylinder. Points:
(1.85,0), (1.85,2.0), (1.6,4.0), (1.2,5.5), (0.75,7.0), (0.25,8.4), (0.05,9.2). This yields fairing. Good. Position y=60.8. `LatheGeometry(points, 48)`; compute normals. Use white material. Cast shadow.

Rocket group child plume:
- `plume` mesh child at y=0? The plume should extend downward from nozzle exits. Rocket local y=0 is nozzle exit. So plume mesh from y=0 down to negative length. Use geometry of length 1 centered? We'll create a cylinder geometry height 1 from y=-0.5 to 0.5, then set position y=-0.5? Hmm. We want scaling along Y. Create geometry with height 1, centered at origin? Then position y=-0.5, so top at 0, bottom at -1. Scale y = length. If we set plumeMesh.position.y = -0.5, then scale y=length makes top at? Local position of vertices: y in [-0.5,0.5]; after scale length: [-0.5L,0.5L]; plus position -0.5? top at 0.5L -0.5. Not right. Better create geometry with y from 0 to -1: a custom cylinder with vertices? Or create CylinderGeometry(1,1,1) then translate(0,-0.5,0) so y from -1 to 0. Then scale y=length, position y=0. Good.
- Use radius top? In CylinderGeometry, radiusTop at +Y, radiusBottom at -Y. Translate -0.5 -> top y=0 at radiusTop. So set radiusTop = 1 (near nozzle), radiusBottom = 0.6? Actually plume near nozzle narrow, expands downward. Set radiusTop=0.7, radiusBottom=1.5. Then scale x/z = width. Good. But if radiusBottom bigger, it's a cone flaring downward. Good.
- Add an inner core mesh with smaller radius, white-blue, using same geometry maybe. We can use one shader with color gradient. But additive color enough. Add a second mesh for bright core? Use `CylinderGeometry(0.4,0.2?...)`? Maybe keep one plume plus a small core sphere at nozzles (white) and point light. Add Mach diamonds via shader on the plume.

- Need update plume scale based on altitude and throttle: `plume.scale.set(width, length, width)`. But geometry radius base 1? Our geometry radius top 0.7 and bottom 1.5; scaling x/z by width. At sea level width maybe 1.2 -> radius ~0.84-1.8, good. Length 25 -> plume 25m. At vacuum width 8 -> radius 5.6-12m, length 200. Good.
- Throttle: during burn 1; after burn 0. Hide plume after burn. At t>=200, visible false. Add flicker: uniform uTime updated. `plume.visible = t < 200`. At t<200, scale. If speed default, after 200s sim at x10 -> real 20s. Fine.

- Add exhaust light: `PointLight` as child of rocketGroup at y=-2. Intensity updated. `color 0xffb060`; distance 400; decay 2. Flicker. At high alt, light still on rocket, illuminating nothing but okay. At launch, lights pad/smoke. Add also `SpotLight`? Point enough.

- Add smoke around base.

Lighting:
- Directional sun with shadows. At launch, sun from side. Use color warm. Add hemisphere light sky/ground.
- Ambient maybe 0.2.

Atmosphere/haze: scene.fog exponential. Need update fog color based on altitude? Use color pale blue at ground, dark at high? Fog toward distance should be blue. At high altitude, fog color maybe dark blue. Update `scene.fog.color.setRGB(...)`. Since fog is FogExp2. In animate:
```ts
const alt = sim.alt;
const altN = clamp(alt/100000,0,1);
const fogDensity = THREE.MathUtils.lerp(0.00006, 0.0000015, altN);
if (scene.fog instanceof THREE.FogExp2) scene.fog.density = fogDensity;
scene.fog.color.setRGB(...)
```
But custom ground shader doesn't use fog; use haze. Other objects use fog. At high alt, fog on rocket? Rocket near camera, distance ~90m; density tiny, no fog. Good.

Sky update: sky.position.copy(camera.position); uniforms.uAltitude = alt; uSunDir = sun direction normalized. Stars opacity update.

Stars: Need stars visible only above 70km and clearly above 100km. Update `stars.material.opacity` if PointsMaterial typed. `const starsMat = stars.material as THREE.PointsMaterial;` set opacity. Also maybe set star mesh position to camera? Stars at huge sphere centered at camera? If stars centered at origin, at altitude 100km camera moves relative to sphere, positions still far; fine. But if camera at 100km, stars still at radius 3.5e6 around origin, okay. For infinite sky, center stars at camera each frame to avoid parallax. Update `stars.position.copy(camera.position)`; but then stars move with camera. Since points positions are relative, okay. Similarly sky. But stars at radius 3.8e6 around camera; camera far 5e6. Good. Need stars geometry positions random on sphere radius. Set points.position to camera each frame. Then it stays. Fine. But if camera moves 100km, stars should not parallax. Good.

Stars sizes: PointsMaterial size 2, sizeAttenuation false, transparent, opacity. `depthWrite=false`. Set renderOrder -900. But if stars centered at camera radius 3.5e6 and sky at 4e6, depth test: stars closer, visible.

Wait if sky sphere also centered at camera with radius 4e6, its inner surface at 4e6; stars at 3.5e6; good. But if sky material depthWrite false and renderOrder -1000, then stars draw after with depthTest true against no depth (sky didn't write) but depth buffer clear; stars write? depthWrite false. They render. Fine.

Need sun in sky shader. Uniform uSunDir. Set from sun position normalized maybe.

Need update sky altitude. At alt 0, blue sky. At alt 20km, darker. At 100km black. Use `uAlt` in meters.

Ground far shader uses uAlt.

Need maybe add clouds? Not necessary. Fog/haze.

Postprocessing:
```ts
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.7, 0.6, 0.85);
composer.addPass(bloom);
composer.addPass(new OutputPass());
```
UnrealBloomPass threshold parameter maybe 0.8. For flame bright, threshold 0.6. Set strength 0.8, radius 0.5, threshold 0.8. At launch flame. At high altitude, bloom on stars? Could be okay. Keep moderate.

Resize:
```ts
function onResize() {
 camera.aspect = innerWidth/innerHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(innerWidth, innerHeight);
 composer.setSize(innerWidth, innerHeight);
}
```
Need composer declared before. Good.

Animation loop:
```ts
let firstFrame = true;
const clock = new THREE.Clock(); // Could use getDelta. setAnimationLoop receives time? renderer.setAnimationLoop((time: number) => { ... }). Delta = clock.getDelta(); but first delta small. Use performance.now. Use THREE.Clock.
```
Set animation loop:
```ts
renderer.setAnimationLoop((timeMs: number) => {
 const delta = Math.min(clock.getDelta(), 1/30);
 ...
});
```
Wait spec: "The render loop calls step(min(delta, 1/30) * speed)". That means delta is real frame delta capped. Speed from state. `const dt = Math.min(clock.getDelta(), 1/30); const speed = rocket.state().speed; if (!rocket.paused) rocket.step(dt * speed);` Good. Use the capped delta. Then update scene objects from sim state. Smoke update with dt * speed? Use `simDt = dt*speed`. But if paused, no. Use `visualDt = paused ? 0 : dt*speed` maybe. For camera smoothing use real `dt` (not scaled) to keep smooth.

Important: state().speed computed based on current t and chosen. Before stepping. If paused, still update display.

Need `window.__rocket` object with `reset`, `step`, `state`, `trail`, `paused`. Ensure reset sets sim t=0 and rocket on pad, trail length 0. Need maybe reset visual objects? The render loop will update rocket from state; smoke should reset too. Could expose reset to call `resetVisuals()`. The spec only requires reset physics/trail. But for good visual, reset should clear smoke, camera? We can call reset smoke and camera in reset. But reset may be called by tests; must not break. We'll do. Need be careful circular references. Define `rocketSim` object, then reset calls `resetSceneForLaunch` defined later? Could define function that uses variables. Since reset is a method, can call `resetVisualState()` which uses smokeSystem etc. If called before those initialized? We initialize before exposing maybe. Fine.

State returns new object each time? Could return {t, alt, vel, acc, pitch, speed}. Need speed computed. Include maybe `speed` property. TypeScript interface.

Physics simulation details:
```ts
interface RocketState { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number; }

const trail: { x: number; y: number; z: number }[] = [];
const sim = {
 t: 0,
 alt: 0,
 vel: 0, // vertical velocity
 vx: 0,
 posX: 0,
 posZ: 0,
 acc: 0,
 pitch: 0,
 paused: false,
 chosenSpeed: null as number | null,
};
```
Maybe state().vel = vertical velocity. `speed` = sqrt(vel^2+vx^2+vz^2). vx horizontal, posZ maybe 0 (only x). So speed = hypot(vel,vx). Use `Math.hypot`.

Mass function:
```ts
function massAt(t:number): number {
 if (t <= 0) return m0; // but as t grows
 if (t >= burnTime) return dryMass;
 return m0 + (dryMass - m0) * (t / burnTime);
}
```
Thrust:
```ts
function thrustAt(t:number,m:number): number {
 if (t >= burnTime) return 0;
 const nominal = 1.3 * m0 * g0;
 const limit = 3 * m * g0;
 return Math.min(nominal, limit);
}
```
Pitch:
```ts
function pitchAt(t:number): number {
 if (t <= 10) return 0;
 const x = Math.min(1, (t - 10) / 140);
 const s = x*x*(3 - 2*x); // smoothstep
 return 0.5 * s;
}
```
At t=150 x=1 s=1 ->0.5. At t>150 clamp 1 ->0.5. Good nondecreasing.

Integrate:
```ts
step(dt:number) {
 if (!(dt>0)) return;
 let remaining = dt;
 while (remaining > 0) {
   const h = Math.min(0.02, remaining);
   remaining -= h;
   sim.t += h;
   const m = massAt(sim.t);
   const T = thrustAt(sim.t, m);
   const pitch = pitchAt(sim.t);
   sim.pitch = pitch;
   const g = g0 * Math.pow(R/(R + Math.max(0, sim.alt)), 2);
   const aVert = (T * Math.cos(pitch)) / m - g;
   const aHoriz = (T * Math.sin(pitch)) / m;
   sim.acc = aVert;
   sim.vel += aVert * h;
   sim.vx += aHoriz * h;
   sim.posX += sim.vx * h;
   // posZ remains 0
   sim.alt += sim.vel * h;
   if (sim.alt < 0) { sim.alt = 0; if (sim.vel < 0) sim.vel = 0; }
 }
 trail.push({x: sim.posX, y: sim.alt + padTop? or alt? world points});
}
```
Trail world points: The spec says "world points of the rocket". Should y be world coordinate. Rocket base is at padTop + alt. The launch pad top y=1. So trail y should be padTop + alt? Or altitude? "world points" implies include pad top. We can use y: padTop + alt. But then state().alt is altitude above pad. Trail points y world = alt + padTop. Good. x=sim.posX, z=0 (plus?) Rocket base x. Use `x: sim.posX, y: padTop + sim.alt, z: sim.posZ`. But the trail should follow rocket body maybe base. Fine.

But note the rocket group rotates; trail base positions. Good.

Need physics starting at t=0 alt=0; thrust at t=0 gives acceleration upward. Fine.

Mass at t=0: m0. Burn after 200. At t>=200, mass dry. If step dt crosses 200 within substeps, mass at each substep from massAt(t). Good.

Thrust limit: At t just before 200, mass ~220,000 + tiny; limit=3*m*g0~6.47e6 < nominal 7.01e6 -> throttled. At t 0, limit 16e6 > nominal. Good. After 200 zero.

Acceleration state at t=0 = (T cos0/m0 - g0) = 1.3g0 - g0 = 0.3g0 = 2.943. Good.

Horizontal acceleration with pitch; rocket pitches +x. posX increases. At t=150 pitch 0.5 rad, T/m large, horizontal accel significant. At high altitude, speed huge.

Need compute speed after substeps. state() returns speed current. `const speed = Math.hypot(sim.vel, sim.vx);` maybe include vz. Use.

Trail array: Reset keeps same array object: `trail.length = 0;`. In step, push one per call. If dt=0, we still push? Spec one per step() call. If dt=0 maybe no? We can push even if dt<=0? For tests, step(0) perhaps expected one trail point? Hmm. "trail: array ... one per step() call". We can push at end regardless. If dt <=0, still push current. We'll ensure. If dt negative? maybe ignore but push? Not necessary. Do:
```ts
step(dt) {
  if (dt > 0) { substeps... }
  trail.push({...});
}
```
So one point per call even dt<=0. Good.

`reset()`:
```ts
reset() {
 sim.t = 0; sim.alt=0; sim.vel=0; sim.vx=0; sim.posX=0; sim.posZ=0; sim.pitch=0; sim.acc=...; sim.paused=false? Spec reset clears viewer's choice, maybe paused? "reset(): time 0, the rocket on the pad, trail emptied (keep same array object)" It doesn't mention paused. Could keep paused? Probably reset should not change paused? But "reset() clears viewer's choice" only. We'll set paused=false maybe? Tests may expect paused unchanged? Not specified. Better leave paused as is? Hmm. Reset likely should reset speed choice but not pause. But to show launch, set paused false? The spec says paused boolean, reset not mention. We'll set `paused = false`? Could surprise. Let's keep paused as is? Actually viewer might pause then reset; reset should probably keep paused? Not specified. For tests, they likely check time 0, trail emptied, speed resets. I can set `chosenSpeed = null`; leave paused unchanged. But visual reset. Fine.

`state()`:
```ts
state(): RocketState {
 return { t: sim.t, alt: sim.alt, vel: sim.vel, acc: sim.acc, pitch: sim.pitch, speed: getSpeed() };
}
```
Question: "state().speed returns the current value" - speed is playback speed. Yes. Name conflict with speed as velocity? In state, they list `vel (m/s)` and `speed` (playback). So `speed` is time scale. Return that. Good. The display "velocity" can use total speed computed separately? The overlay can use `Math.hypot(state.vel, sim.vx)`? But state doesn't expose horizontal velocity. Could use trail difference? Better add optional? State spec doesn't include horizontal speed. But we can compute total speed internally for display using sim.vx (not exposed). In animate, we have sim private. Display `Math.hypot(sim.vel, sim.vx)`. Good.

Need ensure reset clears viewer's choice: `chosenSpeed = null`. `getSpeed()` returns t<10 ?1:10. If reset at t=0 speed 1. Good. After t=10, 10. If viewer chose x30, getSpeed returns 30 always, even t<10? Spec: "It is 1 for liftoff (t<10) and then 10, unless the viewer chose a speed: keys 1,2,3 set x1,x10,x30." So if viewer chose x30 during t<10, speed should be 30? "unless viewer chose a speed" yes, overrides. Good.

UI:
Overlay:
```ts
const overlay = document.createElement('div');
overlay.style.position='fixed'; left=12px; top=12px; padding='10px 12px'; background='rgba(6,12,20,0.55)'; color='#e8f3ff'; font='12px system-ui'; border='1px solid rgba...'; borderRadius='8px'; pointerEvents='none'; whiteSpace='pre'; 
document.body.appendChild(overlay);
```
Buttons container position fixed bottom left or top right. Buttons with pointerEvents auto. Buttons `x1`, `x10`, `x30`; click set chosenSpeed. Also maybe pause button? Could add "Pause". Not required. Add a pause button? Spec says three buttons set speeds. Additional button okay. We'll add only three to be safe. Add keyboard listeners for '1','2','3'. Also 'p' pause? Optional, not required. Might be nice. Add 'p' toggles paused and update button? No.

Overlay text update each frame:
```ts
const tMinus? T+ time. const T = state.t; format `T+ 00:12.3`. altitude km = alt/1000. velocity = total speed. speed x.
```
Use toFixed.

Need ensure button clicks don't steal focus? fine.

Maybe add info: "SPEED x10 | T+ ... | ALT ... km | VEL ... m/s".

Need update speed display from state.speed. Since getSpeed depends on t, compute after step? `state().speed`.

Frame:
```ts
let firstFrame = true;
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
 const realDt = Math.min(clock.getDelta(), 1 / 30);
 const s = rocket.state();
 const speed = rocket.state().speed;
 if (!rocket.paused) {
   rocket.step(realDt * speed);
 }
 updateSceneFromState(realDt, realDt * (rocket.paused ? 0 : speed));
 composer.render();
 if (firstFrame) { (window as any).__ready = true; firstFrame = false; }
});
```
Wait spec exactly: "The render loop calls step(min(delta, 1/30) * speed) when not paused." So `rocket.step(min(delta,1/30)*speed)`. Good. We call `rocket.step(realDt*speed)`.

But should speed be determined before step. Use `const speed = rocket.state().speed;` before step. Good. If t crosses 10, next frame. Fine.

Clock: `const clock = new THREE.Clock();` first getDelta maybe 0; okay. Use `renderer.setAnimationLoop(() => { const delta = Math.min(clock.getDelta(), 1/30); ... })`.

First frame ready after composer.render. Good.

Update scene:
- Update rocket group:
```ts
const st = rocket.state();
rocketGroup.position.set(sim.posX, padTop + st.alt, sim.posZ);
rocketGroup.rotation.z = -st.pitch;
rocketGroup.updateMatrixWorld(true);
```
Need sim.posX not exposed. Could add private. Fine.

- Plume:
```ts
const burning = st.t < 200 && st.alt >= 0; // t<200
plume.visible = burning;
if (burning) {
 const altN = Math.min(1, st.alt / 90000);
 const length = 24 + altN * 210;
 const width = 1.0 + altN * 10;
 plume.scale.set(width, length, width);
 plumeMat.uniforms.uTime.value = elapsed;
 plumeMat.uniforms.uAlt.value = st.alt;
 // flicker
 plumeMat.uniforms.uFlicker.value = 0.85 + 0.25*Math.sin(elapsed*40) + ...
}
```
But `plumeMat` shared? Use separate material for one mesh. We'll create `flameMaterial`.
- Point light intensity:
```ts
flameLight.intensity = burning ? 18000 * flicker : 0;
```
In three r155, PointLight intensity maybe candela. Use 30000. Set position? It's child of rocket group. If rocket rotates, light rotates. Good. Add a second point light? Maybe.
- Smoke update: spawn based on st.t < 30, alt < 1000? Smoke should during launch. Use `if (st.t < 28 && st.t > 0) spawn` with simDt. But if paused, no simDt. We can update smoke with `visualDt = (paused?0: realDt*speed)`. At x30, smoke moves fast. Good.
- Smoke group positions are world. Spawn near pad at world y ~2. But rocket group at pad top; trench at y=1. Use positions around (0, 1.5, 0) with z ±35. Actually smoke should come from trench along z? If trench runs along z, smoke rolls out along z ends, not sideways? The prompt: "roll sideways out of the flame trench along the ground and then rise." Use spawn at z ±35 with velocity outward z. But camera at z=+95, smoke toward camera might obscure; good. Could spawn along x sides too. Use random from trench edges: choose side ±1 along x or z. Let's spawn at (random x within ±8, y=1.5, z=random ±35) or (x=±35, z=random ±8), velocity outward plus upward. The flame trench along z means smoke exits at z ends, but sides? We'll spawn both.
- Smoke update: for each active particle, age += dt; if age>life deactivate; else position += vel*dt; vel.y += buoyancy*dt; vel.multiplyScalar(exp(-0.35*dt)); size grows; opacity fades. Need update buffer attributes. Use arrays of particles with active. Could implement `SmokeSystem` class-like object.

Let's design SmokeSystem:
```ts
interface SmokeParticle { pos: THREE.Vector3; vel: THREE.Vector3; age: number; life: number; size: number; maxSize: number; opacity: number; color: THREE.Color; active: boolean; }
```
But using Points geometry with attributes, we need update positions, sizes, opacity. Allocate MAX=500.
- Geometry attributes: position Float32Array(MAX*3), aSize Float32Array(MAX), aOpacity, aColor.
- For inactive particles, set opacity 0 and size 0. Use drawRange full.
- Particle array of MAX objects with active false. `spawn(pos, vel, life, size, color)` find inactive.
- `update(dt)` loops, updates, sets arrays. Then geometry.attributes.position.needsUpdate = true etc. Use BufferAttribute.
- ShaderMaterial uniforms uPixelRatio.
- Points object position at origin (world). Good.

Need colors. Use `new THREE.Color(0.9,0.92,0.95)` etc. Add attribute aColor. In shader, varying vec3 vColor.

Spawn:
```ts
smoke.spawn(
 new THREE.Vector3(x,y,z),
 new THREE.Vector3(vx, vy, vz),
 10 + Math.random()*20,
 20 + Math.random()*50,
 new THREE.Color(0.9,0.93,0.97)
);
```
Size grows over life. In update, particle.size = initialSize * (1 + age/life*1.5). Actually store baseSize and growth. For smoke clouds, size starts 10-20m, grows to 60-150m. Opacity fades. Use particle.size = baseSize * (0.7 + 2.5 * (age/life)). The shader point size uses world units multiplied by 300/z. At near camera z=100, size=30 -> gl_PointSize=90px. Good. At 200m, 45px. Fine.

Spawn rate: in animate, if t<30: `spawnAccumulator += simDt * 25` (25 particles per sim second?) That's 750 over 30s; max 500. Use 18/s. Better rate 20/s, life 15s, ~300 active. MAX 500.
```ts
smokeSpawnAccumulator += visualDt * 18;
while (smokeSpawnAccumulator >= 1) { spawn; accumulator -=1; }
```
Spawn if t between 0 and 30. But at t=0 and default speed 1, 30 seconds real. Good. At t>30 stop spawning. Existing smoke fades. At reset clear.

Update smoke even if t>30. `smoke.update(visualDt)` where visualDt = realDt*speed. But at speed 30, visualDt 0.5 per frame; smoke ages quickly. Fine. If paused, no update.

Smoke drift: For "drifts slowly" of contrail maybe separate. Smoke could drift.

Contrail drift: Trail stays in sky and drifts slowly. But trail points are fixed world positions. Need drift effect: Draw contrail with points that drift over time. Could maintain a separate `contrailPoints` array with age and drift. But spec says trail array world points; render trail from it. We can modify display positions by adding small drift based on index? The actual trail should stay with wind? "The contrail stays in the sky and drifts slowly." We can create a mesh from trail points but add a wind offset that depends on time since point added? Need store ages. But trail array is just points. Could use a custom shader for the Line with an offset based on elapsed and maybe vertex index? Simpler: Keep a separate `contrailDrift` array of points with drift, updated each frame, and line uses that. But requirement "Trail: a visible white contrail behind the rocket, drawn from the trail points." So line should use trail points. We can apply a small drift to the entire line? No, then it doesn't align with rocket. Better create a second line from trail points with per-point drift. Need know when each point was added. We can add `trailAge` array. But trail array only required; extra okay. On step, push point and record time. For rendering, compute displayed position = point + wind * age. But that means trail curves and drifts. Need update line positions each frame. This is fine. But at high speed, trail ages. We'll maintain `trailTimes: number[]` parallel. On reset clear. On step push sim.t. For each vertex, age = sim.t - trailTimes[i]; offset = wind * age * small factor. The rocket's latest point age 0 stays. Contrail drifts. Use wind vector maybe (1,0.2,0.5) m/s? Over 100s, 100m drift. At high altitude, wind negligible. Could use small. But line points should be world. Use `displayPos = point + wind * age`. However the line is drawn from trail points and drifts. Good. Need maybe fade older points? Use opacity uniform? LineBasicMaterial no per-vertex alpha. Could use `LineBasicMaterial` with vertexColors and color alpha? LineBasicMaterial supports vertexColors but no alpha. Could use custom shader with alpha attribute. Simpler: create line with `LineBasicMaterial` white transparent opacity 0.45. Fine.

But when trail drifts, the line may not connect exactly behind rocket? Latest point age 0 remains; older drift. Fine.

Line geometry: max points maybe 5000. Create BufferGeometry with position attribute Float32Array(max*3). Set drawRange. `line.geometry.setDrawRange(0, count)`. If trail length exceeds max, use last max? Use all up to max. Let's allocate 20000. Flight points under 5000. Good.

Need maybe trail from launch pad to rocket? At t=0 first point on pad. After step every frame, line. Good.

Stars:
Generate random positions on sphere:
```ts
const starCount = 2000;
const positions = new Float32Array(starCount*3);
for each: random direction; multiply by 3.5e6.
```
Use PointsMaterial size 3, sizeAttenuation false, transparent true, opacity 0, depthWrite false, color 0xffffff, blending Additive? Additive. Set `stars.renderOrder = -900`; scene.add(stars). But if stars centered at camera, and sky sphere at 4e6, with depthTest true, stars at 3.5e6. Good. But if camera far 5e6. Fine. However at high altitude, the sky sphere centered at camera covers entire view, with black color. Stars in front. Good.

But at ground, opacity 0, invisible.

Sun disc in sky shader. Need sun direction. Set `skyUniforms.uSunDir.value.copy(sun.position).normalize()`? Sun position is (500,800,300), direction from origin. Use. Maybe make sun position far. Direction constant.

Sun light target: default (0,0,0). Add target to scene? DirectionalLight target default at origin, good. Add `scene.add(sun.target)`? Actually if target not in scene, its matrix updated? Default target object but not in scene; directional light uses target.matrixWorld. Usually add target to scene if moving. Here target at origin, okay, but to be safe scene.add(sun.target).

Shadows: sun shadow camera centered at origin. d=400. Tower height 110, shadow may be long. Set shadow camera far 2000. d=300 maybe. The rocket at high alt won't cast shadow on pad. Fine. Need camera shadow near? `sun.shadow.camera.near=1; far=3000; left=-500; right=500; top=500; bottom=-500;` map size 2048. Enough. Position sun at (300,800,400) distance ~950. Target origin. Shadow camera frustum. Good.

Directional light intensity maybe 2.5. HemisphereLight intensity 0.4. Use ACES exposure 0.9.

At high altitude, sun still same. Sky shader sun. Space black. Stars.

Need local ground plane with texture generated. The texture colorSpace. Create CanvasTexture with repeat 12,12. But local plane 8km / repeat 12 -> 666m per tile; grass patches huge. Maybe repeat 80,80 -> 100m per tile. Canvas 512 with noise, okay. Use repeat 40. At close camera, texture visible. Good.

Rocket materials physically based. Use `envMap`? No external. Could create simple environment? Without envMap, PBR still. Maybe use a low-intensity PMREM from sky? Not necessary. But realistic: use `scene.environment`? Could generate a gradient environment via `THREE.PMREMGenerator` from a scene? Too much. Use lights.

Could add a `MeshStandardMaterial` with metalness and roughness.

Need tone mapping exposure. ACES. With OutputPass, note renderer.toneMapping is applied in OutputPass? Actually OutputPass in three r160 includes tone mapping and color space. But if renderer.toneMapping is set, RenderPass outputs to composer target with linear? Materials toneMapped false? In composer, the render pass renders scene to render target. Materials with `toneMapped` true will apply tone mapping if renderer.toneMapping? Let's recall three.js: Tone mapping is applied in material shader if `renderer.toneMapping` and material.toneMapped. But EffectComposer uses `renderer.setRenderTarget`, and renderer.toneMapping still active? However OutputPass itself applies tone mapping using `toneMapping` uniform. In the official example with OutputPass, they set renderer.toneMapping = ACESFilmicToneMapping and use OutputPass; RenderPass output is linear because RenderPass sets `renderer.toneMapping = NoToneMapping`? I think RenderPass does not. Actually EffectComposer's RenderPass renders scene with renderer tone mapping off? Hmm. Official examples: renderer.toneMapping = THREE.ReinhardToneMapping; composer with RenderPass, UnrealBloomPass, OutputPass. OutputPass applies tone mapping. RenderPass likely sets renderer.toneMapping = NoToneMapping internally? Let's not worry. Using OutputPass works.

Need set `renderer.outputColorSpace = THREE.SRGBColorSpace`. OutputPass handles color space. If using composer with OutputPass, maybe renderer.outputColorSpace still. Fine.

Need maybe use `composer.setPixelRatio`? EffectComposer has setPixelRatio. We can set. Or `composer.setSize`. With pixel ratio, `renderer.setPixelRatio`; composer uses renderer pixel ratio? `EffectComposer` constructor creates targets sized based on renderer drawing buffer? We can set `composer.setPixelRatio(Math.min(window.devicePixelRatio,2))`? It has method setPixelRatio in newer. To reduce errors, just use renderer.setPixelRatio and composer.setSize. EffectComposer automatically uses renderer.getSize? The render target size uses width/height * pixelRatio? In latest, EffectComposer constructor: `const size = renderer.getSize(new Vector2()); this._pixelRatio = renderer.getPixelRatio(); this._width = size.width; ...` and setSize sets. We can call `composer.setPixelRatio(renderer.getPixelRatio())` if available. Since types maybe. To avoid, don't set pixel ratio? Renderer setPixelRatio handles drawing buffer. EffectComposer may use renderer size. If it uses renderer.getSize with pixel ratio? It likely uses renderer.getDrawingBufferSize. Let's just use `const pixelRatio = Math.min(window.devicePixelRatio, 2); renderer.setPixelRatio(pixelRatio); composer.setSize(window.innerWidth, window.innerHeight);` EffectComposer's internal width uses CSS size and its render targets are width*pixelRatio? Actually `EffectComposer` constructor sets `this._pixelRatio = renderer.getPixelRatio(); this._width = size.width; this._height = size.height;` and setSize(width,height) sets render target size to width*pixelRatio? Let me recall code: 
```
setSize(width,height){
 this._width = width;
 this._height = height;
 const effectiveWidth = this._width * this._pixelRatio;
 ...
 this.renderTarget1.setSize(effectiveWidth, effectiveHeight);
 ...
}
```
Yes. It uses renderer.getPixelRatio at construction. If we set renderer.setPixelRatio before creating composer, okay. On resize, if pixel ratio unchanged, composer.setSize. Fine.

Need maybe `renderer.shadowMap.autoUpdate = true`.

Detailed scene building code. Let's write helpers.

TypeScript strict: function signatures with types. Use `const` and avoid implicit any.

Helpers:
```ts
function makeCanvasTexture(size: number, draw: (ctx: CanvasRenderingContext2D, size: number) => void): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = size; canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  draw(ctx, size);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
```
Need CanvasTexture type. Good.

For concrete texture, use random; deterministic? Use Math.random. Fine. Could seed but no.

```ts
function createConcreteTexture(): THREE.CanvasTexture {
 return makeCanvasTexture(512, (ctx,s) => {
   ctx.fillStyle = '#8f8e8a'; fillRect;
   for (...) { ... }
   // cracks
 });
}
```
Use `ctx.globalAlpha` etc. Reset.

Grass texture:
```ts
ctx.fillStyle = '#3f5a24'; fillRect; for many dots random green; draw lines; 
```
Set wrap repeat outside.

Road maybe no texture.

Beam helper:
```ts
function addBeam(parent: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3, radius: number, material: THREE.Material): void {
  const dir = new THREE.Vector3().subVectors(b, a);
  const length = dir.length();
  if (length < 1e-6) return;
  const mid = new THREE.Vector3().addVectors(a, b).multiplyScalar(0.5);
  const geom = new THREE.CylinderGeometry(radius, radius, length, 6, 1, false);
  const mesh = new THREE.Mesh(geom, material);
  mesh.position.copy(mid);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
}
```
`dir.normalize()` modifies dir after length used. Good.

Lattice tower function:
```ts
function createLatticeTower(width: number, height: number, levels: number, material: THREE.Material, baseY: number): THREE.Group {
 const g = new THREE.Group();
 const half = width/2;
 const corners = [new Vector3(-half,0,-half), ...];
 // vertical columns from baseY to baseY+height
 for corner: addBeam(g, new Vector3(c.x, baseY, c.z), new Vector3(c.x, baseY+height, c.z), 0.25, material);
 // levels
 for i=1..levels:
   const y = baseY + (height/levels)*i;
   // horizontals between corners at y
   for each edge: addBeam(g, cornerA at y, cornerB at y, 0.12, material)
   // diagonals on each face: from cornerA at y-step to cornerB at y
   ...
 // maybe top
 return g;
}
```
Need avoid too many meshes? Fine.

Masts: create smaller width 2.5 height 110 levels 14. Add red light spheres at top: `Mesh(new SphereGeometry(0.6), MeshStandardMaterial({color:0xff0000, emissive:0xff0000, emissiveIntensity:3}))`. Place at top. Add PointLight? Maybe not.

Tower arms: Add two horizontal beams from tower to rocket at y=30 and y=55? But rocket moves; arms static. Should retract? Not needed. Add a swing arm at y=55 from tower (x=10) to rocket (x=2) maybe. But if rocket lifts, it passes through arm? Could be weird. Keep arm near tower or angled not touching rocket. Maybe place at y=50 and x from 8 to 3, but rocket radius 1.85, at x=3 edge; okay. During liftoff rocket passes through? It leaves quickly. Fine.

Rocket decal texture:
```ts
function createRocketDecalTexture(): THREE.CanvasTexture {
 return makeCanvasTexture(512, (ctx,s) => {
  ctx.clearRect(0,0,s,s);
  // flag
  const fx=90, fy=90, fw=120, fh=80;
  ctx.fillStyle='#fff'; fillRect; // stripes red
  ...
  // text
  ctx.save(); ctx.translate(s*0.5,s*0.55); ctx.rotate(-Math.PI/2); ctx.fillStyle='#1b1b1b'; ctx.font='bold 80px sans-serif'; ctx.textAlign='center'; ctx.fillText('SPACEX',0,0); ctx.restore();
  // "FALCON 9"
 });
}
```
Canvas texture square; patch height 18, width maybe 3? The text rotated vertical might map weird. If we draw text horizontally at center across canvas, on patch width (around circumference) it appears horizontal. Actual rocket has "SPACEX" vertical along body. Could draw rotated to run along height. But patch width is small, height large; if text is horizontal, it will be stretched across narrow width? Better draw vertical text. Use ctx.save(); translate(center); rotate(-Math.PI/2); fillText('SPACEX',0,0); This rotates text so it reads bottom-to-top along height. On the patch, UV v maps height, so rotated text along vertical. Good. Font size ~80. The patch width ~2m and height 18m, aspect difference; texture square will stretch text horizontally? The patch maps UV 0..1 across angle span 0.9 rad, width ~1.65m, height 18m. That's a tall narrow patch; drawing vertical text along height is right. Text baseline. Need canvas vertical orientation: canvas width 512, height 1024 maybe. Make texture dimensions non-square. Our makeCanvasTexture square only. Could create custom for decal with 512x1024. Simpler create canvas directly. Use function with width,height.

Let's generalize:
```ts
function makeCanvasTexture2(width:number, height:number, draw:...): CanvasTexture
```
But strict. Fine.

Decal patch geometry:
```ts
function makeCylinderDecal(radius: number, height: number, halfAngle: number, yCenter: number, texture: THREE.Texture): THREE.Mesh {
 const segs = 32;
 const positions: number[] = [];
 const uvs: number[] = [];
 const indices: number[] = [];
 const vSegs = 1;
 for (let i=0;i<=segs;i++){
   const u = i/segs;
   const angle = -halfAngle + 2*halfAngle*u;
   const x = Math.sin(angle)*radius;
   const z = Math.cos(angle)*radius;
   for (let j=0;j<=vSegs;j++){
     const v=j/vSegs;
     const y = (v-0.5)*height; // local y
     positions.push(x,y,z);
     uvs.push(u,v);
   }
 }
 // indices
 for i ... for j ...
 const geo = new THREE.BufferGeometry();
 geo.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));
 geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs,2));
 geo.setIndex(indices);
 geo.computeVertexNormals();
 const mat = new THREE.MeshStandardMaterial({map:texture, transparent:true, alphaTest:0.1, roughness:0.4, metalness:0.1, side:THREE.DoubleSide});
 const mesh = new THREE.Mesh(geo,mat);
 mesh.position.y = yCenter; // but y local within patch? We put local y centered at 0, then mesh.position.y = yCenter.
 mesh.position.x=0; mesh.position.z=0;
 return mesh;
}
```
The patch uses radius exactly body radius; might z-fight. Use radius*1.002. Good.
But for mesh at rocket group, add at yCenter e.g. 30. The first stage body y 5.8 to 43.8. Center 24.8, height 22. Text vertical. Use yCenter=25, height=24, halfAngle=0.45 (width ~0.87m? Wait radius*2*halfAngle = 1.85*0.9=1.66m). Good. Use halfAngle 0.55 -> 2.0m. Place at front angle 0. Add another at angle PI rotated around y? `mesh.rotation.y = Math.PI` rotates around local y? The patch is around +Z; rotate y PI -> around -Z. Add second mesh copy with same geometry/material, rotation.y=PI. But material side DoubleSide. Good.

Need flag and text. The texture transparent. ColorSpace SRGB.

Rocket body cylinder UV mapping will have default; no texture. Good.

Need rocket group:
```ts
const rocketGroup = new THREE.Group();
rocketGroup.position.set(0, padTop, 0);
scene.add(rocketGroup);
```
But during reset, rocket at pad. Fine.

Add parts:
- engineSkirt cylinder: `new THREE.CylinderGeometry(1.85,1.85,4,48,1,false)` position y=3.8? Wait nozzle exits from 0 to 1.8, engine skirt from 1.8 to 5.8 height 4, center y=3.8. Good.
- first stage from 5.8 to 43.8 height 38 center y=24.8.
- interstage 43.8 to 48.8 height 5 center y=46.3.
- second stage 48.8 to 60.8 height 12 center y=54.8.
- fairing base at 60.8 height 9.2 center? LatheGeometry points from y=0 to 9.2; mesh.position.y=60.8. Good.
- Add a small black band at y=5.8? Engine section darker. Body white. Add a dark band at y=43.8? Interstage dark.
- Maybe add a thin black stripe near interstage.

Nozzles arranged. Use `const nozzleGeo = new THREE.CylinderGeometry(0.28,0.55,1.8,16,1,true);` position y=0.9. For 8 around at radius 1.15? The body radius 1.85; nozzle radius 0.55. Arrangement radius 1.1 -> nozzles fit within 1.65. Center nozzle. Add 9. Use material `engineMat`, side DoubleSide. They cast shadow.

Plume group:
- `const plumeGeo = new THREE.CylinderGeometry(0.7, 1.5, 1, 32, 1, true); plumeGeo.translate(0,-0.5,0);` Then mesh y=0. Good.
- Material ShaderMaterial. Need uniforms. Add `flameMesh = new THREE.Mesh(plumeGeo, flameMaterial); flameMesh.renderOrder = 10; rocketGroup.add(flameMesh);`
