We need produce single TypeScript file, no imports other than three/addons. Need carefully implement all. Need compile strict. Need create renderer etc. Need window __rocket with exact API. Need physics. Need visuals realistic with procedural canvas textures no external assets. Need one TS block only. Need no external network. Need handle complexity. Let's reason deeply and produce robust code.

We need write entire scene.

Important constraints:
- import * as THREE from 'three';
- addons from 'three/addons/...'; Need use OrbitControls? Not necessary, viewer camera travel. Could use EffectComposer, RenderPass, UnrealBloomPass, Sky? Sky addon requires shader. Could use Sky from 'three/addons/objects/Sky.js'. But if use Sky, atmospheric scattering. Need dynamic sky from altitude; Sky is physically based scattering; can adjust turbidity, rayleigh, mie, sun position. For black at 100 km, maybe Sky not black enough? We can custom sky shader driven altitude. But requirement e.g. Sky addon or own shader. We can implement custom sky dome shader with gradient and stars. More control. Need bloom for flame. Use EffectComposer, RenderPass, UnrealBloomPass from addons. Also maybe OutputPass. Need compile. Use EffectComposer. For strict TS, addons modules have types? three includes types? Modern three has types via @types/three? Usually package three has types. Addons types present. Need use import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'; RenderPass, UnrealBloomPass, OutputPass. Maybe Sky addon. Need check exact exports. We can avoid addons except postprocessing. Requirement addons from three/addons if add. Use those.

Need no external assets. Canvas textures generated.

Need launch scene 70m tall, 3.7m diameter, mass 550k, etc.

Physics model:
Constants g0, R, m0, dry.
Thrust T = 1.3*m0*g0 = ~7.01e6 N, limited to 3*m*g0 (throttle), zero after burn. Burn 200s. mass linearly from m0 to dry during burn. If speed etc no effect on physics. Need thrust maybe thrust at liftoff exactly T; as mass decreases T constant? "Thrust: T = 1.3 * m0 * g0 (thrust-to-weight 1.3 at liftoff), limited to 3 * m * g0 (throttle) and zero after the burn." Ambiguity: thrust commanded T constant nominal, limited by max 3 m g0. Since T ~7M, max 3*m*g0 at liftoff 16M, as mass decreases max decreases; T stays 7M until max below? At dry m=220k, max 6.47M, so limited near end. Good. Could have nominal throttle maybe thrust based on mass? They say T = 1.3*m0*g0 constant. Use min(Tnominal, 3*m*g0) during burn; zero after. Note if min. At t=200 thrust zero but mass dry after burn.

Vertical and horizontal accelerations: thrust direction pitch from vertical. h altitude. Need coordinate. We'll simulate altitude and horizontal position along x? Launch pad coordinates world. Rocket path: x horizontal, y altitude, z perhaps. Use vertical y. Pitch angle from vertical; horizontal thrust x component = T/m * sin(pitch), vertical thrust = T/m * cos(pitch). Gravity only downward (flat Earth for motion). Horizontal no drag? not specified, no drag. Accelerations:
a_y = T*cos(pitch)/m - g(h)
a_x = T*sin(pitch)/m
Integrate. Pitch function:
0 at t<=10, then gravity turn grow to ~0.5 rad at 150s never decreases. Could use smoothstep after 10 to 150: p=0.5*smoothstep(10,150,t), clamp t>150. It never decreases. At 200 burn pitch remains .5. Good. Need integrate pitch over substeps? pitch is function of time; integrate acceleration. vertical acceleration net = a_y (gravity and thrust). State returns acc net vertical. Note at t=0 on pad? If acc >0, starts moving. "rocket cannot go below pad." altitude starts 0. Need pad contact until thrust > weight. But liftoff TWR 1.3 so immediate. We can allow alt = max(0, alt + ...). If alt hits 0 and vy<0 set vy=0. If on pad before liftoff maybe acceleration? We can handle.

Fixed substep <=0.02. step(dt): advances simulated time by dt seconds any dt using substeps. Need maybe handle huge dt. Use while remaining >0, h = min(0.02, remaining). Update mass? Burn mass linear with t. Use current time. Need integrate. At each substep compute pitch at current t? Could use at t+h/2. Need state t. Trail one point per step call, not per substep. append after step. If reset empties same array. step adds point. But if dt huge and substeps, trail one point. Need preserve array identity. reset trail.length=0. Step push {x: rocket.x, y: rocket.alt, z: rocket.z}. However trail coordinates world points. Use actual position. Good.

Trail should be visible white contrail. One point per step call. With speed 30, step per frame maybe dt*speed up to 1; points sparse? At 30x and frame 1/60 -> 0.5 s per frame; trail line many? At 10s default 0.16 s. At 30 x 0.5 s; maybe enough. Contrail geometry dynamic line with Points? Use Line2? Three LineBasicMaterial linewidth ignored. Could use tube? Need white contrail visible. Better use THREE.Line with LineBasicMaterial (1px) plus additive/transparent maybe. At high altitude 70m? We can create wide ribbon geometry from trail with camera-facing? Need robust. Or use a Line with material opacity 0.8 and additional points? Maybe use custom shader points? We can make a "contrail" as a tube geometry updated? Updating TubeGeometry each frame expensive but okay? Need one per step? Simpler: Use THREE.Line with LineBasicMaterial color white, opacity 0.75. Not thick, but okay. Could additionally use a Points cloud along trail with soft sprites, size attenuated, and perhaps 1px line. We can implement dynamic BufferGeometry positions from trail and use Line. At high altitude, white contrail. Could use a Mesh ribbon: Build two vertices per trail point offset perpendicular in screen? Need camera-dependent, more complex. Points with soft sprite maybe enough. Use both Line and Points with procedural circle texture (canvas). Points material size 12, opacity .3, transparent, depthWrite false. Need avoid explosion of trail length. Keep maybe last 2000? Requirement trail array of world points one per step, should not truncate? Could be long mission ~400s; at 60fps 10/30 speed points maybe 1200. Fine. But if step with arbitrary dt? 1000 max? Need keep full? "trail array of {x,y,z} world points of the rocket, one per step() call" implies should not discard. Could be many; fine.

Physics window.__rocket object. Need speed variable 1 or 10 or 30. "It is 1 for liftoff (t < 10 s) and then 10, unless viewer chose speed keys 1,2,3 (and three buttons) set x1,x10,x30. state().speed returns current value; reset() clears viewer's choice." So effective speed function: viewerChoice = null default; auto speed = t < 10 ? 1 : 10. If choice set, use choice. reset clears. State speed current value. Need speed after reset default auto 1 because t=0. At t>=10 10. Buttons maybe three buttons HTML? "and three buttons" but page has no other HTML? We can create buttons dynamically via document.createElement and append to body? It says page has no other HTML, but we can create overlay UI ourselves via DOM. Yes create overlay div and buttons in JS. Need speed overlay. Three buttons. Keys 1,2,3. Maybe display. Need responsive.

Render loop: setAnimationLoop. Use clock or performance elapsed. dt = Math.min((now-last)/1000, 1/30)? Requirement render loop calls step(min(delta, 1/30) * speed) when not paused. Need if delta > 1/30 clamp then multiply. Could use THREE.Clock. "Motion must use delta/elapsed time, not frame counts." Use clock.getDelta. Need call step exactly. Renderer setAnimationLoop(() => { const dt = Math.min(clock.getDelta(), 1/30); if (!paused) rocket.step(dt * speed); update...; composer.render(); first frame __ready=true }). But "speed is current value" after step? If speed changes at t>=10 inside step, the multiplication occurred based on previous speed. Fine. Could query speed before. Reset doesn't reset clock? okay. Need after first frame set ready.

Need camera: low near pad looking up at liftoff; once rocket clears tower viewer travels with it, close within ~100m. Smooth. Need define camera mode based on altitude/clear. Tower height maybe 80m. When rocket altitude > tower height? "once rocket clears tower" maybe alt > 90. Then chase camera. Smooth transition. Could interpolate camera position/lookAt each frame. At liftoff initial camera near pad e.g. (40, 6, 60) looking at rocket. Need low camera. Ground plane at y=0. Camera y ~4? On pad. Need see rocket and pad. Tower next to rocket, maybe height 80. Need camera avoid ground. We can set initial camera position (45, 5, 65) looking at rocket y 20. As rocket rises, low camera maybe track? Requirement low camera near pad looking up at liftoff; once clears tower, chase. We can keep initial camera fixed until alt>110 then transition. But low camera sees rocket leave. For realism, maybe camera at (55, 5, 75) with FOV 55. Rocket 70m tall at 100m distance fits? height 70m, camera at 6m, look at y=30; FOV 55 vertical, distance ~100, height visible ~100; okay. Need tower. Then chase. Smooth.

Chase camera: close to rocket within 100m. Need view coast, curve Earth, space. We can offset camera by e.g. vector behind/up relative to velocity/rocket. But rocket is tall, camera close. Need position maybe rocket position + (-? along x?) Need see rocket. Rocket axis vertical at all times? Rocket pitch? We can rotate model along path? The rocket physics pitch is thrust angle from vertical; model should tilt by pitch? For launch realistic, rocket tilts downrange. But visual coordinates: physics horizontal x and vertical y; z fixed. We can orient rocket so its long axis tilted pitch around z. The rocket model group at position (x, alt, z). If its local Y axis is nose, pitch angle from vertical: rotate around Z by pitch? For pitch positive x horizontal direction? If rotating around z by pitch, local y becomes (-sin? Let's check THREE rotation around z: vector (0,1,0) -> (-sin θ, cos θ, 0). That would tilt left if positive. We want thrust x positive sin. Use rotation.z = -pitch, local y -> (sinθ, cosθ,0). So rocket tilts positive x. Physics horizontal x = integral T sin(pitch). Good. But at t=0 vertical.

Need maybe rocket moving downrange x. Ground: Need huge ground and ocean. Rocket can go far x as physics continues. Camera follows. Need world objects relative. Ground extends maybe large plane 20km? Rocket horizontal after 200s maybe? Let's estimate horizontal acceleration ~0.5*T/m? At t 150 m ~? mass 550k to? 200s linear => 1.65k kg/s; at 150 m 302.5k, T 7M, a_x = 7M*0.48/302k=11.1 m/s^2. Over 140s average maybe 5; x maybe ~30-50 km. Camera at 100m; ground plane can be 100km? Need Earth curvature not modeled ground, but sky altitude. Could use ground plane 200km and ocean. At x 50 km still on ground. "coast" at pad, ocean on horizon behind pad. Need rocket downrange over ocean maybe x positive? We can orient: pad near coast, ocean to +x? Then rocket flies over ocean after downrange. Ground plane split: land west (x<0 maybe) and ocean east (x>coastX). Rocket x positive over ocean. Camera sees coast at launch. Good. Set pad at x=0, coast at x maybe 1500? Rocket flies toward x positive and after some seconds over ocean. Ground/land with green scrub to x< maybe 600. Ocean plane from x=600 to huge. But launch pad should be on coast with ocean horizon behind pad? If camera looks toward +x? Let's set camera at x=-120, z=160 looking toward rocket at (0, 25, 0); ocean behind rocket? "Atlantic Ocean on horizon behind pad" from camera viewpoint. If camera at (-100, 5, 150) looking to +x? Ocean at x>800 behind rocket? Could be. We can create land on x<900, ocean x>=900. Camera sees ocean horizon in background if looking +x. Need camera near pad. Pad at x=0, z=0. Tower at x maybe -12, z=0? Rocket at (0, 35? local y base). Launch pad top y maybe 2? Need rocket base on pad at y? State alt is altitude relative to pad? Rocket base at y = padTop + alt? Need alt in state is altitude (m) from pad maybe 0 at liftoff. Render rocket position y = padHeight + alt. But camera chasing should use alt. Physics alt from 0. World y rocket base = alt + padY. Let padY = 3? Concrete pad top y=2.0. Rocket model bottom at local y=0? Use group. State alt=0 at pad. Then rocket group y = padY + alt. Trail points should world points maybe rocket position. Use x, y=padY+alt, z=0. State alt altitude. Fine.

Need rocket ~70m tall. Build group with cylinders. Body radius 1.85, length maybe 70. Fairing nose top. Need realistic. Model from local y=0 engine bottom to 70. Engine section etc. Use PBR materials. Canvas texture markings with flag/lettering on body. Need generate canvas texture; no external. Body mesh cylinder with map? A cylinder maps wrapping texture. We can draw white base with dark bands? Need visible interstage and darker band. Could use separate meshes:
- engine section: cylinder radius 1.85 length 3 at bottom, darker material.
- first stage body white cylinder length ~40 from y=3 to 43.
- interstage dark band length 2 at y=43.
- second stage white cylinder length ~12.
- fairing/nose: cone? Falcon 9 fairing ogive. Use LatheGeometry or cone. Need 70m total. Rocket diameter 3.7. Could make cylinder body + ogive fairing via Lathe. Maybe body: first stage 40m, second stage 12m, payload fairing 18m including ogive. Total 70. Need interstage band.
- engine nozzles: nine Merlin-like nozzles (8 around + center) using cone/cylinder, dark. Need engine section with nozzles visible at bottom. Add grid fins? landing legs? Not necessary but realism. Add 4 grid fins near top of first stage maybe dark metal boxes? Falcon 9-like. Add raceway conduit strip.
- markings: CanvasTexture on body. A single body cylinder can map texture repeating? Need white body with flag and "FALCON 9" lettering. Cylinder UV wraps. Draw canvas 1024x1024 white with black text and US flag and maybe "SPACEX". Wrap around. Need appear. Use body cylinder length 40, circumference 11.6. Texture aspect should wrap. Draw flag at left/middle, lettering vertical? Could just draw "FALCON 9" horizontally. On cylinder, texture repeats maybe. Need one map. We can create white canvas with subtle panel lines, "FALCON 9" and flag. Use as map on first stage cylinder. Also second stage maybe same? Could use white material with markings.

- Physically based materials: MeshStandardMaterial roughness/metalness.

Pad:
- concrete slab with procedural texture generated canvas. Use CanvasTexture on plane/box. Need flame trench: dark trench cut? Can't CSG. Build pad with two slabs separated by trench, plus walls. A concrete pad maybe 80x80 with trench along x? Rocket at center, flame trench extends along z or x. Need camera. Let's define pad top y=2, size 90x70. Flame trench through center along z? If exhaust goes down then out sideways. Build concrete slabs around trench using boxes. Maybe pad base huge concrete at y=1.6, with dark trench rectangle 12 wide along z from z=-40 to 40, x=-6 to6. But rocket exhaust at center needs flame trench opening. Place two side slabs at x<-6 and x>6? Actually trench along z centered x=0 width 12. Build concrete boxes left/right; a back? Use dark floor below at y=0.2. But rocket base at y=3? Exhaust goes to ground. Need flame trench.

- launch tower: lattice/umbilical tower next to rocket, tall. Need build from cylinders or boxes. Use Group at x=-15? A lattice tower 80m tall with four legs, cross braces, platforms, umbilical arms. Need materials. Many small geometry but okay. Need lightning masts tall around pad maybe 120m, with thin cylinders and lattice? "tall lattice lightning-protection masts". Build 3 or 4 masts around pad at corners with lattice segments and top. Could be simple tapered lattice towers.

- roads and low buildings: procedural. Roads as dark strips on ground, low buildings as boxes with roofs. Vegetation scrub: instanced low shrubs or procedural ground texture with green. Need no too heavy. Use InstancedMesh for shrubs maybe 1000. Use canvas ground texture green/brown. Low buildings. Need Florida coast.

- Ocean: plane with blue material, maybe shader with gentle waves? Need horizon. Use large plane at y=0 from x=coast to 10000 etc. Could use a simple MeshStandardMaterial blue roughness .2, maybe with normal? No external. Could procedural normal canvas? Use canvas texture for waves? Maybe use custom ShaderMaterial with noise? But PBR requirement for main. Ocean can MeshPhysicalMaterial with blue. Add subtle specular. Use a large plane. Need maybe white horizon fog.

- sky: Need from blue at ground to black at 100km, stars above 70km. Use custom sky sphere shader that blends horizon blue to zenith black based on altitude? Requirement drive from rocket's altitude. Use large sphere around camera? If sky sphere fixed at origin radius e.g. 1,000,000, camera moves only 100km; can center sky on camera each frame, scale? Use ShaderMaterial with uniforms cameraAltitude, sunDirection, horizonColor etc. Vertex shader world direction. Fragment computes gradient based on view direction y and altitude. Need stars appear above 70km. Could add stars as Points on a huge sphere and opacity based altitude. Sky shader also can include procedural stars? Easier separate star field. Need no external. Create BufferGeometry points with random directions on sphere radius 900000 maybe, additive. Update material opacity based on altitude. Stars visible above 70 km. Need ensure not occluded by sky dome? If sky sphere radius maybe 900000, stars at 950000 with depth? Use render order. Better sky dome at radius 500000, stars at 400000 inside? Sky material depthWrite false, stars depthTest false? Use separate star sphere material depthWrite false, opacity. Could render stars always but fade. Need stars in sky visible when sky dark. Points on huge sphere centered on camera. Use 2000 stars. If sky dome radius 500000, star sphere radius 480000 inside with depthTest false? Need sky rendered background first; stars transparent after. Set sky material depthWrite false, side BackSide. Stars depthWrite false, depthTest false, renderOrder maybe 1. If depthTest false they draw over everything unless transparent and renderOrder? Better stars depthTest true? If sky dome radius 1000000 and stars at 900000, sky behind them; stars depthTest true will be occluded by other geometry (fine) but sky writes depth? depthWrite false. Good. Center both on camera? If stars fixed in world at large radius, as camera moves 100km, parallax small relative to 1e6; okay but direction changes? We can update star group position to camera position each frame to stay distant. Sky sphere center camera. Need star directions relative camera. Use Points geometry positions on sphere. Set group.position = camera.position each frame. sky dome position camera.position. Good. Sky shader uses local position normalized. Need world direction from vertex. If sphere centered at camera, local position direction = world view. Shader vWorldDir = position? Use position normalized because model centered; but modelMatrix includes camera. If material with side BackSide, vDir = normalize(position) in object coords. Then fragment uses vDir.y. Camera up? fine. Need include sun. Uniform camera altitude.

Sky shader:
vertex: varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }
fragment:
uniform float altitude; uniform vec3 sunDir; maybe float time? 
float h = clamp(altitude/100000.0,0,1);
vec3 horizonColor = mix(vec3(0.55,0.72,0.85), vec3(0.02,0.05,0.12), smoothstep(0.0,0.8,h)); // near horizon hazy.
vec3 zenith = mix(vec3(0.1,0.35,0.75), vec3(0.0,0.0,0.005), smoothstep(0.05,1.0,h));
float y = clamp(vDir.y,0,1); maybe sky below horizon? use ground? sky sphere lower half may be occluded. Use gradient.
float sunGlow = pow(max(dot(vDir, sunDir),0.0), 64.0)*...
Color = mix(horizon, zenith, pow(y,0.6)); Add sun.
Need stars above 70 km. Could also add procedural stars in shader? Separate. At 70-100 km stars appear. Use starOpacity = smoothstep(70000,100000,alt). Stars clearly above 100km. Use star Points opacity. Need if star points behind? Good.

Sun: directional light with shadows. Need shadows. Use directional light position relative? If rocket travels high, shadows become irrelevant. Sun position e.g. (0.5, 0.7, -0.3) * 5000? For ground. Set DirectionalLight position ( -3000, 4000, 2000) target 0. Shadows camera around pad maybe -200..200. Need cast shadows from rocket/tower. But as rocket leaves, shadow map follows? Could update shadow camera target/position? Could keep pad shadow only. Requirement shadows from sun. At pad yes. Use PCFSoftShadowMap. DirectionalLight castShadow, shadow map 2048, camera left/right ±200 top/bottom ±200 far 10000. Rocket at y=0. Need body castShadow. At altitude camera near rocket, shadows not important. Could reposition directional light target to rocket? But then shadows on nothing. Keep. Need renderer physically correct? `renderer.outputColorSpace = THREE.SRGBColorSpace`, toneMapping ACES, exposure maybe 1.1. Use ACESFilmicToneMapping. `renderer.shadowMap.enabled=true`.

Bloom: Use EffectComposer. Need if composer uses pixel ratio? `composer.setPixelRatio`? EffectComposer has setPixelRatio. Use renderer size. On resize set composer.setSize(width,height). Bloom strength maybe 0.8, radius 0.5, threshold 0.9. Need flame bright. Use MeshBasicMaterial with color >1? Could set emissive. Bloom threshold 0.8. Use `UnrealBloomPass(new THREE.Vector2(w,h), 0.9, 0.6, 0.8)`. Need final OutputPass? If renderer tone mapping ACES and composer, RenderPass renders to target; UnrealBloom; OutputPass handles tone mapping? In three r160+, OutputPass applies tone mapping and color space. If renderer.toneMapping set, RenderPass may not tone map? Actually renderer applies tone mapping in materials? Postprocessing might apply? OutputPass recommended. Could use OutputPass. Need import. Use `OutputPass` maybe available. If not compile? three addons includes. We'll use. Alternatively no OutputPass to avoid. But with EffectComposer and renderer tone mapping, RenderPass render target likely tone mapping applied? It might. Use OutputPass safe. Need check version. Three r? package may latest. `three/addons/postprocessing/OutputPass.js` exists since r152. Fine.

Need procedural textures:
- concrete canvas: create 512x512 noise with lines, stains.
- ground: green/brown scrub with patches, maybe 512 texture repeated.
- vegetation: maybe instanced shrubs; use canvas for bush? Could use simple cone/icosahedron with green material. "procedural textures for concrete, ground and vegetation." Need vegetation texture. Create leaf/scrub alpha texture on canvas? Use sprites? Could make InstancedMesh of low-poly bushes with MeshStandardMaterial color and roughness. To satisfy texture, create a canvas with green speckles and use as map on bush geometry? Maybe easier: create bush geometry IcosahedronGeometry and material with generated "vegetation" texture? Texture on low poly maybe. Or create ground with vegetation texture enough? Requirement explicitly "procedural textures (canvas or shader) for the concrete, the ground and the vegetation." We'll generate a vegetation texture canvas and apply to instanced bushes maybe as map. Could use alpha? But no transparent maybe.

Need clouds: large billowing white steam/smoke. Use many sprites/soft particles. Need procedural soft circular texture canvas. Use THREE.Sprite? Many sprites individually can be expensive but okay maybe 200. Need animation: spawn at pad/flame trench, roll sideways along ground then rise. We need simulate in render with elapsed delta. Could use Points with custom shader and per-particle attributes, or sprites. Many soft particles 300 sprites with SpriteMaterial map. Need dynamic updates; each sprite object with velocity, age, life, scale. Could be heavy but fine. But sprites all share material? Need per opacity/scale? SpriteMaterial opacity shared; can vary via color? Better use Points with custom ShaderMaterial and per-point size, opacity. Use BufferGeometry positions, sizes, opacity? Shader material with soft circle. Need billboard points. That can be many (500) and efficient. But need no external. Create canvas radial gradient texture, PointsMaterial with map, transparent, depthWrite false, vertexColors? Per point opacity not supported by PointsMaterial unless custom shader. Could use custom ShaderMaterial:
attributes: aSize, aOpacity, aColor? positions. vertex: gl_PointSize = aSize * (scale / -mvPosition.z); maybe clamp. fragment: texture2D(uMap, gl_PointCoord) * vec4(color, aOpacity); blend. Need account pixel ratio. Use `gl_PointSize = aSize * uPixelRatio * (300.0 / -mvPosition.z);` Need perspective. Could also use sprite material with per sprite opacity via `material` clone per? Many clones bad. Use custom points. Need fog? Shader material not affected by scene fog; could incorporate haze? For clouds at pad, okay. Need update positions.

Particles: smoke from pad and flame trench. Need physical movement:
- Steam puffs: spawn near base at y=padTop, x around 0, z around 0, initial velocity outward from trench along ±z or x, with speed 5-20 m/s. Gravity/buoyancy. As age increases, upward acceleration, expand. Need "roll sideways out of flame trench along ground then rise." We can create puffs starting at trench exit maybe z=-35? Trench along z; exhaust out to z ±? Place puffs along trench, velocity mostly z outward, then buoyancy. Need large billowing. 500 particles. Each particle: position, velocity, age, life, size, seed. Update with dt. On spawn while rocket thrust active? After liftoff? Could spawn initially; at t=0 rocket on pad and engines lit? The render loop starts. Physics starts. We can have plume active always before burn? But at t=0, yes engine lit. Need smoke. As rocket ascends, spawn maybe from pad until alt < 200? Also from rocket plume? Contrail. For liftoff, large smoke clouds. Could continuously spawn 4 per frame? But frame-dependent; use accumulator with elapsed time. Need time-based. Use emission rate per second (e.g. 40/s) using accumulator. Max 600 particles. Use Float arrays. Need spawn at pad / trench, velocities outward along z and x. At t=0 to maybe 20s spawn. After alt > 100, maybe reduce. Could have smoke linger. Need puffs update with dt. Use time. Each particle has age, life, size0, size1, baseColor? white. Use `uTime`? We can update positions CPU.

Need plume:
- At nozzles, a blinding white-yellow core fading to orange. Need mesh cone/flame. Build flame group attached to rocket bottom. It should scale with air density and maybe altitude. Need at liftoff plume long maybe 30-60m. As air thins, grows longer/wider. Use nested cone meshes with additive blending, emissive/basic materials. Need bloom. Could create flame as 3 cones:
  - core: ConeGeometry radius 0.8, height 8, material MeshBasicMaterial color (1,1,0.9) transparent, opacity .95, blending Additive, depthWrite false.
  - inner orange: cone radius 1.8 height 20, color orange, opacity .7.
  - outer: radius 2.8 height 35, color yellow/orange, opacity .35.
  - maybe mach diamonds: small glowing cones/rings along center with alternating. Use MeshBasicMaterial white, additive, small octahedra or rings. Animate.
Need flame pointing downward: ConeGeometry oriented along Y by default; rocket local Y up. Cone apex at top? ConeGeometry has base at -height/2, apex +height/2. Need flame from nozzle down: use group at y=0; cone rotated π? If cone default apex top, base bottom. We want wide at nozzle (base at 0) and narrow tail down? Actually plume wider at nozzle, expands? For visual flame cone from nozzle downward: base at y=0 radius 2, apex at y=-height. Use ConeGeometry(radius, height, ...) then translate y=-height/2? Let's set geometry ConeGeometry(1.8, 30, 16, 1, true); by default apex at +15, base -15. If position y=-15, apex at 0, base at -30. That gives point at nozzle, not. We want wide at nozzle, narrow at bottom? Real exhaust expands then narrows? Usually plume bright core from nozzle then expands, so use CylinderGeometry? Could use cone with base at nozzle and apex down: rotate X π? Default apex top, base bottom. Rotate Z π flips apex to bottom, base top. Then position y=-height/2, base at 0, apex -height. Good. Use `geometry.rotateZ(Math.PI)`? In three, cone along y. We can set mesh.rotation.z=Math.PI. Then apex bottom, base top. Place mesh at y=-height/2? Rotated cone centered origin: base at y=+h/2? Let's compute default cone: apex y=h/2, base y=-h/2. Rotate z pi: apex y=-h/2, base y=+h/2. Mesh position y=-h/2 => base at 0, apex -h. Good. So use mesh.rotation.z=Math.PI; mesh.position.y=-height/2. Scale group dynamic. But if group scaled, position? Build group at rocket local y=0. Add cone mesh with its own y. Then scale group maybe. Need update material opacity flicker.

- Flickering light: point light at nozzle or plume. Attach PointLight with color warm, intensity variable, distance 300, decay 2. Add maybe two. Need shadows? PointLight castShadow false. It lights pad and rocket. Need intensity huge? Three r155 physically correct lights? Use intensity e.g. 5000? In three, point light intensity in candela; distance. Could set 20000. Use no physically? r155 lights use physical units? Need test mentally. Directional intensity 3. Point light with decay 2 and intensity maybe 100000. At 50m, intensity/d^2 ~40; too high. Use 5000 -> 2. But tone mapping. Could set 2000. Need visible. We can flicker 0.7-1.3. Color #ffd28a. Need also spot? Add one.

- Plume grows as air thins: compute air density factor = exp(-alt/8000) maybe. Scale length = base * (1 + 1.5*(1-density)) and radius etc. At high alt >50km huge 100m. But bloom. Need clamp. Use factor = 1 + 2.2*(1 - exp(-alt/20000)). At 100km huge 3.2. Rocket camera close 100m, plume length 30*3.2=96, good. At space plume visible. Flame color maybe.

- Need engine section nozzles attached. Flame group should remain at bottom of rocket. As rocket rotates, group rotates. Good.

- Need engine exhaust from multiple nozzles maybe one combined plume. Fine.

Contrail:
- Trail points in world. Need update line geometry each step. Could use BufferGeometry setFromPoints. But creating new each frame bad; use dynamic BufferAttribute with max points. Need if trail array could be long. Use max 5000. Build line geometry with max maybe 10000. Update positions each frame. Need line visible. Use `THREE.Line` with `LineBasicMaterial` white transparent. Also points with soft texture. Need one per step, but if trail empty. Could use a ribbon for better. Let's think.

Implement trail line:
```
const maxTrail = 20000;
const trailPositions = new Float32Array(maxTrail*3);
const trailGeom = new THREE.BufferGeometry();
trailGeom.setAttribute('position', new THREE.BufferAttribute(trailPositions,3));
trailGeom.setDrawRange(0,0);
const trailLine = new THREE.Line(trailGeom, new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.65, depthWrite:false}));
```
Need update drawRange to min(trail.length,max). If more, use last? But requirement trail array full. Visual can use last max. Use all? Could use max 30000; 400s*60=24000 at x1? At x30 speed, 400s/30? Actually step dt*speed; number steps ~ frames, maybe 60fps*mission 400s? Speed means simulated time, render 400/30=13s, ~780 steps. Fine. At x1 400s*60=24k, but viewer default after 10 is 10 so ~2400. If choose 1 entire flight ~24k, okay. max 50000. But if step called arbitrary many times by tests, could exceed; visual maybe. Use last max to avoid huge. Not a problem.

Need points along trail. Use Points with custom soft sprite and positions, but drawRange and material. Could use PointsMaterial size 8, sizeAttenuation, map soft. But all same opacity. Fine. Add `trailPoints`. Update positions each frame; draw range. Need if trail length > max. Use last max? For line maybe. Could set. Need points material transparent, depthWrite false, blending Additive? White contrail additive may glow. Use NormalBlending for white. Points opacity .25. Use soft texture.

Need camera chase and sky. Let's design camera:
- Initial camera pos = new Vector3(-70, 6, 95) maybe near pad looking at rocket. But if looking at pad from south? Need low. Let's set rocket at x=0,z=0. Tower x=-16,z=0. Camera at (-60, 5, 85) looking at (0,35,0). Ocean behind? If ocean to x>700, from camera at z=85 looking to -z? Need horizon behind pad maybe direction of view. Hmm camera at (75, 5, 90) looking at rocket; ocean at x>700 behind rocket (direction +x), but camera looks toward -x? Actually camera at +x? Let's define camera at (-90, 6, 80) looking at (0,30,0) means view direction +x,-z; ocean x>700 is behind rocket maybe in front beyond? The horizon at x positive could be beyond rocket. If land x<700, ocean x>700, from camera at x=-90 looking toward +x (rocket), beyond rocket at +700 ocean. Yes ocean behind rocket from camera. Good. Camera at x=-100, z=80. Rocket at 0. So ocean behind rocket at x>700. Good. Low camera near pad. Tower at x=-12 maybe between camera and rocket? Could obstruct. Put tower at x=-18, z=-10? Camera at x=-100,z=80 sees tower left? Better tower at x=-12,z=0; from camera x=-100, it is closer and may block. Put tower x=0,z=-15 (behind rocket from camera) so visible side. Camera looks from x=-100,z=80, tower behind. Good.

Initial camera maybe (-120, 6, 100), look at (0, 32, 0). Distance ~156. Rocket 70 tall, fit. Low camera y=6 (pad ground 0, pad top 2). FOV 50. Need tower 90m. Good.
At t=0 rocket on pad, flame. Camera maybe shakes slightly? Not necessary. "Smooth camera motion." Add slight handheld? no.

Chase when rocket alt > towerHeight? tower 85m. At that point rocket base 85, top 155. Chase camera should be within 100m of rocket maybe distance 80. Need offset relative to rocket, perhaps behind and below:
```
const rocketPos = new Vector3(x, padY+alt, z);
const rocketDir = (sin pitch, cos pitch, 0)
const forward = rocketDir? Camera behind: rocketPos - direction*60 + up*20 + side*25? 
```
If camera behind along velocity? Need see rocket and coast. Could set chase position = rocketPos + vector(-55, 15, 70) rotated? At liftoff pitch 0, behind/side. As rocket tilts, keep camera offset maybe relative world: (-70, 20, 70). But as rocket goes high, camera at same relative. Need within 100m. Use offset length ~80. Look at rocket center (rocketPos + rocketDir*35). This shows rocket and background. But if offset fixed world, at x high, camera also moves with rocket. Smooth follow. Need not get inside plume? Put behind below? We can use side view. For liftoff, camera transition from pad to chase. Need camera maybe initially behind? If chase offset is (-70, 15, 70) relative rocket; at alt 100, camera at x-70,y115,z70. Fine. At high altitude, camera 80m from rocket. Good.
Maybe offset = (-60, 20, 60), normalize? distance 87. Need within ~100. Use offset (-55, 18, 65) length 87. Camera y relative rocket base maybe 18. Looks at rocket center 35m above base -> camera slightly below center. Good. But rocket tilted, rocket extends 70; camera could be close. At high alt, background Earth curve? Need view of coast. The camera looking at rocket center; coast may be below. At high altitude, rocket dominates. Need see curve of Earth. Could tilt look target slightly toward horizon? Camera close to rocket, if look at rocket center, horizon maybe lower. With FOV 55 and distance 80, rocket vertical 70 spans ~? ~50°; horizon visible. Fine.

Need camera transition from initial to chase. Use current camera position lerped to target. `camera.position.lerp(targetPos, 1 - exp(-dt*2))`, lookAt smooth target. For lookAt, maintain `cameraLook` vector lerp. At first frame camera set to initial. Use speed? Camera movement should use real delta (not speed) maybe; use dtReal from clock before multiplying? Requirement motion delta. We can use delta (clamped) for camera smooth. If time speed 30, rocket moves fast but camera follows with smoothing. Use real dt. Good. Need initial camera target; at first frame set. `cameraTarget` updated.

At low altitude (< 90), camera stays initial (maybe fixed). But rocket rises; look target maybe rocket center if within tower? "low camera near pad looking up at liftoff; once rocket clears tower viewer travels with it". So before 90, camera fixed low; look at rocket. At alt > 90, switch to chase. Need transition; use chaseTarget and lerp. If rocket jumps due to speed 10 after 10s, at 10s alt maybe? Liftoff accel ~1.3g- g = 0.3g=2.94 m/s^2, after 10s alt ~147m? Wait physics: T/W=1.3, net vertical 0.3g ~2.94; after 10s alt 147m. That clears tower at ~10s, exactly speed changes. So chase quickly. At 10s rocket 150m; camera low sees. Then chase. Fine. The initial low camera maybe only 10s. Good.

But with initial acceleration 2.94, altitude after 10s 147m, tower 85, clears at ~7.6s. The viewer at speed1 until 10. Good.

Need camera when rocket high: if alt > 100km? camera at rocket. Sky driven by rocket altitude. Good.

Need Earth curve: Geometry ground plane flat, but from high camera, horizon should be curved? "curve of the Earth" seen near rocket all way. Our flat ground plane at y=0 extended maybe 10km, from 100km altitude would see edge, not curve. Need implement Earth curvature perhaps for ground/ocean? Hard. Need realistic. Could add a giant sphere Earth below? But rocket altitude uses h; physics flat. Visual can use a huge Earth sphere radius R scaled? Need no external. Use sphere with radius 6,371,000, material green/blue, positioned center y=-R? But rocket at y ~ alt, would be far above; camera near rocket. The Earth surface would appear curved. However ground details near pad at y=0. Could create a large Earth sphere with radius R at y=-R, and a local flat pad on top. But rocket x travels up to tens km; Earth curvature over 50km ~200m drop, not modeled; could place pad on sphere. If use sphere at center (0,-R,0), surface at y=0. Rocket at x 50km, y ~ hundreds km, Earth surface below curves away. Ground plane would be huge and flat, could clip. We can have Earth sphere for distant view, and local ground plane finite (say 20km) around launch. At high altitude, local plane may be visible edge; use Earth sphere as background. But local plane at y=0 extends 100km flat, from high camera could see edge. We can make ground plane large 200km, but flat; curve not. Need "curve of the Earth" realistically. Could implement a custom shader for ground? Or use a sphere segment with radius R and textures. Let's consider.

World scale: 1 unit=1m. Earth radius 6.371e6. A sphere with radius 6.371e6 and detail could be heavy if many segments but 64x64 fine. Place center (0,-R,0), surface top at y=0. Use MeshStandardMaterial? Need local textures for ground? Sphere UV can map procedural earth texture? But local pad at top, sphere huge. Camera near rocket at 100km, sees horizon and curvature. Ground sphere material could be greenish with ocean? But need Florida coast. We can make local ground plane and use a separate Earth sphere at high altitude? At low altitude, local plane hides Earth sphere? If Earth sphere radius R centered below, its top at y=0, same as local plane. At local x,z small, sphere surface nearly y = x^2/(2R) etc below 0. Actually sphere at (0,-R,0), surface y = sqrt(R^2 - x^2 - z^2) - R ≈ -(x²+z²)/(2R), below 0. Local plane at y=0 will be above sphere, causing a cliff at edges. Could instead not have flat plane; use Earth sphere with local pad on top and roads etc conform? Too much. For low camera, local flat ground plane can be small (e.g. 5km) and Earth sphere behind. At high altitude, local plane small not visible much; Earth sphere visible. But need distant horizon ocean. Could have local ground plane 50km with edge maybe hidden by haze? At high altitude, edge visible. We can fade local plane opacity with altitude? Or set local plane to disappear above some altitude, reveal Earth sphere. Use material transparent opacity 1 - smoothstep? But at high alt, local plane could be invisible. Earth sphere textured as Earth? Need no network, procedural. Could create Earth sphere with custom shader blending green land/blue ocean? Need coast? Hmm.

Alternative: Use a large "Earth" sphere with radius R centered at (0,-R,0), material with procedural shader that colors land near local coordinates and ocean. But local coordinate on sphere. Could generate canvas texture for entire Earth? 2048x1024 with continents? That's complex. Could use a simple material green/blue; at high altitude, curve. But Florida coast local? Need local ground with pad. We can overlay a local circular land patch on sphere surface around origin (radius maybe 20km) colored green, and ocean blue beyond. The sphere itself could be ocean blue. Local land patch a flattened disc at y=0? At 100km, the land patch flat disk edge would be visible; but haze/fog? Could use a spherical cap of radius e.g. 30km with curvature? Build a SphereGeometry with thetaLength small? Need create a patch of Earth surface around top. Use SphereGeometry radius R, widthSegments 128, heightSegments 64, phiStart? Sphere geometry centered at origin; need translate down? Could create patch with radius R, phi etc. The top cap? Three SphereGeometry has thetaStart=0 top. If centered at (0,-R,0), top at 0. Use sphere geometry with thetaLength = 0.005 rad (~30km) and scale? A sphere cap from top with radius R; material green; ocean sphere base blue. Then local pad sits on top. The cap curves down slightly over 30km by 70m; roads/buildings not conformed, but small. At high altitude, cap looks like land around coast. Could create a flat-ish disc? Hmm.

Maybe overkill. Requirement says curve of Earth seen from near rocket. We can simulate with a huge Earth sphere for background at high altitude and hide local flat plane. Simpler: Have both:
- local ground plane large 100km at y=0, visible low.
- Earth sphere radius R centered at (0,-R,0), with material ocean blue/green, rendered but hidden under local plane at low? At high altitude, local plane could be faded out and Earth sphere visible. But at low, local plane covers near; Earth sphere extends to horizon? It is below plane by x²/2R, so at distance 100km below by 784m, hidden by plane if plane 100km. At horizon, local plane ends at 50km, then Earth sphere may show. Could add fog. Need hide edge. Maybe local plane size 20km, Earth sphere visible beyond. At low, horizon beyond 10km maybe okay. The pad is at 0; camera near 100m, ground plane 20km extends to horizon? 20km at eye 6m, horizon ~9km, so plane edge beyond horizon. Good. At high altitude, local plane 20km would be small patch, and Earth sphere visible; but rocket at x up to 50km, so plane edge may be visible. Fade local ground as alt>30km. Then Earth sphere with curvature. Need the Earth sphere have procedural surface and coast? Could create a local spherical cap with green at top and ocean around? Let's design Earth sphere as a full sphere with vertex colors? Hmm.

Maybe use a large Earth sphere with custom shader based on world coordinates: green land if near origin (distance in xz < 30km) else blue ocean; add noise. But at high altitude, camera at x 50km, sees land patch and ocean. Need actual coast. Use shader with local position? On sphere, top near (0,R? coordinate). The sphere centered at (0,-R,0). Its local position relative center; top local y=R. To determine near launch: distance on surface from top. Use normalized position; top vector (0,1,0). angle = acos(dot(normal, up)). For angular distance < 0.005 (30km), green land; else blue ocean. Add land noise? Could use simple. But local pad and objects at origin on top; at high altitude, the green cap should be around launch. But rocket flies downrange x positive; land near launch x<30km, ocean beyond. Good. Need Florida coast; local plane maybe land up to 600m? Hmm. Could define land to x<3km? Then ocean. But from ground, ocean horizon behind pad at 3km? too close. Florida coast near. Maybe land 10km, ocean beyond. At rocket x 20km over ocean. Good. Use Earth sphere cap radius 30km? Let's create local flat ground with land to x=5000, ocean beyond. Rocket x after 50s maybe 5km? Let's estimate: at t 50, mass 467.5k, pitch ~? smoothstep 10-150 at 50 = 0.25? smoothstep ~0.156? p~0.078? horizontal accel small. By t 100 p~0.3, x maybe 5km. At 200 x maybe 20km. So rocket over land/ ocean. Fine.

Could simplify and not worry curve. But "as realistic as possible" likely evaluation visual maybe. Need include Earth sphere for curve.

Maybe create an "Earth" sphere at center (0,-R,0), radius R, with ShaderMaterial or MeshStandardMaterial. Use custom shader for atmosphere? Let's implement a large sphere with a canvas texture? Could generate 2048x1024 Earth map procedurally: ocean blue, continents green. But we need Florida local? Not necessary; from high altitude, a generic Earth is okay, but "coast" at launch. Could create a local cap. Let's focus on visual.

At high altitude, the camera near rocket at y ~100km. The Earth sphere radius R. If material is standard with map? Use `MeshPhongMaterial`? Lighting from sun. Need shadow? no. Need atmospheric haze. Could use custom ShaderMaterial with colors and simple lighting. But physically based materials requirement for scene; Earth can be PBR with canvas texture. Generate equirectangular Earth texture with noise continents and ocean. But no external. Could use a 1024x512 canvas: fill ocean blue, draw random blobs green/brown for continents. Since only generic, fine. But at launch low, local plane hides. At high, generic Earth. However requirement Cape Canaveral Florida coast; local plane. Fine.

Maybe use Earth sphere radius R with `MeshStandardMaterial({ map: earthTexture, roughness: 1, metalness: 0 })`. But texture on sphere with huge radius; need segments 64. The top local at y=0. Texture mapping may place arbitrary land; at local, local plane covers. At high, Earth. Need fog? custom.

Need local ground plane with green scrub and ocean. Ocean plane at y=0.2? If ground plane extends, need ocean. Could use two large planes: land plane from x=-20000 to x=8000? and ocean from x=8000 to 200000. But camera at x=-100; ocean behind pad. Land plane center x=-? Use plane rotated -π/2, dimensions. Need texture. Could use separate:
- land: PlaneGeometry(30000,30000) at y=0, x=-5000? extends x -20000..10000, z ±15000. Green scrub.
- ocean: PlaneGeometry(200000,200000) at y=0.1, x=100000? extends x=0..200000? But under land? Could just big ocean plane entire, then land plane on top with texture alpha? Need land rectangle. Use land plane 30000x30000 centered x=-5000; ocean plane 300000x300000 centered x=150000? Hmm.
Simpler: one big ocean plane 200000 x 200000 at y=0.05, then land plane 40000x40000 at y=0.1 centered x=-10000, extends x=-30000..10000. Ocean visible x>10000. The pad at 0 on land. Camera at -100,80 looking to x=0; beyond rocket x>10000 ocean, horizon. Good. But land edge at x=10000, z ±20000. From low camera, ocean horizon behind. Need coast maybe. Roads/buildings on land. At high, local plane could be hidden/faded. Earth sphere for background. Good.

Need local ground plane texture with green scrub. Need road strips. Could add roads on top y=0.11 as long planes dark asphalt. Buildings.

Need concrete pad and flame trench. Need use procedural concrete texture.

Need lighting:
- Ambient/hemisphere light with sky/ground colors. `HemisphereLight(0xbfd9ff, 0x6b5a44, 0.6)`. Directional sun intensity maybe 3.0. Need physically. ACES.
- Fog: `scene.fog = new THREE.FogExp2(0xcbd8e6, 0.00003)`? At high altitude fog would affect objects but sky shader not fog. Requirement haze near horizon. Use `Fog` linear near 500 far 30000? But at high altitude, far objects (Earth) should not be fogged? We can use fog with color sky. At ground, distant ocean pale blue. At high, scene fog would make Earth sphere pale? Could update fog density with altitude: as rocket rises, reduce fog? Actually aerial perspective at ground; at space, no haze. Use scene.fog = new FogExp2(0xcbd8e6, 0.000025). Update fog density maybe 0.000025 * (1 - alt/100000). At high 0. Need also fog color adjust? Could use `FogExp2`. For sky shader no fog. Distant Earth sphere might fog if fog applies; at high density 0 so okay. At ground, Earth sphere far may be fogged to sky. Good.
- Need ocean plane large, fog makes horizon. Good.

Sky stars:
- Create star points. Need opacity based on rocket altitude. Use PointsMaterial with size 2? At 1e6 radius, size attenuation with size 4? PointsMaterial size 3 sizeAttenuation true; at distance 1e6, point size becomes tiny? In perspective, gl_PointSize = size * (scale / -mvZ). With size 3 and scale maybe 0.5*pixel height? Actually three uses `gl_PointSize = size * ( scale / - mvPosition.z )` where scale = canvas height/2? At distance 1e6, 3*(500/1e6)=0.0015 px -> invisible. Need use `sizeAttenuation: false` so size in pixels. Use PointsMaterial({size:1.8, sizeAttenuation:false}). But then stars visible as pixels. Good. Use transparent, opacity variable, depthWrite false. Need star colors slight. Could create vertex colors. Use PointsMaterial vertexColors true. Stars maybe 1-3 px. Good. Need renderOrder after sky. Since depthTest? Use depthWrite false, depthTest false? If depthTest true, sky depthWrite false so stars pass; geometry objects write depth. Stars at distance 900000, behind objects? They will be occluded by rocket/ground because depth test true; good. Sky depthWrite false. Stars render after sky? Both transparent? Sky ShaderMaterial side BackSide, depthWrite false, depthTest maybe true? It is a mesh at 900000, will be depth tested; geometry ground maybe in front. Fine. Stars transparent render after opaque. Need star group centered camera. At high, sky dark. Good.

But if sky sphere radius 1e6 and camera far plane? Need camera far 2e6. Set PerspectiveCamera fov 50, near 0.1, far 3e6. Stars radius 0.9e6, sky 1e6. Good. Near/far depth precision? Use logarithmicDepthBuffer? Could use renderer logarithmicDepthBuffer true? Not necessary but huge range. Set far 5e6. Depth precision maybe. Ground at 1e5? Fine. Could use camera far 5e6.

Need renderer alpha? no. Set clear color.

Need DOM overlay:
- Create container div style position absolute top 12 left 12 color white font monospace, text-shadow, pointer-events none. Include title? Speed overlay with mission data.
- Buttons: three buttons in overlay. Need pointer events auto. `document.body.appendChild`. But page has no other HTML; dynamic okay. Need CSS in JS. Buttons 1x,10x,30x. On click set speed choice. Need update active. Need keys 1,2,3. Also perhaps pause? Requirement paused in __rocket. Could add key space to pause? Not required. Maybe buttons for speed only. Need overlay show speed and mission data: T+ time, altitude km, velocity. Use innerHTML with lines. Use update every frame. Could include mission status.
- Need ensure buttons not interfere with canvas. Use CSS.

Need expose window.__rocket. TypeScript strict: define types? Could cast window as any. Need no implicit any. We can use types. Need window.__rocket maybe property assignment on any. Use `const win = window as any; win.__rocket = rocket;` etc. Requirement exactly. Need also __scene etc. We'll do.

Need one complete TypeScript file. Need compile strict. Avoid unused? noUnusedLocals not specified. But strict may not flag unused. However TypeScript with `noUnusedLocals`? Not required. We can still avoid. Need import types? Use `THREE`. Need strict property initialization. Use classes? simpler functions.

Potential issue with `THREE.MathUtils.smoothstep`? Use custom. Need type of arrays.

Let's outline code structure:

```
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const g0 = 9.81; ...
const R = 6371000;
const m0 = 550000;
const dryMass = 220000;
const padTop = 2.4;
const towerHeight = 88;

type Vec = {x:number;y:number;z:number};
type RocketState = {t:number;alt:number;vel:number;acc:number;pitch:number;speed:number};

// globals
const scene = new THREE.Scene();
...
```

Need maybe use `window as any`. The scene etc. `window.__scene = scene` later. Need initial set before ready? yes.

Procedural textures:
```
function makeCanvas(size: number, draw: (ctx: CanvasRenderingContext2D, size:number)=>void): THREE.CanvasTexture { ... }
```
Need `document.createElement('canvas')` etc. Use 512.

Concrete texture:
```
const concreteTex = makeCanvas(512, (ctx,w)=>{ ctx.fillStyle='#8e8a80'; ... noise; lines; ...});
concreteTex.wrapS = concreteTex.wrapT = THREE.RepeatWrapping;
concreteTex.repeat.set(8,8);
concreteTex.anisotropy = renderer.capabilities.getMaxAnisotropy(); // renderer created before? Need renderer first. We can create renderer first then textures. Fine.
```
But renderer needed for anisotropy. Could set after. Create renderer before texture functions. Need append. Good.

Ground texture:
draw green base, noise, scrub patches, maybe brown. repeat 30. Use CanvasTexture.

Vegetation texture: maybe 256 canvas with dark/light green leaves. Use on shrubs. But if material map on Icosahedron, okay. Need not alpha.

Earth texture: generate 1024x512 with ocean blue and land blobs. Need repeat? On sphere. Use `earthTex.wrapS = RepeatWrapping`, maybe. But top local maybe random. Fine.

Flag/lettering texture: body. Draw 1024x1024 white, panel lines, "FALCON 9" black, US flag. Need maybe cylinder UV: texture wraps horizontally. `ctx.fillRect` etc. Add text. Use font `bold 64px Arial` (no external). Need "FALCON 9" and maybe "SPACEX". Use flag drawn. For cylinder, texture repeats maybe one. We can create body material map. But also white body with interstage separate. Use body texture on first stage. Need UV orientation. Fine.

Soft particle texture:
```
const softTex = makeCanvas(128, (ctx,w)=>{ const g=ctx.createRadialGradient(...); g.addColorStop(0,'rgba(255,255,255,1)'); ...; ctx.fillStyle=g; fillRect;});
```
Need no external.

Maybe smoke uses custom ShaderMaterial with map. Need color white and opacity. Use additive? Steam should be white, maybe normal blending with alpha. Use transparent, depthWrite false, blending Normal. If white on blue sky, visible. For bloom? Steam not bloom maybe. Use `blending: THREE.NormalBlending`. Need custom shader with fog? Could use. Let's implement points smoke with shader:
```
const smokeMat = new THREE.ShaderMaterial({
 uniforms: { uMap: {value: softTex}, uPixelRatio: {value: renderer.getPixelRatio()}, uColor: {value: new THREE.Color(0xffffff)} },
 vertexShader: `
 attribute float aSize;
 attribute float aOpacity;
 varying float vOpacity;
 void main(){
   vOpacity = aOpacity;
   vec4 mv = modelViewMatrix * vec4(position,1.0);
   gl_PointSize = aSize * uPixelRatio * (300.0 / -mv.z);
   gl_Position = projectionMatrix * mv;
 }
 `,
 fragmentShader: `
 uniform sampler2D uMap;
 uniform vec3 uColor;
 varying float vOpacity;
 void main(){
   vec4 tex = texture2D(uMap, gl_PointCoord);
   gl_FragColor = vec4(uColor, tex.a * vOpacity);
 }
 `,
 transparent:true, depthWrite:false
});
```
Need `uPixelRatio` declared in vertex. Need add attribute? `attribute float aSize; attribute float aOpacity;` in shader. Need material `uniforms` type. For `gl_PointSize` clamp maybe. Need `uPixelRatio` updated on resize.
Need smoke particles positions Float32Array(maxSmoke*3), sizes, opacities. Geometry attributes dynamic. Draw range. Need update.

But smoke particles should be visible large. Point size formula: aSize (world size) * 300 / distance. At distance 100m, size 30 -> 90px. At distance 50, 180. Need maybe. At high? smoke only low. Use aSize 5-30. Could be huge. Clamp `gl_PointSize = min(..., 1024.0)`? In shader. Need avoid too big. Use `gl_PointSize = clamp(aSize * uPixelRatio * (300.0 / -mv.z), 1.0, 512.0);`. But if aSize 30, distance 50 -> 180px. Fine. Need not have square particles because texture radial.

Smoke particle system:
```
const maxSmoke = 900;
const smokePos = new Float32Array(maxSmoke*3);
const smokeSize = new Float32Array(maxSmoke);
const smokeOpacity = new Float32Array(maxSmoke);
const smokeGeom = new THREE.BufferGeometry();
smokeGeom.setAttribute('position', new THREE.BufferAttribute(smokePos,3).setUsage(THREE.DynamicDrawUsage));
...
const smoke = new THREE.Points(smokeGeom, smokeMat); smoke.frustumCulled=false; scene.add(smoke);
```
Need particle metadata arrays for life, age, vx, vy, vz, baseSize. Could use array of objects for simplicity. 900 objects okay. Use `interface SmokeParticle { active:boolean; x:number;y:number;z:number; vx:number;vy:number;vz:number; age:number;life:number;size0:number;size1:number; opacity:number; }` Initialize all active false. Need update.

Spawn function:
```
function spawnSmoke(rocketState, dt? random) { find inactive; set x etc; }
```
Need use random. We can use Math.random. At pad, spawn around trench. Flame trench along z? Let's set trench along z, opening from x=-? The rocket exhaust at x=0; trench extends z ±? If trench along z, smoke exits z ± direction. But camera at z=80, one side smoke toward camera maybe. Good. Create concrete pad with trench along z from z=-45 to45, x width 10. Smoke spawn at z = ±(random*20) around trench? Actually flame trench floor at y=0.6, x within ±5, z across -40..40. Exhaust hits deflector and exits sideways along z. Spawn puffs at z=± (10 + random*25), x small, y=2, velocity z ±(8..20), x random. Then buoyancy after age. Need big clouds. Maybe spawn both sides. Use `direction = Math.random()<0.5?-1:1`.
At t=0, smoke should start. Use emission accumulator `smokeEmitAcc += dt * rate`; while >1 spawn. Rate maybe 80/s. Need max 900. At 60fps x1 0.016*80=1.3 per frame. Good. At speed 10, dtRender*10 ~0.16s -> 13 per frame. But update particle age uses real? Should smoke physics use real time or simulation time? Visual. Use real dt (not speed) maybe; if speed 10, rocket leaves quickly, but smoke should animate real-time. However emission based on sim time? Use real elapsed maybe. Requirement motion delta/elapsed. Use render dt real. Could spawn more when speed high? We want liftoff. Use `smokeEmitAcc += dtReal * 60` and cap. If rocket alt > 200 maybe stop. Also at t=0 start. At high speed 10, after 10s rocket high, 600 smoke. Good. At x30, less. Fine.

Need flame/steam on pad: Maybe add a large white glow at pad. Use point light.

Need animate smoke with dtReal. For each active:
- age += dt
- if age>life deactivate, opacity 0.
- buoyancy: vy += (0.8 + age*0.2)*dt? Actually smoke rolls along ground then rises. Initial vy 0.5; after age>1, vy += 1.5*dt. Position += velocity*dt. Damping horizontal: vx*= exp(-0.15*dt)? z similar. But roll sideways then rise. Could use:
```
p.vy += (0.5 + p.age*0.3) * dt;
p.vx *= 1 - 0.2*dt;
p.vz *= 1 - 0.1*dt;
p.x += p.vx*dt; p.y += p.vy*dt; p.z += p.vz*dt;
```
Need ground collision y< padTop? set y >= 1.5. If near ground, vy small. Add swirl. size grows from size0 to size1 by age/life. opacity = sin(pi*age/life)*base? Maybe fade in/out: `opacity = smoothstep(0,0.1,age/life)*(1-smoothstep(0.6,1,age/life))*0.7`. Need color maybe white with slight gray. Could use per-particle color? Shader only uColor. Could add aColor attribute? Simpler white. Could vary via opacity only. Maybe add `aColor` attribute and use. Not necessary but realism. Use uColor white. Add fog? not.

Need contrail drift slowly. Trail array points fixed in world. "contrail stays in sky and drifts slowly." Points fixed don't drift. Could offset contrail mesh? But trail array must be world points of rocket. We can add a visual offset for contrail? It should stay in sky and drift slowly, but if we drift the line, no longer exact trail. Could update visual positions by applying a wind drift based on age? Trail points don't have timestamps? Could compute per index? Or create contrail visual separate from trail with drift. Requirement trail array one per step. Contrail visible white behind. We can just fixed. "drifts slowly" maybe not strict. Could add `contrailGroup.position.x = Math.sin(time*0.01)*...` but moves whole line. Better: update visual positions with small horizontal offset increasing for older points. But need know age per point; can approximate by index and current t. Could add per trail point `age`? But trail objects specified only {x,y,z}; adding extra props? Could still but state. Maybe no. Simpler fixed; or visual mesh with `trailPoints` and use a subtle drift offset applied to whole group. But if group drifts, line not exactly world points. Could keep line exact and add a second faint line offset? Not necessary. "contrail stays in sky and drifts slowly" likely visual. We can animate a `contrailDrift` offset small: visual group position x = sin(time*0.05)*2? At high, 2m not noticeable. Could apply. Or use `trailLine.position.x = Math.sin(elapsed*0.02)*5`. It still near. Fine.

Need trail line update: if step called, we need update after step each frame. We can update in render loop after step. But tests may call step manually; trail array updated. Render loop updates visual. If paused, still update trail geometry. Need if step called by test not render? no.

Need mission data overlay update each frame. Use state. At high speed, text. Need format T+ with minutes seconds. altitude km maybe alt/1000 with 2 decimals. velocity maybe speed m/s and km/h? Requirement velocity. Use m/s. Include speed multiplier. Also maybe altitude in km. Use `T+ 00:00.0`.

Need keys:
```
window.addEventListener('keydown', (e)=>{
 if (e.key === '1') setSpeed(1);
...
});
```
Buttons:
```
const speedBar = document.createElement('div'); speedBar.className = 'speed-buttons'; 
for labels [1,10,30] create button; button.onclick = ...
```
Need CSS. Use inline style or append style element. Page has no other HTML. We can create a `<style>` element and append to head. Fine. But "page has no other HTML" means initial page no HTML; dynamic okay. Could set styles directly. Use CSS class maybe. Need `document.head.appendChild(style)`. Fine.

Need ensure overlay doesn't cover. Use `pointer-events: none` container, buttons pointer-events auto. Mission text. Need maybe responsive.

Need handle resize:
```
function onResize() {
 const w = window.innerWidth, h=window.innerHeight;
 camera.aspect = w/h; camera.updateProjectionMatrix();
 renderer.setSize(w,h);
 composer.setSize(w,h);
 bloomPass.setSize(w,h)? composer does.
 smokeMat.uniforms.uPixelRatio.value = renderer.getPixelRatio();
}
```
Renderer setPixelRatio min(devicePixelRatio,2). Need if composer setPixelRatio? Use renderer. `composer.setPixelRatio`? EffectComposer has setPixelRatio. We can call. But resizing composer size. Need setPixelRatio. Use `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` then `composer.setPixelRatio`? In three, composer uses renderer pixel ratio automatically? It has setPixelRatio. We'll call if exists. TypeScript type includes. Use.

Need first frame ready. In animate:
```
let firstFrame = true;
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
 const dt = Math.min(clock.getDelta(), 1/30);
 if (!rocket.paused) rocket.step(dt * getSpeed());
 updateVisuals(dt, elapsed?);
 composer.render();
 if (firstFrame) { (window as any).__ready = true; firstFrame=false; }
});
```
Need `elapsed` from clock.getElapsedTime? getDelta resets. Use separate `let elapsed=0; elapsed += dt;`. If paused, dt still. Need camera smooth. Use dt.

But step may use speed and internal changes speed at t>=10. Requirement render loop calls step(min(delta,1/30)*speed). Use `const speed = rocket.state().speed`? State may be expensive? fine. But `state()` computes acc etc. Could use `getSpeed()` internal. But requirement state. Use `rocket.step(Math.min(dt,1/30)*rocket.state().speed)`. If speed auto changes during step, next frame. Good.

Need step function uses `dt` could be any; if dt=0 no. Substep. Need state().t. Use internal object.

Physics details:
```
const state = { t:0, alt:0, vel:0, acc:0, pitch:0, x:0, z:0, vx:0, vy:0, ...}
```
Need `vel` in state = vertical velocity or speed? Requirement state returns `{ t, alt, vel (m/s), acc, pitch, speed }`. They mention `speed` is playback speed; but `vel` vertical? They say velocity overlay. State has `vel` and `speed`. `vel` likely vertical velocity, `speed` playback. But overlay velocity should maybe magnitude? Use `Math.hypot(vx,vy)`. However state spec: `vel (m/s)` likely vertical. `speed` is playback speed. They also mention `speed` current value. So state.speed = playback speed, state.vel = vertical velocity. But overlay velocity maybe total speed. Could display `state().vel` as vertical? Requirement "velocity" likely. Use total speed? Hmm. State `vel` maybe velocity magnitude. But "vertical and horizontal acceleration" and state `{t, alt (m), vel (m/s), acc..., pitch, speed}`. They didn't include horizontal, so `vel` could be speed (magnitude). `speed` is playback speed, confusing. They explicitly: "state().speed returns the current value" of playback. So `vel` likely vertical velocity? Or speed? They may test `vel`? They may expect vertical velocity? "vel (m/s)" not "vertical". Could return total speed to be useful. But physics has horizontal. The overlay velocity maybe use `state().vel`. If `vel` is total speed, okay. Need maybe include both? The spec exact fields but can add `velX`, `velZ`? They didn't prohibit. But state should return object. We can return `vel: Math.hypot(vx, vy)`? Then `acc` net vertical. If tests expect vertical maybe maybe. Let's infer: They say "Physics (window.__rocket, the simulated flight)" and state `{ t, alt (m), vel (m/s), acc (net vertical acceleration, m/s^2), pitch (rad), speed }`. They distinguish `acc` net vertical. `vel` could be vertical velocity? They might test t=... but likely no exact. "vel" usually velocity magnitude. But "speed" is time scale, not velocity. They use "speed" for playback. To avoid ambiguity, return `vel: Math.hypot(vx, vy)` and maybe also `velY: vy`, `velX: vx`. But extra fields okay. Need maybe `state().speed` current speed. We'll do `vel: Math.hypot(vx, vy)`, plus `velY`, `velX`. But if they expected vertical, not. Hmm. Let's re-read: "Equations of motion: vertical and horizontal acceleration ... state(): { t, alt (m), vel (m/s), acc (net vertical acceleration, m/s^2), pitch (rad), speed }". They don't include horizontal position. `vel` likely vertical velocity? Since only vertical acceleration specified, maybe state gives vertical velocity. But overlay "velocity" maybe use `state().vel`. In many rocket sims, vel is vertical velocity. But they also mention horizontal acceleration, and trail world points. Could still only return vertical. Need decide. Maybe return `vel: vy` to satisfy likely? But then overlay velocity would understate horizontal. Could display total separately? Requirement overlay mission data velocity maybe total. Could use `Math.hypot` in overlay from state? No horizontal not returned unless extra. Add `velX` etc. Could return `vel: Math.hypot(vx, vy)` and `velY: vy`. The field name `vel` suggests magnitude; `speed` is playback. Let's do magnitude. But maybe test expects `state().vel` to increase monotonically? Magnitude does. Good. We can also include `velY` for overlay? Use `state().vel` as total. Fine.

Need `acc`: net vertical acceleration m/s². Compute from current state at end of step: `a_y = T*cos(pitch)/m - g(h)`. At t>200 T=0 => -g. At pad alt=0 and maybe not moving? If on pad, net acceleration? Requirement net vertical acceleration; at t=0 thrust > weight, positive 2.943. If on pad but not moving due to constraint, still net? Could be. Fine.

Need thrust:
```
function getMass(t){ if(t>=burnTime) return dryMass; return m0 - (m0-dryMass)*(Math.min(t,burnTime)/burnTime); }
function getThrust(t,m){
 if(t>=burnTime) return 0;
 const nominal = 1.3*m0*g0;
 return Math.min(nominal, 3*m*g0);
}
```
At t=0 thrust=7,014,? m0=550000*9.81=5,395,500; *1.3=7,014,150. max 3*m*g0=16,186,500. Good.

Pitch:
```
function pitchAt(t) {
 if(t<=10) return 0;
 if(t>=150) return 0.5;
 const u=(t-10)/140;
 const s=u*u*(3-2*u);
 return 0.5*s;
}
```
Never decreases. At 150 .5.

Integration:
```
step(dt) {
 if(dt<=0) return;
 let remaining=dt;
 while(remaining>1e-9){
  const h=Math.min(0.02, remaining);
  const tMid = state.t + h*0.5;
  const m=getMass(tMid);
  const T=getThrust(tMid,m);
  const p=pitchAt(tMid);
  const altMid = state.alt + state.vy*h*0.5; // maybe
  const g = g0 * (R/(R+Math.max(0,altMid)))**2;
  const ay = T*Math.cos(p)/m - g;
  const ax = T*Math.sin(p)/m;
  // semi-implicit Euler
  state.vx += ax*h;
  state.vy += ay*h;
  state.x += state.vx*h;
  state.alt += state.vy*h;
  if(state.alt < 0){ state.alt=0; if(state.vy<0) state.vy=0; }
  state.t += h;
  remaining -= h;
 }
 // trail push
 trail.push({x: state.x, y: padTop + state.alt, z: state.z});
 // update acc at new state
 const m=...
 state.acc = ...
}
```
Need if alt below pad and vx? pad contact only vertical. If rocket alt=0 and vy negative, set. Horizontal can continue? no. Need maybe if alt <=0 and t<...? Fine.
Need mass at end. `getMass(state.t)`. `getThrust` with t. `acc = ...` at current alt. At t=0 after step maybe. State acc computed. `state()` should maybe compute fresh. We can update state.acc each step and return. If no step, initial acc maybe thrust at t=0. Need initial state acc = T(0)/m0*g? Use function. Set after initialization.
Need if dt large, many substeps. For step 100s -> 5000 substeps, okay. Could be many but fine. Need any dt. Use while.

Trail: one per step call. If dt=0? Maybe no. If paused, no. On reset, trail.length=0. Need same array. If step called with dt huge, push once. Good.

Need speed:
```
let viewerSpeed: number|null = null;
function currentSpeed() { return viewerSpeed ?? (state.t < 10 ? 1 : 10); }
```
At t exactly 10, 10. Requirement t<10 1 then 10. Good. reset sets viewerSpeed=null, t=0 etc, trail length=0. But reset also maybe reset rocket x/z? yes. Need "rocket on pad, trail emptied (keep same array object)". Also maybe reset paused? Not specified. Could leave paused. But speed choice cleared. Should reset state. Need also reset particle system? Not required. Could leave smoke. Maybe reset smoke? Not specified. Could reset? Maybe no, visual. But if reset, old smoke remains; could clear? It says reset flight. Could clear particles for realism. But trail array identity. We can reset smoke too maybe. But not necessary. We can clear smoke and set rocket on pad. Need maybe camera reset? not specified. But if reset after high, camera should return. We can set camera to initial. Good.

Need `paused` property mutable. Use object with getter? 
```
const rocketApi = {
 reset(){...},
 step(dt:number){...},
 state(): RocketState {...},
 trail,
 paused:false
}
```
`paused` boolean property. Render loop checks `rocketApi.paused`. Good.

Need state() return `speed: currentSpeed()`. `vel: Math.hypot(state.vx, state.vy)`. `acc`. `pitch`. `t`, `alt`. Could include `x`,`z`,`vx`,`vy` extra? Maybe okay. But return type exact. We can return extra? Object literal with extra fields okay if function return type inferred? If define interface without extra, cannot. We can not define interface, return object. Use `state()` return. For strict, fine. Maybe include `x`,`z` for debug. But requirement object maybe extra okay. Could include. Let's keep minimal plus maybe `velX`? Not needed. Overlay can use `vel`. Good.

Need update rocket transform each frame:
```
const rocketGroup = new THREE.Group();
...
rocketGroup.position.set(state.x, padTop + state.alt, state.z);
rocketGroup.rotation.z = -state.pitch;
```
But physics x and alt; z=0. At pitch >0, rocket local base rotates around origin. Model base at local y=0. The rocket bottom will swing? Actually group origin at base; rotation around z tilts whole rocket around base. Real rocket rotates around center of mass, but visual okay. The nozzle stays at base. At pitch 0.5, rocket axis tilts. The state alt is base altitude? If base rotated, bottom at y=0. Fine. At high, path.

Need flame group attached to rocket group at local y=-0.5? The engine nozzles bottom at y=0? Need rocket body base at y=2? Let's set local origin at engine bottom/nozzle exit, so group y=padTop+alt. Flame group at y=-0.2, pointing down. At pad, flame intersects pad; okay. Nozzles at y=1? Need engine section from y=0.5 to 4.5. Flame starts at y=0.5? Let's build.

Rocket dimensions:
- total height 70.0.
- base at local y=0.0 (nozzle exit).
- engine section: cylinder radius 1.85 height 3.5 centered y=2.0 (from 0.25 to3.75) dark gray.
- first stage: radius 1.85, height 38, center y=3.5+19=22.5 (from3.5 to41.5) white with texture.
- interstage dark band: radius 1.85, height 2, center y=42.5 (41.5-43.5) dark.
- second stage: height 10, center y=48.5 (43.5-53.5) white.
- fairing base maybe cylinder height 8 from 53.5 to61.5, radius 1.85; then ogive nose from 61.5 to70.0. Could use LatheGeometry profile. Need 70m total. The nose fairing is about 10m. We can use `CylinderGeometry(1.85,1.85,8,32)` and `LatheGeometry` for ogive 8.5 height. Total 70.
- Need interstage visible. Maybe first stage white with black markings; second stage white; dark band.
- Engine nozzles: 9 small cones/cylinders at bottom. Nozzle exit radius 0.45, length 1.4. Use `CylinderGeometry(0.42,0.32,1.2,12,1,true)`? Need open bottom. Material dark metallic. Arrange 8 around radius 1.1 plus center. Position y=-0.2? Nozzle extends down below y=0? If group origin at bottom of nozzles? Let's set nozzle center y=-0.2, bottom y=-0.8. Flame starts at -0.6. But rocket group origin maybe engine base at y=0.5. Hmm.
Better: define local y=0 at pad contact / bottom of engine nozzles. Engine nozzles from y=0 to1.2; engine section from y=1.2 to4.8. Then total 70 top at70. Let's adjust:
- nozzles: cone/cylinder center y=0.6, height1.2, bottom 0.
- engine section: cylinder height3.6 center y=3.0 (1.2-4.8), dark.
- first stage: height 36.7 from4.8 to41.5, center23.15.
- interstage: 2.0 center42.5 (41.5-43.5).
- second stage: 10.0 center48.5.
- fairing cylinder: 7.0 center56.5 (53.5-60.0)
- ogive: height10.0 from60 to70. Use Lathe geometry profile with radius 1.85 at base to 0 at top. Need profile points along y from0 to10. Use points (radius, y). LatheGeometry(points,32). It creates around Y. Need set position y=60. Radius at y0 1.85, at y10 0. Use shape: [ (0,0)? Lathe points from bottom? Need use Vector2(radius, y). For nose, points:
  (1.85,0), (1.82,1), (1.70,2), (1.5,3.5), (1.2,5), (0.8,6.5), (0.4,8), (0.0,10)
LatheGeometry(points, 32). It will create closed? Need if first radius 1.85 not zero, open bottom. Fine. Add to group position y=60. Top 70.
Need total 70 exactly. Great.

- Add grid fins: 4 near y=39? Use BoxGeometry(0.1,1.2,2.0) with dark metal, positioned around radius 2.1. But if grid fins deploy? At liftoff they might be folded. Could add. Not necessary. Maybe add 4 lattice fins as small dark boxes with grid lines? Hard. Add landing legs? no.
- Add raceway: thin cylinder or box along body at x? Use BoxGeometry(0.12,40,0.12) at x=1.9, y=24. Dark. Could add.

- Body texture: first stage cylinder material map. Need texture maybe. Add second stage white with same? Could use white. Need markings. Flag and lettering drawn on canvas. The first stage texture with white. Since cylinder UV wraps, text may be mirrored? Fine. Use `map`. Need colorSpace = SRGBColorSpace. `texture.colorSpace = THREE.SRGBColorSpace`. For canvas textures, set. Need maybe anisotropy.

- Material PBR: `MeshStandardMaterial({ map: bodyTex, color: 0xffffff, roughness:0.45, metalness:0.05 })`. White body. Interstage `color 0x2a2a2e`, roughness .5, metalness .6. Engine dark. Fairing white with maybe panel lines? Use white material. Nose white.

- Need "darker band": interstage. Good.

- Maybe add black "FALCON 9" vertical? Canvas text.

Need create launch tower:
Use a group. Need lattice tower with four legs and cross braces. Could build many boxes. Use helper `addBeam(start,end,radius,material)` creates cylinder between points? Use `THREE.CylinderGeometry` oriented. Simpler use `THREE.Mesh` cylinder and quaternion. Need function:
```
function makeBeam(a: THREE.Vector3, b: THREE.Vector3, radius: number, mat: THREE.Material): THREE.Mesh {
 const dir = new THREE.Vector3().subVectors(b,a);
 const len = dir.length();
 const geom = new THREE.CylinderGeometry(radius, radius, len, 6);
 const mesh = new THREE.Mesh(geom, mat);
 mesh.position.copy(a).add(b).multiplyScalar(0.5);
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.clone().normalize());
 mesh.castShadow = true;
 return mesh;
}
```
Need many beams but okay. Tower: base at x=-14,z=-8 maybe. Four legs at x offsets ±4, z ±4, height 88. Use beam between bottom and top? Lattice with vertical legs and horizontal/diagonal braces every 8m. Use metal gray. Platforms at levels. Umbilical arm to rocket at height 45. Need a horizontal arm from tower to rocket. Use beam. Add white room? no.
Need tower not too heavy. 4 legs + 11 levels * 4 horizontal + 11*4 diagonals = ~100 beams. Fine.
Need rocket at (0,0). Tower at x=-16, z=0? Camera from x=-100,z=80 sees tower left. Use center (-16,0,0). Tower base size 6x6. Legs at x -19,-13; z -3,3. Height 88. Top maybe 92. Add cross braces. Need tower next to rocket. Good.

Need lightning masts: three tall lattice masts around pad at positions (50,0,-40), (-50,0,-40), (50,0,40) maybe. Height 120. Build lattice tapered: four legs from base radius 5 to top radius 1, cross braces. Use thin cylinders. Add top spike. Need "around pad". Could build helper `makeMast(x,z,height)` with four legs and diagonals. 3 masts. Need shadows. Use material light gray. At high altitude, not visible. Fine.

Need pad:
- concrete slab: use boxes with concrete texture. Base y maybe 0.2 to2.4? Use large box 90x2.4x70 at y=1.2? But flame trench. We can create:
  - left slab: BoxGeometry(35,2.4,70), position x=-27.5? Let's define pad width x from -45 to45, z -35 to35. Trench along z centered x=0 width 10. Left slab x=-25? Actually left x from -45 to -6 => width39 center -25.5. Right x from 6 to45 width39 center25.5. z length70. y=1.2. Top y=2.4. But trench open. Add trench floor at y=0.2, x width12, z length70. Add trench walls dark concrete. The rocket at x=0,z=0 over trench. Good.
  - Maybe a back wall? no.
  - Add flame deflector: a wedge in trench? Could use BoxGeometry rotated? Maybe dark. Not necessary.
  - Add concrete pad edge strips.
- Need pad maybe 90x70. Ground plane at y=0. Pad top 2.4. Rocket base y=2.4+alt. At alt=0, nozzle bottom at pad top. Flame down into trench. Good.

Need flame trench open under rocket. Smoke exits along z. Good.

Need low camera near pad. Camera initial at (-120, 6, 100). But ground y=0, camera y=6. Pad top y=2.4. Looking at rocket. The pad may occlude lower rocket? Camera y=6, pad top 2.4, okay. Need low. Maybe camera at (-100, 4.5, 90). Good. Use FOV 50.

Need lighting and shadows:
- sun DirectionalLight. Set position e.g. (-1500, 2500, 1500)? Sun direction? Need lighting from left. Use `sun.position.set(-2000, 3000, 1500)`, target (0,0,0). Shadow camera left/right ±200, top/bottom ±200, near 1 far 8000. Need shadow map 2048. Add `sun.shadow.bias = -0.0001`, normalBias 0.5. Cast shadow. Rocket body cast/receive. Pad receive. Tower cast. Ground receive.
- Hemisphere light. Maybe ambient.
- Flame point light. Need update position: attach to rocket group? If point light child of rocket group at local y=-10? It rotates. Or add to scene and set world position from rocket group. Simpler child of flameGroup at (0,-10,0). But if flame group scaled, light position scales? Could. Use a separate PointLight added to rocketGroup at (0,-10,0). Its intensity flicker. At high alt, still. Need shadows? no. Add second maybe at pad for smoke? Not necessary.
- Maybe add a big orange point light at pad when liftoff to light steam. Attach to rocket? As rocket ascends, light moves. Need pad lighting from plume. At t=0 light near pad. Good. Intensity flicker. At high, no effect. Use `distance=400`, decay=2, intensity maybe 12000? Need test. Three physical lights: PointLight intensity in candela. For distance 10m, illuminance = 12000/100=120 lux; tone mapping. At 100m, 1.2 lux. Could be okay. Use 20000. But with ACES exposure, maybe. We can set 30000. Need not overexpose. Maybe 8000. We'll set 15000, distance 500. The flame mesh itself bright. The point light at local y=-8 (8m below base) at pad; distance to pad 10m. intensity 15000/100=150. Very bright. At 100m 1.5. Fine. Tone mapping. Use 6000. Need visible. Let's use 9000.

Need sky. Custom ShaderMaterial. Need uniform `uAltitude` updated with rocket alt. Need `uSunDir`. Need maybe `uTime` for stars? no.

Sky shader details:
```
const skyUniforms = {
 uAltitude: { value: 0 },
 uSunDir: { value: new THREE.Vector3(-0.4,0.6,0.3).normalize() }
};
const skyMat = new THREE.ShaderMaterial({
 uniforms: skyUniforms,
 vertexShader: `
 varying vec3 vDir;
 void main(){
   vDir = normalize(position);
   gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
 }
 `,
 fragmentShader: `
 varying vec3 vDir;
 uniform float uAltitude;
 uniform vec3 uSunDir;
 void main(){
   float alt = clamp(uAltitude / 100000.0, 0.0, 1.0);
   float h = clamp(vDir.y, 0.0, 1.0);
   // Horizon color
   vec3 horizonLow = vec3(0.60,0.74,0.88);
   vec3 horizonHigh = vec3(0.01,0.02,0.05);
   float horizonMix = smoothstep(0.0, 0.85, alt);
   vec3 horizonCol = mix(horizonLow, horizonHigh, horizonMix);
   vec3 zenithLow = vec3(0.12,0.38,0.78);
   vec3 zenithHigh = vec3(0.0,0.0,0.002);
   float zenithMix = smoothstep(0.05, 1.0, alt);
   vec3 zenithCol = mix(zenithLow, zenithHigh, zenithMix);
   float t = pow(h, 0.55);
   vec3 col = mix(horizonCol, zenithCol, t);
   // sun glow
   float sun = max(dot(normalize(vDir), normalize(uSunDir)), 0.0);
   col += vec3(1.0,0.75,0.45) * pow(sun, 220.0) * 2.0;
   col += vec3(1.0,0.85,0.65) * pow(sun, 12.0) * 0.15 * (1.0 - alt);
   // lower hemisphere dark/haze
   if (vDir.y < 0.0) { col = mix(vec3(0.28,0.36,0.42), horizonCol, smoothstep(-0.2,0.0,vDir.y)); }
   gl_FragColor = vec4(col,1.0);
 }
 `,
 side: THREE.BackSide,
 depthWrite: false
});
```
Need stars separate. At alt>70km, sky shader still blue-ish? `alt=0.7` -> horizon dark, zenith dark. Good. At 100km black. At 70km alt .7, still some. Need stars opacity smoothstep(70k,100k). Good. At 100k clearly. Sky at 100k near black. Need maybe add atmospheric blue band near horizon? At high, horizon black? "black at 100 km". Good.

But sky sphere follows camera. Need if camera inside? radius 1e6. Use `sky.scale.setScalar(1)` and position copy camera. Since vertex uses local position, okay. Need `sky.frustumCulled=false`. Add. Need sky renderOrder maybe -1. But depthWrite false. It will render with opaque. If depthTest true, background. Fine. Need maybe `material.depthTest=false`? If sky depthTest false and renderOrder -1, it draws behind? With depthTest false it draws regardless; then other objects draw over. Good. Set depthWrite false, depthTest false, side BackSide, renderOrder -1000. Then stars renderOrder -900? But if sky draws first, stars after with depthTest true? Sky no depth. Ground draws later opaque. Stars transparent maybe after all? Transparent objects render after opaque; star depth test will occlude by ground. Good. Sky is opaque? ShaderMaterial transparent false, renderOrder -1000. Good.
Need sky sphere follow camera but if renderOrder -1000 and depthTest false, okay. Stars are Points transparent; renderOrder 10 maybe. They will render after opaque and after sky. Good. Need star opacity update.

Stars:
```
const starCount=2500;
const starPos = new Float32Array(starCount*3);
const starColors = new Float32Array(...);
for each random direction on sphere radius 900000; avoid near horizon? all.
const starGeom...
const starMat = new THREE.PointsMaterial({size: 2.0, sizeAttenuation:false, transparent:true, opacity:0, vertexColors:true, depthWrite:false, depthTest:true});
const stars = new THREE.Points(...); stars.frustumCulled=false; scene.add(stars);
```
Need `sizeAttenuation: false` and size maybe 2.5. At 4K maybe. Use 2.0. Color random. At high, opacity 1. Need update `stars.position.copy(camera.position)`. At high, stars visible. Need if star points at radius 900000 and camera far 5e6. Good.

Earth sphere:
Need generate. Maybe create Earth with a shader to avoid texture. But requirement procedural textures for ground etc. Earth can be shader. Let's create Earth sphere with custom shader that colors ocean/land and has atmosphere. But PBR? Maybe not. Could use MeshStandardMaterial with canvas earth texture. Need texture. Let's generate equirectangular with noise. Use 1024x512. Draw ocean, then random continents using ellipses. Need no external. The local area at top may not align, but local plane covers at low. At high, generic. Use `earthTex.colorSpace = SRGBColorSpace`. `earthTex.wrapS = RepeatWrapping`. Sphere geometry radius R, width 128 height 64. Mesh position (0,-R,0). Material MeshStandardMaterial({map: earthTex, roughness:0.9, metalness:0.0}). But directional light at low position may not light Earth high? The sun direction fixed world. At high altitude, Earth lit. Need ambient. Use. But if local plane hidden, Earth sphere visible. Need atmospheric haze? At high, no fog. Could add a thin atmosphere shader sphere? Maybe not.

Need local ground fade with altitude. If we have local ground plane and Earth sphere, at high local plane should hide. We can group all local ground/roads/buildings/pad? The pad and tower should stay near launch; at high camera far, they are tiny. The local ground plane 40km might be visible as flat patch; Earth sphere with generic land. We can fade local ground material opacity based on altitude > 30km? But material transparent and many objects? Could set `localGroundGroup.visible = rocket.alt < 60000`? At high, hide local ground and maybe pad? But pad is near launch and should be visible from high? At 100km, 90m pad invisible. Hiding local ground may reveal Earth sphere. But local objects could float above Earth sphere? At high, they are tiny. Could keep. Need ground plane not visible. We can set opacity of ground material? Use transparent. If ground material is MeshStandardMaterial, set transparent true and opacity. But then ocean? Could fade both. Or simply hide `localSurfaceGroup` when alt>40000. But pad remains. At 100km, Earth sphere. At 50km, local plane 40km maybe small. Hide at 30km. Good. Need no pop? Could fade. Use material transparent and opacity update? Need separate materials for land, ocean. Set `landMat.transparent=true; opacity = 1 - smoothstep(20000,60000,alt)`. But transparent ground may render weird with ocean under. Could use. Or hide at 50k. Simpler: `localSurface.visible = rocket.alt < 40000;`. Pop maybe at 40km, but camera far. Could fade with material. Let's implement fade for ground materials:
- landMat and oceanMat `transparent: true`, `opacity` updated. Need depthWrite? If transparent, depthWrite false? Could set depthWrite true? For ground, transparent with depthWrite true? It may occlude. But at low opacity 1. If opacity <1, depthWrite false. We can set `landMat.depthWrite = false`? That could cause issues. Maybe just visible toggle. At 40km, camera near rocket at 40km; local plane far below, small. Pop not noticeable? Could be. Use `localSurface.visible = alt < 45000`. At 45km, local plane 40km edge maybe still. Hmm.

Alternatively make local ground plane huge 200km and don't hide. At high, flat plane extends to horizon? At 100km altitude, horizon distance ~1130km, so 200km plane edge visible as a line, not Earth curve. Need hide. Use Earth sphere.

Maybe create Earth sphere with a local green patch? But generic. Let's use hide.

Need local ground plane and ocean. At low, camera near pad. Need horizon behind pad: ocean plane. Good. At high, Earth sphere. Need Earth sphere always present but local plane hides near. At high, local surface hidden. Pad and tower still visible tiny. Earth sphere has ocean/land. Fine.

Need local ground group includes land, ocean, roads, buildings, vegetation. Hide at alt>45000? But at high, coast view should show Earth. Use fade maybe. Let's use visibility toggle at 60000? At 60km, local 40km plane still maybe visible but tiny. Could fade via `material.opacity`. We can create a function updateLocalSurface(alt):
```
const fade = 1 - THREE.MathUtils.smoothstep(alt, 20000, 60000);
landMat.opacity = fade; oceanMat.opacity=fade; roadMat.opacity=fade; ...
```
Need transparent true. Many materials. Could set group visible = fade > 0.01. But opacity fade. For performance, okay. Need vegetation material transparent? InstancedMesh material. If fade, set. But all local materials maybe. Could skip fade and hide at 40km. Simpler. I think hide at 50000. At 50km, horizon? Local plane 40km. From 50km, horizon distance ~800km; plane edge visible. But the rocket at 50km maybe x=10km. Camera near rocket; local plane below, edge at 40km maybe visible. But if hidden, Earth sphere generic. Pop might be okay. Could fade by setting `localGroup.visible = alt < 45000`. At 45km, edge still. Hmm.

Maybe create local plane as a circular disc radius 30km instead of square; at high, edge circle. Hide at 30km. Good.

Let's not overcomplicate. Use `localGroup.visible = rocketState.alt < 30000` and Earth sphere. At 30km, local land edge maybe hidden by fog? But fog density at 30k reduced. Hmm. Could set visible < 20000. At 20km, pad tiny. Fine. The camera at 20km, local plane 40km, Earth sphere below. Could pop. But acceptable? Need realism. Maybe use local ground as a sphere cap with curvature to avoid edge. Let's explore a more integrated Earth.

We could create a "ground sphere" with radius R, and apply a custom shader to color land/ocean and local pad objects placed on top. The local ground texture can be on a spherical cap. But roads/buildings flat at y=0 will be slightly above sphere at x,z; over 10km, sphere drops 7.8m. Roads would float. Could place them at y = - (x²+z²)/(2R) to conform? For small distances up to 10km, drop 7.8m; we can set each object y accordingly. But many. At high, no local plane. The sphere itself has green/ocean. Need coast. We can generate a shader for Earth with land around launch and ocean. But local pad at y=0. The sphere top at 0. Roads at y=0.1 may be slightly above at 10km. Not noticeable from low camera. At high, local objects tiny. Could use sphere for ground, no flat plane. But procedural ground texture on sphere? Need local green scrub and ocean. Could use a canvas equirectangular texture with a large green continent around top? Hard to align. Use shader with noise and coast based on local position? But sphere geometry local coordinates. We can use a custom ShaderMaterial with world position? Need fragment. Could color based on latitude/longitude. For local area, if local x positive > 8000, ocean; else green. But sphere shader doesn't know local pad coordinate easily? We can pass a local coordinate via vWorldPos and compute distance from top. Use world position. At top, world y≈0, x,z. Use `if (length(vWorldPos.xz) < 8000) land else ocean`. But Earth sphere is centered at (0,-R,0). World position on sphere. For any point, xz distance from launch. If <8km land; >8km ocean. But at far side of Earth, xz huge ocean. This creates a circular island of radius 8km, not Florida coast. But from high, a green circular island with ocean around. Could add noise to coast: threshold 8000 + noise. That looks like an island, not Florida. Requirement Cape Canaveral coast, maybe okay if coast. But local plane with roads/buildings on land. We can remove local plane and use sphere shader. However low camera sees ground sphere nearly flat, with texture? Need shader procedural green. Could use shader with noise for scrub, roads separate. This may be more realistic and supports curve. But complexity with lighting/shadows. Use MeshStandardMaterial with onBeforeCompile? Or ShaderMaterial not PBR. Could use vertex colors? Hmm.

Maybe use a large plane for local detail and a separate Earth sphere at high. Simpler. We'll do.

Need "aerial perspective distant things paler and bluer". FogExp2 and sky. Good.

Need roads and buildings:
- Add a few dark asphalt roads as long planes on land, maybe from pad to left. Use BoxGeometry thin. Add lane markings? not necessary.
- Low buildings: boxes with gray walls, dark roofs, maybe 6-10 around. Use procedural concrete texture. Add some white/blue.
- Vegetation: InstancedMesh of low-poly shrubs. Need 800 instances. Use `IcosahedronGeometry(1,0)` scaled. Material with vegetation texture. Need distribute on land x<8000, z ±20000, avoiding pad/roads. Use deterministic random? Use Math.random. Need shadows? InstancedMesh castShadow maybe false to save. Receive shadow? maybe.
- Could add palm trees? not necessary.

Need "flat land with green scrub vegetation". Good.

Need "roads and low buildings around it". Good.

Need pad details: concrete pad with flame trench. Need maybe water deluge? no.

Need lightning masts: tall lattice. Good.

Need camera initial and chase. Need maybe camera sees tower and rocket. Need update look. Use `cameraLook` vector.

Camera smoothing:
```
const camInitial = new THREE.Vector3(-115, 5.5, 95);
const camLookInitial = new THREE.Vector3(0, 35, 0);
let camLook = camLookInitial.clone();
const chaseOffset = new THREE.Vector3(-55, 18, 65);
function updateCamera(dt, state) {
 const rocketWorld = new THREE.Vector3(state.x, padTop + state.alt, 0);
 const clear = state.alt > 88; // tower
 const targetPos = new THREE.Vector3();
 let lookTarget = new THREE.Vector3();
 if (!clear) {
   targetPos.copy(camInitial);
   lookTarget.set(0, 32, 0); // maybe track rocket center? low camera look up at rocket. At t=0 look 35. As rocket rises, look at rocket center until clear? If rocket rises, camera still low. We can look at rocketWorld + y*35, clamped. This gives looking up. But if rocket at 150m, look at 150, camera y5 -> up. Good.
 } else {
   targetPos.copy(rocketWorld).add(chaseOffset);
   lookTarget.copy(rocketWorld).add(new THREE.Vector3(0, 34, 0));
 }
 // smooth
 const posAlpha = 1 - Math.exp(-dt * (clear ? 2.0 : 4.0));
 camera.position.lerp(targetPos, posAlpha);
 camLook.lerp(lookTarget, 1 - Math.exp(-dt*4));
 camera.lookAt(camLook);
}
```
But at liftoff, if targetPos initial fixed and camera starts exactly. Look target should follow rocket until clear. Use:
```
const lookTarget = new THREE.Vector3(state.x, padTop + state.alt + 35, state.z);
```
At alt=0, y=37. At alt=150, y=187. Camera low sees. When clear, chase look target rocket center. Good.
At clear, targetPos = rocketWorld + chaseOffset. But chaseOffset world (-55,18,65). At x high, camera. Smooth. Need within 100. Offset length sqrt(55²+18²+65²)=87.5. Good.
Need if camera gets too close to ground when chase at low? At clear alt>88, rocket y=90, camera y=108. Fine.
Need camera not below ground: if camera.position.y < 3, set 3.
Need at high altitude, camera near rocket. Good.
Need look target maybe add forward? For high, if camera is behind, rocket. Fine.
Need maybe camera FOV changes? Could keep. At high, rocket 70m at 80m distance fills view. Good.
Need if rocket x moves fast, camera lags? alpha 2 per sec; speed 30, rocket moves 10 m/s? Actually simulated, render real. At x30, rocket speed maybe 1000 m/s *30? Wait camera follows in real time; rocket state advances 30x, so rocket position moves fast. Camera smoothing with dt real might lag huge. At high altitude, rocket vertical speed after 200s maybe? Let's estimate final vertical ~? T/m ~7e6/300k=23 m/s²; 200s, minus g ~? vertical ~ maybe 2-3 km/s. At x30, per real second moves 60km. Camera cannot follow if smoothing. Need camera should follow closely, not lag. Use chase offset directly with slight smoothing? Requirement smooth camera motion. At high speed, need keep within 100m. If we lerp with time constant 0.5s, at 60km/s lag 30km, not within 100. Need camera track tightly. Could compute target and set camera position directly or lerp with high alpha. But smooth? At high speeds, direct target moves smoothly (rocket trajectory smooth). Use `camera.position.lerp(targetPos, 1 - exp(-dt * 20))` maybe lag 3km. Need within 100. Use direct copy when clear? Then camera exact; motion smooth because rocket trajectory smooth. At transition, need smooth. We can use `camera.position.lerp(targetPos, 1 - Math.exp(-dt * 8))` but at high speed lag. Better after chase, set camera position = targetPos plus small lag? At high speed, direct is okay. Use `camera.position.copy(targetPos)` when clear and transition done? But transition from low to chase: use lerp for first seconds. Could use `camera.position.lerp(targetPos, 1 - Math.exp(-dt * 12))` and then after maybe `camera.position.copy(targetPos)`. At 60 km/s, lag 5km. Not within 100. Need direct. Could use a "chase camera" that is directly tied to rocket with a smoothed offset? Since rocket moves smoothly, direct is smooth. The transition can be a short lerp; after transition, direct. But if user switches speed to 30, rocket moves fast; direct avoids lag. Use:
```
if (state.alt < 88) fixed...
else {
  const alpha = 1 - Math.exp(-dt * 6); // for transition only? 
  if (chaseBlend < 1) { chaseBlend += dt*1.5; camera.position.lerp(targetPos, alpha); }
  else camera.position.copy(targetPos);
}
```
But if camera copies target, no smoothing at high; but target is smooth. Good. Need look target direct too. Maybe use lerp look with dt*8. At high speed, look target moves fast but direct. Use copy. Smooth enough.
Alternatively define camera target and use exponential smoothing with time constant proportional to distance/speed? Not. Direct.

Need "once rocket clears tower viewer travels with it, close to rocket ... Smooth camera motion." We can use a spring with high stiffness. But direct is smooth because trajectory continuous. At transition, use lerp. We'll implement a `chaseBlend` 0..1; when alt > 90, increase by dt*1.5; camera.position = lerp(initialPos, chaseTarget, smoothstep(chaseBlend))? But initialPos fixed. At high speed, after blend 1, copy. The blend lasts 0.67s real; at 10x rocket moves ~? 0.67*10=6.7s sim, altitude maybe hundreds m; okay. At 30x, moves 20s, huge. But user can set 30 after 10; chase blend likely already done? At t=10, alt ~150, chase starts, speed auto 10. If user chooses 30 at t=0? They can press 3; then speed 30 from start, rocket clears at 0.25s, chase blend during high speed could lag. Need camera direct maybe. We can set chaseBlend based on altitude and just direct. Maybe initial camera transition can be handled by lerp with factor high enough. At 30x, rocket moves 30x; camera lerp with dt*12 and 0.016 -> alpha .175; lag. Not good. But if speed 30, rocket moves 30x; camera should follow. Could use `camera.position.copy(targetPos)` after clear immediately. The transition from fixed to chase may be a cut, but smooth? Could use a short blend with time in simulated? Hmm. We can set camera target and use `camera.position.lerp(targetPos, 1 - Math.exp(-dt * 20))`; at 60km/s lag 3km. Not within 100. Need direct. Use direct when clear. The "smooth" can be from rocket trajectory and lookAt; at transition there might be a cut. To avoid cut, set initial camera near chase offset at liftoff? But requirement low camera near pad. Could have initial camera low and as rocket clears, a quick transition. Maybe acceptable. Could implement a blend that uses high alpha but also clamps distance:
```
const desired = targetPos;
const alpha = 1 - Math.exp(-dt * 12);
camera.position.lerp(desired, alpha);
const maxLag = 100;
if (camera.position.distanceTo(rocketWorld) > 100) {
  // pull camera toward desired until within 100
  const dir = camera.position.clone().sub(rocketWorld).normalize();
  camera.position.copy(rocketWorld).addScaledVector(dir, 95);
}
```
But if target desired within 100, camera may still lag far. This clamps. Could still. At high speed, camera pulled along. But direction could weird. Use direct after transition. Simpler: if alt > 90, set camera.position.lerp(targetPos, 1 - exp(-dt*20)); then if distance to rocket > 120, set to target. This keeps within 100 mostly. At high speed, distance >120 then copy. Good. But target may be 87m, camera copied. Fine. Let's do:
```
camera.position.lerp(targetPos, 1 - Math.exp(-dt * 8));
if (camera.position.distanceTo(rocketWorld) > 110) camera.position.copy(targetPos);
```
At low, distance to rocket large, but only apply when chase. Good.
Look target smooth with similar, if distance? Use copy if high speed? Could use `camLook.lerp(lookTarget, 1 - exp(-dt*8))`, but at high speed lag. Use direct maybe. For smooth, use lerp but clamp? We'll copy when chase and high speed? Maybe direct. Use `camLook.lerp(lookTarget, 1 - Math.exp(-dt * 12));` and if distance >200, copy. Fine.

Need sky altitude drive. `skyUniforms.uAltitude.value = state.alt` (or rocket alt). Stars opacity = smoothstep(70000,100000,alt) maybe at 70 zero, 100 one. Requirement stars above about 70 km and clearly visible above 100 km. Use `smoothstep(60000, 90000, alt)`? They said above about 70. Use `smoothstep(70000, 100000, alt)`. At 100 exactly 1. Good. Need star opacity maybe 0.9. At 70 0. At 85 .5. Good.
Need sky at 100k black. Shader uses alt. Good.

Need Earth curve from high. Earth sphere with radius R. But if local ground hidden at 30km, at 30km Earth sphere visible. At 100km, camera at x maybe 20km, y100km; sphere below. Need camera far. Good. Need Earth sphere not fogged? scene fog density update to 0 at high. At low, fog may fog Earth sphere at distance >? The sphere top near 0, but beyond local plane. Fine.
Need Earth sphere position. `earth.position.set(0,-R,0)`. Geometry SphereGeometry(R, 128, 64). But radius huge; camera near top. Need texture. Material `MeshStandardMaterial({map: earthTex, roughness: 1, metalness: 0})`. It may be lit by sun. At high, okay. Need no shadow. `receiveShadow` false. `frustumCulled=false` maybe.
Need local surface hidden at alt > 30000. But pad etc still. Need maybe roads/buildings visible? At high, no. Could hide `localSurface` but not pad? Local surface group includes ground/ocean/roads/buildings/vegetation. Hide at 30k. Pad remains; from 30k tiny. Earth sphere generic. Good.
Need coast in local. Ocean plane. At low, land plane. Need ocean behind pad. Let's define:
- land plane: PlaneGeometry(30000, 30000) at y=0.0, center x=-7000, z=0 -> extends x=-22000 to 8000. Camera at -100, ocean beyond x=8000. Good. Pad at 0. Land extends to x=8000. Rocket at t=200 maybe x? Could be >8000, over ocean. Good. 
- ocean plane: PlaneGeometry(300000,300000) at y=-0.1, center x=150000? Wait if center x=150000, extends 0 to 300000, under land from 0 to8000. But ocean should be visible x>8000. Plane at y=-0.1 under land; land covers x<8000. At x>8000 ocean. Good. But plane extends x 0..300000. Center x=150000, size 300000. z ±150000. Good. But at x<0 (camera side), no ocean? Land covers x<8000 to -22000, beyond -22000 no ocean? Could be land? Maybe. Ocean plane from x=0 only; at x=-30000 no. But camera at -100 sees land. Fine. Could make ocean plane entire 300000 centered 0, but land covers. Use center 0, size 300000. Then ocean under land; at x>8000 ocean. But at x<-22000 also ocean. Fine. Simpler. `ocean` plane size 300000 at y=-0.2. Land plane at y=0.0 on top. Good.
- Need pad at y=2.4, land y=0.0. Good.
- Need coast line maybe add a beach strip at x=8000? Could add a sand-colored plane strip at x=8000? Not necessary. Could add low dunes? no.

- Roads: dark planes at y=0.05, e.g. along x from -20000 to 8000 at z=-1000, width 20. Another road. Use BoxGeometry(28000,0.1,20) at y=0.06. But plane on land. Need road material dark gray. Add. Buildings around. Vegetation. Good.

Need pad shadow. Use receiveShadow.

Need "launch tower next to rocket" at x=-16,z=0. Need rocket at x=0. Good.

Need maybe camera initial at (-120, 5.5, 95) looking at rocket; tower at -16,0. The tower may be between camera and rocket? Camera x=-120,z=95; line to rocket x=0,z=0. Tower at x=-16,z=0. At z=0, line x? Parameter from camera to rocket: z 95->0. At z=0 only rocket. Tower z=0 at x=-16, not on line? line at z=0 x=0. So tower left of rocket, not block. Good.
Ocean behind rocket x>8000. Camera looks toward +x and -z; beyond rocket at x positive. Good.

Need launch pad maybe on land near coast x=0, coast x=8000. Good.

Need "Florida coast" maybe add low buildings and vegetation. Fine.

Need flame trench orientation along z. Smoke rolls sideways out along z. Camera at z=95 sees smoke toward camera (positive z) maybe. Good. Need smoke maybe obscures pad, realistic. But not too much. Max 900, opacity. Need performance.

Need smoke emission while rocket t < maybe 30s or alt < 250. At t=0, 10s. At speed 10, 10s sim in 1s real; emission based real dt 60/s -> 60 particles. Not enough? Need liftoff at speed 10 quick. Could use emission based simulation time? We want large clouds even at high speed. Could spawn based on real dt but also if rocket alt < 100 and t<30. At speed 10, real 1s, 60 particles. Maybe okay. At x30, 0.33s, 20 particles. But requirement large. Could increase rate 150/s. Max 900. At x1 10s ->1500, cap. Fine. Use rate 120/s. At 10x 10s sim -> 1s real, 120 particles. Good. At 30x 0.33s ->40. Maybe. Could spawn based on simulation dt * 30? But then at 30x huge. Maybe use real dt * (1+speed*0.2)? Hmm. Use `smokeEmitAcc += dt * 90` and spawn. At x30 30/s real? Actually 0.016*90=1.44 per frame, 86/s. 0.33s ->30. Enough. At x1 10s ->900 cap. Good.
Need stop after rocket alt > 200 or t>35? If speed high, by 0.33s rocket maybe 20m? Actually 30x, t=10s, alt 150. Stop at 200 maybe t=13, real 0.43s. Spawn 38. Could still be okay. Maybe emit while t<25 regardless. Use. Need large clouds at liftoff. At x30, only 0.8s real before stop, 90 particles. Fine.

Need smoke positions. Spawn at trench. Since trench along z, smoke exits ±z. Need maybe two streams. Use random. Initial y = padTop+0.2? padTop=2.4. Trench floor y=0.2; smoke from trench mouth maybe y=2.0. Use y = padTop - 0.2 + random*1.0? But if smoke at pad top, billows. Let's spawn at y=1.5, z ± (10+random*25), x random ±4. Velocity z ± (8+random*15), x random ±3, y random 0.5. Then age. Good. Need not spawn inside pad? It will rise. Fine.
Need update smoke ground collision: if y < 1.0, y=1.0; vy = max(vy,0.2). As age increases, rise. Good.
Need size: start 4-10, end 25-60. At distance 100, size 40 -> 120px. Large. Good.
Need opacity: 0.0 -> 0.55 -> 0. Use `const u = age/life; opacity = smoothstep(0,0.08,u)*(1-smoothstep(0.55,1,u))*0.65`. Need per-particle base opacity maybe. Use array. Could set.

Need smoke shader `uMap` texture. Need `uColor` white. Could add slight color variation? maybe not.

Need plume flame. Need dynamic scale. Let's build:
```
const flameGroup = new THREE.Group();
const flameCore = new THREE.Mesh(new THREE.ConeGeometry(0.9, 12, 16, 1, true), new THREE.MeshBasicMaterial({color:0xffffff, transparent:true, opacity:0.95, blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide}));
flameCore.rotation.z = Math.PI; flameCore.position.y = -6; // base at 0? For height 12, mesh center -6 -> base y=0, apex -12.
...
```
Wait geometry ConeGeometry radius .9 height12, default apex +6, base -6. Rotate z π: apex -6, base +6. Mesh position y=-6: base at 0, apex -12. Good. But `rotation.z=Math.PI` plus position. Need maybe use `geometry.rotateZ(Math.PI)`? If mesh rotation, position? Fine. Need no scale issue. For outer height 40, mesh position y=-20. Add.
Need mach diamonds: Use small octahedron or sphere along y=-5,-10,-15? They should be bright white. Use `MeshBasicMaterial` additive. Maybe 4 small `SphereGeometry(0.6,8,8)` scaled x/z? Position y=-4,-9,-14. Need animate scale. Could attach. Use `flameGroup.add`.
Need flame group scale. If we scale entire group by factor, heights change. But if meshes have positions set, scaling group scales positions and sizes. Good. `flameGroup.scale.set(radiusFactor, lengthFactor, radiusFactor)`? Non-uniform. But group also includes mach diamonds. Fine. Need core radius and length. Use group scale. However `flameGroup` at local y=0. Need if scale y, flame extends. Good. But if x/z scale, width. Use `flameGroup.scale.set(w, l, w)`. Need dynamic. At alt 0, w=1, l=1. At high, l=3, w=2. But if flame group is child of rocket, scaling y around origin at nozzle. Good.
Need flame materials flicker: opacity = base * (0.85 + 0.15*sin(...)+noise). Use time. Need maybe `flameCore.material.opacity` etc. Use arrays. Need type cast. Materials are MeshBasicMaterial. Store.
Need engine flame light. `const flameLight = new THREE.PointLight(0xffb066, 9000, 600, 2); flameLight.position.set(0,-8,0); rocketGroup.add(flameLight);`
Need maybe second light for pad? One enough. Need light position maybe local y=-10, but flame extends down; okay. If scaled? no.
Need point light intensity flicker. At high altitude, light doesn't affect much. Need maybe no shadows.

Need rocket group with model. Need maybe add engine nozzles. Use helper `addCylinder`. Need ensure shadows.

Need use `MeshStandardMaterial` with map for body. Need CanvasTexture. Need no external.

Need "physically based materials" all main. Use MeshStandardMaterial for rocket, pad, tower. Flame basic.

Need "bloom for flame". Composer. Need bloom strength maybe 1.0. Need `UnrealBloomPass` threshold 0.7. At high, flame bright. Need maybe stars bloom? okay.

Need "ACES tone mapping". `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;` OutputPass uses renderer tone mapping. Good.
Need `renderer.outputColorSpace = THREE.SRGBColorSpace;` default.

Need no external assets. All generated. No network.

Need TypeScript strict. Potential issues:
- `CanvasRenderingContext2D` type available DOM.
- `THREE.Texture` type. `CanvasTexture`.
- `material.opacity` etc.
- `new THREE.BufferAttribute` usage.
- ShaderMaterial uniforms type. Access `smokeMat.uniforms.uPixelRatio.value` okay because uniforms is any? In three types, `ShaderMaterial.uniforms: { [uniform: string]: IUniform }`, IUniform.value any. Fine.
- `EffectComposer` setPixelRatio exists? Let's verify. In three types, `EffectComposer` has `setPixelRatio(pixelRatio: number): void`. Yes.
- `UnrealBloomPass` constructor types.
- `OutputPass` no args.
- `renderer.setAnimationLoop(callback)`.
- `window as any`.

Need maybe no `@types/three`? In environment likely. Fine.

Need create overlay style. Need maybe use `document.createElement('div')`. Need `style` property. TypeScript strict.

Need `requestAnimationFrame`? use renderer setAnimationLoop.

Need first frame ready after composer render. If renderer fails? no.

Need maybe expose `__ready` after first frame. Use variable.

Need mission data overlay update. Could update each frame. Need if user clicks buttons. Need update active class. Use `speedButtons` array. Need if viewer choice null, active auto? Could show "AUTO". But buttons only. Need set active on choice. If auto, maybe no active or based on current. Could update active each frame. Simpler: when click set viewerSpeed; update active. On reset clear and update. In overlay, speed display current. Need maybe active based on current. Could call `updateSpeedButtons()` every frame? If auto switches at 10, active changes. Fine. But buttons maybe. Use function:
```
function updateSpeedButtons() {
 const current = currentSpeed();
 speedButtons.forEach((b,i)=> b.classList.toggle('active', speedOptions[i]===current));
}
```
Call in render or when change. Need classes. Use inline CSS.

Need keyboard. `e.key` for '1','2','3'. Maybe prevent default? no. Could also key 'p' pause? not required. But maybe useful. Not needed. Could add space pause? Not required. Avoid.

Need `reset` clears viewer choice and resets camera? We can. Need if reset while paused? Maybe unpause? Not specified. Leave. But if reset and paused, rocket on pad. Fine.
Need reset trail same array. `trail.length=0`. Need step pushes. Need if reset then state t=0. Need smoke? Could reset smoke particles. Need `clearSmoke()` maybe. If reset, clear. Need not affect trail array. Good.
Need reset camera to initial and chaseBlend. Maybe set `camera.position.copy(initialCam)`, `camLook.copy(initialLook)`. But if reset, render loop update. Good.
Need reset speed choice. Need update buttons.
Need reset mass etc.

Need maybe state().acc after reset. Compute. Need state speed current. `getSpeed` uses state.t. At reset t=0 -> 1.

Need "paused: boolean (when true, render loop does not call step())". Our render loop checks `if (!rocketApi.paused)`. Good.

Need `step(dt)` "advances simulated time by dt seconds (any dt; use substeps inside)". If dt negative? ignore. If NaN? not. Use `if (!(dt > 0)) return;` but dt could 0. If NaN false. Good. If dt > 0, while. Need trail push once even if dt small? yes. If dt=0 maybe no. Fine.

Need fixed substep at most 0.02. Use `const sub = Math.min(0.02, remaining);` but if remaining >0. Need avoid floating infinite: `while (remaining > 1e-9)`. If remaining = 1e-10, not advance? negligible. Fine.
Need integrate with midpoint. Use pitchAt(tMid). Mass at tMid. Gravity at altitude maybe. Use semi-implicit. Good.

Need "rocket cannot go below pad." If alt<0 set 0. But if alt=0 and vy<0 set 0. If on pad and thrust less than gravity? At t=0 thrust >. At burn end, rocket high. If step huge after burn and altitude maybe? no. If alt=0 and thrust insufficient (e.g. reset and step at t>200? reset t0). Fine. Need if alt=0 and vy=0 and ay<0? could stay. Good.
Need maybe horizontal position can go negative? no.

Need thrust zero after burn. At t>=200. Mass dry. Good.
Need "limited to 3*m*g0 (throttle)". Use min. At t=0, T nominal. Good.
Need "mass falls linearly from m0 to dry during burn". Use. At t=200 dry. Good.

Need pitch never decreases. Our smoothstep. At t=10 starts. At t=150 .5. Good.

Need camera at high with rocket pitch. Chase offset world fixed; rocket tilts. The camera might not be behind direction. Fine.
Need rocket body orientation with pitch. But if rocket tilts, its top moves; camera looks at rocket base + 35 along local? Currently look at rocketWorld + (0,34,0) vertical, not along tilted axis. At pitch .5, rocket center is at x= sin(p)*35, y=cos(p)*35. Camera look at vertical above base; rocket top may be offset. Could use rocket axis:
```
const axis = new THREE.Vector3(Math.sin(pitch), Math.cos(pitch), 0);
const rocketCenter = rocketWorld.clone().addScaledVector(axis, 35);
```
Look target = rocketCenter. Chase offset maybe relative to axis? Use world offset. Good. At high pitch .5, center x+16.8. Camera offset (-55,18,65). Fine.
Need camera target at chase: rocketWorld + chaseOffset. But if rocket tilted, camera behind? okay.
Need camera at high, look at rocket center. Good.

Need maybe camera initial look at rocket center. Use axis.

Need update rocket group rotation.z = -pitch. But group origin at base. Good.

Need plume direction: attached to rocket group, local -Y. When rocket tilts, flame points along -axis. Physics thrust along axis. Good. But flame group scaled y. Good.

Need engine section nozzles at bottom. Good.

Need body texture mapping. Need create bodyTex with white and markings. But cylinder texture wraps; text may appear upside? Need set `bodyTex.flipY`? CanvasTexture default flipY true. Fine.

Need maybe add `bodyTex.wrapS = RepeatWrapping; bodyTex.repeat.set(1,1)`. No.

Need "flag and lettering drawn on a canvas texture". We'll draw US flag. Need perhaps `ctx.fillText('FALCON 9', ...)`; use `ctx.font = 'bold 80px sans-serif';` no external. Flag: draw stripes and blue canton with stars? Could draw small white dots. Good.
Need maybe body texture with "FALCON 9" vertically? Fine.

Need "darker band" maybe interstage. Good.
Need "engine section with nozzles". Good.
Need "nose fairing". Good.

Need "launch pad with flame trench". Good.
Need "lattice launch/umbilical tower next to rocket". Good.
Need "tall lattice lightning-protection masts around pad". Good.
Need "roads and low buildings". Good.
Need "green scrub vegetation". Good.
Need "Atlantic Ocean on horizon behind pad". Good.
Need "pale hazy sky near horizon (fog/haze)". Good.
Need "atmospheric scattering in sky (e.g. Sky addon or own shader)". We use own shader.
Need "aerial perspective distant paler/bluer". Fog.
Need "bloom". Good.
Need "procedural textures for concrete, ground, vegetation". Good.
Need "liftoff blinding white-yellow core at nozzles fading orange, Mach diamonds". Good.
Need "flickering light from plume lights pad and rocket". Good.
Need "large billowing white steam and smoke clouds roll sideways out of flame trench along ground then rise. Build clouds from many soft particles/sprites". Good.
Need "plume grows longer/wider as air thins". Good.
Need "contrail stays in sky and drifts slowly". Fixed line + maybe drift. Good.
Need "camera low near pad looking up at liftoff; once clears tower travels with it close within 100m; smooth". Good.
Need "Sky from blue at ground to black at 100km. Stars appear above 70km and clearly above 100km. Drive from rocket altitude." Good.
Need "Trail visible white contrail from trail points." Good.
Need "No external assets". Good.

Need maybe add `scene.add(sky)`, etc. Need `scene.background`? no.

Need renderer creation. Must append canvas to document.body. Need set `renderer.domElement.style` maybe. Use `document.body.appendChild(renderer.domElement)`. Need ensure body margin 0 via CSS. Create style. `renderer.domElement.style.position = 'fixed'; left=0; top=0;`? Canvas. Use CSS. Need `body { margin:0; overflow:hidden; }`.
Need maybe `renderer.setSize`. Good.

Need composer. `const composer = new EffectComposer(renderer);` `composer.addPass(renderPass); composer.addPass(bloomPass); composer.addPass(outputPass);` Need order: RenderPass -> UnrealBloomPass -> OutputPass. UnrealBloomPass with threshold. Good.
Need maybe bloom pass resolution. `new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.9, 0.6, 0.8)`. The strength 0.9. Good.
Need maybe `bloomPass.strength = 1.0`. Fine.

Need maybe use `THREE.SRGBColorSpace` on canvas textures. For concrete/ground/vegetation/earth/body. Set `texture.colorSpace = THREE.SRGBColorSpace;`. Need `texture.wrapS/T`. For ground repeat. Need `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();`. Fine.

Need maybe create renderer before textures for anisotropy. Do.

Need implement functions.

Let's write code carefully.

Potential TS strict issues with `THREE.Material` vs specific. Helper `addBeam` returns mesh. Use types.

Code structure:

```
import * as THREE from 'three';
...
const win = window as any;

const g0=...
...
const renderer = new THREE.WebGLRenderer({ antialias:true, powerPreference:'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```
Need `powerPreference` type maybe `WebGLPowerPreference`. Fine.

Scene:
```
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xcbd8e8, 0.000028);
```
Need fog color? At high update density. Use `scene.fog as THREE.FogExp2`. We'll store `const fog = new THREE.FogExp2(...); scene.fog = fog;`

Camera:
```
const camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.1, 5e6);
camera.position.set(-120, 5.5, 95);
```
Need maybe `camera.lookAt`.
Add sky etc.

Textures:
Functions. Need `makeTexture(size, draw)`.

Let's design concrete:
```
function makeConcreteTexture(): THREE.CanvasTexture {
 return makeCanvasTexture(512, (ctx,w,h)=>{
  ctx.fillStyle = '#8d8a80'; ctx.fillRect(0,0,w,h);
  for (let i=0;i<20000;i++){ const x=Math.random()*w; ...; const v=120+Math.random()*60; ctx.fillStyle=`rgba(${v},${v-4},${v-10},${0.05+Math.random()*0.15})`; ctx.fillRect(x,y,1,1);}
  // panel lines
  ctx.strokeStyle='rgba(60,60,55,0.35)'; ctx.lineWidth=2;
  for (let i=0;i<=4;i++){ ...}
  // stains
 });
}
```
Need use Math.random, no deterministic. Fine. Need `makeCanvasTexture(size, draw)` with square. For earth use 1024x512? Need function with width,height. Could use `makeCanvasTexture(width,height,draw)`.
```
function makeCanvasTexture(w:number,h:number,draw:(ctx:CanvasRenderingContext2D,w:number,h:number)=>void): THREE.CanvasTexture { const c=document.createElement('canvas'); c.width=w; c.height=h; const ctx=c.getContext('2d'); if(!ctx) throw new Error('2d context'); draw(ctx,w,h); const tex=new THREE.CanvasTexture(c); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=...; return tex;}
```
Need `renderer` defined before calling. Good.

Ground texture:
```
const groundTex = makeCanvasTexture(512,512,(ctx,w,h)=>{
 ctx.fillStyle='#5b6b3a'; fillRect;
 // patches
 for 300: radial gradients green/brown.
 // scrub dots
 for 5000: small circles with colors.
 // maybe dry patches.
});
groundTex.wrapS=...; groundTex.repeat.set(24,24);
```
Need no external. Good.

Vegetation texture:
```
const vegTex = makeCanvasTexture(128,128,(ctx,w,h)=>{
 ctx.fillStyle='#3f5a2a'; ...
 for 400: random small ellipses green.
});
vegTex.wrapS=...; repeat 1.
```
Use on InstancedMesh material map. The geometry is icosahedron, UVs maybe. Good.

Body texture:
```
const bodyTex = makeCanvasTexture(1024,1024,(ctx,w,h)=>{
 ctx.fillStyle='#f2f2f2'; ...
 // panel lines horizontal/vertical
 // flag at x 120,y 200? 
 // draw flag: rectangle 180x100 with red/white stripes; blue canton with stars
 // text "FALCON 9" at x maybe 300 y 450, rotated? 
 ctx.save(); ctx.translate(650, 700); ctx.rotate(-Math.PI/2); ctx.fillStyle='#111'; ctx.font='bold 90px Arial'; ctx.fillText('FALCON 9',0,0); ctx.restore();
 // "SPACEX" maybe
 // black vertical line
});
```
Need cylinder texture orientation. Fine.

Earth texture:
```
const earthTex = makeCanvasTexture(1024,512,(ctx,w,h)=>{
 ctx.fillStyle='#12406b'; fillRect;
 // land blobs
 for 80: draw random ellipse with green/brown, using radial gradient? 
 // polar ice maybe.
});
earthTex.wrapS=THREE.RepeatWrapping;
```
Need maybe no alpha.

Soft particle texture:
```
const softTex = makeCanvasTexture(128,128,(ctx,w,h)=>{
 const g=ctx.createRadialGradient(w/2,h/2,0,w/2,h/2,w/2);
 g.addColorStop(0,'rgba(255,255,255,1)');
 g.addColorStop(0.25,'rgba(255,255,255,0.75)');
 g.addColorStop(0.6,'rgba(255,255,255,0.2)');
 g.addColorStop(1,'rgba(255,255,255,0)');
 ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
});
```
Need CanvasTexture colorSpace? For alpha map, sRGB maybe. Fine.

Materials:
```
const concreteMat = new THREE.MeshStandardMaterial({map:concreteTex, color:0xffffff, roughness:0.9, metalness:0.0});
const groundMat = new THREE.MeshStandardMaterial({map:groundTex, roughness:1.0, metalness:0.0});
const oceanMat = new THREE.MeshPhysicalMaterial({color:0x1c5d8c, roughness:0.25, metalness:0.0, clearcoat:0.4, clearcoatRoughness:0.3});
const roadMat = new THREE.MeshStandardMaterial({color:0x3b3b3c, roughness:0.95});
const buildingMat = ...
```
Need MeshPhysicalMaterial maybe. Good.

Add local surface:
```
const localSurface = new THREE.Group();
scene.add(localSurface);
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(300000,300000), oceanMat);
ocean.rotation.x=-Math.PI/2; ocean.position.y=-0.2; ocean.receiveShadow=true; localSurface.add(ocean);
const land = new THREE.Mesh(new THREE.PlaneGeometry(30000,30000), groundMat);
land.rotation.x=-Math.PI/2; land.position.set(-7000,0,0); land.receiveShadow=true; localSurface.add(land);
```
But plane rotation: PlaneGeometry lies XY, rotate -PI/2 -> XZ, normal up. Good. Land extends x from -7000±15000 => -22000 to8000. z ±15000. Good.
Need maybe land and ocean overlap at x<8000. Ocean at y=-0.2 under land. Fine.
Need roads:
```
const road1 = new THREE.Mesh(new THREE.BoxGeometry(26000,0.12,24), roadMat); road1.position.set(-6000,0.06,-1200); ...
```
Box y 0.06, land y0. Need roads maybe z. Add. Need maybe road to pad from left. Add. Use receiveShadow.
Need low buildings. Function addBuilding(x,z,w,d,h,color). Use box with concrete/building material. Add roof. Maybe 8. Need not too many. Use `buildingMat` and `roofMat`. Add windows? could use small boxes? Not necessary. Maybe low buildings with white walls and dark roof. Add.
Need vegetation. Use InstancedMesh:
```
const bushGeo = new THREE.IcosahedronGeometry(1,0);
const bushMat = new THREE.MeshStandardMaterial({map:vegTex, color:0x6b8b4a, roughness:1});
const bushCount=900;
const bushes = new THREE.InstancedMesh(bushGeo,bushMat,bushCount);
const dummy = new THREE.Object3D();
for i... {
 let x = -18000 + Math.random()*26000; // -18000..8000
 let z = -14000+Math.random()*28000;
 if (Math.abs(x)<70 && Math.abs(z)<70) ... // avoid pad
 // avoid roads? not
 const s=0.6+Math.random()*1.8;
 dummy.position.set(x, s*0.5, z); // bush height
 dummy.scale.set(s, s*0.7, s);
 dummy.rotation.y=Math.random()*Math.PI*2;
 dummy.updateMatrix();
 bushes.setMatrixAt(i,dummy.matrix);
}
bushes.instanceMatrix.needsUpdate = true;
bushes.castShadow = false; bushes.receiveShadow = true;
localSurface.add(bushes);
```
Need `bushes` type. Good. Could set frustumCulled false? no.
Need maybe avoid pad with if. Use `let x,z; do... while(Math.abs(x)<80 && Math.abs(z)<80)`; but random. Fine.

Need pad. Build group. `const padGroup = new THREE.Group(); scene.add(padGroup);`
Concrete slabs. Use `BoxGeometry`. Need concrete texture on box; UV. Use `concreteMat`. Left/right.
```
const slabL = new THREE.Mesh(new THREE.BoxGeometry(39,2.4,70), concreteMat); slabL.position.set(-25.5,1.2,0); slabL.receiveShadow=true; slabL.castShadow=true; padGroup.add(slabL);
...
```
Need trench floor:
```
const trenchFloor = new THREE.Mesh(new THREE.BoxGeometry(12,0.3,70), new THREE.MeshStandardMaterial({color:0x2a2a2a, roughness:1}));
trenchFloor.position.set(0,0.15,0); trenchFloor.receiveShadow=true; padGroup.add(trenchFloor);
```
Need trench walls maybe sides dark. The slabs sides at x±6. Add inner walls with concrete? Already slab sides. Add dark wall panels:
```
const wallL = new THREE.Mesh(new THREE.BoxGeometry(0.5,2.2,70), darkConcreteMat); wallL.position.set(-6,1.1,0);...
```
Maybe.
Need flame deflector in trench: a dark wedge maybe. Use BoxGeometry(8,0.5,12) rotated? Could skip.
Need pad edge maybe. Add some yellow markings? Use boxes? Not necessary.

Need tower. Use group at (-16,0,0). Need base y=0. Add concrete foundation? maybe.
Function addBeam. Need materials. `steelMat = new THREE.MeshStandardMaterial({color:0x9aa0a6, metalness:0.7, roughness:0.45})`. `darkSteelMat`.
Tower:
```
const tower = new THREE.Group(); tower.position.set(-16,0,0); padGroup.add(tower);
const towerHeight=90;
const legR=3.2;
const corners = [[-1,-1],[1,-1],[1,1],[-1,1]];
for each corner: a=(cx*legR,0,cz*legR); b=(cx*1.2,90,cz*1.2); add beam
for level=0..9:
 y=level*9; y2=y+9; width=...
 horizontal beams around four corners at y
 diagonal beams between corners at y to y2 (one per side)
```
Need top maybe.
Need umbilical arm at y=45: from tower x=0? Tower center -16. Arm to rocket at x=0. Use beam from (tower x+? local x=3?) to (16? world?). Since tower group local, add arm from local (3,45,0) to (16,45,0) (world x=0). Use beam. Need maybe two arms at y=35 and55. Add.
Need tower shadow. Each beam castShadow true, receive. Could be many shadows, okay. Need maybe `frustumCulled`.
Need lightning masts:
```
function addLightningMast(x:number,z:number) {
 const g = new THREE.Group(); g.position.set(x,0,z); padGroup.add(g);
 const h=120; const baseR=4; const topR=1;
 for four corners: bottom at ±baseR, top at ±topR
 for levels 0..6: y=level*17; ...
 add beam top spike maybe cylinder.
}
```
Need material maybe steelMat. Add 3. Use positions (55,0,-35), (-50,0,-40), (55,0,45)? Ensure not camera block. Good.
Need maybe tower lattice uses many beams, all castShadow. Could be heavy but okay.

Need rocket. Build group. Need materials. Add to scene.
```
const rocketGroup = new THREE.Group();
rocketGroup.position.set(0,padTop,0);
scene.add(rocketGroup);
```
Need body mesh. Use `CylinderGeometry(1.85,1.85,36.7,32,1,false)` etc. Need orientation. `mesh.position.y`. Add. CastShadow.
Need engine nozzles. Use `CylinderGeometry(0.35,0.5,1.2,10,1,true)`? Cylinder open ended, radius top? Need nozzle bell wider at bottom? Use `CylinderGeometry(0.35,0.55,1.2,12,1,true)` (radiusTop 0.35, radiusBottom 0.55). Position y=0.6. Need 9. Arrange around. Material dark metal, side DoubleSide? open. Use MeshStandardMaterial. Add. Need nozzle inner maybe. Fine.
Need engine section cylinder dark from y=1.2 to4.8. Add.
Need first stage cylinder. Use bodyTex. `CylinderGeometry(1.85,1.85,36.7,32,1,false)`. Position y=23.15. Need map. Add.
Need interstage dark cylinder at 42.5. Add.
Need second stage white cylinder. Add.
Need fairing cylinder white. Add.
Need ogive Lathe. Need `LatheGeometry(points,32)`. Points as Vector2. Add at y=60. Need cast.
Need maybe raceway. Add thin box at x=1.9? Could be outside. Use `BoxGeometry(0.12,40,0.12)` position (1.9,24,0) dark. It may float. Fine. Or cylinder.
Need grid fins: 4 boxes at y=39.5 around. Use dark metal. Add.
Need maybe landing legs folded? no.
Need body texture. Need material map. Need second stage maybe white. Use bodyMat? Could use bodyTex on first and second? If same map, second stage 10m shows markings weird. Use white mat for second/fairing. Need bodyMat for first. Add.
Need `rocketGroup` cast shadows. Meshes cast.

Need flame. Build after rocket. `const flameGroup = new THREE.Group(); rocketGroup.add(flameGroup);` Need at local y=0? Engine nozzles bottom at 0. Flame starts at y=-0.2 maybe. Add.
Materials:
```
const flameCoreMat = new THREE.MeshBasicMaterial({color:0xffffff, transparent:true, opacity:0.95, blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide});
...
```
Need cones. Helper:
```
function addFlameCone(radius:number,height:number,color:number,opacity:number,segments:number): THREE.Mesh {
 const geo = new THREE.ConeGeometry(radius,height,segments,1,true);
 geo.rotateZ(Math.PI); // apex down? Wait rotate geometry by π around Z. Then base at? Geometry default apex +h/2, base -h/2. Rotate Z π: apex -h/2, base +h/2. Then mesh position y=-h/2 -> base 0, apex -h. Good.
 const mat = new THREE.MeshBasicMaterial({color, transparent:true, opacity, blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide});
 const mesh = new THREE.Mesh(geo,mat);
 mesh.position.y = -height/2;
 flameGroup.add(mesh);
 return mesh;
}
```
But if geometry rotated, mesh position -height/2. Good. Need maybe no `side`? DoubleSide for cone open. Fine.
Add core: radius 0.8 height 10 color white opacity .95. Inner: radius 1.8 height 22 orange (0xffa040) opacity .65. Outer: radius 3.2 height 40 yellow-orange (0xff7a20) opacity .25. Maybe another outer blue? no.
Need mach diamonds: small spheres at y -5,-11,-17. Use `SphereGeometry(0.55,8,8)` maybe scale. Add to flameGroup. Material white additive. Store.
Need `flameGroup.scale.set(1,1,1)` update. Need materials flicker. Store array:
```
const flameMeshes: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>[] = [...]
```
Type generic maybe. Simpler `const flameMeshes: THREE.Mesh[] = []` and cast `as THREE.MeshBasicMaterial`. Or store `flameMats: THREE.MeshBasicMaterial[]`. Use.
```
const flameMats: THREE.MeshBasicMaterial[] = [];
```
When create push mat. Need access. Good.
Need mach diamonds array.

Need flame light:
```
const flameLight = new THREE.PointLight(0xffb066, 9000, 600, 2);
flameLight.position.set(0,-10,0);
rocketGroup.add(flameLight);
```
Need maybe `flameLight.castShadow=false`.

Need maybe add an under-pad light? no.

Need smoke. After rocket maybe. Use softTex. Need shader. Need create. Need update.

Need smoke particle arrays and metadata. Type interface.
```
interface SmokeParticle {
 active:boolean;
 x:number; y:number; z:number;
 vx:number; vy:number; vz:number;
 age:number; life:number;
 size0:number; size1:number;
 opacity:number;
}
const smokeParticles: SmokeParticle[] = [];
for (let i=0;i<maxSmoke;i++) smokeParticles.push({...});
```
Need attributes. `smokeSizes` etc. Need initial all opacity 0. `smokeGeom.setDrawRange(0,maxSmoke)`? Points draws all; inactive have opacity 0. Could set draw range max. Fine. Need positions inactive at 0,0,0 but opacity 0. Good. Need dynamic attributes.
Need smoke shader uniforms. Need `uPixelRatio` value. Need update on resize. Need `uMap`. Need maybe `uColor`.
Vertex shader:
```
uniform float uPixelRatio;
attribute float aSize;
attribute float aOpacity;
varying float vOpacity;
void main() {
  vOpacity = aOpacity;
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  gl_PointSize = clamp(aSize * uPixelRatio * (300.0 / max(1.0, -mvPosition.z)), 1.0, 512.0);
  gl_Position = projectionMatrix * mvPosition;
}
```
Need max? `max(1.0, -mvPosition.z)`. Good.
Fragment:
```
uniform sampler2D uMap;
uniform vec3 uColor;
varying float vOpacity;
void main() {
  vec4 tex = texture2D(uMap, gl_PointCoord);
  float a = tex.a * vOpacity;
  if (a < 0.01) discard;
  gl_FragColor = vec4(uColor, a);
}
```
Need `gl_PointCoord` with points. Good.
Need `transparent:true, depthWrite:false, blending: THREE.NormalBlending`. Maybe smoke should be lit? No. Color white. Could tint with fog? not. Use `fog: false` default. Good.
Need `smoke.frustumCulled=false`. Add to scene. Maybe renderOrder 1? Transparent after opaque. Good.
Need update smoke positions. Need use `smokePos` etc. Need update attributes needsUpdate. Need `smokeGeometry.attributes.position.needsUpdate = true` etc. TypeScript: `(smokeGeom.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;` Or store attributes.
```
const smokePosAttr = new THREE.BufferAttribute(smokePos,3);
smokePosAttr.setUsage(THREE.DynamicDrawUsage);
smokeGeom.setAttribute('position', smokePosAttr);
...
```
Need update `smokePosAttr.needsUpdate = true`.
Need particle metadata. Spawn:
```
let smokeSpawnIndex=0;
let smokeEmitAcc=0;
function spawnSmokeParticle() {
 for (let attempts=0; attempts<maxSmoke; attempts++) {
  const idx = smokeSpawnIndex;
  smokeSpawnIndex = (smokeSpawnIndex+1)%maxSmoke;
  const p=smokeParticles[idx];
  if (!p.active) { ...; return; }
 }
 // if all active, overwrite oldest? use index.
}
```
Need find inactive; if none, overwrite first. Use index. Simpler:
```
const p = smokeParticles[smokeSpawnIndex];
smokeSpawnIndex = (smokeSpawnIndex+1)%maxSmoke;
```
Set all fields. Good.
Spawn:
```
const side = Math.random()<0.5?-1:1;
p.x = (Math.random()-0.5)*8;
p.y = 1.2 + Math.random()*1.5;
p.z = side * (8 + Math.random()*25);
p.vx = (Math.random()-0.5)*3;
p.vy = 0.3 + Math.random()*0.8;
p.vz = side * (8 + Math.random()*18);
p.age=0;
p.life=6 + Math.random()*10;
p.size0=3+Math.random()*6;
p.size1=22+Math.random()*40;
p.opacity=0.45+Math.random()*0.25;
p.active=true;
```
Need maybe spawn from trench at z ±. Good.

Update smoke:
```
function updateSmoke(dt:number) {
 // emit
 const rocketState = rocketApi.state(); // but state() maybe before? Use global state internal? Use `sim`.
 if (sim.t < 30 && sim.alt < 400) { smokeEmitAcc += dt * 90; while(smokeEmitAcc>=1){...; smokeEmitAcc-=1;} } else { smokeEmitAcc=0; }
 for each p active:
  p.age += dt;
  if age>=life { active=false; opacity attr 0; continue;}
  const u = p.age/p.life;
  // buoyancy
  p.vy += (0.4 + u*2.0) * dt;
  p.vx *= Math.exp(-0.12*dt);
  p.vz *= Math.exp(-0.08*dt);
  p.x += p.vx*dt; p.y += p.vy*dt; p.z += p.vz*dt;
  if (p.y < 1.0) { p.y = 1.0; p.vy = Math.max(0.1, p.vy*0.5); }
  // swirl
  const swirl = Math.sin(p.age*0.8 + idx)*0.5*dt;
  p.x += swirl;
  const s = THREE.MathUtils.lerp(p.size0,p.size1,Math.min(1,u*1.4));
  smokeSizes[idx]=s;
  const op = smoothstep(0,0.08,u)*(1-smoothstep(0.5,1,u))*p.opacity;
  smokeOpacities[idx]=op;
  smokePos[...]=...
 }
 // update attributes
}
```
Need use `sim` internal. Could use `rocketApi.state()` but this allocates; fine. Use internal `simState` object. Need accessible. Define `const sim = {t:0, alt:0, x:0, z:0, vx:0, vy:0, acc:0, pitch:0};` before rocketApi. Use in update. Good.

Need smoke emission when rocket on pad and engines lit. At t=0, step maybe. Use sim. At paused, no step but smoke still animates? Render loop updates smoke with dt even paused. Good. But if paused at t=0, smoke emits continuously? sim.t<30. If paused, maybe smoke should continue? Could. But if paused, no step, but smoke still. That's okay? Paused means flight paused, visual maybe still. Could stop emission if paused? Not specified. Maybe if paused, smoke still drifts. Fine.
Need if reset clears smoke. Add `clearSmoke()` sets active false and arrays zero. Need reset call.

Need smoke emission uses dt real. If rocket alt > 400 stop. At speed high, maybe. Good.

Need update flame. Use sim.alt and t. Need air density factor:
```
const density = Math.exp(-Math.max(0,sim.alt)/8000.0);
const plumeFactor = 1.0 + 2.8 * (1.0 - density);
const widthFactor = 1.0 + 1.5 * (1.0 - density);
flameGroup.scale.set(widthFactor, plumeFactor, widthFactor);
```
At alt 100km density ~0, factor 3.8. Outer length 40*3.8=152m, camera 87m from base; huge, maybe fills. Need clamp. At 100km, plume length 152m, camera 87m from base, rocket 70, plume may extend past camera. Real plume in vacuum expands. But camera should see. Maybe scale max 2.5. Use factor = 1 + 1.8*(1-density). At 100km 2.8. Outer 112m. Camera offset 87m from base, plume down -112, could be behind camera. But camera looks at rocket, plume below. Maybe okay. Use max 2.5. `const plumeLen = 1.0 + 2.0 * (1 - density); const plumeWidth = 1.0 + 1.6*(1-density);` At high 3.0. Outer 120. Hmm. Maybe base outer 30m, high 90. Use flame heights: core 10, inner 20, outer 32. At high 3x ->96. Good. Use outer 32. Fine.
Need flicker:
```
const flicker = 0.85 + 0.1*Math.sin(elapsed*40) + 0.05*Math.sin(elapsed*73+1.3);
for each mat: mat.opacity = baseOpacity[idx]*flicker;
```
Need store base. Use `flameBaseOpacities`. `flameMats` and `flameBase`. Use.
Need flameLight intensity = 9000 * flicker * (0.5 + 0.5*Math.max(0,1 - sim.alt/1000))? At high maybe less. But still. Use `flameLight.intensity = 9000 * flicker * (1 - Math.min(0.8, sim.alt/200000))`. At high still. Fine.
Need mach diamonds scale. Maybe:
```
for i: mesh.scale.set(1, 1+0.2*Math.sin(elapsed*30+i),1); mesh.position.y = -4 - i*5 - 0.5*Math.sin(...)
```
But flameGroup scaled. Fine.
Need maybe engine nozzle glow? no.

Need update contrail/trail. Need visual geometry. Build after trail API? Trail array needed. We can create after rocketApi. But render loop. Need function `updateTrailVisual()`.
```
const maxTrailVisual = 40000;
const trailPositions = new Float32Array(maxTrailVisual*3);
const trailGeom = new THREE.BufferGeometry();
const trailPosAttr = new THREE.BufferAttribute(trailPositions,3).setUsage(DynamicDrawUsage);
trailGeom.setAttribute('position', trailPosAttr);
trailGeom.setDrawRange(0,0);
const trailMat = new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.8, depthWrite:false, blending:THREE.NormalBlending});
const trailLine = new THREE.Line(trailGeom, trailMat);
trailLine.frustumCulled=false; scene.add(trailLine);
```
Need line width 1. Could maybe use `THREE.Line` with white. Need points. Use same positions? Could use separate Points with softTex. Use `PointsMaterial({map:softTex, size:6, sizeAttenuation:true, transparent:true, opacity:0.3, depthWrite:false, color:0xffffff, blending:THREE.NormalBlending})`. Need `trailPointsGeom` maybe same geometry? Could share geometry with line? Points and Line can share BufferGeometry? Yes. Add `new THREE.Points(trailGeom, trailPointsMat)`. But drawRange same. Good. Need PointsMaterial map. Size 6. At high altitude, size attenuation: 6 * (screen/ distance?) Points size in world? PointsMaterial size world units with attenuation. At camera 80m, size 6 -> ~? 6*500/80=37px. Good. Contrail soft. At low, 6m. Fine.
Need update:
```
const count = Math.min(trail.length, maxTrailVisual);
const start = Math.max(0, trail.length - maxTrailVisual); // use last max
for i 0..count-1: p=trail[start+i]; set.
trailGeom.setDrawRange(0,count);
attr.needsUpdate=true;
```
Need if count > max? no.
Need drift. Could add `trailLine.position.x = Math.sin(elapsed*0.02)*2;` but if geometry world points and group moves, drift. At high altitude, 2m. Could. But line and points separate; set both positions? If share geometry, object positions can differ. Use group? Create `trailVisualGroup` add line and points, set group position. But group position drift. Need not. Maybe set `trailLine.position.x = 2*Math.sin(elapsed*0.03)` and points same. This moves visual. But if both, okay. Use a group. `const trailGroup = new THREE.Group(); trailGroup.add(trailLine); trailGroup.add(trailPoints); scene.add(trailGroup);` Set `trailGroup.position.x = Math.sin(elapsed*0.02)*3`. This makes contrail drift slowly. Good. But points and line share geometry. Fine.
Need if trail length 0 drawRange 0. Good.

Need maybe trail should be white and visible in sky. Use opacity 0.8. At high, white. Good.

Need sky/earth update. Need `localSurface.visible = sim.alt < 45000`? Let's choose 50000. At 50k, local plane 40km. Maybe. Could fade. Let's implement visibility at 45000. Need at high Earth sphere. At low, local. At 45k, pop maybe. Maybe use `localSurface.visible = sim.alt < 60000`? Hmm. The local plane 30km x30km; at 45km altitude, from camera near rocket, it may be below. If hidden, Earth sphere. The pop is small because local objects tiny. Use 45000. Good.
Need update fog density: `fog.density = 0.000028 * Math.max(0.02, 1 - sim.alt/120000);` At 100km 0.000028*0.02=5.6e-7. But requirement space clear. Could set 0 at 100k. `fog.density = 0.000028 * (1 - smoothstep(0, 100000, sim.alt))`. At 100k 0. Need. But fog also affects Earth at high? 0. Good.
Need sky uniform `uAltitude = sim.alt`. Need star opacity. Need stars position copy camera. Need sky position copy camera. Need sky mesh maybe `sky.position.copy(camera.position)`.
Need update sun? no.

Need update camera before sky? Sky follows camera. Use camera after update. Need update sky after camera. Good.

Need update local surface fade maybe. Use visibility. Could also adjust local surface opacity? Let's implement a group with materials transparent? Maybe not. Use visible threshold. Good.

Need update Earth sphere? no.

Need update rocket transform and flame etc before camera. Use sim state. Then camera. Then sky/earth. Then render.

Need animate loop:
```
const clock = new THREE.Clock();
let elapsed = 0;
let firstFrame = true;
const startTime = performance.now()? 
renderer.setAnimationLoop(() => {
  const rawDelta = clock.getDelta();
  const dt = Math.min(rawDelta, 1/30);
  elapsed += dt;
  if (!rocketApi.paused) {
    rocketApi.step(dt * rocketApi.state().speed);
  }
  const state = rocketApi.state();
  updateRocketVisual(state, elapsed, dt);
  updateSmoke(dt);
  updateTrailVisual(elapsed);
  updateCamera(dt, state);
  updateSky(state, elapsed);
  // overlay
  updateOverlay(state);
  // resize? no
  composer.render();
  if (firstFrame) { win.__ready = true; firstFrame=false; }
});
```
Need `rocketApi.state()` after step. But if step calls and speed changes, current. Good. `rocketApi.step` uses current speed from before. Requirement calls step(min(delta,1/30)*speed). We do. Need if paused, no step. Good.
Need `updateSmoke` uses dt. But if speed high, smoke update real. Fine.
Need `updateTrailVisual` after step. If step called by tests manually, visual updates next frame. Fine.
Need `updateCamera` after rocket visual? Camera uses state. Good.
Need `updateSky` uses state. Good.
Need overlay. Need maybe `state` speed. Good.
Need first frame ready after composer.render. Good.

Need if composer render throws? no.

Need update overlay every frame. `overlay` element. Need speed buttons active. Use current speed. Need mission data. Use `state`. Format.
```
function formatTime(t:number): string { const m=Math.floor(t/60); const s=t-m*60; return `${String(m).padStart(2,'0')}:${s.toFixed(1).padStart(4,'0')}`; }
```
Need maybe T+ 00:00.0.
`altKm = (state.alt/1000).toFixed(2)`.
`vel = state.vel.toFixed(0)`.
`speed = state.speed`.
Need overlay innerHTML maybe every frame causes DOM. Fine. Use textContent? Could use multiple spans. Simpler `missionEl.innerHTML = ...`. Need no external. Use.
Need `missionEl` with id. Create.
Need buttons. Need CSS.

Need create UI:
```
const uiStyle = document.createElement('style');
uiStyle.textContent = `
html, body { margin:0; padding:0; overflow:hidden; background:#05070a; }
canvas { display:block; }
#hud { position:fixed; left:14px; top:12px; ... font-family: ui-monospace, SFMono-Regular, Menlo, monospace; ...}
#hud .title {...}
#hud .data {...}
.speed-buttons {...}
.speed-buttons button {...}
...
`;
document.head.appendChild(uiStyle);
```
Need maybe `body` no other. Fine.
Need `#hud` pointer-events none; buttons pointer-events auto. Use.
Need `button` text "1×","10×","30×". Use unicode ×. Fine.
Need `speedButtons: HTMLButtonElement[]`. Need create.
```
const hud = document.createElement('div'); hud.id='hud'; document.body.appendChild(hud);
const title = document.createElement('div'); title.className='title'; title.textContent='FALCON 9 • LAUNCH'; hud.appendChild(title);
const missionEl = document.createElement('div'); missionEl.className='data'; hud.appendChild(missionEl);
const speedBar = document.createElement('div'); speedBar.className='speed-buttons'; hud.appendChild(speedBar);
```
Need maybe title with bullet. Fine.

Need set viewer speed. `setViewerSpeed(v:number|null) { viewerSpeed = v; updateSpeedButtons(); }`.
Need speed options. `const speedOptions = [1,10,30];`
```
const speedButtons: HTMLButtonElement[] = [];
for (const s of speedOptions) { const b=document.createElement('button'); b.textContent = `${s}×`; b.addEventListener('click',()=>{ viewerSpeed=s; updateSpeedButtons(); }); speedBar.appendChild(b); speedButtons.push(b); }
```
Need update active:
```
function updateSpeedButtons() {
 const current = currentSpeed();
 speedButtons.forEach((b,i)=> b.classList.toggle('active', speedOptions[i] === current));
}
```
Need currentSpeed function uses sim.t. Good.
Need keydown:
```
window.addEventListener('keydown', (e: KeyboardEvent) => {
 if (e.key === '1' || e.key === '2' || e.key === '3') {
   const idx = Number(e.key)-1; viewerSpeed = speedOptions[idx]; updateSpeedButtons();
 }
});
```
Need if key '1' sets 1. Good.
Need maybe reset clears viewer choice. `viewerSpeed = null; updateSpeedButtons();`
Need initial update.

Need `window.__rocket` etc. Need set after definitions. `win.__scene = scene; ...` and `win.__rocket = rocketApi;` before loop. Requirement expose. Do after creating rocketApi. Need maybe before first frame. Fine.

Need `window.__ready` after first frame. Good.

Need `paused` property. If user presses? no. Could add button? not required. Maybe add key 'p' pause? Could but not. Maybe not.

Need `reset()` also resets viewer speed choice, state, trail. Need maybe clear smoke. Need set `sim.t=0`, `alt=0`, `x=0`, `z=0`, `vx=0`, `vy=0`, `acc` compute, `pitch=0`. `trail.length=0`. `viewerSpeed=null`. `clearSmoke()`. Camera reset. Need maybe `smokeEmitAcc=0`. `smokeSpawnIndex=0`. `elapsed`? not. Need `updateSpeedButtons`. Need `rocketGroup.position` updated next frame. Good.
Need if reset while paused? state on pad. Good.

Need `state()` returns object. Need `speed` current. `vel` magnitude. `acc` net vertical. `pitch`. `t`, `alt`. Maybe `x`, `z` extra? Could include to help camera? Not necessary. But maybe overlay. We can include `x: sim.x, z: sim.z` extra. Requirement doesn't forbid. But to keep exact? Extra fields fine. Maybe don't. Need camera uses sim directly? It can use `rocketApi.state()` and internal. We can use state. But for x,z need internal. We can access `sim`. Since same closure. Use sim in update. Good.
Need state returns `vel: Math.hypot(sim.vx, sim.vy)`. `acc: sim.acc`.
Need `speed: currentSpeed()`. Good.

Need compute acc after each step. `updateDerived()`.
```
function massAt(t:number)...
function thrustAt(t:number,m:number)...
function gravityAt(h:number)...
function pitchAt(t:number)...
function computeAcc() {
 const m=massAt(sim.t); const T=thrustAt(sim.t,m); const p=pitchAt(sim.t); return T*Math.cos(p)/m - gravityAt(sim.alt);
}
```
Need if sim.alt<0? clamp.
Need in step after integration set sim.acc = computeAcc(). But if alt=0 and vy=0 and T<W, acc negative but not moving. Fine.
Need initial sim.acc = computeAcc() after sim object. But functions defined before. Need order. Define constants, state object, functions, then initialize. But sim used by currentSpeed? We can define sim before functions. Use function declarations hoisted. Fine.
Need `currentSpeed` uses `sim.t` and `viewerSpeed`. Define `let viewerSpeed: number | null = null;` before.
Need `const sim = { t:0, alt:0, x:0, z:0, vx:0, vy:0, acc:0, pitch:0 };`
Need `sim.pitch = 0`. compute. Fine.

Need `step` function uses `sim`. Need push trail. Trail array defined before? Need `const trail: {x:number;y:number;z:number}[] = [];` before rocketApi. Good.
Need reset trail.length=0. Good.
Need `step(dt:number)` in rocketApi. Need use `const sub = Math.min(0.02, remaining);` but if remaining is 0.0000000001, loop stops. Fine. Need `while (remaining > 1e-9)`. If dt very small 1e-10, no advance. Could use `while (remaining > 0)`. Floating. Use `while (remaining > 1e-12)`. Any dt maybe. Fine.
Need after integration:
```
sim.pitch = pitchAt(sim.t);
sim.acc = computeAcc();
trail.push({x: sim.x, y: padTop + sim.alt, z: sim.z});
```
Need if dt <=0 return? If dt=0, maybe no trail. Good. `if (!(dt > 0)) return;`.
Need if dt > 0 but less than 1e-12, no? not.
Need `if (sim.alt < 0) { sim.alt = 0; if (sim.vy < 0) sim.vy = 0; }` after each substep. Also if alt=0 and vy<0. Good.
Need maybe horizontal thrust while on pad? If alt=0, horizontal thrust could move rocket? At t=0 pitch 0. Later not. Fine. If alt=0 and pitch >0 after reset? no. Could restrict x? no.

Need "rocket cannot go below pad". Alt cannot below 0. Good.

Need "trail array of {x,y,z} world points of the rocket, one per step() call". Our y = padTop+alt. Is that "rocket" world point? At base. Good. Could be rocket center? They said points of the rocket. Base okay. Maybe should use rocket position (base). Good.
Need if rocket tilts, x is base. Fine.

Need "trail emptied (keep same array object)" reset length=0. Good.

Need "paused boolean (when true, render loop does not call step())". Our object has paused property. Good.

Need "render loop calls step(min(delta,1/30)*speed) when not paused." Our dt clamped then * current speed. Good. But if speed auto changes after step, we used current. Good.

Need "speed is 1 for liftoff (t<10) and then 10, unless viewer chose". Our currentSpeed. Good.
Need "state().speed returns current value". Good.
Need "reset clears viewer's choice". Good.

Need "mission data overlay T+ time, altitude km, velocity". We include.

Need "three buttons". Yes.

Need "No external assets". No fetch. Good.

Need maybe avoid using `Math.random` for textures causing nondeterministic but fine.

Need maybe check Three.js `FogExp2` density update. Fine.

Need maybe `scene.fog` type. Use `const fog = new THREE.FogExp2(...)`. `scene.fog = fog;`.

Need update fog density:
```
fog.density = 0.000028 * (1.0 - THREE.MathUtils.smoothstep(sim.alt, 0.0, 100000.0));
```
Wait `THREE.MathUtils.smoothstep(x,min,max)` returns 0..1. At alt 0 ->0, density .000028. At 100k ->1, 0. Good.
Need `scene.fog` color maybe. At high no.

Need update local surface visible. `localSurface.visible = sim.alt < 45000;` Maybe at 45k. Good. But at 45k, local surface hidden, Earth sphere. At high, pad still. Need localSurface includes vegetation. Good.
Need maybe Earth sphere visible always. At low, local plane covers. At x beyond 8000, ocean. Earth sphere at y~0. At low camera, Earth sphere could be visible above horizon? It is below plane by x²/2R; at horizon maybe. Fine.
Need maybe Earth sphere has no atmosphere. Sky handles.

Need update sky:
```
sky.position.copy(camera.position);
stars.position.copy(camera.position);
skyUniforms.uAltitude.value = sim.alt;
starMat.opacity = THREE.MathUtils.smoothstep(sim.alt, 70000, 100000) * 0.9;
```
Need `THREE.MathUtils.smoothstep` signature. Yes `smoothstep(x, min, max)`.
Need maybe star opacity at 70 zero. Good. At 100 0.9. "clearly visible". Good.
Need maybe star size at high. Use 2.2. Good.

Need update camera. Need define `initialCamPos` and `initialCamLook`. Need `let camLook = new THREE.Vector3(...)`. Need `camera.position.copy(initialCamPos)` before. Need update.
```
const chaseOffset = new THREE.Vector3(-58, 18, 64);
function updateCamera(dt:number, state: RocketState) {
 const axis = new THREE.Vector3(Math.sin(state.pitch), Math.cos(state.pitch), 0);
 const rocketBase = new THREE.Vector3(sim.x, padTop + sim.alt, sim.z);
 const rocketCenter = rocketBase.clone().addScaledVector(axis, 35);
 let desiredPos: THREE.Vector3;
 let lookTarget: THREE.Vector3;
 if (sim.alt < 88) {
   desiredPos = initialCamPos.clone();
   lookTarget = rocketCenter.clone();
 } else {
   desiredPos = rocketBase.clone().add(chaseOffset);
   lookTarget = rocketCenter.clone();
 }
 const posAlpha = 1 - Math.exp(-dt * (sim.alt < 88 ? 6 : 10));
 camera.position.lerp(desiredPos, posAlpha);
 if (sim.alt >= 88 && camera.position.distanceTo(rocketBase) > 115) {
    camera.position.copy(desiredPos);
 }
 // clamp ground
 if (camera.position.y < 3) camera.position.y = 3;
 const lookAlpha = 1 - Math.exp(-dt * 8);
 camLook.lerp(lookTarget, lookAlpha);
 // if look lags too much? direct?
 camera.lookAt(camLook);
}
```
Need at low, desiredPos initial fixed. But if camera.position initially copy initial, lerp no. Look target rocketCenter. As rocket rises, camLook follows with lag. At 10s, maybe. Good.
Need if sim.alt < 88, look target rocket center. At alt 88, rocket center y 123. Camera y5.5. Looks up. Good.
At chase, desiredPos = base+offset. At transition, camera lerps. But if speed high, clamp if distance >115. At high, direct. Need camera look at rocket center. Good.
Need maybe at high, camera offset not relative to rocket axis; fine.
Need if `dt=0` no. Fine.

Need update rocket visual:
```
rocketGroup.position.set(sim.x, padTop + sim.alt, sim.z);
rocketGroup.rotation.z = -sim.pitch;
```
Need maybe rocketGroup.rotation.y? no.
Need update flame scale. Use state pitch? no.
Need update flame opacity. Use elapsed.
Need update flame light intensity.
Need maybe engine plume at t=0. Good.
Need update smoke maybe before rocket? no.
Need update trail visual after step. Good.

Need update overlay:
```
function updateHud(state: RocketState) {
 const altKm = (state.alt / 1000).toFixed(2);
 const vel = state.vel.toFixed(0);
 const t = formatTime(state.t);
 missionEl.innerHTML = `T+ ${t}<br>ALT ${altKm} km<br>VEL ${vel} m/s<br>SPD ${state.speed}×`;
}
```
Need maybe use innerHTML. Fine.
Need update active buttons maybe only when speed changes. But if auto changes, update each frame. Could update every frame cheap. `updateSpeedButtons()` maybe every frame modifies classes. Fine. Or only if current changes. Use.
Need maybe overlay title. Good.

Need `setViewerSpeed` function? Use in buttons. Need `viewerSpeed` variable. `currentSpeed` uses. Good.

Need `reset` clear viewer choice and update buttons. Need also clear smoke. Need maybe set camera. Need `camLook.copy(initialCamLook); camera.position.copy(initialCamPos);` But `camLook` is let? Use `camLook.copy`. Good. Need `camera.lookAt(camLook)`. Need reset `smokeEmitAcc=0`, `smokeSpawnIndex=0`. Need clear smoke arrays. Need maybe reset `elapsed`? not. Need `sim` fields. Need `sim.acc = computeAcc()`. Need `trail.length=0`. Need maybe `rocketGroup.position` updated next frame. Good.

Need maybe clear smoke function:
```
function clearSmoke() {
 for p of smokeParticles { p.active=false; }
 smokePos.fill(0); smokeSizes.fill(0); smokeOpacities.fill(0);
 // update attributes
}
```
Need `smokePos` etc. Defined before rocketApi? If reset function references, they must be defined before. We can define smoke after rocket? Need reset uses clearSmoke; function declarations hoisted but variables `smokeParticles` must be initialized before reset called. Since reset only called after all code, okay. But rocketApi defined before smoke? We can define rocketApi after smoke? Need trail etc. We can structure: define physics, rocketApi, then visual systems, then smoke. Reset function can reference `clearSmoke` defined later (function declaration hoisted) but `smokeParticles` const declared later in TDZ? At call time after init, okay. But if reset called before smoke init? no. However rocketApi object created before smoke const; reset function closure can access later. Fine. But TypeScript may complain block-scoped variable used before declaration? If function references variable declared later in same scope, TypeScript allows? It may report "Block-scoped variable 'smokeParticles' used before its declaration" only if used in initializer? In function body, usually allowed. To be safe, define visual systems before rocketApi? But trail and rocket need. Could define physics and all visuals, then rocketApi at end. But render loop needs. That's fine. Need rocketApi after all visuals? But reset references. We can create all scene objects, then define rocketApi. But step uses sim/trail. Trail visual needs trail. Can create before. Good. We'll organize:
1 renderer, scene, camera, textures, materials, local surface, pad, tower, masts, rocket, flame, smoke, trail visuals, sky, stars, earth, UI.
2 physics constants and sim/trail? Need trail before trail visual. Could define physics at top, sim, trail. Then visual uses. Then rocketApi after visuals? Need currentSpeed etc. Could define physics before visuals. Need rocketApi after visual maybe. But currentSpeed uses viewerSpeed. Could define before. Let's define all state/physics functions early, then visuals. Then rocketApi after smoke/trail? Need reset can call clearSmoke defined before rocketApi. Good. So:
- constants, sim, trail, viewerSpeed, mass/pitch/etc, step function maybe `advanceSim(dt)` before visuals? It uses trail. Fine.
- create renderer/scene/camera.
- textures/materials.
- local surface, pad, tower, masts.
- rocket, flame.
- smoke.
- trail visual.
- sky, stars, earth.
- UI.
- define `rocketApi` using advanceSim, clearSmoke, reset camera? Camera exists. reset can call. Need `updateSpeedButtons` defined before. Could define UI before rocketApi.
- assign window.
- animation loop.
Need `reset` uses `clearSmoke` and `updateSpeedButtons`, `camLook` etc. All defined. Good.
Need `advanceSim(dt)` uses sim/trail. Good.
Need `rocketApi.step` calls advanceSim. Good.
Need `state()` returns. Good.

Need initial `sim.acc = computeAcc()`. But functions defined before? We can define compute functions before sim? Use function declarations. `const sim = ...` then set `sim.acc = computeAcc()` after functions? Function declarations hoisted, but massAt uses constants. Fine. Could set after function definitions. Need `sim` initialized. Good.

Need create renderer before textures? Yes. But physics before renderer? Doesn't matter. We can create renderer early. Need textures use renderer anisotropy. So create renderer first, then scene, camera, then textures. Physics can be after. Fine. But rocketApi needs scene. We'll do:
1 imports/constants maybe.
2 renderer, scene, camera.
3 physics constants/state/trail/functions? Could be before scene. Need trail. Fine.
4 textures/materials/visual.
5 rocketApi.
But `sim` used in visuals. Good.
Need `window.__scene` after scene. Later.

Need ensure `const trail` before trail visual. Good.

Let's write code in detail.

Potential issue with `THREE.MathUtils.smoothstep` vs custom. Use `smoothstep` helper:
```
function smoothstep(min:number, max:number, x:number): number {
 const t = Math.min(1, Math.max(0, (x-min)/(max-min)));
 return t*t*(3-2*t);
}
```
Need avoid division by zero. Fine.

Need `padTop = 2.4`, `towerClearHeight = 88`. Good.

Need physics:
```
const g0 = 9.81;
const earthRadius = 6371000;
const liftoffMass = 550000;
const dryMass = 220000;
const burnTime = 200;
const padTop = 2.4;
const nominalThrust = 1.3 * liftoffMass * g0;
const sim = { t:0, alt:0, x:0, z:0, vx:0, vy:0, acc:0, pitch:0 };
const trail: {x:number;y:number;z:number}[] = [];
let viewerSpeed: number | null = null;
function massAt(t:number): number { if(t>=burnTime) return dryMass; const u=Math.min(1,Math.max(0,t/burnTime)); return liftoffMass - (liftoffMass-dryMass)*u; }
function thrustAt(t:number,m:number): number { if(t>=burnTime) return 0; return Math.min(nominalThrust, 3*m*g0); }
function gravityAt(h:number): number { const r = earthRadius + Math.max(0,h); return g0 * (earthRadius/r)**2; }
function pitchAt(t:number): number { if(t<=10) return 0; if(t>=150) return 0.5; const u=(t-10)/140; return 0.5*(u*u*(3-2*u)); }
function computeAcc(): number { const m=massAt(sim.t); const T=thrustAt(sim.t,m); return T*Math.cos(pitchAt(sim.t))/m - gravityAt(sim.alt); }
sim.acc = computeAcc();
```
Need maybe `thrustAt` uses t and m. At t=200 zero. Good.
Need advance:
```
function advanceSim(dt:number): void {
 if (!(dt > 0)) return;
 let remaining = dt;
 while (remaining > 1e-12) {
  const h = Math.min(0.02, remaining);
  const tMid = sim.t + h*0.5;
  const m = massAt(tMid);
  const T = thrustAt(tMid,m);
  const p = pitchAt(tMid);
  const altMid = sim.alt + sim.vy*h*0.5;
  const g = gravityAt(altMid);
  const ay = T*Math.cos(p)/m - g;
  const ax = T*Math.sin(p)/m;
  sim.vx += ax*h;
  sim.vy += ay*h;
  sim.x += sim.vx*h;
  sim.alt += sim.vy*h;
  if (sim.alt < 0) { sim.alt=0; if (sim.vy<0) sim.vy=0; }
  sim.t += h;
  remaining -= h;
 }
 sim.pitch = pitchAt(sim.t);
 sim.acc = computeAcc();
 trail.push({x:sim.x, y:padTop+sim.alt, z:sim.z});
}
```
Need if h > remaining? min. Good.
Need if sim.alt<0 and vy negative, set. But if alt=0 and vy negative, yes. If alt<0 and vy positive? alt set0. Good.
Need if sim.alt=0 and vy=0, no. Fine.
Need if dt huge, many loops. Could be 5000. Fine.
Need `step` call with dt=1e-9 -> no substep? remaining 1e-9 > 1e-12, h=1e-9, okay. Fine.
Need `state()`:
```
function currentSpeed(): number { return viewerSpeed ?? (sim.t < 10 ? 1 : 10); }
function getState() { return { t:sim.t, alt:sim.alt, vel:Math.hypot(sim.vx,sim.vy), acc:sim.acc, pitch:sim.pitch, speed:currentSpeed() }; }
```
Need `sim.pitch` updated after step. Initial 0. Good.
Need maybe `vel` vertical? We'll use magnitude. Could include `velY`? Maybe not. Overlay. Hmm. Let's include `velY: sim.vy, velX: sim.vx` extra? If state() return extra, TypeScript inferred. Could help. But spec exact maybe. Extra okay. But maybe tests use `Object.keys`? unlikely. Keep minimal. Could set `vel: sim.vy`? Let's think again. The requirement "state(): { t, alt (m), vel (m/s), acc (net vertical acceleration, m/s^2), pitch (rad), speed }". They explicitly call `acc` net vertical. They didn't say `vel` vertical. It might be total velocity. The overlay "velocity" likely should be speed. Use magnitude. Good.

Need reset:
```
function resetFlight(): void {
 sim.t=0; sim.alt=0; sim.x=0; sim.z=0; sim.vx=0; sim.vy=0; sim.pitch=0; sim.acc=computeAcc(); trail.length=0; viewerSpeed=null; clearSmoke(); smokeEmitAcc=0; smokeSpawnIndex=0; camera.position.copy(initialCamPos); camLook.copy(initialCamLook); camera.lookAt(camLook); updateSpeedButtons(); 
}
```
Need `initialCamPos` defined before rocketApi. `camLook` let. Good.
Need `smokeEmitAcc`, `smokeSpawnIndex` defined before. Good.
Need `clearSmoke` defined before. Good.

Need UI before rocketApi? `updateSpeedButtons` uses speedButtons. Need define UI before reset? Reset called after. Fine. But rocketApi object can be defined after UI. Good.

Need create UI before rocketApi? yes.

Need expose:
```
win.__scene = scene; win.__camera = camera; win.__renderer = renderer; win.__rocket = rocketApi;
```
Need if `win` is window as any. Good.

Need `renderer.setAnimationLoop` after. Good.

Need maybe `win.__ready = false` initially? Not required. Set after first frame. Could set false. Fine.

Need `document.body` exists. Script at end? In browser, body. Fine.

Need maybe no use of `performance` except clock. `THREE.Clock` uses performance. Fine.

Need `elapsed` increments dt (clamped) or real? Use `elapsed += dt;` dt clamped. If frame slow, animation slower? Requirement motion delta. But use dt for smoke/flame. Could use rawDelta for visual flicker? Use dt. Fine. For camera smooth, dt. Good.
Need `clock.getDelta()` returns seconds. Good.

Need update smoke with dt. If tab hidden, clock delta huge clamped 1/30, smoke slow. Fine.

Need update `smokeMat.uniforms.uPixelRatio.value = renderer.getPixelRatio();` on resize. Need maybe initial set. Good.

Need `renderer.setPixelRatio(Math.min(window.devicePixelRatio,2))`. On resize maybe if devicePixelRatio changes? not. Use.
Need `composer.setPixelRatio` maybe. If renderer set, composer uses? We can call. On resize:
```
const pixelRatio = Math.min(window.devicePixelRatio,2);
renderer.setPixelRatio(pixelRatio);
composer.setPixelRatio(pixelRatio);
renderer.setSize(w,h);
composer.setSize(w,h);
smokeMat.uniforms.uPixelRatio.value = pixelRatio;
```
Need `EffectComposer.setPixelRatio` type. Good.
Need if composer.setPixelRatio exists? yes. Could avoid if uncertain. But likely. Use.
Need `bloomPass.resolution`? composer handles. Fine.

Need maybe `renderer.setSize` before composer? yes.

Need `window.addEventListener('resize', onResize)`. Good.

Need maybe `renderer.domElement.style.touchAction = 'none'`? no.

Need create `localSurface` etc. Let's code.

Detailed visual code:

Textures:
```
function makeCanvasTexture(w:number,h:number,draw:(ctx:CanvasRenderingContext2D,w:number,h:number)=>void): THREE.CanvasTexture {
 const canvas = document.createElement('canvas');
 canvas.width=w; canvas.height=h;
 const ctx = canvas.getContext('2d');
 if (!ctx) throw new Error('Canvas 2D context unavailable');
 draw(ctx,w,h);
 const tex = new THREE.CanvasTexture(canvas);
 tex.colorSpace = THREE.SRGBColorSpace;
 tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
 return tex;
}
```
Need renderer defined. Good.

Concrete:
```
const concreteTex = makeCanvasTexture(512,512,(ctx,w,h)=>{
 ctx.fillStyle='#8b887e'; ctx.fillRect(0,0,w,h);
 for (let i=0;i<18000;i++){ const v=Math.floor(110+Math.random()*70); ctx.fillStyle=`rgba(${v},${v-3},${v-10},${0.04+Math.random()*0.12})`; const s=Math.random()*2+0.5; ctx.fillRect(Math.random()*w,Math.random()*h,s,s);}
 ctx.strokeStyle='rgba(65,65,60,0.35)'; ctx.lineWidth=2;
 for (let i=0;i<=4;i++){ const p=i*w/4; ctx.beginPath(); ctx.moveTo(p,0); ctx.lineTo(p,h); ctx.stroke(); ctx.beginPath(); ctx.moveTo(0,p); ctx.lineTo(w,p); ctx.stroke();}
 // stains
 for (let i=0;i<40;i++){ const x=...; const r=...; const g=ctx.createRadialGradient(x,y,0,x,y,r); g.addColorStop(0,'rgba(60,55,45,0.18)'); g.addColorStop(1,'rgba(60,55,45,0)'); ctx.fillStyle=g; ctx.fillRect(x-r,y-r,r*2,r*2);}
});
concreteTex.wrapS=THREE.RepeatWrapping; concreteTex.wrapT=THREE.RepeatWrapping; concreteTex.repeat.set(4,4);
```
Need for box UV maybe repeat. Good.

Ground:
```
const groundTex = makeCanvasTexture(512,512,(ctx,w,h)=>{
 ctx.fillStyle='#55663a'; fill;
 for 500: radial gradients with colors #6f7f44, #3f4f2a, #7a6b45; 
 for 8000: small dots green/brown.
});
groundTex.wrapS=...; repeat.set(30,30);
```
Need `Math.random`. Good.

Vegetation:
```
const vegTex = makeCanvasTexture(128,128,(ctx,w,h)=>{
 ctx.fillStyle='#3f5a2a'; fill;
 for 600: ctx.fillStyle = `rgba(...)`; ctx.beginPath(); ctx.ellipse(...); fill;
});
```
Need `ctx.ellipse` supported. Fine.

Body:
```
const bodyTex = makeCanvasTexture(1024,1024,(ctx,w,h)=>{
 ctx.fillStyle='#f4f4f4'; fill;
 // subtle vertical panel lines
 ctx.strokeStyle='rgba(180,180,180,0.35)'; ctx.lineWidth=2;
 for x ... vertical lines;
 // horizontal seams
 // flag
 const fx=120, fy=180, fw=180, fh=100;
 // stripes
 for i 0..12: fill red/white
 // canton
 ctx.fillStyle='#1a2f6b'; ctx.fillRect(fx,fy,fw*0.45,fh*0.54);
 // stars
 ctx.fillStyle='#fff'; for rows...
 // text
 ctx.fillStyle='#111'; ctx.font='bold 92px Arial'; ctx.textAlign='left'; ctx.fillText('FALCON 9', 260, 430);
 ctx.font='bold 38px Arial'; ctx.fillText('SPACEX', 260, 490);
 // black vertical line?
 // maybe "F9" 
});
```
Need cylinder UV may wrap; text on one side. Fine.
Need `bodyTex.wrapS=THREE.RepeatWrapping;` maybe repeat 1. `bodyTex.repeat.set(1,1)`.
Need maybe `bodyTex.flipY` default. Fine.

Earth:
```
const earthTex = makeCanvasTexture(1024,512,(ctx,w,h)=>{
 ctx.fillStyle='#0b2f55'; fill;
 // ocean gradient? 
 for i 0..80: const x=...; const y=...; const rx=...; const ry=...; ctx.fillStyle = random green/brown; ctx.beginPath(); ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2); ctx.fill();
 // maybe polar
});
earthTex.wrapS=THREE.RepeatWrapping;
```
Need no external. Good.

Soft:
```
const softTex = makeCanvasTexture(128,128,...);
```
Need maybe `softTex.colorSpace`? For alpha, maybe not. Fine.

Materials:
```
const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness:0.92, metalness:0.02, color:0xffffff });
const groundMat = new THREE.MeshStandardMaterial({ map: groundTex, roughness:1.0, metalness:0.0 });
const oceanMat = new THREE.MeshPhysicalMaterial({ color:0x1c4e72, roughness:0.22, metalness:0.05, clearcoat:0.5, clearcoatRoughness:0.25 });
const roadMat = new THREE.MeshStandardMaterial({ color:0x3a3a3c, roughness:0.95 });
const roofMat = new THREE.MeshStandardMaterial({ color:0x8a8f93, roughness:0.8, metalness:0.1 });
const buildingMat = new THREE.MeshStandardMaterial({ color:0xd6d2c8, roughness:0.8 });
const steelMat = new THREE.MeshStandardMaterial({ color:0x9ca3a8, metalness:0.75, roughness:0.42 });
const darkSteelMat = new THREE.MeshStandardMaterial({ color:0x3b3f44, metalness:0.7, roughness:0.5 });
```
Need maybe `MeshPhysicalMaterial` for ocean. Good.

Local surface:
```
const localSurface = new THREE.Group(); scene.add(localSurface);
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(300000,300000), oceanMat);
ocean.rotation.x = -Math.PI/2; ocean.position.y = -0.15; ocean.receiveShadow = true; localSurface.add(ocean);
const land = new THREE.Mesh(new THREE.PlaneGeometry(30000,30000), groundMat);
land.rotation.x = -Math.PI/2; land.position.set(-7000,0,0); land.receiveShadow = true; localSurface.add(land);
```
Need maybe land at y=0, ocean at -0.15. Good.
Roads:
```
const road1 = new THREE.Mesh(new THREE.BoxGeometry(26000,0.12,18), roadMat); road1.position.set(-6000,0.07,-1200); road1.receiveShadow=true; localSurface.add(road1);
const road2 = ... (8000,0.12,22) maybe x? 
```
Need roads around. Add two.
Buildings:
```
function addBuilding(x:number,z:number,w:number,d:number,h:number): void {
 const b = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), buildingMat); b.position.set(x,h/2+0.05,z); b.castShadow=true; b.receiveShadow=true; localSurface.add(b);
 const r = new THREE.Mesh(new THREE.BoxGeometry(w+1,0.3,d+1), roofMat); r.position.set(x,h+0.2,z); r.castShadow=true; localSurface.add(r);
}
addBuilding(-300,-600,60,30,10); ...
```
Need low buildings around. Add 8.
Need maybe building material map? not required. Use concrete? Could use. Fine.
Vegetation:
```
const bushGeo = new THREE.IcosahedronGeometry(1,0);
const bushMat = new THREE.MeshStandardMaterial({ map: vegTex, color:0x7f9a5b, roughness:1.0, metalness:0.0 });
const bushCount=1100;
const bushes = new THREE.InstancedMesh(bushGeo,bushMat,bushCount);
const dummy = new THREE.Object3D();
let bi=0;
while(bi<bushCount){
 let x = -18000 + Math.random()*26000; // -18000..8000
 let z = -14000 + Math.random()*28000;
 if (Math.abs(x) < 80 && Math.abs(z) < 80) continue;
 if (Math.abs(z+1200) < 30 && x > -19000) continue; // road
 const s=0.5+Math.random()*2.0;
 dummy.position.set(x, s*0.35, z);
 dummy.scale.set(s, s*0.7, s);
 dummy.rotation.set(0, Math.random()*Math.PI*2, 0);
 dummy.updateMatrix();
 bushes.setMatrixAt(bi, dummy.matrix);
 bi++;
}
bushes.instanceMatrix.needsUpdate=true; bushes.receiveShadow=true; bushes.castShadow=false; localSurface.add(bushes);
```
Need `while` could infinite if road skip? random. Fine.
Need maybe `bushes.frustumCulled=false`? no.

Pad:
Need `padGroup = new THREE.Group(); scene.add(padGroup);`
Need concrete slabs:
```
const leftSlab = new THREE.Mesh(new THREE.BoxGeometry(39,2.4,70), concreteMat);
leftSlab.position.set(-25.5,1.2,0); leftSlab.castShadow=true; leftSlab.receiveShadow=true; padGroup.add(leftSlab);
...
```
Need right. Need maybe pad extends. Trench width 12 (x -6..6). Left slab from -45 to -6 width39 center -25.5. Right center25.5. Good.
Need trench floor:
```
const trenchMat = new THREE.MeshStandardMaterial({color:0x1d1d1d, roughness:1.0, metalness:0.0});
const trenchFloor = new THREE.Mesh(new THREE.BoxGeometry(12,0.3,70), trenchMat); trenchFloor.position.set(0,0.15,0); trenchFloor.receiveShadow=true; padGroup.add(trenchFloor);
```
Need maybe side walls with concrete:
```
const wallMat = new THREE.MeshStandardMaterial({ color:0x5e5a52, roughness:0.95});
const wallL = new THREE.Mesh(new THREE.BoxGeometry(0.4,2.2,70), wallMat); wallL.position.set(-6.2,1.1,0); ...
```
Need maybe inner walls. Add.
Need flame deflector:
```
const deflector = new THREE.Mesh(new THREE.BoxGeometry(8,0.8,10), darkSteelMat); deflector.position.set(0,0.8,0); deflector.rotation.x = -0.25? 
```
Could be under rocket. But rocket flame. Maybe skip.

Need maybe pad perimeter markings. Add yellow stripes? Use boxes. Not necessary.

Tower:
Need helper `addBeam(parent: THREE.Object3D, ax:number,ay:number,az:number,bx:number,by:number,bz:number,radius:number,mat:THREE.Material): THREE.Mesh`. Use numbers.
```
function addBeam(parent: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3, radius:number, mat:THREE.Material): THREE.Mesh {
 const dir = new THREE.Vector3().subVectors(b,a);
 const len = dir.length();
 const geo = new THREE.CylinderGeometry(radius,radius,len,6,1,false);
 const mesh = new THREE.Mesh(geo,mat);
 mesh.position.copy(a).add(b).multiplyScalar(0.5);
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.clone().normalize());
 mesh.castShadow = true;
 mesh.receiveShadow = true;
 parent.add(mesh);
 return mesh;
}
```
Need if len 0? no. `dir.clone().normalize()`.
Need use `THREE.Vector3`. Fine.
Tower group:
```
const tower = new THREE.Group(); tower.position.set(-16,0,0); padGroup.add(tower);
const towerH=90;
const baseR=3.5;
const topR=2.2;
const corners = [[-1,-1],[1,-1],[1,1],[-1,1]] as const;
// vertical legs
for each c: addBeam(tower, new Vector3(c[0]*baseR,0,c[1]*baseR), new Vector3(c[0]*topR,towerH,c[1]*topR),0.28,steelMat);
// levels
const levels=10;
for l=0..levels-1 {
 const y0=l*(towerH/levels);
 const y1=(l+1)*(towerH/levels);
 const r0=baseR+(topR-baseR)*(y0/towerH);
 const r1=...
 // horizontal at y1? 
 for c of corners: next... 
 // horizontal around at y1 with radius r1
 // diagonals from corner at y0 r0 to next corner at y1 r1
}
```
Need maybe many. Use beams radius 0.12. Need top platform.
Umbilical arms:
```
addBeam(tower, new Vector3(2.5,45,0), new Vector3(16,45,0), 0.35, steelMat); // world x=0
addBeam(tower, new Vector3(2.5,55,0), new Vector3(16,55,0), 0.25, steelMat);
```
Need maybe arm end at x=0. Tower center -16, local x=16 -> world 0. Good. But rocket at x=0,z=0. Good.
Need top maybe small beacon red? Add sphere? no.
Need tower cast shadows. Good.
Need maybe tower white? steel gray. Fine.

Lightning masts:
```
function addLightningMast(x:number,z:number): void {
 const g = new THREE.Group(); g.position.set(x,0,z); padGroup.add(g);
 const h=120; const base=4.5; const top=1.0;
 const corners = [[-1,-1],[1,-1],[1,1],[-1,1]];
 for c: addBeam(g, new Vector3(c[0]*base,0,c[1]*base), new Vector3(c[0]*top,h,c[1]*top),0.12,steelMat);
 const levels=7;
 for l=0..levels-1 {
   const y0=l*h/levels; const y1=(l+1)*h/levels;
   const r0=base+(top-base)*(y0/h); const r1=...
   for c index: next; addBeam horizontal at y1; diagonal...
 }
 // top spike
 const spike = new THREE.Mesh(new THREE.CylinderGeometry(0.04,0.12,12,6), darkSteelMat); spike.position.y=h+6; g.add(spike); spike.castShadow=true;
}
addLightningMast(55,-35); addLightningMast(-50,-40); addLightningMast(55,45);
```
Need maybe positions not block. Good.
Need maybe base concrete. Add small box. Not necessary.

Rocket:
Need materials:
```
const bodyMat = new THREE.MeshStandardMaterial({ map: bodyTex, color:0xffffff, roughness:0.48, metalness:0.06 });
const whiteMat = new THREE.MeshStandardMaterial({ color:0xf4f4f2, roughness:0.5, metalness:0.05 });
const darkMat = new THREE.MeshStandardMaterial({ color:0x25282c, roughness:0.45, metalness:0.65 });
const nozzleMat = new THREE.MeshStandardMaterial({ color:0x2c2e31, roughness:0.4, metalness:0.8, side:THREE.DoubleSide });
```
Need `MeshStandardMaterial` map.
Rocket group:
```
const rocketGroup = new THREE.Group(); rocketGroup.position.set(0,padTop,0); scene.add(rocketGroup);
```
Need helper `addCylinder(parent, radius, height, y, mat, segments=32)`.
```
function addCylinder(parent: THREE.Object3D, radius:number, height:number, y:number, mat:THREE.Material, segments=32): THREE.Mesh {
 const mesh = new THREE.Mesh(new THREE.CylinderGeometry(radius,radius,height,segments,1,false), mat);
 mesh.position.y = y; mesh.castShadow=true; mesh.receiveShadow=true; parent.add(mesh); return mesh;
}
```
Need for nozzle open ended maybe separate.
Nozzles:
```
const nozzleGeo = new THREE.CylinderGeometry(0.28,0.52,1.2,12,1,true);
for i 0..7: angle=i/8*2π; x=cos*1.15; z=sin*1.15; mesh=new THREE.Mesh(nozzleGeo, nozzleMat); mesh.position.set(x,0.6,z); mesh.castShadow=true; rocketGroup.add(mesh);
// center
const centerNozzle = new THREE.Mesh(nozzleGeo, nozzleMat); centerNozzle.position.y=0.6; ...
```
Need geometry shared. Good.
Need engine section:
`addCylinder(rocketGroup,1.85,3.6,3.0,darkMat,32);`
Need first stage:
`addCylinder(rocketGroup,1.85,36.7,23.15,bodyMat,32);` Wait engine section from 1.2 to4.8, first stage from4.8 to41.5. Center 23.15. Good.
Need interstage: `addCylinder(...,1.85,2.0,42.5,darkMat,32);`
Need second stage: `addCylinder(...,1.85,10.0,48.5,whiteMat,32);`
Need fairing cylinder: `addCylinder(...,1.85,7.0,56.5,whiteMat,32);` Wait second stage from43.5 to53.5, fairing 53.5-60.0, center56.75. Use 56.75.
Need ogive:
```
const nosePoints: THREE.Vector2[] = [];
const noseH=10;
for (let i=0;i<=12;i++){ const u=i/12; const r=1.85*Math.sqrt(1-u*u)? } // ogive
```
Need shape. Use `r = 1.85 * Math.pow(1-u, 0.55)`? At u=1 r=0. Need smooth. Use `r = 1.85 * Math.cos(u*Math.PI/2)^0.8`? At u=1 cos(pi/2)=0. Good. At u=0 1.85. Use `Math.pow(Math.cos(u*Math.PI/2), 0.65)`. Add points with y=u*10. LatheGeometry. Need first point radius 1.85 at y0, last 0 at y10. `new THREE.Vector2(r, u*noseH)`. Need maybe duplicate? Fine.
```
const noseGeo = new THREE.LatheGeometry(nosePoints, 32);
const nose = new THREE.Mesh(noseGeo, whiteMat); nose.position.y=60; nose.castShadow=true; rocketGroup.add(nose);
```
Need maybe nose closed? Lathe open. Fine.
Need raceway:
```
const raceway = new THREE.Mesh(new THREE.BoxGeometry(0.12,40,0.12), darkSteelMat); raceway.position.set(1.9,24,0); raceway.castShadow=true; rocketGroup.add(raceway);
```
Need grid fins:
```
for i 0..3: angle...; const fin = new THREE.Mesh(new THREE.BoxGeometry(0.12,1.1,2.0), darkSteelMat); fin.position.set(cos*2.0, 39.0, sin*2.0); fin.rotation.y=-angle; fin.castShadow=true; rocketGroup.add(fin);
```
Maybe. Fine.

Need maybe add interstage darker band. Good.
Need maybe add small black band at top? no.

Need flame. Need after rocket.
```
const flameGroup = new THREE.Group(); flameGroup.position.y = -0.1; rocketGroup.add(flameGroup);
const flameMats: THREE.MeshBasicMaterial[] = [];
const flameBase: number[] = [];
function addFlameCone(radius:number,height:number,color:number,opacity:number,segments:number): void { ... }
```
Need `geo.rotateZ(Math.PI)` after creation. But if rotate geometry, and mesh position -height/2. Good.
Need add core. Use `THREE.DoubleSide`.
Need maybe use `depthTest: true`. Good.
Need mach diamonds:
```
const diamondMat = new THREE.MeshBasicMaterial({color:0xffffff, transparent:true, opacity:0.9, blending:THREE.AdditiveBlending, depthWrite:false});
const diamonds: THREE.Mesh[] = [];
for i 0..3: const d = new THREE.Mesh(new THREE.SphereGeometry(0.5,8,8), diamondMat); d.position.y = -4 - i*5; flameGroup.add(d); diamonds.push(d);
```
Need maybe scale y. Good.
Need flame light.

Need smoke. After flame.
Need `maxSmoke=1000` maybe. Use 1000. 1000 points. Good.
Need arrays. Need `smokeGeometry` with drawRange 0,maxSmoke? If all inactive opacity0. Fine.
Need create `smokeMaterial`. Need `uPixelRatio` initial.
Need add `smoke` to scene. Need maybe `smoke.renderOrder=2`? Transparent. Default. Fine.
Need update smoke. Need emission uses sim. Need `if (sim.t < 30 && sim.alt < 400)`. At t=0, emit. But if reset and paused, still. Fine.
Need if sim.t >? At 30, stop. Good.
Need if all particles active, overwrite oldest. Good.
Need spawn uses `smokeSpawnIndex`.
Need update:
```
function updateSmoke(dt:number): void {
 if (sim.t < 30 && sim.alt < 400) {
  smokeEmitAcc += dt * 90;
  let guard=0;
  while (smokeEmitAcc >= 1 && guard < 50) { spawnSmoke(); smokeEmitAcc -=1; guard++; }
 } else { smokeEmitAcc = 0; }
 for (let i=0;i<smokeParticles.length;i++) {
  const p=smokeParticles[i];
  if (!p.active) { smokeOpacities[i]=0; continue; }
  p.age += dt;
  if (p.age >= p.life) { p.active=false; smokeOpacities[i]=0; continue; }
  const u = p.age / p.life;
  // motion
  p.vy += (0.5 + u*2.5) * dt;
  p.vx *= Math.exp(-0.18*dt);
  p.vz *= Math.exp(-0.12*dt);
  p.x += p.vx*dt; p.y += p.vy*dt; p.z += p.vz*dt;
  if (p.y < 1.2) { p.y=1.2; if (p.vy<0) p.vy=0.2; }
  const swirl = Math.sin(p.age*1.1 + i*0.7)*0.6*dt;
  p.x += swirl;
  const size = THREE.MathUtils.lerp(p.size0,p.size1, Math.min(1, u*1.6));
  smokeSizes[i]=size;
  smokePos[i*3]=p.x; smokePos[i*3+1]=p.y; smokePos[i*3+2]=p.z;
  const fadeIn = smoothstep(0.0,0.08,u);
  const fadeOut = 1.0 - smoothstep(0.55,1.0,u);
  smokeOpacities[i] = fadeIn * fadeOut * p.opacity;
 }
 smokePosAttr.needsUpdate = true; ...
}
```
Need `smokeOpacities` for inactive set 0. But if we don't update all, need. Good.
Need maybe inactive positions remain; opacity 0. Fine.
Need `smokeSizes` for inactive maybe 0. Fine.
Need `smokeGeom.setDrawRange(0, maxSmoke)` all. Good.
Need `smoke.frustumCulled=false`.

Need trail visual. After smoke maybe.
```
const maxTrailVisual = 40000;
const trailPositions = new Float32Array(maxTrailVisual*3);
const trailGeom = new THREE.BufferGeometry();
const trailPosAttr = new THREE.BufferAttribute(trailPositions,3);
trailPosAttr.setUsage(THREE.DynamicDrawUsage);
trailGeom.setAttribute('position', trailPosAttr);
trailGeom.setDrawRange(0,0);
const trailGroup = new THREE.Group(); scene.add(trailGroup);
const trailLine = new THREE.Line(trailGeom, new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.75, depthWrite:false}));
trailLine.frustumCulled=false; trailGroup.add(trailLine);
const trailPoints = new THREE.Points(trailGeom, new THREE.PointsMaterial({map:softTex, color:0xffffff, size:7, sizeAttenuation:true, transparent:true, opacity:0.28, depthWrite:false, blending:THREE.NormalBlending}));
trailPoints.frustumCulled=false; trailGroup.add(trailPoints);
```
Need `PointsMaterial` map. Good.
Need update:
```
function updateTrailVisual(elapsed:number): void {
 const count = Math.min(trail.length, maxTrailVisual);
 if (count > 0) {
  const start = trail.length - count;
  for (let i=0;i<count;i++){ const p=trail[start+i]; trailPositions[i*3]=p.x; ...}
 }
 trailPosAttr.needsUpdate = true;
 trailGeom.setDrawRange(0,count);
 trailGroup.position.x = Math.sin(elapsed*0.03)*3.0;
 trailGroup.position.z = Math.cos(elapsed*0.02)*2.0;
}
```
Need if count 0, drawRange 0. Good. Drift 3m. At high, subtle. Need if trail length > max, uses last max. Good.
Need maybe line is 1px. Points. Fine.

Need sky. After trail.
Need sky shader. Need `sky` mesh. Need `sky.renderOrder = -1000;`.
Need `sky.material.depthTest = false`? If depthTest false, sky always background. Set `depthWrite:false, depthTest:false, side:BackSide`. `transparent:false`. Render order -1000. Good. But if depthTest false and renderOrder -1000, it draws first. Good.
Need `sky.frustumCulled=false`. Add.
Need stars. Need create. `starMat` type PointsMaterial. Need opacity. Need `depthTest:true` maybe. Since sky depthTest false, stars depthTest true; other objects drawn after? Opaque objects render before transparent? Three renders opaque first regardless renderOrder? Actually renderOrder within groups; opaque sorted. Sky is opaque (transparent false) with renderOrder -1000, draws first. Ground/rocket opaque after. Stars transparent after opaque; depthTest true; sky no depth; stars will be behind ground if depth test? Stars at 900000, depth values; ground near, so depth test fails where ground. Good. In sky, passes. Good.
Need star geometry. Use random sphere. Need avoid exact top? all. Use `const dir = new THREE.Vector3(); const z=Math.random()*2-1; const a=Math.random()*Math.PI*2; const r=Math.sqrt(1-z*z); dir.set(Math.cos(a)*r, z, Math.sin(a)*r).multiplyScalar(900000);`. Need y positive? Some below horizon; okay. Stars above horizon visible. Since sky sphere lower half maybe. Fine.
Need colors. Use HSL? `const c = new THREE.Color().setHSL(0.55+Math.random()*0.1, 0.1+Math.random()*0.3, 0.7+Math.random()*0.3);` Need set RGB. Use `starColors[i*3]=c.r` etc. Need if `vertexColors:true`. Good.
Need star material size 2.2, sizeAttenuation false, opacity 0. `transparent:true`, `depthWrite:false`, `vertexColors:true`. Add. Need `stars.frustumCulled=false`. Good.
Need maybe `stars.renderOrder=1`. Transparent. Fine.

Need earth sphere. Create after? Could before. Need texture. Add. Need maybe `earth.position.set(0,-earthRadius,0)`. Need material with map. `earth.castShadow=false; earth.receiveShadow=false; earth.frustumCulled=false;` Add. Need maybe Earth sphere will be lit. Good.
Need maybe Earth sphere uses `earthTex` with repeat. Fine.
Need maybe Earth sphere too big and camera inside? Camera at y up to 100k; sphere center -6.371e6, radius 6.371e6. At y100k, distance from center 6.471e6, outside. Good. At ground, camera y5, distance 6.371005e6, outside. Good. The sphere surface at top y0. Camera outside. Good.
Need local surface hides Earth at low? Local plane at y0 covers top. But Earth sphere surface at y0 at x=0; at x=8000, sphere surface y = - (8000²)/(2R) ≈ -5.0m. Local plane at y0 extends to x8000, above sphere. Beyond x8000 ocean plane at y=-0.15 covers to huge; Earth sphere below. Good. At horizon, ocean plane extends. Fine. At high, local surface hidden, Earth sphere visible. Good.
Need maybe Earth sphere at x far; texture. Good.

Need UI. Need create style. Need `hud`. Need `missionEl`. Need `speedBar`. Need `speedButtons`.
Need `updateSpeedButtons` function. Need `currentSpeed` defined before? It uses viewerSpeed and sim. We can define currentSpeed early. Good.
Need `setViewerSpeed` maybe. Use direct. Need button click. Good.
Need `viewerSpeed` variable. Reset. Good.
Need `updateHud` function. Need `formatTime`. Use.

Need `initialCamPos`, `initialCamLook`, `camLook`, `chaseOffset`. Define before updateCamera. Need `camera.position.copy(initialCamPos)` and `camera.lookAt(initialCamLook)`. Do after camera creation. `camLook` let. Need reset uses. Good.

Need `updateCamera(dt, state)` uses `state.pitch` and sim. Could use `state` for alt? Use `sim`. Need `RocketState` type? We can define type. Maybe use no type to avoid. But `state()` returns inferred. We can define `type RocketState = ReturnType<typeof getState>`? Simpler no type. In updateCamera parameter `state: { pitch:number; alt:number }` or `any`. Use `state: { pitch:number; alt:number }`. But updateRocketVisual needs full? Use sim. We can pass `state` only for HUD. For camera use sim. So `updateCamera(dt:number)` no state. Use sim. Good.
Need updateRocketVisual(elapsed:number) uses sim. Good.
Need updateSky() uses sim. Good.
Need updateHud(state: {t:number;alt:number;vel:number;speed:number}) maybe. Use type.
Define:
```
interface FlightState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; }
```
Need getState return FlightState. Good. Use.

Need `getState` return object with `speed`. Good.

Need `updateHud(state: FlightState)`.

Need `updateCamera(dt:number)`. Good.

Need `updateSmoke(dt:number)`. Good.

Need `updateTrailVisual(elapsed:number)`. Good.

Need `updateSky()`. Good.

Need animation:
```
const clock = new THREE.Clock();
let elapsed = 0;
let firstFrame = true;
renderer.setAnimationLoop(() => {
 const rawDt = clock.getDelta();
 const dt = Math.min(rawDt, 1/30);
 elapsed += dt;
 if (!rocketApi.paused) {
   const s = currentSpeed();
   rocketApi.step(dt * s);
 }
 const state = rocketApi.state();
 updateRocketVisual(elapsed);
 updateSmoke(dt);
 updateTrailVisual(elapsed);
 updateCamera(dt);
 updateSky();
 updateHud(state);
 updateSpeedButtons();
 composer.render();
 if (firstFrame) { win.__ready = true; firstFrame=false; }
});
```
Need `currentSpeed()` before step. Could use `rocketApi.state().speed` but that calls state. Use currentSpeed. Requirement says call step(min(delta,1/30)*speed). Good.
Need if paused, no step. Good.
Need update `elapsed` even paused. Good.
Need if `rawDt` is 0 first? clock.getDelta first call maybe small. Fine.
Need after first frame set ready. Good.

Need `updateRocketVisual`:
```
function updateRocketVisual(elapsed:number): void {
 rocketGroup.position.set(sim.x, padTop+sim.alt, sim.z);
 rocketGroup.rotation.z = -sim.pitch;
 const density = Math.exp(-Math.max(0,sim.alt)/8000);
 const plumeLen = 1.0 + 2.0*(1.0-density);
 const plumeWidth = 1.0 + 1.5*(1.0-density);
 flameGroup.scale.set(plumeWidth, plumeLen, plumeWidth);
 const flicker = 0.85 + 0.1*Math.sin(elapsed*37.0) + 0.05*Math.sin(elapsed*71.0+1.3);
 for (let i=0;i<flameMats.length;i++){ flameMats[i].opacity = flameBase[i]*flicker; }
 for (let i=0;i<diamonds.length;i++){ const d=diamonds[i]; const s=1.0 + 0.15*Math.sin(elapsed*25+i*1.7); d.scale.set(s, 1.0 + 0.25*Math.sin(elapsed*31+i), s); d.position.y = -4.0 - i*5.0 - 0.3*Math.sin(elapsed*20+i); }
 flameLight.intensity = 9000.0 * flicker * (1.0 - Math.min(0.85, sim.alt/180000));
}
```
Need `flameGroup.scale` non-uniform with child positions. Good. But if scale y, `d.position.y` scaled too. Fine.
Need maybe `flameGroup` at y=-0.1. Good.
Need `flameLight` child of rocketGroup; intensity. Good.
Need maybe at t=0 flame. Good.

Need `updateSky`:
```
function updateSky(): void {
 sky.position.copy(camera.position);
 stars.position.copy(camera.position);
 skyUniforms.uAltitude.value = sim.alt;
 starMat.opacity = 0.95 * smoothstep(70000,100000,sim.alt);
 fog.density = 0.000028 * (1.0 - smoothstep(0,100000,sim.alt));
 localSurface.visible = sim.alt < 45000;
}
```
Need `smoothstep` helper signature `smoothstep(min,max,x)`. Use. At alt 0 ->0, fog density .000028. At 100k ->1, 0. Good.
Need starMat type. `starMat.opacity`. Good.
Need maybe `skyUniforms` object. Good.

Need `updateCamera`:
```
function updateCamera(dt:number): void {
 const axis = new THREE.Vector3(Math.sin(sim.pitch), Math.cos(sim.pitch), 0);
 const rocketBase = new THREE.Vector3(sim.x, padTop+sim.alt, sim.z);
 const rocketCenter = rocketBase.clone().addScaledVector(axis, 35.0);
 let desiredPos: THREE.Vector3;
 if (sim.alt < 88.0) {
   desiredPos = initialCamPos.clone();
 } else {
   desiredPos = rocketBase.clone().add(chaseOffset);
 }
 const posAlpha = 1.0 - Math.exp(-dt * (sim.alt < 88.0 ? 6.0 : 10.0));
 camera.position.lerp(desiredPos, posAlpha);
 if (sim.alt >= 88.0 && camera.position.distanceTo(rocketBase) > 115.0) {
   camera.position.copy(desiredPos);
 }
 if (camera.position.y < 3.0) camera.position.y = 3.0;
 const lookAlpha = 1.0 - Math.exp(-dt * 8.0);
 camLook.lerp(rocketCenter, lookAlpha);
 camera.lookAt(camLook);
}
```
Need at high, lookAlpha 8, at 60km/s lag 7.5km? Actually camLook lag; rocketCenter moves 60km/s, camLook lag 7.5km, camera looks wrong. Need direct at high. Need clamp or copy. Use:
```
if (sim.alt >= 88.0 && camLook.distanceTo(rocketCenter) > 150.0) camLook.copy(rocketCenter);
```
At high, lag 7.5km >150 -> copy each frame. So effectively direct. Good. At transition, if >150. At speed 10, rocket speed maybe 3km/s? per real 10x, 30km/s? Actually sim speed 10, rocket speed maybe 2km/s, real 20km/s; lag 2.5km >150, copy. Good. So direct. At low, lag small. Good.
Need camera.position distance to rocketBase >115 copy. At high, if desired offset 87, but camera lag 7.5km >115, copy. Good. So within 115. Requirement within about 100. Offset 87. Good. At high, copy to desired exactly. Great. At transition, maybe. Good.
Need `desiredPos` allocation each frame. Fine.

Need initial camera position. At t=0, camera. Good.

Need update HUD. Need maybe `missionEl.innerHTML = ...` with `<span>`? Use textContent with newline? Could use innerHTML. Fine.
```
function formatTime(t:number): string {
 const m = Math.floor(t/60);
 const s = t - m*60;
 return `${m.toString().padStart(2,'0')}:${s.toFixed(1).padStart(4,'0')}`;
}
function updateHud(state:FlightState): void {
 missionEl.innerHTML = `T+ ${formatTime(state.t)}<br>ALT ${(state.alt/1000).toFixed(2)} km<br>VEL ${state.vel.toFixed(0)} m/s<br>SPD ${state.speed}×`;
}
```
Need `state.speed` number. Good.
Need maybe if paused display? Could add. Not required. Maybe include `PAUSED` if paused. Could add to overlay? Nice. `rocketApi.paused ? ' • PAUSED' : ''`. But updateHud before rocketApi? It can access. Fine. Not necessary.
Need speed buttons active. `updateSpeedButtons` called each frame. It toggles class. Fine.

Need maybe add pause key? no.

Need `onResize`:
```
function onResize(): void {
 const w = window.innerWidth; const h = window.innerHeight;
 camera.aspect = w/h; camera.updateProjectionMatrix();
 const pr = Math.min(window.devicePixelRatio,2);
 renderer.setPixelRatio(pr);
 renderer.setSize(w,h);
 composer.setPixelRatio(pr);
 composer.setSize(w,h);
 smokeMat.uniforms.uPixelRatio.value = pr;
}
```
Need `smokeMat` defined before onResize. We'll define after. Add listener after. Good.

Need maybe `renderer.setSize` initial. Good.

Need `EffectComposer` creation. Need `composer` before onResize. Good.

Need create composer after renderer/camera. Use `const composer = new EffectComposer(renderer);` Need `const renderPass = new RenderPass(scene,camera);` `const bloomPass = new UnrealBloomPass(...)` `const outputPass = new OutputPass();` Add. Need maybe `composer.setPixelRatio`. Good.
Need `bloomPass.strength` etc. Fine.

Need maybe if `OutputPass` import not available? Should. Could avoid OutputPass and rely on renderer tone mapping. But with EffectComposer, color space? OutputPass is safer. Use.

Need maybe `UnrealBloomPass` threshold 0.75, strength 0.9, radius 0.5. Good.

Need maybe `renderer.toneMappingExposure = 1.1`. Good.

Need `scene.fog` and sky. Good.

Need potential issue with huge Earth sphere and fog. FogExp2 at low may make Earth sphere at far horizon pale. Good.

Need maybe `localSurface.visible` toggle at 45000. At high, Earth sphere. But `padGroup` remains. At high, pad is at origin, camera at x maybe 20km, y100km. It might be tiny but visible. Fine.

Need maybe `earth` should be added to scene not localSurface. Good.

Need maybe `ocean` plane size 300000 extends to x±150000. At high, localSurface hidden. Good.

Need maybe at low, ocean plane at y=-0.15 under land. But at x>8000, land ends. Good. The horizon behind pad at x>8000. Good.

Need maybe add a beach/coastline. Could add a sand strip at x=8000? Use plane with color. Not necessary. But "Cape Canaveral" maybe. Could add a thin sandy plane at x=8000, width 200, z length 30000, color 0xc2b38a, y=0.02. It would be on land edge. But land plane ends at x=8000. Add strip at x=7900 maybe. Not necessary.
Need maybe ocean color. Good.

Need maybe low buildings around pad. Add at x=-300,z=-600 etc. Need not too close. Good.

Need maybe roads. Add dark strips. Good.

Need maybe vegetation avoids pad. Good.

Need maybe tower lightning masts. Good.

Need maybe pad flame trench. Good.

Need maybe "launch tower next to rocket" but our tower at x=-16, rocket at 0. Good.

Need maybe "umbilical tower" arms reach rocket. Good.

Need maybe rocket on pad at y=padTop. At t=0. Good.

Need maybe rocket height 70. Good.

Need maybe "mass 550000 at liftoff". Constants. Good.

Need maybe "dry mass 220000". Good.

Need maybe "burn 200s". Good.

Need maybe "thrust limited to 3*m*g0". Good.

Need maybe "pitch 0.5 rad at 150". Good.

Need maybe "never decreases". Our smoothstep from 10 to150. At t>150 .5. Good.

Need maybe "gravity h". Good.

Need maybe "integrate fixed substep at most 0.02". Good.

Need maybe "trail one per step". Good.

Need maybe "state speed". Good.

Need maybe "reset clears viewer's choice". Good.

Need maybe "render loop calls step(min(delta,1/30)*speed)". Our `dt = Math.min(rawDt,1/30); rocketApi.step(dt * currentSpeed())`. Good.
Need "when not paused". yes.
Need "motion delta/elapsed". yes.

Need maybe "After first frame rendered, set __ready". yes.

Need maybe "Expose __scene, __camera, __renderer". yes.

Need maybe "Create WebGLRenderer yourself and append canvas to document.body". yes.

Need maybe "Size renderer from window.innerWidth/innerHeight and handle resize (camera aspect + renderer size)." yes.

Need maybe "No other HTML". We create UI. Fine.

Potential issue: `renderer.setAnimationLoop` with composer. Good.

Need maybe `scene.add(earth)` and localSurface. Good.

Let's think about visual quality. Need "look like launch photograph, not diagram". We need enough detail. Our rocket maybe simple cylinders but with textures, PBR, shadows. Need maybe improve with panel details, engine bells. Good. Need maybe use `CylinderGeometry` with open ended? body closed. Fine. Need maybe add interstage darker band. Good. Need flag/lettering. Good. Need launch tower lattice. Good. Need lightning masts. Good. Need smoke particles. Good. Need bloom. Good. Need sky. Good.

Potential issue: smoke particles as Points with large point size may be clipped by `gl_PointSize` max 512. Fine. Need 1000. Good.
Potential issue: smoke shader uses `uPixelRatio` but renderer pixel ratio. Good.
Potential issue: `smokeMat.uniforms.uPixelRatio.value` initial. Need define after renderer. Good.
Potential issue: `THREE.MathUtils.lerp` exists. Good.
Potential issue: `smoothstep` helper name conflicts with `THREE.MathUtils.smoothstep`? We define own `smoothstep(min,max,x)`. Use. Fine.
Potential issue: `THREE.MathUtils.lerp` with floats. Good.
Potential issue: `CanvasTexture` colorSpace. Good.
Potential issue: `ctx.ellipse` maybe not in older browsers? Modern. Fine.
Potential issue: `document.head.appendChild(style)`. Good.
Potential issue: `window` as any. Good.
Potential issue: `renderer.setAnimationLoop` callback type. Fine.
Potential issue: `composer.setPixelRatio` exists. Need if not? Let's check three r170 EffectComposer has `setPixelRatio(pixelRatio: number): void`. Yes.
Potential issue: `OutputPass` import. Good.

Need maybe use `THREE.SRGBColorSpace` available. Yes.

Need maybe `MeshPhysicalMaterial` clearcoat. Fine.

Need maybe `THREE.PCFSoftShadowMap`. Fine.

Need maybe `renderer.capabilities.getMaxAnisotropy()` before textures. yes.

Need maybe `scene.fog` with ShaderMaterial sky not affected. Fine.

Need maybe `localSurface.visible` toggle hides ocean/land but not pad. At high, pad floating on Earth? Pad at y=2.4, Earth sphere surface at y0. At x=0, pad on surface. Good. At high, pad tiny. Fine.
Need maybe roads/buildings hidden. Good.

Need maybe Earth sphere at low visible through gaps? At x>8000 ocean plane covers. At x<-22000 land plane ends, ocean plane covers. At far horizon, ocean plane extends to 150km. Earth sphere below. Good.
Need maybe local plane edge at x=8000 is a hard line. Could add a beach strip or use fog. At low camera, distance 8km, fog density .000028 gives exp(-density*d) maybe at 8km fog factor ~0.8? Actually FogExp2 factor = exp(-(density*d)^2) maybe. 0.000028*8000=0.224, factor .95. Not much. Hard edge. But ocean plane at y=-0.15 under land; at x=8000, land ends, ocean begins with a small step. Could be a coastline. Good. Need maybe add a thin sand strip. Let's add:
```
const beach = new THREE.Mesh(new THREE.PlaneGeometry(400, 30000), new THREE.MeshStandardMaterial({color:0xc8b58a, roughness:1}));
beach.rotation.x=-Math.PI/2; beach.position.set(7900,0.03,0); localSurface.add(beach);
```
Need plane width 400 along x, length 30000 along z. It will cover x 7700..8100, overlap. Good. Coastline. Nice.
Need maybe add a few low dunes? no.

Need maybe add roads with lane markings? Could add yellow center line. Not necessary.

Need maybe add low buildings around pad. Good.

Need maybe add water deluge? no.

Need maybe add pad floodlights? Could add small lights? Not necessary. But realistic. Maybe add a few point lights? Too many. No.

Need maybe add sun lens? no.

Need maybe add rocket shadow. Good.

Need maybe add `rocketGroup.traverse` to set castShadow. We set individual. Need no.

Need maybe add flame light flicker. Good.

Need maybe add point light at pad from plume even after rocket ascends? The flame light is child of rocket, moves. At liftoff, near pad. Good.

Need maybe smoke emission at t=0 even before step? Render loop step first, then updateSmoke. At first frame, step dt*speed maybe small, sim.t>0. Smoke emits. Good. At first frame, ready after. Good.

Need maybe if paused at start, no step, but updateSmoke still emits because sim.t<30. Could smoke continuously. Not bad. But paused should stop flight; smoke visual can continue. Fine.

Need maybe if reset while high, camera set to initial, but next updateCamera sees sim.alt=0 and lerps to initial. Good.

Need maybe `rocketApi.paused` property mutable. Good.

Need maybe `window.__rocket` set after `rocketApi`. Good.

Need maybe expose `trail` array same object. `rocketApi.trail = trail`. Good.

Need maybe reset `trail.length=0` but `rocketApi.trail` same. Good.

Need maybe step pushes after reset. Good.

Need maybe `state().speed` after reset 1. Good.

Need maybe `speed` choices. Buttons. Good.

Need maybe overlay "T+ time, altitude km, velocity". Good.

Need maybe "Show the speed and mission data". We show SPD. Good.

Need maybe "three buttons". Yes.

Need maybe "keys 1,2,3". Yes.

Need maybe "reset clears viewer's choice". yes.

Need maybe "paused boolean when true render loop does not call step". yes.

Need maybe "trail one per step call". yes. But if `step(dt)` with dt=0, no trail. They may call step(0) and expect? Not likely. "advances by dt". Fine.

Need maybe "any dt; use substeps inside". If dt huge, our while. Good.
Need maybe if dt is negative, no. Good.
Need maybe if dt=Infinity, infinite loop. Not expected. Could guard `if (!Number.isFinite(dt)) return;` but "any dt" maybe not Infinity. Add `if (!(dt > 0) || !Number.isFinite(dt)) return;` to avoid. But if dt=Infinity maybe should advance? no. Use. Need TypeScript. Fine.

Need maybe "fixed substep at most 0.02". Our h = min(0.02, remaining). But if remaining < 1e-12, stop. Good. If dt=0.1, 5 steps. Good.
Need maybe `sim.t` after step exactly dt? Floating. Fine.

Need maybe mass at tMid. Good.
Need maybe thrust limited by 3*m*g0. At t near 200, nominal 7.014M, max 3*m*g0. At m=220k, max 6.474M, so limited. Good.
Need maybe at t=200 exactly mass dry, thrust 0. Good.
Need maybe if dt crosses 200, thrust at tMid >? If tMid >200, zero. Good.

Need maybe gravity at h. Good.

Need maybe horizontal acceleration from thrust. Good.

Need maybe no drag. Spec doesn't mention. Good.

Need maybe rocket cannot go below pad. Good.

Need maybe state acc at t=0 initial positive. Good.

Need maybe `vel` magnitude. Good.

Need maybe camera at high sees Earth curve. Earth sphere. Good.

Need maybe sky stars. Good.

Need maybe "Sky from blue at ground to black at 100 km" shader. At alt 100k, horizonHigh = (0.01,0.02,0.05), zenithHigh = 0. That's near black. Good. At 70k alt=0.7, horizonMix smoothstep(0,0.85,0.7)=? 0.8, horizon dark; zenithMix smoothstep(0.05,1,0.7)=0.86, dark. Good. Stars appear at 70. Good.
Need maybe sky sphere at high with stars. Good.

Need maybe "atmospheric scattering" not physically accurate but shader. Good.

Need maybe "aerial perspective distant things paler and bluer" fog color 0xcbd8e8. Good.

Need maybe "pale hazy sky near horizon" sky shader. Good.

Need maybe "ocean on horizon behind pad" local plane. Good.

Need maybe "launch photograph" not diagram. Our camera low, tower, smoke. Good.

Potential issue: Our camera initial at (-120,5.5,95) looking at rocket center (0,37,0). The pad and rocket. But the launch tower at (-16,0,0) may be to left. Good. The lightning masts at (55,-35) etc. Good. Smoke may obscure. Fine.
Potential issue: The rocket is 70m tall, camera distance ~153m, FOV 50. Vertical FOV 50, at 153m height visible ~143m. Rocket 70 fits. Good. Tower 90 fits. Good.
Potential issue: At t=10, rocket alt ~? 147m, center 182, camera look at 182, camera low. Rocket may be out of frame? Vertical FOV 50 at distance 153, half-height 71m; looking at 182, rocket base 147, top 217. Center 182, top 217 35m above, base 147 35 below. Fits. At alt 200, center 235, camera look, top 270, distance 153, half height 71, fits? 70m rocket. Good. At alt 88 clear. Camera chase. Good.

Need maybe at t=10 speed changes to 10; rocket alt maybe 147, chase starts at 88 around t=7.5. Good. So by 10, chase. Fine.

Need maybe initial camera low but chase offset (-58,18,64) at alt 88 gives camera (-58,108,64), distance 87. Good. It may cut from low to chase. The updateCamera lerps. At speed 10, rocket moves fast, but distance >115 triggers copy. Could cut. Accept.

Need maybe if user chooses x30 at t=0, rocket alt after 1 real second? speed 30, sim t=30, alt? 1.3? Actually net 2.94, t=30, alt 1323m. Chase. Camera low then cut. Fine.

Need maybe "smooth camera motion" at high direct copy. The rocket trajectory is smooth; camera follows exactly. The lookAt may jitter due to no smoothing at high? It copies camLook if lag >150, so direct. At high, camLook = rocketCenter exactly. Smooth. Good.

Need maybe "viewer travels with it close to rocket within about 100m". Chase offset length 87.5. At high camera.copy desired, distance 87.5. Good. At low transition maybe >115 clamp. Good.

Need maybe "view of coast, curve Earth, space from near rocket". At high, camera at rocket + offset. The rocket is 70m tall at 87m distance, fills view; background maybe. Good.

Need maybe "contrail stays in sky and drifts slowly". We drift 3m. Good.

Need maybe "plume grows longer and wider as air thins". Our density factor. Good. At 100km, plume length 1+2=3x. Good. Maybe not huge. Fine.

Need maybe "Mach diamonds welcome". We add.

Need maybe "flame core fading to orange". We use white core, orange inner, orange outer. Good.

Need maybe "bloom for flame". yes.

Need maybe "flickering light from plume lights pad and rocket". PointLight. Good.

Need maybe "large billowing white steam and smoke clouds roll sideways out of flame trench along ground and then rise". Our smoke spawn along z, velocity z, buoyancy. Good.

Need maybe "not solid spheres". Points with soft texture. Good.

Need maybe "many soft particles". 1000. Good.

Need maybe "procedural textures for vegetation". yes.

Need maybe "physically based materials". yes.

Need maybe "shadows from sun". yes.

Need maybe "ACES". yes.

Need maybe "no external assets". yes.

Need maybe code length. It will be long but okay. Need ensure final only ts code block. No explanation.

Let's consider TypeScript strict issues more concretely.

Imports:
```
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```
Need package resolution for addons. Fine.

`const win = window as any;` no issue.

`const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });` The options type `WebGLRendererParameters` includes powerPreference? Yes. Good.

`renderer.outputColorSpace = THREE.SRGBColorSpace;` property. Good.

`renderer.toneMapping = THREE.ACESFilmicToneMapping;` good.

`renderer.shadowMap.type = THREE.PCFSoftShadowMap;` good.

`document.body.appendChild(renderer.domElement);` good.

`scene.fog = fog;` good.

`const camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.1, 5000000);` good.

`camera.position.set...` good.

`const composer = new EffectComposer(renderer);` good.
`composer.addPass(new RenderPass(scene,camera));` good.
`const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.9, 0.6, 0.75);` good.
`composer.addPass(bloomPass); composer.addPass(new OutputPass());` good.
Need `composer.setPixelRatio` maybe. Good.

`function makeCanvasTexture(...): THREE.CanvasTexture { ... const ctx = canvas.getContext('2d'); if (!ctx) throw new Error(...); ... }` good.

`tex.anisotropy = renderer.capabilities.getMaxAnisotropy();` good.

`new THREE.CanvasTexture(canvas)` good.

`ctx.fillStyle = ...` good.

`ctx.createRadialGradient` good.

`const bodyTex = makeCanvasTexture(...)` good.

`bodyTex.wrapS = THREE.RepeatWrapping;` good.

`new THREE.MeshStandardMaterial({ map: bodyTex, ...})` good.

`new THREE.PlaneGeometry(300000,300000)` good.

`ocean.rotation.x = -Math.PI/2;` good.

`new THREE.MeshPhysicalMaterial({ clearcoat: 0.5 })` good.

`InstancedMesh` with `bushMat` good.
`bushes.setMatrixAt(bi, dummy.matrix);` good.
`bushes.instanceMatrix.needsUpdate = true;` good.
`bushes.receiveShadow = true;` good.

`addBeam(parent: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3, radius: number, mat: THREE.Material): THREE.Mesh { ... }` good.
`new THREE.CylinderGeometry(radius, radius, len, 6, 1, false)` good.
`mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.clone().normalize());` good.
`mesh.castShadow = true;` good.

Tower corners:
```
const corners: [number, number][] = [[-1,-1],...];
```
Need type. `for (const c of corners) { const cx = c[0]; ... }`. Good.
`const r0 = baseR + (topR-baseR)*(y0/towerH);` good.
Need use `towerH` etc.

`addLightningMast` uses corners. Good.

Rocket:
`const nozzleGeo = new THREE.CylinderGeometry(0.28,0.52,1.2,12,1,true);` good.
`const mesh = new THREE.Mesh(nozzleGeo, nozzleMat);` good.
`mesh.position.set(x,0.6,z);` good.

`const nosePoints: THREE.Vector2[] = [];` good.
`for (let i=0;i<=12;i++){ const u=i/12; const r=1.85*Math.pow(Math.cos(u*Math.PI/2),0.65); nosePoints.push(new THREE.Vector2(r,u*noseH)); }` good. At u=1 cos(pi/2)=6e-17, r tiny. Fine.
`new THREE.LatheGeometry(nosePoints, 32)` good.

Flame:
`const flameMats: THREE.MeshBasicMaterial[] = []; const flameBase: number[] = [];`
`function addFlameCone(radius:number,height:number,color:number,opacity:number,segments:number): void { const geo = new THREE.ConeGeometry(radius,height,segments,1,true); geo.rotateZ(Math.PI); const mat = new THREE.MeshBasicMaterial({...}); const mesh = new THREE.Mesh(geo,mat); mesh.position.y = -height/2; flameGroup.add(mesh); flameMats.push(mat); flameBase.push(opacity); }`
Need `geo.rotateZ` exists on BufferGeometry? `ConeGeometry` extends BufferGeometry, has `rotateZ`. Good.
Need `mesh.position.y = -height/2;` with geometry rotated. Good.
`flameGroup.position.y = -0.1;` good.

Diamonds:
`const diamonds: THREE.Mesh[] = [];`
`const diamondMat = new THREE.MeshBasicMaterial({...});`
`for (let i=0;i<4;i++){ const d = new THREE.Mesh(new THREE.SphereGeometry(0.55,8,8), diamondMat); d.position.y = -4.0 - i*5.0; flameGroup.add(d); diamonds.push(d); }`
Need shared material. Good.

`const flameLight = new THREE.PointLight(0xffb066, 9000, 600, 2); flameLight.position.set(0,-10,0); rocketGroup.add(flameLight);` good.

Smoke:
`interface SmokeParticle { ... }` good.
`const maxSmoke = 1000;`
`const smokeParticles: SmokeParticle[] = [];`
`for (let i=0;i<maxSmoke;i++){ smokeParticles.push({ active:false, x:0,... }); }`
Need fill.
`const smokePos = new Float32Array(maxSmoke*3);`
`const smokeSizes = new Float32Array(maxSmoke);`
`const smokeOpacities = new Float32Array(maxSmoke);`
`const smokeGeom = new THREE.BufferGeometry();`
`const smokePosAttr = new THREE.BufferAttribute(smokePos,3); smokePosAttr.setUsage(THREE.DynamicDrawUsage); smokeGeom.setAttribute('position', smokePosAttr);`
Need `smokeGeom.setAttribute('aSize', new THREE.BufferAttribute(smokeSizes,1));` etc. Need store attrs? We can update via `smokeGeom.getAttribute('aSize') as THREE.BufferAttribute`. But store:
```
const smokeSizeAttr = new THREE.BufferAttribute(smokeSizes,1); ...
```
Need `smokeSizeAttr.setUsage`. Good.
`const smokeMat = new THREE.ShaderMaterial({ uniforms: { uMap: { value: softTex }, uPixelRatio: { value: renderer.getPixelRatio() }, uColor: { value: new THREE.Color(0xffffff) } }, vertexShader: `...`, fragmentShader: `...`, transparent:true, depthWrite:false, blending:THREE.NormalBlending });`
Need `smoke` Points. `smoke.frustumCulled=false; scene.add(smoke);`
Need `smokeGeom.setDrawRange(0,maxSmoke);`
Need update. Good.

Potential issue: ShaderMaterial with `gl_PointCoord` and texture alpha. The texture is sRGB? For alpha, okay. `texture2D` returns RGBA. Good.
Need `uColor` maybe white. Good.

`function spawnSmoke(): void { const p = smokeParticles[smokeSpawnIndex]; smokeSpawnIndex = (smokeSpawnIndex+1)%maxSmoke; const side = Math.random()<0.5?-1:1; p.active=true; ... }`
Need if no? overwrite. Good.
`p.life = 6+Math.random()*10;` good.
`p.size0 = 3+Math.random()*6; p.size1=22+Math.random()*40;`
`p.opacity=0.45+Math.random()*0.25;`
Need `p.y = 1.2 + Math.random()*1.5;` good.

`function updateSmoke(dt:number): void { ... }`
Need `smokeEmitAcc` variable declared before. `let smokeEmitAcc=0; let smokeSpawnIndex=0;`
Need `smokePosAttr.needsUpdate = true;` etc. Good.
Need `const fadeIn = smoothstep(0.0, 0.08, u);` Our helper. Good.
Need `const fadeOut = 1.0 - smoothstep(0.55,1.0,u);` good.
Need `smokeOpacities[i] = fadeIn*fadeOut*p.opacity;`
Need for inactive set 0. But if active false and opacity array previously nonzero, we set in loop. Good.
Need `smokeSizes[i]` maybe for inactive not set, but opacity 0. Fine.
Need `smokePos` for active. Good.
Need `smokePosAttr.needsUpdate` etc. Good.

Trail visual:
`const maxTrailVisual = 40000;`
`const trailPositions = new Float32Array(maxTrailVisual*3);`
`const trailGeom = new THREE.BufferGeometry();`
`const trailPosAttr = new THREE.BufferAttribute(trailPositions,3); trailPosAttr.setUsage(THREE.DynamicDrawUsage); trailGeom.setAttribute('position', trailPosAttr); trailGeom.setDrawRange(0,0);`
`const trailGroup = new THREE.Group(); scene.add(trailGroup);`
`const trailLine = new THREE.Line(trailGeom, new THREE.LineBasicMaterial({...}));`
Need `THREE.Line` material type. Good.
`const trailPoints = new THREE.Points(trailGeom, new THREE.PointsMaterial({ map: softTex, ... }));`
Need `softTex` defined. Good.
`trailPoints.frustumCulled=false;`
`function updateTrailVisual(elapsed:number): void { ... }`
Need if trail.length > max, start = trail.length - count. Good.
`trailGeom.setDrawRange(0,count);` Good.
`trailGroup.position.x = Math.sin(elapsed*0.03)*3.0;` Good.

Sky:
`const skyUniforms = { uAltitude: { value: 0 }, uSunDir: { value: new THREE.Vector3(-0.45,0.65,0.35).normalize() } };`
Need `uSunDir` maybe. Shader.
`const skyMat = new THREE.ShaderMaterial({...})`
`const sky = new THREE.Mesh(new THREE.SphereGeometry(1000000,32,16), skyMat);` Wait radius 1e6, camera far 5e6. Good. Need 32x16 low. Use 64x32 maybe. 64x32 fine. Need sky sphere radius 1e6. Star radius 900000. Good. But if sky sphere radius 1e6 and camera far 5e6, okay.
`sky.frustumCulled=false; sky.renderOrder=-1000; scene.add(sky);`
Need `skyMat.depthTest = false`? We can set in material options `depthTest: false, depthWrite:false, side:BackSide`. ShaderMaterial supports. Good.
Need `sky.material.transparent = false` default. Good.
Need sky sphere position camera. Good.

Stars:
`const starCount = 2200;`
`const starPositions = new Float32Array(starCount*3); const starColors = new Float32Array(starCount*3);`
Need loop. Use `const c = new THREE.Color().setHSL(...)`. Need `c.setHSL` exists. Good.
`starPositions[i*3] = x;` etc.
`const starGeom = new THREE.BufferGeometry(); starGeom.setAttribute('position', new THREE.BufferAttribute(starPositions,3)); starGeom.setAttribute('color', new THREE.BufferAttribute(starColors,3));`
`const starMat = new THREE.PointsMaterial({ size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0, vertexColors: true, depthWrite: false, depthTest: true });`
Need `vertexColors: true` property. Good.
`const stars = new THREE.Points(starGeom, starMat); stars.frustumCulled=false; scene.add(stars);`
Need maybe `stars.renderOrder=1`. Good.

Earth:
`const earthMat = new THREE.MeshStandardMaterial({ map: earthTex, roughness:1.0, metalness:0.0 });`
`const earth = new THREE.Mesh(new THREE.SphereGeometry(earthRadius, 96, 64), earthMat);`
`earth.position.set(0,-earthRadius,0); earth.frustumCulled=false; scene.add(earth);`
Need maybe `earth.receiveShadow=false;` good.

UI:
Need `const uiStyle = document.createElement('style'); uiStyle.textContent = `...`; document.head.appendChild(uiStyle);`
Need CSS with `#hud` etc. Use backticks. Need no template interpolation issues. Use `#hud .data`. Good.
Need `const hud = document.createElement('div'); hud.id='hud'; document.body.appendChild(hud);`
Need `const title = document.createElement('div'); title.className='title'; title.textContent='FALCON 9 • LAUNCH'; hud.appendChild(title);`
Need `const missionEl = document.createElement('div'); missionEl.className='data'; hud.appendChild(missionEl);`
Need `const speedBar = document.createElement('div'); speedBar.className='speed-buttons'; hud.appendChild(speedBar);`
Need `const speedOptions = [1,10,30]; const speedButtons: HTMLButtonElement[] = [];`
Loop:
```
for (let i=0;i<speedOptions.length;i++){
 const b = document.createElement('button');
 b.textContent = `${speedOptions[i]}×`;
 b.addEventListener('click', () => { viewerSpeed = speedOptions[i]; updateSpeedButtons(); });
 speedBar.appendChild(b);
 speedButtons.push(b);
}
```
Need closure `i` with let? Use `for (let i...)`, okay. Or `const s=speedOptions[i]`. Use.
Need `updateSpeedButtons` function defined before use? Function declaration hoisted. But uses `speedButtons` const. At click time initialized. Good. But we call maybe after. Fine.
Need `viewerSpeed` variable defined early. Good.
Need `currentSpeed` defined early. Good.
Need `function updateSpeedButtons(): void { const cur = currentSpeed(); for (let i=0;i<speedButtons.length;i++){ speedButtons[i].classList.toggle('active', speedOptions[i] === cur); } }` good.
Need call `updateSpeedButtons()` after setup. Good.
Need keydown:
```
window.addEventListener('keydown', (e: KeyboardEvent) => {
 if (e.key === '1' || e.key === '2' || e.key === '3') {
   const idx = Number(e.key) - 1;
   viewerSpeed = speedOptions[idx];
   updateSpeedButtons();
 }
});
```
Need `speedOptions[idx]` possibly undefined under strict? Array index returns number | undefined? With `noUncheckedIndexedAccess` not enabled by default. Strict doesn't include noUncheckedIndexedAccess. So number. Good. If enabled? Not specified. `tsc --strict` doesn't include noUncheckedIndexedAccess. Fine. But to be safe use `const s = speedOptions[idx]; if (s !== undefined) viewerSpeed = s;` But with strict no noUnchecked, okay. Could do.
Need maybe `e.key` string. Good.

Need rocketApi:
```
const rocketApi = {
  reset(): void { ... },
  step(dt: number): void { advanceSim(dt); },
  state(): FlightState { return getState(); },
  trail,
  paused: false
};
```
Need `paused` property. Good.
Need `reset` function references `clearSmoke` etc. Good.
Need `win.__rocket = rocketApi;` etc.
Need `win.__scene = scene;` etc. Good.

Need `function getState(): FlightState { return { t: sim.t, alt: sim.alt, vel: Math.hypot(sim.vx, sim.vy), acc: sim.acc, pitch: sim.pitch, speed: currentSpeed() }; }`
Need `FlightState` interface. Good.

Need `function clearSmoke(): void { for (const p of smokeParticles) p.active=false; smokePos.fill(0); smokeSizes.fill(0); smokeOpacities.fill(0); smokePosAttr.needsUpdate=true; smokeSizeAttr.needsUpdate=true; smokeOpacityAttr.needsUpdate=true; }`
Need `smokeOpacityAttr` stored. Good.

Need `reset`:
```
reset(): void {
 sim.t=0; sim.alt=0; sim.x=0; sim.z=0; sim.vx=0; sim.vy=0; sim.pitch=0; sim.acc=computeAcc();
 trail.length=0;
 viewerSpeed=null;
 smokeEmitAcc=0;
 smokeSpawnIndex=0;
 clearSmoke();
 camera.position.copy(initialCamPos);
 camLook.copy(initialCamLook);
 camera.lookAt(camLook);
 updateSpeedButtons();
}
```
Need `initialCamLook` constant. Good.
Need maybe `flameGroup.scale`? update next frame. Fine.
Need maybe `trailGeom.setDrawRange(0,0)`? update next frame. Fine.
Need `rocketGroup` next frame. Fine.
Need if paused? no.

Need `initialCamPos` and `camLook` defined before reset? Need `camLook` let. We can define after camera. But reset defined after. Good.

Need `updateCamera` uses `initialCamPos` and `chaseOffset`. Good.

Need `const initialCamPos = new THREE.Vector3(-120, 5.5, 95); const initialCamLook = new THREE.Vector3(0, 37, 0); const chaseOffset = new THREE.Vector3(-58, 18, 64); const camLook = initialCamLook.clone(); camera.position.copy(initialCamPos); camera.lookAt(camLook);` after camera. Good.
Need maybe `camLook` let? We use `camLook.copy` and `lerp`; no reassign. `const camLook = initialCamLook.clone();` Good.

Need `updateCamera` uses `sim` and `camera`. Good.

Need `updateHud` uses `rocketApi.paused`? If defined before rocketApi, function can reference later? If called after, okay. But to avoid, just don't show paused. Fine.
Need `missionEl.innerHTML` with `state.speed`. Good.

Need `formatTime`:
```
function formatTime(t:number): string {
 const m = Math.floor(t/60);
 const s = t - m*60;
 return `${m.toString().padStart(2,'0')}:${s.toFixed(1).padStart(4,'0')}`;
}
```
Need if s=59.95 toFixed 60.0? minor. Fine.

Need `updateHud(state:FlightState): void { missionEl.innerHTML = `T+ ${formatTime(state.t)}<br>ALT ${(state.alt/1000).toFixed(2)} km<br>VEL ${state.vel.toFixed(0)} m/s<br>SPD ${state.speed}×`; }`
Need `×` char. Fine.

Need `updateSky` uses `smoothstep` helper. Good.

Need `onResize` uses `smokeMat` and `smokePos`? only uPixelRatio. Good.
Need add listener after `smokeMat`. Good.

Need `renderer.setAnimationLoop` at end. Need `clock` after. Good.

Potential issue: `renderer.setAnimationLoop` callback first frame `clock.getDelta()` maybe returns 0. `elapsed` 0. Smoke update. Fine.

Potential issue: `updateTrailVisual` uses `trailGroup` before defined? Called after. Good.

Potential issue: `updateSmoke` uses `sim` and smoke arrays. Good.

Potential issue: `updateRocketVisual` uses `flameMats`, `flameBase`, `diamonds`, `flameLight`. Defined. Good.

Potential issue: `updateSky` uses `sky`, `stars`, `skyUniforms`, `starMat`, `fog`, `localSurface`. Defined. Good.

Potential issue: `updateCamera` uses `initialCamPos`, `chaseOffset`, `camLook`. Defined. Good.

Need maybe `rocketGroup` rotation z. At high pitch, rocket tilts. The plume points along local -Y. Good.

Need maybe camera look target at rocketCenter. At high, camera offset fixed. Good.

Need maybe if rocket tilts and camera offset not rotated, the camera may look at center. Fine.

Need maybe Earth sphere at high but local surface hidden at 45k. At alt 0, local. Good.

Need maybe `localSurface.visible = sim.alt < 45000;` At reset, true. Good.

Need maybe `fog.density` at alt 0 .000028. At 100k 0. Good. But if localSurface hidden, Earth sphere with fog maybe. Good.

Need maybe `skyUniforms.uAltitude.value = sim.alt;` Good.

Need maybe star opacity at 70-100. Good.

Need maybe "stars clearly visible above 100km" star opacity .95. Good.

Need maybe "Sky black at 100km" shader. At alt=100000, `horizonMix = smoothstep(0,0.85,1)=1`, horizonCol (0.01,0.02,0.05); zenithMix = smoothstep(0.05,1,1)=1, zenithCol (0,0,0.002). At y high black. At horizon dark blue. Good. At 100km, black. Fine.

Need maybe at alt 70, alt normalized .7, horizon mix smoothstep(0,0.85,.7) = t=(.7/.85=.8235), s=.8235²*(3-2*.8235)=.678*1.353=.918. horizon (0.06,0.1,0.17)? Actually mix low (0.6,0.74,0.88) to high (0.01,0.02,0.05) by .918 -> (0.06,0.08,0.12). Zenith mix smoothstep(.05,1,.7): t=(.65/.95=.684), s=.684²*(3-1.368)=.468*1.632=.764. zenith mix .764 -> (0.03,0.09,0.19). Not black. Stars opacity at .7 = smoothstep(70000,100000,70000)=0. At 80k .33, sky still blue-ish. Good. At 100k black. Good.

Need maybe "blue at ground". At alt0, horizon low, zenith low blue. Good.

Need maybe "haze near horizon". Sky. Good.

Need maybe "atmospheric scattering" own shader. Good.

Need maybe "aerial perspective" fog. Good.

Need maybe "shadows from sun" directional. Need set sun target. `sun.target.position.set(0,0,0); scene.add(sun.target);` Need if target not added? Add. Good.
```
const sun = new THREE.DirectionalLight(0xfff3e0, 3.2);
sun.position.set(-2200, 3000, 1600);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left = -220; ... near=10; far=9000;
sun.shadow.bias = -0.0001;
sun.shadow.normalBias = 0.6;
scene.add(sun); scene.add(sun.target);
```
Need `sun.shadow.camera` type OrthographicCamera. Good.
Need maybe `sun.target` add. Good.
Need hemisphere. `const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x5b4a36, 0.75); scene.add(hemi);`
Need maybe ambient? Hemisphere enough.
Need maybe at high altitude, hemi still. Fine.

Need maybe `sun` shadow camera around pad. Rocket at y0. At t=0, shadow. Good. At high, no. Fine.
Need maybe `sun.shadow.camera.top = 220; bottom=-220; left=-220; right=220;` Need shadow camera centered at target? Directional light shadow camera looks at target. The shadow camera frustum in light space. Good.

Need maybe rocket cast shadows. Good.
Need maybe tower cast. Good.
Need maybe pad receive. Good.
Need maybe ground receive. Good.
Need maybe smoke no shadow. Good.

Need maybe renderer physically correct lights? r155 uses physical. Directional intensity 3.2 maybe bright. Hemisphere .75. Good.

Need maybe tone mapping exposure 1.1. Good.

Need maybe `renderer.setClearColor(0x000000,1);` not needed. Sky covers.

Need maybe `scene.background = new THREE.Color(0x000000);` no.

Need maybe `sky` depthTest false. Good.

Need maybe `sky` render order -1000 but opaque. Good.

Need maybe `stars` depthTest true and sky depthTest false. Good.

Need maybe `earth` and local surface. Good.

Need maybe `smoke` render order? transparent. It will render after opaque. Good.

Need maybe `trail` transparent. It will render after opaque. Good. But trail line points may be occluded by rocket? depthTest default true. Good.
Need maybe trail at high visible. Good.

Need maybe `smoke` depthWrite false, but depthTest true. Good.

Need maybe `flame` additive transparent depthWrite false. Good. Render after opaque. Good.

Need maybe `flame` could be occluded by rocket? It is behind/below. Good.

Need maybe `flameGroup.scale` affects light? no. Good.

Need maybe `flameLight` position inside rocket group; if rocket tilts, light. Good.

Need maybe `flameLight` intensity high. Good.

Need maybe "flickering light lights pad and rocket". Point light. Good.

Need maybe "Mach diamonds". Good.

Need maybe "contrail stays in sky and drifts slowly". Our trailGroup drift. Good.

Need maybe "trail one per step". Good.

Potential issue: The trail points are at rocket base, not center. At high, contrail from base. Fine.

Need maybe "visible white contrail behind rocket drawn from trail points." yes.

Need maybe "ascent to space" burn 200s. At t=200, rocket at high altitude. Our speed default after 10 is 10, so mission 200s takes 19s real. Good. At 10x, rocket reaches 200 in 19s. Good. At x30, 6.3s. Good.
Need maybe after burn, rocket continues coasting. Physics continues. The scene "ascent to space" maybe after burn. Good.
Need maybe at 200s altitude? Let's estimate to ensure space. Use simulation rough. T/m at t=0 7.014M/550k=12.75 m/s², net 2.94. At t=100 mass 385k, T limited? max 11.33M >7M, so 7M/385=18.18, pitch maybe .35, vertical 17.1, net 7.3. At t=150 mass 302.5k, max 8.9M, T 7M/302=23.1, pitch .5, vertical 20.3, net 10.5. At t=200 dry 220k, thrust 0, but mass before 200 ~225k, max 6.62M <7M, so T 6.62/225=29.4, pitch .5, vertical 25.8, net 15.9. Average maybe 10 m/s² over 200 -> 2000 m/s, altitude ~200km? Actually integrate. Likely >100km. Let's approximate: vertical velocity at 200 maybe 1.5km/s, altitude maybe 150km. Good. Need black sky at 100km. Good.
Need horizontal x maybe. Fine.

Need maybe at t=200 speed 10, rocket at space. Good.

Need maybe camera near rocket at high. Good.

Need maybe Earth curve. Earth sphere. Good.

Need maybe local surface hidden at 45k. At 200s alt maybe >45k. Good.

Need maybe stars. Good.

Need maybe if user chooses x1, flight 200s real. At high, camera direct. Good.

Need maybe "paused" no UI. Not required. Could add a small pause indicator? no.

Need maybe "three buttons" on overlay. Good.

Need maybe "show speed". Good.

Need maybe "mission data". Good.

Need maybe "No external assets" all generated. Good.

Now, need ensure no `as any` besides window. Fine.

Potential issue: `THREE.MathUtils.lerp` exists. Yes.
Potential issue: `THREE.Color().setHSL` exists. Yes.
Potential issue: `CanvasRenderingContext2D` not available in TS if DOM lib? tsconfig likely includes DOM. Browser. Good.
Potential issue: `HTMLButtonElement` type. Good.
Potential issue: `document.head` exists. Good.
Potential issue: `performance` not used. Good.

Potential issue: `UnrealBloomPass` import path and `OutputPass` might not be in older three. The environment likely latest. If not, compile error. Could avoid OutputPass and UnrealBloomPass? Requirement bloom. Use addons. Fine.

Potential issue: `EffectComposer` constructor requires renderer and optional renderTarget. Good.
Potential issue: `composer.setPixelRatio` maybe not in older. Latest. Fine.

Potential issue: `renderer.setAnimationLoop` callback. Good.

Potential issue: `window.innerWidth` etc. Good.

Potential issue: `renderer.domElement` type HTMLCanvasElement. Append. Good.

Potential issue: `scene.fog` type `FogBase | null`. We assign `const fog = new THREE.FogExp2(...)`. In updateSky, `fog.density`. Good.

Potential issue: `skyMat` uniforms type. `skyUniforms` inferred. `skyUniforms.uAltitude.value = sim.alt;` value type number. Good.
Potential issue: `smokeMat.uniforms.uPixelRatio.value` value any. Good.

Potential issue: `THREE.BufferAttribute` constructor with Float32Array. Good.
Potential issue: `trailGeom.setDrawRange(0, count)` count number. Good.
Potential issue: `trailPosAttr.needsUpdate = true`. Good.

Potential issue: `const trailGroup = new THREE.Group();` add line and points sharing geometry. Good.

Potential issue: `trailLine` variable unused except add? We use `trailGroup.add(trailLine)`. Good.
Potential issue: `trailPoints` unused? add. Good.

Potential issue: `starMat` opacity. Good.

Potential issue: `sun.shadow.camera.left` etc. Need `sun.shadow.camera` is OrthographicCamera. Good.
Potential issue: `sun.shadow.mapSize.set(2048,2048)` good.
Potential issue: `sun.target` must be added to scene. Good.

Potential issue: `mesh.castShadow` on beams. Good.
Potential issue: `bushMat` map with Icosahedron UV. Good.

Potential issue: `earthTex` on SphereGeometry with map. Good.

Potential issue: `localSurface.visible` and `earth` at low. Good.

Potential issue: `ocean` plane and `land` plane both receiveShadow. Good.

Potential issue: `road1` etc. Need add. Good.

Potential issue: `addBuilding` uses `buildingMat` and `roofMat` defined. Good.

Potential issue: `addLightningMast` uses `darkSteelMat` defined. Good.

Potential issue: `tower` uses `steelMat` defined. Good.

Potential issue: `padGroup` uses `concreteMat`, `trenchMat`, `wallMat`. Need define wallMat. Good.

Potential issue: `rocket` uses `bodyMat`, `whiteMat`, `darkMat`, `nozzleMat`. Good.

Potential issue: `bodyMat` map bodyTex. Good.

Potential issue: `addCylinder` function uses `THREE.Material` and `parent`. Good.
Potential issue: `addCylinder` adds mesh. Good.
Potential issue: `rocketGroup` cast. Good.

Potential issue: `nozzleGeo` shared and disposed? no.

Potential issue: `nose` geometry. Good.

Potential issue: `raceway` at x=1.9, y=24, height 40. Good.

Potential issue: `grid fins` boxes. Good.

Potential issue: `flameGroup` child of rocket. Good.
Potential issue: `flameGroup.position.y = -0.1`. Good.

Potential issue: `flameMats` and base. Good.
Potential issue: `flameLight` child. Good.

Potential issue: `smoke` shader uses `uMap` with `softTex`. Good.
Potential issue: `smoke` positions initial 0. Opacity 0. Good.
Potential issue: `smokeGeom.setDrawRange(0,maxSmoke)`. Good.

Potential issue: `updateSmoke` uses `smokeEmitAcc += dt * 90` and while guard 50. If dt huge (1/30) *? 90*0.033=3 per frame. Good. If dt real from clock clamped 1/30. Good.
Potential issue: At 60fps, 1.5 per frame. Good.
Potential issue: If paused, still emit. Fine.

Potential issue: `spawnSmoke` uses `Math.random`. Good.

Potential issue: `smoothstep` helper. Need define before updateSmoke. Good.

Potential issue: `updateTrailVisual` drift. Good.

Potential issue: `updateSky` localSurface visible. Good.

Potential issue: `updateCamera` uses `camera.position.distanceTo(rocketBase)`. Good.

Potential issue: `camera.lookAt(camLook)`. Good.

Potential issue: `updateHud` uses `state.vel.toFixed(0)`. Good.

Potential issue: `rocketApi` object type inferred. `paused` boolean. Good.

Potential issue: `win.__rocket = rocketApi` etc. Good.

Potential issue: `win.__ready` after first frame. Good.

Potential issue: `onResize` references `smokeMat` and `composer`. Good.

Potential issue: `clock` and `renderer.setAnimationLoop`. Good.

Potential issue: `composer.render()` after updates. Good.

Potential issue: if `firstFrame` true and composer render. Good.

Need maybe call `onResize()` initially? We already set renderer size. Need set smoke uPixelRatio initial. Good. `composer.setPixelRatio`? We can call after creation maybe. `renderer.setPixelRatio(Math.min(window.devicePixelRatio,2))` before composer. EffectComposer constructor may use renderer pixel ratio? It calls setSize. To be safe:
```
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(...);
const composer = new EffectComposer(renderer);
composer.setPixelRatio(renderer.getPixelRatio());
composer.setSize(...);
```
Need order. We can do. But `composer` created after renderer. Good.
Need `smokeMat.uniforms.uPixelRatio.value = renderer.getPixelRatio();` initial. Good.

Need maybe `renderer.setSize` before append? okay.

Let's write code with all.

Need be careful with `const corners: [number, number][] = ...` and `for (const c of corners)`. Good.

Need `addBeam` uses `parent.add(mesh)`. Good.

Need `addBuilding` uses `localSurface.add(b)` but `localSurface` defined. Good.

Need `addLightningMast` uses `padGroup` defined? Function defined after padGroup? We can define after. Good.

Need maybe `addLightningMast` called after function. Good.

Need maybe `addBeam` defined before tower. Good.

Need maybe `addCylinder` defined before rocket. Good.

Need maybe `addFlameCone` defined after flameGroup. Good.

Need maybe `spawnSmoke` defined after smoke arrays. Good.

Need maybe `updateSmoke` after spawn. Good.

Need maybe `updateTrailVisual` after trail. Good.

Need maybe `updateSky` after sky/stars/local. Good.

Need maybe `updateHud` after missionEl. Good.

Need maybe `currentSpeed` before updateSpeedButtons. Good.

Need maybe `updateSpeedButtons` before buttons? Function hoisted. But speedButtons const must be initialized before function call. We call after. Good.

Need maybe `reset` references `initialCamPos` and `camLook` defined earlier. Good.

Need maybe `rocketApi` after all. Good.

Need maybe `updateCamera` uses `initialCamPos` and `chaseOffset`. Good.

Need maybe `initialCamPos` defined after camera. Good.

Need maybe `camLook` const. Good.

Need maybe `camera.position.copy(initialCamPos); camera.lookAt(camLook);` after. Good.

Need maybe `scene.add(sky)` etc. Good.

Let's think about line count. Fine.

Potential visual issue: Sky sphere with `depthTest:false` and `renderOrder:-1000`. But if it's opaque and depthTest false, it will draw over the clear color first. Good. However because it's a mesh with BackSide and camera inside, it covers. Good.
Potential issue: Stars `depthTest:true` and sky depthTest false, but sky doesn't write depth. Stars will be behind opaque objects. Good.
Potential issue: Earth sphere at high with stars? Stars behind Earth. Good.
Potential issue: At high, sky shader horizon maybe dark. Stars. Good.

Potential issue: `localSurface.visible = sim.alt < 45000;` At high, ocean/land hidden. But `earth` sphere at y=0 with texture. At low, local plane covers. Good.
Potential issue: At high, `earth` sphere may be fogged? fog density 0 at 100k. At 45k, density 0.000028*(1-smoothstep(0,100k,45k)). smoothstep(0.45) ~0.425? density .000016. At Earth distance maybe 100km, fog factor. Could pale. Fine.
Potential issue: At high, padGroup still casts shadows? Shadow map camera around origin. Fine.

Potential issue: Camera near rocket at high, but sky sphere follows camera. Good.
Potential issue: Star positions set group to camera each frame. Good.

Potential issue: Rocket body texture may be upside down? no.

Potential issue: Rocket body first stage 36.7m plus engine etc. Total 70. Good.

Potential issue: Rocket at pad with base y=padTop. Nozzles bottom at y=0 local, so exactly pad top. Good. Flame from y=-0.1 local goes into trench. Good.

Potential issue: Flame group scale y at high, but position y=-0.1. Good.

Potential issue: Point light at y=-10 local; at high, light 10m below. Good.

Potential issue: Smoke spawn at y 1.2-2.7, but pad top 2.4. Some smoke below pad? It spawns in trench, okay. It may be hidden by slabs? It is in trench x ±4, z ±. Good. As it rises, visible. Good.

Potential issue: Smoke particles at z ±8..33, x ±4, y 1.2. Some inside concrete slabs? Trench width x ±6, z any. z ±8 is outside trench along z? Wait trench along z from -35 to35, x width ±6. At z=8, still trench. Good. z up to33 within trench. Good. So smoke in trench, then rises out. It may be occluded by slabs until y>2.4. Fine.
Potential issue: Smoke velocity z outward along trench. Good.

Potential issue: Flame trench length 70 along z. Smoke exits at ends? Our smoke along trench at z ±8..33, not at ends. But it will rise from trench. Could spawn near ends z ±35 to roll out. Maybe better spawn at z = side*(28+random*10) near ends, velocity z side. Then roll out along ground. But camera at z=95 sees. Let's adjust spawn z = side*(25+random*12), x ±4, y=1.5. That is near trench ends. But trench ends at ±35. Smoke outside? At z=37 beyond pad? It can roll. Good. Use. Maybe initial z = side*(20+Math.random()*18), within. Fine. It will rise. Good.
Need maybe "roll sideways out of flame trench along ground then rise." Our smoke moves z outward, then buoyancy. Good.

Potential issue: Smoke opacity .45-.7. Good.

Potential issue: Smoke shader point size. At distance 100m, size 30*300/100=90px. Good. At distance 10m, 900px clamped 512. Big. Good. At distance 300m, 30px. Good. Billowing. Good.

Potential issue: Smoke color white. Good.

Potential issue: Flame bloom. Good.

Need maybe add `renderer.toneMappingExposure = 1.15`. Good.

Need maybe add `scene.fog = new THREE.FogExp2(0xcfdce8, 0.000028)`. Good.

Need maybe `oceanMat` color. Good.

Need maybe `sun` intensity 3.0. Good.

Need maybe `hemi` intensity .6. Good.

Need maybe `ambient`? no.

Need maybe `earth` material map with `earthTex` but no lighting? MeshStandard. Good.

Need maybe `earthTex` generated with random continents; could look odd at high. Fine.

Need maybe "curve of Earth" visible. Sphere radius. Good.

Need maybe at high, camera near rocket at 100km, Earth sphere radius 6371km. The horizon curvature visible? From 100km, horizon distance ~1130km. Sphere. Good. But camera FOV 50, looking at rocket, Earth below. The horizon may be visible. Good.

Need maybe "view of coast" at high: Earth texture generic, local coast hidden. But at 100km, coast not visible detail. Requirement "rocket, plume and view of coast, curve of Earth and then space are seen from near rocket all the way up." At high, coast not visible. But local surface hidden at 45k, so at 100k no coast. Could keep local surface visible longer? At 100k, local 30km land would be tiny and maybe not. But requirement maybe all the way. Hmm. We can make local surface visible until 80k? But flat plane 30km at 80k, from camera 87m, angular size 30km/80km=0.375 rad ~21°, could be visible. It would look like a flat patch, not curve. But coast visible. We can keep local surface visible until 60k, then Earth sphere. At 100k no coast. Maybe okay. Could create a local land patch on Earth sphere? Hard. Could keep local surface visible at high with opacity? The local plane would be a flat square. Not realistic. Better hide. Requirement maybe conceptual. Fine.

Need maybe "curve of Earth" at high. Good.

Need maybe "space" black. Good.

Need maybe "stars appear above 70km". Good.

Need maybe "contrail stays in sky". Our trail points fixed in world, visible from camera. At high, line behind. Good.

Need maybe "drifts slowly" group drift. Good.

Need maybe "trail array one per step" with speed 10, trail points every 0.16s sim. At high, spacing maybe hundreds m. Contrail line segments. Points size. Good.

Need maybe if step called by render with dt*10, push one. Good.

Need maybe at high speed 30, spacing large. Fine.

Need maybe `maxTrailVisual` 40000. If trail >40000, uses last. Fine.

Need maybe `trailGeom` with 40000 points. Good.

Need maybe `trailPoints` size 7, opacity .28. At high, white. Good.

Need maybe `trailLine` opacity .75. Good.

Need maybe `trailGroup` drift 3m. Fine.

Need maybe "no external assets" no fonts? We use Arial in canvas. That's a system font, not external. Fine. UI uses system fonts. Fine.

Need maybe "no network requests". None.

Need maybe "one complete TypeScript file". Yes.

Let's consider if `CanvasTexture` colorSpace property exists in types. Yes.

Need maybe `THREE.MeshPhysicalMaterial` clearcoat. Good.

Need maybe `ctx.fillStyle = \`rgba(${v},${v-3},${v-10},...)\`` where v is number maybe negative? v=110..180, v-10 positive. Good.

Need maybe `Math.random()` in loops. Good.

Need maybe `smoothstep` helper name might conflict with `THREE.MathUtils.smoothstep`? No.

Need maybe `formatTime` uses `m.toString().padStart`. Good.

Need maybe `updateSpeedButtons` toggles `active` class. CSS. Good.

Need maybe `speedOptions` array and `speedButtons` order. Good.

Need maybe `viewerSpeed` variable. Good.

Need maybe if user clicks 10, then t<10 uses 10. Requirement "unless viewer chose". Good.
Need maybe reset clears choice. Good.

Need maybe if user chooses 1 and t>=10, stays 1. Good.

Need maybe state speed returns current. Good.

Need maybe render loop uses current speed. Good.

Need maybe "speed is 1 for liftoff (t<10) and then 10". Our auto. Good.

Need maybe "reset clears viewer's choice" but does it reset paused? Not specified. We leave. Could maybe set `paused=false`? If reset while paused, maybe expected flight reset but paused? Hmm. The spec says reset(): time 0, rocket on pad, trail emptied. It doesn't mention paused. Leave. Good.

Need maybe `step` when paused? The API can be called manually even paused. Our step works. Good.

Need maybe "when true, render loop does not call step()". yes.

Need maybe "state().speed returns current value" if paused? same. Good.

Need maybe "acc net vertical acceleration" at t=0 after step. Good.

Need maybe "vel" if on pad 0. Good.

Need maybe "pitch never decreases". Good.

Need maybe "thrust zero after burn". Good.

Need maybe "mass falls linearly". Good.

Need maybe "thrust limited to 3*m*g0". Good.

Need maybe "T = 1.3*m0*g0". Good.

Need maybe "burn 200s". Good.

Need maybe "gravity g(h)". Good.

Need maybe "integrate fixed substep at most 0.02". Good.

Need maybe "rocket cannot go below pad". Good.

Need maybe "trail one per step". Good.

Need maybe "window.__rocket.trail same array object after reset". Good.

Need maybe "window.__rocket.paused". Good.

Need maybe "window.__rocket.reset". Good.

Need maybe "window.__rocket.step". Good.

Need maybe "window.__rocket.state". Good.

Need maybe "window.__rocket.trail". Good.

Need maybe "window.__rocket.paused". Good.

Need maybe "window.__scene" etc. Good.

Need maybe "After first frame is rendered, set __ready". Good.

Potential issue: `composer.render()` may render first frame before `updateHud`? We update. Fine.

Potential issue: `renderer.setAnimationLoop` first callback might be before `win.__rocket` set? We set before. Good.

Potential issue: `win.__ready` not set until after first render. Good.

Potential issue: `window as any` but `win.__ready` initially undefined. Good.

Potential issue: `document.body` may not exist if script in head? We append. Usually body. Fine.

Need maybe `onResize` after UI. Good.

Need maybe call `updateSpeedButtons()` initial. Good.

Need maybe call `updateHud` initial? Not needed, first frame.

Need maybe `renderer.setAnimationLoop` starts. Good.

Need maybe if composer not compatible? Fine.

Let's think about shadow camera and huge Earth. Directional light shadow camera only pad. Good.

Need maybe `earth` receives no shadow. Good.

Need maybe `sun` target. Good.

Need maybe `sun.shadow.camera.near = 1; far=9000;` Directional light position at (-2200,3000,1600), distance to origin ~4000. Near 1 far 9000. Good.
Need maybe shadow camera left/right ±220. Rocket at x0 y0. Tower 90. Good. Smoke no. Pad 90x70. Good.
Need maybe `sun.shadow.camera.top = 220; bottom=-220;` good.
Need maybe `sun.shadow.bias = -0.0002;` good.
Need maybe `sun.shadow.normalBias = 0.5;` good.

Need maybe `renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;` good.

Need maybe `hemi` ground color. Good.

Need maybe `scene.fog` affects ShaderMaterial? no. Sky. Good.

Need maybe `localSurface` ocean and land materials `receiveShadow=true`. Good.

Need maybe `ocean` plane 300000 with MeshPhysicalMaterial. Shadow receive. Good.

Need maybe `land` plane 30000. Good.

Need maybe `beach` plane. Good.

Need maybe `road` boxes. Good.

Need maybe `buildings`. Good.

Need maybe `bushes`. Good.

Need maybe `tower` and masts. Good.

Need maybe `pad` concrete. Good.

Need maybe `rocket` details. Good.

Need maybe `flame` and smoke. Good.

Need maybe `trail`. Good.

Need maybe `sky`, stars, earth. Good.

Need maybe `camera`. Good.

Need maybe `UI`. Good.

Now, let's write final code carefully. Need only code block. Ensure no markdown outside.

Let's draft code in final. Need be precise.

Potential TS issue: `const corners: [number, number][] = [[-1,-1],...]` and `for (const c of corners) { const cx = c[0]; const cz = c[1]; }`. Good.

Potential TS issue: `new THREE.Mesh(geo, mat)` where mat type `THREE.Material`. Good.
Potential TS issue: `addBeam` returns `THREE.Mesh` but not used. Fine.
Potential TS issue: `mesh.quaternion.setFromUnitVectors` expects normalized vectors. We normalize dir. Good.
Potential TS issue: `new THREE.Vector3().subVectors(b,a)` good.
Potential TS issue: `mesh.position.copy(a).add(b).multiplyScalar(0.5);` good.

Potential TS issue: `const bodyTex = makeCanvasTexture(1024,1024,(ctx,w,h)=>{ ... ctx.fillText(...) ...})` good.

Potential TS issue: `ctx.ellipse` exists. Good.

Potential TS issue: `const earthTex = makeCanvasTexture(1024,512,(ctx,w,h)=>{ ... })` good.

Potential TS issue: `new THREE.MeshPhysicalMaterial({ clearcoat: 0.5 })` good.

Potential TS issue: `const bushes = new THREE.InstancedMesh(bushGeo, bushMat, bushCount);` good.
Potential TS issue: `while (bi < bushCount) { ... }` with `bi++`. Good.
Potential TS issue: `bushes.setMatrixAt(bi, dummy.matrix);` good.

Potential TS issue: `addBuilding` function uses `localSurface`. Good.

Potential TS issue: `const tower = new THREE.Group(); tower.position.set(-16,0,0); padGroup.add(tower);` good.
Potential TS issue: `for (const c of corners) { addBeam(tower, new THREE.Vector3(...), new THREE.Vector3(...), 0.28, steelMat); }` good.
Potential TS issue: `const levels = 10;` and loop. Good.
Potential TS issue: `const y0 = l * (towerH / levels);` etc. Good.
Potential TS issue: `const r0 = baseR + (topR - baseR) * (y0 / towerH);` good.
Potential TS issue: `for (let i=0; i<corners.length; i++) { const c=corners[i]; const n=corners[(i+1)%corners.length]; ... }` good.
Potential TS issue: `addBeam(tower, new THREE.Vector3(c[0]*r1, y1, c[1]*r1), ...` good.
Potential TS issue: `addBeam(tower, new THREE.Vector3(c[0]*r0, y0, c[1]*r0), new THREE.Vector3(n[0]*r1, y1, n[1]*r1), 0.1, steelMat);` good.
Potential TS issue: top platform? no.

Potential TS issue: `addLightningMast` uses `h=120`, `base=4.5`, `top=1.0`, corners. Good.
Potential TS issue: `const spike = new THREE.Mesh(new THREE.CylinderGeometry(0.04,0.12,12,6), darkSteelMat); spike.position.y = h+6; g.add(spike); spike.castShadow = true;` good.
Potential TS issue: `addLightningMast(55,-35);` etc. Good.

Potential TS issue: `addCylinder` function uses `segments` default. Good.
Potential TS issue: `const body = addCylinder(...);` unused? We don't need. Just call. Good.
Potential TS issue: `addCylinder(rocketGroup, 1.85, 36.7, 23.15, bodyMat, 32);` good.
Potential TS issue: `const nozzleGeo = new THREE.CylinderGeometry(0.28,0.52,1.2,12,1,true);` good.
Potential TS issue: `for (let i=0;i<8;i++){ ... }` good.
Potential TS issue: `const centerNozzle = new THREE.Mesh(nozzleGeo, nozzleMat); centerNozzle.position.y=0.6; centerNozzle.castShadow=true; rocketGroup.add(centerNozzle);` good.

Potential TS issue: `const nosePoints: THREE.Vector2[] = [];` good.
Potential TS issue: `new THREE.LatheGeometry(nosePoints, 32)` good.
Potential TS issue: `nose.position.y=60;` good.

Potential TS issue: `const raceway = new THREE.Mesh(new THREE.BoxGeometry(0.12,40,0.12), darkSteelMat);` good.
Potential TS issue: `for (let i=0;i<4;i++){ const angle=i*Math.PI/2; const fin = new THREE.Mesh(new THREE.BoxGeometry(0.12,1.1,2.0), darkSteelMat); fin.position.set(Math.cos(angle)*2.0,39.0,Math.sin(angle)*2.0); fin.rotation.y=-angle; fin.castShadow=true; rocketGroup.add(fin); }` good.

Potential TS issue: `flameGroup.position.y = -0.1;` good.
Potential TS issue: `function addFlameCone(...): void { const geo = new THREE.ConeGeometry(radius,height,segments,1,true); geo.rotateZ(Math.PI); ... }` good.
Potential TS issue: `flameMats.push(mat); flameBase.push(opacity);` good.
Potential TS issue: `const diamondMat = new THREE.MeshBasicMaterial({...});` good.
Potential TS issue: `const diamonds: THREE.Mesh[] = [];` good.

Potential TS issue: `const flameLight = new THREE.PointLight(0xffb066, 9000, 600, 2);` constructor args intensity, distance, decay. Good.

Potential TS issue: `interface SmokeParticle` fields. Good.
Potential TS issue: `const smokeParticles: SmokeParticle[] = [];` good.
Potential TS issue: `for (let i=0;i<maxSmoke;i++){ smokeParticles.push({ active:false, x:0, y:0, z:0, vx:0, vy:0, vz:0, age:0, life:1, size0:1, size1:1, opacity:0 }); }` good.
Potential TS issue: `const smokeGeom = new THREE.BufferGeometry();` good.
Potential TS issue: `smokeGeom.setAttribute('position', smokePosAttr);` good.
Potential TS issue: `smokeGeom.setAttribute('aSize', smokeSizeAttr);` etc. Good.
Potential TS issue: `smokeGeom.setDrawRange(0, maxSmoke);` good.
Potential TS issue: `const smoke = new THREE.Points(smokeGeom, smokeMat);` good.
Potential TS issue: `smoke.frustumCulled = false; scene.add(smoke);` good.
Potential TS issue: `let smokeEmitAcc = 0; let smokeSpawnIndex = 0;` good.

Potential TS issue: `function spawnSmoke(): void { const p = smokeParticles[smokeSpawnIndex]; smokeSpawnIndex = (smokeSpawnIndex + 1) % maxSmoke; ... }` good.
Potential TS issue: `p.size0 = 3.0 + Math.random() * 6.0;` good.
Potential TS issue: `p.opacity = 0.45 + Math.random() * 0.25;` good.

Potential TS issue: `function updateSmoke(dt: number): void { ... }` good.
Potential TS issue: `if (sim.t < 30 && sim.alt < 400) { smokeEmitAcc += dt * 90; let guard=0; while (smokeEmitAcc >= 1 && guard < 50) { spawnSmoke(); smokeEmitAcc -= 1; guard += 1; } } else { smokeEmitAcc = 0; }` good.
Potential TS issue: `const fadeIn = smoothstep(0.0, 0.08, u);` good.
Potential TS issue: `smokeOpacities[i] = fadeIn * fadeOut * p.opacity;` good.
Potential TS issue: `smokePosAttr.needsUpdate = true; smokeSizeAttr.needsUpdate = true; smokeOpacityAttr.needsUpdate = true;` good.

Potential TS issue: `const trailGroup = new THREE.Group(); scene.add(trailGroup);` good.
Potential TS issue: `const trailLine = new THREE.Line(trailGeom, new THREE.LineBasicMaterial({...}));` good.
Potential TS issue: `trailLine.frustumCulled = false; trailGroup.add(trailLine);` good.
Potential TS issue: `const trailPoints = new THREE.Points(trailGeom, new THREE.PointsMaterial({...}));` good.
Potential TS issue: `trailPoints.frustumCulled = false; trailGroup.add(trailPoints);` good.
Potential TS issue: `function updateTrailVisual(elapsed: number): void { const count = Math.min(trail.length, maxTrailVisual); if (count > 0) { const start = trail.length - count; for (...) { const p = trail[start+i]; trailPositions[i*3] = p.x; ... } } trailPosAttr.needsUpdate = true; trailGeom.setDrawRange(0,count); trailGroup.position.x = Math.sin(elapsed*0.03)*3.0; trailGroup.position.z = Math.cos(elapsed*0.02)*2.0; }` good. Need if trail length > max, start. Good.

Potential TS issue: `const skyUniforms = { uAltitude: { value: 0 }, uSunDir: { value: new THREE.Vector3(-0.45,0.65,0.35).normalize() } };` good.
Potential TS issue: `const skyMat = new THREE.ShaderMaterial({ uniforms: skyUniforms, vertexShader: `...`, fragmentShader: `...`, side: THREE.BackSide, depthWrite: false, depthTest: false });` good.
Potential TS issue: `const sky = new THREE.Mesh(new THREE.SphereGeometry(1000000, 64, 32), skyMat); sky.frustumCulled=false; sky.renderOrder=-1000; scene.add(sky);` good.
Potential TS issue: `const starCount = 2200;` etc.
Potential TS issue: `const c = new THREE.Color().setHSL(0.55 + Math.random()*0.1, 0.15 + Math.random()*0.3, 0.7 + Math.random()*0.3);` good.
Potential TS issue: `starColors[i*3] = c.r;` good.
Potential TS issue: `const starMat = new THREE.PointsMaterial({ size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0, vertexColors: true, depthWrite: false, depthTest: true });` good.
Potential TS issue: `const stars = new THREE.Points(starGeom, starMat); stars.frustumCulled = false; scene.add(stars);` good.

Potential TS issue: `const earthMat = new THREE.MeshStandardMaterial({ map: earthTex, roughness: 1.0, metalness: 0.0 });` good.
Potential TS issue: `const earth = new THREE.Mesh(new THREE.SphereGeometry(earthRadius, 96, 64), earthMat); earth.position.set(0,-earthRadius,0); earth.frustumCulled=false; scene.add(earth);` good.

Potential TS issue: UI style string with backticks. Need no `${` inside CSS? CSS uses `#` no. Fine. Use `×` in button text. Fine.
Potential TS issue: `const speedOptions = [1,10,30];` inferred number[]. Good.
Potential TS issue: `const speedButtons: HTMLButtonElement[] = [];` good.
Potential TS issue: `for (let i=0;i<speedOptions.length;i++){ const s = speedOptions[i]; const b = document.createElement('button'); b.textContent = `${s}×`; b.addEventListener('click', () => { viewerSpeed = s; updateSpeedButtons(); }); ... }` good.
Potential TS issue: `updateSpeedButtons` function uses `speedOptions[i] === cur`. good.
Potential TS issue: `window.addEventListener('keydown', (e: KeyboardEvent) => { ... });` good.

Potential TS issue: `const rocketApi = { reset(): void { ... }, step(dt: number): void { advanceSim(dt); }, state(): FlightState { return getState(); }, trail, paused: false };` good.
Potential TS issue: `win.__rocket = rocketApi;` good.

Potential TS issue: `function onResize(): void { ... }` uses `smokeMat.uniforms.uPixelRatio.value = pixelRatio;` good.
Potential TS issue: `window.addEventListener('resize', onResize);` good.

Potential TS issue: `const clock = new THREE.Clock(); let elapsed = 0; let firstFrame = true; renderer.setAnimationLoop(() => { ... });` good.
Potential TS issue: `const dt = Math.min(clock.getDelta(), 1/30);` good.
Potential TS issue: `elapsed += dt;` good.
Potential TS issue: `if (!rocketApi.paused) { const s = currentSpeed(); rocketApi.step(dt * s); }` good.
Potential TS issue: `const state = rocketApi.state();` good.
Potential TS issue: `updateRocketVisual(elapsed); updateSmoke(dt); updateTrailVisual(elapsed); updateCamera(dt); updateSky(); updateHud(state); updateSpeedButtons(); composer.render();` good.
Potential TS issue: `if (firstFrame) { win.__ready = true; firstFrame = false; }` good.

Need maybe `win.__scene = scene` etc before loop. Good.

Need maybe `renderer.setAnimationLoop` after all. Good.

Need maybe `updateSpeedButtons()` before loop. Good.

Need maybe `onResize()` initial? We set renderer. Could call `onResize()` after adding listener? But `onResize` references `smokeMat` and composer. We can call after smokeMat and composer created. We can just set initial sizes earlier. Need uPixelRatio set in smokeMat. Good. No need.

Need maybe `composer.setPixelRatio` initial? We can call after creation. But if not, composer uses renderer pixel ratio? EffectComposer constructor calls setSize with renderer size and pixel ratio? In three, `EffectComposer` constructor sets `_pixelRatio = renderer.getPixelRatio()` and `_width = size.width`. So okay. But call `composer.setPixelRatio(renderer.getPixelRatio())`? Not necessary. Could. We'll do after creation maybe. Need if `setPixelRatio` exists. Fine.

Need maybe `renderer.setPixelRatio` before `composer`. We set at top. Good.

Need maybe `renderer.setSize` before composer. Good.

Need maybe `window.devicePixelRatio` could be undefined? Browser. Good.

Need maybe `THREE.MathUtils.smoothstep` not used. Good.

Need maybe `smoothstep` helper uses min/max; if min==max? no.

Need maybe `updateSky` `localSurface.visible = sim.alt < 45000;` At high, local hidden. But `localSurface` includes bushes with material transparent? no. Good.

Need maybe `fog.density = 0.000028 * (1.0 - smoothstep(0.0, 100000.0, sim.alt));` At alt 0, 0.000028. At 100k 0. Good.

Need maybe `starMat.opacity = 0.95 * smoothstep(70000.0, 100000.0, sim.alt);` At 70k 0. At 100k .95. Good.

Need maybe `skyUniforms.uAltitude.value = sim.alt;` Good.

Need maybe `sky.position.copy(camera.position); stars.position.copy(camera.position);` Good.

Need maybe `localSurface.visible` but `earth` always. Good.

Need maybe `scene.fog` density update. Good.

Need maybe `updateRocketVisual` `flameGroup.scale.set(plumeWidth, plumeLen, plumeWidth);` At high. Good.
Need maybe `flameMats[i].opacity = flameBase[i] * flicker;` Good.
Need maybe `flameLight.intensity = 9000.0 * flicker * (1.0 - Math.min(0.85, sim.alt / 180000.0));` At high 0.15*9000=1350. Good.
Need maybe `diamonds` scale. Good.

Need maybe `updateCamera` `const axis = new THREE.Vector3(Math.sin(sim.pitch), Math.cos(sim.pitch), 0);` At pitch 0, axis up. Good. `rocketCenter = rocketBase.clone().addScaledVector(axis, 35.0);` Good.
Need maybe `desiredPos = rocketBase.clone().add(chaseOffset);` Good.
Need maybe `camera.position.lerp(desiredPos, posAlpha);` Good.
Need maybe if sim.alt>=88 and distance>115 copy. Good.
Need maybe `camLook.lerp(rocketCenter, lookAlpha);` Good.
Need maybe if sim.alt>=88 and camLook.distanceTo(rocketCenter)>150 copy. Good.
Need maybe `camera.lookAt(camLook);` Good.

Need maybe `updateHud` uses `state.speed`. Good.

Need maybe `reset` sets `sim.acc = computeAcc();` But computeAcc uses `sim.t=0`, `sim.alt=0`, `sim.pitch` not used? computeAcc uses pitchAt(sim.t) not sim.pitch. Good. Set sim.pitch=0. Good.

Need maybe `reset` `clearSmoke()` uses smoke arrays. Good.
Need maybe `reset` `smokeEmitAcc=0; smokeSpawnIndex=0;` good.
Need maybe `reset` `camera.position.copy(initialCamPos); camLook.copy(initialCamLook); camera.lookAt(camLook);` good.
Need maybe `reset` `updateSpeedButtons();` good.

Need maybe `reset` `trail.length=0;` good.

Need maybe `step` `advanceSim(dt);` good.

Need maybe `getState` uses `sim.pitch` which updated in advance. Initial sim.pitch=0. Good.

Need maybe `sim.pitch` after step. Good.

Need maybe `computeAcc` after reset uses pitchAt(0)=0. Good.

Need maybe `thrustAt` at t=0. Good.

Need maybe `massAt` at t=0. Good.

Need maybe `gravityAt` at 0. Good.

Need maybe `advanceSim` if dt >0. Good.
Need maybe `while (remaining > 1e-12)` and `const h = Math.min(0.02, remaining);` If remaining is 1e-11, h=1e-11, then remaining=0. Good. If dt is 1e-13, no. Fine.
Need maybe `sim.t += h;` after alt. Good.
Need maybe `remaining -= h;` good.
Need maybe `if (sim.alt < 0) { sim.alt = 0; if (sim.vy < 0) sim.vy = 0; }` good.
Need maybe if sim.alt=0 and vy<0, set. Good.
Need maybe `trail.push({ x: sim.x, y: padTop + sim.alt, z: sim.z });` good.

Need maybe `advanceSim` if `dt` is `Infinity` causes infinite. Could add `if (!Number.isFinite(dt) || dt <= 0) return;`. Do. Good.

Need maybe `state()` after reset speed. Good.

Need maybe `paused` property. Good.

Need maybe `win.__rocket` set. Good.

Potential issue: `const rocketApi = { ... }` type of `trail` is `{x,y,z}[]`. Good.
Potential issue: `win.__rocket = rocketApi;` good.

Need maybe `window.__ready` after first frame. Good.

Need maybe `renderer.setAnimationLoop` callback uses `rocketApi` defined. Good.

Need maybe `composer.render()` may not render if composer not sized? We set size. Good.

Need maybe `renderer.setSize` initial with window. Good.

Need maybe `camera.aspect` initial. Good.

Need maybe `renderer.domElement` appended. Good.

Need maybe `document.body` has CSS. Good.

Need maybe UI overlay. Good.

Let's consider whether `OutputPass` plus renderer tone mapping double tone maps? In three, `RenderPass` renders to render target with renderer's tone mapping? Actually WebGLRenderer applies tone mapping in material shaders when rendering to screen or render target? It might apply tone mapping only if `renderTarget === null`? Hmm. In postprocessing, `OutputPass` handles tone mapping and color space, and `renderer.toneMapping` is used by materials? There is known setup: with EffectComposer, set renderer.toneMapping = ACESFilmic, then OutputPass applies. It works. Good.

Need maybe `UnrealBloomPass` threshold with tone mapping? fine.

Need maybe `renderer.outputColorSpace` with OutputPass. Good.

Need maybe `smokeMat` shader not tone mapped? ShaderMaterial output goes through composer and OutputPass. Good.

Need maybe `skyMat` shader not tone mapped? OutputPass. Good.

Need maybe `flame` additive bright. Bloom. Good.

Need maybe `flame` materials `toneMapped` default true? MeshBasicMaterial toneMapped true. With bloom. Fine.

Need maybe `smoke` ShaderMaterial no tone mapping but OutputPass. Fine.

Need maybe `sky` shader values >1? no. Good.

Need maybe `star` PointsMaterial. Good.

Need maybe `earth` PBR. Good.

Need maybe `localSurface` hide at 45k. Good.

Need maybe "curve of Earth" with Earth sphere but local surface hidden. Good.

Potential issue: At high, Earth sphere radius 6.371e6, but camera near rocket at x maybe 20km, y100km. The sphere surface near launch is at y~0. The camera is 100km above. The Earth sphere horizon. Good.
Potential issue: The Earth sphere is huge and with 96x64 segments, at high altitude the sphere may be faceted? 96 segments around, 64 vertical. At 100km, visible curvature, facets maybe. Could increase to 128x64. Fine. Use 128,64. Good.
Potential issue: `earthTex` on huge sphere. Good.

Need maybe `sky` sphere radius 1e6, stars 9e5. Good.

Potential issue: Camera far 5e6, near 0.1. Depth precision. At high, rocket 70m at 87m, near 0.1, far 5e6. Depth precision at 100m okay? 24-bit depth, near 0.1, far 5e6, ratio 5e7, precision at 100m ~? Could z-fight. But rocket geometry separated. Might be okay. Could use `logarithmicDepthBuffer: true` in renderer? That can cause issues with custom shaders? Not. Could set. But not necessary. Near 0.1, far 5e6, at 100m precision maybe 0.01m? Fine.
Potential issue: Sky sphere radius 1e6 with depthTest false. Good.

Need maybe `renderer.setPixelRatio` max 2. Good.

Need maybe `onResize` `composer.setPixelRatio(pixelRatio)` before `composer.setSize`. Good.

Need maybe `smokeMat.uniforms.uPixelRatio.value = pixelRatio;` Good.

Need maybe `smokeMat` defined before onResize. Yes.

Need maybe `onResize` add listener after. Good.

Need maybe initial `composer.setPixelRatio` not called. Could call after creation:
```
composer.setPixelRatio(renderer.getPixelRatio());
composer.setSize(window.innerWidth, window.innerHeight);
```
But composer constructor already. Could call. Need if `EffectComposer.setPixelRatio` exists. Use. Good.

Need maybe `renderer.setSize` after append. Good.

Let's write final code. Need ensure no syntax errors.

One concern: In CSS string, use backticks. Contains `#` no issue. Contains `×`? In CSS no. Good.

One concern: `ctx.fillStyle = \`rgba(${v},${v - 3},${v - 10},${0.04 + Math.random() * 0.12})\`;` v integer. Good.

One concern: `ctx.ellipse` with negative radii? Use positive. Good.

One concern: `const corners: [number, number][] = ...` and `for (const c of corners)`; `const n = corners[(i+1)%corners.length];` If `noUncheckedIndexedAccess` off, n tuple. Good.
If noUnchecked on, n possibly undefined. Not. But could use `const n = corners[(i+1)%corners.length]!;` to be safe. Use non-null assertion? TS strict allows. Could. But not necessary. Maybe add `!` to avoid if. But if noUncheckedIndexedAccess not enabled, `!` okay. Use `const n = corners[(i + 1) % corners.length];` fine. For `speedOptions[i]`, if noUnchecked, possibly undefined. Could add `const s = speedOptions[i]!;`? Non-null assertion on number array index. Use `const s = speedOptions[i]!;` to be safe. But `!` on array element allowed. Good.
For `corners[i]`, use `const c = corners[i]!;` maybe. But no. We can use for-of for main, but need next. Use `const c = corners[i]!; const n = corners[(i+1)%corners.length]!;`. Good.
For `smokeParticles[smokeSpawnIndex]` with noUnchecked maybe `SmokeParticle | undefined`. Use `const p = smokeParticles[smokeSpawnIndex]!;`. Good.
For `trail[start+i]` maybe. Use `const p = trail[start+i]!;`. Good.
For `flameBase[i]` maybe number. no. Could. Use.
For `speedOptions[i]` use `!`.
For `speedButtons[i]` maybe. no. Use.
For `corners` arrays. Good.
This makes strict with noUnchecked safe.

Need maybe `const c = new THREE.Color().setHSL(...)` returns Color. Good.

Need maybe `THREE.MathUtils.lerp` returns number. Good.

Need maybe `localSurface.visible` set. Good.

Need maybe `rocketApi` type inference `paused: false` becomes boolean? In object literal, property `paused: false` type boolean? It might infer boolean (widened). Good. If it infers false literal? For mutable object, property type boolean? Actually `paused: false` in object literal infers boolean (widened) unless const assertion. Good. We mutate? no, but render checks. Fine. If it inferred false, assignment not. We don't assign. But user can set. Not relevant. Could annotate `paused: false as boolean`. Not needed.

Need maybe `win.__rocket.paused` set by user. Fine.

Need maybe `window.__rocket` object has paused property. Good.

Need maybe `reset` uses `updateSpeedButtons` defined. Good.

Need maybe `clearSmoke` uses `smokeOpacityAttr` defined. Good.

Need maybe `smokeOpacityAttr` const defined. Good.

Need maybe `smokeMat` uses `softTex` defined. Good.

Need maybe `softTex` defined before smoke. Good.

Need maybe `trailPoints` uses `softTex`. Good.

Need maybe `skyMat` uses `skyUniforms`. Good.

Need maybe `earthTex` defined. Good.

Need maybe `earth` variable unused? added. Good.

Need maybe `hemi` variable unused? added. Good.

Need maybe `sun` variable unused? added. Good.

Need maybe `tower` etc. Good.

Need maybe `const land` etc. Good.

Need maybe `const beach` added. Good.

Need maybe `const road1`, `road2`. Good.

Need maybe `addBuilding` calls. Good.

Need maybe `const bushes` etc. Good.

Need maybe `const ocean` etc. Good.

Need maybe `const trenchFloor` etc. Good.

Need maybe `const wallL`, `wallR`. Good.

Need maybe `const deflector`? Not.

Need maybe `const tower` etc. Good.

Need maybe `const masts` no.

Need maybe `const rocketGroup` etc. Good.

Need maybe `const body`? no.

Need maybe `const flameGroup` etc. Good.

Need maybe `const smoke` etc. Good.

Need maybe `const trailGroup` etc. Good.

Need maybe `const sky` etc. Good.

Need maybe `const stars` etc. Good.

Need maybe `const earth` etc. Good.

Need maybe `const hud` etc. Good.

Need maybe `const missionEl` etc. Good.

Need maybe `const speedBar` etc. Good.

Need maybe `const speedButtons`. Good.

Need maybe `const speedOptions`. Good.

Need maybe `let viewerSpeed` defined early. Good.

Need maybe `const sim` defined early. Good.

Need maybe `const trail` defined early. Good.

Need maybe `let smokeEmitAcc` defined later but used by reset. Reset defined after. Good.

Need maybe `function clearSmoke` defined after smoke attrs. Good.

Need maybe `function updateSpeedButtons` defined after speedButtons. Good.

Need maybe `function getState` defined early. Good.

Need maybe `function currentSpeed` early. Good.

Need maybe `function computeAcc` early. Good.

Need maybe `sim.acc = computeAcc()` after computeAcc. Good.

Need maybe `function advanceSim` early. Good.

Need maybe `function updateRocketVisual` later. Good.

Need maybe `function updateSmoke` later. Good.

Need maybe `function updateTrailVisual` later. Good.

Need maybe `function updateCamera` later. Good.

Need maybe `function updateSky` later. Good.

Need maybe `function updateHud` later. Good.

Need maybe `function onResize` later. Good.

Need maybe `const rocketApi` later. Good.

Need maybe `win.__...` later. Good.

Need maybe `renderer.setAnimationLoop` last. Good.

Let's write final. Ensure code block only.

Double-check CSS: `button.active { background: #f0c060; color:#1a1205; border-color:#f0c060; }` etc. Good.

Need maybe HUD background translucent. Good.

Need maybe `pointer-events: none` on hud, buttons auto. Good.

Need maybe `#hud` font. Good.

Need maybe `body` background black. Good.

Need maybe `canvas` display block. Good.

Need maybe `html, body { height:100%; }` and `#hud`. Good.

Need maybe no `overflow:hidden` on hud. Fine.

Need maybe `button` cursor. Good.

Need maybe `speed-buttons button` padding. Good.

Need maybe `.title`. Good.

Need maybe `.data`. Good.

Now, final code. Ensure no accidental syntax errors.

Let's compose carefully.

One thing: `const corners: [number, number][] = ...` and in tower loop `for (const c of corners) { const cx = c[0]; const cz = c[1]; }` no issue. In level loop `for (let i=0;i<corners.length;i++) { const c = corners[i]!; const n = corners[(i+1)%corners.length]!; ... }`. Good.

In `addLightningMast`, similar.

In `addBeam`, `dir.clone().normalize()` if len 0? no.

In `addBuilding`, `const b = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), buildingMat);` good.

In `bodyTex` draw, use `ctx.textAlign = 'left';` good.

In `earthTex` draw, random ellipses. Good.

In `softTex`, radial gradient. Good.

In `makeCanvasTexture`, `ctx` type. Good.

Need maybe `const ctx = canvas.getContext('2d'); if (!ctx) throw new Error(...);` good.

Need maybe `renderer.capabilities.getMaxAnisotropy()` before canvas? renderer created. good.

Need maybe `THREE.SRGBColorSpace` for softTex? We set. For alpha, okay.

Need maybe `oceanMat` `clearcoatRoughness`. good.

Need maybe `MeshPhysicalMaterial` property `clearcoat`. good.

Need maybe `MeshStandardMaterial` `map`. good.

Need maybe `PointsMaterial` `sizeAttenuation`. good.

Need maybe `ShaderMaterial` `uniforms` inferred with `uMap` etc. good.

Need maybe `smokeMat.uniforms.uPixelRatio.value` any. good.

Need maybe `starMat.opacity` number. good.

Need maybe `skyUniforms.uAltitude.value` number. good.

Need maybe `flameMats[i]!.opacity` if noUnchecked. Use `flameMats[i]!.opacity = flameBase[i]! * flicker;`. Good.
Need `flameBase[i]!`. Good.
Need `diamonds[i]!`. Good.

Need maybe `speedOptions[i]!`. Good.

Need maybe `trail[start + i]!`. Good.

Need maybe `smokeParticles[i]!` in update loop. Use `const p = smokeParticles[i]!;`. Good.

Need maybe `smokeParticles[smokeSpawnIndex]!`. Good.

Need maybe `localSurface` etc.

Need maybe `updateSky` uses `starMat.opacity = 0.95 * smoothstep(...)`. good.

Need maybe `fog.density` property. good.

Need maybe `localSurface.visible`. good.

Need maybe `updateHud` uses `state.speed` number. good.

Need maybe `formatTime` uses `s.toFixed(1).padStart(4,'0')`. good.

Need maybe `missionEl.innerHTML = ...` with `<br>`. good.

Need maybe `updateSpeedButtons` uses `speedButtons[i]!`. good.

Need maybe `speedButtons[i]!.classList.toggle`. good.

Need maybe `speedOptions[i]! === cur`. good.

Need maybe `rocketApi` paused. good.

Need maybe `onResize` uses `smokeMat.uniforms.uPixelRatio.value = pixelRatio;`. good.

Need maybe `composer.setPixelRatio(pixelRatio);` If EffectComposer has method. yes.

Need maybe `composer.setSize(window.innerWidth, window.innerHeight);`. good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);`. good.

Need maybe `camera.aspect`. good.

Need maybe initial `composer.setPixelRatio(renderer.getPixelRatio());`? We can include after composer creation:
```
composer.setPixelRatio(renderer.getPixelRatio());
composer.setSize(window.innerWidth, window.innerHeight);
```
Need if `composer.setPixelRatio` exists. yes.

Need maybe `renderer.setPixelRatio` before composer. yes.

Need maybe `renderer.setSize` before composer. yes.

Need maybe `const composer = new EffectComposer(renderer);` then add passes. Then set pixel ratio? It can be after. Good.

Need maybe `bloomPass` variable used? We add. `bloomPass.strength` maybe. We can set. Use:
```
const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.95, 0.55, 0.75);
composer.addPass(bloomPass);
```
Good.

Need maybe `composer.addPass(new OutputPass());`. good.

Need maybe `scene.add(sky)` before stars? order not matter. Good.

Need maybe `sky.renderOrder = -1000`. good.

Need maybe `stars.renderOrder = 1`. good.

Need maybe `smoke.renderOrder = 1`? transparent. Could. Not necessary.

Need maybe `trailGroup` render order? no.

Need maybe `flame` render order? no.

Need maybe `localSurface` and `earth`. Good.

Need maybe `padGroup` after local. Good.

Need maybe `scene.add(padGroup)`. Good.

Need maybe `scene.add(rocketGroup)`. Good.

Need maybe `scene.add(smoke)`. Good.

Need maybe `scene.add(trailGroup)`. Good.

Need maybe `scene.add(sky)`. Good.

Need maybe `scene.add(stars)`. Good.

Need maybe `scene.add(earth)`. Good.

Need maybe `scene.add(sun)` and target. Good.

Need maybe `scene.add(hemi)`. Good.

Need maybe `scene.fog`. Good.

Need maybe `scene.background`? no.

Need maybe `camera` not added to scene. Fine.

Need maybe `renderer` append. Good.

Need maybe `document.body` append UI. Good.

Need maybe `onResize` after. Good.

Need maybe `updateSpeedButtons` before loop. Good.

Need maybe `rocketApi` set. Good.

Need maybe `win.__scene` etc. Good.

Need maybe `win.__ready` false? Could set `win.__ready = false;` before loop. Not necessary. But maybe. Add? Requirement after first frame true. If set false initial, good. `win.__ready = false;` before. Fine.

Need maybe `renderer.setAnimationLoop`. Good.

Potential issue: If `composer.render()` throws because OutputPass? no.

Need maybe `THREE.Clock` autoStart. good.

Need maybe `elapsed` used. good.

Need maybe `updateSmoke` uses `sim.t` and `sim.alt` even when paused. fine.

Need maybe `updateTrailVisual` uses `trailGroup` drift. good.

Need maybe `updateCamera` uses `sim.alt`. good.

Need maybe `updateSky` uses `sim.alt`. good.

Need maybe `updateHud` uses state. good.

Need maybe `updateSpeedButtons` each frame. good.

Need maybe `rocketApi.state()` after step. good.

Need maybe `currentSpeed()` before step. good.

Need maybe if user changes speed via key, next frame uses. good.

Need maybe if reset called from console, update speed buttons. good.

Need maybe `reset` uses `clearSmoke` and `updateSpeedButtons`. good.

Need maybe `reset` sets camera. good.

Need maybe `reset` doesn't reset `elapsed` but okay. good.

Need maybe `reset` doesn't reset `smokeEmitAcc`? It does. good.

Need maybe `reset` doesn't reset `trailGroup` positions? update next. good.

Need maybe `reset` doesn't reset `rocketGroup` rotation? update next. good.

Need maybe `reset` doesn't reset flame? update next. good.

Need maybe `reset` doesn't reset `paused`. not specified. good.

Need maybe `reset` doesn't reset `viewerSpeed`? It does. good.

Need maybe `state().speed` after reset 1. good.

Need maybe `state().vel` after reset 0. good.

Need maybe `state().acc` after reset positive. good.

Need maybe `trail` same array. good.

Need maybe `window.__rocket.trail` points. good.

Need maybe `window.__rocket.trail` can be mutated. good.

Need maybe `step` pushes one point per call. good.

Need maybe `step` with dt=0 returns no point. fine.

Need maybe `step` with huge dt. good.

Need maybe `advanceSim` uses `sim.acc = computeAcc()` after. good.

Need maybe `computeAcc` uses `pitchAt(sim.t)` not sim.pitch. good.

Need maybe `sim.pitch` set after step. good.

Need maybe `state.pitch` uses sim.pitch. good.

Need maybe `sim.pitch` after reset 0. good.

Need maybe `pitchAt` never decreases. good.

Need maybe `massAt` linear. good.

Need maybe `thrustAt` zero after burn. good.

Need maybe `thrustAt` limited. good.

Need maybe `gravityAt` with h. good.

Need maybe `advanceSim` uses `altMid` for g. good.

Need maybe `advanceSim` uses `tMid` for thrust. good.

Need maybe `advanceSim` uses semi-implicit. good.

Need maybe `sim.alt` cannot below 0. good.

Need maybe `sim.vy` if below. good.

Need maybe `sim.x` can continue. fine.

Need maybe `sim.z` always 0. good.

Need maybe `trail.y = padTop + alt`. good.

Need maybe `state.alt` is above pad. good.

Need maybe overlay altitude km. good.

Need maybe "T+ time" format. good.

Need maybe "velocity" total. good.

Need maybe "speed" current. good.

Need maybe "mission data". good.

Need maybe "three buttons". good.

Need maybe "keys 1,2,3". good.

Need maybe "paused" no UI. okay.

Need maybe "renderer setAnimationLoop". good.

Need maybe "delta/elapsed". good.

Need maybe "first frame ready". good.

Need maybe "resize". good.

Need maybe "expose". good.

I think ready.

Let's produce final code. Ensure no extra text.