We need produce single TS file compiles strict, no external assets. Need implement complex Three.js scene with physics, visuals. Need be careful compile. Need use imports 'three', addons Sky? Could use Sky addon. Need maybe EffectComposer, RenderPass, UnrealBloomPass. Addon imports from 'three/addons/...'. Need types available? likely @types/three. Must ensure no TS errors. Need all code.

We need design scene. Need window.__rocket etc.

Let's plan.

Renderer setup, scene, camera, composer bloom. Sky addon maybe from 'three/addons/objects/Sky.js'. Use Sky. But also need space black, stars. Sky addon atmospheric scattering could be manipulated turbidity/rayleigh/mie. But at high altitude sky should black; sky addon only atmosphere dome; camera up high inside? Could use custom shader sky sphere instead easier. Need stars above 70 km. Could create Points sphere, opacity by altitude. Sky shader gradient. Need atmosphere. Use custom ShaderMaterial on large sphere/BackSide; altitude uniform. Ground fade. Fog exponential maybe. Need aerial perspective via fog color maybe.

Need procedural textures via canvas: concrete, ground, vegetation, rocket flag/lettering. Use CanvasTexture. Need texture no external.

Need geometry: pad concrete 200x200, flame trench, launch tower lattice. Lightning masts. Roads, low buildings. Vegetation via instanced meshes or many sprites? Use instanced simple bushes. Need performance okay.

Rocket: 70m tall, diameter 3.7. Build group with cylinder body white PBR, interstage dark band, engine section, nozzles (9? Falcon 9 has 9 Merlin, octaweb). Nose fairing. Markings via canvas texture applied maybe decal plane? Could make a canvas texture with flag and lettering and map onto cylinder side? Need visible. Better create a thin plane curved? Could add two side planes with transparent canvas texture. Or map texture to rocket body cylinder with repeat? Cylinder UV wraps; canvas texture 1024x1024 with flag and text placed, apply as map with white base? But then body all texture including markings. Use MeshStandardMaterial map=rocketTexture, roughness etc. But texture will wrap around; letters appear on both? We can create canvas with white background and flag/lettering at one side. Could use a decal plane slightly outside surface facing camera? Camera moves, but static marking on side. Two planes opposite? Use texture plane on cylinder surface tangent, transparent. Fine.

Rocket orientation: group with local Y up. Pitch rotates around horizontal axis (e.g. X) so thrust tilts. Need align rocket along velocity? Spec pitch angle thrust from vertical; set rotation z? We'll rotate rocket group around x by pitch maybe so nose tilts +x. Physics horizontal x. Camera chase.

Physics:
constants. state t, alt, vel vertical? state vel m/s maybe vertical velocity? It says state {t, alt, vel (m/s), acc (net vertical), pitch, speed}. Probably vel vertical. Need horizontal velocity internal. Trail world points. Rocket starts pad at alt 0 maybe center? We define altitude as base? Rocket on pad. Use alt as height of rocket base? Physics altitude h. Rocket group position y = alt + maybe pad height. We'll use h as altitude of base above pad. State alt h. Gravity. Thrust T = 1.3*m0*g0 limited to 3*m*g0 and zero after burn. Burn 200s; mass linear from m0 to dry over 200. After burn thrust 0. Pitch: 0 until 10, then grows to 0.5 at 150, never decreases. Need formula smooth. Could use pitch = 0.5 * smoothstep((t-10)/(140))? At t=150 0.5. Never decreases. Maybe after 150 stays 0.5. But for orbit maybe gravity turn; okay. Could use pitch = 0.5 * clamp((t-10)/140,0,1) maybe linear. "reaching about 0.5 rad at 150 s". Fine. Could smooth.

Thrust direction: angle from vertical; horizontal component T*sin(pitch), vertical T*cos(pitch). Gravity vertical -g. Need mass. Net vertical acc = (T*cos - m*g)/m = T/m cos - g. Horizontal acc = T/m sin. Integrate velocity x, y. Position x,y. Drag? not specified; realistic maybe include atmospheric drag? Physics model only thrust/gravity; no drag required. Could add slight drag? But spec equations. Better no drag to match. However realistic. Could include drag but then physics differs. Maybe not. Need fixed substep <=0.02. step(dt) advances simulated time by dt seconds any dt; use substeps. Need trail one per step call. If dt huge, substeps. Keep same array object on reset: trail.length=0. paused bool.

Speed: base 1 for t<10 then 10 unless viewer chose. Keys 1,2,3 and buttons set x1,x10,x30. state().speed returns current value; reset clears viewer choice. Need "It is 1 for liftoff (t<10) and then 10, unless viewer chose speed". So current speed = viewerChoice ?? (t<10 ? 1 : 10). If viewer chooses x1, remains 1 even after 10. Buttons. Need overlay speed and mission data. Three buttons in DOM. Page no other HTML but can create DOM. Fine.

Render loop calls step(min(delta,1/30)*speed) when not paused. Use clock delta. Note if speed 30 and delta capped 1/30 -> step 1s per frame max; substeps 0.02 -> 50 substeps. Fine. But if tab delta large cap.

After first frame rendered set __ready true. Need render first frame then set. Use flag.

Camera:
- low near pad looking up at liftoff. Once rocket clears tower viewer travels with it close within ~100m. Smooth. Need camera path based on t/alt. At t< maybe 8? low camera at (60, 8, 90) looking at rocket. Once alt > tower height (~70?) or t>10, chase. Need smooth transition. Camera target rocket position plus offset. Chase offset maybe (35, 12, 55) relative? within 100m. As rocket ascends, camera follows. Need see coast, curve Earth, space. At high altitude camera near rocket, looking at rocket with Earth below? If camera offset behind/below? Need view of coast and curve. Could position camera behind and slightly below rocket, look at rocket, with Earth in background. As altitude high, camera follows, rocket centered, horizon curve visible. At space, stars. Need maybe camera offset rotates with pitch? Use world offset (40, 10, 60) but at high alt, looking at rocket, Earth below. Fine. Smooth using lerp with delta. But if rocket speed high (m/s) camera must follow. Use damp.

Low camera near pad: position maybe (80, 12, 120) look at rocket base+35. As rocket ascends, camera remains until alt > 80 then chase. Smooth blend factor based on alt or t. Could compute desired camera:
if alt < 60: low pos fixed, target rocket.
else chase pos = rocketPos + offset (maybe (45, 18, 65)) but at high alt offset maybe (60, 20, 80). Need within 100m. Use distance ~80. Look at rocket center. For low, look at rocket. Use smooth camera position lerp with factor 1-exp(-dt*2). But when rocket moving fast, lag could be huge; use direct follow with smoothing target? Better camera position = rocketPos + offset, with offset smoothed? At high speed, if lerp position, lag. Use camera.position.copy(desired) maybe plus smoothing of offset. For transition use blend. Could compute desired and camera.position.lerp(desired, 1-exp(-dt*3)); at speed 1000 m/s lag 333m, not within 100. Need camera follow exactly at high speed. Use camera.position.copy(desired) after transition? Or maintain offset and smooth offset. Let's do:
- chaseOffset vector smoothed toward desired offset (e.g. (50, 15, 70)) with damp.
- camera.position = rocketPos + chaseOffset (plus maybe low blend). For transition from low to chase, blend between lowPos and chasePos using smoothstep alt 40-100; but at high speed direct. Low camera fixed. Blend factor based on alt; at alt >100 chase. At t maybe. Use smoothstep. This ensures close.
- look target = rocket center; maybe look slightly ahead? At high alt, look at rocket. Camera up maybe world up; at high alt no issue. To see Earth curve, camera behind rocket looking forward/up? If camera is behind and below, looking at rocket, Earth below in frame? Rocket centered; horizon maybe lower. Could offset look target slightly downward? Hmm. Chase camera close to rocket, looking at rocket; background is space/earth depending orientation. Rocket points mostly up, camera behind at +z and +x, y +15, looking at rocket. The Earth is below, may be out of frame if looking horizontally. To see curve, camera should be below rocket looking up? If camera below and looking up at rocket, Earth behind camera? Actually camera below rocket, looking up, background sky/space, Earth not visible. If camera above rocket looking down, Earth visible but rocket from above. "close to rocket (within about 100 m, like a chase plane), so the rocket, its plume and the view of the coast, the curve of the Earth and then space are seen from near the rocket all the way up." Could position camera to side and slightly below, look at rocket with Earth horizon in background? At high altitude, if camera is at same altitude and looks horizontally at rocket, Earth's limb may be below. Need maybe camera offset with y -20 (below) and look at rocket; background is space above, Earth below out of view. If camera above y +20 looking down at rocket, Earth fills background. But then rocket seen from above, plume maybe. Maybe use camera offset (60, 25, 80) above rocket, look at rocket center; at high alt Earth below in background. But at liftoff low camera. For chase, above/behind. Within 100m. At space, stars visible. Good.

Need sky driven by altitude. Use shader sphere radius maybe 1e7? Camera far 1e8. But scene scale huge. Rocket at altitude up to maybe 200 km? Physics with 200s burn, T ~ 7e6 N, mass 550k, acceleration ~ (7e6/550k -9.81)=2.9 m/s2 initially. Over 200s, velocity maybe 1000 m/s, altitude maybe 100 km? Let's estimate: mass decreases, thrust constant 7.0e6, m from 550k to 220k, acceleration increases. Average maybe 8 m/s2 net? 200s -> 1600 m/s, altitude ~160 km. Good. Camera far 1e8.

Need sky sphere follows camera? If sphere centered at origin radius huge, camera at 160km still inside. Fine. Use depthWrite false, side BackSide, renderOrder -1. Shader gradient based on normalized world direction and altitude uniform. Need stars appear above 70 km. Stars Points sphere radius maybe 5e6 centered at camera? If camera moves 160km negligible. Use Points with size attenuation false? Need clearly visible above 100 km. Could set material opacity based altitude. Stars positions on sphere radius 4e6, but camera far 1e8. Points size maybe 2.5. Use additive. At high alt opacity 1. At 70 km start. Need no fog on stars? Points material fog false. Sky sphere maybe fog false.

Sky shader: vertex pass world position/direction. Fragment mix horizon pale blue to zenith blue based y; at altitude high fade to black. Could use uniforms uAltitude, uSunDir. Use view direction. Since sphere centered at origin, direction = normalize(vWorldPosition - cameraPosition)? In shader cameraPosition available. Use vWorldPosition. Compute h = normalize(vWorldPosition - cameraPosition).y. horizon factor. Base color mix(horizonColor, zenithColor, pow(max(h,0),0.5)). Add sun glow. At altitude > 70km, mix to black with smoothstep(60000,120000,alt). Also maybe atmospheric limb? At high alt, Earth below should be visible as sphere? Need Earth. We have ground plane at y=0 huge? At high alt, ground plane may be visible as flat, not curve. Need curve of Earth. Could add large sphere Earth radius 6.371e6 with center y=-R, so surface at y=0. But scene ground plane at y=0; if Earth sphere radius R centered at (0,-R,0), top at 0. Use sphere geometry radius R, but camera far. At altitude 160km, see curved horizon. Need material with procedural? Could use MeshStandardMaterial color blue/green? But ground plane covers local area. At high alt, Earth sphere visible. Need not conflict. Use sphere radius R, center (0,-R,0), material maybe MeshStandardMaterial with vertex colors? Could use shader for Earth with blue oceans and green land? No external. Simpler: large sphere with MeshStandardMaterial color 0x2a5d8a, roughness 1; plus a slightly smaller? But ground plane at y=0 covers local. At high alt, sphere surface visible. Need atmosphere limb glow. Could add a slightly larger sphere with additive shader for atmosphere. But sky sphere handles.

However ground plane at y=0 size maybe 20000; at high alt, Earth sphere. Need horizon. The ground plane could be 50000 and fog. At 160km, plane tiny. Earth sphere radius 6.371e6; camera at 160km above surface, far plane 1e8. Good. But camera near 0.1, far 1e8; depth precision maybe okay? Use logarithmicDepthBuffer? Could set. Need renderer logarithmicDepthBuffer true? Might help. But sky sphere radius 5e6 and Earth sphere radius 6.371e6; camera inside Earth? Camera above surface, outside sphere? Earth sphere center -R, camera y=160k, distance from center R+160k > R, outside. Sky sphere radius 5e6 centered origin: camera at y=160k inside. Good. Stars radius 4e6. Far 1e8.

But Earth sphere surface at y=0, ground plane at y=0.1 maybe. At local, plane covers. At high alt, Earth sphere visible. Need texture? Could use shader with procedural noise? Maybe simple color plus clouds? Could create canvas texture for Earth? But no external. A 1024 canvas with blue/green? Could map equirectangular. But not necessary. "curve of Earth" visible. Use MeshStandardMaterial color 0x2f6f4f? Hmm ocean should blue. Could use custom shader with lat/long noise? Simpler: sphere material color 0x1b4f72, roughness 1. Add a second sphere slightly larger with transparent white clouds? Not needed.

Need aerial perspective: scene.fog = new THREE.FogExp2(0xbcd6e8, 0.00008?) But at high altitude fog would obscure Earth? Fog applies to materials; sky no. For ground, fog. At high alt, fog density should decrease with altitude? Could update fog density based altitude: at ground 0.00006, at 100km 0.000001? But scene fog color pale. For Earth sphere at high alt, fog would make it pale. Could set Earth material fog false? Then no aerial. Maybe update fog density = 0.00008 * exp(-alt/20000) + 0.000001. At high alt low. Good.

Lighting: DirectionalLight sun with shadows. Need shadow camera cover pad and rocket? Rocket ascends high; shadow map only near pad. Fine. Sun position. Hemisphere light. Plume point light flickering. Need physically based materials, ACES tone mapping, exposure. Renderer outputColorSpace = SRGBColorSpace. shadowMap enabled PCFSoft.

Bloom: EffectComposer with RenderPass and UnrealBloomPass. Need import. Renderer setAnimationLoop render composer. Bloom strength maybe 0.8, radius 0.4, threshold 0.85. At high alt maybe reduce? Fine.

Procedural textures:
- concrete canvas 512: gray noise, cracks, lines. Use CanvasTexture repeat.
- ground canvas: green/brown noise.
- vegetation: maybe canvas alpha for bush sprite? But no external. Could use instanced low-poly bushes (icosahedron) with green material. Many. Use InstancedMesh 300. Or sprites with canvas texture. Use both.
- rocket texture: canvas 1024x1024 white with flag and "FALCON 9" lettering, maybe "SPACEX". Apply to cylinder. But cylinder UV wraps; text may appear mirrored? Fine. Need visible. Could create separate plane with transparent texture. Use canvas 512x256 transparent, draw US flag and text. Plane geometry 2.2 x 4? Position on side at y=45, z=1.86, rotation? Plane faces +z. Add two planes at z ±1.86? For camera. Use MeshBasicMaterial transparent, toneMapped false? Better MeshStandardMaterial map transparent. But plane may z-fight. offset 0.02.

Rocket geometry:
group rocket. Base at y=0? Build with body from y=0 to 70. Engine section bottom y=0? Nozzles extend below? If base at pad, nozzles at y=0. Body cylinder height 60 from y=5 to 65? Let's define total 70. Nozzles from y=0 to 3, engine section 3-8, body 8-58, interstage 58-62, upper stage/fairing 62-70. Diameter 3.7 radius 1.85. White body cylinder radius 1.85 height 50 at y=33 (8-58). Interstage dark cylinder radius 1.86 height 4 at y=60. Upper stage white cylinder radius 1.85 height 4 at y=64? Fairing nose cone from 66 to 70. Use CylinderGeometry with radius top/bottom. Nose cone maybe ConeGeometry radius 1.85 height 5 at y=67.5. But Falcon 9 fairing is wider? Fine.
Engine section: cylinder radius 1.7 height 5 at y=5.5 dark. Nozzles: 9 cones/cylinders. Use ConeGeometry? Nozzle shape: CylinderGeometry(0.18,0.35,1.6,12,1,true) maybe open. Place around. Central plus 8. Material dark metal. Add engine glow? Plume.

Plume: Need blinding white-yellow core fading orange, Mach diamonds, flicker light. Build group attached to rocket at y=0 (nozzles). Plume points downward local -Y. Use cone/cylinder meshes with additive transparent shader? Could create several cones with ShaderMaterial gradient. Need flicker via time. Use custom ShaderMaterial with uniforms uTime, uIntensity, uLength, uRadius. Geometry ConeGeometry? Cone points? We want plume from nozzle downward, widening. Use CylinderGeometry(top radius small at y=0, bottom radius large at y=-length) open. Actually CylinderGeometry(radiusTop, radiusBottom, height) along Y centered. We can create geometry with top at 0 and bottom -length by translate. Use ShaderMaterial with vUv; alpha based on uv.y and radial? Cylinder side. Additive blending, depthWrite false. Color mix white-yellow core to orange. Add inner core cylinder smaller. Mach diamonds: series of small glowing spheres/discs along plume? Could add 5 torus? Simpler: create small additive sprites/planes at intervals with diamond shape? Use canvas texture radial gradient? But no external, canvas okay. Create diamond texture via canvas (white diamond) and sprites. But plume grows with altitude. Need scale length/width based on altitude/air density. Update plume group scale y and x/z. Since group attached to rocket, local -Y. Use scale (width, length, width). But if geometry height 1, scale. Need flicker light intensity.

Plume light: PointLight at rocket base, color orange, intensity flicker, distance maybe 300, decay 2. At high alt still. Add to rocket group? If light child, position y=-5. It lights pad and rocket. Shadows? no.

Steam/smoke: many soft particles/sprites. Need large billowing white steam clouds roll sideways out of flame trench along ground then rise. Use Points with custom shader? Or sprites. Many soft particles. Need update positions. Could use THREE.Points with BufferGeometry positions, sizes, alphas, custom ShaderMaterial with circular soft alpha. But per-particle size and opacity. Use PointsMaterial with map canvas radial gradient, transparent, depthWrite false, sizeAttenuation true. But per-particle size not possible with PointsMaterial (single size). Custom shader with attributes size, alpha. Use ShaderMaterial. Need update positions each frame. 400 particles. At liftoff spawn from trench sides, move outward and up. As rocket ascends, maybe spawn less? Need continuous. Use particle system with arrays. Each particle has pos, vel, life, maxLife, size. Update with dt (real? simulation time? Use render delta maybe speed? Visual should follow sim time? Use dt * speed? If speed 30, smoke evolves fast. Use sim dt from step? We can update in render with delta*speed maybe. But paused should freeze. Use render dt * current speed if not paused. Need not call step when paused; visual can freeze. Use elapsed.

Could implement CPU particles with BufferGeometry positions and attributes. 500 particles. Spawn rate based on time since liftoff and altitude < maybe 200m. At t<0? On pad before liftoff maybe venting steam? Could have some ambient steam. At t>=0 and alt<300, spawn. But speed 10 means quickly. Use accumulator. Each particle: position, velocity, age, life, size. Spawn at trench exit x ±? Flame trench along x? Pad. Rocket at origin. Trench maybe along z? Let's set flame trench along x axis? Exhaust goes down then sideways. Spawn at (±5, 1, random z) with velocity outward x ±(10-30), y 2-8, z random. As they age, velocity y increases (rise), drag. Use world positions. But rocket moves; smoke stays at pad. Good. At high speed, particles age quickly. Use dtSim = min(delta,1/30)*speed. If paused no update. For t<10 speed 1. Good.
Need "large billowing white steam and smoke clouds that roll sideways out of flame trench along ground and then rise." Particle sizes 10-40m. Use soft texture. Additive? White smoke should be normal transparent, not additive. Use ShaderMaterial with alpha. Color white/gray. Could use two systems: steam white and smoke gray. Maybe one with per-particle color? Use color attribute. Simpler two Points systems.

Need contrail: visible white contrail behind rocket, drawn from trail points. Trail array one per step call. At speed 10, one point per 0.1s? Actually step called each frame with dt*speed, so points spaced. Need draw line/tube. Use BufferGeometry line with positions from trail. But line width 1. Could use TubeGeometry updated? Expensive. Use THREE.Line with LineBasicMaterial white transparent; maybe visible. Better use ribbon of quads? Could create a trail mesh with camera-facing? Simpler: Points along trail with soft sprite? But "visible white contrail". Use Line2? Addon Line2 maybe. But need import. Could use Line with linewidth not supported. Use TubeGeometry rebuilt each frame from CatmullRomCurve3? Trail length maybe hundreds points; TubeGeometry with 200 segments, radial 4. Rebuild each frame could be okay but expensive. Or use a custom ribbon geometry with positions updated: for each trail point, create two vertices offset perpendicular to camera? Need camera-facing ribbon. Could update each frame. Simpler: use THREE.Points with soft texture along trail, size 8, opacity 0.5. But contrail should be continuous. Use Line plus Points. Maybe enough. Could use LineBasicMaterial color white, transparent opacity 0.7, fog false? At high alt. Add a second line thicker? WebGL line width 1. Use Points with size 12 and map soft. That looks like puffy contrail. We'll do both: line and points. Update geometry positions from trail. Need keep same array. For points, set drawRange. Use BufferAttribute dynamic. Max trail maybe 5000. At 30x and 200s, steps per frame ~1s, 200 points? Actually render 60fps, 200s sim / (1s per frame) = 200 frames -> 200 points. Fine. At x1 12000 frames -> 12000 points. Limit maybe 20000. Use max 20000. Update.

Need stars. Points sphere. Use BufferGeometry positions random on sphere radius 4e6. Material PointsMaterial size 2? sizeAttenuation false? If false size in pixels. Use size 2.5, transparent, opacity uniform? PointsMaterial opacity can update. But need clearly visible above 100. Set opacity smoothstep(70000,100000,alt). At ground 0. Maybe stars behind sky sphere? Sky sphere renderOrder -2, stars -1? If sky sphere is opaque, stars inside? Sky sphere BackSide at radius 5e6; stars radius 4e6 inside, so visible in front of sky. Good. But sky sphere depthWrite false, renderOrder -2; stars render after. Fine. Stars material depthWrite false, fog false.

Need atmosphere scattering in sky. Custom shader enough. Could also use Sky addon but custom easier and altitude-driven. Requirement "e.g. Sky addon or your own shader" okay.

Need pad:
- concrete pad: BoxGeometry 200x2x200 at y=1? top y=2? Rocket base at y=2? Physics alt 0 on pad. Set pad top y=0? Let's set ground y=0, pad box height 2 centered y=1 top y=2. Rocket group position y = 2 + alt. But physics alt 0. Camera low. Flame trench: a dark rectangular trench cut? Can't cut box easily. Add dark box/plane on top: BoxGeometry(12,0.2,80) at y=2.05, color dark. Or create trench walls. Add two side walls. Flame trench along z maybe. Exhaust deflect. Add trench opening dark plane 10x60. Add side concrete walls. Good.
- launch tower next to rocket: lattice tower at x=-12? Height 80. Build from cylinders/boxes. Use group. 4 vertical legs, cross braces. Use cylinders between points helper. Need many. Use metal dark gray. Tower at x=-14, z=0. Height 80. Add platforms. Umbilical arm to rocket at y=50. Lattice lightning masts around pad: 3 tall masts at (-80,0,-80), (80,0,-80), (0,0,100)? Height 120. Lattice. Use cylinders. Add wires? Could use lines from masts to ground? Maybe.
- roads and low buildings around: ground plane, roads as dark planes, buildings boxes with roofs. Use simple.
- vegetation: instanced bushes. Use IcosahedronGeometry(1,0) scaled. 400 instances random within 500m excluding pad. Material green. Maybe also trees? Low scrub. Use InstancedMesh. Need shadows maybe.
- ocean on horizon behind pad: large plane at y=0.1? If ground plane covers, need ocean beyond. Place ocean plane at z=-2000? Camera low looking north? Let's define pad at origin, ocean to north (negative z). Ground plane 4000x4000 centered maybe z=1000 so ocean starts at z=-1000. Or use large plane ground 6000x6000 at y=0, and ocean plane 20000x20000 at y=0.05 positioned z=-10000? It would overlap. Better ground plane size 4000 centered (0,0,1000) extends z -1000 to 3000. Ocean plane 30000x30000 at y=0.02 centered z=-15000 extends to z=0? Hmm. Simpler: ground plane 5000x5000 at y=0, ocean plane 20000x20000 at y=0.05 positioned z=-10000, extends z -20000 to 0, overlapping ground from -2500 to 0. Ocean at y=0.05 above ground, so covers. But near pad z=0 ocean starts at edge. Good. Camera looking toward -z sees ocean horizon. Need coast. Add beach strip maybe.
- Sky horizon behind pad. Sun.

Need camera initial low near pad looking up. Position maybe (70, 8, 110) looking at (0,40,0). Ocean behind pad at -z, camera at +z looking toward -z, so ocean behind rocket. Good.

Need rocket orientation and position. Rocket group at (0, 2+alt, 0), rotation.x = -pitch? If pitch positive tilts toward +x. Rotation around z? Let's define pitch angle from vertical in x-y plane. Thrust vector (sin pitch, cos pitch, 0). Rocket local up (0,1,0) rotated around z by -pitch? Rotation around z: x' = -sin? For vector (0,1,0) rotated by angle θ around z: (-sinθ, cosθ,0). To get +x, θ = -pitch. So rocket.rotation.z = -pitch. Or rotate around x gives z component. Use z. Camera offset maybe.

Physics horizontal x. State only alt, vel vertical. Need maybe expose x? Not required. Trail uses world x,y,z. Rocket position x = xPos, y=2+alt, z=0. Trail points world. Good.

Need state speed. paused. reset clears viewer choice, paused? Spec reset time 0, rocket on pad, trail emptied. Does it reset paused? Probably not? Could set paused false? "reset clears viewer's choice" not mention paused. Keep paused? Maybe reset paused=false? Hmm. We'll set paused=false? Could be expected. But if paused and reset, maybe remain paused. Not critical. I'd set paused=false for usability. But spec only says reset time 0 etc. Could leave paused unchanged. Let's keep paused unchanged? Testing might check. Better not alter paused except initial. But reset should maybe unpause? No. We'll leave paused as is. But initial false.

Need buttons. Create overlay div with speed buttons and data. Use document.createElement. Buttons text x1 x10 x30. Add event listeners. Keys 1,2,3. Need prevent when typing? no inputs.

Need window.__rocket object with methods. Need state returns new object. trail same array. paused property. speed getter? state speed. Could also expose speed? Not required.

Need fixed substep at most 0.02. step(dt): if dt<=0 maybe still trail? "one per step() call" even dt 0? Probably if dt>0. We'll push trail each call if dt>0? Spec one per step call. Could push even dt=0? Better push at end always? But reset then step(0) adds pad point. Fine. But if dt huge, substeps. Need avoid infinite if dt huge? any dt. Use while remaining > 1e-9, h=min(0.02, remaining). If dt=1e9, 50 million loops too slow. "any dt" but practical. Could cap? Spec any dt; must use substeps. Could be huge. We can optimize? Not necessary. But tests may call step(100) -> 5000 loops fine. step(1e6) too much. Could use max substeps? Violates. We'll implement while. Maybe if dt > 10000, still. Fine.

Physics details:
let t=0, alt=0, vy=0, vx=0, x=0, mass=m0, pitch=0, acc=0.
step(dt):
 if dt<=0 maybe trail push? We'll handle.
 let remaining=dt;
 while remaining>0:
   h=Math.min(0.02, remaining)
   // update pitch based on t? Use current t. pitch = t<=10?0: 0.5*clamp((t-10)/140,0,1). Smooth maybe smoothstep. "never decreases" yes.
   // mass: if t < burn: m = m0 + (dry-m0)*(t/burn). At t=0 m0. At t=200 dry. after dry.
   // thrust: if t < burn: T=1.3*m0*g0; limited to 3*m*g0. Since 1.3*m0*g0 / (m*g0) =1.3*m0/m. At t=200 m=220k, ratio=1.3*550/220=3.25 >3, so limited to 3*m*g0 near end. So T = min(1.3*m0*g0, 3*m*g0). after burn 0.
   // gravity g = g0*(R/(R+alt))^2.
   // ax = T/m * sin(pitch); ay = T/m * cos(pitch) - g.
   // integrate velocities: vx += ax*h; vy += ay*h; x += vx*h; alt += vy*h. If alt<0: alt=0; if vy<0 vy=0; maybe x? rocket cannot below pad. Also if alt=0 and ay<0? At liftoff T>W so positive. After? no.
   // t += h.
   // acc = ay (net vertical acceleration). But if on pad and clamped, acc maybe 0? state acc net vertical acceleration. At t=0 before step? We can compute. If alt=0 and vy=0 and ay<0, set acc=0? Not needed.
 end
 push trail {x: x, y: 2+alt, z:0} maybe world. Use rocket base? "world points of the rocket" maybe center? Use base+35? Contrail from rocket. Use position of rocket center? Use x, y=2+alt+35? Trail should be behind rocket. Use base? Contrail from engines? White contrail behind rocket, from base. Use y=2+alt. Fine.
Need state speed current. currentSpeed = viewerSpeed !== null ? viewerSpeed : (t < 10 ? 1 : 10). Note after reset viewer null. At t exactly 10, speed 10. Good.
Need state acc maybe last computed. At reset acc = T/m - g? At t=0 T=1.3*m0*g0, acc=0.3*g0=2.943. Set.
Need state vel = vy (vertical). speed = current speed (time scale) not velocity magnitude. Spec state speed returns current value (time scale). Good.
Need pitch at t. Use function.

Thrust limited: T = Math.min(1.3*m0*g0, 3*m*g0). At t=0 1.3*m0*g0 = 7.01e6; 3*m*g0=16.18e6, so T=7.01e6. At end 3*220k*9.81=6.47e6, less than 7.01, so limited. Good.

Mass linear: m = m0 + (dry-m0)*(t/burn) for t<=burn; after dry. At t=0 m0. At t=200 dry. Good.

Pitch: 0 at t<=10; after 10 grows to 0.5 at 150. Use smoothstep? If linear, at 150 0.5. "about". Use smoothstep for realism: u=clamp((t-10)/140,0,1); pitch=0.5*(u*u*(3-2*u)). At t=150 0.5. Never decreases. Good.

Need camera uses rocket world position. Need get from physics x, alt. Could expose internal? window.__rocket state doesn't include x. We can keep module variables and use. Camera can access xPos, alt. Fine.

Need visual update:
- rocket.position.set(xPos, 2+alt, 0)
- rocket.rotation.z = -pitch
- plume scale based on altitude/air density. At ground length maybe 25m, width 4. At high alt length 100m, width 12. Use airDensity = exp(-alt/8000). length = 20 + 80*(1-airDensity) maybe. width = 3 + 8*(1-airDensity). But at 100km huge. Clamp. Update plume group scale? If geometry unit. We'll create plume group with meshes of height 1 from 0 to -1. scale.set(width, length, width). But child positions? Build geometry translated so top at 0, bottom -1. Then group scale. Need inner core scale relative. If group scale, all. Good.
- flicker light intensity = (t<200? 1:0) * (800 + random*400) maybe. At high alt still. Use time.
- plume visible if t<burn and maybe after? zero after burn. Set visible = t < burn. At t=200 off.
- smoke spawn if t < maybe 30? Actually rocket clears quickly. At speed 10, t 0-10 real 1s. Need lots. Use spawn based on sim time. At t<20 and alt<500. But at speed 10, 20s sim in 2s real, 500 particles. Good. Also initial steam before liftoff? At t=0. Could prewarm? On load rocket on pad, no plume? Maybe show venting steam. We can spawn ambient steam at t=0? But step not called until render. Could initialize some particles. Maybe not necessary. At liftoff, spawn.
- Contrail update from trail. At t=0 trail empty. After step.
- Sky altitude uniform = alt. Stars opacity.
- Fog density update.
- Earth visible.
- Camera update.
- Overlay update every frame.

Need render loop:
const clock = new THREE.Clock();
let firstFrame = true;
renderer.setAnimationLoop(() => {
 const dt = Math.min(clock.getDelta(), 1/30); // but spec render loop calls step(min(delta,1/30)*speed). Use raw delta? getDelta returns. const delta = clock.getDelta(); const stepDt = Math.min(delta,1/30)*currentSpeed; if !paused __rocket.step(stepDt). But currentSpeed from state? Use getSpeed function. If paused no step.
 updateVisuals(delta, stepDt?) Use real delta for camera smoothing, but if paused maybe still camera? Use delta.
 composer.render();
 if firstFrame { __ready=true; firstFrame=false; }
});
Need if paused, no step, but visuals maybe flicker? Could freeze? Use simTime for flicker. Use t. Smoke update only if !paused with dtSim = Math.min(delta,1/30)*speed. If paused no update. Camera still smooth maybe. Fine.
Need first frame after render set ready. Good.

Need resize: camera aspect, renderer size, composer size, bloom resolution maybe. Use window.innerWidth/Height. Also pixel ratio min(devicePixelRatio,2). On resize update.

Need renderer append to body. body margin 0, overflow hidden via style. No other HTML. Create canvas. Set style.

Need imports:
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
Maybe import { OutputPass } from 'three/addons/postprocessing/OutputPass.js'; For tone mapping? EffectComposer with renderer toneMapping? RenderPass renders to target; OutputPass applies tone mapping/color space. If using OutputPass, renderer.toneMapping = ACESFilmicToneMapping; OutputPass handles. Need import. Without OutputPass, composer output may be linear? In newer three, EffectComposer render targets are linear, final pass to screen may not apply tone mapping. Use OutputPass. Import from 'three/addons/postprocessing/OutputPass.js'. Set renderer.toneMapping = ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0. OutputPass will apply. Good.
Need maybe SMAA? no.

Need custom shader materials compile. Be careful GLSL.

Sky shader:
vertex:
varying vec3 vWorldPosition;
void main() {
 vec4 worldPosition = modelMatrix * vec4(position,1.0);
 vWorldPosition = worldPosition.xyz;
 gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
}
fragment:
uniform float uAltitude;
uniform vec3 uSunDirection;
varying vec3 vWorldPosition;
void main() {
 vec3 dir = normalize(vWorldPosition - cameraPosition);
 float h = clamp(dir.y, -1.0, 1.0);
 float horizon = pow(1.0 - max(h,0.0), 4.0); // near horizon
 vec3 zenith = vec3(0.12,0.35,0.75);
 vec3 horizonCol = vec3(0.72,0.82,0.90);
 vec3 col = mix(zenith, horizonCol, horizon);
 // sun glow
 float sun = max(dot(dir, normalize(uSunDirection)),0.0);
 col += vec3(1.0,0.85,0.6) * pow(sun, 64.0) * 0.8;
 col += vec3(1.0,0.9,0.7) * pow(sun, 8.0) * 0.15;
 // high altitude fade to black
 float space = smoothstep(60000.0, 120000.0, uAltitude);
 col = mix(col, vec3(0.0), space);
 // maybe below horizon dark blue
 if (h < 0.0) col = mix(col, vec3(0.05,0.12,0.2), clamp(-h*3.0,0.0,1.0));
 gl_FragColor = vec4(col,1.0);
}
Need tone mapping? ShaderMaterial not tone mapped by default? ShaderMaterial toneMapped true? It may apply. Fine.
Sky sphere radius 5e6, but camera far 1e8. Position at camera? If sphere centered origin, at altitude 160km, direction from camera to sphere not exactly view? Fine. But if camera moves x maybe. Rocket x maybe few km. negligible. Could set sky.position.copy(camera.position) each frame to keep centered, but then world position relative? If sphere follows camera, vWorldPosition - cameraPosition gives direction. Good. Set sky.position.copy(camera.position). Stars also follow camera? Stars sphere centered camera to avoid parallax. Set stars.position.copy(camera.position). Earth stays.

Earth sphere: SphereGeometry(R, 64, 32) at (0,-R,0). Material MeshStandardMaterial color 0x2b5f8a, roughness 1, metalness 0. But directional light from sun. At high alt, Earth lit. Add maybe a canvas texture? Could create procedural Earth texture with blue ocean and green/brown land using canvas noise. But mapping sphere. Could be nice. Create 1024x512 canvas: fill blue, draw random green/brown blobs, white poles. Use CanvasTexture. But no external. Apply to sphere. Need not too heavy. Use MeshStandardMaterial map. At local ground plane covers. At high alt, Earth shows. Good.
But Earth sphere radius 6.371e6 with 64 segments; texture. Need texture colorSpace SRGB. Fine.
Atmosphere limb: Add sphere radius R+50000? Actually atmosphere glow. Could add a slightly larger sphere with ShaderMaterial additive, BackSide? Might be complex. Sky shader at high alt black; Earth limb maybe. Could add a ring? Not necessary.

Ground plane: PlaneGeometry(6000,6000) rotated -PI/2 at y=0, material map groundTexture repeat 40. But if ocean plane at y=0.05 covers z<0. Need ground extends. Use 8000. Position z=1000? Let's set ground plane 8000x8000 at (0,0,1000) so z from -3000 to 5000. Ocean plane 30000x30000 at (0,0.05,-15000) extends z -30000 to 0. Overlap -3000 to 0, ocean above. Coast at z=0. Camera at z=110 looking -z sees ocean beyond pad. Good.
Roads: dark planes on ground around pad, e.g. BoxGeometry(8,0.1,300) at x=80, z=100; another. Use MeshStandardMaterial dark gray. Buildings low boxes at various positions. Use simple.
Vegetation: InstancedMesh 500 bushes within radius 1500, exclude pad area and ocean z<0. Use random. Matrix scale. Material green. Maybe use two instanced meshes with different colors. Need shadows? castShadow true maybe expensive. 500 okay. Use low poly.
Lightning masts: create lattice function. Need helper createLatticeMast(height, radius, segments). Use cylinders between points. Could use LineSegments for lattice? Lines don't cast shadows but visible. Use cylinders for main legs and cross braces. Many meshes. Could use InstancedMesh? Simpler create group with cylinders. 3 masts * maybe 100 cylinders = 300 meshes. Fine.
Tower: lattice with 4 legs, cross braces every 8m. Use cylinders radius 0.15. Add platforms boxes. Umbilical arm.
Need helper cylinderBetween(a,b,r,mat): create CylinderGeometry(r,r,length,6), position midpoint, quaternion setFromUnitVectors(Y, dir). Add to group. Use for lattice. Many geometries; okay.
Could use LineSegments for lattice to reduce. But "lattice" visible. Cylinders better.

Need rocket materials:
white = MeshStandardMaterial({color:0xf2f2f2, roughness:0.45, metalness:0.05});
dark = MeshStandardMaterial({color:0x222222, roughness:0.6, metalness:0.4});
metal = MeshStandardMaterial({color:0x555555, roughness:0.35, metalness:0.8});
nozzle = MeshStandardMaterial({color:0x333333, roughness:0.3, metalness:0.9, side:DoubleSide});
Body cylinder with map rocketTexture? If map includes white background and markings, material map. But cylinder UV wraps entire texture. Draw flag/lettering at u=0.25? It will appear once around. Good. Need texture repeat? no. Use map. But top/bottom caps? Cylinder open? Use closed. Texture on caps weird. Fine. Could use separate body material white and add marking planes. Simpler and more controlled. Use white body, add flag plane and lettering plane. Need canvas texture with transparent background. Create markingTexture 512x256: draw US flag at left, text "FALCON 9" and "SPACEX". Use MeshBasicMaterial? Better MeshStandardMaterial transparent map, roughness. Plane at z=1.86, y=45, rotation y=0 (faces +z). Another at z=-1.86 rotation y=PI. Also maybe x sides. Add.
Need flag drawn: canvas 512x256 transparent. Draw rectangle flag 120x70 at (20,20) with stripes and blue canton, stars. Text white? On white body, lettering dark. Use black/dark gray. "FALCON 9" bold 48px, "SPACEX" 28px. Since canvas transparent, material transparent. Plane size 2.8 x 1.4? Actually flag+text. Place y=45. Good.
Need "visible interstage and darker band": dark cylinder at y=58-62. Add black band at y=30 maybe. Add raceway? Not necessary.
Engine section with nozzles: 9 nozzles. Nozzle geometry maybe CylinderGeometry(0.12,0.32,1.4,12,1,true) open ended. Position y=0.7? If base at 0, nozzle bottom at 0, top 1.4. Place y=0.7. Around radius 1.0. Central. Add. Engine section cylinder y=4? Let's define:
- nozzles bottom y=0, height 1.6, center 0.8.
- engine bay cylinder radius 1.65 height 4.5 center y=3.85 (1.6 to 6.1) dark.
- body cylinder radius 1.85 height 50 center y=31.1 (6.1 to 56.1) white.
- interstage cylinder radius 1.86 height 4 center y=58.1 (56.1 to 60.1) dark.
- upper stage cylinder radius 1.85 height 5 center y=62.6 (60.1 to 65.1) white.
- fairing: cylinder radius 1.85 height 2 center 66.1? plus cone height 4 center 69? Total 70. Let's do fairing cylinder 1.85 height 2.5 center 66.35 (65.1-67.6), cone radius 1.85 height 2.4 center 68.8 (67.6-70). ConeGeometry(1.85,2.4,32) at y=68.8. Good.
Total 70.
Add grid fins? no.
Rocket group origin at base. Position y=2+alt. Good.

Plume group at y=0? Nozzles bottom at 0. Plume from y=0 downward. Add to rocket group. Geometry cylinder top radius 0.8 bottom 2.5 height 1, translate y=-0.5 so top at 0 bottom -1. Scale. Inner core radius 0.4 bottom 1.0. Use ShaderMaterial additive. Need shader with uv. CylinderGeometry uv.y from 0 bottom to 1 top? Actually side UV v 0 at bottom? We can use vUv.y. We want alpha stronger near top (nozzle) and fade at bottom. Use alpha = smoothstep(0.0,0.2,vUv.y) * (1.0 - vUv.y?) Hmm. Let's define geometry translated top at 0, bottom -1. UV v maybe 0 at bottom, 1 at top. We want bright at top (v=1) fading to bottom (v=0). alpha = pow(vUv.y, 1.5) maybe. Color mix orange at bottom to white at top. Use vUv.y. Add flicker uniform. Fragment:
float y = vUv.y;
vec3 col = mix(vec3(1.0,0.35,0.05), vec3(1.0,0.95,0.75), smoothstep(0.0,0.8,y));
float alpha = smoothstep(0.0,0.15,y) * (0.6 + 0.4*sin(...)) * uIntensity;
gl_FragColor = vec4(col*2.0, alpha*0.8);
Additive blending. Need depthWrite false, transparent true, side DoubleSide. ToneMapped false? ShaderMaterial toneMapped default true? Set toneMapped false maybe. Bloom picks bright.
Mach diamonds: create 5 sprites with diamond texture along local y -0.2 to -0.8, scale. Use additive. But group scale will scale. Could add small octahedron meshes with MeshBasicMaterial color white, transparent. Maybe visible. Use 5 small spheres? "welcome". Add 5 flattened octahedrons along plume, material additive. They will scale with group. Good.
Plume light: PointLight(0xffaa55, 0, 400, 2). Add to rocket group at y=-2. Update intensity. At high alt distance maybe 500. It lights rocket? Point light at base, yes.
Need flicker using t and random. Use Math.sin(t*40)+... deterministic.

Smoke particles:
Create soft particle texture via canvas 128 radial gradient white center transparent. Use for PointsMaterial? Custom shader with map? Use ShaderMaterial with uniform uTexture, attributes size, alpha, color? Let's implement.

Geometry with maxParticles=600. Attributes position (3), size (1), alpha (1), color (3). Shader:
attribute float size; attribute float alpha; attribute vec3 color; varying float vAlpha; varying vec3 vColor;
void main(){ vAlpha=alpha; vColor=color; vec4 mvPosition=modelViewMatrix*vec4(position,1.0); gl_PointSize = size * (300.0 / -mvPosition.z); gl_Position=projectionMatrix*mvPosition; }
But size in world units? gl_PointSize = size * (scale / -mvPosition.z). Need size world. Use 600? At distance 100, size 20 -> 20*300/100=60px. Good. At high alt camera close, smoke far below maybe. Fine.
Fragment:
uniform sampler2D uTexture; varying...
void main(){ vec4 tex = texture2D(uTexture, gl_PointCoord); gl_FragColor = vec4(vColor, tex.a * vAlpha); }
Need transparent, depthWrite false, blending Normal. For smoke white. Could use two systems with different colors. One system enough with color attribute. Set color white/gray. Use alpha.
Need update attributes each frame. Positions array. For inactive particles set alpha 0 and position far? Use alpha 0. Draw all. Spawn find inactive. Use arrays of objects? For performance, maintain particle data arrays. Simpler array of objects length max, each {active,pos:Vector3,vel:Vector3,age,life,size0,color}. Update loop. 600 fine.
Spawn accumulator. spawnRate maybe 120 per sim second? At t<15. At speed 10, 1200/s real? Too many. Use rate 60/s sim. Over 20s 1200 > max. But life 8s, active ~480. Good. At x30, sim 30s per real sec, spawn 1800/s, max. Fine. Use accumulator += dtSim * rate; while >1 spawn. Rate depends t: if t<5 80, t<20 40, else 0. Also if alt<300. At t=0 maybe prewarm 100 particles? Could call spawn initial with random ages? Maybe not.
Particle update: age += dt; if age>life deactivate. pos += vel*dt; vel.y += 2.5*dt (rise); vel.x *= (1-0.5*dt); vel.z *=...; size = size0*(0.5+age/life*1.5). alpha = sin(pi*age/life)*0.55. Color maybe white. At spawn pos: x = (Math.random()<0.5?-1:1)*(4+Math.random()*6), y=2+Math.random()*3, z=(Math.random()-0.5)*20. But flame trench along z, exhaust exits sideways x. Velocity x outward 8-25, y 1-5, z random -5..5. As they roll, y velocity increases. Good. Some spawn at center? Add.
Need smoke visible at pad. At t=0 before liftoff maybe no. Could add ambient steam from rocket? Not necessary.

Contrail:
Create BufferGeometry maxTrail=20000 positions Float32Array. Line with LineBasicMaterial color 0xffffff transparent opacity 0.55, depthWrite false, fog false? At high alt fog false. Points with PointsMaterial map soft, size 10, transparent opacity 0.35, depthWrite false, sizeAttenuation true, color white. But PointsMaterial size world? sizeAttenuation true size in world? It uses scale. Fine. Update positions from trail. Need if trail length > max, maybe use last max. Set drawRange. For line, geometry.setDrawRange(0,count). For points same. Need positions attribute needsUpdate. Use same geometry? Line and Points can share geometry? Yes, but drawRange. Use one geometry with position attribute. Add both. But PointsMaterial map. Good. Need line maybe not visible at distance? Fine.
Trail points world y includes pad. At high alt. Contrail drifts slowly: Could offset x/z based on age? Trail points stored fixed. "drifts slowly" maybe not necessary. Could add slight wind offset in rendering based on index? But trail array fixed. We can render with a small sinusoidal offset? Maybe not. Could update trail points? Spec trail array world points; should not mutate? It says trail array of world points. Could add drift in visual only. Simpler no.

Stars:
Create positions random on sphere radius 4e6. Use PointsMaterial size 2.0, sizeAttenuation false, transparent, opacity 0, depthWrite false, fog false, color white. Maybe vertex colors for varied. Use BufferGeometry with color attribute and PointsMaterial vertexColors true. Set opacity. At altitude >70km. Need stars clearly visible above 100. At 100 opacity 1. At 70 0. Use smoothstep. Since sky black at 120, stars visible. Good.
Need maybe star size 2.5. At high DPI. Fine.

Sun: DirectionalLight position (1000,2000,1000) maybe. Need shadows. shadow camera left/right ±200, top/bottom ±200, near 1, far 5000. But rocket ascends, shadow not. Pad shadows. Sun target at 0. Add. Hemisphere light sky/ground. Ambient? Use HemisphereLight(0xbfd8ff,0x4a5a3a,0.6). Directional intensity 3? With ACES. Use 3.0. Physically correct? renderer.useLegacyLights? In newer three, lights physical. Set intensity 3. Maybe.
Need sun visible in sky? Sky shader sun glow. Add a sprite? no.

Need fog: scene.fog = new THREE.FogExp2(0xc8d8e8, 0.00006). But sky material fog false. Ground fog. At high alt update density. Fog color maybe pale blue. At high alt, fog color black? If density low, negligible. Set fog.color maybe lerp to black? Not necessary. But Earth material fog true; at high alt density low. Good.

Need renderer settings:
const renderer = new THREE.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
document.body.style.margin='0'; etc.
Need append canvas. Body no other HTML; we add overlay.

Camera: PerspectiveCamera(55, aspect, 0.1, 1e8). Position initial. Need logarithmicDepthBuffer? WebGLRenderer parameter logarithmicDepthBuffer: true. This can help. But with EffectComposer? Fine. Use. However logarithmic depth with sky? okay. Might cause issues with points? Fine. Could omit. Near 0.1 far 1e8 depth precision poor; logarithmic helps. Use logarithmicDepthBuffer: true. But custom shaders need logdepth? ShaderMaterial may not include logdepth chunks, causing incorrect depth? For sky depthWrite false, smoke depthWrite false, stars false. Earth/ground standard materials handle. Plume depthWrite false. Fine. Use.

Need composer:
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene,camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth,innerHeight), 0.9, 0.5, 0.85);
composer.addPass(bloom);
composer.addPass(new OutputPass());
Need resize composer.setSize, bloom.resolution? setSize handles? UnrealBloomPass setSize. composer.setSize. Good.
Need renderer.setAnimationLoop. Use composer.render().

Potential TS strict issues:
- window as any.
- possibly undefined variables.
- ShaderMaterial uniforms types.
- CanvasRenderingContext2D possibly null; use `const ctx = canvas.getContext('2d')!;`.
- `document.body` exists.
- `THREE.MathUtils.smoothstep`? Use own clamp.
- `InstancedMesh` matrix.
- `BufferAttribute` setUsage.
- `geometry.setAttribute`.
- `material` types.
- `LineBasicMaterial` fog property? yes.
- `PointsMaterial` fog property? yes.
- `MeshStandardMaterial` map.
- `CanvasTexture` colorSpace = THREE.SRGBColorSpace.
- `texture.wrapS = THREE.RepeatWrapping`.
- `texture.anisotropy = renderer.capabilities.getMaxAnisotropy()`.
- `renderer.capabilities` available.
- `THREE.Color` etc.
- `MathUtils.damp`? Use own.
- `performance.now`.

Need create canvas textures before renderer? renderer needed for anisotropy. We can create renderer first then textures. Fine.

Need create scene before textures? We'll structure.

Let's outline code:

import * as THREE...
import EffectComposer...
// constants
const G0=9.81, EARTH_R=6371000, M0=550000, DRY=220000, BURN=200;
// physics state variables
let simTime=0, altitude=0, verticalVel=0, horizontalVel=0, horizontalPos=0, currentPitch=0, netAccel=0;
let viewerSpeed: number | null = null;
let paused=false;
const trail: {x:number;y:number;z:number}[] = [];
const MAX_TRAIL=20000;

function getSpeed(){ return viewerSpeed !== null ? viewerSpeed : (simTime < 10 ? 1 : 10); }
function computePitch(t:number){ if(t<=10) return 0; const u=Math.min(1,(t-10)/140); return 0.5*(u*u*(3-2*u)); }
function resetPhysics(){ simTime=0; altitude=0; verticalVel=0; horizontalVel=0; horizontalPos=0; currentPitch=0; netAccel=...; trail.length=0; viewerSpeed=null; }
function stepPhysics(dt:number){ if(dt<=0){ return; } let remaining=dt; while(remaining>1e-9){ const h=Math.min(0.02,remaining); // update pitch at current simTime? Use t+h? Use current.
 currentPitch=computePitch(simTime);
 const m = simTime < BURN ? M0 + (DRY-M0)*(simTime/BURN) : DRY;
 let thrust=0; if(simTime < BURN){ thrust=Math.min(1.3*M0*G0, 3*m*G0); }
 const g=G0*Math.pow(EARTH_R/(EARTH_R+altitude),2);
 const ax = thrust/m*Math.sin(currentPitch);
 const ay = thrust/m*Math.cos(currentPitch) - g;
 horizontalVel += ax*h;
 verticalVel += ay*h;
 horizontalPos += horizontalVel*h;
 altitude += verticalVel*h;
 if(altitude<0){ altitude=0; if(verticalVel<0) verticalVel=0; }
 simTime += h;
 netAccel=ay;
 remaining -= h;
 }
 // trail point
 trail.push({x:horizontalPos, y:2+altitude, z:0});
 if(trail.length>MAX_TRAIL) trail.shift(); // shift O(n) but okay? Could splice. At 20k maybe. Use if length>MAX then trail.splice(0, trail.length-MAX). But shift each step after max expensive. Use if length>MAX_TRAIL trail.splice(0,1). Fine.
}
But netAccel at final substep. If altitude clamped, ay maybe negative; state acc net vertical acceleration maybe should be 0 if on pad? At t=0 ay positive. Fine.
Need step with dt any; if dt=0, spec one per step call? We return no trail. Could push even dt=0? "trail: array ... one per step() call" implies every call. If step(0), should add. We can restructure: if dt>0 integrate; always push trail. But reset then step(0) adds. Fine. Do:
if(dt>0){...}
trail.push...
But if dt huge, after integration. Good.
Need if paused? step still works when called manually. paused only render loop. Good.

window.__rocket = { reset: resetPhysics, step: stepPhysics, state: () => ({t:simTime, alt:altitude, vel:verticalVel, acc:netAccel, pitch:currentPitch, speed:getSpeed()}), trail, paused? } But paused needs mutable property. If object literal `paused: false`, render loop checks `window.__rocket.paused`. But we also have local paused. Better use object and local getter? Define `const rocketApi = { reset..., step..., state..., trail, paused: false };` Render loop uses rocketApi.paused. No local paused. Good. `window.__rocket = rocketApi;`.
Need reset clears viewer choice and trail same array. `trail.length=0`. Good.
Need state speed. Good.

Buttons:
function setViewerSpeed(v:number){ viewerSpeed=v; update buttons active? }
Keydown: if e.key==='1' set 1 etc. Buttons created with textContent. Add class active? Could update. Need overlay.
Overlay:
const overlay = document.createElement('div'); style fixed top 12 left 12, color white, font monospace, background rgba, padding, pointerEvents none? Buttons need pointer events. Set overlay pointerEvents none, buttons pointerEvents auto. Or overlay pointerEvents auto. Use.
Add title, data div, speed buttons div.
Buttons event.
Update overlay each frame: `T+ ${simTime.toFixed(1)} s  ALT ${(altitude/1000).toFixed(2)} km  VEL ${verticalVel.toFixed(0)} m/s  SPEED x${getSpeed()}`. Also maybe paused.
Need show speed. Good.

Scene setup:
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xc8d8e8, 0.00006);
const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 1e8);
camera.position.set(70,8,110);
const renderer = ...
document.body...
window.__scene=scene; etc.

Lights:
const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a3a, 0.8); scene.add.
const sun = new THREE.DirectionalLight(0xfff2e0, 3.2); sun.position.set(800,1200,600); sun.castShadow=true; shadow map 2048; camera bounds ±250; near 1 far 4000; sun.target.position.set(0,0,0); scene.add(sun.target); scene.add(sun).
Maybe sun position relative? Directional light position defines direction. Good.
Ambient? no.

Sky:
const skyUniforms = { uAltitude:{value:0}, uSunDirection:{value:new THREE.Vector3(800,1200,600).normalize()} };
const skyMat = new THREE.ShaderMaterial({... side:THREE.BackSide, depthWrite:false, depthTest:false? If depthTest false, renders over everything? RenderOrder -2 and depthWrite false, depthTest true? Sky sphere inside, depthTest true, but it's far. If depthTest false and renderOrder -2, it draws first, then others over. Fine. Use depthWrite:false, depthTest:false, side:BackSide, fog:false});
const sky = new THREE.Mesh(new THREE.SphereGeometry(5e6,32,16), skyMat); sky.renderOrder=-2; scene.add(sky).
Need sky follows camera each frame.

Stars:
positions. Use 2000 stars. radius 4e6. random spherical. color attribute maybe. PointsMaterial({size:2.2,sizeAttenuation:false,transparent:true,opacity:0,depthWrite:false,fog:false,vertexColors:true}); stars.renderOrder=-1; scene.add. stars.position copy camera. Need `frustumCulled=false` maybe because sphere huge. Set.
Star colors: white/blue. Use Float32Array.
At altitude update opacity = smoothstep(70000,100000,alt) maybe *0.9. At 100km 0.9. Clearly visible. Could set 1.0.

Earth:
createEarthTexture. SphereGeometry(EARTH_R, 64, 32). MeshStandardMaterial({map:earthTex, roughness:1, metalness:0}); mesh.position.y=-EARTH_R; scene.add. Need receiveShadow? no. At high alt. `earth.material.fog = true` default. But fog density at high alt low. At ground, Earth sphere below ground plane not visible. Fine.
Potential issue: Earth sphere radius huge and camera near 0.1, shadow? no.
Earth texture canvas 1024x512. Fill ocean #1b4f72. Draw random land blobs with green/brown. Use ctx. Need wrap. Add polar white. Use CanvasTexture. colorSpace SRGB. anisotropy.
Maybe Earth sphere will be visible through ground? Ground plane at y=0 covers local, but at horizon, Earth sphere surface curves below. Ocean plane. Fine.

Ground:
createGroundTexture. Canvas 512. Fill #5a6b3a? Add noise. Use repeat 60. PlaneGeometry(8000,8000) rotateX(-PI/2), position (0,0,1000). Material MeshStandardMaterial({map, roughness:1, metalness:0}). receiveShadow true.
Ocean: PlaneGeometry(30000,30000) rotateX(-PI/2), position (0,0.05,-15000). Material MeshStandardMaterial({color:0x1e5f8a, roughness:0.25, metalness:0.1, transparent? no}). Maybe add slight. receiveShadow false. At horizon.
Beach: PlaneGeometry(8000,60) at z=-30? Actually coast at z=0. Add sand strip 8000x40 at z=-20? Ocean starts at 0. Ground extends to -3000 but ocean covers. Add beach at z=-10 y=0.08. Color sand.
Roads: create box planes. Use MeshStandardMaterial dark. Add.
Buildings: loop positions, BoxGeometry random. Use materials. castShadow. Low.
Vegetation: InstancedMesh. Need exclude pad. Use IcosahedronGeometry(1,0). Material green. 600. For each random x,z within 1500, if abs(x)<150 && abs(z)<150 skip, if z<0 skip (ocean). Set matrix position y=0.5 scale. Use dummy Object3D. castShadow maybe true. receiveShadow true. Add.
Maybe add some taller trees? no.

Pad:
const padMat = new MeshStandardMaterial({map: concreteTex, roughness:0.9, metalness:0.0});
const pad = new Mesh(new BoxGeometry(220,2,220), padMat); pad.position.y=1; receiveShadow=true; castShadow=true; scene.add.
Trench: dark box 12x0.2x80 at y=2.05 z=0? If rocket at origin, trench along z. Add. Side walls: boxes 2x2x80 at x=±7 y=2? concrete. Maybe.
Launch tower at x=-16,z=0. Build lattice. Height 85. Use group. Add platforms. Umbilical arm from tower to rocket at y=50: box/cylinder along x from -16 to -2. Use cylinderBetween. Add.
Lightning masts: positions (-90,0,-90), (90,0,-90), (0,0,120) maybe. Height 130. Lattice. Add.
Need masts around pad. Use createLatticeMast(x,z,height,baseRadius). Function adds group. Use cylinders. At top add small sphere? no.
Lattice function:
function addCylinderBetween(group, a, b, radius, material) { const dir = new THREE.Vector3().subVectors(b,a); const len=dir.length(); const geom=new THREE.CylinderGeometry(radius,radius,len,6); const mesh=new THREE.Mesh(geom,material); mesh.position.copy(a).add(b).multiplyScalar(0.5); mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.clone().normalize()); group.add(mesh); }
For tower: 4 legs at corners ±3. For y=0 to height step 8, add vertical segments between levels; cross braces on each face. Use material metal. Add horizontal platforms every 16. Maybe many.
Masts: 3 legs? Use 4 legs tapering? Simple 4 legs at base radius 2, top radius 0.5. For each level, compute radius. Add vertical segments and cross braces. Height 130. Add.
Need performance. Fine.

Rocket:
createRocketTexture? Marking texture.
const rocket = new THREE.Group(); scene.add.
Materials.
Add body etc. castShadow true for meshes. receiveShadow maybe.
Nozzles: loop 9. positions: center (0,0), ring radius 1.0 8. Nozzle geometry open. Add.
Plume group. Add.
Plume light.
Marking planes.
Need rocket group initial position y=2.

Plume shader:
const plumeUniforms = { uTime:{value:0}, uIntensity:{value:1} };
function makePlumeMaterial(inner:boolean) { return new THREE.ShaderMaterial({ uniforms: plumeUniforms? If share, both update. But inner/outer need different? Use same uniforms. vertexShader..., fragmentShader..., transparent:true, depthWrite:false, blending:THREE.AdditiveBlending, side:THREE.DoubleSide, toneMapped:false });}
Need share uniforms object? If same object, both. Fine. But inner maybe different color? Could use uniform uInner. Simpler two materials with same uniforms plus uCore. But update both. Use one material for outer and one for inner with uniform uCore. Need update uTime on both. Could store array.
Vertex: varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}
Fragment:
uniform float uTime; uniform float uIntensity; uniform float uCore;
varying vec2 vUv;
void main(){
 float y=vUv.y;
 float flick=0.85+0.15*sin(uTime*37.0+y*20.0)+0.08*sin(uTime*61.0-y*13.0);
 vec3 hot=vec3(1.0,0.95,0.75);
 vec3 mid=vec3(1.0,0.55,0.12);
 vec3 col=mix(mid,hot,smoothstep(0.1,0.9,y));
 col=mix(col,vec3(1.0),uCore*0.6);
 float alpha=smoothstep(0.0,0.12,y)*(0.55+0.45*y)*flick*uIntensity;
 gl_FragColor=vec4(col*2.2, alpha);
}
Need `toneMapped:false` property in ShaderMaterial parameters? ShaderMaterial has toneMapped boolean. Yes.
Geometry: new CylinderGeometry(0.9,2.8,1,16,1,true); translate(0,-0.5,0). Top radius 0.9 at y=0? CylinderGeometry(radiusTop, radiusBottom,height) centered; after translate -0.5, top at 0, bottom -1. Good. Inner: radiusTop 0.45, radiusBottom 1.2.
Plume group scale. Add outer, inner. Add mach diamonds: for i 0..4, mesh = new Mesh(new OctahedronGeometry(0.35,0), new MeshBasicMaterial({color:0xffffff, transparent:true, opacity:0.8, blending:AdditiveBlending, depthWrite:false, toneMapped:false})); position.y = -0.15 - i*0.15; scale maybe. Add. They will be scaled with group. But group scale x width, y length; diamonds stretched. Fine.
Plume group visible false initially? At t=0 before step maybe should show? On pad at t=0, engines maybe not ignited. Could visible = simTime < BURN && simTime > 0.0? At t=0 no. But user sees pad. On first step, t>0, plume. Good. Set visible false initially.
Plume light intensity 0 initially.

Smoke system:
function createSmokeTexture() canvas 128 radial gradient. Use CanvasTexture.
const MAX_SMOKE=700;
const smokeGeo = new BufferGeometry();
positions Float32Array(MAX*3), sizes, alphas, colors.
Set attributes.
ShaderMaterial with uniforms uTexture. vertex uses size. Need `gl_PointSize = size * (400.0 / max(1.0, -mvPosition.z));` At distance 100, size 20 ->80. Good. But at high alt camera near rocket, smoke far below distance maybe 1000 ->8px. Fine.
Fragment texture2D. Need `gl_FragColor = vec4(vColor, tex.a * vAlpha);` Normal blending. Maybe color values >1? no.
Particles array. Use objects with active, pos, vel, age, life, size, color. Initialize inactive.
Spawn function. Update function.
Need set draw? all points, inactive alpha 0. Positions maybe 0. Fine.
Update attributes each frame. `smokeGeo.attributes.position.needsUpdate = true` etc. TS: `smokeGeo.getAttribute('position') as THREE.BufferAttribute`. Use.
Need spawn based on simTime and altitude. In updateVisuals, if !paused:
const dtSim = Math.min(delta,1/30)*getSpeed(); But if paused false. If speed 30, dtSim up to 1. Use.
smokeAccumulator += dtSim * spawnRate; while >=1 spawn.
But at t=0, simTime maybe 0; no spawn until step. After step t>0. Good.
Particle update with dtSim. If paused, no update. At reset, should clear smoke? Not specified. Could clear on reset? Reset trail only. But visual smoke should reset. We can in resetPhysics also reset smoke? But smoke defined later; reset function defined before? We can have a `resetVisuals` callback. Simpler in render loop detect simTime < previous? Or expose. We can set a flag `needsResetVisuals` in resetPhysics, and updateVisuals checks. But resetPhysics defined before smoke. Use `let resetVisualsFlag=true;` and in reset set true. Then updateVisuals if flag clear smoke. Good. Also camera reset? Maybe.
Need smoke particles at t=0? no.

Contrail geometry:
const MAX_TRAIL=20000; positions Float32Array(MAX_TRAIL*3). geometry setAttribute. line and points. Need update from trail. Since trail array objects. Each frame loop. At 20k okay. Set drawRange. For line material maybe `linewidth:1` ignored. Points material map smokeTexture? Use separate soft texture. size 8, opacity 0.35. But points size world with sizeAttenuation true. At high alt, contrail points size 8m, visible. Good.
Need line and points share geometry. But PointsMaterial map and LineBasicMaterial. Add both. `frustumCulled=false`.
Update positions. If trail length > MAX_TRAIL, use last MAX. But trail already capped. Good.
Need line y? trail points. Fine.

Camera update:
function updateCamera(dt:number){
 const rocketPos = new THREE.Vector3(horizontalPos, 2+altitude+35, 0); // center
 const lowPos = new THREE.Vector3(70, 8, 110);
 const lowTarget = new THREE.Vector3(horizontalPos, 2+altitude+30, 0);
 // chase offset
 const chaseOffset = new THREE.Vector3(55, 28, 75); // above/behind
 // maybe rotate offset with pitch? no.
 const chasePos = new THREE.Vector3(horizontalPos, 2+altitude, 0).add(chaseOffset);
 const blend = smoothstep(40, 120, altitude); // 0 low, 1 chase
 // But at t>10 and alt maybe 100. Use.
 const desiredPos = lowPos.clone().lerp(chasePos, blend);
 const desiredTarget = lowTarget.clone().lerp(rocketPos, blend);
 // smooth? At high speed, direct. Use camera.position.lerp(desiredPos, 1-Math.exp(-dt*4)) but lag. Instead if blend>0.99 copy; else lerp.
 if(blend>0.98){ camera.position.copy(desiredPos); } else { camera.position.lerp(desiredPos, 1-Math.exp(-dt*3)); }
 // target smoothing? Use camera.lookAt(desiredTarget) direct? Smooth target with a vector.
 cameraTarget.lerp(desiredTarget, 1-Math.exp(-dt*5)); if blend>0.98 cameraTarget.copy(desiredTarget); camera.lookAt(cameraTarget);
 // At high alt, maybe look slightly below rocket to show Earth? If camera above, looking at rocket, Earth below. Good.
 // camera up? default.
}
Need initial cameraTarget set. `const cameraTarget = new THREE.Vector3(0,30,0);`
At low, camera at (70,8,110) looking at rocket. Ocean behind. Good.
At high, chase offset (55,28,75) distance ~97. Within 100. Good. Camera above rocket by 28, looking down at center. Earth visible below. Rocket plume below. Good.
But at high alt, rocket pitch tilts, camera not rotate. Fine.
Need near/far. Camera far 1e8. At high alt 160km, Earth sphere radius 6.371e6, distance to horizon ~? visible. Good.

Sky update:
sky.position.copy(camera.position);
stars.position.copy(camera.position);
skyUniforms.uAltitude.value = altitude;
const starOpacity = smoothstep(70000,100000,altitude); stars.material.opacity = starOpacity; // PointsMaterial
// fog density
const fogDensity = 0.00006 * Math.exp(-altitude/15000) + 0.000002;
(scene.fog as THREE.FogExp2).density = fogDensity;
Maybe fog color lerp to black at high alt? `fog.color.setRGB`? Use color lerp. At high alt, fog color pale but density low. Fine.
Sun? no.

Plume update:
const burning = simTime < BURN && simTime > 0.001;
plume.visible = burning;
if(burning){
 const air = Math.exp(-altitude/8000);
 const len = 18 + 90*(1-air); // at ground 18, at 100km 108
 const wid = 2.5 + 7*(1-air);
 plume.scale.set(wid, len, wid);
 plumeUniforms.uTime.value = simTime;
 plumeUniforms.uIntensity.value = 1.0;
 plumeLight.intensity = (simTime< BURN ? 1 : 0) * (1200 + 600*Math.sin(simTime*37)+300*Math.sin(simTime*71)); // physically? PointLight intensity in candela; 1200 maybe. At distance 100, illuminance 0.12. Need stronger? Three.js physically correct lights: intensity in candela, at 10m 12 lux. 1200 at 10m 12. Hmm. Use 5000? Let's set 8000 + flicker. Distance 300. It will light pad. At high alt no. `plumeLight.distance=500`.
} else { plume.visible=false; plumeLight.intensity=0; }
Need plume material uniforms shared. `plumeUniforms.uTime.value = simTime;` Both materials share same uniforms object if constructed with same. Good.
But if using two ShaderMaterials with same uniforms object, update once. Fine.
Need `plume.scale` affects light? Light child not scaled? If light child of plume? Add light to rocket group not plume. Good.

Rocket update:
rocket.position.set(horizontalPos, 2+altitude, 0);
rocket.rotation.z = -currentPitch;
Maybe slight rotation? no.

Contrail update:
function updateContrail(){
 const count = Math.min(trail.length, MAX_TRAIL);
 const posAttr = trailGeo.getAttribute('position') as THREE.BufferAttribute;
 const arr = posAttr.array as Float32Array;
 for(let i=0;i<count;i++){ const p=trail[trail.length-count+i]; arr[i*3]=p.x; arr[i*3+1]=p.y; arr[i*3+2]=p.z; }
 posAttr.needsUpdate=true;
 trailGeo.setDrawRange(0,count);
 trailLine.visible = count>1; trailPoints.visible=count>0;
}
Need if count 0. Good.
Could add drift: no.

Smoke update:
function updateSmoke(dtSim:number){
 if(dtSim>0){
   // spawn
   let rate=0;
   if(simTime < 25 && altitude < 400) rate = simTime<5? 90: 45;
   smokeAccumulator += dtSim*rate;
   while(smokeAccumulator>=1){ smokeAccumulator-=1; spawnSmoke(); }
   // update particles
   for each active: age+=dtSim; if age>life active=false; else { pos.addScaledVector(vel,dtSim); vel.y += 3.0*dtSim; vel.x *= Math.max(0,1-0.6*dtSim); vel.z *= ...; }
 }
 // write attributes always
 ...
}
Need if paused no dtSim, but still write? fine.
Spawn uses Math.random. At t<25. But at speed 30, simTime jumps 1s per frame, rate 45 ->45 particles per frame, max. Fine.
Particle color: white/gray. Use color array. For steam white (0.95), smoke gray (0.7). Random.
Size: 8+random*20. Life 6+random*8. At spawn y=2+random*4. Velocity x outward 10-30, y 1-6, z -8..8. As age, y velocity increases. Size grows.
Need "roll sideways out of flame trench along ground and then rise": initial y low, x outward. Good.
At t=0 maybe no. Could prewarm at reset? Maybe create some ambient steam at pad? Not necessary.

Need update overlay:
speed text. `overlayData.textContent = ...`.
Maybe show paused.

Need event listeners:
window.addEventListener('resize', onResize);
window.addEventListener('keydown', (e)=>{ if(e.key==='1') setViewerSpeed(1); ...});
Buttons.
Need `setViewerSpeed` update button classes. Buttons array.
Need reset button? Not required. Could add? Only three buttons. No reset button. Fine.

Need initial render. `renderer.setAnimationLoop(animate);` animate defined. First frame set ready after composer.render. But composer.render may throw? no.
Need `window.__ready` set after first frame. Use let firstFrame=true.
Need `window.__scene`, etc after creation. Set before loop.

Potential issue: `window.__rocket` object property paused. Render loop uses `rocketApi.paused`. Good.
Need state speed returns getSpeed. At reset viewerSpeed null. Good.
Need reset also reset camera? Could set camera to low. But not required. We can set cameraTarget. In resetPhysics set `resetVisualsFlag=true`. In updateVisuals if flag: clear smoke, camera position low, cameraTarget. But resetPhysics defined before camera? Function hoisting? `let camera` defined later? If reset called after init, camera exists. But function closure can reference variables declared later with let? Yes if called after initialization. But resetPhysics defined before camera declaration; referencing `camera` inside function is okay as long as not called before initialization. But `let camera` in TDZ until declaration; reset not called until after. Fine. But to avoid, use flag only. In updateVisuals handle.
Need reset clears trail same array. Good.

Need `state()` returns speed current. At t<10 speed 1. At t>=10 10. If viewer chose, that. Good.
Need `paused` property mutable. In animate: if(!rocketApi.paused) rocketApi.step(...). Good.
Need render loop calls step(min(delta,1/30)*speed). We compute `const frameDt = Math.min(clockDelta, 1/30); const speed = getSpeed(); if(!rocketApi.paused) rocketApi.step(frameDt*speed);` Note if paused, no step. Good.
Need delta for visuals: use clockDelta maybe capped? For camera smoothing use Math.min(clockDelta,0.1). Smoke use frameDt*speed if not paused. If paused, 0. Good.
Need first frame: clock.getDelta maybe large? first call small. Fine.

Potential issue with `EffectComposer` and `OutputPass` import path. In three r160+, `three/addons/postprocessing/OutputPass.js` exists. Good.
Need `UnrealBloomPass` constructor resolution Vector2. Good.
Need `renderer.outputColorSpace = THREE.SRGBColorSpace;` with OutputPass. Good.
Need `renderer.toneMapping = THREE.ACESFilmicToneMapping;` OutputPass uses renderer toneMapping? It has toneMapping? OutputPass shader uses toneMappingExposure and renderer.toneMapping? In three, OutputPass applies tone mapping and color space based on renderer. Good.
Need `renderer.setClearColor(0x000000,1)`.

Need custom shader `cameraPosition` built-in available in ShaderMaterial? Yes.
Need `modelMatrix` etc.

Need sky sphere follows camera. If sky depthTest false and renderOrder -2, it draws first. But with depthTest false, it will draw over clear. Good. Stars renderOrder -1, depthTest true? Stars at radius 4e6, sky depthWrite false, so stars visible. Earth etc after. Good.
Need stars material depthWrite false, depthTest true. Fine.
Need sky material `fog:false`? ShaderMaterial has fog property? Set `fog:false` in params? ShaderMaterial parameters include fog? Yes Material has fog. But custom shader doesn't use fog. Set fog:false.
Need `toneMapped:false` for sky? If false, colors not tone mapped? But OutputPass tone maps entire. ShaderMaterial toneMapped false means renderer won't apply tone mapping in material, but OutputPass applies to all. Fine. Sky colors maybe. Use toneMapped:false? Not necessary.

Need Earth texture creation. Let's write functions.

createCanvasTexture(size, draw): 
function makeCanvasTexture(w,h,draw): THREE.CanvasTexture { const c=document.createElement('canvas'); c.width=w;c.height=h; const ctx=c.getContext('2d')!; draw(ctx,w,h); const tex=new THREE.CanvasTexture(c); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=renderer.capabilities.getMaxAnisotropy(); return tex; }
But renderer defined before. Good.

Concrete texture:
ctx.fillStyle='#8a8a86'; fillRect. Add noise: for i 0..20000 random gray alpha. Draw lines cracks. Add panel seams. Set wrap repeat.
Ground texture: fill #5b6b3f; noise green/brown. Maybe draw patches. wrap repeat.
Marking texture: transparent. Need `tex.colorSpace = SRGB`. Material transparent. Plane.
Earth texture: fill ocean; draw land blobs. Use random. Need wrap. Could use `ctx.globalAlpha`. Fine.
Smoke texture: radial gradient. Need not colorSpace? For alpha map, colorSpace maybe NoColorSpace. Use CanvasTexture; set colorSpace = THREE.NoColorSpace? `THREE.NoColorSpace` exists. For alpha, no matter. Use default.
Soft particle texture for contrail: radial gradient white.

Need `CanvasTexture` for smoke with transparent background. Draw radial gradient from rgba(255,255,255,1) to 0. Good.

Need create materials after textures.

Let's think about scale and camera. Pad 220m, tower 85m, rocket 70m. Camera at (70,8,110) distance ~130, looking at rocket. FOV 55. Rocket 70m tall at 130m -> angular 30°, fits. Good. Ocean behind at z<0, camera at z=110 looking toward origin/-z, ocean horizon behind rocket. Good.

At liftoff, camera low. Once alt >40 blend to chase. At alt 40, rocket base 42, tower 85, not clear tower yet. Spec once clears tower. Tower height 85, rocket base alt >85. Use blend smoothstep(70,140, altitude). At alt 85 blend ~0.1. At 140 chase. Good. But at t maybe 15s alt? Let's estimate. At t=10, acceleration ~3, v~30, alt~150? Wait initial acceleration 2.94, after 10s v~30, alt~150? Actually 0.5*3*100=150m. That clears tower by 10s. Hmm. At t=10 alt maybe 150. So chase by then. Low camera only first seconds. That's okay. But speed 1 for t<10, so 10 real seconds. Good. At t=10 alt maybe 150. Tower 85. Good. Blend 70-140. At t=10 chase. Fine.
But physics with T/W 1.3, net 2.94 m/s2. At 10s alt 147m. Yes. So rocket clears tower quickly. Camera low for first ~7s. Good.
At t=10 speed becomes 10, so fast.

Need "once rocket clears tower viewer travels with it". Good.

Need chase camera offset within 100m. (55,28,75) length sqrt(3025+784+5625)=97.1. Good. Camera above rocket. At high alt, looking down at rocket, Earth below. But at t=10 alt 150, camera at y=178, looking at rocket center y=185? Wait rocket center = 2+alt+35 =187. Camera y = 2+alt+28 =180, below center! Offset y +28 from base, rocket center +35, so camera slightly below center. Looking slightly up. Earth not visible. Hmm. If offset y=28 from base, camera below rocket center. To be above, offset y should >35, e.g. 55. Distance sqrt(55^2+55^2+75^2)=108 >100. Use (45,50,65) length sqrt(2025+2500+4225)=93.5. Camera above center by 15. Good. At high alt, looking down slightly. Use chaseOffset (45,50,65). Within 100. At liftoff, camera above. Good. But plume below visible? Looking at center, plume below maybe in frame. Fine.
Maybe offset (50,45,60) length 89.4. Use (50,45,60). Camera above center by 10. Good.
At high alt, Earth below in background. Good.

Need low camera target maybe rocket center. Good.

Need camera smoothing. At high speed, direct. At low, lerp. Use blend. At blend>0.98 copy. At blend between, lerp. Could cause lag but okay. At t=10 alt 150 blend 1, direct. Good.

Need sky altitude. At alt 150, still blue. At 70km stars. Good.

Need contrail from trail. At t=10, trail has 10 points (speed 1, 60fps -> 600 points actually because step each frame with dt~1/60, speed 1, so 600 points over 10s). At speed 10, one per frame 0.166s sim. Fine. Trail visible. At high alt, line.

Need "trail emptied (keep same array object)" reset. We do trail.length=0. Good.

Need "state().speed returns current value" yes.

Need "paused: boolean (when true, render loop does not call step())" yes.

Need "window.__rocket = { reset():..., step(dt):..., state():..., trail: array..., paused: boolean }" Our object has methods and paused. Good.

Need "After first frame rendered, set __ready true." yes.

Need no external assets. All canvas/procedural.

Potential TS strict issues with `window.__rocket` assignment: `(window as any).__rocket = rocketApi;` fine.
Need `window.__scene` etc.

Need `renderer.setAnimationLoop(animate);` animate signature `() => void`. Good.
Need `clock.getDelta()`.

Need `THREE.MathUtils.smoothstep`? Use function smoothstep(edge0,edge1,x). Define.
Need `clamp`.

Need `createLatticeMast` uses `THREE.Vector3` etc. Many meshes. Use shared geometries? Could create new each. Fine.

Need shadows: DirectionalLight shadow camera. Rocket castShadow. At high alt no shadow. Pad receive. Buildings cast. Vegetation cast maybe. 600 instanced castShadow true might be heavy but okay. Could set false for vegetation to save. But realism. Use castShadow true? 600 instances one draw. Fine.
Need `renderer.shadowMap.enabled`.

Need `scene.fog` type. `const fog = new THREE.FogExp2(...); scene.fog = fog;` Then update fog.density. Good.

Need Earth material with map. At high alt, directional light. But Earth sphere huge, shadow? no.
Need maybe Earth sphere is inside sky sphere? Sky radius 5e6, Earth radius 6.371e6 centered -R. Camera at y=160k. Distance from origin ~6.531e6 > sky radius 5e6! Wait sky sphere radius 5e6 centered at camera (we set sky.position.copy(camera.position)), so camera inside. Earth sphere extends beyond sky sphere? Sky sphere follows camera, radius 5e6. Earth surface at distance ~6.371e6 from center, but from camera at 160km above, distance to Earth center 6.531e6. The sky sphere radius 5e6 around camera; Earth sphere surface is 6.371e6 from center, distance from camera to nearest Earth surface 160km, which is inside sky sphere (5e6). But Earth sphere extends outside sky sphere? The sky sphere is centered at camera, radius 5e6; Earth sphere is huge, but the visible surface near camera is within 5e6. The sky sphere is BackSide, depthTest false, renders first. Earth renders after, visible. Fine. But stars radius 4e6 centered camera, inside sky sphere, visible. Good. At ground, sky sphere radius 5e6 centered camera, Earth surface below. Fine.
But sky sphere follows camera, so at high alt it always surrounds. Good.
Need far plane 1e8 > sky radius 5e6. Good.

Potential issue: sky sphere with depthTest false and renderOrder -2 will render over clear but before all. Good. But if it follows camera, its geometry world positions update. Fine.

Need stars positions relative to stars group; stars.position copy camera. Good.

Need Earth sphere visible at high alt but sky sphere depthTest false doesn't occlude. Good.

Need fog on Earth at high alt. Density low. At ground, Earth sphere below ground not visible. At horizon, ocean plane. Fine.

Need ocean horizon. Ground plane 8000, ocean 30000. Camera at y=8, horizon distance ~10km. Ocean plane extends 30km. Good. Fog hides edge. Sky horizon pale. Good.

Need roads/buildings around. Place buildings at z>50 maybe. Camera at z=110 looking -z; buildings behind camera? Some around. Fine.

Need lightning masts around pad. Positions maybe (-100,0,-100), (100,0,-100), (0,0,130). Camera at (70,8,110) might be near mast at (0,0,130). Fine. Masts tall. Good.

Need launch tower next to rocket at x=-16. Camera at x=70,z=110 sees tower left. Good.

Need flame trench along z. Exhaust smoke exits x sideways. Good.

Need marking planes orientation. PlaneGeometry(3.0,1.5) at (0,45,1.86) faces +z. Camera at +z sees. Another at z=-1.86 rotation y=PI. Also maybe x sides? Not necessary. At chase camera offset +x,+z, sees +z side. Good. At low camera +z. Good.
Need flag and lettering drawn. Canvas 512x256. Draw flag at (20,30) size 140x80. Text at x=180. Use font "bold 48px Arial" but no external fonts; Arial system. Fine. "FALCON 9" and "SPACEX". Color #222. Transparent. Material transparent, depthWrite false? If depthWrite false, may render through? Use polygonOffset. Set `polygonOffset:true, polygonOffsetFactor:-1`. Plane slightly outside. Good.
Need body white. Marking plane MeshStandardMaterial map transparent, roughness 0.5, metalness 0.0. It will be lit. Good.

Need engine nozzles. Use `CylinderGeometry(0.12,0.32,1.6,12,1,true)` open. Material side DoubleSide. Position y=0.8. Add ring. At base. Good.
Need engine section dark. Add 9 nozzles. Central at (0,0). Ring radius 1.0. Nozzle bottom at 0. Good.

Need plume starts at y=0. Nozzles bottom. Good.

Need smoke spawn at y=2 (pad top). Good.

Need update smoke positions. Use arrays. Let's design particle object:
interface SmokeParticle { active:boolean; pos:THREE.Vector3; vel:THREE.Vector3; age:number; life:number; size:number; color:THREE.Color; }
const smokeParticles: SmokeParticle[] = [];
for i<MAX: {active:false,pos:new Vector3(),vel:new Vector3(),age:0,life:1,size:1,color:new Color()}
Spawn:
const p = smokeParticles.find(p=>!p.active); if(!p) return;
p.active=true; p.age=0; p.life=6+Math.random()*8; p.size=8+Math.random()*18; p.pos.set((Math.random()<0.5?-1:1)*(4+Math.random()*6), 2+Math.random()*3, (Math.random()-0.5)*24); p.vel.set((Math.random()<0.5?-1:1)*(8+Math.random()*22), 1+Math.random()*5, (Math.random()-0.5)*10); p.color.setRGB(0.75+Math.random()*0.2,0.75+...,0.75+...); maybe white.
Update:
for p active:
 p.age += dt;
 if(p.age>=p.life){p.active=false; continue;}
 p.pos.addScaledVector(p.vel, dt);
 p.vel.y += 2.5*dt;
 p.vel.x *= Math.max(0,1-0.8*dt);
 p.vel.z *= ...
 // maybe wind
 p.pos.x += 0.5*dt? no.
Write:
for i: if active { positions...; sizes[i]=p.size*(0.6+1.4*p.age/p.life); alphas[i]=Math.sin(Math.PI*p.age/p.life)*0.55; colors... } else { alphas[i]=0; sizes[i]=0; positions maybe 0; }
Need attributes needsUpdate. Use `smokeGeo.getAttribute('position') as THREE.BufferAttribute`. Good.
Need if dtSim=0 and reset flag, clear. Set all inactive, alphas 0. Then write.

Need `smokeAccumulator` reset on reset. Use flag.

Need contrail update after trail. Good.

Need overlay update maybe every frame. Fine.

Need `window.__ready` after first render. In animate:
composer.render();
if(firstFrame){ (window as any).__ready = true; firstFrame=false; }
Need if composer.render throws? no.

Need `renderer.setAnimationLoop` with delta. Use `const rawDelta = clock.getDelta(); const frameDt = Math.min(rawDelta, 1/30);` But if tab inactive, rawDelta huge, cap. Good. For camera smoothing use Math.min(rawDelta,0.1). For smoke use frameDt*speed. If paused, 0.
Need if paused, still update visuals? plume flicker uses simTime frozen. Smoke no update. Camera maybe. Fine.
Need if reset, simTime 0, plume hidden. Good.

Need "render loop calls step(min(delta, 1/30) * speed) when not paused." We do exactly. Good.

Potential issue: `clock.getDelta()` first call after setAnimationLoop maybe includes time since clock creation. Fine.

Need maybe set `renderer.info.autoReset` no.

Need `THREE.ColorManagement.enabled` default true. Fine.

Need no network. Good.

Let's consider physics realism. At t=0, mass 550k, thrust 7.014e6, weight 5.3955e6, net 1.6185e6, acc 2.943. Good. At t=200, mass 220k, thrust limited 3*m*g0=6.4746e6, weight 2.1582e6, net 4.3164e6, acc 19.62. Pitch 0.5. Vertical acc = T/m cos - g = 3*g0*cos0.5 - g ≈ 29.43*0.8776 -9.7=16.1. Horizontal acc=29.43*0.479=14.1. Velocity maybe. Altitude maybe >100km. Good.
But thrust after burn zero, gravity only. State acc negative. Rocket continues. Camera follows. Sky black. Good.
Need "burn 200s" and "zero after burn". yes.
Need "mass falls linearly from m0 to dry during burn". yes.
Need "thrust limited to 3*m*g0". yes.
Need "pitch 0 at liftoff; after 10s starts to grow, reaching about 0.5 at 150, never decreases." yes.
Need "rocket cannot go below pad." yes.

Need trail one per step call. Our step always pushes, even dt<=0. If dt huge, one point at end. Good.
Need reset trail same array. yes.
Need reset viewer choice. yes.
Need state speed. yes.

Potential issue: state().acc at reset. Set netAccel = (1.3*M0*G0)/M0 - G0 = 0.3*G0 = 2.943. Good.
At step, netAccel updated each substep. If altitude clamped, maybe. Fine.

Need currentPitch at reset 0. Good.

Need `window.__rocket` object `paused` property. In animate use `rocketApi.paused`. Good.
Need maybe expose `__rocket.state` returns speed. Good.

Need create buttons. Use `button.style.pointerEvents='auto'`. Overlay pointerEvents none. Buttons clickable. Good.
Need `document.body.appendChild(overlay)`. Body has canvas and overlay. "page has no other HTML" means no initial HTML; we create. Fine.

Need CSS via style properties. No external.

Need `window.addEventListener('keydown', ...)` with `e.key`. Good.

Need maybe prevent default for keys? not necessary.

Need `setViewerSpeed` update active class. Buttons NodeList. Use array.
Need reset clears viewer choice; update buttons? resetPhysics can call updateSpeedButtons? Function defined later? Could set flag. Simpler in resetPhysics set viewerSpeed=null; and in animate update button classes? Or define `let speedButtons: HTMLButtonElement[] = [];` before reset? We can declare before. But resetPhysics defined before buttons. We can have `let speedButtons: HTMLButtonElement[] = [];` at top. resetPhysics loops if length. Good. Or just not update active until next set. But reset should clear choice; active class maybe stale. We can update in animate? Not necessary. Let's implement `function updateSpeedButtons(){ speedButtons.forEach(b=>b.classList.toggle('active', Number(b.dataset.speed)===viewerSpeed)); }` But viewerSpeed null. Need speedButtons declared before. Fine.
But `viewerSpeed` is number|null. Button dataset. Good.

Need create overlay after renderer? Could before. Fine.

Need `speedButtons` declared near physics. Good.

Need resetPhysics call updateSpeedButtons? Function declaration hoisted. speedButtons initialized [] before. Good.

Need resetVisualsFlag. Declare `let resetVisualsFlag = false;` near physics. reset sets true. updateVisuals checks.

Need clear smoke function defined later; updateVisuals can call. Good.

Need maybe reset camera. In updateVisuals if resetVisualsFlag: clearSmoke(); camera.position.set(70,8,110); cameraTarget.set(0,30,0); resetVisualsFlag=false. But camera declared later; updateVisuals called after init. Fine. However resetPhysics could be called before camera init? Not by user until after. Fine. But function references camera variable declared later with const? If `const camera` declared later, resetPhysics closure referencing camera would be TDZ if called before. Not. But updateVisuals references camera. Fine.
Maybe avoid camera in resetPhysics.

Need `resetVisualsFlag` set true initially? On first frame, maybe clear smoke (empty). Set false initially. Fine.

Need create scene etc. Order:
1 imports, constants, physics variables/functions, rocketApi, window.__rocket.
2 renderer, scene, camera, composer, lights, textures, world, rocket, smoke, contrail, stars, sky, overlay, events, animate.
But resetPhysics references speedButtons declared before. Good.
Need `window.__rocket` set before scene? Could set after. Tests may access after load. Fine.
Need `window.__scene` etc set after creation. Good.

Potential issue: `rocketApi` object literal with `paused: false` and methods. `trail` array. Good.
Need `state` method uses `getSpeed` which uses viewerSpeed. Good.
Need `step` method uses `stepPhysics`. Good.

Let's write code carefully.

Detailed code:

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
...
const G0=9.81; ...
let simTime=0; ...
const trail: {x:number;y:number;z:number}[] = [];
const MAX_TRAIL=20000;
let viewerSpeed: number | null = null;
let resetVisualsFlag = false;
const speedButtons: HTMLButtonElement[] = [];
function clamp...
function smoothstep...
function getSpeed...
function computePitch...
function resetPhysics(){...; trail.length=0; viewerSpeed=null; resetVisualsFlag=true; updateSpeedButtons();}
function stepPhysics(dt:number){ if(dt>0){...} trail.push(...); if(trail.length>MAX_TRAIL) trail.splice(0, trail.length-MAX_TRAIL);}
const rocketApi = { reset: resetPhysics, step: stepPhysics, state: () => ({...}), trail, paused: false };
(window as any).__rocket = rocketApi;
```
Need updateSpeedButtons function declaration later? Function declarations hoisted. It references speedButtons. Fine. But if resetPhysics called before speedButtons initialized? speedButtons const initialized before? We declare speedButtons before reset? Yes. Put `const speedButtons: HTMLButtonElement[] = [];` before functions. Good.
`updateSpeedButtons` function declaration can be later. Fine.

Physics step:
```
function stepPhysics(dt: number) {
  if (dt > 0) {
    let remaining = dt;
    while (remaining > 1e-9) {
      const h = Math.min(0.02, remaining);
      currentPitch = computePitch(simTime);
      const m = simTime < BURN ? M0 + (DRY - M0) * (simTime / BURN) : DRY;
      let thrust = 0;
      if (simTime < BURN) thrust = Math.min(1.3 * M0 * G0, 3 * m * G0);
      const g = G0 * Math.pow(EARTH_R / (EARTH_R + altitude), 2);
      const ax = (thrust / m) * Math.sin(currentPitch);
      const ay = (thrust / m) * Math.cos(currentPitch) - g;
      horizontalVel += ax * h;
      verticalVel += ay * h;
      horizontalPos += horizontalVel * h;
      altitude += verticalVel * h;
      if (altitude < 0) { altitude = 0; if (verticalVel < 0) verticalVel = 0; }
      simTime += h;
      netAccel = ay;
      remaining -= h;
    }
  }
  trail.push({ x: horizontalPos, y: 2 + altitude, z: 0 });
  if (trail.length > MAX_TRAIL) trail.splice(0, trail.length - MAX_TRAIL);
}
```
If dt huge, while. Good.
But if dt=0, currentPitch not updated; fine.
Need state speed. Good.

Renderer:
```
const renderer = new THREE.WebGLRenderer({antialias:true, powerPreference:'high-performance', logarithmicDepthBuffer:true});
...
```
Log depth with EffectComposer? Should be okay. But `logarithmicDepthBuffer` with custom ShaderMaterial not including logdepth may cause depth issues for sky/smoke. They have depthWrite false, depthTest maybe. Sky depthTest false. Smoke depthTest true but depthWrite false; if depth buffer logarithmic, smoke gl_Position doesn't write log depth? For transparent particles, depthTest against standard materials. The particle shader doesn't include logdepth, so its depth is non-log, may fail depth test incorrectly. Could set smoke depthTest false? Then smoke draws over everything, maybe okay but could overlay rocket. Better not use logarithmicDepthBuffer to avoid custom shader issues. Near 0.1 far 1e8 without log may have z-fighting at distance. But most objects near. Earth sphere far. Could set near 1, far 1e8. Depth precision at 160km maybe okay? 24-bit. Use near 0.5. No log. Simpler. Remove logarithmic. Use near 0.5, far 1e8. At pad, near 0.5 fine. At high alt, Earth. Good. No z-fighting major. Use.
Renderer antialias true.

Scene fog. Camera.

Composer after scene? Need renderer. Create composer after camera. Fine.

Textures need renderer. Good.

Let's write world creation functions.

`function makeCanvasTexture(w:number,h:number,draw:(ctx:CanvasRenderingContext2D,w:number,h:number)=>void): THREE.CanvasTexture { ... }`
Need `renderer.capabilities.getMaxAnisotropy()`.
Set `tex.wrapS = tex.wrapT = THREE.RepeatWrapping` only for ground/concrete? For marking no. Function optional. Could set after.

Concrete:
```
const concreteTex = makeCanvasTexture(512,512,(ctx,w,h)=>{
 ctx.fillStyle='#8b8b86'; ctx.fillRect(0,0,w,h);
 for(let i=0;i<18000;i++){ const v=Math.random()*60+100; ctx.fillStyle=`rgba(${v},${v},${v},${Math.random()*0.25})`; ctx.fillRect(Math.random()*w,Math.random()*h,1+Math.random()*3,1+Math.random()*3);}
 ctx.strokeStyle='rgba(40,40,40,0.25)'; ctx.lineWidth=2;
 for(let i=0;i<8;i++){ ctx.beginPath(); let x=Math.random()*w,y=Math.random()*h; ctx.moveTo(x,y); for(let j=0;j<5;j++){x+=...;y+=...;ctx.lineTo(x,y);} ctx.stroke();}
 ctx.strokeStyle='rgba(30,30,30,0.35)'; ctx.lineWidth=3; ctx.strokeRect(0,0,w,h); // seams?
});
concreteTex.wrapS=...; repeat.set(8,8);
```
Need pad BoxGeometry UV maps each face; repeat 8. Fine.

Ground:
```
const groundTex = makeCanvasTexture(512,512,...); wrap repeat; repeat.set(60,60);
```
But plane 8000, repeat 60 -> 133m per tile. Fine.

Earth:
```
const earthTex = makeCanvasTexture(1024,512,...); earthTex.wrapS=RepeatWrapping; // no repeat
```
Draw ocean, land blobs. Use `ctx.fillStyle='#1b4f72'`. For i 0..80: x,y, radius, color green/brown, globalAlpha. Add white poles. Good.

Marking:
```
const markingTex = makeCanvasTexture(512,256,(ctx,w,h)=>{
 ctx.clearRect(0,0,w,h);
 // flag
 const fx=20,fy=30,fw=150,fh=84;
 ctx.fillStyle='#f5f5f5'; ctx.fillRect(fx,fy,fw,fh);
 ctx.fillStyle='#b22234'; for(let i=0;i<7;i++){ ctx.fillRect(fx,fy+i*(fh/7)*2? ...)}
```
Need stripes 13. Simpler: white background, red stripes 7. `for(let i=0;i<13;i+=2){ ctx.fillStyle='#b22234'; ctx.fillRect(fx, fy + i*fh/13, fw, fh/13); }` Blue canton 60x45. Stars small white dots. Then text.
Text color #1a1a1a. `ctx.font='bold 52px Arial'; ctx.fillText('FALCON 9', 190, 100);` `ctx.font='bold 30px Arial'; ctx.fillText('SPACEX', 190, 145);` Maybe "FALCON 9" width > 300. Canvas 512. Good.
Need texture transparent. `tex.colorSpace = SRGB`.
Material transparent.

Smoke texture:
```
const smokeTex = makeCanvasTexture(128,128,(ctx,w,h)=>{ const g=ctx.createRadialGradient(w/2,h/2,0,w/2,h/2,w/2); g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(0.4,'rgba(255,255,255,0.7)'); g.addColorStop(1,'rgba(255,255,255,0)'); ctx.fillStyle=g; ctx.fillRect(0,0,w,h);});
```
No colorSpace? Set `smokeTex.colorSpace = THREE.NoColorSpace;` maybe. `THREE.NoColorSpace` exists in recent. To avoid TS if not? It exists. Could omit. CanvasTexture default NoColorSpace? Actually default NoColorSpace. Fine.
Contrail texture similar.

Materials:
```
const whiteMat = new THREE.MeshStandardMaterial({color:0xf4f4f4, roughness:0.42, metalness:0.05});
...
```
Need `flatShading`? no.

World:
Ground plane:
```
const groundMat = new THREE.MeshStandardMaterial({map:groundTex, roughness:1, metalness:0});
const ground = new THREE.Mesh(new THREE.PlaneGeometry(8000,8000), groundMat);
ground.rotation.x = -Math.PI/2; ground.position.set(0,0,1000); ground.receiveShadow=true; scene.add(ground);
```
Ocean:
```
const oceanMat = new THREE.MeshStandardMaterial({color:0x1d5f8a, roughness:0.28, metalness:0.15});
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(30000,30000), oceanMat); ocean.rotation.x=-PI/2; ocean.position.set(0,0.06,-15000); scene.add(ocean);
```
Beach:
```
const beach = new THREE.Mesh(new THREE.PlaneGeometry(8000,60), new MeshStandardMaterial({color:0xc2b280, roughness:1})); beach.rotation.x=-PI/2; beach.position.set(0,0.08,-30); scene.add.
```
Roads:
```
const roadMat = new THREE.MeshStandardMaterial({color:0x2b2b2b, roughness:0.9});
function addRoad(x,z,w,d,rot=0){ const m=new Mesh(new BoxGeometry(w,0.12,d), roadMat); m.position.set(x,0.1,z); m.rotation.y=rot; m.receiveShadow=true; scene.add(m);}
addRoad(90,100,10,400); addRoad(-90,100,10,400); addRoad(0,180,300,10);
```
Buildings:
```
const buildingMats=[...];
for(let i=0;i<18;i++){ const x=(Math.random()-0.5)*600; const z=100+Math.random()*500; if(Math.abs(x)<120 && z<250) continue; const w=10+Math.random()*25, d=10+Math.random()*25, h=4+Math.random()*10; const b=new Mesh(new BoxGeometry(w,h,d), mat); b.position.set(x,h/2,z); b.castShadow=true; b.receiveShadow=true; scene.add(b);}
```
Need not too many.

Vegetation:
```
const bushGeo = new THREE.IcosahedronGeometry(1,0);
const bushMat = new THREE.MeshStandardMaterial({color:0x3f5a2a, roughness:1, flatShading:true});
const bushCount=700; const bushes=new THREE.InstancedMesh(bushGeo,bushMat,bushCount); bushes.castShadow=true; bushes.receiveShadow=true;
const dummy=new THREE.Object3D(); let idx=0; let attempts=0;
while(idx<bushCount && attempts<bushCount*10){ attempts++; const x=(Math.random()-0.5)*3000; const z=(Math.random()-0.5)*3000+1000; if(z<20) continue; if(Math.abs(x)<140 && Math.abs(z)<140) continue; const s=0.8+Math.random()*2.5; dummy.position.set(x,s*0.4,z); dummy.scale.set(s,s*0.6,s); dummy.rotation.y=Math.random()*Math.PI; dummy.updateMatrix(); bushes.setMatrixAt(idx++,dummy.matrix);}
bushes.count=idx; scene.add(bushes);
```
Need `bushes.instanceMatrix.needsUpdate=true` maybe after set. Set.
Maybe add second color? no.

Pad:
```
const padMat = new THREE.MeshStandardMaterial({map:concreteTex, roughness:0.95, metalness:0});
const pad = new THREE.Mesh(new THREE.BoxGeometry(220,2,220), padMat); pad.position.y=1; pad.castShadow=true; pad.receiveShadow=true; scene.add(pad);
```
Trench:
```
const trenchMat = new THREE.MeshStandardMaterial({color:0x151515, roughness:1});
const trench = new THREE.Mesh(new THREE.BoxGeometry(14,0.3,90), trenchMat); trench.position.set(0,2.05,0); scene.add(trench);
const wallMat = new THREE.MeshStandardMaterial({map:concreteTex, roughness:0.9});
for(const sx of [-1,1]){ const wall=new Mesh(new BoxGeometry(3,3,90), wallMat); wall.position.set(sx*8.5,3.5,0); wall.castShadow=true; wall.receiveShadow=true; scene.add(wall);}
```
But trench box at y=2.05 top 2.2, above pad. It will look like dark strip. Good.
Maybe flame trench opening should be lower. Fine.

Launch tower:
```
const metalMat = new THREE.MeshStandardMaterial({color:0x5a5a5a, roughness:0.45, metalness:0.7});
function addCylinderBetween(parent: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3, radius: number, mat: THREE.Material) { ... }
function buildTower(x:number,z:number,height:number,baseHalf:number){
 const g=new THREE.Group(); g.position.set(x,2,z); scene.add(g);
 const levels=Math.floor(height/8);
 const corners=[new Vector3(-baseHalf,0,-baseHalf),...];
 // vertical segments per level
 for(let l=0;l<levels;l++){ const y0=l*8, y1=(l+1)*8; for each corner addCylinderBetween(g, new Vector3(c.x,y0,c.z), new Vector3(c.x,y1,c.z),0.18,metalMat); }
 // cross braces each level on 4 faces
 for(let l=0;l<levels;l++){ const y0=l*8+1, y1=(l+1)*8-1; for each face pair add diagonal; }
 // platforms every 16
 for(let y=16;y<height;y+=16){ const plat=new Mesh(new BoxGeometry(baseHalf*2+2,0.4,baseHalf*2+2), metalMat); plat.position.y=y; g.add(plat);}
 return g;
}
```
Need baseHalf maybe 3.5. Height 85. Levels 10. 4 legs *10 + braces 4*10*2? 80. Fine.
But `addCylinderBetween` uses new geometry each. 100 meshes. Fine.
Tower at x=-16,z=0. Add umbilical arm:
```
const arm = new Mesh(new BoxGeometry(14,1.2,1.2), metalMat); arm.position.set(-9,50,0); scene.add(arm); // from x=-16 to -2
```
Maybe cylinderBetween from (-16,50,0) to (-2,50,0). Use.
Add tower top? no.

Lightning masts:
```
function buildMast(x,z,height,baseRadius){
 const g=new THREE.Group(); g.position.set(x,0,z); scene.add(g);
 const levels=Math.floor(height/10);
 for(let l=0;l<levels;l++){ const y0=l*10, y1=(l+1)*10; const r0=baseRadius*(1-l/levels*0.8); const r1=baseRadius*(1-(l+1)/levels*0.8); for(let i=0;i<4;i++){ const a0=i*Math.PI/2+Math.PI/4; const a1=((i+1)%4)*Math.PI/2+Math.PI/4; // vertical legs at corners? Use 3 legs? 
 }}
```
Simpler: 3 legs at angles 0,120,240. At each level radius tapers. Add vertical segments between levels for each leg. Add cross braces between legs at each level. Use 3 legs.
```
const legs=3;
for l: for i: angle=i*2PI/3; p0=(cos*r0,y0,sin*r0); p1=(cos*r1,y1,sin*r1); addCylinderBetween...
for l: for i: p0 at level y0 radius r0 angle i; p1 angle i+1; add horizontal/diagonal brace.
```
Height 130, levels 13. 3*13 + 3*13 =78 per mast. 3 masts 234. Fine.
Add top sphere? no.
Positions: (-100,-100), (100,-100), (0,140). But z=140 behind camera? Camera at z=110, mast at 140 behind. Fine. Maybe (0,-140) in front? Ocean. Use (-100,-100),(100,-100),(0,140). Good.

Rocket:
```
const rocket = new THREE.Group(); scene.add(rocket);
function addMesh(geo,mat,y){ const m=new Mesh(geo,mat); m.position.y=y; m.castShadow=true; m.receiveShadow=true; rocket.add(m); return m;}
addMesh(new CylinderGeometry(1.85,1.85,50,32), whiteMat, 31.1);
...
```
Need body from 6.1 to 56.1 center 31.1. Good.
Engine bay dark center 3.85 height 4.5.
Interstage dark center 58.1 height 4.
Upper stage white center 62.6 height 5.
Fairing cylinder white center 66.35 height 2.5.
Cone white center 68.8 height 2.4. ConeGeometry(1.85,2.4,32) centered at 0; position y=68.8. Good.
Add dark band at y=30? A thin cylinder radius 1.86 height 0.6 dark at y=30. Maybe.
Nozzles:
```
const nozzleGeo = new CylinderGeometry(0.12,0.32,1.6,12,1,true);
for i 0..8: angle; radius = i==0?0:1.0; x=cos*radius; z=sin*radius; mesh.position.set(x,0.8,z); mesh.castShadow=true; rocket.add(mesh);
```
Need nozzle material side DoubleSide. Good.
Marking planes:
```
const markMat = new MeshStandardMaterial({map:markingTex, transparent:true, roughness:0.5, metalness:0, polygonOffset:true, polygonOffsetFactor:-2, depthWrite:false});
const mark1 = new Mesh(new PlaneGeometry(3.2,1.6), markMat); mark1.position.set(0,45,1.86); rocket.add(mark1);
const mark2 = mark1.clone(); mark2.position.z=-1.86; mark2.rotation.y=Math.PI; rocket.add(mark2);
```
Clone shares material. Good. Plane width 3.2, height 1.6. Flag/text. At y=45. Good.
Maybe add "FALCON 9" vertical? no.

Plume:
```
const plumeUniforms = { uTime:{value:0}, uIntensity:{value:1}, uCore:{value:0} };
```
But two materials need different uCore. If share uniforms, both same. Could create outer uniforms and inner uniforms separately, update both. Simpler:
```
const plumeUniformsOuter = {uTime:{value:0},uIntensity:{value:1},uCore:{value:0}};
const plumeUniformsInner = {uTime:{value:0},uIntensity:{value:1},uCore:{value:1}};
```
Update both in loop. Or use one material for both? Use same material with uCore 0.5. Inner not necessary. Could just one plume mesh with gradient. Add inner core as separate mesh with MeshBasicMaterial additive white, no shader. Simpler:
- outer plume ShaderMaterial.
- inner core MeshBasicMaterial color 0xfff2c0, transparent opacity 0.9, blending Additive, depthWrite false, toneMapped false. Geometry cylinder smaller. Scale with group. No flicker? group flicker via scale? Could update material opacity. Fine.
Need outer shader uniforms uTime, uIntensity. Update.
Plume group:
```
const plume = new THREE.Group(); rocket.add(plume);
const plumeGeo = new CylinderGeometry(0.9,2.8,1,16,1,true); plumeGeo.translate(0,-0.5,0);
const plumeMat = new ShaderMaterial({...});
const plumeMesh = new Mesh(plumeGeo, plumeMat); plume.add(plumeMesh);
const coreGeo = new CylinderGeometry(0.35,1.1,1,12,1,true); coreGeo.translate(0,-0.5,0);
const coreMat = new MeshBasicMaterial({color:0xfff4c4, transparent:true, opacity:0.9, blending:AdditiveBlending, depthWrite:false, toneMapped:false, side:DoubleSide});
const coreMesh = new Mesh(coreGeo, coreMat); plume.add(coreMesh);
```
Mach diamonds:
```
const diamondMat = new MeshBasicMaterial({color:0xffffff, transparent:true, opacity:0.8, blending:AdditiveBlending, depthWrite:false, toneMapped:false});
for(let i=0;i<5;i++){ const d=new Mesh(new OctahedronGeometry(0.28,0), diamondMat); d.position.y=-0.12-i*0.16; d.scale.set(1,0.5,1); plume.add(d);}
```
But group scale y length, diamonds positions scale. Good.
Plume visible false. `plume.scale.set(1,1,1)`.
Plume light:
```
const plumeLight = new THREE.PointLight(0xffa040, 0, 600, 2); plumeLight.position.set(0,-3,0); rocket.add(plumeLight);
```
Need maybe castShadow false.

Smoke:
Create after rocket? independent. Use scene.
Need `smokeGeo` attributes. Use `new THREE.BufferAttribute(new Float32Array(MAX_SMOKE*3),3).setUsage(THREE.DynamicDrawUsage)`. For sizes/alphas/colors. Set.
ShaderMaterial:
```
const smokeMat = new THREE.ShaderMaterial({
 uniforms:{uTexture:{value:smokeTex}},
 vertexShader:`attribute float size; attribute float alpha; attribute vec3 color; varying float vAlpha; varying vec3 vColor; void main(){ vAlpha=alpha; vColor=color; vec4 mv=modelViewMatrix*vec4(position,1.0); gl_PointSize=size*(500.0/max(1.0,-mv.z)); gl_Position=projectionMatrix*mv; }`,
 fragmentShader:`uniform sampler2D uTexture; varying float vAlpha; varying vec3 vColor; void main(){ vec4 t=texture2D(uTexture,gl_PointCoord); gl_FragColor=vec4(vColor, t.a*vAlpha); }`,
 transparent:true, depthWrite:false, depthTest:true, blending:THREE.NormalBlending
});
```
Need `size` attribute name maybe conflicts? fine.
Points object frustumCulled=false. Add.
Need color attribute values. Good.
Potential issue: ShaderMaterial with `color` attribute name conflicts with built-in? In ShaderMaterial, `color` attribute is not automatically declared unless vertexColors. We declare `attribute vec3 color;` okay. But Three may inject? For ShaderMaterial, no. Fine.
Need `gl_PointSize` max maybe. Fine.

Contrail:
```
const trailGeo = new THREE.BufferGeometry();
const trailPositions = new Float32Array(MAX_TRAIL*3);
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions,3).setUsage(DynamicDrawUsage));
trailGeo.setDrawRange(0,0);
const trailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.55, depthWrite:false, fog:false}));
trailLine.frustumCulled=false; scene.add(trailLine);
const trailPoints = new THREE.Points(trailGeo, new THREE.PointsMaterial({color:0xffffff, size:9, map:contrailTex, transparent:true, opacity:0.35, depthWrite:false, sizeAttenuation:true, fog:false, alphaTest:0.01}));
trailPoints.frustumCulled=false; scene.add(trailPoints);
```
Sharing geometry with different materials. Good. But PointsMaterial map with alpha. `alphaTest` maybe. Fine.
Need `trailGeo.setDrawRange` affects both. Good.

Stars:
```
const starCount=2500; positions, colors. for i: random direction on sphere radius 4e6. Use spherical: theta=Math.random()*2PI, phi=Math.acos(2*Math.random()-1); x=r*sin(phi)*cos(theta), y=r*cos(phi), z=r*sin(phi)*sin(theta). color white/blue. 
const starGeo = new BufferGeometry(); set attrs.
const starMat = new PointsMaterial({size:2.2, sizeAttenuation:false, transparent:true, opacity:0, depthWrite:false, fog:false, vertexColors:true});
const stars = new Points(starGeo,starMat); stars.frustumCulled=false; stars.renderOrder=-1; scene.add(stars);
```
Need stars visible above 70. At ground opacity 0. Good.
Maybe size 2.5. At high DPI. Fine.

Sky:
As above. Need `sky.renderOrder=-2`. `sky.frustumCulled=false`.
Sky material depthTest false. `side:BackSide`.
Need `sky.position.copy(camera.position)` each frame.

Earth:
```
const earthMat = new MeshStandardMaterial({map:earthTex, roughness:1, metalness:0});
const earth = new Mesh(new SphereGeometry(EARTH_R,64,32), earthMat); earth.position.y=-EARTH_R; scene.add(earth);
```
At ground, Earth sphere surface at y=0. Ground plane at y=0 may z-fight with Earth sphere top at origin. Ground plane at y=0.02 maybe. Set ground y=0.05, ocean 0.08, pad base at 0? Pad box bottom y=0. If ground at 0.05, pad bottom 0, okay. Earth sphere top at 0. Ground plane covers. Set ground.position.y=0.02. Beach 0.06. Ocean 0.08. Pad box center 1 top 2 bottom 0. Good.
Need Earth sphere maybe visible through ground at horizon? Ground plane 8000, Earth sphere curves. At distance >4km, Earth surface below y=0? Actually sphere top at 0, at horizontal distance d, surface y = -R + sqrt(R^2 - d^2) ≈ -d^2/(2R). At d=4000, y=-1.25m. Ground plane at y=0.02 covers to 4000. Beyond, Earth sphere visible below. Ocean plane covers to 30000 at y=0.08, above Earth, so ocean covers. At horizon, ocean plane edge at 30km, then Earth sphere. Fog hides. Good.
Need ocean plane at y=0.08 above ground. It covers z<0. Good.

Sky sun direction uniform. `new THREE.Vector3(800,1200,600).normalize()`. Good.

Composer:
```
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene,camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(innerWidth,innerHeight), 0.85, 0.5, 0.85);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());
```
Need `OutputPass` import. Good.
Maybe bloom threshold 0.8. Plume bright. Good.

Overlay:
Create after renderer? 
```
const overlay = document.createElement('div');
Object.assign(overlay.style,{position:'fixed',top:'12px',left:'12px',...});
...
const dataEl = document.createElement('div'); ...
const speedEl = document.createElement('div'); ...
const buttons = [1,10,30].map(v=>{...});
```
Need `speedButtons` const array declared earlier; push. `updateSpeedButtons`.
Button style. Add event.
Keydown.
Need `overlay.style.pointerEvents='none'`; buttons pointerEvents auto. Data text.
Maybe add `fontFamily='monospace'`.
Need no external fonts.

Animate:
```
const clock = new THREE.Clock();
const cameraTarget = new THREE.Vector3(0,30,0);
let firstFrame = true;
function animate(){
 const rawDelta = clock.getDelta();
 const frameDt = Math.min(rawDelta, 1/30);
 const speed = getSpeed();
 if(!rocketApi.paused){ rocketApi.step(frameDt * speed); }
 const visualDt = rocketApi.paused ? 0 : frameDt * speed;
 updateVisuals(Math.min(rawDelta,0.1), visualDt);
 composer.render();
 if(firstFrame){ (window as any).__ready = true; firstFrame=false; }
}
renderer.setAnimationLoop(animate);
```
Need if paused, visualDt 0, but camera smoothing uses raw. Good.
Need updateVisuals defined before animate? Function declaration hoisted. It references variables defined. Fine.
Need `updateVisuals` uses `resetVisualsFlag`. Good.

`updateVisuals(dtReal:number, dtSim:number)`:
```
if(resetVisualsFlag){ clearSmoke(); camera.position.set(70,8,110); cameraTarget.set(0,30,0); resetVisualsFlag=false; }
rocket.position.set(horizontalPos, 2+altitude, 0);
rocket.rotation.z = -currentPitch;
const burning = simTime > 0.0001 && simTime < BURN;
plume.visible = burning;
if(burning){ const air=Math.exp(-altitude/8000); const len=18+95*(1-air); const wid=2.4+7.5*(1-air); plume.scale.set(wid,len,wid); plumeUniforms.uTime.value=simTime; plumeUniforms.uIntensity.value=1.0; plumeLight.intensity=6000+2500*Math.sin(simTime*37.0)+1200*Math.sin(simTime*71.0); } else { plumeLight.intensity=0; }
// smoke
updateSmoke(dtSim);
updateContrail();
// sky
sky.position.copy(camera.position);
stars.position.copy(camera.position);
skyUniforms.uAltitude.value=altitude;
const starOp = smoothstep(70000,100000,altitude);
(starMat as THREE.PointsMaterial).opacity = starOp;
fog.density = 0.00006*Math.exp(-altitude/15000)+0.000002;
// camera
updateCamera(dtReal);
// overlay
dataEl.textContent = `T+ ${simTime.toFixed(1)} s   ALT ${(altitude/1000).toFixed(2)} km   VEL ${verticalVel.toFixed(0)} m/s   SPEED x${getSpeed()}`;
```
Need plumeUniforms defined. Good.
Need `plumeLight.intensity` maybe huge. At 6000, physically. Fine.
Need if paused, simTime frozen, plume flicker frozen. Good.
Need smoke update with dtSim. If paused 0 but still write. Good.
Need clearSmoke function sets all inactive and attributes. Good.
Need `updateSmoke` if reset flag? We call clear then update with dtSim maybe. Fine.

`updateCamera`:
```
const lowPos = new THREE.Vector3(70,8,110);
const rocketBase = new THREE.Vector3(horizontalPos, 2+altitude, 0);
const rocketCenter = rocketBase.clone().add(new THREE.Vector3(0,35,0));
const chaseOffset = new THREE.Vector3(50,45,60);
const chasePos = rocketBase.clone().add(chaseOffset);
const blend = smoothstep(70,140,altitude);
const desiredPos = lowPos.clone().lerp(chasePos, blend);
const desiredTarget = rocketCenter.clone(); // low target maybe rocketCenter
if(blend > 0.98){ camera.position.copy(desiredPos); cameraTarget.copy(desiredTarget); }
else { camera.position.lerp(desiredPos, 1-Math.exp(-dtReal*3.5)); cameraTarget.lerp(desiredTarget, 1-Math.exp(-dtReal*5.0)); }
camera.lookAt(cameraTarget);
```
At low, desiredPos fixed, camera lerps. At start camera already low. Good.
At high, direct. At blend 0.5, lerp may lag but okay.
Need `lowPos` maybe (70,8,110). Good.
Need camera near pad looking up. lookAt rocket center. Good.
At high, chasePos = base + (50,45,60), camera above center by 10. Good.
Need `camera.up` default. At high, no roll.

Potential issue: At high altitude, camera position y = 2+alt+45, rocket center y=2+alt+35. Camera above by 10, looking down. Earth below. Good. Distance sqrt(50^2+45^2+60^2)=89.4. Within 100. Good.

Need `updateContrail` uses trail. Good.

Need `updateSmoke` uses `smokeAccumulator`. If dtSim large, while spawn many. Good.
Need `spawnSmoke` uses `smokeParticles.find`. Fine.
Need `clearSmoke` sets active false and alphas 0. Also smokeAccumulator=0.
Need write attributes. Use helper `writeSmokeAttributes`.
```
function writeSmokeAttributes(){
 const pos = smokeGeo.getAttribute('position') as BufferAttribute; ...
 for i...
 pos.needsUpdate=true; ...
}
```
Need colors. For inactive set alpha 0, size 0. Positions maybe 0. Good.
Need `smokeGeo.getAttribute('color')` exists. Good.

Need `updateSmoke`:
```
if(dtSim>0){
 let rate=0;
 if(simTime<25 && altitude<500) rate = simTime<5?90:45;
 smokeAccumulator += dtSim*rate;
 let guard=0;
 while(smokeAccumulator>=1 && guard<200){ smokeAccumulator-=1; spawnSmoke(); guard++; }
 for(const p of smokeParticles){ if(!p.active) continue; p.age+=dtSim; if(p.age>=p.life){p.active=false; continue;} p.pos.addScaledVector(p.vel,dtSim); p.vel.y += 2.8*dtSim; p.vel.x *= Math.max(0,1-0.7*dtSim); p.vel.z *= ...; }
}
writeSmokeAttributes();
```
If dtSim huge, guard 200. Fine.
Need at t<25 but if speed 30, simTime jumps. Good.

Need `spawnSmoke`:
```
const p = smokeParticles.find(q=>!q.active); if(!p) return;
p.active=true; p.age=0; p.life=6+Math.random()*8; p.size=8+Math.random()*18; const side=Math.random()<0.5?-1:1; p.pos.set(side*(4+Math.random()*6), 2+Math.random()*3, (Math.random()-0.5)*24); p.vel.set(side*(8+Math.random()*22), 1+Math.random()*5, (Math.random()-0.5)*10); const v=0.75+Math.random()*0.25; p.color.setRGB(v,v,v);
```
Need p.color is THREE.Color. Good.

Need `updateContrail`:
```
const count = Math.min(trail.length, MAX_TRAIL);
const attr = trailGeo.getAttribute('position') as BufferAttribute;
const arr = attr.array as Float32Array;
const start = trail.length - count;
for(let i=0;i<count;i++){ const p=trail[start+i]; arr[i*3]=p.x; ...}
attr.needsUpdate=true;
trailGeo.setDrawRange(0,count);
trailLine.visible = count>1;
trailPoints.visible = count>0;
```
Need if count 0, drawRange 0. Good.

Need `updateSpeedButtons`:
```
function updateSpeedButtons(){ for(const b of speedButtons){ const v=Number(b.dataset.speed); b.classList.toggle('active', v===viewerSpeed); } }
```
If viewerSpeed null, none active. But base speed maybe 1/10 not chosen. Could show active? Spec viewer choice. Fine.
Need `setViewerSpeed(v){ viewerSpeed=v; updateSpeedButtons(); }`.
Need buttons created:
```
for(const v of [1,10,30]){ const b=document.createElement('button'); b.textContent=`x${v}`; b.dataset.speed=String(v); b.style...; b.addEventListener('click',()=>setViewerSpeed(v)); speedButtons.push(b); speedEl.appendChild(b);}
```
Need `updateSpeedButtons` after creation. Good.

Need keydown:
```
window.addEventListener('keydown',(e)=>{ if(e.key==='1') setViewerSpeed(1); else if(e.key==='2') setViewerSpeed(10); else if(e.key==='3') setViewerSpeed(30); });
```
Maybe e.repeat? no.

Need resize:
```
function onResize(){ const w=window.innerWidth,h=window.innerHeight; camera.aspect=w/h; camera.updateProjectionMatrix(); renderer.setSize(w,h); composer.setSize(w,h); bloomPass.setSize(w,h)? composer.setSize calls passes setSize. UnrealBloomPass resolution? composer.setSize calls. Good. }
window.addEventListener('resize',onResize);
```
Need renderer pixel ratio on resize? setPixelRatio maybe. Not necessary. Could.
Need `renderer.setPixelRatio(Math.min(devicePixelRatio,2));` initial.

Need `window.__scene = scene;` etc after creation. Could set near end. Good.

Potential TS issue: `speedButtons` declared const before `updateSpeedButtons` function. Good.
Potential TS issue: `rocketApi` object `paused` property inferred boolean. Good.
Potential TS issue: `window.__rocket` any. Good.
Potential TS issue: `state` return type inferred. Good.
Potential TS issue: `trail` array object. Good.

Need `THREE.DynamicDrawUsage` exists. Yes.
Need `BufferAttribute.setUsage` returns this. Good.
Need `geometry.setAttribute('position', new THREE.BufferAttribute(...).setUsage(...))`. Good.

Need `MeshStandardMaterial` `flatShading` property. Yes.
Need `InstancedMesh` `count` property. Yes.
Need `dummy.rotation.y` etc.

Need `CanvasRenderingContext2D` type available DOM. Yes.
Need `ctx.createRadialGradient`. Good.

Need `THREE.SRGBColorSpace` and `THREE.NoColorSpace` maybe. Use only SRGB. For smoke texture, default. Good.

Need `renderer.capabilities.getMaxAnisotropy()` before textures. Good.

Need `scene.fog` type. `const fog = new THREE.FogExp2(...); scene.fog = fog;` Then `fog.density`. Good.

Need `sun.shadow.camera` type is OrthographicCamera? DirectionalLightShadow camera is OrthographicCamera. Set left etc. Good.
```
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-250; ...
sun.shadow.camera.near=1; far=4000;
sun.shadow.bias=-0.0005;
```
Need `sun.shadow.normalBias=0.02`. Good.

Need `sun.target` added. Good.

Need `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`.

Need `scene.add(hemi)`. Good.

Need `earth.receiveShadow`? no.

Need `sky` ShaderMaterial with `depthTest:false`. In params, `depthTest` is Material property. Good.
Need `skyMat` uniforms. Good.
Need `sky` renderOrder -2. Good.

Need `stars` renderOrder -1. Good.

Need `plume` renderOrder? Transparent additive. Default. It may render after opaque. Good. `depthWrite:false`. Good.
Need smoke renderOrder maybe 1? Transparent. Default. It may render before plume? Both transparent sorted by distance. Fine.

Need `trailLine` and `trailPoints` renderOrder maybe 1. Transparent. Fine.

Need `marking` material depthWrite false may render through? It is on surface. Fine.

Need `rocket` cast shadows. Good.

Need `pad` receive. Good.

Need `trench` maybe no shadow. Fine.

Need `buildTower` uses `addCylinderBetween` with `THREE.Material` type. Good.
Need `addCylinderBetween` geometry length maybe 0? no.
Need `mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize())`. If dir zero? no.
Need `dir.clone().normalize()` to avoid mutating? We compute len then normalize. Use `const dir = new THREE.Vector3().subVectors(b,a); const len=dir.length(); if(len<1e-6) return; const mesh=...; mesh.position.copy(a).add(b).multiplyScalar(0.5); mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.multiplyScalar(1/len));` But `dir.multiplyScalar` mutates. Fine. Need `a` and `b` not mutated. `mesh.position.copy(a).add(b).multiplyScalar(0.5)` mutates mesh.position only. Good.
Need `new THREE.CylinderGeometry(radius,radius,len,6)`. Good.

Need `buildTower` corners. Use arrays of Vector3. For each level, vertical. Cross braces:
```
for(let l=0;l<levels;l++){
 const y0=l*8+0.5, y1=(l+1)*8-0.5;
 for(let i=0;i<4;i++){
  const a=corners[i], b=corners[(i+1)%4];
  addCylinderBetween(g, new Vector3(a.x,y0,a.z), new Vector3(b.x,y1,b.z), 0.1, metalMat);
  addCylinderBetween(g, new Vector3(b.x,y0,b.z), new Vector3(a.x,y1,a.z), 0.1, metalMat);
 }
}
```
This creates X braces. Good.
Platforms every 16. Add.
Need tower group position y=2. So base at pad top. Good.
Need umbilical arm from tower to rocket. Use addCylinderBetween(scene? parent scene, new Vector3(-16,52,0), new Vector3(-2,52,0),0.5,metalMat). But tower group at x=-16,y=2, so world y=54. Use world. Add to scene. Good.
Maybe arm at y=50. Fine.

Need masts. Build function. Use 3 legs. At each level, radius taper. Add vertical segments. Add horizontal braces at each level between legs. Maybe diagonal. Good.
```
function buildMast(x,z,height,baseRadius){
 const g=new THREE.Group(); g.position.set(x,0,z); scene.add(g);
 const levels=Math.ceil(height/10);
 for(let l=0;l<levels;l++){
  const y0=l*10, y1=Math.min(height,(l+1)*10);
  const r0=baseRadius*(1-0.75*l/levels);
  const r1=baseRadius*(1-0.75*(l+1)/levels);
  for(let i=0;i<3;i++){
   const a=i*Math.PI*2/3;
   const p0=new Vector3(Math.cos(a)*r0,y0,Math.sin(a)*r0);
   const p1=new Vector3(Math.cos(a)*r1,y1,Math.sin(a)*r1);
   addCylinderBetween(g,p0,p1,0.12,metalMat);
  }
  // braces at y1 between legs
  const y=y1;
  const r=baseRadius*(1-0.75*(l+1)/levels);
  for(let i=0;i<3;i++){
   const a=i*Math.PI*2/3, b=(i+1)*Math.PI*2/3;
   addCylinderBetween(g,new Vector3(Math.cos(a)*r,y,Math.sin(a)*r),new Vector3(Math.cos(b)*r,y,Math.sin(b)*r),0.08,metalMat);
  }
 }
 // top
 const top=new Mesh(new SphereGeometry(0.4,8,8), new MeshStandardMaterial({color:0xffffff, emissive:0x333333})); top.position.y=height; g.add(top);
}
```
Need top sphere material maybe. Fine.
Positions. Good.

Need roads/buildings maybe after ground. Good.

Need `beach` plane at z=-30, width 8000, depth 60. Ocean starts at z=0? Ocean plane centered -15000 depth 30000 extends -30000 to 0. Beach at z=-30 extends -60 to 0. It overlaps ocean from -60 to 0 at y=0.06 vs ocean 0.08, ocean above beach. Hmm. Set beach y=0.09 above ocean? Then beach covers. But ocean should start at z=-60. Set ocean center z=-15060 depth 30000 extends -30060 to -60. Beach at z=-30 depth 60 extends -60 to 0. Good. Ground extends to -3000 but ocean covers. Let's set ocean position z=-15060. Then coast at z=-60. Beach y=0.07, ocean 0.06. Ground 0.02. Good.
Camera at z=110 looking -z sees beach at -30 then ocean. Good.

Need ground plane position z=1000 extends -3000 to 5000. Ocean covers z<-60. Good.

Need roads at z=100 etc. Fine.

Need vegetation z>20. Good.

Need `scene.fog` density. At ground 0.00006 -> visibility ~16km. Ocean horizon 30km faded. Good.

Need sky horizon pale. Good.

Need `sun` direction. Sky sun glow. Good.

Need maybe add a sun sprite? no.

Need `renderer.setClearColor(0x87b8e0)`. Sky covers. Fine.

Need `cameraTarget` initial. Good.

Need `window.__ready` after first frame. Good.

Let's consider if `EffectComposer` with `OutputPass` and `renderer.toneMapping` works. In three r152+, OutputPass applies tone mapping. Good.

Potential issue: `UnrealBloomPass` with `renderer` and logarithmic no. Fine.

Potential issue: `ShaderMaterial` for sky with `depthTest:false` and `side:BackSide` and sphere follows camera. It will render first due renderOrder -2. But transparent? ShaderMaterial transparent false. It writes depth? depthWrite false. Good. It will be drawn in opaque pass? RenderOrder -2. Since depthTest false, it draws over clear. Then other opaque. Good.
Stars renderOrder -1, transparent true, so in transparent pass after opaque? RenderOrder -1 but transparent objects render after opaque regardless? Three sorts opaque and transparent separately; transparent pass after opaque. Stars with renderOrder -1 will render before other transparent but after opaque. Sky is opaque? ShaderMaterial transparent false, so sky in opaque pass first. Stars transparent after opaque, so stars will draw over Earth/ground even if behind? DepthTest true, stars at 4e6, Earth at 6e6, depth test: stars closer, so visible. Ground closer, occludes. Good. At high alt, stars visible. Fine.
Smoke transparent after opaque. Good.
Plume transparent. Good.

Need `sky` depthTest false means it doesn't write depth. Good.

Need `stars` depthWrite false. Good.

Need `trailPoints` depthWrite false. Good.

Need `smoke` depthTest true. At pad, smoke in front of pad. Good. At high alt, smoke far below, depth test against Earth? It may be occluded by Earth if behind. Fine.

Need `plume` depthTest true, depthWrite false. It may be occluded by rocket? Plume below, visible. Good.

Need `marking` depthWrite false may render after? It's opaque? MeshStandardMaterial transparent true, so transparent pass. It may render over body. Good.

Need `rocket` body opaque. Good.

Need `earth` material map. At high alt, texture. Good.

Need `sky` fragment uses `cameraPosition` built-in. In ShaderMaterial, `cameraPosition` is available. Yes.

Need `vWorldPosition` from modelMatrix. Since sky follows camera, modelMatrix includes position. Good.
Need `dir = normalize(vWorldPosition - cameraPosition)`. Good.

Need `uSunDirection` normalized. Good.

Need high altitude fade: `smoothstep(60000.0,120000.0,uAltitude)`. At 100km, 0.5? Actually smoothstep 60-120 at 100 -> 0.5? t=(100-60)/60=0.667, smooth=0.74. Sky mostly black. Stars opacity at 100 =1. Good. At 70, sky still blue-ish, stars 0. At 100 black. Good.
Maybe fade to black by 100km: use 50000,100000. At 100 ->1. Spec black at 100. Use smoothstep(50000,100000). At 70 ->0.5? Stars start 70. Sky at 70 half black. Fine. Use 60000,110000. At 100 ~0.86. Good. Let's use 60000,110000. Black near 110. "from blue at ground to black at 100 km" approximate. Use 50000,100000 to be black at 100. At 70, smoothstep 0.5. Stars start. Good. Use 50000,100000.

Need stars opacity smoothstep(70000,100000). At 100 1. Good.

Need fog density at high alt. At 100km, 0.00006*exp(-6.67)=0.000000076 +0.000002 =0.00000208. Very low. Good.

Need Earth visible at high alt. At 100km, Earth sphere. Good.

Need camera far 1e8. Earth sphere radius 6.371e6, camera at 100km, far side distance ~12.8e6 <1e8. Good.

Need sky sphere radius 5e6, stars 4e6. At high alt, camera inside. Good.

Need `sky.position.copy(camera.position)` and `stars.position.copy(camera.position)`. But stars positions are relative to group. Good.

Need `earth` not follow. Good.

Need `sun` directional light. At high alt, Earth lit. Good.

Need maybe ambient light at high alt? Hemisphere. Fine.

Need `plumeLight` at high alt no effect on Earth. Fine.

Need `renderer.toneMappingExposure=1.1`. Good.

Need `bloomPass.strength` maybe 0.9. At high alt plume still bloom. Good.

Need `OutputPass` after bloom. Good.

Potential issue: `UnrealBloomPass` with `renderer` toneMapping? It uses. Fine.

Need `composer.setSize` on resize. Good.

Need `window.innerWidth` etc. Good.

Need `document.body.appendChild(renderer.domElement);` before overlay. Good.

Need body style. `document.body.style.margin='0'; document.body.style.overflow='hidden'; document.body.style.background='#000';` Good.

Need no other HTML. Good.

Let's think about TS strict null checks. `const ctx = canvas.getContext('2d'); if(!ctx) throw new Error...` Use `!`. Fine.
`const posAttr = smokeGeo.getAttribute('position') as THREE.BufferAttribute;` getAttribute returns BufferAttribute | InterleavedBufferAttribute. Cast. Fine.
`attr.array as Float32Array`. Good.
`trail[start+i]` possibly undefined? With noUncheckedIndexedAccess? `tsc --strict` does not enable noUncheckedIndexedAccess by default. So fine. If enabled? Not. Good.
`corners[i]` fine.
`p` in find maybe undefined; check.
`document.querySelector` no.
`window as any`.

Need `THREE.MathUtils` not used.

Need `smoothstep` function:
```
function smoothstep(edge0:number, edge1:number, x:number): number {
 const t = clamp((x-edge0)/(edge1-edge0),0,1);
 return t*t*(3-2*t);
}
```
If edge0==edge1? no.

Need `clamp`.

Need `getSpeed` uses simTime. Good.

Need `computePitch` uses smoothstep? Could use `const u=clamp((t-10)/140,0,1); return 0.5*(u*u*(3-2*u));`. Good.

Need `resetPhysics` sets netAccel. `netAccel = (1.3*M0*G0)/M0 - G0;` = 2.943. Good.
Need `currentPitch=0`.
Need `horizontalPos=0`.
Need `trail.length=0`.
Need `viewerSpeed=null`.
Need `resetVisualsFlag=true`.
Need `updateSpeedButtons()`.
Need maybe `smokeAccumulator=0` but defined later. Can't reference before initialization if reset called after. Could set flag and clear in update. Fine.

Need `rocketApi` object after functions. `state: () => ({ t: simTime, alt: altitude, vel: verticalVel, acc: netAccel, pitch: currentPitch, speed: getSpeed() })`. Good.
Need `paused: false`.

Need `window.__rocket = rocketApi;` before scene? Fine.

Need `updateSpeedButtons` function declaration later uses speedButtons. Good.

Need create overlay and buttons after `speedButtons` const. Good.

Need `speedButtons` const at top. Good.

Need `updateSpeedButtons` function declaration can be after. Function declarations hoisted. Good.

Need `resetPhysics` calls `updateSpeedButtons` which is function declaration later. Hoisted. Good.

Need `resetVisualsFlag` declared before reset. Good.

Need `clearSmoke` function declaration later. updateVisuals calls. Hoisted. Good.

Need `camera` const declared later. updateVisuals references. Function called after init. Good. But `updateVisuals` function declaration can reference `camera` declared later. Fine.

Need `dataEl` const declared later. updateVisuals references. Called after init. Fine.

Need `plumeUniforms` const declared later. updateVisuals references. Fine.

Need `fog` const declared later. updateVisuals references. Fine.

Need `starMat` const. Fine.

Need `trailGeo`, `trailLine`, `trailPoints`. Fine.

Need `smokeGeo`, `smokeParticles`. Fine.

Need `sky`, `stars`, `skyUniforms`. Fine.

Need `rocket`, `plume`, `plumeLight`. Fine.

Need `cameraTarget`. Fine.

Need `composer`, `bloomPass`. Fine.

Potential circular: `updateSpeedButtons` uses speedButtons. Good.

Need `setViewerSpeed` function. Good.

Need `onResize` uses composer, bloomPass? composer.setSize. Good.

Need `animate` uses `rocketApi`, `getSpeed`, `updateVisuals`, `composer`. Good.

Need `renderer.setAnimationLoop(animate);` after all.

Need set `window.__scene` etc. Could set after scene creation, before animate. Good.

Let's write final code. Need ensure no syntax errors.

Let's draft full code mentally.

```
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
...
const G0=9.81; ...
let simTime=0; ...
const trail: {x:number;y:number;z:number}[] = [];
const MAX_TRAIL=20000;
let viewerSpeed: number | null = null;
let resetVisualsFlag = false;
const speedButtons: HTMLButtonElement[] = [];
function clamp...
...
function resetPhysics(){...}
function stepPhysics(dt:number){...}
const rocketApi = {...};
(window as any).__rocket = rocketApi;
```
Need `updateSpeedButtons` function declaration after? It can be before. Let's define before reset:
```
function updateSpeedButtons(){...}
```
Uses speedButtons. Good.

Then renderer etc.

Need `const renderer = new THREE.WebGLRenderer({...});` etc.

Need `const scene = new THREE.Scene();` before renderer? Doesn't matter. Renderer first for textures. Scene can before. We'll do renderer, scene, camera.

Need `document.body.appendChild(renderer.domElement);` and styles.

Need `const composer = new EffectComposer(renderer);` after camera. Good.

Need lights.

Need textures. `makeCanvasTexture` uses renderer. Good.

Need `const concreteTex = ...` etc.

Need materials.

Need world.

Need rocket.

Need smoke.

Need contrail.

Need stars/sky/earth.

Need overlay.

Need events.

Need animate.

Need window globals.

Let's ensure `makeCanvasTexture` defined before use. Function declaration hoisted. Good.

Need `renderer.capabilities.getMaxAnisotropy()` inside makeCanvasTexture. Good.

Need `tex.colorSpace = THREE.SRGBColorSpace;` For smoke/contrail maybe not. We can set only for color textures. Function sets SRGB for all. For alpha textures, SRGB might alter alpha? Alpha unaffected. Fine. Could set. Good.

Need `concreteTex.wrapS = concreteTex.wrapT = THREE.RepeatWrapping;` etc.
Need `groundTex.repeat.set(60,60);`
Need `earthTex.wrapS = THREE.RepeatWrapping;` maybe. `earthTex.wrapT = THREE.ClampToEdgeWrapping;`.
Need `markingTex` no repeat.

Need `smokeTex` and `contrailTex` maybe `tex.colorSpace = THREE.NoColorSpace;` But function sets SRGB. Could after set `smokeTex.colorSpace = THREE.NoColorSpace;` Does `THREE.NoColorSpace` exist? In three r152+, yes. To avoid potential TS error if older? The environment likely recent. But if not, `THREE.NoColorSpace` might be undefined type? @types/three has. Use. Or omit. SRGB on alpha texture only affects RGB, alpha unaffected. Fine. Keep.

Need `MeshStandardMaterial` map with SRGB. Good.

Need `markingTex` transparent. Canvas clear. Good.

Need `ctx.clearRect` before drawing. Good.

Need flag drawing. Let's write:
```
const fx=18, fy=28, fw=150, fh=84;
ctx.fillStyle='#f7f7f7'; ctx.fillRect(fx,fy,fw,fh);
for(let i=0;i<13;i+=2){ ctx.fillStyle='#b22234'; ctx.fillRect(fx, fy + i*fh/13, fw, fh/13); }
ctx.fillStyle='#3c3b6e'; ctx.fillRect(fx,fy,fw*0.42,fh*0.54);
ctx.fillStyle='#ffffff';
for(let r=0;r<5;r++){ for(let c=0;c<6;c++){ const sx=fx+6+c*(fw*0.42-12)/6; const sy=fy+5+r*(fh*0.54-10)/5; ctx.beginPath(); ctx.arc(sx,sy,1.2,0,Math.PI*2); ctx.fill(); } }
ctx.fillStyle='#1a1a1a'; ctx.font='bold 50px Arial'; ctx.fillText('FALCON 9', 190, 105); ctx.font='bold 28px Arial'; ctx.fillText('SPACEX', 192, 145);
```
Text may exceed 512? "FALCON 9" at 50px ~250px, starts 190 ends 440. Good.

Need `markingTex.anisotropy = renderer.capabilities.getMaxAnisotropy();` function does.

Need `markMat` with `map:markingTex, transparent:true, roughness:0.5, metalness:0.0, depthWrite:false, polygonOffset:true, polygonOffsetFactor:-2`. Good.

Need `mark2 = mark1.clone();` Clone shares geometry/material. Position z=-1.86, rotation.y=Math.PI. Good.

Need `rocket` group. Add meshes. `addRocketMesh` helper:
```
function addRocketMesh(geo: THREE.BufferGeometry, mat: THREE.Material, y:number): THREE.Mesh { const m=new THREE.Mesh(geo,mat); m.position.y=y; m.castShadow=true; m.receiveShadow=true; rocket.add(m); return m; }
```
Need `rocket` defined before helper? Function declaration can reference. But helper uses rocket const declared before? Define rocket then helper. Fine.

Need `whiteMat` etc.

Need `nozzleGeo` reused. Good.
Need `for (let i=0;i<9;i++){ let x=0,z=0; if(i>0){ const a=(i-1)*Math.PI*2/8; x=Math.cos(a)*1.0; z=Math.sin(a)*1.0;} const n=new THREE.Mesh(nozzleGeo,nozzleMat); n.position.set(x,0.8,z); n.castShadow=true; rocket.add(n); }`
Good.

Need `plume` group. `rocket.add(plume);` `plume.position.y=0;` default. `plume.visible=false;`.
Need `plumeUniforms` object. `uTime`, `uIntensity`. Shader.
Need `plumeMat` side DoubleSide. `blending:AdditiveBlending`, `transparent:true`, `depthWrite:false`, `toneMapped:false`. Good.
Need `plumeMesh` maybe renderOrder 2. Add.
Need `coreMat` MeshBasicMaterial. `toneMapped:false`. Good.
Need `diamondMat`. Good.
Need `plumeLight`. Add to rocket. `plumeLight.position.set(0,-2,0);` Good.

Need smoke. `const MAX_SMOKE=700;`.
Need `smokeParticles` array. Use interface? Could define type inline. `interface SmokeParticle {...}` at top? TypeScript allows. Put before. Or use `const smokeParticles: {active:boolean; pos:THREE.Vector3; ...}[] = [];`. Fine.
Need `smokeGeo` attributes. Use helper:
```
const smokePositions = new Float32Array(MAX_SMOKE*3);
...
smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePositions,3).setUsage(THREE.DynamicDrawUsage));
...
```
Need `smokeGeo.setAttribute('color', new THREE.BufferAttribute(smokeColors,3).setUsage(...));`
Need `smokeMat` ShaderMaterial. `uniforms: { uTexture: { value: smokeTex } }`.
Need `const smoke = new THREE.Points(smokeGeo, smokeMat); smoke.frustumCulled=false; scene.add(smoke);`
Need `smokeAccumulator=0`.

Need contrail. `const trailGeo = new THREE.BufferGeometry();` etc.
Need `trailLine` and `trailPoints`. `trailPoints` material map `contrailTex`. `size: 10`. Good.
Need `trailGeo.setDrawRange(0,0);`.

Need stars. `const starCount=2500;`.
Need `starGeo` attributes. `starMat` PointsMaterial. `stars`.
Need `starMat.opacity=0`.

Need sky. `const skyUniforms = { uAltitude:{value:0}, uSunDirection:{value:new THREE.Vector3(800,1200,600).normalize()} };`
Need `skyMat` ShaderMaterial. `depthTest:false`, `depthWrite:false`, `side:THREE.BackSide`, `fog:false`. `toneMapped:false`? If toneMapped false, OutputPass still. Fine.
Need `sky` mesh. `sky.renderOrder=-2; sky.frustumCulled=false; scene.add(sky);`
Need `stars.renderOrder=-1`.

Need Earth. `const earthTex = ...` earlier. `const earth = new THREE.Mesh(new THREE.SphereGeometry(EARTH_R,64,32), new THREE.MeshStandardMaterial({map:earthTex, roughness:1, metalness:0})); earth.position.y=-EARTH_R; scene.add(earth);`
Need maybe `earth.receiveShadow=false`.

Need overlay. Create after scene? anywhere. Use `document.body.appendChild(overlay)`.
Need `dataEl` const accessible in updateVisuals. Define `const dataEl = document.createElement('div');` etc. Good.
Need `speedEl`.
Need buttons. `speedButtons.push(b);`.
Need `updateSpeedButtons();` after.
Need `setViewerSpeed` function declaration. Good.

Need keydown.

Need resize.

Need `updateVisuals` function declaration. It references many consts. Function declaration hoisted but called after all initialized. Good.
Need `updateCamera`, `updateSmoke`, `spawnSmoke`, `clearSmoke`, `writeSmokeAttributes`, `updateContrail` function declarations. Good.

Need `animate`. `const clock = new THREE.Clock();` `const cameraTarget = new THREE.Vector3(0,30,0);` `let firstFrame = true;`
Need `renderer.setAnimationLoop(animate);`
Need `window.__scene=scene;` etc before or after. Set before animate. Good.

Potential issue: `updateVisuals` uses `dataEl` declared later? Function declaration hoisted, but dataEl const initialized before animate. Good.

Need `clearSmoke` uses `smokeParticles` etc. Good.

Need `resetVisualsFlag` set true in reset. In updateVisuals first line:
```
if (resetVisualsFlag) {
  clearSmoke();
  camera.position.set(70,8,110);
  cameraTarget.set(0,30,0);
  resetVisualsFlag = false;
}
```
But `camera` const declared before updateVisuals? Yes camera declared early. `cameraTarget` declared near animate after updateVisuals? If updateVisuals function declaration references `cameraTarget` const declared later, called after initialization. Fine. But `resetVisualsFlag` initially false. Good.
Need `clearSmoke` sets smokeAccumulator=0. Good.

Need `updateVisuals` call `updateSmoke(dtSim);` even if dtSim 0. Good.

Need `updateContrail` every frame. Good.

Need `updateCamera(dtReal)`. Good.

Need overlay text. `dataEl.textContent = ...`. Good.

Need `plume.visible = burning;` At t=0 false. At t>0 true. Good.
Need `plume.scale` at burning. At t just >0, air ~1, len 18, wid 2.4. Good.
Need `plumeUniforms.uTime.value = simTime;` Good.
Need `plumeLight.intensity = 6000 + ...` maybe negative? 6000-3700=2300 positive. Good.
Need `plumeLight.distance=600`. Good.

Need `rocket.position.set(horizontalPos, 2 + altitude, 0);` `rocket.rotation.z = -currentPitch;`. Good.

Need `sky.position.copy(camera.position);` But updateCamera called after sky? In updateVisuals, sky position set before updateCamera, so one frame lag. Better call updateCamera before sky/stars. Let's order: update rocket, plume, smoke, contrail, updateCamera, then sky/stars/fog, overlay. Good.
Need `stars.position.copy(camera.position);`.
Need `skyUniforms.uAltitude.value = altitude;`.
Need `starMat.opacity = smoothstep(...)`. `starMat` is PointsMaterial. Good.
Need `fog.density = ...`. `fog` const. Good.

Need `updateCamera` uses `cameraTarget`. Good.

Need `dataEl.textContent` after. Good.

Need `updateSpeedButtons` active. Good.

Potential issue: `speedButtons` const declared before `updateSpeedButtons` function. Good.

Need `setViewerSpeed` updates. Good.

Need `window.addEventListener('keydown', ...)` uses `e.key`. Good.

Need `onResize` uses `composer.setSize`. Good.

Need `renderer.setPixelRatio` on resize? Could:
```
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(w,h);
composer.setSize(w,h);
```
But composer.setSize uses renderer pixel ratio? EffectComposer setSize sets render target size in pixels? It uses renderer.getPixelRatio? In three, composer.setSize(width,height) sets render target size to width*pixelRatio? Actually EffectComposer constructor sets pixel ratio. `setSize` sets `this._width=width; this._height=height; const effectiveWidth=width*this._pixelRatio; ...`. It uses its own pixelRatio set in constructor from renderer. If renderer pixel ratio changes, need composer.setPixelRatio. On resize, call `composer.setPixelRatio(renderer.getPixelRatio());` maybe. Simpler initial only. On resize, set renderer size, composer.setSize. Pixel ratio unchanged. Fine.

Need `renderer.setSize(window.innerWidth, window.innerHeight);` initial. Good.

Need `camera.aspect`. Good.

Need `bloomPass` resolution? composer.setSize calls pass.setSize. Good.

Need `window.__ready` after first render. Good.

Let's consider if `OutputPass` with `renderer.toneMapping` and `renderer.outputColorSpace` works. Yes.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` before composer. Good.

Need `scene.background`? Sky covers. Set `scene.background = new THREE.Color(0x87b8e0);` maybe. But sky. Fine. Could set.

Need `renderer.setClearColor(0x87b8e0,1)`. Good.

Need `sun` shadow. At high alt, rocket outside shadow camera, no shadow. Fine.

Need `hemi` intensity. Good.

Need `sun` intensity 3.0. With ACES. Good.

Need `plumeLight` intensity 6000. In three physically correct, PointLight intensity candela. At 10m, 60 lux. Sun 3? Directional intensity 3 lux? Actually directional intensity in lux? Three uses unitless. 6000 might be very bright. But tone mapping. Fine. Could be too bright. Use 2500. Let's set 4000 + flicker. At pad distance 20m, 10. Might be okay. Use 5000. Fine.

Need `bloomPass` threshold 0.85. Plume color *2.2. Bright. Good.

Need `MeshBasicMaterial` core color 0xfff4c4, toneMapped false. Bloom. Good.

Need `plumeMat` fragment `gl_FragColor=vec4(col*2.2, alpha);` alpha maybe >1? clamp? `alpha` up to 1.0. Good. Additive. Fine.

Need `smokeMat` fragment `gl_FragColor=vec4(vColor, t.a*vAlpha);` Normal blending. Good. Color values 0.75-1.0. White. Good.

Need `smoke` particles size. `gl_PointSize = size * (500.0 / max(1.0, -mv.z));` At distance 100, size 20 ->100px. Good. At distance 1000 ->10px. Fine. At high alt, smoke far. Good.
Need `gl_PointSize` max maybe 1024. Fine.

Need `contrail` PointsMaterial size 9 world with sizeAttenuation. At distance 100, 9*? PointsMaterial size in world? It uses `size * (scale / -mvPosition.z)` with scale = height/2? Actually size in pixels? With sizeAttenuation true, size is world units? It scales. Fine. At high alt, visible. Good.
Need line. Good.

Need `trail` points one per step. At speed 30, step dt ~1s, trail spacing large. Contrail line segments. Good.

Need `resetPhysics` trail length 0. Good.

Need `state().speed` at t=0 1. Good.

Need `paused` property. Good.

Potential issue: `window.__rocket` object `state` method returns `speed: getSpeed()` but `getSpeed` uses `viewerSpeed`. Good.

Need `reset()` clears viewer choice. `viewerSpeed=null`. Good.

Need `reset()` maybe should reset paused? Not specified. Leave.

Need `reset()` should set rocket on pad. Physics variables. Visual update next frame. Good.

Need `reset()` trail emptied same array. yes.

Need `step(dt)` any dt. If dt negative? We ignore integration but push trail. Fine.

Need `step(dt)` with dt huge and altitude goes high. While loop. Fine.

Need `state().acc` net vertical acceleration. We set ay. At t=0 before step 2.943. Good.

Need `state().vel` vertical velocity. Good.

Need `state().alt` altitude. Good.

Need `state().pitch`. Good.

Need `state().t`. Good.

Need `state().speed`. Good.

Need `trail` world points. We use y=2+alt (base). Good.

Need `window.__rocket.paused` when true render loop no step. yes.

Need `window.__ready` after first frame. yes.

Need no external assets. yes.

Let's write final code. Need be careful with template literals in shader strings. Use backticks. No `${}` inside except maybe. Fine.

Potential TS issue: `THREE.ShaderMaterial` parameters `toneMapped` is not in ShaderMaterialParameters? It extends MaterialParameters which has toneMapped? I think `toneMapped` is in MaterialParameters. Yes.
Potential TS issue: `fog` property in ShaderMaterialParameters? MaterialParameters has fog? Yes.
Potential TS issue: `depthTest` in MaterialParameters. Yes.
Potential TS issue: `blending` type. `THREE.AdditiveBlending`. Good.
Potential TS issue: `side: THREE.DoubleSide`. Good.
Potential TS issue: `new THREE.CylinderGeometry(...).translate(...)` returns BufferGeometry? `CylinderGeometry.translate` returns this? BufferGeometry.translate returns this. Good.
Potential TS issue: `new THREE.OctahedronGeometry(0.28,0)` exists. Good.
Potential TS issue: `new THREE.IcosahedronGeometry(1,0)`. Good.
Potential TS issue: `InstancedMesh` generic? `new THREE.InstancedMesh(bushGeo, bushMat, bushCount)`. Good.
Potential TS issue: `bushes.count = idx;` count property. Good.
Potential TS issue: `dummy.rotation.y` etc. Good.
Potential TS issue: `ctx.arc` etc. Good.
Potential TS issue: `ctx.font` string. Good.
Potential TS issue: `THREE.CanvasTexture` constructor. Good.
Potential TS issue: `tex.colorSpace = THREE.SRGBColorSpace;` property exists. Good.
Potential TS issue: `renderer.outputColorSpace = THREE.SRGBColorSpace;` exists. Good.
Potential TS issue: `renderer.toneMapping = THREE.ACESFilmicToneMapping;` exists. Good.
Potential TS issue: `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` exists.
Potential TS issue: `sun.shadow.mapSize.set(2048,2048);` mapSize is Vector2. Good.
Potential TS issue: `sun.shadow.camera.left` etc. DirectionalLightShadow camera is OrthographicCamera. Good.
Potential TS issue: `sun.shadow.normalBias` exists. Good.
Potential TS issue: `scene.fog = fog;` type Fog | FogExp2 | null. Good.
Potential TS issue: `const fog = new THREE.FogExp2(...)`; `fog.density`. Good.
Potential TS issue: `starMat` inferred PointsMaterial. Good.
Potential TS issue: `trailGeo.getAttribute('position') as THREE.BufferAttribute`. Good.
Potential TS issue: `attr.array as Float32Array`. Good.
Potential TS issue: `smokeGeo.getAttribute('position') as THREE.BufferAttribute`. Good.
Potential TS issue: `smokeGeo.getAttribute('size')` etc. Good.
Potential TS issue: `smokeParticles.find(q => !q.active)` returns possibly undefined. Check.
Potential TS issue: `p.color.setRGB`. Good.
Potential TS issue: `p.pos.addScaledVector(p.vel, dtSim)`. Good.
Potential TS issue: `Math.max(0, 1 - 0.7 * dtSim)`. Good.
Potential TS issue: `smokeAccumulator` let. Good.
Potential TS issue: `guard` limit. Good.
Potential TS issue: `cameraTarget` const declared after updateVisuals? Function declaration references. TS may complain "Block-scoped variable 'cameraTarget' used before its declaration"? In TypeScript, using a `const` before declaration inside a function body is allowed? Example `function f(){ console.log(x); } const x=1;` TS may error "Block-scoped variable 'x' used before its declaration" only if used in initializer? Actually TS allows function declarations to reference later variables? Let's recall: `function foo() { console.log(bar); } const bar = 1;` compiles. Yes, because function not executed immediately. It may not error. But to be safe, declare `let cameraTarget: THREE.Vector3;` early? But need initialize. Could declare `const cameraTarget = new THREE.Vector3(0,30,0);` near camera creation, before updateVisuals. Let's do that. Similarly `dataEl` could be declared before updateVisuals? Overlay created after. Could declare `let dataEl: HTMLDivElement;` early and assign later. But function reference okay. To avoid any potential, declare `let dataEl: HTMLDivElement;` near top and assign later. But `const dataEl` later with same name conflict. Use `let dataEl: HTMLDivElement;` at top, then `dataEl = document.createElement('div');` later. Good. Similarly `cameraTarget` can be const near camera. Let's do cameraTarget near camera. `const cameraTarget = new THREE.Vector3(0,30,0);` after camera. Then updateVisuals uses. Good.
`plumeUniforms` declared before updateVisuals? Rocket section before updateVisuals. Yes.
`fog` declared before updateVisuals. Yes.
`starMat` before. Yes.
`trailGeo` etc before. Yes.
`smokeGeo` before. Yes.
`sky` before. Yes.
`rocket`, `plume`, `plumeLight` before. Yes.
`dataEl` let at top, assigned before animate. Good.
`camera` before. Good.
`composer` before animate. Good.
`bloomPass` before onResize? onResize function declaration can reference later. Called after. Fine.
`renderer` before. Good.

Need `let dataEl: HTMLDivElement;` at top. Then later `dataEl = document.createElement('div');`. Good.
Need `const speedButtons` at top. Good.

Need `updateSpeedButtons` function before reset. Good.

Need `clearSmoke` function declaration after smoke. updateVisuals calls. Good.

Need `resetVisualsFlag` set true. Good.

Need `cameraTarget` near camera. Good.

Need `const clock` near animate. Good.

Need `let firstFrame = true;` near animate. Good.

Need `window.__scene = scene;` etc before animate. Good.

Potential TS issue: `dataEl` used before assigned? Definite assignment analysis? `let dataEl: HTMLDivElement;` then assigned later before animate. TS may not complain because used in function. Fine. Could use `let dataEl: HTMLDivElement | null = null;` then updateVisuals needs non-null. Better `let dataEl: HTMLDivElement;` and assign. TS strict property? Local variable used before assigned in function? It might not track. Fine.

Need `speedButtons` const. Good.

Let's write final. Ensure code block only. No explanations.

Double-check shader strings compile GLSL:
Sky vertex:
```
varying vec3 vWorldPosition;
void main() {
  vec4 worldPosition = modelMatrix * vec4(position, 1.0);
  vWorldPosition = worldPosition.xyz;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
```
Fragment:
```
uniform float uAltitude;
uniform vec3 uSunDirection;
varying vec3 vWorldPosition;
void main() {
  vec3 dir = normalize(vWorldPosition - cameraPosition);
  float h = clamp(dir.y, -1.0, 1.0);
  float horizon = pow(1.0 - max(h, 0.0), 4.0);
  vec3 zenith = vec3(0.10, 0.32, 0.72);
  vec3 horizonCol = vec3(0.72, 0.82, 0.90);
  vec3 col = mix(zenith, horizonCol, horizon);
  float sun = max(dot(dir, normalize(uSunDirection)), 0.0);
  col += vec3(1.0, 0.85, 0.60) * pow(sun, 64.0) * 0.9;
  col += vec3(1.0, 0.90, 0.70) * pow(sun, 8.0) * 0.15;
  float space = smoothstep(50000.0, 100000.0, uAltitude);
  col = mix(col, vec3(0.0), space);
  if (h < 0.0) {
    col = mix(col, vec3(0.04, 0.10, 0.18), clamp(-h * 3.0, 0.0, 1.0));
  }
  gl_FragColor = vec4(col, 1.0);
}
```
Good.

Plume vertex:
```
varying vec2 vUv;
void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }
```
Fragment:
```
uniform float uTime;
uniform float uIntensity;
varying vec2 vUv;
void main(){
 float y = vUv.y;
 float flick = 0.85 + 0.15 * sin(uTime * 37.0 + y * 20.0) + 0.08 * sin(uTime * 61.0 - y * 13.0);
 vec3 hot = vec3(1.0, 0.95, 0.75);
 vec3 mid = vec3(1.0, 0.55, 0.12);
 vec3 col = mix(mid, hot, smoothstep(0.1, 0.9, y));
 float alpha = smoothstep(0.0, 0.12, y) * (0.55 + 0.45 * y) * flick * uIntensity;
 gl_FragColor = vec4(col * 2.2, alpha);
}
```
Good.

Smoke vertex:
```
attribute float size;
attribute float alpha;
attribute vec3 color;
varying float vAlpha;
varying vec3 vColor;
void main(){
 vAlpha = alpha;
 vColor = color;
 vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
 gl_PointSize = size * (500.0 / max(1.0, -mvPosition.z));
 gl_Position = projectionMatrix * mvPosition;
}
```
Fragment:
```
uniform sampler2D uTexture;
varying float vAlpha;
varying vec3 vColor;
void main(){
 vec4 tex = texture2D(uTexture, gl_PointCoord);
 gl_FragColor = vec4(vColor, tex.a * vAlpha);
}
```
Good. Note `color` attribute name may conflict with built-in `color` if vertexColors? ShaderMaterial doesn't inject. Fine.

Need `smokeMat` `vertexColors`? No, custom attribute. Good.

Need `smokeGeo` color attribute values. Good.

Potential issue: `gl_PointSize` with `size` 0 for inactive, alpha 0. Fine.

Need `smoke` points frustumCulled false. Good.

Need `trailPoints` PointsMaterial with map and `alphaTest:0.01`. Good.

Need `starMat` vertexColors true. Good.

Need `starGeo` color attribute. Good.

Need `stars` positions. Good.

Need `earthTex` drawing. Good.

Let's write code now. Ensure no missing semicolons? TS okay.

One more thing: `updateSpeedButtons` uses `b.dataset.speed` string. `Number(...)`. Good.
Need `viewerSpeed` null. `v===viewerSpeed` false. Good.

Need `setViewerSpeed` function declaration. Good.

Need `resetPhysics` calls `updateSpeedButtons` before function declaration? Function declaration hoisted. Good.

Need `window.__rocket` set before `speedButtons`? speedButtons declared before. Good.

Need `rocketApi` object `paused: false`. Good.

Need `state` method returns `speed: getSpeed()`. Good.

Need `trail` array same. Good.

Need `step` method `stepPhysics`. Good.

Need `reset` method `resetPhysics`. Good.

Need `window.__rocket` any. Good.

Need `window.__scene` etc. Good.

Need `window.__ready` after first frame. Good.

Let's produce final.