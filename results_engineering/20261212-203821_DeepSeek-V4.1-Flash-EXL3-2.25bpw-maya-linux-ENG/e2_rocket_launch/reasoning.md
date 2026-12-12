We need produce one TS file, strict compile, importing three and addons. Need implement scene complex but manageable. Let's plan carefully.

Key requirements:

- Renderer, camera, scene, resize, animation loop, expose.
- Rocket physics object __rocket with reset, step, state, trail array, paused.
- constants, mass, thrust, burn, gravity, pitch gravity turn reaching 0.5 rad at 150, never decreases, pitch 0 at liftoff, starts after 10s.
- integration substeps <= 0.02.
- playback speed default 1 t<10 then 10, viewer speed keys 1/2/3 buttons x1 x10 x30; reset clears choice. state().speed returns current value.
- render loop step(min(delta,1/30)*speed) when not paused.
- flight minutes. Physics step can advance huge dt (e.g. 30*speed*? render delta ~ 16ms → 0.16 * 10 = 1.6 s per frame); simulate substeps.
- Need rocket positions and orientation; camera chase once clears tower.

Visuals:
- Use Sky addon? Import { Sky } from 'three/addons/objects/Sky.js'; It handles scattering but color changes with altitude? We can adjust turbidity/rayleigh/mie and sun, maybe fade to black via custom sky dome overlay? Requirement sky blue to black at 100 km, stars above 70. We can use sky addon, plus starfield Points, plus haze. The Sky addon's sky at ground. To get black at altitude, maybe add a black sphere with opacity based on altitude? Or adjust Sky uniforms? Simpler: create own gradient sky shader skydome with shader driven by camera altitude? Requirement atmospheric scattering e.g. Sky addon or own shader. Could use Sky addon and overlay star points; but Sky addon may look blue always. We can modify Sky's material uniforms? Could set turbidity etc, but not black. Add a back sphere with black transparent that fades in with altitude, but would obscure stars if drawn over. Use stars as Points after black sphere maybe; render order. Better own sky shader with atmospheric gradient driven by altitude and sun scattering? But requirement says e.g. Sky addon or own shader. We can implement own shader sky with height uniform: mix blue/horizon pale/black with altitude and sun glow. Also stars.

- Aerial perspective fog: use FogExp2 or Fog with distance, color pale haze. But at altitude fog? Use fog color based on altitude? Could update fog color/density as altitude changes. Ground setting distant ocean, roads, buildings. Use simple meshes.

- Pad concrete, flame trench, lattice tower and masts. Lattice tower can be built with cylinders/boxes. Need performant.

- Rocket white body, interstage/darker band, engine section with nozzles, nose fairing, markings canvas texture. Physically based materials.

- Flame/plume: many particles? Use InstancedMesh/Points sprites with additive material and canvas texture? No external assets, procedural canvas allowed. Need bloom. Use ShaderMaterial for plume maybe cone with additive blending plus particles; Mach diamonds can be bright blobs.

- Smoke clouds: many soft particles/sprites. Use Points with a procedural canvas radial texture, or InstancedMesh planes billboard? Points simple and soft. Need clouds rolling sideways from trench and rising. Simulate particles with velocity, size, opacity, life. Need soft volumetric. Use Points with custom shader? For particles per point size, texture. Could use THREE.Points with PointsMaterial map and alphaTest? Procedural canvas radial gradient texture. PointsMaterial supports sizeAttenuation true, transparent true, depthWrite false. Individual opacity not possible with PointsMaterial unless vertex colors alpha? PointsMaterial doesn't support per-vertex alpha with vertexColors? It multiplies color but no alpha. Could use custom ShaderMaterial for smoke points with per-particle size, alpha, color. Use attributes. Do that. Need texture? We can procedurally create canvas texture and use it in shader. But TS strict and shader compile. Points shader with uniform texture, attributes aSize, aAlpha. Additive/normal blending? Smoke should be normal alpha, depthWrite false. Use texture radial soft.
- Or use Sprite? Many sprites, each own material could be expensive. Points custom.

- Flickering light from plume: PointLight whose intensity flickers and color. It lights pad and rocket.

- Contrails: trail points visible white contrail, drawn from trail points. Trail one per step() call. The rocket physics stores trail points. Need render trail. Use BufferGeometry line maybe with vertex colors/opacity. Trail points accumulated up to many calls (each frame step called once). Could be thousands. Use Line with positions and color. Maybe update from __rocket.trail each frame; build positions and draw with LineBasicMaterial opacity 0.35; but contrail should be visible. At altitude maybe line. Could use trail as a line with fading. Need include one per step call. Fine.

- Camera: low camera near pad looking up at liftoff; once rocket clears tower viewer travels with it within about 100 m, chase plane. Smooth camera motion. Need camera altitude maybe offset. Use interpolation. Low camera initially at e.g. (30,8,40) looking at rocket. Once rocket alt > tower height (~80m?), start chase. Chase target based on rocket position and velocity direction: camera behind and slightly side at distance 60m, look at rocket. Need account orientation. Rocket coordinate: world x? Set launch location near origin. Choose rocket position: x=0, z=0, y=alt. Horizontal displacement from pitch; track hx, hz. Rocket orientation tilts. The physics state includes alt, vel (vertical? maybe vertical component), pitch, speed. Need internal horizontal position. The trail points x,y,z world points of rocket.

Need define physics carefully.

Physics model:
Constants g0=9.81, R=6371000, m0=550000, dry=220000. Burn=200s. T = 1.3*m0*g0 = ~7.016e6 N. limited to 3*m*g0. At liftoff, T = 1.3 m0 g0; 3*m*g0 = 3.3 m0 g0, so no throttle until mass drops? Actually 1.3 m0 g0 / (3 m g0) <1 always when m <= m0? Tcap 3mg0 > T; no cap. So thrust constant until burn. mass linear m0 to dry over burn; after burn thrust zero. Gravity g(h)=g0*(R/(R+h))^2.

Pitch: angle of thrust from vertical. Pitch 0 at liftoff; after 10s starts to grow gravity turn reaching about 0.5 at 150s and never decreases. Define pitch(t)=0 for t<=10; for t>10, 0.5 * smoothstep? Need reach about 0.5 at 150. Could use pitch = 0.5 * clamp((t-10)/140, 0,1)^? Maybe exact "reaching about 0.5 rad at 150 s" use pitch = 0.5 * (1 - exp(-(t-10)/50?))? At 150 => 1-exp(-2.8)=0.939*0.5=0.469. Good. But never decreases. Or piecewise: pitch = 0.5 * smoothstep((t-10)/(150-10))? At 150 exactly 0.5. Smoothstep derivative 0 at start maybe gravity turn starts gradually. Use smoothstep. After 150 clamp 0.5? "reaching about 0.5 rad at 150 s, and it never decreases." Could continue growing slowly? Maybe gravity turn increases to ~0.7? But spec says about 0.5 at 150; never decreases. Could hold 0.5 after 150. Simpler: pitch = 0.5 * smoothstep(0,1,clamp((t-10)/140,0,1)). Never decreases, reaches 0.5. Good. At t<10 0. At 150 0.5.

Equations: thrust components: vertical acceleration = T*cos(pitch)/m - g(h); horizontal = T*sin(pitch)/m. There is horizontal velocity. We need integrate horizontal position so rocket tilts. Need rocket world position and orientation. Horizontal direction choose +z or +x. Let's choose horizontal direction +z (pitch tilting toward z). rocket world position x=0, y=alt, z=horizontal distance. Orientation: rocket body aligned with thrust direction? In a gravity turn, thrust vector pitched from vertical, rocket axis aligns with thrust. So quaternion rotation around x-axis? We look from low camera maybe +z. If pitch from vertical toward +z, rocket tilts around X axis negative? Need consistent. A vector from vertical (0,1,0) rotated by pitch about x-axis to (0, cos p, sin p)? Rotation around +x: (0,1,0) -> (0, cos p, sin p)? Three Euler x positive rotates Y toward Z? Rotation matrix around x: y' = y cos - z sin; z' = y sin + z cos. For vector y=1,z=0 => z'=sin p, yes. So quaternion setFromEuler(Euler(pitch,0,0)). Position along +z.

Velocity: vy, vz. alt, horizontal position z. Integrate acceleration components. Vertical acceleration net = thrust cos/m - g(h). Horizontal acc = thrust sin/m. The state().acc is net vertical acceleration. Use dt substeps.

Initial conditions: alt=0, vy=0, vz=0, x=0,z=0. "cannot go below pad." If alt<0 clamp 0 and vy maybe. But rocket stays on pad before liftoff? At t=0 thrust > weight? T = 1.3 m0 g0, so net acceleration 0.3g upward immediately; liftoff from t=0. Requirement pitch 0 at liftoff. Fine.

Mass during burn: m = m0 + (dry-m0)*(t/burn) for t<=200. After 200 dry. Burn "mass falls linearly from m0 to dry during burn." Use t relative. But throttle T limited to 3*m*g0 and zero after burn. Since T constant 1.3m0g0 until burn, zero after. At t near burn, T (7e6) vs dry weight 220000*9.81=2.158e6; thrust-to-weight >3? 3*m*g = 6.47e6; T 7.016e6 > cap. So after some time throttle cap lowers thrust to 3*mg. Need implement T = min(1.3*m0*g0, 3*m*g0) while t<burn, else 0. At m when 3mg0 < 7.016e6: m < 550000/3 = 183333, but dry is 220000 > 183333, so never reaches cap? Wait 3*m*g0 with m=220000 => 6.47e6 < 7.016e6, yes cap at end when m<238,? Compute T/(3g0)=7.016e6/(29.43)=238,? 7.016e6/29.43 = 238,385 kg. So final mass 220k gives cap. Good. So thrust reduces slightly near end.

Mass linear: m = 550k at t=0, 220k at 200. m at 150 = 385k. 3mg = 11.3e6 > T. cap only last ~? m<238k at t > (550-238)/(330)*200 = 189s. Fine.

After burn, thrust zero, gravity only; rocket eventually falls. But flight lasts minutes maybe coast upward and arc. Need state for long times. Could simulate. The rocket will decelerate after burn and maybe altitude max around hundreds km? Let's estimate. Burn 200s, accelerating, reaching maybe ~200 km? T/m ~ 7e6/550k=12.7 m/s2 minus g ~ 9.8 => 2.9 initially; later T/m ~ 31 m/s2 minus 9.6; vertical component lowers with pitch; horizontal acceleration increases. Final vertical speed perhaps 2-4 km/s. After burn, coast upward to altitude maybe > 200 km. Good for space. Horizontal speed large; maybe ~2 km/s. Flight minutes to 100 km. Need sky black above 100 km.

We need rocket orientation based on pitch, but if after burn thrust zero, pitch still holds 0.5 and rocket no thrust; could still orient? Maybe keep orientation based on pitch and velocity? For visual, align with velocity direction? But spec defines pitch as angle of thrust; after burn no thrust. Could keep last pitch. Use pitch(t) function (never decreases) even after burn. Fine.

Need step(dt) any dt, substeps <=0.02. If dt huge (e.g. playback speed 30 and delta 1/30 => 1s, substeps 50). If paused? step API advances regardless? paused property only render loop skip. reset resets t=0, alt 0, velocities 0, trail emptied same array object, viewer speed choice cleared. "reset(): time 0, rocket on pad, trail emptied (keep same array object)". Need preserve trail array object. Use trail.length=0.

Trail one per step() call: after integration, push current world point {x, y, z}. Do not push on reset. Each step call push once even dt=0? Maybe yes? "one per step() call" means push. Fine.

Speed: state().speed returns current value. Speed default logic: is 1 for liftoff (t<10) and then 10, unless viewer chose speed. Need reset clears viewer choice. Store userSpeed: number|null. effectiveSpeed: if userSpeed != null return userSpeed; else t < 10 ? 1 : 10. At exactly t=10? "for liftoff (t<10)" then 10 after. Good. Keys 1,2,3 set x1, x10, x30. Buttons three. Need implement overlay and buttons. UI overlay small. No HTML besides canvas? We can create DOM elements via JS. We append canvas to body; overlay can be DOM. "page has no other HTML" means create overlay via JS. Fine.

Need expose __rocket, __scene, __camera, __renderer, __ready.

Need use renderer.setAnimationLoop. Need render first frame then __ready true. Use firstFrame flag.

Need shadows from sun with directional light. PCFSoftShadows. Large scene scale 1 unit = 1m; shadow camera around pad. At altitude huge, directional light still. Shadows on pad only. At altitude no shadows. Use shadow camera large enough for 200m; rocket 70m. Set sun light position. Renderer physically correct? In newer Three r? We need avoid deprecations? Use renderer.outputColorSpace = THREE.SRGBColorSpace; toneMapping = ACESFilmicToneMapping; toneMappingExposure = 1.1; shadowMap.enabled.

Addons imports: OrbitControls? Not needed. Sky? Could import Sky from 'three/addons/objects/Sky.js'; but maybe own shader; still can import UnrealBloomPass from postprocessing. Need EffectComposer, RenderPass, UnrealBloomPass. Use `import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'; import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'; import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';`. Need perhaps OutputPass? Use composer.render with renderer tone mapping? UnrealBloomPass may need output pass for colors. Could import OutputPass from 'three/addons/postprocessing/OutputPass.js'. But not necessary? With WebGLRenderer toneMapping and composer, bloom works. But output pass recommended. Use OutputPass to apply tone mapping/colorspace. However RenderPass renders to target; if renderer tone mapping is applied? In EffectComposer, RenderPass renders scene with renderer toneMapping? Actually renderer tone mapping applied in each pass? It may apply. Simpler use composer with RenderPass and UnrealBloomPass and OutputPass. Import OutputPass.

Potential strict TS issues with addon types. The three package types available? If user compiles, likely @types? Actually three includes types? Yes three package has types. Addons also. Need avoid missing types? Common. `import * as THREE from 'three';` addon paths. tsc strict compile. Need type annotations. Avoid implicit any. Use `const` etc. Some DOM types. `window as any`.

Need implement functions with types. Strict: noImplicitAny? strict includes. Need annotate all function parameters, class fields.

Need avoid using methods that don't exist or type mismatches.

Let's design file structure.

Imports:
```
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```
Maybe Sky? We'll do own sky. No need.

Constants and helper random? Use Math.random.

Procedural textures:
- createConcreteTexture(): canvas 512x512, base gray, noise, cracks? Use CanvasTexture, wrap repeat. Need tsc: canvas getContext may return CanvasRenderingContext2D|null. Strict: handle null.
- ground texture: green/brown scrub noise.
- smoke texture: radial gradient.
- rocket marking texture: canvas 1024x512? Flag and lettering on body cylinder. Need map on body cylinder. Cylinder UV wraps. We can create canvas texture with white bg and draw small US flag? No external assets. Draw flag rectangles/stars. Lettering "FALCON 9" / "SPACEX". But need body white and markings. Use map on body material. Body cylinder radius 1.85, height 55? Rocket 70m: nose ~10, body ~55, engine section ~5. Diameter 3.7 radius 1.85. Need detailed.

Rocket mesh group:
- Group rocket = new THREE.Group(); position y? We'll place group at y=alt; orientation quaternion; local origin at base? If body extends from y=0 to 70, easiest create meshes centered at their local positions, group origin at bottom (nozzle base). Use rocketGroup.position.set(hx, alt, hz), quaternion tilt. local bottom y=0.
- Body: cylinder radius 1.85, height 55, position y = 5 (engine bottom 4? )? Let's define:
  - engine section: cylinder radius 1.85 h=6 position y=3 (from 0 to6), dark gray.
  - body: cylinder radius 1.85 h=48 position y=30? engine top y=6; body y 6..54 => center 30. Interstage darker band at y=54..60? Actually Falcon 9 interstage is upper stage section from ~? For visual, white body with visible interstage and darker band. Let body from y=6 to 56 height 50 center 31. Interstage at 56..60 (4m) darker. Upper stage? Nose fairing from 60..70.
  - nose fairing: cone radius 1.85 height 8, position y=64 (base 60, tip 68? or 70). Could use cylinder tapered? ConeGeometry radius 1.85 height 8, center y=64; top 68. But rocket total 70. Add nose tip? Maybe nose from 60 to 70 height 10, base radius 1.85, cone center 65. Total 70.
  - engine section with nozzles: 9? Falcon 9 has 9 engines. Model 5 nozzles? Use 9 small cones at bottom: positions in circle radius 1.1, y=0, each cone height 1.2. Add center nozzle. Could create 8 around + 1 center. Use ConeGeometry? Bell nozzle shape: cylinder? Use CylinderGeometry open? Simpler truncated cone: CylinderGeometry(0.25,0.5,1.2,12,1,true) maybe. Need orientation downward? Local y from 0 down? Rocket group base at y=0, nozzles below? Engine section bottom at y=0; nozzle extends below to -1.2? But rocket cannot go below pad. Set rocket origin at pad top y=0? If nozzle extends below, visual intersects pad. Could set rocket group bottom at pad top, nozzles from y=0 to y=-1.2 hidden? Better set rocket base at y=2 above pad? But altitude 0 means group position at pad top, then nozzles at y=-1.2 below pad. Could define rocket local base y=1.2 (nozzles bottom at 0) and body starts y=1.2? We'll position group y=alt+padHeight? Let physics alt relative to pad. Set rocket group position y = alt + padTop? The pad top at y=0.2? Simpler pad top y=0, rocket group position y=alt; local nozzle bottoms at y=0, engine section from 0..6. Build nozzle cones from y=0.3..1.4? Rocket bottom at y=0. That's okay; nozzles at bottom maybe y=0..0.8. Engine section from 0.8 to 6. Body etc. Rocket total 70. Let's define local y=0 bottom. Nozzles cones height 1.2 centered y=0.6 (bottom 0). Engine section cylinder h=4.8 center y=3.6 (from 1.2 to6). Body h=50 center y=31 (from 6 to56). Interstage h=4 center y=58 (from56 to60). Upper stage/nose cone h=10 center y=65 (from60 to70). Total 70.

- Materials: white PBR roughness .35 metalness 0.05; dark gray for engine; black bands; interstage darker. Map for body with markings. Cylinder texture UV: map canvas wrapped around. Need flag and lettering. Create canvas 1024x512 with white background, draw small flag at maybe x=400,y=220, text "SPACEX" vertically? For cylinder map, horizontal axis wraps. Need repeat perhaps 1. Body material with map. Because texture has white background, markings. Good.

- Nose cone material white.

- maybe grid fins? Add small boxes.

Tower: lattice launch tower next to rocket. Need lattice structure. Build with cylinders at positions. Use group and repeated. Could build using InstancedMesh? Simpler helper `addLattice(group, x,z,width,height,depth,levels)`. Need tower at e.g. x=-8,z=0? Rocket at origin. Tower height 80m. Lattice: four corner vertical beams, horizontal beams each 5m, diagonal braces. Many meshes. Could create using InstancedMesh for performance? For simplicity create individual cylinders in group, maybe 200 meshes; fine. But building at scale. Use `THREE.CylinderGeometry(0.15,0.15,1,6)` reused? Reusing geometry and material. Mesh positions/rotation. Need helper createBeam(start,end). Use cylinder geometry aligned along Y then quaternion from direction. Maybe use THREE.LineSegments? Lattice could be lines, but shadows? Use cylinders. We'll implement function `beamBetween(start: THREE.Vector3, end: THREE.Vector3, group: THREE.Group, mat: THREE.Material): void`. Create cylinder geometry length 1 with radius maybe 0.18? Wait geometry length 1 along y, scale y to length. Use shared `beamGeo = new THREE.CylinderGeometry(0.12,0.12,1,6)`? Need create per beam? Shared geometry. Mesh.scale.y = length; position midpoint; quaternion setFromUnitVectors(up, dir). But scaling a unit cylinder along y. Good.

Tower group positions at x=-10,z=0? Rocket x=0. Need camera low near pad looking up. Tower near rocket maybe x=-8. Flame trench below pad.

Pad: concrete pad maybe 40x40 at y=0 (box height 0.5? top at y=0? Set pad top y=0, box center y=-0.5 height 1). Rocket bottom at 0. Ground plane y=-0.5? Need flat land. Let's define ground surface y=-1 or 0? The pad top at y=0. Ground at y=-1? Maybe pad concrete slab top y=0, ground y=-1? But rocket launches from pad at y=0. The physics alt is above pad, so alt=0 on pad. We can set rocket position y=alt (pad top y=0). Ground plane at y=-1.2. Pad slab from y=-1.2 to 0. Good. Surrounding terrain plane at y=-1.2. Launch pad box 50x50 top y=0. Flame trench: cut? Visual trench using dark recessed box or channels. Create two rectangular dark openings on sides of pad. Use box below with emissive? Maybe a trench under rocket: dark rectangular box at y=-0.8 along x? Not cut, but can create dark plane on pad top with two long channels either side. Add trench walls. It's fine.

Flame trench: central pad top with two long dark channels on either side of rocket (x +/-? ). For Falcon 9, flame trench under pad. Create trench mesh: dark rectangular prism recessed, plus concrete lips. Could just create dark planes at y=0.02 on pad extending x ±? We'll place two dark strips along z direction at x=±8? Actually rocket at origin; flame exits sideways along x? For visual smoke rolling sideways. Use trench opening along x direction on both sides of pad: two dark rectangular boxes from x=-30 to -5 and x=5 to 30, z width 8, at y=-0.1. Smoke particles spawn from trench exits at x±25. The rocket plume goes down and smoke comes out. Good.

Need terrain: large plane 5000x5000 at y=-1.2 with ground texture repeated. Ocean: Atlantic on horizon behind pad. We need flat coast. Maybe terrain plane includes ocean? Place ocean plane on one side z negative? Cape Canaveral: ocean east. Let's set ocean at z > 200? Hmm camera near pad. Need see ocean on horizon behind pad. If camera at low near pad looking up, horizon in background. Use large ocean plane at x? Choose ocean to the east (+x) maybe. But camera chase. Need visually distinguishable. Use ocean plane 10000x10000 at y=-1.4 positioned x=3000? Overlap? Could make land plane 12000x12000 at y=-1.2 and ocean plane also at y=-1.1 on one side (z=4000?) with transparency? Better use land mesh extending to coastline; ocean plane placed behind (north/east) and land plane smaller 3000x3000. Since scale, distant. Let's define coast along x=3000? Pad at origin, ocean at x > 2500. Land plane 6000x10000? Hmm.

Simpler: create land plane 12000x12000 at y=-1.2 with green texture. Create ocean plane 20000x20000 at y=-3? But ocean would be below land; if land covers ocean, not visible. Could place ocean at y=-1.25 and land at y=-1.2 with land plane size 6000x3000 ending at x=2500. Need coordinates. Let's set coastline along z direction at x=2000 (east). Land plane extends x=-4000..2000, z=-4000..4000. Ocean plane extends x=2000..12000, z=-6000..6000 at y=-1.3. The horizon view from pad toward east shows ocean. But camera near pad looking up at rocket; ocean horizon maybe behind if looking east. Rocket tilts toward +z, camera chase maybe along +z, not ocean. We can orient ocean behind launch pad toward +z? Let's choose ocean on +z side (south/east?) The chase camera behind rocket looking along +z would see ocean ahead; good. Land plane from z=-800 to z=800? Hmm pad at z=0, ocean beyond z=1500. Then horizon behind rocket in +z direction. Rocket pitch toward +z, so it flies over ocean. Good.

Set land plane size 4000 x 3000 centered at z=-500? extents z -2000..1500? Ocean from z=1500 onward. Pad at origin z=0. Land extends to z=600? Need horizon. Let's use land plane 12000x3000 centered z=-3000? Actually if ocean at z>2000, land plane extents z=-10000..2000. Plane 12000x12000 at z=-4000? Simpler: land plane 12000x12000 centered at (0,-1.2,-6000) extends z=-12000..0, ocean plane centered z=6000 extends z=0..12000. Pad at z=0 right at coastline, with ocean immediately south. Need land around pad, so pad at z=-500 maybe. Let's set launch pad at origin but coastline z=500. Land plane size 12000x12000 centered at z=-5500 extends -11500..500; ocean plane 20000 centered z=10500 extends 500..20500. Pad at origin, land extends south to z=500, ocean beyond. Camera low maybe look north? Rocket pitch toward +z (ocean), so good. Roads/buildings around.

Could create land plane 12000x12000 at y=-1.2, position z=-5500. Ocean plane 30000x30000 at y=-1.35 position z=10500. Add shoreline strip. Fine.

Ground texture: procedural canvas with green/brown noise. Use MeshStandardMaterial map, repeat 100. Set roughness 1. Need large plane with texture repeat. UV repeat; plane geometry default uv 0..1; texture.repeat.set(80,80) and wrap repeat. The plane huge; texture repeats. Good.

Roads: dark strips/boxes at y=-1.0. Buildings: low boxes around, pale roofs. Maybe some roads from pad to buildings.

Distant coastline/ocean: Ocean material MeshStandardMaterial with blue, roughness 0.2, metalness 0.1? Maybe MeshPhysical. Add subtle wave texture? Could use canvas ocean texture with noise; repeat. Simple.

Sky: own shader dome. Need stars. Need atmosphere scattering. Could implement a large sphere with BackSide shader that computes gradient depending on direction and altitude. It should be driven by rocket altitude. Use uniforms `uAltitude`, `uSunDir`. Vertex shader passes normalized world direction. Fragment:
- base ground horizon: mix horizonColor and zenithColor based on direction.y. For altitude, `spaceFactor = smoothstep(70000,100000,alt)` maybe black above 100 km. At 0, horizon pale blue, zenith blue. At altitude, sky darkens. Need stars above 70 km. Stars separate Points with opacity based on altitude. For atmosphere, include sun glow using dot(dir, sunDir) and Rayleigh-ish blue. Could use colors.
```
vec3 skyColor = mix(horizonColor, zenithColor, smoothstep(0.0,1.0,max(dir.y,0.0)));
float space = smoothstep(65000.0,100000.0,uAltitude);
vec3 spaceColor = vec3(0.0);
skyColor = mix(skyColor, spaceColor, space); // black
...
```
Need at sea level sun/haze. Add sun scattering:
```
float sun = max(dot(normalize(vWorldDir), uSunDir),0.0);
vec3 sunGlow = vec3(1.0,0.75,0.45)*pow(sun,8.0)*...
```
At altitude, sun glow maybe. Should not be too bright. Add horizon pale haze. Need stars visible. Star Points: generate 2000 stars on sphere radius maybe 5000 around camera? Since camera moves huge (100km), a sky dome centered at camera and stars need follow camera. Set skyDome position = camera.position. Stars group position = camera.position. Use a sphere radius 10000 around camera. For stars at altitude, position them on sphere radius 8000. But camera moves; update. Star material PointsMaterial with sizeAttenuation false? Use size maybe 1.5, transparent opacity. PointsMaterial can be white, additive. Need adjust opacity = smoothstep(70k,100k,alt) * maybe 0.0 at ground. "Stars must appear above about 70 km and clearly visible above 100 km." Set opacity = smoothstep(70000,100000,alt); maybe star brightness 1. At altitude >100km, opacity 1. Need also color. Stars should not be obscured by black sky. Render order? Sky dome BackSide depthWrite false, renderOrder -10. Stars renderOrder -9. If sky black opaque? Sky material transparent false with side BackSide, depthWrite false. Stars added later? With depthTest true, if sky drawn after? Set sky renderOrder=-10, stars=-9. Points depthWrite false. They will draw. But if sky is opaque black and stars after, stars visible. Good.

Sky dome radius ~ 8000, camera inside. But at altitude 100km, camera at 100km, dome centered at camera. Good. Fog? At altitude fog should not obscure stars. We can disable fog for sky/stars materials. Fog affects objects only with fog:true. Sky ShaderMaterial fog false. Stars material fog false.

Need aerial perspective: Three FogExp2 with color pale blue, density e.g. 0.00004. But at altitude 100km, fog would make everything blue unless we update fog density/color. Could use FogExp2 density based on altitude, maybe 0.00008 at ground, decrease to 0 at >30km, color pale. Scene.fog = new THREE.FogExp2(0xaecbe0, 0.00006). Update per frame: if alt low density high; at >50km density 0. Need camera near rocket; local objects unaffected? At altitude, no ground. We can set fog density = 0.00008 * exp(-alt/15000) or something. Need not fog sky. At ground, horizon pale. Use FogExp2. The ocean etc use fog.

Need camera behavior:
- Start camera at (38, 12, -70?) looking at rocket mid. Low near pad looking up. Need rocket at origin y=0..70. Set camera position (35, 12, -55); look at (0,35,0). Field of view 55.
- "once the rocket clears the tower the viewer travels with it". Tower height 80. Rocket altitude > tower height maybe 85. Switch to chase. Use smooth transition with `chaseStart` time when alt > 85. Camera target computed each frame:
  - rocket position p = (hx, alt, hz)
  - rocket orientation quaternion or pitch.
  - chase desired position= p + offset. Need within 100 m of rocket. Offset maybe behind and side: vector relative to rocket local. Compute rocket axis or velocity direction. If rocket tilted, get direction of thrust/rocket axis: dir = quaternion * up. Desired camera = p - dir * 55 + side * 25 + maybe up 10. That's ~60m. Look at p + dir*10? Actually chase plane close. Use camera position p - dir*60 + right*22 + up? But p is bottom of rocket; look at center p + dir*35 (mid body). Need near rocket within 100 m. distance from rocket center ~ sqrt(60^2+22^2+...) ~64. Good.
  - But if rocket horizontal direction +z, rocket tilts; camera behind along -dir. At high altitude, view of coast below and Earth curve. Camera near rocket sees the rocket and plume. Need maybe camera offset rotates with rocket. Smooth lerp. `camera.position.lerp(desired, 1 - exp(-dt*?))`. Need camera near rocket, smooth.
  - Before chase, look at rocket center p + (0,35,0) perhaps. Need camera near pad; rocket rises, lookAt. Transition: use blend factor based on alt above 80. Could simply switch desired when alt > 85. Smooth camera movement via lerp. LookAt target also lerp? Could use camera.lookAt(currentLookTarget) where currentLookTarget is a Vector3 smoothed. Implement `cameraPos` and `cameraLook` state vectors; update desired and lerp. Start camera pos and look vector. For low camera until chase condition. Then desired chase. Smooth.
  - At launch, camera low near pad looking up at liftoff. Rocket initially rises within view. Once clears tower at alt 80, chase. Good.
- Need camera far/near, aspect. camera near 0.1 far 200000? At altitude, distant ground can require large far; but sky dome radius 8000, ocean. Set far 200000. near 0.05. Large ratio okay? Could cause z-fighting, but fine.
- Need update sky/stars position to camera. Stars sphere radius maybe 10000; camera far 200000. For stars, Points geometry set positions on sphere around origin; update group position = camera.position. They remain centered. The sky dome radius 9000 maybe can be within camera far. At camera altitude 100km, sky dome centered on camera. Fine.
- Need Earth curve visible at altitude. The terrain plane is flat huge; at altitude looking down, will appear as flat plane; "curve of the Earth" requirement. We can add a large curved Earth shell? Could add a sphere representing Earth? At 1 unit = 1m, Earth radius 6.371e6. Creating a sphere radius R centered at y=-R? Huge far but possible. The local terrain plane would be separate. To show Earth curve near rocket at high altitude, create a sphere with radius R (6,371,000 m) centered at (0,-R,0), surface near y=0. Use low-poly SphereGeometry radius R, widthSegments maybe 64, heightSegments 32, with material green/blue? But it covers entire lower hemisphere and could occlude local terrain? It's at y=0 near origin. Local terrain at y=-1.2 would be just below Earth surface? Not good. Could make Earth sphere radius R - 1.2? Then surface at y ≈ 0? The pad at origin y=0; Earth surface at y=0 maybe. Local ground plane at y=-1.2 below. The Earth sphere might show at altitude. But a sphere radius 6.37 million with segments 64; camera near origin on surface. The surface at y=0; local terrain plane y=-1.2 slightly below, hidden? At ground, sphere might appear as huge surface all around and occlude terrain? Since sphere at y=0, our pad top y=0, terrain at -1.2, sphere surface above terrain; would hide terrain. We can offset sphere surface to y=-1.3: center y = -R -1.3. Then local terrain at -1.2 slightly above. At high altitude, Earth sphere shows curvature, but local terrain overlays only near pad. Use sphere radius R, center (0, -R-1.3, 0). Surface near origin y=-1.3. The local ground at y=-1.2 is 0.1 above; okay. It could intersect. At high altitude, sphere appears as curved ground; but green texture? Use material with blue/green procedural? Could use MeshStandardMaterial color dark green, roughness. But the ocean plane at y=-1.35 is flat; Earth sphere also at -1.3 maybe. At altitude, ocean plane 30km wide ends and Earth sphere extends; not perfect. Could use sphere just for curvature and color: maybe ocean blue with land patches? But procedural texture on sphere huge. Could create a sphere with a canvas texture with green land and blue ocean? Sphere UV wraps equirectangular; but we only see local area. The texture can be simple noise. But pad at origin; not aligned. Maybe not necessary. But requirement "view of the coast, the curve of the Earth and then space." We should implement Earth curvature sphere at high altitude. Use a sphere with radius R and material with vertex colors? Could create `Earth` mesh radius R, center y=-R-1.3, with a canvas texture showing green/brown land and blue ocean patch. But texturing a 6.3e6 sphere with 1024 canvas. At low altitude, sphere surface near origin; it might conflict with local land/ocean planes. We can hide Earth sphere until altitude > some threshold (e.g., 30 km) and fade in? At 30km, local planes still visible but Earth sphere can be visible behind. At ground, hide. At alt > 20km, show Earth curved. The local planes at y ~ -1 may still be visible until high; with fog. Could set Earth sphere visible when alt > 5000. But requirement coast seen from near rocket all the way up. At 20km, local coast/ocean plane 30km wide could be visible. At higher, Earth sphere.

Need not overcomplicate; but include Earth sphere.

- Stars: use Points with generated positions on sphere radius e.g. 50000? But sky dome radius 9000; stars inside? If stars at radius 9000 and camera far 200000, fine. Star positions on sphere centered at camera. To avoid star size attenuation issues, PointsMaterial sizeAttenuation false and size 1.2 (pixels). Need opacity uniform. PointsMaterial transparent true, depthWrite false, fog false, blending Additive. Set `starPoints.material.opacity`. But with PointsMaterial and vertex colors? Fine. However if sky dome drawn with depthWrite false and stars after, stars visible. At ground opacity 0.

- Need bloom for flame. Use composer with RenderPass, UnrealBloomPass, OutputPass. Need set bloom strength maybe 0.9, radius 0.5, threshold 0.8. At ground plume bright. But bloom applies to whole scene; sun bright? Fine.
- Since renderer setAnimationLoop, composer render each frame. Need call composer.render(delta?). `EffectComposer.render(delta?: number)`. Call composer.render(deltaTime). Good.

- Need flame plume: Use group attached to rocket bottom. Need build plume as cone with additive shader + particles. Could use meshes:
  - core cone: `ConeGeometry`? Flame extends downward from nozzle, but rocket moves up, plume extends downward relative to rocket. Add a cone with vertex colors? Use MeshBasicMaterial color 0xfff2b0, transparent opacity, blending Additive, depthWrite false. Cone geometry radius maybe 1.8, height 10. Position at bottom relative to rocket? Cone's apex? Flame from nozzle downward: use ConeGeometry(radius, height) oriented along -y? Standard cone apex at +y, base at -y? ConeGeometry(radius, height): apex at +height/2, base at -height/2. If we want plume extending downward from nozzle at y=0, cone apex at y=0, base at y=-height. Rotate? Put cone center at y=-height/2, apex y=0. So local mesh position y=-height/2. But when rocket at pad, plume below pad; okay hide some. Could use `CylinderGeometry` tapered to make plume. Add inner bright core. Need flicker intensity via material opacity and light.
  - Mach diamonds: add small white glowing spheres/cones along plume axis below nozzle. Use additive MeshBasicMaterial. Positions at y=-2,-5,-8 etc with radius decreasing. Scale based on throttle.
  - Plume size should grow longer/wider as air thins (altitude). Update scale y and x based on altitude: at ground scale (1,1,1); at 100km, length maybe 3x, width 2x. Need flicker. Thrust on/off after burn? Plume should hide after burn. If t<200 and thrust>0, visible. After burn maybe no plume; but ascent to space. "plume grows longer and wider as air thins." During burn until 200s. At 200s, turn off. Could also have faint residual? Hide.
  - Flame orientation: rocket group tilted with pitch; plume attached to rocket so follows. But if rocket tilts, plume points along rocket local -y? Actually exhaust opposite thrust, down along rocket axis. Fine.
  - Flicker light at nozzles: `PointLight` local? If attached to rocket group, it moves with rocket. Use light in scene? PointLight within rocket group at y=-1 maybe. Intensity flickers. At high altitude, light still. Need light pad and rocket. At ground, point light near nozzle, distance 200. Set decay 2. At high altitude no pad but lights rocket. Could update intensity based on throttle and random flicker.
  - Smoke particles spawn near pad at trench exits and under rocket during early ascent. Need many soft particles. Simulate particles at world coordinates. Each with position, velocity, age, life, size, alpha, color. Use Points with attributes. When reset, clear particles. Spawn rate based on time and thrust/alt? At liftoff heavy smoke for first 20s; also during ascent? Steam clouds only at pad. Use max 600 particles. Each frame spawn some if t<... and thrust. Smoke rises and drifts after leaving pad. We need smoke roll sideways out of trench along ground then rise. Set initial position at x±? Let's define trench exits at x=±? Maybe flame trench along x? Use trench exits at x=-22 and x=22, z=0, y=0.5. Spawn: position at trench exit; velocity horizontal outward ± (12 m/s), slight up 2, z random; life 15-30s; size grows; alpha fades; velocity gains upward and drag. Points shader with texture. Need clouds visible near pad. At high altitude, smoke remains below. Camera chase leaves them behind. Good.
  - Could also spawn smoke under rocket as it lifts for first 8s. Use center.

- Contrails: trail line. Need line from trail points. Trail world points of rocket (rocket bottom? maybe center). One per step. Draw LineBasicMaterial white opacity .3, depthWrite false, fog maybe false? At altitude visible. The trail should stay in sky and drift slowly. We can build line geometry with positions from trail; and to make drift, apply a small horizontal drift to older points? But requirement "trail stays in the sky and drifts slowly." We can keep physics trail points fixed, but render contrail points with drift based on age and altitude? Since trail array contains world points of rocket, should draw from trail points; can visually offset older points by wind drift. Build positions from trail plus drift = time since? But not required. Could use trail array as is. Maybe add drift via line positions: for each point index, drift x by `(t - pointTime)*0.5`? But trail array doesn't store time; can approximate index. We can store internal trailTimes array? Requirement trail array of {x,y,z} world points, one per step. Could have separate internal `trailAges`. Then render line with drift. But ensure not mutate trail? We can compute in render. Need line array length manageable. If step called each frame at speed 10 => one per frame, flight minutes -> thousands points. At 60fps 200s real? Actually flight to 100km maybe ~? Burn 200s, sim speed 10 => 20s real. Total maybe 300s sim => 30s real, 1800 points. Fine. At x30 maybe 600 points. Trail line okay. But if user steps huge dt, one point per call; fine. Need preserve same array object on reset.

- Physics step details: Need substep max 0.02. dt can be negative? Probably not. Handle dt<=0 maybe push trail? step(dt) advances time by dt seconds; if dt negative? ignore? We'll clamp >=0. Use while remaining >0: h = min(0.02, remaining). At each substep update acceleration based on current t and alt. Use semi-implicit Euler: compute acceleration, update velocities, positions, then time += h. Or update time first for mass? Use current t. Fine.
  - `thrustMag = t < burn ? Math.min(1.3*m0*g0, 3*m*g0) : 0;`
  - `m = massAt(t)`.
  - pitch = pitchAt(t).
  - g = g0*(R/(R+alt))^2.
  - accV = thrust*cos(pitch)/m - g; accH = thrust*sin(pitch)/m.
  - vy += accV*h; vz += accH*h; alt += vy*h; hz += vz*h.
  - clamp alt >=0. If alt <0: alt=0; if vy<0 vy=0. Could also horizontal? No.
  - At t=0 initial vy=0, thrust > weight, so alt increment positive.
  - Net vertical acceleration state: compute at current t/alt/mass/pitch, maybe after step. State().acc = thrust*cos(pitch)/m - g. If after burn negative. Good.
  - `state().vel`: What is vel? Could be vertical velocity? Spec state { t, alt, vel, acc, pitch, speed }. Ambiguous. likely vel vertical velocity. We can return vertical velocity `vy` (m/s). Speed returns magnitude sqrt(vy^2+vz^2)?? It says state().speed returns current value (playback speed). The state has vel and speed; speed is playback speed. So vel maybe vertical velocity. We'll return `vel: vy`, `speed: currentSpeed`. Could also include horizontal velocity? Not in interface. Good.
  - trail points: should rocket world point. Use position x=0? `x: 0`, `y: alt`, `z: hz`. If rocket tilts toward +z, horizontal position is hz. Good.
  - Push after integration. For each step() call one point. Even if paused? render loop doesn't call step. API step does. Fine.
  - trailTimes push t.
  - reset clear trail and trailTimes.

- `__rocket.paused`: boolean initially false. Render loop reads.
- Overlay: create div with styles. Mission data (T+ time, altitude km, velocity), speed. Buttons three. Keys `1`, `2`, `3` set speeds. Keys maybe also p for pause? Not required. Add pause toggle? Could add space? Not required. We'll maybe add button? Only three buttons. Keep.
- Buttons: three buttons. On click set userSpeed 1/10/30. Need `updateSpeedChoice`.
- Speed display. state().speed returns viewer choice or default. Buttons clicked set. Could reflect active.
- "reset() clears the viewer's choice." Implement button click sets userSpeedChoice. Reset sets null.
- Overlay update each frame: T+ t.toFixed(1), altitude (alt/1000).toFixed(1) km, velocity `Math.sqrt(vy^2+vz^2)`? Mission data velocity maybe magnitude. Show `vel` vertical? Usually velocity. Use speed magnitude. Need state has speed as playback, so use internal vy/vz or maybe state().vel vertical. Could display `Math.hypot(state.vel, horizontal)`? But not accessible. Use our physics object state? We can implement a method returning only specified. For display use `Math.sqrt(vy^2 + vz^2)` via internal? We can call state().vel and maybe vertical only. Requirement velocity. Could compute `speedMag = Math.hypot(vy, vz)` internally and expose maybe state has `speed` reserved. Use `vel` as vector? But spec says state(): { t, alt (m), vel (m/s), acc..., pitch, speed }. Vel likely magnitude of velocity? But `speed` is playback speed. Hmm "Show the speed and the mission data (T+ time, altitude in km, velocity)". Speed playback; mission velocity is rocket velocity. So `vel` likely rocket vertical velocity? Could be scalar velocity. Let's define `vel` as vertical velocity (m/s), and display total velocity computed internally. Maybe add extra `vx`? Spec exact fields, extra okay? Could include `vz` and `vx`? It says state() returns { ... }. Extra fields may be tolerated. But to comply maybe only exact. We can compute display velocity `Math.sqrt(vy^2+vz^2)` if we have access internal. We can have `rocketSim` object with private variables. Simpler define a class `RocketSim` with public fields and state method. Use it for display. Or closure with functions and a `getInternals` for rendering. Easier use class.

Need TypeScript strict. Let's define interfaces.

```
interface TrailPoint { x:number; y:number; z:number; }
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; }
class RocketSim {
  readonly trail: TrailPoint[] = [];
  paused = false;
  private t = 0;
  private alt = 0;
  private vy = 0;
  private vz = 0;
  private hz = 0;
  private userSpeed: number | null = null;
  ...
  reset(): void {...}
  step(dt:number): void {...}
  state(): RocketState {...}
  get hVel(): number ... // methods
  get speedMag(): number ...
  get altInternal(): number ... maybe.
  get position(): ...
}
```
Need `trailTimes`. Expose `trail` as readonly? Spec `trail: array`. Public.

`state().speed`: effectiveSpeed().
`reset` clears viewer choice. userSpeed null.
`step(dt)`: if dt <=0? push trail? We can do if dt <=0 return? "advances simulated time by dt seconds". If dt=0 push? not critical. But one per step call maybe. We can push after loop even if dt 0. If dt negative, no advance. Use `if (!Number.isFinite(dt) || dt <= 0) { this.pushTrail(); return; }` Could push. But not needed.

Need pause? paused property. Render loop checks. step doesn't check paused.

Substep max 0.02. Use while remaining > 1e-9. h = min(0.02, remaining). remaining -= h. To avoid infinite due float. Good.

Physics pitch function:
```
private pitchAt(time: number): number {
  if (time <= 10) return 0;
  const u = Math.min(1, (time - 10) / 140);
  const s = u*u*(3 - 2*u); // smoothstep
  return 0.5 * s;
}
```
At t=150, u=1, 0.5. After 150 constant. Never decreases. Good. At t=10 u=0. derivative 0.

Mass:
```
private massAt(time:number):number {
  if (time <= burnTime) return m0 + (dry-m0)*(time/burnTime);
  return dryMass;
}
```
At t=0 m0. At 200 dry. After.

Thrust:
```
const t = this.t + h/2? maybe use current. 
const m = massAt(this.t);
const thrust = this.t < burnTime ? Math.min(1.3*m0*g0, 3*m*g0) : 0;
```
At t=200 no thrust. Fine.
Use cos/sin.

Gravity at alt.

Horizontal acceleration: `thrust * sin(pitch) / m`. No gravity horizontal. Good.

Update velocities and positions. At alt<0 clamp. Need maybe if alt=0 and vy<0 set 0; if alt hits 0, set vy=0 and perhaps `this.t` continue? Rocket on pad at t=0 due thrust. No issue.

Could also enforce pitch never decreases: function does.

Trail push:
```
this.trail.push({x:0, y:this.alt, z:this.hz});
this.trailTimes.push(this.t);
```
Need if reset `this.trail.length = 0; this.trailTimes.length=0`.

Speed effective:
```
private effectiveSpeed(): number {
  return this.userSpeed !== null ? this.userSpeed : (this.t < 10 ? 1 : 10);
}
```
`setSpeedChoice(speed:number|null)`.
Keys and buttons call `rocket.setSpeedChoice(speed)`.

Need render loop:
```
let prev = performance.now();
renderer.setAnimationLoop(() => {
  const now = performance.now();
  let delta = (now - prev)/1000; prev = now;
  delta = Math.min(delta, 1/30); // cap
  if (!rocketSim.paused) {
    const speed = rocketSim.state().speed;
    rocketSim.step(delta * speed);
  }
  updateVisuals(delta);
  composer.render(delta);
  if (!ready) { (window as any).__ready = true; ready = true; }
});
```
But setAnimationLoop callback gets time/ frame? signature `(time: number) => void`. We can use delta from performance or time. Use time. In setAnimationLoop callback, time is DOMHighResTimeStamp. Delta = (time - lastTime)/1000. First time maybe 0; use performance now? Simpler `renderer.setAnimationLoop((time: number) => { ... })`. Initial `lastTime = performance.now()`. At first callback, time maybe. Could use `time`. Need cap delta. After first frame render set __ready. Actually "After the first frame is rendered" so after composer.render call set. Good.

Need ensure initial frame with physics step? step delta maybe 0. Use.

Need updateVisuals every frame:
- get s = rocket.state().
- update rocketGroup position and quaternion.
- rocketGroup.position.set(0, s.alt, hz). Need hz from sim. Expose `horizontalPosition` getter.
- quaternion: setFromEuler(new Euler(s.pitch, 0, 0)). But if rocket base at y=0, position y=alt. At pad alt=0. Good.
- Rocket orientation tilt about x. The rocket bottom and plume attached. At high pitch, rocket tilts toward +z.
- Trail: build positions. `trail` array, but line geometry maybe update each frame. Use `trailLine` BufferGeometry with max points? Since trail grows, can reallocate. Simpler each frame create new Float32Array from trail. But thousands points, okay. Use `BufferAttribute`; can update dynamic? If count changes, set geometry.setAttribute new position attribute. Use `trailGeo.setFromPoints(points)`. `THREE.Line` with LineBasicMaterial. `trailLine.geometry.setFromPoints`? BufferGeometry has setFromPoints. If call each frame, creates new attribute. Fine. For drift, compute points array with offset. Need maybe cap trail render to last N points? Use all, up to maybe 5000. Fine.
- If trail has <2 points, line invisible. Could use Points? Line.
- Contrails white; set opacity based on alt? At altitude maybe 0.35. Use `lineMat.opacity = 0.35`; color. At ground maybe no trail. After liftoff, line.
- For drift, use `const age = s.t - tTimes[i]`; drift = age * 0.15 m/s? Actually wind 5 m/s? At altitude contrail drifts. But if age 100s, drift 15m. Fine. Use x and z drift: `x = p.x + age * 0.1` maybe. But trail points at x=0; drift horizontal +x? The rocket moves +z. Use drift z = p.z + age*0.2; x = age*0.1? This may distort line. Requirement trail stays and drifts. Good. Need trailTimes array accessible. Expose `trailAges`? Or use `trail` points and index: approximate age = (i/trail.length) * t? Not great. Add `trailTimes` public? Spec only trail. Can have extra. Use `rocketSim.trailTimes` public readonly. Fine.

- Smoke particle update: Use a `SmokeSystem` class or functions. Need create Points with attributes and update each frame. Let's design.

Smoke system:
- Max particles = 800. Arrays: positions Float32Array(max*3), sizes Float32Array(max), alphas Float32Array(max), colors? We can use vertex color per particle. Points shader:
```
uniform sampler2D uMap; uniform float uScale; uniform vec3 uColor? 
attribute float aSize; attribute float aAlpha; attribute vec3 aColor;
varying float vAlpha; varying vec3 vColor;
void main() {
  vec4 mv = modelViewMatrix * vec4(position,1.0);
  gl_PointSize = aSize * (300.0 / -mv.z); // sizes in world units? Need perspective. Since size attributes in world units, gl_PointSize = aSize * uPixelRatio * (300.0 / -mv.z)? In Three PointsMaterial size attenuation formula uses size * (scale / -mv.z). The uniform maybe viewport? Use `gl_PointSize = aSize * uScale / -mv.z`. If size in world meters (e.g., 10), at distance 100m, point size = 10*300/100 =30 pixels. Good. Need uScale based on renderer drawing buffer height? Could set uScale = window.innerHeight * 0.5? Actually perspective: gl_PointSize = size * (projectionMatrix[1][1] * viewportHeight / -mv.z)? Standard. We can use `aSize * uPixelScale / -mv.z`, uPixelScale = renderer.domElement.height * projectionMatrix[1][1] / 2? Maybe. Simpler use `gl_PointSize = aSize * (600.0 / -mv.z)` and cap. Need not exact. Use uniform `uPixelRatio` and `uHeight`? We'll compute `uScale = window.innerHeight * 1.2`. For a particle size 15m at distance 100m, point size = 15*1000/100=150 px (huge). Need soft cloud. We can set size in meters and uScale = window.innerHeight * 0.5 / tan(fov/2) maybe. Formula: pointSizePixels = sizeWorld * projectionScale / distance. projectionScale = viewportHeight / (2*tan(fov/2)). For fov 55, tan=0.52, height 1080 => 1038. So size 10m at distance 100m => 104px. Good. Use uProjScale = renderer.domElement.height/(2*tan(fov/2)). Update on resize. Shader: `gl_PointSize = aSize * uProjScale / max(-mv.z, 1.0);` clamp maybe. Fine.
- Fragment: sample texture with gl_PointCoord. Texture radial gradient white transparent. Multiply color and alpha. Use normal blending. 
```
vec4 tex = texture2D(uMap, gl_PointCoord);
gl_FragColor = vec4(vColor, vAlpha * tex.a);
```
Need premultiplied? Use texture alpha radial. Canvas texture: draw radial gradient from rgba(255,255,255,0.9) center to transparent edges. Use transparent false? Set CanvasTexture.
- Smoke particles positions/attributes. We need allocate max 800; initial all alpha 0. Update buffers and set needsUpdate. Use only active? Could use `geometry.setDrawRange(0, activeCount)`? If particles are not contiguous? We can maintain active array and write attributes in order each frame. Simpler maintain JS array of particle objects, each frame loop over active, write into arrays starting index 0, set drawRange(0, count), update attributes. This means particles positions change order but okay. Spawn push to array. Remove expired by splice. Max limit.
- Particle object:
```
interface SmokeParticle { x,y,z,vx,vy,vz,age,life,size,startSize,grow,alpha }
```
- Update: age += delta; if age>=life remove. velocity: expand horizontally/roll, buoyancy: vy += (buoyancy) * dt; drag: vx *= exp(-drag*dt). But smoke should roll sideways then rise. At spawn, vx outward 18 m/s, vy 2, vz random. Over time vy increases 1.5 m/s², horizontal drag 0.4. size grows to 20-60m. alpha = initial * (1-age/life) with smooth. Color from pale gray to white, maybe use color attribute. Use base color `0.85,0.9,1.0` and warm near flame? For steam clouds, white/gray. Use per-particle color maybe `new THREE.Color(0.8,0.85,0.9)`.
- Spawn rules: if s.t < 30 and thrust active, accumulate spawn budget = delta * rate. Need not call step if paused? If paused no step but smoke should maybe settle? If paused maybe freeze visuals? "when true, render loop does not call step" but we can still update smoke? Maybe pause all motion? Could update smoke with delta; but mission paused. Fine. Could freeze? Not specified. We'll continue smoke simulation? But if paused, should maybe not step physics but visual smoke can drift. Fine.
- Spawn from trench exits: x=-28 or +28? Actually if trench along x, exits at x ±? Place pad at origin. Let trench channels along x at z = ±? Hmm flame trench should vent sideways. Let's set pad size 60x60; trench under rocket along z? Smoke exits on x sides. Spawn positions x=±28, z random -8..8, y=0.5. Velocity outward ±(18+random), up (2+random), z random. As rocket rises, also maybe center smoke from pad under rocket for first 10s with upward velocity. But initial blast mostly trench.
- Spawn rate: based on thrust / Tmax and time. Maybe 120 particles/s early? Max 800. At x10 playback speed, step time advances 10x; render delta 0.016 -> sim dt 0.16; spawn per sim time. We use s.t difference each frame to spawn. Rate 80/s * dtSim, capped. For 20s sim, 1600 spawn, too many. Max 800. Use rate 30/s. At 20s -> 600. Good. Use accumulator. But if sim speed high, can spawn large. We'll cap spawn per update maybe 10. Fine.
- Update each frame with delta real or sim? Smoke should evolve in real time but tied to sim speed? If sim speed 10, smoke clouds should billow faster? Physically, smoke evolves in simulated seconds. But visual playback speed x10 means smoke should evolve 10x faster too. Use simDelta = delta*speed when unpaused. However if paused, no. Use `visualDt = paused ? delta : delta * speed`. But if speed default 10 after t>10, smoke moves faster. At liftoff speed 1. Good. Use same step dt for smoke update; or if paused use 0. But smoke can drift. Let's update with `simDt = paused ? 0 : delta*speed` and also maybe use real delta for camera smoothing? Need camera smoothing based on real frame delta. Smoke uses simDt. Flame flicker real delta. Good.

- The render loop calls step(min(delta,1/30)*speed). Use that exact. Compute `frameDt = Math.min(delta, 1/30); simDt = frameDt * speed; if !paused step(simDt)`. For smoke update use simDt if not paused else 0. If paused, smoke frozen. Fine.

- Camera smoothing uses delta (real). Need chase transition. Use after physics.

- Sky update: use s.alt. Sky dome position camera. star opacity. Earth sphere visible maybe alt>5000. Need use camera altitude? The sky should be driven from rocket altitude. Use s.alt. Camera is near rocket, so okay.
- Fog update: density = base * exp(-alt/20000)? At 100km zero. `scene.fog = FogExp2` and set density. `const fogDensity = 0.000055 * Math.exp(-s.alt / 12000) + 0.0000015`? At ground 0.000056; at 100km ~0.0000015 (near zero). Fog color pale blue. Fog color could transition to black? At altitude, fog color black? If density near zero no. Keep pale. `fog.color.setRGB(...)` maybe. At high, not matter.
- Need `scene.background`? Sky dome covers. Set background black.
- Stars: create position on sphere radius 9000. Need fixed sphere around camera. Use `starGeometry` with random directions. For each star, choose random point on sphere using spherical coordinates. Use 2500 stars. PointsMaterial size 1.2, sizeAttenuation false, transparent, opacity 0, color white, blending Additive, depthWrite false, fog false. Need `starPoints.position.copy(camera.position)` each frame. Since points geometry positions are sphere around origin. Good.
- Sky dome shader: Need vertex shader and fragment. Use SphereGeometry(9000, 32, 16); material Side.BackSide, depthWrite false, fog false, toneMapped false maybe. Shader:
```
const skyVert = `
varying vec3 vDir;
void main() {
  vec4 worldPos = modelMatrix * vec4(position,1.0);
  vDir = normalize(worldPos.xyz - cameraPosition);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
}
`;
```
Since dome centered at camera, worldPos - cameraPosition equals local direction. Good.
Fragment:
```
uniform float uAltitude;
uniform vec3 uSunDir;
varying vec3 vDir;
void main() {
  vec3 dir = normalize(vDir);
  float h = clamp(dir.y, -1.0, 1.0);
  vec3 zenith = vec3(0.08,0.28,0.62);
  vec3 horizon = vec3(0.72,0.82,0.95);
  float up = smoothstep(-0.05,0.8,h);
  vec3 col = mix(horizon, zenith, up);
  // sun scattering
  float sun = max(dot(dir, normalize(uSunDir)),0.0);
  col += vec3(1.0,0.72,0.45) * pow(sun, 8.0) * 0.35;
  col += vec3(0.4,0.55,0.9) * pow(1.0 - abs(h), 4.0) * 0.18; // haze at horizon? 
  // altitude fade
  float space = smoothstep(65000.0, 110000.0, uAltitude);
  vec3 spaceCol = vec3(0.0);
  col = mix(col, spaceCol, space);
  // maybe at altitude 30km more dark blue
  float high = smoothstep(0.0, 60000.0, uAltitude);
  col = mix(col, vec3(0.02,0.04,0.09), high * 0.85);
  col = mix(col, spaceCol, space);
  gl_FragColor = vec4(col, 1.0);
}
```
Need sky bottom below horizon maybe horizon pale. For dir.y <0, color horizon. Fine. Maybe add sun disk? Sun directional light. Could draw sun in sky as bright spot: `col += vec3(1.0,0.8,0.5) * smoothstep(0.999,0.9995,sun)*...` But not necessary.

- Stars appear above 70km. Opacity update:
```
const starOpacity = THREE.MathUtils.smoothstep(s.alt, 70000, 100000); // smoothstep(x,min,max)
starMat.opacity = starOpacity;
```
`smoothstep` signature (x,min,max). Use. At alt 100km -> 1. Need at 70 exactly 0, above gradually. "appear above about 70 and clearly visible above 100." good. Maybe scale size? fine.

- Earth sphere: create `SphereGeometry(R, 64, 32)`, material MeshStandardMaterial with map? Need maybe canvas texture. Earth sphere radius 6,371,000. Center (0, -R-1.4, 0). At camera alt 100km, distance to surface ~100km. The sphere will fill lower hemisphere. Use MeshPhong or Standard. Texture: create `earthTexture` canvas 1024x512 with blue ocean, green/brown continents random patches. But the local area at origin must correspond to Cape Canaveral? It may not align; but visually okay. We can place a blue ocean band near one side. But sphere radius huge; texture repeat? We'll create canvas with ocean blue, draw green land blobs. Need map with repeat 1. `SphereGeometry` UV. Material roughness 1. Maybe `MeshStandardMaterial({ map: earthTex, roughness: 1, metalness: 0 })`. It will be lit by sun and shadows? no. Add to scene, visible when alt > 15000. At low alt hidden to avoid interfering with local terrain. But "coast seen from near rocket all the way up" local terrain/ocean already. At high, earth sphere. Good.
- At high altitude, atmosphere/earth: the Earth sphere with radius R; camera at altitude above. The sphere surface near origin is at y=-1.4, but camera at 100km means distance to horizon etc. The visible sphere is lower half. Good.

- Need ocean plane. If Earth sphere hidden at low, ocean plane shows. At high, maybe earth sphere covers ocean plane? At alt 100km, ocean plane tiny. Hide ocean/land maybe? Not necessary. Earth sphere visible with its own texture. Could fade local terrain out at high? We can set land mesh visible if alt<50000 maybe. But requirement coast from near rocket all the way up. Earth sphere includes coast-ish texture. Could keep local.

- Lighting:
  - HemisphereLight? Sun directional; ambient maybe. DirectionalLight color warm 0xfff4e0, intensity 3.0? With ACES, intensity maybe 2.5. Shadow. Position (500,800,300), target at pad. Shadow map 2048, camera size ±150, near 1, far 2000. At high altitude, shadows irrelevant. Directional light target pad? If rocket travels 100km, sun light still lights rocket; directional light position fixed? Directional light rays global; mesh at high altitude still lit. Yes. But target at origin? Directional light direction computed from position-target. If target at origin, direction toward rocket; fine. But when rocket far horizontally, light direction still same. Good.
  - AmbientLight small. HemisphereLight sky/ground.
  - PointLight from flame with flicker. Create and add to rocket group? If add to rocket group, its position at local bottom y=-1, moves. Intensity flickers. Need shadows? no. PointLight decay 2, distance 200. At ground, lights pad. At high, lights rocket local. Set intensity ~100000? Physically correct? Three has physically correct lights with intensity in candela? Since r155? `useLegacyLights` removed? PointLight intensity units. Need enough. Could set intensity=2e6, distance=300, decay=2. At distance 30, intensity = 2e6/900=2222? Too high? With tone mapping maybe. Use 2000? Let's think. In Three, PointLight intensity in candela; brightness falls with distance^2. A light intensity 10000 at 30m -> 11 lux. Sun directional 2. Fine. Need flicker light that lights pad. Set intensity 150000? At 30m ->166. Too bright. Maybe 50000 ->55. Bloom. We'll use 30000 with distance 250 decay 2. At 30m 33. Good. But flame itself additive. Could set.
  - Flicker: intensityBase = 30000 * throttleFactor * (0.7 + 0.3*sin + noise). At altitude air thins? no. Light color orange. Use `pointLight.position.set(0,1,0)` maybe local. Add to rocketGroup. If local origin at bottom, y=-0.5. The light should be at nozzle. It will rotate with rocket. Good.
  - directional light shadows on pad and rocket? It can cast. Rocket casts shadow on pad. Need `rocketGroup.traverse` set castShadow true for meshes. Tower cast. Pad receive. Ground receive. Shadow camera around pad. At start rocket 70m tall. Set shadow camera ±120, far 500. Directional light position (300,400,200), target (0,30,0). Good.

- Need add all rocket meshes castShadow and receiveShadow? body cast. Use helper `enableShadows(obj)`.

- Concrete pad with flame trench. Build:
  - padMesh BoxGeometry(70,1.2,70), position y=-0.6 (top 0). Material concrete texture repeat maybe 4.
  - Dark trench: two boxes? Actually a trench opening under rocket, perhaps box with dark material at y=0.01? Need not cut. Use `BoxGeometry(55, 0.2, 10)`? Wait pad top y=0. Add dark channels along x at z=±? Let trench runs east-west along x, with opening at x ±. Rocket at origin. A trench under rocket could be a rectangle from x=-30 to 30, z=-6 to 6, at y=-0.1 (recessed). But adding on top y=0.02 black plane. Use two dark planes at y=0.02 with size x=60,z=5, one at z=-4 and z=4? Hmm flame trench usually under rocket with exit on two sides. Let's create a central dark rectangular channel `BoxGeometry(60,0.05,8)` at y=0.02, z=0, color dark gray. It looks like trench opening. Add concrete lips on sides. Flame exits from x=-30/+30. Spawn smoke at x=±30. Good.
  - Maybe add ramp? Not necessary.
  - concrete texture: grayscale noise with slab lines. Use CanvasTexture.
  - Roads: dark asphalt strips on ground around. `BoxGeometry(200,0.1,8)` etc at y=-1.15. Low buildings: boxes with pale materials and roofs. Place around pad at x maybe 100, z=-200 etc. Should not be too many. Need "roads and low buildings around it". Add a few roads and buildings. Maybe use instanced boxes? Simple loops 20 buildings at random positions with deterministic random? Use Math.random but deterministic? Fine. Ensure not too large.
  - Vegetation: ground texture green; maybe add many low bushes as instanced meshes? Requirement green scrub vegetation. Procedural textures for vegetation. Ground texture green/brown; maybe add clusters of green low spheres/points. Could add InstancedMesh of low bushes (icosahedron or cone) around pad, 500. But scale. Use `InstancedMesh` with `ConeGeometry(2,4,5)`? Low scrub bushes 1-3m. At ground, from low camera visible. Need not heavy. Maybe create 300 bushes instanced with random positions in 400m around pad; colors varying via instanceColor? InstancedMesh with material. Or simple green dodecahedron InstancedMesh. Use `InstancedMesh(new THREE.IcosahedronGeometry(1.5,0), mat, 300)`, set matrices random position y=-0.5? If y=-1.2 ground, bushes base at -1.2, center y=-0.2? Actually ground at -1.2, bush height 2, center y=-0.2. Good. Use scale varied. castShadow maybe true, receive. This gives vegetation. Need random deterministic maybe not. Fine.

- Ocean: large plane with MeshStandardMaterial map? Create ocean texture via canvas with blue gradient/waves. Repeat. Add slight metalness/roughness. Could use `MeshStandardMaterial({ color: 0x1b4f72, roughness: 0.35, metalness: 0.15 })`. But need realistic. Add canvas noise. Use `createOceanTexture`.

- Buildings: materials pale tan/gray, roofs dark. Build few. Maybe at x=120,z=-150 with boxes. Use BoxGeometry and simple roofs.

- Roads: long dark boxes at y=-1.1, along x/z. Need on ground. Add road strips maybe `BoxGeometry(300,0.1,12)` at positions.

- Tower: lattice launch tower next to rocket. Build at x=-9,z=-2? Height 75. Four corner posts. Need "next to the rocket." Place tower group at x=-8, z=-4 maybe. But rocket has radius 1.85; tower at x=-8 is 6m away. Fine. Height 80. Use helper:
```
function buildLatticeTower(group, originX, originZ, width, depth, height, levels, radius): void {
 const corners = [...]
 for each corner create vertical beams from y=0 to height (as segments? Use one beam per corner; but lattice has cross braces).
 for each level y create horizontal beams between corners (4 edges)
 diagonal braces each panel in faces.
}
```
Need beams maybe 80m long single cylinder; okay. Use cylinder geometry length 1 scaled. For horizontal beams. Add diagonals.
- Lattice masts around pad: tall lattice lightning-protection masts. Create 3 masts at positions e.g. (-45,-40), (45,-40), (0,45) height 100. Lattice small width 2. Use helper. Add top lightning rods maybe. Need tall masts. Fine.
- Umbilical tower next to rocket. Add arms? maybe orange/white. We'll add a vertical tower and a horizontal arm toward rocket at y=50, plus a white umbilical line? Lattice. Use bright orange/gray material.

- Rocket markings canvas. Need procedural canvas texture. Draw background white, subtle gray panel lines, American flag, "SPACEX" and "FALCON 9". Since texture wraps around cylinder, text orientation. Use CanvasTexture with colorSpace SRGB? `texture.colorSpace = THREE.SRGBColorSpace`. Need `wrapS = RepeatWrapping`. Body material map uses entire texture. Texture aspect maybe 1024x512; cylinder h=50, circumference ~11.6 m. The markings can appear. Draw flag at x=400,y=180 and "SPACEX" rotated? Text on canvas horizontal. On cylinder, text will wrap horizontally. Good.
- Also add black bands using separate cylinder meshes (interstage darker band). Body maybe white. At y=56..60 interstage dark gray. Add another thin dark band at y=55? Good.
- Nose fairing: cone white. Maybe add a small black tip? Fine.
- Grid fins: boxes at y=58 around radius? Add 4 grid fins as dark gray boxes (0.4x1.5x0.1) at x/z. Not necessary.

- Engine nozzles: Use `ConeGeometry` or `CylinderGeometry`. Nozzle: `CylinderGeometry(0.35,0.55,1.4,12,1,true)` with metal material. Place around circle. The cone orientation? Cylinder radii top/bottom; we need nozzle bell wider at bottom. CylinderGeometry(radiusTop, radiusBottom, height). Top at y=0.7? bottom at y=0? If bottom wider, radiusTop=0.35, radiusBottom=0.55; center y=0.7, height 1.4, so bottom y=0, top y=1.4. Good. But engine section starts y=1.2, nozzles overlap. Fine. Add 9: one center + 8 around radius 1.1. Nozzle material dark metal `MeshStandardMaterial({color:0x2b2b2b, metalness:0.9, roughness:0.25})`. Need inner glow? The plume.

- Plume: A group within rocketGroup at local y=0.9? The nozzle exits at bottom y=0.1. Actual flame extends downward (negative y). If rocket on pad, plume goes into trench. We can place plume below rocket. But as rocket ascends, plume becomes visible. Need ground flame at liftoff. Use `plumeGroup.position.y = 0.2`. Meshes downward.

  - `flameCore`: ConeGeometry? Let's create `CylinderGeometry(1.2, 0.3, 20, 20, 1, true)`? Need shape: narrow at nozzle then expands? Rocket exhaust plume at sea level is narrow at nozzle and maybe expands. Use CylinderGeometry(radiusTop=0.9 at top y=?), radiusBottom=3 at bottom. But if oriented downward, top at y=0 (nozzle), bottom at y=-20. Cylinder geometry centered; top at +h/2, bottom at -h/2. To have nozzle top at y=0, set mesh position y=-h/2. Then radiusTop (at +h/2 = y=0) should be 1.0, radiusBottom (at -h/2 = y=-h) should be 2.5. So `CylinderGeometry(1.0, 2.5, 20, 24, 1, true)` with center y=-10. Additive material `MeshBasicMaterial({color:0xffe0a0, transparent:true, opacity:0.55, blending:AdditiveBlending, depthWrite:false, side:DoubleSide})`.
  - inner core: smaller cylinder `CylinderGeometry(0.6,1.2,10,16,1,true)`, opacity .9, color white-yellow.
  - outer glow: larger cone opacity .2 color orange. Use 3 layers.
  - Mach diamonds: small glowing spheres/cones along axis at -2,-4,-6,-8 etc. Use `SphereGeometry(0.5)`, additive white. Scale. Maybe place at y=-2, -5, -8, -11. They flicker and scale with throttle. Better use a group of 4 diamonds.
  - Need flame visible at liftoff on pad. At altitude, plume grows. Scale group x/z based on altitude, y length. Update each frame. Need after burn hide.
  - Flame should flicker. Use random flicker to scale and opacity. Use uniform? Materials opacity update. Could use `plumeLight` intensity.
  - Maybe use ShaderMaterial for flame with gradient. But MeshBasic additive and colors suffice. Bloom.

- Smoke: custom Points. Need texture. Also maybe use sprite for steam. Points with shader. Good.

- Need renderer canvas appended to body. Ensure body style no margins? Page has no other HTML, but default body margin 8px causing canvas not full? We can set document.body.style.margin='0'; overflow hidden; background black. Canvas display block. Fine.

- Overlay styling. Need create overlay div and buttons. Use `document.createElement`. Buttons with styles. Append to body. Use position absolute. Need pointer events. The canvas covers full. Overlay. Buttons. Good.

- Keyboard events: `window.addEventListener('keydown', (event: KeyboardEvent) => {...})` check event.key '1','2','3'. Need maybe preventDefault? no. Set speed. Button labels. Add active class? Use button style update. Need handle p? no.

- `reset()` clears viewer speed choice. Need reset button? Not required. Maybe add reset button? Only three speed buttons required. Could add reset button maybe extra. But spec says three buttons set speeds. We can also add reset. Not necessary but UI. If reset button added, okay. But "three buttons" exactly? We can add three speed buttons plus maybe reset. Keep three speed buttons only. But to reset viewer choice? The only reset method exposed, no button. Could add a reset button but may violate? Extra button okay. But "three buttons" set x1 x10 x30. Add reset button? It says "keys 1,2,3 (and three buttons) set x1, x10, x30." Could include reset button not harmful. But to keep simple, three buttons and maybe overlay has small reset? Not required. We'll not add reset UI, but maybe press `r` reset? Not specified. Avoid. The tester can call __rocket.reset().
- Need buttons set speed. For active style, update each frame based on effective user choice? If default speed, active maybe x1/x10? But viewer choice null. We can show speed value. Buttons active only when userSpeed equals. Implementation:
```
let userSpeed: number | null = null;
const speedButtons: HTMLButtonElement[] = [];
function setSpeed(s:number){ rocketSim.setSpeedChoice(s); updateButtonStates(); }
function updateButtonStates(){ for each btn if (rocketSim.getSpeedChoice()===val) ... }
```
Need expose getter `chosenSpeed(): number | null`. Or maintain in UI. On reset external, if button states stale. Could update every frame. Use `rocketSim.getUserSpeed()` public. Add method. Fine.

- Need state().speed returns effective speed. Good.

- Overlay update every frame, use sim.state(). Use `missionEl.textContent = ...`. Need maybe avoid too frequent? Fine.

- Need `window.__rocket` assign. Use `(window as any).__rocket = rocketSim;`.

- Need first frame ready:
```
let firstFrame = true;
renderer.setAnimationLoop((time:number)=>{ ... renderer/composer.render(); if(firstFrame){ (window as any).__ready=true; firstFrame=false; }});
```
Set after composer.render. Good.

- Need type for renderer.setAnimationLoop callback: `(time: number) => void`. Three types maybe `XRFrameRequestCallback`? WebGLRenderer.setAnimationLoop(callback: XRFrameRequestCallback | null). Function parameter `time: number` okay? XRFrameRequestCallback has `(time: DOMHighResTimeStamp, frame: XRFrame)`. If we pass one arg typed number, compatible? Maybe. Use `(time: number) => {}`. tsc likely okay due bivariance? For function type, extra param optional? XRFrameRequestCallback = (time: DOMHighResTimeStamp, frame: XRFrame) => void. Passing function with one param is accepted (fewer params okay). Good.

- Need delta initial. `let lastTime: number | null = null;` inside callback:
```
const deltaSec = lastTime === null ? 0 : Math.max(0, (time - lastTime)/1000);
lastTime = time;
const delta = Math.min(deltaSec, 1/30);
```
First frame step 0. Good. But requirement render loop calls step(min(delta,1/30)*speed) when not paused. On first frame delta 0 -> step(0). Our step(0) pushes trail. Could be okay. But maybe no. If first delta 0, step(0) pushes trail duplicate at t=0. Requirement trail one per step call. It's okay. Maybe initialize lastTime = performance.now() before setAnimationLoop; first callback time ~. Use. Fine.

- Physics time vs real. If requestAnimationFrame at 60fps, default speed 1 for first 10s sim, real 10s; then 10 speed. Flight burn 200s sim -> first 10 real + 190/10=19s, total 29s. Good.
- Camera chase starts when alt > tower height 80. At speed 1, after ~? initial net acc 2.94 m/s², 80m takes sqrt(2*80/2.94)=7.4s. Good. Tower 80, clears around t=8. So chase starts near end of liftoff. Good.
- At t=10 speed jumps to 10. Good.

- Need "The flight lasts minutes, too long to watch real time" our simulation maybe a few minutes to space. At speed 30, watch. Fine.

- Physics mass and thrust; need state acc after step. Implement.

Let's sketch code.

```
import * as THREE from 'three';
import { EffectComposer } from ...;
...
interface TrailPoint {x:number;y:number;z:number;}
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; }
class RocketFlight {
  readonly trail: TrailPoint[] = [];
  readonly trailTimes: number[] = [];
  paused = false;
  private time = 0;
  private altitude = 0;
  private vy = 0;
  private vz = 0;
  private horiz = 0;
  private chosenSpeed: number | null = null;
  reset(): void { ... }
  step(dt:number): void { ... }
  state(): RocketState { ... }
  get horizontal(): number { return this.horiz; } // can't name same
  speedChoice(): number | null { return this.chosenSpeed; }
  setSpeedChoice(speed: number | null): void { this.chosenSpeed = speed; }
  altitudeValue(): number { return this.altitude; }
  totalSpeed(): number { return Math.hypot(this.vy,this.vz); }
  thrustFraction(): number { ... } // maybe.
}
```
Problem getter named `horizontal` vs field. Use `horizontalPosition()` method. `verticalVelocity()`? We'll expose.

Implementation of step:
```
step(dt: number): void {
  if (!Number.isFinite(dt) || dt < 0) dt = 0; // variable reassign param allowed?
  let remaining = Math.max(0, dt);
  if (remaining === 0) { this.pushTrail(); return; }
  while (remaining > 1e-9) {
    const h = Math.min(0.02, remaining);
    const t = this.time;
    const m = massAt(t);
    const pitch = this.pitchAt(t);
    const thrust = t < burnTime ? Math.min(1.3*m0*g0, 3*m*g0) : 0;
    const g = g0 * Math.pow(R/(R+this.altitude),2);
    const accV = thrust * Math.cos(pitch) / m - g;
    const accH = thrust * Math.sin(pitch) / m;
    this.vy += accV * h;
    this.vz += accH * h;
    this.altitude += this.vy * h;
    this.horiz += this.vz * h;
    if (this.altitude < 0) { this.altitude=0; if (this.vy<0) this.vy=0; }
    this.time += h;
    remaining -= h;
  }
  this.pushTrail();
}
```
Need no negative mass. fine.
`state()` compute acc at current:
```
const m=massAt(this.time); const pitch=this.pitchAt(this.time); const thrust=this.time<burnTime?min(...):0; const g=...; acc=thrust*cos(pitch)/m - g;
return {t:this.time, alt:this.altitude, vel:this.vy, acc, pitch, speed:this.effectiveSpeed()};
```
For totalSpeed method.

`thrustFraction` or thrustValue for rendering. `thrustValue(): number` computes. Need flame visibility:
```
get flameIntensity(): number { const thrust = this.thrustValue(); return thrust / (1.3*m0*g0); }
```
But after burn thrust 0. At high maybe. Add `engineOn(): boolean`.
`mass` not exposed.

Trail push:
```
this.trail.push({x:0, y:this.altitude, z:this.horiz});
this.trailTimes.push(this.time);
```
The horizontal position maybe should include pitch direction; yes.

Effective speed:
```
private currentSpeed(): number { if (this.chosenSpeed !== null) return this.chosenSpeed; return this.time < 10 ? 1 : 10; }
```
Need state speed.

No use of `this.t` etc. Good.

Now scene setup.

Helpers:
```
function setupRenderer(): THREE.WebGLRenderer
```
Maybe do top-level. Since file complete.

Renderer:
```
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);
renderer.domElement.style.display = 'block';
```
Need canvas fills. `setSize`.

Scene:
```
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);
const fog = new THREE.FogExp2(0xaecbe0, 0.00006); scene.fog=fog; // FogExp2 type
```
Type: scene.fog is Fog | FogExp2 | null? Actually `THREE.Scene.fog: Fog | FogExp2 | null`. We can `const fog = new THREE.FogExp2(...); scene.fog = fog;`.

Camera:
```
const camera = new THREE.PerspectiveCamera(55, aspect, 0.1, 200000);
camera.position.set(38, 14, -58);
const initialLook = new THREE.Vector3(0, 38, 0);
camera.lookAt(initialLook);
```
Camera smoothing: use currentPos = camera.position.clone(), currentLook = initialLook.clone(). In loop compute desired. Need store.

Sun light:
```
const sun = new THREE.DirectionalLight(0xfff2df, 2.8);
sun.position.set(400, 650, 250);
sun.target.position.set(0, 30, 0);
scene.add(sun.target); scene.add(sun);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.near=1; far=1200; left=-180; right=180; top=180; bottom=-180;
sun.shadow.bias = -0.0005;
```
`sun.shadow.mapSize.set` supported? Vector2 set. good.
Ambient/Hemisphere:
```
scene.add(new THREE.HemisphereLight(0xbfd9ff, 0x1f2a1a, 0.5));
```
With physically based maybe intensity 0.6. Fine.

Add sky dome:
```
const skyGeo = new THREE.SphereGeometry(8000, 48, 24);
const skyMat = new THREE.ShaderMaterial({ ... side: THREE.BackSide, depthWrite:false, depthTest:false? });
const sky = new THREE.Mesh(skyGeo, skyMat); sky.renderOrder=-20; sky.frustumCulled=false; scene.add(sky);
```
If depthTest false, sky draws on top? renderOrder -20 first, but depthTest false means it draws irrespective depth and later objects overwrite if depthTest default? If sky depthWrite false and depthTest false, it draws first then other objects draw later, overwriting. Good. Stars renderOrder -10, depthTest true? If sky has depthTest false, stars later draw. Fine. Maybe set sky depthTest false to always background. But if sky drawn first and depthWrite false, fine. Need renderOrder. Use `sky.material.depthTest=false`? ShaderMaterial has depthTest property. Good. Since sphere centered camera, depthTest false.
Stars: renderOrder -5? If sky renderOrder -10, stars -9, both after sky. Other objects render later and depthTest true, stars depthWrite false; they might be occluded by ground if depthTest true and ground draws later? Stars behind? At high altitude stars in upper hemisphere, no ground. At ground no stars. Could set stars depthTest false? But would show through rocket/ground. At high no issue. At >70km, ground far below. Set depthTest true? Points depthWrite false, depthTest true. If sky writes no depth, stars pass. Fine. But rocket/terrain drawn later may cover stars if closer? They are closer, so stars behind? Depth test: stars have depth far (at 8000), terrain/rocket at closer depth; they draw later and will cover stars. Fine. At high altitude terrain far below, not covering upper stars. Good.

Star geometry: create positions on sphere radius 9000. Use spherical random. Need `Float32Array`. Use 2500. Points material `new THREE.PointsMaterial({color:0xffffff,size:1.6,sizeAttenuation:false,transparent:true,opacity:0,depthWrite:false,blending: THREE.AdditiveBlending, fog:false})`. `size` in pixels. Good.
Need stars follow camera: starPoints.position.copy(camera.position). Since geometry centered origin. But if camera moves 100km, stars group moves with camera, so stars positions around camera. Good. But the sky dome also center camera. Stars at radius 9000, inside sky dome 9000? If both same radius, z fighting? Sky depthTest false, no depth. Fine. Maybe stars radius 8500.
`starPoints.frustumCulled = false`.

Earth sphere:
```
const earthGeo = new THREE.SphereGeometry(R, 64, 32);
const earthTex = createEarthTexture();
const earthMat = new THREE.MeshStandardMaterial({map: earthTex, roughness:1, metalness:0});
const earth = new THREE.Mesh(earthGeo, earthMat); earth.position.set(0, -R-1.4, 0); earth.visible=false; scene.add(earth);
```
Need texture repeat? `earthTex.wrapS=RepeatWrapping; earthTex.wrapT=ClampToEdge`. Sphere UV.
Potential issue: 64x32 sphere with radius 6.37e6, camera far 200000. The sphere extends far beyond far plane. Since camera near surface and sphere radius huge, parts far. Setting far 200000 may clip horizon; Earth sphere may be clipped by far plane, but the visible horizon within 200km? At 100km altitude, horizon distance ~sqrt(2Rh) ~ 357km, beyond far 200km. Far 500000 needed. Set camera far 1,000,000 maybe. Near 0.1; ratio 1e7 maybe z precision issues. Use near 0.2, far 800000. At ground, far enough. Sky radius 9000. Earth sphere radius 6.37e6, sphere geometry extends beyond far; only near surface visible. Need far maybe 500000. Set camera far 600000. At 100km horizon ~357km, good. At 200km horizon ~505km, far 600k. Fine. Near 0.25. Large ratio but okay. Use logarithmicDepthBuffer true? Could enable to avoid z-fighting. `renderer = new WebGLRenderer({logarithmicDepthBuffer:true})`. Might impact performance but fine. Then camera near 0.1 far 1e7. Could use logarithmic. But sky depthTest false. Earth sphere okay. Set far 2e6. Use logarithmicDepthBuffer true. Need shadow? Fine. But postprocessing with log depth? okay. Use near 0.1, far 2e6. Good.

Actually with Earth sphere radius 6.37e6 and far 2e6, the sphere extends beyond far, but visible portion near camera. Good. At 100km, horizon distance 357km < far. Good.

Need Earth texture. Could create 1024x512:
```
const ctx=...; fill ocean #1d4f7a; draw land masses green/brown random. 
```
But local area at origin may be arbitrary. Fine.

Local land/ocean:
- Land plane geometry 12000x12000? With far and camera. Set at y=-1.2, position (0,-1.2,-5500). Use rotateX(-PI/2). PlaneGeometry(12000,12000). That's large enough; texture repeat 100. At camera near pad, ground extends. Need coastline at z=500. Ocean plane position z=10500 size 30000x30000? At y=-1.35. If land plane ends at z=500, ocean starts there. Ocean extends. Fine.
- But local land plane at y=-1.2 and ocean at -1.35; coastline visible with a small cliff. Add shoreline strip maybe sandy at z=500. Could add a beach strip `PlaneGeometry(12000, 80)` at z=500, y=-1.1, color sand. Not necessary.
- When rocket at +z over ocean, camera chase sees ocean. Good.
- Ground texture repeat 80. Need texture wrap. `MeshStandardMaterial({map: groundTex, roughness:1})`. Mesh receiveShadow.
- Ocean material maybe `MeshPhysicalMaterial({color:0x1a4d72, roughness:0.25, metalness:0.2})`. Need fog.
- Add a horizon haze? Fog.

Buildings: use box with y=-1.2? Let's create function `addBuilding(x,z,w,d,h,color)`: base y = -1.2 + h/2. Box. Roof maybe. Place several around pad at z=-200 etc. Need be low. Use MeshStandardMaterial. Add windows? Maybe not.

Roads: add dark asphalt boxes. For road strips, `BoxGeometry(w,0.1,d)`, position y=-1.15. Add 3 strips. Good.

Pad:
```
const pad = new THREE.Mesh(new THREE.BoxGeometry(70,1.2,70), concreteMat);
pad.position.set(0,-0.6,0); pad.receiveShadow=true; scene.add(pad);
```
Note rocket group at y=alt, pad top y=0. okay.
Trench:
```
const trench = new THREE.Mesh(new THREE.BoxGeometry(60,0.05,8), new THREE.MeshStandardMaterial({color:0x222222, roughness:0.9}));
trench.position.set(0,0.03,0); trench.receiveShadow=true; scene.add(trench);
```
Maybe add trench walls using boxes around edges. `BoxGeometry(60,0.5,1)` at z=±4.5? The trench appears as dark opening. Add two side walls? Fine.
- Add concrete slab textures.

Tower:
Implement `createBeam(group, a, b, mat, radius=0.12)`. Use shared geometry? We need geometry per beam? If using shared unit cylinder and scaling, all meshes share geometry but each mesh has scale. Mesh can use shared geometry. Create one geometry once outside? Pass in. Define global `const beamGeo = new THREE.CylinderGeometry(1,1,1,6);` But radius? Scaling x/z to radius. Easier use `beamGeo` radius 0.1; scale y length. If we want different radii, create separate geometries? Use all 0.12. Good. For horizontal and vertical beams. Set scale (1, length, 1) on geometry radius 0.12. Position midpoint. Quaternion from up to dir. Use `mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize())`. Need not clone? Fine. Note `setFromUnitVectors` requires normalized vectors. Good.
Need `beamGeo = new THREE.CylinderGeometry(0.13,0.13,1,6);` and material. But if scale y length, radius 0.13 remains. Good.
Function:
```
const up = new THREE.Vector3(0,1,0);
function addBeam(group: THREE.Group, start: THREE.Vector3, end: THREE.Vector3, material: THREE.Material | THREE.Material[], radiusScale=1): void {
 const dir = end.clone().sub(start);
 const length = dir.length();
 if(length < 0.01) return;
 const mesh = new THREE.Mesh(beamGeo, material);
 mesh.position.copy(start).add(end).multiplyScalar(0.5);
 mesh.quaternion.setFromUnitVectors(up, dir.normalize());
 mesh.scale.set(radiusScale, length, radiusScale);
 mesh.castShadow = true;
 mesh.receiveShadow = true;
 group.add(mesh);
}
```
But beamGeo radius 0.13; if scale x/z 1. Good. For masts maybe thinner 0.8 scale. Good.
Lattice tower:
```
function buildLattice(group, cx, cz, width, depth, height, levels, mat) {
 const corners = [ [cx-width/2, cz-depth/2], ...];
 for each corner: addBeam from (x,0,z) to (x,height,z)
 for (let i=1;i<=levels;i++) y=height*i/levels; add horizontal around corners.
 for each face create diagonals between levels: maybe only two faces. 
}
```
Need origin base y=-1.2? The tower should stand on ground or pad. Place at x=-8,z=-4? Rocket pad extends 70x70. Tower on pad maybe from y=0. Use y=0. But tower is next to rocket on pad. Pad top y=0. Good. For masts around pad, base at ground y=-1.2 or pad y=0; use -1.2. Set mast positions around pad, height 100. Use lattice width 2. Need "tall lattice lightning-protection masts around the pad". Add 4 masts at positions(-50,-50),(50,-50),(-50,50),(50,50)? They surround pad but pad 70. Good. Height 100. Use thinner beams. Add a thin lightning rod at top? Add cylinder.

Tower arm:
- Add an umbilical arm from tower to rocket at y=45. In tower group: beam from x=-8 to x=0? The rocket center at 0, tower x=-8. Horizontal beam at y=45, from (-8,z?) to (-2,z). Use cylinder. Add a white horizontal pipe maybe. But rocket moves; static. At liftoff, arm remains. It's fine. Could hide arm when rocket clears. Not required.

Rocket building:
- Body material with map. Create material:
```
const bodyMat = new THREE.MeshStandardMaterial({ map: rocketMarkingTexture, roughness:0.32, metalness:0.08, color:0xffffff });
```
Texture colorSpace SRGB. Need canvas texture dimensions. Draw white background, gray vertical panel lines, flag, text. Use `ctx.fillStyle`. Need flag: draw blue canton and red/white stripes; stars maybe just dots. Text "SPACEX" "FALCON 9". Use font `bold 40px Arial` (font available system? no external fonts; system font okay? Requirement no fonts from network. System font fine). Good.
- Create body cylinder radius 1.85, height 50. Body map: CylinderGeometry(1.85,1.85,50,32,1,false). Position y=31 (from6 to56). castShadow.
- Engine section: CylinderGeometry(1.85,1.85,4.8,32) position y=3.6? from 1.2 to6. Dark material.
- Interstage: cylinder radius 1.85 height 4 at y=58. darker gray. Add band maybe black. 
- Nose cone: ConeGeometry(1.85,10,32) position y=65. Actually base at y=60, apex 70. ConeGeometry height 10 center y=65. Good.
- Add a white nose tip? maybe dark? Fine.
- Add black band: cylinder radius 1.86 height 0.8 at y=55.8 (near top body) dark. Interstage already.
- Nozzles: 
```
const nozMat = ...
const nozzleGeo = new THREE.CylinderGeometry(0.35,0.55,1.4,12,1,true);
for (let i=0;i<8;i++){ angle = i*Math.PI/4; x=cos(angle)*1.1; z=sin(angle)*1.1; mesh position (x,0.7,z) ;}
center mesh (0,0.7,0)
```
Nozzle bottom y=0. Good.
- Grid fins: four boxes at y=57 around. `BoxGeometry(0.25,1.2,1.8)` maybe. Place x/r. Use dark mat. Not important.
- Rocket group orientation: quaternion pitch around x. Position set y=alt. The bottom of rocket at alt (0 at pad). Good.
- Add `rocketGroup` to scene. Need shadow.
- Plume group added to rocketGroup. Place flame meshes. Need flameGroup position y=0.1. For flame cylinder centered -? We compute.

Flame:
```
const flameMatCore = new THREE.MeshBasicMaterial({color:0xfff6c8, transparent:true, opacity:0.9, blending:THREE.AdditiveBlending, depthWrite:false});
const flameMatOuter = new THREE.MeshBasicMaterial({color:0xff7a1a, transparent:true, opacity:0.35, blending:Additive...});
const flameMatMid = ...
const coreGeo = new THREE.CylinderGeometry(0.55, 1.1, 12, 20, 1, true);
const core = new THREE.Mesh(coreGeo, flameMatCore); core.position.y = -6; // top at 0, bottom -12
```
But cylinder radiusTop is at +h/2 = y=0, and radiusBottom at y=-12. So radiusTop 0.55, radiusBottom 1.1. Good.
Outer: CylinderGeometry(1.0, 4.0, 22, 24, 1, true) position y=-11; top at 0, bottom -22. opacity 0.22. Mid: CylinderGeometry(0.8,2.2,16) y=-8.
Need flame group. Maybe flame extends downward into pad. At liftoff, rocket bottom at y=0, flame down to -22 below pad, hidden by pad? The pad at y=0 top, flame below pad not visible. But we need visible plume at launch. Because rocket bottom is at pad top, plume goes into trench, only at sides. But visually from low camera, rocket sitting on pad, flame emits downward and outward; the pad/trench hides the lower part. To show flame, set flame group position y=1.5? Hmm nozzle at bottom y=0; flame should start at nozzle y=0 and go down. It will be inside pad below y=0, mostly hidden by pad. At liftoff the rocket rises, flame becomes visible. At t=0 maybe smoke obscures. But "liftoff: blinding core at nozzles" needs visible. Could make flame extend to the sides via a glow near nozzle and point light. Add a bright ball at y=0.5, plus plume slightly above pad? The nozzles are at y=0; pad top y=0. Flame below pad hidden. Perhaps place rocket group initially at y=2 (on pad surface?) Physics alt 0; visual rocket bottom y=alt+0.5. Pad top at 0. Then plume down to -20 will still be below. Need trench opening not actual hole; pad is solid. The flame could be visible above pad if rocket is slightly elevated by launch mount? Set rocketGroup.position.y = alt + 1.2; rocket bottom at 1.2m above pad. Then flame starts at 1.2 and extends down into pad but partially visible. The rocket on pad sits on launch mount at 1.2m. Good. Physics alt=0. Visual y=alt+1.2. At t=0 bottom 1.2. Flame down from 1.2 to -20; upper part visible. The pad at y=0 covers below. Add launch mount supports maybe. Good.
- Use visualY = s.alt + 1.2. Chase target uses bottom + 1.2.
- Rocket actual 70m tall sits 1.2m above pad. Good.

- Flame scale update:
```
const engineOn = sim.time()<200?; flameGroup.visible = engineOn && s.alt < maybe? yes.
const airFactor = THREE.MathUtils.clamp(s.alt / 80000, 0,1);
const lengthScale = 1 + airFactor*2.5;
const widthScale = 1 + airFactor*2.0;
flameGroup.scale.set(widthScale, lengthScale, widthScale) ??? But scaling group affects position? If scale y, flame length expands downward from origin, good because group origin at nozzle, all meshes negative y scale. Use flameGroup.scale.set(widthScale, lengthScale, widthScale). But flameGroup position relative rocket. Good.
```
Need opacity flicker:
```
const flicker = 0.75 + 0.25*Math.sin(time*...)+0.1*Math.random();
flameMatCore.opacity = 0.85 * engineOn * flicker * (0.5+...); 
```
But material opacity update. Need store materials. Mach diamonds visible engineOn.

- Plume should grow longer/wider as air thins. At 100 km lengthScale 3.5, width 3. At sea level 1. Good.
- After burn hide. At 200s, engine off. Maybe flameGroup.visible=false. The rocket coasting.

- Flame light flicker:
```
const base = engineOn ? 45000 * (0.7+0.3*Math.sin(elapsed*30)+0.2*Math.random()) * (1 - s.alt/100000*0.3) : 0;
plumeLight.intensity = base;
```
Need PointLight intensity. At high altitude, light local. Use distance 300. No shadows. Good.
- Add `plumeLight` to rocketGroup at y=0.6. It rotates with rocket. Fine.

- Smoke spawn positions with pad/trench. Use `pad` at origin. Spawn at x = ±(28 + random*4), z = random*6, y=1.0? But trench exits at x ±30; y=0.5. Set. Need world coordinates. Smoke particles are world space, not attached to rocket. Points object at scene origin, positions absolute. Good.

- Maybe also spawn smoke from under rocket center at t<8: rate. Add with positions x random, z random, y=1.0.

- Smoke points rendering: point size. Need point texture. createSmokeTexture. Use canvas 128. Radial gradient. Draw multiple blobs? One radial. Soft. For volumetric, many overlapping particles.

- Need custom ShaderMaterial for smoke. Attributes:
```
const smokeGeo = new THREE.BufferGeometry();
const positions = new Float32Array(max*3);
const sizes = new Float32Array(max);
const alphas = new Float32Array(max);
const colors = new Float32Array(max*3);
smokeGeo.setAttribute('position', new THREE.BufferAttribute(positions,3));
smokeGeo.setAttribute('aSize', new THREE.BufferAttribute(sizes,1));
smokeGeo.setAttribute('aAlpha', new THREE.BufferAttribute(alphas,1));
smokeGeo.setAttribute('aColor', new THREE.BufferAttribute(colors,3));
smokeGeo.setDrawRange(0,0);
const smokeMat = new THREE.ShaderMaterial({
 uniforms: { uMap: {value: smokeTexture}, uProjScale: {value: ...} },
 vertexShader: `...`,
 fragmentShader: `...`,
 transparent: true,
 depthWrite: false,
 blending: THREE.NormalBlending,
 fog: false? Actually shader needs fog? Could include fog? Simpler no fog. Smoke near camera. At distance fog irrelevant. But at high, smoke left behind.
});
```
Need vertex shader attribute declarations. In WebGL2? Three prepends? ShaderMaterial raw. For attributes, declare.
```
attribute float aSize;
attribute float aAlpha;
attribute vec3 aColor;
varying float vAlpha;
varying vec3 vColor;
uniform float uProjScale;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_PointSize = aSize * uProjScale / max(-mv.z, 1.0);
  gl_PointSize = clamp(gl_PointSize, 1.0, 1200.0);
  vAlpha = aAlpha;
  vColor = aColor;
  gl_Position = projectionMatrix * mv;
}
```
Need `position` attribute automatically in ShaderMaterial? Yes if geometry has position. `modelViewMatrix` etc built-in. Good.
Fragment:
```
uniform sampler2D uMap;
varying float vAlpha;
varying vec3 vColor;
void main() {
  vec4 tex = texture2D(uMap, gl_PointCoord);
  float a = tex.a * vAlpha;
  if (a < 0.01) discard;
  gl_FragColor = vec4(vColor * tex.rgb, a);
}
```
Texture white radial alpha. Color maybe gray. Use normal blending with transparent. Need `gl_FragColor` color. Good. Tone mapping? ShaderMaterial toneMapped true by default? It may not apply tone mapping to ShaderMaterial unless. Fine.

Need update smoke attributes each frame. Since active count changes. Use arrays.

Particle update:
```
private particles: SmokeParticle[] = [];
```
Maybe use functions in top-level. We'll have `class SmokeSystem` with constructor(scene, texture?) But easier top-level functions and arrays. Need strict types. Could use class.

```
class SmokeSystem {
  private readonly particles: SmokeParticle[] = [];
  private readonly max = 900;
  private readonly pos: Float32Array;
  ...
  constructor(private readonly points: THREE.Points, private readonly geo: THREE.BufferGeometry, private readonly mat: THREE.ShaderMaterial) ...
}
```
But `private readonly` parameter properties? TypeScript okay. But simpler.

Need spawn/update:
```
class SmokeSystem {
  readonly points: THREE.Points;
  readonly material: THREE.ShaderMaterial;
  readonly geometry: THREE.BufferGeometry;
  private particles: SmokeParticle[] = [];
  private readonly maxParticles = 850;
  private readonly positions: Float32Array;
  ...
  private spawnAccumulator = 0;
  constructor() { ... }
  reset(): void { particles.length=0; ... drawRange 0; }
  update(dt: number, simTime: number, engineOn: boolean, thrustFrac: number, rocketAlt: number): void { ... }
}
```
Need use `Math.random`.

Spawn rate: At liftoff, engineOn and t < 40, rate = maybe 70 per sim second. At t=0 engineOn. `spawnAccumulator += rate*dt`. While accumulator >=1 and particles.length < max: spawn. Need cap particles. But if dt large (1s at x30), rate 70 -> 70 particles. Max 850. Fine. Use while loop max 100 per update maybe.
- For smoke from trench exits: choose side = random < .5 ? -1 : 1. x = side*(30 + random*8). z = (random-.5)*10. y = 0.8+random*1.5. vx = side*(12+random*10), vy = 1+random*3, vz=(random-.5)*8. life=12+random*18. size initial 3+random*5, grow maybe 1.5 m/s? We need alpha. Particle size update = startSize + age*growRate. Cloud sizes up to 30m. At distance 100m, pixel ~ 30*1000/100=300px. Good.
- Under rocket center as liftoff: spawn at x random ±3, z random ±3, y=1.2, vx small, vy 4, life 10. But trench exits cover. Maybe 20% center.
- At high altitude (alt > 1000), no pad smoke. Only spawn if alt < 300 and t<40? For liftoff, smoke. Use if `rocketAlt < 500 && simTime < 45`. Good.
- Smoke should roll sideways out of trench along ground then rise. Set horizontal velocity outward and buoyancy. Update:
```
p.age += dt;
if age>life remove;
const drag = Math.exp(-0.25*dt);
p.vx *= drag; p.vz *= drag;
p.vy += 1.6*dt; // buoyancy
p.x += p.vx*dt; p.y += p.vy*dt; p.z += p.vz*dt;
// ground collision? y if < 1 maybe clamp? Smoke can roll along ground, but starts at y; keep above.
p.size = p.startSize + p.age * p.grow;
p.alpha = p.alpha0 * (1 - p.age/p.life) * smoothstep? 
```
Need p.y > -1? clamp? Smoke rises. fine.
- Color: maybe warm near flame? Use base gray-white. Could add color depending on age? Use static. Use `p.r, p.g, p.b`. Set at spawn: white-ish with slight gray. At trench, maybe steam white. Use `0.85,0.9,0.95`. Add some dark gray? Fine.
- For "large billowing white steam and smoke clouds", use white and light gray. Use colors 0.8-0.95.

- Points material update uniforms: uProjScale based on renderer height and camera fov. On resize update.

- Smoke should not be affected by fog? Could be fogged? Distant smoke? We can include fog in shader? Not necessary. If camera near pad, smoke nearby. At chase high altitude, smoke far below not visible. Fine. Fog false.

- Need maybe smoke points sorted? Points are transparent but no per-particle sorting, overlapping can look okay. Use depthWrite false. Good.

- Road/buildings/vegetation. Need build functions.

Procedural texture functions:
```
function createCanvasTexture(width, height, draw: (ctx: CanvasRenderingContext2D, w:number,h:number)=>void): THREE.CanvasTexture {
 const canvas = document.createElement('canvas'); canvas.width=width; canvas.height=height;
 const ctx = canvas.getContext('2d');
 if (!ctx) throw new Error('...');
 draw(ctx,width,height);
 const tex = new THREE.CanvasTexture(canvas);
 tex.colorSpace = THREE.SRGBColorSpace;
 return tex;
}
```
Need strict: throw. Fine.

Concrete:
- fill base #b9b6ae, add noise pixels with random gray. Use ImageData? Simpler 5000 random dots. Draw cracks lines. Add slab joints. Texture repeat. `wrapS/wrapT=RepeatWrapping`. `repeat.set(4,4)`. Need clones for pad vs mast? Fine.
- Ground: fill #5a6238, noise green/brown. Add speckles. Repeat 120. `colorSpace SRGB`.
- Ocean: fill blue with horizontal wave streaks. repeat. Maybe material map.
- Rocket markings: white background. Add gray panel seams. Draw flag. Text. `tex.wrapS=RepeatWrapping`.
- Smoke texture: transparent radial, white. No colorSpace? Use default? CanvasTexture colorSpace maybe SRGB; for alpha, okay. Set wrap clamp.

Need ensure textures not external.

Need `THREE.CanvasTexture` and canvas. Good.

- Land material map; set `texture.repeat.set(80,80)` and wrap.

Potential issue: The ground plane huge with texture repeat; okay.

- Lighting and shadows: many meshes. The beamGeometry shared and materials. Need cast/receive for tower. For all meshes. Set `beam.castShadow=true`.

- Road/asphalt and buildings maybe.

- Camera chase calculation: Need update rocketGroup before camera. Use s.alt and sim.horizontalPosition. Rocket orientation q = Euler(pitch,0,0). Compute rocket axis = local up transformed by q. At pitch, axis vector (0, cos p, sin p). We can construct:
```
const axis = new THREE.Vector3(0,1,0).applyQuaternion(rocketGroup.quaternion);
const side = new THREE.Vector3(1,0,0).applyQuaternion(rocketGroup.quaternion);
```
Need rocketGroup.quaternion set. Then chase desired:
`const rocketBase = new THREE.Vector3(0, s.alt + 1.2, sim.horizontalPosition())`
`const rocketCenter = rocketBase.clone().addScaledVector(axis, 35);`
`desiredPos = rocketBase.clone().addScaledVector(axis, -45).addScaledVector(side, 28).add(new Vector3(0,10,0));` Wait addScaledVector with side. The side vector rotated around x, still (1,0,0) if pitch about x. side unaffected. Add side*25 gives lateral. `+axis*(-45)` behind. Also maybe add up? If axis points up. At high, camera behind along -axis, below rocket. Looks at rocket center. Distance to center: base + axis*(-45) + side*28; center = base+axis*35; difference = -axis*80 + side*28; length ~85. Within 100m. Good. Add maybe `+ new Vector3(0,15,0)` would increase. Need within 100. Keep 85.
- Camera low initial desired: `(35, 14, -55)`? But rocket at z 0, camera z -55, x 35. Distance ~66. Looking at rocket center. Good. At t=0, rocket on pad. Low camera maybe y=8. Use (42, 10, -58). Distance to center ~? 50. Fine.
- When alt < 80, desiredPos = initial low position, desiredLook = rocket base + axis*35? Actually camera should track rocket as it rises; if camera fixed low, look at rocket center. Use rocket center as look target. At t=0, center at y~36. look up. As rocket rises, look at center, camera fixed. Rocket might leave frame? Camera fixed low and rocket rises to 80m, still in view if fov 55 and distance. Good. Once alt>80 switch chase. Need smooth. Use `chaseBlend` factor 0..1 based on alt above 70? Could interpolate desired between lowPos and chasePos. But camera position lerp with chasePos when alt > 75. For smooth, use a `chaseActive` boolean that stays true once triggered, and lerp desired. When alt > 75, desired chase; smooth lerp factor `1 - exp(-delta*1.5)` gives smooth but if camera starts 80m away, will move. Look target similar. Good. It will travel with rocket after.
- Need camera stays within 100m. Lerp may lag. Use high lerp factor based on delta: `alpha = 1 - Math.exp(-6*delta)` (~0.095 at 16ms) if target moving fast at speed 10, rocket velocity maybe hundreds m/s, camera may lag. At high speed, using smoothing with velocity target movement; we need camera near rocket. Better attach camera rigidly with slight smoothing. At altitude high, rocket moves hundreds m/s; per frame sim dt 0.16s => 16-100m movement. Camera must follow. Use `camera.position.lerp(desired, 1 - exp(-delta*8))` ~0.13; lag maybe ~ target speed/8 = 10-20m, still within 100. Good. At x30, sim speed 30, per frame 0.5s, rocket velocity 1000 m/s -> 500m per frame; smoothing lag huge. But desired computed from current rocket; camera lerp factor 0.1 -> stays 450m behind? Not good. Need rigid follow for chase at high speed, with smoothing only relative to rotation? Use direct copy when chaseActive, plus smoothing on offset. Since camera should follow rocket closely. For smooth camera motion, compute desired and set camera position directly maybe with some damping but using small `smoothFactor = 1 - exp(-delta*15)` at 60fps 0.22, still lag. Could instead set camera.position.copy(desired) when alt > 80, and smooth orientation? But "smooth camera motion." Direct copy follows rocket; no jitter. Use smoothing of offset or use velocity compensation. Simplest: once chaseActive, camera.position.copy(desiredPos) and camera.lookAt(rocketCenter). The motion is smooth because physics integrated. But abrupt transition from pad to chase. To smooth transition, use a `transition` parameter over 2 seconds: blend from low camera to chase. At high speed, it's okay. Or use `camera.position.lerp(desired, 0.2)` during transition, then copy. Need not overcomplicate. Use direct copy with smoothing of look target. But "smooth camera motion" can be achieved by lerp look target. Jitter from flicker? no.
- Better: maintain camera position as desired + smoothed offset? Use `camera.position.lerp(desired, alpha)` with alpha based on dt and speed? Could use alpha = 1 - exp(-dt*30) => 0.38 at 60fps, lag ~ speed/30. At 1000m/s, lag 33m, fine. At x30 and dt 0.5, alpha = 1-exp(-15)=1, so direct. Good. Use alpha high 30. Smooth. At low speed, alpha 0.38. Good.
- Look target lerp with alpha 0.4.
- At launch before chase, desired low position fixed. Use camera.position lerp to low (stable). Look target rocket center lerp. Once chase, desired chase. Good.
- Need transition: use chaseActive when alt > 80. Set desired. With alpha ~0.38, camera moves. Fine.

- Rocket group quaternion orientation: if pitch is small at t<10. Good.

- Visual rocket position: `rocketGroup.position.set(0, s.alt + 1.2, sim.horizontalPosition());` The local base y=0. The rocket bottom at y=alt+1.2. Physics alt 0 at pad. Good.
- Trail points: Should trail be rocket world points. Physics adds y=alt (not visual +1.2). Fine. Contrails line from physics points. Could be offset +1.2? Use trail points. Good.

- Need camera look at rocket center. Rocket center world y = alt+1.2 + axis*35. Good.

- Earth visibility: `earth.visible = s.alt > 12000;` At 12km, Earth sphere might show but local terrain still. Its surface at -1.4; it would cover local terrain? Maybe visible sphere could occlude ground plane behind. Since sphere is at y=-1.4, and local land at -1.2, sphere is below land by 0.2; land visible above. At high altitudes, local land plane 12km wide might be visible overlay. Earth sphere around, okay. But if sphere visible at 12km, its color may conflict with local ocean/land. Maybe set visible >25000. The "curve of Earth" mostly near 100km. Use >30000. At 30km, local terrain still. At 100km, earth sphere obvious. Good. At 30km, local land plane extends 12km; not enough. Earth sphere fills. The local ocean plane 30km wide might overlap. We can hide local terrain/ocean/buildings when alt > 40000? But then coast not seen? Hmm. At high Earth sphere has texture. Could fade. But no. Keep.

- Need atmosphere scattering in sky. Own shader.

- Need camera view of coast/curve. At chase camera above rocket looking at it, with camera below/behind rocket. Actually camera is below rocket (behind along -axis), looking up? Wait chase camera position = rocketBase - axis*45 + side*28. Since axis up, camera is 45m below rocket base (which is at altitude). At altitude 100km, camera y = 100km - 45 + 1.2, looking at rocket center at alt+35. So camera looks upward at rocket, not downward at Earth. To see coast, camera should be behind and slightly above or side, but looking at rocket; the background could be sky, not Earth. We want see coast, curve of Earth and then space from near rocket. If camera is below rocket looking up, Earth is below behind camera, not visible. Better chase camera should be slightly above/side looking at rocket, with Earth below in background? A chase plane often behind and slightly above rocket, looking forward/at rocket; Earth below fills background. Let's set camera position = rocketCenter - axis*50 + side*25 + up*20? Actually if camera is behind rocket and slightly above center, looking at rocket center, Earth below is behind? The camera's view direction toward rocket; rocket center is at same altitude or slightly above. The Earth below would be in lower part of frame if camera tilted down? If camera is above and looking at rocket center, the line of sight is downward relative to horizon? Let's think: camera at rocket center + side*30 + axis*20 (above); looking at rocket center. View direction is downward. Earth below fills lower background. But camera distance sqrt(30²+20²)=36, within 100. But rocket body extends along axis; camera maybe above, sees rocket and Earth below. Good. However the plume extends downward, so Earth behind plume. Good.
- Chase desired: camera = rocketCenter + side*35 + up*? Actually center world = base+axis*35. Camera = center + side*30 - axis*20? If -axis*20, camera below center, looking up, Earth not visible. We want camera slightly above center and behind: camera = center - axis*35? Wait axis points from rocket base to nose, up. "Behind" along flight direction? Rocket travels horizontally +z due pitch; rocket axis is tilted toward +z. The camera behind along -axis would be below/behind relative to rocket. A chase plane could be behind and slightly above. Let's choose camera = rocketBase + axis*50 (above mid) + side*25 + maybe backward along -flight direction. But camera above rocket looking down at rocket; Earth below visible. At launch, low camera below looking up. At chase, camera should be close (within 100m) to rocket; positions above rocket at +axis*80? distance 80. Then looking at rocket center, camera looks down. It shows rocket and Earth below. Good.
Need include plume, rocket, view of coast. Camera above rocket maybe sees rocket from above; plume below. It might see Earth. But if camera is above rocket, it looks at rocket center, the Earth behind below. Good. "like a chase plane" usually behind, not above. We can use behind+above: camera = rocketBase - velocityDir*? Hmm rocket axis is flight direction due gravity turn. The rocket tilts toward +z; local axis points along thrust direction, which is up+horizontal. Camera behind along -axis is below/behind rocket, likely looking up. If we want Earth visible, camera slightly above rocket. Let's use camera = rocketCenter + side*25 + axis*15? Distance 29. But then very close, rocket fills frame. We want within 100m. Maybe camera = rocketBase + axis*60 + side*30 + backward? Rocket base at altitude. This is 60m above base (near nose) and 30 lateral, distance 67. Looking at rocket center (35 above base): view down. It sees rocket from above side. Good. At high altitude, Earth below. At low, chase only after 80m, camera above rocket. Good. The plume extends downward from base; camera above sees plume beyond? It looks at center, plume below behind? It might be visible. Fine.
Alternatively camera = rocketCenter - axis*50 + side*35 would be below center and look up. Not Earth. So use above.

- For the initial low camera, we want looking up at liftoff; camera y=8, target rocket center y=36, yes.
- Chase camera: `const desiredChase = rocketBase.clone().addScaledVector(axis, 55).addScaledVector(side, 32);` This is 55m above base, side 32; distance to center (base+axis*35) = axis*20 + side*32 => 37.6m. Very close. Within 100. But rocket length 70; camera near nose. Might see rocket. Maybe too close. Use axis*85 + side*35: distance to center = axis*50+side35 = 61m. Camera above nose, seeing rocket from above. Good. It may be just above nose (85 vs nose 70) and to side. Looks at center, views down. Earth below. Nice. At high altitude, camera also at rocket altitude+85. Earth horizon. But looking down at rocket center, Earth fills lower. Fine.
- But camera above rocket might not see the plume (under rocket) well. It can see plume extending down; yes from above side, some.
- Maybe set desired chase = rocketBase + axis*45 + side*55 + backward? Distance to center = axis*10 + side55 = 56m. More side, sees side profile and plume. Earth below. Use side*55, axis*45. Good. Camera at 45 above base, side 55; center 35 above base; so view slightly down and side. Distance 56. Nice. Within 100. The rocket occupies central. This is a close chase. Use `desiredChase = rocketBase.clone().addScaledVector(axis, 40).addScaledVector(side, 55);` Distance to center sqrt(5^2+55^2)=55.2. Good. At pitch, axis tilted; side remains x. Camera to the side (x positive). Earth below. Use this.
- At very high, side view from 55m. Good.

- Need look target maybe rocket center + velocity? Looking at center. Fine.

- Camera near/far; update aspect. On resize:
```
camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(...); composer.setSize(...); smokeMat.uniforms.uProjScale.value = (window.innerHeight * renderer.getPixelRatio()?) / ... 
```
Careful: renderer.setPixelRatio and setSize. Drawing buffer height = window.innerHeight * pixelRatio. gl_PointSize is in physical pixels? Yes gl_PointSize is device pixels. The projection scale should use drawingBufferHeight / (2*tan(fov/2)). Use `renderer.domElement.height` (canvas.height) after setSize. `renderer.domElement.height` includes pixel ratio. So uProjScale = renderer.domElement.height / (2 * Math.tan(fov*P?)). Good.
`composer.setSize(window.innerWidth, window.innerHeight)`. UnrealBloom resolution? Composer uses. Good.

- Need overlay; set text. Use `missionEl`.

- Need pause? Could add keyboard `p` toggles paused? Not required but nice. Add event `if(event.key==='p'){ rocketSim.paused=!rocketSim.paused; }`. Also overlay show "PAUSED" maybe. Not necessary. Could include. No harm. But not required. Maybe add a pause button? no.
- Keys 1,2,3. On reset, user choice null. Update button states each frame. Need buttons. Use `document.createElement('button')`. Set text "×1", "×10", "×30". Styles. Event listeners. `button.addEventListener('click', () => { rocketSim.setSpeedChoice(n); })`.

- Need maybe no external assets: all procedural.

- Need create ground, ocean, buildings.

Let's detail visual functions.

`createConcreteTexture`: use `ctx` etc. Need `CanvasTexture` wrap, anisotropy maybe.
```
function makeTexture(width:number,height:number,draw:(ctx:CanvasRenderingContext2D,w:number,h:number)=>void, repeatX=1, repeatY=1): THREE.CanvasTexture {
 const canvas = document.createElement('canvas');
 canvas.width = width; canvas.height = height;
 const ctx = canvas.getContext('2d');
 if (!ctx) throw new Error('2d context unavailable');
 draw(ctx,width,height);
 const tex = new THREE.CanvasTexture(canvas);
 tex.colorSpace = THREE.SRGBColorSpace;
 tex.wrapS = THREE.RepeatWrapping;
 tex.wrapT = THREE.RepeatWrapping;
 tex.repeat.set(repeatX, repeatY);
 tex.anisotropy = 8; // renderer.capabilities.getMaxAnisotropy? Could set 8, but if max lower? Three clamps? It doesn't. Use renderer.capabilities.getMaxAnisotropy().
 return tex;
}
```
Need texture repeat for smoke should be clamp not repeat. Could create smoke texture separately or set wrap clamp after. Fine.
For rocket texture, wrapS repeat, wrapT clamp. Could use makeTexture then set wrapT clamp.
Need `texture.anisotropy = renderer.capabilities.getMaxAnisotropy()` after renderer created. Since helper called after renderer. But maybe texture functions before renderer? We create renderer first. Good.

Could create `makeCanvasTexture(width,height, draw, wrapS, wrapT, repeatX, repeatY)`.

`drawConcrete(ctx,w,h)`:
```
ctx.fillStyle='#b9b5aa'; fillRect
for i 0..40000: random gray pixel? Use small fillRect 1x1 with rgba.
for i=0..20: draw cracks with stroke gray/brown.
for slab lines: strokeStyle rgba(60,60,60,0.3), lineWidth 2; vertical/horizontal every 64? 
```
Need keep texture seamless? Not necessary. Repeat will show seam maybe. Add slab grid; seams fine.

Ground texture:
```
fill #4f5a36; random speckles 60000 with greens/browns; draw patches.
```
Ocean texture:
```
fill #174c6e; random horizontal light blue streaks.
```
Markings texture:
```
ctx.fillStyle='#f5f5f5'; fillRect(0,0,w,h);
ctx.strokeStyle='rgba(0,0,0,0.12)'; panel lines
ctx.fillStyle='#cccccc'; fillRect maybe darker bands? but body already.
flag at x=w*0.42,y=h*0.25 width 100 height 60: draw stripes; blue canton; stars.
Text: ctx.fillStyle='#1b1b1b'; ctx.font='bold 36px Arial'; ctx.fillText('SPACEX', 80, h*0.55); maybe rotate? Not.
ctx.fillStyle='#333'; ctx.font='bold 24px Arial'; ctx.fillText('FALCON 9', 80, h*0.62);
```
Need font not external. Good.

Smoke texture:
```
const c=128; const grad = ctx.createRadialGradient(64,64,0,64,64,64); grad.addColorStop(0,'rgba(255,255,255,0.95)'); ... addColorStop(0.45,'rgba(255,255,255,0.5)'); addColorStop(1,'rgba(255,255,255,0)'); fill.
```
Maybe add some noise/blob? Use radial gradient. Soft.

- Materials:
```
const concreteMat = new THREE.MeshStandardMaterial({map: concreteTex, roughness:0.9, metalness:0.0});
