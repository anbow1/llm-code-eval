We need produce single TypeScript file, complete. Need satisfy strict tsc, three addons imports. Must be careful. Need implement large scene with physics and visuals. Need output only ts code block.

We need design comprehensive. Must compile strict. Need no errors. We can use any for window exposures. Avoid implicit any issues. Need possibly noUnused? Not specified, but strict includes noImplicitAny, strictNullChecks etc; noUnused not default. Still avoid.

We need use Three.js. Imports: * as THREE from 'three'; Sky maybe from 'three/addons/objects/Sky.js'; EffectComposer, RenderPass, UnrealBloomPass maybe. Need ensure addon types available? Usually yes. Could use from 'three/addons/...' requires package. We'll assume. Need compile maybe addon path available. Use imports:
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } maybe? Not necessary; renderer ACES. Composer final output? If use bloom composer, renderer output color space etc. OutputPass ensures tone mapping maybe. Could skip composer and use bloom? Requirement bloom. Use UnrealBloomPass. Need handle resize.

Need create renderer append canvas to body, no other HTML. But overlay requirement: "Show ... small overlay" Could create DOM element appended; page has no other HTML but we can create overlay. They said append canvas; okay overlay via JS. Buttons too. Need create three buttons and overlay. No external.

Need physics:
- constants g0, R, m0, dry.
- thrust T = 1.3*m0*g0, limited to 3*m*g0, zero after burn.
- burn 200s, mass linearly m0 to dry during burn.
- gravity g(h) = g0*(R/(R+h))^2
- pitch 0 at liftoff; after 10 s starts grow, reaching ~0.5 rad at 150s, never decreases. Need piecewise maybe smooth. "after 10s it starts to grow" reach about 0.5 at 150. Could use pitch target based time: t<=10 0; 10<t<150: 0.5 * smoothstep? At 150 0.5; after 150 hold 0.5 or continue? "never decreases" and ascent; likely hold 0.5 or slowly increase? But realistic gravity turn could increase to maybe 1.2 rad at orbit? Spec says reaching about 0.5 rad at 150 s, and never decreases. It doesn't say max. Could continue slowly? But state expected? Keep at 0.5 after 150, never decreases. However horizontal velocity limited 0.5 angle, and no orbit but okay. Maybe increase gradually after 150 to 0.8 at 200? Yet "about 0.5 rad at 150 s" and never decreases. Could cap at 0.6? Better stick to 0.5 then perhaps slowly to 0.55? But tests may check pitch at 150 ~0.5 and non-decreasing. Fine. Set after 150 maybe 0.5. Need integrate with fixed substep max .02. state acc net vertical acceleration. Need include thrust component - g? Horizontal acceleration thrust sin(pitch), vertical thrust cos(pitch) - g. Drag omitted. Need include? Not required. Mass linear during burn. Thrust limited by 3*m*g0, and zero after burn. At t=0 T=1.3 m0 g0, mass current m. limit 3*m*g0 means initial ratio 1.3 okay. As mass decreases, thrust constant, ratio increases: at dry mass T/(m g0)=1.3*550/220=3.25 > 3, limited to 3*m*g0, so throttle decreases near end? "Thrust: T = 1.3 * m0 * g0, limited to 3 * m * g0 (throttle)" implies actual thrust min(nominal, 3*m*g0). Yes.

Need mass linear from m0 to dry over burn: m = m0 - (m0-dry)*min(t/200,1). After burn mass dry. Need thrust zero after burn. But "limited to 3*m*g0 (throttle) and zero after burn." yes.

Rocket cannot below pad: alt >= 0, if below set 0 and vertical velocity max? Need handle. We'll integrate altitude h, horizontal x,z. Rocket path world. Trail one per step call. Need x,y,z world points of rocket. Need map physics alt to world. We can choose world y = alt? 1 unit 1m. Rocket 70m tall; pad ground y=0. Rocket base at alt. If alt 0 rocket base on pad. Rocket center around 35 m. World coordinates x,z horizontal. Camera etc. Earth radius 6,371,000, scene ground flat but horizon. Sky from altitude. "curve of Earth" seen near rocket. Need model Earth curvature visually. Could have large sphere Earth with radius scaled? If 1 unit=1m, Earth radius 6.37e6, camera far plane huge? Need render. Use Earth sphere radius 6.371e6 centered below at y=-R? Camera near pad y ~? Rocket climbs. To see curve from near rocket, need Earth mesh sphere with radius R centered at (0, -R, 0) so surface at y=0. But camera at altitude up to 100 km, Earth sphere visible. Need camera far plane maybe 2e7. Ground plane at y=0 around pad; horizon from sphere. But if ground plane flat large, at high alt it may look flat; can fade? Earth sphere with procedural texture? no external. Could create sphere with custom shader for ocean/land? The setting is Florida coast, ocean behind pad. Need land flat, ocean horizon. If using Earth sphere with radius R, horizon at ground is ~? camera 2m, horizon 5km. Need ocean behind pad maybe plane. Could make large ground plane 20km with ocean plane beyond. At high alt, Earth sphere visible. But overlapping. Need manage.

Alternative world scale: use 1 unit=1m, Earth radius huge. Camera far 5e7. Rocket at y=alt. Earth sphere radius 6.371e6 centered at y=-R. Ground plane local at y=0. At alt > maybe 5km hide local ground? But requirement coast view from near rocket all the way. Could keep local terrain plane, but at high altitude it's tiny. Need Earth curvature visible: sphere with radius R, material maybe blue/green. But if local ground plane covers sphere? At y=0 tangent plane, plane extends. The sphere surface curves away. At high altitude, sphere visible as curved horizon. Local plane maybe only 30km; beyond sphere. We can make local terrain plane 40km and fade? At high alt, plane appears small patch but sphere behind. Need ocean on horizon behind pad. Could make local ground plane with shader mixing land/ocean based z? Or separate ocean plane at y=0.05 behind pad (negative z) large. Camera low near pad looking up; horizon behind pad ocean. At high alt, sphere with ocean/land shader maybe.

Need realistic photograph. Use procedural canvas textures for concrete, ground, vegetation. No external. Need sky via Sky addon. Sky is physically based atmospheric scattering. Need drive sky from altitude: Sky material uniforms turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition. At altitude, sky darkens? Sky addon doesn't directly support altitude. Could overlay black based altitude or adjust exposure/rayleigh. Need sky from blue ground to black at 100 km, stars above 70. Could use custom sky shader? Sky addon plus altitude fade to black via scene background? Sky mesh is huge. We can adjust sky material uniforms? Rayleigh lower at altitude, turbidity? But to black, maybe add a large black sphere/dome with opacity based altitude? Or modify sky shader? Better use custom shader sky that blends atmospheric scattering color with black based altitude and sun. But requirement e.g. Sky addon. Could use Sky and a fullscreen background? Need stars visible above 70; if sky mesh renders, stars behind? We can add stars as points at huge radius and adjust sky opacity? Sky material transparent? Sky addon material side BackSide, depthWrite false? We can set transparent true and opacity? ShaderMaterial doesn't use opacity unless included? Sky shader has gl_FragColor = vec4(retColor, 1.0); no opacity uniform. Could set material.transparent true and material.opacity? ShaderMaterial opacity not automatically used unless shader. Could modify fragment shader? Or use scene.background color black and hide sky at high altitude? But sky should transition. Could set sky.visible false above 100km, and background black. But stars. At 70km, stars need appear; can make stars visible and maybe sky still. We can overlay stars with depthTest false and renderOrder high? Stars behind sky? If sky mesh depthWrite false and stars render after, visible. Set stars material depthTest false, transparent, opacity based altitude. Sky still bright at 70; stars may not be clearly visible if sky bright. Could fade sky brightness via renderer exposure? Not per altitude. Could modify sky material fragment shader to multiply by (1 - smoothstep(60000,100000,alt)) maybe. Sky addon shader can be modified with onBeforeCompile? Simpler custom sky shader. But requirement "atmospheric scattering in the sky (e.g. Sky addon or your own shader)" so own shader acceptable. We can create sky dome with shader that computes gradient and sun glow, and fades to black with altitude. Need stars. That may be easier and controllable. But "physically based materials" etc. We can use custom sky shader. Need no external.

Could also use Sky addon plus modify uniforms? Let's consider using Sky addon with altitude: set sky.scale? No. We can create a black overlay sphere with opacity altitude? But stars. Could set sky.material.uniforms? Sky shader has no altitude. Could adjust sunPosition below horizon? no.

Maybe use Sky addon and set renderer.toneMappingExposure lower at altitude? That would darken entire scene, not just sky, but okay? At 100km, exposure near 0.1, stars visible. But ground/rocket dark? Sun still. Could increase light. Not ideal.

Custom sky shader is robust. Need create sphere geometry radius maybe 1e7? Camera far. Sky sphere centered at camera each frame? Use large sphere radius 1e7, side BackSide, depthWrite false. Shader uses world direction? For altitude, pass uniform uAltitude. Fragment: compute view direction normalized(vWorldPosition - cameraPosition), y component. Base horizon color pale, zenith blue. Sun disk/glow based dot(dir, sunDir). Fade to black with altitude: mix(atmosphereColor, black, smoothstep(60000,100000,alt)). Stars separate points. Add sun maybe. Need haze near horizon: mix horizon pale. At high altitude, black. Stars points at radius maybe 5e6 around camera? Need visible above 70. Use Points with size attenuation false, opacity based altitude. Need depthTest false? If sky sphere depthWrite false and render order? Stars can be rendered with depthTest false, renderOrder 1. But if sky sphere renders after stars? Set sky.renderOrder = -1000, stars renderOrder=-999, depthTest false. Or stars depthTest true but sky depthWrite false. Use depthTest false. Need not be occluded by Earth? Stars should not show below horizon; can hide stars below? We can position stars upper hemisphere only (y>0). At high alt, Earth below, stars above. Good.

Need Earth sphere. Use radius 6.371e6, center (0,-R,0), maybe 64 segments. Material custom shader or MeshStandardMaterial with procedural canvas? At high alt, need blue oceans and green/brown land. Could use shader with noise? No external. Use vertex colors? Simpler create sphere with ShaderMaterial: color based on normal and procedural noise? Could use a canvas texture equirectangular generated procedurally: blue ocean with green land patches. But mapping on sphere. No external. Use CanvasTexture 1024x512, draw ocean blue, land shapes (Florida etc). But local pad at specific location? Need align. Could create Earth sphere with texture generated. But local ground plane covers near. At high alt, Earth sphere with texture. Need curve. Use MeshStandardMaterial map, roughness. But lighting? Sun directional. Earth sphere huge; material with map. Use MeshStandardMaterial maybe. But texture at 1024 low but okay. Need not external. Could generate canvas with blue ocean, green/brown continents, clouds? no. Could use shader for earth with fbm? More code. Canvas easier. Need align local Florida coast? At high altitude, not critical. But "view of coast, curve of Earth". We can make Earth sphere with ocean and land. Local ground plane with coast. At high alt, sphere.

Potential issue camera far plane and depth precision. Use logarithmicDepthBuffer? WebGLRenderer({ logarithmicDepthBuffer: true }) helps huge range. Or camera near 0.1 far 2e7. With logarithmic depth. Use renderer logarithmicDepthBuffer true. Need shadows. Shadow camera around pad. Directional light shadow map 2048. At high alt, shadows not relevant. Need sun.

Need rocket model. Build group with cylinder body radius 1.85, height maybe 70. White body with interstage darker band, engine section nozzles, nose fairing, markings canvas texture. Use CylinderGeometry, ConeGeometry? Nose fairing maybe ogive via LatheGeometry. Need 70m tall. Body from y=0? Rocket group origin at base? Need place group at alt. Let's define rocket group origin at base (engine bottom at y=0), body extends up. At pad alt=0, base at y=0? But pad top maybe y=1? Need flame trench. Rocket sits on pad, base at y=2? Physics alt=0 at pad. For visual, group.position.y = alt + padHeight maybe. But trail points world of rocket maybe base? Need consistent. Could set rocket group origin at base and position y=alt. Pad top at y=0? Concrete pad top y=0? Flame trench below. Rocket base at y=0.5? If alt=0, base at 0.5. Physics altitude is base above pad. Trail points at base. Fine. We can set rocket group position y=alt + 0.8. But then alt state not exactly world y. Trail uses rocket world base. Camera target etc. Need simple: pad top y=0, rocket base y=0.8? Hmm.

Let's define world y=0 as pad surface. Rocket group origin at base, position y = alt + 0.5 (sits slightly above). But state alt 0. Trail y = alt + 0.5. Not critical. Or set pad top at y=0.5 and rocket base y=0.5. Use alt directly. Let's set pad top at y=0.0, rocket base y=0.0? Engine nozzles might clip. Could set group origin at base and position y=alt+0.2. Trail y=alt+0.2. Fine.

Rocket height 70. Body cylinder radius 1.85 height maybe 50 from y=8 to 58. Nose fairing 12m. Engine section 8m. Interstage band at 50-54. Need markings. Use canvas texture for body with flag and lettering. Cylinder UV wraps; draw white background, vertical? Need flag and "FALCON 9" text. Canvas 1024x512. For cylinder, map around. Could draw flag at some u, text. Use MeshStandardMaterial map, roughness .5, metalness .1. But body white. Need visible interstage darker band separate cylinder. Nose fairing white. Engine section dark. Nozzles: 9? Falcon 9 has 9 Merlin engines. Create 9 small cone/cylinder nozzles at base, dark metal. Use CylinderGeometry(0.35,0.55,1.2,12,1,true) maybe open. Position around circle. Add central? 8 around +1 center. Nozzles at y=0.6? Base. Need engine section.

Rocket group orientation: pitch angle from vertical. Need rotate around z or x? Thrust angle from vertical. Let's use pitch rotation around Z? If rocket tilts in +x direction, rotation around z negative? A vector up (0,1,0) rotated around z by -pitch gives x=sin(pitch), y=cos. So group.rotation.z = -pitch. Horizontal acceleration +x. Trail x increases. Camera follows. Good. But rocket model's up axis y. group.rotation.z = -pitch. Need maybe slight roll? no.

Physics state: x horizontal, z maybe 0. Could include z? trail points {x,y,z}. Use x only, z=0. Camera follows x. Could add slight z? no.

Need trail: array of points one per step call. Keep same array object on reset. Use array of THREE.Vector3? Spec says array of {x,y,z} world points. Could use plain objects. For rendering, use BufferGeometry with positions. Need update geometry each frame. Trail one per step call, potentially many points. At speed 30 and 60fps, 1800 points/min. Fine. Could cap? Spec one per step call, no cap? Keep all. At 200s burn, 12000 points at 60fps speed 30? Actually step called each frame with dt*speed; one per frame, ~12000. Fine. After burn maybe continue? Flight lasts? Ascent to space. Need simulation maybe until 100km? The render loop continues; rocket after burn coasts. Could go very high. Need cap? No. But camera far and sky. Could let. Need maybe reset? no.

Trail rendering: use Line with BufferGeometry positions, material white transparent. Need update draw range. For line width not supported. Use LineBasicMaterial. Could use Points? Requirement visible white contrail drawn from trail points. Use Line. Maybe also a ribbon? Simpler line with opacity .7. But line 1px. Could add Tube? Too heavy. Use Line plus maybe points. Fine.

Contrail stays and drifts slowly. Trail points static; could add drift? "contrail stays in sky and drifts slowly." Could render trail with slight time-based offset? But trail points world; if drift, not exact. Could add a second visual contrail with shader? Or update geometry positions with drift based age? But trail array should be world points. We can render line with positions and apply small sinusoidal offset in shader? Use ShaderMaterial with uniform time and per-vertex age? Need age attribute. Simpler use LineBasicMaterial and update positions each frame with drift proportional to age? But then not same as trail points. Requirement trail array points; visual can drift. But "drawn from trail points" maybe. Could keep line at points; add separate smoke puffs along trail that drift. Maybe enough. We can create contrail as line plus soft sprites along trail that drift. Need not overcomplicate.

Need smoke/steam particles. Use many sprites with canvas radial gradient texture (procedural). Need soft volumetric. Create a canvas texture radial gradient white transparent. Use THREE.SpriteMaterial with map, transparent, depthWrite false, blending Normal or Additive? White smoke normal. Many sprites (e.g. 200). Each has position, velocity, life, scale, opacity. At liftoff, spawn from flame trench sideways along ground then rise. Need update with delta. Could use Points with custom shader for performance? Sprites 200 okay. Need soft. Use Sprite objects maybe 250. Each material clone? SpriteMaterial per sprite to vary opacity? Could share material but opacity per sprite not possible unless material clone. 250 materials okay. Or use Points with shader and per-particle attributes. More complex. Sprites easier. Need large billowing. Use 180 sprites. Spawn continuously while thrust and alt low. At t< maybe 20s. They roll sideways out of trench along ground then rise. Need positions relative pad. Flame trench along x? Let's design pad: concrete pad 60x60, flame trench opening under rocket extending along z? Rocket at center. Exhaust goes down into trench and out sideways along ±z? Camera low near pad looking up. Smoke rolls sideways. Use trench along x maybe. We'll create trench as dark rectangular hole? Concrete pad with a trench cut? Can't boolean. Make pad as four slabs around a central trench? Simpler: large concrete slab with dark trench rectangle on top (black plane) and side walls. Rocket above. Smoke spawn at y=0.5 around x ±? and z ±? Use trench along z axis? Let's choose trench along x (east-west) with opening under rocket, smoke exits ±x. But rocket at center. Camera at (0? maybe z=80) looking at rocket. If trench along x, smoke rolls left/right. Good. Pad 80x80. Trench dark box 12 wide (z) x 60 long (x) at y=0.05. Concrete around. But rocket base at center over trench. Need flame visible downward. Add point light at base.

Launch tower next to rocket: lattice tower at x=-12? z=0? Height 80m. Use cylinders/boxes for lattice. Need many beams. Build group with vertical legs and cross braces. Use BoxGeometry thin. Could use InstancedMesh for beams? Simpler create ~100 meshes. Fine. Tower at x=-14, z=0, base 8x8, height 80. Lattice with 4 legs, horizontal rings every 8m, diagonal braces. Use material dark gray metal. Umbilical arm to rocket maybe. Lightning masts around pad: 3 tall lattice masts 100m at positions around. Use cylinders/lattice. Could use simple tapered lattice with 3 legs and cross braces. Need tall. Use group.

Ground: flat land with green scrub vegetation, roads, low buildings. Use large plane with procedural canvas texture. Need ocean on horizon behind pad. Could create ground plane 30km x 30km with texture; ocean plane beyond at z negative? Let's set camera at z=90 looking toward -z? Rocket at origin. Ocean behind pad at negative z. Ground plane extends from z=-? If ocean behind, ground should end at coastline z=-500? Camera at z=100 looking toward origin and beyond -z, ocean horizon. Create land plane 20km x 20km centered z=5000? Hmm. Simpler: large ground plane 40km centered at (0,0,0) with texture; overlay ocean plane at y=0.02 from z=-20000 to z=-300? But ground under ocean would show through if ocean plane above. Make ocean plane large at y=0.05 covering z<-300, x all. Land plane covers z>-300. But at horizon, ocean meets sky. Need coastline. Use land plane 30km x 30km centered z=15000? Let's define pad at origin. Coastline at z=-400 (behind pad). Land from z=-400 to +20000, x ±20000. Ocean from z=-20000 to -400. Camera at z=100 looking toward -z sees pad then coastline then ocean. Good. Ground plane geometry PlaneGeometry(40000, 20400) rotated -PI/2, position z=9800? Extents z from -400 to 20000. x ±20000. Ocean plane 40000x20000 at z=-10400? Extents -20400 to -400. y=0.02. Need horizon. At eye 2m, horizon 5km, ocean plane extends 20km, okay. Sky sphere.

But Earth sphere centered y=-R, surface at y=0. Local planes at y=0 may z-fight with sphere at tangent? Sphere surface at origin y=0; plane at y=0.01. At distance, sphere curves below plane; plane floats above. At high alt, local plane visible as flat patch; okay. Could hide local ground/ocean above certain altitude? But requirement view coast from near rocket all the way. Keep. At 100km, local 40km patch tiny; Earth sphere visible. Need Earth sphere not occlude local? It is below. Fine. But Earth sphere radius huge, camera far 2e7. At ground, sphere surface at y=0, local plane at 0.02. Good.

Need Earth sphere texture. Could generate canvas 2048x1024 with ocean blue and land green/brown. Need map. Use MeshStandardMaterial? At high alt, sun. But Earth sphere receives directional light. Need maybe MeshBasicMaterial with texture and color? For aerial perspective, use MeshStandardMaterial roughness 1. But huge sphere and shadows? no. Use MeshBasicMaterial map, color maybe. It won't be lit but okay. Could use ShaderMaterial with sun? Simpler MeshBasicMaterial with map, fog false. Need aerial perspective? Local objects use fog. Earth sphere at distance should be pale blue. Could use MeshBasicMaterial color tinted. But texture. Use MeshStandardMaterial with map, roughness 1, metalness 0, fog false. Directional light. At high alt, Earth lit. Fine. Need not cast shadows. Use SphereGeometry(R, 64, 32). Position y=-R. Texture mapping. Need ensure texture not too low. 1024x512. Draw ocean #1b4f72, land #4a6b3a, deserts #8a7a4a, ice? Add noise. Use canvas. Need no external.

Sky shader: create SphereGeometry(1, 32, 16)? If radius 1 and scale? Better geometry radius 1, mesh scale 1e7, position camera? If sky sphere centered at camera, need update position each frame. Or use huge sphere at origin radius 1e7; camera moves x up to maybe 100km, still inside. But at high alt, camera y 100km, sphere radius 1e7, okay. Use BackSide. Shader uses vWorldPosition. If sphere centered at origin, direction from camera to vertex. Fine. But if camera moves, horizon not exactly? okay. Use radius 9e6, far 2e7. Sky depthWrite false, side BackSide. Need fog? no.

Sky shader:
uniform vec3 uSunDir; uniform float uAltitude; uniform vec3 uZenith; uHorizon; varying vec3 vWorldPosition;
vertex: vWorldPosition = (modelMatrix * vec4(position,1.0)).xyz; gl_Position...
fragment:
vec3 dir = normalize(vWorldPosition - cameraPosition);
float h = clamp(dir.y, -0.2, 1.0);
float horizon = pow(1.0 - max(h,0.0), 4.0); // near horizon
vec3 col = mix(uZenith, uHorizon, horizon);
// sun glow
float sun = max(dot(dir, normalize(uSunDir)),0.0);
col += vec3(1.0,0.8,0.5) * pow(sun, 64.0)*0.8;
col += vec3(1.0,0.9,0.7) * pow(sun, 8.0)*0.15;
// haze near horizon
col = mix(col, vec3(0.75,0.82,0.9), smoothstep(0.0,0.15,horizon)*0.4);
// altitude fade
float fade = smoothstep(55000.0, 100000.0, uAltitude);
col = mix(col, vec3(0.0), fade);
// below horizon dark? if dir.y<0, maybe earth not sky. Sphere behind earth; okay.
gl_FragColor = vec4(col,1.0);
Need tone mapping? ShaderMaterial not tone mapped by default? ShaderMaterial toneMapped true? It may apply? For ShaderMaterial, tone mapping not automatically unless include. But renderer toneMapping applies to built-in materials; ShaderMaterial maybe not unless include tonemapping_fragment. Could just output. Fine.

Stars: BufferGeometry positions on sphere radius 5e6? Need camera far. Generate 2000 random points on upper hemisphere radius 4e6 around origin. PointsMaterial size 2? sizeAttenuation false? If sizeAttenuation false, size in pixels. Use size 1.5, transparent, opacity 0. depthTest false, depthWrite false. Need stars appear above 70km. Set material.opacity = smoothstep(70000,100000,alt) maybe. At 100km 1. But if sky black at 100, visible. At 70, 0.2. "clearly visible above 100". Good. Render order maybe 2. Need stars not visible through Earth? They are upper hemisphere, Earth below. Fine. But if camera at high alt, stars sphere centered origin, camera inside. Good.

Sun: DirectionalLight position maybe (-1, 1, 0.5) normalized * distance. Need sun in sky shader same direction. Use sunDir = new THREE.Vector3(-0.4, 0.7, 0.6).normalize? Camera looks toward -z; sun maybe behind? For launch photograph, sun low. Let's set sunDir = (0.5, 0.55, -0.6) normalized? If camera at z=100 looking -z, sun in front upper right. Good. DirectionalLight position = sunDir * 1000. Shadow camera around pad. Need light target at pad. At high alt, directional light still. Shadow camera maybe left/right ±100, top/bottom ±100, near 1 far 2000. But light position 1000 from origin. Fine. Need shadow map. Rocket casts shadow. At liftoff, shadow. Use renderer.shadowMap.enabled = true; type PCFSoftShadowMap. Need materials cast/receive. Ground receive. Rocket cast. Tower cast. Pad receive/cast. At high alt, shadow camera not follow; okay.

Need camera. Low camera near pad looking up at liftoff. Once rocket clears tower (alt > maybe 90m) viewer travels with it close within ~100m. Smooth. Need camera path. At t<10 maybe camera at (0, 3, 90) looking at rocket base+30? Low. As rocket ascends, camera follows. Need smooth. Could compute desired camera position based on rocket position and altitude. For t< maybe alt<100, camera fixed near pad at (0, 4, 95) looking at rocket center (x, alt+35, z). But if rocket moves x, camera fixed. Once alt > 90, chase. Need transition smooth. Use camera position lerp with delta. Desired:
- if alt < 100: pos = (0, 4 + alt*0.02? maybe, 95) ; target = rocket pos + (0,35,0). But as rocket rises, target up; camera low looking up. At alt 100, rocket 100m up, camera at 4m, distance 95, angle 46°. Good.
- chase: offset relative to rocket: behind and side: (x - 60? Actually camera should be within 100m). Rocket tilts +x, camera maybe at x - 70, y + 20, z + 70? Distance ~100. Need see coast and curve. For ascent, camera close. Use offset = (-45, 25, 70) rotated? If rocket x increases, camera follows. At high alt, camera y = alt+25. Look at rocket center. Need see Earth below? Camera near rocket looking at rocket, Earth in background. If camera behind and above? To see curve, maybe camera slightly below rocket looking up? But then Earth not visible. Requirement "rocket, plume and view of coast, curve of Earth and then space are seen from near rocket". A chase plane could be beside/above looking at rocket with Earth below. If camera at rocket y+20 and z+70, looking at rocket, horizon behind rocket? The view includes Earth below if camera pitched down? Looking at rocket center, Earth may be lower part. At high alt, black sky and Earth below. Good.
- For high alt, camera offset maybe (-60, 30, 80) from rocket. Distance ~105. Within about 100? Use (-50, 20, 70) distance 88. Good. But rocket 70m tall, camera 88m away, sees whole. At alt 100km, camera y=100020. Earth radius 6371km, horizon. Good.
Need smooth camera motion. Use damp: camera.position.lerp(desired, 1 - exp(-k*dt)). But if speed 30, dt render real. Use real delta not sim. Need camera target smooth. Use lookAt target smoothed. For initial fixed, maybe camera at (0,4,95). At t<10 speed 1, liftoff. Once alt > tower height maybe 90, chase. Transition: desired chase when alt > 80. But if camera fixed until 80 then chase, smooth lerp. Need camera not inside tower. Fine.

Need render loop:
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => { const dt = Math.min(clock.getDelta(), 1/30); if (!rocket.paused) rocket.step(dt * rocket.state().speed); update visuals with dt, elapsed; update camera; composer.render(); if first frame ready true; });
But state().speed returns current. Need speed logic: speed = 1 for t<10, then 10 unless viewer chose. Keys 1,2,3 and buttons set x1,x10,x30. reset clears viewer choice. Need implement. `state().speed` current value. If viewerChoice null: t<10 ?1:10. If choice set: choice. Reset sets viewerChoice=null. Buttons. Need overlay show speed. Also mission data T+ time, altitude km, velocity. Update overlay each frame maybe.

Need physics step any dt use substeps <=0.02. Need avoid huge loops if dt huge. dt from render max 1/30*speed max 30 => 1s, 50 substeps. Fine. But step(dt) any dt maybe 1000 -> 50000 substeps; okay maybe. Could cap? Spec any dt; use substeps. We'll loop while remaining > 0, h=min(0.02, remaining). Need state t. At each substep update. Need trail one per step call, not per substep. Push after all substeps. Need if dt=0? push? "one per step() call" yes even dt 0? Could push current point. Fine. Need reset trail emptied keep same array object: `trail.length = 0;` not reassign. Need reset state. Need paused? reset maybe paused false? Spec reset time 0, rocket on pad, trail emptied, speed choice cleared. Paused? likely keep? Could set paused=false? Maybe reset should unpause? Not specified. Keep paused? Hmm. We'll set paused=false? Might be expected? Could leave. But reset should allow. I'd set paused=false? The viewer may pause then reset; maybe still paused. Not specified. Better not change paused? But reset time 0. We'll leave paused as is. But speed choice cleared. Need state speed. Need expose window.__rocket. Need type.

Physics details:
interface RocketState { t, alt, vel, acc, pitch, speed }
class? Use object with methods. Need `window.__rocket = rocket;` with any. We can define interface for window? Use `(window as any).__rocket = rocket;`.

State variables:
let simTime=0, altitude=0, verticalVel=0, horizontalVel=0, x=0, z=0, pitch=0, acc=0, speed=...
mass computed.
Thrust:
const mDot? mass = m0 - (m0-dry)*Math.min(simTime/BURN,1) if t<BURN else dry.
nominal = 1.3*m0*g0;
if simTime < BURN: thrust = Math.min(nominal, 3*mass*g0); else 0.
g = g0 * (R/(R+alt))^2.
pitch = computePitch(simTime). Need at t=10 starts. Use smoothstep from 10 to 150: `const u = clamp((t-10)/140,0,1); pitch = 0.5 * (u*u*(3-2*u));` At t=150 exactly 0.5. After 150 hold. Never decreases. At t<10 0.
Accelerations:
ax = thrust * Math.sin(pitch) / mass;
ay = thrust * Math.cos(pitch) / mass - g;
But if on pad and ay<0, cannot go below. At t=0 thrust 1.3 m0 g0, mass m0 => ay=0.3g0 positive. Good.
Integrate semi-implicit Euler:
verticalVel += ay*h; horizontalVel += ax*h; altitude += verticalVel*h; x += horizontalVel*h; z maybe 0.
If altitude < 0: altitude=0; if verticalVel<0 verticalVel=0; maybe horizontal? no. acc? state acc net vertical acceleration. If on pad and ay negative, acc negative? But cannot go below. Could set acc=0 if clamped? Spec net vertical acceleration. At pad before liftoff? Thrust > weight so positive. After? no. If clamped, maybe acc=0. We'll compute ay and if altitude<=0 and verticalVel<=0 and ay<0 set ay=0? But state acc should net. Hmm. Use actual acceleration. If clamped, vertical velocity 0, acceleration maybe 0 due normal. But not important. Set acc = ay.
Need horizontal position x. z=0.
Need speed = Math.hypot(horizontalVel, verticalVel) maybe 3D. state speed returns current time scale, not velocity speed. Wait spec: state(): { t, alt, vel, acc, pitch, speed } and "state().speed returns the current value" referring playback speed. So `speed` is time scale, not velocity magnitude. But state also has `vel` (m/s). So speed = playback speed. Need not include velocity magnitude. Good. `vel` vertical velocity? likely vertical velocity. Could be speed? They say state { t, alt (m), vel (m/s), acc..., pitch, speed }. `vel` likely vertical velocity. Use verticalVel. `speed` playback. Good.

Need mass not in state. Fine.

Need trail point world of rocket. Use x, altitude + baseOffset, z. But if pitch, rocket base at group position. Use x, alt + 0.2, 0. Trail array plain. Need one per step. `trail.push({x: x, y: altitude + 0.2, z: 0});`. Keep same array.

Need visual update:
- rocketGroup.position.set(x, altitude + 0.2, 0)
- rocketGroup.rotation.z = -pitch
- plume visible if thrust>0 and t<burn. Need plume length based on thrust and altitude. Create plume group attached to rocket? If attached, rotates with rocket. Use cone/cylinder with additive material. Need core white-yellow, outer orange. Use multiple meshes: inner cone (CylinderGeometry radius top? Actually plume extends downward from nozzles. Rocket local y=0 base, plume extends negative y. Create cone geometry with height 1, radius? Use CylinderGeometry(0.6, 2.5, 1, 16, 1, true) oriented? Cylinder axis y. Position y=-length/2. Scale y length. Need cone widening downward? CylinderGeometry(radiusTop, radiusBottom, height). Top at +h/2, bottom -h/2. We want top near nozzle radius 0.8, bottom wider 2.5. So radiusTop=0.8, radiusBottom=2.5. Position y=-h/2. Scale y = length. But geometry height 1, scale y length. Need material additive, transparent, depthWrite false. Inner core white-yellow, outer orange. Add point light at base. Mach diamonds: small glowing spheres/cones along plume? Could add 3 torus? Maybe use small spheres with additive. Welcome. Add 3 diamond shapes (OctahedronGeometry) along plume, scale. But if plume length changes, position. Could create group with diamonds at y=-length*0.2 etc. Simpler add 3 small spheres with additive material inside plume, update positions. Need not perfect.

Plume length: at sea level maybe 25m, grows as air thins. `plumeLength = 20 + 30 * smoothstep(0, 60000, alt) + thrustRatio*10`. At high alt, 60m. Width scale 1 + alt/50000. Need flicker: scale x/z with sin(time*...). Use elapsed. Light intensity flicker. PointLight at rocket base, color orange, intensity maybe 5? In three r155 physically correct lights? Use intensity high? Need test. Use `new THREE.PointLight(0xffaa33, 0, 300, 2)`? With physically correct, intensity in candela. Could set 5000? Hmm. Three r160 uses physically correct by default? `useLegacyLights` removed? PointLight intensity in candela; for 100m need high. Set intensity 20000, distance 400, decay 2. But might blow. We can set 8000. Need flicker. Add light to scene at rocket base world, not attached? If attached, moves. Add to rocketGroup at y=-2. But point light shadows? no. Intensity update. Also add a second light for pad? The plume light should light pad and rocket. Attached at base. At liftoff, near pad. Good.

Need smoke particles. Create class? Use arrays of objects with sprite. Need update. Use `smokeTexture` canvas radial gradient. SpriteMaterial per sprite with map, color white, transparent, opacity, depthWrite false, blending NormalBlending. Need maybe `sizeAttenuation` true default. Scale in world units. Spawn at pad. Need large clouds. At liftoff, spawn rate high. Use accumulator. Since render dt real, but simulation speed maybe 10/30. Smoke should follow sim time? Use dt * speed? For visual, if speed 30, smoke should evolve faster? The scene time scale. Use `simDt = dt * speed` for particles? But camera smoothing real. For smoke, use simDt maybe. At t<10 speed 1. After 10 speed 10, smoke from pad should dissipate quickly. Fine. But if paused, no spawn/update? Could still update? Probably pause all. Use if !paused update with simDt. Need spawn based on sim time and thrust. At t< maybe 25s and altitude<200. Spawn from trench. Need large billowing white steam. Use 220 sprites. Each particle has life, maxLife, velocity, scale0, scale1, opacity. On spawn: position around trench exits: x = ±(10+rand*20), y=1+rand*3, z=(rand-0.5)*8. Velocity outward x ±(5+rand*10), y=1+rand*3, z random. Then as life increases, y velocity increases (rise), x slows. Scale grows from 5 to 30. Opacity fades. Need "roll sideways out of flame trench along ground and then rise." Set initial y low, vy small, then buoyancy after age>1. Use update: pos += vel*dt; vel.y += 0.5*dt? Actually rise. scale = lerp. opacity = sin? Use material.opacity = baseOpacity * (1 - age/maxLife) * smoothstep(0,0.2,age). Need soft. Use color slightly gray. At high speed, many. Need spawn accumulator based on simDt * rate. Rate maybe 40/s while thrust and alt<100. Max 220. At speed 10, 400/s, pool cycles. Fine.

Need contrail. Trail line. Also maybe smoke puffs along trail? Could create a second set of sprites for contrail? Requirement contrail stays and drifts slowly. A line is visible but not volumetric. Could add a `THREE.Line` with white transparent. Maybe enough. To drift, we can update line positions with a small offset based on age? But line geometry from trail points. Could store base positions and each frame add drift vector proportional to age? Need age per point. We can create Float32Array positions and ages. On step, push point. But trail array plain. For rendering, maintain separate arrays. Simpler: line geometry positions from trail, and material opacity. Drift not implemented. Could add a subtle vertex shader to line? LineBasicMaterial doesn't support custom. Use ShaderMaterial for line with attribute age and uniform time; vertex offset x += sin(...)*age*0.01? But line width. Could do. Need update age attribute. But not necessary? Requirement explicit. Let's implement contrail as `THREE.Points` with soft texture along trail? Points can drift via shader? Hmm.

Maybe create a `THREE.Line` with `LineBasicMaterial` and update positions each frame by adding drift based on point index/age. But then trail array remains original; visual line drifts. "drawn from trail points" yes. We can maintain `trailVisualPositions` and each frame compute from trail points plus drift. For each point i, age = simTime - t_i? We don't store t per point. Could approximate age by index difference * average dt? Better store separate `trailTimes` array. But trail array only points. We can maintain `trailTimes` parallel. On step push simTime. On reset clear. Then update line positions: for each point, age = simTime - trailTimes[i]; drift = age * 0.02? "drifts slowly" maybe x += age*0.5? At 100s, 50m. Use wind vector (2,0,1) m/s? Contrail drifts slowly. But if line points move, the line may not connect to rocket? The newest point age 0. Older drift. Good. Update positions each frame. Need line geometry with max? We can allocate dynamic buffer for trail length. Since trail can grow, allocate capacity maybe 20000. Use BufferAttribute with usage DynamicDrawUsage. On each frame, if trail length > capacity, recreate? Could allocate 50000. 50000*3 floats ~600KB. Fine. Set drawRange. Need line. For each point, base x,y,z plus drift vector * age. Use wind (1.5,0,0.8). At high alt, contrail stays. But line may be huge. Fine.
Need also maybe a soft contrail using Points with same positions? Could use PointsMaterial with smoke texture, size 8, transparent, opacity .25, depthWrite false. But points size in world? sizeAttenuation true. At high alt, 8m puffs. Could add. But line enough. Maybe add both line and points for visibility. Points with soft texture and opacity .18. Update same positions. Need not too heavy. Use 50000 points maybe. DrawRange. Good.

Need camera and scene update. Need overlay. Need buttons. Need key handlers. Need resize.

Need renderer settings:
const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
Need style canvas display block. Body margin 0 via JS? Could set document.body.style.margin='0'; overflow hidden. No HTML. Fine.

Scene:
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xb8c8d8, 0.00008?) Need aerial perspective. At 20km, exp2 density 0.00008 => exp(-(0.00008*20000)^2)=exp(-2.56)=0.077, strong. Maybe 0.00003. At 5km, 0.02. Use FogExp2(0xc8d6e5, 0.000035). But at high alt, fog would hide Earth? Fog affects materials with fog true. Earth material fog false. Local ground fades. Good. Sky no fog. At high alt, fog color maybe dark? Could update fog color/density with altitude? Aerial perspective. At high alt, less atmosphere. Set fog density = 0.000035 * (1 - smoothstep(0,100000,alt)*0.9). Color lerp pale to dark blue? But local ground far. Fine.

Camera: PerspectiveCamera(55, aspect, 0.1, 20000000). Need near 0.1, far 2e7. Logarithmic depth. At ground, near 0.1. Good. Position initial (0,4,95). LookAt (0,35,0).

Lights:
const sunDir = new THREE.Vector3(0.45,0.55,-0.7).normalize(); // from origin toward sun? DirectionalLight position = sunDir*1000. Light direction from position to target (0,0,0) = -sunDir. Sky sunDir should be direction from camera to sun = sunDir. Good.
const sun = new THREE.DirectionalLight(0xfff2dd, 3.0); sun.position.copy(sunDir).multiplyScalar(1000); sun.castShadow=true; shadow map 2048; camera left/right ±120, top/bottom ±120, near 1, far 2500; bias -0.0005. Need target at (0,0,0). Add target.
const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a3a, 0.8); maybe.
Ambient? no.
Need tone mapping exposure maybe 1.1.

Ground:
Procedural texture canvas 1024. Need draw green scrub, roads, buildings? Could draw texture with noise, patches, roads. Use CanvasTexture, wrap Repeat, repeat maybe 20. But roads should be around pad. If texture repeats, roads repeat. Could create large ground texture 2048 with roads and buildings drawn at specific locations? Map plane 40km, texture 2048 => 20m/pixel, roads visible. Draw green base, noise, darker scrub, roads lines, low buildings rectangles. But plane is 40km x 20km; texture aspect. Use 2048x1024. Draw. Repeat 1. Need anisotropy. Use MeshStandardMaterial map, roughness 1. Ground receiveShadow. Geometry PlaneGeometry(40000, 20400, 1,1) rotated -PI/2, position z=9800? Let's compute: plane local x width 40000, y height 20400. After rotate -PI/2, local y maps to z? PlaneGeometry in XY, rotate -PI/2 around X: y -> -z? A point (x,y,0) -> (x,0,-y)? Rotation -90: y' = y cos - z sin =0; z' = y sin + z cos = -y. So local y positive -> z negative. If position z=9800, extents z = 9800 ±10200 => -400 to 20000. Good. x ±20000. So land from z=-400 to 20000. Good.
Ocean plane: PlaneGeometry(40000, 20000) rotate, position z=-10400? Extents z=-20400 to -400. y=0.03. Material MeshStandardMaterial color 0x1b4f72, roughness 0.25, metalness 0.0, transparent? Maybe. Add subtle normal? no. Could use shader for waves? Not necessary. Use MeshStandardMaterial with color, roughness 0.2, metalness 0.1. It will reflect sun? no env. Add a large plane. At horizon, fog. Need coastline maybe a beach strip: plane 40000x60 at z=-370, y=0.04, color sand. Good.
Roads and low buildings around pad: Use actual meshes near pad for detail. Add roads as dark planes strips, buildings as boxes with roofs. Place around pad at distances 100-500m. Need low buildings. Use simple boxes with gray/white. Add roads: two long strips crossing. Use PlaneGeometry(8, 2000) etc at y=0.06. Rotate. Add road markings? no.
Vegetation: low scrub. Could add many small dark green cones/spheres? Use InstancedMesh of low bushes around, but 1000. Use simple. Need flat land with green scrub. Texture enough, plus some bushes near. Add 200 instanced low spheres/cones? Use InstancedMesh with IcosahedronGeometry(1,0) scaled. Place random within 2km, avoid pad. Material green. Cast shadow? maybe no. Good.
Need pad:
- concrete pad: BoxGeometry(80,1,80) at y=-0.5? Top y=0. Material concrete texture. But trench. Could make pad as four boxes around trench. Trench along x: opening width z=12, length x=60. Pad overall 80x80. Four slabs:
  - north slab z from 6 to 40: Box(80,1,34) pos z=23, y=-0.5.
  - south slab z -40 to -6: Box(80,1,34) pos z=-23.
  - west/east? Actually trench along x, opening x -30..30, z -6..6. Need side slabs at x beyond ±30? Pad x -40..40. Add two boxes x -40..-30 and 30..40, z -6..6. But trench extends x -30..30. Good.
Could simpler use one big box and a dark trench plane on top; no actual hole. But flame trench should look. Use dark box slightly above pad? Hmm. Use four slabs with gap. Add trench floor dark at y=-2, side walls. Rocket base over gap. Good.
Concrete material with canvas texture. Need texture repeat. Create concrete canvas 512 with noise, cracks. Use MeshStandardMaterial map, roughness .9. For boxes, UV. Fine.
Flame trench: dark box floor 60x1x12 at y=-2.5, material dark. Side walls maybe. Add inner glow? no.
- launch tower at x=-14, z=0? But trench along x, tower next to rocket. Put tower at x=-14, z=0, base 8x8. Height 85. Lattice. Need not intersect rocket. Rocket radius 1.85, tower at -14. Good.
- lightning masts around pad: positions (60,0,60), (-60,0,60), (0,0,-70)? But ocean behind at z=-400, okay. Height 120. Lattice. Use cylinders? Build simple 3-leg lattice with cross braces. Could use `createLatticeMast(height, baseWidth, topWidth)`. Use cylinders between points. Need function to create beam between two points: cylinder geometry radius, height, align. Use `new THREE.CylinderGeometry(r,r,1,6)` and position midpoint, quaternion setFromUnitVectors(up, dir). Scale y length. Many meshes. For performance okay. Use shared geometry? Could create per beam. 3 masts * maybe 50 beams =150. Fine.
- tower lattice: 4 legs, horizontal rings, diagonals. Use beam function. Material metal dark. Add elevator shaft? no.
- umbilical arm from tower to rocket at y=50. Box beam. Maybe.
- low buildings: boxes around. Use materials.

Rocket:
Need create canvas texture for body. Function makeRocketTexture(): CanvasTexture. Canvas 1024x512. Fill white. Add vertical panel lines? Draw flag at u=0.25? For cylinder, texture wraps. Need text "FALCON 9" maybe. Draw at x=200, y=250. Since cylinder UV, text may appear. Use black. Flag: draw US flag simplified at x=700,y=150, width 120 height 70. Need canvas. Set colorSpace SRGB. anisotropy.
Body: CylinderGeometry(1.85,1.85,50,32,1,false) position y=8+25=33? Let's define:
- engine section from y=0 to 8: cylinder radius 1.85 height 8, dark metal, pos y=4.
- body from y=8 to 58: height 50, pos y=33, white texture.
- interstage band from y=50 to 54? Overlaps body. Could add cylinder radius 1.9 height 4 at y=52, dark gray. But body extends to 58. Maybe body 8-50 (42), interstage 50-54, upper body 54-58? Falcon 9: first stage ~42m, interstage ~4m, second stage ~13m, fairing ~13m. Total 70. Let's set:
engine 0-6 (6)
first stage body 6-48 (42) white
interstage 48-52 (4) dark
second stage 52-58 (6) white
fairing 58-70 (12) white ogive.
Total 70.
Body cylinder first stage radius 1.85 height 42 pos y=27. Texture.
Interstage cylinder radius 1.9 height 4 pos y=50, dark.
Second stage cylinder radius 1.85 height 6 pos y=55, white.
Fairing: LatheGeometry profile from y=0 to 12? Need create points for ogive. Radius at base 1.85, then curve to 0 at top. Use LatheGeometry with points (radius, y) from y=0 to 12. Points: (1.85,0), (1.8,2), (1.6,5), (1.2,8), (0.6,10.5), (0,12). Lathe around Y. Position y=58. Material white. Add maybe separation line.
Nose tip? fairing.
Markings: body texture. Also add flag as separate plane? Texture enough. Need "visible interstage and darker band". Good.
Nozzles: 9. Create group at y=0.2. For i 0..8: angle; radius 0.9 for outer 8, center. Nozzle geometry CylinderGeometry(0.28,0.55,1.4,12,1,true) maybe open. Material metal dark, side double. Position y=0.7? Nozzle extends from y=0 to 1.4? Engine section starts 0. If nozzle bottom at y=0, center y=0.7. But rocket base at y=0. Nozzles below? Actually engine nozzles at bottom, base y=0. Put nozzle center y=0.7, height 1.4 => bottom 0. Good. Engine section cylinder from y=1.4 to 6? Let's adjust: engine section 0-6 includes nozzles. Nozzles at bottom. Body starts 6. Fine.
Need engine section cylinder radius 1.85 height 4.6 pos y=3.7? from 1.4 to 6. Dark. Nozzles below. Good.
Rocket group origin at base y=0. At pad, group y=alt+0.2. Nozzles bottom at 0.2. Good.
Need cast shadows: traverse set castShadow true, receiveShadow maybe.

Plume:
Create group child of rocket at y=0.0. Inner cone geometry CylinderGeometry(0.7, 1.8, 1, 16,1,true), material additive white-yellow, transparent opacity .9, depthWrite false, side DoubleSide. Position y=-0.5? If height 1 scaled length, top at 0? Geometry centered; position y=-length/2. But if child group, set mesh.position.y = -length/2; scale.y=length. Need top at 0. Good.
Outer cone radius top 1.2 bottom 3.5, material orange additive opacity .5. Similar.
Mach diamonds: 3 small octahedrons with additive material, positions along -length*0.2 etc. Scale maybe 0.8. Need update.
Plume light: PointLight child at y=-2. Color 0xffb060, intensity 0, distance 500, decay 2. Add.
Need flicker using elapsed and random. Use deterministic sin. `const flicker = 0.85 + 0.15*Math.sin(elapsed*40)+0.05*Math.sin(elapsed*97)`. Light intensity = thrust>0 ? 12000*flicker*(1 - alt/100000?) : 0. But at high alt, still. Maybe 8000. Need physically correct. Use 20000. We'll see.

Smoke:
Need create texture. `makeSoftCircleTexture()` canvas 128, radial gradient white center to transparent. Use CanvasTexture. SpriteMaterial map, color 0xffffff, transparent true, depthWrite false, blending NormalBlending. Maybe `opacity` per sprite. Need `material.rotation` random. Sprite scale.
Pool 260. Each sprite visible false. Spawn. Update.
Need maybe smoke color slightly gray. Use material color 0xf2f2f2.
Need large billowing. At spawn scale 4-8, grows to 25-40. Opacity .5. Use depthWrite false. Render order maybe 5.
Need smoke not cast shadows.

Contrail:
Line geometry capacity 60000. positions Float32Array. ages? We'll update from trail and trailTimes. Need `trailTimes` array. On step push simTime. But if step called with dt, after substeps simTime updated. Push current. On reset clear. Need line positions update each frame. `const maxTrail = 60000;` If trail length > max, maybe still draw last? Spec trail array all. Visual can draw last max. But line from all? Could allocate dynamic and recreate if exceed. Simpler max 100000. At 60fps 1.7h. Fine. Use 100000. Memory 1.2MB. Good.
Line material: `new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.75, depthWrite: false })`. But line may be hidden by fog? material fog true default; at high alt fog density low. Fine.
Contrail points: `new THREE.Points(geometry, new THREE.PointsMaterial({ map: smokeTexture, color: 0xffffff, size: 12, transparent:true, opacity:0.18, depthWrite:false, sizeAttenuation:true, blending: NormalBlending }))`. But using same geometry with line? Points and Line can share geometry. Yes. But drawRange. Need update positions. Points size 12m. At high alt, visible. Could be too much. Use opacity .12.
Drift: wind = (1.2, 0.0, 0.6). For each point i, age = max(0, simTime - trailTimes[i]); pos = base + wind*age*0.5? "drifts slowly" maybe 0.5 m/s. Use 0.8. At 200s, 160m. Fine. But line newest at rocket. Good.
Need update geometry attributes each frame. For performance, only if trail length changed or every frame due drift. 100k* operations each frame maybe okay. At 60fps 6M ops. Fine. But if 100k, maybe. Use max 30000? At speed 30, 200s -> 12000. After burn, continues. Could cap visual to last 30000. Use maxTrail=40000. If trail length > max, draw last max. But line from older points? We can draw all up to max. Use start index. Simpler max 60000. Fine.
Need set drawRange(0, count). For line, if count<2 hide. For points, count.
Need geometry bounding sphere? For line, frustum culling may cull incorrectly. Set `line.frustumCulled = false; points.frustumCulled=false;`.

Stars:
Generate positions. Need maybe 1500. Use random spherical upper hemisphere. radius 5e6. PointsMaterial size 2.0, sizeAttenuation false, transparent true, opacity 0, depthWrite false, depthTest false. Color white. Add. Update opacity based alt. Need renderOrder maybe 10. But if depthTest false, stars render over rocket? They are behind but depthTest false means always on top, could overlay rocket. Bad. Use depthTest true? Sky depthWrite false, Earth depthWrite true. Stars at radius 5e6 behind Earth? Depth test will occlude by Earth. But sky sphere depthWrite false, so stars visible. Set depthTest true, depthWrite false. Render order default. Since sky depthWrite false, stars pass. Earth writes depth, occludes. Good. But stars at 5e6, camera far 2e7. Fine. At ground, opacity 0. At high, visible. They may be occluded by local ground? below horizon. Good.
Need stars clearly visible above 100. opacity = smoothstep(70000,100000,alt). At 100k 1. Size 2.5. Maybe 2500 stars.

Sky altitude uniform update. `skyMat.uniforms.uAltitude.value = altitude;` Need sun direction. Sky mesh position maybe camera? If sphere at origin radius 9e6, camera moves x up to maybe 100km, negligible. Fine. But at high alt, camera y 100km, inside. Good.

Earth:
Need Earth sphere with texture. But local ground plane at y=0 and Earth sphere surface at y=0. At high alt, Earth sphere visible. Need maybe hide local ground/ocean when altitude > 20km? But requirement coast view all the way. Keep. However local ground plane at y=0 extends 40km; from 100km, it's a small square, might look odd. But Earth sphere behind. Fine.
Earth sphere material: MeshStandardMaterial map earthTexture, roughness 1, metalness 0, fog false. Need `side: THREE.FrontSide`. SphereGeometry(R, 64, 32). Position y=-R. It will be huge; camera inside? Camera at y=100km, distance from center R+100km > R, outside. Good. At ground, camera y=4, distance R+4 > R, just outside. Near plane 0.1, sphere surface at y=0. Local plane at 0.02. Good. But sphere geometry with radius 6.37e6 and camera near surface, depth precision with logarithmic. Fine.
Need Earth texture mapping. Canvas 1024x512. Draw ocean, land. Use simple noise. Could draw random blobs. Need Florida? Not necessary. But maybe draw a green peninsula near center? The local pad at texture coordinate? Hard. Not important. Use blue with green/brown continents. Add polar ice. Use `texture.colorSpace = SRGBColorSpace`.
Need maybe clouds? no.

Aerial perspective: scene.fog. For Earth material fog false. For local objects fog true. Sky no. Good.

Camera update:
Need variables `cameraTarget = new THREE.Vector3(0,35,0);` smooth.
Each frame:
const rocketPos = new THREE.Vector3(x, altitude+0.2, 0);
const rocketCenter = rocketPos + (0,35,0) maybe rotated? Use group local center? Rocket tilts, center offset. Could compute `rocketCenter.set(0,35,0).applyQuaternion(rocketGroup.quaternion).add(rocketGroup.position)`. But group rotation z. Use.
Desired camera:
if altitude < 90:
  desiredPos.set(0, 4, 95); // maybe slight x follow? fixed.
  desiredTarget.copy(rocketCenter);
else:
  // chase offset in world. Need relative to rocket orientation? Use fixed offset (-55, 22, 75). But rocket moves +x. Camera at x-55, z+75. Distance sqrt(55^2+22^2+75^2)=95. Good.
  desiredPos.copy(rocketPos).add(new THREE.Vector3(-55, 22, 75));
  desiredTarget.copy(rocketCenter);
But at transition alt=90, desiredPos jumps from (0,4,95) to (x-55, alt+22,75). Smooth lerp. At t when alt 90, x maybe? speed 10, x maybe hundreds. Camera will chase. Good.
Need camera not below ground: desiredPos.y = max(2.5, desiredPos.y). At high alt fine. At initial 4.
Smooth: `const smooth = 1 - Math.exp(-3.0 * dt);` camera.position.lerp(desiredPos, smooth); cameraTarget.lerp(desiredTarget, smooth); camera.lookAt(cameraTarget);`
But if speed 30, rocket moves fast; camera lag. Use k=4. Maybe. At high speed, camera may lag >100m. Use k=6. At 30x, rocket vertical speed maybe 1000 m/s, per frame 0.5s sim => 500m; camera lag huge. But camera smoothing with real dt and desired updated; lag ~v/k. v=1000, k=6 => 167m. Too far. Need camera follow tightly at high speed. Use k=15? lag 67m. Or compute desired and set camera directly? Requirement smooth. Use k=10. At 30x, lag 100m. Hmm. Could scale smoothing with speed? Use `1 - exp(-(4 + speed*0.8)*dt)`. At speed 30 k=28, lag 36m. Good. At speed 1 k=4.8. Use. Also target. Fine.
Need initial camera low. At t<10 speed 1, camera fixed. Once alt>90, chase. But with speed 10 after 10s, alt at 10s? Let's estimate. Thrust 1.3, mass decreasing, acceleration ~0.3g=3 m/s2 initially, after 10s v~30, alt~150m. So at t=10 alt already >90. Chase begins around t=8. Camera transitions. Good. "once rocket clears tower" tower 85m. Fine.
Need camera near pad looking up at liftoff. At t=0, camera (0,4,95) looking at rocket center y=35. Good. But pad and tower. Ocean behind at -z. Camera at +z looking -z, ocean behind pad. Good.
Need maybe camera at x=0,z=95. Tower at x=-14, visible left. Lightning masts. Good.

Overlay:
Create div with style position fixed, top 10, left 10, color white, font monospace, background rgba(0,0,0,0.35), padding, pointerEvents none? Buttons need pointer events. Create overlay div with text. Buttons separate. Use document.createElement. No external fonts. `font-family: monospace`.
Need show speed and mission data. Update text each frame: `T+ ${t.toFixed(1)} s  ALT ${(alt/1000).toFixed(2)} km  VEL ${vel.toFixed(0)} m/s  SPEED x${speed}`. Maybe also pitch. Small.
Buttons: three buttons x1 x10 x30. Create container fixed bottom right. Buttons style. Add click listeners set viewerChoice. Need keys 1,2,3. `window.addEventListener('keydown', (e)=>{ if(e.key==='1')...})`. Need prevent? no.
Need speed logic:
let viewerSpeed: number | null = null;
function currentSpeed(): number { if (viewerSpeed !== null) return viewerSpeed; return simTime < 10 ? 1 : 10; }
But after reset, simTime 0, viewer null -> 1. Good.
When t crosses 10, speed becomes 10 automatically. Buttons set. state().speed returns currentSpeed().
Need reset clears viewer choice. Also maybe reset camera? Could set camera initial? Not required. But reset should rocket on pad. Camera will smooth back? If high alt, camera far; reset would take time. Could snap camera? Maybe reset should reset camera to initial? Not specified but good. Set camera.position.set(0,4,95); cameraTarget.set(0,35,0); camera.lookAt. Also clear smoke? Maybe. Reset trail. Could clear smoke particles. Good.
Need `paused` boolean. Render loop does not call step when paused. But visuals? If paused, should freeze? Probably. We can still update camera? Maybe no. Use if !paused update sim and particles. But camera smoothing maybe. Fine. If paused, no step, but render. Overlay. Need `paused` exposed. No UI pause required. Could add key space? Not required. Maybe add button? Not necessary. But could add pause on space? Not asked. Avoid.

Need physics step and trail. Need `step(dt)` validate dt? If dt<=0 maybe push? Use if dt>0. But one per call. We'll push regardless? If dt=0, no substeps, push current. Fine.
Need substep integration order. Use current mass at substep time. Compute pitch at current t. Thrust. Accelerations. Update velocities and positions. Need altitude clamp. Need if altitude below pad, set 0 and verticalVel = Math.max(0, verticalVel)? If descending, set 0. Horizontal continues. `if (altitude < 0) { altitude = 0; if (verticalVel < 0) verticalVel = 0; }`. But if on pad and ay negative, verticalVel becomes negative then clamped. acc still negative. Fine.
Need pitch never decreases. computePitch monotonic. Good.
Need mass linear during burn. At t exactly 200, mass dry, thrust zero. At t<200. Good.
Need thrust limited. At t=0, min(1.3*m0*g0, 3*m0*g0)=1.3. At t near 200, mass dry, nominal 1.3*550/220=3.25*m*g0, limited 3. So actual 3*m*g0. Good.
Need acceleration net vertical. At t=0 ay = 1.3*g0 - g0 = 0.3*g0 = 2.943. Good.
Need `vel` maybe vertical velocity. state returns `vel: verticalVel`. `acc: acc`. `pitch`. `speed: currentSpeed()`. `alt: altitude`. `t: simTime`.
Need expose `window.__rocket = rocket;` after creation. Also scene camera renderer. `__ready` after first frame. Need set in animation loop after composer.render. Use `let firstFrame = true;` after render if firstFrame { (window as any).__ready = true; firstFrame=false; }.

Need composer:
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.6, 0.5, 0.85); // strength, radius, threshold
composer.addPass(bloom);
Need OutputPass? If using composer, renderer toneMapping applied in RenderPass? EffectComposer render targets are linear; OutputPass applies tone mapping and color space. Without OutputPass, final may be wrong. Use OutputPass from 'three/addons/postprocessing/OutputPass.js'. Add. But OutputPass may apply tone mapping. Need renderer.toneMapping = ACES. OutputPass uses renderer toneMapping. Good. Import. Composer setSize on resize. Bloom resolution. Need renderer.setPixelRatio? composer.setPixelRatio? EffectComposer has setPixelRatio. Use composer.setPixelRatio(Math.min(devicePixelRatio,2)); composer.setSize. On resize. Need renderer size. Good.
Potential issue UnrealBloomPass with logarithmicDepthBuffer? fine.
Need bloom threshold high so only flame. 0.85. Strength 0.8. Flame additive bright. Good.

Need shadows with composer. fine.

Need procedural textures:
- concrete: canvas 512. Fill #9a9a92, noise pixels, cracks lines. Use CanvasTexture, wrap Repeat, repeat (4,4). colorSpace SRGB.
- ground: 2048x1024. Fill green #4f6b3a. Add noise random circles. Draw roads: dark gray lines. Draw buildings: small rectangles. Need map on land plane. Since plane 40km, roads maybe. Use texture repeat 1. anisotropy 8.
- rocket body: 1024x512.
- soft circle: 128.
- earth: 1024x512.
Need no external.

Need create materials. Use MeshStandardMaterial. For ground map. For ocean maybe MeshStandardMaterial color. For concrete map. For metal. For white. For dark.

Need create beam function:
const beamGeo = new THREE.CylinderGeometry(0.12,0.12,1,6); maybe shared. But different radii? Use unit cylinder radius 1 height 1, scale x/z radius, y length. `const unitCylinder = new THREE.CylinderGeometry(1,1,1,6);` Then mesh.scale.set(radius, length, radius). But cylinder radius 1, scale x/z radius. Good. Material shared. Function addBeam(group, a, b, radius, material): const dir = b-a; len; mesh = new Mesh(unitCylinder, material); mesh.position.copy(a).add(b).multiplyScalar(0.5); mesh.quaternion.setFromUnitVectors(new Vector3(0,1,0), dir.normalize()); mesh.scale.set(radius, len, radius); group.add(mesh). Need castShadow. This creates many meshes sharing geometry/material. Good.
Need create lattice mast:
function createLatticeMast(height, base, top, segments, material): group. Four legs at corners? For lightning mast maybe 3 legs. Use 3 legs around. For tower 4 legs. Could make generic with 4 legs. Positions at base half, top half. For each leg, beam from base corner to top corner. Horizontal rings at each segment: connect corners. Diagonals on each face. Use loops. Add. For tower, add vertical. For masts, 3 legs? Use 4 legs too. Fine. Height 120, base 4, top 1.5. Segments 12. Many beams. 3 masts. Good.
Need tower at x=-14,z=0, height 85, base 8, top 5, segments 10. Material dark gray. Add umbilical arm at y=50 from tower to rocket: beam/box from (-10,50,0) to (-2,50,0). Use BoxGeometry? Use beam radius 0.4. Good.
Need lightning masts positions: (70,0,70), (-70,0,70), (0,0,-80)? But ocean at z=-400, mast at -80 on land. Height 120. Add. Maybe 3. Use base 5 top 1.5. Add red beacon? small sphere emissive red at top. Nice.
Need low buildings: create 10 boxes around at distances. Use BoxGeometry with random sizes. Material light gray. Add roofs? simple. Place y=height/2. Avoid pad. Roads: create planes. Need road texture? Use dark material. Add two roads crossing at x=0? But pad at origin. Roads around. Use PlaneGeometry(10, 3000) rotated, position x=200? Let's add road along z at x=250, from z=-300 to 3000. Another along x at z=300. Use dark gray. Add dashed center line? Could use small white boxes repeated? Not necessary. Add low buildings near roads.
Need vegetation instanced:
const bushGeo = new THREE.IcosahedronGeometry(1,0); const bushMat = new THREE.MeshStandardMaterial({color:0x3f5a2a, roughness:1}); const bushes = new THREE.InstancedMesh(bushGeo, bushMat, 400); for i random x,z within 3000, avoid pad radius 100 and ocean z<-400. scale 1-4, y=scale*0.5. matrix. castShadow false. Add. Good.
Need maybe palm trees? no.

Need sky and fog. Need scene.background? Sky mesh covers. Set scene.background = new THREE.Color(0x87b7e8) maybe. But sky sphere. At high alt black. Use background black? Sky mesh covers. Set scene.background = new THREE.Color(0x000000) maybe. But if sky not cover? sphere. Fine.
Need renderer clear color? no.

Need sun/sky. Sky shader uses cameraPosition built-in. In ShaderMaterial, cameraPosition available. Need `varying vec3 vWorldPosition;`. Vertex uses modelMatrix. Good.
Need sky sphere follow camera? If camera moves 100km, sphere radius 9e6, still. But direction from camera to vertex changes slightly. Fine. Could set sky.position.copy(camera.position) each frame to keep centered. But then vWorldPosition includes camera, direction correct. If sky follows camera, stars? separate. Do that: sky.position.copy(camera.position) each frame. But sky sphere radius 9e6, camera far 2e7. Good. However if sky follows camera, Earth sphere may be inside? Sky depthWrite false. Fine. Need update sky position before render. Good.
Need stars maybe follow camera? If stars at radius 5e6 centered origin, camera moves 100km, negligible. Could set stars.position.copy(camera.position) each frame? Then stars always around camera. But Earth occlusion? Stars depthTest true, Earth writes depth. If stars centered camera, positions relative. Fine. Set stars.position.copy(camera.position) maybe. But then stars move with camera, no parallax. Good. But stars should be behind Earth; depth test. If stars sphere radius 5e6, Earth at 6.37e6, stars inside Earth? Wait Earth radius 6.37e6 centered y=-R. Camera near surface. Stars radius 5e6 centered camera. Some stars may be inside Earth? But upper hemisphere only. Earth surface below. Stars above. Fine. At high alt, camera outside Earth, stars radius 5e6 around camera; Earth radius 6.37e6, some stars could be inside Earth? But upper hemisphere relative camera; Earth below. Depth test occludes. Fine.
Need star positions on sphere radius 5e6. If stars follow camera, at ground, upper hemisphere. Good.
Need star opacity. `starMat.opacity = THREE.MathUtils.smoothstep(altitude, 70000, 100000);` Note MathUtils.smoothstep(x,min,max). Good.
Need sky altitude fade. `skyMat.uniforms.uAltitude.value = altitude;`.
Need fog update: `scene.fog.density = 0.000035 * (1 - 0.85 * smoothstep(alt,0,100000));` But FogExp2 density property. Color maybe lerp. Use `fog.color.copy(pale).lerp(black, smoothstep(...)*0.8)`. But at high alt, local ground fogged dark? okay. Need type. scene.fog as THREE.FogExp2. Use if.
Need Earth material maybe color. At high alt, Earth should be visible. Fog false. Good.

Need camera far and logarithmic. With logarithmicDepthBuffer, ShaderMaterial sky? It may need logdepthbuf chunks? Custom ShaderMaterial with logarithmicDepthBuffer may not write correct depth? For sky depthWrite false, okay. Stars PointsMaterial built-in handles. Earth built-in. Fine.
Need renderer.setAnimationLoop. Use clock. Need first frame ready. Need overlay update.

Potential strict TS issues:
- `window` properties via any.
- `document.body` maybe null? In browser, body exists. TS `document.body` type HTMLElement. fine.
- `renderer.domElement` style.
- `scene.fog` type Fog | FogExp2 | null. Need cast.
- `material` types.
- SpriteMaterial opacity.
- `THREE.MathUtils.smoothstep` exists? Yes `smoothstep(x, min, max)`.
- `CanvasRenderingContext2D` maybe null. Use `const ctx = canvas.getContext('2d')!;`.
- `CanvasTexture` colorSpace.
- `THREE.SRGBColorSpace`.
- `UnrealBloomPass` constructor.
- `OutputPass`.
- `EffectComposer` setPixelRatio? yes.
- `renderer.setAnimationLoop` callback no args. fine.
- `clock.getDelta()`.
- `rocket.state().speed` etc.
- Need interface for trail point. `interface TrailPoint { x:number; y:number; z:number; }`
- `const trail: TrailPoint[] = [];` reset length=0.
- `trailTimes: number[]`.
- `window as any`.
- `requestAnimationFrame` not needed.
- `Math.hypot`.
- `THREE.Vector3` etc.
- `mesh.material` can be Material | Material[]. For traverse, `if (obj instanceof THREE.Mesh) { obj.castShadow = true; }` fine.
- `InstancedMesh` matrix.
- `new THREE.InstancedMesh(geo, mat, count)`.
- `dummy` Object3D.
- `mesh.quaternion.setFromUnitVectors` requires normalized vectors. Use.
- `beam` function with `THREE.Vector3` args. Need not mutate? Use clones.
- `const up = new THREE.Vector3(0,1,0);` shared. `dir.normalize()` mutates. fine.
- `mesh.scale.set(radius, len, radius)` but unit cylinder radius 1 height 1. Good.
- `mesh.castShadow = true`.
- For tower group, add beams. Need `group.add(mesh)`.
- `createLattice` returns Group.
- `addBox` helper maybe.
- `MeshStandardMaterial` map. 
- `texture.wrapS = texture.wrapT = THREE.RepeatWrapping;` for concrete/ground. For rocket no repeat.
- `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` after renderer created. Good.
- `renderer.capabilities.getMaxAnisotropy()` exists.
- `new THREE.CanvasTexture(canvas)`.
- `texture.colorSpace = THREE.SRGBColorSpace;`.
- `texture.needsUpdate = true` maybe.
- `CanvasTexture` minFilter? default LinearMipmapLinear. fine.
- `THREE.AdditiveBlending`.
- `depthWrite: false`.
- `SpriteMaterial` `rotation` property? yes.
- `sprite.material` type SpriteMaterial. Need store material. If using array of objects with sprite: THREE.Sprite; material: THREE.SpriteMaterial. Access `p.sprite.material.opacity` but type Material? Sprite.material is SpriteMaterial. fine.
- `smokePool` array of objects. Need spawn find inactive. Use `let smokeCursor=0;` and reuse. Simpler pool fixed, each particle has active. Spawn sets. Update all. Use cursor round-robin.
- `spawnSmoke` uses Math.random. fine.
- Need smoke update with simDt. If paused no. Use `if (!paused) { const simDt = dt * speed; updateSmoke(simDt); }` But if paused, smoke frozen. Good.
- Spawn accumulator: `smokeAccumulator += simDt * rate;` while >1 spawn. Rate depends thrust. If alt<300 and t<burn+5. Use `if (thrust > 0 && altitude < 250)`. At speed 30, simDt 0.5, rate 60 => 30 spawns per frame, pool 260, okay. Could be heavy but fine.
- Need smoke particles positions in world. At pad. As rocket ascends, smoke stays. Good.
- Need smoke color maybe. SpriteMaterial per particle. 260 materials. Fine.
- Need smoke texture shared.
- Need `sprite.scale.setScalar(scale)`? Sprite scale x,y. Use `sprite.scale.set(scale, scale, 1)`. z ignored.
- Need opacity. `p.material.opacity = ...`.
- Need `p.sprite.visible = active`.
- Update: age += dt; if age>maxLife deactivate. pos += vel*dt; vel.y += 0.6*dt? Actually buoyancy. Use `p.vel.y += 0.8 * dt * (age/maxLife)`? Simpler `p.vel.y += 0.5*dt`; x damping `p.vel.x *= (1 - 0.2*dt)`; z. Scale = p.scale0 + (p.scale1-p.scale0)*(age/maxLife). Opacity = p.opacity * (1 - age/maxLife) * smoothstep(0,0.15,age/maxLife). Need `THREE.MathUtils.smoothstep`.
- At spawn, y=1+rand*3, x = (rand<0.5?-1:1)*(8+rand*20), z=(rand-0.5)*10. But flame trench along x, exits ±x. Good. Velocity x outward 8-20, y 1-4, z random. As they move, y rises. Large.
- Need maybe smoke from rocket base at liftoff? Add some at center? Not necessary.
- Need steam clouds white. Material color 0xf5f5f5. Maybe opacity .55.
- Need depth sorting? Sprites transparent, depthWrite false. Fine.

Need plume update:
`const thrust = getThrust(simTime, mass)`? Physics function. Need visual thrust. Could compute from state? We can expose internal `currentThrust()` or compute. Use function `computeThrust(t, mass)`. Need mass. Use `massAt(t)`. Visual update can call.
`const burning = simTime < BURN && thrust > 0;`
`plumeGroup.visible = burning;`
if burning:
 length = 18 + 45 * smoothstep(alt,0,80000) + 8*(thrust/(m*g0))? Use.
 width = 1 + 0.8*smoothstep(alt,0,80000)
 flicker = ...
 inner.scale.set(width*flicker, length, width*flicker)? Wait geometry height 1, scale y length. Mesh position y=-length/2. But if scale x/z width, okay.
 outer similarly.
 mach diamonds positions: for i 0..2, y = -length*(0.18+0.18*i); scale = (0.6+...)*width. visible.
 light.intensity = 18000 * flicker * (1 - 0.5*smoothstep(alt,0,100000))? At high alt still. Use 12000.
Need plume group child of rocket, so rotates. Good.
Need `plumeGroup.position.y = 0;` nozzles at 0.
Need inner/outer geometry open ended. Material side DoubleSide. Additive.
Need maybe `depthTest: true` so plume occluded by rocket? It's below. fine.
Need point light child at y=-3. `plumeLight.position.set(0,-3,0)`. Intensity. It will light rocket? Point light below, yes. Pad. Good.
Need maybe add a second light for pad? no.

Need rocket markings texture. Draw flag. Need text orientation. Cylinder UV: u around, v vertical. Canvas y=0 top? Texture v=0 bottom? Three UV v=0 bottom, canvas y=0 top? CanvasTexture flipY true default, so canvas top maps v=1 top. Fine. Draw text upright. Good.
Need body texture repeat? no.
Need maybe roughness map? no.

Need Earth texture. Draw. Use `ctx.fillStyle` etc. Add noise. Need no external.
Need ground texture. Draw roads/buildings. Since texture maps entire land plane, roads drawn. But we also add 3D roads. Could skip texture roads? Requirement roads and low buildings around. 3D roads/buildings better. Texture can have scrub. Add roads in texture too maybe. Fine.
Need low buildings around. Create 12 boxes. Use deterministic random? Math.random. Fine.
Need roads: create `addRoad(x,z,w,l,rot)`. Use PlaneGeometry(w,l), rotateX(-PI/2), rotateY? Actually plane after rotate. Set rotation.y. Material dark. Position y=0.06. Add. Need road along z at x=250 length 3000; along x at z=300 length 3000. Use.
Need maybe road from pad to buildings. Good.

Need pad concrete texture. Four slabs. Add trench. Need maybe pad edge. Add flame trench side walls. Use dark material. Add some concrete barriers? no.
Need launch tower. Lattice. Add. Lightning masts. Add.
Need maybe water tower? no.

Need camera initial. Need renderer append. Need overlay. Need resize. Need event listeners.

Need test compile. Let's write code carefully.

Potential issue with `THREE.MathUtils.smoothstep` signature: `smoothstep(x, min, max)`. Yes.

Potential issue with `scene.fog` possibly null. Use `const fog = scene.fog as THREE.FogExp2;` after set.

Potential issue `renderer.outputColorSpace` exists in r152+. yes.

Potential issue `OutputPass` import path. `three/addons/postprocessing/OutputPass.js`. yes.

Potential issue `UnrealBloomPass` resolution. yes.

Potential issue `EffectComposer` with logarithmicDepthBuffer? no.

Potential issue `renderer.setPixelRatio` before setSize. fine.

Potential issue `composer.setPixelRatio` exists? EffectComposer has setPixelRatio in recent. yes. Could avoid to be safe? It does. Use.

Potential issue `THREE.SRGBColorSpace` for CanvasTexture. yes.

Potential issue `MeshStandardMaterial` with `map` and `color`. fine.

Potential issue `SpriteMaterial` `sizeAttenuation` not property? SpriteMaterial has sizeAttenuation? I think SpriteMaterial has `sizeAttenuation` boolean? Actually SpriteMaterial parameters include `sizeAttenuation`? Yes. But not needed. Default true. Avoid.

Potential issue `PointsMaterial` `map` with transparent. fine.

Potential issue `LineBasicMaterial` linewidth ignored. fine.

Potential issue `BufferAttribute` usage. `new THREE.BufferAttribute(positions, 3).setUsage(THREE.DynamicDrawUsage);` setUsage returns this. fine.
Need update `geometry.attributes.position.needsUpdate = true;` Type `BufferAttribute | InterleavedBufferAttribute`; both have needsUpdate. fine.
Need `geometry.setDrawRange(0, count);`.
Need if count 0, line visible false. Use `contrailLine.visible = count > 1; contrailPoints.visible = count > 0;`.
Need update positions only if count>0. For each i from 0 to count-1, base = trail[i], age = simTime - trailTimes[i]. But if trailTimes length mismatch? Ensure. On reset both clear. On step push both. Good.
Need maxTrail. If trail.length > maxTrail, use last maxTrail. But line should draw from older? Use start = Math.max(0, trail.length - maxTrail); count = trail.length - start. For i, idx=start+i. This draws recent. Good. But if trail length > max, older not drawn. Fine.
Need positions array length maxTrail*3. Good.
Need `contrailLine.geometry.setDrawRange(0, count);` For Line, count vertices. For Points, count. Good.
Need `contrailPoints` shares geometry. Both drawRange same. Good.
Need line and points render order. Points maybe after line. Set renderOrder 2. Smoke 5. Sky -1000. Stars -900? If stars depthTest true and sky depthWrite false, render order not critical. Set sky.renderOrder=-1000; stars.renderOrder=-900; contrail 2; smoke 5. But transparent objects sorted by distance. RenderOrder overrides. Fine.
Need sky material depthWrite false, depthTest true? Sky sphere BackSide, depthTest true. It will be behind everything. Since depthWrite false, doesn't occlude. Good. But if sky renders first (renderOrder -1000), it draws color; then objects. Fine. Stars render after sky but before objects? renderOrder -900, depthTest true. They may be occluded by objects if objects render later? Depth buffer initially clear; stars write no depth. Objects later draw over. Good. Earth writes depth later, but stars already drawn; Earth will draw over stars where Earth is. Good. So stars visible only where no Earth. Good.
Need sky sphere follows camera. If sky render first, position updated. Good.
Need stars position follows camera. If stars render before Earth, Earth draws over. Good.
Need star opacity update. At ground 0. `starMat.opacity = smoothstep`. But if opacity 0, still rendered? visible false if <0.01. Use.
Need star size maybe 2.0. With sizeAttenuation false, size in pixels. At high DPI, 2 px. Good. Use 2.2.
Need star colors? PointsMaterial color white. Could use vertex colors for variation. Not necessary. Maybe generate colors. But simple.

Need sky shader sun. Need `uSunDir` normalized. `uAltitude`. `uZenith` maybe (0.15,0.35,0.75), `uHorizon` (0.75,0.82,0.9). At sunset? Sun elevation 0.55. Sky blue. Good.
Fragment:
```
uniform vec3 uSunDir;
uniform float uAltitude;
varying vec3 vWorldPosition;
void main() {
  vec3 dir = normalize(vWorldPosition - cameraPosition);
  float h = clamp(dir.y, -0.2, 1.0);
  float horizon = pow(1.0 - max(h, 0.0), 5.0);
  vec3 zenith = vec3(0.10, 0.30, 0.75);
  vec3 horizonCol = vec3(0.72, 0.82, 0.92);
  vec3 col = mix(zenith, horizonCol, horizon);
  float sunDot = max(dot(dir, normalize(uSunDir)), 0.0);
  col += vec3(1.0, 0.85, 0.6) * pow(sunDot, 128.0) * 1.5;
  col += vec3(1.0, 0.9, 0.75) * pow(sunDot, 12.0) * 0.18;
  // haze
  col = mix(col, vec3(0.78, 0.84, 0.92), smoothstep(0.0, 0.25, horizon) * 0.35);
  float fade = smoothstep(55000.0, 100000.0, uAltitude);
  col = mix(col, vec3(0.0), fade);
  gl_FragColor = vec4(col, 1.0);
}
```
Need `cameraPosition` built-in in ShaderMaterial? Yes. In vertex? fragment has cameraPosition uniform automatically? Three injects `uniform vec3 cameraPosition;` in fragment? I think `cameraPosition` is available in vertex and fragment? In ShaderMaterial, built-in uniforms include cameraPosition in vertex? Actually `cameraPosition` is a built-in uniform available in vertex shader, and also fragment? Three's WebGLProgram adds `uniform vec3 cameraPosition;` to vertex shader prefix, and fragment prefix? Let's recall: fragment prefix includes `uniform vec3 cameraPosition;`? I think yes? In three, `cameraPosition` is declared in both? Hmm. To be safe, pass camera position as uniform? But camera moves. Could compute direction in vertex using `vWorldPosition` and in fragment use `normalize(vWorldPosition - cameraPosition)`. If cameraPosition not declared in fragment, compile error. I think ShaderMaterial fragment prefix includes `uniform vec3 cameraPosition;`? Let's verify from memory: WebGLProgram prefixFragment includes:
```
uniform mat4 viewMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
```
Yes, I think cameraPosition is in fragment prefix. Good.
Need `gl_FragColor` with WebGL2? ShaderMaterial uses GLSL1 by default. fine.
Need tone mapping? ShaderMaterial not tone mapped. Colors may be bright. Fine.
Need sky sphere geometry radius 1? If scale 9e6, vertex world position. Use SphereGeometry(1, 32, 16). Mesh scale 9e6. But if mesh scale huge, modelMatrix. fine. Or geometry radius 9e6. Use SphereGeometry(9e6, 32,16). Simpler. Position camera. BackSide. Need camera far 2e7 > 9e6. Good.
Need sky depthWrite false. `side: THREE.BackSide`.
Need `fog: false`? ShaderMaterial no fog by default. fine.

Need Earth sphere radius R. `SphereGeometry(EARTH_RADIUS, 64, 32)`. Position y=-R. Material map. But texture mapping on sphere: SphereGeometry UV. Good. Need maybe `material.map` with `colorSpace`. Good.
Need Earth sphere receiveShadow false, castShadow false. `frustumCulled` true. Bounding sphere huge. fine.
Need local ground at y=0.02. Earth sphere at y=0 tangent. At origin, sphere surface exactly y=0. Local plane at 0.02. Good. At distance, sphere curves down; plane floats. At horizon, plane ends at 20km, sphere below? The plane at y=0.02 extends to 20km, while sphere at 20km has y ≈ - (20000^2)/(2R) = -31m. So plane floats 31m above sphere at edge. From low camera, horizon maybe plane edge? The ocean plane extends to 20km, edge at y=0.02, sky beyond. It may look like a cliff? At 20km, 31m drop not visible. Fine. At high alt, local plane patch floats above Earth. Could be noticeable but small. Could instead make local ground follow sphere? Too complex. Or hide local ground above 10km. But requirement coast view all the way. Maybe fade local ground opacity with altitude? If material transparent, fade. But then coast disappears. Hmm.
Could make local ground a spherical cap? Use a large sphere segment? Not necessary.
Maybe use Earth sphere only and local detail plane small (5km) to avoid floating. But coast at 400m, ocean plane 20km. At high alt, 20km patch. Fine.
Need ocean horizon behind pad. Ocean plane 40km x 20km. At eye 4m, horizon 7km. Ocean extends 20km, so horizon is sky at plane edge? Actually plane edge at 20km, angle below horizon? The geometric horizon at 7km; beyond 7km, Earth sphere curves below line of sight, but plane at y=0 extends to 20km, so it will appear above the true horizon? It floats. From 4m, plane at 20km has angle -0.0002 rad, horizon at -0.0011? Hmm. It may look like ocean extends to horizon. Fine.
Need maybe fog hides edge. Fog density 0.000035 at 20km => exp(-(0.7)^2)=0.61, not fully. Increase to 0.00006 => exp(-1.44)=0.24. Use 0.00005. At 5km exp(-0.0625)=0.94. Good. At 20km 0.37. Edge visible but hazy. Fine.
Need aerial perspective. Good.

Need ground texture with roads. If plane 40km, texture 2048, roads 10m wide = 0.5 pixel. Not visible. 3D roads better. Texture just scrub. Add 3D roads.

Need low buildings around. Use boxes. Add maybe 15. Use deterministic positions. Could use loop with random. Need avoid pad. Use if distance >120. Place y. Material. Add roof? Box. Fine.
Need roads: `addRoad(250, 1000, 12, 3000, 0)`? PlaneGeometry(width, length) rotated -PI/2, then rotation.y? If plane local x width, local y length -> after rotate, z length. For road along z, no y rotation. Position (250,0.06,1000). For road along x, rotation.y = PI/2. Good. Use.
Need maybe road from pad to west. Add.
Need buildings near roads. Use boxes.

Need vegetation instanced. Use 500. Avoid pad and ocean. `if (z < -350) continue;` but instanced count fixed; if skip, need set matrix for all. Use loop count and if invalid place far? Simpler generate valid by rejection. Use while placed<count. Fine.
Need bush scale. Use dummy.position.set(x, s*0.5, z); dummy.scale.set(s, s*0.6, s); dummy.rotation.y random; updateMatrix. `bushes.setMatrixAt(i, dummy.matrix);`. Need `bushes.instanceMatrix.needsUpdate = true;`.
Need bushes castShadow false, receiveShadow true? Instanced receive. fine.

Need launch pad details:
Concrete material. `const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.95, metalness: 0.0, color: 0xffffff });`
Add slabs. Need top at y=0. Box height 1, position y=-0.5. For north/south. Use `addBox` helper.
Trench floor: BoxGeometry(60,0.5,12) at y=-2.2, dark. Side walls? Add two boxes along x at z=±6.5, height 2.5, y=-1.0, dark concrete. But opening. Add.
Maybe add flame deflector? no.
Pad edge lights? no.
Tower base at x=-14,z=0. It may be over trench? Tower at x=-14,z=0, trench z -6..6, x -30..30. Tower base would be in trench. Move tower to x=-18, z=12? Next to rocket, not in trench. Put tower at x=-16, z=14. But umbilical arm to rocket. Camera at z=95, tower at z=14, visible. Good. Trench along x, z -6..6. Tower at z=14 outside. Base 8x8. Good. Umbilical arm from tower (-16,50,14) to rocket (0,50,0). Use beam. Good.
Lightning masts at (70,0,70), (-70,0,70), (0,0,-80). But tower at -16,14. Fine.
Need pad size 80. Tower at -16,14 within pad. Good.

Need rocket at origin. Tower next to. Camera at z=95. Ocean behind z=-400. Good.

Need camera target initial. At t=0, rocket center y=35. Camera at y=4,z=95. Look up. Good.

Need maybe camera near pad but not inside smoke. Smoke at x ±, z ±5, camera z=95. fine.

Need physics and visual sync. `rocketGroup.position.set(state.x?` We don't expose x. Need internal variables accessible in outer scope. We'll define physics variables in outer function scope. `let simX=0;` etc. Visual update uses. `rocket.state()` returns alt etc. Use internal.
Need `const rocket = { ... }` object. Methods close over variables. Need `state()` returns new object. `trail` property array. `paused` property boolean. But if we define `paused` as property, render loop reads `rocket.paused`. Need methods can set? Not needed. `const rocket = { reset, step, state, trail, paused: false };` But `paused` property can be changed externally. Good. Need type? Inferred. `window as any`.
Need `reset` function uses `viewerSpeed = null;` defined before? Need order. Define variables, functions, then rocket object. `viewerSpeed` let before reset. Good.
Need `currentSpeed` function uses simTime and viewerSpeed. Define before rocket. Good.
Need `state` returns speed currentSpeed.
Need `step` uses `dt` any. If `dt` not finite? Could guard. `if (!Number.isFinite(dt) || dt <= 0) { trail.push(...); return; }` But one per call. Good.
Need substep loop. Use `let remaining = dt; while (remaining > 1e-9) { const h = Math.min(0.02, remaining); integrate(h); remaining -= h; }`. If dt huge, many. Fine.
Need push trail after. `trail.push({ x: simX, y: simAlt + 0.2, z: 0 }); trailTimes.push(simTime);` But if dt=0, push. Good.
Need reset: simTime=0; simAlt=0; simVert=0; simHoriz=0; simX=0; simPitch=0; simAcc=0; trail.length=0; trailTimes.length=0; viewerSpeed=null; maybe smoke reset; camera reset? Could. `paused` keep. Need `rocket.paused` maybe false? Hmm. If reset called while paused, should it unpause? Not specified. I'd set `rocket.paused = false`? But rocket object not defined yet inside reset? Function closure can reference `rocket` after initialization. But reset may be called after. Could set `paused = false` if variable. But `paused` is property. Use `rocket.paused = false;` inside reset? It references const rocket being defined; at call time initialized. Fine. But maybe not. I'd leave paused unchanged to respect. But reset should "rocket on pad" even if paused. Fine.
Need clear smoke: loop deactivate. Camera reset maybe. Good.
Need reset trail same array object: `trail.length=0` yes. Do not reassign.
Need `trailTimes.length=0`.
Need `smokeAccumulator=0`.
Need camera position reset? If reset from high alt, camera should go to pad. Do `camera.position.set(0,4,95); cameraTarget.set(0,35,0); camera.lookAt(cameraTarget);` But camera declared later? Reset function defined before camera? Need order. We can define camera before rocket? Scene setup order. We can create renderer, scene, camera, then physics, then visuals. Or define reset after camera. Simpler: create renderer/scene/camera first, then physics, then visuals, then rocket object. But rocket object needs trail etc. Fine.
Need overlay after.

Let's outline code structure:
1 imports.
2 renderer setup, scene, camera, composer? Composer needs scene/camera. Could create after.
3 constants, textures, materials, world build.
4 physics variables/functions.
5 rocket model, plume, smoke, contrail, stars, sky, earth.
6 rocket object expose.
7 UI.
8 resize.
9 animation loop.

Need order for functions using scene objects. Fine.

Need create renderer before textures for anisotropy. Good.

Let's write.

Detailed code:

```
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
...
const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
```
Need body style before append? fine.

Scene:
```
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);
scene.fog = new THREE.FogExp2(0xb9c9da, 0.00005);
```
Camera:
```
const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 20000000);
camera.position.set(0,4,95);
const cameraTarget = new THREE.Vector3(0,35,0);
camera.lookAt(cameraTarget);
```
Need `window.innerWidth` use. fine.

Lights:
```
const sunDir = new THREE.Vector3(0.45,0.55,-0.7).normalize();
const sun = new THREE.DirectionalLight(0xfff1dd, 3.2);
sun.position.copy(sunDir).multiplyScalar(1200);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-140; ...
sun.shadow.camera.near=1; far=3000;
sun.shadow.bias=-0.0004;
scene.add(sun);
scene.add(sun.target);
const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a3a, 0.9);
scene.add(hemi);
```
Need sun.target at 0. default. Add.

Textures functions. Need use renderer anisotropy.
```
function makeCanvas(w,h){ const c=document.createElement('canvas'); c.width=w; c.height=h; return c; }
```
Concrete:
```
function makeConcreteTexture(){
 const c=makeCanvas(512,512); const ctx=c.getContext('2d')!;
 ctx.fillStyle='#9b9b92'; ctx.fillRect(0,0,512,512);
 for(let i=0;i<18000;i++){ const v=...; ctx.fillStyle=`rgba(${v},${v},${v},0.15)`; ctx.fillRect(...);}
 // cracks
 ctx.strokeStyle='rgba(60,60,60,0.25)'; ...
 const t=new THREE.CanvasTexture(c); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(4,4); t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=...; return t;
}
```
Need template literal with v. fine.
Ground:
```
function makeGroundTexture(){
 const c=makeCanvas(2048,1024); ...
 fill #4f6b3a
 for 30000 random circles colors green/brown
 // scrub patches
 // maybe roads? no
 const t=...; t.wrapS=t.wrapT=ClampToEdgeWrapping; t.colorSpace=...; t.anisotropy=...
 return t;
}
```
Need texture mapping plane. Clamp.
Rocket:
```
function makeRocketTexture(){
 const c=makeCanvas(1024,512); ctx.fillStyle='#f4f4f0'; fill;
 // panel lines vertical
 ctx.strokeStyle='rgba(0,0,0,0.08)'; for x...
 // flag at 720,120
 drawFlag(ctx, 720, 120, 140, 80);
 ctx.fillStyle='#111'; ctx.font='bold 64px monospace'; ctx.fillText('FALCON 9', 180, 300);
 // small text
 ...
 const t=...; t.colorSpace=...; t.anisotropy=...
 return t;
}
```
Need flag draw: 13 stripes red/white, blue canton with stars? simplified. Use loops.
Soft circle:
```
function makeSoftCircleTexture(){
 const c=makeCanvas(128,128); const ctx=...; const g=ctx.createRadialGradient(64,64,0,64,64,64); g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(0.35,'rgba(255,255,255,0.65)'); g.addColorStop(1,'rgba(255,255,255,0)'); ctx.fillStyle=g; ctx.fillRect(0,0,128,128); const t=...; t.colorSpace=SRGB; return t;
}
```
Earth:
```
function makeEarthTexture(){
 const c=makeCanvas(1024,512); ctx.fillStyle='#1b4f72'; fill;
 // land blobs
 for i<80: random x,y, radius; fill green/brown; maybe use bezier? simple ellipses.
 // ice caps
 ctx.fillStyle='#e8f0f5'; fillRect(0,0,1024,30); fillRect(0,482,1024,30);
 // noise
 ...
 const t=...; t.colorSpace=SRGB; return t;
}
```
Need maybe wrapS Repeat. Sphere seam. Set wrapS RepeatWrapping. fine.

Materials:
```
const concreteTex = makeConcreteTexture();
const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness:0.95, metalness:0.0 });
const groundTex = makeGroundTexture();
const groundMat = new THREE.MeshStandardMaterial({ map: groundTex, roughness:1.0, metalness:0.0 });
const oceanMat = new THREE.MeshStandardMaterial({ color:0x1b4f72, roughness:0.25, metalness:0.05 });
const metalMat = new THREE.MeshStandardMaterial({ color:0x3a3f45, roughness:0.55, metalness:0.8 });
const darkMetalMat = new THREE.MeshStandardMaterial({ color:0x1d2024, roughness:0.6, metalness:0.7 });
const whiteMat = new THREE.MeshStandardMaterial({ color:0xf2f2ee, roughness:0.45, metalness:0.05 });
const rocketBodyMat = new THREE.MeshStandardMaterial({ map: makeRocketTexture(), roughness:0.5, metalness:0.05 });
```
Need maybe `flatShading` for bushes.

World build:
Ground plane:
```
const land = new THREE.Mesh(new THREE.PlaneGeometry(40000,20400), groundMat);
land.rotation.x = -Math.PI/2;
land.position.set(0,0.02,9800);
land.receiveShadow = true;
scene.add(land);
```
Ocean:
```
const ocean = new THREE.Mesh(new THREE.PlaneGeometry(40000,20000), oceanMat);
ocean.rotation.x=-Math.PI/2; ocean.position.set(0,0.04,-10400); ocean.receiveShadow=true; scene.add(ocean);
```
Beach:
```
const beach = new THREE.Mesh(new THREE.PlaneGeometry(40000,80), new THREE.MeshStandardMaterial({color:0xc2b280, roughness:1}));
beach.rotation.x=-Math.PI/2; beach.position.set(0,0.05,-360); scene.add(beach);
```
Need beach at coastline z=-400 to -320. Plane length 80 centered -360. Good.

Roads:
```
function addRoad(x,z,w,l,rotY){ const m=new THREE.Mesh(new THREE.PlaneGeometry(w,l), new THREE.MeshStandardMaterial({color:0x3b3b3b, roughness:0.9})); m.rotation.x=-Math.PI/2; m.rotation.z? Wait after rotation.x, rotation.y? Use m.rotation.set(-Math.PI/2,0,rotY)? Euler order XYZ. Better create geometry, rotateX(-PI/2), then mesh.rotation.y = rotY. But geometry rotated? If mesh.rotation.x=-PI/2 and rotation.y=rotY, order? Euler order XYZ applies X then Y? Actually rotation matrix from Euler. Simpler: geometry = new PlaneGeometry(w,l); geometry.rotateX(-Math.PI/2); mesh.rotation.y=rotY. Then plane lies XZ. Good.
```
Use helper:
```
function addGroundPlane(w,l,x,z,mat,rotY=0,y=0.06){
 const g=new THREE.PlaneGeometry(w,l); g.rotateX(-Math.PI/2);
 const m=new THREE.Mesh(g,mat); m.position.set(x,y,z); m.rotation.y=rotY; m.receiveShadow=true; scene.add(m); return m;
}
```
For land/ocean use this? Could. But land geometry large. Use helper. Need material. Good.
Roads: addGroundPlane(12,3000,250,1000,roadMat,0); addGroundPlane(12,3000,-350,1000,roadMat,0); addGroundPlane(3000,12,0,300,roadMat,Math.PI/2); etc.
Need roadMat shared.
Buildings:
```
const buildingMats = [...]
for (let i=0;i<18;i++){ let x,z; do...; const w=10+rand*30, d=10+rand*30, h=4+rand*10; const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d), mat); b.position.set(x,h/2,z); b.castShadow=true; b.receiveShadow=true; scene.add(b); }
```
Need avoid pad radius <150 and ocean z<-300. Use while.
Bushes:
```
const bushGeo = new THREE.IcosahedronGeometry(1,0);
const bushMat = new THREE.MeshStandardMaterial({color:0x3f5a2a, roughness:1, flatShading:true});
const bushCount=500; const bushes=new THREE.InstancedMesh(bushGeo,bushMat,bushCount); ...
```
Need dummy. Place. `bushes.receiveShadow = true;` maybe cast false. Add.

Pad:
```
const padGroup = new THREE.Group(); scene.add(padGroup);
function addBox(w,h,d,x,y,z,mat,parent=padGroup){...}
addBox(80,1,34,0,-0.5,23,concreteMat);
addBox(80,1,34,0,-0.5,-23,concreteMat);
addBox(10,1,12,-35,-0.5,0,concreteMat);
addBox(10,1,12,35,-0.5,0,concreteMat);
```
Wait north/south slabs cover z 6..40 and -40..-6. x full 80. Side slabs at x ±35, z -6..6, width 10 (x 30..40). Good. Trench opening x -30..30, z -6..6. Good.
Trench floor:
```
addBox(60,0.5,12,0,-2.2,0,darkMat);
addBox(60,2.5,1,0,-1.0,6.5,darkConcreteMat); // side wall at z=6.5? But north slab starts z=6. Wall maybe.
addBox(60,2.5,1,0,-1.0,-6.5,...);
```
Need not block. Fine.
Maybe add concrete edge. Good.

Tower:
```
const tower = createLattice(85, 8, 5, 10, metalMat);
tower.position.set(-16,0,14);
scene.add(tower);
```
Need createLattice function defined before. It uses unitCylinder and beam. Define after materials. Function declaration hoisted. Good.
Umbilical arm: beam from (-12,52,14) to (-2,52,0) radius .35 metal. Add to scene? Use `addBeam(scene, ...)` but addBeam expects Object3D. scene is Object3D. Good.
Lightning masts:
```
const mastPositions = [[70,70],[-70,70],[0,-80]];
for each createLattice(120,5,1.5,12,metalMat); position; add; add red beacon sphere at top.
```
Need createLattice with 4 legs. For masts, base 5. Good.
Need maybe tower height 85. Rocket 70. Tower taller. Good.

Rocket model:
```
const rocketGroup = new THREE.Group();
scene.add(rocketGroup);
const engineSection = new THREE.Mesh(new THREE.CylinderGeometry(1.85,1.85,4.6,32), darkMetalMat); engineSection.position.y=3.7; ...
```
Wait engine section from y=1.4 to 6, height 4.6 center 3.7. Good.
Nozzles:
```
const nozzleGeo = new THREE.CylinderGeometry(0.28,0.55,1.4,12,1,true);
for i 0..8: angle = i===8?0: (i/8)*PI*2; radius = i===8?0:0.95; mesh.position.set(cos*radius,0.7,sin*radius); mesh.rotation.y? no; material darkMetalMat side DoubleSide? Need material side DoubleSide for open. Create nozzleMat = new MeshStandardMaterial({color:0x2a2a2a, metalness:0.9, roughness:0.4, side:THREE.DoubleSide});
```
Need nozzle geometry open ended, side double. Good.
First stage body:
```
const body = new THREE.Mesh(new THREE.CylinderGeometry(1.85,1.85,42,32,1,false), rocketBodyMat); body.position.y=27; // 6 to 48
```
Interstage:
```
const interstage = new THREE.Mesh(new THREE.CylinderGeometry(1.9,1.9,4,32), darkMetalMat); interstage.position.y=50;
```
Second stage:
```
const second = new THREE.Mesh(new THREE.CylinderGeometry(1.85,1.85,6,32), whiteMat); second.position.y=55;
```
Fairing:
```
const profile = [new THREE.Vector2(1.85,0), ...]; const fairing = new THREE.Mesh(new THREE.LatheGeometry(profile,32), whiteMat); fairing.position.y=58;
```
Need LatheGeometry points Vector2. Good.
Add maybe a thin band at y=58? no.
Rocket group traverse castShadow. Need body receive? yes.
Need markings visible. Texture on body. Good.
Need maybe add flag as separate? no.

Plume:
```
const plumeGroup = new THREE.Group(); rocketGroup.add(plumeGroup);
const innerMat = new THREE.MeshBasicMaterial({color:0xfff2b0, transparent:true, opacity:0.95, blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide});
const outerMat = new THREE.MeshBasicMaterial({color:0xff7a1a, transparent:true, opacity:0.55, blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide});
const innerPlume = new THREE.Mesh(new THREE.CylinderGeometry(0.65,1.8,1,16,1,true), innerMat);
const outerPlume = new THREE.Mesh(new THREE.CylinderGeometry(1.1,3.6,1,16,1,true), outerMat);
plumeGroup.add(innerPlume, outerPlume);
```
Need position y set each frame. Since geometry centered, position y=-length/2. But if scale y length, position y=-length/2. Good.
Mach diamonds:
```
const diamondMat = new THREE.MeshBasicMaterial({color:0xfff6c0, transparent:true, opacity:0.9, blending:AdditiveBlending, depthWrite:false});
const diamonds: THREE.Mesh[] = [];
for i<3: const d=new THREE.Mesh(new THREE.OctahedronGeometry(0.8,0), diamondMat); plumeGroup.add(d); diamonds.push(d);
```
Need scale maybe. Update.
Plume light:
```
const plumeLight = new THREE.PointLight(0xffa040, 0, 600, 2); plumeLight.position.set(0,-3,0); rocketGroup.add(plumeLight);
```
Need point light castShadow false.

Smoke:
```
const smokeTexture = makeSoftCircleTexture();
interface SmokeParticle { sprite: THREE.Sprite; material: THREE.SpriteMaterial; active:boolean; age:number; maxLife:number; vel:THREE.Vector3; scale0:number; scale1:number; baseOpacity:number; }
const smokePool: SmokeParticle[] = [];
for i<260: const mat = new THREE.SpriteMaterial({map:smokeTexture, color:0xf4f4f4, transparent:true, opacity:0, depthWrite:false, blending:THREE.NormalBlending}); const sprite=new THREE.Sprite(mat); sprite.visible=false; sprite.renderOrder=5; scene.add(sprite); smokePool.push({...});
```
Need `sprite.material` type. Store.
Spawn:
```
let smokeCursor=0; let smokeAccumulator=0;
function spawnSmoke(){
 const p=smokePool[smokeCursor]; smokeCursor=(smokeCursor+1)%smokePool.length;
 const side = Math.random()<0.5?-1:1;
 p.active=true; p.age=0; p.maxLife=6+Math.random()*8;
 p.sprite.visible=true;
 p.sprite.position.set(side*(8+Math.random()*22), 1+Math.random()*4, (Math.random()-0.5)*10);
 p.vel.set(side*(6+Math.random()*14), 1+Math.random()*3, (Math.random()-0.5)*4);
 p.scale0=4+Math.random()*6; p.scale1=22+Math.random()*28;
 p.baseOpacity=0.35+Math.random()*0.35;
 p.material.rotation=Math.random()*Math.PI*2;
 p.material.opacity=0;
 p.sprite.scale.set(p.scale0,p.scale0,1);
}
```
Need update:
```
function updateSmoke(dt:number){
 if(dt<=0) return;
 for p of smokePool if active:
  p.age += dt;
  const u = p.age/p.maxLife;
  if(u>=1){p.active=false;p.sprite.visible=false;continue;}
  p.sprite.position.addScaledVector(p.vel, dt);
  p.vel.y += 0.7*dt;
  p.vel.x *= Math.max(0,1-0.15*dt);
  p.vel.z *= ...
  const s = p.scale0 + (p.scale1-p.scale0)*u;
  p.sprite.scale.set(s,s,1);
  const fadeIn = THREE.MathUtils.smoothstep(u,0,0.12);
  p.material.opacity = p.baseOpacity * fadeIn * (1-u);
 }
}
```
Need `p.sprite.position.addScaledVector` exists Vector3. yes.
Need spawn in animation:
```
if (!rocket.paused) {
 const speed = rocket.state().speed; // but state allocates. Use currentSpeed()
 const simDt = dt * speed;
 if (!paused) rocket.step(simDt); // Wait render loop calls step(min(delta,1/30)*speed). Need exact. Use `const stepDt = Math.min(dt, 1/30) * speed;` But dt already min? We can do `const frameDt = Math.min(clock.getDelta(), 1/30);` Then `rocket.step(frameDt * speed)`. Good.
 updateSmoke(frameDt * speed);
 // spawn based on thrust
 const thrust = getThrust(simTime, massAt(simTime));
 if (thrust > 0 && simAlt < 300) { smokeAccumulator += frameDt * speed * 45; while(smokeAccumulator>=1){spawnSmoke(); smokeAccumulator-=1;} }
}
```
Need render loop uses `dt = Math.min(clock.getDelta(), 1/30);` Then `const speed = currentSpeed();` But rocket.state().speed maybe. Use `const speed = rocket.state().speed;` but state returns object. Fine. Then `rocket.step(dt * speed);` exactly. Need if paused no step. Good.
Need smoke spawn only if not paused. Good.
Need update visuals even if paused? Rocket static. Plume flicker maybe if paused? Could freeze. Use elapsed real for flicker; if paused maybe still flicker? Not important. Could use simTime for flicker. Use simTime. Good.
Need `updateSmoke` with simDt. Good.

Contrail:
```
const MAX_TRAIL = 60000;
const trailPositions = new Float32Array(MAX_TRAIL*3);
const trailGeo = new THREE.BufferGeometry();
const trailAttr = new THREE.BufferAttribute(trailPositions,3); trailAttr.setUsage(THREE.DynamicDrawUsage); trailGeo.setAttribute('position', trailAttr); trailGeo.setDrawRange(0,0);
const contrailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.8, depthWrite:false}));
contrailLine.frustumCulled=false; contrailLine.renderOrder=2; scene.add(contrailLine);
const contrailPoints = new THREE.Points(trailGeo, new THREE.PointsMaterial({map:smokeTexture, color:0xffffff, size:10, transparent:true, opacity:0.12, depthWrite:false, sizeAttenuation:true}));
contrailPoints.frustumCulled=false; contrailPoints.renderOrder=2; scene.add(contrailPoints);
```
Need same geometry drawRange. Good.
Update:
```
function updateContrail(){
 const total = trail.length;
 const start = Math.max(0,total-MAX_TRAIL);
 const count = total-start;
 if(count<=0){ trailGeo.setDrawRange(0,0); contrailLine.visible=false; contrailPoints.visible=false; return; }
 const windX=0.8, windZ=0.4;
 for(let i=0;i<count;i++){
  const idx=start+i; const p=trail[idx]; const age=Math.max(0,simTime-trailTimes[idx]);
  const o=i*3;
  trailPositions[o]=p.x+windX*age;
  trailPositions[o+1]=p.y;
  trailPositions[o+2]=p.z+windZ*age;
 }
 trailAttr.needsUpdate=true;
 trailGeo.setDrawRange(0,count);
 contrailLine.visible=count>1;
 contrailPoints.visible=count>0;
}
```
Need if trailTimes length mismatch? no.
Need line material opacity maybe fade with altitude? no.
Need contrail white. Good.
Need drift slowly. 0.8 m/s. At 200s 160m. Fine.

Sky:
```
const skyMat = new THREE.ShaderMaterial({...});
const sky = new THREE.Mesh(new THREE.SphereGeometry(9000000,32,16), skyMat);
sky.material.side = THREE.BackSide; // in params
sky.material.depthWrite=false;
sky.renderOrder=-1000;
sky.frustumCulled=false;
scene.add(sky);
```
Need ShaderMaterial params `side: THREE.BackSide, depthWrite:false, depthTest:true`. Good.
Stars:
```
const starCount=2200; const starPos=new Float32Array(starCount*3);
for i: const u=Math.random()*2-1; const theta=Math.random()*Math.PI*2; const y=Math.abs(u)? Need upper hemisphere. Use y=Math.random(); // 0..1; r=sqrt(1-y*y); x=cos(theta)*r; z=sin(theta)*r; radius=5e6; positions...
```
Need upper hemisphere y>=0. Use y=Math.random(); r=sqrt(1-y*y). Good. Add slight below? no.
`const starGeo = new THREE.BufferGeometry(); starGeo.setAttribute('position', new THREE.BufferAttribute(starPos,3));`
`const starMat = new THREE.PointsMaterial({color:0xffffff, size:2.2, sizeAttenuation:false, transparent:true, opacity:0, depthWrite:false, depthTest:true});`
`const stars = new THREE.Points(starGeo, starMat); stars.frustumCulled=false; stars.renderOrder=-900; scene.add(stars);`
Need stars position follows camera each frame. But if stars positions are absolute around origin and we set stars.position.copy(camera.position), then star world positions = camera + local. Good.
Need star opacity update. At altitude 0, 0. `starMat.opacity = THREE.MathUtils.smoothstep(simAlt, 70000, 100000);` But `smoothstep` returns 0..1. At 100k 1. Good.
Need `stars.visible = starMat.opacity > 0.01;`.

Earth:
```
const earthTex = makeEarthTexture();
const earthMat = new THREE.MeshStandardMaterial({map:earthTex, roughness:1, metalness:0, fog:false});
const earth = new THREE.Mesh(new THREE.SphereGeometry(EARTH_RADIUS,64,32), earthMat);
earth.position.y = -EARTH_RADIUS;
earth.receiveShadow=false; earth.castShadow=false;
scene.add(earth);
```
Need Earth sphere at y=-R. At origin surface y=0. Good.
Potential issue Earth sphere with MeshStandardMaterial and directional light: at ground, the sphere surface normal at origin points up, lit. Good. At high alt, Earth below. Good.
Need Earth texture maybe too dark. Fine.

Need maybe atmosphere glow at horizon? Sky shader. Good.

Physics constants:
```
const G0=9.81, EARTH_RADIUS=6371000, M0=550000, DRY_MASS=220000, BURN_TIME=200;
```
Need `const NOMINAL_THRUST = 1.3*M0*G0;`
Functions:
```
function massAt(t:number){ return t < BURN_TIME ? M0 - (M0-DRY_MASS)*(t/BURN_TIME) : DRY_MASS; }
function pitchAt(t:number){ if(t<=10) return 0; const u=Math.min(1,(t-10)/140); return 0.5*(u*u*(3-2*u)); }
function thrustAt(t:number,m:number){ if(t>=BURN_TIME) return 0; return Math.min(NOMINAL_THRUST, 3*m*G0); }
```
Need at t<0? no.
`getThrust` for visual uses current.
Physics variables:
```
let simTime=0, simAlt=0, simVert=0, simHoriz=0, simX=0, simPitch=0, simAcc=0;
let viewerSpeed: number | null = null;
const trail: TrailPoint[] = [];
const trailTimes: number[] = [];
```
Need `currentSpeed`:
```
function currentSpeed(){ if(viewerSpeed!==null) return viewerSpeed; return simTime < 10 ? 1 : 10; }
```
Need integrate:
```
function integrate(h:number){
 const m = massAt(simTime);
 const thrust = thrustAt(simTime,m);
 const g = G0 * Math.pow(EARTH_RADIUS/(EARTH_RADIUS+simAlt),2);
 simPitch = pitchAt(simTime);
 const ax = thrust*Math.sin(simPitch)/m;
 const ay = thrust*Math.cos(simPitch)/m - g;
 simAcc = ay;
 simVert += ay*h;
 simHoriz += ax*h;
 simAlt += simVert*h;
 simX += simHoriz*h;
 if(simAlt < 0){ simAlt=0; if(simVert<0) simVert=0; }
 simTime += h;
}
```
Need pitch never decreases. At t after 150, pitch 0.5. Good. But if simTime jumps over 150 in substep, pitch computed at start. fine.
Need step:
```
function step(dt:number){
 if(!Number.isFinite(dt) || dt<=0){ trail.push({x:simX,y:simAlt+0.2,z:0}); trailTimes.push(simTime); return; }
 let remaining=dt;
 while(remaining>1e-9){ const h=Math.min(0.02,remaining); integrate(h); remaining-=h; }
 trail.push({x:simX,y:simAlt+0.2,z:0}); trailTimes.push(simTime);
}
```
Need if dt huge, simTime increments. Good.
Need reset:
```
function reset(){
 simTime=0; simAlt=0; simVert=0; simHoriz=0; simX=0; simPitch=0; simAcc=0;
 trail.length=0; trailTimes.length=0; viewerSpeed=null; smokeAccumulator=0;
 for p of smokePool { p.active=false; p.sprite.visible=false; }
 camera.position.set(0,4,95); cameraTarget.set(0,35,0); camera.lookAt(cameraTarget);
}
```
Need smokePool defined before reset? If reset function defined after smokePool, okay. We'll define physics after smoke? But rocket object needs reset. We can define smoke before physics? Hmm. Need order. We can define smoke pool before physics, or reset can reference later const? Function closure can reference `smokePool` declared later with const? If reset called after initialization, okay, but TS block-scoped variable used before declaration? TS may error "Block-scoped variable 'smokePool' used before its declaration" if function body references later const? It might not error because function not executed? TS does flag used before declaration in some cases? To avoid, define smoke pool before physics reset. Or don't clear smoke in reset. Simpler omit smoke clear in reset. But reset should maybe. We can define physics after smoke. Let's order: world, rocket, plume, smoke, contrail, sky, earth, then physics? But rocket visual update uses physics variables. We can define physics variables before rocket? Need functions. We can define physics constants/functions and variables early, but reset references smokePool later. Could define `let smokePool: SmokeParticle[] = [];` early? Hmm.
Simpler: define physics variables/functions after all visual objects? But rocket object needs trail. We can create trail early. Visual update functions can be defined later. Reset can reference smokePool if defined before rocket object. We can place smoke creation before physics. But smoke uses makeSoftCircleTexture and scene. Fine. Let's order:
- renderer/scene/camera/lights/textures/materials/world/pad/tower/rocket/plume
- smoke pool
- contrail
- sky/stars/earth
- physics variables/functions (reset can clear smoke)
- rocket object
- UI
- animation.
But rocket model created before physics; fine. Visual update uses physics variables declared later? Functions defined after. Animation after. Good.
Need `rocketGroup` created before physics. Fine.
Need `smokePool` before reset. Good.
Need `camera` before reset. Good.
Need `trail` before reset. Good.
Need `viewerSpeed` before currentSpeed. Good.
Need `simTime` etc before reset. Good.
Need `rocket` object after reset. Good.

Need `reset` clear smoke. Good.

Need `rocket` object:
```
const rocket = {
  reset,
  step,
  state(): { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number } {
    return { t: simTime, alt: simAlt, vel: simVert, acc: simAcc, pitch: simPitch, speed: currentSpeed() };
  },
  trail,
  paused: false,
};
(window as any).__rocket = rocket;
```
Need `paused` property type boolean. Good.
Need `state` method syntax in object literal with return type? Could just `state() { return {...}; }`. Type inferred. Fine.
Need expose scene camera renderer:
```
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```
Need after first frame ready.

UI:
```
const overlay = document.createElement('div');
overlay.style.cssText = 'position:fixed;left:12px;top:12px;...';
document.body.appendChild(overlay);
const speedButtons = document.createElement('div'); ...
const btn1 = document.createElement('button'); ...
function setSpeed(v:number){ viewerSpeed=v; updateButtons? }
btn1.onclick=()=>{viewerSpeed=1;};
...
window.addEventListener('keydown',(e)=>{ if(e.key==='1') viewerSpeed=1; ...});
```
Need buttons style. Use `button.style.cssText = ...`. Need pointer events. Overlay pointerEvents none; buttons container pointerEvents auto. Good.
Need overlay text update:
```
function updateOverlay(){
 const s=rocket.state();
 overlay.textContent = `T+ ${s.t.toFixed(1)} s   ALT ${(s.alt/1000).toFixed(2)} km   VEL ${s.vel.toFixed(0)} m/s   SPEED x${s.speed}`;
}
```
Need maybe pitch. Small. Could include. Fine.
Need buttons active? Could update class? Not necessary. Maybe set style. Not needed.
Need speed buttons labels "x1", "x10", "x30". Add.
Need key 1,2,3. Good.

Resize:
```
function onResize(){
 const w=window.innerWidth, h=window.innerHeight;
 camera.aspect=w/h; camera.updateProjectionMatrix();
 renderer.setSize(w,h);
 composer.setSize(w,h);
 bloomPass.setSize? composer handles. 
}
window.addEventListener('resize', onResize);
```
Need composer created before onResize. Create composer after scene/camera and before animation. Add passes. Use `const composer = new EffectComposer(renderer); ...`. Need `bloomPass` variable for maybe. Not needed.
Need `composer.setPixelRatio(Math.min(window.devicePixelRatio,2));` after creation. `composer.setSize`.
Need renderer pixel ratio already. Good.
Need `OutputPass` import. Add.
Need `RenderPass`.
Need `UnrealBloomPass`.
Need maybe `composer.render()` in loop.

Animation:
```
const clock = new THREE.Clock();
let firstFrame = true;
let elapsed = 0;
renderer.setAnimationLoop(() => {
 const dt = Math.min(clock.getDelta(), 1/30);
 elapsed += dt;
 const speed = rocket.state().speed;
 if (!rocket.paused) {
   rocket.step(dt * speed);
   const simDt = dt * speed;
   // spawn smoke
   const m = massAt(simTime);
   const thrust = thrustAt(simTime, m);
   if (thrust > 0 && simAlt < 300) {
     smokeAccumulator += simDt * 50;
     let guard=0;
     while(smokeAccumulator >= 1 && guard < 200){ spawnSmoke(); smokeAccumulator -=1; guard++; }
   }
   updateSmoke(simDt);
 }
 // update rocket transform
 rocketGroup.position.set(simX, simAlt + 0.2, 0);
 rocketGroup.rotation.z = -simPitch;
 // plume
 const m = massAt(simTime);
 const thrust = thrustAt(simTime, m);
 const burning = thrust > 0 && simTime < BURN_TIME;
 plumeGroup.visible = burning;
 if (burning) {
   const altFactor = THREE.MathUtils.smoothstep(simAlt, 0, 80000);
   const flicker = 0.82 + 0.12*Math.sin(elapsed*47.0) + 0.06*Math.sin(elapsed*91.0+1.3);
   const length = (18 + 42*altFactor + 6*Math.min(1.5, thrust/(m*G0))) * (0.9+0.1*flicker);
   const width = 1 + 0.9*altFactor;
   innerPlume.scale.set(width*flicker, length, width*flicker);
   innerPlume.position.y = -length/2;
   outerPlume.scale.set(width*1.15*flicker, length*1.08, width*1.15*flicker);
   outerPlume.position.y = -length*1.08/2;
   for (let i=0;i<diamonds.length;i++){
     const d=diamonds[i]; d.visible=true; d.position.y = -length*(0.16+0.17*i); const ds=(0.7+0.2*Math.sin(elapsed*30+i))*width; d.scale.setScalar(ds); d.rotation.y = elapsed*2+i;
   }
   plumeLight.intensity = 16000 * flicker * (1 - 0.6*THREE.MathUtils.smoothstep(simAlt,0,100000));
 } else {
   for (const d of diamonds) d.visible=false;
   plumeLight.intensity=0;
 }
 // contrail
 updateContrail();
 // sky/stars/fog
 sky.position.copy(camera.position); // but camera updated after? Need camera update before sky? Sky follows camera. We can update camera first then sky. Order: camera update before sky/stars. But rocket transform before camera. Let's order: rocket transform, plume, camera update, sky/stars/fog, contrail, smoke? Smoke independent. 
```
Need camera update uses rocket position and simAlt. Do before sky. 
```
 const rocketCenter = new THREE.Vector3(0,35,0).applyQuaternion(rocketGroup.quaternion).add(rocketGroup.position);
 let desiredPos: THREE.Vector3;
 if (simAlt < 90) { desiredPos = new THREE.Vector3(0,4,95); }
 else { desiredPos = new THREE.Vector3(simX-55, simAlt+22, 75); }
 desiredPos.y = Math.max(2.5, desiredPos.y);
 const k = 4 + speed*0.8;
 const smooth = 1 - Math.exp(-k*dt);
 camera.position.lerp(desiredPos, smooth);
 cameraTarget.lerp(rocketCenter, smooth);
 camera.lookAt(cameraTarget);
```
Need if paused? Camera still smooth? Could. If paused, speed maybe. Fine.
Need initial desired at t=0 (0,4,95). Good.
Need at alt<90 but simX maybe? camera fixed. At alt 90, desired jumps. Smooth.
Need `rocketCenter` allocation each frame. Could use temp vectors. Fine. But strict noUnused? no. Use.
Need sky.position.copy(camera.position); stars.position.copy(camera.position); But if stars follow camera, star positions local. Good.
Need skyMat.uniforms.uAltitude.value = simAlt; starMat.opacity = smoothstep; stars.visible. Fog:
```
const fog = scene.fog as THREE.FogExp2;
const high = THREE.MathUtils.smoothstep(simAlt,0,100000);
fog.density = 0.00005 * (1 - 0.9*high);
fog.color.setRGB(0.72 - 0.6*high, 0.80 - 0.65*high, 0.90 - 0.7*high); // maybe
```
Need color values. At high, dark. But fog affects local. Fine.
Need sky shader altitude. Good.
Need `updateContrail()` after simTime. Good.
Need update overlay. `updateOverlay();`
Need composer.render();
Need first frame ready.
```
 if (firstFrame) { (window as any).__ready = true; firstFrame=false; }
});
```
Need `elapsed` for flicker. Use real dt. Good.

Potential issue `rocket.state().speed` inside loop before step; speed based on simTime before step. At t<10 speed 1. After step crosses 10, next frame speed 10. Fine. Render loop spec calls step(min(delta,1/30)*speed). We use dt already min. Good.
Need if paused, no step. But speed still. Good.

Need `updateSmoke` only if not paused. If paused, smoke frozen. Good.
Need spawn smoke before update? If spawn then update same frame, age small. Fine.
Need smoke spawn while thrust. At t=0, thrust >0, alt 0. Good. But first frame before step? We step then spawn. Good.
Need smoke at liftoff. Good.

Need `plumeGroup.visible` if burning. At t=0 after step, burning. Good.
Need `plumeLight` intensity. Good.

Need `updateContrail` uses simTime and trail. Good.
Need contrail line visible. At t=0 trail one point, line hidden, points visible one. Fine.

Need `makeEarthTexture` maybe use `ctx.ellipse`. CanvasRenderingContext2D.ellipse exists. Good.
Need `ctx.roundRect`? avoid.

Need createLattice function. Let's write:
```
const unitCylinder = new THREE.CylinderGeometry(1,1,1,6);
const upVec = new THREE.Vector3(0,1,0);
function addBeam(parent: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3, radius: number, material: THREE.Material){
 const dir = new THREE.Vector3().subVectors(b,a);
 const len = dir.length();
 if(len < 1e-6) return;
 const mesh = new THREE.Mesh(unitCylinder, material);
 mesh.position.copy(a).add(b).multiplyScalar(0.5);
 mesh.quaternion.setFromUnitVectors(upVec, dir.normalize());
 mesh.scale.set(radius, len, radius);
 mesh.castShadow = true;
 mesh.receiveShadow = true;
 parent.add(mesh);
}
```
Need `dir.normalize()` mutates. fine. `upVec` not mutated. `setFromUnitVectors` expects normalized. good.
`createLattice(height, base, top, segments, material): THREE.Group`:
```
const g=new THREE.Group();
const cornersBase = [new Vector3(-base/2,0,-base/2), ...];
const cornersTop = ...
for i 0..3 addBeam(g, base[i], top[i], 0.18, material);
for s=0..segments:
 const y0=height*s/segments; const y1=...
 const b0 = lerp corners base/top at s; b1 at s+1
 // horizontal at each level
 for i 0..3 addBeam(g, level(s,i), level(s,(i+1)%4), 0.12, material);
 // diagonals between level s and s+1 on each face
 for i 0..3 addBeam(g, level(s,i), level(s+1,(i+1)%4), 0.10, material);
 addBeam(g, level(s,(i+1)%4), level(s+1,i), 0.10, material);
```
Need helper `level(s,i)` compute x,z = lerp base/top by s/segments, y=height*s/segments. Use corners arrays. Could compute.
```
function corner(level:number, i:number){
 const t=level/segments;
 const bx = baseCorners[i].x, bz=...
 const tx = topCorners[i].x...
 return new THREE.Vector3(bx+(tx-bx)*t, height*t, bz+(tz-bz)*t);
}
```
Need baseCorners. Use arrays of Vector2? Simpler arrays of {x,z}. 
```
const bc = [[-base/2,-base/2],[base/2,-base/2],[base/2,base/2],[-base/2,base/2]];
const tc = ...
```
Need level returns Vector3. Good.
Add horizontal at each level including top? for s=0..segments. Add. Diagonals for s<segments. Good.
Need maybe too many beams. Tower segments 10 => 4 legs + 11*4 horizontal + 10*4*2 diagonals = 4+44+80=128. Masts 12 => 4+52+96=152 each *3=456. Total ~600 meshes. Fine but draw calls high. Could be okay. Maybe reduce masts segments 8. Use 8. Total ~400. Fine. Use shared geometry/material, but each mesh draw call. 600 draw calls okay. Could use InstancedMesh but not necessary. Need performance. 600 + other ~100. Fine.
Need `createLattice` material type THREE.Material. Mesh material accepts Material. Good.
Need `addBeam` parent Object3D. scene is Scene extends Object3D. good.
Need red beacon:
```
const beaconMat = new THREE.MeshStandardMaterial({color:0xff2222, emissive:0xff0000, emissiveIntensity:2});
const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.8,8,8), beaconMat); beacon.position.y=height+0.8; g.add(beacon);
```
Need in createLattice? Could add optional. For all masts/tower maybe red. Fine. Add at top. But tower maybe. Good.
Need `emissiveIntensity` property. yes.

Need pad group. Use `addBox` helper:
```
function addBox(parent: THREE.Object3D, w:number,h:number,d:number,x:number,y:number,z:number,mat:THREE.Material){
 const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat); m.position.set(x,y,z); m.castShadow=true; m.receiveShadow=true; parent.add(m); return m;
}
```
Need many geometries. Fine.
Need pad group. Add.
Need tower position. `tower.position.set(-16,0,14);` But tower group base at y=0. Good.
Need umbilical arm beam from (-12,52,14) to (-2,52,0). Add to scene. But if tower at -16,14, arm start -12,52,14. Good. Use addBeam(scene,...). Need scene is Object3D. Good.
Need lightning masts positions. Add.
Need maybe tower has elevator? no.

Need rocket group. Add to scene. Need set cast shadows:
```
rocketGroup.traverse((obj)=>{ if(obj instanceof THREE.Mesh){ obj.castShadow=true; obj.receiveShadow=true; }});
```
But plume meshes are MeshBasicMaterial and added after? If traverse after plume, plume cast shadow? Bad. Do traverse before adding plume? Or set only body meshes. We can create rocket body group, traverse, then add plume. Let's structure:
- create rocketGroup
- add body meshes
- traverse cast
- create plumeGroup add after.
Good.
Need nozzles open. cast shadow. fine.

Need `rocketBodyMat` map. Good.

Need `makeRocketTexture` flag. Let's write:
```
function drawFlag(ctx, x,y,w,h){
 const stripeH=h/13;
 for(let i=0;i<13;i++){ ctx.fillStyle = i%2===0 ? '#b22234' : '#ffffff'; ctx.fillRect(x, y+i*stripeH, w, stripeH); }
 ctx.fillStyle='#3c3b6e'; ctx.fillRect(x, y, w*0.4, h*0.54);
 ctx.fillStyle='#ffffff';
 for(let r=0;r<5;r++){ for(let c=0;c<6;c++){ const sx=x+4+c*(w*0.4-8)/6; const sy=y+3+r*(h*0.54-6)/5; ctx.beginPath(); ctx.arc(sx,sy,1.2,0,Math.PI*2); ctx.fill(); } }
}
```
Need flag. Good.
Text: `ctx.font='bold 70px Arial, sans-serif';` No external font, system. Fine. `ctx.fillText('FALCON 9', 160, 300);` Need maybe rotate? no.
Add "USA" small. Good.
Need body texture vertical panel lines. Good.

Need ground texture. Use random. Need deterministic? Math.random okay. But scene changes each load. Fine.
Need `ctx.globalAlpha` reset. Use.
Need concrete texture. Good.

Need Earth texture. Use random blobs. Need maybe draw Florida-like peninsula? Could draw a green peninsula at x=500,y=256? Not necessary. But maybe. Add a few. Fine.

Need sky shader. Need `uniforms` object. `uSunDir: { value: sunDir.clone() }`, `uAltitude: { value: 0 }`. Good.
Need `sunDir` normalized. Good.
Need sky mesh. `const sky = new THREE.Mesh(new THREE.SphereGeometry(9000000, 32, 16), skyMat);` If camera far 20,000,000, sphere radius 9,000,000. Good. But sky follows camera; far plane 20M. Good.
Need `skyMat.depthWrite = false;` in params. `side: THREE.BackSide`. `depthTest: true`. `fog: false` not a ShaderMaterial param? ShaderMaterial has fog boolean. Could set `fog: false`. Fine.
Need stars radius 5,000,000. Good.

Need Earth sphere radius 6,371,000. Camera far 20,000,000. At high alt 100km, distance to far side ~12.7M, within. Good.
Need local ground 40km. Fine.

Need maybe `scene.fog` affects sky? ShaderMaterial fog false. Good.
Need `earthMat.fog = false` in params. MeshStandardMaterial has fog boolean. Good.

Need `renderer` physically correct? In r160, `useLegacyLights` removed. Light intensities. Directional 3.2 okay. Hemisphere 0.9. Point 16000 maybe. Need test mentally. PointLight intensity in candela, at distance 10m illuminance 160 lux? 16000/100=160. Fine. At 100m 1.6. Good. Pad lit. Good.
Need `plumeLight.distance=600`, decay 2. Good.

Need tone mapping. Bloom threshold 0.85. Additive plume colors >1? MeshBasicMaterial color 0xfff2b0 (1,0.95,0.69) with additive, opacity .95. Bloom threshold .85, will bloom. Good. Outer orange. Good.
Need `UnrealBloomPass` strength 0.9, radius 0.6, threshold 0.8. Good.

Need maybe `renderer.toneMappingExposure` 1.0. Fine.

Need `OutputPass` with tone mapping. Good.

Potential issue `EffectComposer` render targets with logarithmicDepthBuffer? no.

Need `composer.setPixelRatio` maybe not in older. To be safe, use `composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` I think exists. If not, TS error. Three EffectComposer has setPixelRatio since r? Yes. Use.

Need `renderer.setAnimationLoop` callback. Good.

Need `window.addEventListener('resize', onResize);` onResize uses composer defined. Good.

Need first frame ready after composer.render. Good.

Need expose `__ready` after first frame. Good.

Need maybe `window.__rocket` before animation. Good.

Need no external assets. All canvas. Good.

Need "mass 550000 at liftoff" etc. Physics. Good.

Need "thrust limited to 3*m*g0 and zero after burn" yes.
Need "mass falls linearly from m0 to dry during burn" yes.
Need "pitch 0 at liftoff; after 10 starts grow, reaching about 0.5 at 150, never decreases" yes.
Need "integrate fixed substep at most 0.02" yes.
Need "rocket cannot go below pad" yes.
Need "trail one per step call" yes.
Need "paused render loop does not call step" yes.
Need "speed 1 for t<10 then 10 unless viewer choice keys/buttons" yes.
Need "state().speed returns current" yes.
Need "reset clears viewer choice" yes.
Need "show speed and mission data overlay" yes.
Need "render loop calls step(min(delta,1/30)*speed)" yes (dt already min).
Need "camera low near pad; once clears tower travels with it within 100m" yes.
Need "smooth camera" yes.
Need "sky from blue to black at 100km; stars above 70 clearly above 100" yes.
Need "trail visible white contrail drawn from trail points" yes.
Need "contrail stays and drifts slowly" yes via wind.
Need "plume grows longer/wider as air thins" yes.
Need "liftoff blinding core, orange, mach diamonds, flickering light, steam/smoke" yes.
Need "large billowing white steam clouds roll sideways out of flame trench along ground then rise" yes.
Need "procedural textures concrete ground vegetation" yes.
Need "physically based materials, ACES, shadows, aerial perspective" yes.
Need "roads low buildings" yes.
Need "ocean horizon behind pad" yes.
Need "pale hazy sky near horizon" sky shader.
Need "launch tower lattice, lightning masts" yes.
Need "rocket white body interstage darker band engine nozzles nose fairing markings flag lettering canvas" yes.
Need "no external assets" yes.

Need maybe add `window.__rocket` type. fine.

Let's consider strict TS issues in detail.

- `const ctx = canvas.getContext('2d')!;` non-null assertion okay.
- Template literals with numbers. fine.
- `ctx.fillStyle = \`rgba(${v},${v},${v},0.15)\`;` v number. fine.
- `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` method exists.
- `THREE.CanvasTexture` constructor accepts HTMLCanvasElement. fine.
- `texture.colorSpace = THREE.SRGBColorSpace;` property exists.
- `new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.95, metalness: 0.0 })` fine.
- `new THREE.MeshStandardMaterial({ color: 0x3b3b3b, roughness: 0.9 })` fine.
- `new THREE.InstancedMesh(bushGeo, bushMat, bushCount)` fine.
- `bushes.instanceMatrix.needsUpdate = true;` fine.
- `dummy.rotation.y = Math.random()*Math.PI*2;` fine.
- `dummy.updateMatrix();` fine.
- `addBox` returns Mesh. fine.
- `createLattice` uses `THREE.Material` type. `new THREE.Mesh(unitCylinder, material)` material type Material. fine.
- `mesh.quaternion.setFromUnitVectors(upVec, dir.normalize());` upVec Vector3. fine.
- `mesh.scale.set(radius, len, radius);` fine.
- `const bc: number[][] = ...` and `bc[i][0]`. fine. Could use `const bc = [...]` inferred number[][]. fine.
- `function level(s:number, i:number): THREE.Vector3 { const t=s/segments; const bx=bc[i][0]; ... }` fine.
- `const beaconMat = new THREE.MeshStandardMaterial({ color: 0xff2222, emissive: 0xff0000, emissiveIntensity: 2 });` fine.
- `new THREE.SphereGeometry(0.8, 8, 8)` fine.
- `rocketGroup.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });` fine.
- `const nozzleGeo = new THREE.CylinderGeometry(0.28, 0.55, 1.4, 12, 1, true);` fine.
- `const nozzleMat = new THREE.MeshStandardMaterial({ color: 0x2a2a2a, metalness: 0.9, roughness: 0.4, side: THREE.DoubleSide });` fine.
- `const fairingProfile = [ new THREE.Vector2(...), ... ];` fine.
- `new THREE.LatheGeometry(fairingProfile, 32)` fine.
- `const innerMat = new THREE.MeshBasicMaterial({...})` fine.
- `const diamonds: THREE.Mesh[] = [];` fine.
- `const plumeLight = new THREE.PointLight(0xffa040, 0, 600, 2);` fine.
- Smoke interface. `sprite: THREE.Sprite; material: THREE.SpriteMaterial;` fine.
- `const mat = new THREE.SpriteMaterial({...});` fine.
- `p.material.rotation = ...` SpriteMaterial has rotation. yes.
- `p.sprite.scale.set(p.scale0,p.scale0,1);` fine.
- `p.sprite.position.addScaledVector(p.vel, dt);` Vector3 method. fine.
- `p.vel.x *= Math.max(0, 1 - 0.15 * dt);` fine.
- `THREE.MathUtils.smoothstep(u, 0, 0.12)` fine.
- Contrail: `const trailAttr = new THREE.BufferAttribute(trailPositions, 3);` fine. `trailAttr.setUsage(THREE.DynamicDrawUsage);` returns BufferAttribute. fine.
- `trailGeo.setAttribute('position', trailAttr);` fine.
- `new THREE.Line(trailGeo, new THREE.LineBasicMaterial(...))` fine.
- `new THREE.Points(trailGeo, new THREE.PointsMaterial(...))` fine.
- `trailGeo.setDrawRange(0, count);` fine.
- `trailAttr.needsUpdate = true;` fine.
- Sky ShaderMaterial: `uniforms: { uSunDir: { value: sunDir.clone() }, uAltitude: { value: 0 } }` fine. `vertexShader` string. `fragmentShader` string. `side: THREE.BackSide`, `depthWrite:false`, `depthTest:true`, `fog:false`. ShaderMaterial parameters include fog? I think yes. If not, TS error? ShaderMaterial has `fog?: boolean` in parameters? Material has fog? ShaderMaterial parameters extends MaterialParameters with fog? I think `fog` is in MaterialParameters? Actually `MaterialParameters` includes `fog?: boolean`? Maybe. To be safe, omit `fog` from ShaderMaterial params; ShaderMaterial default fog false? ShaderMaterial has fog property default false? I think ShaderMaterial.fog = false by default? Actually Material has fog true? ShaderMaterial has fog false? Not sure. Omit to avoid TS. Sky shader doesn't include fog anyway. Fine.
- `const skyMat = new THREE.ShaderMaterial({...});` no fog.
- `skyMat.uniforms.uAltitude.value = simAlt;` uniforms type any? `skyMat.uniforms` is { [uniform: string]: IUniform }. value any. fine.
- Stars: `const starMat = new THREE.PointsMaterial({...})` fine.
- `starMat.opacity = ...` fine.
- Earth: `new THREE.MeshStandardMaterial({ map: earthTex, roughness: 1, metalness: 0, fog: false })` MeshStandardMaterial parameters include fog? MaterialParameters has fog? I think yes. If not, TS error. To be safe, omit `fog:false` and set `earthMat.fog = false;` after. Material has fog property? MeshStandardMaterial has fog boolean. Yes. Use `earthMat.fog = false;`. Good.
- `const earth = new THREE.Mesh(new THREE.SphereGeometry(EARTH_RADIUS, 64, 32), earthMat);` fine.
- Physics: `let viewerSpeed: number | null = null;` fine.
- `const trail: TrailPoint[] = [];` fine.
- `function currentSpeed(): number { if (viewerSpeed !== null) return viewerSpeed; return simTime < 10 ? 1 : 10; }` fine.
- `function massAt(t: number): number { ... }` fine.
- `function pitchAt(t: number): number { ... }` fine.
- `function thrustAt(t: number, m: number): number { ... }` fine.
- `function integrate(h: number): void { ... }` fine.
- `function step(dt: number): void { ... }` fine.
- `function reset(): void { ... }` uses smokePool defined before? We'll ensure.
- `const rocket = { reset, step, state() { return {...}; }, trail, paused: false };` Type inference. `state` method returns object. fine.
- `(window as any).__rocket = rocket;` fine.
- UI: `const overlay = document.createElement('div');` fine. `overlay.style.cssText = '...';` fine.
- `const buttonContainer = document.createElement('div');` fine.
- `function makeSpeedButton(label: string, value: number): HTMLButtonElement { const b=document.createElement('button'); b.textContent=label; b.style.cssText='...'; b.addEventListener('click', () => { viewerSpeed = value; }); return b; }` fine.
- `buttonContainer.appendChild(makeSpeedButton('x1',1));` etc.
- `window.addEventListener('keydown', (event: KeyboardEvent) => { if (event.key === '1') viewerSpeed = 1; ... });` fine.
- `function updateOverlay(): void { const s = rocket.state(); overlay.textContent = ...; }` fine.
- Resize: `function onResize(): void { const w = window.innerWidth; const h = window.innerHeight; camera.aspect = w / h; camera.updateProjectionMatrix(); renderer.setSize(w, h); composer.setSize(w, h); }` composer defined before? We'll define composer before onResize. Good.
- `window.addEventListener('resize', onResize);` fine.
- Animation: `const clock = new THREE.Clock(); let firstFrame = true; let elapsed = 0;` fine.
- `renderer.setAnimationLoop(() => { ... });` fine.
- `const dt = Math.min(clock.getDelta(), 1 / 30);` fine.
- `const speed = rocket.state().speed;` fine.
- `if (!rocket.paused) { rocket.step(dt * speed); ... }` fine.
- `const m = massAt(simTime);` inside if and later outside? Need avoid redeclare in same scope. Use different names or block. We'll structure.
- `const thrust = thrustAt(simTime, m);` fine.
- `smokeAccumulator += simDt * 50;` fine.
- `while (smokeAccumulator >= 1 && guard < 200) { spawnSmoke(); smokeAccumulator -= 1; guard += 1; }` fine.
- `updateSmoke(simDt);` fine.
- Rocket transform. fine.
- `const rocketCenter = new THREE.Vector3(0, 35, 0).applyQuaternion(rocketGroup.quaternion).add(rocketGroup.position);` fine.
- `let desiredPos: THREE.Vector3;` then if. fine.
- `const k = 4 + speed * 0.8;` fine.
- `const smooth = 1 - Math.exp(-k * dt);` fine.
- `camera.position.lerp(desiredPos, smooth);` fine.
- `cameraTarget.lerp(rocketCenter, smooth);` fine.
- `camera.lookAt(cameraTarget);` fine.
- `sky.position.copy(camera.position);` fine.
- `stars.position.copy(camera.position);` fine.
- `skyMat.uniforms.uAltitude.value = simAlt;` fine.
- `const starOpacity = THREE.MathUtils.smoothstep(simAlt, 70000, 100000); starMat.opacity = starOpacity; stars.visible = starOpacity > 0.01;` fine.
- Fog: `const fog = scene.fog as THREE.FogExp2;` fine. `fog.density = ...;` fine. `fog.color.setRGB(...)` fine.
- `updateContrail();` fine.
- `updateOverlay();` fine.
- `composer.render();` fine.
- `if (firstFrame) { (window as any).__ready = true; firstFrame = false; }` fine.

Need possible TS error: `THREE.MathUtils.smoothstep` signature maybe `(x: number, min: number, max: number) => number`. yes.
Need possible TS error: `scene.fog as THREE.FogExp2` if scene.fog type `Fog | FogExp2 | null`. Type assertion okay.
Need possible TS error: `renderer.domElement.style.display` domElement is HTMLCanvasElement. fine.
Need possible TS error: `document.body.style` body HTMLElement. fine.
Need possible TS error: `new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true })` parameters include logarithmicDepthBuffer. yes.
Need possible TS error: `renderer.outputColorSpace = THREE.SRGBColorSpace;` yes.
Need possible TS error: `composer.setPixelRatio` maybe. Let's verify. EffectComposer class has `setPixelRatio(pixelRatio: number): void;` yes.
Need possible TS error: `UnrealBloomPass` constructor `new UnrealBloomPass(resolution: Vector2, strength?: number, radius?: number, threshold?: number)`. yes.
Need possible TS error: `OutputPass` constructor no args. yes.
Need possible TS error: `new THREE.SphereGeometry(9000000, 32, 16)` fine.
Need possible TS error: `new THREE.PlaneGeometry(40000, 20400)` fine.
Need possible TS error: `geometry.rotateX(-Math.PI/2)` method exists. yes.
Need possible TS error: `new THREE.MeshStandardMaterial({ color: 0xc2b280, roughness: 1 })` fine.
Need possible TS error: `new THREE.MeshStandardMaterial({ color: 0x3b3b3b, roughness: 0.9 })` fine.
Need possible TS error: `const roadMat = ...` shared.
Need possible TS error: `addGroundPlane` function uses `mat: THREE.Material`. fine.
Need possible TS error: `new THREE.Mesh(g, mat)` material type Material. fine.
Need possible TS error: `const beach = addGroundPlane(...)` returns Mesh. fine.
Need possible TS error: `for (let i=0; i<18; i++) { let x=0; let z=0; do { ... } while (...); ... }` TS may complain variable used before assigned? We initialize. fine. Need avoid infinite loop? Use attempts. Simpler use deterministic positions array. Could use loop with rejection and max attempts. Fine.
Need possible TS error: `const b = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), mat);` fine.
Need possible TS error: `b.position.set(x, h/2, z);` fine.
Need possible TS error: `bushes.setMatrixAt(i, dummy.matrix);` fine.
Need possible TS error: `const bushCount = 500;` fine.
Need possible TS error: `while (placed < bushCount) { ... if (x*x + z*z < 150*150 || z < -350) continue; ... placed += 1; }` Could infinite if random always? no. But TS no. fine.
Need possible TS error: `const dummy = new THREE.Object3D();` fine.
Need possible TS error: `dummy.scale.set(s, s*0.6, s);` fine.
Need possible TS error: `bushes.instanceMatrix.needsUpdate = true;` fine.
Need possible TS error: `const padGroup = new THREE.Group(); scene.add(padGroup);` fine.
Need possible TS error: `addBox(padGroup, ...)` fine.
Need possible TS error: `const tower = createLattice(85, 8, 5, 10, metalMat);` createLattice returns Group. fine.
Need possible TS error: `tower.position.set(-16, 0, 14);` fine.
Need possible TS error: `addBeam(scene, new THREE.Vector3(-12, 52, 14), new THREE.Vector3(-2, 52, 0), 0.35, metalMat);` scene is Scene extends Object3D. fine.
Need possible TS error: `const mastPositions: [number, number][] = [[70,70],[-70,70],[0,-80]];` fine.
Need possible TS error: `for (const [mx, mz] of mastPositions) { ... }` fine.
Need possible TS error: `const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.8,8,8), beaconMat);` beaconMat shared. fine.
Need possible TS error: `beacon.position.y = 120.8;` fine.
Need possible TS error: `mast.add(beacon);` fine.
Need possible TS error: `rocketGroup` created before physics. fine.
Need possible TS error: `const engineSection = new THREE.Mesh(...);` fine.
Need possible TS error: `engineSection.position.y = 3.7;` fine.
Need possible TS error: `const body = new THREE.Mesh(..., rocketBodyMat);` fine.
Need possible TS error: `const interstage = new THREE.Mesh(...);` fine.
Need possible TS error: `const secondStage = ...` fine.
Need possible TS error: `const fairing = ...` fine.
Need possible TS error: `for (let i = 0; i < 9; i++) { const angle = ...; const radius = ...; const nozzle = new THREE.Mesh(nozzleGeo, nozzleMat); nozzle.position.set(Math.cos(angle)*radius, 0.7, Math.sin(angle)*radius); rocketGroup.add(nozzle); }` fine.
Need possible TS error: `const plumeGroup = new THREE.Group(); rocketGroup.add(plumeGroup);` fine.
Need possible TS error: `const innerPlume = new THREE.Mesh(...);` fine.
Need possible TS error: `plumeGroup.add(innerPlume, outerPlume);` Object3D.add accepts ...objects. fine.
Need possible TS error: `const diamonds: THREE.Mesh[] = [];` fine.
Need possible TS error: `for (let i = 0; i < 3; i++) { const d = new THREE.Mesh(new THREE.OctahedronGeometry(0.8, 0), diamondMat); plumeGroup.add(d); diamonds.push(d); }` fine.
Need possible TS error: `const plumeLight = new THREE.PointLight(...);` fine.
Need possible TS error: `rocketGroup.add(plumeLight);` fine.
Need possible TS error: Smoke `interface SmokeParticle` at top-level. fine.
Need possible TS error: `const smokePool: SmokeParticle[] = [];` fine.
Need possible TS error: `for (let i = 0; i < 260; i++) { const mat = new THREE.SpriteMaterial(...); const sprite = new THREE.Sprite(mat); ... smokePool.push({ sprite, material: mat, active:false, age:0, maxLife:1, vel:new THREE.Vector3(), scale0:1, scale1:1, baseOpacity:1 }); }` fine.
Need possible TS error: `p.sprite.visible = false;` fine.
Need possible TS error: `p.material.opacity = 0;` fine.
Need possible TS error: `function spawnSmoke(): void { ... }` fine.
Need possible TS error: `p.material.rotation = Math.random() * Math.PI * 2;` fine.
Need possible TS error: `function updateSmoke(dt: number): void { ... }` fine.
Need possible TS error: `p.sprite.position.addScaledVector(p.vel, dt);` fine.
Need possible TS error: `p.vel.y += 0.7 * dt;` fine.
Need possible TS error: `p.material.opacity = p.baseOpacity * fadeIn * (1 - u);` fine.
Need possible TS error: Contrail `const MAX_TRAIL = 60000;` fine.
Need possible TS error: `const trailPositions = new Float32Array(MAX_TRAIL * 3);` fine.
Need possible TS error: `const trailGeo = new THREE.BufferGeometry();` fine.
Need possible TS error: `const trailAttr = new THREE.BufferAttribute(trailPositions, 3);` fine.
Need possible TS error: `trailAttr.setUsage(THREE.DynamicDrawUsage);` fine.
Need possible TS error: `const contrailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({...}));` fine.
Need possible TS error: `const contrailPoints = new THREE.Points(trailGeo, new THREE.PointsMaterial({...}));` fine.
Need possible TS error: `function updateContrail(): void { ... }` fine.
Need possible TS error: `const p = trail[idx];` p TrailPoint. fine.
Need possible TS error: `const age = Math.max(0, simTime - trailTimes[idx]);` fine.
Need possible TS error: `trailPositions[o] = p.x + windX * age;` fine.
Need possible TS error: `trailAttr.needsUpdate = true;` fine.
Need possible TS error: `contrailLine.visible = count > 1;` fine.
Need possible TS error: Sky `const skyMat = new THREE.ShaderMaterial({...});` fine.
Need possible TS error: `const sky = new THREE.Mesh(new THREE.SphereGeometry(9000000, 32, 16), skyMat);` fine.
Need possible TS error: `sky.renderOrder = -1000;` fine.
Need possible TS error: `sky.frustumCulled = false;` fine.
Need possible TS error: Stars `const starPositions = new Float32Array(starCount * 3);` fine.
Need possible TS error: `const y = Math.random(); const r = Math.sqrt(1 - y*y); const theta = Math.random()*Math.PI*2; starPositions[i*3] = Math.cos(theta)*r*5000000; ...` fine.
Need possible TS error: `const starGeo = new THREE.BufferGeometry(); starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions,3));` fine.
Need possible TS error: `const starMat = new THREE.PointsMaterial({...});` fine.
Need possible TS error: `const stars = new THREE.Points(starGeo, starMat);` fine.
Need possible TS error: Earth `const earthTex = makeEarthTexture();` fine.
Need possible TS error: `const earthMat = new THREE.MeshStandardMaterial({ map: earthTex, roughness: 1, metalness: 0 }); earthMat.fog = false;` fine.
Need possible TS error: `const earth = new THREE.Mesh(new THREE.SphereGeometry(EARTH_RADIUS, 64, 32), earthMat);` fine.
Need possible TS error: `earth.position.y = -EARTH_RADIUS;` fine.
Need possible TS error: `scene.add(earth);` fine.
Need physics `const trail: TrailPoint[] = [];` defined before rocket. fine.
Need `const trailTimes: number[] = [];` fine.
Need `function reset(): void { ... for (const p of smokePool) { ... } ... }` smokePool defined before. fine.
Need `const rocket = { reset, step, state() { ... }, trail, paused: false };` fine.
Need `(window as any).__rocket = rocket;` fine.
Need UI. fine.
Need composer creation. Need after scene/camera. Could create after all? It needs scene/camera. We can create near end before animation. But onResize uses composer. Define composer before onResize. Good.
Need `const composer = new EffectComposer(renderer);` after renderer. Could create early. But RenderPass needs scene/camera. We can create after camera. Let's create after camera and before world? It doesn't matter. But onResize later. Use after camera:
```
const composer = new EffectComposer(renderer);
composer.setPixelRatio(...);
composer.setSize(...);
composer.addPass(new RenderPass(scene,camera));
const bloomPass = new UnrealBloomPass(...);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());
```
Need `bloomPass` maybe unused? If declared and not used, noUnused not strict. But can omit variable: `composer.addPass(new UnrealBloomPass(...));`. Good.
Need composer.setPixelRatio before setSize. fine.
Need `renderer.setPixelRatio` already. composer uses renderer pixel ratio? set. fine.

Need `OutputPass` import. Good.

Potential issue `OutputPass` may not exist in older three. Assume latest.

Need maybe `THREE.ColorManagement.enabled` default true. fine.

Need `scene.background` black. Sky covers. fine.

Need `renderer.setAnimationLoop` with composer. fine.

Need `window.__ready` after first frame. good.

Let's think visual quality. Need "look like launch photograph, not diagram". Our scene has simple geometry but textures/lighting. Could improve with more details: concrete texture, ground, buildings, tower lattice, smoke. Good.

Need maybe add a subtle camera shake at liftoff? Not required. Could add small shake based on thrust and altitude. But smooth. Maybe not.

Need maybe add sun lens flare? no.

Need maybe add ocean waves shader? Not necessary.

Need maybe add atmospheric haze near horizon. Sky shader. Fog. Good.

Need maybe add contrail white line. Good.

Need maybe add stars visible above 70. Good.

Need maybe add Earth curve. Earth sphere. Good.

Potential issue Earth sphere at y=-R with radius R, local ground plane at y=0.02. At camera y=4, the Earth sphere surface at origin y=0. But the sphere is huge and camera near surface. The local ground plane covers. At high altitude, Earth sphere visible. But because Earth sphere is centered at (0,-R,0), its surface at x=0,z=0 is y=0. The local ground plane is at y=0.02. At high altitude, the local plane floats 0.02m above sphere at origin, negligible. At 20km, sphere is 31m below plane, but plane edge. Fine.
Need Earth sphere material with map. At high alt, the texture may show. Good.

Potential issue sky sphere radius 9,000,000 and Earth sphere radius 6,371,000. At high alt 100km, camera at y=100,000. Sky sphere centered camera radius 9M. Earth sphere extends to y=0 at top? Actually Earth top at y=0. Camera at 100km above. Earth below. Sky sphere encloses. Good. Stars radius 5M centered camera. Some stars may be inside Earth? Upper hemisphere. fine.
Need camera far 20M. Sky sphere radius 9M from camera, within. Earth far side distance ~12.7M, within. Good.
Need logarithmic depth buffer. Good.

Potential issue fog on Earth? disabled. Good.
Need fog on sky? ShaderMaterial no fog. Good.
Need fog on stars? PointsMaterial fog default true? PointsMaterial has fog true. At high alt fog density low. At ground stars opacity 0. fine. Could set fog:false for stars. Not necessary. Maybe set `fog: false` in PointsMaterial? MaterialParameters includes fog? I think yes. To avoid TS, omit. At high alt fog density low. fine.

Need `scene.fog` color update. At high alt, fog color dark. But local ground maybe. fine.

Need overlay. Good.

Let's consider physics accuracy. At t=0, thrust = 1.3*m0*g0. mass m0. ay=0.3g0. At t=10, mass = 550000 - 330000*0.05 = 533500. thrust min(1.3*550000*9.81=7,014,? 1.3*550000=715000*9.81=7,014,150 N; 3*m*g0=3*533500*9.81=15,700,? so nominal). ay = 7,014,150/533500 - 9.81 = 13.15 - 9.81=3.34. v~32, alt~160. Good. Pitch starts at 10. At t=150, pitch 0.5. Horizontal velocity builds. At t=200, mass dry, thrust limited 3*220000*9.81=6,474,600 N, acceleration 29.43 - g ~? at alt maybe 100km g=9.5, ay~20. Vertical speed huge. At t=200, altitude maybe? Let's approximate. Could be >100km. Good. After burn, coast. Sky black. Good.
Need speed auto 10 after 10. At 10x, 200s burn takes 19s real after initial 10s. Good. At 30x, faster. Good.
Need camera at high speed. k=4+speed*0.8. At speed 30, k=28, smooth per frame 1-exp(-28/60)=0.37. Lag ~v/k. v maybe 2000 m/s, lag 71m. Within 100. Good. At speed 10, k=12, lag 167m if v=2000. Hmm. At t=150, vertical speed maybe 1000, lag 83m. Good. At t=200, v maybe 2000, speed 10, lag 167m. Camera distance offset 95 + lag 167 = 262m. Requirement within about 100m. Need tighter. Increase k. Use k = 8 + speed*2.0. At speed 10 k=28, lag 71m. At speed 30 k=68, lag 29m. At speed 1 k=10. Good. Use. Smooth. At initial, k=10, camera fixed anyway. Good. Use `const k = 8 + speed * 2.0;`.
Need desired camera offset distance 95. Lag adds. At speed 10, 71m lag could make 166m. Hmm. But lag direction maybe. To keep within 100, use k=15+speed*3. At speed 10 k=45, lag 44m. At speed 30 k=105, lag 19m. Smooth enough. Use `const k = 12 + speed * 3.0;`. At speed 1 k=15. Camera initial fixed, no issue. At transition, smooth. Use. At 60fps, smooth factor 1-exp(-45/60)=0.53. Good. At speed 30, 0.83. Tight. Good. Use.
Need camera target smoothing same k. Good.

Need camera at alt<90 fixed. At t=10 alt maybe 160, so chase starts earlier. At alt 90, speed maybe 10, desired chase. Camera lerps. Good. "once rocket clears tower" tower 85. Good.

Need camera low near pad looking up. At t=0, camera y=4, target y=35. Good. At t< maybe 5, alt<90. Good. At speed 1 until 10, but alt crosses 90 around 8s. Chase begins. Good.

Need maybe camera desired at alt<90 but simX? If rocket x small. fine.

Need `rocketGroup.rotation.z = -simPitch`. But rocketGroup also has plume. Good.
Need rocket center calculation uses quaternion. `rocketGroup.quaternion` updated when rotation.z set? Setting rotation.z updates quaternion automatically? In Three, Euler onChange updates quaternion. Yes. But if we set rotation.z then read quaternion, it's updated. Good.
Need `rocketGroup.position` set. Good.

Need plume group child. When rocket rotates, plume rotates. Good.
Need plume light child. Good.

Need smoke world positions. Good.

Need contrail points. Good.

Need maybe trail point y = simAlt + 0.2. Rocket base. Good.

Need reset camera. Good.

Need first frame. Good.

Potential issue `document.body` may not exist when script runs? In browser with module script at end? The code is a module? It will run after body parsed? Usually yes if script at end. But to be safe, if body null? TypeScript document.body is HTMLElement. We can append. Fine.

Need output single ts code block. No extra text. Good.

Let's write final code carefully. Need ensure no syntax errors.

Let's draft full code in analysis, then final.

Potential issue with `makeGroundTexture` using `ctx.ellipse` with negative radius? no.
Potential issue with `ctx.createRadialGradient` etc.

Let's write functions.

```
function makeCanvas(width: number, height: number): HTMLCanvasElement {
 const canvas = document.createElement('canvas');
 canvas.width = width;
 canvas.height = height;
 return canvas;
}
```

Concrete:
```
function makeConcreteTexture(): THREE.CanvasTexture {
 const canvas = makeCanvas(512,512);
 const ctx = canvas.getContext('2d')!;
 ctx.fillStyle = '#9b9b92';
 ctx.fillRect(0,0,512,512);
 for (let i=0; i<16000; i++) {
   const v = 100 + Math.floor(Math.random()*80);
   ctx.fillStyle = `rgba(${v},${v},${v},0.18)`;
   const s = 1 + Math.random()*3;
   ctx.fillRect(Math.random()*512, Math.random()*512, s, s);
 }
 ctx.strokeStyle = 'rgba(55,55,55,0.25)';
 ctx.lineWidth = 1;
 for (let i=0; i<18; i++) {
   ctx.beginPath();
   let x = Math.random()*512;
   let y = Math.random()*512;
   ctx.moveTo(x,y);
   for (let j=0; j<4; j++) {
     x += (Math.random()-0.5)*80;
     y += (Math.random()-0.5)*80;
     ctx.lineTo(x,y);
   }
   ctx.stroke();
 }
 const tex = new THREE.CanvasTexture(canvas);
 tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
 tex.repeat.set(4,4);
 tex.colorSpace = THREE.SRGBColorSpace;
 tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
 return tex;
}
```
Need `tex.wrapS = tex.wrapT = THREE.RepeatWrapping;` TS: wrapS type Wrapping, wrapT. fine.

Ground:
```
function makeGroundTexture(): THREE.CanvasTexture {
 const canvas = makeCanvas(2048,1024);
 const ctx = canvas.getContext('2d')!;
 ctx.fillStyle = '#4f6b3a';
 ctx.fillRect(0,0,2048,1024);
 for (let i=0; i<45000; i++) {
   const r = 1 + Math.random()*6;
   const g = 70 + Math.floor(Math.random()*60);
   const b = 35 + Math.floor(Math.random()*40);
   ctx.fillStyle = `rgba(${40+Math.floor(Math.random()*40)},${g},${b},0.25)`;
   ctx.beginPath();
   ctx.arc(Math.random()*2048, Math.random()*1024, r, 0, Math.PI*2);
   ctx.fill();
 }
 // scrub patches
 for (let i=0; i<120; i++) {
   const x=Math.random()*2048, y=Math.random()*1024;
   const rx=20+Math.random()*80, ry=10+Math.random()*40;
   ctx.fillStyle = `rgba(${35+Math.floor(Math.random()*30)},${60+Math.floor(Math.random()*40)},${30+Math.floor(Math.random()*20)},0.18)`;
   ctx.beginPath();
   ctx.ellipse(x,y,rx,ry,Math.random()*Math.PI,0,Math.PI*2);
   ctx.fill();
 }
 const tex = new THREE.CanvasTexture(canvas);
 tex.colorSpace = THREE.SRGBColorSpace;
 tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
 return tex;
}
```
Need `ctx.ellipse` rotation parameter. fine.

Rocket:
```
function drawFlag(ctx: CanvasRenderingContext2D, x:number,y:number,w:number,h:number): void { ... }
function makeRocketTexture(): THREE.CanvasTexture {
 const canvas = makeCanvas(1024,512);
 const ctx = canvas.getContext('2d')!;
 ctx.fillStyle = '#f3f3ef'; ctx.fillRect(0,0,1024,512);
 ctx.strokeStyle = 'rgba(0,0,0,0.08)'; ctx.lineWidth=2;
 for (let x=0; x<1024; x+=64) { ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,512); ctx.stroke(); }
 ctx.strokeStyle = 'rgba(0,0,0,0.12)';
 for (let y=0; y<512; y+=128) { ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(1024,y); ctx.stroke(); }
 drawFlag(ctx, 720, 110, 150, 85);
 ctx.fillStyle = '#111111';
 ctx.font = 'bold 72px Arial, sans-serif';
 ctx.fillText('FALCON 9', 150, 300);
 ctx.font = 'bold 28px Arial, sans-serif';
 ctx.fillText('USA', 160, 350);
 ctx.font = '20px Arial, sans-serif';
 ctx.fillText('FALCON 9', 760, 300);
 const tex = new THREE.CanvasTexture(canvas);
 tex.colorSpace = THREE.SRGBColorSpace;
 tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
 return tex;
}
```
Need flag. Good.
Soft:
```
function makeSoftCircleTexture(): THREE.CanvasTexture {
 const canvas = makeCanvas(128,128);
 const ctx = canvas.getContext('2d')!;
 const grad = ctx.createRadialGradient(64,64,0,64,64,64);
 grad.addColorStop(0, 'rgba(255,255,255,1)');
 grad.addColorStop(0.35, 'rgba(255,255,255,0.65)');
 grad.addColorStop(0.7, 'rgba(255,255,255,0.18)');
 grad.addColorStop(1, 'rgba(255,255,255,0)');
 ctx.fillStyle = grad;
 ctx.fillRect(0,0,128,128);
 const tex = new THREE.CanvasTexture(canvas);
 tex.colorSpace = THREE.SRGBColorSpace;
 return tex;
}
```
Earth:
```
function makeEarthTexture(): THREE.CanvasTexture {
 const canvas = makeCanvas(1024,512);
 const ctx = canvas.getContext('2d')!;
 ctx.fillStyle = '#1b4f72'; ctx.fillRect(0,0,1024,512);
 for (let i=0; i<90; i++) {
   const x = Math.random()*1024;
   const y = 60 + Math.random()*392;
   const rx = 20 + Math.random()*120;
   const ry = 10 + Math.random()*70;
   const green = Math.random() < 0.7;
   ctx.fillStyle = green ? `rgba(${45+Math.floor(Math.random()*40)},${80+Math.floor(Math.random()*50)},${40+Math.floor(Math.random()*30)},0.9)` : `rgba(${120+Math.floor(Math.random()*50)},${100+Math.floor(Math.random()*40)},${60+Math.floor(Math.random()*30)},0.85)`;
   ctx.beginPath();
   ctx.ellipse(x,y,rx,ry,Math.random()*Math.PI,0,Math.PI*2);
   ctx.fill();
 }
 ctx.fillStyle = 'rgba(235,245,250,0.9)';
 ctx.fillRect(0,0,1024,24);
 ctx.fillRect(0,488,1024,24);
 for (let i=0; i<12000; i++) {
   const v = 200 + Math.floor(Math.random()*55);
   ctx.fillStyle = `rgba(${v},${v},${v},0.05)`;
   ctx.fillRect(Math.random()*1024, Math.random()*512, 2, 2);
 }
 const tex = new THREE.CanvasTexture(canvas);
 tex.colorSpace = THREE.SRGBColorSpace;
 tex.wrapS = THREE.RepeatWrapping;
 tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
 return tex;
}
```
Need Earth texture land blobs maybe cover ocean. fine.

Materials. Good.

World build. Need `addGroundPlane` uses `THREE.Material`.
```
function addGroundPlane(width:number, length:number, x:number, z:number, material:THREE.Material, rotY=0, y=0.06): THREE.Mesh {
 const geo = new THREE.PlaneGeometry(width, length);
 geo.rotateX(-Math.PI/2);
 const mesh = new THREE.Mesh(geo, material);
 mesh.position.set(x, y, z);
 mesh.rotation.y = rotY;
 mesh.receiveShadow = true;
 scene.add(mesh);
 return mesh;
}
```
Need `rotY` default. fine.
Land:
`addGroundPlane(40000, 20400, 0, 9800, groundMat, 0, 0.02);`
Ocean: `addGroundPlane(40000, 20000, 0, -10400, oceanMat, 0, 0.04);`
Beach: `addGroundPlane(40000, 80, 0, -360, beachMat, 0, 0.05);`
Roads: `addGroundPlane(12, 3000, 250, 1000, roadMat, 0, 0.06);` etc. Need road along x: width 3000, length 12, rotY=Math.PI/2? If geometry width x, length z. Rotating y 90 swaps. Use `addGroundPlane(3000, 12, 0, 300, roadMat, Math.PI/2, 0.06);` Actually width 3000 along x, length 12 along z; no rotation needed. Wait PlaneGeometry(width, length) after rotateX: width along x, length along z. For road along x, width=3000, length=12, rotY=0. For road along z, width=12, length=3000. So:
`addGroundPlane(12, 3000, 250, 1000, roadMat, 0, 0.06);`
`addGroundPlane(3000, 12, 0, 300, roadMat, 0, 0.06);`
Good. No rotY. Use rotY maybe for diagonal. Fine.
Buildings. Use `const buildingMats = [new MeshStandardMaterial...];` Need avoid too many materials. fine.
```
for (let i=0; i<18; i++) {
 let x=0,z=0;
 for (let attempt=0; attempt<20; attempt++) {
   x = (Math.random()-0.5)*3000;
   z = 200 + Math.random()*2500; // land only z>-350
   if (x*x+z*z > 180*180) break;
 }
 const w=10+Math.random()*30; ...
 const b = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), buildingMats[i%buildingMats.length]);
 b.position.set(x,h/2,z); ...
}
```
Need z positive. Good. Avoid pad. fine.
Bushes:
```
const bushGeo = new THREE.IcosahedronGeometry(1,0);
const bushMat = new THREE.MeshStandardMaterial({ color:0x3f5a2a, roughness:1, flatShading:true });
const bushCount = 500;
const bushes = new THREE.InstancedMesh(bushGeo, bushMat, bushCount);
const dummy = new THREE.Object3D();
let placed = 0;
while (placed < bushCount) {
 const x = (Math.random()-0.5)*6000;
 const z = -300 + Math.random()*5000;
 if (x*x+z*z < 160*160) continue;
 const s = 1 + Math.random()*4;
 dummy.position.set(x, s*0.45, z);
 dummy.scale.set(s, s*0.6, s);
 dummy.rotation.y = Math.random()*Math.PI*2;
 dummy.updateMatrix();
 bushes.setMatrixAt(placed, dummy.matrix);
 placed++;
}
bushes.instanceMatrix.needsUpdate = true;
bushes.receiveShadow = true;
scene.add(bushes);
```
Need z min -300, ocean starts -400. Good. Some bushes near coast. fine.
Pad. Good.
Tower. Good.
Rocket. Good.

Need maybe `const roadMat = new THREE.MeshStandardMaterial({ color:0x3b3b3b, roughness:0.9 });` shared. Good.
Need `const beachMat = new THREE.MeshStandardMaterial({ color:0xc2b280, roughness:1 });`.

Need `createLattice` uses `unitCylinder` and `upVec` defined before. We'll define after materials before use. Function declaration hoisted but const unitCylinder must be initialized before createLattice called. We'll define before pad/tower. Good.

Let's write createLattice:
```
const unitCylinder = new THREE.CylinderGeometry(1,1,1,6);
const upVec = new THREE.Vector3(0,1,0);
function addBeam(parent: THREE.Object3D, a: THREE.Vector3, b: THREE.Vector3, radius: number, material: THREE.Material): void {
 const dir = new THREE.Vector3().subVectors(b,a);
 const len = dir.length();
 if (len < 1e-6) return;
 const mesh = new THREE.Mesh(unitCylinder, material);
 mesh.position.copy(a).add(b).multiplyScalar(0.5);
 mesh.quaternion.setFromUnitVectors(upVec, dir.normalize());
 mesh.scale.set(radius, len, radius);
 mesh.castShadow = true;
 mesh.receiveShadow = true;
 parent.add(mesh);
}
function createLattice(height:number, base:number, top:number, segments:number, material:THREE.Material): THREE.Group {
 const group = new THREE.Group();
 const bc = [
  [-base/2, -base/2],
  [base/2, -base/2],
  [base/2, base/2],
  [-base/2, base/2]
 ];
 const tc = [
  [-top/2, -top/2],
  [top/2, -top/2],
  [top/2, top/2],
  [-top/2, top/2]
 ];
 const level = (s:number, i:number): THREE.Vector3 => {
  const t = s / segments;
  const x = bc[i][0] + (tc[i][0] - bc[i][0]) * t;
  const z = bc[i][1] + (tc[i][1] - bc[i][1]) * t;
  return new THREE.Vector3(x, height * t, z);
 };
 for (let i=0; i<4; i++) addBeam(group, level(0,i), level(segments,i), 0.18, material);
 for (let s=0; s<=segments; s++) {
  for (let i=0; i<4; i++) addBeam(group, level(s,i), level(s,(i+1)%4), 0.11, material);
 }
 for (let s=0; s<segments; s++) {
  for (let i=0; i<4; i++) {
   addBeam(group, level(s,i), level(s+1,(i+1)%4), 0.09, material);
   addBeam(group, level(s,(i+1)%4), level(s+1,i), 0.09, material);
  }
 }
 const beaconMat = new THREE.MeshStandardMaterial({ color:0xff2222, emissive:0xff0000, emissiveIntensity:2 });
 const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.7,8,8), beaconMat);
 beacon.position.y = height + 0.8;
 group.add(beacon);
 return group;
}
```
Need `bc[i][0]` type number. fine.
Need `level` arrow function inside. fine.
Need `addBeam` with `dir.normalize()` after length. fine.
Need `mesh.quaternion.setFromUnitVectors(upVec, dir.normalize());` upVec is unit. good.
Need `mesh.scale.set(radius, len, radius);` unit cylinder height 1. good.
Need `beaconMat` created per lattice (4 times). fine.

Need `addBox`:
```
function addBox(parent: THREE.Object3D, w:number,h:number,d:number,x:number,y:number,z:number, material:THREE.Material): THREE.Mesh {
 const mesh = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), material);
 mesh.position.set(x,y,z);
 mesh.castShadow = true;
 mesh.receiveShadow = true;
 parent.add(mesh);
 return mesh;
}
```
Need pad. Good.

Need rocket. Good.

Need smoke. Good.

Need contrail. Good.

Need sky. Good.

Need stars. Good.

Need earth. Good.

Need physics. Good.

Need UI. Good.

Need composer. Could create after camera early. Let's place after camera:
```
const composer = new EffectComposer(renderer);
composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.9, 0.6, 0.82));
composer.addPass(new OutputPass());
```
Need `OutputPass` imported. Good.
Need onResize uses composer. Good.

Need renderer setAnimationLoop after all. Good.

Potential issue `EffectComposer` with `renderer` and `logarithmicDepthBuffer` maybe. fine.

Need maybe `renderer.info` no.

Let's think about strict noUnused? Not enabled by default. But if `bloomPass` not used, no. We don't declare. Good.
Need `hemi` maybe used? scene.add. fine.
Need `beach` variable? We call addGroundPlane without assignment. fine.
Need `earth` used. scene.add. fine.
Need `stars` used. update. fine.
Need `sky` used. update. fine.
Need `contrailPoints` used. update. fine.
Need `diamonds` used. update. fine.
Need `plumeLight` used. update. fine.
Need `smokePool` used. reset/update. fine.
Need `smokeCursor`, `smokeAccumulator` used. fine.
Need `elapsed` used. fine.
Need `firstFrame` used. fine.
Need `clock` used. fine.
Need `viewerSpeed` used. fine.
Need `trailTimes` used. fine.
Need `simAcc` used. state. fine.
Need `simHoriz` used. integrate. fine.
Need `simX` used. visual. fine.
Need `simPitch` used. visual. fine.
Need `simVert` used. state. fine.
Need `simAlt` used. fine.
Need `simTime` used. fine.
Need `massAt` used. fine.
Need `pitchAt` used. integrate. fine.
Need `thrustAt` used. integrate/visual. fine.
Need `currentSpeed` used. state/loop. fine.
Need `NOMINAL_THRUST` used. fine.
Need `BURN_TIME` used. fine.
Need `DRY_MASS` used. fine.
Need `M0` used. fine.
Need `G0` used. fine.
Need `EARTH_RADIUS` used. fine.
Need `TrailPoint` used. fine.
Need `SmokeParticle` used. fine.

Potential issue `THREE.MathUtils.smoothstep` with `u` maybe >1? We clamp? In updateSmoke u<1. In sky. fine.
Need `THREE.MathUtils.smoothstep(simAlt, 0, 80000)` if simAlt negative? no.
Need `fog.color.setRGB` with values maybe >1? no.
Need `fog.density` maybe negative? no.

Need maybe `scene.fog` is `FogExp2` but TypeScript `scene.fog` type `Fog | FogExp2 | null`. Cast. fine.

Need maybe `renderer.setAnimationLoop` callback uses `rocket` defined. yes.

Need first frame ready after composer.render. good.

Let's consider if `OutputPass` applies tone mapping and color space. With renderer.outputColorSpace SRGB and toneMapping ACES. OutputPass uses renderer.toneMapping. Good.

Need maybe `renderer.toneMappingExposure` with OutputPass. fine.

Need maybe `UnrealBloomPass` threshold 0.82. Plume colors. good.

Need maybe `MeshBasicMaterial` plume with additive and tone mapping? MeshBasicMaterial toneMapped true by default. Additive. Bloom. fine.

Need maybe `plumeLight` intensity 16000. With physically correct. Good.

Need maybe smoke sprites are affected by fog? SpriteMaterial fog default true. At high alt, smoke near pad far below, fog? At high alt, camera far, smoke tiny. fine.

Need maybe contrail line material fog true. At high alt, fog density low. fine.

Need maybe stars visible through sky? Sky depthWrite false. Stars render after sky. Earth later. Good. But sky renderOrder -1000, stars -900. Transparent objects? Sky ShaderMaterial transparent false, renderOrder -1000. Stars transparent true, renderOrder -900. Three sorts opaque first then transparent. Opaque sky renders first (renderOrder -1000). Stars transparent render later. Earth opaque renders in opaque pass with default renderOrder 0, after sky? Opaque sort by renderOrder then material. Sky renderOrder -1000 first. Earth renderOrder 0 after. Stars transparent after all opaque. Stars depthTest true, Earth depth buffer has Earth. Stars behind Earth fail. Good. Stars visible where no Earth. Sky depthWrite false, so stars pass. Good. But stars transparent render after Earth; depth test against Earth. Good. Great.
Need smoke transparent render after stars? renderOrder 5. Good.
Need contrail transparent renderOrder 2. Good.
Need plume transparent? MeshBasicMaterial transparent true, renderOrder default 0. It may render before contrail? Transparent sorted by distance. Plume near camera. Fine. Bloom. Good.
Need sky opaque with depthWrite false. It renders first. Good.

Potential issue sky sphere is opaque and depthTest true, depthWrite false. It renders first, writes color. Then Earth opaque renders over. Good. But sky sphere is BackSide, camera inside. It will render. Good.
Need stars transparent depthTest true. Good.

Need maybe `scene.background` black. Sky covers. If sky not cover due far? radius 9M, far 20M. good.

Need maybe `sky.position.copy(camera.position)` each frame. But sky is opaque and renderOrder -1000. Its position updated before render. good.
Need stars position copy camera. good.

Need maybe Earth sphere at high alt with camera far. good.

Need maybe local ground plane at high alt still visible. It is opaque, renderOrder 0. It may occlude Earth? It is above Earth. At high alt, local plane patch. Fine.

Need maybe camera near plane 0.1 and far 20M with logarithmic. good.

Need maybe `renderer.shadowMap` with huge scene. Directional shadow camera around pad. At high alt, rocket outside shadow camera, no shadow. fine.
Need sun target at origin. good.

Need maybe `sun.shadow.camera` update? DirectionalLight shadow camera is OrthographicCamera. Set left/right etc. Need `sun.shadow.camera.updateProjectionMatrix()`? Three updates? When setting properties, need updateProjectionMatrix maybe. The shadow camera is updated by renderer? I think you should call `sun.shadow.camera.updateProjectionMatrix()`. Add. Also `sun.shadow.mapSize.set`. fine.
Need `sun.shadow.bias`. fine.

Need maybe `sun.position.copy(sunDir).multiplyScalar(1200);` DirectionalLight position. target at 0. good.
Need sky sunDir same. good.

Need maybe `hemi` intensity. fine.

Need maybe `renderer.toneMappingExposure` 1.1. fine.

Need maybe `document.body.style.margin` after append. fine.

Let's write final code. Need ensure no comments? Comments okay. Single code block.

Double-check `makeRocketTexture` drawFlag function uses `ctx.arc` for stars. fine.
Need `ctx.font` with Arial. no external. fine.

Potential issue `ctx.ellipse` in ground texture with rotation random. fine.

Potential issue `Math.random()` in texture generation means non-deterministic. okay.

Potential issue `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` renderer defined before texture functions called. yes.

Potential issue `renderer` created before `document.body`? We append. fine.

Potential issue `composer` created before `renderer.setSize`? We set size. fine.

Potential issue `onResize` uses `composer` defined. yes.

Potential issue `rocket.state().speed` in animation before `rocket` defined? animation after. fine.

Potential issue `updateOverlay` uses rocket. defined. fine.

Potential issue `reset` uses `camera` and `cameraTarget` defined. yes.

Potential issue `reset` uses `smokePool` defined before physics. yes.

Potential issue `reset` uses `smokeAccumulator` defined before? We'll define `let smokeAccumulator = 0;` before reset. yes.

Potential issue `reset` uses `trail` and `trailTimes` defined before. yes.

Potential issue `currentSpeed` uses `viewerSpeed` defined before. yes.

Potential issue `rocket` object `paused: false` property. Render loop reads. good.

Potential issue `window.__rocket` assignment. good.

Potential issue `window.__scene` etc. good.

Potential issue `__ready` after first frame. good.

Let's maybe add a `renderer.domElement` style width/height? setSize sets. fine.

Need maybe `document.body.appendChild(renderer.domElement);` before overlay. good.

Need maybe overlay text uses `s.vel.toFixed(0)` if negative? fine.

Need maybe `state().speed` returns number. fine.

Need maybe `reset` clears viewer choice. yes.

Need maybe `reset` clears trail same array object. yes.

Need maybe `reset` clears trailTimes. yes.

Need maybe `reset` sets camera. yes.

Need maybe `reset` clears smoke. yes.

Need maybe `reset` does not reset paused. okay.

Need maybe `step` pushes trail even if dt<=0. yes.

Need maybe `step` with dt any uses substeps. yes.

Need maybe `integrate` uses mass at current simTime. yes.

Need maybe `simTime` increments after integration. yes.

Need maybe `pitch` at t=150 exactly 0.5. `u=(150-10)/140=1`, smoothstep=1. yes. At t>150 u=1. hold. never decreases. good.

Need maybe `state().pitch` after step. yes.

Need maybe `acc` net vertical acceleration. yes.

Need maybe `vel` vertical velocity. yes.

Need maybe `speed` playback. yes.

Need maybe `trail` points world. yes.

Need maybe `paused` render loop does not call step. yes.

Need maybe "render loop calls step(min(delta, 1/30) * speed)" We do `const dt = Math.min(clock.getDelta(), 1/30);` then `rocket.step(dt * speed);` yes.

Need maybe "After first frame rendered, set __ready true." yes.

Need maybe "No external assets" yes.

Let's consider if `OutputPass` import path and `UnrealBloomPass` require `three/addons/...` which may not resolve in tsc without moduleResolution? The prompt says addons from 'three/addons/...'. Assume. Good.

Potential TS issue: `THREE.SRGBColorSpace` may be `SRGBColorSpace` constant. yes.
Potential TS issue: `texture.colorSpace` property exists. yes.
Potential TS issue: `renderer.outputColorSpace` exists. yes.
Potential TS issue: `MeshStandardMaterial` `flatShading` property in params. yes.
Potential TS issue: `SpriteMaterial` `rotation` property. yes.
Potential TS issue: `PointsMaterial` `sizeAttenuation` property. yes.
Potential TS issue: `LineBasicMaterial` `depthWrite` property. yes.
Potential TS issue: `ShaderMaterial` `depthWrite` property. yes.
Potential TS issue: `SphereGeometry` etc. fine.
Potential TS issue: `THREE.MathUtils.smoothstep` maybe not in older? It is. fine.
Potential TS issue: `renderer.capabilities.getMaxAnisotropy()` exists. yes.
Potential TS issue: `composer.setPixelRatio` maybe. Let's verify from three types: EffectComposer has `setPixelRatio(pixelRatio: number): void;` yes.
Potential TS issue: `UnrealBloomPass` constructor resolution `Vector2`. yes.
Potential TS issue: `OutputPass` constructor. yes.
Potential TS issue: `renderer.setAnimationLoop` callback type `XRFrameRequestCallback | null`? It accepts `() => void`. fine.
Potential TS issue: `window.addEventListener('keydown', (event: KeyboardEvent) => ...)` fine.
Potential TS issue: `document.createElement('button')` returns HTMLButtonElement. fine.
Potential TS issue: `buttonContainer.style.cssText` fine.
Potential TS issue: `overlay.style.pointerEvents = 'none';` fine.
Potential TS issue: `buttonContainer.style.pointerEvents = 'auto';` fine.
Potential TS issue: `document.body.appendChild(buttonContainer);` fine.
Potential TS issue: `window.innerWidth` etc. fine.

Let's maybe avoid `as THREE.FogExp2` if scene.fog possibly null. We set. fine.

Need maybe `scene.fog` color setRGB values. fine.

Potential issue `fog.color.setRGB` expects linear? fine.

Potential issue `earthMat.fog = false;` MeshStandardMaterial has fog property. yes.

Potential issue `starMat.opacity` with transparent true. yes.

Potential issue `stars.visible` toggled. yes.

Potential issue `skyMat.uniforms.uAltitude.value` type any. fine.

Potential issue `plumeGroup.visible` and `innerPlume.scale` etc. fine.

Potential issue `diamonds` array of Mesh. `d.scale.setScalar(ds)` exists. yes.
Potential issue `d.rotation.y = elapsed * 2 + i;` fine.

Potential issue `plumeLight.intensity` maybe 0. fine.

Potential issue `smokeAccumulator` while guard. fine.

Potential issue `updateSmoke` uses `p.sprite.position.addScaledVector(p.vel, dt);` Sprite position is Vector3. fine.

Potential issue `p.material.rotation` property exists on SpriteMaterial. yes.

Potential issue `p.sprite.scale.set(s,s,1)` Sprite scale z ignored. fine.

Potential issue `contrailPoints` shares geometry with line. Both use same drawRange. good.

Potential issue `trailGeo.setDrawRange(0, count)` for Points count vertices. good.

Potential issue `contrailLine.visible = count > 1;` If count=1, points visible. good.

Potential issue `trailPositions` update only count. If count less than previous, drawRange. good.

Potential issue `trailAttr.needsUpdate` every frame. fine.

Potential issue `MAX_TRAIL` 60000. If trail length > max, start. good.

Potential issue `trailTimes` length same. yes.

Potential issue `updateContrail` uses `simTime` declared later? Function defined after physics? We'll define contrail before physics? Wait updateContrail function uses `simTime`, `trail`, `trailTimes`. If we define updateContrail before physics variables, TS may complain used before declaration? Function body references `simTime` declared later with let. TS may error "Block-scoped variable 'simTime' used before its declaration" even inside function? I think TS does not error for function declarations referencing later variables? It might. To be safe, define physics variables before contrail update function? But trail is needed for contrail geometry? We can define physics variables early before contrail. Let's reorder: Define physics constants/variables/functions before contrail? But reset uses smokePool. We can define physics variables (simTime etc) early, but reset function later after smoke. `updateContrail` can be defined after physics variables. We can create contrail geometry after smoke, but updateContrail function after physics. Or define `let simTime=0` etc before contrail. Let's structure:
- After rocket/plume, define smoke.
- Define contrail geometry (doesn't need simTime).
- Define sky/stars/earth.
- Define physics constants/variables/functions (including reset) after smoke.
- Define updateContrail function after physics variables (or before rocket object).
- Define rocket object.
This avoids use before declaration. But contrail geometry created before physics variables, fine. `updateContrail` defined after physics. Good.
Need `updateContrail` uses `trail` defined in physics. good.
Need `reset` uses smokePool defined. good.
Need `rocket` object after updateContrail. good.
Need animation after. good.
So order:
1 renderer/scene/camera/composer/lights/textures/materials/world/pad/tower/rocket/plume
2 smoke
3 contrail geometry (no update function yet)
4 sky/stars/earth
5 physics constants/variables/functions (massAt, pitchAt, thrustAt, currentSpeed, integrate, step, reset)
6 updateContrail function
7 rocket object/expose
8 UI
9 resize
10 animation
Need `updateContrail` uses `simTime`, trail. defined. good.
Need `reset` uses `camera`, `cameraTarget`, `smokePool`, `smokeAccumulator`, `trail`, `trailTimes`, `viewerSpeed`. All defined before reset? viewerSpeed in physics before reset. smokeAccumulator defined in smoke before. camera before. good.
Need `step` uses trail. good.
Need `rocket` object uses reset/step/state/trail. good.
Need `updateContrail` uses `contrailLine`, `contrailPoints`, `trailGeo`, `trailAttr`, `trailPositions`, `MAX_TRAIL`. defined. good.
Need animation uses updateContrail. good.

Need `smokeAccumulator` defined before reset. yes.
Need `smokeCursor` defined. yes.

Need `currentSpeed` uses simTime and viewerSpeed. defined before. good.

Need `reset` uses `smokePool` and `smokeAccumulator`. good.

Need `updateContrail` function after physics. good.

Need `rocket` object after updateContrail. good.

Need `updateOverlay` after rocket. good.

Need `onResize` after composer. composer early. good.

Need `composer` early after camera. good.

Potential issue `composer` uses scene/camera before world built. fine.

Need `renderer.setAnimationLoop` after all. good.

Let's ensure `smokePool` creation before physics reset. yes.

Need `trail` defined in physics after contrail geometry. But contrail geometry doesn't use trail. updateContrail later. good.

Need `MAX_TRAIL` defined before contrail geometry. yes.

Need `trailPositions` etc. good.

Need `updateContrail` uses `trail` defined. good.

Need `rocket` object `trail` property. good.

Need `window.__rocket` after. good.

Need `reset` clears smoke. good.

Need `reset` clears trail. good.

Need `reset` clears viewerSpeed. good.

Need `reset` camera. good.

Need `reset` smokeAccumulator. good.

Need `reset` maybe `smokeCursor=0`? Could. Add. `smokeCursor = 0;` defined. good.

Need `reset` maybe `firstFrame` no. fine.

Need `reset` maybe `elapsed` no.

Need `reset` maybe `plume` update next frame. fine.

Need `reset` maybe `contrail` update next frame. fine.

Need `reset` maybe `cameraTarget`. good.

Need `reset` maybe `camera.lookAt`. good.

Need `reset` maybe `rocketGroup` position? Next frame. fine.

Need `reset` maybe `paused` no.

Need `reset` maybe `viewerSpeed` null. yes.

Need `state().speed` after reset 1. yes.

Need `currentSpeed` after t>=10 and viewer null 10. yes.

Need buttons set viewerSpeed. yes.

Need key 1,2,3. yes.

Need overlay show speed. yes.

Need maybe buttons active style not. fine.

Need maybe pause not exposed UI. no.

Need maybe `window.__rocket.paused` can be set. yes.

Need maybe `window.__rocket.trail` same array. yes.

Need maybe `window.__rocket.reset()` keeps same trail array. yes.

Need maybe `window.__rocket.step(1)` pushes one point. yes.

Need maybe `window.__rocket.state().speed` returns current. yes.

Need maybe `window.__rocket.state().acc` net vertical. yes.

Need maybe `window.__rocket.state().vel` vertical. yes.

Need maybe `window.__rocket.state().alt` meters. yes.

Need maybe `window.__rocket.state().t` seconds. yes.

Need maybe `window.__rocket.state().pitch` rad. yes.

Need maybe `window.__rocket.state().speed` playback. yes.

Potential issue `state()` returns `speed` but also `vel`; no conflict. good.

Need maybe `trail` points y = alt + 0.2. good.

Need maybe `rocket cannot go below pad`: integrate clamps. good.

Need maybe if `simAlt` negative due numerical, clamp. good.

Need maybe if `simVert` negative on pad, set 0. good.

Need maybe horizontal acceleration after pitch. yes.

Need maybe gravity g(h). yes.

Need maybe thrust zero after burn. yes.

Need maybe mass linear. yes.

Need maybe pitch never decreases. yes.

Need maybe thrust limited. yes.

Need maybe `T = 1.3*m0*g0` nominal. yes.

Need maybe `3*m*g0` throttle. yes.

Need maybe burn 200s. yes.

Need maybe dry mass 220000. yes.

Need maybe m0 550000. yes.

Need maybe R 6371000. yes.

Need maybe g0 9.81. yes.

Good.

Let's think about visual camera and rocket scale. Rocket 70m. Camera at 95m distance, 55° FOV. At t=0, rocket height 70, distance 95, angular height ~40°, fits. Good. Tower 85m at x=-16,z=14, distance ~100, visible. Lightning masts 120m at 70,70, distance ~100, may be tall. Good. Pad 80m. Ocean behind. Good.
At chase, camera offset (-55,22,75) distance 95. Rocket 70m tall, angular height ~40°, fits. Good. At high alt, Earth below. Camera looks at rocket center. Earth may be lower. Good.
Need maybe camera target at rocket center. At high alt, camera y=alt+22, target y=alt+35, looking slightly up. Earth below not in view? The camera looks at rocket center, which is above camera by 13m over 95m distance, pitch up 8°. The Earth below may be out of view (bottom of frame). FOV 55°, bottom ray -19° from horizontal, Earth at 100km altitude is far below, angle to horizon ~ -? At 100km, horizon dip ~10°. Bottom ray -19°, so Earth visible in lower part. Good. At 100km, horizon dip ~10°, so lower part shows Earth. Good.
At ground, camera looks up at rocket, sky. good.

Need maybe camera at alt<90 fixed but rocket x moves. At t=8, x maybe? Horizontal acceleration starts at 10, so x=0 until 10. At alt 90 around 8s, x=0. Good. Chase starts before pitch. fine.

Need maybe speed auto 10 at t=10. At t=10, alt ~160. Chase. good.

Need maybe smoke at t<10 real time. Then speed 10, smoke evolves fast. good.

Need maybe contrail at high speed. good.

Need maybe stars at 70km. At t maybe 150? good.

Need maybe sky fade at 55-100km. good.

Need maybe Earth curve. good.

Potential issue `scene.fog` at high alt density 0.000005, color dark. Local ground at 40km maybe visible. fine.

Need maybe `sun` shadow camera far 3000. Light position 1200 from origin. Shadow camera near 1 far 3000. Rocket at alt 100m within. At high alt outside. fine.
Need maybe `sun.shadow.camera.left=-140` etc. Pad 80, tower 120. good.
Need maybe `sun.shadow.mapSize` 2048. good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap`. good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping`. good.

Need maybe `renderer.toneMappingExposure = 1.05`. good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace`. good.

Need maybe `composer` with OutputPass. good.

Need maybe `UnrealBloomPass` threshold. good.

Need maybe `bloom` on flame. good.

Need maybe `plumeLight` flicker. good.

Need maybe `mach diamonds`. good.

Need maybe smoke. good.

Need maybe contrail. good.

Let's write final code now. Ensure no extra text. Use ```ts.

Double-check syntax around `makeEarthTexture` template literal with nested `${}` inside rgba. fine.

Potential issue `ctx.fillStyle = \`rgba(${40+...},${g},${b},0.25)\`;` fine.

Potential issue `ctx.ellipse` with `Math.random()*Math.PI` rotation. fine.

Potential issue `const bc = [ [-base/2, -base/2], ... ];` inferred number[][]. fine.
Potential issue `const level = (s:number, i:number): THREE.Vector3 => { ... }` fine.
Potential issue `addBeam(group, level(0,i), level(segments,i), 0.18, material);` fine.
Potential issue `for (let s=0; s<=segments; s++)` horizontal at top. fine.
Potential issue `for (let s=0; s<segments; s++)` diagonals. fine.

Potential issue `createLattice` beacon material created each call. fine.

Potential issue `addBox` with `THREE.Material` but BoxGeometry. fine.

Potential issue `const tower = createLattice(...); tower.position.set...` fine.

Potential issue `addBeam(scene, ...)` scene is Scene. fine.

Potential issue `const mastPositions: Array<[number, number]> = ...` or `[number, number][]`. Use `const mastPositions: [number, number][] = ...`. fine.

Potential issue `for (const [mx, mz] of mastPositions)` destructuring. fine.

Potential issue `const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.8,8,8), beaconMat);` beaconMat shared. fine.

Potential issue `rocketGroup.traverse` before plume. yes.

Potential issue `const fairingProfile = [ new THREE.Vector2(1.85,0), ... ];` fine.

Potential issue `new THREE.LatheGeometry(fairingProfile, 32)` fine.

Potential issue `const nozzleGeo` shared. fine.

Potential issue `const nozzleMat` side DoubleSide. fine.

Potential issue `for (let i=0; i<9; i++)` center at i=8 angle 0 radius 0. good.

Potential issue `const angle = i === 8 ? 0 : (i / 8) * Math.PI * 2;` for i=0..7. good.

Potential issue `const radius = i === 8 ? 0 : 0.95;`. good.

Potential issue `nozzle.position.set(Math.cos(angle)*radius, 0.7, Math.sin(angle)*radius);` good.

Potential issue `plumeGroup` added after traverse. good.

Potential issue `innerPlume` geometry height 1, position set in animation. At first frame before animation? animation sets. good.

Potential issue `diamonds` initial visible true? We add, but animation sets. At first frame burning. fine. If not burning, animation hides. good.

Potential issue `plumeLight` initial intensity 0. good.

Potential issue `smokePool` sprite material opacity 0. good.

Potential issue `smokePool` sprite visible false. good.

Potential issue `spawnSmoke` sets visible true. good.

Potential issue `updateSmoke` deactivates. good.

Potential issue `smokeAccumulator` spawn. good.

Potential issue `contrailGeo` drawRange 0. good.

Potential issue `contrailLine` and points visible default true but drawRange 0. update sets. good.

Potential issue `sky` sphere radius 9M. good.

Potential issue `starPositions` y = Math.random() (0..1). r = sqrt(1-y^2). good. x,z. good.

Potential issue `starGeo` no bounding sphere? BufferGeometry computes? Points frustumCulled false. fine.

Potential issue `earth` sphere. good.

Potential issue physics `const trail: TrailPoint[] = [];` after contrail geometry. updateContrail later. good.

Potential issue `reset` uses `smokeCursor` defined in smoke section. yes.

Potential issue `reset` uses `smokeAccumulator` defined. yes.

Potential issue `reset` uses `viewerSpeed` defined. yes.

Potential issue `reset` uses `trailTimes` defined. yes.

Potential issue `reset` uses `camera` and `cameraTarget`. yes.

Potential issue `reset` uses `smokePool`. yes.

Potential issue `step` uses `trailTimes`. yes.

Potential issue `state` returns `speed: currentSpeed()`. yes.

Potential issue `rocket` object `paused: false`. yes.

Potential issue `window as any`. yes.

Potential issue UI `overlay.textContent` update. yes.

Potential issue `buttonContainer` appended. yes.

Potential issue `window.addEventListener('keydown', ...)` uses `event.key`. yes.

Potential issue `onResize` uses composer. yes.

Potential issue `renderer.setAnimationLoop` uses `rocket.state().speed`. yes.

Potential issue `const m = massAt(simTime);` inside if and later `const m = massAt(simTime);` outside? Need avoid duplicate in same function scope. We'll structure with block:
```
if (!rocket.paused) {
  rocket.step(dt * speed);
  const simDt = dt * speed;
  const mNow = massAt(simTime);
  const thrustNow = thrustAt(simTime, mNow);
  if (thrustNow > 0 && simAlt < 300) { ... }
  updateSmoke(simDt);
}
...
const m = massAt(simTime);
const thrust = thrustAt(simTime, m);
```
Different names. good.

Potential issue `const speed = rocket.state().speed;` before step. good.

Potential issue `elapsed += dt;` real. good.

Potential issue `plume` uses `elapsed` for flicker. good.

Potential issue `camera` update uses `speed` from before step. fine.

Potential issue `sky.position.copy(camera.position);` after camera update. good.

Potential issue `stars.position.copy(camera.position);` after camera update. good.

Potential issue `updateContrail()` after simTime. good.

Potential issue `updateOverlay()` after. good.

Potential issue `composer.render()`. good.

Potential issue firstFrame. good.

Let's write final.