We need produce single complete TS file strict. Need design robust huge scene. Need obey. Need no external assets. Need implement physics, rendering, clouds, camera, sky, stars, trail, overlay, controls.

Need write one TS block. Must be compile strict. Need think carefully.

We need create renderer canvas body. Use imports three and addons Sky maybe Sky from 'three/addons/objects/Sky.js'; UnrealBloomPass from 'three/addons/postprocessing/UnrealBloomPass.js'; EffectComposer etc. Strict types. Need ensure modules types. Three has types. Addons imported with .js likely typed.

Need expose window.__rocket with methods reset step state trail paused. Note "paused: boolean (when true render loop does not call step())". Could expose object with paused property mutable. Need ensure in loop reads __rocket.paused.

Flight simulation. Need units meters. Rocket starts pad at y perhaps 2? Ground y=0. Rocket about 70m. Need model rocket group geometry with bottom at pad altitude. Physics altitude h maybe bottom of rocket? state alt. We can define alt = rocket base above pad? At liftoff base at 0 and pad ground y=0. Render rocket position y = alt + maybe pad top 2. Need cannot go below pad.

Pad and tower near x/z. Need coordinate convention. Rocket ascend y. Camera chase.

Physics:
constants g0 9.81, R 6371000, m0 550000, dry 220000.
Thrust nominal = 1.3*m0*g0 = ~7.015e6 N. Throttle limited 3*m*g0. zero after burn. At liftoff T/W 1.3. Mass linearly m0->dry over 200 sec. Thrust nominal? "Thrust: T = 1.3 * m0 * g0 (thrust-to-weight 1.3 at liftoff), limited to 3 * m * g0 (throttle) and zero after burn." So T = min(1.3*m0*g0, 3*m*g0) if burn time<200 else 0. mass = m0 + (dry-m0)*(burnTime/200). At after burn mass dry.
Pitch after 10 starts grow reaching ~0.5 at 150 and never decreases. Need smooth. For t<=10 0. After 10: maybe p = 0.5 * smoothstep((t-10)/(150-10))? At 150=0.5. "never decreases" then remain 0.5 after. Need perhaps zero derivative at 10/150. use smoothstep. At t <10 pitch 0. At t>150 0.5. It starts after 10. Fine.

Equations: vertical and horizontal accel from thrust component and gravity. Need coordinate horizontal direction perhaps x. Pitch angle from vertical; thrust vertical component T*cos(pitch)/m, horizontal T*sin(pitch)/m. Gravity vertical -g. Drag? Not specified. Realism maybe drag, but mass huge, no need? "equations vertical and horizontal acceleration from thrust component and gravity" likely no drag. Add atmospheric drag maybe complicates. Should follow model exact. Could include aerodynamic drag? They specified equations. Better not.

Integrate fixed substep max 0.02. For each step(dt), subdivide n = ceil(dt/0.02); hstep dt/n. Integrate semi-implicit? Need alt/vel. State acc net vertical acceleration. acc instantaneous at current state. Need initial acceleration at liftoff? At t=0 thrust=1.3 m0 g0 /m0 - g0 = 0.3g0 = 2.943. But constraint cannot go below pad. At t=0 with positive acc starts. If horizontal thrust? no. We can initialize vel 0, alt 0, vx 0. For each substep compute pitch and mass, thrust, acc; update vel, then alt. If alt<0 clamp 0 and vertical velocity max 0? "cannot go below pad" means clamp and v=0. Horizontal x? World x = horizontal displacement. z=0 perhaps. Trail points world coords. Rocket group orientation around z by pitch? Thrust tilted +x. Rocket rotates around z negative? If x positive and up y, rotation z = -pitch? For group local up y; rotation z negative tilts top +x. Need set rotation.z = -pitch. Then horizontal position x = h? track x. Rocket position = (x, alt + baseY, 0). Trail points actual world base or center? "world points of the rocket". Use base maybe. Need visible trail behind. Could use center or base. Use y = alt + padHeight maybe. Trail array same object reset empties. Each step pushes point. At many step calls with speed 30 and loop each frame maybe trail huge; 200s at x30 => ~6.7s simulated per sec; 30fps => 0.22s steps; total ~900 points. Fine. But if viewer calls step huge maybe many. We push once per step call, not substep. Need state.speed current. Speed logic: initial auto 1 for t<10, then 10 unless viewer chose. Keys/buttons x1 x10 x30. reset clears choice. state().speed returns current value. The render loop calls step(min(delta,1/30)*speed). But if speed auto transitions at t=10 while within step? We compute speed before step. Fine. Need ensure speed variable accessible. __rocket.speed? state. Buttons. On reset viewerChoice=null; current speed maybe 1. state speed should return current chosen/auto. When t<10 auto 1, after 10 auto 10. If choice set, return choice regardless. reset clears choice. Need maybe set speed property? "state().speed returns current value". We'll implement getSpeed().

Paused: property boolean. Loop if !paused step(...). Reset maybe paused remains? likely yes? Could set? Keep. Need reset time 0 on pad trail emptied same array. Reset rocket pos.

Simulation state:
let simTime=0, alt=0, vel=0, x=0, vx=0, acc=0, pitch=0, mass=m0, burnTime maybe simTime.
function computeAt(t, alt): mass based t; thrust; pitch. At t<10 0. after 10 smoothstep. g = g0*(R/(R+alt))^2. vertical accel = T*cos(pitch)/mass - g. Horizontal = T*sin(pitch)/mass. Note pitch defined thrust from vertical; yes.
At t after burn T=0, mass dry. Pitch remains 0.5. Then gravity only and horizontal velocity constant. At 200s, altitude maybe huge? Need estimate. Let's approximate. T/W 1.3, mass declines. Vertical accel initially 2.94, as mass decreases T/m increases to 7.015e6/220k=31.9 m/s2 minus g -> ~22. Burn 200 sec, avg maybe 12; velocity ~2400 m/s, altitude maybe 200km? Hmm gravity turn reduces vertical component. Could reach ~100km around maybe 150s? Need sky. Let's compute rough. At 150s mass = 550-330*0.75=302.5t; T/m=23.2; pitch .5 cos .878 =>20.4 -9.5=10.9. Average maybe 8 over 150 =>1200 m/s, altitude ~90km. At 200 maybe 200km. Good. Camera follows. After burn continues ballistic. Trail. The scene must show curve earth and space. At 100km sky black. Stars above 70. Need camera near rocket all way. Camera within 100m. Need show coast and curve. Rocket 70m tall; camera within 100m, likely offset 80m. Need look at rocket and horizon. Use chase offset maybe behind/side. At liftoff low camera near pad looking up. Once clears tower (alt maybe > tower height ~100m? tower 90m), transition to chase. Need smooth. We need compute desired camera based on alt/time. Camera initial position maybe (60, 8, 90) looking at rocket base+35. Low. Tower next to rocket. Need ensure not inside tower. Rocket at x=0,z=0. Tower at x=-20? Camera at z=80 x=30. Pad. At t alt > maybe 80? "once rocket clears tower" tower height maybe 95; switch when alt > 100? Then chase close within 100m. Use smooth blend. Need camera not go below ground. Camera desired relative to rocket: offset (60, 20, 80) magnitude ~102. Need within 100; choose (45, 15, 70) mag 84.6. But rocket is 70m tall; to see full rocket, camera distance maybe 100. Use (55,25,75) 96.5. Chase look at rocket center (alt+35). Offset rotates? We can keep world. At high alt, horizon. Need see curve of Earth. Camera near rocket. At 100km, rocket at y=100k; ground far below, horizon. If camera looks at rocket center, Earth may not visible? FOV 55, rocket occupies; horizon maybe below. Need camera look slightly down? Could frame rocket with Earth behind. At high alt, chase camera offset side and slightly below? Need see coast/curve. Could position camera offset (60, -10, 80) relative to rocket? If camera below rocket, looking up at rocket, horizon maybe behind? Hmm. To see Earth curve, camera should look somewhat downward. But rocket close. We can set camera offset relative to rocket with y maybe +10, and look at rocket center; Earth below may be out of frame. Need perhaps camera offset (60, 30, 80), look at point between rocket center and horizon? But requirement rocket, plume and view coast curve space seen from near rocket. Need compose. At high alt, rocket near center, Earth limb in lower part if camera pitched down slightly. If camera at same altitude and looks horizontally at rocket, Earth horizon at eye level? At 100km, horizon depression ~10 degrees. Rocket 70m at 100m subtends 38 degrees. If look at rocket center, horizon below by maybe 10°, within FOV. Good. At 200km depression ~14°. Fine. Camera y offset maybe +20 (above base? center). Use look target rocket center + maybe (0,-? no). Camera at rocket center + offset (50, 5, 70), look at rocket center, horizon below. Fine. At liftoff camera near ground.

Need sky. Use Sky addon. Three Sky shader. Need adjust turbidity, rayleigh, mie, sun position. At altitude, Sky object is a huge sphere? Sky addon mesh scale 450000, camera inside. It doesn't automatically black at altitude. We can overlay black based on altitude? Need drive sky from altitude: from blue ground to black at 100km. Could adjust sky material uniforms? Sky shader doesn't have altitude. Could add a large sphere with custom shader gradient? Or use scene.background color lerp and fog. But requirement atmospheric scattering e.g. Sky addon or own shader. Use Sky plus custom altitude fade overlay? Sky is rendered as background; can set sky.material.uniforms? There is no opacity? Sky material transparent? We can modify fragment? Better create own sky shader as large sphere with gradient based on altitude and sun, plus stars. But "atmospheric scattering in sky (e.g. Sky addon or your own shader)" own shader acceptable. Need realistic. Could use Sky addon and then a black overlay sphere? Hmm.

Option: Use Sky addon for ground, and adjust renderer clear? Sky mesh visible. To make black at altitude, could scale/opacity? Sky material has depthWrite false, side BackSide, uniforms. Could set material.transparent=true and opacity? ShaderMaterial opacity uniform not used. Could modify fragment shader? Add uniform uAltitudeFade and mix color to black. But Sky addon's shader code accessible? We can set sky.material.uniforms? Need know Sky.js implementation. It has uniforms turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition, up. Fragment shader computes. We could onBeforeCompile? Sky material is ShaderMaterial. Could modify fragmentShader string by adding uniform and at end mix. But easier custom sky shader.

Need stars clearly above 100km. Could create Points with positions on sphere, material opacity based altitude. Stars should appear above 70, clearly above 100. Need no external. Use BufferGeometry random points on sphere radius maybe 500000, sizes. PointsMaterial sizeAttenuation false? If sphere around camera? We can add stars as child of camera? Better sky dome centered camera? Stars at huge radius and camera moves 200km; if fixed at origin radius 1e6, okay. But camera moves; stars parallax negligible. Use Points with size 1.5 pixels, transparent, opacity computed. Need depthTest false? Render order. Sky sphere. Could use PointsMaterial size 2, sizeAttenuation false, transparent, depthWrite false, opacity. Stars visible only above 70. At ground opacity 0. Need maybe additive. Use 3000 stars random on upper hemisphere? full sphere. With camera far, okay. Need ensure not fogged? Points material fog false. Sky shader no fog. Stars render after sky, depthTest false? If depthTest false, stars render over rocket? That would be bad. Set depthTest true, depthWrite false; sky sphere depthWrite false, stars at far but depth test against rocket. If sky sphere depthWrite false, stars visible. Need renderOrder. Sky renderOrder -1000, stars -900. Stars depthTest true; no depth from sky, rocket writes. Fine.

Sky shader: large sphere radius maybe 1e6, BackSide, depthWrite false, fog false. Vertex pass world position/direction. Fragment compute gradient based on view direction y and sun. Need altitude uniform. Could approximate:
- horizon color pale blue/hazy at ground: vec3(0.72,0.82,0.92)
- zenith blue: vec3(0.15,0.42,0.85)
- space black.
Altitude fade = smoothstep(20000,100000,alt). At 70km stars appear. Sky color mix with black by fade. At 100km black. Add sun glow and atmospheric scattering. Use direction normalized from camera? Sphere centered at camera? If sky sphere centered at camera each frame, direction = normalize(vWorldPosition - cameraPosition). If sphere follows camera. Simpler sky.position.copy(camera.position) each frame. Vertex world pos. Fragment dir = normalize(vWorldPosition - cameraPosition). But cameraPosition built-in. Use varying vWorldPosition. Need account. Or use local position normalized. Sphere geometry positions. varying vDir = normalize(position). Since sphere centered at camera and no rotation, local direction. Use vWorldPosition? If sphere follows camera, local position direction. Use varying vec3 vDir; vertex vDir = normalize(position); gl_Position...; sphere scale maybe 1e6. Camera far must > 1e6. Set far 2e6. Stars radius 900000. Sky radius 1e6. But camera far 2e6. Good.

Sky shader sun direction uniform. Need sun visible? Could add sun disc in shader. Directional light from sun. Sun position maybe (0.4,0.5,-0.7)? Need sky. Use sunDir normalized. Fragment:
float h = clamp(vDir.y, -1,1);
vec3 zenith = vec3(0.08,0.28,0.75);
vec3 horizon = vec3(0.68,0.80,0.90);
float grad = pow(clamp(h,0,1),0.45);
vec3 col = mix(horizon, zenith, grad);
below horizon maybe ground haze? But ground covers.
sunAmount = max(dot(vDir,sunDir),0); col += vec3(1.0,0.85,0.6)*pow(sunAmount, 800.)*3.0; plus glow pow(...,8)*0.2.
altitudeFade = smoothstep(15000,100000,uAltitude); col = mix(col, vec3(0.0), altitudeFade); But at 70km fade ~0.6? smoothstep 15-100 at 70 =0.65 -> not black. Stars appear 70. At 100 black. Good.
Maybe add atmospheric limb? Not necessary. Aerial perspective via fog. Use scene.fog = new THREE.FogExp2(0xbcd6e8, 0.000035?) At ground, distant paler. But at high altitude fog would obscure Earth? FogExp2 based distance, at 100km from camera to ground 100km, density 0.000035 => exp(-(3.5)^2)=~0, so ground invisible? Actually fog factor 1-exp(-density^2*d^2) ~1 at 100km, so Earth would be fogged to sky color, but sky black at altitude, fog color should change with altitude to black? Need aerial perspective and high altitude. Set fog color dynamically lerp from hazy blue to black based altitude. At high alt, distant Earth maybe should be visible with blue limb? But fog to black would hide. Could reduce density with altitude? Use FogExp2 density maybe 0.000018; at 100km factor ~0.96. Hmm. We can set scene.fog = new THREE.Fog(0xbcd6e8, 2000, 60000) linear. At high altitude, distances to ground 100km > far => fully fog color. If fog color black at altitude, Earth disappears. But requirement view coast and curve; at 100km maybe Earth should be visible. We can adjust fog far with altitude? Or use custom aerial perspective in materials? Simpler use FogExp2 with low density 0.000006? At 100km factor 1-exp(-0.36)=0.30, so Earth visible but hazy. At ground distant 10km factor 0.0036 negligible; not enough haze. Could use linear fog near 1000 far 25000 at ground, but high altitude set far huge? We can update fog near/far based altitude: at ground near 1500 far 30000; at altitude >20km near 20000 far 500000. This gives aerial perspective at ground and Earth visible. But "distant things paler and bluer" at ground. Use scene.fog = new THREE.Fog(0xbcd6e8, 1200, 22000). Update color to mix with black at altitude? If high alt far 500000 and color maybe blue/black. At 100km, Earth distance 100km, fog factor (100k-20k)/(500k-20k)=0.17, slight. Good. Set fog color maybe mix hazy blue to dark blue/black. Need scene.background? Sky covers.

Ground: large plane maybe 200km? Need coast. Coordinate: pad at (0,0,0). Ocean behind pad maybe negative z? Camera initial at z=80 looking toward -z? If ocean behind pad at z=-? Need horizon behind pad. Let's define land extends z > -? Coastline at z=-3000? Ocean z < -3000. Camera at z=80 looking toward -z, sees pad and ocean horizon behind. Good. Ground plane land from z=-3000 to +200000, x ±200000. Ocean plane z<-3000 to -200000. Need horizon. At ground, Earth curvature? Plane flat. Requirement curve of Earth at high altitude. Could use large sphere for Earth? Need realistic curve. If ground plane flat, at 100km horizon maybe flat and no curve. Need Earth curvature. Could create a large sphere segment? Use SphereGeometry radius R? Scene units meters; Earth radius 6.371e6. Camera near surface. A sphere of radius R centered at (0,-R,0) with top at y=0. Use sphere geometry radius R, but only top visible. Need land/ocean textures procedural. Could use a large sphere with shader for ground/ocean? Complex but doable. Or use plane large enough; at 100km, horizon distance ~sqrt(2Rh)=1.13e6 m; plane 200km not enough, edge visible. Need Earth sphere for curve. We can create Earth sphere radius 6.371e6 centered (0,-R,0), with custom shader or MeshStandardMaterial? Need land and ocean, roads/buildings near pad. We can add local detailed ground plane on top? Hmm.

Alternative use a curved ground mesh (large circle) approximating Earth: a disk of radius maybe 1.5e6 with vertices y = sqrt(R^2 - r^2) - R? Actually sphere top. Use SphereGeometry(R, 128, 64) full sphere; material with procedural shader based on position to color land/ocean and maybe roads? But local pad details separate. At ground, sphere surface near top is nearly flat. Need ocean behind pad. Could color based on z coordinate: ocean for z < -3000, land otherwise. Shader with world position. Add fog? ShaderMaterial fog support? Could use MeshStandardMaterial with vertex colors? But procedural textures for ground/vegetation. Need roads and low buildings around. Could create local plane for detailed area (e.g. 20km x 20km) slightly above sphere, with canvas texture for scrub/roads. But at high altitude, plane edges maybe. Could make local terrain plane 60km and Earth sphere beyond. At 100km, local plane small but okay. Need curve visible from Earth sphere. Use sphere with custom shader gradient (land green, ocean blue) and maybe cloud? No external. But physically based materials requirement. Could use MeshStandardMaterial with vertex colors computed? Sphere geometry 256x128 ~33k vertices; assign colors based on position: ocean if z<-3000, land green variations. MeshStandardMaterial vertexColors, roughness. But no texture detail. Add procedural canvas texture for local ground. For distant Earth, vertex colors enough. Need roads/low buildings around pad. Add local ground plane 30km with canvas texture (green scrub, roads). Place at y=0.05. At high altitude, local plane may be visible as patch. Fine.

Need Earth sphere with radius 6371000, center (0,-R,0), top at y=0. But camera at y up to 200k; sphere. Need material side FrontSide. Sphere geometry with widthSegments 256 height 128. Vertex colors based on local position? Geometry local coordinates centered at 0; world y = local y - R. For top, local y ~R. Determine world z = local z, world x = local x. Ocean if world z < -3000? At high alt, coastline. Land green. But near top, z coordinate. Use color:
if z < -2500: ocean deep blue (0.02,0.12,0.25) with variation; else land green (0.12,0.22,0.08) with noise. Need Florida coast: maybe land east/west? Ocean behind pad (negative z). Coastline at z=-2500. Add beach strip z between -2600 and -2200 sandy. Use vertex colors. MeshStandardMaterial vertexColors roughness 0.9 metalness 0.0. But no texture. Add local plane with canvas texture for detail.

Potential issue sphere with 33k vertices and vertex colors at 6.3e6 radius; near top triangles huge? 256 segments around circumference ~155km per segment; local plane covers. Fine.

Local ground: PlaneGeometry(60000,60000, maybe 1) rotated -PI/2, at y=0.1, z maybe 0? It would cover ocean if extends negative z. Need shape? Could use plane only land z from -2500 to 30000. PlaneGeometry(60000, 32500) centered z=13750? Land from -2500 to 30000. Add ocean plane for z<-2500? Earth sphere already ocean. Local plane with canvas texture. Need roads and low buildings. Canvas texture 1024, draw green scrub noise, roads lines, maybe concrete around pad. Use CanvasTexture, wrap repeat? For 60km, texture repeat maybe 8. But roads should be around pad. Could draw specific. Use canvas 2048 with base green noise, roads. Map plane. Need no external. Use MeshStandardMaterial map, roughness. Add low buildings as boxes around. Roads as geometry? Canvas enough. But "roads and low buildings around it" add boxes.

Pad: concrete pad with flame trench. Use boxes/cylinders. Concrete material with procedural canvas texture. Pad maybe 120m x 120m x 2m at y=1. Flame trench: a rectangular channel through pad along z? Rocket at center. Need flame trench opening. Could make pad as four boxes around central trench, or a box with trench dark. Simpler: large concrete slab 140x140x2 with a dark trench box on top? But flame trench should be depression. Create pad base box 140x2x140 at y=1. Add trench as dark box 12x0.2x120 at y=2.05? Not depression. Could create two side slabs leaving gap: left/right boxes width 64 each, gap 12 along x? Flame trench along z. Rocket at x=0,z=0. Trench along z, width 12. Pad left box x=-38 width 64, right x=38. Add end caps? Need pad. Use concrete. Add trench walls dark. Add flame deflector. Good.

Launch tower: lattice next to rocket at x=-25,z=0 maybe. Height 100m. Build from cylinders/boxes. Need lattice. Use LineSegments? For shadows maybe. Use cylinders for vertical legs and diagonal braces. Could create group. 4 legs at x=-30/-20 z=-5/5? Tower footprint 12x12, height 100. Use BoxGeometry thin for legs, horizontal braces every 10m, diagonals. Use metal material. Add umbilical arms to rocket. Lightning masts: 3 tall lattice masts around pad at radius 150, height 150. Build similar. Need shadows. Use MeshStandardMaterial.

Rocket: group. Height 70, diameter 3.7. Body cylinder radius 1.85 height maybe 55, nose fairing 15. Interstage darker band. Engine section with nozzles. Need markings canvas texture flag and lettering. Use CanvasTexture on body? Cylinder UV wraps. Create canvas 1024x512 white with flag and "FALCON 9" maybe. Apply to cylinder material map. Need physically based. Body white. Interstage dark band cylinder. Nose fairing use cone/lathe. No external. Use CylinderGeometry and ConeGeometry. Engine section: 9 nozzles? Falcon 9 has 9 Merlin. Use small cones/cylinders under. Nozzles dark metal. Add grid fins? maybe. Need visible. Rocket group origin at base? Build with base at y=0. Body from y=5 to 60, nose 60-70. Engine nozzles from y=0 to 5. Interstage at y=50? Need 70 total. Let's define:
- engine section cylinder radius 1.85 height 5 at y=2.5, dark.
- nozzles: 9 small cones at y=0.5? Actually nozzles extend below engine section. Rocket base at y=0? Nozzles bottom at 0. Body starts y=4. Nozzles from 0 to 4. Use cone geometry radius .35 height 2, position y=1, maybe 8 around + center.
- main body cylinder height 50 from y=5 to 55, radius 1.85. map.
- interstage dark band cylinder height 4 at y=57? Body to 60? Let's total 70:
engine 0-5
body 5-55 (50)
interstage 55-59 (4) dark
upper body/fairing 59-70 (11) white, fairing cone from 64-70? Need nose fairing. Could body 59-64 cylinder, fairing 64-70 cone. Total 70.
Markings on main body.
- flag and lettering drawn canvas texture. Need map on cylinder. Canvas white background, draw US flag and "FALCON 9" vertical? Cylinder UV: u around, v height. Draw flag at u 0.2, v 0.6; text. Use texture colorSpace SRGB.
- Add raceway? maybe.
- Fins? no.
Rocket group position base at pad top y=2? Let pad top y=2. Rocket base at y=2. Physics alt 0 at base pad. Render y=alt+2. But trail world points y=alt+2? Fine.

Plume: Need blinding core at nozzles fading orange, Mach diamonds, flicker light, grows with altitude. Use sprites/cones with additive materials, custom shader? Need no textures? Can use canvas radial gradient texture generated. That's procedural. Create plume group attached to rocket at base. Use several cone meshes with additive blending, transparent, depthWrite false. Core white-yellow, outer orange. Use ShaderMaterial for gradient? Simpler MeshBasicMaterial with vertex colors? Need soft. Use cone geometry with additive and opacity. Add point light at plume. Flicker via time. Scale length/width based on altitude and throttle. At liftoff huge. Plume should point downward opposite thrust; rocket rotates, plume local -y. Group child of rocket at y=0. Cone geometry oriented? Cone default along y, apex up? ConeGeometry radius, height, apex at +height/2? Actually cone apex at y=+height/2, base at -height/2. We want plume wide at nozzle? Rocket exhaust expands downward: at nozzle narrow, then wider. Use cone with apex at nozzle (top) and base down. ConeGeometry radius bottom, height; default apex top, base bottom, good. Position y=-height/2. Add core smaller. Outer. Use additive blending. Need length grows as air thins: scale y maybe 1 + alt/20000 capped? At ground length 25m, at 100km 200m? Rocket 70m, plume can be long. Use scale. Width grows. Opacity maybe. Need flicker light. PointLight color orange intensity based throttle, distance 300. At high altitude no air, plume maybe still. Add sprite glow at nozzle using canvas radial texture, additive. Mach diamonds: small bright sprites/cones along plume. Could add 3 diamond sprites with additive. Use canvas texture diamond? Or small octahedron meshes emissive. Use MeshBasicMaterial additive. Place along local y negative, scale. Flicker.

Smoke/steam: many soft particles/sprites. Need large billowing white steam and smoke clouds roll sideways out of flame trench along ground then rise. Build particle system with sprites using canvas soft circle texture. Need many (e.g. 300). Each particle has position, velocity, life, size, opacity. Update with delta real? Should be tied to simulation? Render loop delta; if paused maybe still animate? Could use elapsed. But if speed high, smoke should maybe evolve with sim? Requirement not strict. Use real delta for visual. At liftoff spawn from trench sides. Need clouds roll sideways then rise. Use sprites with additive? White steam should be normal transparent, depthWrite false. Use SpriteMaterial map soft circle, color white, opacity. Many sprites. Could use Points with custom shader for performance, but sprites easier. 300 sprites okay. Need soft volumetric. Use 2 textures? one soft. Each sprite scale. Update positions. Spawn rate based on throttle and time. At t< maybe 30s. Use particle pool. At reset clear. Need smoke after liftoff. At high speed, still spawn. Use real dt. When rocket high, no new. Existing fade.

Contrail: visible white trail behind rocket drawn from trail points. Use Line with BufferGeometry positions from trail. But line width 1. Need visible. Could use TubeGeometry? Updating each frame expensive. Use Line2 addon? Addons lines/Line2.js, LineMaterial, LineGeometry. But strict types. Could use THREE.Line with LineBasicMaterial white transparent; line width ignored. Need visible. Could create ribbon mesh from trail points with camera-facing? Or use Points along trail with soft sprite? Requirement drawn from trail points. Could use Line plus a series of sprites? Simpler: create BufferGeometry with positions, LineBasicMaterial color white, transparent opacity 0.8. At high altitude visible. But line 1px maybe. Could use Line2 for width. Import Line2, LineMaterial, LineGeometry from addons. Need update positions. But LineGeometry setPositions each frame; okay. However LineMaterial resolution. Could use. Need strict. Alternatively create a tube/ribbon: for each trail point, create two vertices offset perpendicular to camera? Dynamic. More complex. Use Line2 with linewidth 3 (world units? LineMaterial linewidth in pixels if resolution). Set resolution. Additive? White. Need contrail drifts slowly. Trail points are world rocket positions; to drift, could offset x/z based on age? But trail array must be world points of rocket. The visible contrail can use trail plus drift offset. Requirement trail array points. Draw from trail points. Could apply small drift in shader? Simpler line positions = trail points; add slight sinusoidal x offset based on index/time? But then not exactly. "contrail stays in sky and drifts slowly." We can create separate visual points with drift. But drawn from trail. Use line positions from trail, and material opacity. Drift could be simulated by updating a visual offset for older points? Need store. Could just line static; "drifts slowly" maybe not critical. We can add a second transparent line with offset? Hmm.

Could use Points with soft texture along trail, size 8, opacity. But line better. Use Line2. Need import:
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
Set positions. Need update geometry each frame if trail length changed. LineGeometry.setPositions(flatArray). It creates instanced attributes. Could be okay. Need dispose old? setPositions handles? It sets. Use max? We'll update only when length changes. At 1000 points okay. linewidth 2.5, color 0xffffff, transparent true, opacity 0.65, depthWrite false. resolution set. Need line visible against sky. At ground white. Use blending normal. Maybe.

But trail should be one per step call. If step called with dt and speed, many points. Good. Need reset empties same array. If using LineGeometry, reset setPositions([]) maybe error? Need handle. Could set visible false if <2. Use geometry.setPositions([0,0,0,0,0,0])? Better if trail length<2 hide. On update if length>=2 set positions. On reset hide.

Camera: Need smooth. Use camera position lerp. At liftoff low near pad. Once rocket clears tower, chase. Need compute desired. Let's define pad top=2, tower height=110. Clear when alt > 110? "once rocket clears tower" use alt > 100. Camera initial pos (55, 6, 85) looking at (0, 35, 0). At t=0. As rocket ascends, before clear maybe camera stays low but pans up. At alt>100, blend to chase over maybe 3s. Chase desired = rocketPos + offset. Need within 100m. offset maybe (45, 18, 70) length 85. But if rocket rotates, camera world. At high alt, camera y = rocket base + 18; look at rocket center (base+35). The camera is below center? Actually y base+18, target base+35, looking up. Horizon below? Looking up means horizon lower. At 100km, horizon depression 10°, target up 10° from horizontal? Rocket center 17m above camera at 85m distance => 11° up. Horizon 10° down, total 21° below center, within FOV 55 (27.5 half) barely. Good. Earth visible lower. At 200km horizon 14° down, target 11° up total 25°, edge. Maybe okay. Use camera offset y=5? Then target up 20°, worse. Use camera above center? If camera y = base+45, target center 35 => look down 7°, horizon 10° down, both lower, Earth visible. But camera near rocket. Offset (45,45,70) length 94. Camera above rocket center, looking slightly down. At liftoff chase after clear, okay. But "close to rocket within 100m". Use offset (50, 35, 65) length 90. Camera y=base+35 equal center, look horizontal. Horizon 10° down within. Good. Use (55, 30, 65) length 91. Camera y base+30, target center base+35, slight up. Fine.
Need see plume below. Camera at side, target center, plume below. FOV 55. Rocket 70m at 90m subtends 42°, fits. Plume length maybe 100m below, may not fit. At liftoff chase only after clear; plume maybe. Could increase distance to 100. Use offset (60, 35, 75) length 102 >100. Requirement within about 100. Use (55,30,70) length 94.6. Good.

Smooth camera: use damp. camera.position.lerp(desired, 1-exp(-k*dt)). Look target lerp. Need initial set. At reset set camera initial. At high speed, camera follows. Need not lag too much. Use k=3. At speed 30, rocket moves fast; camera lag could be huge. But render loop dt real, rocket step dt*speed; camera smoothing with real dt may lag. Need camera desired based current rocket; with speed 30, rocket moves 30x, camera lag. Could use higher k or directly set when speed high. Requirement smooth. Use k = 4 + speed*0.5? At speed 30 k=19, time constant .05s, okay. Or compute camera target and lerp with factor 1-exp(-dt*8). At 30x, movement per frame maybe 0.22s sim * velocity 2000 =440m, camera lag. Need camera snap? Use desired and lerp factor based on sim? Could set camera position directly to desired plus smoothing in world? At high speed, direct. We can use camera.position.lerp(desired, 1 - exp(-dt*12)); still lag ~.08s real, rocket moves 0.08*30*2000=4800m huge. Need camera follow exactly or use velocity feedforward. Better compute desired and set camera position = desired + smoothed offset? Since rocket moves, camera should move with it. Use camera position directly to desired (or smooth offset only). Smooth camera motion can be achieved by smoothing offset/look, not position lag. At each frame set camera.position.copy(desired) maybe with slight damping of offset. But "smooth camera motion" likely okay if desired changes smoothly. At speed changes, camera may jump? Use damp offset. Simpler: maintain cameraOffset vector smoothed toward desired offset, and camera position = rocketPos + offset. This follows exactly. Look target = rocket center + smoothed look offset. At liftoff transition, blend factor smoothed. Camera position = lerp(initial fixed, rocket+offset, blend). But initial fixed while rocket ascends; once blend, follows. Use blend damp. At high speed, rocket moves, camera follows. Good. Need camera not below ground: y max 2.
Compute:
const rocketBase = new Vector3(x, alt+padTop, 0)
const chaseOffset = (55,30,70) maybe rotate? fixed.
const chasePos = rocketBase + offset.
const initialPos = (55,6,85)
const clearBlend target = alt>100 ?1:0; smooth.
camera.position.lerpVectors(initialPos, chasePos, blend) but initial fixed; at alt 100, rocket y 100, chase y 130; blend. Good. But before clear, camera fixed low looking up; as rocket ascends, target. At alt 100, blend starts. Smooth.
Look target: before clear = rocketBase + (0,35,0) maybe; after = rocketBase+(0,35,0) same. So camera pans. At high alt, look at center. Need horizon. Good.
Maybe offset x=55,z=70 means camera on +x,+z, looking toward origin. Ocean behind at -z; from camera +z looking -z, ocean behind rocket. Good. Tower at x=-25, visible left. Camera not inside.

Need sky sphere follows camera. Stars maybe fixed? If sky follows camera, stars should also follow camera to avoid parallax? Stars at radius 900k, camera moves 200k, noticeable but okay. Better stars group position copy camera each frame. Then stars fixed direction. Points positions on sphere. Good. But if stars follow camera, depth? fine. Use stars.position.copy(camera.position). Sky position copy camera.

Sun/lighting: DirectionalLight with shadows. Need shadow camera cover pad and rocket? At high altitude rocket far, shadow map not useful. Keep light target maybe rocket? Directional light position relative? For shadows at pad, set light position (100,200,100), target (0,0,0), shadow camera ortho -200..200, near 1 far 1000. At high altitude rocket outside shadow; okay. Could update light target to rocket? But then pad shadows lost. Keep. Add hemisphere light. Tone mapping ACES, exposure 1.0. Renderer shadowMap enabled PCFSoft. Physically based materials.

Bloom: EffectComposer with RenderPass, UnrealBloomPass. Need renderer output? With composer, tone mapping? RenderPass renders scene with renderer toneMapping? EffectComposer uses renderer. UnrealBloomPass. Need set renderer.toneMapping = ACESFilmicToneMapping; outputColorSpace = SRGBColorSpace. Composer render. Bloom strength 0.8, radius 0.4, threshold 0.85. Plume bright. Need resize composer. Use window resize.

Potential issue Sky shader and bloom. Fine.

Overlay: small div with speed and mission data. Since page no other HTML, create elements. CSS. Show T+ time, altitude km, velocity. Speed. Buttons x1 x10 x30. Keys 1,2,3. Need buttons. Use document.createElement. Add event listeners. Need reset clears choice. Button active maybe. Use overlay. Need state speed. On keydown. Prevent? Fine.

Need expose __rocket. Type definitions? Use (window as any). Need object with methods. Ensure state returns numbers. trail array same object. paused boolean. reset should set paused? Not specified. Keep paused. But if paused and reset, render loop won't step; okay. Maybe reset sets paused false? "reset(): time 0..." no mention. Keep.

Need __ready after first frame rendered. Use let firstFrame=true; in animate after composer.render if firstFrame set ready true. Use setAnimationLoop. Need clock delta. Use THREE.Clock. delta = clock.getDelta(); clamp? Loop calls step(min(delta,1/30)*speed). Note min(delta,1/30) not max. If delta huge, cap. Use Math.min(delta, 1/30). If paused no step. Render always. For smoke update use delta maybe min 0.05. For camera use delta.

Need step any dt; use substeps at most 0.02. If dt negative? ignore. If dt=0 no. Need if paused? step still works when called externally. paused only render loop. Good.

Physics details:
- state acc net vertical acceleration at current state. At t=0 compute. If on pad and alt=0, if net acc negative? At liftoff positive. After? If rocket falls back? It won't. But if alt=0 and acc<0, clamp. state acc maybe computed. Need after burn and descending? Could hit pad? Not in 200s. But "cannot go below pad". In integration if alt<0 set alt=0, vel=Math.max(0,vel) maybe. If descending, set 0. x? no.
- Pitch never decreases. computePitch(t): if t<=10 0; if t>=150 0.5; else 0.5*smoothstep((t-10)/140). smoothstep x*x*(3-2x). At 150 .5. Good.
- Mass: if t<200 m0 + (dry-m0)*(t/200); else dry. At t=200 exactly dry. Thrust zero after burn: if t < 200? At t=200 zero. "zero after the burn" at 200 maybe zero. Use t < 200.
- Thrust limited to 3*m*g0. nominal 1.3*m0*g0. At liftoff min(7.015e6, 3*550k*9.81=16.18e6) nominal. As mass decreases, 3*m*g0 decreases; at dry 3*220k*9.81=6.47e6 < nominal 7.015e6, so near end throttle limited. At t when m < nominal/(3g0)=7.015e6/(29.43)=238.4t. Mass reaches 238.4 at t=(550-238.4)/330*200=188.8s. So last 11s limited. Good.
- Horizontal acceleration. x += vx*dt; vx += ax*dt. Use semi-implicit. Need state speed = hypot(vel,vx)? "speed" likely magnitude. Use Math.hypot(vel, vx). state vel vertical. acc net vertical. pitch. t. alt.
- Trail push world point. Should it be base or center? Use base + maybe 35? "world points of the rocket" could be center. For contrail behind rocket, base? Contrail from rocket. Use center? If line from base, at high alt. Use rocket center? Trail should be behind rocket; use base? The plume/contrail from engines, so base. But visible line from base. Use world point (x, alt+padTop, 0). At reset empty. One per step call even dt=0? "one per step() call" yes push even dt 0? Probably. If step called with 0, push duplicate. Fine. Need avoid huge if dt huge? one per call. Good.
- step should update simTime by dt. If dt >? no cap inside except substeps. Could be any. n = Math.ceil(dt/0.02). If dt=1e9, n huge impossible. "any dt" but practical. Could cap substeps? Requirement fixed substep at most 0.02, so must. Any dt maybe not enormous. Use n = Math.min(Math.ceil(dt/0.02), 100000)? That violates for huge. But okay. We can use while with max? Better no cap? Could freeze. Use n = Math.ceil(dt/0.02); for loop. Fine.
- Integration with variable mass? Use current mass at substep. Thrust. Update.
- At t=0, if step dt, first substep uses t=0. Good.
- If alt clamped, state acc still computed maybe. Fine.

Need speed auto: let viewerSpeed: number|null = null. function currentSpeed() { if (viewerSpeed!==null) return viewerSpeed; return simTime < 10 ? 1 : 10; } But after reset simTime 0. If t exactly 10, 10. state speed. Buttons set viewerSpeed. reset sets null. Need UI active update. Could update overlay each frame. Buttons active class based current. Use text.

Need overlay mission data. Use innerHTML? Use textContent. Create div. Buttons. CSS. Need no external fonts. Use system font.

Need procedural textures:
1. concrete canvas: 512, base gray, noise, cracks, stains. CanvasTexture wrap repeat. Use for pad material map, roughnessMap? Could use same. colorSpace SRGB.
2. ground canvas: 1024, green scrub noise, roads. Use for local plane. Maybe draw roads as gray lines, beach. Need map repeat? If plane 60km, texture 1024, repeat 4? Roads would repeat. Better draw one map covering 60km with roads around center. Plane UV 0-1. Draw base green noise, roads: vertical/horizontal lines, maybe a road to pad. Add darker patches. Use anisotropy.
3. rocket markings canvas: 1024x512 white, flag, text. Use map. Need cylinder UV. Draw flag at x=100,y=150, text "FALCON 9" maybe rotated? Canvas text. Use black. Add "USA". Need visible. Use texture.
4. soft particle canvas: 128 radial gradient white to transparent. Use for smoke and glow. Maybe separate glow with yellow.
5. star? Points no texture.
6. ocean? Earth vertex colors. Could add local ocean plane with shader? Earth sphere enough. But near pad ocean horizon behind. At ground, Earth sphere ocean at z<-2500. Camera at z=85 looking -z; ocean starts 2.5km behind pad, horizon. Good. But local land plane extends to z=-2500 exactly. Need beach. Add beach strip plane? Could color local texture near coast. But plane geometry land from -2500 to 30000. At z=-2500 edge, Earth sphere ocean. Add a sandy strip box/plane at z=-2450 width 60000 depth 100. Use MeshStandardMaterial sand. Good.
Need roads and low buildings around. Add boxes at positions. Use simple materials. Maybe 20 buildings. Low. Add roads as dark planes? Canvas has roads but at ground scale. Add a few road strips (PlaneGeometry) y=0.2. But z-fighting. Use y=0.15. Local plane y=0.05. Roads y=0.12. Add road from pad to east. Use MeshStandardMaterial dark gray. Add low buildings boxes with white/gray. Shadows.

Need pad concrete with flame trench. Add concrete material map. Need texture repeat. BoxGeometry UV. Use map repeat maybe 4. For each box material clone? Use same. Fine.

Lightning masts: tall lattice. Build function createLatticeMast(height, width, position). Use cylinders? Many meshes. Need performance okay. Use BoxGeometry for legs and braces. Could use InstancedMesh? Simpler groups with ~50 meshes each. 3 masts + tower ~200 meshes. Fine. Use metal material. Add red/white bands? Maybe. Lightning masts around pad at radius 180, height 160. Use 3. Tower height 110. Add cables? no.

Need shadows: many meshes castShadow. Ground receive. Rocket cast. At high altitude, shadow map. Directional light shadow camera maybe 300. Rocket at alt >300 no shadow, okay. Plume light no shadows.

Need plume light flicker. PointLight at rocket base? Add to rocket group at y=-5. Intensity based throttle and flicker. But point light with distance 500. At high altitude, lights rocket? It is at base. Good. Need "flickering light from plume lights pad and rocket". Add point light to scene positioned at rocket base each frame, not child? Child works. Intensity 5000? Three physically correct lights? r155 uses physically correct by default? PointLight intensity in candela. Need high. Use 20000 maybe. With tone mapping. Set distance 400, decay 2. At ground, intensity 20000/d^2; at 50m 8. Good. Flicker. Add second light? fine.

Need flame material. MeshBasicMaterial additive with color. Tone mapping? MeshBasicMaterial toneMapped false for bright. Set toneMapped=false. Bloom threshold. Core white. Use opacity. Need update scale. Plume group child rocket. But if rocket rotates, plume rotates. Good. At altitude, scale length. Need not be affected by fog? Material fog false. Set fog false. For additive.

Need smoke particles. Use Sprite objects. 250. Each with material clone? SpriteMaterial per sprite to vary opacity. 250 materials okay. Or use Points shader. Sprites easier. Need soft texture. Create pool. Each particle {sprite, vel, life, maxLife, size, active}. On spawn set position around trench sides. At t< maybe 40 and throttle>0. Use accumulator. Spawn rate 40/s? 250 pool. At speed 30, real time, spawn 40/s. Liftoff 10s real? Actually t<10 at speed1 10s, then speed10, t 10-? smoke. Use simTime. Spawn if simTime<60 and thrust>0. Use real dt. At high speed, sim time advances fast, smoke stops quickly. Fine.
Particle update: pos += vel*dt; vel.y += buoyancy*dt; drag; size grows; opacity fades. Roll sideways: initial vel x/z outward from trench along z? Flame trench along z, smoke rolls sideways out along ±z? "roll sideways out of flame trench along ground". Trench along z, exhaust goes down then out along z. Set initial positions at z ±? Actually trench along z, openings at z ±60. Smoke emerges at z ±60, x around 0, moves outward ±z and x. Use side = random ±1; pos (random x ±8, y=2, z=side*55). vel z = side*(10-25), x random, y 2. Then rise after. Good.
Need large billowing white. Sprite scale 20-60. Use opacity 0.5. Color slightly gray. Use normal blending, depthWrite false, transparent. Render order maybe. Sprites can be fogged? SpriteMaterial fog true default? Set fog true? At high altitude no. Use fog false maybe. White.
Need reset smoke: deactivate all.

Contrail drift: Could create line positions from trail with slight drift based on age. Need store trail points only. We can compute drift offset for each point based on index and time: x += sin(t*0.1 + i)*? But line should stay. Maybe not. Could add a second line? Hmm. Requirement "contrail stays in sky and drifts slowly." We can make visual line positions = trail point + drift vector proportional to age (simTime - pointTime). But trail doesn't store time. Index approximates. Use age = (trail.length-1-i)*0.2? At speed variable. Drift x += age*0.5, z += age*0.2. This makes older points drift. But line drawn from trail points with offset. Accept. Need update each frame. Use Line2 positions. At high speed, many points. Drift subtle. Use age = (trail.length-1-i) * 0.05? If 1000 points, 50s, drift 25m. Good. x += age*0.3, z += age*0.1. But rocket x also. Fine. Need line not too jagged. Use all points. Could sample every 2? Use all.

Need update trail line only when length changed or every frame for drift. Updating LineGeometry every frame with 1000 points maybe okay. Use if length>=2. setPositions. Need dispose? LineGeometry.setPositions creates new InstancedInterleavedBuffer each call, old not disposed? Could leak. Better update only when length changes, and apply drift via material? Not. Could update every frame but memory leak. We can create geometry with max points and update attributes? Line2 uses instanced. Simpler use THREE.Line with BufferGeometry preallocated max 5000 positions, drawRange. Update positions each frame, no leak. LineBasicMaterial linewidth 1. But visible? Could use two lines? Maybe use Line2 but update only when length changes, drift not. Requirement drift maybe less important. Could update line geometry every 0.5s? Hmm.

Alternative create ribbon mesh with preallocated BufferGeometry max 5000*2 vertices, update positions each frame. Camera-facing ribbon width 2m. This gives visible contrail and drift. Use MeshBasicMaterial white transparent, side DoubleSide, depthWrite false. Build positions and indices. For each trail point, compute tangent, side vector perpendicular to tangent and view? For ribbon, use camera right? Simpler offset in x/z perpendicular to path. Since path mostly vertical, width in x. Use two vertices at point ± (width/2,0,0). But when path horizontal, okay. At high alt, line. Use width 3m. Update positions. Indices static for max. drawRange. This is more code but robust. Need trail points. Use BufferGeometry with position attribute max*2*3, index. For each point i, p = trail[i] + drift. side = (width/2,0,0) maybe. If path has x, still. Add y? Ribbon vertical plane facing camera? If camera at +x,+z, width along x may be edge-on? Camera sees x-z. Better side vector perpendicular to tangent and camera direction. Compute tangent = next-prev; viewDir = camera.position - p; side = tangent.cross(viewDir).normalize()*width/2. This makes ribbon face camera. Update each frame. Good. Use max 10000. Preallocate. Indices for quads. drawRange count = (n-1)*6. Material white, transparent 0.55, depthWrite false, side DoubleSide, fog false? At high alt no fog. Use vertexColors? no. Add opacity. Need line visible. Width 2.5m. At distance 100m, 2.5m ~1.4°, visible. Good. At ground trail maybe. Use additive? Normal white. ToneMapped false? White. Set toneMapped false maybe bright. Use opacity 0.7. This satisfies drawn from trail points. Drift offset age. Good. Need update positions each frame. Max trail points maybe >10000 if step called many. Use max 20000. If exceed, maybe stop adding? Requirement trail array all. Visual can sample. Use max 20000. Fine.

Need contrail starts at liftoff? Trail points from t=0. At ground, line on pad. Fine. White.

Need stars. Create BufferGeometry positions random on sphere radius 900000. Use PointsMaterial size 1.5, sizeAttenuation false, transparent, opacity 0, depthWrite false, fog false, color white. Maybe vertex colors for varied. Use 4000. At altitude opacity = smoothstep(70000,100000,alt) maybe. "appear above about 70 km and clearly visible above 100". Use smoothstep(60000,95000). At 70 ~0.2, at 100 1. Good. Stars should be visible above 100. Set opacity. Need renderOrder. Points at radius 900k, camera far 2e6. Sky sphere radius 1e6. Stars inside sky? If sky sphere BackSide at 1e6, stars at 900k inside, visible. Sky depthWrite false. Stars depthTest true. Fine. Stars follow camera. At ground opacity 0 but still render. Set visible false if opacity<0.01.

Need sky shader. Use ShaderMaterial with uniforms uAltitude, uSunDir. Vertex:
varying vec3 vDir;
void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }
But sphere follows camera; modelView includes camera. vDir local. Good.
Fragment:
uniform float uAltitude; uniform vec3 uSunDir;
varying vec3 vDir;
void main(){
 float h = clamp(vDir.y, -1.0, 1.0);
 vec3 zenith = vec3(0.06,0.25,0.72);
 vec3 horizon = vec3(0.66,0.79,0.90);
 float grad = pow(clamp(h,0.0,1.0),0.45);
 vec3 col = mix(horizon, zenith, grad);
 // sun
 float sd = max(dot(normalize(vDir), normalize(uSunDir)),0.0);
 col += vec3(1.0,0.82,0.55) * pow(sd, 1200.0) * 8.0;
 col += vec3(1.0,0.75,0.45) * pow(sd, 12.0) * 0.18;
 // haze near horizon
 col = mix(col, vec3(0.78,0.86,0.94), exp(-abs(h)*8.0)*0.35);
 float fade = smoothstep(12000.0, 100000.0, uAltitude);
 col = mix(col, vec3(0.0), fade);
 gl_FragColor = vec4(col,1.0);
}
Need tone mapping? ShaderMaterial toneMapped default true? ShaderMaterial toneMapped true? It may apply tone mapping only if include? Actually ShaderMaterial doesn't include tonemapping unless you add. It outputs linear? Renderer output color space conversion? For ShaderMaterial, need include colorspace? Three injects? Not automatically? ShaderMaterial fragment must include tonemapping/colorspace? I think WebGLProgram adds? For ShaderMaterial, it doesn't automatically include unless using built-in? Actually ShaderMaterial gets prefix with tone mapping? It may not. Simpler set material.toneMapped=false and colors in sRGB? But renderer outputColorSpace conversion may not apply. Hmm. For custom ShaderMaterial, you need include <tonemapping_fragment> and <colorspace_fragment> at end. Use:
gl_FragColor = vec4(col,1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
But ShaderMaterial supports includes. Need toneMapped true. Add. For sky, tone mapping may darken. Fine. Or set toneMapped=false and output sRGB-ish. But with composer, output. Use includes.

Need sun direction consistent with DirectionalLight. Let sunDir = new Vector3(0.45,0.55,-0.7).normalize(). DirectionalLight position = sunDir*500. But light from sun direction? DirectionalLight position relative target. Set light.position.copy(sunDir).multiplyScalar(500); target 0. Shadows. Sky sun at same. At Cape Canaveral, sun. Good.

Need fog color update. scene.fog = new THREE.Fog(0xbcd6e8, 1500, 25000). At altitude, update:
const fogColor = new Color(0xbcd6e8).lerp(new Color(0x000000), smoothstep(20000,100000,alt)); But at high alt, if fog color black, Earth dark. Maybe use dark blue (0.01,0.02,0.05). Use. fog.near = lerp(1500, 20000, fade); fog.far = lerp(25000, 600000, fade). At ground, haze. At high, far. Need update each frame. But fog affects sky? ShaderMaterial fog false. Stars false. Earth sphere MeshStandardMaterial fog true. At high alt, Earth color. Good.

Need Earth sphere material. MeshStandardMaterial vertexColors, roughness 1, metalness 0. Need geometry colors. SphereGeometry radius R, width 256, height 128. For each vertex local position (x,y,z). World z = z, world x=x. Top y local ~R. Determine if z < -2500 ocean. But sphere local z coordinate at top. At high alt, visible. Color:
if z < -2600: ocean color with noise based x,z. deep blue. Add lighter near coast.
else if z < -2200: beach sand.
else land green with variation. Use pseudo noise sin. Need vertex colors in linear? Color setRGB with values maybe sRGB? Three Color from hex is linearized? Color.setHex uses SRGB? In r152 Color.setHex assumes SRGB? Actually Color.setHex(hex, colorSpace=SRGBColorSpace) converts to linear working. Use new Color().setHex. For vertex colors, values linear. Fine.
Need Earth sphere position y=-R. But geometry top at y=R, world y=0. Good. Camera at y up. Sphere huge. Material side FrontSide. Receive shadows? no. At ground, local plane covers. At high, sphere. Need not cast.

Potential issue camera far 2e6 and sphere radius 6.37e6 centered -R; distance from camera to far side ~12.7e6 > far, but near top visible within 2e6? At alt 200k, horizon distance ~1.6e6, within far 2e6. Good. Sky radius 1e6. Stars 900k. Far 2.5e6 maybe. Set camera far 3e6. Near 0.1. Depth precision? near 0.1 far 3e6 ratio huge, z-fighting. Use logarithmicDepthBuffer? Could enable. But with logarithmic, custom shaders? Might complicate. Use near 0.5, far 3e6. Pad details z-fight? Use polygonOffset. Or near 1. Camera near 1, rocket close 90. Fine. far 3e6. Depth precision at 100m okay? 24-bit. At 1e6, precision poor but Earth. Use logarithmicDepthBuffer true? Three supports. Custom sky shader gl_Position? Log depth requires include? ShaderMaterial may not. Avoid. Use near 0.5. Fine.

Need renderer physically correct? In r160, useLegacyLights removed? Set renderer.useLegacyLights? Type may not exist. Avoid. Set toneMappingExposure. outputColorSpace.

Need postprocessing with composer. UnrealBloomPass resolution. On resize. Need renderer.setPixelRatio(Math.min(devicePixelRatio,2)). Composer setPixelRatio? EffectComposer has setPixelRatio. Use.

Need animation loop. Use renderer.setAnimationLoop(animate). In animate:
const dt = Math.min(clock.getDelta(), 0.1); // real
if (!rocket.paused) rocket.step(Math.min(dt,1/30)*currentSpeed())? But currentSpeed inside rocket? Expose getSpeed? We can have internal getSpeed and use. The loop should call step(min(delta,1/30)*speed). Need speed current. Use rocketApi.state().speed? That allocates. Use internal getSpeed. But requirement loop calls step(min(delta,1/30)*speed). Use const speed = getSpeed(); if (!paused) step(Math.min(dt,1/30)*speed). Note dt from clock maybe >1/30. Good. If paused, no step. But smoke/camera still update. Use simTime.
Update visuals: rocket group position, rotation. Plume. Smoke. Trail. Camera. Sky uniforms. Stars opacity. Fog. Overlay. Render composer. First frame ready.

Need if paused, rocket static but smoke maybe animate. Fine.

Need reset: simTime=0, alt=0, vel=0, x=0, vx=0, acc=compute? pitch=0, mass=m0, trail.length=0, viewerSpeed=null, update UI, reset smoke, camera initial, maybe trail mesh. paused unchanged. Need rocket group position. state speed returns 1. Need reset trail same array. Good.
Need state acc at reset compute at t=0. Use computeVerticalAccel(0,0). At t=0 pitch 0, thrust nominal, mass m0 => 2.943. Good.
Need state speed. If viewer choice null and t<10 1 else 10. If paused? still.
Need buttons set viewerSpeed. Update active. If reset clears. Keydown '1','2','3'. Prevent default? no.
Need overlay show speed and mission. Use requestAnimationFrame? update each frame. Text:
T+ 00:00.0
ALT 0.00 km
VEL 0 m/s
SPEED x1
Maybe mass? "mission data (T+ time, altitude in km, velocity)" plus speed. Good.
Need format time mm:ss.s. At >1h? no.

Need create overlay CSS. Body margin 0 overflow hidden background black. Canvas display block. Overlay position fixed top 12 left 12, color white, font monospace, background rgba, padding, border-radius, pointer-events none? Buttons need pointer events. Set overlay pointer-events none, buttons pointer-events auto. Buttons. Use small.

Need no external assets. All canvas.

Need strict TS. Need type issues:
- `window as any` okay.
- `THREE.SRGBColorSpace` exists.
- `renderer.outputColorSpace = THREE.SRGBColorSpace;`
- `renderer.toneMapping = THREE.ACESFilmicToneMapping;`
- `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`
- `new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' })`.
- `renderer.setAnimationLoop(animate);` animate signature `(time: number) => void` maybe. Use `const animate = () => {}` no args. setAnimationLoop accepts XRFrame? Type `((time: number, frame?: XRFrame) => void) | null`. A zero-arg function is assignable? In TS, function with fewer params assignable. yes.
- Clock.
- `EffectComposer` import. `RenderPass`, `UnrealBloomPass`.
- `Line2` not using.
- Sky not using.
- `CanvasTexture` colorSpace.
- `MeshStandardMaterial` map.
- `SpriteMaterial` map.
- `BufferAttribute` setUsage DynamicDrawUsage.
- `geometry.setDrawRange`.
- `geometry.index` maybe.
- `material.fog` property exists? Material has fog? For SpriteMaterial yes. MeshBasicMaterial fog. Set.
- `mesh.castShadow`.
- `DirectionalLight.shadow.camera` type OrthographicCamera? `light.shadow.camera.left` etc. Type is Camera? In Three, DirectionalLightShadow.camera is OrthographicCamera. Good.
- `light.shadow.mapSize.set`.
- `renderer.setSize`.
- `composer.setSize`.
- `bloomPass.resolution.set`? UnrealBloomPass has resolution Vector2. On resize composer handles? setSize. Fine.
- `new UnrealBloomPass(new THREE.Vector2(w,h), 0.9, 0.5, 0.85)`.
- `composer.addPass`.
- `renderer.setPixelRatio`.
- `composer.setPixelRatio`.
- `THREE.MathUtils.smoothstep`? There is MathUtils.smoothstep(x,min,max). Use own.
- `THREE.MathUtils.damp`? Use own.
- `Color.lerpColors`.
- `Vector3.lerpVectors`.

Need maybe use `THREE.CapsuleGeometry`? no.

Need build functions. Let's outline code.

Imports:
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

Constants.

Renderer setup:
const renderer = new THREE.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

Scene:
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xbcd6e8, 1500, 25000);
camera = PerspectiveCamera(55, aspect, 0.5, 3e6); position initial.
Need expose after.

Lights:
const sunDir = new THREE.Vector3(0.45,0.55,-0.7).normalize();
const sun = new THREE.DirectionalLight(0xfff2dd, 3.2); // physically? intensity 3.
sun.position.copy(sunDir).multiplyScalar(500);
sun.castShadow = true; shadow map 2048; camera left -250 etc; near 1 far 1200; bias -0.0005.
scene.add(sun); scene.add(sun.target);
const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a3a, 1.2); scene.add.
Maybe ambient? no.

Sky:
const skyGeo = new THREE.SphereGeometry(1000000, 32, 16);
const skyMat = new THREE.ShaderMaterial({... side: BackSide, depthWrite:false, depthTest:false? If depthTest false, sky renders over? Set depthTest false and renderOrder -1000, but then stars? Sky first. If depthTest false, it draws background. Stars after with depthTest true? Since sky no depth, stars visible. Rocket draws after. Good. But if sky depthTest false, it will draw over previously? Render order -1000 first. Fine. Use depthWrite:false, depthTest:false. toneMapped true? Shader includes.
});
const sky = new THREE.Mesh(skyGeo, skyMat); sky.frustumCulled=false; sky.renderOrder=-1000; scene.add(sky).
Need sky follows camera.

Stars:
const starCount=4000; positions Float32Array. Random on sphere. Use spherical: y = random*2-1; theta; r=900000; x=sqrt(1-y^2)*cos; z=...; y. But only upper? full. PointsMaterial size 1.6, sizeAttenuation false, transparent true, opacity 0, depthWrite false, fog false, color 0xffffff. Maybe vertex colors. Use Points. renderOrder=-900. frustumCulled=false. scene.add. stars.position copy camera.

Earth:
const earthGeo = new THREE.SphereGeometry(R, 256, 128);
const colors = new Float32Array(count*3); loop positions. Need local position. For each vertex:
const x=pos.getX(i), y=pos.getY(i), z=pos.getZ(i);
// world z = z, world x=x. But sphere local y. At top, z coordinate. Use z.
let c: THREE.Color;
const n = Math.sin(x*0.0007)*Math.cos(z*0.0009)+...;
if (z < -2600) { ocean } else if (z < -2200) beach else land.
But near top, x,z range small? At top vertex x=0,z=0. For triangles near top, z varies. At high alt, coastline. Good.
Set colors.
earthGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));
const earthMat = new THREE.MeshStandardMaterial({vertexColors:true, roughness:0.95, metalness:0.0});
const earth = new THREE.Mesh(earthGeo, earthMat); earth.position.y = -R; earth.receiveShadow=false; scene.add(earth).
Potential issue sphere geometry has seam and poles. Fine.
Need ocean specular? MeshStandardMaterial roughness 0.95 no. Could use vertex colors. Good.

Local ground:
createGroundTexture function. Canvas 1024. Draw base #4a5d2a? Florida scrub green. Noise random. Use imageData for noise? 1024^2 loop okay. Use fillRect random. Then roads. Need map. PlaneGeometry(60000, 32500) maybe land from z=-2500 to 30000. PlaneGeometry(width=60000,height=32500) rotated -PI/2. Default plane in XY; after rotate, height along z. Center z = (-2500+30000)/2=13750. Position (0,0.05,13750). Texture UV. Draw roads: canvas coordinates. Need map orientation. Draw vertical road at center? The pad at world (0,0). Plane center z=13750, so pad at v? Plane local y from -16250 to 16250; world z = local y? After rotate -PI/2, plane local y maps to -z? Let's not worry. Draw roads around. Add separate road meshes for clarity.
Ground material map, roughness 1. receiveShadow.
Need beach strip: PlaneGeometry(60000, 200) at z=-2450, y=0.08, material sand. But local plane ends -2500. Add.
Ocean? Earth sphere. Maybe add local ocean plane for z<-2500? Earth sphere at y=0, but local plane edge. At ground, ocean surface at y=0. Earth sphere top. Good. But sphere material vertex colors. At z<-2600 ocean. The coastline at -2600. Beach strip -2500. Fine.
Roads: create a few PlaneGeometry strips dark gray at y=0.12. E.g. road along x at z=500 width 20 length 20000; road along z at x=500. Use MeshStandardMaterial color 0x333333 roughness 1. Add. But local texture also. Add low buildings: boxes around x 300-1000 z 300-1000. Use materials. castShadow. Maybe 15. Use deterministic random.
Need ensure not on ocean. z > -2000.

Pad:
const concreteTex = createConcreteTexture(); wrap repeat.
const concreteMat = new MeshStandardMaterial({map: concreteTex, color:0xcccccc, roughness:0.9, metalness:0.0});
Pad group. Base maybe 140x2x140 at y=1. But flame trench gap. Use left/right boxes:
left = BoxGeometry(64,2,140) pos x=-38,y=1,z=0. right x=38. This leaves gap width 12 from -6 to 6. Add end caps? At z ±? The trench open along z. Add front/back? Not needed. Add trench floor dark box 12x0.2x140 at y=0.1? Actually ground. Add trench walls dark. Use box 12x2x140 at y=1 with dark material? That would fill gap. Instead floor at y=0.05, walls at x±6.5. Use dark. Add flame deflector wedge? maybe.
Pad top y=2. Rocket base y=2.
Add concrete texture repeat. For boxes, map repeat maybe 4. Use same material. Texture repeat set (4,4). For all.
Add pad markings? no.

Tower:
createLatticeTower(height, width, levels). Use group. Material metal dark gray. Function addBox(w,h,d,x,y,z). For legs at corners ±width/2. vertical boxes 0.6xheightx0.6. Horizontal braces every 10m: boxes width x0.4x0.4 at y. Diagonals: use cylinder between points? Could use BoxGeometry length and rotate. Simpler use cylinders with quaternion. Function beamBetween(a,b,thickness,mat). Use CylinderGeometry(thickness,thickness,length,6) oriented. Many. For lattice, add diagonals on each face per level. Could be many. Use 4 faces * levels. Height 110, levels 11. 4*11*2 diagonals=88 + horizontals 44 + legs 4 =136 meshes. 3 masts height 160 levels 16 => 200 each. 600 meshes. Fine maybe. But shadows. Use simple.
Function createLatticeMast(height,width,levels,mat): group. legs. for i=0..levels: y=i*height/levels; horizontal beams around. diagonals between corners at y and y+level. Use beamBetween. Add. For tower add arms.
Tower position (-25,0,0). Height 110. Add elevator shaft? box. Umbilical arms from tower to rocket at y 20,40,60: boxes length 20 along x. Use metal. Add.
Lightning masts at positions (180,0,120), (-180,0,120), (0,0,-180)? But ocean behind -z; mast in ocean? Put around pad on land: (180,0,120), (-180,0,120), (0,0,220). Height 160. Add. Maybe cables? no.
Need "tall lattice lightning-protection masts around pad". Good.

Rocket:
const rocket = new THREE.Group(); scene.add.
Materials:
bodyMat = MeshStandardMaterial({map: rocketTexture, color:0xffffff, roughness:0.55, metalness:0.05});
whiteMat = MeshStandardMaterial({color:0xf2f2f2, roughness:0.5, metalness:0.05});
darkMat = MeshStandardMaterial({color:0x1a1a1a, roughness:0.6, metalness:0.4});
nozzleMat = MeshStandardMaterial({color:0x333333, roughness:0.4, metalness:0.8});
Add engine section cylinder radius 1.85 height 5 at y=2.5 dark.
Nozzles: for i 0..8, angle. center one. ConeGeometry(0.32,2.2,12,1,true?) open? Use CylinderGeometry(0.18,0.42,2.2,12,1,true) maybe. Position y=1.1, x/z. Nozzle bottom at 0. Use dark. Add.
Body cylinder radius 1.85 height 50 at y=30 (5 to55). map. CylinderGeometry(1.85,1.85,50,32,1,false). UV. cast.
Interstage cylinder radius 1.87 height 4 at y=57 dark. Add maybe ring.
Upper cylinder radius 1.85 height 5 at y=61.5 white (59-64).
Fairing: ConeGeometry(1.85,6,32) at y=67? Cone height 6 from 64 to70, apex at 70. Cone default apex top. Position y=67. White. Maybe use LatheGeometry for ogive. Cone okay. Add.
Add raceway box thin along body. Add grid fins? small boxes near top. Add landing legs? no.
Markings texture on body. Need flag and lettering. Canvas 1024x512. Fill white. Draw flag at x=120,y=120,w=180,h=100. Draw stripes, blue canton, stars. Text "FALCON 9" at x=400,y=180 font bold 80px. "USA" maybe. Since cylinder wraps, text may appear. Add vertical? Fine. texture.wrapS = RepeatWrapping? Cylinder UV 0-1. Use Clamp. colorSpace SRGB. anisotropy.
Need body material map. The texture white background. Good.
Rocket group cast shadows. Traverse set castShadow true, receiveShadow true.
Plume group child rocket at y=0. Add core cone, outer cone, glow sprite, diamonds. Need materials. Use additive, transparent, depthWrite false, toneMapped false, fog false.
ConeGeometry(1,1,16,1,true) maybe open. Scale. Core: radius 0.8 height 1, scale (1.2, 25,1.2) position y=-12.5. Outer radius 2.5 height 1 scale (2.5,35,2.5) pos y=-17.5. But cone apex at top, base bottom. If geometry height 1 centered, apex y=0.5, base -0.5. Scale y=length, position y=-length/2. Good. Add.
Need plume length dynamic. Store base scales. Use group scale? If group scale y, x/z. But position? Set plumeGroup.scale.set(widthScale, lengthScale, widthScale). But child positions scale too. If group at y=0, core position -12.5*lengthScale. Good. Outer. Use group scale. At ground lengthScale=1, width=1. At altitude lengthScale up to 4. Width up to 2.5. Need plume grows. Update.
Core material color 0xfff6d0 opacity 0.95. Outer 0xff7a1a opacity 0.55. Add inner orange. Use blending Additive. Maybe depthTest true? Plume behind rocket? It is below, depth. Set depthWrite false. 
Glow sprite at y=-2 scale 15. Use soft glow texture yellow. SpriteMaterial additive. 
Mach diamonds: 3 small octahedrons or sprites along y -8,-16,-24. Use MeshBasicMaterial color 0xfff2b0 additive. Scale. Add to plume group. They scale with group. Good.
Plume light: PointLight(0xffa040, 0, 500, 2); position (0,-3,0); add to rocket. Update intensity.
Need maybe engine glow sprite.

Smoke:
const smokeTexture = createSoftCircleTexture();
const smokeParticles: SmokeParticle[] = [];
for i<260: material = new SpriteMaterial({map:smokeTexture, color:0xffffff, transparent:true, opacity:0, depthWrite:false, fog:true?}); sprite = new Sprite(mat); sprite.visible=false; scene.add(sprite); particle.
Need SpriteMaterial has `rotation`? no. Use.
Spawn function. Use accumulator. In updateSmoke(dt, simTime):
if simTime<70 and throttle>0: spawnAcc += dt * (simTime<15?60:30); while >1 spawn. Use max.
Particle update: if active: life-=dt; if <=0 hide. pos += vel*dt; vel.y += 1.5*dt? buoyancy; vel.multiplyScalar(1-0.4*dt); size += growth*dt; opacity = baseOpacity * (life/maxLife) maybe fade in/out. Use smooth. sprite.scale.set(size,size,1). position. 
Initial: side random ±1; x random -10..10; y=2+rand*4; z=side*(55+rand*10); vel (rand*8, 2+rand*3, side*(12+rand*15)); size 15+rand*20; maxLife 8+rand*8; baseOpacity .45. As it moves, y rises. Good.
Need smoke not spawn after reset? reset deactivates.
At high speed, dt real. Fine.

Contrail ribbon:
const MAX_TRAIL = 20000;
const trailPositions = new Float32Array(MAX_TRAIL*2*3);
const trailGeo = new THREE.BufferGeometry();
attr = new THREE.BufferAttribute(trailPositions,3); attr.setUsage(DynamicDrawUsage); setAttribute.
indices: for i<MAX_TRAIL-1: a=i*2,b=a+1,c=a+2,d=a+3; indices push a,b,c, b,d,c. Uint32Array if >65535 vertices? MAX*2=40000 <65535, Uint16 okay. Use Uint16Array. setIndex.
material MeshBasicMaterial({color:0xffffff, transparent:true, opacity:0.65, depthWrite:false, side:DoubleSide, fog:false, toneMapped:false});
mesh = new Mesh; frustumCulled=false; renderOrder=5? scene.add.
Update: n=trail.length. if n<2 hide. else for i: p = trail[i]; age = (n-1-i)*0.05; drift x = age*0.25, z=age*0.08. p2. tangent from neighbors. view = camera.position - p. side = tangent.cross(view).normalize()*1.5. If tangent zero use (1,0,0). Set two vertices. Need update attr.needsUpdate. setDrawRange(0,(n-1)*6). geometry.computeBoundingSphere? frustumCulled false. Good.
But trail points are base. At t=0 many duplicates. Fine.
Need if trail length > MAX, sample? Use n = Math.min(trail.length, MAX_TRAIL). But if > max, use last? Use step = Math.ceil(trail.length/MAX_TRAIL); iterate. Simpler cap. Not likely.
Need drift slowly. Good.

Camera update:
const cameraTarget = new Vector3(); const desiredCam = new Vector3(); let camBlend=0; const initialCam = new Vector3(55,6,85); camera.position.copy(initialCam).
function updateCamera(dt) {
 const base = new Vector3(rocketX, alt+2, 0);
 const targetBlend = alt > 105 ? 1 : 0;
 camBlend += (targetBlend - camBlend) * (1 - Math.exp(-dt*2.5));
 const chase = base.clone().add(new Vector3(55,30,70));
 const desired = initialCam.clone().lerp(chase, camBlend);
 // ensure y >= 2
 desired.y = Math.max(2, desired.y);
 camera.position.copy(desired); // direct follows
 // look target
 const look = base.clone().add(new Vector3(0,35,0));
 // maybe at high alt look slightly down? no
 camera.lookAt(look);
}
But before clear, camera fixed while rocket ascends; look target rises. At alt 100, camera fixed y6 looking at y137, angle steep. Then blend. Smooth? camBlend damp. At t when alt>105, chase y=137, camera moves. Good. At reset camBlend=0.
Need "smooth camera motion" direct chase but base moves smoothly. At speed changes, rocket jumps? step with speed. Fine. Could smooth camera position with velocity feedforward? Direct is smooth enough because physics continuous. At reset jump. Good.
Need camera within 100m: chase offset length sqrt(55^2+30^2+70^2)=94.6. During blend distance from rocket maybe >? initial to rocket at alt 100 distance ~? 160. Once clears tower, transition. Requirement once clears tower viewer travels close. During transition maybe. Fine.
Need camera near pad low looking up. initial (55,6,85), target base+35. Good.

Sky update:
sky.position.copy(camera.position);
stars.position.copy(camera.position);
skyMat.uniforms.uAltitude.value = alt;
skyMat.uniforms.uSunDir.value.copy(sunDir);
starsMat.opacity = smoothstep(60000,100000,alt); stars.visible = opacity>0.01;
fog update. Need `scene.fog` type Fog | FogExp2 | null. We know Fog. Use const fog = scene.fog as THREE.Fog.
const fade = smoothstep(20000,100000,alt); fog.color.copy(hazy).lerp(space, fade); fog.near = 1500 + fade*20000; fog.far = 25000 + fade*600000.
Need renderer clear? sky covers.

Plume update:
const throttle = getThrottle(simTime, mass?) Need function. At t<200 and thrust>0. Use current mass. `const thrust = computeThrust(simTime, mass); const throttle = thrust/(3*mass*g0)?` Actually throttle fraction relative max? For visuals use thrust>0. At end limited. Use `const burn = simTime < 200 ? 1 : 0;` and flicker. Length scale = 1 + Math.min(alt/25000, 5)*? At 100km 5. Use 1+alt/20000 capped 6. Width = 1+alt/40000 capped 3. Plume visible if burn. If after burn, hide. But rocket still has no plume. Set group.visible = burn. At t=200 exactly zero. Good. Scale. Flicker = 0.85+0.15*sin(time*40)+... Use elapsed. Need use real time. `const flick = 0.8 + 0.2*Math.sin(elapsed*37.0)+0.1*Math.sin(elapsed*91.0);` clamp. Set core material opacity. PointLight intensity = burn ? 18000*flick*(1+...) : 0. At high altitude maybe less? Keep. Light distance 600. Need light at rocket base. Since child, position. Good.
Plume group scale set (width, length, width). But if group scale, sprite scale? Sprite in group scales. Fine.
Need plume not cast shadow.

Rocket update:
rocket.position.set(x, alt+2, 0);
rocket.rotation.z = -pitch; // top tilts +x. Check: rotation z negative rotates y axis toward +x? Rotation matrix z: x' = x cos - y sin; for point (0,1), x' = -sin(theta). If theta=-pitch, x'=sin(pitch)>0. yes.
Need rocket group origin base. Good.

Overlay update every frame. Use textContent. Could update at 10Hz to reduce. But fine.
`overlayTime.textContent = 'T+ ' + formatTime(simTime);`
`overlayAlt.textContent = 'ALT ' + (alt/1000).toFixed(2) + ' km';`
`overlayVel.textContent = 'VEL ' + Math.round(Math.hypot(vel,vx)) + ' m/s';`
`overlaySpeed.textContent = 'SPEED x' + getSpeed();`
Buttons active. Update only when changed? fine.

Need speed buttons event. `setViewerSpeed(s:number)`. Buttons NodeList. Use array of HTMLButtonElement. Add click. Keydown. On reset, viewerSpeed=null; update active. Need state speed. If user chooses x1 at t>10, speed 1. If reset clears. Good.
Need overlay buttons pointer events. CSS.

Need first frame ready. In animate after composer.render:
if (!ready) { (window as any).__ready = true; ready=true; }
Need expose scene/camera/renderer before animate? Set after creation. __rocket after functions. Need __ready false initially? Not required. Set (window as any).__ready = false maybe. After first frame true. Good.

Need potential issue `window.innerWidth` in module. Fine.

Need compile strict noUnused? tsconfig may have noUnusedLocals? Not specified. We should avoid unused. But many variables used. Need ensure all imports used. `EffectComposer`, etc. Good.
Need no `any`? We use window as any. Fine.
Need `THREE.Color` etc.

Let's design functions in detail.

Utility:
function smoothstep(edge0:number, edge1:number, x:number): number {
 const t = Math.min(1, Math.max(0, (x-edge0)/(edge1-edge0)));
 return t*t*(3-2*t);
}
function clamp...
function damp(current, target, lambda, dt) { return THREE.MathUtils.lerp(current,target,1-Math.exp(-lambda*dt)); } maybe.

Canvas texture functions:
function makeCanvas(w,h): {canvas:HTMLCanvasElement, ctx:CanvasRenderingContext2D} {
 const canvas=document.createElement('canvas'); canvas.width=w; canvas.height=h;
 const ctx=canvas.getContext('2d'); if(!ctx) throw new Error('2D context unavailable'); return {canvas,ctx};
}
Strict: getContext returns CanvasRenderingContext2D | null. Throw.

createConcreteTexture:
const {canvas,ctx}=makeCanvas(512,512);
ctx.fillStyle='#9a9a96'; fillRect.
for i<20000: random gray alpha. Use fillRect 1x1.
draw cracks lines.
const tex = new THREE.CanvasTexture(canvas); tex.wrapS=tex.wrapT=THREE.RepeatWrapping; tex.repeat.set(4,4); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=8; return tex.
Need renderer capabilities? anisotropy max? set 8 okay.

createGroundTexture:
canvas 1024. Base #4f5f2f. Noise: for 30000 random small rect colors green/brown. Draw scrub patches. Roads: ctx.strokeStyle '#5a5a55'; lineWidth 8; beginPath moveTo(0,512) lineTo(1024,512); etc. But plane mapping. Add road to pad? Draw cross. Add beach? no.
Maybe use imageData for noise more efficient. Use fillRect.
Texture colorSpace SRGB, anisotropy 8.

createRocketTexture:
canvas 1024x512. Fill #f7f7f7. Add subtle vertical panel lines. Flag: x=80,y=120,w=200,h=110. Draw 13 stripes red/white. Blue canton. Stars small white. Text: ctx.fillStyle='#111'; font='bold 90px Arial'; fillText('FALCON 9', 340, 200); font 40 'USA'; maybe. Since cylinder wraps, text may be mirrored? Cylinder UV maps. Fine. Add black band? no.
Texture colorSpace SRGB. wrapS Clamp? default Clamp. anisotropy.

createSoftCircleTexture:
canvas 128. radial gradient center white alpha1 to transparent. Use ctx.createRadialGradient. Fill. CanvasTexture. colorSpace? For alpha map, NoColorSpace? Use SRGB? White. Set colorSpace SRGB. 
createGlowTexture similar with yellow.

Need maybe smoke texture soft with irregular? radial enough. Many sprites.

Earth vertex colors:
const earthGeo = new THREE.SphereGeometry(EARTH_RADIUS, 256, 128);
const pos = earthGeo.attributes.position;
const colors = new Float32Array(pos.count*3);
const c = new THREE.Color();
for i:
 const x=pos.getX(i), z=pos.getZ(i);
 const n = Math.sin(x*0.0011)*Math.cos(z*0.0013) + Math.sin((x+z)*0.0007)*0.5;
 if (z < -2600) { const deep = smoothstep(-2600,-20000,z)? Actually z more negative. Use n. c.setRGB(0.02+...,0.10+...,0.22+...); }
 else if (z < -2200) { c.setRGB(0.55,0.48,0.32); }
 else { const g=0.18+0.05*n; c.setRGB(0.10+0.03*n, g, 0.06+0.02*n); }
 colors...
earthGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));
Need Color.setRGB values in linear? It sets directly. Fine. Could use setHex then multiply. Simpler setRGB.

But sphere top at y=R. The coastline based on z. At high alt, looking down, z coordinate. Good. However the sphere is huge; local plane covers top. At high alt, the local plane 60km may appear as a square patch. Could hide local plane at altitude > maybe 30km? But then pad disappears. At high alt, local details not visible. We can fade local ground? Can't fade MeshStandardMaterial easily. Could set visible false above 50km? But then Earth sphere. At 50km, local plane 60km still visible. Fine. At 100km, 60km patch small. Good.

Need local ground plane position. PlaneGeometry(60000, 32500) rotated -PI/2. Default plane local x width, y height. After rotate -90 around X, local y maps to z? Rotation -90: y' = y cos - z sin? For point (x,y,0), after rotX(-90): y' = y*0 - 0*(-1)=0; z' = y*(-1)+0= -y. So local y positive maps z negative. Plane centered at z=13750. Local y range ±16250 maps z from 13750-16250=-2500 to 13750+16250=30000? If local y positive -> z negative. So z range -2500 to 30000. Good. Texture v orientation maybe. Fine.
Beach strip at z=-2450, plane width 60000 depth 200. Use PlaneGeometry(60000,200) rotate, position y=0.08 z=-2450. But overlaps land edge. Good.
Ocean maybe add plane? Earth sphere at y=0. At z<-2600. But local land plane ends -2500, gap -2600 to -2500 beach. Ocean starts -2600. Good. Add a large ocean plane? Earth sphere enough. But at ground, sphere ocean at y=0. It may z-fight with beach? no.

Roads:
function addRoad(x,z,w,d,rot?) Use PlaneGeometry(w,d) rotate -PI/2, position y=0.12. Material dark. Add. Road along x: w=20000,d=18 at z=600. Road along z: w=18,d=20000 at x=600. Another. Add.
Low buildings: for i<20, x = 300+rand*2000, z=300+rand*2000, but avoid pad. BoxGeometry(w,h,d), material light gray/white. y=h/2. cast/receive. Some roofs. Use deterministic pseudo random function. Need not use Math.random? okay. Use seeded for consistency. Define rand function? Use Math.random. Fine.
Need buildings around. At high speed no.

Pad details:
Concrete pad group. Add left/right. Add trench floor. Add trench walls. Add flame deflector maybe a wedge using BoxGeometry rotated. Add railings? no.
Need pad at y=0. Base boxes y=1 height2 top2. Trench floor y=0.1. Walls x±6.2 height2. Dark. Add side walls along z? BoxGeometry(0.4,2,140) at x±6.2. Good.
Add concrete texture. For left/right, map repeat. Material map repeat 4. Box UV each face. Fine.
Add pad edge lights? small emissive spheres? no.

Tower:
function createLattice(height,width,levels,mat): THREE.Group. Use `const group = new THREE.Group();`
function addBoxMesh(w,h,d,x,y,z) { const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d), mat); m.position.set; m.castShadow=true; m.receiveShadow=true; group.add(m);}
Legs: for sx of [-1,1], sz... addBox(0.7,height,0.7, sx*width/2, height/2, sz*width/2).
Levels: for i=0..levels: y=i*height/levels; add horizontal beams on four sides: addBox(width,0.35,0.35,0,y, -width/2) etc. Actually horizontal along x at z±. addBox(width,0.35,0.35,0,y,±width/2); addBox(0.35,0.35,width,±width/2,y,0).
Diagonals: for each level i<levels, y0,y1. For each face, add diagonal beam between corners. Use beamBetween. Need beamBetween uses CylinderGeometry. For face z=-w/2: from (-w/2,y0,-w/2) to (w/2,y1,-w/2); and opposite. Similar. 4 faces *2 =8 per level. levels 11 =>88. Good.
BeamBetween:
const dir = new THREE.Vector3().subVectors(b,a); const len=dir.length(); const geom = new THREE.CylinderGeometry(thickness,thickness,len,5); const mesh = new THREE.Mesh(geom,mat); mesh.position.copy(a).add(b).multiplyScalar(0.5); mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize()); cast. Add.
Need avoid new Vector3 each? fine.
Tower group position. Add elevator shaft box maybe. Add arms: for y of [20,40,60], box(18,1.2,1.2) at x=width/2+9? Tower at x=-25, rocket at 0. Tower local x? Group at -25. Arm extends +x from tower to rocket. local x = width/2 + 9 = 15? width 12, arm length 18 from x=6 to24, world -19 to -1. Good. Add at y. Material.
Lightning masts: createLattice(160,8,16,metal). Position. Add top spike cylinder. Maybe red beacon sphere emissive. Add.
Need tower next to rocket. At x=-25, width 12, right edge -19, rocket radius 1.85, gap 17. Umbilical arms length 18 reach -1. Good.

Rocket details:
Need body map. CylinderGeometry UV. Add body. `const body = new THREE.Mesh(new THREE.CylinderGeometry(1.85,1.85,50,32,1,false), bodyMat); body.position.y=30;` cast.
Interstage at y=57 height4 radius1.87 dark. Add ring torus? Use TorusGeometry(1.9,0.12,8,32) rotated x=PI/2 at y=55 and 59. dark.
Upper cylinder y=61.5 height5 radius1.85 white.
Fairing cone height6 radius1.85 at y=67. ConeGeometry(1.85,6,32). Position y=67. Apex 70. Good.
Engine section cylinder y=2.5 height5 radius1.85 dark.
Nozzles: 9. For i=0 center; for i=1..8 angle. radius ring 1.1. Cone/Cylinder. Use CylinderGeometry(0.18,0.38,2.2,12,1,true) openEnded true. Position y=1.1. x=cos*1.1, z=sin*1.1. Center. Material nozzle. Add.
Maybe nozzle bells visible. Good.
Add raceway: BoxGeometry(0.25,45,0.25) at x=1.9,y=30,z=0. white/dark.
Add grid fins near y=58: four boxes 1.5x0.1x0.8 at angles. dark.
Add flag texture. Good.
Rocket group cast shadows traverse.

Plume:
Need materials with `blending: THREE.AdditiveBlending`, `transparent:true`, `depthWrite:false`, `side:THREE.DoubleSide`, `toneMapped:false`, `fog:false`.
ConeGeometry(1,1,16,1,true). Core scale. Add.
Outer maybe two cones: orange outer, yellow inner.
`const plumeGroup = new THREE.Group(); plumeGroup.position.y = 0; rocket.add(plumeGroup);`
Core mesh position y=-12.5 scale(1.2,25,1.2). But if group scale later, base. Use geometry height 1. For core scale y=25. Outer y=38. Add.
Glow sprite: SpriteMaterial map glow, color 0xffd27a, blending Additive, depthWrite false, transparent, toneMapped false. sprite.scale.set(18,18,1); position y=-2. Add.
Diamonds: for i 0..3, Mesh(new OctahedronGeometry(0.8,0), MeshBasicMaterial({color:0xfff2b0, blending:Additive, transparent:true, opacity:0.8, depthWrite:false, toneMapped:false})); position y=-6-i*7; scale maybe. Add. They will scale with group.
Need plume group visible. Update scale. But if group scale x/z, sprite scale also. Good.
PointLight child rocket at y=-2. `const plumeLight = new THREE.PointLight(0xff9a3c, 0, 600, 2); plumeLight.position.set(0,-2,0); rocket.add(plumeLight);` Note PointLight intensity physically. At ground 20000. Good.

Smoke update uses `simTime` and `throttle`. Need compute throttle each frame. `const thrustNow = computeThrust(simTime, mass);` But mass variable updated in step. Use current mass. If paused, mass. `const burning = simTime < BURN_TIME && thrustNow > 0;`.
Spawn only if burning and simTime < 80 maybe. At t=0, before first step, no. Fine.
Need `smokeAccumulator += dt * (simTime < 15 ? 55 : 25);` while >1 and active count. Use spawnSmoke. At speed 10, simTime advances 10x, so 15s sim in 1.5s real, spawn 82 particles. Good. At t>80 no.
Particle update with real dt. If tab hidden dt huge, clamp 0.05. Use `const sdt = Math.min(dt,0.05);`.
Need sprite material opacity. `mat.opacity = p.baseOpacity * Math.min(1, p.life*2) * Math.min(1, (p.maxLife-p.life)*4);` fade in/out. At spawn life=max. Use age. Simpler `const age = p.maxLife - p.life; const fade = Math.min(1, age*3) * Math.min(1, p.life*0.8);` opacity. Good.
Size grows: p.size += p.growth*dt. Sprite scale.
Velocity: p.vel.y += 2.0*dt; p.vel.x *= (1-0.3*dt); p.vel.z *=...; p.pos.addScaledVector(p.vel,dt). At ground y maybe. If y<2 set 2.
Need smoke rolls sideways then rises. Initial y low, vy small, buoyancy. Good.
Need reset smoke: for p active false sprite.visible false. accumulator=0.

Contrail update uses camera. Need call after camera update? Use camera position. Order: update rocket, camera, then trail? Trail uses camera. Fine. Smoke. Sky. Render.
Need trail line update every frame. Use `const n = Math.min(trail.length, MAX_TRAIL);` If trail length > max, use last max? We want full. Use stride = Math.max(1, Math.ceil(trail.length / MAX_TRAIL)); iterate i=0; i<trail.length; i+=stride. But draw count variable. Simpler if > max, sample. Implement:
const pts = trail;
const count = Math.min(pts.length, MAX_TRAIL);
const stride = Math.max(1, Math.ceil(pts.length / MAX_TRAIL));
let vi=0;
for (let i=0; i<pts.length && vi<MAX_TRAIL; i+=stride) { ... vi++ }
const n=vi.
Need age based on original index? Use (pts.length-1-i)*0.05. Good.
Tangent: prev/next from sampled? Use points at i-stride and i+stride. Use pPrev, pNext. Compute. If not, use (0,1,0). view = camera.position - p. side = tangent.cross(view).normalize().multiplyScalar(1.6). If length small. Set positions.
Need update drawRange (n-1)*6. If n<2 hide. `trailMesh.visible = n>=2`.
Need geometry.attributes.position.needsUpdate = true. Type: `const posAttr = trailGeo.getAttribute('position') as THREE.BufferAttribute;` set needsUpdate.
Need `trailGeo.setDrawRange(0, Math.max(0,(n-1)*6));`
Need bounding sphere? frustumCulled false.

Potential issue trail positions y base. At t=0, rocket base y=2. Contrail starts at pad. Fine.

Sky shader includes. Need ShaderMaterial `uniforms: { uAltitude: { value: 0 }, uSunDir: { value: sunDir.clone() } }`. Vertex shader uses `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`. Since sphere follows camera, modelView includes translation. Good.
Fragment includes tonemapping/colorspace. Need `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` at end. In ShaderMaterial, these includes are resolved. Need `gl_FragColor` before. Good.
Set `depthTest: false`, `depthWrite:false`, `side:BackSide`, `fog:false`. `toneMapped: true` default? ShaderMaterial toneMapped property exists. Set true.
Potential issue sky sphere radius 1e6 and camera far 3e6. Good. But depthTest false means sky always background. Stars with depthTest true and sky no depth. Good.

Stars material `sizeAttenuation: false` size in pixels. With pixel ratio, size maybe 1.5. Good. `opacity` update. `transparent:true`, `depthWrite:false`, `depthTest:true`, `fog:false`, `blending:AdditiveBlending`. Additive stars. At ground opacity 0. visible false.

Need renderer info? no.

Need postprocessing. EffectComposer with RenderPass. UnrealBloomPass. With sky depthTest false, bloom. Need renderer autoClear? composer. Fine.
On resize:
camera.aspect = innerWidth/innerHeight; camera.updateProjectionMatrix();
renderer.setSize(innerWidth, innerHeight);
composer.setSize(innerWidth, innerHeight);
bloomPass.resolution.set(innerWidth, innerHeight)? UnrealBloomPass setSize called by composer. But maybe. Use.
Need set pixel ratio on resize? no.

Need animation loop uses `const clock = new THREE.Clock();`. In animate, `const dt = Math.min(clock.getDelta(), 0.1);` But requirement loop calls step(min(delta,1/30)*speed). We use `const simDelta = Math.min(dt, 1/30) * speed;` But if dt from clock is already min 0.1. Good. If paused no step. Use `if (!rocketApi.paused) rocketApi.step(simDelta);` But speed computed before step. If t crosses 10, speed for that frame old. Fine.
Need `elapsed += dt` for flicker. Use clock.elapsedTime? getDelta updates. Use `elapsed += dt`.
Need update visuals even first frame. `updateVisuals(dt, elapsed)`.
Need first frame ready after render. `if (!ready) { ready=true; (window as any).__ready=true; }`.

Need expose __rocket before animate. Define `const rocketApi = { reset, step, state, trail, paused:false }`. But `paused` property needs mutable. Type inferred. In animate use rocketApi.paused. Expose `(window as any).__rocket = rocketApi;`.
Need `trail` same array. `const trail: TrailPoint[] = [];` reset `trail.length=0`. Good.
Need state method returns object. `speed: getSpeed()`.
Need `acc` net vertical acceleration. At reset compute. During step after integration, acc maybe from last substep. Need update acc each substep. At end state. If dt=0, acc remains. Good.
Need compute mass at time. `function massAt(t:number)`.
Need compute pitch. `function pitchAt(t:number)`.
Need compute thrust. `function thrustAt(t:number,m:number)`.
Need compute accelerations. `function accelerations(t:number,h:number,m:number,pitch:number): {ax:number, ay:number}`.
Gravity uses h. `const g = G0 * Math.pow(EARTH_RADIUS/(EARTH_RADIUS+h),2);`
`const T = thrustAt(t,m); const ax = T*Math.sin(pitch)/m; const ay = T*Math.cos(pitch)/m - g;`
At t after burn T=0, ax=0. Good.
Integration:
function step(dt:number) {
 if (dt <= 0) { trail.push({x:rocketX,y:alt+PAD_TOP,z:0}); return; } // one per call
 const n = Math.ceil(dt / MAX_SUBSTEP);
 const h = dt / n;
 for (let i=0; i<n; i++) {
   const m = massAt(simTime);
   const pitch = pitchAt(simTime);
   const a = accelerations(simTime, alt, m, pitch);
   // semi-implicit
   vel += a.ay * h;
   vx += a.ax * h;
   alt += vel * h;
   rocketX += vx * h;
   if (alt < 0) { alt=0; if (vel<0) vel=0; }
   simTime += h;
   acc = a.ay; // net vertical at beginning? state after? 
   pitch = pitchAt(simTime)? Need state pitch current. Use pitch variable updated. But if state pitch should current. Set pitch = pitchAt(simTime) after. 
   mass = m? mass variable.
 }
 // after loop, recompute current acc? 
 const mNow = massAt(simTime); const pNow = pitchAt(simTime); const aNow = accelerations(simTime, alt, mNow, pNow); acc = aNow.ay; pitch = pNow; mass=mNow;
 trail.push({x:rocketX, y:alt+PAD_TOP, z:0});
}
Need `pitch` variable used render. Use `let pitch = 0;` update after. `mass` variable maybe. At reset.
If dt=0, push and return; state speed. Good.
Potential issue if alt clamped at 0 and vel negative, but horizontal. Fine.
If dt huge n huge. okay.
Need state acc net vertical acceleration. At t=0 before step, compute. `let acc = accelerations(0,0,massAt(0),0).ay;`.
At step end if dt>0 recompute. Good.
Need speed state. `getSpeed()` uses simTime. If viewerSpeed null and simTime <10 1 else 10. At reset simTime 0. If user chooses x1 at t=0, speed 1. After 10 still 1. Good.
Need reset `simTime=0; alt=0; vel=0; vx=0; rocketX=0; pitch=0; mass=massAt(0); acc=...; trail.length=0; viewerSpeed=null; camBlend=0; camera.position.copy(initialCam); resetSmoke(); updateTrail?` Also update rocket group. `updateVisuals(0, elapsed?)` maybe not. Set rocket position. Need trail mesh hide. `trailMesh.visible=false`.
Need `paused` not reset. Good.
Need reset clears viewer choice and UI active. `updateSpeedButtons()`.
Need if reset while paused, camera initial. Good.

Need `state()` returns `{ t: simTime, alt, vel, acc, pitch, speed: getSpeed() }`. `vel` vertical. speed magnitude. Good.

Need overlay creation. Use `const overlay = document.createElement('div'); overlay.className='hud';` CSS via style element? We can set inline styles to avoid CSS file. But many. Create style element with textContent. That's not external. Use.
HTML:
<div id="hud">
 <div class="row"><span id="time">T+ 00:00.0</span><span id="speed">x1</span></div>
 <div class="row"><span id="alt">ALT 0.00 km</span><span id="vel">VEL 0 m/s</span></div>
 <div class="buttons"><button data-speed="1">x1</button>...</div>
</div>
Need query elements. Use `document.getElementById` returns HTMLElement | null. Use non-null assertion? Strict. Could create and keep refs directly. Better create elements programmatically:
const hud = document.createElement('div'); ...
const timeEl = document.createElement('div'); ...
Append. Buttons array.
Set styles via `Object.assign(el.style, {...})`? CSSStyleDeclaration. Use `el.style.cssText = '...'`.
Need pointer events. HUD pointer-events none; buttons pointer-events auto.
Button event. `button.addEventListener('click', () => setViewerSpeed(speed));`
Keydown:
window.addEventListener('keydown', (e) => { if (e.key==='1') setViewerSpeed(1); ...});
Need prevent if target input? no inputs.
Need update active: buttons.forEach(b => b.classList.toggle('active', viewerSpeed===Number(b.dataset.speed))) but if viewerSpeed null none. If auto speed maybe highlight? Could highlight current? Requirement viewer chose. Maybe active if viewerSpeed matches. At reset none. Fine. Could also show auto. Overlay speed text.
Need setViewerSpeed updates viewerSpeed and buttons. If paused? no.
Need `reset()` calls updateSpeedButtons but function defined later? Function declarations hoisted. Use function declarations. `updateSpeedButtons` uses buttons const defined before? If reset called after init, okay. But reset function defined before buttons? We can define buttons before rocketApi? Need order. We'll create UI before rocketApi or after? Simpler create UI and buttons before defining reset? But reset uses updateSpeedButtons. Function declarations hoisted but const buttons must initialized before reset called. It won't be called until after. Fine.
Need `setViewerSpeed` function declaration uses viewerSpeed variable declared earlier. Good.

Need potential issue `window` in module. Fine.

Need build scene order. Let's write code in sections.

Detailed code:

const G0=9.81, EARTH_RADIUS=6371000, M0=550000, DRY_MASS=220000, BURN_TIME=200, MAX_SUBSTEP=0.02, PAD_TOP=2;

let simTime=0, alt=0, vel=0, vx=0, rocketX=0, pitch=0, mass=M0, acc=0;
let viewerSpeed: number | null = null;
const trail: {x:number;y:number;z:number}[] = [];

function massAt(t:number): number { if (t >= BURN_TIME) return DRY_MASS; return M0 + (DRY_MASS-M0)*(t/BURN_TIME); }
function pitchAt(t:number): number { if (t <= 10) return 0; if (t >= 150) return 0.5; const x=(t-10)/140; return 0.5*x*x*(3-2*x); }
function thrustAt(t:number,m:number): number { if (t >= BURN_TIME) return 0; const nominal=1.3*M0*G0; const limit=3*m*G0; return Math.min(nominal, limit); }
function accelerations(t:number,h:number,m:number,p:number): {ax:number; ay:number} { const g=G0*Math.pow(EARTH_RADIUS/(EARTH_RADIUS+h),2); const T=thrustAt(t,m); return { ax: T*Math.sin(p)/m, ay: T*Math.cos(p)/m - g }; }
function getSpeed(): number { if (viewerSpeed !== null) return viewerSpeed; return simTime < 10 ? 1 : 10; }
function resetSim() { ... } // uses resetSmoke defined later? function declaration hoisted. Uses camera etc. Could define after scene? Need variables. Better define reset after scene/camera/trailMesh/smoke. But rocketApi needs reset. We can define functions after all scene built. The physics functions can be before. `resetSim` after visuals. Fine.
`stepSim` after. It uses trail. Good.

Need create scene before reset? We'll structure:
1 constants, state variables, physics functions.
2 renderer/scene/camera/lights/sky/stars/earth/ground/pad/tower/rocket/plume/smoke/trail.
3 UI.
4 functions resetSim, stepSim, updateVisuals, animate.
5 rocketApi, expose.
But stepSim uses trailMesh? only trail. updateVisuals uses. Fine.
Need resetSim uses resetSmoke, trailMesh, camera. Defined later. Function declaration hoisted, variables initialized by call time. Good.
Need `resetSim` called? Not initially? We can initialize state already. Need set camera initial. After scene built, set camera. We can call resetSim at end? But resetSim clears viewer choice and smoke. Fine. But if call before rocketApi? no. Call after all. It will set camera. Good.
Need initial acc compute. At top after functions maybe `acc = accelerations(0,0,M0,0).ay;` But accelerations uses thrust. Set after functions. Could set in resetSim. Call resetSim at end. But resetSim uses trailMesh etc. Good.
Need rocket group initial position set in resetSim/updateVisuals. At end call resetSim(); updateVisuals(0,0); animate. But resetSim sets camera. Good.
Need `elapsed` variable for flicker. `let elapsed=0;`.

Need updateVisuals function uses `rocket`, `plumeGroup`, etc. Define after all. It uses `camera`, `sky`, `stars`, `fog`, `trailMesh`, `smokeParticles`, `plumeLight`, `body?`. Good.
Need updateSmoke separate. `updateSmoke(dt)`.
Need updateTrail.
Need updateCamera.
Need updateSky.
Need updateHud.

Let's write updateVisuals:
function updateVisuals(dt:number, time:number) {
  const baseY = alt + PAD_TOP;
  rocket.position.set(rocketX, baseY, 0);
  rocket.rotation.z = -pitch;
  // plume
  const burning = simTime < BURN_TIME;
  plumeGroup.visible = burning;
  if (burning) {
    const lengthScale = 1 + Math.min(alt / 18000, 5.5);
    const widthScale = 1 + Math.min(alt / 35000, 2.8);
    const flick = 0.82 + 0.12*Math.sin(time*43.0) + 0.06*Math.sin(time*97.0+1.3);
    plumeGroup.scale.set(widthScale, lengthScale, widthScale);
    // opacity? materials
    coreMat.opacity = 0.85 + 0.15*flick;
    outerMat.opacity = 0.45 + 0.15*flick;
    plumeLight.intensity = 16000 * flick * (1 + Math.min(alt/50000,1));
  } else { plumeLight.intensity=0; }
  // camera
  updateCamera(dt);
  // sky
  sky.position.copy(camera.position);
  stars.position.copy(camera.position);
  skyMat.uniforms.uAltitude.value = alt;
  const starOpacity = smoothstep(60000, 100000, alt);
  starsMat.opacity = starOpacity;
  stars.visible = starOpacity > 0.01;
  const fogFade = smoothstep(20000, 100000, alt);
  fog.color.copy(HAZE_COLOR).lerp(SPACE_COLOR, fogFade);
  fog.near = 1500 + fogFade*20000;
  fog.far = 25000 + fogFade*600000;
  // smoke
  updateSmoke(dt);
  // trail
  updateTrail();
  // hud
  updateHud();
}
Need `coreMat`, `outerMat` variables accessible. Define const. `plumeLight`.
Need `starsMat` type PointsMaterial. `stars` Points.
Need `fog` const. `HAZE_COLOR`, `SPACE_COLOR` const Colors. `fog.color.copy(HAZE_COLOR).lerp(SPACE_COLOR, fogFade);` Color.lerp modifies. Good.
Need `skyMat.uniforms.uAltitude.value` type any. fine.
Need `plumeGroup.scale` with group. Good.
Need if not burning, plumeGroup.visible false. At t=200 exactly. Good.
Need `plumeLight` child rocket. When rocket rotates, light rotates but point. fine.
Need flicker light pad. At liftoff intensity high. Good.

UpdateCamera:
const initialCam = new THREE.Vector3(55, 6, 85);
const chaseOffset = new THREE.Vector3(55, 30, 70);
let camBlend = 0;
const camTarget = new THREE.Vector3();
function updateCamera(dt:number) {
 const targetBlend = alt > 105 ? 1 : 0;
 camBlend += (targetBlend - camBlend) * (1 - Math.exp(-dt*2.2));
 const base = new THREE.Vector3(rocketX, alt+PAD_TOP, 0);
 const chasePos = base.clone().add(chaseOffset);
 const desired = initialCam.clone().lerp(chasePos, camBlend);
 desired.y = Math.max(2, desired.y);
 camera.position.copy(desired);
 const look = base.clone().add(new THREE.Vector3(0, 35, 0));
 camera.lookAt(look);
}
Need avoid allocations? fine. Could use temp. Not issue.
At alt>105, camBlend approaches 1. At speed 30, alt jumps; camBlend damp with real dt. Good.
Need "once rocket clears tower viewer travels with it". At alt 105, tower 110? Use >115 maybe. Tower height 110. Use 115. But rocket base clears tower when alt >110. Use 112. Let's set 115. Camera initial. At alt 115, chase. Good.
Need camera within 100m after. offset length 94.6. Good.
Need camera not below ground. y max 2. At initial y6. Good.

UpdateTrail:
Need `const trailPosAttr = trailGeo.getAttribute('position') as THREE.BufferAttribute;` Could define outside. Use.
Implementation:
function updateTrail() {
 const pts = trail;
 if (pts.length < 2) { trailMesh.visible=false; return; }
 const stride = Math.max(1, Math.ceil(pts.length / MAX_TRAIL));
 let vi=0;
 const arr = trailPositions;
 for (let i=0; i<pts.length && vi<MAX_TRAIL; i+=stride) {
   const p = pts[i];
   const age = (pts.length - 1 - i) * 0.06;
   const px = p.x + age*0.35;
   const py = p.y;
   const pz = p.z + age*0.12;
   // tangent
   const iPrev = Math.max(0, i-stride);
   const iNext = Math.min(pts.length-1, i+stride);
   const a = pts[iPrev], b = pts[iNext];
   const tx = b.x-a.x, ty=b.y-a.y, tz=b.z-a.z;
   const vx = camera.position.x-px, vy=camera.position.y-py, vz=camera.position.z-pz;
   let sx = ty*vz - tz*vy;
   let sy = tz*vx - tx*vz;
   let sz = tx*vy - ty*vx;
   const sl = Math.hypot(sx,sy,sz) || 1;
   const w = 1.6 / sl;
   sx*=w; sy*=w; sz*=w;
   const idx = vi*6;
   arr[idx] = px - sx; arr[idx+1]=py - sy; arr[idx+2]=pz - sz;
   arr[idx+3] = px + sx; arr[idx+4]=py + sy; arr[idx+5]=pz + sz;
   vi++;
 }
 const attr = trailGeo.getAttribute('position') as THREE.BufferAttribute;
 attr.needsUpdate = true;
 trailGeo.setDrawRange(0, Math.max(0, (vi-1)*6));
 trailMesh.visible = vi >= 2;
}
Need if tangent zero, cross zero, sl=1, width 0? If sl=0, w=1.6, sx=0 => no width. Could fallback. If sl<0.001 set sx=1.6. Add:
if (sl < 0.0001) { sx=1.6; sy=0; sz=0; } else ...
Need `Math.hypot` returns. Good.
Need drift age maybe huge. Fine.
Need trail positions array length MAX*2*3. vi max MAX. idx max (MAX-1)*6+5 = MAX*6-1? Wait each point 2 vertices =6 floats. MAX points => MAX*6 floats. Array length MAX*2*3 = MAX*6. Good.
Indices count (MAX-1)*6. Good.
Need `trailGeo.setDrawRange` count. Good.

UpdateSmoke:
const smokeParticles: SmokeParticle[] = [];
interface SmokeParticle { sprite: THREE.Sprite; mat: THREE.SpriteMaterial; vel: THREE.Vector3; life:number; maxLife:number; size:number; growth:number; baseOpacity:number; active:boolean; }
Need create after texture. `for (let i=0;i<SMOKE_COUNT;i++){ const mat=new THREE.SpriteMaterial({...}); const sprite=new THREE.Sprite(mat); sprite.visible=false; scene.add(sprite); smokeParticles.push({sprite,mat,vel:new THREE.Vector3(),life:0,maxLife:1,size:1,growth:1,baseOpacity:0.5,active:false});}`
Need spawn:
let smokeAccumulator=0;
function spawnSmoke() {
 const p = smokeParticles.find(p=>!p.active); if(!p) return;
 const side = Math.random()<0.5?-1:1;
 p.active=true; p.sprite.visible=true;
 p.sprite.position.set((Math.random()-0.5)*18, 2+Math.random()*4, side*(55+Math.random()*15));
 p.vel.set((Math.random()-0.5)*10, 1.5+Math.random()*3, side*(10+Math.random()*18));
 p.maxLife=7+Math.random()*9; p.life=p.maxLife;
 p.size=12+Math.random()*22; p.growth=4+Math.random()*8;
 p.baseOpacity=0.35+Math.random()*0.25;
 p.mat.opacity=0; p.sprite.scale.set(p.size,p.size,1);
}
Need update:
function updateSmoke(dt:number) {
 const sdt = Math.min(dt,0.05);
 const burning = simTime < BURN_TIME;
 if (burning && simTime < 80) {
   const rate = simTime < 15 ? 55 : 25;
   smokeAccumulator += sdt * rate;
   let guard=0;
   while (smokeAccumulator >= 1 && guard<20) { spawnSmoke(); smokeAccumulator-=1; guard++; }
 } else { smokeAccumulator=0; }
 for (const p of smokeParticles) {
   if (!p.active) continue;
   p.life -= sdt;
   if (p.life <= 0) { p.active=false; p.sprite.visible=false; continue; }
   p.vel.y += 2.2*sdt;
   p.vel.x *= (1 - 0.35*sdt);
   p.vel.z *= (1 - 0.35*sdt);
   p.sprite.position.addScaledVector(p.vel, sdt);
   if (p.sprite.position.y < 2) p.sprite.position.y = 2;
   p.size += p.growth*sdt;
   p.sprite.scale.set(p.size,p.size,1);
   const age = p.maxLife - p.life;
   const fadeIn = Math.min(1, age*3.0);
   const fadeOut = Math.min(1, p.life*0.9);
   p.mat.opacity = p.baseOpacity * fadeIn * fadeOut;
 }
}
Need resetSmoke:
function resetSmoke(){ smokeAccumulator=0; for p active=false visible=false; }
Need `smokeAccumulator` declared before reset. Good.

Need plume materials update. Define `const coreMat = new THREE.MeshBasicMaterial(...)` etc. Use in update.

Need `plumeGroup` scale. If group scale, point light not child of plume. fine.

Need Earth/ground. Let's write helper `makeCanvasTexture`.

Potential issue `CanvasRenderingContext2D` font uses Arial external? System font, not network. Fine.

Need `renderer.domElement` style. CSS body. Set canvas display block.

Need overlay CSS. Use style element:
const style = document.createElement('style');
style.textContent = `
html,body{margin:0;height:100%;overflow:hidden;background:#000;}
canvas{display:block;}
#hud{position:fixed;left:12px;top:12px;padding:10px 12px;background:rgba(0,0,0,0.45);color:#fff;font:12px/1.4 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;border:1px solid rgba(255,255,255,0.18);border-radius:8px;pointer-events:none;user-select:none;text-shadow:0 1px 2px #000;}
#hud .row{display:flex;justify-content:space-between;gap:18px;}
#hud .buttons{display:flex;gap:6px;margin-top:8px;pointer-events:auto;}
#hud button{pointer-events:auto;background:rgba(255,255,255,0.12);color:#fff;border:1px solid rgba(255,255,255,0.25);border-radius:5px;padding:3px 8px;font:inherit;cursor:pointer;}
#hud button.active{background:rgba(255,190,80,0.85);color:#111;border-color:#ffd27a;}
`;
document.head.appendChild(style);
Need `document.head` exists. Good.

Create HUD:
const hud=document.createElement('div'); hud.id='hud';
const row1=...; timeEl, speedEl.
Use helper `el(tag, text)`.
Could write:
const timeEl=document.createElement('span'); timeEl.textContent='T+ 00:00.0';
...
Need append. Buttons.
`const speedButtons: HTMLButtonElement[] = [];`
for (const s of [1,10,30]) { const b=document.createElement('button'); b.textContent='x'+s; b.dataset.speed=String(s); b.addEventListener('click',()=>setViewerSpeed(s)); ...}
Need `setViewerSpeed` function declaration later. It uses viewerSpeed. Good.
`updateSpeedButtons` function declaration later. It uses speedButtons. Good.
Need keydown after. `window.addEventListener('keydown', (e: KeyboardEvent) => { if (e.key==='1') setViewerSpeed(1); else if ... });`
Need prevent default? no.

Need `updateHud`:
function updateHud() {
 const speed = getSpeed();
 timeEl.textContent = 'T+ ' + formatTime(simTime);
 altEl.textContent = 'ALT ' + (alt/1000).toFixed(2) + ' km';
 velEl.textContent = 'VEL ' + Math.round(Math.hypot(vel,vx)) + ' m/s';
 speedEl.textContent = 'x' + speed;
 // active buttons maybe only when changed
 for (const b of speedButtons) b.classList.toggle('active', viewerSpeed !== null && Number(b.dataset.speed) === viewerSpeed);
}
Calling classList every frame okay. Could update only. Fine.
Need formatTime:
function formatTime(t:number): string { const m=Math.floor(t/60); const s=t-m*60; return String(m).padStart(2,'0')+':'+s.toFixed(1).padStart(4,'0'); }
At t=0 => 00:00.0. s.toFixed(1)="0.0" padStart(4,'0') => "00.0". Good. At 9.9 => "09.9". At 10 => "10.0". Good.
Need overlay mission data T+ time, altitude km, velocity. Good.

Need resetSim:
function resetSim() {
 simTime=0; alt=0; vel=0; vx=0; rocketX=0; pitch=0; mass=M0; acc=accelerations(0,0,M0,0).ay;
 trail.length=0;
 viewerSpeed=null;
 camBlend=0;
 camera.position.copy(initialCam);
 resetSmoke();
 trailMesh.visible=false;
 updateSpeedButtons();
 updateHud();
 // set rocket
 rocket.position.set(0,PAD_TOP,0); rocket.rotation.z=0;
 plumeGroup.visible=true; plumeGroup.scale.set(1,1,1); plumeLight.intensity=0;
}
Need `initialCam` defined before reset? We'll define camera and initialCam before. Good.
Need `trailMesh` defined before. Good.
Need `plumeGroup` etc. Good.
Need `updateSpeedButtons` function declaration. Good.
Need `resetSim` called after all. It sets plume visible true but updateVisuals will set based burning. At t=0 burning true. Good.
Need `camBlend` variable declared before. Good.
Need `rocket` group. Good.

Need stepSim:
function stepSim(dt:number) {
 if (dt <= 0) { trail.push({x:rocketX,y:alt+PAD_TOP,z:0}); return; }
 const n = Math.ceil(dt / MAX_SUBSTEP);
 const h = dt / n;
 for (let i=0; i<n; i++) {
   const m = massAt(simTime);
   const p = pitchAt(simTime);
   const a = accelerations(simTime, alt, m, p);
   vel += a.ay * h;
   vx += a.ax * h;
   alt += vel * h;
   rocketX += vx * h;
   if (alt < 0) { alt=0; if (vel<0) vel=0; }
   simTime += h;
 }
 mass = massAt(simTime);
 pitch = pitchAt(simTime);
 acc = accelerations(simTime, alt, mass, pitch).ay;
 trail.push({x:rocketX,y:alt+PAD_TOP,z:0});
}
Need if dt huge n maybe. Fine.
Potential issue at t=0 and dt small, mass constant. Good.
Need "rocket cannot go below pad" yes.
Need trail one per step call. yes.
Need state speed. yes.
Need if dt=0 push. yes.

Need `getSpeed` uses simTime. After step crosses 10, state speed 10. Render loop next frame. Good.
Need reset clears viewer choice. yes.

Need animate:
let ready=false;
let elapsed=0;
const clock = new THREE.Clock();
function animate() {
 const dt = Math.min(clock.getDelta(), 0.1);
 elapsed += dt;
 const speed = getSpeed();
 if (!rocketApi.paused) {
   rocketApi.step(Math.min(dt, 1/30) * speed);
 }
 updateVisuals(dt, elapsed);
 composer.render();
 if (!ready) { ready=true; (window as any).__ready=true; }
}
Need `rocketApi` defined before animate? animate function uses rocketApi const declared later? If animate called after rocketApi initialized, okay. But function declaration hoisted, const rocketApi in TDZ until initialized. setAnimationLoop called after. Fine.
Need `composer.render()` with delta? no.
Need `renderer.setAnimationLoop(animate);`.
Need first frame. Good.

Need resize:
function onResize() { const w=window.innerWidth; const h=window.innerHeight; camera.aspect=w/h; camera.updateProjectionMatrix(); renderer.setSize(w,h); composer.setSize(w,h); bloomPass.resolution.set(w,h); }
window.addEventListener('resize', onResize);
Need `bloomPass.resolution` maybe Vector2. set. Good.

Need expose:
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__rocket = rocketApi;
(window as any).__ready = false; // before animate? Set after? Requirement after first frame true. Set false initially.
Need if set false after? Put before animate. Good.
Need `rocketApi` object:
const rocketApi = {
  reset: resetSim,
  step: stepSim,
  state: () => ({ t: simTime, alt, vel, acc, pitch, speed: getSpeed() }),
  trail,
  paused: false,
};
Type of paused boolean. In animate `rocketApi.paused`. Good.
Need expose after. `window as any`.
Need maybe `state().speed` current. Good.

Need order: We need `rocketApi` before animate call. We'll define near end. But updateVisuals uses `rocketApi`? no. animate uses. Fine.

Need check strict compile issues:
- `const posAttr = earthGeo.getAttribute('position') as THREE.BufferAttribute;` getAttribute returns BufferAttribute | InterleavedBufferAttribute. Cast okay.
- `earthGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));`
- `const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });`
- `new THREE.SphereGeometry(EARTH_RADIUS, 256, 128)` okay.
- `const c = new THREE.Color(); c.setRGB(...)`.
- `Math.random`.
- `ctx.createRadialGradient`.
- `const tex = new THREE.CanvasTexture(canvas); tex.colorSpace = THREE.SRGBColorSpace;`
- `tex.anisotropy = 8;` okay.
- `renderer.capabilities.getMaxAnisotropy()` maybe. Use 8.
- `THREE.DynamicDrawUsage`.
- `new THREE.BufferAttribute(trailPositions, 3).setUsage(THREE.DynamicDrawUsage);` setUsage returns this. Good.
- `trailGeo.setIndex(indices);` indices Uint16Array. Good.
- `trailGeo.setAttribute('position', trailPosAttr);`
- `trailMesh = new THREE.Mesh(trailGeo, trailMat);`
- `trailMesh.frustumCulled = false;`
- `trailMesh.renderOrder = 4;`
- `scene.add(trailMesh);`
- `trailMesh.visible=false`.
- `trailGeo.getAttribute('position')` returns BufferAttribute | Interleaved. Cast.
- `attr.needsUpdate = true;` property exists.
- `trailGeo.setDrawRange`.
- `trailMesh.visible`.
- `smokeParticles.find` returns SmokeParticle | undefined. Good.
- `p.sprite.material` maybe Material | Material[]. We store mat.
- `p.sprite.scale.set`.
- `p.mat.opacity`.
- `p.sprite.position.addScaledVector`.
- `p.vel.multiplyScalar` no.
- `THREE.SpriteMaterial` `fog` property? Material has fog? SpriteMaterial has fog boolean. yes.
- `new THREE.SpriteMaterial({ map: smokeTexture, color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, fog: true })`; `fog` accepted? SpriteMaterialParameters extends MaterialParameters includes fog? I think yes. If not, TS error. To be safe omit fog. Default true. Fine.
- `MeshBasicMaterial` `fog` property accepted. yes.
- `ShaderMaterial` `fog:false` accepted? ShaderMaterialParameters has fog? yes.
- `toneMapped` in ShaderMaterialParameters? MaterialParameters has toneMapped? I think yes. If not, can set after. Use `const skyMat = new THREE.ShaderMaterial({...}); skyMat.toneMapped = true;` But property exists. Fine.
- `depthTest` in ShaderMaterialParameters? MaterialParameters has depthTest. yes.
- `side: THREE.BackSide`.
- `uniforms` values.
- `skyMat.uniforms.uAltitude.value` any.
- `starsMat.opacity`.
- `stars.visible`.
- `fog.color.copy`.
- `scene.fog` type `Fog | FogExp2 | null`; we set const fog = new THREE.Fog; scene.fog = fog. Use fog variable.
- `const HAZE_COLOR = new THREE.Color(0xbcd6e8); const SPACE_COLOR = new THREE.Color(0x000000);` At high alt fog color black. Maybe use 0x01030a. Fine.
- `fog.near` etc.
- `sun.shadow.camera.left` etc. Type OrthographicCamera. Good.
- `sun.shadow.mapSize.set(2048,2048);`
- `sun.shadow.bias = -0.0005;`
- `sun.shadow.normalBias = 0.02;` property exists.
- `renderer.shadowMap.enabled`.
- `renderer.setAnimationLoop(animate);` animate no args. Good.
- `composer.setPixelRatio` exists? EffectComposer has setPixelRatio. yes.
- `bloomPass.resolution.set(w,h);` resolution is Vector2. yes.
- `new UnrealBloomPass(new THREE.Vector2(w,h), 0.85, 0.45, 0.82);`
- `composer.addPass(renderPass); composer.addPass(bloomPass);`
- `renderer.outputColorSpace`.
- `THREE.SRGBColorSpace`.
- `THREE.ACESFilmicToneMapping`.
- `THREE.PCFSoftShadowMap`.
- `new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' })`; powerPreference type. okay.
- `document.body.appendChild`.
- `window.innerWidth`.
- `window.addEventListener`.
- `KeyboardEvent`.
- `e.key`.
- `button.dataset.speed` string | undefined. Number(undefined) => NaN. We set. Use `Number(b.dataset.speed)`.
- `classList.toggle`.
- `padStart`.
- `Math.hypot`.
- `THREE.MathUtils` maybe not.
- `new THREE.Vector3().subVectors`.
- `mesh.quaternion.setFromUnitVectors`.
- `dir.normalize()` modifies. Good.
- `beamBetween` uses `new THREE.CylinderGeometry(thickness, thickness, len, 5);` If len 0? no.
- `group.add`.
- `m.castShadow`.
- `m.receiveShadow`.
- `BoxGeometry` etc.
- `TorusGeometry`.
- `OctahedronGeometry`.
- `ConeGeometry`.
- `CylinderGeometry`.
- `PlaneGeometry`.
- `MeshStandardMaterial`.
- `MeshBasicMaterial`.
- `PointLight`.
- `HemisphereLight`.
- `DirectionalLight`.
- `Color`.
- `Fog`.
- `PerspectiveCamera`.
- `Scene`.
- `Group`.
- `Mesh`.
- `Sprite`.
- `Points`.
- `PointsMaterial`.
- `BufferGeometry`.
- `Float32Array`.
- `Uint16Array`.
- `CanvasTexture`.
- `RepeatWrapping`.
- `ClampToEdgeWrapping` default.
- `AdditiveBlending`.
- `DoubleSide`.
- `BackSide`.
- `FrontSide`.
- `SRGBColorSpace`.

Need potential issue with `renderer.setAnimationLoop` and `composer.render` with `EffectComposer` and `renderer.outputColorSpace`. Fine.

Need no external assets. Good.

Need visual quality. Let's think scene composition.

Initial camera (55,6,85) looking at rocket center y=37. Rocket at origin. Tower at x=-25. Ocean behind z=-. Camera sees rocket, tower left, ocean horizon. Pad. Good. Sun from (0.45,0.55,-0.7) means sun behind ocean? Direction from origin to sun has z negative, so sun in front (toward ocean) and up. Camera looking -z, sun visible in sky. Nice. Shadows toward camera. Good.

Sky shader sun disc. At ground, sun maybe visible. Good.

Earth sphere top at y=0. Local ground plane y=0.05. Ocean sphere at y=0. Beach. At horizon, Earth curvature? At ground, horizon distance 4.5km? Actually eye 6m horizon 8.7km. Ocean starts 2.6km, so horizon maybe Earth sphere at 8km. But local plane extends to z=30000, x ±30000; land plane covers horizon in most directions except ocean behind. For ocean, Earth sphere visible. But local land plane is flat and extends 30km, so horizon in land directions at plane edge 30km, not curved. At high alt, Earth sphere. At ground, ocean horizon maybe sphere at 8km but local beach/land? The ocean starts at z=-2600, Earth sphere ocean extends. Camera sees ocean to horizon. Good. But local land plane ends at z=-2500, so ocean visible. In other directions land plane edge at 30km, could see edge against sky? At ground, plane 30km, horizon 8km, so plane extends beyond horizon, no edge. Good. At altitude 100km, plane edge visible but small. Fine.

Need aerial perspective. Fog near 1500 far 25000. At ocean horizon 8km, fog factor (8000-1500)/(23500)=0.28, hazy. Good. Distant land 30km fully fog. Sky horizon pale. Good.

Need low buildings. Add around. Good.

Need pad flame trench. Smoke from z±55. Camera at z85, sees smoke rolling toward camera? side +z toward camera. Good.

Need rocket plume. At t=0, engine nozzles at y=2, plume extends down to y=-23, below pad? The plume would go into trench. Since rocket base at pad top 2, plume length 25 extends below ground. But flame trench. Visually plume may clip through pad. Need plume should be hidden by pad? It is additive depthTest true, pad writes depth, so below pad hidden except trench gap. Good. At liftoff, plume in trench. As rocket rises, plume visible. At t=0, rocket on pad, plume inside trench. Good.
But plume group child rocket at base y=0, core extends down. At t=0, base y=2, plume to -23. Pad top y=2, trench gap. Additive depthTest true, pad occludes. Good. Smoke.
At t>0, rocket rises, plume visible. Good.

Need rocket engine section bottom at y=0, nozzles bottom at 0. Base at pad top. Good.

Need tower height 110. Rocket 70. Tower taller. Lightning masts 160. Good.

Need camera after clear at alt 115. Chase offset. At alt 115, camera y=147, target y=152. Looking slightly up. Ocean horizon. Good. At high alt, camera y=alt+32. Rocket center alt+37. Slight up. Horizon below. Good.

Need stars. Sky sphere follows camera. Stars follow. At alt 100km, sky black, stars opacity 1. Earth below. Good. But sky sphere radius 1e6, stars 900k. At alt 100km, camera inside. Good.

Need "curve of Earth" visible. Earth sphere radius. At 100km, horizon. Camera looks at rocket center slightly up; Earth limb lower. With FOV 55, horizon depression ~10°, target up ~3°? Camera y=alt+32, target alt+37, distance 94 => 3°. Horizon 10° down, total 13° below center, within 27.5. Earth visible lower half. Good. At 200km, depression 14°, total 17°, visible. Good.
Need space black. Sky fade at 100. Good.

Need plume grows. At alt 100km lengthScale 1+5.5=6.5, length 25*6.5=162m. Rocket 70. Plume long. Width 1+2.8=3.8, outer radius 2.5*3.8=9.5. Good. Camera 94m, plume may extend below frame. Fine.

Need contrail. At high speed, trail points. White ribbon. At 100km, visible against black. Good. Drift.

Need smoke. At liftoff. Good.

Need maybe add ground fog? no.

Need use `renderer.setAnimationLoop` not request. Good.

Need `window.__ready` after first frame. Good.

Need one code block only. Final answer code.

Let's write code carefully.

Potential TS issue: `const smokeTexture = createSoftCircleTexture();` returns THREE.CanvasTexture. Good.
Potential `CanvasRenderingContext2D` `roundRect` not use.
Potential `ctx.filter` no.
Potential `ctx.ellipse` okay.

Let's craft texture functions.

createConcreteTexture:
```
function createConcreteTexture(): THREE.CanvasTexture {
 const { canvas, ctx } = makeCanvas(512,512);
 ctx.fillStyle = '#9a9a96'; ctx.fillRect(0,0,512,512);
 for (let i=0;i<18000;i++){ const v=Math.floor(120+Math.random()*80); ctx.fillStyle=`rgba(${v},${v},${v-4},${0.08+Math.random()*0.12})`; const s=Math.random()*2+0.5; ctx.fillRect(Math.random()*512,Math.random()*512,s,s); }
 ctx.strokeStyle='rgba(50,50,48,0.25)'; ctx.lineWidth=1;
 for (let i=0;i<18;i++){ ctx.beginPath(); let x=Math.random()*512,y=Math.random()*512; ctx.moveTo(x,y); for(let j=0;j<5;j++){x+= (Math.random()-0.5)*40; y+=(Math.random()-0.5)*40; ctx.lineTo(x,y);} ctx.stroke(); }
 const tex = new THREE.CanvasTexture(canvas); tex.wrapS=tex.wrapT=THREE.RepeatWrapping; tex.repeat.set(4,4); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=8; return tex;
}
```
Need template literal rgba with v-4 maybe. fine.

createGroundTexture:
```
const {canvas,ctx}=makeCanvas(1024,1024);
ctx.fillStyle='#4b5d2c'; fillRect;
for i<26000: const g=...; fillStyle=`rgba(${...})`; fillRect random 2x2.
// scrub patches
for i<300: ctx.fillStyle=`rgba(${...},0.25)`; ctx.beginPath(); ctx.ellipse(...); fill.
// roads
ctx.strokeStyle='#5b5b55'; ctx.lineWidth=10; ctx.beginPath(); ctx.moveTo(0,512); ctx.lineTo(1024,512); ctx.stroke(); ...
ctx.strokeStyle='rgba(230,230,220,0.25)'; lineWidth=1; dashed? no.
const tex...
```
Need plane map. Good.

createRocketTexture:
```
ctx.fillStyle='#f7f7f7'; fillRect;
// panel lines
ctx.strokeStyle='rgba(0,0,0,0.08)'; lineWidth=2; for x...
// flag
const fx=80, fy=120, fw=210, fh=115;
for i 0..12: fillStyle i%2? '#b22234':'#ffffff'; fillRect(fx, fy+i*fh/13, fw, fh/13+1);
ctx.fillStyle='#3c3b6e'; fillRect(fx,fy,fw*0.42,fh*7/13);
// stars
ctx.fillStyle='#fff'; for ... small circles.
// text
ctx.fillStyle='#111'; ctx.font='bold 92px Arial, sans-serif'; ctx.fillText('FALCON 9', 340, 210);
ctx.font='bold 42px Arial'; ctx.fillText('USA', 350, 270);
// maybe vertical "SPACEX"? no.
```
Need text not mirrored? fine.
Texture wrapS Clamp? default. `tex.anisotropy=8`.
Need colorSpace.

createSoftCircleTexture:
```
const {canvas,ctx}=makeCanvas(128,128);
const g=ctx.createRadialGradient(64,64,0,64,64,64);
g.addColorStop(0,'rgba(255,255,255,1)');
g.addColorStop(0.25,'rgba(255,255,255,0.85)');
g.addColorStop(0.6,'rgba(255,255,255,0.25)');
g.addColorStop(1,'rgba(255,255,255,0)');
ctx.fillStyle=g; ctx.fillRect(0,0,128,128);
const tex=new THREE.CanvasTexture(canvas); tex.colorSpace=THREE.SRGBColorSpace; return tex;
```
createGlowTexture similar with yellow center. Could use same soft circle with color. Use one texture for glow and smoke. SpriteMaterial color tints. Good. Use smokeTexture for glow too. Fine. No need separate.

Need makeCanvas:
```
function makeCanvas(w:number,h:number): {canvas:HTMLCanvasElement; ctx:CanvasRenderingContext2D} {
 const canvas=document.createElement('canvas'); canvas.width=w; canvas.height=h;
 const ctx=canvas.getContext('2d');
 if (!ctx) throw new Error('Canvas 2D not available');
 return {canvas,ctx};
}
```

Need createLattice:
```
function createLattice(height:number,width:number,levels:number,mat:THREE.Material): THREE.Group {
 const group=new THREE.Group();
 const addBox=(w:number,h:number,d:number,x:number,y:number,z:number)=>{ const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat); m.position.set(x,y,z); m.castShadow=true; m.receiveShadow=true; group.add(m); };
 const half=width/2;
 for (const sx of [-1,1]) for (const sz of [-1,1]) addBox(0.7,height,0.7,sx*half,height/2,sz*half);
 for (let i=0;i<=levels;i++){ const y=(i/levels)*height; addBox(width,0.35,0.35,0,y,-half); addBox(width,0.35,0.35,0,y,half); addBox(0.35,0.35,width,-half,y,0); addBox(0.35,0.35,width,half,y,0); }
 for (let i=0;i<levels;i++){ const y0=(i/levels)*height; const y1=((i+1)/levels)*height;
   // face z=-half
   beam(group, new THREE.Vector3(-half,y0,-half), new THREE.Vector3(half,y1,-half), 0.18, mat);
   beam(group, new THREE.Vector3(half,y0,-half), new THREE.Vector3(-half,y1,-half), 0.18, mat);
   // z=+half
   ...
   // x=-half
   beam(... z)
   // x=+half
 }
 return group;
}
```
Need beam function:
```
function beam(group:THREE.Group, a:THREE.Vector3,b:THREE.Vector3,thickness:number,mat:THREE.Material): void {
 const dir=new THREE.Vector3().subVectors(b,a); const len=dir.length(); if(len<0.001) return;
 const mesh=new THREE.Mesh(new THREE.CylinderGeometry(thickness,thickness,len,5),mat);
 mesh.position.copy(a).add(b).multiplyScalar(0.5);
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());
 mesh.castShadow=true; mesh.receiveShadow=true; group.add(mesh);
}
```
Need `mat` type THREE.Material. Mesh constructor accepts Material | Material[]. good.
Potential many geometries. Fine.

Need tower arms:
```
const tower = createLattice(110,12,11,metalMat); tower.position.set(-25,0,0); scene.add(tower);
for (const y of [20,40,60]) { const arm=new THREE.Mesh(new THREE.BoxGeometry(18,1.2,1.2), metalMat); arm.position.set(-25+6+9, y, 0); ...}
```
Wait tower group local. Arm world x = -25 + 6 + 9 = -10? Length 18 from x=-19 to -1, center -10. Good. Add to scene. Use metal. Add small umbilical box at end.
Lightning masts:
```
const mastPositions = [new THREE.Vector3(180,0,120), new THREE.Vector3(-180,0,120), new THREE.Vector3(0,0,220)];
for pos: const mast=createLattice(160,8,16,metalMat); mast.position.copy(pos); scene.add(mast); const spike=... cylinder radius .2 height 10 at y=165; ...
```
Need masts around pad. Good.
Maybe add red beacon sphere at top. `MeshBasicMaterial({color:0xff2222})`. Add.

Need pad:
```
const padGroup = new THREE.Group(); scene.add(padGroup);
const left = new THREE.Mesh(new THREE.BoxGeometry(64,2,140), concreteMat); left.position.set(-38,1,0); ...
const right...
const trenchFloor = new THREE.Mesh(new THREE.BoxGeometry(12,0.2,140), darkMat); trenchFloor.position.set(0,0.1,0); ...
const wallL = new THREE.Mesh(new THREE.BoxGeometry(0.5,2,140), darkMat); wallL.position.set(-6.25,1,0); ...
```
Need darkMat maybe metal? Use `new MeshStandardMaterial({color:0x1a1a1a, roughness:0.9})`.
Add flame deflector: BoxGeometry(10,1,20) rotated? maybe.
Add pad lights? no.
Need concrete material map repeat. If same material used for left/right, texture repeat 4. Fine.
Need receiveShadow/castShadow. Set traverse.

Need ground:
```
const groundTex=createGroundTexture();
const groundMat=new THREE.MeshStandardMaterial({map:groundTex, roughness:1, metalness:0});
const ground=new THREE.Mesh(new THREE.PlaneGeometry(60000,32500), groundMat);
ground.rotation.x=-Math.PI/2; ground.position.set(0,0.05,13750); ground.receiveShadow=true; scene.add(ground);
```
Need plane UV. Good.
Beach:
```
const beachMat=new THREE.MeshStandardMaterial({color:0xc9b98a, roughness:1});
const beach=new THREE.Mesh(new THREE.PlaneGeometry(60000,220), beachMat); beach.rotation.x=-Math.PI/2; beach.position.set(0,0.08,-2450); beach.receiveShadow=true; scene.add(beach);
```
Roads:
```
const roadMat=new THREE.MeshStandardMaterial({color:0x3b3b3b, roughness:0.95});
function addRoad(w:number,d:number,x:number,z:number){ const m=new THREE.Mesh(new THREE.PlaneGeometry(w,d), roadMat); m.rotation.x=-Math.PI/2; m.position.set(x,0.12,z); m.receiveShadow=true; scene.add(m); }
addRoad(24000,18,0,600); addRoad(18,24000,600,0); addRoad(12000,14,-1500,1800);
```
Need roads around. Good.
Buildings:
```
const buildingMats=[...];
for (let i=0;i<24;i++){ const w=20+Math.random()*60; const d=20+Math.random()*60; const h=6+Math.random()*18; const x=(Math.random()-0.5)*5000; const z=500+Math.random()*5000; if (Math.abs(x)<150 && Math.abs(z)<150) continue; const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d), buildingMats[i%...]); b.position.set(x,h/2,z); b.castShadow=true; b.receiveShadow=true; scene.add(b); }
```
Need avoid pad. z positive. Good. Low buildings. Some near. Add roads. Fine.
Need not use `continue` in for? okay.

Need Earth sphere before ground? Render order by depth. Fine.
Need Earth material vertex colors. At ground, local plane covers. At horizon ocean. Good.

Need stars positions. Use `for i<4000`: 
```
const u=Math.random()*2-1; const theta=Math.random()*Math.PI*2; const r=900000; const s=Math.sqrt(1-u*u); positions[i*3]=r*s*Math.cos(theta); positions[i*3+1]=r*u; positions[i*3+2]=r*s*Math.sin(theta);
```
PointsMaterial size 1.6. With sizeAttenuation false, size in pixels. At high DPI maybe. Good.
Need stars visible above 70. opacity smoothstep(60000,100000). At 70 ~0.16? smoothstep t=(10000/40000)=0.25 =>0.156. Faint. At 100 1. Good. "appear above about 70" yes. Could use 65000-95000. At 70 0.2. Fine. Use 65000,100000. At 100 1. Good.

Need sky shader altitude fade. At 70, smoothstep(12000,100000,70000): t=0.659, smooth=0.72, sky mostly black. Stars visible. At 100 black. Good. Maybe too dark at 70 but okay. "from blue at ground to black at 100km". Good.

Need sun. DirectionalLight intensity 3.0. Hemisphere 1.0. Tone mapping. Might be bright. Use sun 2.5, hemi 0.8. ACES. Good.
Need `renderer.toneMappingExposure=1.1`.
Need plume bright. Bloom.

Need shadows. Directional shadow camera left/right ±250, top/bottom ±250, near 1 far 1200. Light position sunDir*500. Target 0. Shadow covers pad. Rocket at alt >250 no shadow. Fine. At liftoff. Good.
Need `sun.target.position.set(0,0,0); scene.add(sun.target);`.
Need maybe update sun target to rocket? no.

Need `scene.add(new THREE.AmbientLight?)` no.

Need create rocket. Use `bodyMat` with map. Need texture on cylinder. The flag may appear. Good.
Need rocket group `const rocket = new THREE.Group(); scene.add(rocket);`.
Need `rocket.traverse((obj)=>{ if ((obj as THREE.Mesh).isMesh) { obj.castShadow=true; obj.receiveShadow=true; } });` Type: `obj` Object3D. Use `if (obj instanceof THREE.Mesh)`. Good.
Need plume meshes should not cast shadow. If traverse after adding plume, would set cast. Add plume after traverse or set cast false. Do traverse before plume. Good.
Need engine nozzles. Use `const nozzleGeo = new THREE.CylinderGeometry(0.18,0.38,2.2,12,1,true);` shared. For each mesh. Good.
Need body. `CylinderGeometry(1.85,1.85,50,32,1,false)`.
Need interstage. `CylinderGeometry(1.87,1.87,4,32)`.
Need upper. `CylinderGeometry(1.85,1.85,5,32)`.
Need fairing. `ConeGeometry(1.85,6,32)`. Cone apex at +3, base -3. Position y=67 => base64 apex70. Good.
Need engine section. `CylinderGeometry(1.85,1.85,5,32)` pos 2.5.
Need raceway. Box.
Need grid fins. Four boxes at y=58, radius 2.0. Use angle. `new BoxGeometry(1.6,0.12,0.9)` position x=cos*2.0,z=sin*2.0, rotation.y=-angle? Fine.
Need maybe landing legs? no.

Need plume:
```
const plumeGroup = new THREE.Group(); rocket.add(plumeGroup);
const coreMat = new THREE.MeshBasicMaterial({color:0xfff6d0, transparent:true, opacity:0.95, blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide, toneMapped:false, fog:false});
const outerMat = ...
const core = new THREE.Mesh(new THREE.ConeGeometry(1,1,16,1,true), coreMat); core.scale.set(1.2,25,1.2); core.position.y=-12.5; plumeGroup.add(core);
const outer = new THREE.Mesh(new THREE.ConeGeometry(1,1,16,1,true), outerMat); outer.scale.set(2.6,38,2.6); outer.position.y=-19; plumeGroup.add(outer);
```
Wait ConeGeometry radius 1 height 1, apex at y=0.5, base -0.5. Scale y=25, position y=-12.5 => apex at 0, base -25. Good. Outer y=-19 => apex 0, base -38. Good. Core inside. Add inner? Outer orange. Core white. Maybe add middle yellow cone scale 1.8,30. Use `midMat` color 0xffc24d. Add. Need variables for opacity? Use coreMat/outerMat. Mid maybe. Could add.
Glow sprite:
```
const glowMat = new THREE.SpriteMaterial({map:smokeTexture, color:0xffd27a, transparent:true, opacity:0.9, blending:THREE.AdditiveBlending, depthWrite:false, toneMapped:false});
const glow = new THREE.Sprite(glowMat); glow.scale.set(18,18,1); glow.position.y=-2; plumeGroup.add(glow);
```
Need smokeTexture defined before rocket? We create smokeTexture before rocket or after. Need for glow. Create smokeTexture early after renderer? We can create before rocket. Good.
Diamonds:
```
for (let i=0;i<4;i++){ const d=new THREE.Mesh(new THREE.OctahedronGeometry(0.7,0), new THREE.MeshBasicMaterial({...})); d.position.y=-6-i*7; d.scale.set(1,1.8,1); plumeGroup.add(d); }
```
Need material per? same. Fine.
Plume light:
```
const plumeLight = new THREE.PointLight(0xff9a3c, 0, 600, 2); plumeLight.position.set(0,-2,0); rocket.add(plumeLight);
```
Need if plumeGroup visible false, light intensity 0. Good.

Need smoke texture created before rocket. We'll create after renderer maybe. `const softTexture = createSoftCircleTexture();` Use for smoke and glow. Good.

Need `smokeParticles` after rocket? no.

Need `trailMesh` after trail array. Good.

Need `sky` etc.

Need `HAZE_COLOR`, `SPACE_COLOR`.

Need `fog` const.

Need `camera` initial. `const initialCam = new THREE.Vector3(55,6,85); camera.position.copy(initialCam);`.

Need `camBlend` variable. Define before updateCamera. `let camBlend=0;`.

Need `elapsed` variable. `let elapsed=0;`.

Need `ready` variable. `let ready=false;`.

Need `rocketApi` const. But resetSim uses `rocketApi`? no. animate uses. Define before animate. Good.

Need order of function declarations and const. Function declarations hoisted. Const variables must be initialized before functions called. At end call resetSim. Good.

Potential issue `resetSim` uses `updateSpeedButtons` which uses `speedButtons` const. Initialized before resetSim call. Good.
Potential issue `updateHud` uses `timeEl` etc. Initialized before. Good.
Potential issue `resetSim` uses `trailMesh`. Initialized. Good.
Potential issue `resetSim` uses `plumeGroup`, `plumeLight`. Initialized. Good.
Potential issue `resetSim` uses `camera`, `initialCam`. Initialized. Good.
Potential issue `resetSim` uses `resetSmoke` which uses `smokeParticles`, `smokeAccumulator`. Initialized. Good.
Need call resetSim after all consts including rocketApi? It doesn't use rocketApi. Could call before rocketApi. But animate uses rocketApi. Fine. Call after UI and before animate. Good.
Need `updateVisuals(0,0)` after reset? It uses `rocketApi`? no. It uses `smokeTexture` etc. Could call. But animate first frame will. At reset, rocket position set. Fine.
Need `composer.render` first frame. Good.

Need `window.__ready` false before. Set after expose maybe. `(window as any).__ready = false;` Then animate sets true. Good.

Need `renderer.setAnimationLoop(animate);` after.

Let's consider physics realism. No drag. At 200s, altitude maybe. Need sky. Let's approximate to ensure reaches 100km. Use rough integration. At t=0 T/m=12.75, g=9.81 =>2.94. At t=50 mass=467.5, T/m=15.0, pitch smoothstep(40/140=.286)=0.5*0.198=0.099, cos .995 =>14.9-9.8=5.1. At t=100 mass=385, T/m=18.2, pitch smoothstep(90/140=.643)=0.5*0.717=0.358, cos .937 =>17.1-9.7=7.4. At t=150 mass=302.5, T/m=23.2, pitch .5 cos .878 =>20.4-9.5=10.9. Average vertical accel maybe 7 over 150 => v=1050, alt ~80km. At 200, mass 220, T limited 6.47e6/m=29.4, pitch .5 =>25.8-9.3=16.5. v maybe 1800, alt 200km. Good. At 100km around 160s. Good.
Horizontal velocity significant. Rocket x maybe. Camera follows. Trail.

Need pitch never decreases. At t>150 .5. Good.
Need "after 10 s it starts to grow, reaching about 0.5 rad at 150 s". Our smoothstep starts derivative 0 at 10 and 150. Good.
Need "limited to 3*m*g0 (throttle)" yes.
Need "zero after burn" yes.
Need "mass falls linearly" yes.
Need "fixed substep at most 0.02" yes.
Need "rocket cannot go below pad" yes.
Need "trail one per step call" yes.
Need "paused when true render loop does not call step" yes.
Need "speed 1 for t<10 then 10 unless viewer chose" yes.
Need "reset clears viewer choice" yes.
Need "state speed returns current" yes.
Need "render loop calls step(min(delta,1/30)*speed)" yes.
Need "overlay speed and mission data" yes.

Need maybe `state().acc` net vertical acceleration. At t=0 after reset compute. Good.
Need `state().speed` current. Good.

Potential issue `resetSim` sets `viewerSpeed=null` but `getSpeed` returns 1. Good.
Need `paused` property maybe reset should not change. Good.

Need no external assets. Canvas textures. Good.

Need "atmospheric scattering in sky (e.g. Sky addon or own shader)" own shader. Good.
Need "aerial perspective" fog. Good.
Need "bloom for flame" UnrealBloom. Good.
Need "procedural textures concrete ground vegetation" yes.
Need "shadows from sun" yes.
Need "physically based materials" MeshStandard. Good.
Need "rocket white body visible interstage darker band engine nozzles nose fairing markings flag lettering canvas" yes.
Need "pad concrete flame trench lattice tower lightning masts" yes.
Need "Florida coast flat land green scrub Atlantic Ocean horizon behind pad roads low buildings" yes.
Need "liftoff blinding white-yellow core fading orange Mach diamonds flickering light steam smoke roll sideways then rise" yes.
Need "ascent plume grows longer/wider air thins contrail stays drifts" yes.
Need "camera low near pad looking up; once clears tower travels close within 100m; smooth" yes.
Need "sky blue to black 100km stars above 70 clearly above 100" yes.
Need "trail visible white contrail from trail points" yes.

Need maybe stars not visible because sky depthTest false and stars depthTest true but sky no depth. Stars render after sky with renderOrder -900. Rocket renderOrder default 0. Stars depthTest true, depth buffer initially cleared. Sky depthWrite false. Stars write? depthWrite false. Rocket draws over stars because depth test? Stars drawn before rocket, rocket draws over. Good. Stars behind rocket. Good.
Need Earth sphere renderOrder default 0. It writes depth. Stars drawn before Earth? Stars renderOrder -900, Earth 0. Stars drawn first, then Earth draws over where Earth. Good. Sky -1000. Good.
Need trail renderOrder 4, smoke sprites default 0? Sprites transparent sorted. Trail renderOrder 4 draws after. Fine. Plume additive default 0, transparent. It may render before/after. Fine.
Need smoke sprites transparent. They may render over rocket? DepthTest true default. Good.
Need plume depthTest true. Good.

Potential issue sky sphere with depthTest false and renderOrder -1000, but `depthWrite:false`. It will draw over clear. Good.
Need stars at radius 900k, camera far 3e6. Good.
Need sky sphere radius 1e6, camera far 3e6. Good.

Need `scene.fog` affects Earth and ground. Sky shader fog false. Stars fog false. Trail fog false. Plume fog false. Smoke SpriteMaterial fog default true; at high alt no smoke. Fine.

Need `MeshStandardMaterial` with vertexColors on Earth. `vertexColors: true`. Good.
Need `earthGeo` colors. At top, local z. But sphere geometry local y. The coastline at z<-2600. At top, z coordinate. Good. At high alt, Earth's visible area. Fine.

Potential issue Earth sphere radius 6.371e6 with camera near 0.5 far 3e6. At ground, near top. At altitude 200km, distance to horizon ~1.6e6. Far 3e6. Good. Sky sphere radius 1e6, but Earth extends beyond sky sphere? Sky sphere centered camera radius 1e6, Earth surface at distance up to 1.6e6 at 200km. Sky sphere is inside Earth? Wait sky sphere radius 1e6 centered at camera. At alt 200km, Earth surface below at 200km, within 1e6. Horizon distance 1.6e6 > sky radius. The sky sphere is a background sphere radius 1e6; Earth geometry at distances >1e6 would be outside sky sphere but still rendered because sky depthTest false and drawn first. It will draw over sky. Fine. But sky sphere radius 1e6 may intersect Earth? It's just background. Stars radius 900k. Earth horizon 1.6e6 beyond stars. Stars drawn before Earth, Earth over. Fine. Sky drawn first. Good.
At alt 200km, camera far 3e6. Earth visible. Good.
At alt 1000km? not. Burn 200s maybe 200km. Fine.

Need camera near 0.5 far 3e6. Depth precision at Earth. Fine.

Need `renderer.setPixelRatio` and composer. On resize, renderer.setSize and composer.setSize. Need composer pixel ratio maybe. `composer.setPixelRatio(Math.min(window.devicePixelRatio,2));` after creation. On resize not needed. Good.

Need `UnrealBloomPass` with tone mapping. EffectComposer render target type HalfFloat? default. Fine.

Need maybe `renderer.toneMapping` with ShaderMaterial includes. Good.

Need `skyMat` fragment includes `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`. In ShaderMaterial, `gl_FragColor` then includes. The includes may reference `toneMappingExposure` uniform? WebGLProgram adds. Fine.
Need if ShaderMaterial `toneMapped` true. Default true. Good.

Need `skyMat.uniforms.uSunDir.value.copy(sunDir);` in update? We set once. SunDir constant. No need. But can.
Need `skyMat.uniforms.uAltitude.value = alt;`.

Need `starsMat.opacity` with transparent. Good.

Need `fog.color.copy(HAZE_COLOR).lerp(SPACE_COLOR, fogFade);` `SPACE_COLOR` maybe 0x01030a. At high alt fog dark. Good.

Need `updateHud` every frame. `speedButtons` classList. Good.

Need `formatTime` at t large. Good.

Need `onResize` uses `bloomPass.resolution.set(w,h);` But UnrealBloomPass resolution is Vector2. Good.

Need `window.addEventListener('resize', onResize);` no cleanup. fine.

Need `document.body.appendChild(renderer.domElement);` before HUD. HUD appended after. Canvas behind? HUD fixed. Good.
Need CSS canvas display block. Body margin. Good.

Need maybe set `renderer.domElement.style.position='fixed'; inset=0;` CSS canvas display block enough. Body no margin. Good.

Need `scene.background`? Sky covers. Set `scene.background = new THREE.Color(0x000000);` maybe. Sky. Fine.

Need `camera.lookAt` initial before first render? resetSim sets position but not lookAt. updateVisuals first frame calls updateCamera and lookAt. Good.
Need `resetSim` sets camera position but not lookAt. Fine.

Need `plumeGroup.visible` at reset true. updateVisuals sets burning true. Good.

Need `plumeLight.intensity` at reset 0. updateVisuals sets. Good.

Need `trailMesh.visible=false` at reset. updateTrail hides if <2. Good.

Need `smokeAccumulator` declared before resetSmoke. Good.

Need `updateSmoke` uses `simTime` and `BURN_TIME`. Good.

Need `updateSmoke` spawn at t<80. At t=0 first frame, burning true, spawn. Good.

Need `updateVisuals` order: updateSmoke before updateTrail? Doesn't matter. Camera before trail. Sky before. HUD. Good.
Need `updateVisuals` uses `time` for flicker. Good.

Need `elapsed` increments real. At speed 30, flicker real. Good.

Need `animate` uses `clock.getDelta()` first call maybe 0. Good. `Math.min(dt,1/30)*speed`. If speed 30, sim step 1s per frame at 30fps? min(0.033,0.033)*30=1s. Good. At 60fps, 0.0167*30=0.5s. Flight 200s in ~6.7s real. Good.
At t<10 speed1, 10s real. Then speed10. Good.

Need maybe speed auto at t<10 but if viewer chooses x30 at t=0, speed30, liftoff fast. Good.

Need "three buttons set x1,x10,x30". yes.

Need "reset clears viewer's choice". yes.

Need "trail emptied keep same array object". `trail.length=0`. yes.

Need "one per step call" even if paused? step not called. External step. yes.

Need "state speed returns current value". yes.

Need "paused boolean". object property. yes.

Need "window.__rocket = {...}" exposed. yes.

Need "window.__scene etc". yes.

Need "__ready after first frame". yes.

Potential issue `rocketApi` object's `paused` property inferred boolean, but if we later assign? no. Exposed. User can set. animate reads. Good.

Need maybe `resetSim` should not reset paused. yes.

Need `stepSim` uses `acc` after. If dt=0 returns before updating acc. Fine.

Need `state().alt` in meters. yes.
Need `state().vel` vertical. yes.
Need `state().acc` net vertical. yes.
Need `state().pitch`. yes.
Need `state().speed` magnitude. yes.

Need maybe `speed` variable in state is time scale, not m/s. yes.

Need no unused variables. Check:
- `PAD_TOP` used.
- `MAX_SUBSTEP` used.
- `M0`, `DRY_MASS`, `BURN_TIME`, `G0`, `EARTH_RADIUS`.
- `softTexture` used smoke and glow.
- `smokeTexture` maybe name. Use.
- `midMat` if add. Need use.
- `outerMat`, `coreMat`.
- `glowMat`.
- `plumeLight`.
- `trailPosAttr`? If define outside and use. Could avoid.
- `trailPositions`.
- `trailGeo`, `trailMesh`, `trailMat`.
- `MAX_TRAIL`.
- `smokeParticles`, `smokeAccumulator`.
- `initialCam`, `chaseOffset`, `camBlend`.
- `fog`, `HAZE_COLOR`, `SPACE_COLOR`.
- `skyMat`, `sky`, `starsMat`, `stars`.
- `sun`, `sunDir`, `hemi`.
- `earth`, `earthMat`, `earthGeo`.
- `ground`, `groundMat`, etc.
- `padGroup`, `tower`, `masts`.
- `rocket`, `plumeGroup`.
- `composer`, `bloomPass`, `renderPass`.
- `clock`, `elapsed`, `ready`.
- `hud`, `timeEl`, `altEl`, `velEl`, `speedEl`, `speedButtons`.
- `viewerSpeed`.
- `rocketApi`.
All used.

Need maybe `renderer` exposed. yes.

Need `makeCanvas` returns ctx. used.
Need `beam` function. used.
Need `createLattice`. used.
Need `createConcreteTexture`, `createGroundTexture`, `createRocketTexture`, `createSoftCircleTexture`. used.
Need `formatTime`, `smoothstep`. used.
Need `setViewerSpeed`, `updateSpeedButtons`, `updateHud`. used.
Need `resetSmoke`, `spawnSmoke`, `updateSmoke`. used.
Need `updateTrail`, `updateCamera`, `updateVisuals`, `animate`. used.
Need `onResize`. used.

Potential TS issue `const mat = new THREE.MeshStandardMaterial({ map: concreteTex, color: 0xcccccc, roughness: 0.9, metalness: 0.0 });` color accepts number. yes.
Potential `new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1.0, metalness: 0.0 })`.
Potential `new THREE.MeshStandardMaterial({ color: 0xc9b98a, roughness: 1.0 })`.
Potential `new THREE.MeshStandardMaterial({ color: 0x3b3b3b, roughness: 0.95 })`.
Potential `new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.9, metalness: 0.2 })`.
Potential `new THREE.MeshStandardMaterial({ color: 0x8a8f96, roughness: 0.6, metalness: 0.6 })`.
Potential `new THREE.MeshStandardMaterial({ color: 0xf2f2f2, roughness: 0.5, metalness: 0.05 })`.
Potential `new THREE.MeshStandardMaterial({ map: rocketTex, color: 0xffffff, roughness: 0.55, metalness: 0.05 })`.
Potential `new THREE.MeshStandardMaterial({ color: 0x1b1b1b, roughness: 0.55, metalness: 0.45 })`.
Potential `new THREE.MeshStandardMaterial({ color: 0x3a3a3a, roughness: 0.4, metalness: 0.8 })`.

Need `rocket.traverse` before plume. Good.

Need `bodyMat` map. The cylinder side UV. Good.

Need flag texture. The canvas texture may be upside down? CanvasTexture flipY true default. Cylinder UV v. Fine.

Need `ctx.fillText` with font. Good.

Need `ctx.ellipse` supported. yes.

Need `ctx.createRadialGradient`. yes.

Need `tex.anisotropy = 8;` okay.

Need `renderer.capabilities.getMaxAnisotropy()` maybe not. 8 fine.

Need `new THREE.SphereGeometry(1000000, 32, 16)` sky. Good.
Need `sky.frustumCulled=false`. Good.
Need `sky.renderOrder=-1000`.
Need `scene.add(sky)`.

Need `stars` Points. `stars.frustumCulled=false`. `stars.renderOrder=-900`. `scene.add(stars)`.
Need `starsMat` size 1.6. At high DPI maybe small. Use 2.0. Good.
Need `starsMat.opacity=0`. `stars.visible=false` initially? update. Set false.

Need `earth` sphere. `earth.receiveShadow=false`. `earth.castShadow=false`.
Need `earthMat` vertexColors. Good.

Need `ground` receive. Good.
Need `beach` receive. Good.
Need roads receive. Good.
Need buildings cast/receive. Good.

Need `padGroup` maybe add. Set cast/receive. Use helper `prepMesh`. Could just set each. For boxes. Use function `shadowify(obj: THREE.Object3D)`? 
```
function enableShadows(obj: THREE.Object3D): void { obj.traverse((o)=>{ if (o instanceof THREE.Mesh){ o.castShadow=true; o.receiveShadow=true; } }); }
```
Use for pad, tower, rocket. Good. But for tower beams already. Fine.
Need `enableShadows` function. Use.
Potential type `o instanceof THREE.Mesh` works. Good.

Need `createLattice` uses `mat: THREE.Material`. `new THREE.Mesh(..., mat)` okay.
Need `beam` uses `mat`. Good.

Need `tower` arms added to scene, not group. Use `enableShadows`.
Need `mast` group. Add. `enableShadows`.
Need red beacon material. Add.

Need `padGroup` left/right. Add. `enableShadows(padGroup)`.
Need `trenchFloor` dark. `enableShadows` would cast. fine.

Need `rocket` traverse before plume. `enableShadows(rocket)`. But this sets receiveShadow on all. Good. Then add plume. Plume meshes not shadow. Good.
Need `plumeLight` no shadow.

Need `smoke` sprites. `depthWrite:false`. Good.

Need `trailMesh` material `toneMapped:false`? MeshBasicMaterial has toneMapped. Set false for white. Good. `fog:false`. Good.

Need `trailGeo` index. `const indices = new Uint16Array((MAX_TRAIL-1)*6);` fill. `trailGeo.setIndex(new THREE.BufferAttribute(indices,1));` Or `setIndex(indices)` accepts BufferAttribute | number[]. Uint16Array? Three `setIndex(index: BufferAttribute | number[] | null)`. It may not accept Uint16Array directly? In recent three, setIndex accepts BufferAttribute | number[]. Use `new THREE.BufferAttribute(indices,1)`. Good.
Need `trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions,3).setUsage(THREE.DynamicDrawUsage));`
Need `trailGeo.setDrawRange(0,0);`.
Need `trailMesh.frustumCulled=false`.

Need `updateTrail` `const attr = trailGeo.getAttribute('position') as THREE.BufferAttribute;` each frame. Could store `const trailPosAttr = ...` outside. Use outside to avoid. Define `const trailPosAttr = new THREE.BufferAttribute(...);` then set. In update use. Good.
Need `trailPosAttr.needsUpdate = true;`.

Need `trailPositions` length. Good.

Need `smokeTexture` used for glow. `const softTexture = createSoftCircleTexture();` before rocket. Good.

Need `smokeParticles` create after `softTexture`. Good.

Need `smokeAccumulator` declared before update. `let smokeAccumulator=0;`.

Need `resetSmoke` function uses `smokeParticles` and `smokeAccumulator`. Good.

Need `updateSmoke` uses `smokeAccumulator`. Good.

Need `spawnSmoke` uses `smokeParticles`. Good.

Need `updateVisuals` calls `updateSmoke(dt)` even if paused. Good.

Need `resetSim` calls `resetSmoke`. Good.

Need `resetSim` sets `plumeGroup.visible = true` maybe. update. Good.

Need `resetSim` sets `rocket.position`. Good.

Need `resetSim` sets `camera.position.copy(initialCam)`. Good.

Need `resetSim` sets `camBlend=0`. Good.

Need `resetSim` sets `trailMesh.visible=false`. Good.

Need `resetSim` calls `updateSpeedButtons`; `updateHud`. Good.

Need `updateSpeedButtons`:
```
function updateSpeedButtons(): void {
 for (const b of speedButtons) {
   const active = viewerSpeed !== null && Number(b.dataset.speed) === viewerSpeed;
   b.classList.toggle('active', active);
 }
}
```
Need `setViewerSpeed`:
```
function setViewerSpeed(s:number): void { viewerSpeed=s; updateSpeedButtons(); updateHud(); }
```
Function declaration uses updateHud defined later. Hoisted. Good.

Need `updateHud` uses `viewerSpeed`. Good.

Need `resetSim` sets viewerSpeed null. Good.

Need `stepSim` if dt<=0 push. If dt is NaN? no.

Need `mass` variable used in updateVisuals? We use simTime. `mass` state? Not exposed. But used? We set mass in step and reset. In updateVisuals, we don't use mass. Could remove mass variable? But state? Not. We need mass for? `thrustAt` uses massAt. In step uses local m. `mass` variable only set but not read except maybe not. To avoid unused, use in updateVisuals? Could use `mass` for throttle? Or remove. But state doesn't include mass. We can remove `mass` variable. But reset sets. Not needed. However maybe use for plume? `const burning = simTime < BURN_TIME;` no. Remove mass variable to avoid noUnused. But tsconfig may not noUnused. Still. Let's remove `mass` variable. In step no global mass. `acc` used. `pitch` used. `massAt` used. Good.
Need `acc` initial. Good.
Need `vel`, `vx`, `rocketX`, `alt`, `simTime`, `pitch`, `acc`, `viewerSpeed`.
Need `mass` not.

Need `resetSim` no mass.
Need `stepSim` no mass global.
Good.

Need `updateVisuals` uses `simTime` for burning. Good.

Need `state` returns. Good.

Potential issue `acc` at reset computed with `accelerations(0,0,M0,0).ay`. Good.

Need `getSpeed` uses simTime. Good.

Need `formatTime` uses `t`. Good.

Need `smoothstep` used sky/fog/stars. Good.

Need `clamp` maybe not. Avoid.

Need `damp` not.

Need `beam` uses `dir.normalize()` after length. Good.

Need `createLattice` uses `beam` with new Vector3 each. Fine.

Need `enableShadows` function. Good.

Need `makeCanvas` uses `document`. Good.

Need `renderer` created before textures? Textures don't need renderer. Fine.

Need `document.body` exists. Script at end? The code executes after body? In browser module, body exists. Good.

Need `window.innerWidth`. Good.

Need `composer` after scene? Can create after renderer before scene. Fine.
Need `RenderPass(scene,camera)`.
Need `UnrealBloomPass`.
Need `composer.setPixelRatio`.
Need `composer.setSize`.

Need `renderer.setAnimationLoop` after all.

Need `window.__ready` false before first. Good.

Let's consider shadow map with huge scene. Directional light shadow camera ±250. At rocket alt >250 no shadow. Fine.
Need sun target. `sun.target.position.set(0,0,0); scene.add(sun.target);`.
Need sun position. `sun.position.copy(sunDir).multiplyScalar(600);` Shadow camera near 1 far 1500. Good.
Need `sun.shadow.camera.left=-250` etc. `sun.shadow.camera.near=1; far=1500`. Good.
Need `sun.shadow.mapSize.set(2048,2048)`. Good.

Need `hemi` intensity. Good.

Need `renderer.toneMappingExposure=1.05`.

Need sky colors. At ground, sky shader with tone mapping may be bright. Fine.

Need `fog` color. Good.

Need `earth` vertex colors maybe dark. Sun. Good.

Need local ground texture. Good.

Need roads. Good.

Need buildings. Good.

Need pad. Good.

Need tower. Good.

Need masts. Good.

Need rocket. Good.

Need plume. Good.

Need smoke. Good.

Need trail. Good.

Need camera. Good.

Need UI. Good.

Need physics. Good.

Let's write final code. Need ensure no syntax errors. We'll be meticulous.

Potential TS issue: `const ctx = canvas.getContext('2d'); if (!ctx) throw...` Type narrowed. Good.
Potential `ctx.fillStyle = \`rgba(${v},${v},${v - 4},${...})\`;` v-4 number. fine.
Potential `ctx.ellipse` args. fine.
Potential `ctx.setLineDash` not use.
Potential `ctx.font = 'bold 92px Arial, sans-serif';` fine.
Potential `ctx.fillText`. fine.
Potential `ctx.arc` for stars. fine.

Potential `new THREE.CanvasTexture(canvas)` type. good.
Potential `tex.colorSpace = THREE.SRGBColorSpace;` property exists. good.
Potential `tex.wrapS = tex.wrapT = THREE.RepeatWrapping;` assignment. good.
Potential `tex.repeat.set(4,4)`. good.

Potential `new THREE.MeshStandardMaterial({ map: concreteTex, color: 0xcccccc, roughness: 0.9, metalness: 0.0 })`; color number. good.
Potential `new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 })`; good.
Potential `earthGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));` good.
Potential `const pos = earthGeo.getAttribute('position') as THREE.BufferAttribute;` good.
Potential `pos.count`. good.
Potential `pos.getX(i)`. good.

Potential `new THREE.SphereGeometry(EARTH_RADIUS, 256, 128)` huge but okay.
Potential `earth.position.y = -EARTH_RADIUS;`.
Potential `earth.receiveShadow = false;` default.

Potential `const ground = new THREE.Mesh(new THREE.PlaneGeometry(60000, 32500), groundMat);` good.
Potential `ground.rotation.x = -Math.PI / 2;`.
Potential `ground.position.set(0, 0.05, 13750);`.
Potential `ground.receiveShadow = true;`.

Potential `const beach = ...` good.

Potential `addRoad` function uses `roadMat`. good.

Potential buildings loop. `const bmat = buildingMats[i % buildingMats.length];` Type MeshStandardMaterial. good.
Potential `if (Math.abs(x) < 150 && Math.abs(z) < 150) continue;` z positive 500+, so no. fine.
Potential `b.position.set(x, h/2, z);`.

Potential pad. `const concreteMat = ...` used. `const darkMat = ...` used. `const metalMat = ...` used tower. Need order: metalMat before tower. Define materials before pad/tower. Good.
Potential `const padGroup = new THREE.Group(); scene.add(padGroup);`.
Potential `const left = new THREE.Mesh(new THREE.BoxGeometry(64,2,140), concreteMat);`.
Potential `left.position.set(-38,1,0);`.
Potential `padGroup.add(left);`.
Potential `const trenchFloor = new THREE.Mesh(new THREE.BoxGeometry(12,0.2,140), darkMat);`.
Potential `trenchFloor.position.set(0,0.1,0);`.
Potential walls.
Potential `enableShadows(padGroup);`.

Potential `createLattice` uses `mat` and `beam`. good.
Potential `const tower = createLattice(110,12,11,metalMat); tower.position.set(-25,0,0); scene.add(tower);`.
Potential arms. `const arm = new THREE.Mesh(new THREE.BoxGeometry(18,1.2,1.2), metalMat); arm.position.set(-10,y,0);` Wait center -10. Good. `scene.add(arm);`.
Potential `const umbilical = new THREE.Mesh(new THREE.BoxGeometry(2,2,2), darkMat); umbilical.position.set(-1,y,0);` maybe. Add.
Potential masts. `const mastPositions = [ ... ];` Type Vector3[]. `for (const pos of mastPositions) { const mast=createLattice(160,8,16,metalMat); mast.position.copy(pos); scene.add(mast); const spike=...; spike.position.set(pos.x,165,pos.z); scene.add(spike); const beacon=...; beacon.position.set(pos.x,171,pos.z); scene.add(beacon); }`. Good.
Potential `new THREE.CylinderGeometry(0.18,0.18,10,6)` spike. good.
Potential `new THREE.SphereGeometry(0.8,8,8)` beacon. good.
Potential `new THREE.MeshBasicMaterial({color:0xff2a2a})`. good.

Potential rocket. `const rocket = new THREE.Group(); scene.add(rocket);`.
Materials.
`const body = new THREE.Mesh(new THREE.CylinderGeometry(1.85,1.85,50,32,1,false), bodyMat); body.position.y=30; rocket.add(body);`.
`const interstage = ...` y=57.
`const upper = ...` y=61.5.
`const fairing = new THREE.Mesh(new THREE.ConeGeometry(1.85,6,32), whiteMat); fairing.position.y=67;`.
`const engineSection = ...` y=2.5.
Nozzles.
`const nozzleGeo = new THREE.CylinderGeometry(0.18,0.38,2.2,12,1,true);` shared. For i. `const angle = (i/8)*Math.PI*2;` center i=0. If i=0 x=0,z=0. For i>0 radius 1.1. `const n = new THREE.Mesh(nozzleGeo, nozzleMat); n.position.set(Math.cos(angle)*1.1,1.1,Math.sin(angle)*1.1); rocket.add(n);`.
Need center nozzle also. good.
Raceway. `new BoxGeometry(0.25,45,0.25)` pos x=1.95,y=30,z=0. white? dark. Add.
Grid fins: for i 0..3 angle. `const fin = new THREE.Mesh(new THREE.BoxGeometry(1.6,0.12,0.9), darkMat); fin.position.set(Math.cos(angle)*2.0,58,Math.sin(angle)*2.0); fin.rotation.y = -angle; rocket.add(fin);`.
`enableShadows(rocket);` before plume. Good.
Need `bodyMat` map. Good.
Need `whiteMat`, `darkMat`, `nozzleMat`. darkMat already used pad/tower. Reuse. Good.
Need `bodyMat` with rocketTex. Good.

Potential plume. `const plumeGroup = new THREE.Group(); rocket.add(plumeGroup);`.
Materials. `const coreMat = new THREE.MeshBasicMaterial({...});` etc.
`const core = new THREE.Mesh(new THREE.ConeGeometry(1,1,16,1,true), coreMat);` Cone open. good.
`core.scale.set(1.2,25,1.2); core.position.y=-12.5;`.
`const midMat = ...` maybe. Add mid. Need use. `const mid = ... scale(1.8,31,1.8); position.y=-15.5;`.
`const outer = ... scale(2.6,38,2.6); position.y=-19;`.
Order add outer first? Transparent sorting. Add outer, mid, core. But depthWrite false. Fine.
`const glowMat = ...`; `const glow = new THREE.Sprite(glowMat); glow.scale.set(18,18,1); glow.position.y=-2; plumeGroup.add(glow);`.
Diamonds. `const diamondMat = new THREE.MeshBasicMaterial({...});` shared. For i. `const d = new THREE.Mesh(new THREE.OctahedronGeometry(0.7,0), diamondMat); d.position.y=-6-i*7; d.scale.set(1,1.8,1); plumeGroup.add(d);`.
`const plumeLight = new THREE.PointLight(0xff9a3c, 0, 600, 2); plumeLight.position.set(0,-2,0); rocket.add(plumeLight);`.
Need `plumeGroup.visible=true`.

Potential smoke. `const smokeParticles: SmokeParticle[] = [];` interface defined before? TypeScript interface can be after? It can be used before declaration? Type declarations hoisted. But define before. Put interface near top or before. We'll define after constants. Good.
`for (let i=0;i<260;i++){ const mat=...; const sprite=...; sprite.visible=false; scene.add(sprite); smokeParticles.push({...}); }`.
Need `softTexture` created before. Good.

Potential trail. `const MAX_TRAIL=20000; const trailPositions = new Float32Array(MAX_TRAIL*6);` Wait each point 2 vertices *3 =6. MAX*6. Good. Earlier I said MAX*2*3 same. Good.
`const trailGeo = new THREE.BufferGeometry(); const trailPosAttr = new THREE.BufferAttribute(trailPositions,3); trailPosAttr.setUsage(THREE.DynamicDrawUsage); trailGeo.setAttribute('position', trailPosAttr);`
Indices length (MAX-1)*6. `const trailIndices = new Uint16Array((MAX_TRAIL-1)*6);` fill.
`trailGeo.setIndex(new THREE.BufferAttribute(trailIndices,1));`
`trailGeo.setDrawRange(0,0);`
`const trailMat = new THREE.MeshBasicMaterial({...});`
`const trailMesh = new THREE.Mesh(trailGeo, trailMat); trailMesh.frustumCulled=false; trailMesh.renderOrder=4; trailMesh.visible=false; scene.add(trailMesh);`
Need `trailMesh` used reset/update. Good.

Potential `trail` array declared top. Good.

Potential sky. `const skyGeo = new THREE.SphereGeometry(1000000,32,16);` etc.
Need `skyMat` uniforms. `uSunDir: { value: sunDir.clone() }`. Good.
Need `skyMat` fragment string. Use backticks. Include `#include`. Good.
Need `skyMat` `side: THREE.BackSide, depthWrite:false, depthTest:false, fog:false`. Good.
Need `sky` mesh. `sky.frustumCulled=false; sky.renderOrder=-1000; scene.add(sky);`.

Potential stars. `const starCount=4000; const starPositions=new Float32Array(starCount*3);` loop. `const starsGeo = new THREE.BufferGeometry(); starsGeo.setAttribute('position', new THREE.BufferAttribute(starPositions,3));` `const starsMat = new THREE.PointsMaterial({color:0xffffff,size:2.0,sizeAttenuation:false,transparent:true,opacity:0,depthWrite:false,depthTest:true,fog:false,blending:THREE.AdditiveBlending});` `const stars = new THREE.Points(starsGeo,starsMat); stars.frustumCulled=false; stars.renderOrder=-900; stars.visible=false; scene.add(stars);`.
Need `starsMat` used update. good.

Potential Earth. Good.

Potential fog. `const fog = new THREE.Fog(0xbcd6e8, 1500, 25000); scene.fog = fog;`.
Need `HAZE_COLOR`, `SPACE_COLOR` before update. Define after fog? `const HAZE_COLOR = new THREE.Color(0xbcd6e8); const SPACE_COLOR = new THREE.Color(0x01030a);`. Good.

Potential camera. `const camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.5, 3000000); const initialCam = new THREE.Vector3(55,6,85); camera.position.copy(initialCam);`.
Need `camera` used. Good.

Potential renderer. Good.

Potential composer. Good.

Potential UI. Good.

Potential functions. Good.

Potential `resetSim` uses `updateSpeedButtons` and `updateHud` function declarations. Good.

Potential `animate` uses `rocketApi` const. Define before animate. Good.

Potential `rocketApi` uses `trail` array. Good.

Potential expose. Good.

Need order of `const rocketApi` relative to `animate` and `renderer.setAnimationLoop`. Define before animate? Function animate references rocketApi. If animate function declaration before const, okay as long as called after. But `renderer.setAnimationLoop(animate)` after const. We'll define rocketApi before animate function? Could. Need resetSim etc. We'll put rocketApi near end before animate. Good.

Need `resetSim()` call before animate. It uses `updateHud` etc. Good.
Need `updateVisuals(0,0)` maybe before animate? Not necessary. But first frame. Could call to set sky. Animate first. Fine.
Need `composer.render()` first frame. Good.

Need `window.__ready=false` before animate. Good.

Potential issue `resetSim` calls `updateHud` which uses `speedButtons` and elements. They are initialized. Good.
Potential issue `resetSim` calls `resetSmoke` which uses `smokeParticles`. initialized. Good.
Potential issue `resetSim` calls `trailMesh.visible=false`. initialized. Good.
Potential issue `resetSim` uses `plumeGroup`, `plumeLight`. initialized. Good.

Need maybe `resetSim` sets `plumeGroup.scale.set(1,1,1)`. good.

Need `resetSim` sets `rocket.rotation.z=0`. good.

Need `resetSim` sets `camera.position.copy(initialCam)`. good.

Need `resetSim` sets `camBlend=0`. good.

Need `resetSim` sets `viewerSpeed=null`. good.

Need `resetSim` sets `simTime=0` etc. good.

Need `resetSim` sets `acc=...`. good.

Need `resetSim` sets `trail.length=0`. good.

Need `resetSim` sets `smokeAccumulator=0` via resetSmoke. good.

Need `resetSim` sets `trailMesh.visible=false`. good.

Need `resetSim` calls `updateSpeedButtons`. good.

Need `resetSim` calls `updateHud`. good.

Need `stepSim` after reset. good.

Potential issue `updateVisuals` uses `plumeGroup.visible = burning;` At t=0 burning true. At t>=200 false. Good.
Need `plumeLight.intensity` if burning. At t=0. Good.
Need `coreMat.opacity` etc. Good.
Need `midMat` maybe not updated. fine.
Need `outerMat.opacity`.
Need `glowMat.opacity` maybe flicker. Could update. Use `glowMat.opacity = 0.7 + 0.25*flick;`. Good.
Need `diamondMat.opacity` maybe. Could. Not necessary.
Need `plumeGroup.scale.set(widthScale,lengthScale,widthScale);` This scales child positions. Good.
Need `plumeGroup.visible` false after burn. Good.

Potential issue plume length at ground 25, outer 38. At t=0 base y=2, outer to -36. Pad occludes. Good.
At t=10 alt maybe 150m? Actually t=10 alt ~150? Let's compute: avg accel 3.5*10^2/2=175m. Rocket clears tower by 10s. Camera switches at alt 115 around 8s. Good. At t=10 speed becomes 10. Good.
At t=10, chase camera. Good.

Need camera initial low. At t=0. At t=8 alt 115, camBlend starts. Smooth. Good.

Need smoke spawn t<80. At t=10 speed 10, smoke continues. Good.

Need contrail trail points. At t=0 one point. After step. Good.

Need `updateTrail` drift. At t=0 n<2 hide. Good.

Need `updateSmoke` at first frame dt maybe 0. spawn none. Fine.

Need `updateHud` speed. Good.

Need `onResize` after composer. Good.

Potential issue `bloomPass.resolution.set(w,h)` but composer.setSize already. Fine.

Need `renderer.setPixelRatio` before setSize. Good.
Need `composer.setPixelRatio`. Good.

Need `renderer.setAnimationLoop(animate);` after `window.__ready=false`. Good.

Need maybe `window.__rocket` exposed before reset? We call reset before expose? Could expose after reset. Fine.
Need `window.__ready` false. Good.

Let's write final code. Ensure no markdown outside. Use ```ts.

Double-check strict issues:
- `const speedButtons: HTMLButtonElement[] = [];` good.
- `b.dataset.speed` possibly undefined. `Number(b.dataset.speed)` okay (Number(undefined) NaN). Type string | undefined accepted by Number? Number(value?: any) yes. good.
- `b.classList.toggle('active', active);` active boolean. good.
- `window.addEventListener('keydown', (e: KeyboardEvent) => { ... });` good.
- `document.head.appendChild(style);` good.
- `hud.id = 'hud';` good.
- `row1.appendChild(timeEl);` etc.
- `speedButtons.push(b);` good.
- `buttonsRow.appendChild(b);` good.
- `hud.appendChild(buttonsRow);` good.
- `document.body.appendChild(hud);` good.

Potential `ctx.fillStyle = \`rgba(${r},${g},${b},${a})\`;` good.
Potential `ctx.ellipse` requires 7 args. We'll use `ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);`. good.
Potential `ctx.arc` for stars. good.

Potential `new THREE.BufferAttribute(indices,1)` with Uint16Array. good.
Potential `trailGeo.setIndex(new THREE.BufferAttribute(trailIndices,1));` good.
Potential `trailGeo.getAttribute('position')` not used. good.
Potential `trailPosAttr.needsUpdate = true;` good.
Potential `trailGeo.setDrawRange(0, Math.max(0, (vi - 1) * 6));` good.
Potential `trailMesh.visible = vi >= 2;` good.

Potential `p.sprite.position.addScaledVector(p.vel, sdt);` good.
Potential `p.sprite.scale.set(p.size, p.size, 1);` good.
Potential `p.mat.opacity = ...` good.

Potential `const burning = simTime < BURN_TIME;` good.
Potential `smokeAccumulator += sdt * rate;` good.
Potential `while (smokeAccumulator >= 1 && guard < 20)` good.

Potential `const targetBlend = alt > 115 ? 1 : 0;` good.
Potential `camBlend += (targetBlend - camBlend) * (1 - Math.exp(-dt * 2.2));` good.
Potential `const desired = initialCam.clone().lerp(chasePos, camBlend);` good.
Potential `desired.y = Math.max(2, desired.y);` good.
Potential `camera.position.copy(desired);` good.
Potential `camera.lookAt(look);` good.

Potential `skyMat.uniforms.uAltitude.value = alt;` any. good.
Potential `starsMat.opacity = starOpacity;` good.
Potential `stars.visible = starOpacity > 0.01;` good.
Potential `fog.color.copy(HAZE_COLOR).lerp(SPACE_COLOR, fogFade);` good.
Potential `fog.near = ...` good.

Potential `const starOpacity = smoothstep(65000, 100000, alt);` good.
Potential `const fogFade = smoothstep(20000, 100000, alt);` good.

Potential `updateHud` uses `viewerSpeed !== null && Number(b.dataset.speed) === viewerSpeed`. good.
Potential `speedEl.textContent = 'x' + speed;` good.
Potential `timeEl.textContent = 'T+ ' + formatTime(simTime);` good.

Potential `formatTime`: `const s = t - m * 60; return String(m).padStart(2,'0') + ':' + s.toFixed(1).padStart(4,'0');` good.

Potential `resetSim` uses `accelerations(0, 0, M0, 0).ay;` good.

Potential `stepSim`:
```
if (dt <= 0) { trail.push({ x: rocketX, y: alt + PAD_TOP, z: 0 }); return; }
const n = Math.ceil(dt / MAX_SUBSTEP);
const h = dt / n;
for (...) { ... }
pitch = pitchAt(simTime);
acc = accelerations(simTime, alt, massAt(simTime), pitch).ay;
trail.push(...)
```
Need `vx` update. good.
Potential if dt is Infinity? no.
Potential `n` huge. okay.

Potential `state` returns object. good.
Potential `paused` property. good.

Potential `animate`:
```
const dt = Math.min(clock.getDelta(), 0.1);
elapsed += dt;
const speed = getSpeed();
if (!rocketApi.paused) { rocketApi.step(Math.min(dt, 1/30) * speed); }
updateVisuals(dt, elapsed);
composer.render();
if (!ready) { ready = true; (window as any).__ready = true; }
```
Need if paused, speed still. good.
Potential first frame `clock.getDelta()` maybe 0. good.
Potential `updateVisuals` uses `rocketApi`? no.
Potential `composer.render()` no args. good.

Potential `onResize` uses `bloomPass.resolution.set(w,h);` good.
Potential `window.addEventListener('resize', onResize);` good.

Potential `renderer.setAnimationLoop(animate);` good.

Potential `window.__scene` etc. good.

Need `window.__ready = false` before. good.

Need no `console` etc.

Let's produce final.