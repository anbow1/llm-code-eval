We need answer with single ts code block. Need implement complete Three.js TypeScript strict. Complex. Need reason thoroughly. Need produce code that compiles strict, no external assets. Need import Three, addons. Need ensure runtime reasonable. Need obey specifics.

We need build one file. Need all requested. Need window __rocket API, __scene camera renderer, ready. Need sky from altitude, stars above 70km. Need physics. Need realistic visuals. Need procedural textures via canvas. Need bloom. Need no external.

Need design robust code.

Let's parse requirements.

- Falcon-9-like rocket 70m, 3.7m diameter, mass 550000 kg liftoff, dry 220000.
- Pad Cape Canaveral: concrete pad flame trench, lattice tower, lightning masts, roads low buildings, vegetation, ocean horizon, haze.
- Rocket white body visible interstage/darker band, engine section nozzles, nose fairing, markings flag and lettering canvas texture, PBR.
- Rendering PBR, ACES, shadows, Sky addon or own shader, aerial perspective, bloom, procedural textures.
- Liftoff plume blinding, steam clouds particles.
- Ascent plume longer/wider, contrail.
- Camera low near pad looking up then chase within 100m, smooth.
- Sky drive by altitude, stars >70km clearly >100.
- Trail white contrail drawn points.
- Speed buttons and keys 1,2,3 x1,10,30; auto 1 first 10 sec then 10 unless chosen. Reset clears choice. Overlay speed and mission data.
- render loop step(min(delta,1/30)*speed) not paused.
- trail one per step() call, keep same array object reset.
- Physics exact-ish. Fixed substep <= .02. Pitch schedule no decrease.
- burn 200 sec mass linear; thrust limited to 3*m*g0 and zero after burn.
- gravity g0(R/(R+h))².
- EOM vertical/horizontal thrust components and gravity. We need state speed maybe total speed; acc net vertical.
- Rocket cannot go below pad. Need position tracking x horizontal? State alt, vel? velocity likely vertical speed, speed total. trail x,y,z. Need track pos vector x,z? Launch along x perhaps. Earth curve irrelevant physics? Requirement curve Earth in visuals. Could simulate flat local coordinates. Need horizontal position. Use x,z maybe launch direction toward ocean (negative z). Pitch angle from vertical. Thrust component vertical = T*cos(pitch); horizontal = T*sin(pitch) along x maybe. Gravity vertical only -g. Drag omitted. Integrate velocity and pos. Use y alt, x horizontal. z 0. trail points {x,y,z}. Camera chase.

Need handle time and speed. step(dt) advances simulated time by dt seconds any dt, substeps inside. Does step use viewer speed? API step dt directly? Render loop calls step(min(delta,1/30)*speed). state speed returns current speed. reset clears viewer choice. There is a nuance: step(dt) probably advances exactly dt simulated seconds. Render loop passes scaled. Inside substeps <=0.02. state().speed current playback speed. For reset() sets t=0 etc, clears speed choice. If speed choice cleared, speed should be 1 if t<10 else 10. Need after reset state().speed 1. If viewer chooses 10/30, speed current.

Pause: paused boolean. render loop doesn't step. UI? no explicit. Maybe key P pause? Not required, but could add maybe. Buttons. Key 1/2/3 set speed. Buttons visible DOM. "The page has no other HTML" means create renderer canvas append; we can also create overlay/buttons via JS DOM? Requirement page has no other HTML but asks overlay/buttons. We can create DOM elements dynamically. Need no external HTML. Fine.

Need produce robust TypeScript strict. Need beware THREE types.

Let's outline.

Imports:
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
Maybe OutputPass? ACES tone mapping plus composer. UnrealBloom. Need with renderer toneMapping ACES. In newer Three, postprocessing output? We can set renderer outputColorSpace. Composer render. Add OutputPass? Import OutputPass from 'three/addons/postprocessing/OutputPass.js'; Might be okay. But if using outputPass with renderer toneMapping, OutputPass handles tone mapping? Standard. Could avoid OutputPass and just render composer; UnrealBloom in linear may look washed. Use OutputPass. Need types. Three version maybe addons. OutputPass exists. Could use.

Need procedural canvas textures. CanvasTexture. Need flag and lettering. Canvas created no external. Need maybe use CanvasTexture. For rocket markings texture mapped on body cylinder? Use cylindrical mapping. Need create a canvas 1024x512, white base? But body material base white with texture perhaps for side markings. Better create separate decal planes? A texture on body cylinder could wrap. Need white body material with map. If map has white background, okay. But flag and lettering need correct orientation. Could make texture 2048x1024: white; vertical stripes? Use cylinder map. Need make obvious. Also darker band and interstage separate meshes. Need not overcomplicate.

Need coordinate scale. Rocket local height 70m, radius 1.85. Build Group with origin at base? Let's define rocket group positioned at launch pos y maybe pad height. Physics y altitude likely base above sea level? State alt rocket altitude. Liftoff rocket on pad. Set pad top around y=2? rocket base y=2.4? State alt starts 0? Requirement state alt m. Could define alt as base altitude above pad? Liftoff altitude 0. Physics alt is y coordinate above launch pad maybe. The world y for rocket = padTop + alt. State alt=0. Ground y=0. Pad top y=2.5. Rocket base y = padTop + alt. Camera etc.

Need low camera near pad looking up at liftoff; once rocket clears tower viewer travels with it close within 100m. Need camera transitions. At t < maybe 8 or alt<60 use fixed pad camera. After alt > tower height maybe chase. Smooth. Need look. Use camera position computed relative to rocket. Need initial near pad e.g. (60,8,80) looking at rocket y=40. Pad coordinates around origin. Rocket at (0, padTop, 0). Ocean behind horizon maybe -z? Camera at z=80 looking toward -z? Launch tower at x maybe -? Need clear.

Set pad center (0,0,0), rocket at x=0,z=0. Tower next to rocket at x=-8? Lightning masts around. Camera at (55, 8, 75) looking at rocket (0, 35,0). Rocket upward. Coast: ocean to negative z? Camera looking -z sees ocean behind pad. Pad has ground plane extends. Ocean beyond maybe at z<-400? But horizon far. Better huge ocean plane at y=-0.2 from z=-300 to -20000 and x ±20000. Land from z=-250 to +? Need coast visible. Use ground plane (land) huge maybe centered (0, -0.1, 0) but ocean overlays. For horizon behind pad, ocean at negative z; land at z >= -300 maybe. Camera at z=75 looking toward origin then beyond to -z => ocean horizon behind. Good. Need roads/buildings around. Procedural.

Need sky. Use Sky addon. But requirement sky from blue at ground to black at 100 km; Sky addon doesn't easily go to black at 100km? We can control turbidity, rayleigh, mie, sun. But Sky remains blue even in space unless hide/fade. Could use custom sky shader based on altitude, more control. Need stars appear >70 km. We can implement custom shader sky dome with uniforms altitude, sunDir, time, and stars? Or use scene.background color interpolated and a sky dome shader. Need atmospheric scattering and aerial perspective. Could combine Sky addon for low altitude and fade to black/space. But camera at altitude, sky dome shader based on view direction, altitude. Better custom shader.

Implement a large sphere/box sky dome centered on camera? A giant sphere with BackSide, ShaderMaterial. Fragment shader uses normalized world position direction, altitude uniform, sun direction. Compute horizon color gradient and zenith color; fade to black with altitude. Stars via procedural hash in fragment or separate star points. Need stars clearly visible above 100km. Could generate star Points with positions on large sphere radius maybe 5000? But camera travels up to 100km, sky sphere should follow camera. Stars need visible. Use Points with sizeAttenuation false, transparent, opacity driven altitude. Points positions random on sphere radius maybe 3000? Camera near rocket, stars at 1000? Need depth. If stars are world points, camera rising to 100km, if radius 500000 maybe. Better sky stars as child of camera? But camera orientation and movement. Could attach starfield to camera? Points positions in camera local? If child of camera, visible always but could rotate? We can create Points with positions on sphere radius 1000 and add to scene, set position camera each frame, and material opacity based on alt. But if stars are around camera, visible. Need no fog. Points with depthWrite false. For sky black, stars visible. Need size. Could use PointsMaterial size 2? With sizeAttenuation false pixel size? Set size 2? In three PointsMaterial size in world units if sizeAttenuation true; false means pixels? size in pixels? With false size is pixels? likely. Use 2.0 maybe. Add 2500 stars on sphere radius 1000. Use random deterministic. Need depth test false? Render order? If points behind sky? Sky sphere renders BackSide; depth. Set stars depthTest false and renderOrder maybe 1? But if depthTest false, always overlay even on ground? Need opacity altitude. At low alt opacity 0. At high visible. Good.

Sky shader: uniforms topColor, horizonColor, bottom? sun direction, altitude, haze. Vertex pass world direction? Since sky sphere follows camera at each frame, can use local position normalized. Need sky dome radius large 200000? Camera far = maybe 200000? But scene objects only near. Sky sphere radius 50000 with camera far 200000. If sphere centered at camera. Use local position direction; shader:
varying vec3 vWorldDir;
vertex: vec4 worldPos = modelMatrix * vec4(position,1); vWorldDir=normalize(worldPos.xyz - cameraPosition); gl_Position=projectionMatrix*modelViewMatrix*...
But if sphere follows camera, position local. Could use normalize(position). For correct horizon with camera near ground, sphere radius 50000. Direction okay. Use vDir = normalize(position) local? Sphere centered at camera and not rotated. Good.

Fragment:
float h = clamp(vDir.y, -0.1, 1.0);
alt factor = smoothstep? Use altitude km.
Colors:
ground blue horizon = vec3(0.55,0.72,0.86) or pale hazy.
zenith = vec3(0.10,0.35,0.75).
At alt > 20, horizon fades; at alt 100 black.
Compute atmospheric visibility = exp(-altitudeKm/30.0)? At 100 nearly 0. Need at 100 black. Also horizon pale at low.
Use skyColor = mix(zenith, horizonColor, pow(1.0 - max(h,0.0), 4.0)) maybe. Multiply by atm = exp(-alt/18?) at 70 still some. Need stars above 70, but sky blue still maybe. Requirement stars appear above 70, clearly >100. Use star opacity smoothstep(70,100,alt)* maybe. Sky at 100 black. Use sky factor = exp(-alt/22). At 70 = 0.041, mostly black maybe stars appear. At 100 ~0.01. Good. At ground 1. At 10 km .63. Need realistic. Could use alt km / 25. We want blue at ground. At 30 ~0.30. At 100 ~0.018. Fine. Add sun glow. Add haze near horizon: horizon color mixed with pale. Need aerial perspective separately via fog.

Aerial perspective: scene.fog = new THREE.FogExp2(color, density). But as rocket high, fog would make everything vanish. We can adjust fog density based on camera altitude/rocket alt. At ground dense 0.00025? Distances 10km. For aerial perspective. Could use FogExp2 color 0xb9d4e8 density 0.00008? Camera near pad distances 100m, not much. Distant ocean 20km paler. Use linear Fog maybe near 500 far 20000. But high altitude need reduce density. Update based on camera altitude. FogExp2 density = base * exp(-altKm/20). Color from horizon. But if camera chase at 100m still ground. At 100km no fog. Good.

Need world scale and camera far. Rocket to 100km. Scene objects at ground. Camera far must include ground and sky. Set far 200000. Near 0.1. Shadows maybe directional with camera near? Directional shadow camera around pad only; as rocket ascends, shadows not important. Sun.

Lighting: HemisphereLight, DirectionalLight sun with shadows. Sun position e.g. (-1000, 2000, 1000) normalized. Sky sun direction. DirectionalLight intensity 3 maybe. ACES exposure. Need physically based materials. Use MeshStandardMaterial. Renderer shadowMap enabled PCFSoft. Set shadow camera bounds -100..100 etc. Rocket shadow. As rocket ascends beyond shadow camera, no shadow; okay. Add ambient/hemisphere.

Ground procedural texture. Canvas 1024: green scrub noise, patches, roads? For ground use large plane with texture repeat. Need land with green scrub. Could create CanvasTexture 1024 with random green/brown noise and scrub dots. Repeat 20? Use MeshStandardMaterial map, roughness. Ground plane 20000x20000 at y=0 maybe. But ocean overlay. Land maybe plane 20000x20000. Ocean plane at y=-0.5 covering negative z region? Need coast. If ground plane covers all, ocean at y=-0.2 and z from -10000 to -250 maybe; but land under ocean? Put ocean plane y=-0.1 over ground but only region? Use PlaneGeometry width 40000 height 20000 rotated, positioned z=-10250? It extends from z=-250 to -20250. Land plane extends z from -250 to +? Could make ground plane 20000x20000 centered z=5000? Hmm.

Simpler: huge ground plane 40000x40000 at y=-0.2. Ocean plane 40000x20000 at y=-0.1 positioned z=-10250 (extends z -250 to -20250). It overlays ground in ocean region. Coastline at z=-250 behind pad. Camera looks -z. Good. But ground under ocean visible? Ocean opaque. Fine. Add beach strip maybe.

Roads: create planes/boxes dark gray at y=0.02 around pad. Low buildings boxes with materials. Vegetation: instanced low-poly bushes? Could use many cones/spheres? Need no solid spheres for clouds, but vegetation can be low-poly. Use InstancedMesh of icosahedron or cone, green. Place around excluding pad. Maybe 400. Need procedural. Could use small cross planes? But okay. Use InstancedMesh with dodecahedron geometry and MeshStandardMaterial green, random scale. Add some palm-like? Not necessary.

Pad: concrete pad maybe cylinder/box 60x60x2 at y=1. Use BoxGeometry 70,2,70 with concrete texture. Flame trench: dark rectangular trench through pad maybe along z? Rocket exhaust down. Need visible opening. Could make pad as four boxes around central trench? A concrete pad 70x70 with central rectangular hole? Use ShapeGeometry with hole? Simpler: base slab 70x70x2 at y=1, then dark trench box 8x0.2x40 at y=2.01? But rocket sits over. Need flame trench opening. Could create pad using boxes: left/right slabs, front/back? Or use ExtrudeGeometry with hole. Better: Shape rectangle 70x70, hole rectangle 10x30, extrude depth 2. Rotate -PI/2? Extrude along z then rotate. Need concrete texture. But mapping may be weird. Could create four boxes around trench:
- left slab x=-22.5 width 25? central trench width 10. Let's define pad 70x70, trench width 12 along z length 50. Four slabs:
left: width 29 (x from -35 to -6), depth70, height2.
right: x 6..35 width29.
front/back? Trench length 50 from z=-25 to25, so front/back strips z 25..35 and -35..-25 across width 12? Actually left/right cover full z, leaving central gap x -6..6 full z. Need end caps across central gap at z ±25..35: boxes width12 depth10. Good. So trench open x[-6,6], z[-25,25].
Rocket at x0 z0 sits above trench? It will be over opening. Need launch mount maybe. Add flame deflector? Could place rocket base y=3? Pad top y=2. Trench opening. Rocket base at y=2.2. Exhaust goes down into trench. Fine.

Concrete texture canvas: gray noise, cracks, stains. Repeat.

Launch tower: lattice next to rocket at x=-10? Need lattice. Build group with vertical columns and cross braces using cylinders/boxes. Height ~80m. Use BoxGeometry beams. Lattice tower 8x8 footprint, height 80. Four corner columns (0.5m) at x ±4, z ±4 relative tower center (-12,0,0). Horizontal beams every 8m, diagonal braces. Use helper addBeam between points with cylinder or box. For performance, many meshes maybe okay ~100. Use Instanced? Not necessary. Use BoxGeometry for beams with lookAt? We'll create cylinder between points using CylinderGeometry aligned Y then quaternion. Use MeshStandardMaterial metal gray. For each level, horizontal beams around. Cross braces on faces. Tower next to rocket, maybe umbilical arm to rocket at heights. Add arm boxes.

Lightning masts: tall lattice masts around pad, e.g. 3 at (-60,0,-40), (60,0,-40), (0,0,60)? Height 120m. Lattice tripod? Build simple tapered lattice using cylinders and cross braces. Could use function createMast(x,z,height). Three or four legs, cross bracing. Add catenary wires? Maybe lines from mast tops to ground? Could use Line with transparent. Nice. Need tall.

Rocket:
Group origin at base. Height 70. Radius 1.85. Components:
- engine section: maybe cylinder radius 1.85 height 4 at y=2? dark gray, with 9 nozzles? Falcon 9 has 9 Merlin engines. Use 9 small cone/cylinder nozzles at base. Nozzle geometry: CylinderGeometry(0.25,0.45,1.2,12,1,true) maybe open. Place 8 around ring radius 1.1 and one center, y=0.6? Rocket base at y=0, nozzles extend down? If group origin at base of body? Need base at pad. Let's set rocket group origin at bottom of engine nozzles? Physics alt base maybe bottom. Height total 70 including nozzles. Body from y=2 to 70. Nozzles from y=0 to2. Engine section from y=2 to7. Body cylinder from y=7 to 55? Interstage 55-60, upper stage/fairing 60-70. Need 70 tall. Let's design:
nozzles y 0..1.8
engine bay cylinder radius1.85 height4 center y=3.8 (2..5.8) dark
first stage body cylinder radius1.85 height45 center y=28.3 (5.8..50.8) white
interstage cylinder radius1.85 height5 center y=53.3 (50.8..55.8) dark band maybe
second stage body radius1.85 height9 center y=60.3 (55.8..64.8) white
fairing: cylinder radius1.85 height3.5 (64.8..68.3) plus nose cone (cone radius1.85 height? 3? total 70). Use LatheGeometry for ogive fairing from y=64.8 to70. Could use ConeGeometry radius1.85 height5.2 at y=67.4? But cone pointed. Better LatheGeometry profile points: (0,0),(1.85,0),(1.85,2.5),(1.6,4),(0.9,5),(0,5.2) etc. Need base at 64.8. Use LatheGeometry with Vector2(radius,y). White. Add nose tip. Total 70.

Markings texture on first stage cylinder. Canvas 2048x1024. White background. Draw vertical? Cylinder UV wraps around. Need flag and lettering visible from camera side. Camera initially at +z? Rocket cylinder UV seam? We can draw at u around 0.5? Need camera at +z sees side? Cylinder UV mapping: u around circumference starting? Hard. Could add separate decal planes slightly offset on surface facing camera initial and chase? But chase camera moves around? Could keep camera roughly +z side. Add flag and "FALCON 9" as planes on +z side, using canvas texture with transparent background. Better. Use PlaneGeometry width 2.8 height 4 at z=1.86, y=35, facing +z. Another on -z? For chase camera we can position at +z relative. Use flag texture plane. Also lettering vertical maybe. Need physically based material with map transparent. Use MeshStandardMaterial map, transparent true, roughness. Could use same canvas with white? Transparent background. Need draw US flag and "FALCON 9" text. Canvas 512x1024. Draw flag at top, text vertical? Use plane 2.8x8. Draw flag and letters. Use no external fonts; canvas uses sans-serif built-in (not external). Fine. Also add dark band at interstage. Maybe "SPACEX" not necessary.

Rocket group cast shadows. Each mesh castShadow receiveShadow.

Plume:
Need dynamic based on throttle, altitude. Create group at rocket base? Plume should extend downward from nozzles. Use cone/cylinder with additive shader? Need blinding core, orange outer, mach diamonds. Could use layered cones with ShaderMaterial additive, transparent, depthWrite false. Also point light flicker. Plume length grows with altitude/air thinning. At ground length maybe 25m, at high 100m. Width. Use ConeGeometry? Cone points? Exhaust plume shape: from nozzle downward widening then maybe. Use CylinderGeometry(topRadius small, bottomRadius large, height, 16,1,true) with additive gradient shader. Orient along -Y, position below rocket. Since rocket group moves, plume child. But if rocket rotates pitch, plume should align with thrust opposite? Rocket orientation should pitch? The rocket body should tilt according to pitch. Need rotate rocket group around z? If thrust angle from vertical, rocket tilts. Use rocketGroup.rotation.z = -pitch? Need coordinate: pitch angle from vertical toward +x. Thrust vector (sin pitch, cos pitch). Rocket axis should align with thrust? A gravity turn rocket tilts in direction of horizontal velocity. Rotate around z by -pitch? Local up vector (0,1,0) rotated around z by angle θ gives (-sinθ, cosθ). To get +x component, θ=-pitch. So rotation.z=-pitch. Plume local -Y rotated accordingly. Good.

But camera chase relative to rocket orientation? We'll compute.

Plume meshes as child of rocket group, so rotate. Add core cylinder/cone with shader. Need flame length. Could create group plumeGroup at y=-? Actually nozzles at y=0..2. Plume extends from y=0 downward. Use cylinder geometry height 1 with origin center; scale y length. Place y=-length/2. Shader uses uv.y gradient. Use additive blending. Core white-yellow, outer orange. Mach diamonds: small torus/rings? Could use shader stripes along y. Or add several glowing sprites/discs along plume. Use ShaderMaterial with stripes based on vUv.y and time. We can create outer plume cylinder with fragment color mix orange and yellow, alpha. Core narrower. Add point light at rocket base with color orange intensity flicker, distance maybe 300. It lights pad/rocket. Need flicker via elapsed.

Steam/smoke particles:
Need many soft particles/sprites. Use Points with custom shader or Sprite? Many sprites with canvas radial gradient texture. But each Sprite draw call expensive if hundreds. Use Points with PointsMaterial map=smokeTexture, transparent, depthWrite false, sizeAttenuation true, vertexColors? Need per-particle size/opacity? PointsMaterial has uniform size, opacity. Could use ShaderMaterial for points with attributes size, alpha, color. Better. Create BufferGeometry with positions, sizes, alphas, maybe colors. ShaderMaterial with point sprite radial soft. Need update positions CPU each frame. 300 particles. Use additive? Smoke white/gray, normal blending. Use texture generated canvas radial gradient. PointsMaterial with map and vertexColors maybe per particle color but alpha not per. Could use ShaderMaterial. Need soft volumetric. Use 400 particles. Spawn at pad/trench when thrust and low altitude, roll sideways then rise. At high altitude, maybe no steam. Need contrail separately.

Implement particle system:
- arrays positions Float32Array(N*3), velocities, life, maxLife, size, seed.
- geometry attributes position, aSize, aAlpha maybe color.
- ShaderMaterial:
vertex: attribute float aSize; attribute float aAlpha; varying float vAlpha; gl_PointSize = aSize * (300.0 / -mvPosition.z)? Need size in world units? Use size * (scale / -mvPosition.z). For perspective. gl_PointSize = aSize * (400.0 / max(1.0,-mvPosition.z)); clamp. varying.
fragment: sample radial? Use gl_PointCoord distance; alpha = smoothstep(0.5,0.0,d) * vAlpha; color white/gray. Could use texture? Procedural in shader no texture. Use fbm? Simpler radial with noise via sin. Need soft. Use gl_PointCoord. color mix. Use normal blending. depthWrite false.
Need update attributes each frame. Spawn based on time. Use elapsed real? Simulation time? Use state t maybe. Particle update should use render delta real? Requirement motion use delta/elapsed, not frame counts. We can update particles with real delta (clamped) and spawn based on simulated time? For visual, use render delta * speed? If speed 30, steam should move faster? Could use dt = min(delta,1/30)*speed maybe. But particle system can use real delta to look. Use elapsed. Spawn rate based on simulated time. Need if paused no step but particles can still animate? Probably okay? Maybe pause should freeze? Not specified. Could update with delta when not paused. Fine.

At liftoff, steam billows from trench sideways. We can spawn particles at trench ends x ±? Actually flame trench along z. Exhaust hits deflector and rolls sideways along x? Requirement roll sideways out of flame trench along ground then rise. Spawn at x ±6, z random, y=2, velocity outward x ±(10-30), y small, z random. As they age, rise. Also around pad. Use 500 particles. For high altitude, no steam. Contrail from trail points.

Contrail:
Trail array one per step call. Need visible white contrail behind rocket drawn from trail points. Use Line with BufferGeometry dynamic. But line width 1. Could use TubeGeometry? Need visible. Use Points? Better use a ribbon of quads or Line2? Addons Line2 maybe. But simple THREE.Line with white transparent may be thin. Could create a trail mesh as a ribbon using BufferGeometry with camera-facing? Simpler use Points with soft sprite at trail points plus line. Requirement visible white contrail. Use THREE.Line with LineBasicMaterial color white transparent opacity .5; plus Points with smoke texture? Need one per step. At 30x, many points. Trail array grows. Need cap? Requirement trail emptied on reset, one per step call. Could grow indefinitely. For rendering, use all maybe thousands. Fine. But line geometry update each frame. Need avoid huge. Could cap? "trail: array ... one per step() call" implies append each call; not cap. Could be many but okay. Render line from all points. Use BufferGeometry with position attribute sized max? Dynamic. Could rebuild each frame? Need efficient. Could maintain Float32Array capacity and update drawRange. If trail length > capacity, recreate. But step calls maybe 1000s. Use capacity 20000. If exceed, recreate double. Fine.

Need trail points world positions of rocket. Rocket position: x, y=padTop+alt, z. Add {x,y,z} each step call, even if paused? step only called when not paused. One per step call. Reset keep same array object: trail.length=0. Need if external holds reference. Good.

Contrail drift slowly: requirement contrail stays and drifts slowly. If trail points fixed, no drift. Could render with slight offset based on age? We can store points and maybe update rendered positions with drift? But trail array must world points of rocket. Could have separate visual trail positions with drift. Simpler: use trail points for line; add slight sinusoidal offset in shader? Use ShaderMaterial for line? Could use Points with custom shader offset based on time and index? Need visible. Or maintain visualTrail array with drift. But requirement drawn from trail points. Could draw line using trail points plus drift offset based on point index/time. Use custom ShaderMaterial for Line with attribute aIndex and uniform uTime; vertex offset x += sin(...)*... But line material custom. Could be overkill. Maybe contrail stays in sky and drifts slowly visually via particle puffs spawned along trail that drift. We can create contrail puffs as Points from trail points with drift? Simpler: add a second Points cloud for contrail, spawn at rocket when high, drift. But requirement trail drawn from trail points. We can draw line from trail points and also add drifting puffs. Good.

Need camera:
- low camera near pad looking up at liftoff. Use fixed position (55, 8, 75) maybe. Look at rocket (0, padTop+30,0). As rocket ascends, if alt < maybe 80 and t<12? "once rocket clears tower viewer travels with it". Tower height ~85. Clear when alt > 90. Then chase. Need smooth transition. Could compute desired camera:
if alt < 80: fixed pad camera, look at rocket y maybe 30 + alt*0.5.
else chase: position = rocketPos + offset rotated? Need within 100m. Offset e.g. (35, 12, 55) relative world, maybe behind/side. At high altitude, see coast/curve. Need camera near rocket. Use offset (45, 15, 65) length ~80. Look at rocket center (base+35). Smooth with lerp. But at transition from fixed to chase, camera may jump; use damping. Need camera position lerp with factor 1-exp(-dt*2). Look target lerp. Use real delta. At high speed, camera follows. Need if rocket goes 100km, offset 80m. Camera sees Earth curve? At 100km, with 80m offset, horizon maybe. Need far plane. Earth is flat plane, not curve. Requirement curve of Earth seen. Need create Earth curvature? Could add a huge sphere representing Earth below? But ground plane flat. At high altitude, camera sees flat plane to horizon; not curve. Need visual curve. Could create a large sphere (Earth) with radius 6371000, but scene units huge. Rocket at 100km. Camera near. We can add Earth sphere radius 6371000 centered at (0,-6371000,0) so surface at y=0. But ground plane at y=0 would z-fight/cover. Could hide ground/ocean at high altitude and show Earth sphere with procedural texture? Need no external. Use ShaderMaterial with blue/green? But requirement coast etc. Could create Earth sphere with radius 6,371,000, position y=-R. Camera at y=100,000 sees curved horizon. But near ground, sphere surface at y=0, huge; ground plane can overlay. At high altitude, hide local ground? The sphere would be visible below. But camera far must be huge (R+). Set far 20,000,000. Sky sphere radius maybe 10,000,000? Stars. Need precision issues but okay. However directional light shadow etc. Earth sphere with 64 segments. Use MeshStandardMaterial color blue/green? Need aerial perspective. Could use custom shader with lat/long? But no textures. Maybe use vertex colors? We can create sphere with ShaderMaterial gradient: ocean blue, land green patches via noise. But at ground, local plane covers. At high altitude, Earth sphere visible. Need curve. Add Earth sphere radius 6371000, center (0,-R,0), material maybe MeshStandardMaterial color 0x2a6f9e, roughness 1. But no land. Could add a second sphere slightly larger with transparent? Or shader with procedural continents. Simpler: use ShaderMaterial with fbm noise on normalized position to mix ocean/land, plus atmosphere rim. But need lighting? Could use MeshStandardMaterial with vertex colors generated? Sphere geometry vertices, assign colors based on noise (land green, ocean blue). MeshStandardMaterial vertexColors. At high altitude, sun lighting. Need 128x64 segments ~8k vertices. Fine. But local ground plane covers near. At high altitude, Earth sphere. However the sphere surface at y=0 and local ground plane at y=0. At high alt, ground plane still visible as flat disk maybe extends 20km only, not huge. Earth sphere fills. Need hide local ground when alt > maybe 20km? Or keep; at 100km, 20km plane small. Fine. But camera far 20 million, near 0.1, depth precision? Could use logarithmicDepthBuffer true. Renderer logarithmicDepthBuffer? WebGLRenderer parameter logarithmicDepthBuffer: true. Good. But shadow? okay. Set camera far 20,000,000. Sky sphere radius 10,000,000? If centered at camera, far. Need stars radius maybe 5,000,000. Use logarithmic.

But Earth sphere radius 6371000 with camera at 100km above surface: distance to center ~6471000. Camera far 20M. Good. The horizon curvature visible. Need local pad at y=0 on sphere top. Earth sphere center (0,-R,0). At x,z small, surface y≈0 - (x²+z²)/(2R). For 20km, drop 31m. Ground plane flat at y=0 would float above sphere at distance. Could be okay but coast. At high alt, local plane maybe visible as flat. Could hide local ground/ocean/buildings when alt > 30km? But then pad disappears; okay. Need camera near rocket. At 100km, Earth sphere. At 70km stars. We can fade local world? Not necessary.

Need Earth sphere material. Could use ShaderMaterial with procedural. But PBR requirement overall. Use MeshStandardMaterial with vertexColors. Need generate colors:
for each vertex normalized position (x,y,z) on sphere. Use noise function in JS (simple sin) to determine land. Ocean deep blue, land green/brown, ice at poles. Set color. MeshStandardMaterial({vertexColors:true, roughness:1, metalness:0}). It will be lit by sun. But at night? Sun. Add atmosphere glow maybe a slightly larger sphere with BackSide additive shader. Could add.

Need sky shader with altitude. At high alt, sky black. Earth sphere visible. Stars. Need aerial perspective via fog. At high alt, fog density low. But Earth sphere at 6371km distance? Fog would affect? Use fog only local? Scene fog affects Earth sphere too, making it hazy. At high alt density near zero. At ground, Earth sphere mostly hidden by ground/ocean. Fine. Set fog density based on camera altitude: base 0.00012 * exp(-altKm/15). At 100km ~0.00000015. negligible. At ground distant ocean 20km fog factor exp(-(0.00012*20000)^2)? FogExp2 factor 1-exp(-density²*d²). density .00012*20000=2.4, factor .997, too much. Use 0.00004: at 20km factor .53. Good. At 100km negligible. Use color horizon.

Need renderer and composer. UnrealBloomPass with strength maybe 0.8, radius 0.4, threshold 0.85. Plume emissive >1? MeshBasicMaterial colors can exceed? ShaderMaterial output >1. Bloom threshold. Need tone mapping. Use renderer.toneMapping = ACESFilmicToneMapping; exposure 1.0. EffectComposer with RenderPass, UnrealBloomPass, OutputPass. But if OutputPass applies tone mapping, renderer toneMapping also? In three, OutputPass uses renderer.toneMapping. RenderPass renders to float? EffectComposer default HalfFloat? It may. Fine. Need resize composer.

Need overlay and buttons. Create div with CSS. Buttons. Keys. Need state speed. Overlay update each frame or interval. Use textContent. Show T+ time, altitude km, velocity. Speed. Maybe mission data. Buttons x1 x10 x30. Keys 1,2,3. reset clears choice. Need also reset button? Not required but maybe add. Could add pause? Not required. Keep.

Need window.__rocket object. Must define before animation? Yes. state returns object. paused property. reset method. step. trail same array. Need speed logic. Let's design class/closure.

Constants:
const G0=9.81, R=6371000, M0=550000, DRY=220000, BURN=200, PAD_TOP=2.4? Need rocket base at pad top. Let's set PAD_TOP=2.2 maybe. But pad top y=2.0. Rocket base y=PAD_TOP=2.0? Nozzles bottom at 0 local, group y=2.0. State alt = y - PAD_TOP. Liftoff alt 0. Rocket cannot below pad: alt>=0. If physics would negative, clamp y and vertical velocity maybe 0. At t=0 thrust > weight, so positive.

Physics state variables:
let simTime=0;
let alt=0; // meters above pad
let vx=0, vy=0; // m/s
let pitch=0;
let acc=0; // net vertical acceleration
let speed=1; // playback
let viewerSpeed: number | null = null;
let paused=false;
const trail: {x:number;y:number;z:number}[] = [];
Need x position maybe xPos=0, z=0. Use vx horizontal. We can use x coordinate. z=0. Trail x = xPos, y=PAD_TOP+alt, z=0. Maybe slight z? no.

Thrust:
function getMass(t) { if t>=BURN return DRY; return M0 + (DRY-M0)*(t/BURN); } linear.
function getThrust(t,m) { if t>=BURN return 0; let T=1.3*M0*G0; const max=3*m*G0; return Math.min(T,max); } Note T constant 1.3*m0*g0 = 7,014,? 550000*9.81=5,395,500*1.3=7,014,150 N. At liftoff max=3*550000*9.81=16,186,500 so T=7.014M. As mass decreases, T constant until max? max decreases; at dry max=6.47M < T, so near end throttle limited. Good.

Pitch schedule:
if t <=10 pitch=0.
else if t<150: pitch = 0.5 * smoothstep? Requirement after 10 starts grow reaching about 0.5 at 150, never decreases. Could use smoothstep((t-10)/140)*0.5. At t=150 0.5. After 150 maybe continue? "reaching about 0.5 rad at 150 s, and it never decreases." Could keep 0.5 after 150. Or continue slowly? Use min(0.5, ...). Never decreases. At t>150 0.5. Good. But gravity turn maybe should continue? Requirement about 0.5 at 150. Use 0.5 max. Fine.

EOM:
At each substep h=alt, m, T, pitch.
aThrust = T/m.
ax = aThrust * sin(pitch)
ay = aThrust * cos(pitch) - g(h)
But gravity only vertical. No drag. Integrate semi-implicit Euler:
vx += ax*dt; vy += ay*dt; x += vx*dt; alt += vy*dt.
Need net vertical acceleration state acc = ay. At t=0 T/m=12.75, g=9.81 => 2.94 m/s². Good.
Clamp alt>=0: if alt<0 { alt=0; if(vy<0) vy=0; } x can.
Mass linear with simTime. Need substep uses current time. For each substep, advance time. Need pitch at current time. At t after burn thrust zero. Gravity. If alt falls? no.
Fixed substep at most 0.02. step(dt): if dt<=0 return? Need any dt. Use while remaining>1e-9, h=Math.min(0.02, remaining). But if dt huge (e.g. 100s) loops 5000, okay. At speed 30 and delta 1/30 -> 1s -> 50 substeps. Fine. At tab resume delta clamped 1/30. Good.
Need append trail once per step() call, after advancing. If dt=0? "one per step() call" maybe even zero? Could append if dt>0? Requirement one per step call. We'll append always? If step(0) called, append duplicate. Fine. But reset then first render step. Use if dt>0? To satisfy, append at end regardless. But if paused no step. We'll append if dt>0? Hmm. "trail: array ... one per step() call" means each call. We'll append even if dt=0 maybe. But step(0) not typical. Use if (dt > 0) maybe violates. Better append always. But if dt negative? ignore? We can if dt<=0 return? Then no. I'd implement if (!Number.isFinite(dt) || dt <= 0) return; This means not one per call for invalid. Fine.
Need speed state. speed getter? state returns current value. Compute currentSpeed(): if viewerSpeed !== null return viewerSpeed; return simTime < 10 ? 1 : 10. But reset clears viewer choice. When simTime crosses 10, speed changes. If viewer chose 1 at t=5, remains 1. If no choice, at t>=10 becomes 10. Good.
setSpeed(x): viewerSpeed=x.
reset(): simTime=0; alt=0; vx=0; vy=0; x=0; pitch=0; acc=...; trail.length=0; viewerSpeed=null; paused=false? Requirement reset time 0, rocket on pad, trail emptied, clears choice. Should paused remain? Probably reset unpause? Not specified. Could set paused=false. But if paused true, render loop won't step. Reset should maybe unpause. Do.
Need state speed returns current value. state acc net vertical acceleration at current. At t=0 before step, acc maybe initial? Compute initial? Set acc = T/m0 - g0 = 2.943. But after reset, state acc should maybe 0? Requirement net vertical acceleration. At liftoff with thrust, 2.94. Set initial. Or compute in state? Could compute current acceleration from current t/m/pitch. But state should reflect. We can function computeAccel. At reset set acc = (1.3*m0*g0)/m0 - g0 = 2.943. Good.
state speed total = sqrt(vx²+vy²). vel maybe vertical? Requirement state {t, alt, vel, acc, pitch, speed}. Ambiguous vel likely vertical velocity, speed total. Use vel=vy, speed=total. Good.
Need pitch in state.

Need visual update from state. Use rocket group position. But state alt is above pad. rocketGroup.position.set(x, PAD_TOP+alt, 0). rotation.z=-pitch. Need plume scale based on throttle and altitude. Need get thrust fraction? Could expose? Not in state. We can compute from simTime/mass. Use internal function. For visuals, if t<BURN and thrust>0. Plume intensity. At t>=BURN, no plume. Need after burn maybe engine off. At 200s, rocket high. Good.

Need speed of simulation and camera. Render loop:
let last = performance.now();
renderer.setAnimationLoop(() => {
 const now=performance.now(); let delta=(now-last)/1000; last=now; delta=Math.min(delta,1/30); // requirement calls step(min(delta,1/30)*speed). Use raw delta? They say render loop calls step(min(delta,1/30)*speed). So compute delta = Math.min((now-last)/1000, 1/30). Then if !paused step(delta * currentSpeed()). But step itself uses substeps. Need if paused no step. Update visuals with real delta? Use delta maybe. Camera smoothing with delta*? If speed high, camera should follow. Use real delta clamped. For particles use delta * (paused?0: maybe speed?); but if speed 30, particles should move faster? Could use simDelta = delta*speed. But visual particle update with large dt maybe. Use particleDt = Math.min(delta * (paused?0:1), 0.05) * (speed? maybe). Hmm. For liftoff real time speed 1. At speed 10, steam should evolve faster? It might be okay to use real delta for particles. But if rocket ascends fast, steam left behind. Use real delta. Camera smoothing with real delta. Need if paused, camera still? maybe.

Need call step only if !paused. If paused, no. But still render. Need update visuals each frame from state. Use elapsed for flicker. Use clock? Use performance. Use elapsed += delta maybe. Use elapsed real. For shader time.

Need ready after first frame rendered. Set in animation loop after composer.render? Use let firstFrame=true; after render if firstFrame { (window as any).__ready=true; firstFrame=false; }. Need ensure first frame rendered. Good.

Need resize. window resize update camera aspect, renderer size, composer size, bloom resolution. Also renderer pixel ratio maybe min(devicePixelRatio,2). Need set size. Use window.innerWidth/innerHeight.

Need no external assets. Canvas textures okay. No network.

Need strict TS. Need type issues. Let's plan code carefully.

Potential issue with `window as any` okay. Need no unused? tsc noUnused? Not specified, strict doesn't include noUnused. Fine.

Need imports. `three/addons/...` types available if @types/three? In modern three package includes types? Usually yes. Use.

Need create renderer:
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
Need body margin 0? CSS via JS. Set body style margin 0, overflow hidden, background black. Canvas display block.

Scene:
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xb9d4e8, 0.00004);
Camera: PerspectiveCamera(55, aspect, 0.1, 20000000). position initial.
Need logarithmic depth. Good.

Sky:
Create sphere geometry radius maybe 9,000,000? If camera far 20M. But sky sphere centered on camera. If radius 9M, stars at 8M? Need depth. But if sky sphere is centered at camera and radius 9M, it will be beyond far? far 20M. Good. However ground/Earth at 6,371km radius; sky sphere radius 9,000km > Earth. At ground, sky sphere encloses. At 100km, camera at 6471km from center; sky sphere centered camera radius 9000km, encloses. Fine. But depth precision with log. Use radius 8,000,000. Stars radius 7,000,000. But stars as Points with size attenuation false. Need positions on sphere radius 7,000,000. Camera far 20M. Good. But Points positions relative to camera? If starfield group position follows camera, local positions radius 7M. Add to scene. It will be at camera. Need update position each frame. At ground, stars opacity 0. At high, visible. But depthTest false, renderOrder maybe 2. Sky sphere renderOrder -1? Need sky rendered behind. Use skyMesh.renderOrder=-1000; material depthWrite false, side BackSide. Stars renderOrder=-999? If depthTest false, they draw over sky but also over Earth? At high, stars should be behind Earth. If depthTest false, stars would overlay Earth, bad. Need depthTest true? Stars at 7M, Earth at 6.4M, so Earth closer, depth test hides stars behind Earth. But sky sphere at 8M, stars at 7M in front of sky. Good. Use depthTest true, depthWrite false. But sky sphere depthWrite false. Stars depthTest true. At ground, Earth/ground occlude. Good. Need stars visible above horizon. Points on full sphere; lower half behind Earth. Fine. Use transparent opacity uniform? PointsMaterial opacity can update. But per star brightness? Use PointsMaterial with vertexColors maybe. Use size 2.5, sizeAttenuation false, transparent true, opacity 0, depthWrite false. At high opacity 1. Need stars clearly visible. Use 3000. Could use two layers sizes. Fine.

Sky shader:
const skyUniforms = { uAltitude: {value:0}, uSunDir:{value: sunDir.clone()}, uTime:{value:0} };
vertex:
varying vec3 vDir;
void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }
But if sphere centered at camera and modelView includes camera, position local. vDir local. Good. Need if sphere follows camera but no rotation. Fine.
fragment:
uniform float uAltitude; uniform vec3 uSunDir; uniform float uTime;
varying vec3 vDir;
float hash...
void main(){
 vec3 dir=normalize(vDir);
 float h=clamp(dir.y,-1.0,1.0);
 float altKm=uAltitude/1000.0;
 float atm=exp(-altKm/22.0);
 // base gradient
 vec3 zenith=vec3(0.06,0.28,0.68);
 vec3 horizon=vec3(0.62,0.78,0.90);
 float grad=pow(1.0-max(h,0.0), 3.0);
 vec3 col=mix(zenith,horizon,grad);
 // sun glow
 float sun=max(dot(dir,normalize(uSunDir)),0.0);
 col += vec3(1.0,0.75,0.45)*pow(sun, 350.0)*2.0;
 col += vec3(1.0,0.85,0.65)*pow(sun, 8.0)*0.15;
 // haze near horizon
 col = mix(col, vec3(0.72,0.82,0.90), smoothstep(0.15,-0.05,h)*0.5);
 // fade to black
 col *= atm;
 // maybe add blue at high? no
 gl_FragColor=vec4(col,1.0);
}
Need tone mapping? ShaderMaterial not tone mapped by default? ShaderMaterial toneMapped true? It may apply? In three, ShaderMaterial has toneMapped true? Output may be tone mapped if renderer. But custom shader gl_FragColor linear? We can set colors. Fine. Need sky not affected by fog. material fog false.

But at altitude 100km, atm=exp(-100/22)=0.0105, nearly black. Stars opacity smoothstep(70,100). Good. At 70, atm .041, dark blue. Stars start. At 100, black.

Need sun direction. Directional light position maybe (-0.4,0.8,0.3) normalized. Sky sun. Use sunDir = new THREE.Vector3(-0.5,0.75,0.4).normalize(). DirectionalLight position = sunDir*5000. But shadow camera near pad. If light position 5000, target 0. Shadow camera bounds. Fine. Need target added? DirectionalLight target default (0,0,0). Add target? not necessary but target must be in scene? Default target at origin. Add scene.add(light.target) maybe.

Lighting:
const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a3a, 0.8); scene.add.
const sun = new THREE.DirectionalLight(0xfff2dd, 3.0); sun.position.copy(sunDir).multiplyScalar(1000); sun.castShadow=true; shadow map 2048; camera left/right/top/bottom ±120; near 1 far 3000; bias -0.0005. scene.add(sun); scene.add(sun.target).
Need as rocket ascends, sun shadow not follow. Fine.
Maybe ambient 0.2.

Ground:
createGroundTexture(): canvas 1024. Fill base #5b6b3a. Add noise pixels. Use ImageData for performance. For each pixel random green/brown. Add scrub dots. Use CanvasTexture, wrap Repeat, repeat.set(40,40), colorSpace SRGB, anisotropy maybe renderer.capabilities.getMaxAnisotropy. Need texture. Ground plane 40000x40000 at y=-0.05 rotated -PI/2. MeshStandardMaterial map, roughness 1. receiveShadow. But plane huge with repeat 40 means each tile 1000m. Good. Need land only? Ocean overlays. Use ground plane.
Ocean: PlaneGeometry(40000,20000) at y=-0.02, z=-10250? Rotated. Material MeshStandardMaterial color 0x1f5f8b, roughness 0.25, metalness 0.1. Maybe add shader waves? Could use MeshStandardMaterial with normal? No external. Could create canvas normal? Not necessary. Add slight vertex displacement? Plane segments 100x50, animate? Could use ShaderMaterial but PBR. Keep. Add a lighter shallow strip near coast: plane 40000x300 at z=-400? color 0x3f8fb0. Beach: plane 40000x60 at z=-220 color sand. Need coast. Land ground extends. Ocean starts z=-250. Beach at z=-220. Good.

Roads: create dark planes/boxes. Use BoxGeometry(8,0.1,3000) etc. Place around. Add road from pad to south? Use MeshStandardMaterial dark gray. Maybe two roads crossing. Use boxes at y=0.06. Add road markings? not necessary.
Buildings: low boxes around at distances 200-1000, colors gray/white, roofs. Use groups. Maybe 20. Use deterministic random. Avoid pad. Add some with shadows. Use BoxGeometry. Low.
Vegetation: InstancedMesh of IcosahedronGeometry(1,0) or ConeGeometry. 600 instances. Place random in annulus 100-3000, avoid roads? Not critical. Color variations via instanceColor. MeshStandardMaterial vertexColors? InstancedMesh setColorAt. Need material vertexColors? For instanceColor, material uses instanceColor automatically? In three, InstancedMesh instanceColor with material vertexColors? I think setColorAt creates instanceColor attribute and shader uses if defined, no need vertexColors? Actually material.vertexColors maybe false; instanceColor is used if present? Three supports instanceColor. Use MeshStandardMaterial({color:0xffffff, roughness:1}). setColorAt. Need update. Place y scale. Cast shadow maybe false for perf. Receive. Add some taller palm-like? Could use cone. Fine.

Pad:
concrete texture. Function createConcreteTexture. Use canvas 512. Base #9a9a92, noise, cracks lines. Repeat 4. Material.
Create pad slabs. Use BoxGeometry. Add central trench dark. Add flame trench walls maybe. Add launch mount: a square ring? Rocket sits on mount at y=2.2. Add four hold-down clamps? Simple.
Flame trench: dark box at y=1.9? Actually opening. Add trench floor at y=0.2 dark, and side walls. Add deflector wedge? Use BoxGeometry rotated. Maybe.
Pad top y=2.0. Rocket base at y=2.2? If pad top 2.0, rocket group y=2.2? Let's set PAD_TOP=2.2. Pad slabs height 2 centered y=1 -> top 2.0. Add launch mount ring height 0.4 top 2.4. Rocket base at 2.4? State alt above pad top? Simpler PAD_TOP=2.4. Pad top 2.0 plus mount 0.4. Rocket base y=2.4. State alt=0. Good.
Rocket group y=PAD_TOP+alt. Nozzles bottom at local 0. Good.
Flame trench opening. Exhaust goes down. Add trench interior dark.

Tower:
createLatticeTower(x,z,height,width). Use group. Material metal. Use addBeam helper. Need maybe 4 legs, horizontal rings every 6m, diagonals. Use BoxGeometry(0.35, length,0.35) oriented. Function beamBetween(a,b,thickness,mat): create BoxGeometry(thickness, length, thickness), position midpoint, quaternion setFromUnitVectors(Y, dir). But BoxGeometry length along Y. Good. Add to group. For many beams, each mesh. ~4 legs (segments maybe one long) + levels 14*4 horizontal + diagonals 14*4 = 120. Fine.
Tower at x=-12,z=0, width 7, height 82. Add umbilical arms at y 20,40,60 extending to rocket x=0. Use boxes. Add white room? maybe.
Lightning masts: createMast(x,z,height). 3 legs? Use 4 legs tapered from base width 4 to top 0.5. Height 120. Add cross braces every 10. Use beamBetween. Add top sphere? no. Add wires: use Line from top to ground anchors? Maybe. Use LineBasicMaterial transparent. Add 3 masts at (-70,-50), (70,-50), (0,80). Camera at z=75 might be near mast. Fine.

Rocket build:
Need materials. White PBR: MeshStandardMaterial color 0xf2f2f0, roughness 0.45, metalness 0.05. Dark: 0x2a2a2e. Nozzle: 0x3a3a3a metalness .8 roughness .35.
Body cylinder: CylinderGeometry(1.85,1.85,45,32,1,false). Position y=28.3. cast.
Interstage: cylinder height 5 at 53.3 dark. Add ring details: torus? Use CylinderGeometry slightly larger radius 1.9 height 0.4 at y=50.8 and 55.8, dark.
Second stage: cylinder height 9 at 60.3 white.
Fairing: LatheGeometry points. Need points from y=0 to 5.2. Use Vector2(radius, y). LatheGeometry(points, 32). Position y=64.8. But LatheGeometry rotates around Y, points x radius, y height. Good. Material white. Add a seam ring at 64.8.
Nose tip maybe.
Engine section: cylinder radius1.85 height4 at y=3.8 dark. Add nozzles: 9. Nozzle geometry CylinderGeometry(0.28,0.48,1.6,12,1,true). Position y=0.8? Nozzle extends from y=0 to1.6. Engine section starts y=2.0. Place nozzle center y=0.8, top 1.6, gap. Add inner glow? maybe.
Need engine nozzles visible. 8 around radius 1.1, center. Use group. Add small cylinders.
Markings: create canvas texture. Use PlaneGeometry(2.6,7) at z=1.86, y=32. Need plane normal +z. Material MeshStandardMaterial map, transparent true, roughness .5, polygonOffset maybe. Add. Also on -z? Add clone rotated PI. Maybe.
Flag canvas: 512x1024 transparent. Draw US flag at top (width 400 height 210) with stripes and blue canton stars. Draw "FALCON 9" vertical? Canvas text. Use ctx.font = 'bold 90px sans-serif'; fillStyle #222; save translate rotate? Draw letters vertically? Simpler draw "FALCON" and "9" horizontally at y 400, 520. Plane 2.6x7. It will show. Add "SPACEX" small. Need no external fonts; canvas uses system. Fine.
Could also add dark band around body at y=50.8.

Rocket group add all. Need cast shadows. Traverse set castShadow/receiveShadow.

Plume:
Create group. Need shader materials. Use CylinderGeometry(1,1,1,16,1,true) with top/bottom? CylinderGeometry(radiusTop, radiusBottom, height). We want narrow at top (nozzle) and wide at bottom. radiusTop=0.6, radiusBottom=2.5, height=1. But if scaled y length, radii scale? We can set geometry with height 1 and scale (width, length, width). But radius top/bottom fixed. Use unit cylinder radiusTop=0.35, radiusBottom=1.0, height=1, openEnded. Scale x/z by width, y by length. Position y=-length/2. But geometry centered at 0; top at +0.5, bottom -0.5. If scale y length, top at +length/2. Need top at y=0 (nozzle). Position y=-length/2. Good. But radius top at y=0. Use.
ShaderMaterial additive, transparent, depthWrite false, side DoubleSide? For volumetric, side DoubleSide. Uniforms uTime, uIntensity, uColorCore, uColorOuter. Vertex pass vUv, vPos. Fragment:
float edge = smoothstep(0.0,0.15,vUv.y)?? Cylinder UV y from 0 bottom to1 top? Need gradient. Use vUv.y. We want bright near top (nozzle) and fade bottom. Actually plume extends downward; top at nozzle y=0, bottom far. vUv.y maybe 1 at top? Three Cylinder UV v=0 bottom? I think v=0 at bottom? Need not exact. Use local position y normalized. Pass vLocalY = position.y (before scale? geometry y -0.5..0.5). Top +0.5. Use vY = position.y +0.5 (0 bottom,1 top). Fragment alpha = smoothstep(0.0,0.2,vY) maybe bright top, fade bottom. Color mix outer orange at bottom, core white at top. Add mach diamonds: stripes = 0.5+0.5*sin(vY*60.0 - uTime*20.0); add. Use additive. Need output >1 for bloom. gl_FragColor = vec4(col * intensity, alpha * intensity). Additive blending uses alpha? With AdditiveBlending, src alpha? Use blending Additive, transparent true, depthWrite false. Color.
Core: narrower cylinder with white-yellow shader, length 0.7 of outer, width 0.4. Outer orange. Add point light.
Need plume scale update: length = base 18 + alt factor? At ground 20, at 10km 60, at 100km 150? "grows longer and wider as air thins". Use length = 18 + Math.min(alt/1000,100)*0.8? At 100km 98. Maybe 18+altKm*1.2 capped 180. Width = 1 + altKm*0.02 capped 4. Use intensity based on throttle. At t>=200 no plume. Set visible false.
Need flicker light intensity = (throttle? 8? physically) PointLight color 0xffb060, intensity 2000? Three r155 physically correct lights? PointLight intensity in candela. Use 5000, distance 300, decay 2. At pad, lights. Flicker. Add to rocket group at y=-2? If child, moves. Good. Maybe two lights? one.
Need steam particles spawn when thrust and alt < maybe 2000. Use world positions. Need if rocket high, no steam. Spawn from trench at pad. Use particle system.

Particle system details:
const MAX_SMOKE=600;
positions Float32Array(MAX*3), velocities Float32Array, life Float32Array, maxLife, sizes, alphas.
Initialize life=0, positions far? Set alpha 0.
ShaderMaterial:
uniforms maybe uPixelRatio? gl_PointSize = aSize * (uScale / -mvPosition.z); uScale maybe 300? Need size in world units. If aSize 10m at distance 100m, gl_PointSize = 10 * (screenHeight/2 / tan(fov/2) / 100). For 1080, factor ~ 1000/100=10 =>100px. Use uScale = window.innerHeight * 0.5 / tan(fov/2) maybe update on resize. Simpler uniform uScale = 600.0. aSize in meters. gl_PointSize = aSize * uScale / max(1.0,-mvPosition.z); clamp 1..200. At distance 100, size 20 ->120px. Good. Update uScale on resize = innerHeight / (2*tan(fov/2))? Actually projection: point size pixels = size * (screenHeight/2) / (tan(fov/2)*distance). So uScale = screenHeight/(2*tan(fov/2)). Use. Set uniform.
Vertex:
attribute float aSize; attribute float aAlpha; varying float vAlpha; varying float vSeed;
void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0); gl_PointSize = clamp(aSize * uScale / max(1.0,-mv.z), 1.0, 300.0); gl_Position=projectionMatrix*mv; vAlpha=aAlpha; vSeed=aSeed; }
Fragment:
varying float vAlpha; varying float vSeed;
void main(){ vec2 p=gl_PointCoord-0.5; float d=length(p); if(d>0.5) discard; float soft=smoothstep(0.5,0.05,d); float n=0.75+0.25*sin((p.x+p.y)*20.0+vSeed*10.0); gl_FragColor=vec4(vec3(0.92,0.93,0.95), soft*vAlpha*n); }
Need normal blending, depthWrite false, transparent true. Maybe color gray. Use `THREE.NormalBlending`.
Need update attributes each frame. positions, alphas. aSize maybe static per particle but can grow. Update aSize too? We can update size attribute. Use dynamic.
Spawn:
let smokeAccumulator=0. In updateSmoke(dt, simTime, state): if thrust active and alt<3000: rate = 80 per second? At 60fps spawn ~1.3. Need many. Use accumulator += dt*120; while >=1 spawn. At speed 30, dt real small, but sim time fast. Use real dt. Could use simDelta? If speed 30, rocket leaves quickly; steam should billow. Use real dt. Rate 150/s. 600 max. Each life 6-12s. Good.
Spawn position: choose side = random ±1; x = side*(6+rand*4); y=PAD_TOP+0.5+rand*2; z=(rand-0.5)*40; velocity x=side*(8+rand*20), y=1+rand*4, z=(rand-0.5)*8. size=8+rand*15. life=5+rand*8. alpha initial .5. As age, alpha = (1-age/life)*0.55, size grows. Position += vel*dt; vel.y += 0.5*dt? buoyancy; vel.x *= drag; z. Need roll sideways then rise. Use age. At age > 1, vy increases. Use simple.
Also spawn at rocket base when low? Exhaust steam. Maybe.
Need update all particles. For dead, alpha 0. Use arrays. Need mark attributes needsUpdate. Use geometry.setDrawRange(0,MAX) all. Fine.
Need smoke visible at liftoff. Particle positions world. If camera moves, okay.
Need contrail puffs? Could use separate Points with smoke texture? Maybe use same smoke system? But smoke only low. For high contrail, use line and maybe a second particle system with white puffs spawned along trail at high altitude. Requirement contrail stays and drifts slowly. We can create `contrail` Points with 1000 particles, spawn at rocket position when alt>8000 and thrust? Actually after burn? Contrail from trail. Could spawn at rocket every 0.2s sim? But render speed. Simpler use trail line plus add drifting offset in shader. Let's implement line with custom ShaderMaterial to drift.

Trail line:
Need dynamic BufferGeometry. Use positions from trail. Could create `trailPositions = new Float32Array(MAX_TRAIL*3)` and geometry with drawRange. Update when trail length changes. Use LineBasicMaterial? To drift, custom ShaderMaterial with attribute aAge? We can compute age from index? Need time. Use uniform uTime, attribute aIndex. Vertex:
attribute float aIndex; uniform float uTime; varying float vAlpha;
void main(){
 vec3 p=position;
 float age = max(0.0, uTime - aIndex*?); // not actual.
 p.x += sin(aIndex*0.1 + uTime*0.1)*0.5;
 p.z += cos(aIndex*0.13 + uTime*0.08)*0.5;
 vAlpha = 0.35;
 gl_Position=...
}
But line width 1. Need visible. Could use `THREE.Line` with LineBasicMaterial color white transparent opacity 0.55. Drift not necessary. Add contrail puffs as Points spawned from trail points with drift. But many. Maybe enough.

Alternative use `Line2` addon for thick line. Import Line2, LineMaterial, LineGeometry from addons. But more complexity. Could use `THREE.Line` with linewidth ignored. At high altitude, contrail thin but visible against sky. Add a Points cloud of white soft sprites along trail with size 20, opacity .2. Use same smoke shader but separate geometry. We can create `contrailPoints` with positions from trail every N points, update. But trail points one per step; at speed 30 many. Use all maybe. Points size 15m. At distance camera 80m, huge. Need size 5. Use a separate ShaderMaterial with white. But could reuse smoke material? Need separate. Simpler create `trailLine` and `trailPuffs` Points with PointsMaterial map=smokeTexture? Need texture. We can create radial canvas texture for puffs. But no external. Use CanvasTexture. PointsMaterial size=8, map, transparent, opacity .25, depthWrite false, sizeAttenuation true. Update positions from trail every frame maybe. But 1000 points. Fine.
Need contrail drift slowly: update puff positions with age? Could store separate visual positions. But line from trail. We can add slight sinusoidal offset in shader for puffs. Maybe overkill.

Maybe implement trail as a ribbon mesh with width and soft alpha. But line okay.

Need update trail geometry each frame if length changed. Since step appends, track lastTrailCount. If length > capacity, recreate. Use BufferAttribute. For line, positions. For puffs, sample every 5th point? Need update. Could use same positions but Points. Use all points? At 30x, step calls per frame ~1, trail grows 60/s, after minutes thousands. Fine. Points 5000 okay. Use drawRange.
Need trail line material with vertexColors? no.

Contrail should be white and visible. Use `LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.55, depthWrite:false})`. Add `trailPuffs` PointsMaterial with map=createSoftCircleTexture(), color white, size 12, transparent, opacity 0.18, depthWrite false, sizeAttenuation true. But size 12m at 80m distance huge; maybe 4. Use size 6. At high altitude, puffs. Need update positions with slight drift? Could offset in shader? PointsMaterial no. Could update positions each frame with sin based on index and elapsed, but then not exactly trail. Accept. But requirement trail drawn from trail points. Line is. Puffs decorative.
Need if trail length 0, drawRange 0.

Need update rocket orientation and plume. Need camera. Need sky altitude from rocket alt or camera? Requirement drive sky from rocket altitude. Use rocket alt. Stars from rocket alt. Good.

Need Earth sphere. Build with vertex colors. Need create sphere geometry radius R, widthSegments 128, heightSegments 64. Position y=-R. But geometry centered at origin; position y=-R. Vertex colors based on local normalized position. Use simple noise:
function hash3(x,y,z)...
For each vertex, nx=x/R, ny=y/R, nz=z/R. Use fbm? Could use sin combos. Determine land if noise > 0.1. Color ocean deep blue, shallow, land green/brown, ice if |ny|>0.85. But local top at y=R (north pole) would be ice if using ny. The pad at top of sphere would be ice! Bad. Since sphere top is launch site, we don't want ice at top. Use latitude relative to equator? The top is north pole. Could rotate Earth sphere so launch site at equator? Or color based on x,z noise and not poles. Use no ice or only at y<-? Simpler no ice. Use noise on nx,nz. Top area land green. Good. At high altitude, Earth below mostly ocean/land. Use vertex colors:
let n = Math.sin(nx*12.3+nz*7.1)*0.5 + Math.sin(nx*23.7-nz*19.3)*0.25 + ...
if n>0.15 land green else ocean blue. Add variation. Since top local x,z small, n maybe. Fine.
Material MeshStandardMaterial vertexColors true, roughness 1, metalness 0. Need receiveShadow false. It will be lit. But at high altitude, sun. Add atmosphere sphere radius R+60000? BackSide additive shader with rim. Could add. But sky black. A blue rim around Earth. Use ShaderMaterial with BackSide, transparent, blending Additive, depthWrite false. Vertex pass normal, view. Fragment intensity pow(1-dot(normal,view),3). But sphere huge. Add. Need not obscure. Could skip.

Need aerial perspective on Earth? Fog affects. Fine.

Need local ground hidden at high? Not necessary. But Earth sphere at y=0 and ground plane at y=0; z-fighting near pad. Ground plane at y=0.02, ocean at 0.03. Earth sphere surface at y=0. At pad, ground plane above. At distance, sphere curves below, ground plane flat above, could look like floating plane at high altitude. But at high alt, local plane 40km across, from 100km it's small. Fine.

Need camera near rocket at high. At alt 100km, camera offset 80m. Looking at rocket. Earth horizon visible. Need camera far 20M. Sky sphere follows camera. Stars. Good.

Need camera smoothing. Use desired position and target. At low:
const padCamPos = new THREE.Vector3(55, 9, 78);
const padLook = new THREE.Vector3(0, PAD_TOP+35, 0);
At t<10 and alt<80? Use fixed. Once alt > 85 (tower height) switch. But rocket at t maybe 20? Let's estimate. T/W 1.3, acceleration ~2.94 increasing. At 10s alt ~150m? Actually a~3, alt 150. It clears tower quickly. Requirement "once rocket clears tower viewer travels with it". Use alt > 90. At t~8? alt ~100. But speed 1 until 10. Camera fixed looking up. At alt>90 switch. Smooth.
Chase offset: Need within 100m. Use offset (35, 18, 55) length 68. But if rocket pitches, camera should maybe behind. Use world offset. At high, to see coast and curve, camera should be above/side. Use offset (45, 25, 65) length 83. Look at rocket center y+35. But if camera is 25m above base and rocket 70m, looking at center. Good. Need see plume below. Maybe offset (40, 10, 60) length 73, look at y+30. At high, Earth below. Use.
Smooth: camera.position.lerp(desired, 1-Math.exp(-delta*2.5)); lookTarget.lerp(desiredLook, ...). camera.lookAt(lookTarget). At initial set directly to padCam. Need if reset, camera maybe reset? Could set camera to pad. Reset should maybe camera. Do in reset? But reset defined before camera? We can have reset function call resetCamera flag. Simpler in animate if simTime<0.1 and first? Not necessary. But reset should show pad. Set camera position in reset via function? Need camera defined before rocket API? We can define API after camera. Use `let cameraResetRequested=true`; reset sets true. In animate if true set camera. Or directly camera.position.copy(padCamPos); lookTarget.copy(padLook). But reset function closure can access camera. Define after camera. Fine.

Need speed buttons. Create overlay:
const ui = document.createElement('div'); style. Use textContent. Buttons. Need pointer events. Add event listeners. Keys. Need `window.addEventListener('keydown', ...)`. Key '1','2','3'. Also maybe 'p' pause? Not required. Could add. But if pause, render loop not step. Need maybe button? no.
Need reset clears viewer choice. If reset button? Not required but could add. Add "RESET" button maybe. But requirement three buttons. Additional okay? Maybe keep three plus reset? Could be okay. But "keys 1,2,3 (and three buttons)" implies exactly three speed buttons. Add reset maybe not. Avoid extra? Could add small reset link? Not necessary.
Need overlay show speed and mission data. Use innerHTML? We can create div with spans. Simpler `overlay.textContent = ...` each frame. But buttons separate. Use a container. Need CSS. Use `document.body.appendChild(ui)`. The page has no other HTML but dynamic okay. Need canvas appended. Order: renderer canvas then UI. CSS position fixed. Buttons.

Need speed state update. `let viewerSpeed: number | null = null;` `function currentSpeed(){ return viewerSpeed ?? (simTime < 10 ? 1 : 10); }` But if viewer chose 1, at t>10 remains 1. If viewer chose 10 at t<10, speed 10. Good. Reset sets null. `state().speed` current. `setSpeed` sets viewerSpeed. Need if speed choice 1/10/30. Buttons active maybe update class. Could update.

Need paused. `const rocket = { paused:false, trail, reset, step, state }`. But paused property must be mutable. If object literal with paused false, external can set. Render loop reads rocket.paused. Good. Need methods use closure. `window.__rocket = rocket`.
Need trail same array object. `const trail: TrailPoint[] = [];` reset `trail.length=0`.
Need state returns new object. `speed: currentSpeed()`.

Need step substeps and trail append. Need if dt huge and speed? step uses dt. At end append. Need if paused? step can be called externally even paused? It advances. Fine.
Need `step(dt)` any dt. Use `if (!Number.isFinite(dt) || dt <= 0) return;` But requirement one per step call. Hmm. Could append even if dt<=0? Maybe not. Use if dt>0. Fine.
Need fixed substep at most 0.02. Use `const MAX_SUB=0.02; let remaining=dt; while(remaining>1e-9){ const h=Math.min(MAX_SUB, remaining); integrate(h); remaining-=h; }`. Floating. Good.
Need mass at current simTime. In integrate, use t before increment. At t=0, mass m0. After burn, dry. Thrust zero after burn. At t exactly 200, zero. Good.
Need pitch schedule uses t. At t=10 exactly 0. After. `const u = THREE.MathUtils.clamp((t-10)/140,0,1); pitch = 0.5 * (u*u*(3-2*u));` This reaches 0.5 at 150. Never decreases. Good. But if t<10 pitch 0. If t>150 0.5. Good.
Need horizontal acceleration. `ax = (T/m)*Math.sin(pitch)`. `ay = (T/m)*Math.cos(pitch) - g`. Integrate. Need if alt below pad clamp. At liftoff, if computed alt negative due to? no. If after burn falls? no.
Need x position. Use `xPos += vx*h`. z=0. Could also have z? no.
Need `acc` net vertical acceleration at current after integration? Set `acc = ay` from last substep. At reset initial. If dt=0, state acc maybe previous. Fine.
Need state alt maybe max(0, alt). vel vy. speed sqrt(vx²+vy²). pitch.
Need trail point y = PAD_TOP + alt. x=xPos, z=0. But if rocket group origin at base. Good.
Need update visuals:
`const st = rocket.state();` But calling state each frame creates object. Fine. Or use internal getters. Use `getState` internal. But state returns. Use `const s = getState();` internal. Need speed. We'll define `function getState()`. `rocket.state = getState`.
Update rocketGroup.position.set(xPos, PAD_TOP+alt, 0); rotation.z = -pitch. Need if xPos large, camera follows. At high, x maybe? With pitch 0.5 and thrust, horizontal velocity grows. At 200s, x maybe tens km? Let's estimate. After 10s, horizontal acceleration ~T/m sin pitch. At 150 pitch .5, a~? T/m maybe 10, sin .5=.48 =>4.8 m/s². Over 140s, vx ~300 m/s, x ~20km. At 200, x maybe 40km. Camera follows. Earth sphere. Fine. Trail x up to 40km. Ground plane 40km. At 100km alt, x maybe? After burn, vx ~? 400 m/s, 1000s ->400km. But flight lasts minutes; at 30x, 200s burn in 6.7s real, then coast. Could go far. Ground plane 40km may be left. Earth sphere. Camera far. Fine.
Need sky altitude from rocket. At 100km. Stars. Good.

Need plume orientation. Rocket group rotation. Plume group child. Need if rocket rotates, plume rotates. But plume should point opposite thrust, which is along rocket axis. Good.

Need camera chase relative to rocket position but not rotation. At high, camera offset world. If rocket moves x, camera follows. Need look at rocket. At low fixed. Smooth. At transition, camera may be far from desired; lerp. Need if speed high, camera lag. Use factor 1-exp(-delta*4). At 30x, rocket moves fast; camera may lag >100m. Requirement within about 100m. Need stronger follow at high speed. Use desired camera and lerp with factor 1-exp(-delta*8) maybe. At 30x, rocket speed 300m/s, per frame 10m at 60fps? Actually sim 0.5s per frame? delta 1/60*30=0.5s, rocket moves 150m per frame. Camera lerp 8*0.016=0.12, lag huge. Need camera snap? To stay within 100m, use direct set at high speed? Smooth but must follow. Could compute camera desired and set with high factor based on speed. Use `const follow = 1 - Math.exp(-delta * (6 + currentSpeed()*0.5));` At speed30 factor 1-exp(-0.016*21)=0.28, still lag. Rocket moves 150m per frame, lag ~400m. Not within 100. Need camera position relative to rocket directly at high speed, with smoothing only orientation? Requirement smooth camera motion. Could use camera offset and lookAt with damping, but at high time scale, direct follow is necessary. We can set camera position to desired each frame once chase, but smooth look target. That is smooth because rocket motion itself smooth? At 30x, jumps but okay. Or use a chase camera that is always at desired offset, no lag. At transition, lerp for first seconds. Once chase active, set position = rocketPos + offset (maybe with slight smoothing of offset). This keeps within 100. Use `if (chaseBlend > 0.99) camera.position.copy(desired); else lerp`. But at transition, smooth. Need camera motion smooth. The rocket moves smoothly in sim, at 30x still. Good.
Could use `camera.position.lerp(desired, 1 - Math.exp(-delta*20))` at high speed, lag ~? factor .27, still. Better direct. Use chaseBlend based on alt: `chase = smoothstep(80, 120, alt)`. If chase>0.999, copy. Else lerp. At alt>120 direct. At t around 10, alt maybe 150, direct. Transition quick. Smooth enough.
Look target: direct look at rocket center plus maybe. Use lookTarget.lerp with factor. At high speed, look target lag but camera looks behind? Use direct lookAt rocket center when chase. At low, fixed look. Use `camera.lookAt(lookTarget)`. If direct, target = rocket center. Smooth orientation? Rocket moves, camera follows. Fine.
Need at high altitude, camera offset maybe rotate with rocket? If rocket pitches, camera world offset fixed. Fine.
Need camera near plane 0.1, far 20M, log depth. Good.

Need update sky position to camera each frame. `skyMesh.position.copy(camera.position);` Stars group position copy camera. But stars should not move with camera? If group follows camera, stars fixed relative to camera, no parallax. Good. Need sky sphere follows camera. But if sky sphere is centered at camera, local position direction. Good.
Need Earth sphere fixed at (0,-R,0). At high, camera sees. At ground, sky sphere centered camera radius 8M, Earth sphere inside. Sky sphere BackSide, depthWrite false, renderOrder -1000. It will render behind? With depthTest? If depthWrite false and renderOrder -1000, it draws first, then Earth. Good. Stars renderOrder -900, depthTest true. Sky doesn't write depth, stars draw over sky. Earth draws after? Render order default 0, so Earth after stars, depth test hides stars behind Earth. Good. But sky sphere BackSide with depthTest true? It may be occluded by Earth? Since drawn first, no depth. Fine. Set depthWrite false, depthTest false? If depthTest false, draws over? Render first. Use depthTest false, depthWrite false. Then stars with depthTest true compare against no sky depth, but Earth not drawn yet if renderOrder? Stars renderOrder -900 before Earth, depth buffer empty, stars draw everywhere including below horizon. Then Earth draws over them (depth test? Earth depth writes, but stars already drawn; Earth will cover because closer and opaque). Good. Stars below horizon covered by Earth. At high, Earth covers lower. Good. Sky first. Fine.
Need stars opacity. `starMaterial.opacity = smoothstep(70,100,altKm)` maybe. At 70 0, at 100 1. Use THREE.MathUtils.smoothstep(altKm,70,100). Note signature smoothstep(x,min,max). Good. Also maybe fade in from 60. Requirement above 70. Use 70-95.
Need sky altitude uniform = alt (m). Fragment uses km. Good.
Need fog color/density update. `const altKm = alt/1000; const fogDensity = 0.000045 * Math.exp(-altKm/18.0);` At 100km ~1.7e-7. `scene.fog = FogExp2` color maybe horizon. Update color? `fog.color.setRGB(...)` based on altitude? At high, fog color black? But density negligible. At ground pale blue. Use color 0xb9d4e8. As alt increases, maybe darken. Could set `fog.color.copy(horizonColor).multiplyScalar(atm)`? But fog color in linear? Use. Not critical. Update density.
Need renderer clear color? Sky covers. Set scene.background = new THREE.Color(0x000000). But sky. Fine.

Need Earth sphere visible at high. At ground, ground plane covers. But Earth sphere may be visible at horizon beyond ground? Ground plane 40km, Earth sphere curves below. At horizon, ocean plane 20km. Beyond, Earth sphere maybe visible as land/ocean. Good. But Earth sphere top at y=0, ground plane at y=0.02. At distance 20km, sphere drops 31m, ground plane at 0, so ground plane floats above sphere, hiding. At horizon 20km, you see edge of plane? Could look like cliff. Need larger ground/ocean planes maybe 200km to horizon. But Earth curvature drop at 200km ~3km. Plane would float. Better use Earth sphere for distant, and local ground plane only 20km. At horizon, ocean plane ends at 20km, then Earth sphere below. Could be visible as edge. Add fog to hide. At ground, fog density 0.000045, at 20km factor 1-exp(-(0.9)^2)=0.55, not fully. Increase to 0.00008: at 20km factor 0.92. Good. Use 0.00007. At 10km factor 0.39. Aerial. At 100km negligible. Set base 0.00007. Distant ocean 20km mostly haze. Good. Ground plane 40km. Fine.
Need ocean horizon behind pad. Camera at z=78 looking -z, ocean starts z=-250, extends to -20250. Horizon at 20km. Fog. Good.

Need sky sun. Sun direction maybe (0.4,0.6,-0.7)? Camera looks -z, sun behind? For nice lighting, sun from left. Use sunDir = new THREE.Vector3(-0.45,0.72,0.35).normalize(). Directional light from that. Sky sun visible maybe. Fine.

Need tone mapping and bloom. UnrealBloomPass resolution. `const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.9, 0.5, 0.85);` Add. Need OutputPass. `composer.addPass(new OutputPass());` But OutputPass may apply tone mapping and color space. Renderer toneMapping set. Good.
Potential issue: UnrealBloomPass with logarithmicDepthBuffer? okay.
Need resize composer and bloom. `composer.setSize(w,h); bloomPass.resolution.set(w,h);` Actually setSize handles. But bloomPass.resolution maybe. Use.
Need setAnimationLoop. Use `renderer.setAnimationLoop(animate);`.
Need first frame ready. In animate after composer.render. But composer.render may throw? no.

Need strict TS issues:
- `window as any` okay.
- Canvas context possibly null. Use `const ctx = canvas.getContext('2d'); if (!ctx) throw new Error...` Then ctx non-null. But inside nested functions? Use `!`.
- `document.body` exists. Script at end? In browser module, body exists. Fine.
- `performance.now`.
- `THREE.MathUtils.smoothstep` exists.
- `THREE.SRGBColorSpace` exists.
- `renderer.outputColorSpace`.
- `texture.colorSpace = THREE.SRGBColorSpace`.
- `CanvasTexture` needs `needsUpdate`.
- `InstancedMesh.setColorAt` requires `instanceColor` maybe. After set, `mesh.instanceColor!.needsUpdate = true;` But instanceColor may be null. Use if.
- `geometry.setAttribute('aSize', new THREE.BufferAttribute(...))`.
- ShaderMaterial uniforms types. Use `{ value: 0 }`.
- `Line` geometry drawRange.
- `BufferGeometry.setDrawRange`.
- `PointsMaterial` map.
- `Sprite` not used.
- `LatheGeometry` points Vector2[].
- `CylinderGeometry` openEnded.
- `MeshStandardMaterial` map.
- `DirectionalLight.shadow.camera` is OrthographicCamera; set left etc. Need cast.
- `renderer.capabilities.getMaxAnisotropy()`.
- `THREE.AdditiveBlending`.
- `THREE.DoubleSide`.
- `THREE.BackSide`.
- `THREE.DynamicDrawUsage`.
- `THREE.Float32BufferAttribute`? Use BufferAttribute.
- `geometry.attributes.position.needsUpdate` type. Use `geometry.getAttribute('position') as THREE.BufferAttribute`.
- For dynamic attributes, set usage.
- `material.uniforms.uTime.value` type any? ShaderMaterial uniforms is {[uniform:string]: IUniform}. Fine.
- `scene.fog` type Fog | FogExp2 | null. Use if (scene.fog instanceof THREE.FogExp2).
- `camera` const.
- `rocket` object type. Need define interface? Could use `const rocket = { ... }` and window any. Methods. `paused` boolean. `trail` type. `reset(): void`. `step(dt:number): void`. `state(): RocketState`. Need interface.
- `window.__rocket = rocket;` okay.
- `window.__scene = scene;` etc.
- `(window as any).__ready = true;`.

Need maybe use `THREE.MathUtils.clamp`.
Need random deterministic. Use function mulberry32. For textures and placement. Use `let seed=...; function rand(){...}`. But Math.random okay. No external. Deterministic nice. Use `function makeRandom(seed:number){ return function(){...}}`. Strict.

Need create textures. Let's detail.

createGroundTexture:
const size=1024; canvas; ctx.
base fill #5d6b3f.
ImageData: for each pixel, n = rand; base colors. But 1M pixels * random okay. Use Uint8ClampedArray. For each pixel:
const n = rand();
const g = 70 + n*50; r=45+n*40; b=30+n*30; add patches via sin? Use simple.
Set data.
ctx.putImageData.
Then draw scrub: for i<3000, x,y, radius 1-4, fill rgba(30,50,20,0.4) or lighter. Add dirt patches.
Texture wrap repeat. repeat.set(60,60) for 40km plane -> tile 667m. Good.
Need colorSpace SRGB.

createConcreteTexture:
512. base #9a9a92. ImageData noise gray. Add cracks: random lines dark. Add stains. Repeat 4,4. colorSpace.

createSoftCircleTexture:
128 canvas radial gradient white center to transparent. CanvasTexture. Used for puffs maybe. But smoke shader no texture. Contrail puffs use. Need colorSpace? No.

createMarkingTexture:
canvas 512x1024 transparent. Draw flag. Need flag: x=56,y=60,w=400,h=210. 13 stripes red/white. canton blue 160x112. stars small white dots. Text: ctx.fillStyle '#1a1a1a'; font 'bold 92px Arial'; textAlign center; fillText('FALCON',256,430); fillText('9',256,540); font 'bold 36px Arial'; fillText('SPACEX',256,620); maybe vertical. Add small "USA". Need transparent. Texture colorSpace SRGB. Material transparent. Plane. Need map alpha. MeshStandardMaterial transparent true, alphaTest 0.05? Use transparent true, depthWrite false? For decal, depthWrite false, polygonOffset. Set side FrontSide. Plane at z=1.86. Since cylinder radius 1.85, plane slightly outside. Good. Add two planes at z ±1.86, one rotated y=PI for back. But camera at +z sees front. Add.
Need flag on both sides. Use clone material? same map. For back plane rotation.y=Math.PI. Position z=-1.86. Good.

Need create plume shader. Need be careful with GLSL version. ShaderMaterial default GLSL1. Use `varying`. Fine.
Outer vertex:
varying vec2 vUv; varying float vY;
void main(){ vUv=uv; vY=position.y+0.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }
But geometry scaled non-uniform; position.y local -0.5..0.5. Good.
Fragment:
uniform float uTime; uniform float uIntensity; uniform vec3 uColorA; uniform vec3 uColorB;
varying vec2 vUv; varying float vY;
void main(){
 float y = clamp(vY,0.0,1.0);
 float edge = smoothstep(0.0,0.12,y) * (1.0 - smoothstep(0.75,1.0,y)*0.2); // top? 
 float bands = 0.5 + 0.5*sin(y*55.0 - uTime*18.0);
 float diamonds = smoothstep(0.55,1.0,bands) * smoothstep(0.1,0.4,y) * (1.0-y);
 vec3 col = mix(uColorB, uColorA, pow(y,1.5));
 col += vec3(1.0,0.9,0.6)*diamonds*0.8;
 float alpha = (0.25 + 0.75*y) * uIntensity;
 alpha *= 0.65 + 0.35*bands;
 gl_FragColor=vec4(col*uIntensity*1.8, alpha);
}
Need top at y=1 (nozzle) bright white, bottom y=0 orange. `mix(uColorB, uColorA, pow(y,1.5))` with uColorA white, uColorB orange. Good. Alpha maybe top high. Additive.
Core shader similar but simpler, color white-yellow, alpha. Use same with different colors and intensity. Could reuse material clone? Need separate uniforms. Create function makePlumeMaterial(core:boolean). Use ShaderMaterial. For core, colors white/yellow, blending Additive. Outer orange.
Need plume group scale. `outerPlume.scale.set(width, length, width);` But geometry radiusTop .35, bottom 1.0. If width=2, top radius .7, bottom2. Good. Core width*0.45. Position y=-length/2. But if group scale? We can set mesh.scale and position. Use mesh.position.y = -length/2. But geometry height 1 centered. Top at +0.5*length, position -length/2 => top 0. Good. Bottom -length. Good.
Need outer and core. Add to plumeGroup. PlumeGroup child of rocket. At y=0? Nozzles bottom at 0. Plume top at 0. Good.
Need point light at y=-2 maybe. Add to rocket group. Intensity update.

Need steam particle shader. Need attributes. `aSeed` maybe. Use `aAlpha`, `aSize`. Vertex uses `uScale`. Need `gl_PointSize` clamp. In WebGL, max point size maybe 300. Fine.
Need update smoke. Use arrays of objects? For performance, use struct arrays. Simpler array of particle objects? 600, okay. But attributes update. Use arrays:
const smokeCount=700;
const smokePos = new Float32Array(smokeCount*3);
const smokeVel = new Float32Array(smokeCount*3);
const smokeLife = new Float32Array(smokeCount);
const smokeMaxLife = new Float32Array(smokeCount);
const smokeSize = new Float32Array(smokeCount);
const smokeAlpha = new Float32Array(smokeCount);
const smokeSeed = new Float32Array(smokeCount);
Initialize life=0, alpha=0, positions y=-1000. Geometry attributes position, aSize, aAlpha, aSeed. Shader.
Spawn index round robin. `let smokeCursor=0; let smokeAccum=0;`
function spawnSmoke(side?) { i=smokeCursor++%N; ...}
Update:
for i: if life>0 { life-=dt; age=1-life/max; pos += vel*dt; vel.y += (0.6 + age*1.5)*dt; vel.x *= (1-0.4*dt); vel.z *=...; size = baseSize*(1+age*2.5); alpha = 0.55*(1-age)*(0.7+0.3*sin(...)); if life<=0 alpha=0; } else alpha=0.
Need baseSize stored? smokeSize currently current. Could store initial in another array or compute. Use smokeSize as current and update `smokeSize[i] += dt*2.0`. At spawn set 8+rand*15. Then grows. Good.
Need attributes needsUpdate each frame. `posAttr.needsUpdate=true; sizeAttr... alpha...`. Seed static.
Need spawn rate. In animate, call updateSmoke(delta, state). But if paused, maybe no update? Could still. Use `const simDt = rocket.paused ? 0 : Math.min(delta,1/30)*currentSpeed();` But for particles use real delta maybe. If paused, freeze. Use `const visualDt = rocket.paused ? 0 : Math.min(delta,0.05);` But if speed 30, steam should maybe faster. Use `Math.min(delta * Math.min(currentSpeed(),3), 0.1)`? Hmm. At liftoff speed 1. At t>10 speed 10, rocket already high, steam less. Use real delta. Fine.
Spawn if `simTime < BURN && alt < 2500` and thrust. Rate 120/s. At speed 10, rocket leaves quickly, but steam still. Use `smokeAccum += visualDt * 140;` while. If paused no.
Need initial steam at t=0? At first frame, no. After a second, billows. Good. Could prewarm? Not necessary. But screenshot maybe. Could spawn some at reset? Not required. Maybe in reset, clear particles? Requirement trail emptied; not mention smoke. Could reset smoke too. Do.

Need contrail puffs. Could use separate Points with soft texture. Create `trailPuffGeo` with max 5000 positions, drawRange. `PointsMaterial({map: softTex, color:0xffffff, size:8, transparent:true, opacity:0.22, depthWrite:false, sizeAttenuation:true, blending:NormalBlending})`. Update positions from trail every frame if length changed. For each trail point maybe every 2? Use all. Set drawRange. Need if >max, sample. Use capacity 10000. If trail > max, use last max? But line all. For puffs, use stride = Math.max(1, Math.floor(trail.length/MAX_PUFFS)); fill. DrawRange count. Need update only when trail length changes. Use lastTrailCount. But positions drift? Could update every frame with slight sin offset? That would require loop. 5000 okay. Use elapsed. For each i, p=trail[i*stride]; x = p.x + Math.sin(elapsed*0.05 + i)*0.5; z = p.z + Math.cos(...)*0.5. But at high altitude, drift. Good. Update every frame maybe. Fine.
Need line geometry update when length changes. Use capacity. Function ensureTrailCapacity. Since trail can grow. Use `let trailCapacity=2048; let trailPositions = new Float32Array(trailCapacity*3); let trailGeo = new THREE.BufferGeometry(); ...` When length > capacity, create new Float32Array(length*2), new BufferAttribute, dispose old? Set geometry.setAttribute. Need line geometry. Simpler allocate 20000 (60k floats) enough. If exceed, recreate. Use function updateTrailGeometry(force). For line, positions from trail. Use drawRange. For puffs separate.
Need line material maybe `LineBasicMaterial({ color: 0xffffff, transparent:true, opacity:0.65, depthWrite:false })`. At high, white. At low, contrail maybe not visible until high. Could set opacity based on alt? `trailLine.material.opacity = 0.15 + 0.5*smoothstep(alt,2000,20000)`. But material type. Use `const trailMat = ...`.
Need trail line renderOrder maybe 1. DepthTest true. At high, visible. At low, behind rocket. Fine.
Need puffs opacity maybe 0.15. Use.

Need starfield. Create BufferGeometry positions on sphere radius 7,000,000. But camera far 20M. Use 2500. For each, random direction. Use spherical. Need avoid too many. `const r=7000000; const theta=rand*2PI; const phi=Math.acos(2*rand-1);` x=r sinphi costheta, y=r cosphi, z=r sinphi sintheta. PointsMaterial size 2.2, sizeAttenuation false, transparent true, opacity 0, depthWrite false, color 0xffffff. Maybe vertex colors for varied brightness. Use color attribute? PointsMaterial vertexColors true. Set colors with random brightness. Need `vertexColors: true`. At opacity. Add to scene. `starField.position.copy(camera.position)` each frame. But if starfield follows camera, stars at infinity. Good. Need `frustumCulled=false` because huge? Set false.
Need sky sphere `frustumCulled=false`.
Need Earth sphere. Use `SphereGeometry(R, 128, 64)`. Position y=-R. But if camera at y=100km, near surface. The sphere top at y=0. Good. Need material side FrontSide. Vertex colors. Need maybe `earth.receiveShadow=false`. Add.
Need atmosphere glow. Create sphere radius R+80000, BackSide, ShaderMaterial additive. But if camera inside? At ground, camera inside atmosphere sphere? BackSide renders inside. It might overlay sky blue. Could skip to avoid. Maybe add a rim shader with `side: THREE.BackSide`, depthWrite false, transparent, blending Additive. Vertex pass normal and view. Fragment `float rim = pow(1.0 - abs(dot(normalize(vNormal), normalize(vView))), 3.0);` But for BackSide, normals? Could be. At ground, might add blue. Fine. But complexity. Skip.

Need aerial perspective: fog. Distant objects paler/bluer. FogExp2. Good.

Need shadows. Directional light shadow camera around pad. As rocket ascends, no shadow. Fine. Need rocket cast. Ground receive. Pad receive. Tower cast. Buildings. Vegetation maybe no cast for perf. Use castShadow for rocket/tower/pad? Pad receive. Ground receive. Sun shadow map 2048. Need shadow camera bounds ±150, near 1 far 2000. Light position sunDir*1000. Target 0. Good. At liftoff rocket within. As it ascends >150, shadow gone. Fine.

Need renderer physically correct? In newer three, `useLegacyLights` removed. Default physically correct. Set `renderer.toneMappingExposure=1.0`. Light intensities: Directional 3, Hemisphere 0.6. Point 5000. Good.

Need bloom threshold. Plume shader colors >1. Bloom. Steam white maybe not bloom. Fine.

Need UI update. Use `let lastUi=0;` update every 0.1s. Use `uiTime += delta`. If >0.1. Set overlay text. Need show speed. Use `T+ ${t.toFixed(1)} s`, `ALT ${(alt/1000).toFixed(2)} km`, `VEL ${speed.toFixed(0)} m/s`, `SPD x${currentSpeed()}`. Also maybe `MACH` not. Good.
Need buttons active. On click set viewerSpeed. Update classes. `setSpeed(n)` sets viewerSpeed=n; update button classes. Reset clears and update. Need if reset button? no.
Need keydown. Prevent default? For 1/2/3. Use `if (e.key==='1')...`. Also maybe 'p' toggles paused? Not required. Could add. But if paused, overlay maybe. Avoid.
Need speed auto at t<10. If viewer chose speed, state speed returns. Buttons active. If no choice, active based on current. Update UI. `setSpeed` should not change paused.
Need reset clears viewer choice. If reset called, `viewerSpeed=null`, update buttons. `camera.position.copy(padCamPos); lookTarget.copy(padLook);` But camera declared before rocket? We'll define camera before rocket. Good. Need padCamPos defined before reset. Use const.
Need reset also clear smoke? yes. `for i life=0 alpha=0;` attributes update. `smokeAccum=0`. Trail length=0. `lastTrailCount=-1` to update. `camera` reset. `elapsed`? no.
Need `rocket.paused` property. In reset set false? If external sets paused true then reset maybe should unpause. Do.
Need `state()` after reset speed 1. Good.

Potential issue: `window.__rocket` must be set before first frame? yes. Set after definitions before animate. Good.
Need `window.__ready` after first frame. Good.

Need code length maybe 1000 lines. Fine.

Let's think about strict TS and Three addons imports. `import { Sky }` not used if custom. Don't import. Use EffectComposer etc. Need `OutputPass` path. In three r160, `three/addons/postprocessing/OutputPass.js`. Good.
Need `UnrealBloomPass` constructor signature (resolution: Vector2, strength?: number, radius?: number, threshold?: number). Good.
Need `EffectComposer` setPixelRatio? It has setPixelRatio. Use `composer.setPixelRatio(Math.min(devicePixelRatio,2));` But renderer already. EffectComposer uses renderer pixel ratio? It has setPixelRatio. Call.
Need `composer.setSize`.
Need `renderer.setAnimationLoop(animate);` animate signature `(time: number) => void` maybe. Use `const animate = () => { ... }` no args. setAnimationLoop accepts XRFrame? Type `((time: number, frame?: XRFrame) => void) | null`. A zero-arg function is assignable? In TS, function with fewer params okay. Use `renderer.setAnimationLoop(() => { ... });`.
Need `performance.now()`.
Need `let lastTime = performance.now();` In animate, `const now = performance.now(); const delta = Math.min((now-lastTime)/1000, 1/30); lastTime=now;` Requirement step(min(delta,1/30)*speed). We already clamp. Good.
Need if tab hidden, delta clamp. Good.
Need `if (!rocket.paused) rocket.step(delta * currentSpeed());` But step itself substeps. Good.
Need update visuals after step. If paused, still update camera? yes.
Need `elapsed += delta;` for shaders. If paused, maybe still. Fine.
Need `updateSmoke(rocket.paused ? 0 : delta, simTime);` But if speed 30, maybe use `delta * Math.min(currentSpeed(), 4)`? Hmm. At liftoff speed 1. At t>10, steam may still. Use `const smokeDt = rocket.paused ? 0 : Math.min(delta * Math.min(currentSpeed(), 5), 0.1);` This makes steam faster at high speed. Good.
Need `updateContrail` every frame. If paused, no new trail but drift with elapsed. Fine.
Need update sky uniforms. `skyUniforms.uAltitude.value = alt;` `uTime`. `skyMesh.position.copy(camera.position);` But if sky sphere follows camera, and camera moves, the sun direction in local? Sky sphere not rotated, so local direction = world direction. Good. But if sky sphere position changes, modelView? Vertex uses position local, not world. Good.
Need stars position copy camera. `starField.position.copy(camera.position);` But star positions local. Good.
Need Earth sphere fixed. At high, camera may be far x. Earth sphere center at 0. Good.
Need camera far 20,000,000. Sky sphere radius 8,000,000. If camera at x=400km, sky sphere centered camera, far. Earth sphere distance maybe. Good.
Need `scene.fog` affects sky? ShaderMaterial fog false by default? ShaderMaterial fog false unless `fog:true`. Good. Stars PointsMaterial fog? PointsMaterial fog true by default? It may be affected by fog. At high density low. At ground opacity 0. Fine. Set `fog:false` for stars? PointsMaterial has fog property. Set false. Trail line fog? At high density low. Fine.
Need Earth sphere material fog true. At high low. At ground, Earth sphere maybe fogged. Good.
Need local ground material fog true.

Need create Earth vertex colors. Use `const colors = new Float32Array(count*3);` For each vertex. Use position attribute. `const nx = x/R; const nz=z/R;` But sphere local coordinates. Top y=R. Use noise. `const n = Math.sin(nx*18.0+nz*11.0)*0.5 + Math.sin(nx*37.0-nz*23.0)*0.25 + Math.sin((nx+nz)*61.0)*0.125;` If n>0.05 land. Color land mix green/brown. Ocean deep. Add coastal? no. Set color. Need color space? Vertex colors are linear? Three expects linear? `Color.setRGB` with values maybe linear. Use `new THREE.Color().setRGB(r,g,b, THREE.SRGBColorSpace?)` In newer, setRGB has colorSpace optional. Simpler use `color.setRGB(r,g,b)` values linear. Fine. Use values 0-1. Material vertexColors. Tone mapping. Good.
Need Earth sphere maybe too low-poly at 128x64. Fine.
Need atmosphere? Could add a subtle blue glow using a second sphere with ShaderMaterial. Let's consider. At high altitude, Earth should have blue atmosphere rim. Add:
const atmoGeo = new THREE.SphereGeometry(R+120000, 64,32);
const atmoMat = new THREE.ShaderMaterial({
 uniforms: { uColor:{value:new THREE.Color(0x4a9eff)} },
 vertexShader: `varying vec3 vNormal; varying vec3 vView; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.0); vNormal=normalize(normalMatrix*normal); vView=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
 fragmentShader: `uniform vec3 uColor; varying vec3 vNormal; varying vec3 vView; void main(){ float rim=pow(1.0-abs(dot(vNormal,vView)),3.0); gl_FragColor=vec4(uColor, rim*0.6); }`,
 transparent:true, blending:AdditiveBlending, side:BackSide, depthWrite:false
});
But BackSide normals point inward? `normalMatrix*normal` for BackSide still geometry normals outward. View from inside? At camera outside atmosphere? Camera at 100km, atmosphere radius R+120km, camera inside? 100km <120km, inside. BackSide renders inner surface. Dot maybe. Could be weird. Skip.

Need lightning masts. Function createMast. Use beamBetween. Need materials. Use `const metalMat = new THREE.MeshStandardMaterial({color:0x8a8f94, metalness:0.7, roughness:0.45});` For tower maybe 0x9aa0a6. Add.
Beam helper:
function addBeam(group: THREE.Group, a: THREE.Vector3, b: THREE.Vector3, thickness: number, mat: THREE.Material): void {
 const dir = new THREE.Vector3().subVectors(b,a);
 const len = dir.length();
 if (len < 1e-4) return;
 const geo = new THREE.BoxGeometry(thickness, len, thickness);
 const mesh = new THREE.Mesh(geo, mat);
 mesh.position.copy(a).add(b).multiplyScalar(0.5);
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());
 mesh.castShadow = true; mesh.receiveShadow = true;
 group.add(mesh);
}
Need `dir.normalize()` mutates. Fine.
For tower:
const tower = new THREE.Group(); tower.position.set(-12,0,0);
const w=7, h=82; corners [(-w/2,-w/2),...].
For each corner, addBeam from (x,0,z) to (x,h,z) thickness .45. But one long beam. Add horizontal at levels y=0,8,...80: four beams around. Add diagonals on each face between levels. For each level, for each face, addBeam from corner i at y to corner next at y+8. Alternate. ~10*4*2=80. Fine.
Add top platform box. Add umbilical arms: boxes from x=0? Tower at x=-12, rocket at 0. Arm from x=-8.5 to -1.9 at y=20,40,60. Use BoxGeometry(7,0.6,1.2) position x=-5? Actually tower center -12, width7 => right edge -8.5. Rocket left edge -1.85. Arm length 6.65. Center -5.2. Add. Cast.
Need tower group cast shadows traverse? Add beams cast. Good.

Masts:
function createMast(x,z,h): group position. Four legs from base square width 5 to top width 0.8. For levels 0..h step 10, compute half width = lerp(2.5,0.4,y/h). Add horizontal beams at each level, diagonals. Use 4 legs as segments between levels (not one). Add top. Maybe 3 masts. Add catenary wires: create Line from top to ground anchor points? Use BufferGeometry points [top, anchor]. Material LineBasicMaterial color 0x666666 transparent opacity .4. Add to scene. But line from top to ground. Good.
Need lightning masts tall 120. Camera at (55,9,78) maybe mast at (0,80) behind camera? Fine.

Need pad details. Add concrete slabs. Use BoxGeometry. For left/right etc. Material concrete. `mesh.receiveShadow=true; castShadow=true`.
Trench: dark box at y=0.3? Opening. Add floor BoxGeometry(12,0.2,50) at y=0.1? But pad top 2.0, trench depth. Add side walls maybe. Use dark material. Add flame deflector: a wedge? Use BoxGeometry(12,1,20) rotated x? Maybe not.
Launch mount: four boxes around rocket base at y=2.2. Add hold-down clamps. Use dark metal.
Add water tower? not required.

Need roads/buildings. Use deterministic random. Buildings around. Avoid pad radius 100. Place at random angle/radius 200-1500. Use BoxGeometry(w,h,d). Material colors. Add roof maybe. Low. Cast shadows. 20. Roads: create long boxes. Maybe road along x at z=150, and along z at x=150. Use dark asphalt. Add dashed lines? Could use small white boxes repeated. Not necessary. Add road from pad to coast? A road at x=0? But pad. Use two roads.
Need vegetation. InstancedMesh. Use IcosahedronGeometry(1,0). Count 800. Place random radius 80-3000, avoid pad? Use if distance<80 skip. y = scale*0.5. Scale random 1-4. Color random green. `dummy.position.set(x, y, z); dummy.scale.set(s, s*0.7, s); dummy.rotation.y=rand*PI; dummy.updateMatrix(); mesh.setMatrixAt(i,dummy.matrix); mesh.setColorAt(i,color);` Need count actual. Use loop with attempts. `mesh.count = placed`? InstancedMesh count can set. Create with max 800, set count. If not all, set count. Need `mesh.instanceMatrix.needsUpdate = true;` `if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;`. Material `new THREE.MeshStandardMaterial({color:0xffffff, roughness:1, metalness:0})`. With instanceColor. Good.
Need maybe add some taller palm trees? Could use cones. Not necessary.

Need sky and stars. Need `starMaterial` type PointsMaterial. Update opacity. `starMaterial.opacity = THREE.MathUtils.smoothstep(altKm, 70, 100);` But smoothstep returns 0 at 70, 1 at 100. Good. At 100 clearly. Maybe also scale size? no.
Need sky uniform altitude. `skyUniforms.uAltitude.value = alt;` At 100km. Good.
Need fog density. `const fog = scene.fog as THREE.FogExp2;` Update.
Need sun light maybe intensity changes? no.

Need plume intensity. Compute:
function getThrustInfo(t,m)...
In animate:
const st = getState(); // includes t, alt, etc.
const mass = getMass(st.t);
const thrust = getThrust(st.t, mass);
const throttle = thrust > 0 ? 1 : 0; // maybe limited.
const altKm = st.alt/1000;
const plumeLen = 18 + Math.min(altKm,120)*1.1; // at 100 128
const plumeWidth = 1.0 + Math.min(altKm,120)*0.025; // 4
outerPlume.scale.set(plumeWidth, plumeLen, plumeWidth);
outerPlume.position.y = -plumeLen/2;
corePlume.scale.set(plumeWidth*0.45, plumeLen*0.75, plumeWidth*0.45);
corePlume.position.y = -plumeLen*0.75/2;
plumeGroup.visible = thrust > 0;
outerMat.uniforms.uTime.value = elapsed;
outerMat.uniforms.uIntensity.value = 1.0 + 0.2*Math.sin(elapsed*30) ... flicker;
coreMat...
plumeLight.intensity = thrust>0 ? (4000 + 2000*Math.sin(elapsed*40)+...) : 0;
Need if thrust limited? intensity maybe. Use `throttle = thrust/(m*G0)`? Not necessary.
Need plume light position. Add to rocket group at y=-2. `const plumeLight = new THREE.PointLight(0xffb060, 0, 400, 2);` Add. At liftoff intensity 8000? Three physically correct, point light intensity in candela. At distance 20m, illuminance = 8000/400=20 lux, okay. Use 20000. Flicker. `plumeLight.intensity = thrust>0 ? 15000 + 5000*... : 0;` Distance 500. Good.
Need maybe add a second light for core white. Not necessary.

Need rocket engine glow? Nozzles maybe emissive when thrust. Could add small point? Plume.

Need camera update. Define:
const padCamPos = new THREE.Vector3(58, 10, 82);
const padLook = new THREE.Vector3(0, PAD_TOP+32, 0);
const chaseOffset = new THREE.Vector3(42, 18, 62); // length 78
const lookTarget = padLook.clone();
camera.position.copy(padCamPos);
camera.lookAt(padLook);
In animate:
const rocketPos = new THREE.Vector3(xPos, PAD_TOP+alt, 0);
const chase = THREE.MathUtils.smoothstep(alt, 70, 130); // 0 low, 1 high
const desiredPos = padCamPos.clone().lerp(rocketPos.clone().add(chaseOffset), chase);
const desiredLook = padLook.clone().lerp(rocketPos.clone().add(new THREE.Vector3(0,32,0)), chase);
if (chase > 0.999) { camera.position.copy(desiredPos); lookTarget.copy(desiredLook); }
else { const k = 1 - Math.exp(-delta*4); camera.position.lerp(desiredPos,k); lookTarget.lerp(desiredLook,k); }
camera.lookAt(lookTarget);
But at chase=1, camera position = rocketPos + offset. Within 78m. Good. At alt 130. At t maybe 10. Smooth transition. At low, desiredPos fixed. If rocket alt <70, chase 0. Camera fixed. Look target fixed? desiredLook = padLook. Good. At alt 100, chase ~0.5, camera halfway. Fine.
Need if reset, camera set. Good.
Need at high speed, direct. Good.
Need camera near rocket within 100. Offset length sqrt(42²+18²+62²)=77.5. Good. Look at center. At high, see plume below? Camera y=rocket base+18, look at base+32, plume below. Good.
Need maybe camera offset should be behind rocket relative to horizontal direction? At high, rocket moving +x, camera at +x? Offset +42 x, +62 z. It's ahead/side. Fine. To see coast, camera looks at rocket, background Earth. Good.

Need update sky position after camera. `skyMesh.position.copy(camera.position);` But if sky sphere follows camera, its local position. Good. `starField.position.copy(camera.position);`.
Need sun shadow? no.

Need update trail line. Use `updateTrailVisuals()`. Need call after step. If trail length changed. For line, update positions. For puffs, update every frame maybe. Use `const trailLineGeo = new THREE.BufferGeometry();` Set position attribute with capacity. `trailLineGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions,3).setUsage(THREE.DynamicDrawUsage));` `trailLineGeo.setDrawRange(0,0);`
`const trailLine = new THREE.Line(trailLineGeo, trailMat); trailLine.frustumCulled=false; scene.add(trailLine);`
When capacity exceeded:
function ensureTrailCapacity(n:number) { if(n<=trailCapacity) return; let newCap=Math.max(n, trailCapacity*2); const newArr=new Float32Array(newCap*3); newArr.set(trailPositions.subarray(0, trail.length*3)); trailPositions=newArr; trailCapacity=newCap; const attr=new THREE.BufferAttribute(trailPositions,3).setUsage(THREE.DynamicDrawUsage); trailLineGeo.setAttribute('position', attr); }
But `trailPositions` declared let. `trailLineGeo` const. Good.
Update:
if (trail.length !== lastTrailCount || force) { ensure; for i...; attr.needsUpdate=true; drawRange(0, trail.length); lastTrailCount=trail.length; }
Need if trail length 0, drawRange 0.
Puffs:
const MAX_PUFFS=6000; positions Float32Array. PointsMaterial map soft. `puffGeo.setAttribute('position', ...); setDrawRange(0,0);`
Update every frame:
const stride = Math.max(1, Math.ceil(trail.length / MAX_PUFFS));
let count=0;
for (let i=0; i<trail.length && count<MAX_PUFFS; i+=stride) { const p=trail[i]; positions[count*3]=p.x + Math.sin(elapsed*0.05 + i*0.7)*0.6; ...; count++; }
puffGeo.setDrawRange(0,count); attr.needsUpdate=true;
Need if trail length huge, loop stride. Good.
Puff material opacity maybe based on alt. `puffMat.opacity = 0.12 + 0.15*smoothstep(alt,5000,30000);` At low maybe 0.12. But contrail only high? Could show. Fine.
Need line material opacity. `trailMat.opacity = 0.25 + 0.45*smoothstep(alt,3000,30000);` At ground 0.25. Good.

Need smoke update attributes. Need call after spawn. Use `smokeGeo.getAttribute('position') as THREE.BufferAttribute`. Set needsUpdate. Need if no particles, still.
Need spawn smoke only if thrust and alt<3000. But at t=0, alt=0. Good. At t>10 speed 10, alt maybe >? still. At t=20 alt maybe 1000. Good. At t=30 alt maybe 3000. Stop. Steam remains. Good.
Need spawn from trench. If rocket x moves, trench fixed. Good.
Need particle positions world. Camera follows. Good.
Need smoke material `uScale` update on resize. `smokeMat.uniforms.uScale.value = window.innerHeight / (2*Math.tan(THREE.MathUtils.degToRad(camera.fov*0.5)));` Actually fov vertical. Good.
Need gl_PointSize clamp. Fine.

Need contrail puffs soft texture. createSoftCircleTexture returns CanvasTexture. Use for PointsMaterial. Need `map.colorSpace = THREE.SRGBColorSpace`? For alpha, maybe NoColorSpace. Set `texture.colorSpace = THREE.SRGBColorSpace`? It's white. Fine.
Need `alphaTest`? no.

Need UI CSS. Use JS style. Example:
const ui = document.createElement('div');
ui.style.cssText = `position:fixed;left:12px;top:12px;padding:10px 12px;background:rgba(0,0,0,0.55);color:#fff;font:12px/1.4 monospace;border-radius:6px;pointer-events:none;z-index:10;`;
const info = document.createElement('div'); info.style.whiteSpace='pre'; ui.appendChild(info);
const buttons = document.createElement('div'); buttons.style.cssText='display:flex;gap:6px;margin-top:8px;pointer-events:auto;';
for speeds... button style. Add.
document.body.appendChild(ui);
Need overlay pointer-events none but buttons auto. Good.
Need maybe title. Not necessary.
Need update info text. Use `info.textContent = \`T+ ${...}\nALT ...\nVEL ...\nSPD x...\`;`
Need active button class. Use style.background. `btn.dataset.speed`. In update, loop buttons. Use `button.style.background = (currentSpeed()===speed && viewerSpeed!==null?)`. If auto speed, highlight current. Use currentSpeed. Good.
Need if viewerSpeed null, active auto. Fine.
Need reset clears choice. No reset button. Could maybe double-click? no.

Need keydown:
window.addEventListener('keydown', (e) => {
 if (e.key==='1') setSpeed(1); else if ...;
});
Need `setSpeed` defined before. Good.
Need maybe prevent default for keys? not necessary.

Need window resize:
function onResize(){ const w=window.innerWidth; const h=window.innerHeight; camera.aspect=w/h; camera.updateProjectionMatrix(); renderer.setSize(w,h); composer.setSize(w,h); bloomPass.resolution.set(w,h); smokeMat.uniforms.uScale.value = h/(2*Math.tan(THREE.MathUtils.degToRad(camera.fov*0.5))); }
window.addEventListener('resize', onResize);
Need renderer pixel ratio? On resize maybe. Not necessary. Could set.
Need composer setPixelRatio? Already. On resize, composer.setSize uses pixel ratio. Good.

Need `renderer.setAnimationLoop` after all. Need first frame. In animate:
...
composer.render();
if (!ready) { (window as any).__ready = true; ready=true; }
Need `let ready=false;`.
Need if composer.render throws? no.

Need ensure `__scene`, `__camera`, `__renderer` set. Do after creation or before animate. `(window as any).__scene = scene;` etc. Could set immediately after renderer. Fine.

Need no external assets. Canvas textures. Good.

Potential issue: `THREE.MathUtils.smoothstep` signature is `smoothstep(x, min, max)`. Yes.
Potential issue: `THREE.MathUtils.degToRad` exists.
Potential issue: `renderer.outputColorSpace` in strict types? yes.
Potential issue: `texture.colorSpace` property. yes.
Potential issue: `mesh.instanceColor` property maybe `InstancedBufferAttribute | null`. Use if.
Potential issue: `geometry.setAttribute` with BufferAttribute. Good.
Potential issue: `LineBasicMaterial` fog property? yes.
Potential issue: `PointsMaterial` `sizeAttenuation` property. yes.
Potential issue: `ShaderMaterial` `uniforms` values. Good.
Potential issue: `THREE.AdditiveBlending` etc.
Potential issue: `new THREE.CanvasTexture(canvas)` with HTMLCanvasElement. Good.
Potential issue: `ctx.createLinearGradient` etc.
Potential issue: `ctx.getImageData` returns ImageData. Good.
Potential issue: `ctx.putImageData`.
Potential issue: `Math.random` no.
Potential issue: `document.createElement('canvas')` in module. fine.
Potential issue: `window.devicePixelRatio` maybe undefined? no.
Potential issue: `renderer.capabilities.getMaxAnisotropy()`.
Potential issue: `scene.fog` update. Use `const fog = new THREE.FogExp2(...); scene.fog=fog;` Then update `fog.density`. Good.
Potential issue: `DirectionalLight.shadow.camera` type OrthographicCamera. Set left etc. Need `sun.shadow.camera.near=1; far=3000;` `sun.shadow.mapSize.set(2048,2048);` `sun.shadow.bias=-0.0005;` `sun.shadow.normalBias=0.02`.
Potential issue: `sun.target` add to scene. Good.
Potential issue: `renderer.shadowMap.type = THREE.PCFSoftShadowMap`.
Potential issue: `logarithmicDepthBuffer` with WebGL2? okay.
Potential issue: `EffectComposer` with logarithmic depth? okay.
Potential issue: `OutputPass` with renderer toneMapping. Good.
Potential issue: `UnrealBloomPass` with `renderer.toneMapping` maybe. Fine.

Need think about physics and state speed. At t<10 auto 1. Render loop calls step(delta*1). At t crosses 10 within a step, speed for that frame was 1. Next frame speed 10. Good. state speed returns current. Reset clears. If viewer chooses 1 at t=5, speed 1 forever. If chooses 10 at t=5, speed 10. Good.
Need `reset()` clears viewer choice. It should also set `viewerSpeed=null` and maybe update buttons. But reset function defined before setSpeed? We can define `let viewerSpeed: number | null = null;` and `function refreshSpeedButtons()` after buttons? Reset can call `updateSpeedButtons()` if defined later? Function declarations hoisted. But buttons const defined later? If reset called after init, okay. But reset function closure references `speedButtons` const declared later; at call time initialized. Fine. But if reset called during initialization? no. Could avoid.
Need `rocket.reset` uses `camera.position.copy(padCamPos);` padCamPos defined before rocket? We'll define camera and padCamPos before rocket API. Good.
Need `rocket.reset` uses `clearSmoke()` defined later? Function declaration hoisted. But smoke arrays defined later? At call time initialized. Fine. But reset could be called after. Good.
Need `rocket.reset` uses `lastTrailCount=-1`. Defined later? let. At call time. Fine. But if reset called before initialization? no.
Need `rocket` object created after all? We can create after functions. But window.__rocket must exist. We can define near end after smoke etc. But render loop uses rocket. Fine. Need state function uses getState. Good.
Need `paused` property in object. If we define `const rocket = { paused:false, trail, reset, step, state:getState }`. External can set `rocket.paused=true`. Render loop reads. Good. But if we need internal `paused`? no.
Need `step` function uses `rocket.paused`? no.
Need `reset` sets `rocket.paused=false` but rocket const referenced inside its own initializer? Function body executes later, okay. But TypeScript may complain block-scoped variable used before declaration? In object literal method `reset() { rocket.paused=false; }` references `rocket` declared in same statement. TS may allow? It might error "Block-scoped variable 'rocket' used before its declaration" if in initializer? Function body not executed, but TS control flow? Example `const x = { f(){ x.y=1 } }` likely allowed? It may complain? To avoid, define `let rocket: RocketAPI;` then assign. Or use `const rocket = {...}` and reset doesn't set paused? Requirement not. Could omit unpause. Then no self reference. But reset should maybe. Use `let rocket: RocketAPI;` and assign after. Need interface. Or use `const rocket = { ... }` and reset doesn't reference. Fine. We'll not set paused in reset? It says reset time 0, rocket on pad, trail emptied, clears choice. Doesn't mention paused. Could leave paused. But if paused, rocket on pad. Fine. Avoid self. But camera reset uses camera. Good.
Need `reset` clears smoke? It can call `clearSmoke` function declared later. Fine.
Need `reset` sets `lastTrailCount = -1` variable declared later? If `let lastTrailCount` declared after rocket? At call time initialized. But TS may complain used before declaration? Function body references later let; allowed? Example `function f(){ x=1 } let x;` allowed. Yes.
Need `reset` sets `viewerSpeed=null`. Good.
Need `reset` sets camera. Good.
Need `reset` sets `simTime=0` etc. Good.
Need `reset` sets `acc = initialAcc`. Good.
Need `reset` sets `smokeAccum=0` maybe. Good.
Need `reset` sets `trail.length=0`. Good.
Need `reset` sets `lastTrailCount=-1`. Good.
Need `reset` maybe `camera.position.copy(padCamPos); lookTarget.copy(padLook);`. Good.

Need state speed. `getState` uses `currentSpeed()`. Good.

Need `step` append trail after integration. If dt huge and crosses burn, okay. Need if `dt` is e.g. 0.1, substeps 5. Good.
Need trail point after step. If dt=0.001, append. At 60fps speed1, 60 points/s. At speed30, 1800 points/s? Actually step called 60/s, each appends one, so 60 points/s regardless of speed. Wait trail one per step call, not per substep. So at 60fps, 60 points/s. At speed30, rocket moves 30x, trail points spaced far. Good. At 10x, 60 points/s. Fine. Trail length after 200s real at speed30? 200 sim sec in 6.7 real sec => 400 points. Fine. After minutes, thousands. Good.
Need step called with dt = delta*speed. At speed30, dt ~0.5s, substeps 25. Trail one per frame. Good.

Need camera at high speed. Direct. Good.

Need contrail line from trail points. At high speed, points spaced 150m, line segments. Good.

Need plume at high altitude. At t=200 burn ends. If speed 30, after 6.7s. Then no plume. Rocket continues. Camera follows. Sky. Good.

Need maybe after burn, rocket still has velocity, no thrust. It will slow due gravity, eventually fall? But flight lasts minutes. At 200s, alt maybe? Let's estimate. Could be 100km? Need stars. At t=200, maybe alt ~? Let's approximate. Thrust acceleration ~ (7e6/0.4e6)=17.5 minus g ~8 =>9.5. Over 200s, if average 8, alt 160km. Actually mass decreases, acceleration increases. Could reach >100km by 200. Good. At t=150 pitch .5, vertical thrust component cos .5=.877, acceleration maybe 12, net 3? Hmm. Let's compute rough. At t=0 a=2.94. At t=50 mass 467k, T/m=15.0, g9.8, pitch smooth u=0.286 ->0.5*0.198=0.099, cos .995, a=5.1. At t=100 mass 385k, T/m=18.2, pitch u=.643 ->0.5*.7=.35, cos .94, a=7.3. At t=150 mass 302k, T/m=23.2, pitch .5, cos .877, a=10.5. At t=200 mass 220k, T limited 3*m*g=6.47e6, T/m=29.4? Wait max=3*m*g0=3*9.81=29.43 m/s². T/m=29.43, cos .877=25.8, minus g~9.5 =>16.3. Average maybe 8. Over 200s alt ~160km. Good. Stars. Great.
Need gravity g(h) at 160km =9.81*(6371/6531)^2=9.34. Fine.
Need pitch after 150 0.5. Good.
Need horizontal x maybe large. At 200, vx maybe 1000? x 100km. Camera follows. Earth sphere. Ground plane maybe left. Fine.
Need sky at 160km black. Stars. Good.

Need maybe Earth curvature visible at 160km. Camera offset 80m, looking at rocket, Earth below. With FOV 55, horizon. Good.

Need `camera.far` 20,000,000. Earth radius 6,371,000. At x 100km, distance to far side ~12,000km <20M. Good.
Need sky sphere radius 8,000,000. At camera, far side 8,000km <20M. Good.
Need stars radius 7,000,000. Good.
Need logarithmic depth buffer. Good.

Potential issue: Sky sphere with radius 8,000,000 and camera near 0.1, far 20M, logarithmic. Fine. But sky sphere centered at camera, BackSide. If camera inside, renders. Good.
Need sky shader vDir = normalize(position). Since sphere local. Good. But if skyMesh position follows camera, modelView includes translation. Vertex uses position local. Good.
Need sun direction in sky shader. `uSunDir` world. Since sky not rotated, local = world. Good.
Need stars group position follows camera. Points local. Good.
Need Earth sphere fixed. At high, camera may be outside? no.

Need fog and sky. At high, fog density low. But scene.fog affects Earth sphere. At 160km, density ~0.000045*exp(-160/18)=6e-9, negligible. Good.
Need aerial perspective at ground. Use 0.00007. At 20km factor 1-exp(-(1.4)^2)=0.86. Good. Distant ocean pale. Good.
Need fog color maybe 0xb9d4e8. At high, if density low. Fine.

Need sun shadow. Directional light position maybe sunDir*1000. Shadow camera bounds ±150. At liftoff rocket within. Tower. Good. But light target at 0. Shadow camera near 1 far 3000. Light at 1000, target 0. Good.
Need `sun.shadow.camera.left=-150` etc. `sun.shadow.camera.top=150`. Good.
Need `sun.shadow.camera.updateProjectionMatrix()`? After setting, call. Good.

Need renderer physically based. MeshStandard. Good.

Need bloom. `UnrealBloomPass` with threshold 0.8. Plume colors >1. But ShaderMaterial output not tone mapped? It will be in composer. Bloom sees HDR if composer HalfFloat. EffectComposer default uses HalfFloatType? In recent three, yes? Actually EffectComposer creates WebGLRenderTarget with type HalfFloatType by default? I think since r152. Good. If not, bloom threshold. Fine.
Need OutputPass. Good.

Need create `renderer.domElement` style. `renderer.domElement.style.display='block';` body margin. Good.
Need `document.body.style.margin='0'; document.body.style.overflow='hidden'; document.body.style.background='#000';`
Need append canvas before UI. Good.

Need code compile. Let's write carefully.

Let's outline code sections:

1 imports.
2 constants/interfaces.
3 renderer/scene/camera.
4 utility random, textures.
5 sky/stars/earth/lights/fog.
6 ground/ocean/roads/buildings/vegetation.
7 pad/tower/masts.
8 rocket.
9 plume.
10 smoke/contrail.
11 physics state/API.
12 UI.
13 resize.
14 animate.

Need order dependencies. Rocket API needs smoke clear, camera, etc. Could define physics before rocket mesh? We can define state variables early, then build visuals, then API. But reset uses camera. Camera early. Smoke arrays later. Function declarations hoisted. Fine.

Let's define constants:
const G0=9.81;
const EARTH_RADIUS=6371000;
const M0=550000;
const DRY_MASS=220000;
const BURN_TIME=200;
const PAD_TOP=2.4;
const ROCKET_HEIGHT=70;
const ROCKET_RADIUS=1.85;

Interfaces:
interface TrailPoint { x:number; y:number; z:number; }
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; }
interface RocketAPI { reset():void; step(dt:number):void; state():RocketState; trail:TrailPoint[]; paused:boolean; }

Physics variables:
let simTime=0; let altitude=0; let xPos=0; let vx=0; let vy=0; let pitch=0; let netAcc=...; let viewerSpeed:number|null=null;
const trail: TrailPoint[] = [];
Need initial netAcc = (1.3*M0*G0)/M0 - G0 = 1.3*G0 - G0 =0.3*G0=2.943. Set `let netAcc = 0.3*G0;`.
Functions getMass, getThrust, getPitch, currentSpeed, getState. These can be before visuals.
`function getMass(t:number):number { if (t >= BURN_TIME) return DRY_MASS; return M0 + (DRY_MASS-M0)*(t/BURN_TIME); }`
`function getThrust(t:number,m:number):number { if (t>=BURN_TIME) return 0; const nominal=1.3*M0*G0; const limit=3*m*G0; return Math.min(nominal, limit); }`
`function getPitch(t:number):number { if (t<=10) return 0; const u=THREE.MathUtils.clamp((t-10)/140,0,1); return 0.5*(u*u*(3-2*u)); }`
`function currentSpeed():number { return viewerSpeed !== null ? viewerSpeed : (simTime < 10 ? 1 : 10); }`
`function getState():RocketState { return {t:simTime, alt:altitude, vel:vy, acc:netAcc, pitch, speed:Math.hypot(vx,vy)}; }`
Need `Math.hypot` okay.

Integrate:
`function integrate(h:number):void { const m=getMass(simTime); const T=getThrust(simTime,m); const p=getPitch(simTime); const g=G0*Math.pow(EARTH_RADIUS/(EARTH_RADIUS+altitude),2); const aT=T/m; const ax=aT*Math.sin(p); const ay=aT*Math.cos(p)-g; vx+=ax*h; vy+=ay*h; xPos+=vx*h; altitude+=vy*h; if (altitude<0){ altitude=0; if(vy<0) vy=0; } netAcc=ay; simTime+=h; pitch=p; }`
Need if altitude clamped, netAcc maybe. Fine.
`function step(dt:number):void { if (!Number.isFinite(dt) || dt<=0) return; let remaining=dt; while(remaining>1e-9){ const h=Math.min(0.02, remaining); integrate(h); remaining-=h; } const s=getState(); trail.push({x:xPos, y:PAD_TOP+s.alt, z:0}); }`
Need pitch updated. Good.
`function reset():void { simTime=0; altitude=0; xPos=0; vx=0; vy=0; pitch=0; netAcc=0.3*G0; viewerSpeed=null; trail.length=0; camera.position.copy(padCamPos); lookTarget.copy(padLook); clearSmoke(); lastTrailCount=-1; }`
But `clearSmoke` and `lastTrailCount` defined later. Function declarations/let. At call time okay. But TS may complain `clearSmoke` used before declaration? Function declaration hoisted, okay. `lastTrailCount` let declared later; TS may error "Block-scoped variable 'lastTrailCount' used before its declaration" if reset function defined before let? Example:
function f(){ x=1; } let x=0; // TS? I think no error because function not executed. Actually TS may report "Block-scoped variable 'x' used before its declaration" only in same scope? Let's avoid by declaring `let lastTrailCount = -1;` early with physics variables. `let smokeAccum=0;` early? Smoke arrays later. `clearSmoke` function later. Fine. Declare `let lastTrailCount = -1;` early. `let smokeAccum=0;` early. `clearSmoke` function declaration later. Good.
Need `padCamPos` and `lookTarget` defined before reset? We can define camera early and padCamPos/lookTarget early. Good.
Need `rocket` object after functions. `const rocket: RocketAPI = { paused:false, trail, reset, step, state:getState };` `window.__rocket=rocket;`
Need `paused` property. Render loop uses `rocket.paused`.
Need `reset` doesn't set paused. Fine.

But `reset` uses `clearSmoke` which uses smoke arrays defined later. At call time after init. Good.

Need build visuals before rocket? We can define physics functions early, then build, then rocket API. `reset` references `clearSmoke` function declaration later. Fine.

Need `padCamPos` early:
const padCamPos = new THREE.Vector3(58, 10, 82);
const padLook = new THREE.Vector3(0, PAD_TOP+32, 0);
const lookTarget = padLook.clone();
Camera position copy.

Need camera created before. Good.

Need `lastTrailCount` early. Good.

Need smoke arrays later but clearSmoke function declaration. Good.

Potential TS issue: `const rocket: RocketAPI = { paused:false, trail, reset, step, state:getState };` `state` property expects method `state(): RocketState`; `getState` function matches. Good.
Need `window.__rocket = rocket;` okay.

Need `window.__scene` etc. Set after scene/renderer/camera. Good.

Need build functions.

Let's write code in detail.

Textures:

```
function makeRandom(seed: number): () => number {
 let s = seed >>> 0;
 return () => {
   s = (s + 0x6D2B79F5) >>> 0;
   let t = s;
   t = Math.imul(t ^ (t >>> 15), t | 1);
   t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
   return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
 };
}
const rand = makeRandom(1337);
```
Need use same rand for textures and placement. Deterministic. Fine.

`function createGroundTexture(): THREE.CanvasTexture { const c=document.createElement('canvas'); c.width=1024; c.height=1024; const ctx=c.getContext('2d')!; ... }`
Need non-null assertion. Strict okay.
ImageData:
```
const img=ctx.createImageData(1024,1024);
for (let y=0;y<1024;y++) for(let x=0;x<1024;x++){ const i=(y*1024+x)*4; const n=rand(); const patch=Math.sin(x*0.02)*Math.cos(y*0.017)*0.5+0.5; const r=45+n*35+patch*10; const g=65+n*55+patch*15; const b=30+n*25; img.data[i]=r; ...; img.data[i+3]=255; }
ctx.putImageData(img,0,0);
for (let i=0;i<2500;i++){ ... ctx.fillStyle=`rgba(...)`; ctx.beginPath(); ctx.arc(...); ctx.fill(); }
const tex=new THREE.CanvasTexture(c); tex.wrapS=tex.wrapT=THREE.RepeatWrapping; tex.repeat.set(60,60); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=renderer.capabilities.getMaxAnisotropy(); return tex;
```
Need `renderer` defined before textures. Yes.

Concrete:
```
function createConcreteTexture(): THREE.CanvasTexture { ... repeat 4,4 ...}
```
Need use rand. Fine.

Soft circle:
```
function createSoftCircleTexture(): THREE.CanvasTexture { const c=...; const g=ctx.createRadialGradient(64,64,0,64,64,64); g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(0.35,'rgba(255,255,255,0.7)'); g.addColorStop(1,'rgba(255,255,255,0)'); ctx.fillStyle=g; ctx.fillRect(0,0,128,128); const tex=new THREE.CanvasTexture(c); tex.colorSpace=THREE.SRGBColorSpace; return tex; }
```
Marking:
```
function createMarkingTexture(): THREE.CanvasTexture { const c=... 512x1024; ctx.clearRect; // flag
const fx=56, fy=60, fw=400, fh=210; for i 0..12 fill red/white; canton; stars; text...
const tex=...; tex.colorSpace=SRGB; tex.anisotropy=...; return tex;
}
```
Need flag stripes: 13, each height fh/13. Red #b22234, white #fff. Canton width fw*0.4, height fh*7/13. Blue #3c3b6e. Stars 50 small. Use loops. Text. Good.
Need plane material map. `transparent:true`, `alphaTest:0.05`, `depthWrite:false`, `polygonOffset:true`, `polygonOffsetFactor:-2`. MeshStandardMaterial supports polygonOffset. Good.

Sky:
```
const skyUniforms = { uAltitude:{value:0}, uSunDir:{value:sunDir.clone()}, uTime:{value:0} };
const skyMat = new THREE.ShaderMaterial({ uniforms:skyUniforms, vertexShader:..., fragmentShader:..., side:THREE.BackSide, depthWrite:false, depthTest:false, fog:false });
const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(8000000, 32, 16), skyMat);
skyMesh.frustumCulled=false; skyMesh.renderOrder=-1000; scene.add(skyMesh);
```
Need `fog` property in ShaderMaterial parameters? `fog: false` allowed? ShaderMaterial has fog boolean. Yes.
Vertex shader uses `position`. Good.
Fragment uses `uAltitude` in m. `float altKm = uAltitude * 0.001;`.
Need `gl_FragColor`. Good.
Potential issue: `depthTest:false` and renderOrder -1000. It draws first. Good.
Stars:
```
const starCount=2600; const starPos=new Float32Array(starCount*3); const starCol=new Float32Array(starCount*3);
for ... { const u=rand()*2-1; const theta=rand()*Math.PI*2; const r=7000000; const s=Math.sqrt(1-u*u); x=r*s*Math.cos(theta); y=r*u; z=r*s*Math.sin(theta); ... brightness=0.5+rand()*0.5; colors...}
const starGeo=...; const starMat=new THREE.PointsMaterial({size:2.2,sizeAttenuation:false,transparent:true,opacity:0,depthWrite:false,vertexColors:true,fog:false}); const stars=new THREE.Points(starGeo,starMat); stars.frustumCulled=false; stars.renderOrder=-900; scene.add(stars);
```
Need `PointsMaterial` vertexColors true. Good.
Earth:
```
const earthGeo=new THREE.SphereGeometry(EARTH_RADIUS,128,64);
const pos=earthGeo.getAttribute('position');
const colors=new Float32Array(pos.count*3);
const color=new THREE.Color();
for i... { const nx=pos.getX(i)/EARTH_RADIUS; ...; const n=...; if(n>0.08){ color.setRGB(0.18+...,0.28+...,0.12+...); } else { color.setRGB(0.02,0.12,0.25); } colors...}
earthGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));
const earthMat=new THREE.MeshStandardMaterial({vertexColors:true, roughness:1, metalness:0});
const earth=new THREE.Mesh(earthGeo,earthMat); earth.position.y=-EARTH_RADIUS; scene.add(earth);
```
Need maybe `earth.receiveShadow=false`. Fine.
Potential issue: Earth sphere top at y=0, but ground plane at y=0.02. At distance, earth below. Good.
Need `earthGeo` normals. fine.

Lights:
```
const sunDir = new THREE.Vector3(-0.45,0.72,0.35).normalize();
const hemi = new THREE.HemisphereLight(0xbfd8ff,0x4a5a3a,0.75); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff1d6,3.2); sun.position.copy(sunDir).multiplyScalar(1200); sun.castShadow=true; ... scene.add(sun); scene.add(sun.target);
```
Need sunDir defined before sky. Good.

Fog:
`const fog = new THREE.FogExp2(0xb9d4e8, 0.00007); scene.fog=fog;`

Ground:
```
const groundTex=createGroundTexture();
const groundMat=new THREE.MeshStandardMaterial({map:groundTex, roughness:1, metalness:0});
const ground=new THREE.Mesh(new THREE.PlaneGeometry(40000,40000), groundMat); ground.rotation.x=-Math.PI/2; ground.position.y=0; ground.receiveShadow=true; scene.add(ground);
```
PlaneGeometry lies XY, rotate -PI/2 -> XZ. Position y=0. Good.
Ocean:
`const oceanMat=new THREE.MeshStandardMaterial({color:0x1d5f8a, roughness:0.28, metalness:0.15}); const ocean=new THREE.Mesh(new THREE.PlaneGeometry(40000,20000), oceanMat); ocean.rotation.x=-Math.PI/2; ocean.position.set(0,-0.02,-10250);` Extends z -250 to -20250. Good. But ground plane at y=0, ocean at -0.02 below ground! It would be hidden by ground. Need ocean above ground: y=0.03. Ground at 0. Ocean at 0.05. But then ocean covers land in region. Good. Set ocean y=0.04. Beach at 0.06. Ground at 0.0. Ocean above. Fine.
Beach: PlaneGeometry(40000,80), color 0xc2b280, y=0.05, z=-210? Extends z -250..-170. Ocean starts -250. Good.
Shallow water strip: PlaneGeometry(40000,300), color 0x3f8fb0, y=0.045, z=-400? Extends -550..-250. Good.
Need ocean horizon. Fine.
Roads:
`const roadMat=new THREE.MeshStandardMaterial({color:0x3a3a3a, roughness:0.9});`
Add boxes:
`function addRoad(x,z,w,d,rot=0){ const m=new THREE.Mesh(new THREE.BoxGeometry(w,0.08,d), roadMat); m.position.set(x,0.08,z); m.rotation.y=rot; m.receiveShadow=true; scene.add(m); }`
Roads at z=180 width 3000 depth 8; x=180 width8 depth3000; maybe diagonal. Add.
Buildings:
Use loop 24. `const bmats=[...]` create materials. For each, angle, radius 250+rand*1200, x=cos*radius, z=sin*radius. Avoid if z<-200? Could be in ocean. If z<-200, skip or place. Use if (z < -180) continue. w=10+rand*30, h=4+rand*12, d=10+rand*30. Mesh BoxGeometry. position y=h/2. cast/receive. Add roof? maybe. Use color. Good.
Vegetation:
`const bushGeo=new THREE.IcosahedronGeometry(1,0); const bushMat=new THREE.MeshStandardMaterial({color:0xffffff, roughness:1}); const bushCount=900; const bushes=new THREE.InstancedMesh(bushGeo,bushMat,bushCount); bushes.castShadow=false; bushes.receiveShadow=true; const dummy=new THREE.Object3D(); const col=new THREE.Color(); let placed=0; for attempts... { const ang=rand()*Math.PI*2; const rad=80+rand()*3000; const x=Math.cos(ang)*rad; const z=Math.sin(ang)*rad; if (z < -180) continue; // avoid ocean
 const s=0.8+rand()*3.5; dummy.position.set(x,s*0.5,z); dummy.scale.set(s,s*0.7,s); dummy.rotation.y=rand()*Math.PI; dummy.updateMatrix(); bushes.setMatrixAt(placed,dummy.matrix); col.setHSL(0.22+rand()*0.08,0.35+rand()*0.25,0.18+rand()*0.15); bushes.setColorAt(placed,col); placed++; if(placed>=bushCount) break; } bushes.count=placed; bushes.instanceMatrix.needsUpdate=true; if(bushes.instanceColor) bushes.instanceColor.needsUpdate=true; scene.add(bushes);`
Need if placed < bushCount, count. Good. `setColorAt` before instanceColor exists? It creates. Good.
Need avoid pad radius 80. Good.

Pad:
Concrete texture. `const concreteTex=createConcreteTexture(); const concreteMat=new THREE.MeshStandardMaterial({map:concreteTex, roughness:0.95, metalness:0.02});`
Function addBox(w,h,d,x,y,z,mat). Use.
Pad slabs:
- left: width 29, height2, depth70, x=-20.5? Pad from -35 to -6 => width29 center -20.5. right center 20.5.
- front/back caps: width12, depth10, z=30 and -30, x0. y=1.
Need pad top y=2.0. Box height2 center y=1. Good.
Trench floor: BoxGeometry(12,0.2,50) at y=0.1? But pad top 2.0, trench depth to 0. Add dark. Maybe y=0.2. Add side walls? left/right slabs already. Add dark material.
Launch mount: four boxes at y=2.2 around rocket. Use dark metal. Maybe ring: BoxGeometry(8,0.4,8) at y=2.2? But rocket base at 2.4. If solid box under rocket, exhaust blocked. Use four clamps at corners. Add.
Flame deflector: a wedge? Use BoxGeometry(10,1,18) rotated x? Could skip.
Tower. Masts.

Need `addBeam` uses `THREE.Material` type. Good.
Tower group:
```
const towerMat = new THREE.MeshStandardMaterial({color:0x9aa0a6, metalness:0.65, roughness:0.45});
const tower = new THREE.Group(); tower.position.set(-12,0,0);
const tw=7, th=82;
const corners=[new THREE.Vector3(-tw/2,0,-tw/2),...];
for each corner addBeam(tower, corner, corner.clone().setY(th),0.45,towerMat);
for (let y=0; y<=th; y+=8) { for i 0..3 addBeam(... horizontal); if(y+8<=th) for i addBeam diagonal alternate; }
scene.add(tower);
```
Need `corner.clone().setY(th)` works. `setY` returns Vector3. Good.
Add umbilical arms:
```
for (const y of [18,38,58]) { const arm=new THREE.Mesh(new THREE.BoxGeometry(7,0.7,1.4), towerMat); arm.position.set(-5.2,y,0); arm.castShadow=true; tower.add(arm); }
```
But tower group at x=-12, arm local x? If tower group position -12, arm local x=6.8? Wait tower local coordinates. Rocket at world 0. Tower group at -12. Right edge local +3.5 => world -8.5. Arm should extend from local x=3.5 to 10.15? World -8.5 to -1.85. Length 6.65, center local 6.825. So arm.position.x=6.8. Good. Add to tower. y. z0. Good.
Add top platform. `new THREE.Mesh(new THREE.BoxGeometry(8,0.5,8), towerMat)` at y=th. Good.
Need tower cast shadows. Beams cast. Good.

Masts:
```
function createMast(x:number,z:number,height:number):void { const g=new THREE.Group(); g.position.set(x,0,z); const base=3.0; const top=0.5; const levels=Math.floor(height/10); for (let l=0;l<=levels;l++){ const y=l*10; const hw=THREE.MathUtils.lerp(base,top,y/height); // four corners
 const c=[...]; for i addBeam horizontal; if(l<levels){ const y2=(l+1)*10; const hw2=...; for i addBeam from c[i] at y to c2[i] at y2 (legs); add diagonal? }
}
```
Need legs continuous segments. Simpler for each level add vertical segment at corners from y to y+10 with hw interpolation. Add horizontal at each level. Add diagonal on faces alternate. ~12*4*2=96 per mast *3 =288. Fine.
Add top sphere? no.
Add wires: line from top to anchor. Use `const wireGeo=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x,height,z), new THREE.Vector3(x+30,0,z+20)]);` Add Line. But group? Use world. Add to scene. Material. Good.
Masts at (-70,-60,120), (70,-60,120), (0,90,120). Camera at z82, mast at z90 behind. Fine.
Need maybe masts around pad. Good.

Rocket:
Materials. Build group.
```
const rocketGroup = new THREE.Group(); rocketGroup.position.set(0,PAD_TOP,0); scene.add(rocketGroup);
const whiteMat=...; const darkMat=...; const metalMat=...;
function addMesh(geo,mat,y){ const m=new THREE.Mesh(geo,mat); m.position.y=y; m.castShadow=true; m.receiveShadow=true; rocketGroup.add(m); return m; }
```
Engine section cylinder height4 center 3.8 (2..5.8). Body 45 center 28.3 (5.8..50.8). Interstage 5 center 53.3. Second 9 center 60.3. Fairing lathe at 64.8.
Nozzles: group. For i 0..8: angle; radius = i==8?0:1.05; x=cos*radius; z=sin*radius; nozzle mesh CylinderGeometry(0.26,0.46,1.6,12,1,true); position (x,0.8,z). Add. Need nozzle material metal dark. Maybe inner emissive? Add small circle at bottom? Not.
Rings: torus? Use CylinderGeometry(1.92,1.92,0.35,32) at y=50.8 and 55.8 dark. Add.
Fairing lathe points:
```
const fairingPts=[new THREE.Vector2(0,0), new THREE.Vector2(1.85,0), new THREE.Vector2(1.85,2.4), new THREE.Vector2(1.7,3.4), new THREE.Vector2(1.25,4.4), new THREE.Vector2(0.55,5.1), new THREE.Vector2(0,5.25)];
const fairingGeo=new THREE.LatheGeometry(fairingPts,32);
const fairing=new THREE.Mesh(fairingGeo,whiteMat); fairing.position.y=64.75; ...
```
Total 70.0. Good.
Markings:
`const markTex=createMarkingTexture(); const markMat=new THREE.MeshStandardMaterial({map:markTex, transparent:true, alphaTest:0.05, roughness:0.5, metalness:0.0, depthWrite:false, polygonOffset:true, polygonOffsetFactor:-2});`
PlaneGeometry(2.8,7.5). Position y=33, z=1.86. Add. Back clone rotation.y=PI, z=-1.86. Need plane normal +z. For back, rotation.y=PI. Good.
Maybe add "FALCON 9" on both. Good.
Rocket group traverse cast/receive. But marking planes cast? maybe false. Set.
Need `rocketGroup.rotation.z` updated.

Plume:
Create materials. Need shader strings. Use `const plumeVert = ...`. `const plumeFrag = ...`.
Outer material:
```
const outerPlumeMat = new THREE.ShaderMaterial({
 uniforms:{uTime:{value:0},uIntensity:{value:1},uColorA:{value:new THREE.Color(0xfff3c4)},uColorB:{value:new THREE.Color(0xff5a12)}},
 vertexShader: plumeVert, fragmentShader: plumeFrag,
 transparent:true, depthWrite:false, blending:THREE.AdditiveBlending, side:THREE.DoubleSide
});
```
Core similar with colors white/yellow. Could reuse frag. Need `uColorA` etc.
Geometry `new THREE.CylinderGeometry(0.35,1.0,1,16,1,true)`. Outer mesh. Core geometry maybe same. Add to plumeGroup. `plumeGroup.position.y=0;` Add to rocketGroup. Need plumeGroup visible. `outerPlume.renderOrder=2; core...`.
Point light add to rocketGroup. `const plumeLight = new THREE.PointLight(0xffa64d, 0, 500, 2); plumeLight.position.set(0,-2,0); rocketGroup.add(plumeLight);`
Need maybe `plumeLight.castShadow=false`.

Smoke:
Define arrays and geometry. Need `const smokeMat = new THREE.ShaderMaterial({...})`. Vertex shader uses `uniform float uScale; attribute float aSize; attribute float aAlpha; attribute float aSeed; varying float vAlpha; varying float vSeed; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.0); gl_PointSize=clamp(aSize*uScale/max(1.0,-mv.z),1.0,320.0); gl_Position=projectionMatrix*mv; vAlpha=aAlpha; vSeed=aSeed; }`
Fragment:
```
varying float vAlpha; varying float vSeed;
void main(){ vec2 p=gl_PointCoord-0.5; float d=length(p); if(d>0.5) discard; float soft=smoothstep(0.5,0.02,d); float n=0.75+0.25*sin((p.x*17.0+p.y*13.0)+vSeed*20.0); gl_FragColor=vec4(vec3(0.93,0.94,0.96), soft*vAlpha*n); }
```
Need `transparent:true, depthWrite:false, depthTest:true, blending:NormalBlending`. `fog:false`? ShaderMaterial fog false default. Good.
Geometry attributes. Initialize positions y=-1000. `smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePos,3).setUsage(THREE.DynamicDrawUsage));` etc. `smokePoints.frustumCulled=false; scene.add`.
Need `smokeMat.uniforms.uScale.value = ...` after camera. Set initial.
`function clearSmoke(){ for i... life=0; alpha=0; pos y=-1000; }` Need update attributes. Function can access arrays. Good. `smokeAccum=0`.
`function spawnSmokeParticle():void { const i=smokeCursor; smokeCursor=(smokeCursor+1)%SMOKE_COUNT; const side=rand()<0.5?-1:1; ... }`
Need use rand. Good.
`function updateSmoke(dt:number):void { if(dt>0){ const thrust=getThrust(simTime,getMass(simTime)); if(thrust>0 && altitude<3000){ smokeAccum += dt*140; while(smokeAccum>=1){ spawnSmokeParticle(); smokeAccum-=1; } } } for... }`
Need update attributes. Use `const posAttr=smokeGeo.getAttribute('position') as THREE.BufferAttribute;` etc. Set needsUpdate. Maybe only if dt>0 or always. Fine.
Need if paused, dt=0 but still update? no. But attributes maybe. Fine.
Need smoke size grows. `smokeSize[i] += dt*2.0;` At spawn 8-20. After 10s 28-40. Good.
Alpha: `const age=1 - smokeLife[i]/smokeMaxLife[i];` If life>0. `smokeAlpha[i] = Math.max(0, (1-age)*0.55*(0.7+0.3*Math.sin(age*20+smokeSeed[i]*10)));` At age 0 .55. Good. `smokePos[i*3+1] += smokeVel[i*3+1]*dt;` etc. Buoyancy: `smokeVel[i*3+1] += (0.4 + age*1.8)*dt;` Horizontal drag: `smokeVel[i*3] *= Math.max(0,1-0.35*dt);` z. If life<=0 alpha=0. Need positions maybe.
Need spawn at trench: x = side*(6+rand()*5); y=PAD_TOP+0.5+rand()*2; z=(rand()-0.5)*40; vel x=side*(8+rand()*18); y=1+rand()*4; z=(rand()-0.5)*10; size=8+rand()*14; life=5+rand()*7; max=life; alpha=.5; seed=rand().
Need maybe also spawn at rocket base? Not necessary.

Contrail:
`const softTex=createSoftCircleTexture();`
`const MAX_PUFFS=6000; const puffPos=new Float32Array(MAX_PUFFS*3); const puffGeo=...; const puffMat=new THREE.PointsMaterial({map:softTex,color:0xffffff,size:7,sizeAttenuation:true,transparent:true,opacity:0.18,depthWrite:false,blending:THREE.NormalBlending,fog:false}); const puffs=new THREE.Points(puffGeo,puffMat); puffs.frustumCulled=false; scene.add(puffs);`
Need `puffGeo.setDrawRange(0,0)`.
Trail line:
`let trailCapacity=4096; let trailPositions=new Float32Array(trailCapacity*3); const trailGeo=new THREE.BufferGeometry(); const trailAttr=new THREE.BufferAttribute(trailPositions,3); trailAttr.setUsage(THREE.DynamicDrawUsage); trailGeo.setAttribute('position',trailAttr); trailGeo.setDrawRange(0,0); const trailMat=new THREE.LineBasicMaterial({color:0xffffff,transparent:true,opacity:0.5,depthWrite:false,fog:false}); const trailLine=new THREE.Line(trailGeo,trailMat); trailLine.frustumCulled=false; scene.add(trailLine);`
Need update function uses `trailAttr` variable? If capacity changes, attribute changes. Use `let trailAttr = new THREE.BufferAttribute(...)`. Good.
`function ensureTrailCapacity(n:number):void { if(n<=trailCapacity) return; const newCap=Math.max(n, trailCapacity*2); const newArr=new Float32Array(newCap*3); newArr.set(trailPositions.subarray(0, Math.min(trailPositions.length, trail.length*3))); trailPositions=newArr; trailCapacity=newCap; trailAttr=new THREE.BufferAttribute(trailPositions,3); trailAttr.setUsage(THREE.DynamicDrawUsage); trailGeo.setAttribute('position', trailAttr); }`
Need if trail.length*3 > old length? old capacity >= old length. Good.
`function updateTrailVisuals(force:boolean):void { if (force || trail.length !== lastTrailCount) { ensure...; for i...; trailAttr.needsUpdate=true; trailGeo.setDrawRange(0,trail.length); lastTrailCount=trail.length; } // puffs every frame
 const stride=Math.max(1, Math.ceil(trail.length/MAX_PUFFS)); let count=0; for(let i=0;i<trail.length && count<MAX_PUFFS;i+=stride){ const p=trail[i]; const wob=Math.sin(elapsed*0.08 + i*0.6); puffPos[count*3]=p.x + wob*0.8; puffPos[count*3+1]=p.y + Math.cos(elapsed*0.06+i*0.4)*0.4; puffPos[count*3+2]=p.z + Math.cos(elapsed*0.07+i*0.5)*0.8; count++; } puffGeo.setDrawRange(0,count); (puffGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate=true; puffMat.opacity = 0.08 + 0.18*THREE.MathUtils.smoothstep(altitude,2000,30000); trailMat.opacity=0.15+0.5*THREE.MathUtils.smoothstep(altitude,1000,20000); }`
Need `elapsed` declared before? We'll declare `let elapsed=0;` early. Good.
Need `lastTrailCount` early. Good.
Need `updateTrailVisuals` called each frame. If trail length 0, count 0. Good.
Potential issue: puffs at low altitude with opacity .08. Fine.
Need trail line at low maybe behind. Good.

Physics API after visuals. Need `const rocket: RocketAPI = ...`. But `reset` function defined earlier references `clearSmoke` and `lastTrailCount` and camera. Good. `clearSmoke` function declaration later? We can define clearSmoke before rocket. It uses arrays. Good.
Need `reset` function defined before clearSmoke? Function declarations hoisted. Fine. But `reset` references `clearSmoke` declared later as function declaration. Good.
Need `reset` references `lastTrailCount` declared early. Good.
Need `reset` references `padCamPos`, `lookTarget` early. Good.
Need `reset` references `camera` early. Good.
Need `reset` references `trail` early. Good.
Need `reset` references `viewerSpeed` early. Good.

Need `rocket` object after `getState`, `step`, `reset`. Good.
Need `window.__rocket = rocket;` after.
Need `window.__scene` etc. Set earlier.

UI:
Need `setSpeed` function. It sets viewerSpeed and updates buttons. But buttons created later. Function can reference `speedButtons` const declared later? At call time. But keydown listener added after buttons. Fine. `function setSpeed(v:number):void { viewerSpeed=v; updateSpeedButtons(); }` `updateSpeedButtons` function declaration later? Could define after buttons. Function declarations hoisted. It references `speedButtons` const declared later. At call time initialized. Fine. But if setSpeed called before buttons? no. Could define after buttons to be safe. But keydown after. Reset doesn't call setSpeed. Good.
Need `updateSpeedButtons` uses `currentSpeed()`. Good.
Create UI after rocket? Doesn't matter. Need `speedButtons` array. Use `const speedButtons: HTMLButtonElement[] = [];`.
`function updateSpeedButtons():void { const cur=currentSpeed(); for (const b of speedButtons){ const v=Number(b.dataset.speed); b.style.background = v===cur ? 'rgba(255,180,80,0.85)' : 'rgba(255,255,255,0.15)'; b.style.color = v===cur ? '#111' : '#fff'; } }`
Need `setSpeed` calls. Keydown.
Need overlay update in animate. `let uiAccum=0;` In animate `uiAccum += delta; if(uiAccum>0.1){ ...; uiAccum=0; }` Need info element. Good.
Need if paused show? maybe `SPD x${currentSpeed()}${rocket.paused?' PAUSED':''}`. Good.

Resize:
Need `smokeMat.uniforms.uScale.value`. `smokeMat` defined. `camera` etc. `composer`, `bloomPass`. Good.
`function onResize():void { const w=window.innerWidth; const h=window.innerHeight; camera.aspect=w/h; camera.updateProjectionMatrix(); renderer.setSize(w,h); composer.setSize(w,h); bloomPass.resolution.set(w,h); smokeMat.uniforms.uScale.value = h/(2*Math.tan(THREE.MathUtils.degToRad(camera.fov*0.5))); }`
Need composer defined before. Good.
Need `renderer.setPixelRatio` maybe on resize. Not necessary.

Animate:
Need variables `let lastTime=performance.now(); let elapsed=0; let ready=false; let uiAccum=0;`
`function animate():void { const now=performance.now(); const delta=Math.min((now-lastTime)/1000, 1/30); lastTime=now; elapsed += delta; if (!rocket.paused) { rocket.step(delta * currentSpeed()); } const st=getState(); // update rocket transform
 rocketGroup.position.set(xPos, PAD_TOP+st.alt, 0); rocketGroup.rotation.z = -st.pitch;
 // plume
 const mass=getMass(st.t); const thrust=getThrust(st.t,mass); const burning=thrust>0; const altKm=st.alt/1000; const plumeLen=18+Math.min(altKm,120)*1.15; const plumeWidth=1.0+Math.min(altKm,120)*0.028; outerPlume.scale.set(plumeWidth,plumeLen,plumeWidth); outerPlume.position.y=-plumeLen/2; corePlume.scale.set(plumeWidth*0.45,plumeLen*0.72,plumeWidth*0.45); corePlume.position.y=-plumeLen*0.72/2; plumeGroup.visible=burning; const flick=0.85+0.15*Math.sin(elapsed*47.0)+0.08*Math.sin(elapsed*91.0); outerPlumeMat.uniforms.uTime.value=elapsed; outerPlumeMat.uniforms.uIntensity.value=burning?1.1*flick:0; core...; plumeLight.intensity=burning?18000*flick:0;
 // smoke
 updateSmoke(rocket.paused?0:Math.min(delta*Math.min(currentSpeed(),5),0.1));
 // trail
 updateTrailVisuals(false);
 // camera
 const rocketPos = new THREE.Vector3(xPos, PAD_TOP+st.alt, 0); // avoid alloc? okay
 const chase = THREE.MathUtils.smoothstep(st.alt, 70, 130);
 const desiredPos = padCamPos.clone().lerp(rocketPos.clone().add(chaseOffset), chase);
 const desiredLook = padLook.clone().lerp(rocketPos.clone().add(new THREE.Vector3(0,32,0)), chase);
 if (chase > 0.999) { camera.position.copy(desiredPos); lookTarget.copy(desiredLook); } else { const k=1-Math.exp(-delta*4.5); camera.position.lerp(desiredPos,k); lookTarget.lerp(desiredLook,k); }
 camera.lookAt(lookTarget);
 // sky
 skyMesh.position.copy(camera.position); stars.position.copy(camera.position); skyUniforms.uAltitude.value=st.alt; skyUniforms.uTime.value=elapsed; starMat.opacity=THREE.MathUtils.smoothstep(st.alt/1000,70,100);
 // fog
 fog.density = 0.00007 * Math.exp(-(st.alt/1000)/18.0);
 // ui
 uiAccum += delta; if(uiAccum>0.1){ ...; uiAccum=0; updateSpeedButtons(); }
 composer.render();
 if(!ready){ (window as any).__ready=true; ready=true; }
}
```
Need `stars` variable name not conflict. Use `starField`.
Need `outerPlumeMat` etc.
Need `plumeGroup.visible` false after burn. But `plumeLight` still child; intensity 0. Good.
Need `rocketGroup.rotation.z = -st.pitch;` Good.
Need `rocketGroup.position` y. Good.
Need if reset camera. Good.
Need `updateSmoke` uses simTime. Good.
Need `updateTrailVisuals` uses altitude global? It uses `altitude` variable, which is updated by step. If paused, same. Good. But `st.alt` same. Fine.
Need `fog.density` update. Good.
Need `starMat.opacity` maybe >1? smoothstep 0..1. Good.
Need `skyUniforms.uAltitude.value = st.alt;` meters. Shader uses *0.001. Good.
Need `skyMesh.position.copy(camera.position)` before render. Good.
Need `starField.position.copy(camera.position)`. Good.
Need `sun` shadow? no.
Need `ui` update text. Use `info.textContent = ...`.
Need `updateSpeedButtons` every 0.1s. Good.
Need `composer.render()` after all. Good.
Need `renderer.setAnimationLoop(animate);` after function. Good.
Need first frame ready. Good.

Potential issue: `rocket.step` uses `trail.push` and `updateTrailVisuals` after. Good.
Potential issue: `reset` calls `clearSmoke` which sets attributes needsUpdate. Good.
Potential issue: `clearSmoke` defined after `reset` but before call. Good.
Potential issue: `lastTrailCount` early. Good.
Potential issue: `smokeAccum` early? We can declare `let smokeAccum=0;` early with physics. `clearSmoke` sets. Good.
Potential issue: `smokeCursor` defined later. clearSmoke doesn't need. Good.
Potential issue: `reset` calls `clearSmoke` before `smokeGeo` initialized? Only if reset called before init. Not. Good.
Potential issue: `updateTrailVisuals` uses `lastTrailCount` and `trailAttr` etc. Good.

Need maybe expose `__rocket` before animate. Good.
Need `window.__ready` after first frame. Good.

Let's think about visual scale and camera. Pad at origin, rocket 70m. Camera at (58,10,82), distance ~100m, looking at y=34. FOV 55. Rocket height 70, at distance 100, angular height ~38°, fits. Good. Tower at x=-12, height82. Lightning masts. Ocean behind -z. Camera at +z looking -z. Good.
Rocket markings on +z side facing camera. Good.
Sun from (-0.45,0.72,0.35) means from left/front? Camera at +z, sun z positive, front. Good.

Need plume visible from camera. Plume below rocket, additive. At liftoff, camera low. Good.
Need steam from trench. Camera sees. Good.

Need sky at ground. Sky sphere centered camera radius 8M. But ground plane 40km, ocean. Sky visible above horizon. Good.
Need fog. Good.

Potential issue: Sky sphere depthTest false and renderOrder -1000. It will render over clear but before everything. Good. But if depthTest false, it ignores depth and draws. Since renderOrder -1000, first. Fine. Stars renderOrder -900 with depthTest true. Depth buffer initially cleared to 1. Stars at 7M, depth <1, draw. Then Earth/ground draw over. Good. Sky doesn't write depth. Fine.
Need stars below horizon: Earth sphere draws over because opaque and depth test. But stars drawn first, Earth draws after and covers. Good.
Need sky at high black. Stars visible. Good.

Potential issue: Earth sphere radius 6,371,000 with camera at y=100,000. The camera is inside? No, outside sphere? Sphere center y=-R, radius R. Top at y=0. Camera y=100,000 >0, outside. Good. At ground y=10, outside. Good. The sphere is below. Good.
Need local ground plane at y=0 covers top. At high, Earth sphere visible. Good.
Need Earth sphere material vertex colors. At top, land. Good.

Potential issue: `earthGeo` with 128x64 and vertex colors. `pos.count` ~8k. Good.
Need `earth.position.y=-EARTH_RADIUS`. Good.
Need `earth` maybe frustum culled? Sphere huge, bounding sphere. Fine.
Need `earth.receiveShadow=false`. Good.

Potential issue: `scene.fog` affects Earth sphere at ground. Earth sphere mostly below ground, hidden. At horizon beyond ground, fog. Good.
Need ocean plane 20km, ground 40km. At horizon, ground plane edge at 20km? Ground extends 20km in all directions (40k). Ocean extends 20km. At z=-20km, edge. Fog density .00007 at 20km factor .86, not fully. Could see edge. Increase base to 0.0001: at 20km factor 0.98. At 10km factor 0.63. Aerial. Use 0.00009. At 20km factor 0.96. Good. At 100km negligible. Set 0.00009. Update animate base 0.00009. At ground, distant 20km hazy. Good.
Need sky horizon pale. Good.

Potential issue: `FogExp2` density units. 0.00009. At 1km factor 1-exp(-(0.09)^2)=0.008. Fine. At 20km 0.96. Good.

Need maybe hide local ground at high? At 100km, ground plane 40km appears small. Earth sphere. Fine.

Need `renderer.setPixelRatio` and composer. Good.

Need strict TS for shader strings. Use backticks. Fine.

Need no unused imports. We import EffectComposer, RenderPass, UnrealBloomPass, OutputPass. All used. Good.
Need `THREE` used. Good.

Let's write code now mentally. Need ensure no syntax errors.

Potential issue: `THREE.MathUtils.smoothstep` with alt in meters? We use `smoothstep(st.alt,70,130)` where st.alt meters, min 70m max130m. Good. For stars use km. For trail opacity use altitude meters. Good.
Potential issue: `THREE.MathUtils.smoothstep` expects x, min, max. Yes.
Potential issue: `new THREE.Color().setHSL` for instance colors. Good.
Potential issue: `bushes.setColorAt` method exists. Good.
Potential issue: `bushes.instanceColor` may be null. Use if.
Potential issue: `mesh.instanceMatrix.needsUpdate` property. Good.
Potential issue: `geometry.getAttribute('position')` returns BufferAttribute | InterleavedBufferAttribute. Cast to THREE.BufferAttribute. Good.
Potential issue: `new THREE.BufferAttribute(trailPositions,3)` with Float32Array. Good.
Potential issue: `trailAttr.setUsage` returns this. Good.
Potential issue: `trailGeo.setAttribute('position', trailAttr);` Good.
Potential issue: `trailGeo.setDrawRange(0, trail.length);` If trail.length > capacity? ensure. Good.
Potential issue: `puffGeo.getAttribute('position') as THREE.BufferAttribute` each frame. Fine.
Potential issue: `smokeGeo.getAttribute('position')` etc. Fine.
Potential issue: `smokeMat.uniforms.uScale.value` type any. Fine.
Potential issue: `ShaderMaterial` uniforms with `THREE.Color` values. Good.
Potential issue: `new THREE.CylinderGeometry(0.35,1.0,1,16,1,true)` openEnded true. Good.
Potential issue: `plumeGroup.visible` and child. Good.
Potential issue: `plumeLight` intensity. Good.
Potential issue: `renderer.setAnimationLoop(animate);` animate no args. Good.
Potential issue: `performance.now()` in Node? browser. Good.
Potential issue: `document.body` maybe null? In browser module body exists. Strict TS `document.body` type HTMLElement. Good.
Potential issue: `window.innerWidth` etc. Good.
Potential issue: `window.addEventListener('keydown', (e) => { ... })` e type KeyboardEvent inferred. Good.
Potential issue: `e.key` string. Good.
Potential issue: `button.dataset.speed` string | undefined. `Number(undefined)` NaN. But set. Good.
Potential issue: `speedButtons` const used in function before declaration? We'll define UI after functions? Let's order carefully to avoid TS "used before declaration" for const in function bodies? TS usually allows function declarations referencing later const? Example:
```
function f(){ console.log(x); }
const x=1;
```
TS may error "Block-scoped variable 'x' used before its declaration"? I think TS does not error for function body because not executed? Actually TS does report "Block-scoped variable 'x' used before its declaration" in some cases even inside function? Let's recall: 
```
function foo() { return bar; }
const bar = 1;
```
No error? I think no error because function can be called later. TS control flow doesn't flag. But to be safe, define UI before functions that use? We can define `let speedButtons: HTMLButtonElement[] = [];` early, then fill later. `function updateSpeedButtons` uses. Good.
Similarly `info` element used in animate; define `let infoEl: HTMLDivElement | null = null;` early? Or create UI before animate. Animate function defined after UI? We can define animate after UI. But animate uses `infoEl` const. If animate defined after UI, fine. We'll order: build visuals, physics, UI, resize, animate. Good. `updateSpeedButtons` defined after UI? setSpeed used by keydown after. Fine. `reset` doesn't use UI. Good.
Need `clearSmoke` function defined before rocket? We can define smoke system before rocket API. Good.
Need `updateTrailVisuals` before animate. Good.
Need `lastTrailCount` early. Good.
Need `smokeAccum` early. Good.

Let's structure code in final:
- imports
- constants/interfaces
- renderer/scene/camera
- utility random/textures
- sky/earth/lights/fog
- ground etc
- pad/tower/masts
- rocket
- plume
- smoke/contrail
- physics functions/API
- UI
- resize
- animate
- setAnimationLoop

But physics functions need `getState` used by UI/animate. Define before UI. Good.
Rocket API after smoke/contrail? `reset` uses clearSmoke. clearSmoke defined in smoke section before physics. Good.
`reset` uses camera/padCamPos/lookTarget. Defined early. Good.
`reset` uses lastTrailCount early. Good.
`step` uses trail. Good.
`getState` uses variables. Good.
`currentSpeed` uses viewerSpeed. Good.
Need `viewerSpeed` early. Good.

Need `rocketGroup` used in animate. Defined. Good.
Need `outerPlumeMat` etc. Defined.
Need `smokeMat` defined.
Need `starMat`, `skyUniforms`, `fog`. Defined.
Need `chaseOffset` defined early. Good.
Need `padCamPos`, `padLook`, `lookTarget` early. Good.
Need `infoEl` and buttons. UI before animate. Good.
Need `updateSpeedButtons` defined before animate? Animate calls. Function declaration hoisted. Fine. But `speedButtons` const defined before animate. Good.
Need `setSpeed` used by keydown. Defined before listener. Good.
Need `onResize` uses smokeMat etc. Defined after. Good.
Need `animate` uses `rocket` const. Defined before. Good.
Need `renderer.setAnimationLoop` after. Good.

Potential issue: `reset` function references `clearSmoke` which is function declaration later? We'll define clearSmoke before physics. Good.
Potential issue: `reset` references `lastTrailCount` declared early. Good.
Potential issue: `reset` references `camera` etc. Good.
Potential issue: `reset` doesn't reset `paused`. Fine.
Potential issue: `reset` should clear trail same array. `trail.length=0`. Good.
Potential issue: `reset` should clear viewer choice. `viewerSpeed=null`. Good.
Potential issue: `reset` should set rocket on pad. `rocketGroup.position`? It sets physics; animate next frame. Could also set rocketGroup position immediately. But rocketGroup defined later? reset function defined after rocketGroup? We can define physics after rocketGroup. Yes. Then reset can set rocketGroup position. But not necessary. Could set. If reset called, next frame. Fine.
Need `reset` camera. Good.

Need `state().speed` returns current. Good.
Need `paused` property. Good.

Let's consider physics state `acc` at reset. `netAcc=0.3*G0`. At t=0. Good. After step, netAcc last substep. If dt=0, no. Good.
Need `pitch` at reset 0. Good.
Need `speed` total. Good.
Need `vel` vertical. Good.

Need `step` any dt. If dt huge, while loops. At dt=1e9, 50 billion loops impossible. "any dt" but practical. Could cap? Requirement any dt. But huge could freeze. We can use while. Fine. Maybe if dt > 10000, still. Not concern.
Need fixed substep at most 0.02. Good.
Need rocket cannot go below pad. Clamp. Good.

Need mass linear during burn. `getMass` uses t. At t=200 dry. Good.
Need thrust limited to 3*m*g0 and zero after burn. Good.
Need pitch never decreases. Our smoothstep monotonic. After 150 constant. Good.
Need gravity. Good.
Need horizontal. Good.

Need speed auto. At t<10 1 else 10. If viewer choice. Good.
Need reset clears choice. Good.
Need buttons. Good.
Need overlay. Good.

Need no external assets. Canvas. Good.

Potential issue: `CanvasTexture` for marking with transparent background. MeshStandardMaterial transparent. Good.
Potential issue: flag drawing uses `ctx.fillText` with system font. No external. Good.

Need maybe add `renderer.domElement` to body before UI. Good.

Let's write final code. Need be careful with template strings in shaders containing backticks? Use backticks. No `${}` inside GLSL except maybe none. Good.

Let's draft code.

```
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
...
```
Need `OutputPass` import. Good.

Constants.

Renderer:
```
const renderer = new THREE.WebGLRenderer({ antialias:true, powerPreference:'high-performance', logarithmicDepthBuffer:true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(window.innerWidth, window.innerHeight);
...
document.body.appendChild(renderer.domElement);
```
Set body styles. Need before append? fine.
`(window as any).__renderer = renderer;` etc after scene/camera.

Scene/camera:
```
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);
const camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.1, 20000000);
camera.position.set(58,10,82);
```
Need `padCamPos` after camera. `const padCamPos = new THREE.Vector3(58,10,82);` camera.position.copy. `const padLook = new THREE.Vector3(0, PAD_TOP+32,0);` `const lookTarget=padLook.clone();` `const chaseOffset=new THREE.Vector3(42,18,62);`
Need `camera.lookAt(padLook);`

Set window __scene etc.

Random/textures. Need renderer for anisotropy. Good.

Sky. Need sunDir before. Define sunDir before sky. Lights after? Sky uses sunDir. Define `const sunDir = new THREE.Vector3(-0.45,0.72,0.35).normalize();` before sky. Then sky. Then lights.

Fog before? `const fog = new THREE.FogExp2(...); scene.fog=fog;` before ground. Good.

Ground etc.

Need `createGroundTexture` uses `renderer.capabilities.getMaxAnisotropy()`. Good.

Need `createMarkingTexture` uses `renderer`. Good.

Need `createSoftCircleTexture` no renderer.

Need build.

Let's ensure `addBeam` uses `THREE.Material` type. In TS, `THREE.Material` is class. Good.
`mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());` Need dir normalized. Good.
`mesh.position.copy(a).add(b).multiplyScalar(0.5);` This mutates mesh.position. Good. But `a` and `b` not mutated? `copy(a)` then add(b). Good.

Tower corners. Need arrays of Vector3. Use `const corners = [ ... ];` Type inferred Vector3[]. Good.
For horizontal beams:
```
for (let i=0;i<4;i++){ const a=corners[i].clone(); a.y=y; const b=corners[(i+1)%4].clone(); b.y=y; addBeam(tower,a,b,0.25,towerMat); }
```
For legs:
```
for (let i=0;i<4;i++){ const a=corners[i].clone(); a.y=y; const b=corners[i].clone(); b.y=Math.min(th,y+8); addBeam(...);}
```
Diagonals:
```
if (y+8<=th) { for i { const a=corners[i].clone(); a.y=y; const b=corners[(i+1)%4].clone(); b.y=y+8; if ((i+y/8)%2===0) addBeam(tower,a,b,0.18,towerMat); else { const a2=corners[(i+1)%4].clone(); a2.y=y; const b2=corners[i].clone(); b2.y=y+8; addBeam(...);} } }
```
Need y/8 integer. Good.

Masts similar. Use `for (let l=0; l<=levels; l++)`. Need `const y = Math.min(height, l*10);` If height not multiple. levels=Math.ceil(height/10). Use. For each level, hw. Add horizontal. For legs to next. Good.
Need catenary wires. Use line. Add to scene. Good.

Rocket. Need `addRocketMesh` helper. Use `const rocketGroup = new THREE.Group();` before. Add.
Nozzles. Need `const nozzleGeo = new THREE.CylinderGeometry(0.26,0.46,1.6,12,1,true);` Reuse geometry for all. Good.
`const nozzleMat = new THREE.MeshStandardMaterial({color:0x2b2b2e, metalness:0.85, roughness:0.35, side:THREE.DoubleSide});`
For i 0..8. `const angle = (i/8)*Math.PI*2;` center i=8. Use if i<8. Good.
Need engine section cylinder. Good.
Need fairing. Good.
Need markings. Good.
Need `rocketGroup.traverse((obj)=>{ if ((obj as THREE.Mesh).isMesh) { ... } });` Type. Use `if (obj instanceof THREE.Mesh) { obj.castShadow=true; obj.receiveShadow=true; }` But marking planes maybe cast. Fine. Could set all. Good.
Need `rocketGroup.position.set(0,PAD_TOP,0);` Good.

Plume. Need `plumeGroup` add to rocketGroup. `const plumeGroup = new THREE.Group(); rocketGroup.add(plumeGroup);` Outer/core. Need `outerPlume` variable. Good.
Need `plumeLight` add to rocketGroup. Good.

Smoke. Need arrays. Use `const SMOKE_COUNT=700;`. Initialize positions. Need `for (let i=0;i<SMOKE_COUNT;i++){ smokePos[i*3+1]=-1000; smokeSeed[i]=rand(); }` But `smokeSeed` used. Good.
Geometry attributes. Need `smokeGeo.setAttribute('aSeed', new THREE.BufferAttribute(smokeSeed,1));` Static. Good.
`const smokePoints = new THREE.Points(smokeGeo, smokeMat); smokePoints.frustumCulled=false; scene.add(smokePoints);`
Need `smokeMat.uniforms.uScale.value = window.innerHeight/(2*Math.tan(...));` after camera. Good.
`clearSmoke` function. It sets life/alpha, positions. Need attributes needsUpdate. Use `const posAttr=...`. Good.
`spawnSmokeParticle`. Need `smokeCursor` let. Good.
`updateSmoke`. Good.
Need `smokeAccum` early? We declared early. `let smokeAccum=0;` early. Good.
Need `smokeCursor` later. Good.

Contrail. Need `const softTex=createSoftCircleTexture();` Could reuse for puffs. Good.
Need `puffGeo` etc.
Need `trailLine` etc.
Need `updateTrailVisuals`. Good.
Need `lastTrailCount` early. Good.

Physics functions. Need `getState` uses `viewerSpeed`. Good.
Need `reset` uses `clearSmoke` and `lastTrailCount`. Good.
Need `rocket` object. Good.
Need `window.__rocket = rocket;`.

UI. Need `const ui = document.createElement('div');` etc. Need `const infoEl = document.createElement('div');`. `const speedButtons: HTMLButtonElement[] = [];`. Create buttons. Add event listeners. `function updateSpeedButtons():void {...}` `function setSpeed(v:number):void {...}`. Keydown. Need `updateSpeedButtons()` initial.
Need maybe `ui.style.pointerEvents='none'`; buttons container pointer auto. Good.
Need `infoEl.style.whiteSpace='pre'`. Good.
Need `document.body.appendChild(ui);`.

Resize. Need `function onResize():void {...}`. `window.addEventListener('resize', onResize);`.

Animate. Need `let lastTime = performance.now(); let elapsed=0; let ready=false; let uiAccum=0;`
Need `const tmpVec = new THREE.Vector3();` maybe avoid allocations. Use clones. Fine.
In animate, `const st = getState();` after step. Need `rocketGroup.position.set(xPos, PAD_TOP+st.alt, 0);` `xPos` global. Good.
Need `rocketGroup.rotation.z = -st.pitch;`.
Need plume. `const mass = getMass(st.t); const thrust = getThrust(st.t, mass); const burning = thrust > 0;` `const altKm = st.alt / 1000;` `const plumeLen = 18 + Math.min(altKm, 120) * 1.15;` `const plumeWidth = 1.0 + Math.min(altKm, 120) * 0.028;` `outerPlume.scale.set(plumeWidth, plumeLen, plumeWidth);` But outerPlume geometry height 1. Scale y length. Good. `outerPlume.position.y = -plumeLen * 0.5;` Core. `plumeGroup.visible = burning;` `const flick = 0.82 + 0.12*Math.sin(elapsed*47.0) + 0.06*Math.sin(elapsed*93.0);` `outerPlumeMat.uniforms.uTime.value=elapsed;` `outerPlumeMat.uniforms.uIntensity.value = burning ? 1.2*flick : 0;` `corePlumeMat...` `plumeLight.intensity = burning ? 18000*flick : 0;`
Need if `plumeGroup.visible=false`, children not render. Good.
Need update smoke. `updateSmoke(rocket.paused ? 0 : Math.min(delta * Math.min(currentSpeed(), 5), 0.1));` But if paused, no. Good.
Need update trail. `updateTrailVisuals(false);`
Need camera. Use `const rocketPos = new THREE.Vector3(xPos, PAD_TOP+st.alt, 0);` `const chase = THREE.MathUtils.smoothstep(st.alt, 70, 130);` `const desiredPos = padCamPos.clone().lerp(rocketPos.clone().add(chaseOffset), chase);` `const desiredLook = padLook.clone().lerp(rocketPos.clone().add(new THREE.Vector3(0,32,0)), chase);` This allocates. Fine.
Need if chase > 0.999 direct. Else lerp. `const k = 1 - Math.exp(-delta * 4.5);` `camera.position.lerp(desiredPos,k); lookTarget.lerp(desiredLook,k);` `camera.lookAt(lookTarget);`
Need sky. `skyMesh.position.copy(camera.position); starField.position.copy(camera.position); skyUniforms.uAltitude.value = st.alt; skyUniforms.uTime.value = elapsed; starMat.opacity = THREE.MathUtils.smoothstep(st.alt/1000, 70, 100);` `fog.density = 0.00009 * Math.exp(-(st.alt/1000)/18.0);`
Need UI. `uiAccum += delta; if (uiAccum > 0.1) { const speed = currentSpeed(); infoEl.textContent = \`T+ ${st.t.toFixed(1)} s\nALT ${(st.alt/1000).toFixed(2)} km\nVEL ${st.speed.toFixed(0)} m/s\nSPD x${speed}${rocket.paused ? '  PAUSED' : ''}\`; updateSpeedButtons(); uiAccum=0; }`
Need `composer.render();`
Need ready.
Need `renderer.setAnimationLoop(animate);`

Potential issue: `rocket.paused` property in object. Good.
Potential issue: `currentSpeed()` after step. Good.
Potential issue: `updateSpeedButtons` uses `currentSpeed`. Good.

Need maybe `window.__ready` set after first render. Good.

Let's consider if `OutputPass` with renderer toneMapping and composer. In three, OutputPass applies tone mapping and color space. If renderer.toneMapping set, OutputPass uses. Good.
Need `renderer.outputColorSpace = THREE.SRGBColorSpace;` OutputPass. Good.

Potential issue: `UnrealBloomPass` threshold with HDR. Good.
Need `composer.setPixelRatio`? We can call after creation:
`const composer = new EffectComposer(renderer); composer.setPixelRatio(Math.min(window.devicePixelRatio,2)); composer.setSize(window.innerWidth, window.innerHeight);`
Need `RenderPass`, `UnrealBloomPass`, `OutputPass`.
`const renderPass = new RenderPass(scene,camera); composer.addPass(renderPass);`
`const bloomPass = new UnrealBloomPass(new THREE.Vector2(window.innerWidth,window.innerHeight),0.9,0.5,0.85); composer.addPass(bloomPass);`
`composer.addPass(new OutputPass());`
Need `bloomPass.resolution.set` on resize. Good.
Need `composer.setSize` on resize. Good.
Need `renderer.setSize` before composer? yes.

Potential issue: `EffectComposer` with logarithmicDepthBuffer and antialias. Fine.

Need maybe `renderer.info` no.

Let's think about TypeScript strict and `THREE.Material` in addBeam. `mesh.quaternion.setFromUnitVectors` expects Vector3. Good.
`const dir = new THREE.Vector3().subVectors(b,a); const len=dir.length();` `dir.normalize()` after. Good.
`new THREE.BoxGeometry(thickness, len, thickness)` len >0. Good.
`mesh.position.copy(a).add(b).multiplyScalar(0.5);` `a` and `b` are Vector3. Good.

Need `tower` group. `addBeam(tower, ...)`. Good.
Need `scene.add(tower);`.
Need masts. `createMast` adds group and wires. Good.
Need wires line material. `const wireMat = new THREE.LineBasicMaterial({color:0x555555, transparent:true, opacity:0.35});` Good.
Need `new THREE.BufferGeometry().setFromPoints([...])`. Good.

Need ground plane. `PlaneGeometry(40000,40000)` with texture repeat 60. Good.
Need ocean plane. `PlaneGeometry(40000,20000)` position z=-10250. Extends -250 to -20250. Good.
Need beach. `PlaneGeometry(40000,80)` position z=-210? Extends -250 to -170. Good.
Need shallow. `PlaneGeometry(40000,300)` position z=-400. Extends -550 to -250. Good.
Need ocean y=0.04, beach y=0.05, shallow y=0.045. Ground y=0. Good.
Need roads y=0.08. Good.
Need buildings y. Good.
Need vegetation y. Good.
Need pad y. Good.

Potential issue: ocean plane at y=0.04 above ground, but beach at 0.05. Fine. At coast, ocean covers ground. Good.
Need ground texture repeat 60 on 40km -> 666m. Good.
Need concrete texture repeat 4 on pad boxes. Box UV each face. Fine.

Need pad slabs. Use helper:
```
function addBox(w:number,h:number,d:number,x:number,y:number,z:number,mat:THREE.Material):THREE.Mesh { const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat); m.position.set(x,y,z); m.castShadow=true; m.receiveShadow=true; scene.add(m); return m; }
```
Use for pad. Good.
Pad left/right: w=29,h=2,d=70,x=-20.5,y=1,z=0. Right x=20.5. Caps: w=12,h=2,d=10,x=0,y=1,z=30 and -30. Trench floor: w=12,h=0.2,d=50,x=0,y=0.1,z=0 dark. But pad top 2.0, trench floor at 0.2. Good. Add side walls? left/right slabs. Good.
Launch mount: four boxes at x±3,z±3? w=1.5,h=0.4,d=1.5,y=2.2. But rocket radius 1.85, clamps at ±2.5. Use. Add dark metal.
Maybe add a ring? no.
Need `const darkMetal = new THREE.MeshStandardMaterial({color:0x2e3033, metalness:0.7, roughness:0.4});`
Use for mount and trench? Trench dark material. Good.

Need tower. Use `towerMat`. Good.
Need masts. Good.

Need rocket. Need `const whiteMat = new THREE.MeshStandardMaterial({color:0xf4f4f2, roughness:0.42, metalness:0.05});`
`const darkMat = new THREE.MeshStandardMaterial({color:0x24262a, roughness:0.55, metalness:0.25});`
`const nozzleMat...`
`const engineMat...`
Need body cylinder. `new THREE.CylinderGeometry(ROCKET_RADIUS, ROCKET_RADIUS, 45, 32, 1, false)`. Good.
Need interstage. Good.
Need fairing. Good.
Need markings. Good.
Need maybe raceway? Add a thin box along body? Not necessary.
Need `rocketGroup.traverse` set cast/receive. Good.

Need plume shader. Let's write GLSL carefully.

Vertex:
```
varying vec2 vUv;
varying float vY;
void main() {
  vUv = uv;
  vY = position.y + 0.5;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
```
Fragment:
```
uniform float uTime;
uniform float uIntensity;
uniform vec3 uColorA;
uniform vec3 uColorB;
varying vec2 vUv;
varying float vY;
void main() {
  float y = clamp(vY, 0.0, 1.0);
  float bands = 0.5 + 0.5 * sin(y * 55.0 - uTime * 18.0);
  float diamonds = smoothstep(0.55, 1.0, bands) * smoothstep(0.08, 0.35, y) * (1.0 - y);
  vec3 col = mix(uColorB, uColorA, pow(y, 1.4));
  col += vec3(1.0, 0.92, 0.65) * diamonds * 0.9;
  float alpha = (0.18 + 0.82 * y) * (0.65 + 0.35 * bands) * uIntensity;
  gl_FragColor = vec4(col * uIntensity * 2.0, alpha);
}
```
Need `uIntensity` maybe 1.2. Alpha can >1? clamp? Additive. Fine.
Core material same shader with colors. Good.
Need `side: THREE.DoubleSide` for outer. Core maybe DoubleSide. Good.
Need `depthWrite:false`, `transparent:true`, `blending:AdditiveBlending`. Good.
Need `toneMapped:false`? ShaderMaterial toneMapped default true? For bloom, maybe. If toneMapped true, output tone mapped? In ShaderMaterial, tone mapping is applied only if material.toneMapped and renderer? Actually ShaderMaterial doesn't include tonemapping unless you add. I think ShaderMaterial's fragment doesn't automatically include tone mapping. So colors >1 go to composer. Good. Set `toneMapped:false` maybe. Not necessary. Could set false. Fine.

Smoke shader. Need `uScale`. Good.
Potential issue: `gl_PointSize` with logarithmic depth? no.

Need `smokeMat` uniforms `uScale`. Good.
Need `smokeGeo` attributes. Good.
Need `clearSmoke` function. It uses `smokePos` etc. Good.
Need `updateSmoke` uses `smokeGeo.getAttribute` each call. Fine.
Need `smokeAlpha` etc. Good.

Need `spawnSmokeParticle` uses `rand`. Good.
Need `smokeAccum` early. Good.
Need `smokeCursor` later. Good.
Need `updateSmoke` if dt>0 and thrust. `const thrust = getThrust(simTime, getMass(simTime));` Good.
Need `if (thrust > 0 && altitude < 3000)`. Good.
Need `smokeAccum += dt * 140;` while. Good.
Need update particles even if dt=0? If paused, no. But attributes maybe. Fine.
Need if `dt` large 0.1, spawn 14. Good.
Need `smokeSize[i] += dt * 2.2;` Good.
Need `smokeAlpha[i] = ...` if life>0. Good.
Need `smokePos[i*3] += smokeVel[i*3]*dt;` etc.
Need `smokeVel[i*3+1] += (0.5 + age * 2.0) * dt;` Good.
Need `smokeVel[i*3] *= Math.max(0, 1 - 0.35 * dt);` etc.
Need if life<=0 alpha=0. Good.
Need set attributes needsUpdate. Good.

Need contrail. `puffMat.opacity` update. Good.
Need `trailMat.opacity`. Good.
Need `updateTrailVisuals` uses `altitude` global. Good.
Need `lastTrailCount` early. Good.
Need `trailAttr` let. Good.
Need `ensureTrailCapacity` uses `trailPositions` and `trailAttr`. Good.
Potential issue: `trailPositions.subarray(0, Math.min(trailPositions.length, trail.length * 3))` if trail.length > old capacity? But ensure called when n>capacity, old capacity >= old trail length. Good. Use `trailPositions.subarray(0, trail.length * 3)` safe. Good.
Need `newArr.set(trailPositions.subarray(0, trail.length * 3));` Good.
Need `trailGeo.setAttribute('position', trailAttr);` Good.
Need `trailGeo.setDrawRange(0, trail.length);` Good.
Need `puffGeo.setDrawRange(0, count);` Good.
Need `puffPos` update. Good.

Need physics. `const rocket: RocketAPI = { paused:false, trail, reset, step, state:getState };` But `reset` function name conflicts with method? Fine.
Need `window.__rocket = rocket;`.
Need maybe `Object.defineProperty`? no.

Need UI. `const ui = document.createElement('div');` etc. Need `infoEl` variable used in animate. Define `const infoEl = document.createElement('div');` before animate. Good.
Need `speedButtons` const. Good.
Need `updateSpeedButtons` function. Good.
Need `setSpeed` function. Good.
Need keydown. Good.
Need initial update. Good.

Need resize. `function onResize(): void { ... }` Uses `smokeMat` defined. Good.
Need `window.addEventListener('resize', onResize);`.

Need animate. Need `const tmp = new THREE.Vector3();` maybe. Use clones. Fine.
Need `let lastTime = performance.now();` before animate. Good.
Need `let elapsed=0;` early? We use in updateTrailVisuals and animate. Define early before functions? `let elapsed = 0;` early. Good. We already planned. Need `let lastTrailCount = -1;` early. `let smokeAccum=0;` early. `let viewerSpeed` early. Good.
Need `let uiAccum=0;` before animate. Good.
Need `let ready=false;`.
Need `renderer.setAnimationLoop(animate);`.

Potential issue: `updateTrailVisuals` uses `elapsed` declared early. Good.
Potential issue: `reset` uses `lastTrailCount` early. Good.
Potential issue: `clearSmoke` uses `smokeAccum` early. Good.

Need `window.__ready` after first frame. Good.

Let's think about `state().speed` and `reset` clearing viewer choice. If reset called, `viewerSpeed=null`, currentSpeed returns 1 if simTime<10. Good.
Need `reset` sets `simTime=0` before `viewerSpeed=null`? Either. Good.
Need `reset` sets `altitude=0`, `xPos=0`, `vx=0`, `vy=0`, `pitch=0`, `netAcc=0.3*G0`, `trail.length=0`, `viewerSpeed=null`, `lastTrailCount=-1`, `clearSmoke()`, camera. Good.
Need `reset` maybe `smokeAccum=0` via clearSmoke. Good.
Need `reset` maybe `rocketGroup.position.set(0,PAD_TOP,0); rocketGroup.rotation.z=0;` Could add. RocketGroup defined before physics? Yes. Add. Good.
Need `reset` maybe `plumeGroup.visible=false`? animate. Not necessary.
Need `reset` camera. Good.

Need `step` appends trail even if dt>0. Good.
Need `step` if paused? External can call. Fine.
Need `step` uses `trail.push`. Good.

Need maybe `getState` returns `speed` total. Good.
Need `vel` vertical. Good.

Potential issue: `netAcc` at reset 2.943 but if state called before step, okay. At t=0. Good.
Potential issue: `pitch` variable updated in integrate. At reset 0. Good.
Potential issue: `getPitch` uses simTime. Good.

Need maybe `mass` at t after burn dry. Good.
Need thrust limit. Good.

Need camera chase at alt >70. At t maybe 7? Speed 1. Good. It will switch before t=10. Requirement once clears tower. Tower 82, chase starts 70. Good. Smooth.
Need low camera looking up. At t=0, camera fixed. Good.
Need after chase, camera within 100. Good.
Need smooth. Direct at chase>0.999. At alt 130. Transition from 70 to130. At speed 1, takes maybe 2s. Smooth. Good.
Need at high speed, direct. Good.

Need sky from rocket altitude. Good.
Need stars above 70. Good.
Need Earth curve. Good.

Potential issue: `starMat.opacity` with `transparent:true` and `depthWrite:false`. Good.
Need stars visible above 100. At 100 opacity 1. Good. At 70 0. Good. Maybe at 80 0.5. Good.
Need sky black at 100. atm exp(-100/22)=0.0105. Nearly black. Good.
Need sky at 70 atm .041. Dark. Stars appear. Good.

Need `skyUniforms.uAltitude.value = st.alt` meters. Shader `altKm = uAltitude * 0.001`. Good.
Need `uSunDir` normalized. Good.

Need `fog.density` update. Good.
Need `fog.color` maybe not. Fine.

Need `sun` shadow. Good.

Potential issue: `earth` sphere at y=-R and ground plane at y=0. At high altitude, camera sees Earth. But the local ground plane at y=0 may occlude Earth near nadir? At 100km, looking at rocket, Earth below. Ground plane 40km at y=0 is closer than Earth sphere? The Earth sphere surface at x,z within 20km is y≈ - (x²+z²)/(2R) ~ -31m at 20km. Ground plane at y=0 is above, so it occludes Earth in a 40km disk. From 100km, that disk is small. Fine.
Need ocean plane. Good.

Potential issue: `earth` material vertex colors with `MeshStandardMaterial` and `vertexColors:true`. Need `earthGeo.setAttribute('color', ...)`. Good.
Need `earth` receiveShadow false. Good.
Need `earth` maybe `frustumCulled=false`? Sphere huge, bounding. Fine.

Need `scene.fog` affects `earth` and ground. Good.

Need maybe `renderer.setClearColor(0x000000,1)`. Scene background. Good.

Need code length. Fine.

Let's now produce final code. Need ensure no syntax errors. I'll write carefully.

Double-check imports: `OutputPass` exists. If not, compile error. In three r160 yes. The environment likely latest. Good.

Potential issue: `THREE.SRGBColorSpace` for CanvasTexture. Good.
Potential issue: `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` Good.
Potential issue: `ctx` non-null assertion. Good.
Potential issue: `ctx.createImageData` etc. Good.

Let's write.

One more thought: `renderer.setAnimationLoop(animate);` with `animate` function defined as `function animate(): void`. Type accepts `((time: number, frame?: XRFrame) => void) | null`. A function with no params is assignable? In TS, yes, functions with fewer parameters are assignable. Good.

Potential issue: `const rocket: RocketAPI = { paused:false, trail, reset, step, state:getState };` `reset` function name maybe conflicts with `reset` method? Fine. `state` property function. Good.
Potential issue: `window.__rocket = rocket;` `window` any. Good.

Potential issue: `clearSmoke` function uses `smokeGeo` const defined before? We'll define smoke system before physics, so yes. `reset` defined after smoke. Good.
Potential issue: `reset` uses `rocketGroup` defined before physics. Yes.
Potential issue: `reset` uses `lastTrailCount` early. Good.
Potential issue: `reset` uses `camera` early. Good.

Potential issue: `updateTrailVisuals` uses `trailAttr` let. Good.
Potential issue: `ensureTrailCapacity` uses `trailGeo` const. Good.
Potential issue: `trailPositions` let. Good.
Potential issue: `puffGeo` const. Good.

Potential issue: `smokeMat.uniforms.uScale.value` in onResize. `smokeMat` const defined before onResize. Good.
Potential issue: `composer` const defined before onResize. Good.
Potential issue: `bloomPass` const. Good.

Potential issue: `infoEl` const defined before animate. Good.
Potential issue: `speedButtons` const. Good.

Potential issue: `setSpeed` function uses `updateSpeedButtons` function declaration. Good.
Potential issue: `updateSpeedButtons` uses `speedButtons` const defined before function? We'll define const before function. Good.
Potential issue: `setSpeed` used in keydown after. Good.

Potential issue: `updateSpeedButtons` called in animate. Good.

Potential issue: `rocket.paused` in animate. Good.

Potential issue: `currentSpeed` used in animate. Good.

Potential issue: `getState` used in animate. Good.

Potential issue: `getMass`, `getThrust` used. Good.

Potential issue: `Math.hypot` supported. Good.

Potential issue: `THREE.MathUtils.smoothstep(st.alt, 70, 130)` with alt meters. Good.
Potential issue: `THREE.MathUtils.smoothstep(st.alt/1000, 70, 100)`. Good.
Potential issue: `THREE.MathUtils.smoothstep(altitude, 2000, 30000)`. Good.

Potential issue: `puffMat.opacity` property. Good.
Potential issue: `trailMat.opacity`. Good.

Potential issue: `starMat.opacity`. Good.

Potential issue: `skyMesh.position.copy(camera.position);` sky sphere centered camera. Good.
Potential issue: `starField.position.copy(camera.position);` Good.

Potential issue: `earth` fixed. Good.

Potential issue: `fog.density` update. Good.

Potential issue: `renderer.setSize` on resize. Good.
Potential issue: `composer.setSize` on resize. Good.
Potential issue: `bloomPass.resolution.set` on resize. Good.
Potential issue: `smokeMat.uniforms.uScale.value` update. Good.

Potential issue: `window.innerWidth / window.innerHeight` if zero? no.

Potential issue: `document.body.style.margin = '0';` etc. Good.

Let's final. 