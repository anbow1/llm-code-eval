We need answer with one TypeScript file. Need satisfy. Need think through implementation carefully compile strict.

Need create full Three.js scene with physics, rendering, etc. Need import addons: OrbitControls? maybe not needed but camera control. Sky addon maybe. EffectComposer, RenderPass, UnrealBloomPass. Use CanvasTexture procedural. Need no external assets.

Need expose __scene, __camera, __renderer, __ready, __rocket. Need renderer canvas appended. Need window resize. Animation loop delta.

Need physics object exactly:
window.__rocket = {
 reset(), step(dt), state(): { t, alt, vel, acc, pitch, speed }, trail: array points, paused
}
Need arrays same object on reset. Trail one per step() call (not per substep). Points rocket world positions? We can use local coordinate: x horizontal along pitch direction, y altitude, z lateral 0. Need coordinate convention. Scene: rocket at pad? Use world coordinates. Need trail visible. We can choose x horizontal east, y up, z 0. Rocket begins at y = pad height maybe 0? Alt is altitude above pad? Requirement alt (m), rocket cannot go below pad. "h altitude" for gravity. We can define altitude above pad, base y = 0? The rocket world position center? Trail point of rocket (maybe base). Need scene align. Simpler: world base y=0 ground. Rocket center at altitude + half height? But physics y altitude of base maybe. Rockets 70 m tall. The trail through rocket position. Need launch scene ground y=0.

Physics:
m0 550000, dry 220000, burn 200s. mass falls linearly from m0 to dry during burn. So m(t)=m0 - (m0-dry)*(t/200) for t<=200, else dry.
Thrust T = 1.3*m0*g0 = 7,014,? 550000*9.81=5,395,500; *1.3=7,014,150 N. Limited to 3*m*g0 and zero after burn. At liftoff weight 5.3955MN, thrust 7.014MN, net 1.61865 MN, acceleration 2.943 m/s² (0.3g). T limited 3*m*g0 at liftoff = 16.186MN, so no throttle initially. As mass drops, T fixed, acceleration grows. At t=200 mass dry 220000, thrust 7.014MN, weight 2.158MN, net 4.856MN /220k=22.1 m/s² > 3g? 3*m*g=6.474MN, thrust 7.014 > limit, so throttle to 3 m g. Need implement limit min(baseThrust, 3*m*g0?) Actually g(h) maybe use local g for limit? "limited to 3 * m * g0" use g0 constant per text. So if after ~? base T 7.014 > 3*220000*9.81=6.474MN, throttle. At t maybe m < 7.014/(3*9.81)=238,? kg? m=238k at t ~ (550-238)/(330/200)=189.1 s. So near end.

Pitch: 0 at liftoff; after 10s starts to grow, reaching ~0.5 rad at 150s, never decreases. Need model. Could piecewise: for t<=10 pitch=0; for t>10 pitch = 0.5 * (t-10)/(150-10) clamped? Reaches 0.5 at 150. "and it never decreases." So pitch = 0.5*smooth? Need at 10 0, at150 0.5. Use simple linear after 10 to 150, then 0.5 (never decreases). But gravity turn usually increasing. Could use maybe 0.5 * min((t-10)/140,1)^1.2? At 150 exactly 0.5. Requirement "about 0.5 rad at 150 s". Use linear exactly. But after 150 constant 0.5. Good.

Equations: vertical acceleration = T*cos(pitch)/m - g(h), horizontal acc = T*sin(pitch)/m. Integrate fixed substep <=0.02. Need velocity components vertical vy, horizontal vx. altitude h (vertical position above pad). Horizontal x. "net vertical acceleration acc" state acc. speed = sqrt(vx^2+vy^2). vel maybe vertical velocity? state fields: alt, vel (m/s), acc (net vertical acceleration), pitch, speed. Likely vel = vertical velocity? They specify state {t, alt, vel, acc, pitch, speed}. We can define vel as vertical velocity vy, speed as total. Could maybe vel = speed? But speed separate, so vel likely vertical velocity. We'll set vel = vy. Could include vx? no. Need make alt etc.

Rocket cannot go below pad: h=max(h,0), vy if h==0 and vy<0 set 0? At start before thrust? Thrust > weight so positive. But after burn and gravity if fall? It could impact eventually; clamp h>=0 and vy>=0? "cannot go below the pad" if h<=0 clamp and vertical velocity max(0). We'll implement.

Integration fixed substep at most 0.02, any dt. Use while remaining > 0. Need pitch and mass based on current t within substep? Simpler update with substep h. Use dtStep = min(0.02, remaining), then compute m at current t? Could use midpoint for realism. Use evaluate at t? Good enough.

Need step(dt) advances simulated time by dt, trail one per call. If paused? step should still advance? They say paused boolean (when true, render loop does not call step()). So step always works. reset empties trail keep same array object. trail array of {x,y,z} world points of rocket one per step() call. On reset, rocket on pad trail emptied. Then first step pushes one point. Need if dt=0 push? It says one per step call. We push current position after integration each call. If reset no point until step. Fine. Trail points world points of rocket. Need choose origin. We'll set rocket base world at x = h horizontal east? Actually world coords maybe x horizontal, y altitude, z=0. Need scene rocket at y = altitude + maybe rocket origin at base? If trail point of rocket maybe center? To align with rocket group position, use base of rocket at y=alt, x=horizontal. Rocket model group with origin at base? Build group of rocket centered? Need manage.

Let's define physics state: alt = base altitude above launch mount? The rocket on pad base at y = padTop? Let's have rocket world base y = padHeight + alt? If alt=0 on pad, base at pad height (~6m). But alt in state maybe altitude above ground/pad? Requirement alt (m). The rocket on pad, alt 0. For visual, ground y=0, pad slab height 2m, launch mount maybe 4m. Rocket base at pad top + mount height. But then alt 0 maps to base at 6m. As it flies, y = padBaseY + alt. Trail world points use this. Good. Need "rocket cannot go below pad" h>=0. We can clamp.

Mass and thrust:
const g0=9.81, Re=6371000, m0=550000, dry=220000, burn=200.
baseThrust = 1.3*m0*g0.
At substep, m = t<burn ? m0 - (m0-dry)*(t/burn) : dry.
g= g0 * (Re/(Re+h))^2.
Tbase = t<burn ? baseThrust : 0.
T = min(Tbase, 3*m*g0) maybe if m>0.
If h<0? clamp.
ax = T*sin(pitch)/m
ay = T*cos(pitch)/m - g
Integrate vx += ax*dt; vy += ay*dt; x += vx*dt; h += vy*dt; t += dt. Need if h<0 clamp.

At t=0 mass m0, T=7.014MN, net acc = 7.014/550k -9.81=12.753-9.81=2.943. Good.

Need playback speed. __rocket.state().speed returns current value. Need reset clears viewer choice. Viewer speed keys/buttons. The "speed is time scale. It is 1 for liftoff (t<10) and then 10, unless viewer chose a speed: keys 1,2,3 set x1,x10,x30. state().speed returns current value; reset() clears viewer's choice." Ambiguity: at t<10 speed 1; after 10 speed 10 default. But if viewer chose, use chosen. Reset clears choice -> auto. We need implement in __rocket maybe internal currentSpeed. state returns compute. But render loop needs multiply delta speed. The simulation object should have method speed? They only specified state().speed. Render loop can call state().speed each frame. Need viewer choice accessible. We can have internal chosenSpeed: number|null. reset sets null. Keys call setSpeed. Buttons call setSpeed. If chosen null: speed = t<10 ? 1 : 10. If chosen = chosen value, speed = chosen (even t<10? "unless viewer chose a speed" likely yes). reset clears.

Need include buttons and overlay in DOM. Since page no other HTML, create overlay divs/buttons. CSS can be injected via JS. Need keys 1,2,3. Need pause maybe? They specified paused boolean. Could add pause key? Not required but useful maybe space? Could add; not harm. Overlay show speed and mission data. Need update each frame.

Need rendering:
- Scene, camera PerspectiveCamera, renderer with antialias, shadows, toneMapping ACESFilmicToneMapping, outputColorSpace SRGB, physicallyCorrectLights? In newer three use renderer.useLegacyLights? Three r? Need no version. Use `renderer.toneMappingExposure = ...`. Need ensure tsc types. Addons imports.
- Sky: use `Sky` from 'three/addons/objects/Sky.js'; but sky altitude from rocket altitude? Sky addon has uniforms turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition. It doesn't directly model high-altitude blackness. Could use own shader sky sphere with altitude blending. Requirement "atmospheric scattering in sky e.g. Sky addon or own shader"; "Sky: from blue at ground to black at 100 km. Stars appear above about 70 km." Better implement custom sky shader gradient plus sun. Need physically plausible. Could use large sphere with ShaderMaterial using altitude uniform to blend. Need stars as Points visible opacity based on altitude. Need Earth curve? We can render actual Earth surface plane/horizon? At high altitude, maybe camera near rocket chasing; ground far below. Need scene up to 100+ km. Using local flat world with ground plane large maybe not curve. Could add Earth curvature? Requirement "view of coast, curve of the Earth and then space are seen from near rocket all the way up." Could approximate by creating huge sphere Earth? But rocket local coordinates and origin at pad, at 100km altitude, camera near rocket, looking downward should see curved Earth. Hard with flat ground. Maybe use a large sphere Earth centered below pad? But ground at y=0 flat needed for pad. Could have both local flat ground and distant curved horizon? We need realism. Simpler: keep local scene origin at pad, add huge Earth sphere of radius R (6,371,000) centered at (0, -R, 0) so its top at y=0. Ground local flat over small area? The sphere's surface near pad would be almost flat. But ground plane at y=0 might z-fight. We can use sphere Earth material with procedural texture. But the launch pad at local origin. At altitude 100 km, the sphere below will be visible with curvature. But if we also have a flat local ground plane at y=0 extending maybe 10km, from 100km it will look like a disk? Could hide local terrain after altitude > e.g. 20km or use sphere for far ground. Better: Use Earth sphere with radius R centered at y=-R; place pad, roads etc on top at y≈0. At local scale, the sphere surface is within millimeters, but a flat plane can sit just above. For high altitude, the flat plane would be visible as a square/disk if extends far. We can make local plane size 20km and fade? Or use a large circular ground disk? Hmm.

Alternative: Since camera near rocket, at 100km the ground sphere below should be visible. Use Earth sphere with textured green/blue/ocean. Add local terrain detail as a flat plane 4km x 4km at y=0. The Earth sphere top at y=0 exactly; plane slightly above 0.05 could z-fight but okay. At altitude, flat plane appears as rectangle patch. Could fade out local terrain beyond altitude 15km by opacity? But ground plane material can be transparent and fade. Roads/buildings fade? The rocket group at high altitude, camera near it; if local terrain hidden, only Earth sphere shows. Need pad? At high altitude not relevant. We can set objects `visible` based on altitude? But scene still ground sphere. Could show local objects until altitude > 20 km, then hide. However when moving up, local terrain scale becomes tiny; if visible maybe fine. Need maybe use LOD? Use fog/aerial perspective.

Need "Flat land with green scrub vegetation, Atlantic Ocean on horizon behind pad, roads and low buildings around it, pale hazy sky near horizon". We can create a ground plane (e.g., 4000x4000) with procedural texture green/brown, ocean plane? Since ocean horizon behind pad. Need orient: pad at near coast, ocean toward -z maybe. Add large ocean plane for z < -500? But flat plane. Or use one large ground plane with material texture that has ocean on one half? Better model:
- Land: large plane 6000x3000 with procedural canvas texture green scrub. Centered maybe z=1000? Ocean plane 20000x20000 at y=-0.5? Actually land on positive z, ocean negative z. Use a huge ocean plane at y=0.1 with blue material, then land plane at y=0.2 covering z >= -200? But from high altitude maybe. Or create terrain plane with shader texture mixing ocean? Simpler: land plane size 6000x6000 at y=0; ocean plane size 30000x30000 at y=-0.2; land plane covers near area, ocean visible beyond. Horizon ocean at -? If ground plane centered at (0,0,0), ocean only outside land edges. Pad near coast: put land rectangle from z=-1000 to +4000? Ocean plane fills rest. Need background horizon behind pad; camera low looking up; ocean maybe not visible due camera looking up, but at some times maybe. Requirement setting, not necessarily initial view. Add ocean.

Could use sphere Earth for curvature plus local planes. Maybe keep flat local world. At high altitude, to see curve, add huge Earth sphere and hide local ground. Need coordinate. Let's design:
- Earth sphere radius R=6,371,000, center (0, -R, 0). Surface at y=0. Material with procedural texture? Use MeshStandardMaterial color maybe blue-green, roughness. At high altitude, camera near rocket at y=alt (plus), looking down: sphere visible below. But it extends huge. Need texture maybe canvas with land/ocean? Could create a CanvasTexture for Earth albedo: blue with green patches. But sphere UV. Since only small local area, maybe uniform green with blue ocean? Hmm. We can use MeshPhongMaterial color 0x2a6f4a with roughness. But need ocean horizon. Maybe use custom shader on local ground.

Could build Earth sphere with vertex colors based on UV? Use CanvasTexture 1024x512 with blue base and green/brown patches for Florida/Atlantic. But no true map. Could create a canvas texture with blue base and green/beige patches for Florida/Atlantic. But no external. Good. At high altitude, looks like Earth. But local pad region must align with green. We can accept.

However if Earth sphere radius 6,371 km, adding shadows? It may cast shadows? Not needed. The local ground at y=0 on top. Need avoid z-fighting: local ground plane y=0.5 maybe. The Earth sphere top at 0, but if plane is at 0.5 and size 5000, the sphere curves down by (x^2)/(2R) ~ for 5km, 2m. Plane at 0.5 may intersect. Fine. Could just not include Earth sphere near until altitude > 20km, then hide local. But switching visible causes pop. Maybe local objects remain but at high altitude small. The earth sphere below with local plane as patch may look okay. We can position local plane slightly above sphere and size 3000, okay.

Need lighting:
- DirectionalLight sun with shadows. Sun position maybe from east. Use target. Shadow camera large for pad. Use high shadow map 2048. At high altitude, shadows not maybe. We can update shadow camera? Simpler keep sun directional, shadows on local pad. At high altitude ground shadows not critical. If camera near rocket, directional light works. Need maybe ambient/hemisphere.
- Sky: shader sphere with uniforms altitude, sun direction. Need background. Use scene.background? A sky mesh huge. Or use fragment shader on BackSide sphere radius maybe 100000? But camera moves to 100km, needs sky sphere radius > 100km maybe 500000. Use big sphere at camera? Could update sky.position to camera each frame. Better use `scene.background` as a shader? Three supports background only color/texture/cubemap. Use sky sphere centered at camera each frame so it follows. Radius e.g. 400000 > 100km. DepthWrite false, BackSide. Shader gradient: bottom horizon haze, top black depending altitude. Need sun disc maybe. Stars are separate Points attached to camera? Need stars at altitudes. Could create starfield Points on large sphere radius 300000 centered at camera each frame or scene? At high altitude, rotate? Use a Points object with random positions on sphere radius 250000; update position to camera each frame? Then parallax none. Fine. Fade opacity with altitude (smoothstep 70km..100km). Material transparent, depthWrite false. Need stars visible above 70, clearly above100. Use opacity = smoothstep(70000,100000,alt). At 100 =1. Maybe set >100.

Need sky shader: Use altitude uniform alt km. Fragment based on normalized view direction vWorldDir from vertex? In sphere, `vWorldPosition = (modelMatrix * vec4(position,1)).xyz;` Then dir = normalize(vWorldPosition - cameraPosition). But sky centered at camera, camera position changes. Need sky.position = camera.position each frame, so dir = normalize(vWorldPosition - cameraPosition). Shader can use `vWorldPosition` and `cameraPosition`. Use varying. Need sun direction uniform. Compute skyColor = mix(horizonColor, zenithColor, pow(max(dir.y,0), etc)). Altitude factor: at high altitude zenith black. We can interpolate based on altitude. At ground: horizon pale haze, zenith blue. At 100km: zenith black, horizon perhaps dark blue. Use `float space = smoothstep(0.0, 100000.0, altitude);` Need maybe below 70 still blue. We'll do:
- sky zenith ground color vec3(0.15,0.35,0.75), high vec3(0.0,0.0,0.02)
- horizon ground vec3(0.65,0.78,0.9), high vec3(0.05,0.1,0.2)
- mix by altitude smoothstep(0,100000).
- Add sun glow near sunDir maybe.
- Add haze near horizon.

Need aerial perspective: Use fog? `scene.fog = new THREE.FogExp2(0xaecbe0, 0.00008);` But at high altitude, fog shouldn't obscure sky? Fog applies to scene objects. Ground sphere? Could use fog with density adjusted by altitude. At high altitude fog less. Use Exponential fog density 0.00005 at ground, 0 at high. But FogExp2 density mutable. At high altitude, distant objects paler and bluer. Could use linear fog maybe. Haze. Need use fog for local scene. At high altitude, Earth sphere not fogged? Fog would make it pale blue, okay. But sky mesh not fogged? Shader doesn't use fog. Fine. Update fog density based on altitude: `fog.density = THREE.MathUtils.lerp(0.00008, 0.0, smoothstep(0,100000,alt))`. Also maybe fog color from pale blue to dark. Good.

Need bloom. Use EffectComposer with RenderPass and UnrealBloomPass. Need import `EffectComposer`, `RenderPass`, `UnrealBloomPass`. Need handle resize composer. Need `composer.setSize`. Use output pass? In newer Three, with tone mapping ACES, RenderPass into composer and bloom, then maybe OutputPass to handle tone mapping/output color space. Without OutputPass in recent versions, color might be off. Add `OutputPass` from 'three/addons/postprocessing/OutputPass.js'. Need check addon exists in `three/addons/postprocessing/OutputPass.js`. Yes. Use composer = new EffectComposer(renderer); composer.addPass(new RenderPass(scene,camera)); bloom = new UnrealBloomPass(new THREE.Vector2(width,height), 0.8, 0.6, 0.8); composer.addPass(bloom); composer.addPass(new OutputPass()); renderer.toneMapping = ACES; composer render. Note OutputPass handles tone mapping and color space. It may set toneMapping? In examples, renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = SRGBColorSpace; OutputPass. Good.

Need no external assets. Procedural canvas textures:
- concrete texture via canvas: noise, cracks, gray.
- ground/vegetation texture: green/brown noise, maybe use CanvasTexture repeated.
- rocket markings: canvas texture with US flag and "SPACEX" lettering? Falcon-9-like not necessarily exact. Need flag and lettering. Could draw American flag with rectangles and stars simplified, and "FALCON" / "SPACEX". Need map on rocket body. A cylinder UV maps around; can create texture 1024x512 with white background, flag and text. But map all around may repeat? Cylinder has one wrap. Good. Use MeshStandardMaterial with map. Need body white with visible interstage and darker band: separate cylinder segments or use texture? Build rocket group with:
  - engine section lower: cylinder radius 1.85, height 8, color dark gray, plus 9 nozzles (cones/cylinders) at bottom.
  - first stage tank: cylinder radius 1.85, height ~42, white map with flag/lettering. "about 70m tall, 3.7m diameter." Falcon 9 total 70m. Build: engine section 7m, first stage body 42m, interstage 4m, second stage 10m, fairing 7m = 70. Need origin at base. Use cylinder geometry along y. Cylinder centered, so position at base+height/2.
  - interstage darker black band around y=49? Use cylinder segment colored dark.
  - second stage white 10m.
  - fairing: use cylinder + cone/lathe? Need nose fairing, maybe a cone (CylinderGeometry radiusTop=0 radiusBottom=1.85 height=8) on top. Actually fairing is ogive; use Sphere? Could use LatheGeometry for nose cone profile. Need physics materials.
  - markings via canvas texture on first stage. Could apply to body with map. Need lettering maybe vertical. Use texture with white background, flag at upper left, "SPACEX" vertical? Cylinder wraps, text may be stretched. Use CanvasTexture with e.g. 1024x1024, white background, flag and "FALCON 9" horizontally; map repeat? It will wrap. Need ensure not too distorted: texture width corresponds circumference ~11.6m, height 42m, aspect ratio 1024x512? The mapping stretches. Could set map.repeat? Better use a decal? Simpler: use map on body but mostly white. The flag/lettering may be visible from one side. Accept.
  - Engine nozzles: create 9 cones (CylinderGeometry top radius 0.4 bottom 0.7? Actually nozzle wider at bottom). Use Cone? Need orientation. CylinderGeometry(0.7,0.4,1.5,16,1,true), position. Need maybe MeshStandardMaterial dark metal. Add subtle.

Rocket orientation: The rocket pitches. Physics has pitch angle from vertical. Our rocket group is built vertical along +Y with base at y=0. To pitch, rotate around z axis? If pitch is angle from vertical in x direction: group.rotation.z = -pitch? A positive rotation.z rotates +Y toward -X? Let's see rotation around Z: local y axis transforms to (-sinθ, cosθ,0) for rotation θ? Actually rotation matrix z: x'=cosθ x - sinθ y; y'=sinθ x + cosθ y. A local up (0,1) -> (-sinθ, cosθ). So rotation.z = -pitch makes local up -> (sin(pitch), cos(pitch)), i.e. positive x. Use group.rotation.z = -pitch. Physics vy=cos, vx=sin. Good. Group position x = horizontal, y = baseY+alt. Rocket base origin. Trail point should be at world position of rocket maybe base or center. Use base point? The trail should be behind rocket. If trail point at rocket base, the line attaches to bottom. Visual contrail behind rocket maybe plume. They say trail array world points of the rocket, one per step call. Use center? Hmm "world points of the rocket" could be position. We'll set trail point to rocket center? For contrail we can draw points at base + group offset maybe. If trail is base positions, as rocket pitches, contrail line follows base. Fine. But visually need contrail behind rocket, draw from trail points. Use trail points at rocket base. Need draw line with BufferGeometry dynamic. Use Line with LineBasicMaterial transparent white. But 100km thin line? Use points? A `Line` with positions. For one per step, potentially 1000s. Need update geometry. Could use BufferGeometry setDrawRange and attributes. Preallocate large array? Since array trails can be long. We can allocate dynamic maybe 20000. Or use Line2? No. Simpler create an array of Vector3 and line geometry update from trail each frame? Performance okay up to few thousand. But step per frame at speed up to 30, total flight maybe ~300s sim /60fps * speed? Hmm if speed 30, flight in 10s real, 600 frames; trail points maybe 600. Fine. At x1 maybe 18000 frames, too many but okay maybe. Need handle memory. Preallocate 20000. Use BufferGeometry with position attribute max 50000, drawRange. Update each frame. Trail array holds {x,y,z}. We can build positions from trail each frame, perhaps every frame. Use `geometry.setDrawRange(0, count)`. Use Float32Array of max maybe 50000*3. If trail > max, keep last? Requirement trail array keeps all. Rendering if > max, update last max? Could set max = 100000. Fine. Or use dynamic `BufferAttribute` and allocate based on trail length when needed. But simpler: create `Float32Array(maxTrailPoints*3)`, max 20000. But if trail array longer, use only last max? The visible contrail from trail points all the way. Fine maybe. Could set max 50000. Memory okay.

Contrail: The flame plume and steam.

Rocket plume:
- Use custom shader material on a cone/cylinder maybe. Need blinding white-yellow core fading to orange, Mach diamonds, flicker. Use several meshes:
  - Core plume: cone oriented downward from nozzle. Since rocket group base origin at bottom, plume should extend from base downward (negative y local). As rocket pitches, plume rotates with group. Add to rocket group at y=0? Actually engine section at bottom y=0..7, nozzles at y ~0.5. Plume from nozzles downward. Add a cone with apex? Use `ConeGeometry(radius, height, 32, 1, true)` with base? Three cone centered with tip at +height/2? ConeGeometry has tip at top? Actually ConeGeometry is CylinderGeometry(0, radius, height), tip at +y. Need plume wide at bottom, narrow at nozzle. Use CylinderGeometry(topRadius = 1.0, bottomRadius = 5, height = 30, radialSegments, openEnded=true). Position y = -height/2 - 1? If group origin base, plume below y negative. Material additive shader or MeshBasicMaterial. Need flicker via light and scale. Shader with time uniform, fade. Use additive blending, transparent, depthWrite false, side DoubleSide. Color gradient by local y. Need mach diamonds: in shader use sin pattern along length. Could implement custom ShaderMaterial for plume. Need compile? Use GLSL. Use `uniform float time; uniform float throttle; varying vUv;` Compute alpha = smoothstep on uv x? For cylinder uv: x around circumference, y along height. Use radial distance? Easier use vUv.y from 0 bottom? CylinderGeometry UV. Use color mix: white at top near nozzle (uv.y=1?) to orange at bottom. Need know orientation: CylinderGeometry centered at y=0 with top +h/2, bottom -h/2. If position y = -height/2 - something, the nozzle at top (local y=0) is top of cylinder? Top radius small at y=+h/2. We want narrow at nozzle (top), wide at bottom. So topRadius=1.2, bottomRadius=6? Wait CylinderGeometry(radiusTop, radiusBottom, height). If we position cylinder with top at y=0, bottom at y=-height, then radiusTop small, radiusBottom large. Good. Set position y = -height/2, so top at y=0, bottom at -height. UV v=0 at bottom? In CylinderGeometry, uv.y maybe from 0 at bottom to 1 at top. So color at v=1 near nozzle white, v=0 bottom orange. Use mix(orange, white, pow(vUv.y, 2)). Add mach diamonds: `float md = pow(0.5+0.5*sin((vUv.y*40.0 - time*20.0)), 8.0)` near top? Add. Alpha = smoothstep(0.0,0.1,vUv.y)? Need not too transparent. Use additive.

Need scale plume grows longer/wider as air thins. Update mesh scale based on altitude: scaleY = 1 + alt/50000 maybe up to 4; scaleXZ = 1 + alt/100000. Also opacity/throttle. After burn no plume, only maybe small. Need flame light flicker: PointLight at nozzles with intensity flicker; color orange; decay 2. Need update position? Attach to rocket group at base. Light local. At high altitude, intensity still. Could add one point light in group. It lights pad and rocket at liftoff. At altitude, less relevant. Note PointLight shadow? no.

Smoke/steam:
- Build particle clouds with many sprites. Need soft volumetric. Use many Sprite with CanvasTexture radial gradient soft white. Could use Points with ShaderMaterial and custom soft circle; but sprites easier. Need particles that roll sideways out of flame trench along ground then rise. We can create a smoke system with arrays of particles, each Sprite with material clone? 200 sprites with one shared material? Sprite material with map, transparent, depthWrite false. Need size and opacity per particle. Can't set opacity per sprite with shared material; clone for each (expensive but fine). Or use Points with per-particle size and custom shader. Better performance and soft. Create a single Points object with BufferGeometry attributes position, size, alpha, seed. Custom ShaderMaterial with texture? We can generate a radial gradient canvas texture and use PointsMaterial? PointsMaterial supports size but no per-point size/alpha; use custom shader with gl_PointCoord. Could implement smoke as `Points` with shader that draws soft circle using `gl_PointCoord`, varying alpha. Need per-particle size and opacity. Use BufferGeometry with attributes `size`, `opacity`. Vertex shader sets gl_PointSize = size * something based on distance? Need perspective size: `gl_PointSize = size * (300.0 / -mvPosition.z)`? Use world units. For point size, choose px. We can set size attribute in pixels? Simpler: create Sprite particles with individual materials to have soft texture and size/opacity. 300 sprites okay. But updating 300 materials each frame maybe okay. Or use InstancedMesh? Soft billboards with sprites. Let's use Points with shader for smoke/steam. Need per-particle alpha; good.

Create a smoke particle system:
- Preallocate max 600 particles? Use arrays of position, velocity, age, life, size, seed. For each particle create attributes. Use `THREE.Points` with BufferGeometry. Material ShaderMaterial:
  vertex: attribute float size; attribute float alpha; varying float vAlpha; varying vec3 vColor? We can set color uniform. gl_PointSize = size * (300.0 / -mvPosition.z); maybe size in world? Need if camera near, sizes. Let's set `size` attribute as world size (m) and compute gl_PointSize = size * (projectionMatrix[1][1] * viewportHeight? Hmm). In vertex shader, standard point size scaling: `gl_PointSize = size * (500.0 / -mvPosition.z);` where size attribute precomputed. But need uniform `pixelRatio` and viewport. Simpler: use `gl_PointSize = size * (300.0 / max(1.0, -mvPosition.z));` and set size attribute values around 50-200? At distance 100m, gl_PointSize= size*3? Could tune. Actually point size in pixels = sizeWorld * (height/2) / (-mvPosition.z * tan(fov/2))? We can compute uniform scale `pointScale = window.innerHeight * 0.5 / Math.tan(fov/2)`. Then gl_PointSize = size * pointScale / -mvPosition.z. We can set uniform uPixelScale updated on resize. Use `gl_PointSize = size * uPixelScale / max(0.1, -mvPosition.z);` size attribute in meters. Good. Need clamp to avoid huge. `gl_PointSize = clamp(..., 1.0, 256.0);` But large clouds near camera could exceed. Fine.

Fragment: use soft radial alpha: `float d = length(gl_PointCoord - 0.5)*2.0; float a = smoothstep(1.0,0.0,d); a = pow(a,1.5)*vAlpha;` color white-gray. Use normal blending or additive? Steam white, use NormalBlending. For glow perhaps. Add slight color per particle? Could pass vColor. Use uniform color. But smoke should vary. Maybe attribute `tint` or compute by seed. Use varying vColor from vertex with attribute color. Add color attribute vec3. Then material vertexColors? Custom shader. We'll set varying vColor. Fragment `gl_FragColor = vec4(vColor, a);`. Use transparent, depthWrite false, blending Normal. Sort? Points not sorted; okay. Could use `alphaTest`? no.

Need simulate smoke:
- On liftoff (t< maybe 20), spawn smoke particles near flame trench, rolling sideways out. Since render loop calls rocket.step; we can update smoke based on rocket state. Need particle system update with delta real or simulated? Use simulation time? We can use `dtSim` from render loop (delta * speed) for smoke? The smoke should move in real time? At speed x30, the smoke maybe fast. Since playback speed, probably use simulated time for rocket; smoke visible maybe real-time? For visual consistency, use dt scaled by speed but clamp. Maybe update smoke using `Math.min(dtReal * speed, 0.1)`? Hmm. We can base smoke on rocket t and spawn as sim advances. At x30, smoke would appear quickly; okay. Use simulation time for particle motion too. But render loop may be smoother. We'll pass `simDt = dt * speed` to smoke update. Cap substep maybe 0.1 for smoke to avoid jumps. At high speed, smoke motion fast. Fine.

Smoke spawn:
- During first ~8-20s (t<25) and altitude < maybe 300m, spawn steam/smoke at ground around flame trench. Need flame trench. Pad concrete with a rectangular flame trench (hole/trench) maybe dark. Create pad slab with box, trench cut? Can't carve. Use dark box recessed? Create pad as large concrete slab with a dark trench opening: a box slightly above? We can make pad with two concrete sides and a trench gap. Simpler: pad base at y=0.5, size 40x30, center x=0,z=0. Add a dark rectangular trench (box) at center with dimensions 10x2x20 maybe, color dark, y=0.1. Rocket at x=0, z=0. Trench below. Smoke spawn from trench sides. Add walls. Need launch tower next to rocket: lattice tower 80m tall at x=-15? Build with cylinders/boxes. Use procedural lattice: create vertical legs and cross braces. Use `THREE.LineSegments`? For lattice tower, use thin cylinders? Many meshes. Could build group with 4 legs (BoxGeometry 0.4x1x0.4) and cross braces using `CylinderGeometry` oriented between points. Need function `makeBeam(start, end, radius, material)`. Use CylinderGeometry aligned y then quaternion. For performance, many beams ~100, okay. Tower at x=-8? If rocket at 0, tower next to it. Height 85m. Use two levels, cross braces. Add umbilical arm? Good.
- Lightning masts around pad: 4 tall lattice masts (maybe 100m) at corners. Use similar lattice or simple cylinders with cross braces. Need tall. Build 3-4 masts around pad radius 35m. Use gray material.

Need roads/buildings:
- Low buildings around pad: boxes with roof, windows maybe. Use MeshStandardMaterial gray/white. Place at distances 50-300m.
- Roads: dark gray strips/planes on ground. Use planes with asphalt material. Simple rectangles. Add road markings? optional.

Need ground texture and vegetation:
- Procedural canvas texture green/brown noise. Use PlaneGeometry large, rotate -PI/2. Material MeshStandardMaterial with map, roughness. Repeat.
- Add vegetation: maybe many low bushes as InstancedMesh cones/spheres? Need scrub vegetation. Use e.g. 1000 simple low-poly bushes (IcosahedronGeometry) with green material, positions random around pad, scale varied. Use InstancedMesh for performance. Need avoid on pad/ocean. Could use 500 instances. Good.
- Ocean: plane large blue with material roughness maybe. Use MeshStandardMaterial color 0x1b4f6b, metalness 0.1, roughness 0.2. Position y=-0.1, z=-3000? Need coast direction. Let's set ocean plane centered z=-4000, size 20000x8000, y=0.0. Land plane centered z=2000? But plane size 6000x6000, covers z=-1000..5000. Ocean visible beyond. Hmm camera at pad z=0 looking maybe up; no issue. Need horizon. Could put ocean plane covering entire world under land? Use ocean plane large 50000x50000 y=-0.5, land plane 5000x5000 y=0.2. Then ocean visible beyond land edges and horizon in most directions, but Florida land should extend to horizon. Better have land plane huge with texture that includes ocean near negative z? Hmm.

Maybe use a single procedural terrain texture applied to a huge plane with ocean strip along z negative? Use canvas with green land and blue ocean gradient? But from ground, horizon maybe. Simpler: create ground plane 4000x4000 land at y=0; ocean plane 8000x8000 at y=-0.3, so land covers center, ocean visible beyond. That gives coast along all edges, not realistic but okay. "Atlantic Ocean on the horizon behind the pad" maybe put ocean plane only on -z side: land plane 4000x4000 centered z=1000; ocean plane 20000x8000 centered z=-5000. But land plane covers center; ocean behind. Add coastline strip. Roads/buildings around pad. Good enough. But at high altitude, local flat ground patch may look weird. Need Earth sphere.

Let's design coordinate:
- Pad center at (0,0,0). Rocket at (0, pad top + base offset, 0).
- Ocean toward -z (behind pad when camera low from south? Camera at z=80 looking toward pad? If camera at (50, 30, 120) looking at rocket, ocean -z behind? Actually camera at +z looking toward -z, ocean beyond pad at -z appears behind. Good.)
- Land plane extends maybe x ±3000, z from -500 to +6000? Ocean plane extends -z beyond -500. Use land plane 6000x6000 centered z=2500, so z range -500..5500. Ocean plane 30000x30000 centered z=-8000? It will be visible beyond z<-500. Ocean plane y=-0.2. The land plane at y=0.0 covers. Good. But Earth sphere below? If earth sphere radius R, local ground is a patch. Fine.
- At high altitude, local land/ocean planes are small; Earth sphere with procedural texture should be visible. We can keep both.

Need Earth sphere: radius R, centered at (0,-R,0), with material. Use MeshStandardMaterial? At high altitude, no need shadows. It could be huge and foggy. Need texture. Create canvas 1024x512 with ocean blue and land green/brown patches. But sphere around center at pad: UV mapping? The top of sphere (local y=0) corresponds to some UV? SphereGeometry maps UV; the top is pole. We can orient so Florida near top? Hard. Simpler use uniform MeshPhongMaterial color 0x2b5a4a. But to show ocean, use texture with blue base and green patches. The top of sphere at local y=0 is near UV v=0? Actually SphereGeometry radius 1, phiStart, thetaStart. The north pole at +y maps to v=0? Hard. But if texture has land patches, at top maybe random. We can create a texture with mostly green/blue; local region will show whatever. To ensure pad area green, we can assign a custom shader that colors based on world position? Maybe overkill. Use a large sphere with color 0x2e6b48 (green land) and add ocean plane? At high altitude, the sphere green all around. But requirement ocean horizon. Could add a spherical cap? Hmm.

Maybe use a sphere with vertex colors: define based on longitude/latitude? We can make the local area green, and a large ocean band. But camera near rocket at 100km mostly sees downward toward local area (Florida) and ocean east. Need orientation. We can create a sphere with shader that uses world position direction to create land/sea. For simplicity, use `MeshStandardMaterial` with CanvasTexture procedural: blue base with a large green landmass near top and smaller patches. At top of sphere? Need map the top. Let's compute sphere UV. THREE.SphereGeometry with default phiStart=0, phiLength=2π, thetaStart=0, thetaLength=π. The north pole at y=+radius corresponds theta=0, UV v = 0? In SphereGeometry code: `uv.y = 1 - (iy / heightSegments)`? Let me recall. SphereGeometry: vertices generated with `theta = thetaStart + v * thetaLength`, `phi = phiStart + u * phiLength`; x = -radius*cos(phi)*sin(theta), y = radius*cos(theta), z = radius*sin(phi)*sin(theta). UV = (u, 1 - v). So at north pole theta=0, v=0, uv.y=1. The top of sphere (y=+R) is v=1 (top row of texture). Our sphere centered at -R, the top point (y=0) is north pole, UV y=1. So texture top row matters. We can make canvas top row green land, lower rows blue ocean. At high altitude looking downward at local top, it will show top green. Good. Add ocean patches to sides. The sphere's top at y=0 is a single point; around it (Florida) will show green near top. Good. Use canvas 1024x512: top 20% green/beige, rest blue with some green/beige patches. But since sphere is huge and top pole, the local horizon at low altitude? The sphere surface near pad is almost flat; texture will be stretched. Good. Need not overthink.

Need horizon from high altitude: Earth sphere with texture, camera near rocket. Good.

Need stars: create Points. Use `BufferGeometry` with random positions on sphere radius 200000 around origin? Actually sky sphere follows camera, stars should follow camera too? If stars fixed at world positions, as rocket ascends 100km, parallax negligible. But if camera moves 100km, stars sphere radius 300000 centered at origin might shift. Better attach star field to camera or update position to camera. We'll create Points at radius 200000, and each frame set `stars.position.copy(camera.position)` so stars always centered. Then star directions fixed relative to camera? Actually if position follows camera, stars move with camera, no parallax. Fine. Need opacity. Use PointsMaterial size maybe 2, color white, transparent true, opacity. But size in px. Good. Set `stars.material.opacity`. Need depthWrite false. To avoid stars visible through Earth, set depthTest? If stars centered at camera radius 200000, Earth sphere at radius R, camera at 100km, stars behind Earth? When looking down, stars might show through Earth if depthTest false. Set depthTest true? But sky sphere? Stars should be behind everything but depth test against Earth. Points at radius 200000 from camera, Earth ~6371km? Actually Earth sphere below, its surface far, stars are 200,000m = 200km, Earth surface below at maybe 100km, so stars distance 200km, Earth surface ~100km, Earth closer, so depth test will hide stars behind Earth. Good. Use depthTest true, depthWrite false. But sky sphere radius 400000, stars inside. Sky has depthWrite false, so stars visible. Fine.

Need camera motion:
- Low camera near pad looking up at liftoff. Once rocket clears tower (altitude > e.g. 85m or t > 10?), viewer travels with it close to rocket within ~100m chase. Need smooth camera motion.
- Define camera states:
  - launch cam position maybe (35, 15, 90) looking at rocket at y=35. Need low and near pad. Actually 70m rocket, camera at 90m distance, low y=10.
  - chase cam: position relative to rocket: offset in world? Since rocket pitches, camera should be close. Use offset e.g. (60, 25, 80) from rocket center, or maintain behind/side. Need within 100m. As rocket goes up, camera follows. Looking at rocket.
  - transition based on rocket altitude/t. "once the rocket clears the tower" tower ~85m. Use transition when alt > 80m. Smooth mix between launch camera and chase camera. Use smoothstep(alt, 60, 120) maybe. But at t=0 alt 0. As altitude climbs, camera moves. Need smooth. But if camera transitions while rocket still near, maybe okay.
  - At high altitude, camera should be within 100m. Chase offset maybe (45, 20, 60) length ~78. But rocket orientation pitches; camera can be in world. Use offset rotated with pitch? Better keep behind/below rocket? For view of plume and coast, camera should be near rocket, maybe slightly behind and below: `offset = new Vector3(60*cos(pitch)? )`. Simpler: position = rocketCenter + (40, 15, 70) in world, which is 80m. But as rocket pitches, camera sees side. Good.
  - Need smooth camera motion. Use lerp with delta. But if we compute target and lerp, at high speed could lag. Use `camera.position.lerp(target, 1 - Math.exp(-5*dtReal))`. LookAt target rocket center. Smooth. For far distance, maybe use direct. Need initial camera set.
  - At high altitude, Earth visible below. Camera looking at rocket maybe upward/downward? If camera offset has +y 15, z 70, looking at rocket, the background behind rocket is sky; Earth may be below in frame if camera looks slightly down? To see coast and curve, camera should be above rocket looking down? Hmm "seen from near the rocket all the way up" maybe chase plane close to rocket. If camera is near rocket at same altitude, looking at rocket, Earth below might not be in view if looking horizontally. Need pitch camera to look slightly downward or rocket below? If camera is above rocket by 20m and looking at rocket, Earth behind/below could be visible. At high altitude, if camera at rocket altitude +20 and offset horizontal 60, looking at rocket, the view includes rocket against sky, and Earth below in lower frame maybe. To show Earth curve, need camera look down somewhat; but following rocket means rocket centered. Could use offset above and behind, e.g. (80, 30, 60) and look at rocket, the line of sight is downward, so Earth behind rocket (below) visible. At 100km, the Earth surface is far below; the rocket is high. If camera is at (80, 30, 60) relative to rocket, looking down 30/100 ~ -17°, lower frame shows Earth. Good. Use offset y=30. Within ~100. For low altitude chase, camera above rocket? At alt 100m, camera at 130m, looking down at rocket; fine.

Need initial camera near pad looking up. We can set camera at (50, 12, 100) looking at rocket center at y=35. The rocket ascends. As alt increases, transition to chase. Could use camera target = rocket center. For chase offset maybe `(65, 25, 65)` length ~95. Need if rocket's pitch changes, maybe offset rotate? Let's just use world offset. At very high altitude, rocket velocity horizontal, but offset constant. It stays close. Smooth.

But at t<10, rocket on pad; camera low. The camera should look up at liftoff. It can look at rocket center. As rocket rises, camera may start following only after clears tower. Use blend:
  - launchPos = (50, 12, 100)
  - chasePos = rocketPos + (65, 25, 65)
  - factor = smoothstep(alt, 0, 100)? But "once clears tower" use 80 to 150. At alt=0 factor 0; alt=80 factor 0; alt=150 factor 1. But for alt below 80, camera fixed near pad looking at rocket, so rocket climbs in view. Good. At alt>150, chase. Smooth.
  - Need camera position lerp to target based on factor? Compute target = lerp(launchPos, chasePos, factor). Then camera.position.lerp(target, damp). At initial, camera at launchPos. As rocket climbs, chase. The camera fixed for first 80m might look up. Good.
  - Camera lookAt = lerp(launchLook, rocketCenter, factor). launchLook maybe rocket center initially? At launch, look at rocket center. As rocket climbs, look at rocket. That is same. But at altitude <80, camera fixed at launchPos, looking at rocket. At >80, camera moves. Good.
  - At high altitude, camera follows rocket. Use rocket center = base + (0, 35, 0) rotated? The rocket center world = base position + rotated (0,35,0). Our group position is base, rotation z=-pitch. The center offset local (0, 35,0) rotates to (35*sin(pitch), 35*cos(pitch),0). Use helper. For camera target, use center.

Need rocket scale? 1 unit = 1m. Rocket 70m tall. Camera near pad. Good.

Need physics update and visual group position each frame:
- rocket.state().alt, state().x? state doesn't include x. We need horizontal x. The __rocket object can have internal state maybe expose? Not required. We can add `horizontal` or `x` in state? They specified state fields; extra fields okay? Could add `x` for visual. But maybe strict? It's fine. We can access `__rocket` internal? We can keep a separate variable `rocketSim` with `state()` returning extra `x`. We'll define state(): { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number; x: number; vx: number; }. Extra fields allowed. The test may check fields; extra won't hurt. But TypeScript typing for window.__rocket needs define. We can use `(window as any).__rocket = rocketSim`; no type compile issue. Use our own interface.

Need physics internal:
```
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; x:number; vx:number; }
interface RocketSim {
 reset(): void;
 step(dt:number): void;
 state(): RocketState;
 trail: {x:number;y:number;z:number}[];
 paused: boolean;
 setSpeed?: (s:number)=>void; // extra
}
```
Need speed method? Render loop can call state().speed and setSpeed via key. If we use `(rocketSim as any).setSpeed`. We can define `speedChoice` global and functions `setPlaybackSpeed`. To compute state().speed, need access chosenSpeed. We'll have `let chosenSpeed: number | null = null;` and `rocketSim.state()` returns speed = chosenSpeed ?? (t<10?1:10). Need reset clears chosenSpeed. But `reset()` defined inside object can access variable. Good. Keys call `chosenSpeed = 1/10/30; update buttons`. reset sets null. Need reset also maybe set paused? Not required. Keep paused? "reset(): time 0, ..." It doesn't say paused reset. Could leave paused. Maybe reset paused false? Not specified. We'll keep paused unchanged? For clear, reset simulation but not paused. Fine. Viewer choice cleared.

Trail: `const trail: {x,y,z}[] = [];` must keep same array object. reset: `trail.length = 0;` not reassign. step: after integration push `{x: s.x, y: s.alt + PAD_BASE, z: 0}`. But if we later reset, same array. Good.
Need world y base. PAD_BASE = maybe 6.0 (pad top + mount). Need trail world points. We'll define `const PAD_TOP = 4; const PAD_BASE_Y = 4;` Rocket base on pad at y=4. Physics alt is altitude above pad? If alt=0, base y = PAD_BASE_Y. Then h in gravity should be altitude above sea level? We can use alt + PAD_BASE_Y? Minor. For gravity, use h=alt. "alt (m)" probably altitude above pad/ground. Use h = alt. Visual base y = PAD_BASE_Y + alt. For realistic, at 0 gravity g0. Good.

Need pad geometry:
- Ground y=0.
- Pad slab: box 36x2x28 at y=1? Top at 2. PAD_BASE_Y maybe 4? Add launch mount/engine supports maybe. If rocket base at y=4, it floats above pad top 2 with mount? Could add a launch mount structure from pad to rocket base. Or set pad top at 4. Let's make pad slab top at 0.5? Simpler: pad concrete slab top at y=0.4? Rocket base at y=4 due launch mount? Hmm. To look realistic, rocket sits on launch mount above pad. We can set PAD_BASE_Y = 2.5, pad slab top at 0.5, launch mount height 2.0. Add mount base. Good. Rocket base y=2.5. Trail world y = alt + 2.5.
- Pad slab: BoxGeometry(40, 1.5, 30), position (0,0.75,0) top 1.5. Use concrete texture.
- Flame trench: dark box at (0,0.2,0) size 12x0.4x24? But it would cover center. Maybe create two concrete side blocks? Simpler: add a dark trench plane at y=1.51 (just above pad) size 10x20 color dark. But rocket base sits above. Smoke spawn from sides. Use a dark rectangular box slightly recessed with black material at (0,1.55,0) size 8x0.1x18. Looks like trench. Add trench walls? Fine.
- Launch mount: four steel legs around rocket base, box/cylinder. Could build small lattice.

Need launch tower:
- At x=-12? Rocket radius 1.85, tower close. Let's put x=-10, z=0. Tower width 6? Height 85. Build 4 legs at corners x=-10 ±2, z ±2, from y=0 to 80. Cross bracing. Use beam function. Need include umbilical arm to rocket? Add horizontal arm at y=40 with small beam from tower to rocket. But if rocket launches, arm could remain; not critical.
- Lightning masts: 4 at positions (±45, 0, ±35) maybe. Height 90. Build lattice 4 legs, cross braces. Use gray metal.
- Roads: add road planes at y=0.02 around pad. Use PlaneGeometry rotated -PI/2, material dark asphalt. A road from pad to south, maybe vertical. Use boxes? Plane.

Need shadows: set `renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;` DirectionalLight castShadow true. Ground plane receiveShadow. Rocket meshes cast/receive. Pad cast/receive. Smoke no shadow.

Need physically based materials. Use MeshStandardMaterial/Physical. Maybe use `MeshPhysicalMaterial` for rocket body with clearcoat? Requirement PBR materials. Use MeshStandardMaterial mostly; rocket body use MeshPhysicalMaterial with clearcoat 1, roughness 0.35, metalness 0.0. Good.

Need canvas textures:
- `makeConcreteTexture`: 512x512, fill gray, noise dots/lines. Use `CanvasTexture`; wrap repeat; colorSpace SRGB? For albedo maps set `texture.colorSpace = THREE.SRGBColorSpace`. In newer Three, `texture.colorSpace`. Need compile with imported THREE. `THREE.SRGBColorSpace` exists. Set anisotropy? `texture.anisotropy = 8`.
- `makeGroundTexture`: 512x512 green brown noise. Maybe add scrub patches. Use repeat 20,20.
- `makeRocketTexture`: 1024x512, white background, draw flag, text "SPACEX" maybe vertical? Need no fonts from network; canvas font uses system fonts allowed. The rule no external fonts; system font okay. Use `context.font = 'bold 80px sans-serif'`. Draw flag. Use texture on first stage. Need map orientation. Good.
- `makeStarTexture`? For stars, can use PointsMaterial with no map. Fine.
- For smoke, custom shader with gl_PointCoord no texture.

Need flame shader compile. Use ShaderMaterial. Need update uniforms. Use `uniforms: { uTime: { value: 0 }, uThrottle: { value: 1 }, uAltitude: { value: 0 } }`. Vertex: standard, varying vUv. Fragment:
```
varying vec2 vUv;
uniform float uTime;
uniform float uThrottle;
uniform float uAltitude;
void main() {
 float v = vUv.y;
 float core = smoothstep(0.35,1.0,v);
 float flicker = 0.85 + 0.15*sin(uTime*50.0 + v*20.0);
 vec3 hot = vec3(1.0,0.95,0.75);
 vec3 mid = vec3(1.0,0.45,0.08);
 vec3 cool = vec3(0.8,0.15,0.02);
 vec3 col = mix(cool, mid, smoothstep(0.0,0.5,v));
 col = mix(col, hot, pow(v,3.0));
 float diamonds = pow(max(0.0, sin(v*55.0 - uTime*30.0)), 8.0) * (1.0 - v) * 0.6;
 col += vec3(1.0,0.9,0.7)*diamonds;
 float alpha = smoothstep(0.0,0.2,v) * (0.4 + 0.6*core) * uThrottle * flicker;
 gl_FragColor = vec4(col, alpha);
}
```
Need additive blending. `depthWrite:false, transparent:true, blending:THREE.AdditiveBlending, side:THREE.DoubleSide`. Need toneMapped? ShaderMaterial doesn't tone map by default? It may not. To get bloom, colors high. Could set `toneMapped: false`? For additive, maybe. Use color values >1 for bloom? e.g. `col *= 2.5;` with additive. Good.

Plume geometry: CylinderGeometry(1.3, 6.5, 35, 32, 8, true); position y = -17.5 (since centered). Actually height 35; top at y=0 if position y=-17.5. Set `plume.position.y = -17.5` inside rocket group. It will rotate with rocket. Need after burn hide or scale. We can set visible based on t<burn+? After burn no thrust, plume gone. Maybe at t>200 hide. Maybe small residual? No.

Need plume grow with altitude: scale x/z = 1 + alt/60000 maybe to 2.6 at 100km; scale y = 1 + alt/40000 to 3.5. Also use `uAltitude`. Update.

Need Mach diamonds: shader.

Need engine glow: Create a SphereGeometry small at nozzle? Or PointLight. Add mesh with MeshBasicMaterial yellow white at base. Use additive. `glow` sphere radius 2.5 at y=-1? Or at y=0.5. Scale flicker. It will bloom. Use `MeshBasicMaterial({color:0xffffcc, transparent:true, opacity:0.8, blending:AdditiveBlending, depthWrite:false})`. Add point light.

Need smoke spawn:
- Smoke particles initially none. On each render update, if rocket state t between 0 and maybe 30 and altitude < 500, spawn. But we need spawn at simulated intervals. Use accumulator `smokeSpawnAcc += simDt`. Spawn rate depends on t and speed. During liftoff, heavy steam. Maybe spawn 4 particles per sim second? Need many. We can spawn e.g. 40 particles per second initially, decreasing. But at x30, simDt per frame ~0.5, so spawn 20 per frame. Need cap. Could spawn based on sim time. Use `smokeSpawnAccumulator += simDt * spawnRate`. spawnRate 30 particles/s for t<15, 10 for <30. Spawn at trench sides with random velocities. Need particle max 800. If many, okay.
- Particle update with simDt? At x30, simDt 0.5, particles move 10m per frame; maybe okay. Use capped `dtSmoke = Math.min(simDt, 0.05)`? But then at speed 30 smoke will lag relative to rocket (sim time advanced faster). We can update smoke with simDt but cap 0.1 to avoid giant jumps. Since rocket disappears quickly at x30, smoke not essential. Use `Math.min(simDt, 0.1)`.
- Particle properties:
  ```
  {x,y,z, vx,vy,vz, age, life, size0, size1, opacity0, color}
  ```
  Spawn positions around trench: x = random in [-12,12], z maybe -10..10, y=1.5. Velocity outward sideways: vx = side * random 5-15, vz = random -15..15, vy = random 1..8. For "roll sideways out of flame trench along ground then rise": initial vy small, vx outward; add buoyancy after age > 1. Set vy += 2*dt * (age/life) maybe. Also drag. We'll update manually: vx *= drag, vz *= drag, vy += buoyancy*dt. Position. Size grows from 4 to 30 m. Opacity fades. Color white to gray. 
  Need many particles soft. With Points shader, per-particle size and alpha. Set size attribute. Good.
- The smoke should look volumetric. Use large soft points with low alpha. 400 particles. Good.

Need maybe add "exhaust contrail" trail. Trail Line from physics points. Need draw white contrail. Use LineBasicMaterial color white, transparent opacity 0.5, blending Normal, depthWrite false. But line width limited to 1px. For visible contrail, use line with thicker? WebGL line width limited. Could create a ribbon/tube. Better use `Line` plus maybe Points along trail. Requirement "visible white contrail behind the rocket, drawn from the trail points." Use a Line; maybe also small billboard points along trail. We can create a `THREE.Line` with geometry from trail. It will be visible. For thicker, we can use `Line2` from addons? Need import `Line2`, `LineMaterial`, `LineGeometry` from 'three/addons/lines/...'. Might complicate and line width needs resolution. Could use a custom ribbon mesh built from trail points as a triangle strip facing camera? More code. But requirement just visible. Use Line with additive/white. Maybe add secondary Points trail puffs? Could create `Points` using same positions with PointsMaterial size 3. That is visible. But trailing points each frame. We'll do both: Line and Points (small white). But "drawn from trail points" ok.

Need trail geometry update per frame. Use `trailLine` with BufferGeometry and preallocated array. Points similarly. Need update positions from `rocketSim.trail`. The line should connect points. If trail has > max, maybe use last max? Better allocate dynamic large. Use max 20000 initially; if exceeded, maybe create new? We can implement `updateTrailGeometry` that ensures capacity. Use a Float32Array and BufferAttribute. When trail length > capacity, create new array double capacity. Need set attribute. TypeScript okay. But dynamic update for Line and Points. Points uses same positions? Could reuse `trailPositions` and set to both attributes? For BufferGeometry, attributes can share BufferAttribute object? Maybe yes but drawRange differences. Simpler create separate arrays. Or use one geometry for line, another for points. Need update both. Max 50000. Fine.

Need `trail` array points: all points. At render, convert. If > max, use last max? Let's implement dynamic:
```
let trailPositions = new Float32Array(maxTrail*3);
const trailGeo = new THREE.BufferGeometry();
const trailAttr = new THREE.BufferAttribute(trailPositions,3);
trailGeo.setAttribute('position', trailAttr);
trailLine = new THREE.Line(trailGeo, trailMat);
```
Update:
```
const n = rocketSim.trail.length;
if (n > trailPositions.length/3) { resize array; new attr; }
for (i=0;i<n;i++){...}
trailAttr.needsUpdate=true;
trailGeo.setDrawRange(0,n);
```
Need if n=0, setDrawRange(0,0). Points same positions maybe use trailGeo? A Points can use same geometry? It would render points along trail if same geo; but line and points can share geometry? Yes, a Geometry can be used by multiple objects. But both drawRange same. We can create `trailPuffs = new THREE.Points(trailGeo, PointsMaterial)`. It uses same geometry. Good. But line and points share attributes and drawRange. Fine. Need update once. Add both to scene. Good.
- Trail should be white contrail; at high altitude, line should be visible. It will be 1px, but Points with size 3px. Use PointsMaterial size 4, sizeAttenuation true? PointsMaterial with size in pixels if sizeAttenuation false? Actually PointsMaterial size in world units if sizeAttenuation true. At high altitude, if sizeAttenuation true, points may shrink. Better set sizeAttenuation false, size 3. But then points are constant screen size, visible. Use `sizeAttenuation: false`, size 3. Color white, transparent opacity 0.5, depthWrite false. Good.

Need sky and stars update:
- `sky.position.copy(camera.position)` each frame. `sky.lookAt`? It's a sphere, no need. But if sphere centered at camera, camera inside. Need BackSide. Set radius 500000. Scale? `SphereGeometry(400000, 32,16)`. Position follows camera. The camera far plane must be > sky radius? Camera far = 2,000,000 maybe. Near=0.1. Use far 3,000,000. At high altitude, Earth sphere radius 6,371,000, camera at 100km, far 2e6 enough? Distance to far side of Earth maybe >? Not needed. But sky radius 400k, stars 200k, Earth 6.371e6. Far plane 20,000,000 to be safe. Near 0.1. Depth precision? Use logarithmicDepthBuffer? Could set `renderer = new WebGLRenderer({ logarithmicDepthBuffer: true })`? Might help. But with huge scale, z-fighting. Use `logarithmicDepthBuffer: true` maybe. However with custom shaders? It works. Could use. But point size from view position. Fine. Need if using composer? okay. Let's enable logarithmicDepthBuffer. Camera near 0.1 far 20,000,000. Good.
- Sky shader uses cameraPosition built-in. If sky positioned at camera, vWorldPosition - cameraPosition gives direction. But if sky mesh position copied to camera.position, the vertex world position is camera.position + local sphere position. Good.
- Stars position copy camera.position. Need star field radius 300000. But if sky radius 400000, stars inside. Good.
- Fog: if using large Earth sphere, fog density at ground 0.00008; at 100km maybe 0. Use `scene.fog = new THREE.FogExp2(0xb9d1e8, 0.00006);` Update density with altitude: `Math.max(0, 0.00006 * (1 - alt/30000))`? At 30km gone. "aerial perspective distant things paler and bluer." At ground, fog. At high altitude, no fog. But Earth should be visible. Good. At high altitude, maybe ocean haze. Use density `0.00004 * Math.exp(-alt/15000)` maybe. At 100km nearly 0. Set fog color maybe pale blue. Fog affects rocket? Rocket near camera, so negligible. Good.
- Need `scene.background` maybe set to null because sky mesh. But at high altitude sky covers. Fine.

Need sun:
- DirectionalLight position maybe (500, 800, 300). Sun in sky shader uniform `sunDir = normalize(new Vector3(sun.position...))`. Need maybe sun visible disc. In sky shader, add sun glow.
- DirectionalLight castShadow, shadow map 2048, camera orthographic bounds around pad: left -120, right 120, top 120, bottom -120, near 0.5, far 2000. Position (200, 400, 200) maybe. Target at (0,40,0). At high altitude, shadow camera doesn't cover rocket, but no matter. Need update light target maybe? Could leave.

Need lighting intensities. Three r155 uses physically correct by default? `renderer.useLegacyLights` removed? Use `renderer.toneMappingExposure = 1.1`. DirectionalLight intensity maybe 3.0. Ambient/Hemisphere 0.5. PointLight plume intensity huge? With physically correct, point light intensity in candela? Three changed. Could set intensity 200? Hmm. In recent Three, lights use physically correct units? Actually `WebGLRenderer.useLegacyLights` default false since r155, meaning intensity in physical units. DirectionalLight intensity is lux? PointLight power? To avoid complexity, use moderate. DirectionalLight intensity 3, Hemisphere 0.6. PointLight intensity 500? At distance 20, irradiance = intensity / d²? If intensity candela, 500/400=1.25. Good. Use 2000 for flame maybe. It can be huge. Use `plumeLight.intensity = 1500 * flicker`, distance 200. At high altitude, no need. Add a spotlight? Keep.

Need buttons/overlay:
- Create overlay div with mission data. CSS absolute top left, monospace, small, color white, text-shadow, background rgba.
- Buttons for x1, x10, x30. Maybe pause button? Requirement keys 1,2,3 and three buttons. Add buttons at top right. Need click handlers set `chosenSpeed`. Need update active styles.
- Show speed and mission data: T+ time, altitude km, velocity m/s or km/h. Overlay text update every frame. Use innerHTML or textContent. Use separate spans maybe. Simpler `infoDiv.textContent = ...`. But need CSS. Use `div.innerHTML` maybe fine. Use `textContent` multiline. Show `T+ 00:12.3`, `ALT 0.85 km`, `VEL 72 m/s`, `SPEED x10`, `PITCH 0.05 rad`. Need mission data. Good.
- Keys: `window.addEventListener('keydown', (e) => { if (e.key === '1') setSpeed(1); ... })`. Maybe space toggles paused? Not required, but could add. Avoid interfering. Add `P` pause? not required. But paused property should be accessible. Could add pause button? Requirement three buttons for speed. We can add pause button optional. Maybe not needed but useful. Keep only three speed buttons plus maybe pause button? It says three buttons set speeds. We can add a pause button but not necessary. Avoid complexity.
- `reset()` clears viewer choice; update UI active. Need reset button? Not required. Could add R key reset. Maybe not. But no requirement. Could add R to reset. Fine. But "reset()" exposed; tests can call. Add reset button? Not necessary. Maybe add reset key R and button? Could add a small "RESET" button? That might violate "three buttons" no. It says three buttons set speeds; additional okay. But keep three speed buttons only and maybe reset via R. Fine.

Need speed in render loop:
```
const dtReal = Math.min(clock.getDelta(), 1/30);
const st = rocketSim.state();
if (!rocketSim.paused) {
  const speed = st.speed;
  rocketSim.step(dtReal * speed);
}
updateVisuals(dtReal);
```
But note after step, state speed may change at t=10. Use pre-step speed. Fine. Requirement "render loop calls step(min(delta, 1/30) * speed) when not paused." Exactly. Use `const speed = rocketSim.state().speed; const dt = Math.min(delta, 1/30); if(!paused) rocketSim.step(dt * speed);` Good.
Need delta from clock. `const clock = new THREE.Clock();` `renderer.setAnimationLoop(() => { const delta = clock.getDelta(); ... })`. Need set __ready after first frame rendered. Use flag `let firstFrame = true;` after composer.render(), if firstFrame set `(window as any).__ready = true; firstFrame=false;`. Because setAnimationLoop first frame. Good.
Need resize:
```
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
  smokeUniforms.uPixelScale.value = (window.innerHeight * 0.5) / Math.tan(THREE.MathUtils.degToRad(camera.fov*0.5));
});
```
Need renderer.setPixelRatio? Use Math.min(window.devicePixelRatio, 2). On resize also set. EffectComposer handles. Good. But if setPixelRatio, composer size maybe should be renderer size in CSS? `composer.setSize(width,height)` handles pixel ratio? EffectComposer uses renderer.getDrawingBufferSize? It sets render target size to width*pixelRatio? Actually `composer.setSize(width,height)` sets pixel ratio? In examples, composer.setSize(width,height). It uses renderer pixel ratio? The constructor creates render targets with width* pixelRatio? Hmm. We can set composer.setPixelRatio? EffectComposer has setPixelRatio? It might. To be safe, after setPixelRatio, `composer.setSize(window.innerWidth, window.innerHeight)`. It internally accounts? I think EffectComposer has `setPixelRatio(value)` method. Use `composer.setPixelRatio(renderer.getPixelRatio()); composer.setSize(width,height);` Need check types: EffectComposer has setPixelRatio? Yes in newer. To avoid compile error, use `composer.setSize(width * renderer.getPixelRatio(), height * renderer.getPixelRatio())`? Actually examples use `composer.setSize(width, height)`. Simpler set renderer pixel ratio 1 to avoid. But quality. We can set pixel ratio min(2), and composer.setSize(window.innerWidth, window.innerHeight). I think EffectComposer setSize uses passed width/height and renderer pixel ratio? Let's recall EffectComposer:
```
constructor(renderer, renderTarget) {
 this.renderer = renderer;
 this._pixelRatio = renderer.getPixelRatio();
 if (renderTarget === undefined) {
   const size = renderer.getSize(new Vector2());
   this._width = size.width;
   this._height = size.height;
   renderTarget = new WebGLRenderTarget(this._width * this._pixelRatio, this._height * this._pixelRatio,...)
 }
 ...
}
setSize(width,height) {
 this._width = width;
 this._height = height;
 const effectiveWidth = this._width * this._pixelRatio;
 ...
 renderTarget.setSize(effectiveWidth, effectiveHeight);
 ...
}
setPixelRatio(pixelRatio) {
 this._pixelRatio = pixelRatio;
 this.setSize(this._width, this._height);
}
```
So setSize with CSS width and pixel ratio internal. Good. Use composer.setPixelRatio(renderer.getPixelRatio()) maybe. Need method exists. Use.

Need TypeScript strict zero errors. Need be careful with types, null, etc. Need import types. Use `import * as THREE from 'three';` and addons. Need no `any` except window casts. Use `const` etc. Ensure no unused variables? tsc strict doesn't error unused by default unless noUnusedLocals? They said zero errors with --strict, not noUnusedLocals. Fine.

Need use `THREE.MathUtils` etc.

Potential issue with `OutputPass` import path and types. Three addons types included? Usually yes for `three/addons/postprocessing/OutputPass.js`? If using @types/three? The environment likely has types. `three/addons/...` path maybe maps. Should compile.

Need create shaders. GLSL strings.

Need custom sky shader:
```
const skyGeo = new THREE.SphereGeometry(400000, 32, 16);
const skyMat = new THREE.ShaderMaterial({
 side: THREE.BackSide,
 depthWrite: false,
 uniforms: {
   uAltitude: { value: 0 },
   uSunDir: { value: new THREE.Vector3(0.4,0.8,0.3).normalize() },
 },
 vertexShader: `
 varying vec3 vWorldPosition;
 void main() {
   vec4 worldPos = modelMatrix * vec4(position, 1.0);
   vWorldPosition = worldPos.xyz;
   gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
 }
 `,
 fragmentShader: `
 varying vec3 vWorldPosition;
 uniform float uAltitude;
 uniform vec3 uSunDir;
 void main() {
   vec3 dir = normalize(vWorldPosition - cameraPosition);
   float h = clamp(dir.y, -0.2, 1.0);
   float altN = smoothstep(0.0, 100000.0, uAltitude);
   vec3 zenithGround = vec3(0.08, 0.25, 0.65);
   vec3 zenithSpace = vec3(0.0, 0.0, 0.015);
   vec3 horizonGround = vec3(0.72, 0.84, 0.96);
   vec3 horizonSpace = vec3(0.02, 0.05, 0.12);
   vec3 zenith = mix(zenithGround, zenithSpace, altN);
   vec3 horizon = mix(horizonGround, horizonSpace, altN);
   float grad = pow(clamp(h, 0.0, 1.0), 0.45);
   vec3 col = mix(horizon, zenith, grad);
   float sun = max(dot(dir, normalize(uSunDir)), 0.0);
   col += vec3(1.0, 0.85, 0.55) * pow(sun, 64.0) * (1.0 - altN*0.8) * 0.7;
   col += vec3(1.0, 0.95, 0.8) * pow(sun, 8.0) * (1.0 - altN) * 0.15;
   float haze = exp(-abs(h) * 14.0) * (1.0 - altN*0.7);
   col = mix(col, vec3(0.78,0.86,0.95), haze * 0.35);
   gl_FragColor = vec4(col, 1.0);
 }
 `
});
```
Need if dir.y negative (below horizon), sky should be ground/ocean? Sky sphere covers all; if looking down at ground, Earth sphere covers. If no Earth visible, sky below horizon maybe haze. Fine.
Need if uAltitude high, horizon dark blue. Good.

Need starfield:
```
function createStars() {
 const count=2500;
 const positions = new Float32Array(count*3);
 for i random direction on sphere radius 300000; positions...
 const geo = new THREE.BufferGeometry();
 geo.setAttribute('position', new THREE.BufferAttribute(positions,3));
 const mat = new THREE.PointsMaterial({ color:0xffffff, size: 1.6, sizeAttenuation:false, transparent:true, opacity:0, depthWrite:false });
 const points = new THREE.Points(geo, mat);
 points.frustumCulled = false;
 return points;
}
```
Set size maybe 2.0. Opacity update. At altitude 70km opacity 0, 100km 1. Need stars at >70 gradually. `const starAlpha = THREE.MathUtils.smoothstep(alt, 70000, 100000);` Wait MathUtils.smoothstep(x,min,max). Yes. Use `THREE.MathUtils.smoothstep(alt,70000,100000)`. Need after 100 1. Good.
Need maybe star points behind sky? Sky depthWrite false, but depthTest true. Stars depthTest true. Sky mesh rendered? Sky will write no depth. Stars render after maybe. Need render order: sky renderOrder -1000, stars renderOrder -900. Since sky depthWrite false, stars visible. Good.
Set `sky.renderOrder = -1000; stars.renderOrder = -900;` Need stars opacity.

Need Earth sphere:
- `const earthGeo = new THREE.SphereGeometry(R, 128, 64);` Very large. Material with texture. `earth.position.set(0,-R,0);` Need maybe `earth.receiveShadow = false`. Use MeshStandardMaterial with map, roughness 1, metalness 0. `earth.material.map = earthTexture`. Need not be lit by sun? yes.
- Earth sphere huge, with fog. At ground, its surface at y=0, local ground plane above; might obscure? If Earth sphere surface at y=0 and land plane at y=0.02, Earth sphere might be visible through? No. But from ground, if looking at horizon, Earth sphere surface at y≈0. It may z-fight with ground. Set earth position y = -R - 0.5? Then top at -0.5 below ground. Local ground covers. At high altitude, earth visible below. Good. Use `earth.position.y = -R - 2`. Top at -2. At low altitude, ground plane at 0 covers. At high altitude, earth surface below by 2m less, negligible. Fine. But if camera at high altitude, Earth sphere visible. Need material. Use texture with ocean/land. Good.
- Maybe set earth.visible = true. At low altitude, ground plane covers center. At edge, earth sphere at -2 maybe visible below horizon? The land plane 6000x6000, beyond it earth sphere. Good.
- Need ocean plane. If Earth sphere below, ocean plane at y=-0.05 covers. Good.

Need scale: Earth sphere radius 6.371e6, huge. Camera far 20e6. Fine.

Potential issue with shadow map and huge Earth sphere casting shadows? Set castShadow false. Good.

Need local ground plane size maybe 6000x6000. At high altitude, it's tiny; but Earth sphere shows. The ground plane may appear as a floating square patch if not aligned with Earth curvature. At 100km, 6km patch is small. It might be noticeable. Could hide local terrain objects when alt > 30km. But then pad disappears; at 100km not visible anyway. Add group `localTerrain` and set `visible = alt < 30000`? But the rocket still on top; if hidden, Earth sphere below. Use `localTerrain.visible = alt < 25000` to avoid floating patch. However when camera near rocket at 30km, looking down, you'd see Earth sphere. Good. But if hidden suddenly at 25km, local pad disappears, no issue. Need also hide buildings, roads, tower? They are tiny at 25km. Could set `padGroup.visible = alt < 25000`. But the launch tower? At t=150, altitude maybe? Let's estimate: acceleration ~3 to 20 m/s², after 150s altitude maybe 30km? Actually with thrust burns 200s. At 150s, velocity maybe 800 m/s, altitude maybe 40km. So local terrain hidden after 25km. Good. Need if viewer at high altitude sees Earth sphere. Fine.
- But if hide pad group, the flame light? no.
- We can keep ocean plane? It is local; hide. Earth sphere has ocean texture.
- Need ground plane and ocean visible at low altitude. At high, hide.

Need calculate flight altitude at t=150: a ~3 initially increasing as mass drops. Roughly v ~? Let's approximate thrust/m ~ 12.75 to 22? Net ~3 to 12. At 150s average 7? v~1000, altitude ~75km? Hmm mass drop linear, thrust constant, acceleration = T/m - g. At t=0 2.94; t=100 mass 385k, T/m=18.2, net 8.4; t=150 mass 302.5k, T/m=23.2, net 13.4; average ~8 m/s²; v~1200 at 150, altitude ~90km. Actually possible. Falcon 9 at 150s ~70km. So at t=150, alt maybe 70km. The requirement pitch ~0.5 at 150. Good. At high altitude, local terrain hidden.
- At t>200 no thrust, rocket coasts; altitude could exceed 100km. Need sky black and stars. Good.

Need maybe clamp max altitude? no.

Need rocket visual position from sim:
- `const s = rocketSim.state();`
- `rocketGroup.position.set(s.x, PAD_BASE_Y + s.alt, 0);`
- `rocketGroup.rotation.z = -s.pitch;` (positive pitch tilts +x)
- Need rocket center for camera: local center y=35 (approx). `const center = new THREE.Vector3(s.x + 35 * Math.sin(s.pitch), PAD_BASE_Y + s.alt + 35 * Math.cos(s.pitch), 0);` Wait if rotation.z = -pitch, local y maps to (sin(pitch), cos(pitch),0). Yes. But x offset of center = 35*sin(pitch). The base x = s.x. Good.
- Camera target = center.

Need physics horizontal x. At t<10 pitch=0 so x=0. After pitch, x increases. Good. The trail x includes horizontal. The rocket moves east. The pad remains.

Need camera launch position relative to center? At t=0 center at y=35. Launch camera at (50, 12, 100) looks up. At alt=0, target center. At alt increases, factor maybe smoothstep(alt,80,200). Camera target = lerp(launchPos, chasePos, factor). But launchPos fixed. At alt=80, factor 0 -> camera fixed; at alt=200 factor 1 -> chase. At alt=200, rocket center y=235; chase pos y=235+25=260, camera moves up. Smooth. Use camera position damping. Need not use factor with camera lerp plus damping? If target moves, damping. At first alt=0, camera at launchPos. As rocket ascends, factor remains 0 until 80m; camera fixed. Then target starts moving; camera lerps. Good.
- But if altitude jumps at speed 30 (steps 0.5s, rocket moves ~? at 80m maybe slow). Smooth.

Need maybe camera looking at rocket center with `camera.lookAt(lookTarget)`. Smooth target. If camera position lerps and lookAt immediate, smooth enough. Could also lerp look target. Use `currentLook.lerp(targetCenter, 1-exp(-6dt))`. Good.
- `camera.position.lerp(desired, 1 - Math.exp(-4*dtReal))`. Use dtReal not simDt to avoid speed. At x30, camera would lag? Since target moves fast, damping with real dt may lag but okay. Maybe use `1 - Math.exp(-10*dtReal)` to follow. For launch first 10s, camera fixed. Use 6. Good.
- At high speed, rocket might move 300m per frame? Actually x30, dt=1/30*30=1s sim per frame, rocket at 1000m/s moves 1000m per frame. Camera target jumps 1000m, but camera damping real dt 1/30 with coefficient 6 -> 18% per frame; lag huge. Need better. Since simulated speed high, camera should snap to target? Use damping based on simulated movement? Could set camera position to desired directly when alt > 200? But "smooth camera motion." At high speed, following rocket exactly is necessary. We can use camera.position.lerp(desired, alpha) with alpha = 1 - exp(-8*min(dtReal*speed,0.2)?) Not. The camera is a chase plane; at high playback, camera should stay with rocket. Use desired target and set camera.position.copy(desired) after transition? That might be smooth if desired itself smooth. Since desired computed from rocket, at x30 it's not smooth per real frame but follows. Could use `camera.position.lerp(desired, 1 - Math.exp(-8 * Math.min(dtReal * 10, 1)))`. Hmm. Simpler: if factor >0.9, use direct desired. But transition at 200m. At high speed, direct. For low speed, damping. Use `const follow = THREE.MathUtils.smoothstep(alt, 200, 400);` and `camera.position.lerp(desired, follow ? 1 : ...)`. But direct jump at 200m not bad. Need smooth. Maybe use camera.position.copy(desired) when sim speed > 5 to avoid lag. But then no smoothing. The rocket movement itself is smooth in sim; per frame at x30 may skip but visually okay. Use direct for chase (factor > 0.2) maybe. Could compute desired from sim and copy. At liftoff before tower, fixed. Once chase, camera follows. Smooth due to rocket continuous but rendering at x30 shows discrete. Accept. Maybe apply damping with high alpha: `const alpha = 1 - Math.exp(-12 * Math.min(dtReal * Math.max(1, speed), 0.5));` Hmm. Let's use direct when `alt > 250` or `factor > 0.5`, else lerp. At transition, direct might snap. Use factor and lerp alpha = max(0.15, 1 - exp(-8*dtReal)). At x30, lag but maybe camera behind. Could use direct plus previous lerp? Let's think: At x30, dt per frame 1s sim, rocket moves maybe 500m. Camera lag 400m would violate within 100m. Need ensure within 100m at all speeds. So camera must be exactly near rocket. Use direct desired for chase. The desired includes offset within 100m. Use no damping for chase. But camera motion in real time at x30 will jump by 500m per frame, but screen view relative to rocket stays similar. The background changes quickly but okay. Smooth camera motion can be achieved by following exact position; it's smooth relative to rocket. At liftoff, use fixed. For transition, use blend factor based on altitude, not damping. Compute desired = lerp(launchPos, chasePos, blend). If blend 0-1 over altitude 80-200, at x30 maybe moves. Use direct copy. The motion of desired is smooth in sim. Good. For low altitude, launchPos fixed until blend. Could apply camera.position.copy(desired). That is simplest and ensures close. But during liftoff, desired is launchPos until alt>80, so fixed. At alt>80, blend. Good. "Smooth camera motion" satisfied by smooth blend. Use `camera.position.copy(desired)`. For look target, `camera.lookAt(center)` always. No damping. Good. Maybe add slight damping at low speeds? Not necessary. Use direct.

Need within 100m of rocket: chase offset length sqrt(65^2+25^2+65^2)=95.4. Good. At blend, camera between launchPos and chase; at alt 100, maybe distance? LaunchPos to rocket maybe 100? At alt 100, rocket center y=135, launchPos (50,12,100) distance sqrt(50^2+123^2+100^2)=166 >100. But during transition? Requirement "once the rocket clears the tower the viewer travels with it, close to rocket (within about 100m like chase plane)". At alt >80, blend starts; at alt 100 blend ~0.2, camera still far. Maybe need transition faster after clearing tower. Tower height 85. Use blend smoothstep(alt, 80, 120) so at alt 120 chase. At alt 100, blend 0.5, maybe distance 130. At alt 120, within 95. "once clears tower" at 85, immediately chase? Could use blend smoothstep(alt, 70, 100). At alt 100 full. At alt 85 blend 0.3, distance maybe 140. Slight. But okay. Or simply use chase when alt>80. To keep within 100 after clear, set blend smoothstep(alt, 80, 95). At alt 85 blend 0.26, distance still >100. Hmm. Maybe set launch camera closer? Launch camera at (35,10,70) distance to rocket center at y=35: sqrt(35²+25²+70²)=82.7, within 100. But low camera near pad looking up. Good. Use launchPos (35, 8, 75) length to rocket center ~80. Then at alt=100, distance to rocket center y=135: sqrt(35²+127²+75²)=151. Transition. But chase after 80. Use blend smoothstep(alt, 60, 90): at alt=90 full chase. Tower cleared at 85, at 90 chase. Good. At alt=80 blend ~0.75, camera maybe near. So use blend from 70 to 100. Fine.

But initial camera at distance 80, looking up at rocket center y=35. Good. The rocket 70m tall; camera y=8, target 35. Low. Good.

Need chase offset maybe (45, 20, 55) length 74. Use within 100. But to see Earth curve, camera above rocket y+25. Use offset (50, 25, 60) length 82. Good. If rocket pitches, camera stays at world offset, okay. At high altitude, looking at rocket center, background below. Good.

Need "view of the coast, the curve of the Earth and then space are seen from near the rocket all the way up." With camera offset above and to side, looking at rocket, Earth below. At altitude 100km, Earth's horizon may be visible. The Earth sphere radius huge. Good.

Need maybe camera far plane and Earth. Use `camera.far = 2e7`. near 0.1. At altitude 100km, distance to Earth horizon? Not too far. Far plane enough.

Need sun position in sky. Use `sunDir` normalized from directional light position. But sky sphere centered at camera; using sunDir in world. Good.

Need sky altitude from rocket alt. `skyMat.uniforms.uAltitude.value = alt;`. At alt=100km, altN=1, black. Stars opacity. Good.

Need `earth` material texture. Let's create Earth texture:
```
function makeEarthTexture(): THREE.CanvasTexture {
 const c = document.createElement('canvas'); c.width=1024;c.height=512; const ctx = c.getContext('2d')!;
 ctx.fillStyle = '#1b5f8a'; ctx.fillRect(0,0,c.width,c.height);
 // land mass near top
 ctx.fillStyle = '#2e6b3a'; ctx.beginPath(); ctx.ellipse(512, 80, 380, 140, 0,0,Math.PI*2); ctx.fill();
 // Florida patch near top
 ctx.fillStyle = '#4b7a45'; ... 
 // clouds? white translucent blobs
 ...
 return new CanvasTexture(c)
}
```
But because sphere top corresponds v=1, canvas y=0? CanvasTexture UV y origin bottom? Three textures flipY default true. Canvas y=0 is top, texture v? With flipY true, it flips. So canvas top appears at v=1? Let's not worry. Put land at top of canvas to be near pole. Good.

Need Earth material with texture, but from low altitude, earth sphere top may show green under local ground? no.

Need maybe use `earth.material.map` with anisotropy.

Need fog with Earth? yes.

Need local ground texture. Create `makeGroundTexture` with green/brown noise. Use `CanvasTexture` repeat. For plane, geometry 6000x6000. But if texture repeat 30,30. Good.
- Add slight roughness.

Need buildings:
- Function `createBuilding(x,z,w,h,d,color)` BoxGeometry + maybe roof. Position y=h/2. Cast/receive shadows. Add to scene or localGroup. Low buildings around pad. Use 20 random buildings at distance 100-500. Need not on pad. Add windows? optional. Use simple boxes with gray/white.
- Roads: Use planes with dark material, maybe a long road from pad to south. Add road center lines? Could skip. Add two roads as boxes/planes.
- Vegetation: InstancedMesh. Create IcosahedronGeometry(1,0) or ConeGeometry? Use low sphere scaling. Set matrix for each. 800 instances at random positions within 1500m, excluding pad area radius 50 and ocean z<-200. Use green material. Cast shadows? maybe false for performance. Receive shadows? maybe. Use `new THREE.InstancedMesh(geo, mat, count)`. Set matrix. Need random deterministic? Use Math.random. Fine. To look like scrub, use flattened spheres scale (1.5,0.8,1.5). Use varied color? InstancedMesh can't per-instance color unless setColorAt; use material color green, maybe setColorAt. Could set `mesh.setColorAt(i, color)`. Need `instanceColor.needsUpdate`. Use. Material vertexColors? For InstancedMesh with instanceColor, material must have vertexColors? Actually instanceColor is automatically used by material? In Three, MeshStandardMaterial uses instanceColor if attribute exists. Need setColorAt. Fine. Use a palette. But compile type: `mesh.setColorAt(i, color)` exists. Good. Need `mesh.instanceMatrix.needsUpdate = true`.
- To avoid vegetation under pad, skip if distance < 60. Good.

Need "roads and low buildings around it" done.

Need launch tower lattice:
`function addBeam(group, a, b, radius, material)`:
```
const start = new THREE.Vector3(...)
const end = ...
const dir = end.clone().sub(start); const len = dir.length();
const geo = new THREE.CylinderGeometry(radius, radius, len, 6);
const mesh = new THREE.Mesh(geo, material);
mesh.position.copy(start).add(end).multiplyScalar(0.5);
mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());
mesh.castShadow = true; mesh.receiveShadow = true;
group.add(mesh);
```
Need avoid creating too many geometries? Fine.
- Tower: center x=-9,z=0. width=5, depth=5, height=80. Legs at corners. Add horizontal beams every 10m and diagonal braces alternating. Could build loops.
- Lightning masts: create similar 4 masts at positions (-45,0,-40), (45,0,-40), (-45,0,40), (45,0,40). Height 100. width 3. Build legs and cross braces every 12m.
- For performance, maybe use line segments instead of cylinders? Cylinders okay ~400 meshes. Need not too many draw calls? At ground, okay. But could use `THREE.LineSegments` for lattice with line material, but lines thin. Cylinders look better. Use fewer beams.

Need shadow maps for many objects. Fine.

Need flame trench and smoke:
- Pad concrete slab with box.
- Trench: create dark box at y=1.6? Actually pad top 1.5. Use `BoxGeometry(10, 0.2, 22)` color 0x111111 at y=1.55. Add two trench side walls? Maybe.
- Flame trench opening: add two concrete walls at x ±5? Maybe.
- Rocket base at y=2.5, trench below. Smoke spawn at y=1.8 around x±5, z random. Good.

Need rocket geometry details:
- Materials:
```
const whiteMat = new THREE.MeshPhysicalMaterial({ color: 0xf5f5f5, roughness: 0.35, metalness: 0.0, clearcoat: 0.8, clearcoatRoughness: 0.2, map: rocketTexture });
const whitePlainMat = ...
const blackMat = new THREE.MeshStandardMaterial({ color:0x1a1a1a, roughness:0.7, metalness:0.2 });
const metalMat = new THREE.MeshStandardMaterial({ color:0x55555a, roughness:0.5, metalness:0.8 });
```
Need `rocketTexture` maybe map on body. The same map on white body. For other white segments, plain white.
- Build with group `rocketGroup`. It is positioned by physics. Since group origin at base. Components:
  - engine section: CylinderGeometry(1.85,1.85,7,32) at y=3.5. Material dark metal. Actually engine section from 0 to 7. It has octaweb. Add 9 nozzle cones at bottom y=0.3? If base at 0, nozzles protrude below? The rocket base should be nozzle exit? To sit on pad, nozzles at y=0 maybe. But then engine section from 0 to 7. Add nozzles as cylinders from y=-0.5 to 0? The base can be at nozzle exit. If nozzles extend below base, rocket group base should be at nozzle exit; engine section at y=7. Hmm. Let's define rocket base (bottom of nozzles) at y=0. Engine section from y=0.9 to 7.9? Nozzles from 0 to 1.2. Body from y=7 to 49. It's okay. But physics base altitude should be bottom of rocket. If nozzles at y=0, fine. Pad mount at y=2.5, rocket base y=2.5. Good.
  - Nozzles: 9 positions: center and ring. Use CylinderGeometry(top radius 0.35, bottom radius 0.55, height 1.2, openEnded true). Position y=0.6, top at 1.2? Need nozzle bell wider at bottom. CylinderGeometry(0.35,0.55,1.2) centered; position y=0.6, bottom at 0. Good. Material dark metal. Ring positions radius 1.1 around, center at 0. Each nozzle radius. Good.
  - engine section: cylinder radius 1.85 height 7, position y=4.5? If nozzle top at 1.2, engine section from 1.2 to 8.2? Let's build:
    - nozzle height 1.4 from y=0 to 1.4.
    - engine section from y=1.2 to y=8.2 (height 7), center 4.7.
    - first stage body from y=8.2 to y=50.2 (height 42), center 29.2.
    - interstage from y=50.2 to y=54.2 (height 4), center 52.2, dark.
    - second stage from y=54.2 to y=63.2 (height 9), center 58.7, white.
    - fairing from y=63.2 to y=70.2 (height 7), center 66.7. Use Lathe? Simpler: CylinderGeometry(0.5? top radius) plus cone. Use a `LatheGeometry` for ogive fairing:
      points: (1.85,0), (1.8,2), (1.5,4), (1.0,6), (0,7). Need LatheGeometry with Vector2 points, segments 32. Position at y=63.2. But LatheGeometry points are x radius, y height. Good. Use white. It creates nose fairing. Add maybe dark band at fairing base.
      Total height 70.2. Good.
  - Markings texture on first stage body: Cylinder map. Need cylinder UV. Use whiteMat with map. If map white background, okay. But map will also tint engine? no.
  - Add a black band around interstage via cylinder slightly larger radius 1.86 height 4.
  - Add flag/lettering via texture. Good.
  - Add raceway (thin cylinder/cable) along side? Use BoxGeometry 0.15x? Maybe add a thin cylinder along body for realism. Use a small box at x=1.8? Could add.
  - Grid fins? Add 4 small boxes near top of first stage. Maybe not necessary.
  - Landing legs? Falcon 9 has legs, but maybe not visible. Could add dark bands.
- Need rocket cast shadows. Set each mesh castShadow/receiveShadow. Good.

Need materials physically based. Use MeshPhysicalMaterial for white body, MeshStandardMaterial for others. Good.

Need flame plume attached to rocket group. Add plume mesh at y maybe 0 (nozzle exit) with position -height/2? If rocket group base at nozzle exit y=0, plume extends below y=-35. But at launch, plume below pad, could be underground. Actually rocket base at pad y=2.5, plume extends downward into pad/trench. That's realistic; flame goes into trench. At launch, the rocket lifts, plume below. At t=0, rocket base at y=2.5, plume extends to y=-32.5, hidden under pad? It will be visible through trench maybe. But pad concrete may occlude. Need flame visible. We can position plume starting at y=-0.5 and maybe not fully below ground. At launch, flame trench lets it go down. We can set plume height 25, base y=2.5, extends to -22.5; it will be under pad and invisible due depth. But flame light and glow visible. To look like liftoff, need plume visible around pad. Maybe set plume to start at y=0 and length 20 downward; since ground at y=0, plume below ground. It will be occluded by pad. Could move plume sideways? Hmm. The initial flame should be visible at nozzles, and smoke. As rocket lifts, plume emerges. We can set plume mesh `renderOrder` and `depthTest=false`? That would make it visible through pad, not realistic but flame glow. Better set flame visible even below ground? Could be okay. Use additive blending and depthTest true. At t=0, only top near nozzles visible above pad? Actually nozzle exit y=2.5, plume below ground y<0 occluded. But there is a trench (dark box) with no depth? The trench box at y=1.55, so plume under it hidden. Smoke hides. We can make plume not extend below ground at t=0 by scaling? Or add a separate bright core at nozzles. Good.
- For visual liftoff, the bright glow sphere at nozzle and smoke. Plume becomes visible as rocket climbs above pad. Fine.
- Maybe set plume vertical position y=-height/2 but at t<5, scale y small. Update scale based on alt and t. At t=0, plume length maybe 8m, mostly in trench. Smoke. Good. Use scaleY = 0.3 + ...? Hmm. Let's set plume geometry height 30, position y=-15. At t=0, scaleY=0.4 => extends to -6m below base (y=2.5 -> -3.5), hidden. As it lifts, plume visible. Good.
- Update `plume.scale.set(widthScale, lengthScale, widthScale)`; base geometry height 30. LengthScale maybe 1 + alt/50000; at alt 0, 0.5 maybe? But then flame length 15m. At alt 100km, 3.0. Good. widthScale = 0.8 + alt/100000. Need after burn hide.

Need engine glow and light:
- `const flameGlow = new THREE.Mesh(new THREE.SphereGeometry(2.2, 16, 8), new THREE.MeshBasicMaterial({color:0xfff2b0, transparent:true, opacity:0.9, blending:AdditiveBlending, depthWrite:false}))`; position y=0.5 maybe. Scale flicker.
- Light attached to rocket group at y=0.5.
- Update light intensity based on throttle and flicker. At after burn 0.

Need smoke spawn and light:
- `smokeUniforms.uPixelScale` for point size. Need update on resize. Also when camera fov. Good.
- Smoke points object at scene. Need position attribute, size, alpha, color. Preallocate maxParticles=800. Use arrays:
```
const MAX_SMOKE = 900;
const smokePositions = new Float32Array(MAX_SMOKE*3);
const smokeSizes = new Float32Array(MAX_SMOKE);
const smokeAlphas = new Float32Array(MAX_SMOKE);
const smokeColors = new Float32Array(MAX_SMOKE*3);
const smokeGeo = new THREE.BufferGeometry();
...
const smokeMat = new THREE.ShaderMaterial({ uniforms:{uPixelScale:{value:...}}, vertexShader,...});
const smoke = new THREE.Points(smokeGeo, smokeMat);
smoke.frustumCulled=false;
```
Need particles array of type. Use custom interface. When no particle, set alpha 0 and size 0. Points still draw but alpha 0. Good.
- Update loop:
```
const dtSmoke = Math.min(dtSim, 0.1);
for each active p: p.age += dtSmoke; if age>life deactivate; p.x += p.vx*dtSmoke; ...; p.vy += p.buoyancy*dtSmoke; p.vx *= 1 - 0.8*dtSmoke? ; p.size = lerp(size0,size1,age/life); p.alpha = opacity0 * (1 - age/life) * (1 - clamp(age/life,0,1))? 
```
Need smoke clouds rise after rolling. Use `p.vy += p.buoyancy * dtSmoke * smoothstep(age,0,life*0.3)`? Simpler: `p.vy += (4 + 6 * (p.age/p.life)) * dtSmoke;` and drag.
- Spawn function:
```
function spawnSmokeParticle(t: number) {
 const side = Math.random() < 0.5 ? -1 : 1;
 const x = side * (4 + Math.random()*8) + (Math.random()-0.5)*4;
 const z = (Math.random()-0.5)*18;
 const p = { x, y: 1.5+Math.random()*1.5, z, vx: side*(5+Math.random()*14), vy: 1+Math.random()*5, vz: (Math.random()-0.5)*10, age:0, life: 4+Math.random()*8, size0: 5+Math.random()*8, size1: 25+Math.random()*35, opacity0: 0.12+Math.random()*0.12, color: new THREE.Color().setHSL(0,0,0.8+Math.random()*0.12) }
```
Need color white/gray. Add. Use arrays.
- Spawn accumulator in updateVisuals:
```
if (s.t < 35 && s.alt < 1200) {
 const rate = s.t < 8 ? 45 : s.t < 20 ? 25 : 8;
 smokeSpawnAcc += simDt * rate;
 while (smokeSpawnAcc >= 1 && activeCount < MAX) { spawn; smokeSpawnAcc--; }
}
```
But at t=0, step has already advanced. Fine.
- Need active count. Use particle array with `.active`. For rendering, we can keep all particles in fixed slots. Simpler use array of fixed length objects? Preallocate `smokeParticles: SmokeParticle[]` length MAX, with active false. Spawn finds first inactive. But while loop maybe O(n). Fine. Or maintain ring index. Use `smokeIndex` cyclic, overwrite oldest. Need active. We'll preallocate max objects with active false. Spawn searches from `smokeCursor`. Simpler:
```
let smokeCursor = 0;
function spawn() {
 const p = smokeParticles[smokeCursor];
 smokeCursor = (smokeCursor+1)%MAX;
 p.active = true; ...
}
```
This overwrites active particles but okay. Update all. Need set inactive if age>life. But if overwritten, fine.
- Need color data. Use `p.color` as {r,g,b}. Set arrays.
- When update, for active set attributes; inactive alpha=0. Need mark attributes needsUpdate each frame. Good.

Need smoke shader:
Vertex:
```
attribute float size;
attribute float alpha;
attribute vec3 color;
uniform float uPixelScale;
varying float vAlpha;
varying vec3 vColor;
void main() {
 vAlpha = alpha;
 vColor = color;
 vec4 mv = modelViewMatrix * vec4(position,1.0);
 gl_Position = projectionMatrix * mv;
 gl_PointSize = clamp(size * uPixelScale / max(1.0, -mv.z), 1.0, 512.0);
}
```
Fragment:
```
varying float vAlpha;
varying vec3 vColor;
void main() {
 vec2 uv = gl_PointCoord - vec2(0.5);
 float d = length(uv) * 2.0;
 float a = smoothstep(1.0, 0.1, d);
 a = pow(a, 1.7) * vAlpha;
 if (a < 0.003) discard;
 gl_FragColor = vec4(vColor, a);
}
```
Need transparent true, depthWrite false, blending Normal. `smoke.renderOrder = 10`. Good.
- Pixel scale uniform: `const pixelScale = window.innerHeight * 0.5 / Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5));` Since point size formula uses sizeWorld * pixelScale / depth. At depth 100, size 20 -> 20* (500/100)=100px. Good.
- For camera far, at 100km, smoke particles near ground not visible.

Need maybe steam from pad at launch. Good.

Need flame light flicker:
```
const flicker = 0.75 + 0.25 * Math.sin(elapsed * 40) * Math.sin(elapsed * 13.7) + Math.random()*0.1
```
Use elapsed real or sim time. Use sim time. `plumeLight.intensity = s.t < BURN ? 1800 * flicker * (1 - s.alt/200000) : 0;` PointLight intensity maybe high. At high altitude, still plume visible. Use 2000. Need attenuation distance 200. At launch light pad. Good.
- Also add a spot? no.

Need update plume uniforms `uTime`, `uThrottle`, `uAltitude`.
- throttle = t < burn ? 1 : 0. At t<burn limited? The thrust might be limited near end, but throttle visual full. Could compute actual thrust/base? Not needed. Maybe reduce at end? No.
- `plume.visible = t < burn;` Also flameGlow visible.
- Scale: width = 0.7 + Math.min(alt/100000, 1.5); length = 0.4 + Math.min(alt/50000, 3.0); But at high altitude, plume grows. Use `const altKm = s.alt/1000; width = 1 + altKm*0.02; length = 1 + altKm*0.06;` At 100km width 3, length 7. Good. At ground length 1 => 30m, okay. Maybe scale base with t? At t=0, length 1. Fine.
- Plume shader alpha with uThrottle. Good.

Need perhaps add a secondary outer plume with orange transparent cylinder to add volume. Could add two cylinders: inner white-blue, outer orange. But custom shader enough. Maybe create `plumeOuter` with same geometry scaled 1.5, different material (additive orange) for bloom. Good but not necessary. Could add one.

Need camera and renderer:
```
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.1, 20000000);
camera.position.set(35, 8, 75);
const renderer = new THREE.WebGLRenderer({ antialias:true, logarithmicDepthBuffer:true });
renderer.setSize(...);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```
Need CSS for body canvas full screen no margin. Use style. `document.body.style.margin='0'; document.body.style.overflow='hidden';` Also set canvas display block.

Need `const composer = new EffectComposer(renderer); composer.addPass(new RenderPass(scene,camera)); const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.8, 0.5, 0.8); composer.addPass(bloom); composer.addPass(new OutputPass());`
Need import `OutputPass`. Types. Good.

Need maybe `renderer.setAnimationLoop(animate);`.

Need define `const clock = new THREE.Clock();`

Need `window.__ready` set after first frame. Use `let ready=false;`.

Need handle initial `rocketSim.reset()`? The rocket at time 0 on pad. Need set trail empty. Call reset at start. Good. However reset clears speed choice. Good.

Need mission overlay. Need `infoEl`, `speedEl`, buttons.

Need speed keys and buttons. Use:
```
const speedButtons: HTMLButtonElement[] = [];
function setViewerSpeed(speed: number | null) {
  chosenSpeed = speed;
  updateSpeedButtons();
}
function updateSpeedButtons() {
  for (const b of speedButtons) {
    const v = Number(b.dataset.speed);
    b.classList.toggle('active', chosenSpeed === v);
  }
}
```
Need `dataset.speed` string. For auto, no. For active if chosen. Buttons for 1,10,30. On click set chosen. Need reset clears choice, update buttons. But reset function inside rocketSim can call `updateSpeedButtons`? It is defined later maybe. Need avoid circular. We can define `let chosenSpeed: number | null = null;` before rocketSim. `reset()` sets `chosenSpeed = null; updateSpeedButtons();` But `updateSpeedButtons` must be defined before reset called at initialization? Function declarations hoisted. If using `function updateSpeedButtons(){}` later, hoisted. Good. But `speedButtons` maybe declared before. Need order. We'll define constants and rocketSim after functions? TypeScript allows function declarations. Use.

Need `__rocket` assign. Need also expose perhaps `setSpeed`? Not required. But tests may want to choose speed? They can dispatch keys. But could expose `setSpeed`? Extra. Maybe add `rocketSim.setSpeed = (s:number|null)=>...`? Not needed. But helpful. Since they only require state().speed. However testing viewer choice maybe key events. Fine.
- `reset()` clears viewer's choice: if reset called, chosenSpeed=null. Good.
- `speed` default: t<10 ? 1 : 10. But if chosenSpeed not null, speed = chosenSpeed. At reset t=0, chosen null, speed=1. After t>10, speed=10. Good.

Need step function with substeps. Need handle dt negative? Use if dt <=0 return? If step(0), still push trail? "one per step() call" even dt=0. We can push. For negative, ignore? Use `if (dt <= 0) { push trail; return; }`? Test might call step(0) expect trail? We'll push. For dt negative, no advancement but push? probably not. Use if dt <0 return; if dt===0 push. Good.
- Need state().speed uses current t. If step(dt) advances t, state speed may change. Fine.
- Need substep <=0.02. Use `let remaining = dt; while (remaining > 0) { const h = Math.min(0.02, remaining); integrate(h); remaining -= h; }`.
- Need integrate uses current t and pitch. For accuracy, use midpoint? Let's implement simple with evaluate at current t. But pitch changes slowly. For gravity, use alt. Fine.
- Need mass at current t within burn. At t=200 exactly mass dry? mass formula. Use `const mass = t < BURN ? M0 - (M0-DRY) * (t/BURN) : DRY;` At t just before 200 mass > dry; at t=200 dry. Good.
- Thrust base active if t < BURN. At t=200 zero. If substep crosses burn, use t start maybe still thrust for part. Better use if t < BURN. At 199.99, thrust; at 200.01 zero. Fine. Not critical.
- T = min(Tbase, 3*m*g0). If Tbase 0. Use `let thrust = t < BURN ? BASE_THRUST : 0; thrust = Math.min(thrust, 3*mass*G0);`
- Gravity g = G0 * (R/(R + Math.max(0, alt)))^2.
- Pitch compute function:
```
function pitchAt(t:number): number {
 if (t <= 10) return 0;
 return Math.min(0.5, 0.5 * (t - 10) / 140);
}
```
At t=150 =0.5. After =0.5. Never decreases. At t=10 0. Good.
- Acc net vertical = ay = thrust*cos(pitch)/mass - g. State acc should reflect net vertical acceleration. Use current computed acceleration at current state after step? In state() compute based on current t, alt, mass, pitch. Could update stored acc at each substep. Use `s.acc = ay` after integration. At t=0 before step, initial acc? We can compute in reset. Let's compute state() dynamically? Requirement state().acc (net vertical acceleration). Use stored `acc`. On reset set initial acc = BASE_THRUST/M0 - G0 = 2.943. Good. On step update.
- `vel` = vertical velocity. `speed` = sqrt(vx²+vy²). State speed field conflicts with playback speed! Wait `state()` has both `vel` and `speed`. But also playback speed: "Playback speed (the flight lasts minutes...) speed is the time scale... state().speed returns the current value." Aha! The state's `speed` is playback speed, not total velocity. But earlier state includes `{ t, alt (m), vel (m/s), acc ..., pitch, speed }`. They say "speed" maybe speed of rocket? Then later "state().speed returns the current value" of playback speed. Ambiguity: The state field `speed` is actually playback speed? They list `speed` at end, then later state().speed returns current playback speed. But they also earlier "vel (m/s)" and "speed"? Could be speed = total velocity? Let's parse:
"state(): { t, alt (m), vel (m/s), acc (net vertical acceleration, m/s^2), pitch (rad), speed }"
Then "Playback speed ... state().speed returns the current value"
So `speed` in state is playback speed, not rocket total speed. But they also list vel (m/s) maybe vertical velocity, and speed maybe total? Hmm. They explicitly say state().speed returns current playback speed, so must be playback. Then rocket total speed? They didn't include; but `vel` could be vertical velocity. For overlay velocity, can use sqrt? But state doesn't expose horizontal. We can expose extra `vx`, `horizontalSpeed`, `totalSpeed`. But the required `speed` must be playback speed. Need avoid confusion. The user says "state(): { t, alt (m), vel (m/s), acc ..., pitch, speed }" and later "state().speed returns the current value". So yes state().speed = playback speed. For mission data velocity, use `vel` (vertical) or compute total speed via extra fields. We can expose extra `vx` and `totalSpeed`. But don't use `speed` for rocket speed. In overlay, show `vel` perhaps. But "velocity" could be total. We'll show `totalSpeed`. Need state return object with `speed` as playback. Good.
- For physics state interface, `speed: number` is playback. Add `vx: number; totalSpeed: number; horizontal: number;`. `vel` is vertical velocity. The rocket's speed total = sqrt(vy^2+vx^2). We'll compute in state and use `totalSpeed`.
- Trail array points. Good.

Need `trail` one per step() call. Even if paused? Render loop doesn't call step. Tests call step. Good.

Need after burn, thrust zero, rocket coasts and may fall. Alt can go below pad eventually. Clamp. Good. If t huge, horizontal x keeps moving. State pitch stays 0.5. Gravity. Fine.

Need rocket cannot go below pad: In integrate after updating alt, if alt <0: alt=0; if vy<0 vy=0. Also x maybe. Good.

Need `acc` after clamp? At ground with vy 0, acc still negative gravity if no thrust. Fine.

Need `reset` set internal state to t=0, alt=0, x=0, vx=0, vy=0, acc initial. trail length 0. chosenSpeed=null. paused unchanged? maybe. If viewer choice clear. Need update visualization? Render loop will update next frame. But reset called by test maybe after. Fine. Need maybe call `updateSpeedButtons()` inside reset. Good.

Need __rocket object uses `paused` property. In render loop check `rocketSim.paused`. Good. The render loop should not call step when paused. It should still update camera? The rocket state static. Update visuals. Fine. If paused, speed still shown. Good.

Need "Playback speed ... speed is the time scale. It is 1 for the liftoff (t < 10 s) and then 10, unless the viewer chose a speed" Our state().speed uses chosen or auto. Good.

Need at t < 10, if viewer chose x30, speed=30. "unless viewer chose" yes.

Need maybe resetting speed choice when user presses 1/2/3. Buttons set. Good.

Need overlay update each frame with state speed. Show playback x. Mission data T+ time. Use formatting:
```
function formatTime(t:number): string {
 const m = Math.floor(t/60); const s = t - m*60; return `${m.toString().padStart(2,'0')}:${s.toFixed(1).padStart(4,'0')}`;
}
```
T+ 00:12.3. Alt km = s.alt/1000. Velocity m/s = s.totalSpeed. Use maybe 1 decimal.
- `infoEl.innerHTML = `<div>T+ ${formatTime(s.t)}</div><div>ALT ${ (s.alt/1000).toFixed(2) } km</div><div>VEL ${ s.totalSpeed.toFixed(1) } m/s</div><div>PITCH ${ s.pitch.toFixed(3) } rad</div><div>SPEED x${ s.speed }</div>`;` But innerHTML each frame okay. Need avoid XSS? fixed. Good.
- Buttons styling. CSS. Need create style element. Could use document.createElement('style') and append. Fine.

Need "three buttons" maybe in top right. Add buttons with data. Use `button.textContent = 'x1'`, etc. active class. Add to container.

Need "Show the speed and mission data in a small overlay." done.

Need no external assets. System fonts allowed. Canvas texture uses system font. Good.

Need compile strict zero errors. Need be careful with `getContext('2d')` returns CanvasRenderingContext2D | null. Use non-null assertion `!`. But if null at runtime? Canvas always supports. Use `const ctx = c.getContext('2d'); if (!ctx) throw new Error...`. Good.

Need `THREE.CanvasTexture` colorSpace. For roughness maps? no.

Need `THREE.SRGBColorSpace` type. Good.

Need imported addons:
```
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```
Need maybe `Sky` not used. Fine.

Need CSS canvas full screen. `renderer.domElement.style.display='block'`. Body margin 0.

Need build scene function. Could use all code in one file. Need avoid top-level await. No.

Potential compile issues:
- `THREE.MathUtils.smoothstep` signature? It exists. `THREE.MathUtils.smoothstep(x, min, max)`. Good.
- `THREE.MathUtils.clamp`. Good.
- `THREE.MathUtils.degToRad`.
- `THREE.Color.setHSL`. Good.
- `BufferGeometry.setAttribute` with `THREE.BufferAttribute`.
- `PointsMaterial` opacity property. `stars.material` type maybe Material | Material[]. Need cast to PointsMaterial. Since we create `const starsMat = new THREE.PointsMaterial(...)`, keep reference. Use. Good.
- `UnrealBloomPass` constructor types expect Vector2, strength, radius, threshold. Good.
- `EffectComposer.setPixelRatio` may exist. To avoid uncertainty, don't call. Use `composer.setSize(window.innerWidth, window.innerHeight)` and renderer pixel ratio maybe internal created with renderer pixel ratio. On resize, composer.setSize. Good. If pixel ratio changed, not. Use pixel ratio fixed maybe. On resize not change. Fine.
- `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` before composer. Composer constructor uses renderer. Good. On resize, no change in pixel ratio. Fine.
- But `composer.setSize(window.innerWidth, window.innerHeight)` uses pixel ratio internal. Good.
- `renderer.setSize` sets canvas CSS width/height. Good.
- `camera.aspect`.
- `renderer.outputColorSpace` exists. Good.
- `renderer.toneMapping` etc.
- `renderer.domElement` append.

Need `window as any` casts. `(window as any).__scene = scene;` etc. Good.

Need TypeScript strict with `noImplicitAny`. Use explicit types for arrays and params. Need define interfaces. Need no implicit any. Functions parameters typed. Object literal methods typed? We can assign as `const rocketSim: RocketSim = { ... }`. Methods inside object still inferred. Fine.

Need define `interface SmokeParticle` etc. Use `const smokeParticles: SmokeParticle[] = [];` with loop. Need initialize MAX particles. Good.

Need `createBeam` function typed. Use `group: THREE.Group, a: THREE.Vector3, b: THREE.Vector3, radius: number, material: THREE.Material`. Good. `material` type `THREE.Material`. Mesh accepts Material.

Need `createLatticeMast` function typed. Use group. Good.

Need `makeConcreteTexture` returns THREE.CanvasTexture. Use `document.createElement('canvas')`. Good.

Need potential strict error: `b.dataset.speed` could be undefined. Use `const v = Number(b.dataset.speed ?? '0')`. Good. `b.classList.toggle`. Good.
- `speedButtons` array typed `HTMLButtonElement[]`.
- `infoEl` typed `HTMLDivElement`.
- `el` etc.

Need "window.addEventListener('resize'...)" typed. Good.
- Keydown event `KeyboardEvent`. Good.

Need "window.__ready" property dynamic. Fine.

Need camera position/look target. Use `THREE.Vector3`. Good.

Need update visuals function with parameters `(dtReal:number, dtSim:number, elapsed:number)`. Use. `elapsed` from clock.getElapsedTime? Clock getDelta and getElapsedTime? Note `clock.getDelta()` resets. `getElapsedTime()` calls getDelta? Actually Clock.getElapsedTime calls getDelta internally? In Three, `getElapsedTime()` updates elapsedTime and calls getDelta? Let's check: Clock.getDelta computes diff and updates; getElapsedTime calls getDelta? It does `this.elapsedTime += this.getDelta(); return this.elapsedTime;` So calling both can mess. Use a separate `let simElapsedReal = 0;` or use `const elapsed = clock.elapsedTime` after getDelta? `clock.elapsedTime` is public. Use `const delta = clock.getDelta(); const elapsed = clock.elapsedTime;` Good. `clock.elapsedTime` property. Good.
- Use elapsed for flicker? Could use sim time `s.t` for flicker; better.
- Need update smoke with dtSim. Use `Math.min(dtSim, 0.1)`.

Need initial `rocketSim.reset()` before animation. This calls updateSpeedButtons; speedButtons maybe initialized? If reset before buttons created, updateSpeedButtons uses empty array. Fine. But chosenSpeed var defined. Need order. Let's structure:
1. Imports, constants, interfaces.
2. Renderer/scene/camera setup.
3. Textures and scene creation.
4. Rocket visual.
5. Physics rocketSim definition.
6. Smoke system.
7. UI.
8. Animation.
But rocketSim reset may call updateSpeedButtons defined in UI. Function declaration hoisted even if UI later. `speedButtons` array declared before? If `const speedButtons: HTMLButtonElement[] = []` declared after rocketSim but before reset call, reset called after all declarations. Good. We can call reset after UI setup. Fine.

Need avoid temporal dead zone: reset method not called until after all consts initialized. Good.

Need physics object references `chosenSpeed`, `trail`. Define chosenSpeed before rocketSim. `const trail: {x:number;y:number;z:number}[] = [];`. Good.

Need `rocketSim` state method computes playback speed:
```
speed: chosenSpeed !== null ? chosenSpeed : (s.t < 10 ? 1 : 10)
```
But inside state, use `t` variable. Good.
- reset sets chosenSpeed = null; updateSpeedButtons(); This uses function. Good.

Need `RocketState` interface:
```
interface RocketState {
 t: number;
 alt: number;
 vel: number;
 acc: number;
 pitch: number;
 speed: number; // playback
 x: number;
 vx: number;
 totalSpeed: number;
}
```
Return. Good.

Need `RocketSim` interface:
```
interface RocketSim {
 reset(): void;
 step(dt: number): void;
 state(): RocketState;
 trail: { x:number; y:number; z:number }[];
 paused: boolean;
}
```
Need maybe `setSpeed`? Not in interface. Fine.

Need internal state variables. We can keep `let simT=0; let simAlt=0; let simX=0; let simVy=0; let simVx=0; let simAcc=0;`. `reset` resets. `step` updates. `state` returns object with t:simT etc and speed computed. Good.

Need `PAD_BASE_Y` constant. Use in trail world y. Need state alt is above pad. Trail world y = PAD_BASE_Y + simAlt. Good. Need rocketGroup position y same. Good.

Need physics integration:
```
function integrate(h: number): void {
  const pitch = pitchAt(simT);
  const mass = simT < BURN ? M0 - (M0 - DRY) * (simT / BURN) : DRY;
  const base = simT < BURN ? BASE_THRUST : 0;
  const thrust = Math.min(base, 3 * mass * G0);
  const g = G0 * Math.pow(R / (R + Math.max(0, simAlt)), 2);
  const ax = thrust * Math.sin(pitch) / mass;
  const ay = thrust * Math.cos(pitch) / mass - g;
  simVx += ax * h;
  simVy += ay * h;
  simX += simVx * h;
  simAlt += simVy * h;
  simT += h;
  if (simAlt < 0) { simAlt = 0; if (simVy < 0) simVy = 0; }
  simAcc = ay;
}
```
Need if simT crosses 200 during substep, base thrust applied for entire substep. Fine. Could compute mass at mid. Not necessary. But to be more accurate, use midpoint:
```
const midT = simT + h*0.5;
const pitch = pitchAt(midT);
const mass = midT < BURN ? M0 - ... : DRY;
...
```
But state t after. Good. Use mid for thrust/gravity? alt current. Fine. Use current? Either.

Need state vel = simVy. acc = simAcc. totalSpeed = sqrt. Good.

Need `step(dt)`:
```
const q = Math.max(0, dt);
if (q === 0) { pushTrail(); return; }
let remaining = q;
while (remaining > 0) {
 const h = Math.min(0.02, remaining);
 integrate(h);
 remaining -= h;
}
pushTrail();
```
Need if dt negative, q=0 -> push? Maybe. Use `if (dt <= 0) { if (dt === 0) push; return; }`. Let's implement:
```
function pushTrail(): void { trail.push({ x: simX, y: PAD_BASE_Y + simAlt, z: 0 }); }
```
Step:
```
if (dt <= 0) { if (dt === 0) pushTrail(); return; }
...
pushTrail();
```
Good.

Need reset initial acc. At t=0, thrust base, mass m0, pitch 0, g0: `simAcc = BASE_THRUST / M0 - G0;`. Good.

Need "The mass falls linearly from m0 to dry during burn." done.

Need "Thrust limited to 3*m*g0 (throttle) and zero after burn." done.

Need "Pitch is 0 at liftoff; after 10s starts to grow (gravity turn), reaching about 0.5 at 150, never decreases." done.

Need "fixed substep at most 0.02." done.

Need "rocket cannot go below the pad." done.

Need "trail array one per step call." done.

Need render loop calls `step(min(delta,1/30)*speed)` when not paused. We need use state().speed. But note `state().speed` is playback speed. Good.

Need "After first frame rendered, __ready true." Use composer.render then set. Good.

Need "Expose __scene, __camera, __renderer." done.

Need "No external assets." done.

Need "atmospheric scattering in sky (Sky addon or own shader)" own shader. Good.

Need "aerial perspective (distant things paler and bluer)" fog. Good.

Need "bloom for flame (UnrealBloomPass)" done.

Need "procedural textures (canvas or shader) for concrete, ground and vegetation." We use canvas for concrete/ground/rocket/earth, vegetation via colors. Good.

Need "Liftoff: blinding white-yellow core at nozzles fading to orange, Mach diamonds welcome, flickering light from plume lights pad and rocket, large billowing white steam and smoke clouds roll sideways out of flame trench along ground then rise. Build clouds from many soft particles or sprites." done.

Need "Ascent: plume grows longer and wider as air thins; contrail stays in sky and drifts slowly." We have plume scale. Contrail line stays at trail points; drifts slowly? Requirement contrail stays and drifts slowly. Our trail points are fixed in world as rocket moves; they don't drift. Need add slight drift to contrail? "stays in the sky and drifts slowly." Could implement trail rendering with a drift offset based on age? Since trail points are fixed from physics. We can render a separate contrail mesh with positions offset by wind over time. But trail array must be world points one per step. The visible contrail can drift. Need implement. Could apply a shader/time uniform or update positions with drift. Simpler: when updating trail geometry, add a small drift offset for older points: `x += windX * (currentSimTime - pointTime)`? But trail points don't store time. We can store a parallel time array? Or use index-based age relative to newest. Since trail points are added one per step call, not fixed dt necessarily. Could approximate drift based on index position. But need visible contrail that drifts slowly. At high altitude, wind maybe. We can add drift to older points: use index `i` and total n; ageFactor = (n-1-i)/n; offset x += ageFactor * 20? That would curve the contrail, but not drift over time. Need dynamic. Could store `trailAge` array parallel to trail? But requirement trail array same object, can have extra arrays. In `pushTrail`, also push current simT to `trailTimes`. But reset must clear. Then render geometry offset by a slow wind vector times (currentSimT - pointTime) * small factor? At speed x30, drift fast. But visible. Use `const drift = new THREE.Vector3(2.0, 0.5, 0.8);` and offset older points by `(simT - pointTime) * drift * 0.2`? That is not small: after 100s, 40m. Good. But the rocket trail points already fixed; adding drift shifts them. Need not affect physics. Use parallel `trailTimes: number[]`. Reset length=0. Step push time. In render update, for each point, age = simT - trailTimes[i]; offset = drift * age * 0.05? At 100s, 10m. Slow. Need "stays in the sky and drifts slowly." Use 0.3 m/s wind. Age 100s -> 30m. Fine.
- But at high altitude, the contrail is huge; drift small. Fine. Use `driftX = 0.5 * age`, `driftZ = 0.2 * age`. Could distort. Good.
- Need trail geometry positions = point + drift. The trail array remains original world points. Good.
- For rendering, we also use trail points for points. Good.
- Need maybe contrail width grows with altitude? Line and points constant. Fine.

Need `trailTimes` array. In reset, length=0. In step push `simT` (after step). Good.
- If tests call step(dt), trail array length matches. Good.

Need updateTrailGeometry uses `const n = rocketSim.trail.length;` and `const times = trailTimes`. Use `const age = Math.max(0, simT - trailTimes[i])`. Offset. Good. If trailTimes missing? Should match.
- Need if trail length > capacity. Implement dynamic.
- `trailGeo.setDrawRange(0,n)`.

Need contrail line material. `new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.NormalBlending })`. Points material opacity 0.4. At high altitude, visible against black. Good.
- Render order maybe 5. `trailLine.renderOrder = 5; trailPoints.renderOrder = 6;`
- Use `trailPoints.frustumCulled=false`.

Need maybe line starts at pad, so at launch, trail points at pad. Good.

Need update scene visuals:
```
function updateVisuals(dtReal: number): void {
 const s = rocketSim.state();
 const baseY = PAD_BASE_Y + s.alt;
 rocketGroup.position.set(s.x, baseY, 0);
 rocketGroup.rotation.z = -s.pitch;
 // plume
 const burning = s.t < BURN;
 plume.visible = burning;
 glow.visible = burning;
 if (burning) {
   const altKm = s.alt/1000;
   const width = 0.8 + Math.min(altKm*0.03, 2.0);
   const length = 0.5 + Math.min(altKm*0.08, 4.0);
   plume.scale.set(width, length, width);
   plumeMat.uniforms.uTime.value = s.t;
   plumeMat.uniforms.uAltitude.value = s.alt;
   plumeMat.uniforms.uThrottle.value = 1;
   const flicker = ...
   plumeLight.intensity = 2000 * flicker * (1 - Math.min(s.alt/500000,0.9)); // at high still
   glow.scale.setScalar(1 + 0.2*flicker);
 }
 // sky
 sky.position.copy(camera.position);
 skyMat.uniforms.uAltitude.value = s.alt;
 stars.position.copy(camera.position);
 const starAlpha = THREE.MathUtils.smoothstep(s.alt, 70000, 100000);
 (stars.material as THREE.PointsMaterial).opacity = starAlpha;
 // fog
 scene.fog.density = ...
 // local terrain visibility
 localGroup.visible = s.alt < 30000; // maybe also earth? 
 // camera
 const center = new THREE.Vector3(...)
 const blend = THREE.MathUtils.smoothstep(s.alt, 60, 110);
 const chase = center.clone().add(new THREE.Vector3(50, 25, 60)); // wait center already includes center offset; camera should be near rocket center. Offset length 82.
 const launch = new THREE.Vector3(35, 8, 75);
 const desired = launch.clone().lerp(chase, blend);
 camera.position.copy(desired);
 camera.lookAt(center);
 // update overlay
 ...
 // smoke
 updateSmoke(simDt? need pass)
}
```
Need if alt <60, blend 0, camera fixed at launch, lookAt center. Good. At alt=110, chase. At alt=60-110, camera moves. The chase offset from center. But center already computed from rocket base and pitch. Good.
- At high altitude, camera position = center + (50,25,60) = rocket center plus 82m. Within 100. Good. But at low altitude transition, camera may be at launch position (35,8,75), and rocket center at alt 60: y=95. Distance sqrt((50-?)?) maybe >100. But at alt=60 blend 0, camera still launch. At alt=110 chase. Requirement after clears tower 85. At alt=85 blend ~0.5, camera between launch and chase. Distance maybe 120. At alt=110 within 82. Good enough "about 100m". Could start blend at 70 and end 100. At alt=85 blend 0.5? smoothstep((85-70)/30)=0.5. Distance? launch (35,8,75), chase center+offset. Rocket center at alt 85 y=120, center x maybe small. chase = (50+?, 145, 60). desired midpoint (42.5,76.5,67.5), distance to rocket center (0,120,0) = sqrt(42.5²+43.5²+67.5²)=89.5. Good. At alt=80 blend smoothstep((10)/30)=0.26? Actually smoothstep 0.33 -> 0.26, distance maybe 100. Good. Use blend 70-110. At alt=85 factor (15/40)=0.375 smooth 0.316, distance maybe? launch distance at y=120: sqrt(35²+112²+75²)=139; midpoint maybe 110. Slight. Use blend 60-95. At alt=85 factor (25/35)=0.714 smooth 0.79, distance near 90. Good. At alt=60 blend 0. At alt=95 full. Tower 85, by 95 chase. Good. Use smoothstep(alt, 60, 95). At alt=85 ~0.79. Good.
- But at alt=60, rocket center y=95; camera launch distance sqrt(35²+87²+75²)=123. Not chase yet. "once clears tower" tower ~85. okay.
- Could use blend 50-90. At 85 full. Use 60-90. Smooth. Good. Let's use 60-95.

Need update camera before rendering; sky position uses camera position. Need call `updateVisuals` before `composer.render`. In animate:
```
const delta = clock.getDelta();
const cap = Math.min(delta, 1/30);
const preSpeed = rocketSim.state().speed;
if (!rocketSim.paused) rocketSim.step(cap * preSpeed);
updateVisuals(delta, cap * preSpeed);
composer.render();
```
But updateVisuals uses `simDt` for smoke. Need pass `const simDt = rocketSim.paused ? 0 : cap * preSpeed;` But if step changes state speed? Use preSpeed. Good.
- Need if paused, no smoke update? Maybe smoke still drifts. Could update with 0. Fine.
- Need update sky after camera position. Good.

Need `updateSmoke(simDt, s)` maybe after rocket state. Spawn based on s.t. But if paused, no spawn. Smoke should maybe continue moving? If paused, paused simulation should freeze? The paused flag says when true render loop does not call step. It doesn't say smoke. For consistency, freeze smoke. Use simDt=0. Good.

Need `updateSmoke` with `dt: number`. Use `Math.min(dt, 0.1)`. Spawn if dt>0. Use `smokeSpawnAcc += dt * rate` maybe. At t<10, rate 40. At t<25, 20. Good. But at x1, dt per frame 0.033, spawn 1.3 per frame. Fine.
- Need `active` particles. Use `smokeParticles` initialized to MAX. For each update, if active. If not active, set alpha 0. Need set position arrays. At end mark needsUpdate. Good.
- Need `smokeGeo.attributes.position.needsUpdate = true` etc. Need type casting: `(smokeGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;` Or store attributes. Better store references:
```
const smokePosAttr = new THREE.BufferAttribute(smokePositions,3);
...
smokeGeo.setAttribute('position', smokePosAttr);
...
smokePosAttr.needsUpdate = true;
```
Need alpha attr. Good.
- Need in vertex shader attribute names position, size, alpha, color. Use `attribute vec3 color;` but if `BufferGeometry` has `color` attribute, Three may inject? Custom shader uses. Fine. But material with vertexColors? no. Need avoid uniform name conflicts. Good.
- Need `THREE.ShaderMaterial` vertexShader. No `#include`. Fine.

Need smoke spawn positions relative to pad ground. At t<10, rocket base y=2.5. Smoke at y=1.5. It may be below camera. Good. Spawn from trench sides x ±? We have pad size 40x30. Trench center. Spawn x side * 6..14, z random -12..12. Velocity sideways. Good.

Need smoke color. Use grayscale 0.75-0.95. Some slightly warm? Maybe white. Use `p.r = 0.8+...`. Good.

Need maybe add static pad steam? no.

Need "large billowing white steam and smoke clouds that roll sideways out of the flame trench along the ground and then rise." Our particles roll sideways and rise due buoyancy. Good. Need many particles. Use 700 max. At spawn rate 40/s for 10s = 400, then 20/s for 25s = 700. Good. Overwrite. Fine.
- Need initial smoke at t=0? Step advances t to 0.033; spawn. Good.

Need "flame trench" visible. Create trench with dark opening. Maybe add side walls. Good.

Need "launch tower next to rocket" done.
Need "lightning protection masts around pad" done.
Need "roads and low buildings around it" done.
Need "Atlantic Ocean on horizon behind pad" need ocean plane and earth texture. Ensure ocean visible behind pad at low altitude. Camera at (35,8,75) looking at rocket center (0,35,0). The horizon behind pad is in direction toward -z? Camera z=75, looking toward z=0 and up; background behind rocket is up, not horizon. But in lower frame, ocean maybe not. At liftoff, camera looks up. Requirement setting; maybe when camera tilts later. But we can set camera initial position on other side? If camera at z=-80 looking toward +z, ocean behind camera not visible. Need ocean on horizon behind pad in view. If camera at z=75 looking at pad, the pad at z=0, beyond pad is z negative (ocean). The view direction from camera to rocket is toward -z and up; behind rocket is -z further, which is ocean. But looking up means horizon not in frame? Camera at y=8, target y=35, pitch angle ~ atan((35-8)/distance 75?) ~20°. Vertical fov 55°, so lower part of frame includes horizon at 0°? The center view is +20°, lower edge -7.5°, so horizon (0°) is in lower frame. Beyond pad at -z, ocean horizon visible in lower frame. Good.
- Land plane centered z=2500 range -500..5500; ocean beyond -500. Camera z=75, looking toward -z, ocean starts 575m beyond pad, visible at horizon. Good. Add ocean plane from z=-? Let's create land plane size 6000x6000 centered z=2500 (range -500 to 5500). Ocean plane size 30000x30000 at y=-0.2 center z=-5000. It will cover entire area under land too, but land plane at y=0 covers center. Ocean visible beyond z<-500. Good.
- Add coastline maybe a strip. Fine.
- Earth sphere below. Good.

Need "Flat land with green scrub vegetation" land plane with texture. Good.

Need "pale hazy sky near horizon (fog or haze toward distance)" sky shader haze and fog. Good.

Need "physically based materials, ACES tone mapping, shadows from sun" done.
Need "atmospheric scattering" sky shader.
Need "aerial perspective" fog.
Need "bloom" done.

Need "curve of Earth" Earth sphere. Good.

Potential issue: Earth sphere with radius 6,371,000 centered at y=-R, top at y=0. But camera near pad at y=8, inside? The Earth sphere surface at y=0, camera above. The sphere is below. Good. The sphere geometry backside? We view from outside the sphere? Camera is just above the surface (outside sphere). Earth sphere is solid, we see top exterior. Good. At high altitude, outside. Fine.
- The sphere's top is at y=0. But local ground plane at y=0. It will z-fight with sphere at same y. Set earth top at y=-2 by center -R-2. Good. Land plane at y=0.02. Ocean y=-0.1. At high altitude, earth below by 2m, fine.
- Earth sphere texture at top pole. Good.

Need maybe Earth sphere is huge and camera far 20,000,000. At ground, horizon distance? The sphere surface top at y=-2, local ground plane at y=0 extends 6000, earth beyond. The earth sphere will be visible at horizon, with texture. Good.

Need maybe ocean plane at y=-0.1 extends 30km, but earth sphere below. Good.

Need fog at ground density 0.00008. At distance 6000, fog factor exp(-(0.00008*6000)^2)? FogExp2 uses exp(-density^2 * depth^2)? Actually exp(-(density*depth)^2). At 6000, 0.48²=0.23 => 0.79. Pale. Good. At horizon, ocean paler. Fine.

Need create localGroup for terrain objects, hide at >30000. But Earth sphere remains. Need rocketGroup not in localGroup. Good.
- `localGroup` includes ground, ocean, pad, tower, masts, buildings, vegetation, roads. Hide at alt >30000. But at 30km, the pad is tiny; hide. The trail line remains. Good.
- But if hidden, the smoke points still visible at ground? They should fade by then. Smoke life < 12s; after 30s no. Fine.
- The rocket launch tower disappearing at 30km might be noticeable if looking down? tiny. Fine.

Need maybe ground plane at high altitude hidden, so Earth sphere shows. Good.

Need update `localGroup.visible = s.alt < 30000;`. At alt 30km, switch. Could use fade? Not needed.

Need `earth` not in localGroup. Good.
- `smoke` not in localGroup? It is at ground; should hide if localGroup hidden? At high altitude no active. Could keep. Fine.
- Trail not localGroup.

Need build scene with localGroup.

Need create ground plane `new THREE.PlaneGeometry(6000, 6000, 1,1)` rotate -PI/2. Material map. `position.set(0, 0.0, 2500)`? Wait plane centered at (0,0,2500) covers z -500..5500. But pad at z=0; land extends behind camera. Good. However camera at z=75, land covers. Ocean beyond -500. Good.
- But if ground plane centered z=2500, the pad at z=0 is near north edge of land (500m from ocean). Good. Coastline behind pad at z=-500. Nice.
- Ocean plane center z=-5000, size 30000, y=-0.2. It covers z -20000..10000, including under land, but land covers. Good.
- Ocean visible from z<-500. Good.

Need roads: road from pad extending south (positive z) and east/west. Use plane rectangles y=0.05. `new THREE.PlaneGeometry(12, 500)` rotated -PI/2, position (0,0.05,250) maybe. But pad at z=0, road extends z=0..500. Good. Another road x direction. Use material asphalt. Good.
- Buildings: place around roads. Good.

Need ground texture and vegetation. Use `makeGroundTexture`. For vegetation, maybe instanced low bushes. Need scatter avoiding ocean z<-400 and pad radius. Use 600 instances within x ±2000, z -300..4000. Use random. Good. `THREE.IcosahedronGeometry(1, 0)` maybe 20 triangles. Scale random 1-3, y 0.5. Position y=0.3. Use green colors. Need material `new THREE.MeshStandardMaterial({ color:0x3d6b36, roughness:1, metalness:0 })`; with instanceColor, no need vertexColors? In Three, `InstancedMesh` with `setColorAt` uses instanceColor and material color multiplies. It should work. Need set `mesh.instanceMatrix.needsUpdate = true; mesh.instanceColor!.needsUpdate = true;` after loop. But `instanceColor` type may be `InstancedBufferAttribute | null`. Use optional. Good.
- Could add some taller trees? no.

Need pad concrete texture. Create `const concreteTex = makeConcreteTexture(); concreteTex.wrapS = concreteTex.wrapT = THREE.RepeatWrapping; concreteTex.repeat.set(4,3);` Material MeshStandardMaterial map. Good.
- Pad slab mesh cast/receive. Use BoxGeometry. UV mapping on box. Texture repeat. Good.
- Trench dark material. Add trench opening plane. Maybe create a rectangular `BoxGeometry(10,0.2,22)` at y=1.55, color 0x111111. It sits on top of slab; not hole but looks dark. Add two concrete walls? To look like flame trench, add dark box recessed maybe. Good enough. Add steam spawn from sides.

Need tower and masts:
- Materials gray metal. Use `createBeam`. Need group. For tower, add legs and cross braces. Let's write helper:
```
function addLattice(group: THREE.Group, cx:number, cz:number, width:number, depth:number, height:number, segments:number, material:THREE.Material): void {
 const halfW = width/2, halfD = depth/2;
 const corners = [
  new THREE.Vector3(cx-halfW,0,cz-halfD),
  new THREE.Vector3(cx+halfW,0,cz-halfD),
  new THREE.Vector3(cx-halfW,0,cz+halfD),
  new THREE.Vector3(cx+halfW,0,cz+halfD)
 ];
 // vertical legs
 for (const c of corners) addBeam(group, c.clone(), c.clone().setY(height), 0.12, material);
 // horizontal rings and diagonals
 for (let y=0; y<=height; y+=segments) {
   const y0 = Math.min(y, height);
   const y1 = Math.min(y+segments, height);
   const pts0 = corners.map(c=> new THREE.Vector3(c.x, y0, c.z));
   const pts1 = corners.map(c=> new THREE.Vector3(c.x, y1, c.z));
   // horizontal at y0
   for (let i=0;i<4;i++) addBeam(group, pts0[i], pts0[(i+1)%4], 0.08, material);
   // diagonals between levels
   for (let i=0;i<4;i++) addBeam(group, pts0[i], pts1[(i+1)%4], 0.07, material);
 }
 // top horizontal
 ...
}
```
Need not add horizontal at every level? segments=10. Height 85 -> 9 levels. Good. For lightning masts height 100, width 3, segments 15 -> 7 levels. Good.
- Tower center x=-10,z=0, width 6, depth 6, height 85. Segments 10. Add cross braces. Add umbilical arm? Add beam from tower to rocket at y=40? But tower x=-10, rocket x=0. Add arm beam from (-10,40,0) to (-2,40,0). Good. Maybe add at y=30 and 55. But if rocket launches, arm stays; okay.
- Lightning masts at four corners: (-45,-40),(45,-40),(-45,40),(45,40). Height 100, width 3. Good.
- Add lightning mast tops maybe small spheres. Good.

Need maybe tower casts shadow. Fine.

Need rocket base on launch mount. Add a launch mount group at pad: four steel legs from y=1.5 to 2.5 around x ±2.5, z ±2.5. Use `CylinderGeometry` or boxes. The rocket base at y=2.5. Add `BoxGeometry(0.5,1,0.5)` etc. This mount could be visible. Good. Add to localGroup. Also umbilical arms from tower. Good.

Need rocket group's base at PAD_BASE_Y=2.5. The rocket's nozzle bottoms at y=0 local, so world y=2.5. Good.

Need maybe pad top at 1.5. Mount legs from 1.5 to 2.5. Rockets nozzles at 2.5. Good. Great.

Need build rocket with total height 70. We'll create:
- nozzle: height 1.2, bottom local y=0.
- engine section: from y=1.2 to 8.2 height 7, center 4.7.
- first stage: y=8.2 to 50.2 height 42, center 29.2.
- interstage: y=50.2 to 54.2 height 4, center 52.2, dark.
- second stage: y=54.2 to 63.2 height 9, center 58.7.
- fairing: y=63.2 to 70.2 height 7, lathe. Add fairing base cylinder maybe.
Total 70.2. Good.
- Add grid fins near y=48 on four sides: BoxGeometry(1.2,0.2,1.5)? Position x=1.8? Actually small. Add 4 boxes around.
- Add raceway: thin cylinder along body at x=1.75? Could use a BoxGeometry(0.15,42,0.15) at x=1.7, y=29.2. But body radius 1.85, so at x=1.75 it intersects. Fine.
- Add black band at y=8.2? Engine section dark. Interstage dark. Good.
- Add engine section with darker band. Good.
- Add bottom octaweb: cylinder radius 1.9 height 0.6 at y=1.2? maybe.
- Add landing legs? not necessary.

Need rocket texture map on first stage. `whiteMat` with map. But texture white background. Need material color 0xffffff. Good.
- For second stage, use plain white material (no map). For fairing, plain white. Good.
- Need "visible interstage and a darker band" done with dark cylinder.

Need rocket markings canvas texture. Draw:
```
const c = canvas 1024x1024; ctx.fillStyle='#f7f7f7'; fill;
// flag at left top? 
draw US flag rectangle x=120,y=120,w=180,h=100; red/white stripes, blue canton, white stars dots.
ctx.fillStyle='#1b1b1b'; ctx.font='bold 110px sans-serif'; ctx.textAlign='center'; ctx.fillText('SPACEX', 512, 520);
ctx.font='bold 70px sans-serif'; ctx.fillText('FALCON 9', 512, 650);
// vertical text? maybe.
```
Cylinder texture wraps; text maybe readable from one side. Good.
- Need flag and lettering. Done.

Need maybe apply map to body but texture repeat? If repeat 1,1. Good.
- In CylinderGeometry, UV wraps around circumference and height. The texture width 1024 maps around circumference; height maps vertical. Text may appear stretched horizontally? At circumference 11.6m, height 42m, aspect 0.276. Texture 1024x1024 aspect 1. Text will be horizontally stretched? Actually texture aspect 1 maps to cylinder surface aspect 11.6/42=0.276, so text will be compressed vertically? If text drawn normal, it may appear stretched horizontally. Could create texture width 512, height 2048 to match aspect. Better create canvas 512x2048, white background. Draw flag and text with appropriate sizes. Text horizontal "SPACEX" across width 512, height 200. It will map around circumference: width 512 -> 11.6m; height 2048 -> 42m. So 1 pixel width = 0.0226m, height =0.0205m, nearly square. Good. Use canvas 512x2048. Draw flag at x=80,y=300,w=180,h=100. Lettering "SPACEX" at y=700 font 90px. Good. Need ctx font. Good.
- Set texture.colorSpace SRGB. Good.

Need engine nozzles material maybe metal. Good.

Need maybe add "Falcon-9-like" not exact trademark. "SPACEX" maybe okay. Could use "FALCON" and flag. Good.

Need sky shader with sun. Need sun direction. Directional light position. Use `const sunDir = new THREE.Vector3(0.4, 0.7, 0.55).normalize();` Use for light and sky. DirectionalLight position = sunDir * 1000. Good. But for shadows, position around 200,400,200. Use `sunDir.clone().multiplyScalar(1000)`. Shadow camera near/far. Good.
- Need directional light target at (0,40,0). Add target to scene. The light position 1000 away; shadow camera bounds -150..150, near 1, far 2000. Will cover pad. Good.
- If sun elevation high, shadows short. Fine.

Need ambient. `new THREE.HemisphereLight(0xbfd8ff, 0x3b4a2f, 0.6)`. Good.
- Maybe add `AmbientLight(0xffffff,0.1)`.

Need PBR and tone mapping. Fine.

Need `scene.environment`? no.

Need Earth material lit by sun. At high altitude, directional light maybe not align with Earth? It does. But Earth huge, shadow not. Use MeshStandardMaterial with roughness 1, metalness 0, map. It will be lit by sun. Good. Maybe add emissive? no.

Need stars opacity. Good.

Need sky at high altitude black. Our sky shader horizonSpace 0.02,0.05,0.12, zenith 0.0. At alt 100km altN=1, zenith black. Good. At 70km altN smoothstep(0,100000,70000)=? smoothstep x=0.7 -> 0.784. Not super black. Stars appear at 70 but sky still blue-ish. Requirement stars appear above 70 and clearly above100. At 70 altN 0.78, sky dark blue. Stars opacity 0. At 100 opacity1. Good.
- Maybe set altN smoothstep(0,100000) and starAlpha smoothstep(70000,100000). At 100 stars 1. Good.

Need "from blue at ground to black at 100km" yes at 100 altN=1. Zenith black. Horizon dark blue. Good.

Need "stars clearly visible above 100km" opacity 1 at 100. Good.

Need update sky position each frame before render. Good.

Potential issue: Sky sphere radius 400000 centered at camera. At camera altitude 100km, sphere extends above. Depth with Earth? Sky depthWrite false, renderOrder -1000. Earth renders after? Render order default 0, so sky first, no depth. Earth writes depth. Stars renderOrder -900, after sky but before Earth? Actually renderOrder -900 > -1000, so stars after sky, before earth? Earth renderOrder 0 after stars. Earth writes depth. Stars depthTest true, but Earth not yet in depth buffer when stars rendered (if renderOrder -900 before Earth). So stars might appear over Earth! Need ensure stars rendered after Earth but before sky? Hmm. We need correct depth. If stars have depthTest true, they need Earth depth written first. But renderOrder -900 means stars before Earth, so depth buffer empty, stars visible through Earth. Need set Earth renderOrder maybe -950 (after sky before stars) or set stars renderOrder 0 and earth 0? Let's think:
- Sky should render first (background), depthWrite false, renderOrder -1000.
- Earth renderOrder -900, writes depth.
- Stars renderOrder -800, depthTest true, so hidden behind Earth.
- Other objects renderOrder 0.
Need set `earth.renderOrder = -900`, `stars.renderOrder = -800`. But stars are at radius 300000 around camera; Earth is closer. Depth test will hide. Good.
- But Earth is huge; rendering before stars. Good.
- Sky centered at camera radius 400000; Earth extends. Sky depthWrite false, no depth. Earth writes. Stars after Earth. Good.
- However Earth has depthWrite true and is enormous. When camera at ground, Earth surface below y=-2, local ground at y=0. Earth renders before local ground? renderOrder -900, local ground 0. Earth writes depth; local ground depth closer, renders later. Fine.
- Sky should render before Earth. Set sky renderOrder -1000, depthTest false? If sky depthTest false, it draws over everything? Render order first so okay. But if depthTest false, it ignores depth. Since first, no issue. Set depthWrite false, depthTest false maybe. Then Earth draws over sky. Good.
- Stars renderOrder -800 after Earth. Good.
- But if sky depthTest false, it renders first. Good.

Need local ground/earth z-fighting. Earth at y=-2, local ground at y=0. Camera at ground sees local ground. At horizon, Earth below. Good.

Need earth sphere huge; its top pole at y=-2, but local ground plane 6000x6000 at y=0. From camera, the local ground covers the earth sphere within 6km. Beyond, earth sphere surface at y≈ -2 + curvature? Actually sphere centered -R-2, top at -2. At horizontal distance d, surface y ≈ -2 - d²/(2R). For d=6km, drop 2.8m, y≈ -4.8. The local plane at y=0 extends 6km; at edge, there is a 4.8m cliff. From ground, not visible. At high altitude, local plane may float above Earth. But hidden after 30km. Fine.

Need ocean plane extends beyond, at y=-0.1. It may float above earth by 1.9m. Fine.

Need if localGroup hidden at 30km, Earth sphere shows. Good.

Need maybe hide Earth sphere near ground? no.

Need update `scene.fog` color? At high altitude, fog density 0. But Earth maybe no fog. Good.

Need `scene.fog = new THREE.FogExp2(0xc2d7e8, 0.00007);` At alt > maybe 20000, density 0. `fog.density = 0.00007 * Math.exp(-s.alt/15000)`. At 0 0.00007. At 100km ~0. Good.
- But fog color should be pale blue. Good.

Need maybe `renderer.toneMappingExposure = 1.05`. Good.

Need implement `makeConcreteTexture` etc. Need set `texture.wrapS = texture.wrapT = THREE.RepeatWrapping`. For rocket texture, no repeat.

Need potential issue with CanvasTexture `colorSpace` property in Three TypeScript. Yes.

Need "no external fonts" system fonts. Fine.

Need strict compile: In functions, `ctx` could be null. Handle.

Let's write code systematically.

Pseudo outline:

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;
const DRY_MASS = 220000;
const BURN_TIME = 200;
const BASE_THRUST = 1.3 * M0 * G0;
const PAD_BASE_Y = 2.5;
const MAX_SMOKE = 900;

interface TrailPoint { x: number; y: number; z: number; }
interface RocketState { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number; x: number; vx: number; totalSpeed: number; }
interface RocketSim { reset(): void; step(dt:number):void; state():RocketState; trail: TrailPoint[]; paused: boolean; }
interface SmokeParticle { active:boolean; x:number; ... rx:number; ... }

// scene
const scene = new THREE.Scene();
const camera = ...
const renderer = ...
document.body.appendChild...

// textures functions...
function makeCanvasTexture... etc.

// materials, light, sky, stars, earth, local group, pad, rocket, smoke, UI.

// physics
let chosenSpeed: number | null = null;
const trail: TrailPoint[] = [];
const trailTimes: number[] = [];
let simT=0,...;
const rocketSim: RocketSim = { ... reset(){... chosenSpeed=null; trail.length=0; trailTimes.length=0; ... updateSpeedButtons(); }, step(dt){...}, state(){...}, trail, paused:false };

// UI speedButtons, setSpeed, updateSpeedButtons, create overlay.
// But reset calls updateSpeedButtons. Since UI initialized after? Need call reset after UI creation. We can define rocketSim before UI but not call reset until after UI. Fine. But `updateSpeedButtons` function uses `speedButtons` defined later. Function hoisted, but speedButtons const declared later. If reset not called before speedButtons init, fine.
// At end after UI: rocketSim.reset();

// visual setup uses rocketSim? no.

// Then animation.

// Need updateVisuals uses rocketSim.

```

Need order: We need rocketGroup created before updateVisuals. Good.

Need `speedButtons` declaration before `rocketSim.reset` call. If reset method is called only after UI setup, okay. But `rocketSim` defined before speedButtons? It references chosenSpeed. That's fine. But in reset method, calls `updateSpeedButtons()`; function declaration hoisted; speedButtons const must be initialized before call. We call reset after UI. Good.

Need updateSpeedButtons uses `speedButtons`. Good.

Need `chosenSpeed` declared before rocketSim. `speedButtons` after? Function updateSpeedButtons defined after speedButtons. Fine.

Potential TDZ issue if reset called before speedButtons initialized. We call after. Good.

Need `rocketSim.paused` property. In object literal, `paused: false`.

Need `state()` uses `chosenSpeed !== null ? chosenSpeed : simT < 10 ? 1 : 10`. Good.

Need maybe `reset()` should set simAcc initial. Compute with base thrust. Good.

Need `step` push trail with world y. Good.

Need `trailTimes` push simT. Good. But if step(0) push trail and time. Good.

Need update trail geometry uses `trailTimes`, current simT = rocketSim.state().t. Good.

Need `trailTimes` not exposed. Fine.

Need `PAD_BASE_Y` for trail. Good.

Need create Earth texture. Need no huge. Good.

Need create sky shader. Need careful with GLSL `cameraPosition` available in ShaderMaterial? Yes, `cameraPosition` is built-in uniform in Three. It is available in fragment? The built-in `cameraPosition` is in vertex and fragment shaders? I think Three injects `uniform vec3 cameraPosition;` in both vertex and fragment? Actually default ShaderMaterial has built-in uniforms: `modelMatrix`, `modelViewMatrix`, `projectionMatrix`, `viewMatrix`, `normalMatrix`, `cameraPosition`, `isOrthographic`. Yes. Good. Use.

Need custom smoke shader attribute `color` maybe conflicts with built-in? No. `gl_PointSize` works. Need set `smokeMat.uniforms.uPixelScale`. Good.

Need `smokeParticles` preallocate. Use for loop. In TypeScript, create via object literal with all fields. Need ensure all fields initialized. Good.

```
const smokeParticles: SmokeParticle[] = [];
for (let i=0; i<MAX_SMOKE; i++) {
 smokeParticles.push({active:false,x:0,y:0,z:0,vx:0,vy:0,vz:0,age:0,life:1,size0:1,size1:1,opacity0:0,r:1,g:1,b:1});
}
```
Need `r,g,b`.

Need updateSmoke:
```
function updateSmoke(dt: number, s: RocketState): void {
 const cdt = Math.min(dt, 0.1);
 if (cdt > 0 && s.t < 35 && s.alt < 1500) {
   const rate = s.t < 10 ? 50 : s.t < 22 ? 28 : 10;
   smokeSpawnAcc += cdt * rate;
   while (smokeSpawnAcc >= 1) {
      spawnSmoke();
      smokeSpawnAcc -= 1;
   }
 }
 for (let i=0; i<MAX_SMOKE; i++) {
   const p = smokeParticles[i];
   if (p.active) {
      p.age += cdt;
      if (p.age >= p.life) p.active=false;
      else {
         const drag = Math.exp(-cdt*0.7);
         p.vx *= drag; p.vz *= drag;
         p.vy += cdt * (3 + 6 * p.age/p.life);
         p.x += p.vx*cdt;
         p.y += p.vy*cdt;
         p.z += p.vz*cdt;
         p.y = Math.max(0.3, p.y);
         const f = p.age/p.life;
         const size = THREE.MathUtils.lerp(p.size0, p.size1, Math.pow(f,0.5));
         const alpha = p.opacity0 * (1 - f) * Math.min(1, f*8); // fade in first
         smokePositions[i*3] = p.x;...
         smokeSizes[i] = size;
         smokeAlphas[i] = alpha;
         smokeColors[i*3] = p.r;...
         continue;
      }
   }
   smokeAlphas[i]=0; smokeSizes[i]=0; // maybe positions unchanged
 }
 smokePosAttr.needsUpdate = true; ...
}
```
Need fade in: at age 0 alpha 0, but spawn f=0 gives 0. Use `Math.min(1, p.age*4)`. Actually alpha = opacity0 * min(1, f*8) * (1-f). Good.
- Need if not active, set alpha 0. Good.
- Need `cdt` if dt=0, particles not update but still attributes set? In loop, p.age +=0, size computed, alpha same. Fine.
- Spawn function uses `smokeCursor`. Need set active. Set positions arrays? Update loop will set. Good.
- Spawn if `smokeCursor` overwrite. Fine.
- Need spawn at s.t maybe? Use t to adjust. Good.

Need maybe use `Math.random()` each spawn. Fine.

Need `updateSmoke` uses `p.y = Math.max(0.3, p.y)`. Good.

Need `smokeSpawnAcc` variable. Good.

Need create smoke geometry attributes with initial zeros. `smokeSizes` and `smokeAlphas` zero. `smokeColors` maybe zero. Good. Material transparent. Points with all alpha 0 still draw? It will render but fragment discarded. Fine. Could set `smoke.visible = true`.

Need `smokeGeo.setAttribute('color', smokeColorAttr)`. In custom shader attribute color. Good. But Three may set `vertexColors`? Not used. Fine.

Need update `smokePixelScale` uniform. In resize. Initial compute after camera. Good.

Need `camera.fov` 55. Pixel scale = window.innerHeight * 0.5 / tan(degToRad(fov*0.5)). At 1080, 540/0.52=1038. For size 20 at depth 100 -> 207px. Good. Clamp 512.

Need create rocket plume material. Need `plumeMat` reference. Need use `uniforms`. TypeScript. `const plumeMat = new THREE.ShaderMaterial({...})`. Good.
- Need after burn, `plume.visible=false`. Good.
- Need engine glow. `const glowMat = new THREE.MeshBasicMaterial(...)`. Need use blending. `glow` mesh. Good.
- Need `plumeLight` PointLight. Add to rocketGroup at y=0.5. PointLight is Object3D. `plumeLight.position.set(0,0.5,0); plumeLight.distance=300; plumeLight.decay=2;` Add. At high altitude, light still. Good.

Need update light intensity flicker. Use `const flicker = 0.7 + 0.3 * Math.sin(s.t*31.0) * Math.sin(s.t*17.0) + 0.1*Math.sin(s.t*73.0)`. Could be negative? 0.7+0.3*... ±0.3 +0.1 = 0.3..1.1. Good. Clamp maybe. `Math.max(0.2, ...)`. Use.
- At t=0, intensity 1800*0.7. Good.

Need at high altitude, the point light might illuminate Earth? no. Use intensity scaled by `1 - Math.min(s.alt/500000,0.8)`. At 100km scale 0.8. Fine.
- At t>=BURN intensity 0.

Need `plumeMat.uniforms.uThrottle.value = burning ? 1 : 0`. If visible false no matter.
- `plumeMat.uniforms.uAltitude.value = s.alt`.
- `plumeMat.uniforms.uTime.value = s.t`.

Need scale plume:
```
const altKm = s.alt/1000;
const widthScale = 0.85 + Math.min(altKm * 0.025, 2.2);
const lengthScale = 0.55 + Math.min(altKm * 0.075, 4.5);
plume.scale.set(widthScale, lengthScale, widthScale);
```
At alt 0 length .55 => 30*.55=16.5m. Good. At 100km length 4.5 => 135m. Plume grows. Good.
- But plume geometry positioned y=-15. With scaleY .55, position y? Scale doesn't affect position, top at y=0? The geometry centered at y=-15, scaled around origin? The object position is at y=-15? Wait we set `plume.position.y = -15` and geometry height 30 centered at 0? Let's be precise:
  - CylinderGeometry height 30 centered at origin, so top at +15, bottom at -15.
  - If we set `plume.position.y = -15`, then top at y=0, bottom at y=-30. But scaling the mesh scales local geometry around mesh origin (its geometry center at 0), then position adds. If scaleY .55, geometry top at +8.25, bottom at -8.25; with position -15, top at -6.75, bottom at -23.25. That means plume top is below nozzle, not attached. Wrong.
Need set geometry translated so top at 0. Use `plumeGeo.translate(0, -15, 0)` so top at y=0, bottom at -30. Then mesh position y=0. Scaling around origin keeps top at 0. Good. So create CylinderGeometry(1.2, 6.5, 30, 32, 8, true); `plumeGeo.translate(0, -15, 0);` Then plume.position.y = -0.2 maybe. Add to group at y=0. Good.
- Similarly engine glow at y=0.5. Good.

Need plume material UV v: Cylinder UV v=1 at top? top near y=0 after translation? The geometry translated, UV unchanged. Top radius small at original +15, now y=0. v maybe 1 at top? likely. Good. Color near nozzle at v=1. Good.

Need `plume` extends downward. Good.

Need maybe outer plume geometry. Could skip.

Need nozzle glow sphere at y=0.5? The plume top at y=0. Sphere radius 2.5 at y=0.3. Good.

Need contrail trail line. Good.

Need stars. Good.

Need update sky position after camera position. In updateVisuals, set camera position before sky position. We currently plan camera update near end. Need sky position uses camera after update. Put camera update before sky/stars position. But camera update needs s and center. Do it first. Then update sky/stars. Overlay, smoke. Good.

Pseudo updateVisuals:
```
function updateVisuals(dtReal:number, dtSim:number): void {
 const s = rocketSim.state();
 // rocket position
 ...
 // camera update
 const center = ...
 const blend = ...
 const desired = ...
 camera.position.copy(desired);
 camera.lookAt(center);
 // sky/stars
 sky.position.copy(camera.position);
 skyMat.uniforms.uAltitude.value = s.alt;
 stars.position.copy(camera.position);
 starsMat.opacity = ...
 // earth/local
 localGroup.visible = s.alt < 30000;
 // fog
 ...
 // plume
 ...
 // trail
 updateTrailGeometry(s);
 // smoke
 updateSmoke(dtSim, s);
 // overlay
 updateOverlay(s);
}
```
Need `dtReal` maybe unused. Could use for flicker? Use `dtReal` for camera? Not. To avoid unused? no noUnused. But maybe. We can omit dtReal parameter. Use `updateVisuals(dtSim:number)`. Good.
- Camera update should happen before sky. Good.
- Need `center` calculation: `const center = new THREE.Vector3(s.x + 35 * Math.sin(s.pitch), PAD_BASE_Y + s.alt + 35 * Math.cos(s.pitch), 0);`. Good.
- Launch position maybe relative to pad: `const launchPos = new THREE.Vector3(35, 8, 75);`. This is fixed. But if rocket x moves, at alt below blend, camera fixed at launch and lookAt center. Good.
- Chase = center + (50,25,60). Good.
- `const blend = THREE.MathUtils.smoothstep(s.alt, 60, 95);` Wait smoothstep signature x,min,max. At alt 60 ->0; 95->1. Good.
- `const desired = launchPos.clone().lerp(chase, blend);` Good.
- `camera.position.copy(desired);`
- Need camera up? default. Good.
- At high altitude, if rocket is at x huge, camera follows. Good.

Need `localGroup.visible = s.alt < 30000;`. At alt 0 visible. Good.
- But when localGroup hidden, the launch smoke points still visible? at high alt no active. Fine.
- Need maybe Earth sphere visible always. It is not in localGroup. Good.
- At ground, Earth sphere is behind local ground. Good.

Need trail update uses `simT` and `trailTimes`. If trail length huge, capacity. Good.
- Need update trail points positions even if localGroup hidden. Good.

Need `updateTrailGeometry` dynamic:
```
let trailCapacity = 1024;
let trailPosArray = new Float32Array(trailCapacity*3);
const trailGeo = new THREE.BufferGeometry();
let trailPosAttr = new THREE.BufferAttribute(trailPosArray,3);
trailGeo.setAttribute('position', trailPosAttr);
const trailLine = new THREE.Line(trailGeo, trailLineMat);
const trailPoints = new THREE.Points(trailGeo, trailPointsMat);
scene.add(trailLine, trailPoints);
```
Need `trailPosArray` variable mutable. In function, if n > trailCapacity:
```
let newCap = Math.max(trailCapacity*2, n);
const newArr = new Float32Array(newCap*3);
trailPosAttr = new THREE.BufferAttribute(newArr,3);
trailGeo.setAttribute('position', trailPosAttr);
trailCapacity = newCap;
trailPosArray = newArr;
```
But `trailPosAttr` declared `let`, okay. Need if no resize. Good.
- Fill arrays:
```
const n = rocketSim.trail.length;
for (let i=0;i<n;i++){
 const p = rocketSim.trail[i];
 const age = Math.max(0, simT - (trailTimes[i] ?? simT));
 trailPosArray[i*3] = p.x + 0.35 * age;
 trailPosArray[i*3+1] = p.y + 0.05 * age;
 trailPosArray[i*3+2] = p.z + 0.15 * age;
}
trailPosAttr.needsUpdate = true;
trailGeo.setDrawRange(0,n);
```
Need if n=0 setDrawRange 0. Good.
- `trailTimes[i] ?? simT` type. Good.
- But drift offset applies to old points, so the trail line may not connect exactly to rocket? The newest point age 0 at rocket. The line from previous to newest; previous drifted. It will be like contrail. Good.
- Need line material maybe `opacity` update based on altitude? White contrail visible. Good.
- At high altitude, trail should stay. Good.
- Need `trailLine.frustumCulled = false;` `trailPoints.frustumCulled = false;`. Good.
- PointsMaterial size 2.5, sizeAttenuation false. Good.
- The line's drawRange n. Good.

Need maybe contrail line is from pad to rocket, at low altitude. At high altitude, line length huge; visible. Good.

Need `trailGeo.computeBoundingSphere`? With frustumCulled false not needed. Good.

Need Earth sphere texture. Need `earth.rotation.y` maybe to align land. Not important. Set `earth.rotation.y = -0.5;` to place. Good.

Need `stars` geometry random sphere radius 300000. Need random directions. Use `Math.random()*2*Math.PI` etc. Use spherical:
```
const theta = Math.random()*Math.PI*2;
const phi = Math.acos(2*Math.random()-1);
const r = 300000;
x = r*Math.sin(phi)*Math.cos(theta)... 
```
Good. Stars centered at camera. Good.

Need sky uniforms sunDir. Directional light sun vector. Good.

Need maybe create a sun mesh? Sky shader adds glow. Fine.

Need create `localGroup`, add ground, ocean, pad, tower, masts, buildings, vegetation, roads, launch mount. Good.
- Need add `padGroup` maybe. Use localGroup.

Need create pad:
```
const padMat = new THREE.MeshStandardMaterial({ map: concreteTex, color:0xbbbbbb, roughness:0.9, metalness:0.0 });
const pad = new THREE.Mesh(new THREE.BoxGeometry(40,1.5,30), padMat);
pad.position.set(0,0.75,0);
pad.castShadow=true; pad.receiveShadow=true;
localGroup.add(pad);
```
- Trench:
```
const trenchMat = new THREE.MeshStandardMaterial({color:0x151515, roughness:1});
const trench = new THREE.Mesh(new THREE.BoxGeometry(10,0.1,22), trenchMat);
trench.position.set(0,1.53,0);
trench.receiveShadow=true;
localGroup.add(trench);
```
- Maybe add trench side walls as boxes at x ±5.5. Good.
- Launch mount: four legs.
```
const mountMat = metalMat;
for (const [x,z] of [[-2.2,-2.2],...]) {
 const leg = new THREE.Mesh(new THREE.BoxGeometry(0.6,1.0,0.6), mountMat);
 leg.position.set(x,2.0,z); leg.castShadow=true; localGroup.add(leg);
}
```
Pad top 1.5, legs from 1.5 to 2.5. y=2.0. Good.
- Add flame trench lips? Maybe two concrete blocks at x ±6.5, size 2x0.5x22, y=1.8. Could look. Good.

Need tower:
```
const towerGroup = new THREE.Group();
localGroup.add(towerGroup);
addLattice(towerGroup, -10, 0, 6, 6, 85, 10, towerMat);
// umbilical arm
addBeam(towerGroup, new THREE.Vector3(-10,40,0), new THREE.Vector3(-2.2,40,0), 0.15, towerMat);
addBeam(towerGroup, new THREE.Vector3(-10,60,0), new THREE.Vector3(-2.2,60,0), 0.15, towerMat);
```
Need tower x=-10, rocket radius 1.85, arm to -2.2. Good.

Need lightning masts:
```
const mastPositions = [[-45,-45],[45,-45],[-45,45],[45,45]];
for (const [x,z] of mastPositions) addLattice(localGroup, x,z, 3,3,100,14, mastMat);
```
Need type of arrays. Use `const mastPositions: [number, number][] = [...]`. Good. For tower legs positions etc.

Need addLattice function:
```
function addLattice(group: THREE.Group, cx: number, cz: number, width: number, depth: number, height: number, step: number, mat: THREE.Material): void {
 const hw = width/2, hd = depth/2;
 const corners: THREE.Vector3[] = [
   new THREE.Vector3(cx-hw,0,cz-hd),
   new THREE.Vector3(cx+hw,0,cz-hd),
   new THREE.Vector3(cx-hw,0,cz+hd),
   new THREE.Vector3(cx+hw,0,cz+hd)
 ];
 for (const c of corners) {
   addBeam(group, c.clone(), new THREE.Vector3(c.x, height, c.z), 0.12, mat);
 }
 let y = 0;
 while (y < height) {
   const y0 = y;
   const y1 = Math.min(y + step, height);
   const level0 = corners.map((c) => new THREE.Vector3(c.x, y0, c.z));
   const level1 = corners.map((c) => new THREE.Vector3(c.x, y1, c.z));
   for (let i=0;i<4;i++) {
     addBeam(group, level0[i], level0[(i+1)%4], 0.08, mat);
     addBeam(group, level0[i], level1[(i+1)%4], 0.07, mat);
     addBeam(group, level0[(i+1)%4], level1[i], 0.07, mat);
   }
   y += step;
 }
 // top ring
 const top = corners.map((c)=> new THREE.Vector3(c.x, height, c.z));
 for (let i=0;i<4;i++) addBeam(group, top[i], top[(i+1)%4], 0.1, mat);
}
```
This adds many beams ~4 vertical + levels*(4*3) = for tower step10 height85: 4+9*12=112. Masts 4* (4+7*12)=4*88=352. Total ~464 meshes. Fine.

Need `addBeam`:
```
function addBeam(group: THREE.Group, a: THREE.Vector3, b: THREE.Vector3, radius: number, material: THREE.Material): void {
 const delta = b.clone().sub(a);
 const length = delta.length();
 if (length < 0.0001) return;
 const geo = new THREE.CylinderGeometry(radius, radius, length, 6, 1);
 const mesh = new THREE.Mesh(geo, material);
 mesh.position.copy(a).add(b).multiplyScalar(0.5); // Wait copy(a).add(b) then multiply 0.5. Yes.
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), delta.normalize());
 mesh.castShadow = true;
 mesh.receiveShadow = true;
 group.add(mesh);
}
```
Need `mesh.position.copy(a).add(b).multiplyScalar(0.5)` works? Vector3.add returns this. Yes.
- `delta.normalize()` mutates. Good.
- `quaternion.setFromUnitVectors` expects normalized vectors. up normalized. Good.

Need material for tower maybe `MeshStandardMaterial({color:0x888888, metalness:0.6, roughness:0.5})`.

Need buildings:
```
const buildingColors = [0xc9c9c9, 0xb0b0b0, 0xdedede, 0x9fa6a8];
for (let i=0;i<25;i++) {
 const angle = Math.random()*Math.PI*2;
 const dist = 80 + Math.random()*500;
 const bx = Math.cos(angle)*dist; const bz = Math.sin(angle)*dist;
 if (Math.abs(bx)<30 && Math.abs(bz)<30) continue;
 const w = 10+...; h=4+...; d=...
 const b = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), new THREE.MeshStandardMaterial({color:..., roughness:0.8}));
 b.position.set(bx, h/2+0.1, bz);
 b.castShadow = true; b.receiveShadow = true; localGroup.add(b);
}
```
Need create many materials? Use one shared buildingMat with color? Could vary. Fine. Use shared `buildingMat` and maybe roof. Good.
- Add roads:
```
const roadMat = new THREE.MeshStandardMaterial({color:0x2b2b2b, roughness:0.95});
const road1 = new THREE.Mesh(new THREE.PlaneGeometry(12, 600), roadMat);
road1.rotation.x = -Math.PI/2;
road1.position.set(0,0.04,300);
road1.receiveShadow=true;
localGroup.add(road1);
...
```
PlaneGeometry rotated -PI/2 lies in XZ plane. Good. Position. Another road cross.
- Maybe add center line? no.

Need vegetation:
```
const bushGeo = new THREE.IcosahedronGeometry(1,0);
const bushMat = new THREE.MeshStandardMaterial({color:0x4b6b3f, roughness:1, metalness:0});
const count=700;
const bushes = new THREE.InstancedMesh(bushGeo,bushMat,count);
const dummy = new THREE.Object3D();
let placed=0;
while (placed<count) {
 const x = (Math.random()-0.5)*4000;
 const z = -500 + Math.random()*5000;
 if (z < -400) continue? Ocean beyond -500. Land range -500..5500. Use z = -450 + Math.random()*5900.
 if (Math.hypot(x,z) < 70) continue;
 dummy.position.set(x,0.3+Math.random()*0.5,z);
 const scale = 0.8+Math.random()*2.5;
 dummy.scale.set(scale, scale*0.6, scale);
 dummy.rotation.y = Math.random()*Math.PI;
 dummy.updateMatrix();
 bushes.setMatrixAt(placed, dummy.matrix);
 const c = new THREE.Color().setHSL(0.25+Math.random()*0.08, 0.35+Math.random()*0.2, 0.25+Math.random()*0.15);
 bushes.setColorAt(placed, c);
 placed++;
}
bushes.instanceMatrix.needsUpdate=true;
if (bushes.instanceColor) bushes.instanceColor.needsUpdate=true;
bushes.castShadow = false; bushes.receiveShadow = true;
localGroup.add(bushes);
```
Need `bushes.instanceColor` type. `InstancedMesh.instanceColor` is `InstancedBufferAttribute | null`. Use if. Good.
- Need `dummy` Object3D. Good.

Need Earth texture. Good.

Need sky. Good.

Need UI. Need CSS:
```
const style = document.createElement('style');
style.textContent = `
html,body{margin:0;height:100%;overflow:hidden;background:#000;}
canvas{display:block;}
#hud{position:fixed;left:14px;top:14px;padding:10px 12px;background:rgba(4,10,18,.55);border:1px solid rgba(255,255,255,.15);border-radius:8px;color:#eaf4ff;font:12px/1.45 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;text-shadow:0 1px 2px #000;pointer-events:none;white-space:pre;}
#speedPanel{position:fixed;right:14px;top:14px;display:flex;gap:8px;...}
#speedPanel button{...}
#speedPanel button.active{...}
`;
document.head.appendChild(style);
```
Need `document.head` exists. Good.
- Create `hud` div id. Append body.
- Create speedPanel. Buttons. `button.addEventListener('click', () => setViewerSpeed(speed));`. Need `setViewerSpeed` function. Define after speedButtons? Use function declaration. Good.
- Need updateSpeedButtons after creating buttons. Good.

Need keyboard:
```
window.addEventListener('keydown', (e) => {
 if (e.key === '1') setViewerSpeed(1);
 else if (e.key === '2') setViewerSpeed(10);
 else if (e.key === '3') setViewerSpeed(30);
 else if (e.key.toLowerCase() === 'r') rocketSim.reset();
 else if (e.key === ' ') rocketSim.paused = !rocketSim.paused;
});
```
Space may scroll; preventDefault. For pause, maybe add. Not required but useful. If space toggles pause, okay. Need not interfere. Use `e.preventDefault()` for space. But may be okay. Not necessary. Could omit pause key. But paused property exposed. Maybe add key 'p' toggles. Fine. Avoid space. Add `p`. Not in requirement. Fine.
- `R` reset clears speed choice. Good.

Need `setViewerSpeed(speed: number): void { chosenSpeed = speed; updateSpeedButtons(); }`. Good.
- Need updateSpeedButtons function uses `speedButtons`. Good.
- In reset, `chosenSpeed = null; updateSpeedButtons();`. Good.

Need overlay update:
```
function updateOverlay(s: RocketState): void {
 const time = s.t;
 const minutes = Math.floor(time/60);
 const seconds = time - minutes*60;
 const timeStr = `${minutes.toString().padStart(2,'0')}:${seconds.toFixed(1).padStart(4,'0')}`;
 hud.textContent = `T+ ${timeStr}\nALT ${(s.alt/1000).toFixed(2)} km\nVEL ${s.totalSpeed.toFixed(0)} m/s\nPITCH ${s.pitch.toFixed(3)} rad\nSPEED x${s.speed}`;
}
```
Need `padStart(4,'0')` for seconds "12.3" length 4 yes. For "5.0" length 3 -> "05.0". Good. For 0.0 -> "00.0". Good.
- Show speed in overlay. Good.

Need if paused maybe show "PAUSED". Add. `rocketSim.paused ? ' PAUSED' : ''` maybe. Not required. Could include.

Need `__rocket` assign before reset? We assign after defined. Need `window.__rocket` maybe tests. Assign after object creation. `(window as any).__rocket = rocketSim;`. Good. Then call reset after UI. The tests may access. Good.
- Need expose scene/camera/renderer early. Good.
- Need `__ready` after first render.

Need animation:
```
const clock = new THREE.Clock();
let firstFrame = true;
renderer.setAnimationLoop(() => {
 const delta = clock.getDelta();
 const capped = Math.min(delta, 1/30);
 const currentSpeed = rocketSim.state().speed;
 const simDt = rocketSim.paused ? 0 : capped * currentSpeed;
 if (!rocketSim.paused) rocketSim.step(capped * currentSpeed);
 updateVisuals(simDt);
 composer.render();
 if (firstFrame) { (window as any).__ready = true; firstFrame = false; }
});
```
Need if `rocketSim.state().speed` computed before step. At t=9.99 speed 1; after step could cross 10, next frame speed 10. Good.
- `simDt` should be actual step amount. If paused, 0. Good.
- If `capped` is 0 first frame? Clock getDelta initial maybe 0. Step(0) pushes trail point. Fine.
- Need update smoke using simDt. If first frame dt 0, no. Good.
- Need ready after first composer.render. Good.

Need `updateVisuals` updates camera before sky. Good.

Need `camera.position.copy(desired)` no smoothing. Good. But "smooth camera motion" maybe use smooth blend. Good. Could add at low speed small damping. But direct is smooth if rocket movement continuous. At x1, rocket moves slowly; camera follows. At blend, smoothstep. Good.

Need one subtlety: At t=0, camera at launchPos and lookAt center. The rocket at pad. Good. After step, alt small, camera fixed until alt>60. Good.

Need "Once the rocket clears the tower the viewer travels with it" At alt >60 (tower 85) maybe blend starts before tower. It clears tower at 85. At alt 85 blend 0.79, mostly chase. Good. At alt 60 still fixed. Fine.

Need maybe tower height 85, rocket base clears tower when base alt? The rocket itself is 70m tall; "rocket clears the tower" could mean top? Actually rocket base clears tower at alt 85. Good.

Need "close to rocket within about 100m" chase offset 50,25,60 length 82. Good. During blend, at alt=85 maybe distance? Let's compute with center at alt 85, pitch maybe ~0.2? center x ~7, y ~2.5+85+34=121.5. launch (35,8,75). chase center+(50,25,60) = (57,146.5,60). blend at alt85 smoothstep(60,95) = smoothstep((25/35)=0.714) -> 0.79. desired = launch.lerp(chase,0.79) = (35+0.79*22, 8+0.79*138.5, 75+0.79*(-15)) = (52.4, 117.4, 63.2). Distance to center (7,121.5,0) = sqrt(45.4²+4.1²+63.2²)=78. Good. Within 100. Great.
- At alt 60 blend 0, camera (35,8,75), center y~96.5, distance sqrt(35²+88.5²+75²)=122. But rocket hasn't cleared tower yet. Fine.
- At alt 70 blend smoothstep(10/35=0.286) -> 0.2, distance maybe 110. Still maybe. Once clears at 85 within 80. Good.

Need star opacity at 70. At alt 70, smoothstep(70000,100000,70000)=0. At 100=1. Good. "Stars must appear above about 70 km" yes at 70 start. At 80 opacity? smoothstep(0.333)=0.26. Visible. Good.
- Need sky altN at 70 smoothstep(0,100000,70000)=0.784. Sky dark. Good.

Need "from blue at ground to black at 100km" at alt 100 altN=1. Good.

Need "The contrail stays in the sky and drifts slowly." We applied drift to rendered trail. Good.

Need maybe contrail line should not be obscured by localGroup. It's separate. Good.

Need "Ascent: plume grows longer and wider as air thins" scale grows with altitude. Good.

Need "large billowing white steam and smoke clouds that roll sideways out of the flame trench along the ground and then rise." Our particles. Good.

Need "flickering light from plume lights pad and rocket" point light in rocket group. At t=0, point light at y=0.5 local, world y=3.0, near pad. Good. It lights pad. It is a PointLight with distance 300. Good. It is a child of rocket group; as rocket ascends, light moves. Good.
- Need light castShadow? no.

Need "Mach diamonds" shader. Good.

Need "blinding white-yellow core at nozzles fading to orange" shader hot. But our alpha maybe not blinding. Add `col *= 2.0` and core. Good.
- Bloom threshold 0.7. Shader color >1 maybe bloom. Good.

Need maybe set `plumeMat.toneMapped = false`? ShaderMaterial by default toneMapped true? With OutputPass, it may tone map. If color >1, ACES. Bloom pass before OutputPass sees HDR? RenderPass output is linear, bloom works. Shader colors >1 will bloom. Good.
- Need `plumeMat.depthWrite = false`. Good.
- Need `plumeMat.blending = AdditiveBlending`. Good.
- Need `plume.renderOrder = 3` to render after rocket. Good.
- Need plume below rocket; depthTest true. It may be occluded by pad. Good.

Need "engine section with nozzles" done.

Need "visible interstage and darker band" done.

Need "nose fairing" done.

Need "markings (a flag and lettering drawn on a canvas texture)" done.

Need "physically based materials" done.

Need maybe use `MeshPhysicalMaterial` for rocket body. Good.

Need create canvas texture for rocket. Good.

Need maybe add `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` after renderer created. Good. Set for textures. Since functions create textures after renderer. Use.

Need no external network. Good.

Potential TypeScript strict issues with `getContext` null. We'll handle.

Potential issue `THREE.CanvasTexture` with `colorSpace` type. Good.

Potential issue `renderer.capabilities.getMaxAnisotropy()` exists. Good.

Potential issue `InstancedMesh.setColorAt` expects Color. Good.

Potential issue `THREE.MathUtils.smoothstep` returns number. Good.

Potential issue `THREE.MathUtils.lerp`. Good.

Potential issue `starsMat.opacity` property. `const starsMat = new THREE.PointsMaterial(...)`. Good.

Potential issue `scene.fog` type `Fog | FogExp2 | null`. Need update `density`. Use `const fog = new THREE.FogExp2(...); scene.fog = fog;` Keep reference `fog.density`. Good. No cast.

Potential issue `localGroup.visible`. Good.

Potential issue `rocketGroup.rotation.z`. Good.

Potential issue `plume.scale.set(widthScale, lengthScale, widthScale)`. Good.

Potential issue `plumeLight.intensity`. Good.

Potential issue `glow.scale.setScalar`. Good.

Potential issue `smokeGeo.setAttribute('color', smokeColorAttr)`. In Three, Color attribute name maybe automatic? For custom shader, fine. But BufferGeometry attribute named `color` may be used by ShaderMaterial? Custom shader attributes are user-defined; Three will bind. Good.
- Need `smokeMat` vertices with `attribute vec3 color;` Good.
- Need `smokeMat` `uniforms: { uPixelScale: { value: pixelScale } }`. Good.
- Need update `smokeMat.uniforms.uPixelScale.value = ...`. TypeScript: `smokeMat.uniforms.uPixelScale.value` any. Good.
- Need `smokePosAttr.needsUpdate` etc. Good.

Potential issue in `updateSmoke`, if p inactive, set `smokeAlphas[i] = 0;` and maybe size 0. Good.

Need `smokeSpawnAcc` variable. Good.

Need spawn function:
```
function spawnSmoke(): void {
 const p = smokeParticles[smokeCursor];
 smokeCursor = (smokeCursor + 1) % MAX_SMOKE;
 const side = Math.random() < 0.5 ? -1 : 1;
 p.active = true;
 p.x = side * (4 + Math.random()*10) + (Math.random()-0.5)*4;
 p.y = 1.2 + Math.random()*1.8;
 p.z = (Math.random()-0.5)*20;
 p.vx = side * (4 + Math.random()*16);
 p.vy = 1 + Math.random()*4;
 p.vz = (Math.random()-0.5)*12;
 p.age = 0;
 p.life = 4 + Math.random()*9;
 p.size0 = 4 + Math.random()*7;
 p.size1 = 25 + Math.random()*40;
 p.opacity0 = 0.10 + Math.random()*0.12;
 const shade = 0.78 + Math.random()*0.18;
 p.r = shade; p.g = shade; p.b = shade * (0.98 + Math.random()*0.02);
}
```
Good.

Need maybe spawn at s.t<35. Good.

Need `updateSmoke` if `dt` 0 still update? We call with 0 if paused. It will not spawn, but it will update particles with cdt 0, so no movement. Good.

Need maybe initial smoke at liftoff when t=0? The first step gives t=0.033. Good.

Need `updateSmoke(simDt, s)` after step. Good.

Need `simDt` maybe >0.1 at x30. We cap in updateSmoke. Good.

Need "one per step() call" trail. We push after substeps. Good.

Need potential issue `trail` array same object after reset. We use `trail.length=0`. Good.

Need if reset called while rendering; trail geometry update next frame. Good.

Need if reset clears chosen speed; update buttons. Good.

Need if reset called before speedButtons initialized? We call after UI. Test may call reset later. Fine.

Need maybe `reset()` should set `paused = false`? Not specified. If paused true, reset leaves paused true, render loop won't step. Tests might expect reset then step manually. Fine. But maybe reset should not clear paused. We'll leave.

Need `state().speed` after reset: chosen null, simT 0, returns 1. Good.

Need initial state. Good.

Need `acc` after reset initial. Good.

Need `vel` after reset 0. Good.

Need `x` extra. Good.

Need step integrate uses `simT` and `simAlt`. Need if `dt` huge, while loop many substeps. Fine. Test might call step(1000) -> 50000 substeps, okay maybe. Need no blocking? Fine.

Need "fixed substep at most 0.02" exactly. Good.

Need "rocket cannot go below pad" if alt<0. Good.

Need "mass falls linearly from m0 to dry during burn" compute. Good.

Need "gravity g(h)=g0*(R/(R+h))²" compute. Good.

Need "pitch never decreases" our pitch constant after 150. Good. Before 10 zero. Good.

Need "Pitch = angle of thrust from vertical." Our thrust components use sin/cos. Good.

Need "net vertical acceleration acc" our ay. Good.

Need "vel (m/s)" vertical. Good.

Need "speed" playback. Good.

Potential issue: The state `speed` field is used as playback. But in updateVisuals, we need total speed for overlay. We have `totalSpeed`. Good.

Need maybe `rocketSim.state().speed` returns chosen speed even if paused. Good.

Need code length. The final answer can be large. Need ensure only code block. No extra text.

Let's now write full code in final. Need be careful with TypeScript strict. Let's draft thoroughly.

Potential compile errors to avoid:
- `document.head.appendChild(style);` head maybe null? TypeScript DOM lib says `document.head` HTMLHeadElement. Fine.
- `document.body.appendChild` body exists. Fine.
- `const ctx = c.getContext('2d'); if (!ctx) throw new Error('...');` returns CanvasRenderingContext2D | null. Good.
- `ctx.filter` not needed.
- `ctx.font` string.
- `ctx.fillText`.
- `CanvasTexture` set wrap/repeat. `repeat.set`.
- `texture.anisotropy = renderer.capabilities.getMaxAnisotropy();` returns number.
- `texture.colorSpace = THREE.SRGBColorSpace;` good.

- `THREE.MathUtils.smoothstep(s.alt, 60000, 95000)` if we use metres. Need use 60000? Wait altitudes are in metres; tower 85 m. Camera blend smoothstep(alt, 60, 95) in metres. Yes, 60m to95m. Stars smoothstep(alt,70000,100000) m. Good. Sky altN smoothstep(0.0, 100000.0, uAltitude) in shader. Good.

- `updateVisuals` localGroup visible at alt < 30000 (30 km). Good.

- Fog density `fog.density = 0.00007 * Math.exp(-s.alt / 12000);` At 0 0.00007. At 30km exp(-2.5)=0.0000057. At 100km tiny. Good.
- Maybe set fog color at high altitude? FogExp2 color can change. Could set `fog.color.setRGB(...)` based on altitude? Not needed.

- Sky shader: use `smoothstep(0.0, 100000.0, uAltitude)` GLSL. Good.
- Need `cameraPosition` in fragment. Good.

- Earth texture: use `ctx.ellipse`. Good.
- Need Earth sphere material `new THREE.MeshStandardMaterial({ map: earthTex, roughness: 1, metalness: 0 })`. Good.
- `earth.position.set(0, -R_EARTH - 2, 0);` sphere radius R. Top at -2. Good.
- `earth.rotation.y = -0.4;` Good.
- `earth.renderOrder = -900;` `earth.receiveShadow=false`. Good.
- But Earth sphere has huge geometry and material map; shadow? Set castShadow false.

- Stars geometry: points at radius 300000. But with sky sphere radius 400000. Good.
- `stars.renderOrder = -800;` good.
- `stars.frustumCulled = false;` good.
- `starsMat.depthWrite = false;` `transparent: true`.
- `starsMat.opacity = 0;` initially.
- Need `stars.position.copy(camera.position)` after camera. Good.

- Sky material `depthWrite: false, depthTest: false`? If depthTest false, sky draws over previous? But renderOrder -1000 first, so no previous. Good. Set `depthTest: false`. Then Earth draws after. Good. If sky renders first, fine. Set `side: BackSide`. Good.

- Sky mesh `frustumCulled = false`. Good.
- `sky.renderOrder = -1000`.
- If sky centered at camera, camera inside sphere. Good.

- Trail line geometry: if sharing geometry with Points, both use same drawRange. Good.
- Need if `trailPosAttr` updated by new attribute, both line and points use geometry. Good.
- Need `trailLine.frustumCulled=false`, `trailPoints.frustumCulled=false`.
- Need `trailPointsMat.sizeAttenuation=false`. Good.
- Need `trailLineMat.opacity` maybe 0.35. Good.

- Rocket group: add to scene. Good.
- Need rocketGroup cast shadows? Each mesh. Good.
- Need plume inside rocketGroup; it rotates with rocket. Good.
- Need plume geometry translated. Good.

- Add `plumeLight` to rocketGroup. PointLight is Object3D. Good.
- Need `plumeLight.castShadow = false`. Good.

- Engine nozzles: create 9. Need positions. Use `for (let i=0; i<9; i++)` with center. Simpler:
```
const positions: [number, number][] = [[0,0]];
for (let i=0;i<8;i++){ const a = i*Math.PI/4; positions.push([Math.cos(a)*1.05, Math.sin(a)*1.05]); }
```
Need nozzles in x-z plane. Use `mesh.position.set(px, 0.7, pz)`. Nozzle height 1.4, bottom at 0. Good.
- Nozzle geometry `new THREE.CylinderGeometry(0.32,0.55,1.4,16,1,true)`. openEnded true. Material `nozzleMat`. Need side DoubleSide? open ended cylinder visible from outside; default FrontSide enough. But inside maybe. Set side DoubleSide maybe. Good.
- Engine section cylinder radius 1.85 height 7 position y=4.7? Wait bottom at 1.2, top at 8.2, center (1.2+8.2)/2=4.7. Good. Add.
- First stage body height 42, center 29.2 (8.2+50.2)/2=29.2. Good.
- Interstage height 4, center 52.2. Good.
- Second stage height 9, center 58.7. Good.
- Fairing: LatheGeometry points: from y=0 to 7. Use points `[new THREE.Vector2(1.85,0), new THREE.Vector2(1.8,1.2), new THREE.Vector2(1.55,3.0), new THREE.Vector2(1.1,5.0), new THREE.Vector2(0.55,6.2), new THREE.Vector2(0,7)]`. LatheGeometry(points, 32). The points start at radius 1.85, y=0; top radius 0 at y=7. Position y=63.2. Good. It creates a closed bottom? LatheGeometry maybe. Good.
- Add fairing base dark ring at y=63.2? maybe small cylinder height 0.4 radius 1.86. Good.
- Add nose tip? no.
- Add grid fins: small boxes at y=47.5, x=±1.9? Use `BoxGeometry(0.2,1.2,1.5)` rotate? Actually grid fins are stowed. Add 4 boxes around at radius 1.9. Could skip.

- Marking texture on body. Need `rocketTexture` created before material. Good.

- Need maybe body texture map repeats? no.

- Add a thin raceway cable: `new THREE.Mesh(new THREE.BoxGeometry(0.12, 42, 0.12), blackMat)` position (1.75,29.2,0) maybe. But if body radius 1.85, this sits at surface. Good.

- Need `whitePlainMat` for second stage and fairing. Good.
- Need `darkMat` for interstage/engine. Good.
- Need `metalMat` for nozzles. Good.

- Need shadows for rocket meshes. We can create helper `addMesh`? Simpler manually set cast/receive. Could write function `addRocketMesh(mesh)`? Not necessary.

Need localGroup: Add pad, tower, masts, buildings, vegetation, roads, ocean, ground. Good.
- Need `localGroup` add to scene. Good.
- Need `earth` add to scene. Good.
- Need `sky` add to scene. Good.
- Need `stars` add to scene. Good.

Need create `trailLine` and `trailPoints` after trail geometry. Add to scene. Good.

Need order: create scene, camera, renderer, composer, lights, sky, stars, earth, localGroup, rocket, physics, smoke, UI, trail? Trail can be after physics. Need trail geometry uses `trailTimes` and `rocketSim`. Create after rocketSim. Good.

Need `updateTrailGeometry` uses `rocketSim` and `trailTimes`. Good.

Need `updateVisuals` uses `trailLine`, `trailPoints`, `trailGeo`, etc. defined before. Good.

Need UI functions defined before reset call. Good.

Let's write code in order:

1. Imports/constants/interfaces.
2. Setup renderer/scene/camera/composer.
3. Texture functions and textures.
4. Sky/stars/earth/lights.
5. localGroup terrain/pad/tower/buildings/vegetation.
6. Rocket group and plume.
7. Physics rocketSim and trail arrays.
8. Trail geometry.
9. Smoke system.
10. UI and speed functions.
11. Exposures and reset.
12. Animation.

Need some functions like `updateSpeedButtons` defined in UI. `rocketSim.reset` calls it. If rocketSim defined before UI, function hoisted but `speedButtons` const declared later. We call reset after UI. Good. But what if `rocketSim.reset` called by test before UI setup? Impossible after script executed; UI setup at end. Good.

Need maybe expose `__rocket` before reset? Could assign after object. At end. Fine.

Potential issue: `const rocketSim: RocketSim = { ... reset(){ chosenSpeed = null; ... updateSpeedButtons(); }, ... }` references `updateSpeedButtons` function declaration defined later. In JS, function declarations hoisted. TypeScript compiles. Good. But `speedButtons` const in TDZ if reset called before initialization. Not. Good.

Need `updateSpeedButtons` function uses `speedButtons` declared with `const` after? If function declaration before const? Hoisted but when executed after initialization, fine. The function body references lexical variable. Good.

Need `setViewerSpeed` function uses chosenSpeed and updateSpeedButtons. Good.

Need if reset called inside keydown, speedButtons initialized. Good.

Need maybe `chosenSpeed` declared before rocketSim. Good.

Need `simT` etc. Good.

Need `trailTimes` declared. Good.

Need `smokeSpawnAcc` declared. Good.

Need `smokeCursor` declared. Good.

Need `smokeParticles` declared before updateSmoke. Good.

Need `updateSmoke` function uses smoke arrays and attributes. Defined after attributes. Good.

Need `updateVisuals` function uses many things defined. Good.

Need maybe `localGroup.visible` toggle. Good.

Need `earth` material maybe at high altitude. Good.

Let's consider strict TypeScript for GLSL strings no issue. Uniform value types. Good.

Potential issue `THREE.BufferAttribute` constructor with `Float32Array`. Good.
- `smokeGeo.setAttribute('position', smokePosAttr)`. Good.
- `smokeGeo.setAttribute('size', smokeSizeAttr)` where size attr is `BufferAttribute` of length MAX. Good.
- `smokeGeo.setAttribute('alpha', smokeAlphaAttr)`. Good.
- `smokeGeo.setAttribute('color', smokeColorAttr)`. Good.
- Need `BufferGeometry` draw range all points. Default uses all MAX. Alpha 0 hides inactive. Good.

Potential issue `smokeMaterial` uses `attribute float size; attribute float alpha; attribute vec3 color;` But Three ShaderMaterial automatically declares `position`, `modelViewMatrix`, etc. It does not automatically declare custom attributes? It includes `attribute vec3 position;` etc. We must not redeclare `position`. We declare custom. Good.
- Need `uniform float uPixelScale;` good.

Potential issue `gl_PointSize` max clamp 512. Good.

Need maybe enable `renderer.setClearColor`? Sky covers. But scene.background maybe black. Set `scene.background = new THREE.Color(0x000000)`? Sky covers. Fine.

Need maybe tone mapping with OutputPass. Good.

Need `composer.render()` instead of renderer.render. Good. The requirement "Create WebGLRenderer yourself" yes.

Need `renderer.setAnimationLoop`. Good.

Need `__ready` after first frame. Good.

Need "After first frame is rendered" composer.render is frame. Set after. Good.

Need "handle window resize (camera aspect + renderer size)". Also composer. Good.

Need update smoke pixel scale on resize. Good.

Need if `window.devicePixelRatio` maybe undefined? It's number. Good.

Need `const pixelScale = window.innerHeight * 0.5 / Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5));` Good.

Need `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` before `composer`. Good.

Need `document.body.style.background = '#000';` maybe. Good.

Need `composer.setSize(window.innerWidth, window.innerHeight);` on resize. Good.

Need maybe `bloomPass.setSize`? composer handles. Good.

Need `bloomPass` variable maybe unused? no.

Need code final. Let's write in final answer. Need ensure only ts code block.

Let's draft final code carefully.

One more thought: Physics altitude integration and visual rocket position. At t=0, alt=0, rocket base y=2.5. The rocket group position y=2.5. The engine nozzles bottom at y=0 local, so world 2.5. Pad top 1.5, mount legs top 2.5. Good.

Trail world points y = PAD_BASE_Y + alt. Good. At t=0, trail y=2.5. The contrail starts at rocket base. Fine.

Need `state().alt` should be altitude above pad. Good.

Need `state().x` horizontal east. Good.

Need `rocketGroup.rotation.z = -s.pitch`. Then local up tilts +x. Physics vx positive. Good. The nozzle plume points down along local -y, which after rotation points to (-sin? Let's check rotation.z=-pitch: local down (0,-1) transforms? Rotation matrix z(-pitch): x'=cos(-p)x - sin(-p)y = cos x + sin y. For (0,-1): x' = sin(-p)? Wait cos(-p)*0 - sin(-p)*(-1) = -sin(p)? Actually sin(-p)=-sin(p), so -(-sin(p))*(-1)? Let's compute: x' = cosθ*x - sinθ*y, θ=-p. x'=cos p*0 - (-sin p)*(-1) = -sin p. y'=sinθ*x+cosθ*y = (-sin p)*0 + cos p*(-1) = -cos p. So local down points to (-sin p, -cos p). That means plume points opposite horizontal direction (negative x), while local up points to (+sin p, +cos p). Rocket thrust upward, plume downward opposite. Good. So plume tilts away from velocity. Fine.

Need camera center offset local y=35 rotated by -pitch: local up (0,35) maps to (35*sin p, 35*cos p). Good. So center x = s.x + 35*sin p. Good.

Need rocket tilt direction: positive pitch tilts rocket to +x. Physics horizontal acceleration positive. Good.

Need plume geometry top at local y=0, extends down. After rotation, plume extends down-left. Good.

Need nozzle light at local y=0.5; world. Good.

Need smoke spawn on pad independent of rocket. Good.

Need "large billowing white steam and smoke clouds that roll sideways out of flame trench along ground" our spawn at y=1.2, but pad top 1.5. It may be just above pad. Fine. Trench dark at y=1.53. Smoke appears above. Good. Could spawn y=0.8. Use 1.0. Fine.

Need "roll sideways out of trench" velocities side. Good.

Need maybe steam at launch should be visible under rocket. Good.

Need trail points line at high altitude. The line is drawn through points and drift. Good.

Potential issue trailPoints sharing geometry with line: PointsMaterial sizeAttenuation=false and size=2.5. The points will render at trail positions. Good.

Need maybe line geometry drawRange count n but positions beyond n stale. Fine.

Need if n=1, line draws one point? Line with drawRange 1 maybe no line, but Points shows. Good.

Need if trail length 0, drawRange 0. Good.

Need `trailGeo.setDrawRange(0, n)` if n=0. Good.

Need update trail before render. Good.

Need maybe `trailGeo.attributes.position.needsUpdate` via attr. Good.

Need if capacity resized, `trailGeo.setAttribute('position', trailPosAttr)` and `trailPosArray` updated. The geometry's bounding sphere stale; frustumCulled false. Good.

Need `trailLine` and `trailPoints` both use same geometry. When setAttribute new, both update. Good.

Need maybe `trailLine.material` and `trailPoints.material` depthWrite false. Good.

Need `trailLine` color white. Good.

Need if trail array large > capacity, drift offset uses age. Good.

Need `trailTimes` length matches. On reset length 0. On step push. Good.

Need if tests manipulate trail array? They shouldn't. If they empty, trailTimes may not. No. Reset handles.

Need no external assets. Good.

Let's write final code now. Ensure no syntax errors. Use semicolons. Strict.

One concern: `THREE.MeshPhysicalMaterial` `clearcoat` etc. Type exists. Good.

One concern: `material.map` property on MeshPhysicalMaterial type? yes.

One concern: `renderer.outputColorSpace = THREE.SRGBColorSpace;` good.

One concern: `OutputPass` may require `renderer`? Constructor no args. Good.

One concern: `EffectComposer` import path. Good.

One concern: `UnrealBloomPass` threshold maybe. Good.

One concern: `composer.setPixelRatio` not used. Good.

One concern: `bloomPass` variable maybe unused? We use only constructor. Could assign to const and add. No unused error. Fine.

One concern: `THREE.MathUtils.smoothstep` with `uAltitude` shader separate. Good.

Let's produce final.