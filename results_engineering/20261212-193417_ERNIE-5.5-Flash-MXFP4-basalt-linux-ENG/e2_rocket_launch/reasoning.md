We need answer single ts code block only. Need implement huge scene. Need ensure tsc strict zero errors. Need no external assets. Need import Three and addons. Need create renderer append. Need window globals. Need physics exact-ish. Need visuals realistic. Need one file. Need be careful TS strict, types. Need use addons paths. Three version unknown. Use imports:
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
Maybe OutputPass availability recent. Use renderer output color space with composer? EffectComposer + UnrealBloomPass + OutputPass. ACES tone mapping. Need avoid errors. Could avoid Sky addon? Use custom shader sky own. But addons requirement says addons from. We can use Sky addon. Need stars custom points. Clouds sprites via CanvasTexture procedural. No external.

Need define interfaces. Need window.__rocket with methods. Need assign state speed. Reset choice. paused. Need step(dt). Need trail same array reset length 0.

Physics:
constants.
pitch function of t: 0 at <=10, then grows smoothly to ~0.5 at 150 never decreases. Could pitch = 0.5 * smoothstep(10,150,t) maybe monotonic. "after 10 s starts to grow reaching about 0.5 at 150, never decreases". Use if t<=10 0; t<150: 0.5 * ((t-10)/140)^? maybe smooth. Use smootherstep to zero derivative at 10. For gravity turn maybe pitch increases. Need state. Integrate fixed substep <=0.02. step(dt) advances simulated time by dt; any dt; substeps. "one per step call" trail append after all substeps? Yes trail one per step call at current world point. Need world point at rocket position. Need no below pad. Rocket world x,z path. Vertical/horizontal accel from thrust and gravity. Need define horizontal direction. Use downrange +X? Camera and pad. We can set rocket path along +X. Position world in meters. Need h alt and x horizontal. Velocity vertical vY, horizontal vX. Accel:
mass = m0 - (m0-dry)*(t/burn) during burn else dry.
thrustMag = burn ? min(1.3*m0*g0, 3*m*g0) : 0. 3*m*g0 likely cap never at liftoff? m decreases. Fine.
pitch angle from vertical. Thrust vertical T cos pitch / m - g(h); horizontal T sin pitch / m.
gravity only vertical. Drag? not specified. Could include no drag. "physics model" given. No drag. Maybe add slight? Better exactly.
acc net vertical = aY. state acc net vertical acceleration.
speed = sqrt(vx^2+vy^2).
Altitude h = max(0,y?) rocket base? Define rocket base position y altitude. pad top maybe 5 m? Let's use pad surface at y=0? Rocket sits at y=0? 70m tall, base. Concrete pad y 0. Rocket group origin at base. Flame etc. alt = position.y maybe. Can't below pad. At liftoff initial y = 0. Rocket bottom at 0. But nozzles at 1? Fine. Camera low.
Need trail world points rocket maybe base? Use x,y,z with rocket base. z=0. Keep same array. reset length=0.
Need speed auto: t<10 =>1 else 10 unless viewer chose. reset clears. Buttons.
Need paused when true render loop doesn't call step.
Need render loop calls step(min(delta,1/30)*speed) when not paused.
Need overlay speed and mission data. Need three buttons. DOM create. Page has no other HTML but can create overlay.
Need __ready after first frame rendered. Could set in animate after composer render once. Need ensure first frame. Use flag.

Visuals:
Scene scale meters, far 2e7 maybe. Camera near .1 far 5e7. Fog maybe FogExp2 or Fog. Sky shader. Need atmosphere altitude-dependent. Custom sky shader maybe easier than Sky addon? But requirement "e.g. Sky addon or own shader". Use custom large sphere shader with uniforms topColor, horizonColor, sunPosition, altitude, star? Need stars separate. Could use Sky addon and adjust turbidity etc based altitude? Sky addon is physically based scattering. It doesn't go black at altitude by itself? Could overlay black based altitude? Better custom shader to control from blue to black, horizon haze. Need physically plausible enough. Use ShaderMaterial on sphere BackSide. Fragment computes view direction, gradient based altitude. Add sun glow. Need stars separate Points visible above 70 km, opacity based altitude. Could use shader for stars with size attenuation? PointsMaterial with transparent, opacity. Place on celestial sphere radius maybe 1e7 around camera? Stars must be visible above 100km. If world fixed around origin and camera moves up to huge alt, stars sphere centered camera? Could update star field position to camera each frame or use sky sphere centered camera. Use stars as Points on sphere radius 2e7, update position camera. But far plane 5e7. Stars should appear above 70 km. opacity = smoothstep(70k,100k,alt). Could be behind sky? Sky sphere radius maybe 3e7, stars at 2.5e7 inside? Render order. Sky depthWrite false, stars depthWrite false. Need visible. Use additive blending maybe.

Sky shader:
vertex pass world direction? Sphere centered camera. Use vWorldPosition. fragment normalize(vWorldPosition - cameraPosition). h = normalize? altitude uniform.
Colors: day zenith #2b6fd6, horizon #cfe3f2. As altitude increases, mix to black. At 100km black. Use smoothstep(0,100000,alt) maybe. Also horizon pale. Sun disk and glow. Need sun position normalized. Add sun. Use tone mapping? ShaderMaterial toneMapped false? We can output colors. With ACES tone mapping applied? ShaderMaterial toneMapped true? Actually ShaderMaterial not automatically tone mapped unless include tonemapping_fragment. Could just use colors. Fine. But bloom composer output. We can use ShaderMaterial with toneMapped false. Need sky not too bright.

Atmospheric aerial perspective: use scene.fog = new THREE.FogExp2(0xbcd6e8, 0.000035?) At ground distant objects fade. At altitude fog should reduce? Scene.fog density can adjust with altitude maybe. But fog in space would hide stars? Stars material fog false. Distant earth? Need curve Earth. We can create Earth sphere radius 6.371e6 centered at (0,-R,0)? If rocket at altitude y, Earth surface at y=0. Use sphere center (0,-R,0), radius R. But pad at y=0. Ground plane. At high alt see curve. Need Earth sphere with procedural shader maybe blue/green? Use MeshStandardMaterial color? No textures. Could use ShaderMaterial with procedural continents? Could use vertex colors? Maybe create large sphere with custom shader using noise? Need no external. Earth visible from high alt. We can create sphere radius R centered (0,-R,0), material custom shader with blue oceans, green/brown land using fbm noise. But at ground, sphere surface intersects pad. We can have ground plane cover local area. At high altitude, Earth sphere visible. Need hide local ground? The Earth sphere top at y=0. Ground plane at y=0.01 covers local area. Good. Earth sphere with radius 6.371e6 and segments maybe 128. Camera far enough. Need shader uses world position/normal. Could generate land via 3D noise in shader, expensive but okay. Or use MeshStandardMaterial with vertex colors generated CPU? Sphere 128x64 vertices ~8k; can color by noise. Use BufferGeometry and vertex colors. But no textures. Could use ShaderMaterial with simple fbm. Fine.

Ocean horizon behind pad: ground plane with green scrub, ocean plane maybe at z negative? Need coordinate. Let's define pad at origin. Rocket ascends +X. Camera near pad looking up. Ocean horizon behind pad maybe -Z direction. Place ocean plane large at z=-? Actually flat land with ocean on horizon behind pad. Could create ocean plane at y=-0.2 covering z<-500? Ground plane extends. Better create large ocean plane at y=-0.5 size 20000 centered z=-10000, and land plane at y=0 size 20000 centered z=+? Hmm horizon. Camera near pad looking toward rocket and ocean behind. Rocket at origin. If camera at (60, 8, 80) looking at rocket, ocean behind pad at -Z. Ground plane could be 20000x20000 centered (0,0,0), but ocean plane on top at z<-1000. Use land plane with shape? Simpler: large ground plane 20000x20000 at y=0, color green. Ocean plane 40000x20000 at y=0.05 centered z=-10000, so from z=-20000 to 0; covers half. But pad at z=0 edge. Better ocean starts z=-800. Plane size 40000x20000 center z=-10800 => near edge -800. Land plane 20000x20000 center z=9200? covers z=-800 to 19200. Hmm. Use two planes: land 30000x30000 center (0,0,10000) covers z=-5000 to 25000, ocean 60000x40000 center (0,0,-20000) covers z=-40000 to 0. Overlap at z<0? ocean y=0.1 above land? If ocean y=-0.2 below land, not visible where land. Need land ends at z=-800. Create land plane 30000x20000 center z=9200 => z=-800 to 19200. Ocean plane 60000x40000 center z=-20800 => z=-40800 to -800. Good. At horizon ocean.
Need roads and low buildings. Procedural boxes around. Use instanced? Simple meshes. Roads as dark planes strips. Buildings boxes with standard materials. Vegetation: many low green blobs? Use InstancedMesh of cones/spheres? Need performance. 500 instances. Use IcosahedronGeometry low detail scaled, MeshStandardMaterial green. Place around excluding pad. Could use InstancedMesh with random matrices. Need deterministic random? Use seeded random for consistency. Fine.

Pad: concrete cylinder/box at y=0 maybe 80x80x2. Flame trench: dark rectangular trench through pad, maybe box hole illusion. Use dark plane/box at y=0.2. Launch mount. Tower lattice next to rocket. Need lattice tower with beams. Use cylinders/boxes. Could create group with vertical columns and cross braces. Height ~80m. Position x=-15? Rocket at x=0. Tower at x=-12, z=0. Need rocket 70m. Tower 80m. Lattice lightning masts around pad tall ~120m. Use cylinders with lattice? Could create simple tapered lattice using line segments? Need visible. Use cylinders for legs and cross braces. Performance okay. Use helper createLatticeMast(height, baseRadius, topRadius). Use cylinders between points. Many meshes maybe. Could merge? Simpler groups. 3 masts. Use LineSegments? Lines don't cast shadows but visible. Use cylinders for main legs and cross braces. 3 masts * maybe 100 cylinders = 300 draw calls, okay maybe. Could use InstancedMesh for beams? But varying transforms. Use one material. Could create merged BufferGeometry? Not necessary maybe. But performance with bloom and particles. Keep moderate.

Rocket: group. Body cylinder radius 1.85 height maybe 50? Falcon 9 first stage 41m, second stage 13m, fairing 13m total 70. Use cylinder body white radius 1.85 height 45 at y=22.5? Interstage dark band at y=47? second stage white 12m y=53? fairing nose cone 13m. Need engine section with nozzles. Use cylinder dark at bottom 3m, 9 nozzles? Falcon 9 has 9 Merlin. Create 9 small cone/cylinder nozzles arranged. Nozzle material dark metal. Body material MeshStandardMaterial white roughness .55 metalness .1. Interstage dark band maybe black/carbon. Markings canvas texture: create canvas 512x1024 with white background? Actually body material map with flag and lettering. Need apply to cylinder. Canvas texture drawn white with flag and "FALCON 9" maybe. But no external fonts; canvas uses sans-serif. Use CanvasTexture. Need colorSpace SRGB. For cylinder map wraps. Could create texture with white base, vertical text? Draw US flag and "FALCON 9" and "SPACEX" maybe. But user says no external fonts, canvas system font okay. Use texture on body. Need visible interstage and darker band. Add separate band mesh.
Nose fairing: use LatheGeometry or ConeGeometry with rounded? Use LatheGeometry points for ogive. White. Add maybe payload? no.
Rocket group origin at base. Need engine nozzles at y=0? Body starts y=3. Nozzles from y=0 to 3. Flame from y=0 downward. But pad at y=0. At liftoff rocket base at y=0, nozzles intersect pad? Could set rocket base at y=2? But altitude state base y. Let's define rocket group origin at engine nozzle exit y=0, body starts y=2.5. Pad top y=0. Rocket sits with nozzles at y=0.5? Hmm flame trench. Could set initial rocket y=3 (on mount) and alt = y-3? But state alt should altitude above pad. Simpler: rocket group at y=alt+2.0, nozzle exit at local 0, so at alt 0 nozzle at y=2. Pad top y=0, launch mount height 2. Flame goes down into trench. State alt = y - 2. But physics position y maybe altitude. Use physics y = altitude above pad. Render rocket.position.y = alt + 2.0. Trail point should rocket world point maybe base at alt+2. But state alt. Fine. "rocket on pad" with base 2m above. Camera.
Flame: group at rocket local y=0 maybe. Need plume length grows with altitude/air thinning. Use cone/cylinder with additive shader? Could use multiple cone meshes with MeshBasicMaterial additive transparent. White-yellow core, orange outer. Flicker light PointLight. Mach diamonds: small torus/rings? Use sprites? Could create 5 diamond shapes as octahedrons with additive material along plume. Need visible. Use ShaderMaterial for plume with noise? Simpler: cone geometry with vertex colors? Use custom shader with time and radial. But no external. Could use MeshBasicMaterial with additive blending and opacity. Core cone white, outer cone orange, inner. Plume length dynamic scale. Need flicker via scale and light intensity. Add point light at nozzle, color orange, intensity high, distance 300. Shadows? point light castShadow false.
Contrail: visible white line from trail points. Use BufferGeometry with positions updated. Could use Line with LineBasicMaterial white transparent opacity .6. But line width 1. At high alt visible. Also maybe TubeGeometry? Dynamic line enough. Need "drawn from trail points". Use Line. Could add second line with additive? Use points? Use Line. Update draw range. Trail array world points. Need keep same array. In render, update geometry positions from trail. Allocate max e.g. 20000. Each step appends. At speed 30, 200s -> 6000 points, fine. Use Float32Array max 20000. Need geometry setDrawRange. If trail length > max? 200s/ (1/30*30?) Actually step called per frame with dt*speed, one point per frame. 60fps*200/30? Wait speed 30, sim time 200 in 6.7 real sec, ~400 points. Fine. But if step called with large dt maybe one point. Max 20000. Good.
Smoke/steam particles: many sprites with CanvasTexture radial gradient. Need soft volumetric. Use THREE.Sprite? Many sprites (200) each draw call. Better Points with custom shader and size attenuation, texture. But need billowing and rolling sideways. Points with per-particle size and opacity. Use ShaderMaterial with attributes size, alpha, color? Could use PointsMaterial with map, vertexColors, transparent, depthWrite false, sizeAttenuation. But per-particle size not supported except fixed. Use ShaderMaterial custom with attribute size and alpha. Need update positions each frame. 300 particles. At liftoff spawn from trench, move sideways along ground then rise. Need particle system state arrays. Could use Points with BufferGeometry positions, sizes, alphas. Shader:
attribute float size; attribute float alpha; varying float vAlpha; gl_PointSize = size * (300.0 / -mvPosition.z); clamp? Use perspective. Fragment sample texture? Use procedural radial in shader no texture: float d=length(gl_PointCoord-0.5); alpha=smoothstep(0.5,0.0,d)*vAlpha; color white. Additive? Smoke should be normal blending, white/gray. Use transparent, depthWrite false. Could use two systems: steam white and smoke gray. But one with color attribute. Shader color varying. Use normal blending. Need soft. Use gl_PointSize maybe huge. Clamp to 1024? WebGL max point size maybe. Use size in world? Formula size * (400 / -mv.z). At near camera size 20 -> huge. Clamp. Use size attribute in world-ish. We can set size 10-40. At distance 100, point size 40*400/100=160 px. Good.
Need update particle positions with velocity, life. Spawn at pad/trench when rocket thrust and alt low. At t< maybe 20s. But after rocket ascends, smoke remains and drifts. Need large billowing clouds roll sideways out of flame trench along ground then rise. Use initial velocities sideways ±x/z, upward small, then buoyancy. Particle life 20s. Spawn rate based thrust and time. Since simulation time can jump, need spawn based on sim dt. In render loop we know dt*speed. But particle update should use real delta or sim? Visual should follow sim time maybe. Use real delta for particles? If speed 30, smoke should evolve quickly? Could use scaled dt = min(delta,1/30)*speed for particles too, but then at 30x smoke blasts. Maybe use real delta for visual smoothness? But liftoff t<10 speed1. After speed10, smoke should dissipate quickly. Use simDt for particle update maybe. Need spawn based on sim time. We'll pass simDt to updateEffects. At speed 30, dt 0.5, okay. Need particle life in sim seconds. Good.
Need contrail stays and drifts slowly. Trail points static; could add slight drift? Requirement "contrail stays in sky and drifts slowly." We can render line from trail points; to drift, maintain separate contrail points with drift? But trail must be world points. Could update visual contrail positions with slight wind offset based age? Need store age per point. Simpler: trail array points, and contrail line uses those points plus small sinusoidal drift based time and index? But "drawn from trail points". Could update a separate Float32Array with x + wind*age? Need age. Could maintain parallel ages array not exposed. On step push age 0; each frame increment ages by dt? Contrail positions = trail + wind * age. But line geometry. Need same array? Trail exposed. We can maintain contrailAges. Update each frame. However if reset, clear. Fine.
Camera: low near pad looking up at liftoff; once clears tower viewer travels with it close within ~100m. Smooth. Need camera follow. At t< maybe alt<90? Camera fixed low at (70,8,90) looking at rocket. Once alt > 80 or t>?? "once rocket clears tower" tower 80m, alt > 85. Then chase. Need smooth transition. Use camera target position relative rocket: offset maybe (45, 20, 70) in world? But as rocket pitches downrange +X, chase plane behind/side. Need within 100m. Use offset (60, 25, 80) length ~103. Maybe (45,18,65) length 81. Need see coast, curve. Camera look at rocket plus forward? Use smooth lerp. At high alt, camera offset maybe (80, 30, 120) length 147 too far. Keep within 100. Use (55,20,70) length 91. At high alt, to see Earth curve, camera should be near rocket. Fine. But if camera follows exactly, Earth horizon. Need camera not inside plume. Offset side.
Smooth camera motion: maintain current camera pos and target, lerp with 1-exp(-k dt). At liftoff fixed. When chase, desired = rocket world pos + offset rotated? Rocket no rotation? We can keep rocket upright? Real rocket pitches, but model could rotate around z? Pitch angle from vertical in X-Y plane. Need rotate rocket group around Z by -pitch? If thrust angle from vertical toward +X, rocket tilts +X. In Three, rotation around Z negative? A vector up (0,1) rotated around Z by -pitch gives (sin pitch, cos pitch). Yes rotation.z = -pitch. But rocket group origin at base. Good. Camera offset maybe behind relative to rocket? Use world offset ( -40? ). Need see rocket and coast. If rocket moves +X, camera behind at x-50, z+70. Use offset (-55, 25, 75). But at liftoff camera near pad at (70,8,90) looking at origin. Transition to chase behind. Fine.
Need camera near/far. At alt 100km, far 5e7. near 0.5. Depth precision maybe. Use logarithmicDepthBuffer? Could enable. But with huge scene and small rocket, z-fighting. Use renderer logarithmicDepthBuffer true. But postprocessing? okay. Or camera near 1 far 5e7. Rocket at 100m, near 1 okay. Pad at distance 100. Fine. Earth sphere radius 6e6. Use logarithmic maybe. Set logarithmicDepthBuffer: true. Need WebGL2? okay.
Need sky sphere follows camera. Stars follow camera. Earth fixed. Ocean/ground local. At high alt, local ground tiny. Earth sphere visible. Need hide local ground/ocean when alt high? They are at y=0 and camera high; still visible as small patch. Fine. But Earth sphere top at y=0, local ground at y=0.1 may z-fight. Use polygonOffset? Ground at y=0.2. Earth sphere at y=0. At high alt, local patch. Fine.
Need sun shadows. DirectionalLight with shadow camera covering pad. At high alt, shadows not relevant. Set shadow map 2048, camera bounds 200. Position sun (100,200,100). Need sun direction consistent sky. Use sunDir normalized (0.4,0.7,0.3). DirectionalLight position = sunDir*500. target 0. At high alt, light still. Rocket casts shadow. Need renderer.shadowMap enabled PCFSoft.
Need physically based materials. MeshStandardMaterial.
Need bloom for flame. EffectComposer with RenderPass, UnrealBloomPass, OutputPass. Need renderer.toneMapping = ACESFilmicToneMapping; toneMappingExposure maybe 1.0. OutputPass applies tone mapping/color space. If using OutputPass, renderer toneMapping? OutputPass uses renderer toneMapping. Fine. UnrealBloomPass threshold 0.8 strength 0.8 radius 0.5. Need flame bright. MeshBasicMaterial colors >1? Use color setRGB(4,3,1) maybe. With tone mapping. Additive.
Need overlay DOM. Create div with CSS. Buttons. Need event listeners. Need speed display. Need state speed. Buttons set x1 x10 x30. Reset clears choice. Auto speed: t<10 1 else 10. If viewerChoice null auto. state().speed returns current. step should update speed? state computes. The render loop uses speed. Need if t crosses 10, speed changes. Use getSpeed() based t and choice. paused.
Need step(dt): if dt <=0 return? Advance. Use substeps at most 0.02. For any dt, while remaining>0. Use fixed substep = min(remaining,0.02). But "fixed substep of at most 0.02" could use fixed 0.02 and remainder. Fine. Need append trail one per step call after integration. If paused no step. reset time 0, pos 0, vel 0, trail length 0, viewerChoice null, paused? Should reset paused? Probably paused false? "reset(): time 0, rocket on pad, trail emptied (keep same array object)" Doesn't mention paused. Could keep paused? Better set paused=false? Maybe reset should unpause? Not specified. Keep paused? Hmm. For testing, reset then step. If paused true, step still works? step should advance regardless paused? paused only render loop. So okay. Reset can leave paused. But viewer choice cleared. Set paused false? Could be surprising. I'd set paused = false on reset? The spec only says time 0 etc. Maybe not. Keep paused unchanged? But reset should likely reset. I'll set paused=false? Need not. Hmm.
Need initial state t=0 alt=0 vel=0 acc? At t=0 thrust on, acc = T/m - g = 1.3g - g = 0.3g = 2.943. But rocket cannot go below pad. If step small, y increases. At t=0 state acc 2.943. Good. But "rocket on pad" and cannot go below. At t=0 before step. Fine.
Need pitch function. At t=0 0. t<10 0. t>=10: use smoothstep. Need never decreases. Use p = 0.5 * smootherstep((t-10)/140) for t<150; after 0.5. But at t=150 exactly 0.5. "reaching about 0.5 rad at 150". Good. At t>150 0.5. Could continue? never decreases. Fine.
Need mass. During burn t<200. At t=200 dry. Thrust zero after burn. "zero after the burn." At exactly 200? burn 200s, mass dry. Use t < 200. At t=200 thrust 0.
Need throttle limited to 3*m*g0. At liftoff T=1.3*m0*g0 < 3*m0*g0. As mass decreases, T constant 1.3*m0*g0. At dry mass 220k, 3*m*g0 = 6.47e6, T=7.0e6? Wait 1.3*550000*9.81=7,014,? 550k*9.81=5.3955e6*1.3=7.014e6. 3*220k*9.81=6.474e6. So near end throttle limited. Good.
Need acceleration net vertical. At t after burn, only gravity downward. state acc negative. speed.
Need horizontal acceleration. At pitch 0 until 10. After, horizontal. Position x. z=0. Rocket path.
Need "rocket cannot go below pad": if y<0 set 0 and vy=max(0,vy)? At liftoff acceleration positive. If somehow negative, clamp. Also x? no.
Need state alt maybe y. trail point world = (x, y+2, 0) maybe. But state alt y. Use rocket world position. At reset trail empty. Step append after substeps. Need if dt huge, one point. Good.
Need update visuals from state each frame. Rocket position x, y+2, z. rotation.z=-pitch. But if rocket rotates around base, body tilts. Flame group child rotates. Good.
Need plume scale based altitude/air density. Air density approx exp(-alt/8500). Plume length = base 25 + (1-density)*80? At ground 25m, at 100km 120m. Width grows. Use scale. Need flame visible. At high alt, plume expands. Core. Use group scale? If scale y, position? Create plume group at local y=0, cones extending downward. Cone geometry default along Y, height 1, centered. Need orient downward. Use ConeGeometry(radius, height, 16, 1, true) with tip? Cone points +Y? Three ConeGeometry apex at +height/2, base at -height/2. We want flame from nozzle downward, wide at bottom? Actually plume expands downward, so cone with apex at nozzle (top) and base at bottom. ConeGeometry apex +Y, base -Y. Place center y=-height/2 so apex at 0. Good. Scale y length. Use group scale? If group scale y, cone height scales and center? Put cone mesh position y=-0.5, geometry height 1, apex at 0? ConeGeometry height 1 centered, apex at +0.5, base -0.5. Position y=-0.5 => apex 0, base -1. Scale group y = length. Good. Radius scale x/z = width. Use group scale (width, length, width). But if group scale y length, cone base at -length. Good.
Need flicker: scale length * (0.9+0.1 sin...). Use elapsed real time. Light intensity flicker.
Mach diamonds: small octahedron meshes along plume at y=-0.2,-0.35,... with additive material. Scale with plume. Could add to plume group. But group scale distorts. Fine.
Need point light at rocket nozzle world. Add to rocket group at y=-2? PointLight. Intensity maybe 5000? Three r155 physically correct lights? Use intensity 2000, distance 300, decay 2. At high alt still. Flicker. It lights pad/rocket. Need castShadow false.
Need smoke particle system. Need spawn from trench at world x around 0, z around 0, y=1. When thrust and alt< maybe 30? Actually at liftoff. Spawn rate 80/s sim. At t<20. Use accumulator. Need particles arrays max 500. Attributes position, size, alpha, color. Update each frame with simDt. For each alive: pos += vel*dt; vel.y += buoyancy*dt; vel.x/z damp; size += growth*dt; alpha = life/maxlife * base. Need roll sideways: initial vx = ±(10-30), vz random, vy=2. Then after 1s, vy increases. Could use age. At ground, y clamp 1. Smoke should billow. Use color white/gray. Use ShaderMaterial with vertex colors? Use attribute color. Need gl_PointSize. Use texture? Procedural radial. Good. Need depthWrite false, transparent, blending Normal. Render order maybe 2. But smoke should be occluded by rocket? depthTest true. Fine.
Need contrail. Use LineBasicMaterial color white transparent opacity 0.55. But line may be thin. Could use two lines? Maybe use Points? Requirement visible. Use Line with linewidth ignored. Could create TubeGeometry dynamic? Too heavy. Use Line plus a Points cloud along trail with small size? Could add Points with same positions, size 2, opacity .3. But "drawn from trail points". Use Line. At high alt visible against black. Good. Maybe use additive blending? White. Use LineBasicMaterial color 0xffffff, transparent true, opacity 0.7, depthWrite false. Contrail drift: update positions with age. Need ages array. On step push 0. Each frame increment ages by real? Use simDt. Contrail positions = trail + wind*age. Wind vector maybe (2,0,1) m/s? Over 200s drift 400m, visible. But line from trail points. Good. Need if trail length > max. Use max 20000.
Need stars. Create BufferGeometry with 3000 random points on sphere radius 2e7. PointsMaterial size maybe 80? With sizeAttenuation false? If size in pixels. Use PointsMaterial size 1.5, sizeAttenuation false, transparent, opacity 0. But if sizeAttenuation false, size pixels. Good. Color white. Need stars visible above 70km. Set material.opacity = smoothstep(70000,100000,alt). Also maybe sky darkens. Stars sphere follows camera. But PointsMaterial fog false. depthWrite false. Render order maybe 1. Sky sphere render order 0. Stars 1. Need stars behind? Sky sphere BackSide at radius 3e7, stars radius 2e7 inside. With depthTest false? If sky depthWrite false, stars visible. Set stars depthTest false? Then always visible even through Earth? Could be bad. But above 70km, Earth below. Fine. Set depthTest false, renderOrder 2. Sky renderOrder 0. Stars renderOrder 1. But if depthTest false, stars render over rocket? Render order after? If stars renderOrder 1 and rocket default 0, stars drawn after and depthTest false would overlay rocket. Bad. Set stars depthTest true, depthWrite false. Sky depthWrite false. Stars at 2e7, depth test against rocket? Rocket closer, stars fail where rocket. Good. But sky sphere depthWrite false, stars depth test against cleared depth (far) pass. Fine. Render order stars 1 after sky. Rocket default 0 drawn before stars? Opaque objects sorted? Render order. Stars transparent rendered after opaque. Depth test works. Good.
Need sky sphere follows camera. Stars follows camera. Use group? Update positions each frame to camera position. Sky sphere position copy camera. Stars position copy camera. But stars sphere radius 2e7, camera far 5e7. Good.
Need Earth sphere. At ground, camera near y=8, Earth sphere radius 6.371e6 center y=-R. Top at 0. The sphere surface near camera is below ground. Local ground covers. At high alt, see curve. Need Earth material. Use ShaderMaterial with procedural. Need lighting? Could use MeshStandardMaterial with vertex colors. Simpler custom shader with sun direction and noise. But need aerial perspective? Earth at distance, fog maybe. Use ShaderMaterial with fog? Could include fog. But at high alt fog density low. Hmm.
Maybe use MeshStandardMaterial with color 0x2a6f9e, roughness 1, metalness 0. Add a second sphere slightly larger with transparent blue atmosphere? Could add atmosphere glow shader. But requirement atmospheric scattering sky. Sky shader enough. Earth can be simple. But "curve of Earth" visible. Use sphere with MeshStandardMaterial color 0x2b6f8f. Add land patches? Could use vertex colors generated with noise. Let's implement CPU vertex colors on SphereGeometry(6371000, 128, 64). For each vertex, compute normalized position, use simple 3D value noise? Could use sin combinations to create continents. Color if noise > threshold green/brown else blue. But at ground, sphere under local ground. At high alt, looks Earth-like. Use MeshStandardMaterial vertexColors true, roughness 1. Need compute normals. SphereGeometry has. Use color attribute. Use deterministic pseudo-noise: n = sin(x*3.1+...)+...; if n>0.2 land. But from space, continents. Fine. Need not too expensive. 128*64 ~8k vertices. Good.
Need ocean horizon behind pad: local ocean plane with MeshStandardMaterial color 0x2a6f8f, roughness 0.2, metalness 0.1. Maybe add subtle shader? No external. Could use MeshStandardMaterial. Add fog.
Need ground procedural texture. Use CanvasTexture for ground: 512x512 green/brown noise. Repeat 50. MeshStandardMaterial map. Concrete texture canvas gray noise. Use for pad. Vegetation instanced. Roads dark planes. Buildings boxes.
Need sky shader. Need sun. Need aerial perspective: scene.fog = new THREE.FogExp2(0xb8d4e8, 0.000025). At altitude, fog density maybe reduce to 0.000002? But if camera high, distance to ground huge, fog would white out Earth. We can set fog density based altitude: density = 0.000025 * exp(-alt/20000) + 0.0000005. At 100km ~0.0000005. Good. But scene.fog affects sky? ShaderMaterial no fog unless include. Fine. Stars no fog. Earth standard material fog true, at high alt density low. Good.
Need renderer setAnimationLoop. Use clock? Use performance? Use THREE.Clock. delta = clock.getDelta(); clamp. simDt = Math.min(delta,1/30)*speed. But if paused, no step. Need still update effects? If paused, maybe freeze. Use dt=0 for effects if paused? Probably. Render loop calls step only when not paused. For camera smoothing use real delta even paused? Could still. But paused should freeze simulation; camera can settle. Use real dt for camera. Effects use simDt if not paused else 0. Need speed from state. state() returns speed. But calling state each frame allocates. Fine. Could use getSpeed internal. Need overlay update every frame.
Need first frame ready. Use let firstFrame=true; after composer.render(); if firstFrame { (window as any).__ready=true; firstFrame=false; }.
Need expose __scene, __camera, __renderer. Also __rocket.
Need TypeScript strict. Need avoid implicit any. Need type definitions. Use any for window. Need no unused? tsc noUnusedLocals not necessarily. But strict includes noImplicitAny. We can have unused okay unless noUnusedLocals. Not specified. Fine.
Need imports addons. Potential OutputPass import path. Three r160+ has OutputPass. If older? likely. Could avoid OutputPass and use renderer.outputColorSpace? EffectComposer render targets may need output pass. Use OutputPass. If import fails compile? The package includes. Good.
Need UnrealBloomPass constructor (resolution: Vector2, strength, radius, threshold). Good.
Need EffectComposer setSize. On resize.
Need renderer.setPixelRatio(Math.min(devicePixelRatio,2)).
Need append canvas.
Need CSS overlay. Use document.createElement. Need style. Use textContent. Buttons. Need no external HTML. Fine.
Need buttons event. Use type button.
Need speed display. state speed. Need overlay update. Use mission data T+ time, altitude km, velocity. Maybe speed. Use innerHTML? Use textContent. Build spans. Simpler overlay div with pre. Update textContent. Buttons separate. Need show speed. Use overlay.innerHTML? Fine.
Need create label. Use document.body.appendChild.
Need pointer events. CSS.
Need reset button? Not required but maybe. Could add. But only three buttons for speed. Could add reset? Not necessary. Maybe add pause? Not required. Avoid extra.
Need physics step details:
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; }
But state speed is playback speed, not velocity magnitude. The spec state(): { t, alt, vel, acc, pitch, speed }. Here speed likely playback speed? It says "state().speed returns the current value" referring playback speed. But also "velocity" in overlay. So state.speed is time scale. Need not include velocity magnitude. Use speed = getSpeed(). Good. Overlay velocity compute from internal vx,vy. Could expose? state doesn't include horizontal. We can compute speed magnitude for overlay via internal. Need state speed time scale. Good.
Need window.__rocket object. Type. Use const rocket = { reset, step, state, trail, paused }. Need paused property mutable. If object literal with paused boolean. Methods close over. state returns new object. trail same array. reset trail.length=0. Need keep same array object. Good.
Need viewerChoice: number | null. setSpeed. reset sets null. getSpeed: if choice !== null return choice; return t<10?1:10.
Need step(dt): if !isFinite or <=0 return. Use remaining. While remaining > 1e-9. sub = Math.min(remaining,0.02). Integrate. Need pitch at current t? Use midpoint? Use t + sub*0.5 for pitch and mass? For accuracy. Use current t. Equations. At each sub:
const tMid = t + sub*0.5;
const pitch = pitchAt(tMid);
const mass = massAt(tMid);
const thrust = thrustAt(tMid, mass);
const g = g0 * (R/(R+alt))^2;
const ax = thrust*Math.sin(pitch)/mass;
const ay = thrust*Math.cos(pitch)/mass - g;
vx += ax*sub; vy += ay*sub;
x += vx*sub; y += vy*sub;
if y<0 { y=0; if vy<0 vy=0; }
t += sub;
remaining -= sub.
Need if t crosses 200 within sub, mass/thrust at mid. Fine.
Need state acc = net vertical acceleration at current t. Compute. If on pad and t=0, positive. If after clamp maybe. Use function verticalAccel(t, alt, mass). At t=0. Good.
Need pitch never decreases. pitchAt uses t. At t>150 0.5. Good.
Need trail append after step. world point: x, y+2, 0. But if rocket rotates, base. Fine. If trail length >= max? We can if length < max push. But requirement one per step call. If max reached, can't. Max high enough. Could if full shift? But keep same array. Use if length >= MAX_TRAIL then trail.shift()? That violates one per? Not likely. Use max 50000. At 60fps 200s/ speed? Actually one per render frame. At 30x, 200s sim in 6.7s, 400 points. At 1x 12000 points. Max 50000. Fine.
Need reset trail length 0. Also contrail ages length 0. Smoke reset? Probably clear particles. Reset should reset effects. Do.
Need update visuals:
- get state s = rocket.state() maybe. But state speed. Use internal? state returns alt, pitch. Use.
- rocketGroup.position.set(x, alt+2, 0). Need x from state? state doesn't include x. Need expose? Could use internal getRenderState? Or use trail last point? Better maintain internal position and use in update. Since same closure? We can define updateScene function inside main with access to physics state? Need structure.
Could define physics object with internal state and methods, plus maybe getPosition. But window.__rocket only specified. We can add extra? Fine. But state doesn't include x. Use internal variables in outer scope. Simpler define all in one module scope: let simTime, simX, simY, simVX, simVY, etc. rocket object methods use. updateVisuals uses. Good.
Need trail array. Good.
Need create scene before rocket? We can define physics first then scene. Or scene first. Need rocket object after functions. Fine.
Need update rocket group. Need plume. Need camera.
Need camera logic:
const padCameraPos = new THREE.Vector3(75, 10, 95);
const padCameraTarget = new THREE.Vector3(0, 35, 0);
let cameraInitialized = false;
function updateCamera(dt, alt, x) {
  const rocketWorld = new THREE.Vector3(x, alt+2, 0);
  let desiredPos, desiredTarget;
  if (alt < 85 && simTime < 20?) { desiredPos = padCameraPos; desiredTarget = new Vector3(0, Math.min(70, 10+alt*0.8), 0)? } 
But "low camera near pad looking up at liftoff; once clears tower viewer travels with it". At alt<85 fixed. But rocket at x maybe small. Look at rocket. Use target = rocketWorld + (0,20,0). Camera fixed. At alt 0, target y=22. Camera y=10 looking up. Good.
When alt >=85, chase. desiredPos = rocketWorld + offset. Offset maybe (-55, 22, 75) but if rocket x increases, camera behind. desiredTarget = rocketWorld + (0, 15, 0) maybe. Need see plume below? Look slightly below? Use target = rocketWorld + (0, 5, 0). Camera offset y 25. Good.
Smooth: if !initialized set camera.position.copy(desiredPos); target.copy. Else lerp factor 1-exp(-3*dt). But transition at 85 may be abrupt desired but smooth. Need camera near pad at t<10. At alt 85 around t? With acceleration ~3 m/s2, t~7.5? Actually alt 85 at t~7.5, before 10. Tower 80. "once clears tower". Good. But speed at t<10 1. Then chase. Fine.
Need camera lookAt smoothed target. Use cameraTarget.lerp(desiredTarget, factor); camera.lookAt(cameraTarget). Need camera up. At high alt, maybe roll? no.
Need camera offset within 100m. (-55,22,75) length sqrt(3025+484+5625)=95.6. Good. At high alt, same. Need see coast. Fine.
Need maybe camera FOV 55. At liftoff low. At high alt maybe 60. Keep.
Need sky altitude uniform = alt. Update sky material uniforms. Sky sphere position camera. Stars opacity. Earth? local fog density.
Need sun. Sky shader sun direction. Use uniform sunDirection. Need sun disk. Fragment:
varying vec3 vWorldPosition;
uniform vec3 sunDirection;
uniform float altitude;
void main() {
 vec3 dir = normalize(vWorldPosition - cameraPosition);
 float h = clamp(dir.y, -1.0, 1.0);
 float altFactor = smoothstep(0.0, 100000.0, altitude);
 vec3 zenith = mix(vec3(0.12,0.38,0.85), vec3(0.0,0.0,0.0), altFactor);
 vec3 horizon = mix(vec3(0.78,0.86,0.93), vec3(0.02,0.03,0.06), altFactor);
 float grad = pow(clamp(1.0 - max(h,0.0),0.0,1.0), 2.0); // horizon
 vec3 col = mix(zenith, horizon, grad);
 // below horizon dark? 
 if (h < 0.0) col = mix(col, vec3(0.15,0.2,0.25), clamp(-h*3.0,0.0,1.0));
 float sun = max(dot(dir, normalize(sunDirection)),0.0);
 col += vec3(1.0,0.85,0.6) * pow(sun, 800.0) * 3.0;
 col += vec3(1.0,0.7,0.4) * pow(sun, 8.0) * 0.15 * (1.0-altFactor);
 gl_FragColor = vec4(col,1.0);
}
Need tone mapping? ShaderMaterial toneMapped false. Colors maybe >1. Bloom may pick sun? Fine. But sky should not bloom too much. UnrealBloom threshold .85, sun disk bright. okay.
Need stars. PointsMaterial size 1.5 sizeAttenuation false. But with pixel ratio? size in pixels. Fine. opacity. Need color. Use BufferGeometry positions on sphere. Use random. Need deterministic. Use mulberry32.
Need Earth vertex colors. Use SphereGeometry. Need color attribute. For each vertex position normalized. Use noise. Use simple:
const n = Math.sin(p.x*0.0015 + Math.sin(p.z*0.0011)*2.0) + Math.cos(p.y*0.0017 + p.z*0.0013) + Math.sin((p.x+p.z)*0.0007);
if n>0.4 land green/brown else ocean blue. But sphere positions in meters. Frequencies. Use normalized coordinates * frequencies. Let nx = x/R etc. n = sin(nx*8+...)+...; threshold. Color. Need land at Florida? Not important. Could make local area land? The local ground covers. At high alt, random.
Need Earth material MeshStandardMaterial vertexColors true roughness 1 metalness 0. Need sun light. Directional light at sun. At high alt, Earth lit. Good.
Need atmosphere glow around Earth? Could add a slightly larger sphere with ShaderMaterial additive, BackSide? Might be nice. But not necessary. Could add simple fresnel atmosphere sphere radius R+50000, transparent additive, depthWrite false. Shader with view angle. But sky already. At high alt, blue rim. Add.
Need local ground. Use PlaneGeometry(30000,20000) rotated -PI/2. Position z=9200? Wait plane geometry width x, height y; rotate -PI/2 around X maps y to z? Plane local y becomes -z? Let's compute: rotateX(-PI/2): (x,y,0) -> (x, 0, -y)? Actually rotation X -90: y' = y cos - z sin = 0? z' = y sin + z cos = -y. So local y positive -> z negative. Plane centered. To cover z from -800 to 19200, center z=9200, height 20000. Local y range -10000..10000 maps z = -local y + center? z = center - local y. So z range center-10000=-800 to center+10000=19200. Good. Position (0,0,9200). width 30000 x. Ocean plane width 60000 height 40000 center z=-20800 -> z range -40800 to -800. Good. y=-0.2. Land y=0. Use ground texture repeat. Need texture mapping. PlaneGeometry UV. CanvasTexture repeat set 40,30. For ocean maybe no texture, color. Add slight normal? no.
Need roads: create plane strips dark gray at y=0.05. Maybe along x and z. Use PlaneGeometry(20000, 12) rotated. Position. Another. Low buildings: boxes around at z 300-2000, x random. Use InstancedMesh? Simple 30 boxes. Materials. Need not too many. Add roads.
Vegetation: InstancedMesh of IcosahedronGeometry(1,0) or ConeGeometry. 600 instances. Place random x,z excluding pad radius 150 and ocean z<-800. Scale 2-8. Color variations? InstancedMesh supports instanceColor. Use setColorAt. MeshStandardMaterial vertexColors? For instanceColor, material color white. Need setColorAt. Good. Use dummy Object3D. Place y = scale*0.5. Random. Need deterministic.
Pad: concrete box 80x2x80 at y=0? Top y=1. If pad top y=1, rocket base at y=2? Hmm. Let's set pad top y=0.5. Concrete box height 1, center y=0.0? Top 0.5. Rocket base at alt+2.0. Nozzle at 2.0, 1.5 above pad. Flame trench. Fine. Pad box 90x1x90 center y=0.0 top 0.5. Add flame trench dark box 12x0.2x70 at y=0.55? Actually trench should be depression. Use dark plane on top. Add side walls? Simple dark rectangle. Add launch mount: cylinder/box at center y=1.2. Rocket sits. Maybe mount arms.
Tower: group at x=-14, z=0. Height 85. Lattice. Use cylinders. Need helper beamBetween(a,b,r,mat). Use CylinderGeometry(1,1,1,6) and scale. For each beam, create mesh, position midpoint, quaternion setFromUnitVectors(up, dir). Many. Use shared geometry/material. Add to group. Lattice tower: 4 vertical legs at corners of square 6x6, from y=0 to 85. Cross braces every 8m on 4 sides. Use cylinders radius 0.25. Maybe 4 legs + 10 levels*4 sides*2 diagonals = 84 beams. Fine. Add platforms boxes every 20m. Umbilical arm to rocket at y=50. Use box.
Lightning masts: 3 at positions around pad radius 120, height 140. Lattice tapered. Use 3 legs? Create 3 or 4 legs from base radius 4 to top radius 0.5. Cross braces. Maybe 3 masts * 4 legs + 15 levels*3 sides*? ~200. Fine. Use same material. Add red/white? Use light gray. Maybe top sphere.
Need shadows: tower castShadow. Many meshes castShadow true. Could be heavy but okay. Set only main. Use beam meshes castShadow true? 300 shadow draw calls. Might be okay. Could set castShadow false for lattice to save. But shadows from sun. Rocket and pad. Set tower castShadow true? Maybe. Use renderer shadow map 2048. Fine.
Need rocket markings canvas. Function createRocketTexture(): CanvasTexture. Canvas 512x1024. Fill white. Draw flag at top? Since cylinder UV wraps, texture repeated around. Draw vertical "FALCON 9" maybe. Need visible. Use ctx.fillStyle '#fff'; fillRect. Draw US flag: blue canton, red/white stripes. Draw at x=40,y=80,w=180,h=100. Draw text "FALCON 9" rotated? Canvas text. Use font 'bold 64px sans-serif'. Fill black. Maybe draw "SPACEX" vertical. Since texture wraps, text may appear. Use ctx.save translate rotate. Fine. Need texture.colorSpace = THREE.SRGBColorSpace. anisotropy maybe.
Need body cylinder with map. CylinderGeometry(1.85,1.85,45,32,1,false). Position y=25? Let's define:
- engine section: cylinder radius 1.85 height 3 at y=1.5? Nozzles below.
- first stage body: height 41 from y=3 to 44, center 23.5.
- interstage: height 3 at y=45.5? dark.
- second stage: height 10 from y=47 to 57, center 52.
- fairing: from y=57 to 70, lathe.
Total 70. Nozzles from y=0 to 3. Body starts 3. Good.
Rocket group origin at nozzle exit y=0. At alt 0, group y=2.0, nozzle exit at 2.0, pad top 0.5. Flame down to -? plume length 25 extends below pad into trench. Fine.
Engine section: cylinder radius 1.85 height 3 at y=1.5, dark metal. Nozzles: 9 cones at y=0.5? Nozzle geometry ConeGeometry(0.35,1.2,12,1,true) open? Cone apex? Nozzle should bell. Use CylinderGeometry(0.25,0.55,1.2,12,1,true) maybe. Position y=0.6. 8 around radius 1.1 plus center. Dark. Add.
Interstage dark band: cylinder radius 1.86 height 2.5 at y=45.5, material dark. Add maybe composite.
Second stage white cylinder height 10 at y=52.5.
Fairing: LatheGeometry points from y=0 to 13 radius profile. Need position y=57. Points: (0,0)? Lathe rotates around Y. Use Vector2(radius, y). Start at (1.85,0), (1.85,2), (1.7,5), (1.3,8), (0.7,11), (0,13). LatheGeometry(points,32). Position y=57. White. Add maybe separation line.
Need body map on first stage and second? Use same material. Fairing white.
Need "visible interstage and darker band" yes.
Need flag/lettering on canvas texture. Good.
Need plume group child of rocket. Since rocket rotates, plume rotates. Good.
Need point light child at y=-1. Maybe.
Need smoke world. Spawn at world pad. Since rocket moves, at liftoff. Use world positions. Good.
Need update effects with simDt. Need spawn accumulator. At each frame if not paused:
const thrustOn = simTime < 200 && simTime >=0; if (simTime < 25 && simY < 40) spawn. But at t=0 before step? Render after step. Use state. Spawn rate maybe 120/s. At speed 10 after 10s, simDt 0.166 per frame, spawn 20 per frame. Fine. Max 600.
Need particle arrays. Use fixed max 700. Attributes. Initialize alpha 0. For each spawn find dead. Use cursor. Update all. Need geometry attributes needsUpdate. Use Float32Array. ShaderMaterial with attributes size, alpha, color. Need vertex shader:
attribute float size;
attribute float alpha;
attribute vec3 color;
varying float vAlpha;
varying vec3 vColor;
void main() {
 vAlpha=alpha; vColor=color;
 vec4 mvPosition = modelViewMatrix * vec4(position,1.0);
 gl_PointSize = size * (400.0 / max(1.0, -mvPosition.z));
 gl_PointSize = clamp(gl_PointSize, 1.0, 512.0);
 gl_Position = projectionMatrix * mvPosition;
}
Fragment:
varying float vAlpha; varying vec3 vColor;
void main() {
 vec2 c = gl_PointCoord - vec2(0.5);
 float d = length(c);
 float a = smoothstep(0.5, 0.05, d) * vAlpha;
 if (a < 0.01) discard;
 gl_FragColor = vec4(vColor, a);
}
Need color attribute name maybe 'color' conflicts with built-in? ShaderMaterial with vertexColors? If attribute color declared, okay. But Three may inject? For ShaderMaterial, built-in attributes position, normal, uv. color not unless vertexColors. We can name 'pcolor' to avoid. Use attribute vec3 pcolor. Good.
Need blending Normal, transparent true, depthWrite false. Need smoke lit? Shader unlit. Colors white/gray. Fine.
Need particle update. Store velocities in Float32Array max*3, life, maxLife, baseSize, growth. Use arrays. Spawn sets. Update:
for i: if life>0: life-=dt; age = maxLife-life; pos += vel*dt; vel.y += 1.5*dt; vel.x *= (1-0.2*dt); ... size = baseSize + growth*age; alpha = clamp(life/maxLife,0,1)*0.55; if y<1 { y=1; vel.y=abs(vel.y)*0.2; } 
Need color maybe white. Set pcolor. For smoke, color 0.9. For steam white. Could vary. Use color array.
Need contrail update. Need ages. On step push 0. In update, for each age += dt (sim). Then positions = trail + wind*age. But if paused dt=0. Need update geometry. Use max. Need line geometry positions. Need if trail length changes. Use setDrawRange(0, trail.length). Need positions attribute needsUpdate. For points maybe. Use line. Need line visible. At t=0 no trail. Good.
Need "contrail stays in sky and drifts slowly." Ages. Wind (1.5,0,0.8). At 200s drift 300m. Good.
Need camera target and rocket. Need update sky. Need sun. Need renderer. Need resize.
Need use clock. `const clock = new THREE.Clock();` In setAnimationLoop callback receives time? Use clock.getDelta. Good.
Need first frame. After composer.render. But composer render may not render if? yes.
Need setAnimationLoop(() => { ... }). Need delta clamp. `const rawDelta = Math.min(clock.getDelta(), 0.1);` But requirement render loop calls step(min(delta,1/30)*speed). Use `const delta = Math.min(clock.getDelta(), 1/30);` Then if !paused step(delta*speed). But if tab inactive, delta clamped. Good. Use delta for camera? Use raw? We can use delta. Fine.
Need speed changes at t<10. At t=0 speed 1. At t>=10 speed 10. step uses speed before step. At crossing, next frame. Fine.
Need overlay update. Use `const s = rocket.state();` speed. altitude km. velocity magnitude from simVX/VY. T+ format. Use `t.toFixed(1)`. Overlay text. Buttons active? Could update class. Need not.
Need window.__rocket assignment. Type any. `const rocket = { ... }` with paused boolean. But methods need `this`? Use object. `paused: false`. step uses paused? no. state returns. reset. Need setSpeed function. Buttons call `setViewerSpeed(1)` etc. Need reset clears. Expose maybe not. Fine.
Need window.__rocket = rocket; Type assertion. `(window as any).__rocket = rocket;`.
Need __scene etc after creation. `(window as any).__scene = scene;` etc.
Need __ready after first frame. Good.
Need no external assets. Canvas textures only.
Need ensure tsc strict. Let's plan code structure.

Imports.
Constants and types.
Seeded random.
DOM overlay creation maybe after renderer? Need document body. We can create before.
Renderer:
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
Need CSS canvas display block.

Scene:
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xb9d5e8, 0.000025);
Camera:
const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.5, 50000000);
camera.position.set(75,10,95);
Need scene add.

Sky:
const skyGeo = new THREE.SphereGeometry(30000000, 32, 16); // radius 30 million. Camera far 50m. At alt 100km, sphere follows camera. Good.
ShaderMaterial side BackSide, depthWrite false, uniforms. Need `gl_FragColor` with WebGL2? ShaderMaterial uses GLSL1 by default. Fine.
`const sky = new THREE.Mesh(skyGeo, skyMat); sky.frustumCulled=false; sky.renderOrder=-10; scene.add(sky);`
Need sky follows camera. At ground, sphere radius 30m? 30,000,000. Camera far 50,000,000. Good.
Stars radius 25,000,000. Points. `frustumCulled=false`. material depthWrite false, transparent true, opacity 0. `sizeAttenuation: false`, size 1.6. Need `fog:false`. PointsMaterial has fog property. Set `fog: false`. `depthTest: true`. renderOrder=-5? Transparent objects render after opaque. RenderOrder -5 maybe before? Transparent sorted. Sky is opaque? ShaderMaterial transparent false, renderOrder -10. Stars transparent renderOrder -5. They render after opaque? Actually transparent pass after opaque regardless renderOrder? RenderOrder within. Stars after sky. Good. But stars may render after rocket? Transparent pass after opaque, depthTest true so rocket occludes. Good.
Need stars positions random on sphere. Use `const starPos = new Float32Array(3000*3);` random direction. Use seeded. `const v = new THREE.Vector3();` random. Use spherical. y maybe. Fine.
Earth:
const earthGeo = new THREE.SphereGeometry(R, 128, 64); // 6.371e6. Need position y=-R. Add vertex colors. Use `const pos = earthGeo.attributes.position;` `const colors = new Float32Array(pos.count*3);` For each, nx = pos.getX(i)/R etc. Use noise. Set. `earthGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));` Material MeshStandardMaterial({vertexColors:true, roughness:1, metalness:0}). Earth mesh position (0,-R,0). Need `earth.receiveShadow`? no. `earth.castShadow=false`. Scene add.
Potential issue sphere geometry radius huge and camera near ground; top at y=0. The sphere triangles near top. Local ground at y=0.1. Fine. But camera at y=10 inside? Actually camera above surface, outside sphere? Sphere center -R, radius R, top at 0. Camera y=10 is outside sphere (above). Good. At high alt outside. Fine.
Atmosphere glow: sphere radius R+80000, ShaderMaterial additive, side BackSide? For glow around Earth from space, use BackSide? If camera outside, BackSide renders inside? For atmosphere shell, use FrontSide with additive and fresnel. But could obscure. Maybe skip.
Ocean/ground:
Canvas textures. Need functions.
`function makeNoiseTexture(base: string, variance: number, size=256, repeatX=1, repeatY=1): THREE.CanvasTexture` But strict. Use.
Ground texture: canvas 256, fill green, random pixels. Use `ctx.fillStyle = ...`; for loops. Use seeded random. `texture.wrapS = texture.wrapT = THREE.RepeatWrapping; texture.repeat.set(40,30); texture.colorSpace = THREE.SRGBColorSpace; texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` Need renderer defined. Good.
Concrete texture similar gray.
Ground plane:
const landMat = new THREE.MeshStandardMaterial({map: groundTex, color:0xffffff, roughness:1, metalness:0});
const land = new THREE.Mesh(new THREE.PlaneGeometry(30000,20000), landMat); land.rotation.x = -Math.PI/2; land.position.set(0,0,9200); land.receiveShadow=true; scene.add(land);
Ocean:
const oceanMat = new THREE.MeshStandardMaterial({color:0x2a6f8f, roughness:0.25, metalness:0.1});
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(60000,40000), oceanMat); rotation; position (0,-0.2,-20800); receiveShadow true? no. scene.add.
Need horizon behind pad at z=-800. Good.
Roads: create plane geometry 20000x14, material dark. rotation. position y=0.06. One along x at z=300? Another along z at x=400. Use.
Buildings: for i 0..30, box geometry maybe shared. Use MeshStandardMaterial colors. Position x random -2000..2000, z 500..5000, y height/2. Avoid pad. Add.
Vegetation: InstancedMesh. Need `const vegGeo = new THREE.IcosahedronGeometry(1, 0);` `const vegMat = new THREE.MeshStandardMaterial({color:0xffffff, roughness:1, metalness:0, vertexColors:false});` For instanceColor, material color white. `const veg = new THREE.InstancedMesh(vegGeo, vegMat, 700);` `veg.instanceMatrix.setUsage(THREE.StaticDrawUsage);` Loop. Use dummy. Position. Need avoid ocean z<-700 and pad radius <120. Use while attempts. Scale. `dummy.position.set(x, sy*0.5, z); dummy.scale.set(sx,sy,sz); dummy.rotation.y=rand*Math.PI*2; dummy.updateMatrix(); veg.setMatrixAt(i,dummy.matrix);` Color: `const c = new THREE.Color().setHSL(0.25+rand*0.08, 0.4, 0.25+rand*0.15);` `veg.setColorAt(i,c);` Need `veg.instanceColor!.needsUpdate = true` after. But instanceColor may be null until setColorAt. After loop, `if (veg.instanceColor) veg.instanceColor.needsUpdate = true;`. `veg.castShadow = false; veg.receiveShadow = true;` scene.add.
Pad:
concrete texture. `const padMat = new THREE.MeshStandardMaterial({map: concreteTex, color:0xdddddd, roughness:0.9, metalness:0.0});`
`const pad = new THREE.Mesh(new THREE.BoxGeometry(90,1,90), padMat); pad.position.y=0; pad.receiveShadow=true; pad.castShadow=true; scene.add(pad);` Top 0.5.
Flame trench: dark box/plane. `const trench = new THREE.Mesh(new THREE.BoxGeometry(14,0.2,80), new THREE.MeshStandardMaterial({color:0x111111, roughness:1})); trench.position.set(0,0.55,0);` It sits on top, looks like dark strip. Add side walls? maybe.
Launch mount: cylinder radius 6 height 2 at y=1.5? `new THREE.CylinderGeometry(6,7,2,16)`, dark metal. position y=1.5. Rocket base at y=2.0, mount top 2.5? Hmm. Set mount height 1.5 center y=1.25 top 2.0. Rocket nozzle at 2.0. Good.
Tower group. Need helper `createBeam(a,b,r,mat)`. Use shared `beamGeo = new THREE.CylinderGeometry(1,1,1,6);` But scaling radius? Cylinder radius 1 height 1. For beam, scale (r, length, r). Orientation. Use `mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize())`. Need dir clone. Position midpoint. Add to group. Material. CastShadow true maybe. Use `const towerMat = new THREE.MeshStandardMaterial({color:0x8a8f94, roughness:0.6, metalness:0.6});`
Function addBeam(group, a, b, r). Use new Vector3. Many allocations but setup only. Fine.
Tower: group position (-16,0,0). Height 88. Square half 3.5. legs at corners. For levels 0..10 y=level*8. Add horizontal beams at each level around square. Diagonals. Use addBeam. Add platforms every 16m: box 8x0.4x8 at y. Add umbilical arm at y=52 from tower to rocket: box length 12? Tower at x=-16, rocket x=0. Arm extends +x. `new THREE.BoxGeometry(12,1,2)` position x=6? group local. Add.
Lightning masts: function createMast(x,z,height). Group. 3 legs? Use 4 legs tapered. Base half 4, top 0.5. Levels 12. For each level, compute radius. Add vertical segments between levels at corners. Add horizontal ring and diagonals. Use addBeam. Maybe 4*12 + 4*12*? ~200 per mast. 3 masts 600 beams. Could be heavy but okay. Maybe 2 masts? Requirement tall lattice masts around pad. Use 3. To reduce, levels 8. 3* (4*8 vertical + 4*8 horizontal + 4*8 diag) = 288. Fine. Height 140. Add red beacon sphere at top. Use MeshBasicMaterial red. Add.
Rocket:
`const rocketGroup = new THREE.Group(); scene.add(rocketGroup);`
Materials. Body texture. `const bodyMat = new THREE.MeshStandardMaterial({map: rocketTex, color:0xffffff, roughness:0.45, metalness:0.15});`
First stage cylinder height 41 at y=23.5. `new THREE.CylinderGeometry(1.85,1.85,41,32,1,false)`. castShadow true receiveShadow true.
Engine section cylinder height 3 at y=1.5 dark.
Interstage cylinder height 3 at y=45.5 dark. Maybe radius 1.86.
Second stage height 10 at y=52.5 bodyMat.
Fairing lathe at y=57. Need points. `const fairingPts = [new THREE.Vector2(1.85,0), ...]`. LatheGeometry(fairingPts,32). Position y=57. castShadow.
Nozzles: 9. Use `const nozzleGeo = new THREE.CylinderGeometry(0.28,0.55,1.2,12,1,true);` Material dark metal side double? `side: THREE.DoubleSide`. For i 0..8, angle. center at radius 1.05 for 8, center 0. position y=0.6. Add. Maybe engine bells.
Add raceway? small box along body. Not necessary.
Markings texture. Good.
Plume:
`const plumeGroup = new THREE.Group(); plumeGroup.position.y = 0; rocketGroup.add(plumeGroup);`
Core cone: `new THREE.ConeGeometry(1.2,1,16,1,true)` material MeshBasicMaterial({color: new THREE.Color(4,3.2,1.2), transparent:true, opacity:0.95, blending:AdditiveBlending, depthWrite:false, side:DoubleSide, toneMapped:false})` But color values >1? THREE.Color accepts >1? `new THREE.Color(4,3,1)` yes. MeshBasicMaterial color. Need toneMapped false. Position y=-0.5. Scale? We'll scale group. Outer cone radius 2.2, color orange (3,1.2,0.2), opacity .5. Add. Inner white. Mach diamonds: 5 octahedrons. `new THREE.OctahedronGeometry(0.5,0)` material additive white. Position y=-0.15 - i*0.12. Scale maybe. Add to plumeGroup. But group scale y length will stretch diamonds. Fine.
Need plumeGroup scale set each frame. `const plumeLength = 22 + 90*(1-Math.exp(-alt/12000));` At ground 22, at 100km 112. Width = 1.0 + 1.8*(1-exp(-alt/15000)). `plumeGroup.scale.set(width, plumeLength, width);` But core cone geometry height 1, radius 1.2. Scaling x width. Good. Flicker: multiply length by 0.92+0.08*sin. Need not too.
Point light: `const plumeLight = new THREE.PointLight(0xffb060, 4000, 400, 2);` position y=-2. Add to rocketGroup. In three r155 physically correct, intensity 4000 maybe. Need test. With ACES. Set castShadow false.
Need maybe engine glow sprite? Could add sprite with radial texture? Not necessary.
Smoke:
Create max 700. Geometry attributes. ShaderMaterial. Points. `smoke.frustumCulled=false;` scene.add. Need update. Use arrays.
Need contrail:
`const MAX_TRAIL = 50000; const trailPositions = new Float32Array(MAX_TRAIL*3);` But trail array exposed separate. Use for line. `const trailGeo = new THREE.BufferGeometry(); trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions,3)); trailGeo.setDrawRange(0,0);` `const trailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.65, depthWrite:false}));` `trailLine.frustumCulled=false;` scene.add. Need maybe `trailLine.renderOrder=1`.
Need contrail ages array. `const contrailAges: number[] = [];`
Need update line positions from trail. Use wind. For i<trail.length: age = contrailAges[i] ?? 0; positions[...] = trail[i].x + age*1.2; y + age*0.05? z + age*0.8. But trail points are world. Good. `trailGeo.attributes.position.needsUpdate = true;` Type: `const posAttr = trailGeo.getAttribute('position') as THREE.BufferAttribute;` set needsUpdate.
Need if trail length > MAX_TRAIL. Not.
Need update contrail ages each frame: for i ages[i]+=dt. But if dt=0 paused. Good.
Need smoke update. Use simDt. Need spawn based on simTime. Use `let smokeAccumulator=0;`.
Function spawnSmoke(count, simTime). Need use Math.random? Use seeded? Visual random okay. Use Math.random. Fine.
Need initial particle arrays. `const MAX_SMOKE=700;` positions etc. `const smokeLife = new Float32Array(MAX_SMOKE);` etc.
Spawn: find dead from cursor. Set life = 8+rand*10; maxLife=life; position x = (rand-0.5)*8, y=1+rand*2, z=(rand-0.5)*8; velocity x = (rand<0.5?-1:1)*(8+rand*20), z=(rand-0.5)*15, y=1+rand*4; size=8+rand*10; growth=2+rand*4; color white/gray. Need roll sideways along ground. Good.
Update: for each alive. Use `const drag = Math.max(0, 1 - 0.15*dt);` etc. `vy += 2.0*dt;` `if (y<1.2) { y=1.2; vy = Math.abs(vy)*0.3; }` `size += growth*dt;` `alpha = Math.min(1, life/maxLife) * 0.55;` Actually life decreases, alpha = life/maxLife. Good. If life<=0 alpha=0.
Need positions attribute update. `smokeGeo.attributes.position.needsUpdate = true;` etc. Type assertions.
Need smoke material. ShaderMaterial transparent. Need `depthWrite:false`, `blending:THREE.NormalBlending`. `vertexColors` not. Use pcolor.
Need spawn only if simTime < 30 and simY < 50 and thrust. At speed 10, simDt. Use accumulator += dt * 100. While >=1 spawn. At t=0 after first step. Good. But at t=0 before first step no smoke. First frame after step. Fine.
Need maybe initial steam at reset? Could prewarm? Not necessary. But liftoff photo at t=0 no smoke. After 1s. Good.
Need update rocket. `const s = rocket.state();` But state allocates. Fine. `rocketGroup.position.set(simX, simY + 2.0, 0);` Need simX. `rocketGroup.rotation.z = -s.pitch;` But if rotation around base, body tilts. Good. `plumeGroup.visible = simTime < 200;` after burn no flame. At t=200. `plumeLight.intensity = ...`. Need flicker with elapsed. Use `const flicker = 0.85 + 0.15*Math.sin(elapsed*40)+...`. Use clock elapsed? `const elapsed = clock.elapsedTime;` But getDelta updates. Use `performance.now()/1000`. Fine.
Need plume scale. `const airFactor = 1 - Math.exp(-s.alt/12000);` length = 24 + 100*airFactor. width = 1 + 2.2*airFactor. `plumeGroup.scale.set(width*(0.95+0.05*flicker), length*(0.9+0.1*flicker), width*...)`. But if plumeGroup scale y length, core cone height 1. Good.
Need plumeLight position world? Child of rocket. It moves. Intensity = 3000*(0.8+0.4*flicker) maybe. At high alt still. `plumeLight.distance = 500`.
Need camera. Use `const s = rocket.state();` alt. `const rocketWorld = new THREE.Vector3(simX, s.alt+2, 0);` But allocate each frame. Use temp vectors. Define `const tmpVec = new THREE.Vector3();` etc. Need avoid allocations.
Camera desired. If s.alt < 85: desiredPos padCameraPos; desiredTarget = (simX, s.alt+25, 0) maybe. At alt 0 target y=25. Camera y=10. Good. At alt 80 target 105? Wait s.alt+25 =105, camera looks up steep. Tower 88. Fine. But "low camera near pad looking up". Good.
When chase: desiredPos = rocketWorld + chaseOffset. chaseOffset (-55,22,75). desiredTarget = rocketWorld + (0,8,0). Need camera within 100m. Good.
Smooth factor `1 - Math.exp(-2.5*delta)`. Use delta clamped. If first frame set. `camera.position.lerp(desiredPos, factor); cameraTarget.lerp(desiredTarget, factor); camera.lookAt(cameraTarget);`
Need at high alt, camera near rocket. But if rocket x large, camera follows. Good.
Need sky update: `sky.position.copy(camera.position);` `stars.position.copy(camera.position);` `skyMat.uniforms.altitude.value = s.alt;` `starMat.opacity = THREE.MathUtils.smoothstep(s.alt, 70000, 100000);` Wait MathUtils.smoothstep(x,min,max). Yes. `const starOpacity = THREE.MathUtils.smoothstep(s.alt, 70000, 100000); starMat.opacity = starOpacity;` Need `starMat.transparent=true`.
Fog density: `const fog = scene.fog as THREE.FogExp2; fog.density = 0.000025 * Math.exp(-s.alt/18000) + 0.0000004;` At ground 0.0000254. At 100km ~0.0000004. Good. But fog color should darken? At high alt, fog color maybe black? Distant Earth should not be blue haze. Set fog.color lerp? `fog.color.setRGB`? Use `const haze = new THREE.Color(0xb9d5e8); const space = new THREE.Color(0x000000);` But at high alt, fog color black. `fog.color.copy(haze).lerp(space, smoothstep(alt,0,100000))`. Need not allocate each frame. Define colors. Good.
Need sky shader altitude. At 100km altFactor 1 black. Stars visible.
Need Earth visible. At high alt, local ground maybe. Camera far. Good.
Need update smoke and contrail before render. Use simDt. If paused, dt=0. But camera still smooth with real delta. Need speed. `const speed = rocket.state().speed;` But state call. Use `const currentSpeed = getSpeed();` internal. Need render loop uses `step(delta * currentSpeed)`. Then update effects with `delta * currentSpeed` if not paused. But if step clamps? step uses substeps. Good.
Need `paused` property. In render loop: `if (!rocket.paused) { const simDt = delta * getSpeed(); rocket.step(simDt); updateEffects(simDt); } else { updateEffects(0); }` But updateEffects also updates contrail ages with dt. If paused 0. Good. However update rocket visuals should still use state. Fine.
Need first frame ready after composer.render. If paused initially false. Good.
Need resize: camera.aspect, updateProjectionMatrix, renderer.setSize, composer.setSize. Also bloom resolution? composer handles. Need `renderer.setPixelRatio` maybe on resize? no.
Need animate. `renderer.setAnimationLoop(() => { const delta = Math.min(clock.getDelta(), 1/30); ... composer.render(); if (!ready) ... });`
Need `clock.getDelta()` first call maybe large? Clock starts on first getDelta? It returns 0. Fine.
Need overlay update every frame. Use `overlayText.textContent = ...`. Need velocity magnitude. `const vel = Math.hypot(simVX, simVY);` T+ format. Altitude km `(s.alt/1000).toFixed(2)`. Speed `s.speed`. Maybe `T+ ${s.t.toFixed(1)} s`. Good.
Need buttons. Create overlay:
`const ui = document.createElement('div'); ui.style.cssText = 'position:fixed;left:12px;top:12px;...';`
`const info = document.createElement('div'); ...`
`const controls = document.createElement('div');`
Buttons. Add event listeners. Need `setViewerSpeed`.
Need reset clears choice. Buttons active maybe. Update class in render? Could set. Not necessary.
Need maybe show "PAUSED" if paused. Not required. Could.
Need expose. After scene creation? At end. `(window as any).__scene = scene;` etc. Need before animate? yes.
Need type issues:
- `THREE.MathUtils.smoothstep` exists.
- `renderer.outputColorSpace = THREE.SRGBColorSpace;` in recent.
- `texture.colorSpace = THREE.SRGBColorSpace;`
- `MeshStandardMaterial` map.
- `InstancedMesh.setColorAt` requires instanceColor. fine.
- `geometry.getAttribute('position') as THREE.BufferAttribute`.
- `scene.fog as THREE.FogExp2`.
- `const skyMat = new THREE.ShaderMaterial({...})` uniforms type. Access `skyMat.uniforms.altitude.value` any? ShaderMaterial uniforms is `{ [uniform: string]: IUniform }`; value any. Fine.
- `new THREE.Color(4,3,1)` constructor accepts r,g,b. Good.
- `MeshBasicMaterial` `toneMapped` property exists? Material has toneMapped. Yes.
- `PointLight` constructor (color, intensity, distance, decay). Good.
- `renderer.capabilities.getMaxAnisotropy()`.
- `CanvasTexture` colorSpace.
- `THREE.SRGBColorSpace`.
- `THREE.AdditiveBlending`.
- `THREE.DoubleSide`.
- `THREE.RepeatWrapping`.
- `THREE.StaticDrawUsage`.
- `THREE.DynamicDrawUsage`.
- `THREE.PCFSoftShadowMap`.
- `THREE.ACESFilmicToneMapping`.
- `THREE.BackSide`.
- `THREE.FrontSide`.
- `THREE.NormalBlending`.
- `THREE.MathUtils.clamp`.
Need avoid `window.innerWidth` in Node? Browser only. Fine.
Need no external assets. Canvas textures generated.

Potential issue with sky sphere radius 30,000,000 and camera far 50,000,000. At alt 100km, sky follows camera. Stars radius 25,000,000. Earth radius 6,371,000. Camera at 100km, distance to Earth center ~6.47e6, far 50e6. Good.
Potential issue logarithmicDepthBuffer with ShaderMaterial? fine.
Potential issue local ground plane at y=0 and Earth sphere top at y=0. At camera y=10, ground plane visible. Ocean at y=-0.2 below land? Land ends z=-800. Ocean starts z=-800. At boundary, ocean y=-0.2, land y=0. There may be gap/cliff. Fine.
Potential issue ground plane 30000x20000 at z=9200 covers z=-800 to 19200. Ocean plane 60000x40000 at z=-20800 covers z=-40800 to -800. Good. x range ocean -30000..30000, land -15000..15000. Horizon ocean. Good.
Need roads/buildings on land. z positive. Good.
Need vegetation avoid ocean. z > -700. Good.
Need pad at origin, land covers. Good.
Need camera at (75,10,95) looking at rocket. Ocean behind pad at z negative. Camera z=95, looking toward origin (negative z direction), ocean behind pad further negative z. Good. Nice.
Need sun direction. Use (0.45,0.75,0.35) normalized. DirectionalLight position = sunDir*500. But shadow camera near/far. `dirLight.position.copy(sunDir).multiplyScalar(500);` target 0. shadow camera left/right ±150, top/bottom ±150, near 1, far 1000. Good. At high alt, rocket beyond shadow camera? Shadows not needed. Directional light still. Could update shadow camera to follow rocket? Not necessary. But rocket at high alt no shadow. Fine.
Need sun in sky. `sunDirection` uniform normalized. Good.
Need tone mapping with ShaderMaterial sky toneMapped false. It will be bright. Fine.
Need bloom. EffectComposer. `const composer = new EffectComposer(renderer);` `composer.addPass(new RenderPass(scene,camera));` `const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.9, 0.6, 0.85);` `composer.addPass(bloom);` `composer.addPass(new OutputPass());` Need OutputPass import. Good.
Need renderer.setAnimationLoop. `composer.render();` not renderer.render. Requirement create WebGLRenderer append. Good.
Need first frame ready after composer render. Good.
Need resize composer.setSize. Also bloom resolution? composer setSize updates passes. Good.
Need maybe `renderer.setPixelRatio` before composer. EffectComposer uses renderer pixel ratio? It creates render target with size. On resize composer.setSize uses renderer size? It uses size * pixelRatio? EffectComposer constructor sets pixel ratio. Fine.
Need overlay. Use CSS. Need no external fonts. Use system.
Need test mentally.

Let's write code carefully.

Potential TypeScript strict issue with `window as any` okay. `document.body` maybe null? In browser, body exists. TypeScript `document.body` type HTMLElement. Fine.
Potential `const rocket = { ... }` methods referencing `rocket`? Not. Use functions.
Need define `let simTime = 0; let simX=0; let simY=0; let simVX=0; let simVY=0; let viewerChoice: number | null = null; const trail: {x:number;y:number;z:number}[] = [];`
Need `const MAX_TRAIL = 50000;` But if trail length > max? We can if length < MAX_TRAIL push. But spec one per step. Use max 100000. At 1x 60fps 200s = 12000. Fine. Use 100000. Memory positions 1.2MB. Fine.
Need `function pitchAt(t:number): number { if (t <= 10) return 0; if (t >= 150) return 0.5; const u = (t-10)/140; const s = u*u*(3-2*u); return 0.5*s; }` This is smoothstep. At t=150 0.5. Never decreases. Good.
Need `function massAt(t:number): number { if (t >= 200) return DRY_MASS; const f = Math.max(0, Math.min(1, t/200)); return M0 + (DRY-M0)*f; }` At t=0 M0. At 200 dry. Good.
Need `function thrustAt(t:number, mass:number): number { if (t >= 200) return 0; const nominal = 1.3 * M0 * G0; const cap = 3 * mass * G0; return Math.min(nominal, cap); }` At t<0? no.
Need `function gravityAt(alt:number): number { return G0 * Math.pow(R/(R+Math.max(0,alt)),2); }`
Need `function verticalAccel(t:number, alt:number, mass:number): number { const T=thrustAt(t,mass); const p=pitchAt(t); return T*Math.cos(p)/mass - gravityAt(alt); }`
Need step. Use `let remaining = dt;` while. If dt huge maybe many loops. Any dt. Could cap? Spec any dt. Use while. If dt=1e9, 50 billion loops impossible. But any dt theoretically. Could optimize? Need fixed substep. Could if dt huge, still. Not test huge. Fine.
Need after substeps append trail. `trail.push({ x: simX, y: simY + 2.0, z: 0 });` If length > MAX_TRAIL? Could if > max, `trail.shift()` but keep same array. But one per step? At max, shift. Use if length >= MAX_TRAIL then shift. Fine.
Need reset: simTime=0; simX=0; simY=0; simVX=0; simVY=0; viewerChoice=null; trail.length=0; contrailAges.length=0; smoke reset. But smoke arrays defined later? Need reset function defined after smoke? We can define rocket object after all scene setup. Or define resetSmoke function before. Need ordering. We can create scene/effects first, then physics/rocket object. But render loop uses rocket. Fine. Need trail and contrail ages defined before rocket. Smoke arrays before. Good.
Need `function resetSmoke()` defined before rocket. It sets life fill 0, alpha 0, positions maybe. Need attributes. Fine.
Need `const rocket = { reset(){...}, step(dt){...}, state(){...}, trail, paused:false };` Type inference. `paused` boolean. Methods. Need `state()` returns object. `speed: getSpeed()`. Good.
Need `getSpeed` uses viewerChoice and simTime. `function getSpeed(): number { if (viewerChoice !== null) return viewerChoice; return simTime < 10 ? 1 : 10; }`
Need setViewerSpeed. `function setViewerSpeed(v:number){ viewerChoice=v; }`
Need reset clears viewer choice. Good.
Need paused property. `rocket.paused` accessible. In animate use `rocket.paused`.
Need expose `(window as any).__rocket = rocket;`.
Need state speed returns current. Good.
Need overlay buttons call setViewerSpeed. Need active class maybe. Not necessary.
Need reset? no.

Potential issue state().acc at t=0 before step: verticalAccel(0,0,M0) = 1.3g - g = 2.943. Good. At t after burn negative. At pad clamp if y=0 and vy=0 but acc positive. Fine.
Need horizontal position. At pitch 0 until 10. After, x increases. Rocket rotation. Good.
Need "thrust limited to 3*m*g0 (throttle)" yes.
Need "zero after burn" yes.
Need "mass falls linearly" yes.
Need "fixed substep at most 0.02" yes.
Need "rocket cannot go below pad" yes.
Need "trail one per step call" yes.
Need "paused when true render loop does not call step" yes.
Need "render loop calls step(min(delta,1/30)*speed)" yes. We use delta = Math.min(clock.getDelta(),1/30); step(delta*getSpeed()). Good.
Need "speed 1 for t<10 then 10 unless viewer chose" yes.
Need "reset clears viewer choice" yes.
Need "Show speed and mission data overlay" yes.
Need "three buttons" yes.
Need "keys 1,2,3" Need add keydown listener. Yes. Keys set x1,x10,x30. Need prevent? no.
Need "state().speed returns current value" yes.
Need "window.__rocket = { reset, step, state, trail, paused }" yes plus maybe no extra. Our object exactly those. Good.
Need "window.__scene etc" yes.
Need "__ready after first frame" yes.

Now visual details.

Let's design functions.

Seeded random:
```
function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return function() {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rand = mulberry32(1337);
```
Need use for textures/vegetation/stars. For smoke use Math.random maybe.

Canvas texture functions:
```
function makeGroundTexture(): THREE.CanvasTexture {
 const c = document.createElement('canvas'); c.width=256; c.height=256;
 const ctx = c.getContext('2d')!;
 ctx.fillStyle = '#4f6b3a'; ctx.fillRect(0,0,256,256);
 for (let i=0;i<9000;i++){ const x=rand()*256, y=rand()*256; const g=...; ctx.fillStyle=`rgba(${...})`; ctx.fillRect(x,y,1+rand()*2,1+rand()*2);}
 const tex = new THREE.CanvasTexture(c); tex.wrapS=tex.wrapT=THREE.RepeatWrapping; tex.repeat.set(40,30); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=renderer.capabilities.getMaxAnisotropy(); return tex;
}
```
Need template literal with rgba. Fine.
Concrete:
```
function makeConcreteTexture(): THREE.CanvasTexture { ... base #9a9a94; random gray; lines? }
```
Rocket texture:
```
function makeRocketTexture(): THREE.CanvasTexture {
 const c = document.createElement('canvas'); c.width=512; c.height=1024;
 const ctx = c.getContext('2d')!;
 ctx.fillStyle='#f4f4f0'; ctx.fillRect(0,0,512,1024);
 // subtle vertical panel lines
 ctx.strokeStyle='rgba(0,0,0,0.08)'; ...
 // flag
 const fx=40, fy=80, fw=180, fh=100;
 for (let i=0;i<13;i++){ ctx.fillStyle = i%2===0 ? '#b22234' : '#ffffff'; ctx.fillRect(fx, fy+i*fh/13, fw, fh/13+1); }
 ctx.fillStyle='#3c3b6e'; ctx.fillRect(fx, fy, fw*0.4, fh*7/13);
 // stars dots
 ctx.fillStyle='#fff'; for... 
 // text
 ctx.save(); ctx.translate(300, 700); ctx.rotate(-Math.PI/2); ctx.fillStyle='#111'; ctx.font='bold 64px sans-serif'; ctx.fillText('FALCON 9',0,0); ctx.restore();
 ctx.save(); ctx.translate(390, 300); ctx.rotate(-Math.PI/2); ctx.font='bold 36px sans-serif'; ctx.fillText('SPACEX',0,0); ctx.restore();
 const tex = new THREE.CanvasTexture(c); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=...; return tex;
}
```
Need flag stars. Fine.
Potential issue texture on cylinder wraps text mirrored? okay.

Sky shader:
```
const skyMat = new THREE.ShaderMaterial({
 side: THREE.BackSide,
 depthWrite: false,
 uniforms: {
   sunDirection: { value: sunDir.clone() },
   altitude: { value: 0 }
 },
 vertexShader: `
 varying vec3 vWorldPosition;
 void main() {
   vec4 worldPosition = modelMatrix * vec4(position,1.0);
   vWorldPosition = worldPosition.xyz;
   gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
 }
 `,
 fragmentShader: `
 varying vec3 vWorldPosition;
 uniform vec3 sunDirection;
 uniform float altitude;
 void main() {
   vec3 dir = normalize(vWorldPosition - cameraPosition);
   float h = dir.y;
   float altFactor = smoothstep(0.0, 100000.0, altitude);
   vec3 zenith = mix(vec3(0.10,0.34,0.82), vec3(0.0,0.0,0.0), altFactor);
   vec3 horizon = mix(vec3(0.76,0.85,0.92), vec3(0.01,0.015,0.03), altFactor);
   float grad = pow(clamp(1.0 - max(h,0.0), 0.0, 1.0), 2.2);
   vec3 col = mix(zenith, horizon, grad);
   if (h < 0.0) { col = mix(col, vec3(0.12,0.16,0.20), clamp(-h*2.5,0.0,1.0)); }
   float sun = max(dot(dir, normalize(sunDirection)),0.0);
   col += vec3(1.0,0.82,0.55) * pow(sun, 900.0) * 4.0;
   col += vec3(1.0,0.65,0.35) * pow(sun, 10.0) * 0.18 * (1.0-altFactor);
   gl_FragColor = vec4(col,1.0);
 }
 `
});
```
Need `cameraPosition` built-in in ShaderMaterial. Yes.
Potential issue `vWorldPosition - cameraPosition` with sky sphere centered camera: world position = camera + dir*radius, so dir. Good.
Need sky sphere follows camera. Good.
Need stars positions. Use `const starGeo = new THREE.BufferGeometry();` positions. For i, random direction:
```
const u = rand()*2-1; const theta = rand()*Math.PI*2; const r = Math.sqrt(1-u*u); v.set(r*Math.cos(theta), u, r*Math.sin(theta)).multiplyScalar(25000000);
```
Need stars all around. PointsMaterial size 1.4, sizeAttenuation false, transparent true, opacity 0, depthWrite false, fog false. `starMat.color` white. `starMat.blending = THREE.AdditiveBlending`? Additive stars. Good. But additive over black. Use. `starMat.toneMapped = false` maybe. PointsMaterial toneMapped property. Set false. Good.
Need `stars.renderOrder = -5`. `stars.frustumCulled=false`.

Earth vertex colors:
```
const earthGeo = new THREE.SphereGeometry(R, 128, 64);
const epos = earthGeo.getAttribute('position') as THREE.BufferAttribute;
const ecol = new Float32Array(epos.count*3);
const ocean = new THREE.Color(0x1f5f8b);
const land = new THREE.Color(0x4f6b3a);
const sand = new THREE.Color(0x8a7a55);
const tmpColor = new THREE.Color();
for (let i=0; i<epos.count; i++) {
 const nx=epos.getX(i)/R, ny=epos.getY(i)/R, nz=epos.getZ(i)/R;
 const n = Math.sin(nx*9.0 + Math.sin(nz*7.0)*2.0) + Math.cos(ny*11.0 + nz*5.0) + Math.sin((nx+nz)*13.0);
 if (n > 0.55) tmpColor.copy(sand).lerp(land, Math.min(1,(n-0.55)*1.5)); else tmpColor.copy(ocean);
 ecol[i*3]=tmpColor.r; ...
}
earthGeo.setAttribute('color', new THREE.BufferAttribute(ecol,3));
```
Need `earthGeo.attributes.position` type. `getAttribute` returns BufferAttribute | InterleavedBufferAttribute. Cast.
Material `new THREE.MeshStandardMaterial({vertexColors:true, roughness:1, metalness:0})`. Need `earth.position.set(0,-R,0)`. Add. Maybe `earth.receiveShadow=false`.
Potential issue vertex colors with color space? Colors linear? `new THREE.Color(0x...)` converts sRGB? In three r152 Color setHex assumes sRGB? Actually Color.setHex(hex, colorSpace=SRGBColorSpace) converts to linear? I think yes. Fine.
Need atmosphere glow maybe:
```
const atmoMat = new THREE.ShaderMaterial({
 transparent:true, blending:THREE.AdditiveBlending, side:THREE.BackSide, depthWrite:false,
 vertexShader:..., fragmentShader:...
});
const atmo = new THREE.Mesh(new THREE.SphereGeometry(R+120000,64,32), atmoMat); atmo.position.set(0,-R,0); scene.add(atmo);
```
But BackSide sphere from outside? For a sphere, BackSide renders inner faces, visible from outside? Actually BackSide culls front faces, renders back faces; from outside, you see far side inner surface, which could create glow around? It may render entire sphere behind Earth, but Earth occludes. At edges, glow. Good. Shader fresnel based normal and view. Need world normal. Could skip to avoid complexity. Sky enough.
Need local ocean. Maybe add a subtle sun reflection? no.

Pad/tower. Need create beam helper:
```
const beamGeo = new THREE.CylinderGeometry(1,1,1,6);
const upVec = new THREE.Vector3(0,1,0);
function addBeam(parent: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3, radius: number, mat: THREE.Material): void {
 const dir = new THREE.Vector3().subVectors(b,a);
 const len = dir.length();
 if (len < 0.001) return;
 const mesh = new THREE.Mesh(beamGeo, mat);
 mesh.position.copy(a).add(b).multiplyScalar(0.5);
 mesh.scale.set(radius, len, radius);
 mesh.quaternion.setFromUnitVectors(upVec, dir.normalize());
 mesh.castShadow = true;
 mesh.receiveShadow = true;
 parent.add(mesh);
}
```
Need `mesh.position.copy(a).add(b).multiplyScalar(0.5);` This mutates mesh.position, okay. `a` and `b` not mutated? copy(a) then add(b) modifies mesh.position only. Good.
Need `dir.normalize()` mutates dir. fine.
Potential issue shared geometry and material. Good.
Tower:
```
const tower = new THREE.Group(); tower.position.set(-16,0,0); scene.add(tower);
const towerMat = new THREE.MeshStandardMaterial({color:0x8b9096, roughness:0.55, metalness:0.65});
const half=3.5; const height=88; const levels=11;
for (let l=0; l<=levels; l++) {
 const y = l*(height/levels);
 const corners = [new Vector3(-half,y,-half), ...];
 for (let i=0;i<4;i++) addBeam(tower, corners[i], corners[(i+1)%4], 0.18, towerMat);
 if (l<levels) {
   const y2=(l+1)*(height/levels);
   const corners2...
   for i addBeam vertical corners[i] to corners2[i] radius .22
   // diagonals on each side
   for i addBeam(corners[i], corners2[(i+1)%4], .12)
 }
}
```
This creates horizontal at each level and vertical/diagonal. Good. Add platforms every 3 levels: box. `const platformMat = ...`; for l=3,6,9 add box 9x0.4x9 at y. Add.
Umbilical arm at y=52: box 14x1.2x2.5 position x=7? Tower local x=0, rocket at world 0, tower at -16, so arm extends +x length 14 from x=-16 to -2. In tower local, center x=7, length 14. Add. Maybe at y=52. Good.
Need tower group cast shadows? beams cast. Fine.
Lightning masts:
```
function createLightningMast(x:number,z:number,height:number): void {
 const g = new THREE.Group(); g.position.set(x,0,z); scene.add(g);
 const mat = towerMat; const levels=9; const baseHalf=4.5;
 for l...
  const t=l/levels; const half=baseHalf*(1-t)+0.4*t; const y=t*height;
  corners...
  horizontal ring
  if l<levels vertical to next, diagonals
 // top beacon
 const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.8,8,8), new THREE.MeshBasicMaterial({color:0xff2200}));
 beacon.position.y=height+1; g.add(beacon);
}
createLightningMast(-120, -80, 140); createLightningMast(120,-80,140); createLightningMast(0,140,150)? 
```
Need around pad. Use positions (-120,-80), (120,-80), (0,140). But camera at (75,10,95), mast at (0,140) behind camera? okay. Maybe masts at (-130,-90), (130,-90), (0,150). Good.
Need lightning masts tall lattice. Good.

Rocket body. Need add to scene. `const rocketGroup = new THREE.Group(); scene.add(rocketGroup);` Position initial (0,2,0). `rocketGroup.position.set(0,2,0);`
Materials. Body texture. Need `const bodyMat = new THREE.MeshStandardMaterial({ map: rocketTex, roughness:0.42, metalness:0.12 });` Color white default. `const darkMat = new THREE.MeshStandardMaterial({color:0x1b1d20, roughness:0.55, metalness:0.55});` `const metalMat = new THREE.MeshStandardMaterial({color:0x3a3d42, roughness:0.35, metalness:0.8, side:THREE.DoubleSide});`
First stage:
```
const first = new THREE.Mesh(new THREE.CylinderGeometry(1.85,1.85,41,32,1,false), bodyMat);
first.position.y=23.5; first.castShadow=true; first.receiveShadow=true; rocketGroup.add(first);
```
Engine section:
```
const engineSec = new THREE.Mesh(new THREE.CylinderGeometry(1.85,1.7,3,32,1,false), darkMat); engineSec.position.y=1.5; ...
```
Interstage:
```
const inter = new THREE.Mesh(new THREE.CylinderGeometry(1.86,1.86,3,32,1,false), darkMat); inter.position.y=45.5;
```
Second:
```
const second = new THREE.Mesh(new THREE.CylinderGeometry(1.85,1.85,10,32,1,false), bodyMat); second.position.y=52.5;
```
Fairing:
```
const pts = [new THREE.Vector2(1.85,0), new THREE.Vector2(1.85,2), new THREE.Vector2(1.75,4.5), new THREE.Vector2(1.45,7), new THREE.Vector2(0.95,9.5), new THREE.Vector2(0.45,11.5), new THREE.Vector2(0.0,13)];
const fairing = new THREE.Mesh(new THREE.LatheGeometry(pts,32), bodyMat); fairing.position.y=57; ...
```
Need LatheGeometry points order from bottom to top. Good.
Nozzles:
```
const nozzleGeo = new THREE.CylinderGeometry(0.28,0.55,1.2,12,1,true);
for (let i=0;i<9;i++){ let x=0,z=0; if(i>0){ const a=(i-1)/8*Math.PI*2; x=Math.cos(a)*1.05; z=Math.sin(a)*1.05;} const n=new THREE.Mesh(nozzleGeo, metalMat); n.position.set(x,0.6,z); n.castShadow=true; rocketGroup.add(n);}
```
Need engine section bottom at y=0? engineSec center 1.5 height3 bottom0. Nozzles center 0.6 height1.2 bottom0. Good.
Add raceway maybe:
```
const raceway = new THREE.Mesh(new THREE.BoxGeometry(0.25,38,0.35), darkMat); raceway.position.set(1.8,24,0); rocketGroup.add(raceway);
```
Maybe not.
Plume group. Need core material color >1. `new THREE.MeshBasicMaterial({ color: new THREE.Color(5.0, 3.8, 1.2), transparent:true, opacity:0.95, blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide, toneMapped:false })`. `toneMapped` property in MaterialParameters? MeshBasicMaterialParameters extends MaterialParameters includes toneMapped? I think yes. If not, TS error? In three types, MaterialParameters has toneMapped?: boolean. Good.
Outer cone `new THREE.ConeGeometry(2.4,1,20,1,true)`, material orange. Position y=-0.5. Inner core radius 1.1. Add. Need cone apex at top. Good.
Mach diamonds: `const diamondMat = new THREE.MeshBasicMaterial({color:new THREE.Color(3.0,2.6,1.8), transparent:true, opacity:0.8, blending:THREE.AdditiveBlending, depthWrite:false, toneMapped:false});` `const diamondGeo = new THREE.OctahedronGeometry(0.55,0);` for i 0..5, mesh position y=-0.18 - i*0.13, scale maybe 1-i*0.1. Add. But group scale y length will make diamonds spaced. Fine.
Need plumeGroup visible. `plumeGroup.position.y = 0;` Add to rocketGroup.
Point light. `const plumeLight = new THREE.PointLight(0xffb060, 5000, 500, 2);` position y=-2. `rocketGroup.add(plumeLight);`
Need maybe engine glow sprite? no.

Smoke shader. Need create after renderer? yes.
```
const MAX_SMOKE = 700;
const smokePositions = new Float32Array(MAX_SMOKE*3);
const smokeSizes = new Float32Array(MAX_SMOKE);
const smokeAlphas = new Float32Array(MAX_SMOKE);
const smokeColors = new Float32Array(MAX_SMOKE*3);
const smokeVel = new Float32Array(MAX_SMOKE*3);
const smokeLife = new Float32Array(MAX_SMOKE);
const smokeMaxLife = new Float32Array(MAX_SMOKE);
const smokeBaseSize = new Float32Array(MAX_SMOKE);
const smokeGrowth = new Float32Array(MAX_SMOKE);
const smokeGeo = new THREE.BufferGeometry();
smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePositions,3).setUsage(THREE.DynamicDrawUsage));
...
const smokeMat = new THREE.ShaderMaterial({...});
const smoke = new THREE.Points(smokeGeo, smokeMat); smoke.frustumCulled=false; scene.add(smoke);
```
Need setUsage returns BufferAttribute? `new THREE.BufferAttribute(...).setUsage(...)` returns this. Good.
Shader:
```
vertexShader: `
attribute float size;
attribute float alpha;
attribute vec3 pcolor;
varying float vAlpha;
varying vec3 vColor;
void main() {
 vAlpha = alpha; vColor = pcolor;
 vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
 gl_PointSize = clamp(size * (420.0 / max(1.0, -mvPosition.z)), 1.0, 700.0);
 gl_Position = projectionMatrix * mvPosition;
}
`,
fragmentShader: `
varying float vAlpha;
varying vec3 vColor;
void main() {
 vec2 c = gl_PointCoord - vec2(0.5);
 float d = length(c);
 float a = smoothstep(0.5, 0.02, d) * vAlpha;
 if (a < 0.005) discard;
 gl_FragColor = vec4(vColor, a);
}
`,
transparent:true, depthWrite:false, blending:THREE.NormalBlending
```
Need `size` attribute name maybe conflicts? no.
Need initialize colors? Set all to white. Alphas 0. In reset.
Spawn:
```
let smokeCursor=0;
let smokeAccumulator=0;
function spawnSmoke(count:number): void {
 for (let n=0;n<count;n++){
  let idx=-1;
  for (let k=0;k<MAX_SMOKE;k++){ const i=(smokeCursor+k)%MAX_SMOKE; if (smokeLife[i]<=0){ idx=i; smokeCursor=(i+1)%MAX_SMOKE; break; } }
  if (idx<0) { idx=smokeCursor; smokeCursor=(smokeCursor+1)%MAX_SMOKE; }
  const i=idx;
  const side = Math.random()<0.5?-1:1;
  smokePositions[i*3] = (Math.random()-0.5)*10;
  smokePositions[i*3+1] = 1.0 + Math.random()*2.0;
  smokePositions[i*3+2] = (Math.random()-0.5)*10;
  smokeVel[i*3] = side*(8+Math.random()*22);
  smokeVel[i*3+1] = 1.0+Math.random()*4.0;
  smokeVel[i*3+2] = (Math.random()-0.5)*18;
  const life = 9+Math.random()*12;
  smokeLife[i]=life; smokeMaxLife[i]=life;
  smokeBaseSize[i]=7+Math.random()*12;
  smokeGrowth[i]=2.5+Math.random()*5.0;
  smokeSizes[i]=smokeBaseSize[i];
  smokeAlphas[i]=0.0;
  const shade=0.82+Math.random()*0.18;
  smokeColors[i*3]=shade; smokeColors[i*3+1]=shade; smokeColors[i*3+2]=shade;
 }
}
```
Need resetSmoke:
```
function resetSmoke(): void {
 smokeLife.fill(0); smokeAlphas.fill(0); smokeAccumulator=0; smokeCursor=0;
 for (let i=0;i<MAX_SMOKE;i++){ smokePositions[i*3+1]=-1000; }
 (smokeGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate=true; ...
}
```
But resetSmoke defined after smokeGeo. Good.
Update:
```
function updateSmoke(dt:number): void {
 if (dt>0) {
  smokeAccumulator += dt*110;
  if (simTime < 28 && simY < 60) {
    const count = Math.floor(smokeAccumulator);
    if (count>0){ spawnSmoke(Math.min(count,80)); smokeAccumulator -= count; }
  } else { smokeAccumulator=0; }
 }
 for (let i=0;i<MAX_SMOKE;i++){
  if (smokeLife[i] > 0) {
   smokeLife[i] -= dt;
   const age = smokeMaxLife[i]-smokeLife[i];
   const drag = Math.max(0, 1 - 0.18*dt);
   smokeVel[i*3] *= drag;
   smokeVel[i*3+2] *= drag;
   smokeVel[i*3+1] += 2.2*dt;
   smokePositions[i*3] += smokeVel[i*3]*dt;
   smokePositions[i*3+1] += smokeVel[i*3+1]*dt;
   smokePositions[i*3+2] += smokeVel[i*3+2]*dt;
   if (smokePositions[i*3+1] < 1.2) { smokePositions[i*3+1]=1.2; smokeVel[i*3+1]=Math.abs(smokeVel[i*3+1])*0.25; }
   smokeSizes[i] = smokeBaseSize[i] + smokeGrowth[i]*age;
   const lifeFrac = Math.max(0, smokeLife[i]/smokeMaxLife[i]);
   smokeAlphas[i] = Math.min(1, lifeFrac*1.4) * 0.55;
   if (smokeLife[i] <= 0) { smokeAlphas[i]=0; smokePositions[i*3+1]=-1000; }
  } else { smokeAlphas[i]=0; }
 }
 // update attributes
}
```
Need when dt=0 and paused, still update attributes? yes. But if paused, positions unchanged. Fine.
Need smoke spawn at world origin. But if rocket has moved, smoke stays at pad. Good.
Need contrail update:
```
function updateContrail(dt:number): void {
 for (let i=0;i<contrailAges.length;i++) contrailAges[i]+=dt;
 const attr = trailGeo.getAttribute('position') as THREE.BufferAttribute;
 const arr = attr.array as Float32Array;
 const n = Math.min(trail.length, MAX_TRAIL);
 for (let i=0;i<n;i++){
  const p=trail[i]; const age=contrailAges[i] ?? 0;
  arr[i*3] = p.x + age*1.4;
  arr[i*3+1] = p.y + age*0.08;
  arr[i*3+2] = p.z + age*0.9;
 }
 attr.needsUpdate = true;
 trailGeo.setDrawRange(0,n);
}
```
Need if trail length > MAX_TRAIL, but we cap. `contrailAges` length should match trail. In step push age 0. If shift when max, shift ages. Good.
Need line material opacity maybe altitude? At ground white line against sky. Fine.
Need update rocket/plume:
```
function updateRocketVisuals(elapsed:number, dt:number): void {
 const s = rocket.state();
 rocketGroup.position.set(simX, s.alt + 2.0, 0);
 rocketGroup.rotation.z = -s.pitch;
 const thrustOn = simTime < 200;
 plumeGroup.visible = thrustOn;
 if (thrustOn) {
  const air = 1 - Math.exp(-s.alt/12000);
  const flicker = 0.88 + 0.08*Math.sin(elapsed*47.0) + 0.04*Math.sin(elapsed*91.0+1.7);
  const len = (24 + 105*air) * flicker;
  const wid = (1.0 + 2.4*air) * (0.96 + 0.04*Math.sin(elapsed*33.0));
  plumeGroup.scale.set(wid, len, wid);
  plumeLight.intensity = 5000 * (0.8 + 0.35*flicker);
 } else { plumeLight.intensity = 0; }
}
```
Need `rocket.state()` returns speed but okay. Could use s.alt. Good.
Need smoke update uses simTime and simY. Good.
Need camera update:
```
const padCamPos = new THREE.Vector3(78, 9, 98);
const chaseOffset = new THREE.Vector3(-55, 22, 75);
const camTarget = new THREE.Vector3(0, 25, 0);
let camInit = false;
const desiredPos = new THREE.Vector3();
const desiredTarget = new THREE.Vector3();
const rocketWorld = new THREE.Vector3();
function updateCamera(dt:number): void {
 const s = rocket.state();
 rocketWorld.set(simX, s.alt + 2.0, 0);
 if (s.alt < 85) {
  desiredPos.copy(padCamPos);
  desiredTarget.set(simX*0.3, Math.min(120, 20 + s.alt*0.9), 0);
 } else {
  desiredPos.copy(rocketWorld).add(chaseOffset);
  desiredTarget.copy(rocketWorld).add(new THREE.Vector3(0,8,0)); // avoid alloc? use tmp
 }
 if (!camInit) { camera.position.copy(desiredPos); camTarget.copy(desiredTarget); camInit=true; }
 else { const f = 1 - Math.exp(-2.8*dt); camera.position.lerp(desiredPos, f); camTarget.lerp(desiredTarget, f); }
 camera.lookAt(camTarget);
}
```
Need avoid new Vector3 in loop. Define `const chaseLookOffset = new THREE.Vector3(0,8,0);` and use `desiredTarget.copy(rocketWorld).add(chaseLookOffset);`.
At alt<85, desiredTarget y maybe 20+alt*0.9. At alt 0 20, at 80 92. Camera y=9, looking up. Good.
Need camera near pad at t<10. At alt 85, transition. Smooth.
Need if paused, dt still real for camera. Good.
Need update sky/stars/fog:
```
const hazeColor = new THREE.Color(0xb9d5e8);
const spaceColor = new THREE.Color(0x000000);
function updateEnvironment(alt:number): void {
 sky.position.copy(camera.position);
 stars.position.copy(camera.position);
 skyMat.uniforms.altitude.value = alt;
 starMat.opacity = THREE.MathUtils.smoothstep(alt, 70000, 100000);
 const fog = scene.fog as THREE.FogExp2;
 fog.density = 0.000025 * Math.exp(-alt/18000) + 0.0000004;
 const f = THREE.MathUtils.smoothstep(alt, 0, 100000);
 fog.color.copy(hazeColor).lerp(spaceColor, f);
}
```
Need `THREE.MathUtils.smoothstep(alt, 70000, 100000)` returns 0..1. Good.
Need maybe sky sun. Good.
Need update overlay:
```
function updateOverlay(): void {
 const s = rocket.state();
 const vel = Math.hypot(simVX, simVY);
 infoText.textContent = `T+ ${s.t.toFixed(1)} s   ALT ${(s.alt/1000).toFixed(2)} km   VEL ${vel.toFixed(0)} m/s   SPEED x${s.speed}`;
}
```
Need overlay speed. Good.
Need buttons active? Could update classes:
```
speedButtons.forEach((b,i)=> b.classList.toggle('active', s.speed===speedValues[i] && (viewerChoice!==null || ...)))` complicated. Not needed.
Need keydown:
```
window.addEventListener('keydown', (e: KeyboardEvent) => {
 if (e.key==='1') setViewerSpeed(1);
 else if (e.key==='2') setViewerSpeed(10);
 else if (e.key==='3') setViewerSpeed(30);
});
```
Need buttons:
```
const speedValues = [1,10,30];
const speedButtons: HTMLButtonElement[] = [];
for (const v of speedValues) { const b=document.createElement('button'); b.type='button'; b.textContent=`x${v}`; b.addEventListener('click',()=>setViewerSpeed(v)); controls.appendChild(b); speedButtons.push(b);}
```
Need CSS. Use `ui.style.cssText = 'position:fixed;left:12px;top:12px;z-index:10;color:#fff;font:12px/1.4 monospace;background:rgba(0,0,0,0.45);padding:10px 12px;border-radius:8px;pointer-events:auto;text-shadow:0 1px 2px #000;backdrop-filter:blur(4px);';`
Need infoText style. Buttons style. Use `button.style.cssText = '...';` Need active? no.
Need maybe overlay pointer events. Good.

Need main animate:
```
const clock = new THREE.Clock();
let firstFrame = true;
renderer.setAnimationLoop(() => {
 const delta = Math.min(clock.getDelta(), 1/30);
 const speed = getSpeed();
 if (!rocket.paused) {
   const simDt = delta * speed;
   rocket.step(simDt);
   updateSmoke(simDt);
   updateContrail(simDt);
 } else {
   updateSmoke(0);
   updateContrail(0);
 }
 const s = rocket.state();
 updateRocketVisuals(clock.elapsedTime, delta);
 updateCamera(delta);
 updateEnvironment(s.alt);
 updateOverlay();
 composer.render();
 if (firstFrame) { (window as any).__ready = true; firstFrame=false; }
});
```
Need updateSmoke uses simTime after step. Good.
Need updateContrail ages. If paused 0. Good.
Need `clock.elapsedTime` after getDelta. Good.
Need if tab hidden delta clamped. Fine.
Need updateSmoke spawn if dt>0. At speed 30, simDt 0.5, spawn 55 particles per frame, max 80. Good.
Need `updateSmoke(0)` when paused still loops and sets alphas? It will not decrement, but if life>0 alpha computed same. Fine.
Need first frame ready after composer. Good.
Need resize:
```
window.addEventListener('resize', () => {
 camera.aspect = window.innerWidth/window.innerHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(window.innerWidth, window.innerHeight);
 composer.setSize(window.innerWidth, window.innerHeight);
});
```
Need maybe renderer.setPixelRatio on resize? no.
Need append canvas. Good.

Potential issue `renderer.setAnimationLoop` callback type. Fine.
Potential issue `EffectComposer` with logarithmicDepthBuffer? fine.
Potential issue `OutputPass` with renderer.toneMapping. Good.
Potential issue `UnrealBloomPass` threshold 0.85, strength 0.9. Good.
Potential issue `scene.fog` affects sky? ShaderMaterial no fog. Earth standard fog. Good.
Potential issue `MeshStandardMaterial` with map and color. Good.
Potential issue `CanvasTexture` colorSpace. Good.
Potential issue `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` renderer defined before texture functions called. We'll define renderer first, then textures. Good.
Potential issue `document.body.appendChild(renderer.domElement);` before overlay. Good.
Potential issue `window.innerWidth` at module load. Browser. Fine.

Need maybe add sun DirectionalLight. `const sunDir = new THREE.Vector3(0.45,0.72,0.35).normalize();` `const sunLight = new THREE.DirectionalLight(0xfff2dd, 3.0);` In three physically correct, intensity 3.0 maybe. `sunLight.position.copy(sunDir).multiplyScalar(500);` `sunLight.castShadow=true;` shadow map. `sunLight.shadow.mapSize.set(2048,2048);` `sunLight.shadow.camera.left=-160;` etc. `sunLight.shadow.camera.near=1; far=1200;` `sunLight.shadow.bias=-0.0005;` `scene.add(sunLight); scene.add(sunLight.target);` target at 0. Need `sunLight.target.position.set(0,0,0);`.
Need ambient/hemisphere. `const hemi = new THREE.HemisphereLight(0xbcd8ff, 0x4a5a35, 1.2); scene.add(hemi);` Maybe too bright. Use 0.8. With ACES. Good.
Need maybe fill light. Not necessary.
Need sun in sky direction. Good.

Need local pad shadows. Directional light shadow camera centered at origin. Rocket at alt 0. Good. At alt >160 no shadow. Fine.
Need tower beams cast shadows. Many. Could be heavy. Maybe set castShadow only for tower main? Our addBeam sets true. 300 shadow casters. Might be okay but could be slow. We can set `mesh.castShadow = radius > 0.15;` to reduce. But all. Maybe set false for lightning masts? Use parameter? Simpler addBeam sets castShadow = radius >= 0.15. Many. Hmm. For performance, set castShadow false for lattice? But shadows from sun requirement. Rocket and pad cast. Tower shadow not critical. Set addBeam castShadow = false? But tower should cast. Could set true for tower only? Add parameter `castShadow = true`. Use for tower true, masts false. But function signature. Let's implement `function addBeam(parent, a,b,radius,mat,castShadow=true)`. For masts pass false. Good.
Need `mesh.receiveShadow = true`.
Need tower platforms cast. Fine.
Need vegetation receiveShadow true. Good.
Need ocean receiveShadow false.

Need rocket shadow. Body cast. Nozzles. Good.
Need plume light not cast.

Potential issue `MeshBasicMaterial` color >1 with toneMapped false and bloom. Good.

Need "Mach diamonds welcome" yes.

Need "contrail stays in sky and drifts slowly" yes.

Need "plume grows longer and wider as air thins" yes.

Need "flickering light from plume lights pad and rocket" yes point light.

Need "large billowing white steam and smoke clouds roll sideways out of flame trench along ground then rise" yes.

Need "soft particles/sprites not solid spheres" yes points shader.

Need "pale hazy sky near horizon (fog or haze toward distance)" yes fog + sky horizon.

Need "roads and low buildings" yes.

Need "Atlantic Ocean on horizon behind pad" yes.

Need "concrete pad with flame trench" yes.

Need "lattice launch/umbilical tower next to rocket" yes.

Need "tall lattice lightning-protection masts" yes.

Need "white body visible interstage darker band engine nozzles nose fairing markings flag lettering canvas texture PBR" yes.

Need "shadows from sun" yes.

Need "aerial perspective distant paler and bluer" fog.

Need "bloom for flame" yes.

Need "procedural textures concrete ground vegetation" yes.

Need "sky from blue ground to black 100km, stars above 70 clearly above 100" yes.

Need "camera low near pad looking up; once clears tower travels with it close within 100m; smooth" yes.

Need "curve of Earth and space seen" Earth sphere. At high alt camera near rocket, looking at rocket; Earth below. FOV 55. Might see curve. Good.

Potential issue camera look target at rocket, so Earth may be at bottom. Fine.

Need maybe camera offset such that rocket not centered? It is centered. Plume below. Good.

Need maybe rocket at high alt is tiny? Camera 95m away, rocket 70m tall, fills view. Good.

Need "within about 100m like chase plane" offset length 95.6. Good.

Need "once rocket clears tower" alt<85 fixed. Tower 88. At alt 85 not fully clear. Use 95. Let's set threshold 95. At alt 95, tower 88 clear. Camera transition. At t? alt 95 around 8s. Good. Use 95. Chase offset. Fine.

Need "speed 1 for liftoff t<10 then 10" At alt 95 around 8s, still speed1. Good. Then at 10 speed10. Nice.

Need state speed after reset. getSpeed uses simTime 0 ->1. Good.

Need `reset()` should set rocket on pad. Also reset smoke and contrail. Need camera? Not specified. Could reset camera? Maybe not. But reset should rocket on pad. Camera smooth will go back? If camera at high alt, reset rocket to pad, camera desired pad, smooth. Fine. Could set camInit=false? Not necessary. But reset maybe should snap? Not specified. Keep smooth. But if testing reset then screenshot, camera may take time. Could set camInit=false in reset? But camInit defined later? We can define reset after camera? Hmm. Not necessary. But maybe reset should reset camera? Not required. Could set a flag `cameraResetRequested=true` and updateCamera snaps. But not needed. Simpler not.
Need reset smoke. Good.

Need "trail emptied keep same array object" yes.

Potential issue `trail` const array exposed. reset length=0. Good.

Need "window.__rocket = { ... }" Our object has methods and paused. Good.

Need "state(): { t, alt, vel, acc, pitch, speed }" Our state returns exactly. `vel` is vertical velocity? The spec says vel (m/s) maybe vertical. We use simVY. But horizontal velocity exists. State vel likely vertical. Overlay velocity magnitude. Good. Could state.vel be total speed? It says "vel (m/s)" and "speed" is playback. In physics, vertical and horizontal. State has only vel. Probably vertical velocity. Use simVY. Good.
Need `acc` net vertical. Good.
Need `pitch` rad. Good.
Need `speed` playback. Good.

Need `state().speed` returns current. Good.

Potential issue `step(dt)` when paused? It still advances. Spec paused only render loop. Good.

Need `reset()` clears viewer choice. yes.

Need "thrust limited to 3*m*g0 (throttle)" Our thrustAt uses mass at mid. Good.

Need "zero after burn" At t>=200. Good.

Need "mass falls linearly from m0 to dry during burn" yes.

Need "gravity g(h)" yes.

Need "pitch 0 at liftoff; after 10 starts grow reaching about 0.5 at 150 never decreases" yes.

Need "integrate fixed substep at most 0.02" yes.

Need "rocket cannot go below pad" yes.

Need "trail one per step call" yes.

Need "render loop calls step(min(delta,1/30)*speed)" yes.

Need "paused true render loop does not call step" yes.

Need "speed 1 for t<10 then 10 unless viewer chose" yes.

Need "keys 1,2,3 and three buttons set x1,x10,x30" yes.

Need "reset clears viewer choice" yes.

Need "Show speed and mission data overlay" yes.

Need "T+ time, altitude km, velocity" yes.

Need "No external assets" yes.

Now code. Need be careful with template strings in shader inside TS. Use backticks. Fine.

Let's write final code. Need only code block. Ensure no markdown outside.

Let's draft full code.

Potential TypeScript issues:
- `const rocket = { ... }` methods use `trail` etc. `paused: false` inferred boolean. Good.
- `state()` return type inferred. Good.
- `window as any` okay.
- `const skyMat = new THREE.ShaderMaterial({...})` uniforms values. Good.
- `skyMat.uniforms.altitude.value = alt;` uniforms altitude exists. Good.
- `starMat.opacity` property. Good.
- `scene.fog as THREE.FogExp2`. Good.
- `const posAttr = trailGeo.getAttribute('position') as THREE.BufferAttribute;` Good.
- `const arr = posAttr.array as Float32Array;` BufferAttribute.array type TypedArray. Cast.
- `smokeGeo.getAttribute('position') as THREE.BufferAttribute`. Good.
- `smokeGeo.setAttribute('pcolor', new THREE.BufferAttribute(smokeColors,3).setUsage(THREE.DynamicDrawUsage));` setUsage returns BufferAttribute. Good.
- `new THREE.BufferAttribute(smokePositions,3).setUsage(THREE.DynamicDrawUsage)` okay.
- `const smokeMat = new THREE.ShaderMaterial({...})` attributes declared. Good.
- `const smoke = new THREE.Points(smokeGeo, smokeMat);` Good.
- `smoke.frustumCulled = false;` Points has.
- `const trailLine = new THREE.Line(trailGeo, trailMat);` Good.
- `trailGeo.setDrawRange(0,0);` Good.
- `new THREE.InstancedMesh(vegGeo, vegMat, 700)` good.
- `veg.setColorAt(i, c);` good.
- `if (veg.instanceColor) veg.instanceColor.needsUpdate = true;` good.
- `const dummy = new THREE.Object3D();` good.
- `veg.setMatrixAt(i, dummy.matrix);` good.
- `veg.instanceMatrix.needsUpdate = true;` good.
- `const c = new THREE.Color().setHSL(...)` good.
- `new THREE.CanvasTexture(c)` c canvas. good.
- `ctx` possibly null. Use `const ctx = c.getContext('2d'); if (!ctx) throw new Error(...)` But throw in browser okay. Or `!`. Strict. Use `const ctx = c.getContext('2d')!;` Non-null assertion. Fine.
- `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` good.
- `renderer.outputColorSpace = THREE.SRGBColorSpace;` good.
- `renderer.toneMapping = THREE.ACESFilmicToneMapping;` good.
- `new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.9, 0.6, 0.85);` good.
- `composer.addPass(new OutputPass());` good.
- `renderer.setAnimationLoop(() => { ... });` good.
- `clock.elapsedTime` property. good.
- `const delta = Math.min(clock.getDelta(), 1/30);` good.
- `rocket.step(simDt);` method. good.
- `updateSmoke(simDt);` good.
- `updateContrail(simDt);` good.
- `updateRocketVisuals(clock.elapsedTime, delta);` good.
- `updateCamera(delta);` good.
- `updateEnvironment(s.alt);` good.
- `updateOverlay();` good.
- `composer.render();` good.
- `if (firstFrame) { (window as any).__ready = true; firstFrame = false; }` good.
- `window.addEventListener('resize', () => { ... });` good.
- `window.addEventListener('keydown', (event: KeyboardEvent) => { ... });` good.
- Buttons event listener `() => setViewerSpeed(v)` good.
- `speedButtons` maybe unused? We can use for active? If unused no error unless noUnusedLocals. To be safe, don't store or use. We can just create buttons. No array. Good.
- `const speedValues = [1,10,30];` used.
- `const infoText = document.createElement('div');` used.
- `const controls = document.createElement('div');` used.
- `ui.appendChild(infoText);` etc.
- `document.body.appendChild(ui);` good.
- `renderer.domElement` appended. good.
- `scene.add(sky);` etc.
- `const earthGeo = new THREE.SphereGeometry(R, 128, 64);` R constant. good.
- `const epos = earthGeo.getAttribute('position') as THREE.BufferAttribute;` good.
- `ecol` etc.
- `earthGeo.setAttribute('color', new THREE.BufferAttribute(ecol,3));` good.
- `const earthMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0 });` good.
- `earth.position.set(0, -R, 0);` good.
- `scene.add(earth);` good.
- `const atmo` maybe skip.
- `const oceanMat` etc.
- `const roadMat` etc.
- `const buildingMats` array. Use.
- `for (let i=0; i<34; i++) { const w=...; const h=...; const d=...; const mesh = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), buildingMats[i%...]); ... }` Many geometries. Fine.
- Need avoid buildings on pad/ocean. z 400..5000, x -2500..2500. Good.
- `mesh.position.set(x, h/2, z);` y base 0. Good.
- `mesh.castShadow = true; mesh.receiveShadow = true;`.
- Roads: `const road1 = new THREE.Mesh(new THREE.PlaneGeometry(20000, 14), roadMat);` rotation -PI/2, position (0,0.06,300). Another (14,20000) at x=500, z=5000? PlaneGeometry width 14 height 20000, rotated. Position (500,0.06,5000). Good.
- Vegetation placement: Need avoid pad radius 130 and ocean z<-700. Use while attempts. `let x=0,z=0; let attempts=0; do { x=(rand()-0.5)*14000; z=-600 + rand()*12000; attempts++; } while (attempts<20 && (x*x+z*z < 150*150));` But z range -600..11400, land covers -800..19200. Good. If attempts fail, still. Use. `const sx=2+rand()*6; const sy=1.5+rand()*5; const sz=2+rand()*6;` dummy.position.set(x, sy*0.5, z); dummy.scale.set(sx,sy,sz); dummy.rotation.y=...; dummy.updateMatrix(); veg.setMatrixAt(i,dummy.matrix);` Color. Good.
- Need `veg.instanceMatrix.needsUpdate = true;` after loop.
- `veg.receiveShadow = true;` `veg.castShadow = false;`.
- Pad. `const pad = new THREE.Mesh(new THREE.BoxGeometry(90,1,90), padMat);` position y=0. `pad.receiveShadow=true; pad.castShadow=true;`.
- Trench. `const trench = new THREE.Mesh(new THREE.BoxGeometry(14,0.25,80), trenchMat);` position y=0.55. It sits above pad. Good.
- Launch mount. `const mount = new THREE.Mesh(new THREE.CylinderGeometry(6,7,1.5,16), metalMat);` position y=1.25. Top 2.0. Good. `mount.castShadow=true;`.
- Tower. Need `const towerMat` defined before addBeam? addBeam uses material param. Fine.
- `const beamGeo = new THREE.CylinderGeometry(1,1,1,6);` shared. Good.
- `const upVec = new THREE.Vector3(0,1,0);`.
- `function addBeam(...)` uses `mesh.scale.set(radius, len, radius);` Since geometry radius 1 height 1. Good.
- `mesh.quaternion.setFromUnitVectors(upVec, dir.normalize());` Need dir normalized. Good.
- `mesh.castShadow = castShadow;` parameter default. Good.
- Tower loops. Need corners arrays. Use `const corners: THREE.Vector3[] = [];` etc. At each level. For vertical, need previous corners. Could store `let prevCorners: THREE.Vector3[] | null = null;` For l=0..levels. At each level create corners. Add horizontal. If prevCorners, add vertical/diagonal. Then prevCorners=corners. Good.
- `const y = (l/levels)*height;` `const half = 3.5;` constant. corners. Add horizontal. If prev: for i addBeam(tower, prev[i], corners[i], 0.22,...); addBeam(tower, prev[i], corners[(i+1)%4], 0.12,...). Good.
- Platforms: for l=3,6,9. `const platform = new THREE.Mesh(new THREE.BoxGeometry(9,0.4,9), towerMat);` position y=(l/levels)*height. Add. Good.
- Umbilical arm: `const arm = new THREE.Mesh(new THREE.BoxGeometry(14,1.2,2.5), towerMat);` position (7,52,0). Add. Good.
- Lightning masts. Function uses addBeam with castShadow false. Need towerMat accessible. Define before function. Good.
- `function createLightningMast(x:number,z:number,height:number): void { ... }` Use `const g = new THREE.Group(); g.position.set(x,0,z); scene.add(g);` levels=9. baseHalf=4.5. For l=0..levels. t. half. corners. horizontal. if prev vertical/diagonal. At top beacon. Good.
- Call. Good.
- Rocket. Need `const rocketGroup = new THREE.Group(); rocketGroup.position.set(0,2,0); scene.add(rocketGroup);`.
- Materials. `const rocketTex = makeRocketTexture();` function uses renderer. Good.
- `const bodyMat = new THREE.MeshStandardMaterial({ map: rocketTex, roughness: 0.42, metalness: 0.12 });` color default white. Good.
- Add meshes. Need `first.castShadow = true; first.receiveShadow = true;`.
- Fairing lathe. `const fairingPts: THREE.Vector2[] = [...]`; `new THREE.LatheGeometry(fairingPts, 32)`. Good.
- Nozzles. `const nozzleGeo = new THREE.CylinderGeometry(0.28,0.55,1.2,12,1,true);` `metalMat` side DoubleSide. Good.
- Plume. Need `const plumeGroup = new THREE.Group(); rocketGroup.add(plumeGroup);`. Core cone. `const coreMat = new THREE.MeshBasicMaterial({...})`. Need `color: new THREE.Color(5.0, 3.8, 1.2)`. Good. `const core = new THREE.Mesh(new THREE.ConeGeometry(1.15,1,16,1,true), coreMat);` position y=-0.5. Add. Outer. `const outer = new THREE.Mesh(new THREE.ConeGeometry(2.4,1,20,1,true), outerMat);` position y=-0.5. Add. Need outer renderOrder maybe. Add core after outer? Additive order not matter. Mach diamonds. `const diamondGeo = new THREE.OctahedronGeometry(0.55,0);` for i. `const d = new THREE.Mesh(diamondGeo, diamondMat);` position y=-0.18 - i*0.13; scale.setScalar(1 - i*0.08); add. Good.
- Point light. `const plumeLight = new THREE.PointLight(0xffb060, 5000, 500, 2);` position y=-2. `rocketGroup.add(plumeLight);`.
- Smoke. Need after rocket? fine.
- Contrail. Need trail array defined before? We need trail before rocket object. We can define physics variables and trail near top before scene? But smoke reset uses. Let's order:
1 imports, constants, DOM/renderer/scene/camera/lights.
2 textures, sky, stars, earth, ground, ocean, roads, buildings, vegetation, pad, tower, masts.
3 rocket.
4 smoke, contrail.
5 physics variables and functions? But rocket visuals need rocketGroup. Physics step can be defined before or after. Need trail array before contrail. Let's define physics variables and trail near after renderer? But resetSmoke uses smoke. We can define trail and physics variables before smoke. Then smoke. Then rocket object after smoke. But update functions use rocket. Fine.
Maybe order:
- constants, renderer, scene, camera, lights.
- physics state variables and trail array, contrailAges. (No smoke)
- textures/sky/earth/ground etc.
- rocket.
- smoke (uses simTime? updateSmoke uses simTime/simY defined).
- contrail line (uses trail).
- physics functions and rocket object (reset uses resetSmoke defined).
- UI.
- update functions.
- animate.
Need resetSmoke defined before rocket object. Good.
Need updateSmoke uses simTime/simY defined. Good.
Need contrailAges defined before step. Good.
Need rocket object after resetSmoke. Good.
Need `const trail: {x:number;y:number;z:number}[] = [];` before contrail line. Good.
Need `const MAX_TRAIL = 100000;` before.
Need `let simTime=0...` before.
Need `let viewerChoice: number | null = null;`.
Need `const contrailAges: number[] = [];`.
Need `const trailPositions = new Float32Array(MAX_TRAIL*3);` before contrail line.
Need physics functions can be after scene. Fine.
Need updateSmoke uses simTime. Good.
Need rocket object after resetSmoke. Good.
Need UI after rocket object? Buttons call setViewerSpeed. Fine.
Need update functions after rocket object. Good.
Need animate after.

Potential issue `resetSmoke` uses smokeGeo attributes. Defined before rocket object. Good.
Potential issue `resetSmoke` called in rocket.reset. Good.
Potential issue `resetSmoke` uses smokeCursor variable declared with let before function. Good.
Potential issue `smokeAccumulator` used in updateSmoke. Good.

Need `resetSmoke` set positions y=-1000. But initial positions all zeros. Before first spawn, alphas 0 so invisible. Fine. Reset sets y -1000. Good.
Need `smokeGeo` attributes needsUpdate. Good.

Need `updateSmoke` uses `simTime` and `simY` global. Good.
Need `updateContrail` uses trail and contrailAges. Good.
Need `updateRocketVisuals` uses rocket.state. Good.
Need `updateCamera` uses rocket.state. Good.
Need `updateEnvironment` uses camera. Good.
Need `updateOverlay` uses rocket.state and simVX/VY. Good.

Need `rocket` object defined before update functions? update functions reference rocket. In JS, const rocket must be initialized before functions called, but function definitions can reference later const? Yes, as long as called after initialization. But `updateRocketVisuals` defined before rocket? It references rocket in body, okay due closure. But TypeScript may complain block-scoped variable used before declaration? TS error "Block-scoped variable 'rocket' used before its declaration" if function body? I think TS allows function declarations referencing later const? It may error TS2448 if used before declaration in initializer? Example `function f(){ return x; } const x=1;` is allowed? I think yes. But to be safe, define rocket object before update functions. So order: physics functions, rocket object, then update functions. But rocket.reset uses resetSmoke defined earlier. Good. UI can be before/after. Animate after. Good.
Need `getSpeed` used in rocket.state and animate. Define before rocket object. Good.
Need `setViewerSpeed` used UI. Define before. Good.
Need `pitchAt`, etc before step. Good.

Let's structure:
- constants/renderer/scene/camera/lights
- physics variables/trail/contrailAges
- textures/sky/stars/earth/ground/etc
- rocket
- smoke
- contrail line
- physics functions (pitchAt, massAt, thrustAt, gravityAt, verticalAccel, getSpeed, setViewerSpeed)
- rocket object
- UI
- update functions
- resize/animate
Need `resetSmoke` before rocket object. yes.
Need `smokeCursor` etc before resetSmoke. yes.
Need `updateSmoke` can be after rocket object. fine.
Need `contrailAges` before step. yes.
Need `trailPositions` before contrail line. yes.

Potential issue `makeRocketTexture` uses `renderer` defined. yes.
Potential issue `makeGroundTexture` uses `rand` defined. yes.
Need `const rand = mulberry32(1337);` before textures. yes.

Need `const sunDir` before sky and light. yes.
Need `const sunLight` after scene. yes.
Need `scene.add(sunLight.target);` target default at 0. Good.
Need `sunLight.shadow.camera` properties. `sunLight.shadow.camera.left = -160;` etc. Type is OrthographicCamera. Good.
Need `sunLight.shadow.mapSize.set(2048,2048);` Vector2. Good.
Need `sunLight.shadow.bias = -0.0005;` good.
Need `sunLight.shadow.normalBias = 0.02;` maybe. Good.

Need `renderer.shadowMap.enabled = true;` before materials? fine.

Need `scene.fog = new THREE.FogExp2(0xb9d5e8, 0.000025);` good.

Need `camera.position.set(78,9,98);` initial. `camera.lookAt(0,25,0);` maybe before animate. Good.

Need `const padCamPos = new THREE.Vector3(78,9,98);` etc. Could define near camera update. Fine.

Need sky sphere geometry radius 30000000. `new THREE.SphereGeometry(30000000, 32, 16)`. Good.
Need stars radius 25000000. Good.
Need `starMat` PointsMaterial. `sizeAttenuation: false`. In PointsMaterialParameters, `sizeAttenuation` exists. `fog: false` exists. `toneMapped: false` exists? MaterialParameters. Good.
Need `starMat.opacity = 0;` transparent true. Good.
Need `stars.renderOrder = -5;` good.

Need `sky.renderOrder = -10;` good.
Need `sky.frustumCulled = false;` good.

Need `earthGeo` colors. Good.
Need maybe `earth.receiveShadow = false;` default.

Need local ocean. Good.

Need `const roadMat = new THREE.MeshStandardMaterial({ color: 0x2b2b2b, roughness: 0.95, metalness: 0.0 });` good.
Need `road1.rotation.x = -Math.PI/2;` good.
Need `road1.position.set(0,0.06,300);` good.
Need `road2` geometry `new THREE.PlaneGeometry(14,20000)`. rotation. position (500,0.06,5000). Good.

Need buildings. Use `const buildingMats = [0x9a8f7a, 0x7d8790, 0xb0a58e].map(c => new THREE.MeshStandardMaterial({color:c, roughness:0.9, metalness:0.0}));` Type inferred MeshStandardMaterial[]. Good.
Loop. `const w = 8 + rand()*30; const h = 4 + rand()*14; const d = 8 + rand()*30;` `const mesh = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), buildingMats[i % buildingMats.length]);` `mesh.position.set(x, h/2, z);` Good.
Need x,z random. `const x = (rand()-0.5)*5000; const z = 500 + rand()*5000;` Land z up to 19200. Good.
Need `mesh.castShadow = true; mesh.receiveShadow = true; scene.add(mesh);`.

Need vegetation. `const vegGeo = new THREE.IcosahedronGeometry(1, 0);` `const vegMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0 });` `const veg = new THREE.InstancedMesh(vegGeo, vegMat, 700);` `veg.instanceMatrix.setUsage(THREE.StaticDrawUsage);` Good.
Loop. Need `const dummy = new THREE.Object3D();` `const color = new THREE.Color();` Use.
Placement while. Need avoid pad. `let x = 0; let z = 0; let tries = 0; do { x = (rand()-0.5)*14000; z = -600 + rand()*12000; tries++; } while (tries < 30 && x*x + z*z < 160*160);` If z negative -600, ocean starts -800, okay. Land. Good.
`const sx = 2 + rand()*6; const sy = 1.5 + rand()*5; const sz = 2 + rand()*6;` `dummy.position.set(x, sy*0.5, z);` `dummy.scale.set(sx,sy,sz);` `dummy.rotation.set(0, rand()*Math.PI*2, 0);` `dummy.updateMatrix();` `veg.setMatrixAt(i, dummy.matrix);` `color.setHSL(0.24 + rand()*0.08, 0.35 + rand()*0.2, 0.22 + rand()*0.15);` `veg.setColorAt(i, color);` Good.
After loop `veg.instanceMatrix.needsUpdate = true;` `if (veg.instanceColor) veg.instanceColor.needsUpdate = true;` `veg.receiveShadow = true;` `scene.add(veg);`.

Need pad textures. `const concreteTex = makeConcreteTexture();` repeat maybe 4,4. `padMat`. Good.
Need `const pad = new THREE.Mesh(new THREE.BoxGeometry(90,1,90), padMat);` `pad.position.y = 0;` top 0.5. `pad.receiveShadow = true; pad.castShadow = true; scene.add(pad);`.
Need trench. `const trenchMat = new THREE.MeshStandardMaterial({ color: 0x0b0b0b, roughness: 1, metalness: 0 });` `const trench = new THREE.Mesh(new THREE.BoxGeometry(14,0.25,80), trenchMat);` `trench.position.set(0,0.55,0);` `scene.add(trench);`.
Need mount. `const mountMat = new THREE.MeshStandardMaterial({ color: 0x3a3d42, roughness: 0.5, metalness: 0.7 });` `const mount = new THREE.Mesh(new THREE.CylinderGeometry(6,7,1.5,16), mountMat);` `mount.position.y = 1.25;` `mount.castShadow = true; mount.receiveShadow = true; scene.add(mount);`.

Need tower material. `const towerMat = new THREE.MeshStandardMaterial({ color: 0x8b9096, roughness: 0.55, metalness: 0.65 });`
Need beamGeo. `const beamGeo = new THREE.CylinderGeometry(1,1,1,6);` `const upVec = new THREE.Vector3(0,1,0);`
Function addBeam. Good.
Tower group. Need loops. Let's write carefully:
```
const tower = new THREE.Group();
tower.position.set(-16,0,0);
scene.add(tower);
const towerHeight = 88;
const towerLevels = 11;
const towerHalf = 3.5;
let prevCorners: THREE.Vector3[] | null = null;
for (let l=0; l<=towerLevels; l++) {
 const y = (l/towerLevels)*towerHeight;
 const corners = [
  new THREE.Vector3(-towerHalf,y,-towerHalf),
  new THREE.Vector3(towerHalf,y,-towerHalf),
  new THREE.Vector3(towerHalf,y,towerHalf),
  new THREE.Vector3(-towerHalf,y,towerHalf)
 ];
 for (let i=0;i<4;i++) addBeam(tower, corners[i], corners[(i+1)%4], 0.18, towerMat, true);
 if (prevCorners) {
  for (let i=0;i<4;i++) {
   addBeam(tower, prevCorners[i], corners[i], 0.22, towerMat, true);
   addBeam(tower, prevCorners[i], corners[(i+1)%4], 0.12, towerMat, true);
  }
 }
 prevCorners = corners;
}
for (let l=3; l<towerLevels; l+=3) {
 const y=(l/towerLevels)*towerHeight;
 const platform = new THREE.Mesh(new THREE.BoxGeometry(9,0.4,9), towerMat);
 platform.position.y=y; platform.castShadow=true; platform.receiveShadow=true; tower.add(platform);
}
const arm = new THREE.Mesh(new THREE.BoxGeometry(14,1.2,2.5), towerMat);
arm.position.set(7,52,0); arm.castShadow=true; arm.receiveShadow=true; tower.add(arm);
```
Need addBeam signature with castShadow param. Good.
Lightning masts:
```
function createLightningMast(x:number,z:number,height:number): void {
 const g = new THREE.Group(); g.position.set(x,0,z); scene.add(g);
 const levels=9; const baseHalf=4.5; let prev: THREE.Vector3[] | null = null;
 for (let l=0; l<=levels; l++) {
  const t=l/levels; const y=t*height; const half=baseHalf*(1-t)+0.35*t;
  const corners=[...];
  for i addBeam(g,corners[i],corners[(i+1)%4],0.12,towerMat,false);
  if (prev) { for i { addBeam(g,prev[i],corners[i],0.14,towerMat,false); addBeam(g,prev[i],corners[(i+1)%4],0.08,towerMat,false); } }
  prev=corners;
 }
 const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.8,8,8), new THREE.MeshBasicMaterial({color:0xff2200}));
 beacon.position.y=height+1; g.add(beacon);
}
createLightningMast(-130,-90,140);
createLightningMast(130,-90,140);
createLightningMast(0,150,150);
```
Need `towerMat` accessible. yes.

Need rocket. Good.

Need smoke. Need `const smokeGeo = new THREE.BufferGeometry();` attributes. Need `smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePositions,3).setUsage(THREE.DynamicDrawUsage));` etc. For pcolor, setUsage. Good.
Need `const smokeMat = new THREE.ShaderMaterial({...});` Need `depthTest: true` default. `transparent: true`. Good.
Need `const smoke = new THREE.Points(smokeGeo, smokeMat);` `smoke.frustumCulled=false;` `scene.add(smoke);`.
Need `let smokeCursor=0; let smokeAccumulator=0;` before resetSmoke. Good.
Need `function resetSmoke(): void { ... }` uses attributes. Need update all attributes. `const posAttr = smokeGeo.getAttribute('position') as THREE.BufferAttribute;` etc. Set needsUpdate. Good.
Need `function spawnSmoke(count:number): void { ... }` uses Math.random. Good.
Need `function updateSmoke(dt:number): void { ... }` uses simTime, simY. Good.

Need contrail line. `const trailPositions = new Float32Array(MAX_TRAIL*3);` `const trailGeo = new THREE.BufferGeometry();` `trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions,3).setUsage(THREE.DynamicDrawUsage));` `trailGeo.setDrawRange(0,0);` `const trailMat = new THREE.LineBasicMaterial({ color:0xffffff, transparent:true, opacity:0.65, depthWrite:false });` `const trailLine = new THREE.Line(trailGeo, trailMat);` `trailLine.frustumCulled=false;` `trailLine.renderOrder=1;` `scene.add(trailLine);`.
Need `contrailAges` defined earlier. Good.

Need physics functions. `const G0=9.81; const R=6371000; const M0=550000; const DRY=220000; const BURN=200;` Already constants at top. Use.
Need `function pitchAt(t:number): number { ... }`
Need `function massAt(t:number): number { ... }`
Need `function thrustAt(t:number, mass:number): number { ... }`
Need `function gravityAt(alt:number): number { ... }`
Need `function verticalAccel(t:number, alt:number, mass:number): number { ... }`
Need `function getSpeed(): number { ... }`
Need `function setViewerSpeed(v:number): void { viewerChoice = v; }`
Need rocket object:
```
const rocket = {
  reset(): void {
    simTime=0; simX=0; simY=0; simVX=0; simVY=0; viewerChoice=null;
    trail.length=0; contrailAges.length=0; resetSmoke();
  },
  step(dt:number): void {
    if (!Number.isFinite(dt) || dt <= 0) return;
    let remaining = dt;
    while (remaining > 1e-9) {
      const sub = Math.min(remaining, 0.02);
      const tMid = simTime + sub*0.5;
      const pitch = pitchAt(tMid);
      const mass = massAt(tMid);
      const thrust = thrustAt(tMid, mass);
      const g = gravityAt(simY);
      const ax = thrust * Math.sin(pitch) / mass;
      const ay = thrust * Math.cos(pitch) / mass - g;
      simVX += ax * sub;
      simVY += ay * sub;
      simX += simVX * sub;
      simY += simVY * sub;
      if (simY < 0) { simY = 0; if (simVY < 0) simVY = 0; }
      simTime += sub;
      remaining -= sub;
    }
    if (trail.length >= MAX_TRAIL) { trail.shift(); contrailAges.shift(); }
    trail.push({ x: simX, y: simY + 2.0, z: 0 });
    contrailAges.push(0);
  },
  state(): { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number } {
    const mass = massAt(simTime);
    return { t: simTime, alt: simY, vel: simVY, acc: verticalAccel(simTime, simY, mass), pitch: pitchAt(simTime), speed: getSpeed() };
  },
  trail,
  paused: false
};
```
Need `trail` property type. Good. `paused` boolean. Good.
Potential issue `trail.shift()` on array of objects. fine.
Need `contrailAges.shift()` if max. fine.
Need `resetSmoke` defined. yes.
Need `viewerChoice` reset. yes.
Need `paused` not reset. fine.
Need expose. `(window as any).__rocket = rocket;` after object. Good.

Need UI. Create after rocket. `const ui = document.createElement('div');` etc. Need `infoText` and buttons. Use `const speedValues = [1,10,30];`.
Need `ui.style.cssText = ...`; `infoText.style.cssText = ...`; `controls.style.cssText = ...`; `controls.style.marginTop = '8px';` etc. Buttons. `button.style.cssText = 'background:#1b2a3a;color:#fff;border:1px solid #6f8aa3;border-radius:5px;padding:4px 8px;margin-right:6px;cursor:pointer;font:12px monospace;';` Add. `button.addEventListener('click', () => setViewerSpeed(v));`.
Need `window.addEventListener('keydown', ...)`.
Need maybe `infoText.textContent = 'T+ 0.0 s';`.
Need append. Good.

Need update functions:
`const padCamPos = new THREE.Vector3(78,9,98); const chaseOffset = new THREE.Vector3(-55,22,75); const chaseLookOffset = new THREE.Vector3(0,8,0); const camTarget = new THREE.Vector3(0,25,0); const desiredPos = new THREE.Vector3(); const desiredTarget = new THREE.Vector3(); const rocketWorld = new THREE.Vector3(); let camInit = false;`
`function updateCamera(dt:number): void { const s = rocket.state(); rocketWorld.set(simX, s.alt + 2.0, 0); if (s.alt < 95) { desiredPos.copy(padCamPos); desiredTarget.set(simX*0.25, Math.min(120, 20 + s.alt*0.9), 0); } else { desiredPos.copy(rocketWorld).add(chaseOffset); desiredTarget.copy(rocketWorld).add(chaseLookOffset); } if (!camInit) { camera.position.copy(desiredPos); camTarget.copy(desiredTarget); camInit = true; } else { const f = 1 - Math.exp(-2.8*dt); camera.position.lerp(desiredPos, f); camTarget.lerp(desiredTarget, f); } camera.lookAt(camTarget); }`
Need `dt` could be 0 first? fine. If dt=0 factor 0. If camInit false snap.
`function updateRocketVisuals(elapsed:number): void { const s = rocket.state(); rocketGroup.position.set(simX, s.alt + 2.0, 0); rocketGroup.rotation.z = -s.pitch; const thrustOn = simTime < 200; plumeGroup.visible = thrustOn; if (thrustOn) { const air = 1 - Math.exp(-s.alt/12000); const flicker = 0.88 + 0.08*Math.sin(elapsed*47.0) + 0.04*Math.sin(elapsed*91.0+1.7); const len = (24 + 105*air) * flicker; const wid = (1.0 + 2.4*air) * (0.96 + 0.04*Math.sin(elapsed*33.0)); plumeGroup.scale.set(wid, len, wid); plumeLight.intensity = 5000 * (0.8 + 0.35*flicker); } else { plumeLight.intensity = 0; } }`
Need no dt. Good.
`function updateEnvironment(alt:number): void { sky.position.copy(camera.position); stars.position.copy(camera.position); skyMat.uniforms.altitude.value = alt; starMat.opacity = THREE.MathUtils.smoothstep(alt, 70000, 100000); const fog = scene.fog as THREE.FogExp2; fog.density = 0.000025 * Math.exp(-alt/18000) + 0.0000004; const f = THREE.MathUtils.smoothstep(alt, 0, 100000); fog.color.copy(hazeColor).lerp(spaceColor, f); }`
Need hazeColor/spaceColor defined. `const hazeColor = new THREE.Color(0xb9d5e8); const spaceColor = new THREE.Color(0x000000);`.
`function updateOverlay(): void { const s = rocket.state(); const vel = Math.hypot(simVX, simVY); infoText.textContent = `T+ ${s.t.toFixed(1)} s   ALT ${(s.alt/1000).toFixed(2)} km   VEL ${vel.toFixed(0)} m/s   SPEED x${s.speed}`; }`
Need `infoText` defined before. yes.
`function updateContrail(dt:number): void { for (let i=0;i<contrailAges.length;i++) contrailAges[i] += dt; const attr = trailGeo.getAttribute('position') as THREE.BufferAttribute; const arr = attr.array as Float32Array; const n = Math.min(trail.length, MAX_TRAIL); for (let i=0;i<n;i++){ const p=trail[i]; const age=contrailAges[i] ?? 0; arr[i*3] = p.x + age*1.4; arr[i*3+1] = p.y + age*0.08; arr[i*3+2] = p.z + age*0.9; } attr.needsUpdate = true; trailGeo.setDrawRange(0,n); }`
Need `contrailAges[i] ?? 0` okay.
`function updateSmoke(dt:number): void { ... }` defined earlier? We can define after rocket. It uses spawnSmoke. Good.
Need `updateSmoke` spawn uses `simTime` and `simY`. Good.
Need `updateSmoke` update attributes. Good.

Need animate:
```
const clock = new THREE.Clock();
let firstFrame = true;
renderer.setAnimationLoop(() => {
 const delta = Math.min(clock.getDelta(), 1/30);
 const speed = getSpeed();
 if (!rocket.paused) {
  const simDt = delta * speed;
  rocket.step(simDt);
  updateSmoke(simDt);
  updateContrail(simDt);
 } else {
  updateSmoke(0);
  updateContrail(0);
 }
 const s = rocket.state();
 updateRocketVisuals(clock.elapsedTime);
 updateCamera(delta);
 updateEnvironment(s.alt);
 updateOverlay();
 composer.render();
 if (firstFrame) { (window as any).__ready = true; firstFrame = false; }
});
```
Need `updateSmoke` defined before animate. yes.
Need `composer` defined. yes.
Need `renderer.setAnimationLoop` after all. Good.
Need resize before animate maybe. Add.
Need expose scene/camera/renderer. Could do before animate. `(window as any).__scene = scene;` etc. Good.
Need maybe `__rocket` already. Good.

Potential issue `clock.elapsedTime` after `getDelta` includes. Good.
Potential issue `updateSmoke(0)` when paused still loops and sets alpha based on life. Fine.
Potential issue `updateContrail(0)` still updates positions. Fine.
Potential issue `updateCamera(delta)` when paused still moves. Fine.
Potential issue first frame `delta` maybe 0, camera snap. Good.
Potential issue `composer.render()` with OutputPass and renderer.toneMapping. Good.
Potential issue `renderer.setAnimationLoop` callback may be called with time argument; we ignore. Fine.

Need maybe `scene.add(sky);` sky follows camera in updateEnvironment. Before first render, sky at origin? camera at (78,9,98), sky sphere radius 30m centered origin. Camera inside? yes. But sky should follow camera. updateEnvironment called before first render, sets sky position camera. Good.
Need stars position. Good.

Need `sunLight` target. `scene.add(sunLight.target);` target at 0. Good.
Need `sunLight.position.copy(sunDir).multiplyScalar(500);` But directional light direction from position to target. Good.
Need shadow camera. Good.
Need `sunLight.shadow.camera.updateProjectionMatrix();` after setting? Not necessary but can. Add.
Need `sunLight.shadow.camera.near=1; far=1200;` good.
Need `sunLight.shadow.bias = -0.0005;` good.

Need maybe `renderer.setClearColor(0x000000,1);` not necessary sky.

Need `scene.fog` with sky? no.

Potential issue `MeshStandardMaterial` with `map` and `color` default white. Good.
Potential issue `CanvasTexture` repeat on rocket? no.
Potential issue `makeConcreteTexture` repeat set 4,4. Good.
Potential issue `makeGroundTexture` repeat 40,30. Good.

Need code length. Fine.

Let's ensure no unused variables causing noUnusedLocals? Not enabled by tsc --strict? `--strict` does not include noUnusedLocals. So okay. But avoid obvious.

Need `const speedButtons` not used. We won't.

Need `const trailLine` used? scene.add. Good.
Need `const smoke` used? scene.add. Good.
Need `const stars` used. Good.
Need `const sky` used. Good.
Need `const earth` used. Good.
Need `const ocean` used. Good.
Need `const land` used. Good.
Need `const pad` used. Good.
Need `const mount` used. Good.
Need `const tower` used. Good.
Need `const beacon` used. Good.
Need `const core`, `outer`, `d` used. Good.
Need `const plumeLight` used. Good.
Need `const sunLight` used. Good.
Need `const hemi` used. Good.
Need `const road1`, `road2` used. Good.
Need `const veg` used. Good.
Need `const buildingMats` used. Good.
Need `const trench` used. Good.

Potential issue `const rocket = { ... }` `state()` return type annotation uses `number` etc. Good.
Potential issue `trail` property in object references const trail. Good.
Potential issue `paused: false` inferred boolean but later `rocket.paused` assign? We don't assign. Fine.
Potential issue `window as any` multiple. Good.

Need maybe `document.body.appendChild(renderer.domElement);` before overlay. Good.
Need `renderer.domElement.style.display = 'block';` optional. Add.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` before setSize. Good.

Need `const composer = new EffectComposer(renderer);` after renderer. Good.
Need `composer.setSize(window.innerWidth, window.innerHeight);` maybe constructor uses. Add after passes? EffectComposer constructor sets size from renderer. Good. But after adding passes, setSize. Fine.
Need `const bloomPass = new UnrealBloomPass(...)`; `composer.addPass(bloomPass);` Good.
Need `const outputPass = new OutputPass();` `composer.addPass(outputPass);` Good.

Need `renderer.outputColorSpace = THREE.SRGBColorSpace;` OutputPass may handle. Good.

Potential issue with `OutputPass` and `renderer.toneMapping` in older three. If import fails, compile error. But likely okay. Could avoid OutputPass to be safe? The prompt allows. But if three version doesn't have OutputPass, compile fails. Current three has. Use.

Need maybe `Sky` addon not used. Fine.

Need "atmospheric scattering in sky (e.g. Sky addon or own shader)" own shader. Good.

Need "physically based materials" MeshStandard. Good.

Need "aerial perspective distant paler and bluer" fog. Good.

Need "bloom for flame" yes.

Need "procedural textures for vegetation" vegetation is geometry not texture. But ground texture includes green. Requirement says procedural textures (canvas or shader) for concrete, ground and vegetation. We have concrete/ground textures, vegetation instanced geometry with colors. Could also use a vegetation texture? Not necessary maybe. But to be safe, create a small canvas texture for vegetation? InstancedMesh material could use a leaf-like alpha? But no external. Could use `makeVegetationTexture` with green noise and apply to vegMat map. But Icosahedron UV? Icosahedron has UV? It does. Could use map. But not necessary. To satisfy, create `const vegTex = makeVegetationTexture();` and use map. But texture on low-poly blobs. Fine. Need function. Could reuse ground texture? Use `const vegMat = new THREE.MeshStandardMaterial({ map: makeVegetationTexture(), color:0xffffff, roughness:1 });` But instanceColor multiplies. Good. Need function. Add. But extra code. Could just say vegetation procedural via instance colors. The prompt says procedural textures for vegetation; maybe use canvas texture. Let's add simple `makeVegetationTexture` 64x64 green noise, repeat. Use. Need renderer. Good.
Function:
```
function makeVegetationTexture(): THREE.CanvasTexture {
 const c=document.createElement('canvas'); c.width=64; c.height=64; const ctx=c.getContext('2d')!;
 ctx.fillStyle='#3f5a2a'; ctx.fillRect(0,0,64,64);
 for (let i=0;i<1200;i++){ const g=40+Math.floor(rand()*80); ctx.fillStyle=`rgb(${20+Math.floor(rand()*30)},${g},${20+Math.floor(rand()*30)})`; ctx.fillRect(rand()*64, rand()*64, 1+rand()*2, 1+rand()*2); }
 const tex=new THREE.CanvasTexture(c); tex.wrapS=tex.wrapT=THREE.RepeatWrapping; tex.repeat.set(2,2); tex.colorSpace=THREE.SRGBColorSpace; return tex;
}
```
Use `map: vegTex`. Good.

Need maybe concrete texture. Good.

Need `makeGroundTexture` uses rand. Good.

Potential issue `ctx.fillStyle = \`rgba(${...})\`` with floats? Use Math.floor. Fine.

Need `makeConcreteTexture`:
```
ctx.fillStyle='#9a9a94'; fillRect;
for i<6000 { const v=120+Math.floor(rand()*80); ctx.fillStyle=`rgba(${v},${v},${v-5},0.5)`; ctx.fillRect(...);}
ctx.strokeStyle='rgba(40,40,40,0.25)'; for lines...
```
Good.

Need `makeRocketTexture` flag stars. Use loops. Fine.

Need maybe `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` for all. Good.

Potential issue `CanvasTexture` `colorSpace` property in three r152. Good.

Need `const vegTex = makeVegetationTexture();` before vegMat. Good.

Need maybe `vegMat` with map and vertexColors? For instanceColor, material doesn't need vertexColors. It uses instanceColor automatically. Good.

Need `veg.setColorAt` with color. Good.

Need `veg.instanceColor` maybe null. Good.

Potential issue `InstancedMesh` with map and instanceColor. fine.

Need `renderer.capabilities.getMaxAnisotropy()` maybe 0? fine.

Need `scene.add(sunLight.target);` target is Object3D. Good.

Need `sunLight.shadow.camera.left = -160;` etc. Type `OrthographicCamera`. Good.

Need `sunLight.shadow.mapSize.set(2048, 2048);` good.

Need `sunLight.shadow.camera.updateProjectionMatrix();` good.

Need `hemi` intensity. Good.

Need `scene.add(hemi);`.

Need maybe `const fill = new THREE.DirectionalLight(0x88aaff, 0.4);` not necessary.

Need `renderer.toneMappingExposure = 1.1;` maybe. Good.

Need `scene.fog` color. Good.

Need `camera.near=0.5` and far 50m. At high alt, depth precision with logarithmic. Good.
Need `logarithmicDepthBuffer: true` in WebGLRenderer parameters. Type `WebGLRendererParameters` includes logarithmicDepthBuffer. Good.

Potential issue EffectComposer with logarithmicDepthBuffer and OutputPass. Fine.

Need maybe `renderer.setClearColor(0x000000, 1);` not needed.

Need `window.addEventListener('resize', ...)` after composer. Good.

Need `renderer.setAnimationLoop` after resize. Good.

Need maybe `document.body.style.margin = '0';` and overflow hidden. Could set. `document.body.style.margin = '0'; document.body.style.overflow = 'hidden';` Good. Canvas full. But renderer size window. Fine.
Need `renderer.domElement.style.display = 'block';`.

Need overlay. Good.

Let's write final. Ensure no syntax errors.

Double-check shader strings. Use backticks. Inside fragment, `gl_FragColor`. Good.
Need `uniform float altitude;` name maybe conflicts with attribute? no.
Need `cameraPosition` built-in. Good.
Need `modelMatrix` built-in. Good.
Need `projectionMatrix`, `modelViewMatrix`. Good.
Need `position` built-in. Good.
Need `size` attribute in smoke. Good.
Need `pcolor` attribute. Good.

Potential issue ShaderMaterial with `attribute float size;` and `gl_PointSize` in WebGL2? ShaderMaterial GLSL1, `attribute` okay. Three prepends. Good.
Potential issue `gl_PointCoord` in fragment. Good.

Need `smokeGeo.setAttribute('pcolor', new THREE.BufferAttribute(smokeColors, 3).setUsage(THREE.DynamicDrawUsage));` Good.
Need `smokeGeo.setAttribute('size', new THREE.BufferAttribute(smokeSizes, 1).setUsage(THREE.DynamicDrawUsage));`
Need `smokeGeo.setAttribute('alpha', ...)`.
Need `smokeGeo.setAttribute('position', ...)`.
Need update attributes in updateSmoke:
```
const posAttr = smokeGeo.getAttribute('position') as THREE.BufferAttribute;
const sizeAttr = ...
...
posAttr.needsUpdate = true; ...
```
Need resetSmoke also set needsUpdate. Good.

Need `spawnSmoke` uses `smokeColors` but doesn't set needsUpdate until updateSmoke. Good.
Need `smokeAlphas` initial zeros. Good.

Potential issue `updateSmoke` when dt=0 and no particles, still sets needsUpdate. Fine.

Need `contrailAges` push in step. If trail length max and shift, ages shift. Good.
Need `updateContrail` uses `contrailAges[i] ?? 0`. Good.

Need `resetSmoke` sets positions y=-1000 but x/z maybe old. Alpha 0. fine.
Need `resetSmoke` sets `smokeLife.fill(0)` etc. Good.
Need `smokeCursor=0; smokeAccumulator=0;`.

Need `updateSmoke` spawn if `simTime < 28 && simY < 60`. At t=0 after step, yes. At speed 30, simTime jumps, still. Good.
Need `smokeAccumulator += dt * 110;` if dt=0.5 ->55. Spawn min 80. Good.
Need if count >0 subtract count. If count >80, we spawn 80 but subtract count, accumulator may remain? Actually `const count = Math.floor(smokeAccumulator); if (count>0) { spawnSmoke(Math.min(count,80)); smokeAccumulator -= count; }` If count 100, spawn 80, subtract 100 ->0. Fine.
Need if not spawning, accumulator=0. Good.

Need `updateSmoke` loops all 700 each frame. Fine.

Need `updateContrail` loops trail length each frame. At 1x 12000 points, okay. At 60fps 12000*60=720k, fine.

Need `updateRocketVisuals` uses `simTime` for thrust. At t=200 exactly no plume. Good.

Need `rocketGroup.rotation.z = -s.pitch;` If pitch 0.5, rocket tilts. Good.
Need plume group child rotates. Good.
Need point light child rotates position. Good.

Need camera. At alt<95 fixed. But rocket x maybe small. desiredTarget x=simX*0.25. Good.
At alt>=95 chase. Smooth. Good.
Need `camInit` false initial. First update snaps. Good.
Need if reset, camInit remains true, smooth back. Fine.

Need `updateEnvironment` sets sky/stars position camera. Good.
Need `starMat.opacity` above 70. Good.
Need `fog.color.copy(hazeColor).lerp(spaceColor, f);` At high alt black. Good.
Need `fog.density` at ground 0.0000254. At distance 10km, exp(-0.254)=0.77, haze. Good. At 100km 0.0000004, negligible. Good.

Need `updateOverlay` speed. Good.
Need `infoText` defined. Good.

Need `const clock = new THREE.Clock();` after all. Good.
Need `renderer.setAnimationLoop`. Good.

Potential issue `window.__ready` set after first composer.render. Good.
Need `__scene` etc set before animate. Good.

Need maybe `window.__rocket` set before animate. Good.

Need no external. Good.

Let's produce final code. Ensure code block only.