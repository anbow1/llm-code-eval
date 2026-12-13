We need produce single complete TS file. Need be rigorous compile strict. Need implement massive scene. Need no external assets. Need use addons Sky, EffectComposer, RenderPass, UnrealBloomPass maybe OutputPass. Need import. Need expose __rocket etc. Need ensure tsc strict no errors. Need design manageable.

We need write one file. Need not use any other html. Import three and addons.

Need fulfill physics. Need simulate rocket. Need model. Need render scene. Need optimize.

Let's plan architecture.

Constants:
g0=9.81, R=6371000, m0=550000, dry=220000.
state variables t, h, vVertical, xHorizontal maybe, horizontal speed. Need pitch. Need rocket trajectory world coordinates: origin at pad perhaps x=0, z=0, y altitude. Rocket ascends with pitch angle from vertical. Thrust vector horizontal component x = T sin(pitch), vertical = T cos(pitch). Gravity vertical. Rocket moves x as altitude. Need coast. "cannot go below pad". Need state returns vel maybe magnitude? Spec {t, alt, vel, acc, pitch, speed}. likely vel speed? It says velocity. Could return vertical? Better magnitude maybe. Show overlay altitude km velocity. We'll return vel = speed? Ambiguous. They expect rocket state. Could define vel as vertical velocity? "velocity" often scalar speed. But physics vertical/horiz acc. Maybe return `vel: speed`? Need state accessible. Could include vertical? But strict shape may not matter. We can include `vel` as speed magnitude and maybe vy. They ask state(): { t, alt, vel, acc, pitch, speed }. I'll make vel = Math.hypot(vx, vy), acc = net vertical acceleration. Good. Rocket physical movement x,z? Pitch gravity turn in vertical plane maybe x direction. Trail world points of rocket. Need coordinate perhaps rocket at x = downrange, y alt. For visual, maybe make trajectory mostly vertical for nearby camera but gravity turn. At 200s pitch 0.5 rad horizontal speed maybe significant. Need follow camera within 100m. We'll calculate rocket world pos = x, y, z maybe z=0. Trail.

Pitch schedule:
after 10s grow to ~0.5 at 150s, never decreases. Need after 150 stays maybe continues? "reaching about 0.5 rad at 150 s, and it never decreases." Could smooth cubic from 10 to 150 to 0.5 then maybe continue gently? To keep ascent and not go horizontal too much. We can set target pitch: t<10 0; 10-150: 0.5 * smoothstep((t-10)/140); t>150 maybe 0.5 + 0.00008*(t-150) capped maybe 0.7? never decreases. But if burn 200 then coast. Maybe maintain 0.5. Need rocket clear tower. At 10s altitude? T/W=1.3, acceleration 2.943, but mass decreases. After 10s alt ~? ~180m. Clear tower fine.

Thrust T = 1.3*m0*g0 = ~7.014e6 N? 1.3*550000*9.81=7,014,? 550k*9.81=5,395,500; *1.3=7,014,150 N. Limit to 3*m*g0 throttle. At liftoff thrust=1.3m0g0, less 3m g0. As mass falls, mass 220k at 200, m*g0=2.158e6, 3*=6.475e6. T at 200 =7.014e6 > throttle cap -> cap 6.475e6. "Thrust ... limited to 3*m*g0 (throttle) and zero after burn." So T = min(1.3 m0 g0, 3 m g0) during burn. Since 1.3m0g0 at m=220k => 1.3*550k/220k =3.25 m g0, cap. Thus at end T capped. Throttle effectively decreases near end. Mass linearly m0 to dry over 200. Need T perhaps ramp? no.

Gravity g(h). vertical acceleration = T cos(pitch)/m - g(h) (assuming no drag). horizontal = T sin(pitch)/m. Acc = net vertical acceleration. "Equations of motion: vertical and horizontal acceleration from thrust component and gravity; integrate". Need perhaps coordinate downrange x and y. Rocket cannot go below pad. At t0 altitude 0 velocity 0. acceleration at liftoff T/m - g = 2.943. Good.

Substep fixed max .02. Step(dt): substeps while remaining > eps with h= min(0.02, remaining). Integrate semi-implicit or RK? "physics model" use symplectic Euler. At each substep compute pitch, mass, thrust, g, acceleration. Update vx,vy then x,y. Clamp y>=0, if below set 0 and vy=0 maybe. Trail one point per step() call, not per substep. "array of {x,y,z} world points of rocket, one per step() call". Add at end? likely push current world point each step. Keep same array object, reset empties by length=0. Paused. speed property. Need reset clears viewer choice (speed=1). paused? maybe reset paused false? likely. Need speed selection 1/2/3 sets x1/x10/x30. Default speed initial 1 for t<10 then 10 automatically unless viewer choice. Need manage `manualSpeed` null|1|10|30. `state().speed` current. Step uses current speed? Render loop multiplies delta by speed. But internal step(dt) should advance dt regardless. `speed` returned current scale. For t<10 auto 1, after 10 auto 10 unless chosen. Key 1 -> x1, 2 -> x10, 3 -> x30. Buttons with labels. On reset clear viewer choice and set speed auto. Note "speed is time scale. It is 1 for liftoff (t<10) and then 10, unless viewer chose speed..." So auto. Need state speed returns current value. Need if paused? maybe unchanged. step dt likely simulated seconds. Render loop calls step(min(delta,1/30)*speed) not paused. Need initial delta? use clock.

Rocket scene:
Need 70m tall, 3.7m diameter. Need create group with meshes. Body cylinder radius 1.85 height maybe 50? Nose fairing height 13? total 70. Need engine section 3? Let's design local rocket coordinate origin at base? Group position at rocket base? Need physics position world. If group origin at base at pad y=0, rocket body extends y 0..70. But when altitude h, base at h. Need camera target etc. For physical point trail rocket maybe base or center? "world points of rocket" can be center? We'll set group origin at base and trail point at y+35 maybe? But camera following. Use rocket position as base (x,h,z=0). Rocket group position = (x,h,0), rotation z? Pitch around z? If pitch angle from vertical toward +x, rotate around z by -pitch? Local y axis rotated toward +x: rotation around z by -pitch maps y to (sin pitch, cos pitch)? Rotation z θ maps (0,1)->(-sinθ, cosθ). To +x need θ=-pitch. Yes rotation.z = -pitch. But the rocket's base at x,h; rotation about base causes body lean, center shifts. Physics point perhaps base. Trail points base. Camera should follow center? Use group position + rotated local center. Need compute rocket world center = pos + rotated (0,35,0) = x + sin(pitch)*35? Actually local y to world x = sin(pitch)*y, y=cos(pitch)*y. So center = (x+sin p*35, h+cos p*35, 0). But physical h is base altitude. State alt likely base altitude or center? Usually altitude of rocket maybe base? Could set alt = y base. Fine.

Need low camera near pad looking up at liftoff; once clears tower viewer travels with it close within 100m. Need smooth camera. Could compute camera desired based on t and altitude. At t=0 low near pad, e.g. (80, 8, 120) looking at rocket mid. As rocket ascends, if alt < maybe 250, camera fixed-ish. Once alt > tower height (maybe 90m), follow. Need not abrupt. Desired camera:
- padCamPos = (65, 7, 105) maybe look at (0,35,0).
- chase offset relative rocket center maybe (60, 15, 85) with distance ~105. Need within 100m: offset length sqrt(60^2+15^2+85^2)=105. choose (55, 12, 75) length 94. Camera look at rocket center, plus maybe. At high altitude, offset rotates? We want see coast, curve Earth, space. Keep offset in world perhaps (55,10,75) relative rocket. Camera follows. To show Earth curve, camera looking at rocket and horizon. At high alt, sky black stars. Need camera near rocket. Use smooth lerp. At t<10, camera near pad and slight movement. At alt > tower maybe blend to chase. But if camera stays at pad until 100m then follows, smooth via desired. Need avoid camera below ground. Use exponential smoothing with dt. Use elapsed real time for camera smoothing, not sim. Use delta clamped.

Maybe camera target: rocket center + (0,5,0). Chase camera desired = rocket center + offset (55, 18, 75), distance ~95. Need see plume below. Camera slightly above center looking at center? If camera above rocket center and looking at center, plume below visible. Good. At liftoff low camera at (55, 8, 90), look at (0,30,0). At t high, desired = center + (55, 15, 75). Blend based on alt > 120: factor smoothstep(120,400,alt). But camera target also maybe look at center. At high alt, camera up. Need no ground collision; at alt 0 desired y maybe 8.

Could add slight orbit? not necessary. Smooth camera. Need use actual dt.

Sky:
Use Sky addon. Need adjust turbidity, rayleigh, mie, sun position. At altitude, sky should black above 100 km and stars appear >70. Sky addon physically based atmosphere but at camera altitude? The Sky shader uses world position? It renders sky based on camera? It is a large mesh centered camera? Actually Sky addon creates mesh with shader based on view direction and sun, not altitude. It doesn't automatically black at altitude. Could overlay black based on altitude via scene background? Need drive sky from rocket altitude. We can use Sky and adjust uniforms? Sky material has no altitude. Could add a large sphere with custom shader blending? Simpler: use Sky addon for ground, and add a full-screen black overlay? But sky should transition to black. Could use scene.fog and background color interpolation? Sky mesh remains visible. Could fade Sky material opacity? ShaderMaterial transparent? Could set sky.material.opacity? ShaderMaterial doesn't use opacity unless shader. Could set mesh.visible based on altitude > maybe 80km and scene.background black. But transition abrupt. Could create a huge sphere with custom gradient shader that blends from sky blue to black based on altitude, plus stars. Or use Sky plus a black overlay sphere? Need realistic.

Could implement own atmospheric sky shader on large sphere: gradient based on view direction y and sun, with altitude uniform. At ground blue, horizon pale; at altitude darkens. But requirement "e.g. Sky addon or your own shader". Own shader acceptable. Need aerial perspective fog. Could use scene.fog = FogExp2 or Fog. At high altitude fog should fade? Fog color maybe sky horizon. But rocket high, ground far. Use FogExp2 density maybe 0.00008? For 70m scene. But at high altitude, distant ground should fade. Need maybe adjust fog density/color with altitude. Could use scene.fog = new THREE.Fog(0xbcd6e8, 500, 12000). At high alt, ground far below and fog? Fog distance from camera; rocket 100km above ground, ground distance 100km > far, fully fog color (bad if fog color blue). Could set fog far huge and color dark? But at ground need haze. We can update fog color/near/far based on altitude: at ground pale blue, at high altitude dark blue/black. Or disable fog above 80km. Need aerial perspective. Could use FogExp2 and update color to sky horizon. But if camera near rocket at 100km, ground 100km away, fog would obscure. Set fog far maybe 200000? But then ground visible. At ground, haze from distance maybe. Could use custom atmospheric perspective in materials? Too much. Use scene.fog = new THREE.Fog(0xc8d8e4, 300, 18000). At high alt set fog.color to dark and near/far maybe 50000/500000? Hmm.

Alternative use Sky addon and adjust renderer clear color? Sky mesh always visible. Could set sky.material.uniforms? Need inspect Sky addon. It has uniforms turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition, up. No altitude. Could modify shader? Too complex. Own sky shader easier.

Need stars. Create Points with BufferGeometry positions on sphere radius maybe 200000? But camera near rocket at altitude up to maybe 200km, stars should be at infinity. Use Points with sizeAttenuation false and positions on unit sphere * 500000, material opacity based on altitude. But camera moves, stars fixed world; at 100km, still far enough. Need stars clearly visible >100km. Could create 2000 stars on sphere radius 400000, size 1.5 px, transparent, depthWrite false. Opacity = smoothstep(70km,100km,alt). At ground 0. Render order maybe. Need ensure stars behind sky? If sky sphere radius 450000 and stars radius 400000, sky drawn? Sky sphere BackSide, depthWrite false? Stars inside sky, if sky drawn after? Set sky renderOrder=-2, stars=-1, depthTest false? Better stars material depthTest false and renderOrder 1? But then stars over rocket? If depthTest false, stars render over everything if renderOrder high. Need stars behind objects but visible. Use depthTest true with sky depthWrite false, stars depthWrite false, renderOrder -1. Sky renderOrder -2. Stars at radius 400000, camera far 1e6. They will be occluded by rocket if depthTest true and rocket drawn later? Render order: sky -2, stars -1, then opaque objects default 0. Stars drawn before rocket, depth buffer not written by stars; rocket draws over. Good. Sky depthWrite false. Stars depthTest true? Since sky no depth, stars pass. Good. But stars are points at radius 400000; camera far 1e6. At ground, opacity 0. At 100km, visible. Need maybe use additive blending. Set size 1.5, sizeAttenuation false.

Sky shader:
Large sphere radius maybe 500000, BackSide, depthWrite false, fog false. Vertex pass world position direction? Since sphere centered at camera? If static at origin, camera moves up to 100km, radius huge so direction okay. But at 100km, sphere still surrounds. Could update sky.position.copy(camera.position) each frame to keep centered. Vertex shader use normalized local position. Fragment compute view direction. Need sun. Use uniforms topColor, horizonColor, groundColor? Altitude factor. Could implement simple atmospheric gradient:
- `vWorldPosition` normalized.
- `h = normalize(vWorldPosition).y` (0 horizon, 1 up).
- base sky color mix(horizonColor, zenithColor, pow(max(h,0),0.5)).
- sun glow: dot(dir,sunDir) etc.
- altitude factor `alt01 = smoothstep(0,100000, altitude)`; mix to black as altitude increases. At 100km black. Need blue at ground. Use `mix(skyColor, vec3(0.0), smoothstep(60000,100000, altitude))`.
- horizon pale haze near h=0. Add sun.
- Below horizon maybe dark ground? Sky sphere lower hemisphere maybe not visible due ground. Could use color.

Need sun position. DirectionalLight at maybe ( -? ). Cape Canaveral sunrise? Choose sun low-ish (elevation 20°) from east over ocean. Need shadows. DirectionalLight position maybe (-? coordinate). Our ocean behind pad maybe +z? Let's define pad at origin, ocean to +z? Camera at +z looking toward -z? Need rocket and tower. Let's set ocean horizon behind pad from camera view: camera at (60,8,100) looking toward origin (0,35,0), so behind rocket is -z. Ocean should be at z negative far. Ground plane extends, ocean plane at z < -? We can make ocean huge plane at y=0.05 covering z<-2000? Actually flat land with ocean horizon behind pad. If camera at +z looking -z, ocean beyond pad at z=-? Place ocean plane from z=-1500 to -100000, x huge, y=0.0. Land plane maybe 0..? Need coast. Could make ground plane 20000x20000 at y=0 with green scrub; ocean plane at y=-0.2 from z=-2000 to -200000, x ±200000. But land plane would cover ocean if same y. Need shape: land plane extends z from -1800 to +20000, ocean from z=-1800 to -200000. Or use large ground plane with a cut? Simpler: ground plane 40000x40000 at y=0, ocean plane at y=0.1? It would overlay. Better create land as PlaneGeometry(40000, 22000) positioned z=+9000? covers z=-2000..20000. Ocean plane 400000x400000 at y=-0.5, z=-100000? It will show beyond land edge. Need horizon. Camera near origin sees land to z=-2000 then ocean. Good. Ocean material blue with roughness low, maybe shader waves? Procedural. Could use MeshStandardMaterial color 0x2a5f7a roughness .25 metalness .1, plus a large plane. Add subtle normal? No textures external; can use canvas normal? Could create procedural canvas texture for water normal? maybe not necessary. Use MeshPhysicalMaterial with clearcoat. But no env map. Add directional light.

Ground: procedural canvas texture for scrub/grass. Need create canvas 512, fill green/brown noise, repeat. Use CanvasTexture, wrap repeat. Ground plane material MeshStandardMaterial map, roughness. Need maybe add low scrub vegetation as instanced meshes? "green scrub vegetation" can use many low bushes (icosahedron) instanced around, but 70m rocket and camera low; need visible. Use InstancedMesh of low-poly spheres/cones with green material, maybe 500 instances scattered within 2km, avoiding pad. Also some grass? Could use points? Need performance. Use instanced dodecahedron scaled. Good. Add roads and low buildings around pad. Roads: dark planes strips. Buildings: boxes with roofs. Launch pad concrete with flame trench. Tower lattice.

Pad:
Concrete pad: cylinder or box 120x120? Falcon pad. Use CylinderGeometry radius 60 height 1? Actually concrete pad maybe 100x100. Add flame trench: a rectangular trench through pad, dark opening, maybe two trenches. Use boxes. Need rocket at center. Launch mount? Add concrete pedestal. Flame trench along x or z. Rocket exhaust down into trench. Use dark box at y=0.2, plus side walls. Maybe trench opening 12m wide x 80m long along z? Rocket at center, trench under. Add flame glow.

Launch tower: lattice umbilical tower next to rocket. Height maybe 90m. Position x=12? Rocket radius 1.85, tower at x=10, z=0. Build lattice from cylinders/boxes. Need many beams. Use helper createBeamBetween points with cylinder or box. For performance, maybe 100 beams. Use MeshStandardMaterial metal gray. Tower 4 legs at x=10±4, z=±4, height 90. Cross braces every 10m, horizontal. Add platforms, umbilical arm to rocket at heights 20,40,60. Use cylinders. Need not too many. Use `THREE.CylinderGeometry(0.15,0.15,length,6)` oriented between points. Function beam(a,b,r,mat). For lattice, create group. Could use InstancedMesh? Simpler meshes ~100 okay. Need shadows. Set castShadow maybe only major. Many draw calls but okay.

Lightning masts: tall lattice masts around pad, maybe 3 at radius 100, height 150. Use cylinders and crossbars. Add catenary wires? Could use Line with points from mast tops to ground? Not necessary but nice. Need tall lattice. Build 3 masts with 3 legs and cross bracing maybe simplified. Use cylinders. Add red/white? Maybe gray. Need "tall lattice lightning-protection masts around pad." Use 3 at angles. Each 140m. Use beam helper. Could be many. Keep.

Rocket:
Group. Need body white with interstage darker band, engine section nozzles, nose fairing, markings canvas texture flag and lettering. PBR materials. Need no external fonts. Canvas texture with text using system fonts? Canvas uses fonts available; no external. Fine. Need draw flag and "FALCON 9" maybe. Use CanvasTexture. Apply to cylinder? Cylinder UV wraps. Could create a plane decal on body? Simpler create canvas texture for body with white background and markings repeated? But body material white with map; cylinder UV. Draw vertical? Need flag and lettering visible. Use separate plane meshes slightly offset from cylinder surface at front (z positive? camera at +z sees front). Add a curved? Use PlaneGeometry(2.2,6) positioned z=1.86, y=45, facing +z. Canvas texture transparent with flag and text. Since camera orbits? At chase camera +x,+z, front visible. Could add on both sides. Use MeshBasicMaterial? Better MeshStandardMaterial map transparent. Need physically based. Use MeshStandardMaterial map, transparent true, roughness .6. Canvas with transparent background. Draw US flag and "FALCON 9" vertical? Need lettering. Could draw "FALCON" and "9" maybe. Use 512x1024. Flag at top. Text white? Body white, use dark gray/black. Draw flag rectangle. Add "FALCON 9" rotated? Canvas text horizontal; plane 2.4x8, text fits. Need not external.

Body: main cylinder radius 1.85, height maybe 50 from y=5 to 55. Nose fairing: use LatheGeometry or cylinder+cone. Total 70. Let's set:
- engine section: y 0..4, radius 1.85, dark metal.
- main body: y 4..52, white cylinder height 48.
- interstage: y 52..57, dark band maybe radius 1.86 height 5, with black composite.
- upper stage/fairing: y 57..70. Nose fairing: cylinder radius 1.85 from 57..64, then ogive to 70. Use LatheGeometry profile points: (0,70),(0.8,69),(1.4,67),(1.75,64),(1.85,62),(1.85,57). Lathe around y. Need orientation. LatheGeometry points Vector2(radius,y). Good. White.
- maybe body has slight taper? no.
- engine nozzles: 9? Falcon 9 has 9 Merlin. Create 9 small cone/cylinder nozzles at base, arranged 8 around +1 center. Nozzle geometry CylinderGeometry(0.35,0.55,1.2,12,1,true) open? dark metal. Position y=0.6? Base at 0. Nozzles extend below? If group origin base at y=0, nozzles from y=0 to 1.2. Body engine section starts 1.2. But total 70. Need base at 0. Let's set nozzles y=0.6, engine section 1.2..5. Main body 5..52, interstage 52..57, fairing 57..70. Good. Nozzles bottom at 0.
- Add grid fins? not necessary.
- Add raceway? maybe.
- Add RCS? no.

Need flame/plume:
Need blinding white-yellow core at nozzles fading orange, Mach diamonds, flicker light, steam/smoke. Use additive sprites/cones. Need no textures external; create radial gradient canvas texture for particles and glow. Use SpriteMaterial with map, blending Additive, depthWrite false. For plume, use cone meshes with ShaderMaterial? Could use layered cones with additive transparent gradient via custom shader. Need look realistic. Create plume group attached to rocket base, oriented downward along local -y. Since rocket rotates, plume rotates with rocket. Use cone geometry with apex at nozzle? Actually plume extends downward from base. Cone with radius at top small, bottom larger? Rocket exhaust expands. Use CylinderGeometry(topRadius=0.8, bottomRadius=3, height=20, openEnded) with additive shader fading. But when rocket rotates, local -y. Create group at y=-? plume from y=0 down to -length. Cylinder default along y centered; position y=-length/2. Material custom ShaderMaterial with vertex color? Use transparent additive, depthWrite false. Could use MeshBasicMaterial color with opacity, but need gradient. ShaderMaterial:
uniforms colorCore, colorEdge, opacity, time.
vertex pass uv, position.
fragment: float edge = smoothstep(0.0,0.5,uv.x?) For cylinder uv.x around circumference, uv.y along height. Need radial? Cylinder side UV: u around, v along. To fade edges? Since cylinder surface, no volume. Better use cone with additive and opacity gradient along v. Use `alpha = pow(1.0 - vUv.y, 1.5)`? Need orientation: CylinderGeometry v=0 bottom? Three Cylinder UV v from 0 bottom to 1 top? I think v=0 bottom. Plume top at nozzle (local y=0) and bottom at -L. If cylinder centered at -L/2, top local y=0 corresponds v=1. So alpha strongest at v=1, fade to 0 at v=0. Use `float a = smoothstep(0.0,1.0,vUv.y);` plus flicker. Color mix white-yellow core near top to orange bottom. But cylinder surface only; add inner cone and outer cone. Also add point light at nozzle. Add sprite glow at nozzle. Mach diamonds: small bright sprites/cones along plume at intervals, additive. Could create 5 diamond sprites (planes with radial texture) along local y negative, scale. They flicker. Need plume length grows with altitude/air thinning. Update scale.y based on altitude and throttle. At ground maybe 15m; at 100km maybe 100m? But camera within 100m, plume could be huge. Use length = 12 + min(alt/1000, 80) maybe. Width = 1 + alt/20000? Need not too huge. At high altitude, plume expands. Use group scale? If scale y changes, child positions scale. Better create plume group with unit length 1 and scale y = length, x/z = width. But cone geometry height 1 centered at -0.5. Scale. Mach diamonds positions need update? Could put in group and scale. Simpler create plume group with meshes of height 1, position y=-0.5, scale (width,length,width). Add glow sprite at y=-0.1. Add diamonds as sprites at y=-0.2,-0.4... scaled? Group scale distorts sprites? Sprites scale with group? Sprite world scale affected by parent scale yes maybe. Fine. But sprite always faces camera. Good.

Need flicker light: PointLight at rocket base, color orange, intensity based on throttle and flicker. Shadows? PointLight castShadow false for performance. Add maybe two lights? The plume lights pad and rocket. Use PointLight distance 300, intensity 5000? Three r155 physically correct? Need use intensity maybe 2000. With ACES. Use `renderer.useLegacyLights`? In newer Three, physically correct by default? r160? We need know version. Use three latest maybe 0.170. Lights intensity in candela? PointLight intensity 5000 may be okay. We'll set 3000 and distance 500, decay 2. At pad, rocket base 0, light at y=2, illuminates. As rocket ascends, light moves. Need flicker.

Steam/smoke:
Many soft particles/sprites. Use canvas radial gradient texture. Create Points? Sprites individually maybe 200. Need billowing clouds roll sideways out of flame trench along ground then rise. Use particle system with custom attributes and update CPU. Could use THREE.Points with ShaderMaterial and per-particle size/opacity? Points with size attenuation and map. But need soft volumetric. Use Points with custom shader, 400 particles, each has position, velocity, age, life, size. Update positions each frame based on real dt? Should be tied to simulation time? The render loop step uses sim time; particles can update with real delta * maybe speed? If speed x30, smoke should move fast? Could update with sim dt from step? But step doesn't return dt. We can update particles in render loop using `delta * speed` maybe. But if paused, should freeze? likely. Use `simDt = paused?0:Math.min(delta,1/30)*speed`; update particles with simDt. Need spawn based on rocket throttle and altitude. At liftoff, large billowing white steam/smoke. Use 300 particles. Spawn at pad trench exits (x ±? z?). They roll sideways along ground then rise. Use CPU arrays. Points material with vertex colors? Need per-particle opacity/size. ShaderMaterial with attributes `aSize`, `aOpacity`, `aColor` maybe. Use gl_PointSize = aSize * (300.0 / -mvPosition.z) maybe. Fragment radial soft alpha. Additive? Smoke should be normal transparent white/gray, not additive. Use `transparent: true`, depthWrite false, blending NormalBlending. But many overlapping soft sprites. Use `THREE.Points` with ShaderMaterial:
vertex:
attribute float aSize; attribute float aOpacity; varying float vOpacity; varying vec3 vColor;
gl_PointSize = aSize * (300.0 / -mvPosition.z); clamp? At high alt, particles far? They stay near pad, camera follows rocket, not visible. Fine.
fragment: vec2 c=gl_PointCoord-0.5; float d=length(c); float alpha=smoothstep(0.5,0.0,d)*vOpacity; gl_FragColor=vec4(vColor, alpha);
Need color white/gray. Use `depthTest: true`, `depthWrite:false`, transparent. Points size in world? aSize maybe 20-60. gl_PointSize formula with 300/-z. At distance 100, size 60*3=180 px huge. Need scale. Use aSize in world units and formula `gl_PointSize = aSize * (canvasHeight / (2.0 * tan(fov/2))) / -mvPosition.z` maybe. Simpler use `gl_PointSize = aSize * (300.0 / -mvPosition.z);` with aSize 5-20. At distance 100 => 15-60 px. Good. At distance 1000 => 1.5-6 px. Fine. Need cap maybe 200. Use `gl_PointSize = min(200.0, aSize * (300.0 / max(1.0,-mvPosition.z)));`.

Particle update:
Arrays positions Float32Array(N*3), velocities, ages, lifes, sizes, opacities. Spawn accumulator. At each update, if throttle>0 and alt< maybe 2000, spawn rate e.g. 120/s * throttle. At t=0 before liftoff? Engine ignition? At t=0 maybe no? Could spawn at t>0.1. Need large clouds. Spawn at trench exits: choose side ±x or ±z? Flame trench along z, exits at z ±? Let's set trench along z, openings at z=±45. Smoke rolls sideways out along ±z, then rises. Spawn at (random x ±5, y=1, z=±45). Velocity outward z ±(10-25), x small, y 1-5. As age increases, buoyancy upward, drag. Use simple:
pos += vel*dt; vel.y += (2.5 - vel.y*0.2)*dt? Actually smoke rises. vel.x/z *= exp(-0.2dt); vel.y += 1.5*dt. Add turbulence sin.
Age; opacity = smoothstep(0,0.2,age)* (1-age/life) maybe. Size grows with age. Need reset when dead. Spawn continuous. At high altitude no spawn, existing fade.
Need "large billowing white steam and smoke clouds that roll sideways out of flame trench along ground and then rise." Good.
Maybe add a second ground-hugging steam layer with larger particles. Could use same.

Contrail:
Trail array of world points one per step call. Need visible white contrail behind rocket, drawn from trail points. Use Line with BufferGeometry positions. But line width 1 only. Better use TubeGeometry? Dynamic. Could use `THREE.Line` with LineBasicMaterial white transparent. At high altitude visible. Or use ribbon of quads? Simpler line plus points? Need visible. Could create a `THREE.Line` with 2000 max points, update drawRange. Use BufferAttribute dynamic. Material white, transparent opacity .6, linewidth ignored. Could add second line? Or use `THREE.Points` along trail with soft sprite? Contrail should stay and drift slowly. Requirement "contrail stays in sky and drifts slowly." Need trail points drift. But `window.__rocket.trail` must be array of world points one per step. If we mutate points for drift, okay? It says array of world points. Could drift by modifying x/z slightly over time? But then physics trail not exact. Better maintain separate visual trail points that drift, while __rocket.trail stores actual. But "drawn from the trail points" maybe use actual. Could drift actual points slowly in render loop? But reset etc. Hmm. Need contrail stays and drifts slowly. We can create visual line from `rocket.trail` and add a small drift offset based on age? But line geometry needs per-point age. Could maintain separate `contrailPoints` array with {pos, age}. Each step, add current rocket point. But requirement says trail array one per step. We can use it to sync. Simpler: use `rocket.trail` directly for line positions; in render loop, apply a global wind drift to older points? That would mutate. Could maintain `visualTrail` separate and update from rocket.trail length. But "drawn from trail points" satisfied if visual uses them initially. Need one per step. We'll maintain `trailPositions` Float32Array max maybe 5000. On each frame, if rocket.trail.length changed, add new points. For drift, store `trailAges` and base positions; each frame update positions = base + wind * age? But then line drifts. Need not mutate __rocket.trail. Good. At reset, clear. Max points maybe 10000. Step at x30 for 200s => 6000 steps, plus coast maybe. Use max 20000. But trail one per step; at 60fps x30, 200s sim => 6000 points. Fine. Use 20000. Need line geometry drawRange. Use `Line` with vertex colors? Could use `LineBasicMaterial` color white, transparent opacity .55, depthWrite false. At high altitude, contrail visible. Add a second line slightly offset? Maybe not. Use `THREE.Line` with `linewidth` ignored. Could use `TubeGeometry` dynamic expensive. Maybe use `Line2` addon? Could import Line2, LineMaterial, LineGeometry from addons. But extra complexity. Use simple line plus points sprites along trail? Could create Points with soft texture and size 8, opacity .2; gives volume. Use both line and points. But points at each step dense. Could be okay. Use `THREE.Points` with same positions and PointsMaterial map=smokeTexture, size=12, transparent, opacity .25, depthWrite false, sizeAttenuation true. At high altitude, contrail puffy. Need update. Good.

Need "contrail stays in sky and drifts slowly." We'll update visual positions with wind: x += windX * age * dt? Actually if base positions fixed and age increases, offset = wind * age. But as rocket moves, old points drift. Use per-point age. Store base positions. Each frame for active points: age += dt; pos = base + wind*age (x,z). But at high speed, many points. Update buffer each frame O(N) maybe 6000 fine. Need not update if paused? Contrail drift should maybe continue? Could use real dt even paused? Paused likely freeze simulation but visual can drift? Better freeze all when paused? Not specified. Use real dt for camera, but contrail drift maybe real. Fine.

Need camera follow and sky altitude. Use rocket state alt.

Need overlay:
HTML created via JS. Page has no other HTML. Need create overlay div, buttons. Use document.body. Style. Show speed and mission data T+ time, altitude km, velocity. Also controls. Need keys 1,2,3. Buttons. Need maybe pause? Not required but can add? Avoid extra? Could add pause button maybe. But not necessary. Need speed buttons. Use `data-speed`. On click set manual speed. Need update labels active. Need keydown. Need prevent when typing? no inputs. Use `window.addEventListener('keydown', ...)`.
Overlay small. Need show `T+ 00:00`, `ALT 0.00 km`, `VEL 0 m/s`, `SPEED x1`. Use monospace. Buttons.

Need `__ready` after first frame rendered. In setAnimationLoop, after renderer.render, if !ready set true. Need composer render? Use composer.render. After first frame set. Good.

Need resize: camera aspect, renderer size, composer size, bloom resolution. Handle.

Need postprocessing:
EffectComposer, RenderPass, UnrealBloomPass, OutputPass. Need import from 'three/addons/postprocessing/EffectComposer.js'; etc. Use `OutputPass` maybe. With ACES tone mapping, OutputPass applies tone mapping? In newer three, OutputPass handles tone mapping and color space. If renderer.toneMapping = ACESFilmicToneMapping, RenderPass renders linear? EffectComposer render targets? OutputPass applies tone mapping. Need set renderer.toneMapping = ACESFilmicToneMapping; outputColorSpace = SRGBColorSpace. With composer, OutputPass. Good.
UnrealBloomPass(new Vector2(w,h), strength=0.8, radius=0.5, threshold=0.85). Need bloom for flame. At high altitude, bloom maybe. Set strength 0.9. Could adjust? no.
Need renderer.shadowMap.enabled = true; type PCFSoftShadowMap. Pixel ratio min(devicePixelRatio,2). ToneMappingExposure maybe 1.0.

Need sun shadows. DirectionalLight with shadow camera bounds. At rocket high, shadow map only near pad. Fine. Set light position ( -? ). Need shadow camera left/right ±150, top/bottom ±150, near 1 far 500. But as rocket ascends, no shadows. Fine. Add ambient/hemisphere light. Use HemisphereLight sky/ground. At high altitude, maybe adjust? Not necessary.

Need world scale. Rocket 70m, pad 120m, tower 90m, masts 150m. Camera near. Ground plane huge. Ocean. Fog. Need far plane maybe 1e6 for stars/sky. Camera near 0.1 far 1e6. Depth precision? near 0.1 far 1e6 may cause z-fighting. Use logarithmicDepthBuffer? Could set near 0.5 far 1e6. At pad, 0.5 okay. Use logarithmicDepthBuffer true? Might affect. Use near 0.5, far 1,000,000. Stars at 400k. Fine. Could use camera near 1.0. Rocket details at 1m. okay.

Need scale of Earth curve. At 100km, Earth radius 6371km, horizon distance ~1130km. Our ground plane 40km, ocean 400km. From 100km, ground plane small, curve not visible. Need "curve of Earth" seen. Need create a large Earth sphere? Or ground plane huge enough? At 100km, horizon 1130km, need Earth curvature. Could add a huge sphere segment? Better create Earth sphere radius 6371000 with a surface? But scene units 1m, Earth radius huge. Camera at 100km above surface. If we create a sphere of radius R centered at (0,-R,0) with top at y=0, camera at y=100km sees curved horizon. But ground plane at y=0 would cover. We can create a large sphere with radius R, but only top cap? Use SphereGeometry(R, 64, 32, 0, 2π, 0, maybe 0.02) positioned y=-R. That's huge and may have precision issues. But can show curve. Need land/ocean on sphere? Could use a large circle plane? At 100km, flat plane horizon at 1130km? Actually plane extends 400km, edge visible. Need curve. Could create a huge sphere with radius R and material blue/green? But then pad sits on top. Need local ground plane for detail. At high altitude, hide local ground? Or keep. The sphere top at y=0, radius R. Camera at y=100km sees sphere surface curving away. Need texture? Could use shader with procedural land/ocean? Complex. Could create Earth sphere with MeshStandardMaterial color blue, plus a large land cap? But no external textures. Could use vertex colors? Hmm.

Alternative create a large curved horizon backdrop: a huge ring/disc at y=-? with radius 2000km, but flat. From 100km, horizon of flat plane at infinity; if plane extends 2000km, edge visible but not curve. Need curve. Could use a sphere with radius R and a custom shader that colors ocean blue and land green based on direction? But local pad area. At high altitude, the Earth below should show blue ocean and green land. Could create a sphere radius R centered (0,-R,0) with MeshStandardMaterial color 0x2a5f7a, and overlay a large green land patch? But the sphere top at y=0 would z-fight with local ground. We can make sphere only visible above altitude? Or use sphere as distant Earth, and local ground plane on top. At ground, sphere top coincides with plane, z-fight. Could set sphere radius R+? top at y=-1, local ground at 0. At high alt, sphere visible beyond local plane. But local ground plane 40km, from 100km it covers central area; sphere beyond. Need sphere material with ocean blue; land around pad could be local plane only 40km, from high alt looks small. Could add a large green cap on sphere around top? Use a circle geometry radius 50km at y=0.1? But flat. Hmm.

Maybe use a custom Earth sphere shader that colors based on world direction and a "land mask" around pad? Too much. Simpler: create a huge sphere radius R with vertex colors: top area green/brown, rest blue. Use SphereGeometry with segments, color attribute based on position. But top cap around y=R? Sphere centered at (0,-R,0), top point (0,0,0). We can color vertices near top (within angular radius corresponding 100km) green, others blue. But local ground plane covers. At high alt, see green area around pad and blue ocean. Need Florida coast: land to one side, ocean other. Could color based on z: z > -? green, z < -? blue. On sphere, use position local? We can create sphere and set vertex colors based on world z relative to top. But sphere geometry local coordinates; after position y=-R. For each vertex, world pos = local + (0,-R,0). At top, local y≈R. Use normalized direction. Land if world z > -20000? Ocean if z < -20000. But sphere is huge; only top cap visible. Could color vertices with z > -30000 green, else blue. Need enough segments near top? SphereGeometry with 128x64, top cap triangles large? At R=6371km, 64 segments, each ~100km, enough. But top pole triangles. Use 256x128 maybe 32k vertices okay. But the sphere is huge and camera far. Need material vertexColors, roughness. But no lighting? MeshStandardMaterial with vertex colors. Directional light. At high altitude, sun. Good. But sphere top at y=-1 to avoid z-fight. Local ground plane at y=0 covers central 40km. At high alt, local plane visible as flat patch, but okay. Could hide local ground when alt > 20km? But pad should remain? At 100km, pad tiny. We can fade local ground? Not necessary.

However sphere radius 6.371e6 with camera far 1e6: sphere surface at distance 100km, within far. But sphere extends 6371km, far plane 1e6 (1000km) would clip most of sphere! Need far plane > 2R? Camera at 100km, far side 12,742km. Set far 20,000,000. Near 1. Depth precision with logarithmicDepthBuffer maybe. Use logarithmicDepthBuffer true to handle. Or set far 20e6. Stars at 400k. Sky sphere 500k. Earth sphere radius 6.37e6, far 20e6. Fine. Use logarithmicDepthBuffer true? It can affect points? Should be okay. But WebGL2. Use `logarithmicDepthBuffer: true` in renderer. Might cause issues with sprites? Usually okay. Alternatively near 10, far 20e6. At pad, near 10 would clip close camera? Camera 90m away, okay. Rocket details 1m at 90m. Near 1. Use logarithmic. Let's use logarithmicDepthBuffer: true. Need `renderer` params.

But Earth sphere with radius 6.37e6 and camera at y=100km: the sphere is centered at (0,-R,0). The camera is above top. The visible horizon is curved. Need material. Use SphereGeometry(R, 128, 64) maybe 8k vertices. Color attribute. But top cap resolution: 64 vertical segments from top to bottom, first ring at polar angle π/64 ~0.049 rad, arc 312km. Too coarse near pad. Need more segments near top? SphereGeometry uniform. 256x128 gives 64? first ring 156km. Still coarse. Could use a custom top cap with higher resolution? Maybe not necessary at 100km, horizon. Local ground covers. The sphere color transition at 30km may be blocky. Could use shader based on world position instead of vertex colors, with smooth land/ocean. Custom ShaderMaterial for Earth sphere:
- vertex pass world position.
- fragment: compute direction from sphere center? Use world position. Determine if point is on top cap. Land mask based on z and distance from pad. For world position p, horizontal distance from origin sqrt(x^2+z^2). If z > -20000 and dist < 200000 => land green/brown; else ocean blue. Add some noise? Could use simple sin. But at high altitude, Florida peninsula shape? Could approximate. Use smoothstep. Lighting? ShaderMaterial unlit, but can use sun dot normal. Need normal. Use `vNormal` and sunDir. Color = mix(ocean, land, landMask) * (0.4+0.6*max(dot(normal,sunDir),0)). Add haze near horizon? Could. But Earth sphere is huge; top cap visible. This gives curved Earth. Need not external. Use ShaderMaterial with fog? no. It will be visible at ground? Local ground covers. At high alt, good. Need maybe hide Earth sphere below? It is below ground, only top visible. At ground, local plane covers central. At horizon, Earth sphere may appear beyond local plane? The sphere top at y=-1, local ground at 0 extends 20km. Beyond, sphere surface curves down; from ground, horizon at 5km? Actually Earth sphere horizon at ~5km for 2m eye, but local plane 20km covers. Beyond 20km, sphere below horizon? It might be hidden by plane edge? Hmm. At ground, ocean plane extends to 200km at y=-0.5, covering sphere. Fine. At high alt, ocean plane 400km may cover central, but sphere beyond. Good.

Need ocean plane large enough? 400km. At 100km, horizon 1130km, ocean plane edge at 200km visible. Earth sphere beyond. Could make ocean plane 2000km, but local. Use 2,000,000 x 2,000,000? Plane at y=-0.5, z=-1,000,000? It will cover sphere top? At high alt, flat plane extends 2000km, horizon edge maybe. But Earth sphere also. Could just use Earth sphere for ocean and local ocean plane for near. Keep ocean plane 400km. At high alt, Earth sphere visible beyond.

Need sky sphere radius maybe 500000, but Earth sphere extends 6e6; sky sphere inside Earth? Wait sky sphere centered camera radius 500k. Earth sphere radius 6.37e6 centered below. At camera 100km, sky sphere radius 500k encloses camera, but Earth sphere surface is 100km below, inside sky sphere. Sky sphere BackSide at 500k, Earth sphere inside? The sky sphere is centered at camera; Earth sphere extends beyond 500k in some directions, so sky sphere would occlude Earth? Sky material depthWrite false, renderOrder -2, so Earth draws over. Good. Stars at 400k inside sky. Earth sphere at 100km distance draws over stars? Stars behind? At high alt, stars should be visible above horizon, Earth below. Depth test: stars depthWrite false, renderOrder -1; Earth opaque renderOrder 0 draws over stars where Earth. Good. Sky no depth. Fine.

Need fog. Scene.fog affects Earth sphere? ShaderMaterial no fog unless include. Local objects. At high alt, fog color maybe. Use FogExp2? Need update. Maybe use `scene.fog = new THREE.Fog(0xc8d8e4, 300, 20000);` At high alt, set fog.color to dark? But fog on rocket? Camera near rocket, distance <100, no fog. Ground far. At high alt, ground distance 100km > far 20km -> fully fog color, making Earth sphere? ShaderMaterial no fog, so Earth visible. Local ocean plane with fog becomes fog color. Could set fog.far = 2000000 at high alt and color dark blue. But at ground, need haze. Update each frame:
alt = state.alt.
if alt < 20000: fog.color = 0xc8d8e4; fog.near=300; fog.far=20000.
else: t = smoothstep(20000,100000,alt); fog.color.lerpColors(pale, dark, t); fog.near = 300 + t*100000; fog.far = 20000 + t*2000000. But at high alt, local ground 100km away, fog near 100km, far 2e6, slight. Good. At 100km, fog color dark blue/black. But sky black. Fine.

Need sky shader altitude uniform update. Sky sphere position camera. Sun direction. Need stars opacity. Need maybe sun visible? Sky shader sun glow.

Need lighting at high altitude? Directional sun. Hemisphere maybe. At space, rocket lit by sun, dark side. Good.

Need Earth sphere shader with sun. Need sun direction normalized. DirectionalLight position maybe ( -0.4, 0.5, -0.7)? Need sun over ocean behind pad? Camera looks -z, ocean behind. Sun maybe from left/east. Let's set sunDir = normalize(0.4, 0.35, -0.85)? If sun behind rocket, lens? Better side. Use ( -0.5, 0.4, -0.75) normalized. DirectionalLight position = sunDir * 500. Shadows. Sky sun glow. At Cape Canaveral, sun over ocean east; camera looking west? Our ocean behind pad -z, so sun from -z. Good. Sun elevation ~25°. Use sunDir = new Vector3(-0.35,0.45,-0.82).normalize(). Light position = sunDir*500. Shadow camera. Need sun target at origin. At high alt, directional light still. Fine.

Need materials:
- concrete: MeshStandardMaterial map procedural canvas, roughness .9, color 0xb0aca2.
- ground: map canvas, roughness 1.
- vegetation: MeshStandardMaterial color 0x3f5a2a, roughness 1, maybe instanced.
- metal: MeshStandardMaterial color 0x8a8f94, metalness .8, roughness .35.
- white body: MeshStandardMaterial color 0xf2f2f2, roughness .45, metalness .05.
- dark band: 0x1a1a1a, roughness .6.
- engine: 0x333333 metalness .9 roughness .3.
- flame: ShaderMaterial additive.
- smoke: ShaderMaterial.

Need procedural textures:
createConcreteTexture: canvas 512, base gray, noise speckles, cracks lines. Use CanvasTexture, wrap repeat, repeat maybe 8,8. colorSpace SRGB? For map, set colorSpace = THREE.SRGBColorSpace. anisotropy maybe renderer.capabilities.getMaxAnisotropy? Need renderer created before textures? We can create renderer first then textures. Or set anisotropy 4.
createGroundTexture: 512, green/brown noise, patches. repeat 40,40.
createMarkingTexture: 512x1024 transparent, draw flag and text.
createParticleTexture: 128 radial gradient white to transparent. For smoke and glow. Use CanvasTexture.
Need no external.

Need rocket markings plane. Use `PlaneGeometry(2.4, 8)` at z=1.86, y=43. Since cylinder radius 1.85, plane at z=1.86. It will be flat, slight. Material map transparent, side DoubleSide? Front side facing +z. Plane default faces +z. Good. Add another at z=-1.86 rotated y=π. Maybe. At chase camera +z, visible. Need flag and lettering. Canvas: transparent, draw US flag at top (x=40,y=40,w=180,h=100), text "FALCON 9" vertical? Use font bold 80px sans-serif, fillStyle #222. Draw at x=40,y=250. Maybe rotate? Plane 2.4x8 aspect 0.3, canvas 512x1024 aspect .5. Text horizontal may fit. Draw "FALCON" at y=300, "9" at y=420. Add "SPACEX" maybe. But no external. Use system font. Fine.

Need rocket group. Use `const rocket = new THREE.Group();` Add meshes. Need castShadow/receiveShadow. For cylinders, castShadow true. Body. Nozzles. Add point light? Plume group child. Need rocket group position updated. Rotation z = -pitch. Need maybe slight roll? no.

Need plume group child of rocket at y=0. Since rocket rotates, plume down local -y. Good. But if rocket is at altitude, plume extends below. Need scale. Add core cone, outer cone, glow sprite, diamonds. Need materials with uniforms time. Update uniforms each frame. Use `plumeCoreMat.uniforms.uTime.value = elapsed`. Need opacity based on throttle. `plumeGroup.visible = throttle>0.01`. Scale. Need at t=0 maybe engine not ignited? At t=0, thrust on. Could show. Fine.

Need flame light: PointLight child of rocket at y=-2? If child, position local. Add to rocket group at (0,-2,0). Intensity update. It will move/rotate. Good. Need light distance 400. Color 0xffb060. At high alt, still. Maybe add second light? no.

Need steam particles world. Use Points. Need spawn positions relative pad. If rocket ascends, no new. Existing. Need update with simDt. At reset, clear particles. Need arrays. Need spawn accumulator. Use deterministic random? Math.random okay.

Need trail visual. Use `rocket.trail` array. Need update each frame. Max points. Use BufferGeometry with position attribute size max*3, drawRange. For line and points. Need if trail length > max, maybe shift? Could keep max and drop oldest? But requirement trail array all points? It can grow. Visual max maybe 20000. At x30 for long time maybe >20k. We can cap visual to last 20000 by copying. But line from trail points. Fine. Need not mutate rocket.trail. Use `visualTrail` array of {x,y,z,age}. On each frame, sync new points from rocket.trail. But if reset, clear. If trail length less than visual length (reset), clear. For each new index from visualCount to trail.length-1, push base. If > max, shift. Update ages. For each point, age += dt (real? maybe sim? use real). Position = base + wind*age. Wind maybe (0.8,0,0.3) m/s? At 100s, 80m drift. Good. Contrail stays. But if camera follows rocket, old contrail may be far below. Fine. At high alt, line visible. Need line material opacity maybe based on altitude? White. At ground, contrail behind rocket. Use `LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.55, depthWrite:false})`. Points material with map smokeTexture, size 10, opacity .18, depthWrite false, transparent, blending Normal. Need sizeAttenuation true. At high alt, points maybe huge? okay.

Need `trail` one per step call. In step, after integration, push {x: pos.x, y: pos.y, z: pos.z}. Should it push at t=0 on reset? "trail emptied" reset. First step pushes. Good. If step(0) maybe push? We can if dt>0. Need one per step call even dt=0? likely not. Use if dt>0. But step any dt. If dt=0, no. Fine.

Need physics details:
State variables:
let simTime=0, alt=0, downrange=0, vy=0, vx=0, pitch=0, throttle=1, acc=0.
Mass function: if t<200: m = m0 + (dry-m0)*(t/200) (linear). At t>=200 dry. Thrust: if t<200: T = Math.min(1.3*m0*g0, 3*m*g0); else 0. But at t=0 T=1.3m0g0. Good. Note at t just before 200, mass ~dry, T cap. At t=200 exactly burn ends, T=0. There may be discontinuity. Fine.
Pitch: function:
if t<=10 return 0;
if t<150: u=(t-10)/140; smooth = u*u*(3-2u); return 0.5*smooth;
else return 0.5 + Math.min(0.2, (t-150)*0.0005)? "never decreases" and reaching about 0.5 at 150. Could keep 0.5. If after burn, no thrust, pitch irrelevant. Keep 0.5. But if t>150, 0.5. Good. At 150 exactly 0.5. Never decreases. Good.
Gravity g = g0*(R/(R+alt))^2. Note alt base. Use max alt 0.
Accelerations:
aThrust = T/m.
ax = aThrust * Math.sin(pitch)
ay = aThrust * Math.cos(pitch) - g
Net vertical acceleration `acc = ay`. If on pad and ay<0? At t0 positive. Clamp.
Integrate semi-implicit:
vx += ax*h; vy += ay*h; downrange += vx*h; alt += vy*h.
If alt < 0: alt=0; if vy<0 vy=0; maybe vx? no.
Need if rocket on pad and net vertical acceleration negative? It cannot go below. At t0 positive. After? no.
Need `state().vel`: speed = Math.hypot(vx,vy). `acc` net vertical acceleration. `pitch`. `speed` current time scale. `t`. `alt`.
Need speed auto: function currentSpeed(): if manualSpeed !== null return manualSpeed; return simTime < 10 ? 1 : 10. But if t exactly 10, 10. Reset manual=null. Keys set manual. Buttons. Need state speed. Note step(dt) should not use speed; render loop multiplies. Good.
Need paused boolean. Expose property? `window.__rocket = { reset, step, state, trail, paused: false }`. But if paused property primitive, setting window.__rocket.paused = true works. In render loop check `rocketApi.paused`. Need object. Could define `const rocketApi = { ... paused:false }`. But methods need access. Use object literal with getters? `paused` property. `state` returns speed. `trail` array. `reset` sets paused? maybe not. Need reset clears viewer choice. Should reset paused? likely false? Could set paused=false? Not specified. Maybe keep paused? "reset(): time 0, rocket on pad, trail emptied (keep same array object)" no mention paused. Keep paused as is? But if paused true, reset still. I'd set paused=false? Hmm. Better not change paused? Viewer may pause then reset. Not critical. Could leave paused unchanged. But initial false. We'll leave paused unchanged.
Need step uses substeps max .02. If dt huge, loop. Need avoid infinite if dt NaN? Could guard. `if (!Number.isFinite(dt) || dt <= 0) return;` But step(0) maybe no. Any dt. If dt negative? ignore. Use remaining. For each substep, compute. Need push trail once per step call at end. If dt huge, still one point. Good.
Need time scale auto changes at t=10. Render loop uses speed before step? It calls step(min(delta,1/30)*speed). If t crosses 10 during step, speed for that frame was 1, okay. Next frame 10. Good.
Need state speed current after step. Good.

Need render loop:
const clock = new THREE.Clock();
let elapsed=0;
renderer.setAnimationLoop(() => {
 const delta = Math.min(clock.getDelta(), 1/30); // but requirement step(min(delta,1/30)*speed). Use raw delta? They say min(delta,1/30). We can get delta and clamp.
 elapsed += delta; // real
 const speed = rocketApi.state().speed; // but state allocates. Could use getSpeed. Use state.
 if (!rocketApi.paused) rocketApi.step(Math.min(delta,1/30)*speed);
 updateVisuals(delta, elapsed);
 updateCamera(delta);
 updateSky();
 composer.render();
 if (!ready) { ready=true; window.__ready=true; }
});
Need first frame after render. Good.
But `clock.getDelta()` first call maybe large? clamp. Fine.
Need update visuals uses simDt = paused?0:Math.min(delta,1/30)*speed. But if step called, use same. For particles. Could compute before step. Use `const simDelta = rocketApi.paused ? 0 : Math.min(delta,1/30)*speed;`. Then step(simDelta). Update particles with simDelta. Good.
Need camera smoothing uses real delta (clamped). Even paused, camera can settle. Fine.
Need sky altitude from state. Use state each frame. Could avoid multiple state calls by `const st = rocketApi.state();`. But step changes. Do after step. Use st.
Need update rocket group position/rotation from physics. But physics state only alt, pitch, speed; need downrange x. State doesn't expose x. Need internal getWorldPosition. Could expose? Not required. We can maintain `rocketWorld` object updated in step. Or compute from state? Need x. Add internal `let downrange=0`. Render uses `getRocketPosition()` internal. Not exposed. Fine. `rocket.position.set(downrange, alt, 0)`. But trail points use x=downrange, y=alt, z=0. Good.
Need rocket center for camera. Compute `const p = rocket.position; const pitch = ...; center = new Vector3(p.x + Math.sin(pitch)*35, p.y + Math.cos(pitch)*35, 0)`. But if rocket group origin at base. Good.
Need camera desired:
const alt = st.alt;
const towerClear = smoothstep(80, 300, alt) maybe. At alt 80 tower height 90. Once clears. Use factor = smoothstep(100, 350, alt). At t? Rocket at 100m around 8s? Actually acceleration ~3, t=8 alt~96. So camera starts follow before 10. Good.
padCamPos = (65, 8, 105) maybe. But rocket at x=0. Camera looks at center. Chase offset = (55, 18, 75). Desired = center + offset. But at ground, center y=35, desired y=53, too high. Blend with pad. Use `desired.lerpVectors(padCamPos, chasePos, follow)`. But chasePos at alt 0 = (55,53,75), distance to center ~95. Pad cam (65,8,105) distance to center ~? 120. At liftoff low. Good. As follow increases, camera rises. Need camera not go below ground: y = max(2, desired.y). At high alt, fine.
Look target: padLook = (0,35,0) maybe center. chaseLook = center + (0,5,0). Lerp. Use camera.lookAt(smoothedTarget). Need smooth target vector.
Smoothing: `camera.position.lerp(desired, 1 - Math.exp(-delta*2.5))`; target lerp similarly. At high speed x30, rocket moves fast; camera lag could be large. Need follow quickly. Use factor 1-exp(-delta*4). At x30, rocket vertical speed maybe 1000 m/s, per frame 0.5s sim => 500m, camera lag huge. Need camera follow tightly. Use higher factor 8 or directly? Requirement smooth. At x30, need keep within 100m. If camera lags, not. Could compute desired based on current rocket and lerp with factor 1-exp(-delta*10). At 60fps, factor .15, lag ~ velocity*0.1s. At 1000m/s, 100m. Borderline. Use 15. Or use critically damped? Simpler: camera.position.lerp(desired, 1 - Math.exp(-delta*12)); target similar. At x30, okay. At liftoff smooth. Need camera within 100m. Offset length ~95. Lag adds. Could reduce offset to 80. Use offset (45,14,65) length 80.6. Good. At high speed lag maybe 80. Use factor 20. Smooth enough. Or set camera position directly to desired when follow>0.9? But smooth. Use `1 - exp(-delta*18)`.
Need camera near pad low. `padCamPos = (55, 6, 95)`, look at (0,32,0). Distance ~110. Good.
Chase offset = (45, 12, 65) length 80.6. Camera above center by 12, looking at center. Plume below visible. At high alt, see Earth. Good.
Need camera roll? no.
Need maybe camera FOV 55. At high alt, wide. Use 55.
Need near 0.5 far 20e6. With logarithmic.

Need update sky:
skyMesh.position.copy(camera.position); skyMat.uniforms.uAltitude.value = st.alt; sunDir. Stars opacity = smoothstep(70000,100000,alt). Maybe stars material opacity. At >100km 1. Need `stars.material.opacity = ...`; if ShaderMaterial? Use PointsMaterial transparent. Set opacity. `stars.visible = opacity>0.001`.
Need sky shader colors. Let's write GLSL.

Sky vertex:
varying vec3 vWorldPosition;
void main() {
 vec4 worldPosition = modelMatrix * vec4(position,1.0);
 vWorldPosition = worldPosition.xyz;
 gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
}
But if sky mesh position camera, modelMatrix includes. Direction = normalize(vWorldPosition - cameraPosition). Use built-in cameraPosition in fragment. Good.
Fragment:
uniform vec3 uSunDir; uniform float uAltitude; uniform vec3 uZenith; uniform vec3 uHorizon; uniform vec3 uGround;
varying vec3 vWorldPosition;
void main(){
 vec3 dir = normalize(vWorldPosition - cameraPosition);
 float h = dir.y;
 float up = max(h,0.0);
 vec3 sky = mix(uHorizon, uZenith, pow(up,0.55));
 // sun glow
 float sunDot = max(dot(dir, uSunDir),0.0);
 sky += vec3(1.0,0.75,0.45) * pow(sunDot, 64.0) * 0.8;
 sky += vec3(1.0,0.9,0.7) * pow(sunDot, 8.0) * 0.12;
 // horizon haze
 sky = mix(sky, uHorizon*1.05, exp(-abs(h)*12.0)*0.35);
 // below horizon
 if(h<0.0) sky = mix(uHorizon*0.7, uGround, smoothstep(0.0,-0.25,h)); // h negative
 // altitude fade to black
 float space = smoothstep(60000.0, 100000.0, uAltitude);
 sky = mix(sky, vec3(0.0), space);
 // maybe at high alt horizon blue line
 gl_FragColor = vec4(sky,1.0);
}
Need colors in linear? ShaderMaterial output linear? With OutputPass tone mapping. Colors set via new Color hex are sRGB? Three Color stores linear? In r152 color management, `new Color(0x...)` converts? Actually Color.setHex assumes SRGB and converts to linear if color management enabled? I think yes. Uniform vec3 gets linear. Fine.
Need `uZenith` 0x2a6fb0, horizon 0xcfe0ea, ground 0x2a2a2a. At high alt black. Good.
Need sun disc? Add `smoothstep(0.9995,0.9999,sunDot)` white. Could.

Earth shader:
SphereGeometry(R, 128, 64) maybe. Material ShaderMaterial side FrontSide? Camera outside sphere? Camera above top, outside sphere? The sphere is below, camera outside. FrontSide visible. Use side FrontSide. Vertex pass world pos, normal. Fragment:
uniform vec3 uSunDir; varying vec3 vWorldPos; varying vec3 vNormal;
float hash...
void main(){
 vec3 n = normalize(vNormal);
 vec3 p = vWorldPos;
 float dist = length(p.xz);
 float land = smoothstep(-30000.0, -10000.0, p.z); // z > -10000 land, z < -30000 ocean
 // maybe Florida peninsula: land if z > -20000 and dist < 250000
 land *= 1.0 - smoothstep(200000.0, 300000.0, dist);
 // add noise
 float n1 = sin(p.x*0.00013)*sin(p.z*0.00017);
 land = clamp(land + n1*0.15,0.0,1.0);
 vec3 ocean = vec3(0.02,0.12,0.22);
 vec3 landCol = mix(vec3(0.12,0.18,0.08), vec3(0.25,0.22,0.12), n1*0.5+0.5);
 vec3 col = mix(ocean, landCol, land);
 float diff = max(dot(n, uSunDir),0.0);
 col *= 0.25 + 0.9*diff;
 // atmospheric rim? 
 gl_FragColor = vec4(col,1.0);
}
Need sphere position (0,-R,0). But vWorldPos includes. Normal. At top, normal up. Good.
Need local ground plane at y=0. It may cover Earth top. At high alt, local plane visible. Fine.
Need ocean plane at y=-0.4, size 400000, position z=-200000? PlaneGeometry(400000,400000) rotated -π/2, position (0,-0.4,-200000)? It covers z from -400000 to 0. Land plane covers z -2000..20000. Overlap? Ocean starts at z=0 to -400000; land covers -2000..20000 at y=0, so land above ocean. Good. At z<-2000 ocean visible. Camera at +z looking -z. Good. Ocean plane 400km. At high alt, Earth sphere beyond. Need ocean material maybe MeshStandardMaterial color 0x1f4f6b, roughness .25, metalness .1. Add a subtle shader? Could use MeshPhysicalMaterial clearcoat. No env. Fine. Maybe add a large plane with vertex displacement? Not necessary.

Need land plane: PlaneGeometry(40000, 22000) rotated -π/2, position (0,0,9000) covers z=-2000..20000, x ±20000. Material map repeat. At high alt, 40km patch. Good.
Need roads: create several dark strips on land. Use PlaneGeometry(width,length) rotated, y=0.05. E.g. road along x at z=500, width 12 length 30000; road along z at x=300. Add. Low buildings: boxes around pad at distances 200-800. Use simple boxes with gray/white, roofs. Add maybe 20. Use seeded random. Avoid pad. Use MeshStandardMaterial. Cast shadows. Need roads and low buildings around. Good.
Need vegetation: InstancedMesh of IcosahedronGeometry(1,0) or Dodecahedron. 600 instances. Scatter within x ±3000, z -1500..5000, avoid pad radius 150 and roads? Simple. Scale 1-4m, y=scale*0.5. Color variations? InstancedMesh supports instanceColor. Use setColorAt. Material vertexColors? For InstancedMesh, material color white and instanceColor. Need `mesh.instanceColor!.needsUpdate`. Use MeshStandardMaterial({color:0xffffff, roughness:1}). Set colors green/brown. Good. Cast shadow maybe false for performance. Receive. At low camera, visible.
Need maybe grass patches? no.

Pad details:
- concrete pad: CylinderGeometry(65,65,1.2,64) at y=0.6? Top at 1.2. But rocket base at y=0? If pad top 1.2, rocket should sit at y=1.2. Physics alt 0 at pad. We can set rocket group y = alt + padTop? But state alt 0. Trail y = alt? Requirement world points. Could set world y = alt + 1.2. But physics alt is above pad. Simpler pad top at y=0.0? Use box from y=-1 to 0. Concrete pad top at 0. Rocket base at 0. Good. Cylinder height 2, position y=-1, top 0. Flame trench cut? Can't cut cylinder easily. Use box pad 140x2x140 at y=-1. Add dark trench box on top? If trench is a dark rectangle at y=0.02, rocket sits over. Add trench walls. Good.
- pad base: BoxGeometry(140,2,140) at y=-1, concrete.
- flame trench: BoxGeometry(14,0.2,100) at y=0.02, z=0? Dark. But rocket at center, trench under. Add side walls maybe boxes at x=±7.5, y=0.5, z=0 length 100. But rocket base at 0, walls may intersect. Fine.
- launch mount: maybe 4 hold-down clamps at radius 4, small boxes. Add.
- tower at x=14? Rocket radius 1.85, tower legs at x=12±3.5, z=±3.5. Height 95. Add. Umbilical arms from tower to rocket at y=20,40,60. Use beams. Need not collide.
- lightning masts at angles 0,120,240 radius 120, height 160. Build lattice. Use beam helper. Need maybe 3 masts. Each with 3 legs? Could simplify: central cylinder? Requirement lattice. Build 4 legs tapering? Use 3 legs at base radius 4, top radius 1, height 160, cross braces every 20. Use cylinders. 3 masts * (3 legs + 8*3 braces) ~99 beams. Fine. Add top sphere? no.
Need beam helper:
function makeBeam(a: THREE.Vector3, b: THREE.Vector3, radius: number, material: THREE.Material): THREE.Mesh {
 const dir = new THREE.Vector3().subVectors(b,a);
 const len = dir.length();
 const geom = new THREE.CylinderGeometry(radius, radius, len, 6, 1, false);
 const mesh = new THREE.Mesh(geom, material);
 mesh.position.copy(a).add(b).multiplyScalar(0.5);
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());
 mesh.castShadow = true; mesh.receiveShadow = true;
 return mesh;
}
Need avoid new Vector3 each? fine.
Tower group. Use metal material. Add platforms as boxes. Add arm beams.
Lightning masts: use group. For each angle, base at (cos*120,0,sin*120). But ocean behind -z; masts around. Build 3 legs from base offsets. Use local group positioned. Legs from (±3,0,±3) to (±1,160,±1). Cross braces at heights 20..140. Use beams between legs. Add. Good.
Need catenary wires? Could use Line from mast tops to ground? Maybe not.

Need sun shadows. DirectionalLight castShadow true. Shadow map size 2048. Camera bounds ±200. But tower/masts 160, pad. Set left/right ±250, top/bottom ±250, near 1, far 1000. Light position sunDir*500, target 0. At high alt, rocket outside shadow camera, no shadow. Fine. `light.shadow.bias = -0.0005`. Add.
Need ambient: HemisphereLight(0xbfd8ff,0x4a3f2a,0.6). At high alt maybe lower? Could update intensity based on alt? Not necessary. But space should be dark. Hemisphere light would light rocket even in space. Could reduce with altitude. In update, hemi.intensity = 0.6*(1-smoothstep(20000,100000,alt)*0.8). Directional sun remains. Good.
Need maybe ambient light? no.

Need postprocessing bloom. At high altitude, flame still. Bloom threshold. Need renderer.toneMappingExposure maybe 1.1. With OutputPass, set renderer.toneMapping = ACESFilmicToneMapping. OutputPass uses renderer.toneMapping? I think OutputPass shader includes tone mapping based on renderer? It has `toneMapping` uniform? Actually OutputPass applies tone mapping and color space conversion using renderer's toneMapping? It may use `renderer.toneMapping` in constructor? Let's recall three OutputPass: constructor() { this.material = new ShaderMaterial({ ... OutputShader }); } render(renderer, writeBuffer, readBuffer) { this.uniforms['toneMappingExposure'].value = renderer.toneMappingExposure; ... if (renderer.toneMapping === ...) define? } It handles. Fine.
Need composer setPixelRatio? EffectComposer has setPixelRatio. On resize, renderer.setPixelRatio; composer.setPixelRatio? It has setPixelRatio. Use.
Need `renderer.outputColorSpace = THREE.SRGBColorSpace;` default. Fine.

Need `window.__scene`, etc. Use `(window as any).__scene = scene;` etc. Need after first frame `__ready`. Good.
Need `window.__rocket` type any. Define interface? Could use `const rocketApi = {...}` and `(window as any).__rocket = rocketApi;`. Need methods reference. Fine.

Need strict TS. Be careful with possibly null, arrays. Use non-null assertions where needed. Avoid implicit any. Use types.

Let's outline code.

Imports:
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js'; // if using own sky, not needed. But requirement e.g. Sky addon or own. We can skip Sky import. But maybe use Sky? Own shader. No need.
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/ RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

Need maybe `RoomEnvironment`? no external. no.

Renderer:
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
document.body.appendChild(renderer.domElement);
document.body.style.margin='0'; etc. Need page no other HTML. Set body style overflow hidden, background black. Canvas display block.

Scene:
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xc8d8e4, 300, 20000);
camera = PerspectiveCamera(55, aspect, 0.5, 20000000);
camera.position.set(55,6,95);
Need camera lookAt.

Sun:
const sunDir = new THREE.Vector3(-0.35,0.45,-0.82).normalize();
const sun = new THREE.DirectionalLight(0xfff2e0, 3.0); // physically? intensity 3.
sun.position.copy(sunDir).multiplyScalar(500);
sun.castShadow = true; ...
scene.add(sun); scene.add(sun.target);
Hemi.

Textures functions. Need renderer for anisotropy maybe. Use `const maxAniso = renderer.capabilities.getMaxAnisotropy();`.

createCanvasTexture(size, draw): CanvasTexture. Need document.createElement('canvas'). Strict: canvas.getContext('2d')!.

Concrete:
const c = document.createElement('canvas'); c.width=c.height=512; const ctx=c.getContext('2d')!; fill #9a978f; for 20000 random pixels with alpha; draw cracks. texture.wrapS/T RepeatWrapping; repeat.set(8,8); colorSpace SRGB; anisotropy.
Ground similar repeat 60,60.
Marking: 512x1024. transparent. Draw flag: 13 stripes, blue canton, stars maybe. Text. Use `ctx.font = 'bold 90px Arial, sans-serif';` no external. `ctx.fillStyle='#1a1a1a'; ctx.fillText('FALCON', 40, 420);` etc. Need plane aspect. Maybe draw vertical? Let's draw flag at top, "FALCON 9" at y=300 and 420. Since plane 2.4x8, texture aspect 0.5, plane aspect 0.3, text may stretch. Fine.
Particle texture: 128 radial gradient center white alpha 1 to 0. Use for smoke/glow. For glow maybe same.

Materials.

Ground:
const groundMat = new MeshStandardMaterial({map: groundTex, roughness:1, metalness:0, color:0xffffff});
const land = new Mesh(new PlaneGeometry(40000,22000), groundMat); rotateX(-PI/2); position.set(0,0,9000); receiveShadow.
Ocean:
const oceanMat = new MeshPhysicalMaterial({color:0x1b4a63, roughness:0.28, metalness:0.05, clearcoat:0.6, clearcoatRoughness:0.2});
const ocean = new Mesh(new PlaneGeometry(400000,400000), oceanMat); rotateX(-PI/2); position.set(0,-0.6,-200000); receiveShadow? maybe.
Need ocean horizon behind pad. Good.

Earth sphere:
const earthGeo = new SphereGeometry(R, 128, 64); // 6371000
const earthMat = new ShaderMaterial({...});
const earth = new Mesh(earthGeo, earthMat); earth.position.set(0,-R-2,0); // top at -2? If position y=-R-2, top at -2. Local ground at 0. Good. But camera at y=100km, sphere top -2. Fine.
Need earth renderOrder? default. It is huge; local ground covers. At high alt, visible. Since sphere is opaque, depth. Good.
Potential issue: SphereGeometry radius 6.37e6 with camera far 20e6. Fine. But logarithmic depth. Good.
Need Earth material side FrontSide. Camera outside. Good.

Sky sphere:
const skyGeo = new SphereGeometry(500000, 32, 16);
const skyMat = new ShaderMaterial({side: BackSide, depthWrite:false, depthTest:false? If depthTest false, it draws over? renderOrder -2, depthTest false means always draws, but first. It will fill background. Good. But if depthTest false, it draws over nothing yet. Fine. Use depthWrite:false, depthTest:false. But then stars? renderOrder -1 with depthTest true? If sky depthTest false and no depth write, stars draw. Good. Set skyMesh.renderOrder=-2; frustumCulled=false.
Stars:
const starCount=2500; positions on sphere radius 400000. Need random. Use Float32Array. For each, random direction. Avoid below? all. PointsMaterial({color:0xffffff,size:1.6,sizeAttenuation:false,transparent:true,opacity:0,depthWrite:false,depthTest:true, blending:AdditiveBlending}); stars.renderOrder=-1; frustumCulled=false. But PointsMaterial size in pixels. At high DPI? size 1.6. Good. Maybe use vertex colors for varied. Could add color attribute. PointsMaterial vertexColors true. Use colors. Fine.
Need stars visible above 70km. Update opacity.

Lights.

Pad group:
concrete material. Add pad box. Trench. Tower. Masts. Roads/buildings/vegetation.

Need create tower. Use helper. Let's write functions inside.

`const metalMat = new THREE.MeshStandardMaterial({ color: 0x8b9096, metalness: 0.75, roughness: 0.38 });`
`const darkMetalMat = ...`
`const concreteMat = ...`

Beam helper uses `new THREE.CylinderGeometry(radius, radius, len, 6)`; if len 0? avoid.

Tower:
const tower = new THREE.Group(); tower.position.set(13,0,0);
const legOffsets = [new Vector3(-4,0,-4), ...]; height 95.
for each leg: beam(base, top, 0.35, metalMat). top offset maybe (-2,95,-2) etc. Taper.
for y=10; y<95; y+=10: connect four legs at that height with beams radius .18; diagonal braces on each face. Need compute points at height with taper. Function towerPoint(i,y): base offset * (1 - 0.4*y/95) + y. Use.
Add platforms at y=20,40,60,80: BoxGeometry(10,0.4,10) at y. Maybe.
Umbilical arms: from tower x=13-? to rocket x=0. At y=20,40,60. Beam from (13-4? actually tower left side x=9) to (2, y,0). Use radius .25. Add.
Tower group cast shadows? child meshes. Good.
Need tower not intersect rocket. Tower at x=13, legs x=9..17, rocket radius 1.85. Arm from x=9 to 2. Good.

Lightning masts:
function createMast(angle): group position (cos*120,0,sin*120). 3 legs? Use 4 legs at base ±3, top ±1.2, height 160. Cross braces every 20. Use metal. Add top small sphere? no. Add to scene.
Need maybe masts around pad but not in ocean? angles maybe 30°,150°,270°. Use radius 130. Good.

Roads:
const roadMat = new MeshStandardMaterial({color:0x2b2b2b, roughness:0.9});
function addRoad(x,z,w,l,rotY) plane. Use PlaneGeometry(w,l), rotateX(-PI/2), rotateY? Actually plane after rotateX lies XZ. To orient along z, PlaneGeometry(width,length) with width x, length y -> after rotateX, length along z. Position. For road along x, rotateZ? Use mesh.rotation.y = rotY. Simpler create PlaneGeometry(length,width) and rotate. We'll add two.
Buildings:
for i 0..20: random x,z around, avoid pad radius 180. BoxGeometry(w,h,d), position y=h/2. Material light gray. Add roof maybe. Use seeded random? Math.random. Fine. Cast shadows.
Vegetation:
InstancedMesh count 700. Geometry IcosahedronGeometry(1,0). Material MeshStandardMaterial({color:0xffffff, roughness:1}). For each, random x ±4000, z -1500..6000, avoid pad radius 160 and roads? no. scale 1-4. y=scale*0.5. Matrix compose. Color set HSL green. Need `const dummy = new THREE.Object3D();` set position, scale, rotation. `dummy.updateMatrix(); mesh.setMatrixAt(i,dummy.matrix);` `mesh.setColorAt(i, color)`. After loop, instanceMatrix.needsUpdate, instanceColor!.needsUpdate. `mesh.receiveShadow = true;` maybe cast false.

Rocket:
function createRocket(): Group. Use materials. Need body cylinder. CylinderGeometry(radius,radius,height,32). Position y. Add.
Nozzles: 9. For i 0..8: if i==0 center else angle. radius 0.32, height 1.2. CylinderGeometry(0.28,0.5,1.2,12,1,true) maybe openEnded true. Material dark. Position y=0.6. Add. Maybe inner glow? no.
Engine section: CylinderGeometry(1.85,1.85,3.8,32) y=3.1? from 1.2 to 5.0 center 3.1. dark metal.
Main body: CylinderGeometry(1.85,1.85,47,32) y=28.5? from 5 to 52 center 28.5. white.
Interstage: CylinderGeometry(1.86,1.86,5,32) y=54.5 (52-57). dark band. Add thin rings at 52 and 57 maybe torus? Use CylinderGeometry radius 1.88 height .3 at y=52,57 dark.
Fairing: LatheGeometry points. Need points from bottom to top? LatheGeometry rotates points around Y. Points array Vector2(radius,y). Use points: (1.85,57),(1.85,62),(1.7,64),(1.3,66.5),(0.7,68.5),(0.0,70). LatheGeometry(points,32). Position? Points y absolute. Mesh at 0. Good. White. Need cap? Lathe with radius 0 at top closes. Bottom open but body covers. Good.
Markings: PlaneGeometry(2.4,8) at (0,43,1.86). Material map markingTex transparent, roughness .6, metalness 0.0, polygonOffset maybe. Add. Another at z=-1.86 rotation y=PI. Maybe x sides? Add at x=1.86 rotation y=PI/2? Could. Camera from +x,+z sees front and side. Add side at x=1.86, rotation y=PI/2? Plane default +z; rotate y=PI/2 makes normal +x. Position x=1.86. Add. Another -x. Good.
Maybe add "9" etc. Fine.
Rocket group cast shadows. Need traverse set castShadow/receiveShadow for meshes except plume. Use after creation. But plume additive shouldn't cast. We can set before adding plume. Create body group, traverse. Then add plume.
Plume:
const plumeGroup = new THREE.Group(); plumeGroup.position.y = 0.0; rocket.add(plumeGroup).
Core material ShaderMaterial. Need uniforms. Use `transparent:true, depthWrite:false, blending:AdditiveBlending, side:DoubleSide`.
Vertex shader pass uv. Fragment:
uniform float uTime; uniform float uIntensity; varying vec2 vUv;
void main(){
 float y = vUv.y; // 1 top? Need verify CylinderGeometry UV. In Three CylinderGeometry, v = 1 - (iy / heightSegments)? Let's check. For side, `uvs.push( u, 1 - v )` where v = iy/heightSegments. iy=0 top? Actually generate torso: for y=0..heightSegments, v = y/heightSegments; vertex.y = -v*height + halfHeight; so y=0 top, v=0; uv v=1. So top v=1, bottom v=0. Good.
 float a = smoothstep(0.0,0.85,y); // stronger top
 float flicker = 0.85 + 0.15*sin(uTime*40.0 + y*20.0);
 vec3 col = mix(vec3(1.0,0.35,0.05), vec3(1.0,0.95,0.75), pow(y,2.0));
 gl_FragColor = vec4(col * (1.2+...), a*uIntensity*flicker);
}
Need alpha maybe. Use `gl_FragColor = vec4(col, a * uIntensity * flicker);` Additive uses alpha? Additive blending src alpha? With Additive, color * alpha? Three Additive uses src alpha? It uses SrcAlpha, One. So alpha matters. Good.
Core cone: CylinderGeometry(0.55, 2.2, 1, 16, 1, true) height 1, position y=-0.5, scale. Actually top radius 0.55 at y=+0.5, bottom 2.2 at -0.5. Group scale y length. Add.
Outer cone: CylinderGeometry(1.0,4.0,1,16,1,true) with more orange, opacity lower. Add.
Maybe inner white cone: CylinderGeometry(0.3,1.0,1,12,1,true). Add.
Glow sprite: SpriteMaterial map particleTex, color 0xffd9a0, blending Additive, depthWrite false, transparent. Sprite scale (12,12,1), position y=-1. Add.
Mach diamonds: create 5 sprites with scale 2,2, position y=-0.15 - i*0.12? Since group scaled, positions scale. Use small. Material additive. Add. Maybe use same texture. They will be scaled by group. Good.
Plume group scale set each frame: length = 14 + Math.min(80, alt*0.0008?) At alt 100km, 14+80=94. Width = 1 + Math.min(3, alt/30000). `plumeGroup.scale.set(width, length, width)`. But child sprite scale gets multiplied; glow huge. Maybe separate glow not in scaled group? Could add glow to rocket separately and update. Simpler: plumeGroup scale affects all. Glow scale 12*width, y length? Sprite position y=-1*length, scale 12*width? Actually sprite scale is local, parent scale x/y/z. Sprite always faces camera but scale x/y affected. At length 94, glow at y=-94, scale y=12*94 huge. Bad. Need separate glow. Create plumeGroup for cones only, and glow sprite as child of rocket at y=-2, update position/scale separately. Mach diamonds maybe separate group with positions updated. Simpler:
- plumeCones group scale (width,length,width).
- glow sprite child rocket, position y=-2, scale set (10+width*4, 10+width*4,1).
- diamonds group child rocket, positions y=-length*0.2 etc, scale. Update each frame. Could create 5 sprites and set positions.
Need plume length used. Good.
Plume cones: core/outer. `plumeCones.scale.set(width,length,width)`. Since geometry height 1 centered -0.5. Good.
Glow sprite at y=-1.5. Scale 15.
Diamonds: for i 0..4, sprite position y = -length*(0.18 + i*0.12), scale 2.5 - i*0.2. But if length 14, positions -2.5..-9. Good. At high length 94, spread. Fine.
Need point light at y=-2. `plumeLight = new PointLight(0xffb060, 0, 500, 2);` Add to rocket. Update intensity = throttle * (2500 + flicker*1500) maybe. At high alt, still. Need physically correct? Three r155 uses physically correct lights; PointLight intensity in candela. 2500 cd at 10m gives 25 lux, okay. At pad, distance 20m, 6 lux. Might be dim. Use 20000. Let's set 15000. With ACES. `distance=600`. At 100m, 1.5 lux. Fine. Use 20000. Flicker.
Need `plumeLight.castShadow=false`.

Rocket group position. Add to scene.

Particles:
Need create smoke system. Use BufferGeometry with position, aSize, aOpacity, aColor. ShaderMaterial. Need arrays. Count maybe 500. Use dynamic. Initialize all opacity 0, positions far? Set y=-1000. Spawn.
Shader:
vertex:
attribute float aSize; attribute float aOpacity; attribute vec3 aColor;
varying float vOpacity; varying vec3 vColor;
void main(){
 vec4 mv = modelViewMatrix * vec4(position,1.0);
 gl_PointSize = min(220.0, aSize * (300.0 / max(1.0, -mv.z)));
 gl_Position = projectionMatrix * mv;
 vOpacity = aOpacity; vColor = aColor;
}
fragment:
varying float vOpacity; varying vec3 vColor;
void main(){
 vec2 c = gl_PointCoord - vec2(0.5);
 float d = length(c);
 float a = smoothstep(0.5, 0.05, d) * vOpacity;
 if(a < 0.01) discard;
 gl_FragColor = vec4(vColor, a);
}
Need `transparent:true, depthWrite:false, depthTest:true, blending:NormalBlending`. Points frustumCulled=false.
Particle data arrays: positions Float32Array, sizes, opacities, colors. Velocities Float32Array, ages, lifes. Spawn accumulator. `const MAX_SMOKE=600;`
Initialize ages = 1e9, lifes=1, positions y=-1000.
Spawn function:
function spawnSmoke(count: number, intensity: number) { for ... find dead? Use ring index. Set age=0, life=6+rand*8, position at trench exit. side = Math.random()<0.5?-1:1; z = side*(45+rand*10); x=(rand-0.5)*10; y=1+rand*3. Velocity: x=(rand-0.5)*4; y=1+rand*3; z=side*(8+rand*18). Size=8+rand*14. Color white/gray. Opacity 0. }
Need spawn rate based on throttle and alt. In updateSmoke(simDelta, throttle, alt):
if simDelta>0:
 spawnAcc += simDelta * (80 + 120*throttle) * (alt<3000?1:0); while spawnAcc>1 spawn.
But at t=0 throttle 1. At high alt no. At reset clear.
Update each particle:
if age<life:
 age += dt;
 pos += vel*dt;
 vel.y += (2.0 - vel.y*0.15)*dt; // buoyancy
 vel.x *= exp(-0.15dt); vel.z *= exp(-0.15dt);
 // turbulence
 pos.x += Math.sin(age*2+ i)*0.2*dt; etc.
 size = baseSize * (1 + age*0.35);
 opacity = smoothstep(0,0.4,age) * (1 - age/life) * 0.55;
 color maybe white.
else opacity=0.
Need update attributes needsUpdate.
But if paused, simDelta=0, no update. Good. At reset, clear all.
Need spawn at t=0? render loop first frame simDelta maybe 0.016, throttle 1, spawn. Good.

Contrail:
Need create line and points. Use max 20000. But BufferGeometry positions for line and points can share? Use same BufferAttribute? Could create one geometry for line, one for points? They can share attribute. Create `trailGeo = new BufferGeometry(); trailPosAttr = new BufferAttribute(new Float32Array(MAX*3),3); trailPosAttr.setUsage(DynamicDrawUsage); trailGeo.setAttribute('position', trailPosAttr); trailGeo.setDrawRange(0,0);` Line uses. Points can use same geometry? Points with PointsMaterial map. Yes same geometry. Add both to scene. But line and points share drawRange. Good. Points material size 8, map particleTex, transparent, opacity .18, depthWrite false, sizeAttenuation true, color white. Line material. Both frustumCulled=false.
Need visual trail data arrays: `const visualTrail: {x:number;y:number;z:number;age:number}[] = [];` But max. On update:
const trail = rocketApi.trail;
if (trail.length < visualTrail.length) visualTrail.length=0; // reset
for (let i=visualTrail.length; i<trail.length; i++) { const p=trail[i]; visualTrail.push({x:p.x,y:p.y,z:p.z,age:0}); }
if (visualTrail.length>MAX) visualTrail.splice(0, visualTrail.length-MAX); // but then indices? fine.
for each p: p.age += dt; const drift = p.age * 0.6; positions[i*3]=p.x + drift*0.7; y=p.y; z=p.z + drift*0.2; 
But if we splice, visualTrail length changes; okay. Need if trail length > MAX, we only keep last MAX. But sync loop from visualTrail.length to trail.length would add all new each frame? Suppose visualTrail length MAX, trail length MAX+1, loop adds one then splice removes one, length MAX. Next frame trail length MAX+2, visualTrail length MAX, loop adds two? It will add from MAX to MAX+1 (two new) but one of those was already added? Actually after splice, visualTrail contains last MAX points, corresponding to trail indices 1..MAX+1. Next frame trail length MAX+2, visualTrail length MAX, loop adds indices MAX and MAX+1? Wait visualTrail length is MAX, but it represents last MAX of previous trail (indices 1..MAX+1). The next new index is MAX+2? The loop uses i=visualTrail.length (MAX) to trail.length-1 (MAX+1) -> adds trail[MAX] and trail[MAX+1], but trail[MAX] is already in visualTrail? This is wrong because visualTrail no longer aligns with trail indices after splice. Need track `syncedCount` separately. Use `let syncedTrailCount=0;` On reset if trail.length<synced set 0. While synced < trail.length: push trail[synced], synced++. If visualTrail length > MAX, remove oldest but synced remains. Good. But if reset trail length 0, synced=0. If trail length grows, add. If trail length less (reset), reset. Good.
Need if visualTrail splice, no issue. Use synced count. On reset, `syncedTrailCount=0; visualTrail.length=0;`.
Update positions for visualTrail. DrawRange count = visualTrail.length. Need set attr needsUpdate. For line and points. Good.
Need if trail points one per step, at x30 many. Max 20000. Fine.
Need drift: age in seconds real. Use dt. At high speed, old points drift. Good.
Need contrail opacity maybe based on altitude? White. At ground, visible. Use line opacity .55, points .2. At high alt, contrail should stay. Fine.

Camera update:
Need `const camTarget = new THREE.Vector3(0,35,0);` smooth.
function updateCamera(dt, st) {
 const alt=st.alt; const pitch=st.pitch;
 const center = new Vector3(downrange + Math.sin(pitch)*35, alt + Math.cos(pitch)*35, 0);
 const follow = smoothstep(80, 350, alt); // 0 at 80, 1 at 350
 const padPos = new Vector3(55,6,95);
 const chaseOffset = new Vector3(45,12,65);
 const chasePos = center.clone().add(chaseOffset);
 const desired = padPos.clone().lerp(chasePos, follow);
 desired.y = Math.max(2, desired.y);
 const padLook = new Vector3(0,35,0);
 const chaseLook = center.clone().add(new Vector3(0,4,0));
 const desiredTarget = padLook.lerp(chaseLook, follow);
 const k = 1 - Math.exp(-dt*18);
 camera.position.lerp(desired, k);
 camTarget.lerp(desiredTarget, k);
 camera.lookAt(camTarget);
}
Need at t=0 camera initial set to padPos. camTarget initial. Good.
At high alt, follow 1, camera = center+offset. Distance 80. Good.
Need camera not below pad. desired y max 2. At pad, 6.
Need maybe camera collision with tower? no.

Sky update:
skyMesh.position.copy(camera.position);
skyMat.uniforms.uAltitude.value = alt;
const starOpacity = smoothstep(70000,100000,alt);
(stars.material as THREE.PointsMaterial).opacity = starOpacity;
stars.visible = starOpacity > 0.001;
Maybe skyMat uniforms sun. Set once.
Need earth material sun. Set once.
Need fog update:
const fog = scene.fog as THREE.Fog;
const high = smoothstep(20000,100000,alt);
fog.color.copy(paleFog).lerp(spaceFog, high);
fog.near = 300 + high*100000;
fog.far = 20000 + high*2000000;
Need `paleFog = new Color(0xc8d8e4)`, `spaceFog = new Color(0x05070d)`.
Need hemi intensity update.
Need sun? no.

Need update rocket:
rocket.position.set(downrange, alt, 0);
rocket.rotation.z = -pitch;
But if rocket group origin at base, rotation around base. Good.
Need plume:
const throttle = getThrottle(); // 1 during burn, 0 after. But at t=200 exactly 0. Use internal `throttleLevel`.
const flicker = 0.85 + 0.15*Math.sin(elapsed*47.0) + 0.05*Math.sin(elapsed*91.0);
const length = 14 + Math.min(90, alt*0.0009) maybe at 100km 104. Use 14 + Math.min(90, alt*0.0008) => 94. Width = 1 + Math.min(3.5, alt/25000). At 100km 5.0? cap 3.5. Good.
plumeCones.visible = throttle>0.01;
plumeCones.scale.set(width, length, width);
coreMat.uniforms.uTime.value = elapsed; uIntensity = throttle * (1.2+flicker*0.4);
outerMat...
glow.visible = throttle>0.01; glow.position.y = -2; const gs = (10 + width*5) * (0.9+0.2*flicker); glow.scale.set(gs,gs,1); (glow.material as SpriteMaterial).opacity = throttle*(0.8+0.2*flicker);
diamonds visible; for each sprite position y = -length*(0.18+i*0.13); scale = (2.8 - i*0.25)*(0.8+0.2*flicker); material opacity? SpriteMaterial per diamond? Could share material but opacity same. Use one material. Scale. Good.
plumeLight.intensity = throttle * (18000 + 8000*flicker); plumeLight.position.y = -2.
Need if paused? flicker uses elapsed real, so flame flickers while paused. Fine? Maybe paused should freeze? Not specified. Could use simTime for flicker. Use simTime to freeze. But elapsed for camera. Use `simTime` for flame. Better. `const flicker = ... simTime`. If paused, no flicker. Good.
Need plume length based on alt. Good.

Need smoke update uses throttle and alt. At t=0 throttle 1. `updateSmoke(simDelta, throttle, alt)`. If simDelta 0 no. Need spawn at pad. Good.
Need contrail update uses real dt? If paused, maybe still drift. Use dt. Fine.

Need update speed overlay. Could update every frame. `speed = st.speed`. `manualSpeed` etc. Need buttons active. Use DOM. Create overlay:
const overlay = document.createElement('div'); style cssText = `position:fixed; left:12px; top:12px; ...`; Need no external. Use monospace. Add innerHTML? Could use textContent. Need buttons. Use document.createElement. Simpler overlay.innerHTML = `...`; but strict no issue. Need event listeners. Use buttons with data-speed. Use `overlay.querySelectorAll<HTMLButtonElement>('button')`. Need type. `const speedButtons = Array.from(overlay.querySelectorAll('button'));` Type inferred HTMLButtonElement? querySelectorAll('button') returns NodeListOf<HTMLButtonElement> if literal. Good.
Need display elements: `const timeEl = overlay.querySelector('#time') as HTMLElement;` etc. Use IDs.
CSS: background rgba(0,0,0,0.55), color white, padding, border radius, font 12px monospace, pointer-events auto. Buttons.
Need keydown:
window.addEventListener('keydown', (e) => {
 if (e.key==='1') setManualSpeed(1);
 else if (e.key==='2') setManualSpeed(10);
 else if (e.key==='3') setManualSpeed(30);
});
Need setManualSpeed updates manualSpeed and button active. But manualSpeed variable in rocket API closure. Define `let manualSpeed: number | null = null;` before. `function setManualSpeed(v:number){ manualSpeed=v; updateSpeedButtons(); }`. Reset sets null. Need buttons event.
Need state speed uses manualSpeed. Good.
Need overlay update:
time format T+ mm:ss maybe. `const t = st.t; const mins = Math.floor(t/60); const secs = t%60;` Show `T+ ${mins.toString().padStart(2,'0')}:${secs.toFixed(1).padStart(4,'0')}`? Simpler `T+ ${t.toFixed(1)} s`. Requirement T+ time. Use `T+ 00:12.3`. Altitude km `st.alt/1000`. Velocity `st.vel`. Speed `x${st.speed}`.
Need update only if changed? every frame okay. Use textContent.
Need show mission data. Good.

Need window resize:
function onResize() {
 const w=window.innerWidth, h=window.innerHeight;
 camera.aspect=w/h; camera.updateProjectionMatrix();
 renderer.setSize(w,h);
 composer.setSize(w,h);
 bloomPass.setSize? composer handles? UnrealBloomPass setSize called by composer. Maybe.
}
window.addEventListener('resize', onResize);
Need renderer pixel ratio maybe on resize? setPixelRatio again? Could. `renderer.setPixelRatio(Math.min(devicePixelRatio,2)); composer.setPixelRatio(...)`? EffectComposer has setPixelRatio. On resize, call. But if setPixelRatio after setSize? Use renderer.setPixelRatio then setSize. composer.setPixelRatio then setSize. Good.
Need initial composer:
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene,camera));
const bloomPass = new UnrealBloomPass(new Vector2(w,h), 0.9, 0.6, 0.85);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());
Need `composer.setSize(w,h)`.
Need maybe renderer.setClearColor? scene background? Sky covers. Set scene.background = new Color(0x000000). But sky. Fine.

Need first frame ready. In loop after composer.render. Set window.__ready. Need maybe `let firstFrame = true;`.
Need expose:
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__rocket = rocketApi;
Need `__rocket` before loop. Good.

Need `window.__rocket` methods. Define interface? Could just object. Need methods refer to variables declared before. We need order: physics variables and functions first, then rocketApi. But rocketApi used in render loop. Fine.

Let's write physics section early after constants. Need `trail` array. `const trail: {x:number;y:number;z:number}[] = [];` Expose same. `const rocketApi = { reset, step, state, trail, paused: false };` But methods need `paused`? no. `reset` uses manualSpeed. `state` uses manualSpeed. Need manualSpeed declared before. Good.
Need `getThrottle` internal used visuals. Could compute from simTime. `function currentThrottle(): number { return simTime < BURN_TIME ? 1 : 0; }` But thrust cap? Throttle is 1 during burn. Good.
Need `currentMass`. `currentThrust`. For state maybe not.
Need `pitchAt(t)`.
Need `step`:
function step(dt: number): void {
 if (!Number.isFinite(dt) || dt <= 0) return;
 let remaining = dt;
 while (remaining > 1e-9) {
   const h = Math.min(0.02, remaining);
   // compute at current time
   const m = massAt(simTime);
   const T = thrustAt(simTime, m);
   const p = pitchAt(simTime);
   const g = g0 * Math.pow(R/(R+alt),2);
   const aT = T/m;
   const ax = aT*Math.sin(p);
   const ay = aT*Math.cos(p) - g;
   vx += ax*h;
   vy += ay*h;
   downrange += vx*h;
   alt += vy*h;
   if (alt < 0) { alt=0; if (vy<0) vy=0; }
   simTime += h;
   remaining -= h;
   // maybe if simTime crosses burn end, next substep T=0.
 }
 const p = pitchAt(simTime);
 trail.push({x:downrange, y:alt, z:0});
}
Need acceleration state at current after step. `state()` compute current g, T, p, ay. But if after burn, T=0, ay=-g. Good. `acc` net vertical. If on pad? after reset t0, T positive. Good.
Need `state()` returns speed. `const speed = manualSpeed !== null ? manualSpeed : (simTime < 10 ? 1 : 10);`
Need `vel` maybe Math.hypot(vx,vy). Could also include vertical? Spec exact keys maybe extra okay. Return `{ t: simTime, alt, vel: Math.hypot(vx,vy), acc, pitch, speed }`. Good.
Need `reset`:
simTime=0; alt=0; downrange=0; vx=0; vy=0; trail.length=0; manualSpeed=null; // paused? leave. 
Need `paused` property. In object literal `paused: false`. But if we reassign? no.
Need `window.__rocket = rocketApi`.
Need `state().speed` after reset 1. Good.

Potential issue: `step(dt)` with dt any, if dt huge e.g. 1e9, loop 50 million substeps, freeze. "any dt" but reasonable. Could cap? No, must advance. Could use while. Fine.
Need fixed substep at most .02. Good.
Need mass linearly from m0 to dry during burn. At t>=200 dry. `const u = Math.min(1, t/BURN_TIME); return m0 + (dry-m0)*u;` At t=200 dry. Good.
Thrust: `if (t >= BURN_TIME) return 0; const m=massAt(t); return Math.min(1.3*m0*g0, 3*m*g0);` At t=0 1.3. Good.
Need pitch never decreases. `if (t <= 10) 0; if (t < 150) smooth; return 0.5;` Good. At t=150 0.5. Never decreases. Good.
Need gravity uses alt. Good.
Need horizontal acceleration. Good.
Need rocket cannot go below pad. Clamp. Good.
Need trail one per step call. If step called with dt>0. Good. If reset then step. Good.
Need state acc after step maybe at current. Good.

Need update visuals use internal `downrange`, `alt`, `simTime`, `currentThrottle`. Since same module. Good.

Need smoke spawn and update. Let's detail arrays.

```
const MAX_SMOKE = 700;
const smokePositions = new Float32Array(MAX_SMOKE*3);
const smokeSizes = new Float32Array(MAX_SMOKE);
const smokeOpacities = new Float32Array(MAX_SMOKE);
const smokeColors = new Float32Array(MAX_SMOKE*3);
const smokeVel = new Float32Array(MAX_SMOKE*3);
const smokeAge = new Float32Array(MAX_SMOKE);
const smokeLife = new Float32Array(MAX_SMOKE);
const smokeBaseSize = new Float32Array(MAX_SMOKE);
let smokeCursor=0;
let smokeAccumulator=0;
for i: smokeAge[i]=1e9; smokeLife[i]=1; smokePositions[i*3+1]=-1000;
```
Geometry attributes. Need `smokeColors` set white. `smokeColorAttr`.
`smokeGeo.setAttribute('position', new BufferAttribute(smokePositions,3).setUsage(DynamicDrawUsage));` etc. `smokePoints = new Points(smokeGeo, smokeMat); smokePoints.frustumCulled=false; scene.add`.
Need update attributes each frame:
`smokePosAttr.needsUpdate = true;` etc. Need keep references.
Spawn:
```
function spawnSmokeParticle(intensity: number) {
 const i = smokeCursor; smokeCursor = (smokeCursor+1)%MAX_SMOKE;
 const side = Math.random()<0.5?-1:1;
 smokeAge[i]=0;
 smokeLife[i]=5+Math.random()*9;
 smokePositions[i*3] = (Math.random()-0.5)*12;
 smokePositions[i*3+1] = 1+Math.random()*4;
 smokePositions[i*3+2] = side*(42+Math.random()*14);
 smokeVel[i*3] = (Math.random()-0.5)*5;
 smokeVel[i*3+1] = 1+Math.random()*4;
 smokeVel[i*3+2] = side*(10+Math.random()*22)*intensity;
 smokeBaseSize[i] = 6+Math.random()*16;
 smokeSizes[i]=smokeBaseSize[i];
 smokeOpacities[i]=0;
 const shade=0.75+Math.random()*0.25;
 smokeColors[i*3]=shade; ... maybe slightly warm.
}
```
Need intensity maybe throttle. At t0. Spawn rate `smokeAccumulator += simDelta * (60 + 140*throttle) * (alt < 2500 ? 1 : 0);` At 60fps x1, ~3 per frame. 700 particles life ~10s, okay. At x10, 30 per frame, 700 fills. At x30, 90 per frame. Fine. Could cap.
Update:
```
function updateSmoke(dt:number, throttle:number, altitude:number) {
 if (dt>0) {
   const rate = altitude < 3000 ? (50 + 150*throttle) : 0;
   smokeAccumulator += dt*rate;
   while (smokeAccumulator >= 1) { spawnSmokeParticle(throttle); smokeAccumulator -=1; }
 }
 for i:
   if (smokeAge[i] < smokeLife[i]) {
      smokeAge[i]+=dt;
      const t=smokeAge[i];
      smokePositions[i*3] += smokeVel[i*3]*dt;
      ...
      smokeVel[i*3+1] += (2.2 - smokeVel[i*3+1]*0.18)*dt;
      smokeVel[i*3] *= Math.exp(-0.12*dt);
      smokeVel[i*3+2] *= Math.exp(-0.12*dt);
      // turbulence
      smokePositions[i*3] += Math.sin(t*1.7 + i)*0.35*dt;
      smokePositions[i*3+2] += Math.cos(t*1.3 + i*0.7)*0.35*dt;
      const lifeT = t/smokeLife[i];
      smokeSizes[i] = smokeBaseSize[i]*(1+lifeT*2.2);
      smokeOpacities[i] = Math.min(1, t*2.0) * (1-lifeT) * 0.55;
   } else { smokeOpacities[i]=0; }
```
Need if dt=0, still update opacities? no. At reset, clear. `resetSmoke()` sets age=1e9, opacities=0, positions y=-1000, accumulator=0. Need call on reset? But rocketApi.reset defined before smoke arrays? Function hoisting? We can define resetSmoke later? Function declarations hoisted. But smoke arrays const not initialized when reset called? reset called after init. Fine. But rocketApi.reset closure can call resetSmoke defined later (function declaration hoisted). However `smokeAge` const in TDZ until initialized; reset not called before. Fine. But if we define rocketApi before smoke arrays, reset function references resetSmoke which references smoke arrays; okay at call time. But resetSmoke function declaration hoisted. Good. But `trail` etc. Fine.
Need on reset also reset visual trail synced count. But synced variables declared later. reset function can call `resetVisualTrail()` function declaration. Fine.
Need if reset called before visual arrays initialized? Not until after script. Fine.
Need `rocketApi.reset` call `resetSmoke(); resetVisualTrail();` But resetSmoke defined later. Function declarations hoisted. Good.

Need `resetVisualTrail`:
```
function resetVisualTrail() {
 visualTrail.length=0;
 syncedTrailCount=0;
 trailPosAttr.needsUpdate = true;
 trailGeo.setDrawRange(0,0);
}
```
But trailPosAttr const declared later. Function called after. Fine.
Need `visualTrail` const declared later. Fine.

Potential issue: `rocketApi` object literal uses `reset` function declaration. Fine.

Need `updateContrail(dt)`:
```
const trail = rocketApi.trail;
if (trail.length < syncedTrailCount) { visualTrail.length=0; syncedTrailCount=0; }
while (syncedTrailCount < trail.length) {
 const p = trail[syncedTrailCount];
 visualTrail.push({x:p.x,y:p.y,z:p.z,age:0});
 syncedTrailCount++;
}
if (visualTrail.length > MAX_TRAIL) visualTrail.splice(0, visualTrail.length-MAX_TRAIL);
for (let i=0;i<visualTrail.length;i++){
 const p=visualTrail[i]; p.age += dt;
 const drift = p.age*0.7;
 trailPositions[i*3] = p.x + drift*0.8;
 trailPositions[i*3+1] = p.y;
 trailPositions[i*3+2] = p.z + drift*0.25;
}
trailPosAttr.needsUpdate = true;
trailGeo.setDrawRange(0, visualTrail.length);
```
Need if dt=0, ages no. Good.
Need line and points visible if count>1. `trailLine.visible = visualTrail.length>1; trailPoints.visible = visualTrail.length>1;`
Need `trailGeo.computeBoundingSphere`? frustumCulled false. Good.
Need max trail 20000. At x30 200s 6000. Fine.

Need sky and earth shaders. Need ensure GLSL compiles. Use `cameraPosition` built-in in ShaderMaterial? Yes. In vertex, `modelMatrix`, `modelViewMatrix`, `projectionMatrix` built-in. In fragment, `cameraPosition` built-in. Good.
Sky fragment uses `uAltitude`. Need `smoothstep` with floats. Good.
Earth fragment uses `vWorldPos`, `vNormal`. Need normal matrix? `vNormal = normalize(mat3(modelMatrix) * normal);` Since sphere no non-uniform scale. Good.
Earth vertex:
```
varying vec3 vWorldPos;
varying vec3 vNormal;
void main(){
 vec4 wp = modelMatrix * vec4(position,1.0);
 vWorldPos = wp.xyz;
 vNormal = normalize(mat3(modelMatrix) * normal);
 gl_Position = projectionMatrix * viewMatrix * wp;
}
```
Use `viewMatrix` built-in. Good.
Earth fragment:
```
uniform vec3 uSunDir;
varying vec3 vWorldPos;
varying vec3 vNormal;
void main(){
 vec3 n = normalize(vNormal);
 float dist = length(vWorldPos.xz);
 float land = smoothstep(-35000.0, -12000.0, vWorldPos.z);
 land *= 1.0 - smoothstep(180000.0, 320000.0, dist);
 float n1 = sin(vWorldPos.x*0.00021)*sin(vWorldPos.z*0.00017);
 land = clamp(land + n1*0.18, 0.0, 1.0);
 vec3 ocean = vec3(0.015,0.09,0.16);
 vec3 landCol = mix(vec3(0.08,0.13,0.05), vec3(0.22,0.19,0.10), n1*0.5+0.5);
 vec3 col = mix(ocean, landCol, land);
 float diff = max(dot(n, normalize(uSunDir)),0.0);
 col *= 0.18 + 0.95*diff;
 // subtle atmosphere rim? 
 gl_FragColor = vec4(col,1.0);
}
```
Need at top, vWorldPos.z near 0, land smoothstep(-35000,-12000,0)=1, dist small => land. So top is land. Ocean at z<-35000. Good. But local ocean plane covers z<-2000 at y=-0.6, so from ground ocean. Earth sphere top land under local ground. At high alt, Earth top land around pad, ocean beyond z<-35km. Florida coast. Good.
Need Earth sphere top at y=-2. Local ground at 0 covers. At high alt, the local land plane 40km and Earth land. Fine.
Need maybe Earth sphere visible through ocean plane? Ocean plane at y=-0.6 above Earth top -2, covers z<-2000. Good.

Need sky sphere radius 500000. At camera altitude 100km, sky sphere centered camera. Earth sphere extends beyond, but sky depthTest false renderOrder -2. It draws first, no depth. Earth draws over. Stars renderOrder -1 depthTest true? If sky depthTest false no depth, stars draw. Earth draws after stars? Render order: sky -2, stars -1, opaque 0. Earth opaque 0. Stars depthTest true but depth buffer empty (sky no depth), so stars draw. Earth then draws over stars where Earth. Good. But transparent objects (smoke, plume) render after opaque. Fine.
Need stars at radius 400000, camera far 20e6. Good.
Need sky sphere position camera, but if camera moves, stars fixed. At 100km, star sphere radius 400k centered origin, camera offset 100k, still inside. Fine. At 1000km? flight maybe not that high? Burn 200s, could reach high. Let's estimate. At 200s, vertical velocity maybe? Thrust/m ~? average 3g? Actually T/m ~ 7e6/400k=17.5 m/s2, minus g ~9 => 8.5, over 200s -> 1700 m/s, altitude maybe 200km. At 200s maybe 200km. Stars sphere 400k, camera 200k, still inside. If higher, maybe. Burn ends at 200, then coast. Could reach >400km? Maybe. Need sky/stars follow camera? Stars should be at infinity. Could set stars.position.copy(camera.position) each frame? Then stars always around. But then stars move with camera, no parallax. Good. Do that. Stars sphere radius 400000 centered camera. Then always inside. But stars should be fixed relative world? For visual, following camera is fine. Set stars.position.copy(camera.position) each frame. But then stars rotate? no. Good. Sky also. Earth fixed. At high alt, stars visible. Do.
Need star positions on sphere radius 400000. PointsMaterial sizeAttenuation false. Good.
Need if stars follow camera, at ground opacity 0. Fine.
Need sky sphere position camera. Good.

Need fog and Earth. At high alt, local ground with fog maybe. Fine.

Need `smoothstep` JS helper:
```
function smoothstep(edge0:number, edge1:number, x:number): number {
 const t = Math.min(1, Math.max(0, (x-edge0)/(edge1-edge0)));
 return t*t*(3-2*t);
}
```
Need if edge0==edge1? no.

Need renderer info? no.

Need potential TS issues:
- `renderer.domElement` style.
- `document.body.appendChild`.
- `window` available DOM lib. tsconfig likely includes DOM.
- `THREE.SRGBColorSpace` exists.
- `CanvasTexture.colorSpace`.
- `InstancedMesh.setColorAt` requires instanceColor maybe null; after set, `mesh.instanceColor!.needsUpdate = true;`.
- `BufferAttribute.setUsage` returns this? yes.
- `THREE.DynamicDrawUsage`.
- `PointsMaterial` map.
- `SpriteMaterial` opacity.
- `ShaderMaterial` uniforms type any. Access `material.uniforms.uTime.value` okay if typed ShaderMaterial. Need store references typed.
- `plumeCoreMat` etc.
- `stars.material` can be Material | Material[]; cast.
- `scene.fog` can be Fog | FogExp2 | null; cast.
- `sun.shadow.camera` is OrthographicCamera? DirectionalLightShadow camera type OrthographicCamera. Set left etc. Good.
- `renderer.capabilities.getMaxAnisotropy()`.
- `texture.anisotropy`.
- `new THREE.Color().setHSL`.
- `mesh.instanceColor` property maybe `InstancedBufferAttribute | null`.
- `trail` type.
- `rocketApi` object methods. Need `paused` mutable. If object literal `paused: false`, TypeScript infers boolean. Setting `rocketApi.paused = true` okay. Expose any.
- `state()` return object. Good.
- `window as any`.
- `composer.setPixelRatio` exists? EffectComposer has setPixelRatio. Yes.
- `OutputPass` import path. In three 0.170, `three/addons/postprocessing/OutputPass.js`. Good.
- `UnrealBloomPass` constructor resolution Vector2. Good.
- `RenderPass`.
- `logarithmicDepthBuffer` in WebGLRenderer parameters. Good.
- `THREE.PCFSoftShadowMap`.
- `MeshPhysicalMaterial` clearcoat.
- `LatheGeometry` points Vector2[].
- `CylinderGeometry` openEnded boolean.
- `Sprite` scale set.
- `Points` geometry drawRange.
- `Line` geometry.
- `LineBasicMaterial` linewidth ignored.
- `Math.hypot`.

Need maybe use `THREE.MathUtils.smoothstep`? We have own.

Need create overlay before loop. Need `updateOverlay(st)`.

Potential issue: The page has no other HTML. We create canvas and overlay. Good.

Need ensure no external network. Canvas fonts system. Good.

Need maybe no Sky addon import. Fine.

Need "atmospheric scattering in the sky (e.g. Sky addon or your own shader)" own shader. Good.
Need "aerial perspective (distant things paler and bluer)" fog. Good.
Need "bloom for flame" UnrealBloomPass. Good.
Need "procedural textures for concrete, ground, vegetation" vegetation instanced colors, ground/concrete canvas. Good.
Need "shadows from sun" directional. Good.
Need "physically based materials" MeshStandard/Physical. Good.
Need "rocket markings flag and lettering drawn on canvas texture" yes.
Need "engine section with nozzles" yes.
Need "nose fairing" lathe.
Need "interstage and darker band" yes.
Need "launch tower lattice" yes.
Need "lightning masts" yes.
Need "flame trench" yes.
Need "roads and low buildings" yes.
Need "Atlantic Ocean on horizon behind pad" yes.
Need "pale hazy sky near horizon" sky shader/fog.
Need "large billowing white steam and smoke clouds roll sideways out of flame trench along ground then rise" particles.
Need "plume grows longer and wider as air thins" update.
Need "contrail stays and drifts" visual.
Need "camera low near pad looking up; once clears tower travels with it close within 100m" yes.
Need "smooth camera" lerp.
Need "sky blue to black at 100km, stars >70 clearly >100" yes.
Need "drive sky from rocket altitude" yes.
Need "trail visible white contrail drawn from trail points" yes.
Need "state speed returns current value; reset clears viewer choice" yes.
Need "keys 1,2,3 and three buttons set x1,x10,x30" yes.
Need "render loop calls step(min(delta,1/30)*speed) when not paused" yes.
Need "paused when true render loop does not call step" yes.
Need "After first frame rendered __ready true" yes.

Need maybe state `speed` property conflicts with playback speed? It's in state. Good.

Need physics thrust limit: At liftoff T=1.3*m0*g0. But "limited to 3*m*g0 (throttle)" We use min. Good.
Need burn 200s mass linear. Good.
Need gravity. Good.
Need pitch schedule. Good.
Need integrate fixed substep. Good.
Need rocket cannot go below pad. Good.
Need trail one per step call. Good.
Need state acc net vertical. Good.

Potential issue: At t=0, if step called, pitch 0, T=1.3m0g0, ay=2.943. Good.
At t>200, T=0, ay=-g. The rocket continues. Good.
At t>150 pitch 0.5. Good.
Need speed auto at t<10 1 else 10. At t exactly 10, 10. Good.
Need reset clears manual speed. Good.
Need `paused` not reset. Fine.

Need maybe `window.__rocket.trail` same array object after reset. We use `trail.length=0`, same. Good.

Need `step` pushes trail after integration. If dt huge and crosses many, one point. Good.
Need if `step` called with dt=0, no trail. "one per step() call" maybe they expect even dt=0? Not important. Could push even dt=0? But then repeated. Better only if dt>0. Fine.

Need camera at t=0. `camera.position.set(55,6,95)`, `camTarget.set(0,35,0)`, lookAt. Good.
Need updateCamera uses `downrange` internal. At t=0 0. Good.
Need rocket group position set before first render? In loop updateRocket before render. Good.
Need initial rocket at pad. Good.

Need maybe `rocket.rotation.z = -pitch;` But if pitch positive, rocket leans +x. Camera at +x,+z sees. Good.
Need trail points at base. Contrail from base, not center. Fine.

Need plume orientation: child of rocket, local -y. When rocket rotates, plume rotates. Good.
Need plume length in local units, group scale. Good.
Need glow sprite child rocket at y=-2, not rotated? Sprite always faces camera, position rotates with rocket. Good.
Need diamonds positions local y negative, rotate. Good.
Need plume light child rocket at y=-2. Good.

Need smoke at pad. If rocket ascends, smoke remains. Good.
Need spawn at trench exits z ±. Camera at +z, one side visible. Good.
Need smoke color white. Shader uses vColor. Good.
Need smoke opacity maybe too high. Fine.

Need `smokePoints` renderOrder? Transparent. Default. It will render after opaque. DepthTest true. Good.
Need plume additive renderOrder maybe 2? Transparent. It will render after opaque. Good. Set renderOrder=3 for plume? Could. Smoke renderOrder=2. Contrail line transparent renderOrder=1. Not critical.
Need stars renderOrder -1. Sky -2. Good.

Need `scene.fog` affects ShaderMaterial? no unless fog true. Smoke ShaderMaterial no fog, so smoke at distance not hazy. Fine.
Need Earth ShaderMaterial no fog, visible at high. Good.

Need `renderer.setAnimationLoop` callback signature `(time: number) => void`? We can ignore. Use `renderer.setAnimationLoop(() => { ... });` Type accepts XRFrame? fine.
Need `clock.getDelta()`.

Need update overlay every frame. DOM writes. Fine.

Need maybe use `requestAnimationFrame`? no.

Need code length large but okay.

Let's write code carefully.

Potential TS strict issues with `const ctx = canvas.getContext('2d'); if (!ctx) throw...` Use `!`.
`document.createElement('canvas')` returns HTMLCanvasElement.
`new THREE.CanvasTexture(canvas)`.
`texture.colorSpace = THREE.SRGBColorSpace;` For particle texture maybe NoColorSpace? For alpha map, colorSpace not important. Set SRGB? For map with white, okay. For smoke map not used (shader). For glow sprite map, set SRGB? Could. Fine.

Need create marking texture with transparent. `ctx.clearRect`. Draw. Use `ctx.fillStyle = '#ffffff'`? Flag. Text dark. Good.
Need flag drawing:
```
const stripeH = 80/13;
for (let i=0;i<13;i++){ ctx.fillStyle = i%2===0?'#b22234':'#ffffff'; ctx.fillRect(40,40+i*stripeH,220,stripeH); }
ctx.fillStyle='#3c3b6e'; ctx.fillRect(40,40,88,stripeH*7);
ctx.fillStyle='#ffffff'; for stars...
```
Canvas 512x1024. Flag at top. Text at y=300 etc. Need transparent background. Good.
Maybe draw "FALCON 9" vertical? Use `ctx.save(); ctx.translate(256,600); ctx.rotate(-Math.PI/2); ctx.fillText('FALCON 9',0,0); ctx.restore();` But plane aspect. Simpler horizontal. Draw "FALCON" at 40,300 font 90; "9" at 40,420 font 140. Add "SPACEX" at 40,520 font 40. Good.

Need `MeshStandardMaterial` map with transparent. `alphaTest: 0.05` maybe. `polygonOffset: true, polygonOffsetFactor: -1`. Good.
Need plane at z=1.86. Cylinder radius 1.85. Slight. Good.

Need tower beam helper uses `dir.normalize()` mutates dir. Fine.
Need `mesh.quaternion.setFromUnitVectors(up, dir.normalize())`. If dir zero? no.
Need `mesh.castShadow = true; mesh.receiveShadow = true;`.
Need many beams cast shadows maybe heavy but okay.

Need lightning mast function:
```
function createLightningMast(angle:number): THREE.Group {
 const g = new THREE.Group();
 g.position.set(Math.cos(angle)*130,0,Math.sin(angle)*130);
 const base=3.2, top=1.1, h=160;
 const corners = [new Vector3(-1,0,-1),...];
 for each corner: beam(base offset, top offset, .28, metalMat)
 for y=20; y<h; y+=20: for each edge connect corners at y. Need compute point.
 ...
 scene.add(g); return g;
}
```
Need base offsets. Use array of Vector3(-1,0,-1) etc. For each leg, base = corner*base, top = corner*top + y h. Beam.
Cross braces: for each level y, for each edge i->j, point at y. Beam radius .12. Also diagonals between y and y+20 on faces? Could add. Enough.
Need masts around pad. Good.

Need tower:
```
const tower = new THREE.Group(); tower.position.set(14,0,0);
const towerCorners = [new Vector3(-1,0,-1),...];
const towerH=95;
function towerPoint(corner: Vector3, y:number) { const s = 1 - 0.35*(y/towerH); return new Vector3(corner.x*4*s, y, corner.z*4*s); }
for each corner beam(base, top, .32, metalMat)
for y=10; y<towerH; y+=10: for edges beam(towerPoint(c,y), towerPoint(d,y), .16, metalMat); diagonal maybe.
platforms at 20,40,60,80: BoxGeometry(9,0.35,9) at y, metal.
arms: for y of [20,40,60]: beam(new Vector3(-4, y,0), new Vector3(-14? wait tower group at x=14, local x=-? To rocket at world x=0, local x=-14. Arm from local x=-4 to -14? Tower group local. Use beam(new Vector3(-4,y,0), new Vector3(-14,y,0), .22, metalMat). But tower group position 14, so world from 10 to 0. Good. Add.
```
Need tower group cast? child. Add to scene.
Need tower might be at x=14, z=0. Rocket at 0. Good.

Need pad concrete:
`const pad = new Mesh(new BoxGeometry(150,2,150), concreteMat); pad.position.y=-1; pad.receiveShadow=true; scene.add(pad);`
Trench: `const trench = new Mesh(new BoxGeometry(16,0.2,110), new MeshStandardMaterial({color:0x111111, roughness:1})); trench.position.set(0,0.02,0);` But this is a dark rectangle on top, not actual hole. Add side walls maybe. `for x of [-8.5,8.5] box(1,1,110) at y=0.5`. But rocket base at 0, walls. Good.
Add flame trench side walls concrete. Maybe.
Launch mount: 4 boxes at radius 4.5, y=0.5. Use dark metal.
Need pad top at 0. Rocket base at 0. Good.

Need roads/buildings. Use `roadMat`.
`function addRoad(x,z,w,l,rot)` create PlaneGeometry(w,l) rotateX(-PI/2), position y=0.06, rotation.y=rot. But PlaneGeometry width x, height y; after rotateX, height along z. If rot=0, length along z. For road along x, use w=length, l=width? Simpler create PlaneGeometry(length,width), rotateX(-PI/2), rotation.y=Math.PI/2? Let's just add two:
- road along z: PlaneGeometry(14, 30000) at (300,0.06,5000) rotateX(-PI/2). length 30000 along z.
- road along x: PlaneGeometry(30000,14) at (0,0.06,600) rotateX(-PI/2). length along x.
Need material. Good.
Buildings: loop 24. Use random. Need avoid pad. `let x=0,z=0; do { x=(Math.random()-0.5)*6000; z=(Math.random()-0.2)*5000; } while (Math.hypot(x,z)<220);` But z can be negative ocean? Keep z > -1500. Use z = -1000 + Math.random()*6000. Avoid. Box. Add roof maybe. Use two materials. Cast shadows. Good.
Need low buildings around. Fine.

Need vegetation instanced. Avoid pad and ocean. z between -1500 and 6000. x ±5000. Avoid radius 180. Scale. Use color. Good.

Need `scene.add` order not important.

Need `createRocket` function returns group. Need materials defined outside? Use inside or global. Use global `whiteMat`, etc. Need marking texture. Good.

Let's define materials after textures:
```
const concreteMat = new THREE.MeshStandardMaterial({map: concreteTex, color:0xffffff, roughness:0.92, metalness:0.0});
...
```
Need `concreteTex.repeat.set(10,10)`.
Ground tex repeat 80,80.
Marking tex.

Need `particleTex` for glow/contrail. `const particleTex = makeParticleTexture();`
Need maybe smoke shader doesn't use map. Good.

Need sky/earth shaders after renderer? no.

Need `sunDir` used in shaders. Set uniforms value sunDir.clone().

Need `skyMat` uniforms:
```
uSunDir: { value: sunDir.clone() },
uAltitude: { value: 0 },
uZenith: { value: new THREE.Color(0x2a6fb0) },
uHorizon: { value: new THREE.Color(0xcfe0ea) },
uGround: { value: new THREE.Color(0x2a2a2a) }
```
Need `uZenith` maybe too dark? fine.
Sky fragment:
```
float h = dir.y;
vec3 sky = mix(uHorizon, uZenith, pow(clamp(h,0.0,1.0), 0.55));
float sunDot = max(dot(dir, normalize(uSunDir)),0.0);
sky += vec3(1.0,0.8,0.5) * pow(sunDot, 128.0) * 1.2;
sky += vec3(1.0,0.9,0.7) * pow(sunDot, 8.0) * 0.10;
sky = mix(sky, uHorizon, exp(-abs(h)*14.0)*0.35);
if (h < 0.0) { sky = mix(uHorizon*0.8, uGround, smoothstep(0.0, -0.3, h)); }
float space = smoothstep(60000.0, 100000.0, uAltitude);
sky = mix(sky, vec3(0.0), space);
gl_FragColor = vec4(sky,1.0);
```
`smoothstep(0.0, -0.3, h)` with edge0 > edge1? GLSL smoothstep results undefined if edge0>=edge1? Actually spec says results undefined if edge0 >= edge1. Avoid. Use `smoothstep(0.0, 0.3, -h)`. Good.
`pow(clamp(h,0.0,1.0),0.55)`.
Need sun disc maybe `smoothstep(0.9995,0.99995,sunDot)`. Add.
Need colors maybe linear. Fine.

Earth shader as above. Need `uSunDir` normalized in shader.

Need stars positions. Use `const starGeo = new THREE.BufferGeometry();` positions. For i, random spherical:
```
const u = Math.random()*2-1; const theta=Math.random()*Math.PI*2; const r=400000; const s=Math.sqrt(1-u*u); positions[...] = r*s*Math.cos(theta); y=r*u; z=r*s*Math.sin(theta);
```
Colors maybe. `starColors` with slight blue/white. PointsMaterial vertexColors true. size 1.4. `opacity:0`. `blending:AdditiveBlending`. `depthWrite:false`. `depthTest:true`. `stars.renderOrder=-1`.
Need stars follow camera. Good.

Need `skyMesh` renderOrder -2, frustumCulled false. `skyMat.depthTest=false` maybe. If depthTest false, it draws over? It draws first. Good. But if depthTest false, it will draw regardless of depth buffer, but first. Fine. Set `depthWrite:false`.
Need `skyMesh` scale? Sphere radius 500000. Camera far 20e6. Good.

Need Earth sphere maybe `earth.renderOrder=0`. It is opaque. Good.
Need local ground/ocean. Good.

Need renderer clear color? `renderer.setClearColor(0x000000,1)`. Sky covers. Fine.

Need composer. `const renderPass = new RenderPass(scene,camera);` etc.
Need `bloomPass.strength = 0.9; radius=0.5; threshold=0.8;` Constructor. Good.
Need maybe `bloomPass.resolution`? no.

Need `onResize` uses composer. Define after composer. Good.

Need update sky stars material. `const starMat = new THREE.PointsMaterial(...)`; store. `starMat.opacity = ...`.
Need `stars.visible`.

Need update overlay. Define elements. `const speedButtons = Array.from(overlay.querySelectorAll('button'));`. In setManualSpeed, loop. Need `button.dataset.speed` string. Compare Number. Good.
Need `updateSpeedButtons`:
```
for (const b of speedButtons) {
 const v = Number(b.dataset.speed);
 b.classList.toggle('active', manualSpeed === v);
}
```
If manual null, none active? Could highlight auto? Maybe none. Fine.
Need initial overlay speed. Good.
Need `manualSpeed` declared before setManualSpeed. `let manualSpeed: number | null = null;`.
Need reset sets manualSpeed=null; updateSpeedButtons? reset function defined before updateSpeedButtons? Function declaration hoisted. But `speedButtons` const declared later. reset called after init. Fine. But `updateSpeedButtons` function declaration can reference speedButtons. Good.
Need `rocketApi.reset` calls `updateSpeedButtons()`? It might be called before speedButtons initialized? Not until after script. Fine. Could.
Need reset also reset smoke and visual. Good.

Need order: We need `rocketApi` before visual functions? We can define physics and rocketApi after constants, then later visuals. `reset` calls functions declared later. Fine. But `updateSpeedButtons` uses speedButtons declared later; function declaration hoisted, const initialized later. reset not called until after. Good.

Need `state()` uses manualSpeed. Good.

Need `currentThrottle` function. `simTime < BURN_TIME ? 1 : 0`. But at t=0. Good.

Need update visuals uses `simTime` for flicker. Good.

Need `updateRocketVisuals(dt, elapsed, st)` maybe. Use st. But need throttle. Use currentThrottle. Use alt. Good.
Need `updateSmoke(simDelta, throttle, alt)` before/after rocket? no.
Need `updateContrail(dt)`.
Need `updateCamera(dt, st)`.
Need `updateEnvironment(st)`.
Need `updateOverlay(st)`.
Need `composer.render()`.

Need first frame: `let firstFrame = true;` In loop after render:
```
if (firstFrame) { firstFrame=false; (window as any).__ready = true; }
```
Need set __ready after first frame. Good.

Need `renderer.setAnimationLoop` starts. Good.

Potential issue: `composer.render()` with OutputPass and renderer.toneMapping. Fine.

Need maybe `renderer.info.autoReset` no.

Need ensure `window.__rocket` assigned before loop. Good.

Let's think about physical scale and camera far. Earth sphere radius 6.37e6, camera far 20e6. Sky sphere radius 500k. At ground, sky sphere centered camera, radius 500k. Earth sphere top at -2, extends. The sky sphere is inside Earth? Camera at y=6, sky sphere radius 500k centered at camera, extends below ground. But sky material BackSide, depthTest false, renderOrder -2, draws background. Earth/ground draw over. Fine.
At high alt 200km, sky sphere radius 500k centered camera. Earth sphere surface 200km below, inside sky sphere. Sky draws first, Earth over. Stars at 400k centered camera, inside sky. Good.
Need stars visible above 70km. At 200km, opacity 1. Good.
Need sky black at 100km. `space = smoothstep(60000,100000,alt)`. At 100km 1. Good.
Need horizon at high alt maybe black. Good.

Need Earth sphere material with sun. At high alt, Earth below. Good.
Need local ground at high alt maybe fogged. Fine.

Need camera at high alt sees Earth curve. Camera looks at rocket center, which is above Earth. The view direction is roughly horizontal? Camera offset (45,12,65) from center, looking at center. So camera looks slightly downward? Camera y = center.y+12, target center.y+4 => downward. The Earth below may be in lower part of view. The horizon/curve visible. Good. At high alt, rocket center, plume below. Earth below. Good.
Need camera within 100m: offset length sqrt(45^2+12^2+65^2)=80.3. Lag maybe. Use smoothing factor 20. At x30, rocket speed maybe 2000 m/s, per frame sim 0.5s => 1000m. Camera lerp factor 1-exp(-0.016*20)=0.274, lag ~ (1-k)/k * movement? ~2.65*1000=2650m! Too much. Need camera follow much tighter at high speed. Hmm. At 60fps, delta 0.016, speed 30, sim step 0.5s. Rocket moves 1000m per frame. Camera lerp 0.274 -> camera moves 274m, lag 726m. Not within 100. Need camera follow essentially instant at high speed. Could set camera position directly to desired when follow high and speed high? Requirement smooth camera motion. But at x30, need keep close. We can use a higher factor, e.g. 1 - exp(-dt*200) ~0.96, lag ~40m. At 60fps, factor 0.96. Smooth enough? It will be tight. At liftoff, factor high may be jittery? Desired changes slowly. Could use dynamic factor based on speed: `const followRate = 18 + st.speed*8;` At x30 258, factor 0.985. Lag ~15m. Good. At x1 26, smooth. Use `const k = 1 - Math.exp(-dt * (18 + st.speed * 10));`. At x30 318, factor .995. Good. Camera target similarly. That keeps within 100. Smooth enough. At x10 rate 118, factor .85. Good.
Need camera desired based on current rocket. At high speed, direct. Fine.
Could also clamp camera distance to rocket center max 100? After lerp, if distance > 100, move toward. But not necessary. Add safety:
```
const toCam = camera.position.clone().sub(center);
const maxDist = 95;
if (toCam.length() > maxDist) camera.position.copy(center).add(toCam.setLength(maxDist));
```
But at pad, distance to center ~? camera (55,6,95), center (0,35,0) distance 114 >95. That would pull camera. Only apply when follow>0.5. Could. But desired chase distance 80. Lag. Use max 110. Fine.
Need camera target smoothing. Good.

Need camera at liftoff low looking up. Pad camera y=6, target y=35. Good.

Need update camera uses `st.speed` current. Good.

Need smoke update with simDelta. At x30, simDelta 0.5, spawn 100 particles per frame. 700 ring. Fine. But particle update with dt 0.5, positions jump. Acceptable. At x30, smoke may look fast. Good.

Need contrail drift uses real dt, not sim. At x30, trail points added every frame (0.5s sim), drift real. Fine.

Need overlay speed. Good.

Need maybe pause button? Not required. Could add a pause button? Might be nice but not necessary. Avoid extra.

Need "three buttons" exactly. We'll have three speed buttons. Good.

Need "keys 1,2,3" yes.

Need "state().speed returns current value" yes.

Need "reset clears viewer's choice" yes.

Need "paused boolean (when true render loop does not call step())" yes.

Need "trail emptied (keep same array object)" yes.

Need "one per step() call" yes.

Need "any dt; use substeps inside" yes.

Need "fixed substep at most 0.02" yes.

Need "rocket cannot go below pad" yes.

Need "thrust limited to 3*m*g0 and zero after burn" yes.

Need "mass falls linearly" yes.

Need "pitch never decreases" yes.

Need "state acc net vertical acceleration" yes.

Potential issue: `acc` after step if on pad and T? positive. Good.
Potential issue: `state().vel` maybe expected vertical velocity? We return magnitude. Could maybe include `vy` extra. But spec exact keys? It says state(): { t, alt, vel, acc, pitch, speed }. Extra keys okay. To be safe, return exactly those keys. `vel` as speed magnitude. Good. If they expect vertical, hmm. "velocity" in overlay. Magnitude is fine. Could return `vel: vy`? But horizontal speed significant. The overlay "velocity" likely speed. We'll use magnitude. Maybe add `verticalVel`? No, exact. Keep.

Need `state().speed` auto. Good.

Need maybe `paused` property accessible. Good.

Need code compile with strict. Let's write and mentally check.

Potential TS issue: `const rocketApi = { reset, step, state, trail, paused: false };` Type of `trail` is array. `window as any`. Fine.
Potential TS issue: `state` function name conflicts? no.
Potential TS issue: `step` function uses `trail.push`. Good.
Potential TS issue: `reset` function calls `resetSmoke()` declared later. Function declarations hoisted. TS okay.
Potential TS issue: `reset` calls `updateSpeedButtons()` declared later. Function declaration hoisted. TS okay.
Potential TS issue: `speedButtons` const used in function declared before initialization. TS may complain "Block-scoped variable 'speedButtons' used before its declaration"? In function body, not executed immediately. TypeScript usually allows referencing later const inside function? It may give TS2448 if used before declaration in same scope? Example `function f(){ console.log(x); } const x=1;` TS allows? I think yes, no error because function not called. But `reset` function body references `updateSpeedButtons` which references `speedButtons` declared later. TS control flow may not complain across function. Should be okay. To be safe, declare `let speedButtons: HTMLButtonElement[] = [];` early and assign later. Then no TDZ issue. Similarly visual arrays? reset calls resetSmoke which references smoke arrays declared later. Could declare arrays early? Or define resetSmoke function later; function body references const later. TS likely okay. But to avoid, we can define all visual state before rocketApi? That would require smoke arrays before physics? We can reorder: create renderer/scene, then physics, then visuals. Reset function can call functions declared later. TypeScript allows function declarations. For const arrays, function body reference later const is okay? Let's verify: TS error "Block-scoped variable 'x' used before its declaration" occurs when used in initializer at top level, not inside function? Example:
```
function foo() { return x; }
const x = 1;
```
No error. Good.
But `const rocketApi = { reset, ... }` where reset function declaration later? We can define reset before rocketApi. Good.

Need `resetSmoke` function declaration later. Good.

Need `visualTrail` const later. resetVisualTrail function later. Good.

Need `trailPosAttr` const later. resetVisualTrail function later. Good.

Need `speedButtons` let early. We'll declare `let speedButtons: HTMLButtonElement[] = [];` near manualSpeed. Then assign later. Good.

Need `updateSpeedButtons` function uses speedButtons. Fine.

Need `reset` call `updateSpeedButtons` before overlay created? Not until user. Fine.

Need `manualSpeed` declared before rocketApi. Good.

Need `state` uses `manualSpeed`. Good.

Need `currentSpeed` function maybe. `function getPlaybackSpeed(): number { return manualSpeed !== null ? manualSpeed : (simTime < 10 ? 1 : 10); }` Use in state. Good.
Need reset sets manualSpeed=null. Good.

Need `setManualSpeed` function uses speedButtons. Good.

Need `rocketApi.paused` property. In render loop `if (!rocketApi.paused)`. Good.

Need `window.__rocket = rocketApi;` before overlay? fine.

Need `const clock = new THREE.Clock();` after.

Need `let elapsed = 0;` maybe not used? Use for flame? We use simTime. Could use for camera? no. Remove elapsed to avoid unused? TS noUnusedLocals maybe? tsconfig strict doesn't include noUnusedLocals by default. But could. Better avoid unused. Use `const delta = Math.min(clock.getDelta(), 1/30);` no elapsed. For flicker use simTime. Good.
Need `const st = rocketApi.state();` after step. Good.

Need update visuals uses `st`. `updateRocketVisuals(st, simDelta)`. Need `simDelta` computed. Good.
Need `updateEnvironment(st)`.
Need `updateContrail(delta)`.
Need `updateSmoke(simDelta, throttle, st.alt)`.
Need `updateCamera(delta, st)`.
Need `updateOverlay(st)`.
Need `composer.render()`.

Need if paused, simDelta=0, but still update rocket visuals with current state. Good. Contrail drift with delta. Smoke no update. Camera smooth. Good.

Need `const speed = rocketApi.state().speed;` before step. But state allocates. Fine. Could use `getPlaybackSpeed()` internal. Use `const speed = getPlaybackSpeed();`. But state speed same. Use internal to avoid. `const simDelta = rocketApi.paused ? 0 : Math.min(delta, 1/30) * getPlaybackSpeed();` Then if not paused step(simDelta). Good. But requirement render loop calls step(min(delta,1/30)*speed). Yes.
Need after step state speed maybe changed if t crosses 10. Overlay uses new. Good.
Need if paused, no step. Good.

Need `delta` clamp: `const delta = Math.min(clock.getDelta(), 1/30);` But if tab inactive, delta huge, clamp. Good. `simDelta` uses clamped. Good.

Need `updateSmoke` with simDelta. If paused 0. Good.

Need `updateContrail(delta)` even paused. Fine.

Need `updateCamera` with delta. Good.

Need `updateEnvironment` with st. Good.

Need `updateRocketVisuals` with st. Need throttle. Good.

Need maybe `rocket.position.set(downrange, alt, 0);` before camera. Good.

Need `rocket.rotation.z = -st.pitch;` But st.pitch. Good.
Need `const center = new THREE.Vector3(downrange + Math.sin(st.pitch)*35, st.alt + Math.cos(st.pitch)*35, 0);` Good.

Need `plumeCones.scale.set(width, length, width);` But `plumeCones` group contains cones with geometry height 1 centered -0.5. Scaling y by length scales positions. Good. But group scale also scales x/z. Good.
Need `plumeCones.visible = throttle > 0.01;`.
Need `plumeCoreMat.uniforms.uIntensity.value = throttle * (1.0 + flicker*0.3);` etc.
Need `plumeLight.intensity = throttle * (18000 + 8000*flicker);`.
Need `glow.material` cast SpriteMaterial. `const glowMat = glow.material as THREE.SpriteMaterial;`.
Need `diamondSprites` array of Sprite. `for (let i=0; i<diamondSprites.length; i++) { const s = diamondSprites[i]; s.position.y = -length*(0.18 + i*0.13); const sc = (2.8 - i*0.25)*(0.8+0.2*flicker); s.scale.set(sc,sc,1); s.visible = throttle>0.01; }`
Need `diamondMat` shared. Opacity maybe. Set once. Good.
Need `glow.position.y = -2;` scale. Good.
Need `plumeLight.position.y = -2;`.
Need maybe `plumeGroup` not used. Fine.

Need `createRocket` adds plume. Need store `plumeCones`, `plumeCoreMat`, `plumeOuterMat`, `glow`, `diamondSprites`, `plumeLight`. Use `let` variables assigned in createRocket? Could define `const rocketParts = createRocket();` returning object. Simpler:
```
const rocket = new THREE.Group();
... body ...
const plumeCones = new THREE.Group(); ...
const plumeCoreMat = ...
...
scene.add(rocket);
```
Do in main, not function. Fine.

Need create body with helper `addMesh`. Could write inline. Need many lines. Fine.

Let's draft code in full.

Before code, consider `logarithmicDepthBuffer` with ShaderMaterial sky depthTest false. Fine.
Potential issue: `renderer.capabilities.getMaxAnisotropy()` before textures. Good.
Potential issue: `texture.colorSpace = THREE.SRGBColorSpace` for concrete/ground. Good.
Potential issue: `CanvasTexture` needs `needsUpdate` automatically. Good.
Potential issue: `MeshStandardMaterial` map with repeat. Good.
Potential issue: `PlaneGeometry` marking transparent. Good.

Need `createParticleTexture`:
```
function makeParticleTexture(): THREE.CanvasTexture {
 const c=document.createElement('canvas'); c.width=c.height=128;
 const ctx=c.getContext('2d')!;
 const g=ctx.createRadialGradient(64,64,0,64,64,64);
 g.addColorStop(0,'rgba(255,255,255,1)');
 g.addColorStop(0.25,'rgba(255,255,255,0.8)');
 g.addColorStop(0.6,'rgba(255,255,255,0.25)');
 g.addColorStop(1,'rgba(255,255,255,0)');
 ctx.fillStyle=g; ctx.fillRect(0,0,128,128);
 const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t;
}
```
Need for glow maybe.

Need `makeNoiseTexture` for concrete/ground. Could write separate.

Concrete:
```
function makeConcreteTexture(): THREE.CanvasTexture {
 const c=... 512; ctx.fillStyle='#9b988f'; fillRect;
 for (let i=0;i<18000;i++){ const x=Math.random()*512, y=..., a=Math.random()*0.12; ctx.fillStyle=`rgba(${...},${a})`; ctx.fillRect(x,y,1+Math.random()*2,1+...);}
 // cracks
 ctx.strokeStyle='rgba(60,58,54,0.25)'; for 20...
 const t=new CanvasTexture(c); t.wrapS=t.wrapT=RepeatWrapping; t.repeat.set(8,8); t.colorSpace=SRGB; t.anisotropy=maxAniso; return t;
}
```
Need template literal. Fine.
Ground:
base #4a5a32, noise green/brown, patches. repeat 60,60.
Need `maxAniso` variable defined before functions? Functions called after. Could define `const maxAniso = renderer.capabilities.getMaxAnisotropy();` before texture functions. Good.

Need `makeMarkingTexture`. Use `ctx.clearRect`. Need font. `ctx.textAlign='left'`. Draw. Good.

Need `makeRoad` etc.

Need `sun.shadow.camera` properties. `sun.shadow.mapSize.set(2048,2048);` `sun.shadow.camera.left=-250;` etc. `sun.shadow.camera.near=1; far=1000;` `sun.shadow.bias=-0.0005;` `sun.shadow.normalBias=0.02;` maybe.
Need `sun.target.position.set(0,0,0); scene.add(sun.target);`.
Need `sun.position.copy(sunDir).multiplyScalar(500);` But directional light position relative target. Good.

Need `hemi` variable for update. `const hemi = new THREE.HemisphereLight(0xbfd8ff,0x4a3f2a,0.6); scene.add(hemi);`.

Need `paleFog`, `spaceFog` colors. `const fog = new THREE.Fog(0xc8d8e4, 300, 20000); scene.fog = fog;` Use `fog.color.copy(paleFog).lerp(spaceFog, high);` But `paleFog` and `spaceFog` const. Good.
Need `scene.background = new THREE.Color(0x000000);` maybe. Sky covers. Fine.

Need `skyMat` uniforms. `uAltitude` update. `skyMesh.position.copy(camera.position);`.
Need `stars.position.copy(camera.position);` each frame. But stars positions are on sphere radius 400k. Good.

Need `earth` sphere. `earth.position.set(0, -R - 2, 0);` But if sphere radius R, top at -2. Good. `earthGeo` radius R. `earthMat` side FrontSide. At camera above, outside. Good.
Need maybe `earth.frustumCulled = false;` because huge bounding sphere may be culled incorrectly? It should be visible. Set false.
Need `skyMesh.frustumCulled=false`, stars false.

Need `ocean` plane at y=-0.6, z=-200000, size 400000. It covers z -400000..0. Land plane covers z -2000..20000. Good. At z<-2000 ocean. At z between -2000 and 0, land above ocean. Good.
Need ocean material maybe `metalness:0.0`, `roughness:0.35`, `clearcoat:1`. Fine.

Need `land` plane position z=9000, size 40000x22000 => z -2000..20000. Good. x ±20000. At high alt, land patch. Good.
Need maybe add a beach strip? Could add a sandy plane at z=-2000 width 200? Not necessary. But Florida coast. Could add a thin sand plane at z=-1950, width 300, color 0xc2b280. Nice. Add.
`const beach = new Mesh(new PlaneGeometry(40000,300), new MeshStandardMaterial({color:0xc2b280, roughness:1})); rotateX; position(0,0.03,-1850);` It may overlay land/ocean. Good.

Need roads/buildings. Good.

Need `vegetation` instanced. Need count 900. Use `const vegGeo = new THREE.IcosahedronGeometry(1,0);` low poly. Material `new MeshStandardMaterial({color:0xffffff, roughness:1, metalness:0, flatShading:true})`. InstancedMesh. For each, random. Need avoid pad and ocean. `let x=0,z=0; do { x=(Math.random()-0.5)*9000; z=-1500+Math.random()*7500; } while (Math.hypot(x,z)<180);` But z can be -1500, land starts -2000, okay. Avoid roads? no. Scale 1.5-5. y=scale*0.6. Rotation random. Color HSL. `const color = new THREE.Color(); color.setHSL(0.22+Math.random()*0.08, 0.35+Math.random()*0.25, 0.18+Math.random()*0.12);` setColorAt. Need `veg.instanceColor!.needsUpdate = true;`.
Need `veg.castShadow = false; veg.receiveShadow = true;`.
Need maybe `veg.count` all.

Need buildings. Use `const buildingMats = [new MeshStandardMaterial({color:0xb8b4a8,...}), ...]`. For each, box. Add roof maybe. Use `const h=4+Math.random()*10; const w=8+...; const d=...;` position y=h/2. Add. Cast/receive. Good.
Need maybe roads before buildings. Fine.

Need tower/masts. Good.

Need `makeBeam` uses `new THREE.Vector3(0,1,0)` each call. Fine.

Need create tower and masts. Use `scene.add(tower)`. For masts, `scene.add(createLightningMast(angle))`.
Need lightning masts around pad. Use angles `[Math.PI*0.25, Math.PI*0.75, Math.PI*1.25]`? Radius 130. Good.

Need maybe tower at x=14, z=0. Camera at +x,+z sees tower behind/right. Good.

Need rocket at origin. Good.

Need plume light and smoke. Good.

Need update smoke attributes. Need `smokePosAttr` etc. Define:
```
const smokeGeo = new THREE.BufferGeometry();
const smokePosAttr = new THREE.BufferAttribute(smokePositions,3); smokePosAttr.setUsage(THREE.DynamicDrawUsage);
...
smokeGeo.setAttribute('position', smokePosAttr);
...
const smokeMat = new THREE.ShaderMaterial({...});
const smokePoints = new THREE.Points(smokeGeo, smokeMat);
smokePoints.frustumCulled=false; smokePoints.renderOrder=2; scene.add(smokePoints);
```
Need `smokeColors` attribute. Good.
Need initialize colors maybe white. In loop set.
Need `smokeGeo.setDrawRange(0, MAX_SMOKE);` all points, opacity 0 for dead. Good.
Need `smokePoints` visible always. Fine.

Need `resetSmoke` sets attributes needsUpdate. Good.
Need `updateSmoke` sets needsUpdate. Good.

Need contrail:
```
const MAX_TRAIL = 20000;
const trailPositions = new Float32Array(MAX_TRAIL*3);
const trailGeo = new THREE.BufferGeometry();
const trailPosAttr = new THREE.BufferAttribute(trailPositions,3); ...
trailGeo.setAttribute('position', trailPosAttr);
trailGeo.setDrawRange(0,0);
const trailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({...}));
trailLine.frustumCulled=false; trailLine.renderOrder=1; scene.add(trailLine);
const trailPoints = new THREE.Points(trailGeo, new THREE.PointsMaterial({map:particleTex,size:9,...}));
trailPoints.frustumCulled=false; trailPoints.renderOrder=1; scene.add(trailPoints);
```
Sharing geometry between Line and Points: Three may allow same geometry with different materials. Yes. But drawRange shared. Good.
Need `trailPoints` material size 9, opacity .18, transparent, depthWrite false, sizeAttenuation true, map particleTex, alphaTest? no. `blending: NormalBlending`. Good.
Need line material `linewidth:1` ignored.
Need `visualTrail` array. `let syncedTrailCount=0;`.
Need `resetVisualTrail` sets drawRange. Good.
Need `updateContrail` uses `rocketApi.trail`. But `rocketApi` defined earlier. Good.

Need `rocketApi.trail` same as `trail`. Good.

Need overlay. Define after renderer? Could before. Need `document.body` exists. Script at end body? It's a module? The code is TS compiled to JS, likely body exists. Use document.body. Good.
Need CSS. Use `overlay.style.cssText = ...`. Need buttons style. Could set `button.style.cssText`. Use classes? Simpler inline. Need active style. `b.classList.toggle('active', ...)` but no CSS for active. Add style? Could set `b.style.background = active ? '#ffcc66' : '#222'; b.style.color = active ? '#000' : '#fff';`. In updateSpeedButtons. Good.
Need overlay HTML:
```
overlay.innerHTML = `
<div style="font-size:14px;font-weight:700;margin-bottom:4px;">FALCON 9 · LAUNCH</div>
<div id="mission">T+ 00:00.0</div>
<div id="data">ALT 0.00 km · VEL 0 m/s</div>
<div id="speed">SPEED x1</div>
<div style="margin-top:6px;display:flex;gap:4px;">
<button data-speed="1">x1</button>...
</div>
<div style="font-size:10px;opacity:.7;margin-top:4px;">keys 1 / 2 / 3</div>
`;
```
Need `#mission`, `#data`, `#speed`. Use `overlay.querySelector('#mission') as HTMLElement`. Good.
Need buttons NodeList. `const speedButtons = Array.from(overlay.querySelectorAll('button'));`. Type HTMLButtonElement. Good.
Need event listeners. `button.addEventListener('click', () => setManualSpeed(Number(button.dataset.speed)));`.
Need keydown. Good.
Need updateOverlay:
```
const t = st.t;
const mm = Math.floor(t/60).toString().padStart(2,'0');
const ss = (t%60).toFixed(1).padStart(4,'0');
missionEl.textContent = `T+ ${mm}:${ss}`;
dataEl.textContent = `ALT ${(st.alt/1000).toFixed(2)} km · VEL ${st.vel.toFixed(0)} m/s`;
speedEl.textContent = `SPEED x${st.speed}`;
```
Need maybe `st.speed` number. Good.
Need updateSpeedButtons in setManualSpeed and reset. Good.
Need if manualSpeed null, active none. Maybe highlight auto? Could set active if manual null and speed auto? Not necessary. But buttons show. Fine.
Need `setManualSpeed` updates manual and buttons. Good.
Need `reset` calls `updateSpeedButtons`. Good.

Need keydown prevent default? no. `if (e.key === '1') ...`. Good.

Need `window.addEventListener('resize', onResize);` after composer. Good.

Need `renderer.setAnimationLoop`. Good.

Potential issue: `EffectComposer` with logarithmicDepthBuffer and OutputPass. Fine.

Need `renderer.setPixelRatio` before setSize. On resize, composer.setPixelRatio. Good.

Need `bloomPass` maybe resolution. On resize composer handles. Good.

Need `renderer.domElement` style width/height? setSize sets. CSS `display:block`. Good.

Need body margin. `document.body.style.margin = '0'; document.body.style.overflow = 'hidden'; document.body.style.background = '#000';`. Good.

Need maybe `window.innerWidth` etc. Good.

Need `window.__ready` set after first frame. Good.

Let's write code now. Need be careful with template literals and backticks inside code block. The final answer must be a single ```ts code block. We can include backticks inside code? Yes, but the outer code block uses triple backticks. Inner template literals use backticks; that's okay in markdown? The code block ends at next ```; inner backticks single not triple. Fine. Avoid triple backticks inside. Good.

Let's compose.

Double-check GLSL strings with backticks. Fine.

Potential issue: `smoothstep` in GLSL with `uAltitude` float. Good.

Potential issue: `vec3(0.0)` okay.
Potential issue: `gl_FragColor` in ShaderMaterial with WebGL2? Three uses GLSL1 by default. Fine.
Potential issue: `cameraPosition` in fragment built-in. Yes.
Potential issue: `viewMatrix` in vertex built-in. Yes.
Potential issue: `modelMatrix` in vertex. Yes.

Need `skyMat` `depthTest: false` and `side: THREE.BackSide`. Good.
Need `skyMesh` renderOrder -2. Good.
Need `stars` renderOrder -1. Good.
Need `stars` material `depthTest: true` default. Good.
Need `stars` position camera. Good.
Need `stars` opacity. Good.

Need `earthMat` `side: THREE.FrontSide`. Good.
Need `earth` position. Good.

Need `fog` update. `fog.color.copy(paleFog).lerp(spaceFog, high);` Color.lerp modifies. Good.
Need `hemi.intensity = 0.6 * (1 - high*0.85);` Good.

Need `sun` shadow. At high alt, rocket not shadow. Fine.

Need `plumeLight` intensity. Good.

Need `currentThrottle` returns 1 during burn. At t=200 exactly 0. Good.

Need `updateSmoke` spawn rate uses `altitude < 3000`. At t=0 alt 0. Good.
Need smoke particles positions world. Good.
Need if reset, smoke cleared. Good.

Need `updateContrail` uses `rocketApi.trail`. But `rocketApi` const defined before `updateContrail`? Function declaration can reference. Good.
Need `visualTrail` type. Define:
```
interface TrailVisual { x:number; y:number; z:number; age:number; }
const visualTrail: TrailVisual[] = [];
```
Need interface at top. Good.

Need `trail` type. `const trail: Array<{x:number;y:number;z:number}> = [];` Good.

Need `rocketApi` object type. `const rocketApi = { reset, step, state, trail, paused: false };` Good.

Need `state` return type inferred. Good.

Need `reset` function declaration before rocketApi. It references `manualSpeed` declared before. Good.

Let's order:
1 imports
2 constants and interfaces
3 renderer/scene/camera/lights
4 textures/materials
5 world
6 physics variables/functions/rocketApi
7 rocket
8 smoke/contrail
9 sky/earth? Could be before world? Sky/earth need scene. We can create after lights. Fine.
10 overlay
11 resize/composer/loop.

Need `rocketApi` used in updateContrail. Fine.

Need `resetSmoke` and `resetVisualTrail` function declarations later. Function declarations hoisted. But `reset` function body calls them. Good.

Need `updateSpeedButtons` function declaration later. Good.

Need `speedButtons` let declared before rocketApi? We can declare near manualSpeed:
```
let manualSpeed: number | null = null;
let speedButtons: HTMLButtonElement[] = [];
```
Then rocketApi. Good.

Need `updateSpeedButtons` function declaration later uses speedButtons. Good.

Need `reset` calls `updateSpeedButtons()` but if reset called before speedButtons assigned? Not. Fine.

Need `reset` also `resetSmoke(); resetVisualTrail();` Good.

Need `state` uses `getPlaybackSpeed`. Define function before state? Function declaration hoisted. Good.

Need `step` uses `massAt`, `thrustAt`, `pitchAt`. Define before or after. Function declarations hoisted. Good.

Need `simTime`, `alt`, etc. declared before functions. Good.

Need `downrange` variable. Good.

Need `vx`, `vy`. Good.

Need `BURN_TIME` const. Good.

Need `m0`, `dryMass`, etc. Names. Avoid `dry` maybe. Use `DRY_MASS`. Constants uppercase. `G0`, `EARTH_R`, `M0`, `DRY_MASS`, `BURN_TIME`. Good.

Need `R` in gravity. Use `EARTH_R`.

Need `state().acc` compute:
```
const m = massAt(simTime);
const T = thrustAt(simTime, m);
const p = pitchAt(simTime);
const g = G0 * Math.pow(EARTH_R/(EARTH_R+alt),2);
const acc = (T/m)*Math.cos(p) - g;
```
If alt maybe negative? clamped. Good.
Need `vel` magnitude. Good.

Need `step` uses `const m = massAt(simTime);` before increment. At each substep. Good.
Need `thrustAt` uses mass. Good.
Need `pitchAt` uses simTime. Good.
Need `g` uses alt. Good.
Need update `simTime += h` after integration. Good.
Need if remaining tiny. Good.
Need `trail.push` after loop. Good.

Need `reset` sets `simTime=0; alt=0; downrange=0; vx=0; vy=0; trail.length=0; manualSpeed=null; resetSmoke(); resetVisualTrail(); updateSpeedButtons();` Should paused remain. Good.
Need maybe reset camera? Not required. Camera will smooth. Could set camera? Not necessary. But after reset from high alt, camera would be high and smooth down, weird. Could reset camera to pad? Not specified. But nice. However reset function defined before camera? camera declared earlier. Could set camera position and camTarget? camTarget declared later? Could. But not necessary. If reset at high alt, camera will lerp down over seconds, maybe. Could be okay. But for testing reset, they may expect rocket on pad; camera not. Fine. Could reset camera in reset? It would need camTarget. We can declare `const camTarget = new THREE.Vector3(0,35,0);` early after camera. Then reset can set camera.position.set(55,6,95); camTarget.set(0,35,0); camera.lookAt(camTarget);. But reset function defined later? camera/camTarget declared before physics. Good. Do that. Nice.
Need `camTarget` declared before reset. Good.
Need `reset` calls `camera.position.set(55,6,95); camTarget.set(0,35,0); camera.lookAt(camTarget);` Good.
Need `rocket.position` update next frame. Fine.

Need `rocketApi` reset uses camera. Good.

Need `updateCamera` uses camTarget. Good.

Need `padCamPos` constants maybe inside update. Fine.

Need `smoothstep` function. Define near constants. Good.

Need `makeBeam` uses `THREE.Vector3`. Good.

Need `maxAniso` after renderer. Good.

Need `createConcreteTexture` etc. Use maxAniso. Good.

Need `document.body` style. Good.

Need `window.__scene` etc. after scene/camera/renderer. Good.

Need `window.__rocket` after rocketApi. Good.

Need `window.__ready` after first frame. Good.

Potential issue: `renderer.setAnimationLoop` callback may be called before `__rocket` assigned? We assign before. Good.

Need `composer` created after scene. Good.

Need `onResize` uses composer. Good.

Need `bloomPass` maybe unused after creation? Used in composer. Fine.

Need `stars` material opacity update. `const starMat = stars.material as THREE.PointsMaterial;` Store. Good.
Need `stars` variable. Good.

Need `skyMat` uniforms. Good.

Need `earthMat` uniforms. Good.

Need `sunDir` used. Good.

Need `hemi` update. Good.

Need `fog` update. Good.

Need `paleFog`, `spaceFog`. Good.

Need `updateEnvironment(st)` uses `st.alt`. Good.

Need `updateRocketVisuals(st, simDelta)` uses `st.alt`, `st.pitch`. Good. `simDelta` not used? Could use for flicker? Use simTime. Remove simDelta param. Use `st`. Good.
Need `updateSmoke(simDelta, throttle, st.alt)`. Good.
Need `updateContrail(delta)`. Good.
Need `updateCamera(delta, st)`. Good.
Need `updateOverlay(st)`. Good.

Need `throttle` variable in loop: `const throttle = currentThrottle();` after step. Good.
Need `updateRocketVisuals(st, throttle)`. Good.

Need `currentThrottle` function. Good.

Need `plumeCoreMat` etc. defined before loop. Good.

Need `diamondSprites` array. Good.

Need `glow` sprite. Good.

Need `plumeLight`. Good.

Need `smokePoints` etc. Good.

Need `trailLine`, `trailPoints`. Good.

Need `visualTrail` etc. Good.

Need `syncedTrailCount` let. Good.

Need `resetVisualTrail` function uses `trailGeo`, `trailPosAttr` declared later. Function declaration hoisted. Good.

Need `updateContrail` uses `rocketApi.trail`. Good.

Need `updateSmoke` uses `smokePosAttr` etc. Good.

Need `resetSmoke` uses arrays. Good.

Need `spawnSmokeParticle` uses `smokeCursor`. Good.

Need `smokeAccumulator`. Good.

Need `smokeCursor` let. Good.

Need `smokeAge` etc. Good.

Need `smokeColors` maybe set in spawn. Good.

Need `smokeMat` ShaderMaterial. Good.

Need `smokePoints` renderOrder. Good.

Need `smokeGeo` attributes. Good.

Need `smokePositions` initialized y=-1000. Good.

Need `smokeOpacities` zeros. Good.

Need `smokeSizes` maybe. Good.

Need `smokeColors` default. Good.

Need `smokeGeo` drawRange all. Good.

Need `resetSmoke` sets positions y=-1000, ages 1e9, opacities 0, accumulator 0, cursor 0. Needs update. Good.

Need `updateSmoke` if dt>0 spawn. If paused no. Good.
Need if altitude >3000 no spawn. Existing update. Good.
Need smoke particles at high alt? They stay at pad. Camera follows rocket, not visible. Fine.

Need contrail line at high alt. Good.

Need `trail` points at base. At high alt, contrail from base. Good.

Need maybe contrail should be behind rocket, but line from base to current. Good.

Need `trail` one per step. At x30, many points. Good.

Need `MAX_TRAIL` 20000. If trail > max, visual keeps last. Good.

Need `updateContrail` drift: `p.age += dt;` If paused, still drifts. Good.
Need if `trail.length < syncedTrailCount` reset. Good.
Need if `trail.length` huge, while loop adds all new. Good.
Need if visualTrail length > MAX, splice. Good.
Need drawRange. Good.

Need `trailLine.visible` and `trailPoints.visible`. Good.

Need `trailPosAttr.needsUpdate = true;` every frame. Good.

Need `trailGeo.setDrawRange(0, visualTrail.length);` Good.

Need `trailPoints` material map particleTex. Good.

Need `particleTex` used for glow and trail. Good.

Need `smoke` shader no map. Good.

Need `plume` shader. Good.

Need `plumeCoreMat` uniforms. Good.

Need `plumeOuterMat` uniforms. Good.

Need `plumeCones` group. Good.

Need `glow` sprite material. Good.

Need `diamondSprites` material shared. Good.

Need `plumeLight`. Good.

Need `rocket` group. Good.

Need `rocket.position` update. Good.

Need `rocket.rotation.z`. Good.

Need `rocket` added to scene. Good.

Need `rocket.traverse` set shadows? We can set for body meshes. When creating each mesh, set cast/receive. Could after body before plume:
```
rocket.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow=true; obj.receiveShadow=true; } });
```
But plume not added yet. Good. Marking planes cast? maybe. Fine. Nozzles. Good.
Need after adding plume, don't traverse. Good.

Need `markingMat` transparent. Good.

Need `whiteMat` etc. Good.

Need `body` cylinder. Good.

Need `interstage` dark. Good.

Need `fairing` lathe. Good.

Need `nozzles`. Good.

Need `engine section`. Good.

Need `raceway` maybe. Not necessary.

Need `flag` texture. Good.

Need `marking` planes. Good.

Need `rocket` height 70. Good.

Need `plume` length. Good.

Need `camera` target center at 35. Good.

Need `tower` height 95. Rocket clears at alt >95. Camera follow starts 80-350. Good.

Need `masts` height 160. Good.

Need `pad` 150. Good.

Need `ocean` behind. Good.

Need `sun` shadows. Good.

Need `fog`. Good.

Need `sky` altitude. Good.

Need `stars`. Good.

Need `earth`. Good.

Potential issue: Earth sphere radius 6.37e6 and camera far 20e6, but sky sphere radius 500k centered camera. At high alt 200km, Earth sphere surface below 200km, but the sphere extends to 6.37e6. The camera is inside the sphere? Wait camera at y=200km above top. Sphere centered at y=-R-2, radius R. Top at -2. Camera y=200,000. Distance from center = R+200,002 > R, so outside. Good. At ground y=6, distance R+8 > R, outside. Good.
At high alt, looking down, Earth surface. Good.
Need Earth sphere front side visible from outside. Good.

Need local ground plane at y=0. At high alt, it's a flat 40km square floating above Earth sphere top -2. It may look like a square patch. But from 100km, 40km patch visible. Could be okay. Maybe hide local ground when alt > 30km? But pad should be visible? At 100km, pad tiny. Hiding local ground would reveal Earth sphere land. Better: fade local ground? Hard. Could set `land.visible = alt < 50000`? At high alt, Earth sphere shows. But ocean plane also. At 100km, local ground 40km square might be noticeable. We can hide local land/ocean/beach/roads/buildings/vegetation when alt > 60000? But then pad/tower? They are tiny. Could group local world and hide? But requirement coast. Earth sphere provides. At high alt, hide local ground and ocean to avoid square. But rocket trail? no. Could set `localWorld.visible = alt < 80000`. But at 100km, Earth sphere. At 70km stars appear, local world still. At 80km hide. Need group. We can create `const localWorld = new THREE.Group();` add land, ocean, beach, roads, buildings, vegetation, pad, tower, masts? If hide all, pad disappears. At 100km, okay. But camera near rocket, pad far below. Fine. But if hide at 80km, the ground below is Earth sphere. Good. Need localWorld group. Add all local objects to it. But rocket and plume not. Smoke? Smoke at pad should hide? It is separate. Could hide smoke when alt > 80km? Not necessary, far. But localWorld hide. Need `localWorld.visible = alt < 80000;` in updateEnvironment. At 80km, hide. At 100km, Earth sphere. Good. But at 70km, local still. Fine.
Need pad/tower/masts in localWorld. Good.
Need roads/buildings/vegetation. Good.
Need ocean/land/beach. Good.
Need maybe smoke points separate; at high alt far. Fine.
Need contrail separate. Good.
Need `localWorld` group. Add. Good.
Need `earth` not in localWorld. Good.
Need `sky`, stars. Good.
Need `sun` etc. Good.

Need at high alt, Earth sphere shader land/ocean. Good.

Need `localWorld.visible` update. Good.

Need if reset, localWorld visible next frame. Good.

Need `earth` visible always. At ground, local covers. Good.

Need `ocean` plane at y=-0.6, localWorld. Good.

Need `beach`. Good.

Need `pad` etc. Good.

Need `tower` etc. Good.

Need `masts`. Good.

Need `vegetation` instanced. Good.

Need `buildings`. Good.

Need `roads`. Good.

Need `land`. Good.

Need `localWorld` add. Good.

Need `scene.add(localWorld)`. Good.

Need `earth` added separately. Good.

Need `sky` etc. Good.

Need `smokePoints` separate. Good.

Need `trail` separate. Good.

Need `rocket` separate. Good.

Need `plume` child. Good.

Need `sun` etc. Good.

Need `fog` affects localWorld. Good.

Need `localWorld.visible` at alt < 80000. At 100km, Earth. Good.

Need `updateEnvironment` sets `localWorld.visible = st.alt < 80000;` But at 80km, local hidden. At 70km stars appear. Good.

Need `earth` at ground might be visible at horizon beyond ocean? Ocean plane 400km, Earth sphere beyond. At ground, ocean plane covers to 400km, horizon maybe. Earth sphere beyond 400km might be visible as land/ocean? At ground, Earth sphere top -2, ocean plane y=-0.6 covers z -400000..0. Beyond z<-400000, Earth sphere visible. From ground, horizon distance ~5km, so beyond 400km is below horizon? Actually Earth sphere curves down; at 400km, surface is below line of sight? The ocean plane extends flat to 400km, which is above Earth sphere? At z=-400km, Earth sphere surface y = -R + sqrt(R^2 - z^2) ≈ -z^2/(2R) = -12,500m. Ocean plane at -0.6 is 12.5km above sphere, so it floats. From ground, you see ocean plane to 400km, then edge, then Earth sphere below? Could be weird. But fog hides distance. Fog far 20km at ground, so ocean beyond 20km fogged. Good. At high alt, local hidden. Fine.
Need fog far 20km at ground. Good.

Need `earth` at high alt. Good.

Need `sky` at high. Good.

Need `stars` follow camera. Good.

Need `sun` directional. Good.

Need `hemi` intensity. Good.

Need `localWorld.visible` at 80km. Good.

Need `smokePoints` maybe visible at high? far. fine.

Need `trailLine` at high. Good.

Need `updateContrail` uses `rocketApi.trail`. Good.

Need `updateSmoke` at high no spawn. Existing smoke at pad. localWorld hidden but smoke still visible? At 100km, smoke 100km below, tiny. Fine. Could hide smoke when alt > 80000? Not necessary. But if camera looks down, smoke maybe. Fine.

Need `plume` at high. Good.

Need `rocket` at high. Good.

Need `camera` near. Good.

Need `overlay`. Good.

Need `window.__ready`. Good.

Let's now write final code. Need ensure no syntax errors. I'll be meticulous.

Potential issue with `const speedButtons` and `let speedButtons`: We'll use `let speedButtons: HTMLButtonElement[] = [];` early. Later `speedButtons = Array.from(...)`. Good.

Potential issue with `updateSpeedButtons` function declaration before `speedButtons`? It's after. Fine.

Potential issue with `reset` calling `updateSpeedButtons` before function declaration? Function hoisted. Good.

Potential issue with `reset` calling `resetSmoke` before function declaration? Hoisted. Good.

Potential issue with `resetSmoke` referencing `smokePosAttr` const declared later. Function called after. Good.

Potential issue with `resetVisualTrail` referencing `trailGeo` const declared later. Function called after. Good.

Potential issue with `rocketApi` object literal referencing `reset` function declaration. Good.

Potential issue with `state` function name and `state` variable? no.

Potential issue with `step` function and `step` method. Good.

Potential issue with `trail` array and `trailLine` variable. Different names. Good.

Potential issue with `sun` variable and `sunDir`. Good.

Potential issue with `stars` and `starMat`. Good.

Potential issue with `skyMesh` and `skyMat`. Good.

Potential issue with `earth` and `earthMat`. Good.

Potential issue with `fog` and `paleFog`. Good.

Potential issue with `localWorld` group. Good.

Potential issue with `rocket` group and `rocketApi`. Good.

Potential issue with `plumeCones` group and `plumeCoreMat`. Good.

Potential issue with `glow` sprite and `glowMat`. Good.

Potential issue with `diamondSprites` array and `diamondMat`. Good.

Potential issue with `plumeLight`. Good.

Potential issue with `smokePoints` and `smokeMat`. Good.

Potential issue with `trailPoints` and `trailLine` sharing geometry. Good.

Potential issue with `trailPosAttr` and `trailGeo`. Good.

Potential issue with `visualTrail` interface. Good.

Potential issue with `MAX_TRAIL` and `MAX_SMOKE`. Good.

Potential issue with `Math.random` in textures. Fine.

Potential issue with `ctx.fillStyle` template. Fine.

Potential issue with `ctx.font` string. Fine.

Potential issue with `THREE.SRGBColorSpace` exists. Good.

Potential issue with `texture.anisotropy = maxAniso;` maxAniso number. Good.

Potential issue with `renderer.capabilities.getMaxAnisotropy()` returns number. Good.

Potential issue with `new THREE.WebGLRenderer({ logarithmicDepthBuffer: true })` type accepts. Good.

Potential issue with `renderer.setAnimationLoop` callback no args. Good.

Potential issue with `composer.setPixelRatio` exists. Good.

Potential issue with `OutputPass` import. Good.

Potential issue with `UnrealBloomPass` import. Good.

Potential issue with `RenderPass`. Good.

Potential issue with `EffectComposer`. Good.

Potential issue with `THREE.DynamicDrawUsage`. Good.

Potential issue with `BufferAttribute.setUsage` returns BufferAttribute. Good.

Potential issue with `mesh.instanceColor!.needsUpdate`. Good.

Potential issue with `InstancedMesh.setColorAt` requires color. Good.

Potential issue with `new THREE.Color().setHSL`. Good.

Potential issue with `dummy.rotation.set`. Good.

Potential issue with `dummy.updateMatrix`. Good.

Potential issue with `mesh.setMatrixAt`. Good.

Potential issue with `mesh.instanceMatrix.needsUpdate`. Good.

Potential issue with `mesh.instanceColor` maybe null. Use `if (veg.instanceColor) veg.instanceColor.needsUpdate = true;`. Good.

Potential issue with `sun.shadow.camera` type. Good.

Potential issue with `sun.shadow.mapSize.set`. Good.

Potential issue with `sun.shadow.normalBias`. Exists. Good.

Potential issue with `renderer.shadowMap.type = THREE.PCFSoftShadowMap`. Good.

Potential issue with `scene.fog` type. Use `const fog = new THREE.Fog(...); scene.fog = fog;` Then update `fog`. Good.

Potential issue with `scene.background`. Good.

Potential issue with `camera.lookAt`. Good.

Potential issue with `camera.position.lerp`. Good.

Potential issue with `camTarget.lerp`. Good.

Potential issue with `camera.position.copy(center).add(...)`? We'll use toCam. Good.

Potential issue with `toCam.setLength(maxDist)` mutates. Good.

Potential issue with `camera.position.distanceTo(center)`? Use toCam.length. Good.

Potential issue with `center` new Vector3 each frame. Fine.

Potential issue with `padPos` new Vector3 each frame. Fine.

Potential issue with `chaseOffset` new Vector3 each frame. Fine.

Potential issue with `desired` clone. Fine.

Potential issue with `desiredTarget` `padLook.clone().lerp(chaseLook, follow)`. Good.

Potential issue with `st.speed` number. Good.

Potential issue with `smoothstep` function name conflicts with GLSL? JS only. Good.

Potential issue with `updateOverlay` uses `st.vel.toFixed(0)`. Good.

Potential issue with `missionEl` maybe null. Use `as HTMLElement`. Good.

Potential issue with `overlay.querySelectorAll('button')` returns NodeListOf<HTMLButtonElement>. `Array.from` type HTMLButtonElement[]. Good.

Potential issue with `button.dataset.speed` string | undefined. `Number(undefined)` NaN. But all have. Fine. Could `Number(button.dataset.speed ?? '1')`. Good.

Potential issue with `e.key` string. Good.

Potential issue with `window.addEventListener('keydown', (e) => { ... });` e type KeyboardEvent. Good.

Potential issue with `window.addEventListener('resize', onResize);` onResize no args. Good.

Potential issue with `onResize` uses `window.devicePixelRatio`. Good.

Potential issue with `composer.setPixelRatio` maybe not in older three? It exists. If not, TS error. In three 0.170 yes. Good.

Potential issue with `renderer.setPixelRatio` on resize. Good.

Potential issue with `bloomPass` not used after. Fine.

Potential issue with `firstFrame` boolean. Good.

Potential issue with `window.__ready` set. Good.

Let's write.